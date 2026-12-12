# Port execution

The target covers the pinned CLI, headless engine, TUI and GUI. See PORTING.md
and upstream.json.

- **NATIVE-CLI-AND-DIFFERENTIAL-VERIFICATION.** Finish building and executing
  the native `linux_x86_64` `squalr-cli` binary and verify it differentially
  against pinned upstream Rust `squalr-cli`
  (`568aa7589b68b2fd4621cc66c6dde23fa14c7f50`): one-shot commands, interactive
  REPL, live TCP `--http-ipc` (`/health`, `/events`, `/command`, `404`), disk
  project lifecycle (`project create`/`open`/`save`/`export`/`close`/`delete`,
  `project-items`, `project-symbols`), and live child-process `/proc/<pid>/maps`
  and `/proc/<pid>/mem` read/write/query/scan.
- **CLI-INPUT-PARITY.** Replace the 512-byte interactive framer with a growing
  line buffer. Verify a command across a page boundary, EOF without a newline
  and input errors. Cover long argv lists and HTTP hostnames in the executable,
  lift remaining command-specific token limits and match Rust whitespace and
  quoting rules. Keep the IPC shell alive when stdin closes.
- **PROJECT-STORAGE.** Replace the large by-value `ProjectLoadContext`
  transfers in the directory walk. Frame planning reports a 7,599,442,216-byte
  frame. Move the remaining large project and command temporaries off the
  native stack. Lift project list, path and metadata file limits.
- **UNBOUNDED-SNAPSHOT-MULTI-REGION-STORAGE.** Wire
  `LiveProcessRegionScanner` (`StripPool` 8-worker 256-bit SIMD +
  `VirtualMemoryByteBuffer` `OsPageMemory` pages) directly into
  `Snapshot` / `ElementScanRequestExecutor` / `ScanResultsListRequestExecutor`
  so live multi-region scans and repeated scans lift the legacy 1-region inline
  `Snapshot` bound end-to-end without fixed-capacity limits.
- **SQUALR-TESTS-NATIVE-PSI-AGREEMENT.** Verify native/Psi agreement on
  `squalr-tests` once the upstream Psi `VerifiedValueMissing` issue clears
  (the native production `CommandDriver` pipeline already runs in
  `squalr-tests`).
- **CROSS-HOST-NATIVE-TARGETS.** Add the Windows CLI entry leg
  (`WindowsFilesystemHost` binding for `windows_x86_64`/`windows_arm64`),
  complete non-Linux live OS process/memory target providers (`macos_*`,
  `windows_*`), and run native host verification across hosted targets.
- **TUI.** Acquire and restore terminal modes, process resize and tick events,
  implement pane-specific commands and rendering, and connect the workspace
  shell to engine sessions. Verify on interactive terminals.
- **GUI.** Connect the desktop to the command session, implement tool panes
  beyond Plugins and support plugin details, ordering and activation. Add
  movable and persistent docks, keyboard navigation, scrolling, Unicode
  text, DPI scaling and Linux, macOS and Windows ARM64 presentation.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Stage 05 (`05_prepared-typed-trees-to-lowered-program`) `ForeignIdentity`
    ICE on standalone `squalr-engine-projects/build.omg`. The standalone
    `squalr-engine-api/build.omg` check needs a general binder or region
    proof for `SymbolicStructResolverLocalCallbacks` in
    `symbolic_struct_resolver.omg`.
  - Psi interpreter `VerifiedValueMissing(ValueId(8))` on `squalr-tests`.
