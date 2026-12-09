#!/usr/bin/env python3
"""Differential E2E verifier comparing pinned upstream Rust squalr-cli against
native Omega squalr-cli across one-shot flags, REPL, live TCP --http-ipc, and
live child-process /proc/<pid>/maps + /proc/<pid>/mem workflows.

Uses Python standard library only so it runs on Linux, macOS, and Windows.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import platform
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple


MAGIC_ASCII = b"SQUALR42"
MAGIC_U64_LE = struct.unpack("<Q", MAGIC_ASCII)[0]  # 3617609250774094163 (0x3234524c41555153)


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def run_cli(
    binary: Path,
    args: List[str],
    stdin_text: Optional[str] = None,
    timeout: float = 15.0,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(binary), *args],
        input=stdin_text if stdin_text is not None else "",
        text=True,
        capture_output=True,
        timeout=timeout,
    )


def http_request(
    host: str,
    port: int,
    method: str,
    path: str,
    body: Optional[bytes] = None,
) -> Tuple[int, str]:
    conn = http.client.HTTPConnection(host, port, timeout=5.0)
    try:
        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(body))
        conn.request(method, path, body=body, headers=headers)
        resp = conn.getresponse()
        payload = resp.read().decode("utf-8", errors="replace")
        return resp.status, payload
    finally:
        conn.close()


def wait_for_health(host: str, port: int, timeout: float = 10.0) -> Tuple[int, str]:
    deadline = time.monotonic() + timeout
    last_err = "timed out waiting for HTTP IPC server"
    while time.monotonic() < deadline:
        try:
            return http_request(host, port, "GET", "/health")
        except OSError as exc:
            last_err = str(exc)
            time.sleep(0.1)
    raise RuntimeError(last_err)


def compile_probe_subject(repo_root: Path, temp_dir: Path) -> Optional[Path]:
    if platform.system() != "Linux":
        return None
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    src = repo_root / "tools" / "native_probe_subject.c"
    if not cc or not src.is_file():
        return None
    out = temp_dir / "native_probe_subject"
    res = subprocess.run([cc, "-O2", str(src), "-o", str(out)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"failed to compile native_probe_subject.c: {res.stderr}")
    return out


def verify_binary(label: str, binary: Path, subject_bin: Optional[Path]) -> List[CheckResult]:
    results: List[CheckResult] = []

    def record(name: str, ok: bool, detail: str) -> None:
        results.append(CheckResult(f"{label}:{name}", ok, detail))

    # 1. --help
    r = run_cli(binary, ["--help"])
    combined = r.stdout + "\n" + r.stderr
    record(
        "help",
        r.returncode == 0 and "USAGE:" in combined and "SUBCOMMANDS:" in combined,
        f"rc={r.returncode}",
    )

    # 2. --version / -V
    r = run_cli(binary, ["-V"])
    combined = r.stdout + "\n" + r.stderr
    record(
        "version",
        r.returncode == 0 and "0.4.0" in combined,
        f"rc={r.returncode}",
    )

    # 3. invalid flag -> non-zero exit
    r = run_cli(binary, ["--bogus-flag"])
    record(
        "invalid_flag_exit_nonzero",
        r.returncode != 0,
        f"rc={r.returncode}",
    )

    # 4. interactive REPL quit
    r = run_cli(binary, [], stdin_text="quit\n")
    record(
        "repl_quit",
        r.returncode == 0,
        f"rc={r.returncode}",
    )

    # 5. one-shot process list
    r = run_cli(binary, ["process", "list"])
    combined = r.stdout + "\n" + r.stderr
    record(
        "process_list",
        r.returncode == 0 and "process_id" in combined,
        f"rc={r.returncode}",
    )

    # 5b. one-shot settings list (general, memory, scan)
    for sub, marker in [
        ("general", "debug_engine_request_delay_ms"),
        ("memory", "memory_type_private"),
        ("scan", "results_page_size"),
    ]:
        r = run_cli(binary, ["settings", sub, "list"])
        combined = r.stdout + "\n" + r.stderr
        record(
            f"settings_{sub}_list",
            r.returncode == 0 and marker in combined,
            f"rc={r.returncode}",
        )

    # 5c. Disk project lifecycle (create -> project.json -> open/save/close -> delete)
    with tempfile.TemporaryDirectory(prefix="squalr_cli_proj_") as proj_tmp:
        proj_dir = Path(proj_tmp) / "diff_project"
        r_create = run_cli(binary, ["project", "create", "-p", str(proj_dir)])
        created_json = (proj_dir / "project.json").is_file()
        proj_repl = subprocess.Popen(
            [str(binary)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            assert proj_repl.stdin is not None
            for line, delay in [
                (f"project open -p {proj_dir}\n", 0.25),
                ("project save\n", 0.25),
                ("project close\n", 0.25),
                ("quit\n", 0.0),
            ]:
                proj_repl.stdin.write(line)
                proj_repl.stdin.flush()
                if delay > 0.0:
                    time.sleep(delay)
            proj_repl.communicate(timeout=15.0)
            repl_rc = proj_repl.returncode
        finally:
            if proj_repl.poll() is None:
                proj_repl.kill()
                proj_repl.wait()
        r_delete = run_cli(binary, ["project", "delete", "-p", str(proj_dir)])
        deleted_ok = not proj_dir.exists()
        record(
            "project_disk_lifecycle",
            r_create.returncode == 0 and created_json and repl_rc == 0 and r_delete.returncode == 0 and deleted_ok,
            f"create_rc={r_create.returncode} json={created_json} repl_rc={repl_rc} delete_rc={r_delete.returncode} deleted={deleted_ok}",
        )

    # 6. live TCP --http-ipc (/health, /events, /unknown 404, /command)
    port = pick_free_port()
    srv = subprocess.Popen(
        [str(binary), "--http-ipc", f"127.0.0.1:{port}"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        status, body = wait_for_health("127.0.0.1", port)
        health_json = json.loads(body)
        record(
            "http_ipc_health",
            status == 200 and health_json.get("success") is True and health_json.get("service") == "squalr-http-ipc",
            f"status={status} body={body[:120]}",
        )

        status, body = http_request("127.0.0.1", port, "GET", "/events")
        events_json = json.loads(body)
        record(
            "http_ipc_events",
            status == 200 and events_json.get("success") is True and isinstance(events_json.get("events"), list),
            f"status={status} body={body[:120]}",
        )

        status, body = http_request("127.0.0.1", port, "GET", "/does-not-exist")
        err_json = json.loads(body)
        record(
            "http_ipc_404",
            status == 404 and err_json.get("success") is False,
            f"status={status} body={body[:120]}",
        )

        cmd_payload = json.dumps(
            {
                "Process": {
                    "List": {
                        "process_list_request": {
                            "require_windowed": False,
                            "search_name": None,
                            "match_case": False,
                            "limit": None,
                            "fetch_icons": False,
                        }
                    }
                }
            }
        ).encode("utf-8")
        status, body = http_request("127.0.0.1", port, "POST", "/command", body=cmd_payload)
        cmd_json = json.loads(body)
        record(
            "http_ipc_command_process_list",
            status == 200 and cmd_json.get("success") is True,
            f"status={status} body={body[:160]}",
        )
    except Exception as exc:
        record("http_ipc", False, f"exception: {exc}")
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            srv.kill()
            srv.wait()

    # 7. Live child-process attach + /proc/<pid>/maps query + /proc/<pid>/mem scan, write & rescan
    if subject_bin is not None:
        subject = subprocess.Popen(
            [str(subject_bin)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            assert subject.stdout is not None
            ready_line = subject.stdout.readline().strip()
            parts = ready_line.split()
            if len(parts) != 4 or parts[0] != "READY":
                record("live_child_repl_scan", False, f"unexpected subject line: {ready_line!r}")
            else:
                pid_str, page_hex, _guard_hex = parts[1], parts[2], parts[3]
                pid_int = int(pid_str)
                page_addr_int = int(page_hex, 16)
                page_addr_dec = str(page_addr_int)

                # 7a. Paced interactive REPL workflow (upstream dispatches REPL commands asynchronously)
                repl_proc = subprocess.Popen(
                    [str(binary)],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                try:
                    assert repl_proc.stdin is not None
                    for line, delay in [
                        (f"process open -p {pid_str}\n", 0.35),
                        ("memory query\n", 0.35),
                        ("scan new\n", 0.35),
                        (f"scan element-scan -c =={MAGIC_U64_LE};dec; -d u64\n", 1.2),
                        ("results list -p 0\n", 0.5),
                        ("quit\n", 0.0),
                    ]:
                        repl_proc.stdin.write(line)
                        repl_proc.stdin.flush()
                        if delay > 0.0:
                            time.sleep(delay)
                    stdout, stderr = repl_proc.communicate(timeout=20.0)
                    combined = stdout + "\n" + stderr
                    found_addr = (page_hex.lower() in combined.lower()) or (page_addr_dec in combined)
                    record(
                        "live_child_repl_scan",
                        repl_proc.returncode == 0 and found_addr,
                        f"rc={repl_proc.returncode} pid={pid_str} page=0x{page_hex} found_addr={found_addr}",
                    )
                finally:
                    if repl_proc.poll() is None:
                        repl_proc.kill()
                        repl_proc.wait()

                # 7b. Synchronous --http-ipc live child workflow: initial scan -> write (+5) -> delta rescan -> relative unchanged rescan
                ipc_port = pick_free_port()
                ipc_srv = subprocess.Popen(
                    [str(binary), "--http-ipc", f"127.0.0.1:{ipc_port}"],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                try:
                    wait_for_health("127.0.0.1", ipc_port)

                    def post_cmd(payload: dict) -> Tuple[int, str]:
                        return http_request(
                            "127.0.0.1",
                            ipc_port,
                            "POST",
                            "/command",
                            body=json.dumps(payload).encode("utf-8"),
                        )

                    st_open, _ = post_cmd(
                        {
                            "Process": {
                                "Open": {
                                    "process_open_request": {
                                        "process_id": pid_int,
                                        "search_name": None,
                                        "match_case": False,
                                    }
                                }
                            }
                        }
                    )
                    st_query, _ = post_cmd(
                        {
                            "Memory": {
                                "Query": {
                                    "memory_query_request": {
                                        "page_retrieval_mode": "FromUserMode",
                                    }
                                }
                            }
                        }
                    )
                    st_new, _ = post_cmd({"Scan": {"New": {"scan_new_request": {}}}})
                    st_scan, _ = post_cmd(
                        {
                            "Scan": {
                                "ElementScan": {
                                    "element_scan_request": {
                                        "scan_constraints": [
                                            {
                                                "scan_compare_type": {"Immediate": "Equal"},
                                                "anonymous_value_string": {
                                                    "anonymous_value_string": str(MAGIC_U64_LE),
                                                    "anonymous_value_string_format": "Decimal",
                                                    "container_type": "None",
                                                },
                                            }
                                        ],
                                        "data_type_refs": [{"data_type_id": "u64"}],
                                    }
                                }
                            }
                        }
                    )
                    st_list, b_list = post_cmd(
                        {
                            "Results": {
                                "List": {
                                    "results_list_request": {
                                        "page_index": 0,
                                        "data_type_filters": None,
                                    }
                                }
                            }
                        }
                    )
                    all_ok = (
                        st_open == 200
                        and st_query == 200
                        and st_new == 200
                        and st_scan == 200
                        and st_list == 200
                        and ((page_hex.lower() in b_list.lower()) or (page_addr_dec in b_list))
                    )
                    record(
                        "live_child_http_ipc_scan",
                        all_ok,
                        f"statuses={(st_open, st_query, st_new, st_scan, st_list)} page=0x{page_hex} body={b_list[:140]}",
                    )

                    # Mutate live child memory (+5) and verify Delta (+5) + Relative (Unchanged) rescans
                    bumped_bytes = list(struct.pack("<Q", MAGIC_U64_LE + 5))
                    st_write, b_write = post_cmd(
                        {
                            "Memory": {
                                "Write": {
                                    "memory_write_request": {
                                        "address": page_addr_int,
                                        "module_name": "",
                                        "value": bumped_bytes,
                                        "write_mode": "Raw",
                                    }
                                }
                            }
                        }
                    )
                    st_delta, _ = post_cmd(
                        {
                            "Scan": {
                                "ElementScan": {
                                    "element_scan_request": {
                                        "scan_constraints": [
                                            {
                                                "scan_compare_type": {"Delta": "IncreasedByX"},
                                                "anonymous_value_string": {
                                                    "anonymous_value_string": "5",
                                                    "anonymous_value_string_format": "Decimal",
                                                    "container_type": "None",
                                                },
                                            }
                                        ],
                                        "data_type_refs": [{"data_type_id": "u64"}],
                                    }
                                }
                            }
                        }
                    )
                    st_unchanged, _ = post_cmd(
                        {
                            "Scan": {
                                "ElementScan": {
                                    "element_scan_request": {
                                        "scan_constraints": [
                                            {
                                                "scan_compare_type": {"Relative": "Unchanged"},
                                                "anonymous_value_string": None,
                                            }
                                        ],
                                        "data_type_refs": [{"data_type_id": "u64"}],
                                    }
                                }
                            }
                        }
                    )
                    st_list2, b_list2 = post_cmd(
                        {
                            "Results": {
                                "List": {
                                    "results_list_request": {
                                        "page_index": 0,
                                        "data_type_filters": None,
                                    }
                                }
                            }
                        }
                    )
                    rescan_ok = (
                        st_write == 200
                        and st_delta == 200
                        and st_unchanged == 200
                        and st_list2 == 200
                        and ((page_hex.lower() in b_list2.lower()) or (page_addr_dec in b_list2))
                    )
                    record(
                        "live_child_http_ipc_write_and_rescan",
                        rescan_ok,
                        f"statuses={(st_write, st_delta, st_unchanged, st_list2)} page=0x{page_hex} body={b_list2[:140]}",
                    )
                except Exception as exc:
                    record("live_child_http_ipc_scan", False, f"exception: {exc}")
                finally:
                    ipc_srv.terminate()
                    try:
                        ipc_srv.wait(timeout=3.0)
                    except subprocess.TimeoutExpired:
                        ipc_srv.kill()
                        ipc_srv.wait()
        finally:
            if subject.stdin is not None:
                subject.stdin.close()
            try:
                subject.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                subject.kill()
                subject.wait()

    return results


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Differential E2E verifier for squalr-cli.")
    parser.add_argument("--rust-bin", type=Path, help="Path to pinned upstream Rust squalr-cli binary.")
    parser.add_argument("--omega-bin", type=Path, help="Path to native Omega squalr-cli binary.")
    args = parser.parse_args(argv)

    if not args.rust_bin and not args.omega_bin:
        parser.error("Provide at least one of --rust-bin or --omega-bin.")

    repo_root = Path(__file__).resolve().parent.parent
    all_results: List[CheckResult] = []

    with tempfile.TemporaryDirectory(prefix="squalr_cli_diff_") as tmp:
        subject_bin = compile_probe_subject(repo_root, Path(tmp))
        if args.rust_bin:
            all_results.extend(verify_binary("rust", args.rust_bin, subject_bin))
        if args.omega_bin:
            all_results.extend(verify_binary("omega", args.omega_bin, subject_bin))

    failures = [res for res in all_results if not res.passed]
    for res in all_results:
        tag = "PASS" if res.passed else "FAIL"
        print(f"[{tag}] {res.name}: {res.detail}")

    print(f"Summary: {len(all_results) - len(failures)}/{len(all_results)} checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
