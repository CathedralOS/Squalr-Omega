# Squalr in Omega

An essentially 1:1 port of [Squalr](https://github.com/Squalr/Squalr) from Rust to
Omega, starting with CLI and headless use. This is an application and a compiler
customer, not a collection of compiler-shaped demos.

The [pinned Rust workspace](upstream.json) has 19 packages in scope and
44 internal dependency edges. The port includes those packages and implements
snapshots, scalar scanning, result encoding, command execution and target
access. The CLI entry and its read/dispatch/print loop are also present.
Source presence does not establish native acceptance or complete Rust parity.

The Linux x86-64 `squalr-tests` entry exercises parallel strip scans, settings,
virtual-memory storage, project metadata, directory loads and symbol catalog
round trips, the command driver, snapshot paging and geometry. The catalog
test decodes and re-encodes a 127-node expression with 42 nested conditions.
It compares positional resolver paths with Rust's saved records, including
different outer and inner module names and omitted or empty link lists.
The final success line is `Squalr geometry: PASS`. The Linux x86-64 CLI runs
one-shot commands, including `project create`, `project open` and `plugins list`.
In an interactive CLI session, open a project and enter
`project export -o` or `project export --open-export-folder` to write
`export/<project name>.json` and ask the desktop to show its folder.
Omit the flag to export without launching a file manager. The file
remains available if the desktop cannot open the folder.

On Linux and macOS, the CLI, TUI and desktop read `project_settings.json`
beside the executable at startup. For example, set
`{"projects_root":"/home/alex/Projects","project_update_interval_ms":200}`.
If the file is missing or invalid, Squalr uses the `Squalr` folder in
your XDG Documents directory on Linux or `$HOME/Documents/Squalr` on macOS.
When `HOME` is unset or empty, Squalr looks up your home directory using
`/usr/bin/getent` on Linux or `/usr/bin/id -P` on macOS. If the lookup
fails or the full root exceeds 512 bytes, it falls back to `./Squalr`.
Relative roots start in the working directory.
Use `project create -n Archive` to create a folder there and
`project open -n Archive` to open it. Without a name, `project create`
chooses the first free folder among `New Project`, `New Project (1)`
and so on. An explicit `-p` path takes precedence over the saved root.

In the Linux CLI, `project open -b` or `project open --open-file-browser`
opens a directory picker. Choose a folder containing `project.json`.
The CLI uses Zenity or, if it is missing, KDialog. Cancelling leaves
the current project open, even if you also supplied `-p` or `-n`.
On a machine without a picker, use `project open -p <directory>`.

The CLI loads and saves general, memory and scan settings beside the executable.
See [the settings compatibility notes](PORTING.md#settings-files) before
sharing a directory with a Rust installation.
See [TASKS.md](TASKS.md) and [PORTING.md](PORTING.md) for the remaining
work and acceptance contract.

## Build and test

Build the compiler and use its bundled library from the same Omega checkout.
The [revision pinned for `strip_pool`](https://github.com/CathedralOS/Omega/commit/05a946eed1ebb663f5ce4e04b916ecdf224aefe8)
includes [nested Git workspace selection](https://github.com/CathedralOS/Omega/pull/31140),
the [system thread API](https://github.com/CathedralOS/Omega/pull/31068)
and [typed page buffers](https://github.com/CathedralOS/Omega/pull/26004).
Allow network access on the first build to fetch the pinned dependencies.
Subsequent builds can use `--offline` with the same package cache.

Use [Omega's named application builds](https://github.com/CathedralOS/Omega/pull/29550)
for the commands below. A normal build produces `squalr`, `squalr_cli` or
`squalr_tui` in the selected build directory. On Windows each name ends
in `.exe`. Use a separate `--build-dir` for a test profile that shares
the app's product name so it doesn't replace the interactive executable.

The portable verification harness lives in `tools/verify/` and runs directly
through `omega run`. Supply an Omega executable built from the checkout you are
testing; it must retain access to that checkout's bundled library. Prefer
`mbx build --release -p omega` for the complete package graph; an unoptimized
compiler can spend several minutes in package checking. From the repository
root:

```bash
omega run --psi-work-budget 100000000 --run-allow ProgramLaunch tools/verify/build.omg -- layout
omega run --psi-work-budget 100000000 --run-allow ProgramLaunch tools/verify/build.omg -- --self-test
omega run --psi-work-budget 100000000 \
  --run-allow ProgramLaunch \
  --run-program /tools/omega /path/to/omega \
  --run-program-read squalr-tests/build.omg \
  --run-program-read squalr-tests/main.omg \
  --run-program-read squalr-tests/src \
  --run-program-read squalr-engine \
  --run-program-read squalr-engine-api \
  --run-program-read squalr-engine-projects \
  --run-program-read squalr-engine-scanning \
  --run-program-read squalr-engine-session \
  --run-program-read squalr-engine-targets \
  --run-program-read squalr-engine-targets-native \
  --run-program-read plugins \
  --run-program-timeout 300000 \
  tools/verify/build.omg -- check --timeout 295 --target linux_x86_64
```

On Windows pass the path to `omega.exe`. Keep the entry package's build
directory out of the read-only inputs. A previous build can leave
`build/package-manager/transaction.lock` there. Copying that file into
the child workspace read-only prevents the package manager from opening
its lock. Listing the entry files and source tree lets the child create
a fresh lock without changing the checkout.

For the same target, change `check` to `audit`, `psi` or `native`. To
check the CLI, insert `--project squalr-cli` immediately after `check`
and add these inputs before `--run-program-timeout`.

```bash
  --run-program-read squalr-cli/build.omg \
  --run-program-read squalr-cli/main.omg \
  --run-program-read squalr-cli/src \
  --run-program-read squalr-cli/tests \
```

The verifier lets Omega discover package sources in all three compilation
modes. This includes the command driver and project item activation tests
under `squalr-tests/src/`. Native verification builds the executable in
the launched compiler's scratch directory. Run the binary separately to
verify its behavior.

Check the engine API on its own, then compare the value and storage
tests in Psi and native code. These cover conversion thresholds,
preview truncation, address formatting, name matching, ordered candidates
and bounded storage.

```bash
omega --check squalr-engine-api/build.omg
omega build --profile api_values --compare-tests squalr-tests/build.omg
```

Run the region scan and paging tests independently of the project filesystem.
They parse a five-comparison CLI request, scan three readable regions and
check that the last comparison reduces 15 candidates to three matches.
They also cover deleted results and rescanning across regions.

```bash
omega build --profile region_scans --build-dir build/region-scans squalr-tests/build.omg
./build/region-scans/squalr_region_scans
```

On Windows run `build\region-scans\squalr_region_scans.exe`.

The instruction checks assemble source with Squalr's plugins and decode the
resulting bytes with [Silicon](https://github.com/CathedralOS/Silicon/tree/b6e276608d7f4f8f9f98f29dc4a02f7f7cab5ed3).
They cover every PowerPC mnemonic the plugin assembles, its NOP fill and
software breakpoint. ARM32 and Thumb16 checks cover branch offsets,
registers and immediate values. ARM32 checks also use Silicon's barrel
shifter to recover rotated constants and verify signed load and store
offsets through its decoder. The x64 checks compare instruction lengths
with Silicon's incremental decoder. They cover extended registers,
16-bit and 64-bit immediate values, scaled addressing, signed
displacements and the target of a backward jump.

Only this verification package fetches Silicon. Its first run needs Git
access to the pinned revision.

```bash
omega run --tests tools/verify-instructions/build.omg
omega build --compare-tests tools/verify-instructions/build.omg
```

The vector comparison tests check lane order, nonzero byte offsets,
signed zero, NaN and short input. The focused entry runs the same
`VectorComparisons` group as the full package. It imports the three
vector modules without the package's worker callbacks, so both Psi
and native code can run the tests independently of worker support.

```bash
omega build --compare-tests --build-dir build/vector-comparisons --build-input vector_tests.omg --build-input tests/vector_comparisons.omg --build-input src/scanners/vector/simd_lanes.omg --build-input src/scanners/vector/simd_lanes_wide.omg --build-input src/scanners/vector/simd_dispatch.omg squalr-engine-scanning/vector_tests.omg
```

The path tests check project root protection, settings decoding, Linux and macOS
Documents lookup, full paths, generated folder names, the macOS executable
path buffer and platform-specific file flags on native code and Psi.

```bash
omega build --profile project_paths --compare-tests squalr-tests/build.omg
```

The `settings_storage` profile is a native filesystem check for Linux
and macOS. It reads a fixture next to its executable, creates a new
`general_settings.json` and verifies that a second attempt to migrate
the setting leaves the first value intact. Run it from a different
working directory. Use a fresh directory for each run.

```bash
omega build --profile settings_storage --build-dir build/settings-storage squalr-cli/build.omg
scratch=$(mktemp -d)
cp build/settings-storage/squalr_cli_settings_storage "$scratch/"
printf '%s\n' '{"debug_engine_request_delay_ms":17}' > "$scratch/settings-storage-check.json"
"$scratch/squalr_cli_settings_storage"
```

The CLI launch tests cover command arguments, long quoted plugin IDs,
priority lists, session controls, Linux and macOS folder picker responses
and export. They run without opening a dialog on Windows and POSIX hosts.

```bash
omega build --profile launch_options --compare-tests squalr-cli/build.omg
```

The engine API tests cover decimal array tokens, numeric output buffer
limits and the first syntax error inside nested JSON fields. They check
keys and values, paired and incomplete UTF-16 escapes, missing separators
and byte columns after multibyte characters.

```bash
omega run squalr-engine-api/tests.omg
omega build --build-dir build/json-diagnostics squalr-engine-api/tests.omg
./build/json-diagnostics/squalr_engine_api_tests
```

On Windows run `.\build\json-diagnostics\squalr_engine_api_tests.exe`.

The `HttpRequests` tests use the CLI decoder and HTTP error writer. They
check the command values and complete JSON error bodies, including requests
with several bad fields. Scan cases cover escaped operation names, ignored
fields, positional requests, repeated type IDs, empty arrays and type
limits. They check all three comparison families, unescaping in a
positional operand and the location of nested type and tag errors.
Run the request tests without starting the server
by giving Omega the Build entry, the tests and their HTTP modules. The
entry imports the normal engine API package.

```bash
omega build --compare-tests --build-dir build/http-requests --build-input request_tests.omg --build-input tests/http_requests.omg --build-input src/http_ipc/config_requests.omg --build-input src/http_ipc/process_requests.omg --build-input src/http_ipc/result_requests.omg --build-input src/http_ipc/result_edit_requests.omg --build-input src/http_ipc/plugin_requests.omg --build-input src/http_ipc/settings_requests.omg --build-input src/http_ipc/request_error.omg squalr-cli/request_tests.omg
```

The native catalog tests run the project symbol decoder on its own pages.
They check that a rejected request reports the earliest error, including
a bad module field before a malformed token. They also check valid catalogs
followed by invalid input.

```bash
omega build --build-dir build/http-catalogs --build-input catalog_tests.omg --build-input tests/http_catalogs.omg --build-input src/http_ipc/config_requests.omg --build-input src/http_ipc/process_requests.omg --build-input src/http_ipc/result_requests.omg --build-input src/http_ipc/result_edit_requests.omg --build-input src/http_ipc/plugin_requests.omg --build-input src/http_ipc/settings_requests.omg --build-input src/http_ipc/request_error.omg squalr-cli/catalog_tests.omg
./build/http-catalogs/squalr_cli_http_catalogs
```

On Windows run `build/http-catalogs/squalr_cli_http_catalogs.exe`. The `http_results`
profile also runs both suites alongside the response and session checks.

The HTTP result tests cover task listing and cancellation, registry reads,
project symbol updates, plugins, settings, result pages and event polling.
Result tests distinguish omitted, null and empty filters. They check long
Unicode IDs, duplicates, matches beyond the fourth entry, per-type counts
and distinct snapshot and recent displays. A 9,000-byte request and a
22-row reply both exceed the server's inline buffer.
They page supplied one- and two-element arrays, check the registry's
format order and verify escaping for a parameterized string type.
They also replace and remove a registered type descriptor after fetching
a row, then check that the row still serializes its original Unicode icon ID.
Refresh tests check ordering and a malformed 65th reference. A request
with 67 references returns 65 rows after skipping two stale indices.
The tests read the complete JSON after releasing the engine response
and verify that repeating the refresh after deletion returns no rows.
The native deletion test puts 64 stale references before the first valid
ID in a 67-reference request against a supplied snapshot. It checks both
response counts, the resulting row count and the single event delivered
across two identical requests.
The edit checks use supplied memory to apply a hexadecimal value through
the last reference of a 67-entry request. They verify read-only address
handling, freeze and unfreeze, and the order of failures beyond the 64th
reference. They also check escaped text, tagged pointer arrays and
diagnostics for invalid nested values.
The process event test opens, replaces and clears the selection before
polling. It checks the original names, architectures and registry
generations, the null selection on close and replay from a saved cursor.
Other checks cover named and positional fields, omitted options, false and zero values,
duplicate fields, overflow, escaped metadata and plugin ordering.
The error checks compare full HTTP 400 bodies for missing or repeated
fields, wrong types, unknown variants, malformed syntax and extra tags.
They also check which error wins when an unknown command name precedes
a missing colon or a malformed settings payload.
They cover multiline and UTF-8 positions, escaped strings, signed zero,
integer overflow, binary64 rounding and the switch to scientific notation.
The order tests include a registered plugin after 65 unknown IDs.
The process command tests cover escaped names, absent and empty filters,
required flags, numeric bounds and a 132-ID icon request. The native
entry checks complete replies for all four process commands, including
an RGBA image and a missing icon. It checks supplied icons in Open,
Close and all three plugin replies, then replays two process changes
after releasing the original pixels. A truncated second image must leave
the batch queued for retry. The entry also checks the response headers
for success and error replies against the pinned HTTP server.
Scan reply tests check every variant, including 64-bit counts and the
supplied-byte extension. The native entry compares the complete reply
for a failed collection in both inline and allocated buffers.
The native entry registers two tasks and checks that cancellation removes
only the exact ID. A 257-byte request leaves its 256-byte prefix registered.
It compares complete error bodies for nested project modules, layout
fields, resolver nodes, claim locators and metadata. Valid requests include
positional fields, tagged layout kinds and extra resolver properties.
The tests check operand and branch order when a conditional contains
subtraction and its JSON fields arrive out of order. They also cover
nested path errors, invalid links and tagged pointer sizes.
The native entry also decodes layouts and compares the serialized bytes
with Rust, including resolver IDs with surrounding spaces, independent
storage and display counts, and tagged container and format values.
It verifies that registry replies and a 9,739-byte plugin reply outlive
their source pages and that a failed snapshot stops serialization.
Event checks cover duplicate and invalid `after` values, replay, registry
generations and eviction after 4,096 retained events. They compare complete
poll responses for log records, task progress, project changes, project
item paths and debugger notifications. They distinguish an absent project
directory from an empty path and exercise single-precision JSON formatting
at the limits of the type. Header tests split the blank line across reads
and check the 1 MiB request body limit, header names and repeated lengths.
A larger request crosses 8 KiB, overrides the length and splits the blank
line at 16 KiB, with the first body bytes in the final read.

```bash
omega build --profile http_results --compare-tests --build-dir build/http-results squalr-cli/build.omg
./build/http-results/squalr_cli_http_results
```

On Windows run `build/http-results/squalr_cli_http_results.exe`.

To test the listener, build the CLI and the native loopback client.
Use an unused local port. Run the last command in a second terminal
while the server is running.

```bash
omega build --build-dir build/http-server squalr-cli/build.omg
omega build --build-dir build/http-client tools/verify-http/build.omg
./build/http-server/squalr_cli --http-ipc 127.0.0.1:51883
omega run --profile check --run-allow ProgramLaunch \
  --run-directories-readonly ./build/http-client::/bin \
  tools/verify-http/build.omg -- 51883
```

On Windows start `build/http-server/squalr_cli.exe`. Pass `SystemRoot` to
the check so the native client can load Winsock providers in the launcher's
cleared environment. In a second PowerShell window run

```powershell
omega run --profile check --run-allow ProgramLaunch --run-directories-readonly ./build/http-client::/bin tools/verify-http/build.omg -- 51883 "$env:SystemRoot"
```

The check launches the native client with a 75-second timeout. It starts
21 health requests and completes them in reverse order. It then waits
for one connection to time out while another sends a command in parts.
Expect about 30 seconds for the timeout check. Stop the server after
the test.

The project property tests clone, rename, save and reload an item that
contains a union and an empty struct. They also cover escaped Unicode
names, missing and duplicate fields, and the 64-field limit. They load
items with up to 1,537 nested containers in unknown metadata and reject
mismatched delimiters. The details tests cover typed edits, display
preferences and selection of the requested property.

```bash
omega build --profile project_properties --compare-tests squalr-tests/build.omg
omega build --profile project_details --compare-tests squalr-tests/build.omg
```

To exercise on-disk loading, saving, directory traversal, project export
and symbol registry updates on Windows, Linux or macOS without starting
the scan workers, run the storage profile. It saves an item with four 4096-byte Unicode
fields and reloads it both directly and through the nested project tree.
It also reloads a 256-path manifest larger than 128 KiB and rejects
trailing data beyond that boundary. A nested property test publishes a
structured value, reuses the source, and checks the original bytes after
two unrelated typed readers return the response.

```bash
omega build --profile project_storage --build-dir build/project-storage squalr-tests/build.omg
./build/project-storage/squalr_project_storage
```

On Windows run `.\build\project-storage\squalr_project_storage.exe`.
The test creates `squalr_portable_project_info_dir` in the current directory
on Windows and under `/tmp` on Unix. The full `squalr-tests` executable
also creates `squalr_portable_settings` in the same location. Both tests
refuse to reuse existing directories. Run one copy at a time per location.

The virtual snapshot check drives a session with supplied memory read
responses. It checks that two types at one address stay distinct, shared
reads retain each row's ID and pointer path, and a failed read leaves the
next row available. It also checks that a changed field or pointer offset
triggers a refresh. It decodes 24-, 32- and 64-bit pointers in both byte
orders, rejects short reads and checks that changing only the byte order
invalidates a cached result. A batch of 64-offset chains checks that
module-relative and absolute reads stay distinct, the final offset
affects the result and oversized chains cannot produce a root read.
No running target is required.

```sh
omega build --profile virtual_snapshot --build-dir build/virtual-snapshot squalr-tests/build.omg
./build/virtual-snapshot/squalr_virtual_snapshot
```

The Linux command storage profile supplies eight zero bytes to a standalone
engine. It checks that unused buffer slots contribute no results and that
two successive validations preserve the session after each call releases
its temporary pages. The same test supplies two out-of-order sessions and
three records as metadata. It checks that the list response stays sorted
and retains its contents after the original slots are reused. It then
removes the first session and checks the returned row, the shifted rows,
the records in the queued update and a second removal of the same ID.
It also changes the source rows between pause and resume, verifies both
replies and both queued snapshots, and compares the exact messages for
stopped and missing sessions.

```bash
omega build --profile command_storage --target linux_x86_64 --build-dir build/command-storage squalr-tests/build.omg
./build/command-storage/squalr_command_storage
```

To check Linux PID snapshot growth, run the following from the repository
root. The test feeds the production directory decoder 20,000 ordered IDs,
checks every stored value and exercises non-process and malformed records.
It uses encoded directory records and needs no running targets.

```sh
omega build --profile process_ids --build-dir build/process-ids squalr-engine-targets-native/build.omg
./build/process-ids/squalr_process_ids
```

On Windows, run `.\build\process-ids\squalr_process_ids.exe`. A successful
run exits with code 0.

The Linux process icon profile sends 132 IDs through a standalone session.
It checks that 66 distinct IDs survive hash collisions and that missing
icons keep their rows. It reuses the input, sends an empty request and
passes the original reply through unrelated typed handlers. A separate
check stores a 96 × 80 image between two one-pixel images, changes the
source bytes and checks all three images after the buffer grows. It also
checks a missing row, an out-of-range lookup and invalid dimensions.

```bash
omega build --profile process_icons --build-dir build/process-icons squalr-tests/build.omg
./build/process-icons/squalr_process_icons
```

For full Linux lookup checks, run both fixtures from the repository root.
Each gives the test executable a local desktop entry and a 3 × 2 XPM icon.
The test compares the exact bytes of the list and batch replies for RGB
and transparent RGBA images. Keep the system MIME database available
so GdkPixbuf can identify the XPM files and load them.

```bash
for mode in rgb rgba; do
    fixture="$PWD/squalr-tests/fixtures/process_icons/$mode"
    env -u DISPLAY -u WAYLAND_DISPLAY HOME="$fixture" XDG_DATA_HOME="$fixture" XDG_DATA_DIRS=/usr/share \
        build/process-icons/squalr_process_icons "$mode" || exit 1
done
```

On Windows, run the same build command in a desktop session with Explorer
running, then run `.\build\process-icons\squalr_process_icons.exe`. This
repeats the pixel storage checks, requests an Explorer icon, lists
processes again without icons, and compares the saved pixels with a batch
response for the same PID. The batch puts
the Explorer PID after 128 entries and includes duplicates and missing IDs.

To test the Windows bitmap path at a fixed size independent of display
scaling, run the following in PowerShell. The check draws a stock icon at
96 × 80, verifies pixels beyond byte 16,384 and checks that the preceding
image kept its original colors. Success exits with code 0.

```powershell
omega build --profile windows_icon_pixels --build-dir build/icon-pixels squalr-engine-targets-native/build.omg
.\build\icon-pixels\squalr_windows_icon_pixels.exe
```

### Compare saved projects

Run the same commands in two fresh projects using the pinned Rust and Omega
CLIs. Mount their project directories read-only and run the comparison
with Omega's WASI Preview 2 target. This profile reads the files directly
and needs no permission to launch programs.

```bash
omega run --target wasm32_wasi_p2 --profile compare_projects \
  --psi-work-budget 100000000 \
  --run-directories-readonly "/path/to/rust-project::/rust" \
  --run-directories-readonly "/path/to/omega-project::/omega" \
  tools/verification-files/build.omg
```

The check compares `project.json` in 8 KiB blocks. It reports the first
differing byte offset starting at zero, including the first extra byte
when one file is a prefix of the other. A missing or empty file, an
incomplete read or a size change fails the check. On failure the profile
prints the reason before raising `Trap`. For very large projects, raise
`--psi-work-budget` if the interpreter exhausts its budget.

### Windows CLI

Build from the repository root with a compiler that supports named
applications. For ARM64, also use [Omega's large frame unwind fix](https://github.com/CathedralOS/Omega/pull/29622).

```powershell
omega build --target windows_x86_64 squalr-cli/build.omg
.\squalr-cli\build\squalr_cli.exe -V
.\squalr-cli\build\squalr_cli.exe settings general list
.\squalr-cli\build\squalr_cli.exe process list -n squalr_cli
```

Expect version `0.4.0`, a JSON object containing
`debug_engine_request_delay_ms` and a row for `squalr_cli.exe`.
Run without arguments to keep a session open. Enter
`process open -n squalr_cli` and `process close` and check that both
lines name the same process ID. Enter `exit` to quit.

In an empty session, `results list -p 99` prints nothing.
`results query -p 0 --data-type-filter i32 u32` reports page zero and
zero matches. `results refresh -r 0 3` reports an empty vector.
`results delete -s 2` reports one requested deletion and zero deleted.
These commands read the session snapshot. Windows still lacks live scans
and fresh process values. Use `scan reset` to clear the scan.
`pointer-scan summary` reports no active session,
`pointer-scan expand -i 1` returns no children and `pointer-scan reset`
clears the pointer scan.

`process list` and `process open` use the full search term, including
text beyond byte 256. Use `-n 'My App.exe'` or `--search-name='My App.exe'`
at the interactive prompt. By default, Windows lowercases Unicode text
and Linux folds ASCII letters. Pass `-m` for a case-sensitive search.

Use `process list -n explorer.exe -i` or `process list --fetch-icons`
to request executable icons. A row with an icon reports `has_icon: true`
and its width and height in pixels. A missing or inaccessible icon leaves
the row in place with `icon_dimensions: none`. Omit the flag to skip image
lookup. Use `-l` to limit the number of matching processes.

Settings and project preferences live beside the executable. With a fresh
build directory and a dedicated `projects_root` in `project_settings.json`,
try `project create -n Sample`, `project open -n Sample`, `project save`
and `project export` in one session. Check for `Sample/project.json` and
`Sample/export/Sample.json` under the configured root.

Use `project open -b` or `project open --open-file-browser` to choose the
folder containing `project.json`. The selection takes precedence over
`-p` and `-n`. Cancel leaves the current project open. Use
`project export -o` or `project export --open-export-folder` to show the
export folder in Explorer after a successful write. If Explorer cannot
open the folder, the export still succeeds.

To check that project items and symbols survive a restart, enter these
commands with the sample project open.

```text
project-items create -p project_items -n Score
project-items rename -p project_items/Score.json -n Points
ps create-module --module example --size 4096
ps create --name Speed --type u32 --module example --offset 20
ps upsert-layout --id Stats --field hit:u32 --field speed:f64
exit
```

Restart the CLI, run `project open -n Sample`, then `pi list` and
`ps list`. Look for `Points.json`, the `example` module and the
two-field `Stats` layout.

To activate an item, copy its path from `pi list` and run
`pi activate -p '<stored path>' -a`. Omit `-a` to deactivate it. A folder
includes every descendant. Windows accepts both `/` and `\` as path
separators. Activation lasts until the project closes. Windows reports
failed freeze requests for live addresses. The item stays active even
when the freeze fails.

### Linux CLI comparison

The Linux CLI links against GLib, GObject, GIO and GdkPixbuf. It works
without a running display server. Use `process list -n squalr_cli -i` to
request icons. Rows with matching desktop entries and decodable icons
report the original image dimensions. Missing images report `none`.

Use a compiler with [Omega's borrowed run fix](https://github.com/CathedralOS/Omega/pull/25100).
For a quick check on Linux x86-64, build in a fresh directory and run
the following commands from the repository root. Expect version `0.4.0`
and a general settings object containing `debug_engine_request_delay_ms`.

```bash
omega build --target linux_x86_64 --build-dir build/cli-check squalr-cli/build.omg
build/cli-check/squalr_cli -V
build/cli-check/squalr_cli settings general list
build/cli-check/squalr_cli results list -p 0 --data-type-filter i32 u32
```

Both `results list` and `results query` accept multiple type IDs after
`--data-type-filter`. You can repeat the option. Omit it to include all
types. Filtering changes the displayed rows and page count while the byte
total still describes the whole snapshot. The commands and their HTTP
counterparts use the result page size in Scan settings, including sizes
above 64. Page numbers start at zero. A request past the end returns
the last page. The terminal and desktop use the same page size.

The CLI logs one Info message per listed result, with an uppercase
hex address or a module name and offset. Query, Refresh, Freeze,
SetProperty and Delete log one Debug message per response. The
`Unhandled scan results` text comes from the pinned Rust CLI and
doesn't indicate a command failure. Use the typed HTTP replies when
you need the actual values or result IDs.

The `scan_result_logs` profile checks the session log after response
release, including a 65-row page, duplicate rows in a refresh, module
offsets and quoted type IDs.

```bash
omega build --profile scan_result_logs --build-dir build/scan-result-logs squalr-cli/build.omg
./build/scan-result-logs/squalr_cli_scan_result_logs
```

On Linux and Windows, `results refresh -r 7 3 0 --scan-result-refs=7`
looks up global indices in the requested order. Selections can span pages.
Repeated indices produce repeated rows. Missing and deleted indices are skipped.
The Linux command driver checks the count and order of 65 returned rows
from a 67-reference request against a supplied snapshot.

On Linux, `results freeze -f -s 7 3` freezes the selected results.
Omit `-f` to unfreeze them. Use
`results set-property -f value -v '77;decimal;' -s 7 3` to write a value.
Both commands accept selections beyond 64 references. The freeze registry
still holds up to 64 distinct addresses and reports failed references in
request order.

Build Rust `squalr-cli` from the exact revision in [upstream.json](upstream.json)
with its pinned toolchain and lockfile. Set `RUST_CLI` to the absolute path
of that binary. The native verifier runs 91 checks per CLI with the controlled
child enabled. These cover long argument lists, invalid HTTP bind addresses,
shell quoting, command aliases, subcommand and option suggestions, missing
and repeated arguments, grouped and attached options, decimal and hexadecimal
integers, byte ranges, booleans, anonymous values, container diagnostics,
symbolic struct definitions, typed settings, scan constraints, result
references, pointer options, access and patch kinds, nested help,
missing subcommands, prompt summaries, input split
across pages, Unicode trimming, invalid UTF-8, settings restarts with both
small and multi-page documents, disk project lifecycle, address item
creation, batch name edits, collision handling, manifest ordering, moves
and property persistence after reopening,
activation by folder, overlapping paths and a 65-item selection,
unresolved and resolved symbolic links across restarts,
symbol edits, nested layout sizes,
layout renames and deletions, union and module ordering, field sizing and
overlaps, field resolver syntax, resolver cycles and recovery, 128-bit
literals, symbol paths, pointer chains, 64-field declarations, symbol
name collisions, full locator keys for 256-byte module names, item duplication,
exact process names, loopback HTTP IPC,
a scan of the fixture, an update and two follow-up scans.
Use a fresh executable work directory. The settings checks make temporary
copies of the programs in new `rust-config` and `omega-config` directories.
They leave the saved JSON there for inspection.
The export check records Rust’s serialization failure separately from the
complete Omega file. See [PORTING.md](PORTING.md) for the format difference.
It checks specific outcomes and response markers. It does not compare every
field, log line or command.

```bash
omega build --target linux_x86_64 squalr-cli/build.omg
omega build --target linux_x86_64 tools/verify-cli-e2e/build.omg
work=$(mktemp -d)
cc -O2 -o "$work/subject" tools/native_probe_subject.c
root=$PWD
(
  cd "$work" || exit 1
  export HOME="$work" XDG_CONFIG_HOME="$work/.config"
  "$root/tools/verify-cli-e2e/build/squalr_verify_cli_e2e" \
    --rust-bin "$RUST_CLI" --omega-bin "$root/squalr-cli/build/squalr_cli" \
    --subject-bin "$work/subject" --work-dir "$work" --port 48501
)
```

To test the verifier's file search on its own, run
`tools/verify-cli-e2e/build/squalr_verify_cli_e2e --self-test --work-dir "$work"`.
It creates a temporary file, checks a marker split across the 128 KiB
boundary and another at the end of the file, and rejects a near match.
The batch fixture reads that file once into pages sized from the open file
and writes 64 copies. The test compares each copy with the source byte
for byte and removes its temporary files. Omitting `--work-dir` runs
the in-memory checks only.

### Linux native-read probe

For the Linux native-read probe, compile `tools/native_probe_subject.c` and run
the pure-Omega driver in `tools/native-probe/`:

```bash
cc -O0 -o build/native_probe_subject tools/native_probe_subject.c
omega run --psi-work-budget 100000000 \
  --run-allow ProgramLaunch \
  --run-program /tools/subject build/native_probe_subject \
  --run-program-timeout 180000 \
  tools/native-probe/build.omg -- --omega /path/to/omega --entry squalr-tests/main.omg
```

`layout` checks repository setup and the pinned Rust package mapping only.
`audit`, `check` and `native` invoke the actual Omega CLI. Failures stay failures;
the harness neither accepts package trust nor replaces native execution with
interpretation. It retains the command, host, output and exit status under
`build/verification/`. Ordinary package review/acceptance is a separate explicit
step; no generated approval file is checked in.

Before native execution, use the same compiler for ordinary package review:

```text
omega update --project squalr-tests --target linux_x86_64
omega update --resume --project squalr-tests
```

Inspect the first command's review and resolve its exact pending decisions before
resuming. The initial update selects the target; resume retains the proposal's
targets and does not accept a target override. The historical
`squalr-tests/omega.lock` is retained in Git history, not supplied as approval for
the migrated sources. Local package identities include checkout paths, so each
checkout needs ordinary update/review for its local owners. A lock records
package admission; native
acceptance still requires executing the application. A timeout is not a
successful check.

If a newer compiler rejects a historical lock policy version, preserve the old
lock under ignored `build/verification/lock-migration/` and retain its exact source
pins before starting fresh `omega update` review. Inspect and resolve the new
findings; do not edit version numbers or copy old decision rows into a new lock.
Git retains the previously committed lock as well.

The root `build.omg` is a workspace catalog. Each nested `build.omg` owns its
package or application and relative sibling dependencies. Applications select
std from an exact Omega Git revision by declared package name, not by a path
back into a particular embedding checkout. This deliberately exercises nested
workspaces, package-local aliases, dependency diamonds and independent roots.

## Port boundaries

| Packages | Responsibility |
| --- | --- |
| `squalr-engine-api` | Existing shared values, snapshots, filters, commands and results |
| `squalr-engine-scanning` | Scalar/SIMD scans, result encoding and parallel partitioning |
| `squalr-engine-targets`, `squalr-engine-targets-native` | Target contracts and operating-system access |
| `squalr-engine-session`, `squalr-engine`, `squalr-engine-projects` | Sessions, command execution and project data |
| `plugins/*` | Built-in metadata, instruction codecs and process compatibility checks |
| `squalr-cli`, `squalr-tests` | CLI application and headless acceptance application |
| `squalr-tui` | Terminal workspaces, project list and item tree, Settings and Plugins |
| `squalr` | Windows and Linux desktop docking, software drawing, project list and item tree, Output log and prompt, Plugins and Settings. macOS cross-builds share the desktop. |

Preserve the CLI command model, terminal workspaces and graphical workflows of
the pinned Rust source. Use software rendering for the GUI. The installer stays
outside the port.

### Graphical desktop

The desktop and standalone window checks require Omega's
[unified system package](https://github.com/CathedralOS/Omega/pull/30975).
Use a matching compiler and bundled library. The portable window API is
`{system}/window/window.omg`.

For Windows desktop builds, use an Omega compiler that includes the
[native buffer access fix](https://github.com/CathedralOS/Omega/pull/24702)
and [checked provider argument fix](https://github.com/CathedralOS/Omega/pull/24777).
Earlier versions can reject the buffers used to locate the Documents
folder and measure text, or fail when polling the window.
Project edits also need [single evaluation of transition subjects](https://github.com/CathedralOS/Omega/pull/24889).
Older compilers can consume a command option twice and reject a valid edit.

The desktop uses [Omega window input](https://github.com/CathedralOS/Omega/pull/24265)
for navigation, text editing, pointer motion, buttons and scrolling.
The command bar, project name field and property editor share logical
keys and edit UTF-8 at scalar boundaries. On macOS, use Command for most
Ctrl shortcuts and selection clicks. Text navigation and deletion have
[their own macOS shortcuts](#macos-desktop). Each pane
sets its own wheel step distance. Pixel and surface scroll events carry
distances directly.
Squalr uses [`WindowHost::open_hidden`](https://github.com/CathedralOS/Omega/pull/25504) to prepare the titled client,
restores its layout at the monitor's DPI, then calls `WindowHost::show`.
The same host handles polling, frame submission and shutdown. The
desktop requires [Omega's client frame support](https://github.com/CathedralOS/Omega/pull/29602)
for title bar gestures and native window controls. On Windows, use a
bundle with the [client title drag fix](https://github.com/CathedralOS/Omega/pull/29683).
Older bundles can maximize the window but leave it stationary during a drag.
Project buttons use [Omega's text repeat flag](https://github.com/CathedralOS/Omega/pull/24900)
to distinguish a fresh Space press from a held key.
The [scroll position](https://github.com/CathedralOS/Omega/pull/25122) from Omega
selects the pane under the pointer independently of the scroll distance.
Squalr ignores scrolling if the window system cannot locate the event.
Dragging follows the [held buttons on each motion event](https://github.com/CathedralOS/Omega/pull/25229).
Releasing the left button ends a drag even if another button remains
down. Squalr uses [native click counts](https://github.com/CathedralOS/Omega/pull/25358)
when available. For providers without counts it checks the duration,
distance and spacing of left clicks.
[Omega's drag capture](https://github.com/CathedralOS/Omega/pull/25364)
keeps a drag active outside the window and signals when another window takes over.
The [native pointer](https://github.com/CathedralOS/Omega/pull/26417)
shows which way a divider moves, where you can drag tabs and which
destinations accept a drop. The command bar and active text editors
use the text cursor. On Wayland this requires cursor shape support
from the compositor.
The command bar groups undo steps using [input timestamps](https://github.com/CathedralOS/Omega/pull/25351)
from the window backend. Queued input keeps its event time even if a
project operation delays delivery.
The desktop [waits for window activity](https://github.com/CathedralOS/Omega/pull/25385)
after draining the event queue and repainting. While a visible tab pulses,
the desktop uses short timed waits so it can update the color without
waiting for input. The next poll still receives the queued input.

The desktop [resizes Omega's software surface](https://github.com/CathedralOS/Omega/pull/25412)
to the physical client size and calls `WindowHost::present`. Use a compiler
with [shared slice access checks](https://github.com/CathedralOS/Omega/pull/25424)
for the borrowed pixel buffer. Squalr flushes its offscreen bitmap before
Omega reads it. On Windows, a window wider or taller than 8192 pixels
exceeds the portable surface limit and uses the [Win32 copy path](https://github.com/CathedralOS/Omega/pull/25400).
Build the desktop and frame check with [Omega's X11 resource and sizing support](https://github.com/CathedralOS/Omega/pull/26391).
It includes [Wayland buffer scaling](https://github.com/CathedralOS/Omega/pull/26379),
[client size and monitor bindings](https://github.com/CathedralOS/Omega/pull/25716)
and [minimum size hints](https://github.com/CathedralOS/Omega/pull/26362).
On Linux, Squalr requests a 1280 × 840 window with a 512 × 256 minimum.
The desktop can override the minimum. Linux and macOS follow the reported
client size. Windows uses its native DPI handling, message supplements and
Shell folder dialog.

Use **Ctrl+Plus** or **Ctrl+=** to zoom in, **Ctrl+Minus** to zoom out and
**Ctrl+0** to reset. On macOS, use Command in place of Ctrl. Zoom changes
the whole desktop in 10% steps from 20% to 500% without resizing the
window. Each launch starts at 100% of the monitor's scale.

On X11, use `WINIT_X11_SCALE_FACTOR=1.25` to request 125% for a single
launch. By default Squalr reads the screen's `Xft/DPI` setting, then the
`Xft.dpi` resource. If neither provides a usable value, Squalr estimates
the scale from the monitor under the pointer at startup. Set
`WINIT_X11_SCALE_FACTOR=randr` to skip both Xft settings. Monitor detection
uses [Omega’s RandR bindings](https://github.com/CathedralOS/Omega/pull/30196)
and falls back to 96 DPI if the monitor dimensions are unavailable.

At 144 DPI the client starts at 1920 × 1260 pixels and requests a
768 × 384 minimum. The [Omega X11 backend](https://github.com/CathedralOS/Omega/pull/26528)
uses `libX11-xcb.so.1` when available to read XSettings. Without that
library, the override and resource still work.

Wayland uses the display's integer scale when drawing. At 2×, the initial
1280 × 840 layout uses a 2560 × 1680 pixel buffer. Text stays sharp and
buttons keep the same positions in the layout. If the buffer would exceed
8192 pixels on either axis, Squalr reduces the scale to fit.

Use an Omega compiler with [support for owned provider results](https://github.com/CathedralOS/Omega/pull/25765).
The desktop receives the paste buffer from the platform clipboard provider.
Earlier compilers can reject this transfer during memory access checking.

On Windows, copy and cut use Omega's
[desktop clipboard service](https://github.com/CathedralOS/Omega/pull/24776).
Paste needs [sized clipboard reads](https://github.com/CathedralOS/Omega/pull/24829).
The editor preserves the selection if cut fails or paste supplies no text.

On Linux, start the desktop in a Wayland or X11 session with Cairo,
PangoCairo, GIO, GdkPixbuf and a system font installed. Process icons
use the installed GdkPixbuf loaders. Text copy, cut and paste also
need `wl-copy` and `wl-paste` from `wl-clipboard` on Wayland or `xclip`
on X11. Missing helpers leave the other desktop commands available.
You can move or resize the window while waiting for a paste. If you type,
click elsewhere or leave the window, the editor cancels the pending paste.
Five seconds without data also cancels it and leaves the selection intact.

```sh
omega build --target linux_x86_64 --build-dir build/desktop squalr/build.omg
build/desktop/squalr
```

#### macOS desktop

The full app cross-builds for Apple Silicon and Intel. It still needs
a native Mac run. Use a writable build directory and install
[Homebrew Pango](https://formulae.brew.sh/formula/pango) for the target
architecture. Substitute `macos_x86_64` for Intel.

```sh
brew install pango
omega build --target macos_arm64 --build-dir build/desktop squalr/build.omg
build/desktop/squalr.app/Contents/MacOS/squalr
```

The app looks for settings beside the executable inside the bundle.
Set `projects_root` in `Contents/MacOS/project_settings.json` to use an
existing project directory. Without project settings, the default is
`Documents/Squalr` under your home directory. If the home directory lookup
fails or the path exceeds 512 bytes, Squalr falls back to `./Squalr`.
Back up settings before replacing the bundle. The desktop uses AppKit
for its window and the native pasteboard for text. Build with
[Omega’s AppKit sizing support](https://github.com/CathedralOS/Omega/pull/27763)
to keep the content area at least 512 × 256 points when resizing.

In single-line editors, use Option+Left or Option+Right to move by word
and Command+Left or Command+Right to jump to the start or end. Add Shift
to extend the selection. Option+Backspace and Option+Delete remove a word.
Command+Backspace and Command+Delete clear to the start or end.

Command+A selects all. Control+A and Control+E move to the start and end.
Control+B and Control+F move one character at a time. Control+P and
Control+N reach the start and end of a single line.

#### Desktop input checks

The `desktop_clipboard` profile replaces the current text selection.
Run it only on an isolated display. It checks Unicode, line endings
in both single-line and multiline fields, and text larger than two memory pages.
On Linux it cancels a paste, then reads the same selection again to check
that the clipboard owner can still answer. It also copies a reversed
Memory Viewer selection across a short read and checks for `FF ?? ?? 0A`.
An empty selection must leave that text intact. The same check reads back
Code Viewer bytes, a clicked address and assembly text. A reversed selection
of 4,096 single-byte instructions checks the full text and every separator.
The test then checks that losing the last row invalidates the selection.

```sh
omega build --target linux_x86_64 --profile desktop_clipboard --build-dir build/clipboard squalr/build.omg
build/clipboard/squalr
```

For the Mac clipboard check, use an isolated login session. Build with
`--target macos_arm64` or `--target macos_x86_64` and run
`build/clipboard/squalr.app/Contents/MacOS/squalr`.

Run the input checks without opening a window or building the renderer.
Change the target to test another desktop configuration in Psi.

```sh
omega run --tests --target linux_x86_64 --build-input input_tests.omg --build-input window_dependency.omg --build-input src/ui/keyboard.omg --build-input src/ui/geometry.omg --build-input src/ui/input_time.omg --build-input src/ui/pointer.omg --build-input src/ui/wheel_motion.omg --build-input src/ui/widgets/scroll_bar.omg --build-input src/ui/text_cursor.omg --build-input src/views/output/output_command_state.omg --build-input tests/window_input.omg squalr/input_tests.omg
```

Keep the same input files and replace `run --tests --target linux_x86_64`
to run the checks another way.

| Check | Replacement arguments |
| --- | --- |
| Compare Psi with native Windows x86-64 | `build --compare-tests --target windows_x86_64 --build-dir build/window-input` |
| Build a standalone Linux x86-64 check | `build --profile native_input --target linux_x86_64 --build-dir build/window-input` |

The `native_input` profile supports x86-64 and ARM64 on Windows, Linux and
macOS. Run `build/window-input/squalr_input` (on Windows, `squalr_input.exe`)
on the selected host. Exit code 0 means all input checks passed.
The executable needs neither a display nor an Omega installation.

The native frame check opens the same hidden Squalr client as the app,
measures its layout, shows it and submits smaller frames. It checks that
the window keeps its client size before closing it. When both Wayland buffers
are busy, Squalr waits for activity, polls the host and retries the repaint.
Run with a desktop session on the selected host. Exit code 77 means the
window could not open. To check the startup scale on X11, run the built
program with `WINIT_X11_SCALE_FACTOR=1.25 SQUALR_TEST_X11_DPI=120`.
Exit code 13 means the backend or DPI differed from the expectation.

For a live scale change, use a private X11 display with an XSettings
owner and leave `WINIT_X11_SCALE_FACTOR` unset. Start at 96 DPI and run
the frame test with `SQUALR_TEST_X11_DPI=96 SQUALR_TEST_X11_NEXT_DPI=144`.
Within 20 seconds change the owner's `Xft/DPI` value from 98304 to 147456.
The test checks the requested minimum, the confirmed size and a subsequent
frame. Exit codes 14 through 18 indicate an invalid expectation, premature
resize, missing scale change, unexpected buffer change or missing resize
confirmation.

```sh
omega build --target linux_x86_64 --build-dir build/window-frame --build-input frame_tests.omg --build-input display_dependency.omg --build-input src/ui/keyboard.omg --build-input src/ui/viewport.omg --build-input src/ui/linux_display.omg --build-input src/ui/windows_display.omg --build-input src/ui/geometry.omg --build-input src/ui/dpi.omg --build-input window_dependency.omg --build-input src/ui/draw/frame_presentation.omg --build-input src/ui/window_startup.omg --build-input tests/window_frame.omg squalr/frame_tests.omg
build/window-frame/squalr_window_frame
```

To verify the desktop renderer on Linux, run this in a Wayland or X11 session
with Cairo, PangoCairo and a system font installed. On Ubuntu the runtime
packages are `libcairo2` and `libpangocairo-1.0-0`. Noto Sans is preferred.
Install fonts for the scripts you want to display.

```sh
omega build --target linux_x86_64 --profile desktop_render --build-dir build/desktop-render squalr/build.omg
build/desktop-render/squalr
```

On a Mac, install the [Homebrew Pango package](https://formulae.brew.sh/formula/pango)
for the architecture of the build. The renderer loads Cairo, PangoCairo,
Pango and GLib from the Homebrew `opt` links under `/opt/homebrew` on
Apple Silicon and `/usr/local` on Intel. These libraries are external to
the app bundle. Run the check from a graphical login session. Substitute
`macos_x86_64` for an Intel build.

```sh
brew install pango
omega build --target macos_arm64 --profile desktop_render --build-dir build/desktop-render squalr/build.omg
build/desktop-render/squalr.app/Contents/MacOS/squalr
```

The same profile builds for `linux_arm64`, `windows_x86_64` and
`windows_arm64`. On Windows run `build/desktop-render/squalr.exe`.
The Windows check first grows a small window by one pixel. A copy at
the previous size must leave a paint request pending. A full copy must
clear it for both padded and packed bitmap rows.
It checks clipping, text and fractional scale boundaries. At 100% and
150% scale it checks every pixel for gaps after painting the default dock,
a maximized pane, an empty dock and About. It narrows and widens Output
and checks line wrapping when another fragment arrives during a resize.
It opens Help → About and checks the toolbar,
footer, rounded card, logo and buttons. It closes the panel on button
release and renders the docked desktop at 96 and 144 DPI. It samples
all three frames and presents them in a temporary window. It also checks
the dock drag preview over dark and light backgrounds at both scales,
including its border, rounded corner, highlight and tab insertion marker.
The title bar check presses and releases Close without moving the pointer.
It checks repaint requests and button colors without sending a window command.
The Project Explorer check presses Browse, drags outside and releases.
It checks the rounded tint, tooltip, unchanged folder icon and canceled
click at both scales.
At both scales, it checks the type icons, fixed divider, hover tint and
selection border in a scrolled Details Viewer. It also checks the search
icon, hint and caret, then verifies that typing removes the hint.
The Output prompt check samples both pixels of the blinking caret and
the selection underneath at both scales. Clicking the check mark, its padding or
the search icon leaves text selection alone. Dragging from the search
box into the list selects whole Unicode characters. Double-clicking
selects a word. Triple-clicking selects the query. The log check covers
both explicit line breaks and text wrapped by a narrow pane. The Details
Viewer check opens a type list across a dock divider, presses a choice,
cancels the click and filters for a saved layout with an accented name.
The format menu check presses a choice over the next dock, verifies
that the check mark stays on Decimal during the press, then selects
Hex and checks the indicator on the field. The Symbol Tree check opens
the type grid over the dock tabs, drags between columns and filters
for a full-width layout. It verifies that selecting the layout keeps
the array length. It also checks the number format button, the check
mark during a press and the converted module size at both display scales.
At the window edge it checks the width, pencil, label and pressed state
of **Edit Symbol Layout...** at both scales. It also checks the selected
row border, inline name selection and caret placement after a click.
The Symbol Layout Editor check follows the selection border from one
layout to the next and checks that only the pencil darkens while
pressed. It repeats the number format check for layout sizes.
It opens the type menu, filters for a saved layout and checks the button
again after selection.
It also checks the **Struct** and **Union** menu colors at both scales
and verifies that pressing **Union** waits for release to change the draft.
The Symbol Resolvers check verifies that a duplicate name disables
**Accept** and a long ID wraps above the **Delete** button. It checks
the selected row, usage counts, pressed pencil and expression tree
arrow at both display scales. Another check
opens the resolver menu across a dock divider, verifies the red Delete
icon and pressed row, then releases over the adjacent pane to open the
confirmation. The Output check drags off Paste and verifies cancellation.
At both display scales, the Settings check samples the scrollbar before
and during a drag, follows it outside the window and checks the color
again after release. It then checks the first frame of wheel scrolling
and the final offset.
The Memory Viewer check at both scales drags the scrollbar to the last
row of a 64-bit page and clicks the track to return to the first row.
It scrolls the interpretation panel independently, then checks that the
panel clamps its position when a short read removes the numeric rows.
It checks the grid menu and typed add buttons, including cancelled
presses and releases after the selected process changes. The frame check
also exercises move requests, double-click maximize, button cancellation
and the top row of pixels before and after restore.
It checks the requests Squalr sends. To verify the Windows host, drag a
restored window by the blank part of its title bar. The window should
follow the pointer without changing size. Double-click to maximize.
Move the pointer against the top edge above the blank part of the bar
and double-click to restore. Maximize again and drag down to restore,
then drag again to confirm the next press works.
The Code Viewer
check opens the copy menu, verifies hover and selection at both scales,
and rejects a release on a different row or after a process change.
Exit code 0 means all frames passed. Exit code 77 means the window could
not open. The check leaves projects and settings alone.

For Windows ARM64 use an Omega compiler with the
[large frame unwind fix](https://github.com/CathedralOS/Omega/pull/29622)
and [ARM64 verification fixes](https://github.com/CathedralOS/Omega/pull/29631).
These cross-builds produce separate GUI executables. Both still need a
run on Windows ARM64 hardware.

```powershell
omega build --target windows_arm64 --build-dir build/desktop-arm64 squalr/build.omg
omega build --target windows_arm64 --profile desktop_render --build-dir build/desktop-render-arm64 squalr/build.omg
```

On Windows x86-64, run `omega build squalr/build.omg` and open
`squalr/build/squalr.exe`. The default layout has four groups.
Choose **File → Select Project** to bring Project Explorer into view.
If a project is already open, it stays open. **File → Export Project
as Table...** writes the open project to `export/<project name>.json`
and requests the system file manager. **File → Exit Squalr** closes the app.

Drag the Squalr title bar to move the window or double-click it to
maximize or restore. The gear and name sit opposite the window controls.
On Windows and Wayland, a maximized title bar and its buttons extend
to the screen edge. Restoring the window brings back the resize grips.
On macOS the controls are on the left.

The menu headings and commands activate when you
release the mouse over the same control. Drag away and release to cancel.
With a menu open, move the pointer over another heading to switch menus.

Choose **Help → About** to see the application version, platform and
architecture. The toolbar stays available above the panel. The website
link and **Open Website** both request the default browser. Press Tab or
Shift+Tab to move between the link and the buttons. Esc closes an open
menu first. **Close** or Esc on the panel returns to the workspace.
If you opened About from a text field, you can resume typing when you
return, provided the field is still visible. **File → Select Project**
leaves About to show Project Explorer.

The blue title bar marks the pane with keyboard focus. A maximized
pane keeps its blue title while you use the toolbar. Dragging a tab or
title tints both the tab and the title until you drop it or press Esc.
Hover over a shortened tab name to read the full name without switching
panes. Pressing the tab dismisses the hint.

**Project Explorer** pulses until you open a project. If another tab
covers **Output**, a warning gives the Output tab an amber pulse.
An error turns it red. **Details Viewer** pulses when new details arrive
while another tab is selected. Select either tab to clear its alert.

Double-click a title bar or a tab at the bottom of a pane to maximize
it. Double-click again or use the square button to restore the split
layout. You can switch tabs while maximized. The next launch always
opens the split layout. Close and maximize take effect when you release
over the same button. Move off the button before releasing to cancel.

Drag a scrollbar or click its track to move through a long list.
The handle brightens when you move the pointer over it. It stays white
during a drag, even if you move the pointer outside the window.
The four-point gap between the rows and the scrollbar lets you move
off a row without selecting it or dropping a dragged item.

One wheel step scrolls a pane by 40 points. Most of the movement
happens in the first tenth of a second. Small trackpad movements
take effect on the next frame. Moving the pointer into another pane
stops the animation. Drop-down lists still scroll by whole rows.

Drag a divider to resize adjacent panes. Drag a title or tab at least
24 pixels to show the drop buttons. Hover over the center button to
preview joining a group or an outer button to preview a split. The
translucent blue area shows where the pane will go. Over a tab, a blue
stripe marks insertion before or after it. Dragging an inactive tab
keeps the current pane visible until you drop it. Press Esc or release
outside a target to cancel without clearing the tab's alert.

Use **X** to hide the active tab. Open **Windows** to hide or show any
tab. A hidden group gives its space to its visible neighbors and keeps
its position for when you reopen it.

If a saved workspace contains only some panes, Squalr keeps their split
sizes and tab order. Open an omitted pane from **Windows** to add it
beside one of its usual neighbors. If none remain, it joins another
group. A standalone pane keeps its full height until it has another
visible tab.

The desktop saves tab order, active tabs, visibility and split sizes in
`docking_settings.json` beside the executable. **Layout → Reset Layout** also saves
the restored layout.

**Project Explorer** lists saved projects by folder name. Click a row to
select it. Use Home and End to jump to the first and last projects, or
Page Up and Page Down to move a screen at a time. Hover over a toolbar
icon for its name. Project Explorer buttons activate when you release
the mouse over the same button. A project row and its pencil are separate
targets. Drag from one to the other and release to cancel the click.
If a name is too long for its row, hover over it to see the full name
and file path.

**Refresh** or F5 rereads the list in the background. You can keep
using the current list while the new one loads. A selection or name
edit you make during the read follows the project by path.
**New** creates a folder and a `project.json`, then
selects the suggested name for editing. If `New Project` exists, the
desktop tries `New Project (1)`, then higher numbers.

Click the pencil at the end of a row to open **Edit project** for that
folder. Tab and Shift+Tab move between the name and the available
buttons without losing the draft. Press Enter or Space on a button to
activate it. In a short pane the controls share a row. A red underline
flags a problem with the name. Hover over the disabled check mark or
the invalid name to read the full message.

The toolbar pencil and F2 edit the selected name in the list. Use the
cancel icon or check mark to the left of the name to discard or save
your changes. Selecting another row or clicking its pencil discards
the unfinished name. Refresh, Browse and New stay available. In a
narrow pane, hover over the check mark for the full validation message.

Both editors trim surrounding whitespace and disable **Save** for
blank, invalid or duplicate names. Enter or **Save** moves the folder and
keeps it selected. If only the capitalization of ASCII letters changed,
the editor closes and keeps the original spelling. Escape or **Cancel**
discards the edit and leaves the folder in place.

The caret blinks in the active text field. Switching away from Squalr
hides it. Returning to the window or typing brings it back immediately
and keeps the selection and scroll position intact across blinks.

While editing a project or item name, press Ctrl+Z to undo and Ctrl+Y
or Ctrl+Shift+Z to redo. Undo restores the selection along with the text.
Each rename starts with its own history. Saving ends that history, so
Ctrl+Z cannot reverse a saved rename.

The trash button in **Edit project** discards the draft and asks you to
confirm deletion of the original folder. You can also use the toolbar
trash button or press Delete on the selected row. Check the project name
and directory before you confirm. Hover over the directory to see a
wider path preview. **Cancel** has focus initially. Press Escape to
dismiss the prompt. **Confirming Delete
permanently removes the project directory and all its files.**

Double-click a project or select it and press Enter to open its item tree.
**Browse** and `project open -b` use the same folder picker. Choose the folder
containing `project.json`. You can open a project outside the saved list
without changing the configured root. Cancel keeps the current selection.

Project Explorer displays **Opening project…** while the desktop loads
the folder and its items in the background. You can choose another
project during the read. Only the latest choice opens. A failed read
leaves the current project intact. Close cancels a pending open and
returns to the saved list.

Click the arrow beside a folder to expand or collapse it without
selecting the folder. Clicking beside the arrow selects the folder.
Empty folders have no arrow. Right expands a folder or moves to its first
child. Left collapses a folder or selects its parent. Click empty space
or press Left on a collapsed top-level row to clear the selection.
Use the **Close** icon at the right of the tree toolbar to return to the
project list. Hover over either toolbar icon for its action.

Address and pointer rows show the saved value on the right. Pointer rows
also show the saved path beside the name when there is room. Hover over
the row to read its name and path in a tooltip that can extend beyond
the pane. A missing value appears as `??` unless the row is an instruction,
which stays blank.
Double-clicking the value selects the item without starting a rename.

Choose the **+** button and then **New Address** or **New Folder**. The new
item goes inside the selected folder, beside the selected file, or at
the project root when nothing is selected. The tree expands its parents
and selects it. New addresses start at zero with an empty module name.
Use the arrow keys and Enter to choose a menu item or Escape to cancel.

Right-click a row or press **Shift+F10** on the focused row to open its
menu. Press and release on the same command to choose it. Dragging
off the command cancels the click and keeps the menu open. Escape
dismisses the menu. **Cut**, **Copy**, and **Delete** use the whole selection if you
right-click a selected row. Otherwise they apply only to the clicked
item. Delete shows the selected names and count. If the selection
includes a folder, the prompt warns that its contents go too. Hover
a name to see its project-relative path, especially when two folders contain files
with the same name. Use the wheel, scrollbar, Up and Down, Page Up and
Page Down, or Home and End to review the list without moving the tree.
**Delete** starts focused for items. Enter confirms immediately, including
folder contents. Press Escape to cancel.

Choose **Paste** on a folder to put items inside it. Choose **Paste** on
a file to insert them immediately after that file. To reorder siblings,
cut them and use this menu on the file they should follow. **New Address**
and **New Folder** use the clicked folder or the clicked file's parent.

With a process open, right-click a direct address and choose **Promote to
Symbol** to save it in the project's symbol catalog. Right-click a selected
row to promote the selection. A symbolic address anywhere in the selection
hides this action, even when its name is unresolved. If a name or type
conflicts with an existing symbol at that location, Explorer lists the
conflicts. **Cancel** starts focused and leaves those entries alone.
Choose **Overwrite** to replace them. Nonconflicting changes are saved
before that prompt.

Each new symbol records the source item's path and type. If the name is
already in use at a different location in the same module, the new name
gets the first available suffix, starting with `_0`. For a module address,
Squalr also places the field in the smallest enclosing structure. In an
array, it uses the offset within one element. If the new field would
partially overlap another field, the symbol stays in the catalog and
Output reports the layout conflict.

**Strip Symbol Information** replaces symbolic offsets with numbers and
saves the project immediately. It appears when the project catalog can
resolve every symbol in at least one address item. Right-click a selected
row to apply it to the selection, or an unselected row to change just
that item. Items with an unknown symbol keep their entire original target.
The catalog entries remain available for other items.

Right-click empty space below the rows to create an item at the project
root, even when a nested item is selected. This menu also offers **Paste**
when the root can receive at least one copied or cut item. Dismissing the
menu leaves the selection unchanged.

Double-click an item's name or press F2 on the focused row to rename it.
The editor opens over the name and uses the full row in narrow panes.
Renaming selects just that item. Enter or **Save** commits the change and
Escape or **Cancel** discards it. Renaming an expanded folder keeps
its branches open. A file keeps the display name you entered and uses
a sanitized filename. A name collision adds a numeric suffix.

Ctrl-click toggles individual items. Shift-click selects a range of visible
rows and Ctrl+Shift-click adds a range. Hold Shift and use Up, Down,
Page Up, Page Down, Home or End to grow or shrink the range from the
same starting item. With no row focused, Down starts at the first row
and Up starts at the last. Ctrl+A (Command+A on macOS) selects all rows
in the expanded tree, including rows offscreen. Children of collapsed
folders stay unselected.

With a process open on Linux, Project Explorer refreshes values for
visible and selected items, including selected rows scrolled out of view.
Hover over a pointer row to see its evaluated path. The **Value** cell in
Details Viewer follows the selected item. An unreadable value shows
`??` and an unreadable instruction stays blank. Detaching restores
the saved values. Preview reads never change the project on disk.

To inspect an array, select a single address or pointer item and
choose **Open in Memory Viewer** on its **Value** row in Details
Viewer. You can also focus the row and press Enter. The viewer follows
the pointer when you open the array, even if it has moved since the
last preview. A `u16[5]` selects ten bytes even though the preview
shows four elements. The highlight stops at the page boundary or
2 MiB. If the pointer is unreadable, the previous selection stays
intact. Choose **Retry** to check the pointer again immediately.

Use the checkbox beside an item to toggle activation. Clicking a selected
row's checkbox applies its new state to all selected rows in the expanded
tree. Clicking another checkbox affects only that item. Both preserve the
selection. Space activates the selection if any member is inactive and
deactivates it otherwise. A folder also applies its state to every child,
even when collapsed.

Activation lasts for the current project session. If a freeze fails, the
item stays checked. The toolbar and Output report the failure. Live
freezing requires the Linux memory provider.

Drag a selected row to move the group. Drag an unselected row to move
just that item. The selection and Details Viewer stay put while you
drag. Press Escape to cancel.

A blue line with end caps marks an insertion before or after a row.
Drop on a highlighted folder to move items inside it. Drop in the
highlighted space below the last row to place items at the end of the
project root, even when the last row is inside an expanded folder.

Use the wheel while dragging, or hold the pointer just inside the top
or bottom of the list to scroll. Move toward the middle to stop scrolling.

Reordering keeps the same items selected. Moving items to another folder
removes them from the selection and leaves closed folders closed. A move
never overwrites an existing name. If only some items move, the tree
refreshes and shows **Move incomplete**.

With the project tree focused, press **Ctrl+C** or **Ctrl+Insert** to
copy, **Ctrl+X** or **Shift+Delete** to cut, and **Ctrl+V** or
**Shift+Insert** to paste. Choose a destination folder, select a
file to use its parent, or clear the selection to use the project root.
Selecting a folder includes its contents once, even if a child is also
selected. You can paste up to 64 selected files or folders at once.
Cut items and their children appear dimmed until moved. If a move
partially succeeds, you can retry the remaining items. Copies can be
pasted repeatedly. This clipboard belongs to the open project and leaves
the system text clipboard alone.

**Symbol Tree** shows the open project's modules in name order. Choose
**+**, enter a name and set the size in bytes. The default `1000` in
**HEX** is 4096 bytes. Choose the check mark or press Enter in a text
field to save.

Click **HEX**, **DEC** or **BIN** to open the number format menu.
**Interpret as decimal** keeps the digits `1000` and changes the size to
1000 bytes. **Convert to decimal** keeps the size at 4096 bytes and
rewrites the digits as `4096`. The conversion rows show a preview and
appear only when the current number is valid. An explicit `0x` or `0b`
prefix takes precedence over the selected base. The same menu works on
field offsets.

With the format button focused, press Enter to open the menu, Up or Down
to highlight a row and Enter to select it. Escape dismisses the menu.
With the menu closed, Left and Right convert between bases.

Click the arrow or double-click a module to expand it. Do the same
on a field with a saved layout to see its members. For an array of
layouts, expand an index such as `[1]` to see that element's fields.
Nested rows are read-only. Change the layout in **Symbol Layout Editor**.

With a process open on Linux, the tree refreshes visible values every
250 ms. Expand a layout to see its individual fields. For example, a
field saved with hexadecimal formatting can show `BEEF` alongside its
name. Select a row for its value in **Details Viewer**, which follows the
selection even if you scroll it out of the tree. A failed read leaves
the preview blank and shows the locator and status in Details Viewer.
Closing the process clears the sampled values.

The tree previews up to three array elements. To inspect a longer array,
select it and choose **Open in Memory Viewer** on the **Value** row in
**Details Viewer**. You can also focus that row and press Enter. For
example, a `u16[4]` selects all eight bytes, with the cursor on the
first byte. The highlight stops at the end of the page or at 2 MiB,
whichever comes first. If the array starts outside the available pages,
the viewer moves to the nearest available byte. If the module is missing
or no page is available, **Retry** leaves your previous selection intact.

The tree uses saved expressions for offsets, array lengths, previews and
union conditions even when no target is open. For example, if `pair`
evaluates to 2, `cells:Cell[4] display resolver(pair)` shows two elements
and reserves space for all four. Nested array previews show up to 256
elements when their display count is known. A union shows just its active
member when exactly one condition is true and all conditions are known.
Otherwise you can inspect all its members.

Select a module, field or unassigned range to see its type, address,
size and path in **Details Viewer**. For example, `Points[1].y` identifies
the second point's `y` field. An address inside a module is a hexadecimal
byte offset from the start of the module. A **?** means the size is unknown.

Expand **Absolute / Unmapped** at the end of the tree to see standalone
symbols in address order. Select a symbol to see its saved address and
type. Use the pencil to rename it or the trash button to delete it.
The group disappears when you remove its last symbol.

Icons beside field names identify the data type or saved layout.
In a narrow row, the expand button takes the place of the layout icon.
Hover over a name to read the full label and size. Field tips also show
the hexadecimal location. When the pencil and trash buttons disappear,
right-click the row or press Shift+F10 to open its menu.

Choose **Edit Symbol Layout...** to open a saved layout directly from
**Symbol Tree**. For example, if a `Ledger` contains an array of `Cell`
values, the array and its elements open `Cell`. A scalar field in
`Ledger` opens `Ledger`. The command appears only when there is a saved
layout to edit. It brings **Symbol Layout Editor** into view and clears
the list filter if it would hide that layout. Save or cancel a different
draft before switching layouts.

Use the wheel, scrollbar, Page Up or Page Down to scroll a short form.
Tab and Shift+Tab bring the next or previous control into view. In a
narrow **Define Field** form the type selector sits below **Container**.
The check mark and Cancel stay at the top when there is room for an
input below them.

To define a field, click **+** on an unassigned range or double-click
the range. The form shows the module and the starting offset of the
range in hexadecimal. Give the field a name and enter an offset from
that starting point. The default is decimal. Use the base button or enter a
prefix such as `0x10` or `0b100`.

Choose **Value** or a pointer width under **Container**. Hover over
the arrow beside **Type or layout** to read the full declaration, including
any array length. Click the arrow to search built-in types and saved
layouts. The menu can extend across other panes. Built-in types appear
in two columns and saved layouts take a full row. Scroll the menu without
moving the form. Press and release on the same choice to apply it, or
drag away to cancel. Escape closes the menu and retains your search
until you choose a type or start another field.

You can also enter a fixed array such as `u16[3]` directly.
Selecting a different type keeps the array length. Check the module
offset and size in the preview, then press Enter or click the check
mark. The new field stays selected in the tree.

Right-click a module or stored field to rename or delete it, or use the
pencil and trash buttons. F2 also starts a rename. The name is selected
in its row. Type a replacement and press Enter to save it. Escape, Tab
or a click outside the name cancels the edit. Enter with a blank or
unchanged name leaves the project alone.

Removing one field keeps the module size and
the offsets of later fields. Deleting a module also removes its fields
and same-named layout. Edit layout-only fields in **Symbol Layout Editor**.

Menus in **Symbol Tree**, **Symbol Resolvers** and **Symbol Layout Editor**
can extend over neighboring panes. Press and release on the same command
to choose it. Drag off the command before releasing to leave the menu open.

To shrink the stored module, right-click an unassigned range and choose
**Remove Space**, or select it and press Delete. Review the starting
offset and byte count. Later stored fields shift left by that amount.
The **Size** column includes any larger layout or field extent. When
that differs from the stored module size, the toolbar shows the stored
size. Symbol Tree focuses **Cancel** first. **Delete** is on the left.

The **Symbol Resolvers** pane lists the open project's resolvers. **Uses**
counts references in layout field counts and offsets. Hover over the row
to see the full ID and usage count when either one does not fit.

Click **+** to create a resolver. Enter a unique name and choose
**Accept**. The new resolver appears in the list with a literal value
of `0`. Double-click its row or press Enter to edit the expression.

Click the pencil at the right edge of a row or press F2 to rename it.
Right-click the row for **Rename** and **Delete**. You can also select
a row and press Delete. **Rename** enables **Accept** when you enter a
different, unique name. **Delete** shows the ID and how many field
references would become unresolved. It starts with **Cancel** focused.
Press Tab and then Enter to confirm. In a short dock, scroll the message
above the buttons. To cancel a click, drag off the row or button before
release.

In a short dock, **Tree** shows the resolver ID and expression. Select
a row and click **Node** to edit its type and value. Double-clicking a
row or pressing Enter jumps straight to its input or operator. Tab and
Shift+Tab switch views as you move between controls. Hover over the
check mark to read a validation error. Correct an invalid value before
changing nodes, or press Escape to discard the draft.

To build `count * 4`, open the new resolver and select the root node.
Choose **Operation** and then `*`. Select **Left**, choose
**Local Field** and enter `count`. Select **Right** and enter `4`.
Choose the check mark to save. Switching a node's type replaces its
entire branch. Escape discards the draft.

For a field such as `Weather.today`, choose **Relative Symbol** and
enter the dotted name in **Relative Path**. Choose **Global Symbol**
to enter a **Module** and **Path** separately. Tab moves from the
module to the path. You can edit the same fields in **Details Viewer**.

For a **Relative Pointer Chain**, enter links separated by commas in
**Relative Path**. For example, `16, Weather, -4` appears in the tree
as `0x10, Weather, -0x4`. You can also paste `[16,"Weather",-4]`.
Choose **Global Pointer Chain** to specify a **Module** as well.
An empty path starts with `0x0`. Check the tree before saving because
the editor skips invalid entries in a comma-separated list.

**Details Viewer** follows the resolver selection. Select a saved
resolver and edit **Name** to rename it immediately. When a draft is
open, select a node in the tree. Click the **Type** or **Operator**
value to choose a replacement. For a **Type Size** node you
can search the data type list. Double-click **Local Field** or
**Literal Value** to edit it. Changes appear in the tree immediately
and stay in the draft until you save it in Symbol Resolvers.

**Symbol Layout Editor** lists the open project's reusable structs and
unions. Filter by layout ID or field declaration. The Uses column counts
references in symbol claims, module fields and other layouts. Choose
**New layout** to add one, double-click a row to edit it or use the
row pencil or F2 to rename it. Release over the same row or button to
apply the action. Drag away to cancel. In a narrow pane, hover over a
clipped name to read the full name, kind, entry count and usage count.
If the pencil no longer fits, select the layout and press F2.

When a dock is too short to show a full row, use the mouse wheel or
drag the scrollbar to move through the whole form. Tab and Shift+Tab
bring the focused input or row into view. The draft toolbar and the
**Define Field** buttons stay visible when there is room. In a narrow
union editor, the pencil opens **Edit fields** and **…** opens
**Actions**. Hover over a button to see its function.

For example, create a struct named `Point`, set **Size in bytes** to
`8`, replace the first field with `x:f32` and use **+** to add `y:f32`.
Choose the check mark to save. Another layout can now declare a field
such as `position:Point`. A field such as `value:u16 @ +4` leaves the first
four bytes of an otherwise empty struct unassigned. The editor reports
invalid declarations and sizes before saving.

Use **DEC**, **HEX** or **BIN** beside **Size in bytes** to change the
number format. For example, start with `16` in decimal. **Convert to
hexadecimal** shows `10` and keeps the layout at 16 bytes. **Interpret
as hexadecimal** keeps the digits `16` and makes the layout 22 bytes.
An explicit `0x` or `0b` prefix overrides the selected base.

Tab from the size field to its format button. Use Left or Right to
convert, or press Enter to see the choices. Escape closes the menu.
A variant inherits the union size and format. Change the size in the
parent layout. Details Viewer shows the decimal byte count for a valid
hex or binary draft. Saving and reopening the layout returns to decimal.

Open **Struct** and choose **Union** to make the fields share storage.
Use the arrow keys and Enter to choose, or Escape to close the menu.
Each variant starts with the first other struct in the project catalog,
even if a filter hides it. If there is no other struct, each field keeps
its type. The change removes padding, containers, explicit counts and
offsets. It keeps field names, active conditions and display formats.
Choosing **Struct** again keeps the converted fields. Cancel the draft
to discard the edits.

Each field row shows its name, type and hexadecimal byte offset.
For example, the second row in `Point` shows `y`, `f32` and `0x4`.
A question mark means the editor cannot determine the position yet.
Select a field to edit its full declaration. When space is limited,
the editor keeps the name visible first.

For structs with known field sizes and offsets, the draft shows the
fields in byte order. Unused space appears immediately as an
`UNASSIGNED` row. For example, in a 16-byte struct with only
`Peak:u32 @ +4`, the first four bytes and the last eight bytes are
available. Select either range to see its offset and size in Details
Viewer. Double-click the range or press Enter to define a field in it.
Cancel leaves the existing declarations unchanged.

In a layout draft, use **Actions**, right-click a row or press Shift+F10.
**Split Range** divides an unassigned row in half. **Merge with Above**
and **Merge with Below** join adjacent unassigned rows. Double-click an
unassigned row or choose **Define Field** to name a field, set its byte
offset within the range and search built-in types and project layouts.
The form shows the layout ID and where the range starts. For example,
in an eight-byte gap at `Forecast + 0x8`, a four-byte field fits at
offsets 0 through 4. Entering 5 shows the valid offsets and disables
**Create**. If the field is too large even at offset 0, the warning
shows the field width and how many bytes are available.

In a narrow dock **Type** moves below **Container**. Hover over either
selector to see its full value. You can press the label and release over
the arrow to open the menu. Drag off the button before releasing to
cancel. **Kind** and the size format button work the same way.

Open **Type** to search. Built-in types appear in two columns and
saved layouts span both columns below them. Searching for `été` finds
a project layout named `Été`. Use the arrow keys to highlight a type
and Enter to choose it. Escape closes the menu and keeps your search
without changing the field.

Open **Container** to choose **Value** or a pointer width and byte
order. With the menu closed, Left and Right cycle through the choices.
**Create** updates the draft.
For example, placing a `u32` at offset 2 in `unassigned[10]` leaves
two unassigned bytes before the field and four after it.

Click the up or down arrow on a field row to swap it with the next
field or unassigned range in byte order. You can move a row without
selecting it first. In a narrow pane, use **Move field up** or
**Move field down** in the row menu. For example, in a
16-byte struct containing only `Peak:u32 @ +4`, moving up places
`Peak` at byte 0. Moving down from its original position places it
at byte 12. The selection follows the field. In a union, arrows on a
variant move the whole variant. Arrows on an indented row move only
that field or range within its backing struct. Save the layout to keep
your changes.

The field menu can also insert a row below the selection or ask for
confirmation to **Unassign** a field. Unassigning preserves the
occupied space. The trash button beside **+** removes the row and
allows sequential fields to shift. Union entries can be removed as
variants. Escape dismisses a menu or cancels the current form. Save the
layout to write the changes to the project.

Each union variant shows its fields and unused bytes indented underneath.
Use Up and Down to walk the rows. Selecting a row shows its properties
in **Details Viewer**. Double-click or press Enter to edit that field
or define a field in an unused range. Right-click to open its actions.
You can also select the variant and choose **Edit fields**.

A variant that uses a struct opens that struct. A scalar variant starts with an
unassigned range the size of the union. For example, the first variant
of `Report` gets the layout ID `Report.variant_1` if that ID is free.

Use the check mark to apply the fields to the union draft. Escape
returns to the union without applying the current edit. You can reopen
a variant to continue editing. Saving the union writes the variant
layouts it still references. If several variants use the same struct,
editing it changes all uses. Cancelling the union discards pending
variant edits.

Select a layout to see its name, kind and size in **Details Viewer**.
While editing, select a field to inspect its type, container, offset
and size. For example, the second field of `Point` above starts at byte
4 and occupies four bytes. A padding row shows its layout, offset and
length. Dimmed values such as the computed field size are read-only.

Double-click an editable property's name or select its row and press F2 or Enter.
Type the replacement and press Enter or click the check mark to apply
it to the draft. For example, change **Length** on a `tint:u8[4]` field
to `3` to make it `tint:u8[3]`.
The field declaration and its byte size update together. Escape cancels
the current value edit.

Click anywhere in the layout kind, data type, container, pointer size
or display format box to choose a value. Drag away before releasing
to cancel. If only the arrow fits, hover over it to read the value.
You can also select the row and press Shift+F10.
Type or paste part of a name to filter the type list.
The search box supports select all, copy, cut and paste. Choose a
project layout such as `Point` to nest it in the selected field.
The list can extend over neighboring panes to show up to twelve choices.
Use the wheel, drag the scrollbar or press Page Up and Page Down to
browse longer lists. The field stays in place while you scroll. Press
Enter to apply the highlighted choice. With the mouse, press and release
on the same row to apply it, or drag away before releasing to cancel.

Choose **Dynamic Array** or **Dynamic Pointer Array**, then enter a
**Count Resolver**. Save stays disabled until you supply the resolver
or choose another container. Choose **Array** or **Pointer Array** for
an inferred length. Fixed and dynamic arrays can also have a **Display
Count Resolver**. Union variants accept an **Active When Resolver**.
Click a resolver value to search saved resolvers by name.
This also works for a computed **Offset Resolver**. Clear the text to
remove the reference. Choose **Default** to remove an explicit
display format. Use **Save** in Symbol Layout Editor to write the draft
to the project. Select an item in Project Explorer to return to its
properties.

In **Details Viewer**, **Symbol Tree**, **Symbol Layout Editor** and
**Symbol Resolvers**, press Ctrl+Z to undo and Ctrl+Shift+Z or Ctrl+Y to
redo. This restores the selection and text in the current field.
Reopening a field starts a fresh history. Type and resolver search boxes
keep their own history, so undoing a query updates the choices without
applying one.

**Details Viewer** shows the selected item's stored properties. When you
select several items, it shows the fields they share, in the order and
with the values of the first selected row in the tree. A blue border
marks the selected field. The left column shows each property's type.
The divider beside the icons is fixed.

Drag the divider between names and values to resize those columns.
Double-click it to restore automatic widths. With the viewer focused,
Shift+Left and Shift+Right move the divider and Shift+Home resets it.
Narrow columns hide icons to leave room for text. Use the wheel or
scroll bar to browse longer lists.

The **Data Type** box shows the element type, such as `u8` for `u8[4]`.
Click the box in a writable row or press Enter to search
the session's built-in types, plugin types and saved layouts. For example,
type `bool` to show `bool8` and `bool32`. The source label tells you where
each choice comes from. If a layout shares a name with a registered type,
the list shows just the registered type.

Click a result or press Enter to save it to the selected items. Escape
closes the list without saving. Choosing the current type leaves the
declaration unchanged.

Changing the type keeps the first selected item's container and union
condition. For example, choosing `Point` for `u8[4]` saves `Point[4]`.
Other modifiers, including explicit offsets and display formats, reset
when you choose a new type. Press F2 or double-click the property name
to edit the complete declaration.

Use **Container Type** just below **Data Type** to switch between
**Element** and **Array**. Switching to Array starts with one element.
Click **Array Size** or press F2 to change the length. Enter saves the
new declaration to every selected item. For example, a size of 12 on
`u8` saves `u8[12]`. A size of zero becomes one. The format button
lets you view and enter the size in decimal, binary or hexadecimal.
Switching back to Element removes the size. The element type and
union condition come from the first selected item.

Click the format button to preview a field’s saved value, even when
the field is read-only. Numbers offer **BIN**, **DEC** and **HEX**.
Booleans also offer **T/F** for `true` and `false`. The other formats
show `1` or `0` for each Boolean. Left and Right cycle the formats outside
the editor. Shift+F10 opens the menu even during an edit.

For an address or pointer item, changing the **Value** preview format
saves that preference immediately for the selected items. A decimal
preview of `42` displays as `2A` in hexadecimal. The original preview
text stays in the file. Other rows keep their format until you change
the project selection or reload it.

The check mark in the menu shows the current format. Move over a row
to highlight it, then press and release on the same choice to apply it.
Dragging off the row cancels the click. You can also use Up and Down
and press Enter. The list can extend outside Details Viewer when the
pane is small.

On writable fields, **Use saved** reloads the stored value in the chosen
format, replacing any draft. **Read text as** keeps the text and changes
how the editor reads it. For example, if the field displays decimal
`10`, **Use saved hex** shows `A`. **Read text as hex** leaves `10` in
the editor, which will save as decimal 16. Escape closes the menu without
changing the draft. Neither action writes to the file until you save.

Click another writable value once to select its text for replacement. You can
also double-click a property name or select the row and press F2 or
Enter. Type a replacement string, number or Boolean. In **T/F**, enter
`true` or `false` in any letter case, or enter decimal digits. In the other
Boolean formats, enter digits in the selected base. The `0b` and `0x`
prefixes are optional in **BIN** and **HEX**, respectively. Any nonzero
value is true. For example, `2` is true in **DEC** and invalid in **BIN**.

Numbers use the selected base. Hexadecimal and binary show the bits of
floating-point values. For example, enter `3F800000` in HEX to set an f32
to 1.

Click the check mark or press Enter to save. In a narrow column the
format label opens the same menu even when the icon is hidden. If
there's no room for the check mark, use Enter or widen the column.
Invalid input stays in the editor for correction. Press Escape to cancel.

Both viewers show `string_utf8{null_terminated}` up to the first zero
byte. Malformed UTF-8 appears as `�`. Viewing the field and editing
other properties leave its bytes intact. Saving a replacement string
writes exactly the new UTF-8 text, without a terminator or any bytes
that followed it.

For UTF-16, Shift JIS and Windows-1252 fields, both viewers save your
text in the field's original encoding. The editor rejects an edit if
that encoding cannot represent a character or the encoded value would
exceed 4,096 bytes. For example, you can save `€` in Windows-1252,
but `😀` won’t fit that encoding.

For an integer or floating-point array, enter the same number of values
separated by commas or whitespace. For example, enter `1, -2.5, 0` for
three decimal floats. Use decimal for negative integers. The hex and
binary parsers reject values above the signed type’s maximum.

A shared edit applies to all selected files. The property must be
writable and have the same type and numeric element count on each file.
Editing Name changes each display name and renames the files, adding a
suffix to avoid filename collisions. Rename folders one at a time. If
saving fails partway through, files already saved keep their changes.

Boolean arrays and nested properties are read-only in the viewer. Each
Boolean appears separately. For a nested property the desktop shows
commas between fields and braces around deeper groups. Scalar values
inside the group do not appear in this preview. The TUI marks the
property as `<nested>`. Editing a neighboring field preserves the group.
Each item can hold 64 fields in total, counting descendants.

Press Delete in the tree to review up to 64 selected names. Use the wheel,
Up, Down, Home or End to see the full list. **Enter confirms permanent
deletion, including all contents of selected folders.** To cancel, press
Escape or Backspace, or click Cancel. The confirmation stays separate
from the command for deleting a whole project.

To change the saved-project root, place `project_settings.json` beside the executable.
For example, use `{"projects_root":"D:/Projects","project_update_interval_ms":200}`.
By default the desktop looks in the Squalr folder under Documents.
If it cannot locate Documents, it looks in `./Squalr`. A missing folder
gives you an empty list. If a file occupies that path or the folder
cannot be read, check **Output** for the path and the reason. On a
case-insensitive drive, an executable named `squalr` in the working
directory can block `./Squalr`. Set `projects_root` to a separate folder
to resolve the conflict.

The **Output** pane shows the session's most recent 4096 log records.
At startup the desktop and TUI show **Squalr started**, the CPU's
vector width and instruction set, and a random message. These entries
stay in the log when you switch panes or refresh the view.
Long commands and help text can use several records. Output joins those
pieces and wraps the message to fit the pane.
The pane follows new messages while you are at the bottom.
Scroll up with the wheel or drag the scrollbar to read older messages.
Press End with the log focused to follow new arrivals again.

Drag across the log to select text or Shift-click to extend a selection.
Double-click to select a word. Triple-click to select a line, including
text that wraps onto another row. Hold the pointer above or below the log while dragging
to scroll through longer messages. Press **Ctrl+C** (**Command+C** on macOS) to copy
just the selection. Copy preserves original line breaks and skips wraps
introduced by the pane. You can resize the pane without losing your selection.
Right-click in the log and select **Copy** to copy all retained messages,
including those outside the visible area. With the log focused, you can
also press the Menu key and Enter. Copy is disabled when the text is empty.
Both Output menus can extend over neighboring panes. Moving the pointer
highlights available actions without changing the selection. Release on
the command you pressed to run it. Dragging off a command or clicking
a disabled action leaves the menu open. Press Escape or click outside
to dismiss it.

Click the command line at the bottom of **Output** or press Tab from the
log. Try `settings general list`, `plugins list` or `help settings`.
Press Enter to submit. The prompt echoes the command and shows help
and errors in the log. Try `plugins set-enabled --help` for the required
options and flags. As in the Rust desktop, the engine and its views
show command results. Use the Settings pane to check a change.
The Windows prompt runs Settings, Plugins, `registry get-metadata`,
`trackable-tasks list` and `trackable-tasks cancel --task-id <id>`.
Like the pinned Rust command, `trackable-tasks list` returns an empty acknowledgment.

With a process open on Linux, use `scan new` in Output to start fresh.
For example, `scan element-scan -c '==1;decimal;' -d u64` searches for
64-bit unsigned values equal to 1. Submit another comparison to narrow
the results. Use `scan collect-values -d u64` to collect values without
a comparison. The Element Scanner displays the results and keeps your
toolbar inputs.

Use `results query -p 0` to show the first page in the Element Scanner.
`results refresh -r 3 0 3` shows those global indices in that order,
including the repeated row. `results list -p 0` updates the current
table. Use the CLI to print result rows.
On Linux, `results freeze -f -s 0 3` freezes two rows. Omit `-f` to thaw
them. Use `results set-property -f value -s 0 3 -v '77;decimal;'` to
change their values. Both edits require a target memory provider.

Use `results delete -s 0` to remove the result with global index zero.
Supply more indices after `-s` or repeat `--scan-result-refs` to delete
rows from several pages in one command. A duplicate or stale index adds
to the request count without removing another row.
Indices refer to the snapshot across all pages and types. Deleting a row
reloads the scanner page and clears its selection. `scan reset` clears
the result table and freeze list while keeping your search input and
column widths. Output also accepts `pointer-scan summary`,
`pointer-scan expand -i 1` and `pointer-scan reset` for stored sessions.

On Windows and Linux, use `process list -n 'example' -l 5` to count up
to five matching processes without changing the Process Selector. Use
`process open -p <pid>` for a specific process or `process open -n 'example'`
for the first matching name. Add `-m` to match case. The shortcut above
the panes shows the process that actually opened. A failed open leaves
your current selection in place. Use `process close` to detach.

Enter `project list` to print the saved names in Project Explorer order.
For example, `project create -n 'Inbox Ω'` creates a project without
opening it. Use `project open -n 'Inbox Ω'` to open it and `project close`
to return to the list. Both create and open accept `-p` for a directory
path. Use `project open -b` to choose a directory in the folder picker.
Cancelling the dialog keeps the current project open. Wait for the
`Opened project.` message in Output before making changes. While a
project loads, Output accepts another open, a close or a project listing
and rejects other project commands. Use `project save` to write pending
changes, including plugin settings changed with commands.

Use `project rename -p 'Projects/Inbox Ω' -n 'Archive Ω'` with the
current folder path and a new name. This moves the project within its
parent directory. If the project was open, Explorer hides its old tree
and loads the renamed folder in the background. Output reports when
the project reopens. If the reload fails, the folder keeps the new name
and the project closes.

**Submitting `project delete` in Output immediately deletes the project
folder and its contents without confirmation.** Supply the project name
with `-n` or the folder path with `-p`. A path takes precedence. Only a
closed project directly under the configured projects folder can be
deleted. The Delete button in Project Explorer still asks for confirmation.

Use `project-items list` or `pi list` in Output to show the open project's
item count and each item's display name, type and stored path. The list
includes the project root and the contents of collapsed folders. Listing
keeps the current selection and expansion state in Project Explorer.

To activate an item, copy its stored path from `pi list` and submit
`pi activate -p '<stored path>' -a`. Omit `-a` to deactivate it.
Selecting a folder also affects its descendants. Activation is temporary.
Check Output for freeze failures even when the item changed state.

For a direct address item, `pi write-value -p Team/Score.json -v '77;decimal;'`
writes the typed value at the item's address. The path is relative to
`project_items`. Live writes and freezes require a connected memory
provider, currently available on Linux. Named fields in custom layouts
and indirect targets are pending.

With a scan and project open, use `pi add -s 0 5` in Output to save two
scan results at the project root. To choose an existing folder, use
`project-items add -s 0 5 --target-directory-path=project_items/Team`.
If the target names an existing item file, the new items go in that
file's folder. The numbers are global result indices. Filtering the table
or switching pages leaves those indices unchanged. The CLI and Output
accept batches larger than a scanner page. Output keeps the current
scanner and Explorer selections. The project store still limits the
number of items and the length of resolved file paths.

With a project open, enter
`project-items create -p project_items/Teams -n Work --is-directory`
to create the Work folder and its parent. Then enter
`project-items create -p project_items/Teams/Work -n 'Points ++'`.
Explorer selects the new item and displays its full name. The file is
`Points.json`. Repeating the command creates `Points_1.json` and keeps
the first file.

Use `pi update-details -p project_items/Teams/Work/Points.json --property description -v 'Spring; fruit Ω;string;'`
to save `Spring; fruit Ω` as the description. The last two semicolons
separate the value from its format and container. Omit `-v` to store
empty text. The command writes UTF-8 text even if the existing property
is read-only. **Replacing a group removes all its children.** Use Struct
Viewer for edits that keep a scalar's existing type.

For an address item, edit **Module** in **Details Viewer** or run
`pi update-details -p project_items/Teams/Work/Points.json --property module -v 'weather;string;'`.
The viewer reads the name from the saved target. Saving updates both
copies of the name and retains the links and pointer size. Omit `-v`
to clear the module. Each selected item keeps its own links.

For address items, **Pointer Size** and **Offsets** appear at the end
of Details Viewer. Choose a size from the list. Click the pencil beside
Offsets or select the row and press Enter to edit individual links.
Use Up and Down to switch rows. **+** or Insert appends a zero, and
**−** or Ctrl+Delete removes a row while keeping at least one link.
The format button interprets the current digits or converts their value
to binary, decimal, hexadecimal or address notation.

**Accept** or Enter saves all rows together. **Cancel** or Escape
discards the draft. As in Rust, every row must be numeric to accept.
To keep or enter symbolic links, select Offsets and press F2 to edit
the whole list. The CLI and desktop Output use the same list syntax.

```text
pi update-details -p project_items/Teams/Work/Points.json --address-target-property pointer_size -v 32be;string;
pi update-details -p project_items/Teams/Work/Points.json --address-target-property pointer_offsets -v 0x10,Today,-4;string;
```

Size choices are `24be`, `24`, `32be`, `32`, `64be` and `64`. The `be`
suffix selects big-endian order. Changing size preserves the links.
Whole-list edits replace all links, including the root. Enter
comma-separated numbers and symbol names or a JSON array such as
`[16,"Today",-4]`. Invalid comma-separated entries are skipped.
The edit needs at least one valid link and room for the entire target.
Use `--property` for a stored field with the same name.

For an address or pointer item, use
`pi update-details -p project_items/Teams/Work/Points.json --property freeze_display_format -v 'hex;string;'`
to save `hexadecimal`. The other short forms are `bool`, `bin` and `dec`.
Format names are case-sensitive. An invalid or empty format leaves the
preference unchanged. Other item types store the literal text. Details
Viewer applies the saved preference when the item has a numeric or
Boolean preview it can decode using the declared data type.

An item at the 64-field limit still accepts replacements. Removing or
replacing a group frees its child slots immediately. Adding a property
to a full item reports an error. If the item has no `name` field and no
room for one, renaming it leaves the file in place.

Repeat `-p` for up to 64 paths. Output skips folders and missing items.
Setting `--property name` also renames the file. Explorer follows the
selection even when a filename needs a numeric suffix. Each file saves
independently, so a failed batch can include successful edits. Output
supports stored properties, address module names, pointer sizes and
offsets. Computed fields require separate editors.

Use `project-items duplicate -p project_items/Teams -t project_items/Archive`
to copy the Teams folder into Archive. Missing target folders are created
automatically. The copy includes empty folders and attachments. Existing
names get a numeric suffix, so running the command again creates
`Archive/Teams_1`. Repeat `-p` to copy several items in one command.
If a source is missing, Output reports the incomplete batch and keeps
the successful copies.

Use `project-items rename -p 'project_items/New Folder' -n Team` to rename
a folder or `project-items rename -p project_items/Score.json -n Points`
to rename a file. Use the path from the project folder or the full path
as stored in the open project. Explorer expands the parents and selects
the renamed item even if the old row was hidden.

Use `pi promote-symbol -p project_items/Points.json` to promote a direct
address from Output. Repeat `-p` for additional paths. A matching location,
name and type reuse the saved symbol and preserve its metadata. Output
leaves conflicts unchanged unless you pass
`--overwrite-conflicting-symbols`.

Use `pi strip-symbol -p project_items/Points.json` to replace the item's
symbol references with numeric offsets. Repeat `-p` for up to 64 paths.
The command saves changed items immediately. If all targets are already
numeric or have unresolved symbols, Output reports that nothing changed.

Use `project-items move -p project_items/Points.json -t project_items/Team`
to move an item. The command creates missing target folders under
`project_items`. To put Team before Inbox, enter
`project-items reorder -p project_items/Team -p project_items/Inbox`.
Repeat `-p` for up to 64 paths per command.

**Submitting `project-items delete` in Output immediately removes the
specified files and folders, including their contents.** Supply each
path with `-p`. The command never falls back to the selected row. A batch
can succeed for some paths and fail for others. Check Explorer and the
Output log before retrying.

With a project open, enter `project export` to write the project and its
items to `export/<project name>.json` inside the project folder. On the
Windows desktop, `project export --open-export-folder` also asks Explorer
to show the folder after a successful write.

Use `project-symbols list` or `ps list` to see the open project's catalog.
Output lists each module with its fields, followed by layouts, resolvers
and standalone symbols. A symbol row includes the key to use for edits.
For example, try these commands in a new project.

```text
ps create-module --module weather --size 128
ps create --module weather --offset 20 --name Today --type u8
ps list
ps update --key module:weather:14 --name Tomorrow --type u32
ps rename-module --module weather --new-name calendar
ps rename --key module:calendar:14 --name 'High Ω'
```

The offset in a key is hexadecimal. The decimal offset 20 above appears
as `14`. Renaming the module changes the key. For a custom type, enter
`ps upsert-layout --id Forecast --field day:u8 --field high:u32`.
Use `ps upsert-resolver --help` for resolver definitions. The CLI and
Output accept `--definition-json` values longer than 16 KiB and preserve
whitespace inside quotes. Resolver IDs still have a 256-byte limit.
An invalid definition reports its line and byte column. For example,
`{}` is missing `root_node` at line 1, column 2. Successful edits save
the catalog to `project.json` and update the session registry.

**Catalog deletions run immediately.** Use `ps delete` with a key or
module, `ps delete-layout` with a type ID or `ps delete-resolver` with
a resolver ID.

Click to place the caret, drag or Shift-click to select text, or
double-click a word. Triple-click to select the whole command.
To select more than fits on screen, hold the pointer
past either end of the input while dragging. The text scrolls until you
move back inside, release the button or reach the end of the text.
Right-click the input for **Cut**, **Copy** and **Paste**. Cut and Copy
require a selection. Paste replaces selected text or inserts at the
caret. Line breaks become spaces. Press Enter to run the edited command.

On Windows and Linux, use Ctrl+Left and Ctrl+Right to move by word.
Hold Shift to extend the selection. Ctrl+Backspace and Ctrl+Delete remove
the previous or next word.

On all platforms, Ctrl+W deletes the previous word and Ctrl+H removes
one character. Ctrl+U clears back to the start of the line and Ctrl+K
clears to the end.

Press Ctrl+Z to undo an edit. Ctrl+Y and Ctrl+Shift+Z redo it. A pause
of one second separates groups of changes. Undo restores the text, caret
and selection. It leaves previously submitted commands in the Up and
Down history and never runs a command.

Select the **Plugins** tab in the lower group. If it is hidden, bring it
back with **Windows → Plugins**. Scroll
with the mouse wheel, drag the scrollbar or click its track. Click a row
to inspect the plugin and its checkbox to toggle enablement. Use the
up and down arrows or right-click a row to move it one position.
Release over the same control to apply the change. Drag off and release
to cancel. The priority menu can extend over a neighboring pane. Click
outside it to dismiss it. Hover over the checkbox, priority arrows or
refresh button for help.

In a narrow pane the selected plugin's details wrap onto extra lines.
Scroll over the details or drag their scrollbar to read the full
description, status and plugin ID. The list keeps its place. Selecting
another plugin starts at the top of its details.

The activation label reflects the selected process. **Available** means
the plugin supports this process. **Activating** means the engine has
selected the package. **Activated** requires a matching active instance.
With no process selected, the labels return to **Idle**.

The list updates when you switch processes or change plugins through
Output. The refresh icon reads the list from the engine. Without an open project
the toolbar warns that changes last only for the session. Open a project
to save changes to plugin enablement and priority automatically.

Select **Settings** in the upper middle group. **Memory** opens first.
The category tabs stay at the top as you scroll through groups of related
controls. Press and release on the same tab to switch categories. Drag off
the tab before releasing to keep your current settings and scroll position.
Click a checkbox or its label to toggle a filter or choose between
all memory and user-mode memory. Drag off the row before releasing
to cancel. **General** controls the engine request
delay. **Scan** controls page size, read intervals, project file watching,
page source, alignment, threading and debug validation. Click or drag a
slider to change its value. Scroll with the wheel or the scrollbar.

In a small dock, hover over a shortened setting name or dropdown value
to read it in full. The page source and alignment menus can extend over
the next pane. Press and release on the same option to apply it, or use
the arrow keys and Enter. Dragging off an option leaves the menu open
and keeps the keyboard choice. Press Esc or click outside the menu to
close it without changing a setting.

**Layout → Reset Layout** restores the default splits and tabs while preserving the
engine session.

In an active project name, property, symbol editor or picker search box,
click to place the caret, drag to select text, or Shift-click to extend
the selection. Hold the pointer beyond either edge to keep scrolling
through a long name or query without moving the mouse.
Double-click to select a word or triple-click to select the whole field.
In a multiline editor, triple-clicking selects a line even if it wraps.

Press Tab or Shift+Tab to move the blue focus outline. The four menu
headings come first, followed by the process selector and then the
visible panes from top to bottom and left to right.
Enter and Space activate the focused control. Down also opens a focused
menu. With a menu open, move the pointer across the toolbar or press
Left and Right to switch menus. Moving over a row leaves the keyboard
choice unchanged. Esc dismisses the menu without running an action.

To rearrange the workspace, Tab to a pane title. The blue footer shows
the shortcuts. Use Command in place of Ctrl on macOS.

- **Ctrl+arrow** moves the active tab into the pane across that edge.
- **Ctrl+Shift+arrow** splits the active tab into a new pane on that side.
  At least one visible tab must stay in the original pane.
- **Shift+arrow** moves a divider in the direction of the arrow. Left and
  Right move the right divider, or the left divider at the window edge.
  Up and Down do the same for the bottom or top divider.

Press Enter to restore a maximized pane before rearranging it.

| Focus | Keyboard controls |
| --- | --- |
| Windows menu | Up and Down move through the panes in menu order. Home and End jump to the first and last panes. Enter toggles visibility. |
| Pane title | Left and Right switch tabs. Home and End jump to the first and last visible tabs. Enter maximizes or restores. Delete hides the current tab. |
| Symbol Tree | Up and Down select rows. Right expands a row or enters it. Left collapses an open row or selects its parent. Enter toggles expansion or defines a field in an unassigned range. Tab moves between form controls. Down opens the number format, container or type menu. Type to filter types, use the arrows to select and press Enter to apply. Escape dismisses the menu. F2 renames a module, stored field or standalone symbol. Delete asks for confirmation. Menu or Shift+F10 opens row actions. Escape cancels. |
| Symbol Resolvers | Up and Down select a resolver or expression node. Enter opens the selection. F2 opens Rename. Enter accepts a valid name. Delete asks for confirmation with Cancel focused. Menu or Shift+F10 opens the row actions. Tab moves between controls. Left and Right change node type. Arrows select an operator. Enter in a text field saves the draft. Escape cancels. |
| Symbol Layout Editor | Up and Down select a row. Enter edits the selected layout, F2 renames it and Delete asks for confirmation with Cancel selected. Tab moves between controls. On Kind or the size format button, Enter opens the menu. Use Up and Down to highlight a choice, Enter to apply it or Escape to dismiss the menu. Enter in a draft text field saves and Escape discards the draft. |
| Details Viewer | Tab enters a populated viewer. Up and Down select a field. Home and End jump to the first and last fields. Page Up and Page Down move by a pane. Left and Right cycle numeric and Boolean formats. Shift+Left and Shift+Right resize columns. Shift+Home restores automatic widths. Menu or Shift+F10 opens choices or previews. Enter on Data Type or Container Type opens the picker. F2 edits the full value. Symbol Tree details are read-only. Enter on an array's Value button opens Memory Viewer. Escape cancels. Enter applies layout and expression edits to their drafts or saves project properties across the selected files. |
| Process Selector | F5 refreshes the list. Tab between Refresh and Windowed, then press Enter or Space to activate. Up and Down scroll a row. Page Up and Page Down scroll a pane. Home and End jump to either end. |
| Select a process | Tab past Help and press Down, Enter or Space to open the windowed list. Use the arrows, Page Up, Page Down, Home or End to choose an entry. Enter or Space confirms, F5 refreshes and Escape closes the list. |
| Project Explorer | Up and Down select a row. Home and End jump to either end. Page Up and Page Down move by a pane. In the tree, hold Shift with these keys to extend a range. Ctrl+A (Command+A on macOS) selects all visible rows. Space toggles activation and Enter expands or collapses a folder. Shift+Tab moves focus to Close. In the project list, F5 refreshes and Enter opens the selection. F2 starts a rename, Enter saves and Escape cancels. |
| Element Scanner | Tab and Shift+Tab move between controls. Enter or Down opens the type, mode, format or comparison menu. Use the arrows to move, Enter or Space to select, and Escape to close. Left and Right also change a closed mode or format field. Ctrl+A, Ctrl+X, Ctrl+C and Ctrl+V work in value fields. |
| Output log | Up and Down scroll by a line. Page Up and Page Down scroll by a pane. Home and End go to the oldest and newest messages. Ctrl+C copies selected text. Menu then Enter copies all retained messages. |
| Output command line | Enter submits. Up and Down recall up to 128 commands. Left, Right, Home and End move the caret. Hold Shift to select or use Ctrl+A to select all. Backspace and Delete remove text. Ctrl+X, Ctrl+C and Ctrl+V cut, copy and paste. Menu or Shift+F10 opens the input menu. |
| Settings | Left and Right switch categories or adjust a control. Tab skips headings and disabled options. F5 reloads values. |
| Slider | Left and Right change by one. Page Up and Page Down change by ten. Home and End go to the limits. |
| Dropdown | Press Enter to open the list, move with the arrows, then Enter to commit or Esc to cancel. |
| Plugin list | Up, Down, Home and End select a plugin. Page Up and Page Down scroll its details. Space toggles it. Left raises its priority and Right lowers it. The Menu key opens the priority menu. F5 refreshes the list. |

Run `omega build --compare-tests squalr/build.omg` to check the layout,
keyboard navigation, scrolling, label conversion, DPI scaling and hit areas.
The Windows check also samples the Settings check mark, slider and menu
when the dock is too short to fit all the options. Build it with
`omega build --profile desktop_check --build-dir build/desktop-check squalr/build.omg` and run
`build/desktop-check/squalr.exe`. Exit code 0 confirms the split preview,
tab insertion marker, maximize and restore buttons, and checkbox rendering
and engine readback after moving Settings. It checks that an invalid scanner
value keeps its red underline inside the focus outline and that Backspace
clears the warning. It also samples the warning after editing and
correcting a two-line ARM instruction draft. The check sends settings
commands outside the pane, verifies that two views refresh independently,
compares text widths and pixels against a UTF-16 reference and measures
a long label. It sends keyboard actions through the standalone engine,
checks the focus outline and verifies plugin selection after reordering.
It scrolls the selected plugin's details in a narrow pane and checks
that widening the pane brings the whole description back into view.
It also submits a 623-byte priority command through Output and checks
that the engine moves the requested plugin first and resets to defaults.
It also checks that local and forwarded log messages share the last
4096 entries in order and that filtered messages take no space. The
offscreen check reads back the newest error message's color and checks
scrolling across eviction, resuming at the bottom and clearing the log.
It verifies the complete UTF-8 log and private UTF-8 paste samples,
including an emoji after a CRLF pair that spans two pages. A cut with
no window owner checks that publication fails without
opening the clipboard or deleting the selected text. The prompt check
submits a settings change, recalls it, rejects an invalid value and
checks the text and severity of help and errors. It copies long help and
an unknown command with an emoji across a record boundary. It also grows
the input buffer and selects the final argument of a recalled command
longer than 4096 bytes. A private UTF-8 buffer exercises paste
over a selection that needs a larger allocation. The check grows the undo
buffer too, then verifies that undo restores the selected text and redo
restores the paste.

To exercise the GUI folder picker separately on Linux or macOS, run

```sh
omega build --target linux_x86_64 --profile desktop_folders --build-dir build/folders squalr/build.omg
build/folders/squalr
```

Use a desktop session with Zenity or KDialog on Linux. On macOS, use
`macos_arm64` or `macos_x86_64` and run
`build/folders/squalr.app/Contents/MacOS/squalr` from a terminal.
The check prints the selected folder and exits with 0. It exits with 2
on cancellation and 77 when the picker fails or the path does not fit.
It leaves the project and settings untouched. The interactive desktop
currently runs on Windows and Linux.

To check the desktop Process Selector on Windows or Linux, run
`omega build --profile desktop_process_check --build-dir build/desktop-process squalr/build.omg` and then
`build/desktop-process/squalr.exe` on Windows or `build/desktop-process/squalr`
on Linux. The check starts with a single slot,
grows the list and looks up its own executable. It samples row colors on
hover, press, drag outside, refresh and release. It samples two frames of
the loading indicator, checks mouse and keyboard input during refresh
and verifies that cached shortcut rows stay usable. It also checks the
Windowed filter, icon batching and retries. It changes the requested list before
collecting the background reply, checks that icons appear only after the
worker joins and rejects a late icon for a reopened selection. It also
checks shutdown with a job in flight. On both platforms it opens its own
entry, selects it again and detaches. It checks the pane and engine agree.
It checks the pressed tint on both Detach and the process rows, including
scrolling another row into the pressed position.
To verify a real icon, pass the PID of a running application with an icon.
Run `build/desktop-process/squalr.exe $PID` in PowerShell. On Linux, run
`htop` in another terminal with its desktop entry and icon installed, then
run `build/desktop-process/squalr "$(pgrep -n -x htop)"`.
The check scrolls to that row and samples its icon in the pane, the
popup and the closed field. It also checks that the selected icon
survives list refresh and clears on detach. The icon drawing check
uses the specified PID independently of the self-selection check.
Exit code 1 indicates an allocation failure, 2 a missing executable, 3 a
drawing failure, 4 a failed filtered query, 5 an invalid windowed row,
6 an incorrect response to selection, 7 a batching or retry failure,
8 a bad PID or icon failure, 9 stale cache entries after refresh,
10 incorrect shortcut row feedback, 11 a missing-icon fallback failure,
12 a shortcut refresh that failed or disturbed the full list,
13 a background list, icon or shutdown failure, 14 incorrect loading
behavior in the pane, 15 incorrect loading behavior in the shortcut and
16 incorrect hover or press feedback on Refresh or Windowed.

Run the desktop project list check from the repository root.

```sh
omega build --profile desktop_project_list_check --build-dir build/desktop-project-list squalr/build.omg
build/desktop-project-list/squalr
```

On Windows run `build/desktop-project-list/squalr.exe`. The check uses
the two valid projects in `squalr/tests/fixtures/project_selector`.
It replaces a failing request before the result is collected, checks
that Output waits for the accepted list, then types a new name while
the worker grows a one-row buffer. It opens Café Ω by name after a
list refresh and checks the nested item and folder watcher. It also
checks that a failed open preserves the current tree and closes during
another open. While a folder selection is loading, it navigates the rows
with Home and the arrow keys, ignores a repeated Enter and verifies that
a fresh Enter opens the selected project instead. It exits during a read.

To check reloads after a rename, build with
`omega build --profile desktop_project_reload_check --build-dir build/desktop-project-reload squalr/build.omg`.
Run the executable in a fresh scratch directory. Copy
`squalr/tests/fixtures/project_selector/Café Ω` to
`project_reload_check/Source` under that directory and put
`{"projects_root":"./project_reload_check","project_update_interval_ms":200}`
in `project_settings.json` beside `project_reload_check`. The check moves
the copy several times. It verifies that the worker reopens the nested
tree under the new name, that Close cancels a pending reload and that
moving the folder again before the read leaves the project closed.
Exit codes 20–22 cover setup and reopening, 23 covers cancellation and
24–25 cover the missing folder. A passing run leaves the copy in
`project_reload_check/Elsewhere`.

To check the Windows project reader, run
`omega build --profile desktop_project_check --build-dir build/desktop-project squalr/build.omg` and then
`build/desktop-project/squalr.exe` from the repository root. The check reads
`squalr/tests/fixtures/project_selector`. It verifies Unicode folder names,
skipping missing and invalid metadata, selection across changes to the
list and refreshing against a missing directory. It uses the fixture paths
to exercise a 301-row list. It checks the final row’s selection border,
hover tint, folder and pencil. It verifies that the pencil’s click target
ends before the scrollbar gap and keeps the selection after a change
in position. Exit code 1 indicates a storage issue and 2–6 identify
fixture loading or navigation failures. Code 7 means the reader failed
to reject a regular file or clear the error on a subsequent missing folder.
Codes 10–16 identify long-list failures and 20–24 identify rename
validation failures. Codes 30–34 cover opening, navigating and closing
the tree. Codes 40–53 cover Details Viewer and 59–73 cover the tree
renderer and its menus.
The Inventory project in `squalr/tests/fixtures/project_previews` checks
type icons, pointer paths, the path tooltip in a narrow pane, saved
values and missing text. It double-clicks one pixel on either side of
the name and value boundary to check that only the name opens the editor.
It checks that an offscreen duplicate disables **Save**, that a narrow
pane shows the validation tooltip and that a unique name enables **Save**.
It rejects a broken item, opens a nested project, checks expand,
collapse and close, and
reads back the expansion arrow, folder, file, selection, inline rename, Add menu,
empty-space menu and Close button pixels from the software renderer.
It checks the Details Viewer icon column, both dividers, row hover and
selection border, label, value, read-only previews, commit tooltip and
the numeric and Boolean format menus. It also checks
the text border, format label and check mark in a 220-pixel pane.
It verifies the nested preview and confirms that a nested field refuses
an edit. It rejects a stale
project path, resolves a Unicode project folder through the
Windows Shell, checks cancellation and malformed paths, then opens and
closes the project with no saved rows. No dialog appears during the check.

To exercise Windows project edits, build with
`omega build --profile desktop_project_edit_check --build-dir build/desktop-project-edit squalr/build.omg`.
Run the executable in a fresh scratch directory with a short absolute
path so Windows can create the long fixture's project directory.
The scratch directory should contain only `project_settings.json` with
`{"projects_root":"./project_edit_check","project_update_interval_ms":200}`.
To exercise the multi-page settings reader, add 8800 spaces before
the opening brace. The same project edits should pass.
The check requires that root. It lists the empty directory, creates
a project at the root and opens it with no arguments. In the layout
editor it rejects an undersized struct, interprets `A` as hex, and
checks that Details Viewer shows 10 bytes. It checks the leading and
trailing gaps, then scrolls the same draft in a 120-point dock. It checks
that the toolbar, Type button and Cancel button paint inside the dock.
It chooses `i8` from the popup, cancels the field definition and saves
the original offset.
It reopens the layout, checks the padding and field filter, increases
the size, defines a field in the new space and verifies it after another
project reload. It chooses **Union** from the layout menu and checks
that both variants start with the saved struct. It then checks the
indented rows and the inherited hex size before and after cancelling
a scalar variant edit. It moves a field in
one variant, renames the same field through a second variant and checks
both changes after reopening.
It rejects a duplicate ID and confirms deletion. It also uses the
compact resolver editor to create a resolver, reopen the initial zero
and build a multiplication expression. It checks the selected operator
and row pixels, reopens the project, renames the resolver, verifies the
operator and right operand again, then replaces both operands with
pointer chains. It reopens the project to check the links and global
module before deleting the resolver. In a 180 × 112
Symbol Tree it converts the module size from hex to decimal, saves
and renames the module, and checks the offset warning for a four-byte
field at byte 4093. It corrects the offset, selects an `i8` field
from the type menu and renames the field to `Ωx` in its row.
It reopens the project and checks both names, the 4096-byte size, field type,
icon, row labels and tooltip before deleting the module. It reopens a
layout with two arrays of unions and checks the next field's offset.
It checks the icons and expand button in a 600 × 360 tree. From a maximized
Symbol Tree it opens the hidden layout editor, checks the selected layout
for a claim, scalar field, array, element and nested union field, and
verifies that a pending edit survives a request for another layout.
It then changes a resolver to test ambiguous and unknown conditions. It also edits a module
and a standalone symbol, adds a layout and a resolver with a definition
longer than 32 KiB, then forces a module rename to fail on disk. It checks
the original name, layout order and registry generation before retrying
and reopening the project to verify the saved catalog. It removes those
entries and checks the empty catalog after another reopen. It uses the
Explorer menu and Output to promote direct addresses, cancel and confirm
a conflict, and strip a name back to its numeric offset. It checks the
source path and type on disk, a 512-byte UTF-8 metadata value on reuse,
and a name collision inside the second element of an array. It uses the
Details Viewer type and container pickers on two items, checks invalid
and zero sizes, then enters a hexadecimal length. It reopens both items
and checks their array length and union condition. It sets and clears
properties, grows a file past 64 KiB, checks that selection follows a
batch rename with colliding filenames and forces a failed save. It
reopens the files to verify the text and the previous value of the
failed edit. It then creates two child projects and rejects invalid and
duplicate names. With the first project selected, it opens the second
project’s editor and checks the delete prompt and cancel actions. It
verifies the disabled and enabled Save colors before renaming the project
to `Café Ω`. The second create deliberately runs out
of row space. The check verifies that rereading the directory selects
the new project for editing and leaves exactly two children.
It checks a mixed-case duplicate through **Save**, submits a case-only
edit through Enter and verifies that the original spelling remains.
It verifies Unicode paste and rejects an oversized paste using private
UTF-8 buffers. It opens the empty project, creates a folder and two children,
then reopens it to verify the names and order. It submits `project export`
through Output, reads the JSON back and checks the Explorer path for
the optional folder request without opening a window. It tests inline rename,
including invalid names, selection, cancellation, expanded folders and
a file missing its name property. It rejects a stale selection and
checks colliding file names after reopening. It exercises both format
actions on a shared Boolean, rejects `2` in binary and verifies that
saving `0x00` in hex changes both files. It checks that a failed numeric
save keeps the draft for correction. It also types floating-point
bits before switching to hexadecimal. It checks that a shared edit
refuses different array lengths and that entering one value for six
leaves both files intact. It opens a shared null-terminated string with
one click, replaces malformed UTF-8 and saves with the check mark.
It also saves an emoji in a UTF-16 caption. After reopening,
it checks the saved bytes for both strings and for the big-endian
integers and floats in both files.
It also checks sibling reordering,
nested and root drops, insertion across folders, moving a selection and
refusing a name collision. It scrolls the item deletion list in a short
pane, checks the path tooltip, scrollbar and buttons after resizing,
and cancels. It verifies that a collapsed pane cannot submit a deletion,
then deletes two sibling folders including selected descendants.
It reopens the project to verify the remaining folder and its saved order,
then checks partial deletion when one name disappears during confirmation.
It checks Cancel before confirming deletion of the renamed project.
The first project must remain. The check exercises Output creation,
listing, opening by name and path, folder selection, cancellation and
closing. It renames a closed project and an open project through Output,
checks the new tree and watch path, and verifies cleanup if reopening
fails. It tests deletion by name and path, including rejection of the
open project and the projects folder itself.
It creates nested folders and two items whose names produce the same
filename. It checks the selected row, lists the names, types and stored
paths through Output, then reopens the project to verify the list and
saved order.
It reserves the temporary files in turn to check that an item stays visible
if the order cannot be saved and that a failed file write adds no row.
It duplicates a folder into itself, checks the empty child and attachment,
and verifies that two copies of the same file survive a missing source
in the batch. It checks the saved order after reopening.
It exercises the item clipboard across a folder rename, repeated paste,
root moves, a name collision, deletion and switching projects.
It creates folders and addresses through the menus, pastes at the root
with a nested file selected and reopens the project to verify the order.
The row menu check copies a file under a new name, reorders siblings,
combines a move with a reorder, confirms a single deletion outside the
selection and checks the saved order after reopening.
It renames a hidden folder, its parent and a nested JSON file from Output
and reopens the project to verify the paths in the saved order.
It also moves items into new nested folders, reorders siblings, checks
partial changes and deletes files and folders through Output. It checks
the path and batch size limits without executing oversized commands.
It verifies that a failed open preserves the open project and
that a submitted command runs only once. It saves plugin enablement
and order through Output and the Plugins pane, resets the registry,
then reopens the project to verify the stored settings. It checks that
restoring defaults removes the overrides. It also creates a nested project
with a 498-byte UTF-8 path. It rejects a longer create and rename, then
loads the original path with and without a final backslash and checks
the full 512-byte item directory path.

For a Windows DPI check, build with
`omega build --profile desktop_dpi_check --build-dir build/desktop-dpi squalr/build.omg` and run
`build/desktop-dpi/squalr.exe`. The check creates a hidden window on
the current monitor, verifies the title and visibility, then draws offscreen
at 100%, 125%, 150%, 175% and 200%. It also checks 90% and 110% zoom in
one fixed client size and renders full frames at 20% and 500%.
Exit code 0 confirms window sizing,
scaled text, pixel coverage and clicks on the rendered checkbox. The check
exercises capture loss, cancellation and shutdown. It posts Unicode characters
and two F2 presses to the hidden window. It peeks at the first key
without removing it. The frame timer must wake early and leave both
presses for dispatch. Only the first requests a rename.
It checks a modified double-click outside the
client, a two-button drag, releasing only the left button, a half-step
wheel movement and the Win32 button sequence for a triple click.
At each scale it checks caret placement, reverse selection, word and
line selection, and horizontal scrolling.

To check drawing during a resize, build with
`omega build --profile desktop_resize_check --build-dir build/desktop-resize squalr/build.omg`.
Run `squalr.exe` on Windows, `squalr` on Linux or
`squalr.app/Contents/MacOS/squalr` on macOS inside that directory.
The check first compares a Project Explorer row with separately drawn
name, Unicode path and value text at 100%, 125%, 150% and 200% scale.
It checks the name's click boundary against the measured value width.
It then paints 384 frames of the default workspace with 512 short
messages in Output. It grows and shrinks the window by a point per frame
at 100%, 150% and 200% scale. It checks
the fixed logo and moving close button each time. Timing this offscreen
check includes layout and drawing. It excludes window events, presentation
and the time a compositor takes to display a frame.

For a restart check on Windows, Linux or macOS, build with
`omega build --profile desktop_layout_check --build-dir build/desktop-layout squalr/build.omg`. Run the
program twice from a fresh, writable build directory. On macOS the
executable is `squalr.app/Contents/MacOS/squalr` inside the build directory.
Linux and macOS use the renderer's Cairo and PangoCairo libraries.
The check saves `docking_settings.test.json` beside
the executable. The first run moves Settings,
resizes the split to 72/28, hides Project Explorer, maximizes Plugins and
checks that a failed save can be retried, then saves and reloads the file.
The next run restores the split layout and reads Settings and Plugins
from the engine.

The check also creates `docking_settings.partial.test.json` with just
Project Explorer and Output. It opens Plugins beside Output and saves
the layout. After a restart the split should still be 37/63, with
Project Explorer and Plugins active and the other Output tabs hidden.
Both runs should exit with code 0. On Windows, rebuild
without the profile to open the GUI.

The Windows desktop requests a 1280 × 840 client with a 512 × 256
minimum in logical pixels, subject to the monitor's available space.
The window follows the monitor's scale and draws into a 32-bit software
bitmap at the client's physical resolution with Win32 GDI. Tabs use
the measured title widths and wrap into rows when needed. Short panes
compress the rows to keep controls visible. Windows measures and draws
UTF-8 labels through `DrawTextW`. Glyph coverage depends on the installed
fonts.
The desktop currently implements the process list, project selector and tree,
Element Scanner, Details Viewer, Symbol Tree, Symbol Layout Editor, Symbol
Resolvers, Output, Plugins and Settings. Linux also has read-only Memory
Viewer and Code Viewer panes.

Open **Memory Viewer** after selecting a process. Enter a hexadecimal
address with or without `0x` and press Enter or click the arrow. An
address in a gap selects the closest byte in the returned pages. The
footer takes a decimal page number starting at zero. Press F5 or click
Refresh to query the page list again.

Use the wheel, drag the scrollbar beside the byte grid or click its track
to move through a page. Scrolling leaves the selected range in place.
The scrollbar disappears when all rows fit.

Drag across bytes in the hex or text column, or hold Shift while clicking
or pressing an arrow key. In the grid, press Ctrl+A or Command+A to select
the page from its first byte. Selections are limited to 2 MiB. Press
Escape to clear the selection.

With the grid focused, press Ctrl+C or Command+C to copy the selected
bytes in address order. The text uses uppercase hex pairs separated by
spaces, such as `00 0A ?? FF`. Scrolling through a long selection keeps
the bytes you have seen, even after a page change. A copy uses the
latest cached values. It leaves `??` for unreadable bytes and chunks
you have not visited. Refreshing the page list clears the cache.

**Interpretation** shows the selection address,
byte count, hex and UTF-8 previews. Select one, two, four or eight bytes
for numeric values. Eight bytes also show a little-endian pointer.
For arrays, the label gives the total element count and the preview shows
up to eight values. Scroll inside the panel to see more types without moving
the byte grid. A failed read appears as `??` and hides typed interpretations.

With a project open, click **+** beside a numeric interpretation to save the
address using that type. An array keeps its full element count. Select a
folder in Project Explorer to put the new item there, or select a file to
use its parent folder. Squalr uses a module-relative address when possible.

Right-click a byte in either column to add it to the project as `u8`.
Right-click inside the selection to add the whole range as `u8[N]`, or
`u8` for a single selected byte. The menu preserves the selection and
can save the address even when the bytes are unreadable.

Drag the divider to change the column widths. In a narrow pane, use the
arrows beside **Bytes** to pan both columns. The address at the left
follows the first visible byte. The current query returns up to 64 pages.

**Code Viewer** uses the selected process architecture and the enabled
instruction plugin. Use the address box to center a nearby instruction.
The footer shows the full page and the 4 KiB window being decoded. Use
the wheel or scrollbar to move within that window. Enter another address
to move the window within a larger page. Click and drag to select a range,
or use Shift with Up or Down. The **Jumps** column connects visible
instructions to their destinations when the plugin supplies targets.
Drag the divider between **Bytes** and **Assembly** to resize the columns.

Right-click an instruction for **Copy bytes**, **Copy instruction**,
**Copy address** or **Add Instruction to Project**.
Right-clicking inside a selection keeps all its rows.
Clicking outside selects the clicked instruction. Byte and assembly
copies include the entire range in address order. The address always
comes from the row you right-clicked.

**Add Instructions to Project** saves the selection as one address item
in the selected project folder. The type records the architecture and
byte count. For example, a one-byte x64 instruction followed by a
two-byte instruction becomes `i_x64[3]`. The first instruction supplies
the initial preview.

**Debugger Trace** lists active sessions by ID. The square stops a
session. The neighboring button pauses or resumes collection. Click a
row to select it, use the arrow keys to navigate, or drag the dividers
to resize columns across sessions. Instructions without text show their
bytes. The Address column shows the accessed address when available,
otherwise the instruction address.

Double-click a trace row or right-click it and choose **Add to Project**.
With the row selected, Enter adds it and Shift+F10 opens the menu.
Project Explorer selects the new item in the current folder. A row with
an accessed address creates an `i32` data item. Other rows with a known
instruction address save the instruction and its preview.

Use the type and format buttons above the values to change how all
sessions display them. The initial type is `i32`. An address trace shows
the watched value. An instruction trace shows the value at each accessed
address and leaves the cell empty when the record has no accessed
address. If the formatter has no text for a type, the pane interprets
up to 16 bytes using the selected format. A value of `??` means no
preview is available.

The pane displays sessions already in the engine. Starting a live trace
from the desktop is still pending.

On Windows and Linux, **Process Selector** starts loading in the background
when the desktop opens. Check **Windowed** to show only programs with windows.
Click Refresh or press F5 to pick up changes. A spinner replaces the rows
while the pane refreshes. You can still switch filters or refresh again.
A partial list is marked in the toolbar.
The **Select a process** shortcut below the menus refreshes just the
windowed programs. Cached entries stay selectable during refresh. If the
list is empty, a spinner appears below Detach when connected or at the top
of the list otherwise. You can select a newly opened program there without
changing the full list or losing your place in it. When **Windowed** is
checked, the shortcut and pane refresh together.
On Linux and Windows, double-click a row in the pane or choose a program from the
shortcut to open it. The shortcut then shows its name and, when
available, its icon. Reopen the list
and choose **Detach from current process** to close the session.
The pane and shortcut load executable icons on Windows and installed
application icons on Linux in the background. On Windows, selection
opens a query handle and identifies the process architecture. Selecting a
different process closes the old handle after the new one opens. If the
new process has exited or access is denied, the previous selection stays
open. The macOS process provider is still pending.

When Project Explorer is empty or cannot load the list, **Open project
folder** opens the same picker as **Browse**. It opens an individual
project and leaves the saved-project root unchanged.

Element Scanner lets you prepare up to five comparisons before opening
a process. Open the type picker beside **New scan** to select types. Click a
checkbox or drag across several entries to select or clear them together.
The label shows the active type and how many others are selected. Only
types with the same set of value formats can be combined. Clear the
checked entries to switch to a different set, such as **String (UTF-8)**.

Choose the scan mode beside the type picker. To change the shared value
format, click the icon at the right of a value field or press
Shift+F10 or the Menu key while editing. Use the arrows and Enter to
choose a format or Escape to cancel. Like the Rust editor, both
**Interpret as** and **Convert to** keep the text you typed and change
how all the rows read it. For example, decimal `10` becomes hexadecimal
`10` (sixteen) when you switch formats.

The fields stack as the pane narrows. In a short pane, drag the scrollbar
or use the mouse wheel to reach the remaining controls. Tab scrolls the
focused control into view.

Pattern hides the format button, uses hexadecimal and accepts wildcards
such as `DE AD xx EF`. Returning to Element or Array restores
your previous format. Open **Settings** and select **Scan** for scan options.

Instruction types use **Sequence** mode. Press Enter or Shift+Enter to
start a line. Each field shows three lines and scrolls with the caret.
Use Up and Down to move by a displayed line, Home and End for its edges,
and Ctrl+Home or Ctrl+End for the whole draft. Hold Shift to select across
lines. Pasting preserves line breaks. Long lines wrap to the field width
without changing the text you copy.
With **String** selected, the instruction plugin checks the draft as
you edit. **Hexadecimal** accepts continuous byte pairs or individual
bytes separated by spaces, commas or hyphens. Use **Equal to** for a
value longer than one byte. Invalid drafts have a red underline.

Use **+** to add a row and **−** to remove one. To cancel, drag off the
button before releasing it or press Escape while holding it. The second
row defaults to **Less than or equal to**. Relative comparisons such as **Changed**
hide the value and keep the draft. A red underline marks a value the
engine cannot use with the current settings.

On Linux, open a process to enable the three buttons on the first row.
**New scan** clears results and keeps your entries,
**Collect values** saves a snapshot for comparisons such as **Changed**,
and **Start scan** runs the comparisons. Press Start again to narrow the
current results. A scan accepts up to four selected types. The type picker
stays locked until you clear the scan or change processes. Live scans
still require the Linux memory provider. On Windows the selector opens
the process for identification. The scan buttons stay disabled and
explain that live scanning is unavailable in this build. Detaching
restores the prompt to select a process.

The results table shows the type, address, current value and previous value.
`??` means a value is unavailable. Click a row or use Up and Down to select
it. With no selection, Up starts at the last row and Down at the first.
Hold Shift while clicking another row or pressing Up or Down to select a
range. The selection stays on the current page. Changing pages or filters
clears it. Scroll inside the table to see more rows on the same page.
The footer shows the page number above the collected size and result count.

**Details Viewer** shows the first result in the selected range, even
when you select from bottom to top. Press F2 to edit **Value** or
**Is Frozen**, then Enter to apply the change to the whole range.
Address, Module and Module Offset are read-only. A missing value
appears as `?` and cannot be edited.

On Linux, click a row's checkbox to freeze its current value. Press Space
with the table focused or use the checkbox below the table to toggle
freezing for the selected rows. A dash means some of those
rows are frozen. Clicking a checked or mixed box unfreezes the selection.
In narrow panes, use the box below the table for a single row too.

Freezing repeatedly writes the captured value back to the opened process.
It continues when you hide the scanner or change pages. Rows at the same
address share a freeze setting. Unfreeze before deleting a result if you
want to stop those writes. **New scan** clears the freeze list. The engine
can hold up to 64 frozen addresses.

With a project open, select a folder in Project Explorer and click **+**
below the results to save the selected range as address items. Selecting
a file uses its parent folder. With no selection in Project Explorer,
the items go in the project root. Double-click a result to add just that
row. The scanner keeps the results and reports any save failure in the
footer.

To change live values on Linux, select the rows to edit and enter a value
in the field under the **Value** column. Press Enter or click the check
mark to apply it. The format button in the field changes how to read
the draft and leaves the table format alone. In a narrow column, use
Shift+F10 to open the same menu.

A red underline flags input that doesn't fit the visible type. The engine
interprets the text for each selected type separately, so a mixed selection
can change only in part. Check the refreshed rows. Unfreeze the addresses
first if you want the changes to stick.

Press Delete with the table focused or click the red trash button below
the table to remove the selected rows from the scan. Delete only changes
the snapshot. If deleting every row on the last page makes it
disappear, the table moves back to the new last page. You can delete
several consecutive pages. Adjacent result IDs share one of 64 pending
ranges. The footer warns if a selection exceeds the range limit or would
leave more than 64 separate spans in a type's result filters.

The type icon above the result rows opens a list of types with matches.
Click a checkbox or drag through the list to choose which results to show.
Changing the filter returns to page zero. Clearing every checkbox hides all
rows. Reopen the same list to show them again. This leaves the types used
by the scan unchanged.

Use the button beside **Value** in the table header to change the format
of both value columns. For example, you can inspect hexadecimal results
while continuing to enter decimal comparisons in the toolbar.

Drag the divider before **Value** to move both value columns together.
Drag the divider before **Previous Value** to change the width of **Value**.
You can grab either divider in the header or beside any row. Widen the
pane if the dividers are too close together to move.

Pages start at zero. Use the four arrow buttons or press Home, Page Up,
Page Down or End while the table or its footer has focus. To jump to a page,
click the page number, type the index and press Enter. Escape cancels.
The desktop uses the page size and refresh interval in Scan settings.
It refreshes the whole current page, including rows outside the viewport.
You can select, edit or delete a range that spans more than 64 rows.

The Windows and Linux desktop scanner check exercises the actions, type filters, value
formats, paging, refresh, range edits and deletion with supplied memory
and an offscreen surface. It checks row and checkbox clicks beyond the
first 64 rows and edits a reversed selection of 128 results. It also
compares the icons for two types when one overrides its icon to match
the other. In Details Viewer, the check edits values and freeze flags
across a reversed selection and rejects a stale edit.
It checks that plugin changes submitted through Output reach the pane,
that a process replacement invalidates the old icon and that a close
clears the selection even with a full queue. It uses the process ID
from the selector to open a test session without supplied pages, then adds known
values for the same process ID. The source change must discard queued
commands. It submits all four scan commands and all six result commands
through Output and checks that each runs once. It narrows a scan to
zero matches, displays a requested page and refreshes 65 rows in order.
It freezes and edits a row after 65 stale indices, then tests deletion
and reset while the table is hidden. Even with a full event queue, the
scanner must discard a pending delete on the old page.
This checks the native UI and engine without reading a running
application. On Windows run `build\desktop-scan\squalr.exe` after building.

```sh
omega build --profile desktop_scan_check --build-dir build/desktop-scan squalr/build.omg
./build/desktop-scan/squalr
```

The Memory Viewer check uses supplied pages and an offscreen surface
on Linux and Windows. It exercises address and page input, selection in both columns,
scrolling to the first and last chunks, short reads, refresh, failed
reads and detach. It checks array and pointer text, UTF-8 truncation
and a missing byte beyond the visible preview. It also checks the grid
menu labels for individual bytes and a full 2 MiB selection. It scrolls
across a 4 KiB selection, checks that gaps disappear as chunks arrive,
and verifies that a failed read removes old values. It checks the
length and ends of the clipboard text for a reversed 2 MiB selection
at the top of a 64-bit page without accessing the system clipboard.

```sh
omega build --profile desktop_memory_check --build-dir build/desktop-memory squalr/build.omg
./build/desktop-memory/squalr
```

On Windows, run `build/desktop-memory/squalr.exe`. It also checks that
losing the supplied source clears a hidden pane and that a new source
can be loaded without reattaching.

The Windows and Linux viewer project check uses cached bytes and
an offscreen surface. It creates `memory_project_check` under the working
directory and saves a module-relative array, an absolute scalar and an
unreadable byte range in a subfolder. Code Viewer adds a reversed pair of
instructions and a single return instruction to that folder. Run the
check in a fresh directory. It refuses to reuse a previous run.

```sh
omega build --profile desktop_memory_project_check --build-dir build/desktop-memory-project squalr/build.omg
program="$PWD/build/desktop-memory-project/squalr"
work=$(mktemp -d) && (cd "$work" && "$program")
```

On Windows, run `build/desktop-memory-project/squalr.exe` from a fresh
working directory after building the profile. Exit code 0 means all five
items survived reopening with the expected names, types and targets.

The Code Viewer check uses supplied instruction bytes on Linux and Windows.
It checks decoding across chunk boundaries, plugin changes, selection,
navigation, unreadable data and the rendered jump gutter.

```sh
omega build --profile desktop_code_check --build-dir build/desktop-code squalr/build.omg
./build/desktop-code/squalr
```

On Windows, run `build/desktop-code/squalr.exe`. The check exits with
code 0 on success.

The Debugger Trace check supplies two sessions to the engine and draws
the pane offscreen. It checks row ordering, selection after a refresh,
scrolling, column resizing, pause, resume and stop. It clicks the docked
type and format controls, checks byte order and 128-bit values, verifies
refresh timing and value retention across two batches, and reopens a
project to verify saved items. Run
the executable from a directory without an existing `trace_project_check`
folder. It uses supplied records and memory on Linux and Windows.

```sh
omega build --profile desktop_trace_check --build-dir build/desktop-trace squalr/build.omg
./build/desktop-trace/squalr
```

On Windows, run `build/desktop-trace/squalr.exe`. A successful run exits
with code 0.

On Linux and Windows, the project check saves a filtered range from the
second page. It also submits Output commands with explicit result indices,
then reopens the project to verify each item's folder, address and type.
It puts 64 stale references between two valid rows in one command and
checks that both rows survive. It also checks that an empty request and
an oversized folder path leave the tree alone. The same check activates a
saved byte, repeats activation, deactivates it and edits the supplied value
through Output. It verifies the freeze width, checks for a warning after
detachment and confirms that an unknown field or out-of-range value leaves
the byte unchanged. A separate check keeps the direct entry intact when
an indirect target shares its base address. The check also toggles a
collapsed folder, individual checkboxes, a mixed selection and more than
64 visible items, and rejects a queued action after a tree reload.
It drives the preview timer with supplied memory, checks the selected
item in Details Viewer and covers unreadable memory and detachment.
The offscreen selection spans several reads and includes an array,
an instruction and pointers in both byte orders. The check opens
absolute, module-relative and pointer arrays. It moves a pointer
between preview updates, checks failed lookups and retries, and
rejects stale process handles. The same fixture checks a 102-row
project list with all previews, an empty filter and selected paths.
A 64-offset pointer reports its final value and a 648-byte path in the tree
and the item list. Other rows resolve a named address and a named pointer
offset through the project catalog. A missing symbol leaves a blank value.
A raw pointer with a symbolic step keeps the resolved prefix of its path.
An unreadable pointer reports the failed step. A pointer with an unknown
type still shows its path. The check verifies that stored values survive
each request.
Run it in a fresh directory. It refuses to reuse `scan_project_check`.
On Windows, run `build\desktop-scan-project\squalr.exe` from that directory
using its full path.

```sh
omega build --profile desktop_scan_project_check --build-dir build/desktop-scan-project squalr/build.omg
program="$PWD/build/desktop-scan-project/squalr"
work=$(mktemp -d) && (cd "$work" && "$program")
```

The Symbol Tree check uses supplied bytes on Windows and Linux. It
checks absolute and module-relative symbols, multiple snapshot batches,
a nested layout, scrolling, read failures and process changes. It opens
arrays by mouse and keyboard, checks clipping at page boundaries and
at 2 MiB, and rejects a stale process handle.
It checks the array button and compares the rendered area with and
without preview text at 100% and 150% scale.
On Windows run `build\desktop-symbol\squalr.exe`.

```sh
omega build --profile desktop_symbol_check --build-dir build/desktop-symbol squalr/build.omg
./build/desktop-symbol/squalr
```

General, Memory and Scan settings are saved beside the executable.
Keyboard edits to settings save after each change. Slider drags save on
mouse release.

### Terminal navigation

Use an Omega compiler with the [provider result fix](https://github.com/CathedralOS/Omega/pull/25047)
and [cycle termination fix](https://github.com/CathedralOS/Omega/pull/25077).
Build the shell with `omega build --build-dir build/tui squalr-tui/build.omg`.
From an interactive terminal, launch `build/tui/squalr_tui.exe` on
Windows or `build/tui/squalr_tui` on Linux.

The shell displays the active workspace, its focus order and the focused pane.
It accepts VT sequences for F1–F7, Tab, Shift+Tab and Ctrl+Q or Ctrl+C.
All three standard streams must be attached to an interactive terminal.
The shell saves the
terminal settings, enables raw input and restores the original settings on
exit. Linux and macOS use termios. Windows reads console input records
and uses UTF-8 virtual terminal output. The shell polls for input and size
changes every 100 ms. It lays out the workspace panes below a seven-row
header. Labels clip at whole graphemes, including combining accents and
joined emoji. Wide symbols need two free columns.

The terminal updates the process selector and plugin list on engine
notifications. Closing a process restores the selector in the project
workspace without switching away from another workspace.

Press F6 to open **Memory Viewer**. With a process open on Linux, the
viewer starts on the first module's page when available. The grid shows
16 bytes per row, with `??` for unreadable bytes. Press `r` to reload
the pages, `[` or `]` to change pages, and Home or End to jump to the
first or last page. The cursor keeps its offset where possible.

Use the arrow keys or Page Up and Page Down to move. Hold Shift to
extend a selection. Ctrl+A selects up to 2 MiB on the page. Escape
clears the selection. Press `g` or `/` to seek, Ctrl+U to clear the
address, then type hexadecimal digits with an optional `0x` prefix.
Enter goes to the closest mapped byte. If the address exceeds 64 bits,
the input stays open so you can correct it. Escape cancels.

Tab to **Interpretation** to see the range, byte count, hex, UTF-8
and numeric values for the selection. Use Up, Down, Home and End to
choose a row. A selection keeps the chunks you have seen as you scroll
or change pages. Press `r` to reload the page list and clear the cache.
The hex row marks missing bytes with `??`. Typed values appear when all
selected bytes are available. With a project open, press Enter
or `a` on a `+` row to save the selection in the current project folder.
An array keeps its full type and length even when the preview shows
only the first six values.

Run `omega build --profile memory_check --build-dir build/tui-memory squalr-tui/build.omg`
and launch `build/tui-memory/squalr_tui` with the platform's executable
suffix. The check uses supplied pages on Windows and Linux. It extends
a selection with Shift+Page Down across a 4 KiB page, switches pages
and checks the interpretation before and after refresh. It prints
the grid, interpretations and `PASS terminal memory viewer`. Interactive
live memory on Windows and macOS still needs a native provider.

Press F7 to open **Code Viewer**. Use Up and Down to move one instruction
at a time, or Page Up and Page Down to move by the number of visible
rows. Press `[` or `]` for the previous or next page, Home or End for
the first or last page, and `r` to refresh the page list. The viewer
shows the instruction address, bytes, assembly, length and any branch
destination reported by the decoder. It uses the enabled instruction
plugin for the open process. The code and memory panes keep separate
selections.

Run `omega build --profile code_check --build-dir build/tui-code squalr-tui/build.omg`
and launch `build/tui-code/squalr_tui` or `build/tui-code/squalr_tui.exe`.
On Linux and Windows the check prints the instruction rows from supplied
pages followed by `PASS terminal code viewer`.

Press Tab or Shift+Tab to focus **Output** on any workspace. The pane
shows the latest session messages with their log levels. Press `r` to
refresh and see the line count. Press `+` or `=` to raise the limit by 25
or `-` to lower it. The limit starts at 200 and ranges from 25 to 2,000.
With Output focused, `x` and Delete clear the preview. The next refresh
restores messages from the session history.

Press F2 to edit an **Element Scanner** query. The arrow keys move
through the ten numeric types. Space and Enter toggle the highlighted
type. In a narrow terminal, brackets mark selected types. The
**Scan Results** pane shows the active filters in alphabetical order.

Press Down from the bottom row to edit constraints. Use `a` to add
one, `x` to remove one, and `[` or `]` to switch rows. Use `m` and
`M` to cycle comparisons. A second constraint starts at `<=`. Type
digits, a minus sign or a decimal point. Backspace erases a character
and Ctrl+U restores zero. Up from the first constraint returns to
the type grid.

In **Element Scanner**, press `s` to run the query. Press `s` again
after editing it to narrow the current results. Press `c` to collect
values for a comparison such as **changed**. Both commands refresh
the results page when a result set is available. Use up to four types
per request. Live scans currently require the Linux memory provider.
The native scanner checks use supplied values on both Linux and Windows.

Tab focuses **Scan Results**. Press `r` to query the current session
using the scanner's selected types. Use `[` and `]` to change pages
and `R` to refresh the entire loaded page. The page size follows Scan
settings, including sizes above 64. Changing types in the grid
filters that page immediately. With all types deselected the local
view shows every loaded row, and a new query returns zero rows.

Up and Down wrap through results. Home and End jump to the first and
last visible results. Hold Shift to select the range between the old
and new cursor positions. A star marks the range and `F` marks frozen
rows. In a narrow pane, `#` precedes the global result index. Moving
or pressing `y` copies the current value into the numeric draft.

On Linux, type a decimal value and press Enter to apply it to the
selected row or range. Ctrl+U resets the draft to `0`. Press `f` to
freeze the selected values. If any selected row is already frozen,
`f` unfreezes the whole selection. The terminal restores frozen values
at the results read interval, including when you change pages. Rows
at the same address share a freeze setting. Up to 64 distinct addresses
can be frozen at once. Check the refreshed rows for partial changes.
Unfreeze before deleting a row to stop restoring its value.

On Linux and Windows, press `a` in **Scan Results** to save the selected
row or range as address items in the open project. Select a folder in
**Project Explorer** first to place the items there. Selecting a file
uses its parent folder. The results pane reports how many items were
added and keeps your selection and draft.

Press `x` or Delete to remove the selected row or range from the
stored results. Hidden rows stay in the snapshot. If the last page
becomes empty, the previous page opens.

The terminal refreshes the loaded page on the configured results read
interval, including rows hidden by local filters. It also queries the
page when the engine reports that the result set changed. Refreshing
preserves an edited draft.

Press `v` on a result or range to inspect it in **Struct Viewer**.
The five fields show the first selected row in page order. The header
gives the selection count and that row's global index. Up and Down
move between fields. Use `[` and `]` to cycle display formats.

On `value` or `is_frozen`, press Ctrl+U to clear the field, type a
replacement and press Enter to apply it to the whole selection.
Enter numbers in decimal even when viewing hexadecimal or binary.
Use `true` or `false` to set the freeze state. Address, module, module
offset and missing values are read-only.

Automatic refreshes keep an unfinished edit on the same selection.
Esc cancels the edit. With no pending edit, `r` reloads the selection
and Esc returns to Scan Results with the range and numeric draft
intact. Shift+Tab switches back to Project Explorer and its item fields.

With a type selected, `n` in **Element Scanner** resets the engine's
scan and clears results, the draft and filters. It keeps the query
you edited. Reset also clears the freeze list.

For a noninteractive check, run
`omega build --profile scanner_check --build-dir build/tui-scanner squalr-tui/build.omg`
and launch `build/tui-scanner/squalr_tui` (add `.exe` on Windows).
The check first changes the process selection and plugin list through
the engine. It verifies compatibility and selection across priority and
enablement changes, then checks that a close clears the activation
labels even after the event queue fills.
Expect five constraints with the last row selected, active filters
`f64,i32` and an edit value of `7`. The check then shows the first
three of eight supplied results, with `88` selected and `87` as its
previous value. Struct Viewer shows `42` for that range and `4096`
when the address field is selected. The check verifies range selection,
timer boundaries, update notifications, draft preservation, filtering
and deletion from the last page. It then scans eight supplied values,
refines seven matches to zero and starts over after reset. The final
scan produces 130 results from 65 bytes. It checks a 128-row page, a
two-row final page, a refresh while one type is hidden and inspection of
row 127. It edits a reversed 128-row selection from both Struct Viewer
and Scan Results. It checks invalid input, explicit freeze states,
single and mixed freeze toggles, a change of selection during an edit
and restoration of a frozen value on a tick. It then deletes the 128
selected results in one request. It also checks that a
target change stops old writes. Expect exit code 0.

To test project insertion on Linux or Windows, build with
`omega build --profile scanner_project_check --build-dir build/tui-scan-project squalr-tui/build.omg`.
Run the resulting `squalr_tui` or `squalr_tui.exe` in an empty working
directory. The check collects 132 supplied values in two pages of 66
and creates `tui_scan_project`. On the second page it selects rows 65
and 64 in reverse order and adds them twice. It reopens the project to
check the folder, the saved order and the addresses and types of all
four items. It then changes the supplied bytes and checks timed previews
for a collapsed folder, a three-row viewport and a hidden selection. It
also checks unreadable memory, detachment, reattachment and tree reload.
Expect `value=73` on the three visible rows and the same value in
Struct Viewer. The check also presses Space on a single item and a
collapsed folder, rejects a stale selection and verifies that reopening
clears activation. Look for `Activated. Failed freeze targets=4` after
detaching. The check removes and remaps a symbol in memory. The selected
preview must clear and then show the new value. It opens the item and
the symbol in both viewers and verifies their distinct positions and
bytes. Finally it saves a `u16` from Interpretation and checks the type,
folder and module offset after reopening the project. The check writes
terminal escape sequences.

To check navigation without changing saved settings, start on Project
Workspace, press Tab to focus Output and press `+`. Check that
`max_lines=225` stays visible after F3 switches to Settings. Shift+Tab
should focus Settings. Press F5 to switch to Plugins, then Ctrl+Q to
return to the terminal. With redirected input the shell should instead
print the interactive terminal requirement and exit with status 1.

To check the log controls, run
`omega build --profile output_check squalr-tui/build.omg` and start the
resulting executable. It fills the session history, splits a message
across the end of its buffer and prints the latest two messages in an
eight-row pane. Expect a warning containing
`March fruit Ω`, then the error `Done` and exit code 0.

On Windows, the TUI needs Omega's
[mutable record slice fix](https://github.com/CathedralOS/Omega/pull/24855)
for the process selector. Earlier compilers can reject its window list
even when building a different pane's checks. On Linux, use a compiler with
the [provider access fix](https://github.com/CathedralOS/Omega/pull/24912)
so the checker can verify the unused Windows process selector without
installing a Windows provider.

To test the terminal project selector's row storage, run
`omega build --profile project_rows_check squalr-tui/build.omg` and launch
the resulting executable. The check allocates the same rows as the TUI,
first for a new list and then for at least 65 entries. It filters down to
the last allocated row, verifies that the first project path remains intact
and releases the allocation. It also checks Struct Viewer display formats
after a refresh, a field reorder and a change of field type. It needs no
saved projects. It also checks the Info panel's project path with Windows
and POSIX separators, repeated slashes and Unicode names. Exit code 0
means all checks passed.

To run the same check under Psi, use Omega with the
[standalone exit fix](https://github.com/CathedralOS/Omega/pull/24921).
Earlier versions can reject the unused process exit before the check starts.
Both commands run without opening an interactive terminal.

```sh
omega run --profile project_rows_check --target windows_x86_64 --psi-work-budget 100000000 squalr-tui/build.omg
omega run --profile project_rows_check --target linux_x86_64 --psi-work-budget 100000000 squalr-tui/build.omg
```

Build the process row check with
`omega build --profile process_rows_check --build-dir build/tui-process-rows squalr-tui/build.omg`.
Run `build/tui-process-rows/squalr_tui` on Linux or
`build/tui-process-rows/squalr_tui.exe` on Windows. It grows the selector
to hold 16,385 rows and checks PID selection, scrolling, wraparound,
search past byte 256 of a Unicode name and the fallback when the
selected process disappears.

To check the Windows process selector, build with
`omega build --profile process_list_check --build-dir build/tui-process-list --target windows_x86_64 squalr-tui/build.omg`
and run `build/tui-process-list/squalr_tui.exe` under its original name. It
starts with a single row, grows to fit the live list, looks up its own
row by PID, filters by name, checks selection after
refresh and opens its own process. It checks the target architecture,
keeps the process open after a failed selection and closes the handle.
It also switches to windowed rows and checks the query limits. A
successful run exits with code 0. Use an Omega build with the [Windows system
bindings](https://github.com/CathedralOS/Omega/pull/23469) and the
[borrow lifetime fix](https://github.com/CathedralOS/Omega/pull/23753).

For the Unicode check, run a copy of the same test executable named
with 85 copies of `界` followed by `𐐀-Éİ-ΟΣ-squalr_tui.exe`. The test
checks its full name before and after selection, including the four-byte
letter across byte 256. It compares dotted I and final sigma with
case sensitivity both on and off.

To check the Windows project selector and tree without a console, build with
`omega build --profile project_list_check --build-dir build/tui-project-list squalr-tui/build.omg`. Run
`build/tui-project-list/squalr_tui.exe` with `squalr-tui/tests/fixtures/project_list`
as its working directory. Exit code 0 confirms that a short buffer yields
the full count without displaying a partial list. It also checks filtering,
selection after refresh, canceling name edits and handling an empty selection.
It also checks opening a nested item, inspecting a field, switching to
symbols, preserving the project after a failed open and closing it. The
test leaves the fixture unchanged.

To check persistent project edits on Windows, build with
`omega build --profile project_order_check squalr-tui/build.omg`.
Run that executable in a fresh directory with a `project_settings.json`
containing `{"projects_root":"./project_order_check","project_update_interval_ms":200}`.
The test also accepts a multi-page settings file. Prefix that JSON with
8800 spaces to check that a long document still selects the test root.
It creates a test project under that root and toggles a plugin with Space.
After closing the project it uses Enter to undo the change for the session.
It reopens the project to verify the saved setting and restores the default.
The selector skips metadata with a stray byte past 128 KiB, then lists
a valid project larger than that. The test moves a collapsed folder with
a child, reopens the project to verify the saved order and moves it back.
It checks that an unrelated JSON member survives the edits.
It checks that changing selection requires a fresh delete confirmation,
removes the test branch and reopens the project to check its sibling.
It also tests a refused move, a successful retry with a nested folder,
and a batch containing a name collision. It renames a folder with a child
and a file. In Struct Viewer, it rejects an array with too few elements,
saves numbers, Booleans and numeric arrays, then checks the bytes after
reopening. It verifies that a read-only string displays only the text
before its first zero byte and keeps the original bytes on disk. It also
rejects edits to nested fields and checks a child value after reopening.
It saves two symbol claims, removes them one at a time with
`x` and Delete, and reopens the project after each change. It also checks
the message when promotion requires an open process. It then opens
its own process, promotes an address item, detaches and checks the
saved symbol after reopening the project. The project remains there
for inspection.

On Linux and Windows, press F4 to browse local processes. The list starts
with all processes.
Use Up, Down, Home and End to navigate. Press `/` or Up on the first row to
search by name. Search ignores ASCII case and surrounding spaces. Enter
or Down keeps the filter, Ctrl+U clears it, and Escape clears it and
leaves search. Press `r` to refresh or `w` to toggle windowed processes only.
On Linux and Windows, Enter or `o` opens the selected process. The first
successful open takes you to Project Explorer. Later opens stay in
the selector. An asterisk marks the opened process.

On Linux and Windows, press F1 to browse saved projects. The list grows
to fit all valid projects. Use Up, Down, Home and End to select a project
and `r` to reload the list. Press `/` to filter by name as
you type. Enter or Down keeps the filter. Backspace edits it, Ctrl+U clears
it and Escape cancels it. Press `n` to create a project or `e` to rename
the selection. Ctrl+U clears the suggested name, Enter submits and Escape
cancels. A failed save leaves the draft available for correction.

**On Linux and Windows, `x` and Delete in the TUI project list immediately
remove the selected project directory and its contents.** The terminal
does not ask for confirmation.

Windows uses the same `project_settings.json` and Documents fallback as
the desktop. The macOS TUI still reports the project list as unavailable.

On Linux and Windows, press Enter or `o` to open the selected project's
item tree. The Info panel shows the active project name and folder on
every page. Long paths show the last two folders, as in
`[PROJ] Game | .../projects/Game.` In the hierarchy and symbols views,
the project summary shows the selected name, active name and directory.
The directory keeps the original separators and clips to the pane width.

Up and Down wrap through visible items. Home and End jump to
the first and last item. Right or `l` expands a directory. Left or `h`
collapses it or selects the visible parent. Press `r` to refresh from the
running engine or `c` to close the project and return to the list.

Press `o` on an address item or symbol claim to jump to **Memory Viewer**,
or `v` to open **Code Viewer**. Memory Viewer selects the nearest mapped
byte. Code Viewer reports unmapped addresses. For a byte inside an
instruction it highlights the next instruction, or the last row if
there is no next instruction.
An address item uses the first offset in its chain. If that offset is
symbolic, open the claim from the symbol list to jump to the symbol
itself. F1 takes you back to the project.

With a process open on Linux, the TUI refreshes the values of visible
items and the selected item at the project read interval. Unreadable
values show `??`. Struct Viewer uses the same samples for value and
pointer path fields. A pending edit stays in the edit line. Detaching
returns the tree to its saved values.

Press `s` to browse symbol claims. Up and Down wrap through claims, Home
and End jump to either end, and `r` refreshes the list. **In the symbol
list, `x` or Delete immediately removes the selected claim on both Linux
and Windows.** Return to the tree with `s`, Left or `h`. Press `p` on a
tree item to request symbol promotion. Open a process first with F4.

With an item selected, press Tab to inspect its fields
in Struct Viewer. Up and Down wrap through fields. Use `[` and `]` to cycle
integer, floating-point and Boolean display formats. When space permits,
the `[FMT]` line shows the current format, its position in the cycle and
whether you can edit the field. Refreshing with `r` or switching items
preserves the position for each exact field name, including case. Clearing
the selection resets these choices.

For Booleans, `]` cycles from words to binary, decimal, hexadecimal and
back. All three numeric views show `1` or `0`. Boolean lists are read-only.
Shift+Tab returns to the tree. A `string_utf8{null_terminated}` property displays
only the text before its first zero byte. Saving it replaces the entire
value with the new text. UTF-16, Shift JIS and Windows-1252 fields
keep their encoding when you save them.

On Linux and Windows, press `n` in the tree to create a folder in the
selected directory or beside the selected file. Enter accepts the suggested
name, Ctrl+U clears it and Escape cancels.

On both systems, press `[` to move an item before its previous sibling
or `]` to move it after its next sibling. The new order is saved with the
project. Folders move with all their contents, including those hidden by
a collapsed row.

In the Linux and Windows item tree, press `x` or Delete twice on the same
path to remove an item. **Confirming deletion of a folder permanently
removes its contents.** The `project_items` root stays in place. If Windows
reports that deletion succeeded but the project update failed, reopen it to
check its contents.

To move an item on Linux or Windows, press `m`, select the destination,
and press `b`. Selecting a file targets its parent folder. Press `u` to
clear the staged item. A refused move leaves it staged for another try.
If Windows moved the item but could not save the new order, reopen the
project to check its contents.

On Windows and Linux, press Space to toggle the selected item and all
its descendants, including those in collapsed folders. The checkboxes
show activation even when a freeze fails. Check the status line for the
number of failed targets. Live freezing requires the Linux memory provider.

Struct Viewer on Windows and Linux starts with the selected field's
current value. Type to append, use Backspace to remove one Unicode
scalar or press Ctrl+U to replace the whole value. Enter saves a Unicode
string, decimal integer, floating-point number or Boolean. Booleans accept
`true`, `false` or decimal digits just as on the desktop. For numeric
arrays, keep the same number of elements and separate them with commas
or whitespace. Numeric edits always use decimal, even when previewing
hex or binary. Enter without an edit leaves the value unchanged.
Escape restores the stored value. Changing fields or items discards
the draft. While an edit is pending, save it or press Escape
before switching formats. Press `r` outside an edit to refresh. Ctrl+V
quotes the next character so you can append a literal `r` or either
bracket. A name edit also renames the file or folder. If a name is
taken, Squalr tries a numeric suffix such as `_1`. The filename uses
letters, numbers and underscores. The display name keeps the entered text.

Press F3 to edit General, Memory and Scan settings. Left and Right or
`[` and `]` change category. Up, Down, Home and End select a field. Space
toggles a switch, `+` and `-` step a number, and `<` and `>` cycle choices.
You can also type a decimal or `0x` number and press Enter. Backspace edits
the number, Ctrl+U clears it and Escape cancels. Press `r` to refresh all
categories from the engine or Ctrl+R to reset just the selected category.
On Linux, Windows and macOS the TUI saves settings beside its executable.
Programs in the same directory share [the settings files](PORTING.md#settings-files).

Press F5 to list the engine's plugins. Use Up, Down, Home and End to select
a plugin, Space or Enter to change enablement and `r` to refresh. The list
follows the selected plugin across refreshes. With a project open, a
successful toggle saves the plugin settings to that project. The status
line shows whether the save succeeded. With no project open, the change
lasts for the session.
The other panes currently show their titles and focus state.

Run the layout, project list and tree, settings, plugin and navigation checks with
`omega build --compare-tests squalr-tui/build.omg` on a supported host.

Tests may supply captured bytes, deterministic allocation/target failures and
controlled child processes. They must still exercise the production scan engine.
The Rust implementation is a differential reference, not an infallible oracle;
small independent expected results and invalid-input cases remain necessary.

## Source and integration

[upstream.json](upstream.json) pins the reference revision and package map.
[PORTING.md](PORTING.md) defines parity and compiler handoff rules. The upstream
GPLv3 license is retained in [LICENSE](LICENSE); see [NOTICE](NOTICE).

Omega pins this repository as an optional submodule at `samples/apps/squalr`.
It also works as an independent checkout. Neither Squalr nor the original Rust
repository becomes a compiler dependency. Publish an application commit before
updating Omega's submodule pin.
