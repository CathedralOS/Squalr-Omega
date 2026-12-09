# Port execution

The complete CLI/headless Rust behavior is the target; this list tracks
remaining unfinished work only. See PORTING.md and upstream.json.

- **NATIVE-CLI-AND-DIFFERENTIAL-VERIFICATION.** Finish building and executing
  the native `linux_x86_64` `squalr-cli` binary and verify it differentially
  against pinned upstream Rust `squalr-cli`
  (`568aa7589b68b2fd4621cc66c6dde23fa14c7f50`): one-shot commands, interactive
  REPL, live TCP `--http-ipc` (`/health`, `/events`, `/command`, `404`), disk
  project lifecycle (`project create`/`open`/`save`/`export`/`close`/`delete`,
  `project-items`, `project-symbols`), and live child-process `/proc/<pid>/maps`
  and `/proc/<pid>/mem` read/write/query/scan.
- **UNBOUNDED-SNAPSHOT-MULTI-REGION-STORAGE.** Wire
  `LiveProcessRegionScanner` (`StripPool` 8-worker 256-bit SIMD +
  `VirtualMemoryByteBuffer` `OsPageMemory` pages) directly into
  `Snapshot` / `ElementScanRequestExecutor` / `ScanResultsListRequestExecutor`
  so live multi-region scans and repeated scans lift the legacy 1-region inline
  `Snapshot` bound end-to-end without fixed-capacity limits.
- **SQUALR-TESTS-NATIVE-FULL-PIPELINE.** Move the parked command-dispatch legs
  in `squalr-tests/src/command_driver.omg` (`scan new`, `scan element-scan`,
  `scan-results delete`, `scan-results list`, exact-result paging) onto the
  normal native `squalr-tests` acceptance run and verify native/Psi agreement
  once the Psi `VerifiedValueMissing` issue is resolved.
- **CROSS-HOST-NATIVE-TARGETS.** Add the Windows CLI entry leg
  (`WindowsFilesystemHost` binding for `windows_x86_64`/`windows_arm64`),
  complete non-Linux live OS process/memory target providers (`macos_*`,
  `windows_*`), and run native host verification across hosted targets.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Stage 05 (`05_prepared-typed-trees-to-lowered-program`) `ForeignIdentity`
    ICE on standalone `squalr-engine-projects/build.omg` and
    `squalr-engine-api/build.omg` (`squalr-engine` and `squalr-cli` check clean).
  - Psi interpreter `VerifiedValueMissing(ValueId(8))` on `squalr-tests`.
  - Upstream `CoreNetworkAuthority` operand-bounded service fix (Omega PR #10593).
