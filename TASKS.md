# Port execution

The target covers the pinned CLI, headless engine, TUI and GUI. See PORTING.md
and upstream.json.

- **NATIVE-CLI-AND-DIFFERENTIAL-VERIFICATION.** Finish comparing the native
  `linux_x86_64` CLI with pinned Rust revision
  `568aa7589b68b2fd4621cc66c6dde23fa14c7f50`. Cover pointer items and lift
  the 32-offset freeze target limit for project-item activation.
  Lift the 16,384 PID snapshot and 256-row process list response limits.
- **PROJECT-SYMBOLS.** Lift the module, layout, resolver and field limits,
  including 256-byte resolver IDs, 32-byte nested type identifiers and
  the path, link and name bounds on stored chains.
- **CLI-INPUT-PARITY.** Match Rust error streams and system-specific causes
  on stdin, HTTP resolution and bind failures. Lift remaining command-specific
  token limits, symbolic struct bounds and field error length limits.
  Verify command-specific request construction against the pinned definitions.
  Support concurrent HTTP clients and the pinned server's 30-second read
  timeout.
  Match serde_json error priority for remaining multiply invalid inputs,
  including malformed command tags and nested settings commands.
  Serialize the remaining HTTP results beyond the fixed response buffers
  and carry the opened process icon in plugin replies.
  Forward the remaining engine event families through `GET /events` and
  support asynchronous delivery beyond the session's 64-event queue.
  Lift the manager's 64-task limit and 256-byte registered ID limit.
- **PROJECT-STORAGE.** Move the remaining large project and command
  temporaries off the native stack. Lift the path, request path count,
  project item and total property field limits. Lift the 64-byte item
  type identifier limit.
  Once the CLI fits the macOS loader stack, verify project selection and
  cancellation in the system dialog, export paths and folder opening.
  Lift address item link and serialized property limits. Support indirect
  item targets and the remaining module, pointer size and offset edits.
  Refresh display values for requested paths in project item list snapshots
  and apply saved display preferences in the viewer.
- **UNBOUNDED-SNAPSHOT-MULTI-REGION-STORAGE.** Wire
  `LiveProcessRegionScanner` (`StripPool` 8-worker 256-bit SIMD +
  `VirtualMemoryByteBuffer` `OsPageMemory` pages) directly into
  `Snapshot` / `ElementScanRequestExecutor` / `ScanResultsListRequestExecutor`
  so live multi-region scans and repeated scans lift the legacy 1-region inline
  `Snapshot` bound end-to-end without fixed-capacity limits.
- **SQUALR-TESTS-NATIVE-PSI-AGREEMENT.** Compare the full headless
  application on native Linux and Psi after the host and synchronization
  checks below pass.
- **CROSS-HOST-NATIVE-TARGETS.** Add the Windows CLI entry leg.
  Verify the settings storage profile and TUI persistence on native macOS.
  Resolve the macOS Documents folder for the default projects root.
  Port remaining filesystem operations to `WindowsFilesystemHost`. Complete non-Linux
  live OS process/memory target providers (`macos_*`, `windows_*`) and run
  native host verification across hosted targets.
- **TUI.** Add IPC launch and engine event refresh. Complete pane commands,
  summaries and entry lists beyond Plugins, Settings, Process Selector,
  Output and Project Explorer. Connect Struct Viewer to scan results and support
  combined selections, remaining field types and live value updates. Add
  memory and code viewer commands for items and symbols.
  Connect live item previews to virtual snapshots. Port activation to
  Windows and the project store to macOS. Verify successful item promotion
  on Windows once process opening is available. Lift the Windows process
  display name limit, match Unicode case folding in name queries and add
  process icons.
  Connect plugin changes to process activation.
  Verify interactive terminal modes and resize events on macOS and
  ARM64 hosts.
- **GUI.** Finish Output dispatch for the remaining command groups.
  Move window creation, resizing, pointer input, capture and presentation
  to Omega's portable window host. Preserve DPI, drag cancellation,
  double clicks, Unicode text measurement and the user-visible title.
  Replace native clipboard access with a portable service.
  Add the remaining item edits and live previews to Project Explorer.
  Support folder browsing on Linux and macOS.
  Add Struct Viewer runtime properties and scan result selection.
  Implement the remaining panes beyond Project Explorer, Struct Viewer,
  Output, Plugins and Settings.
  Connect plugin changes to process activation and engine events.
  Support keyboard navigation in the remaining panes,
  IME composition and Linux, macOS and Windows ARM64 presentation.
  Verify moving a live window between monitors with different DPIs.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Resolve the checker's unresolved memory accesses at Windows native
    boundaries. Omega `ad348961fb` stops the default desktop build in
    `windows_project_list.omg` at `default_root` and the `desktop_dpi_check`
    build in `windows_gdi.omg` at `label`. Both reproduce on `6e67452751`.
  - Recheck `squalr/input_tests.omg` with the README input list and
    `omega build --compare-tests`. On Windows x86-64, `ad348961fb`
    fails artifact inspection while matching a selected provider plan.
  - Stage 05 (`05_prepared-typed-trees-to-lowered-program`) `ForeignIdentity`
    ICE on standalone `squalr-engine-projects/build.omg`. The standalone
    `squalr-engine-api/build.omg` check needs a general binder or region
    proof for `SymbolicStructResolverLocalCallbacks` in
    `symbolic_struct_resolver.omg`.
  - Recheck Linux filesystem calling policy during package review.
  - Resolve Psi synchronization admission tag 38, fact 252 in the Windows
    CLI differential verifier. Reproduce with `omega run --target windows_x86_64
    --psi-work-budget 100000000 --run-allow ProgramLaunch
    tools/verify-cli-differential/build.omg -- --self-test`.
  - Verify typed project row allocations under Psi. On Windows, run
    `omega run --profile project_rows_check --target <target>
    --psi-work-budget 100000000 squalr-tui/build.omg` for `windows_x86_64`
    and `linux_x86_64`. Resolve tag 38, fact 252 at synchronization
    admission and recheck typed runs for fact 253.
  - Recheck `Vec::push` with a record containing an inline `[u8; 256]`
    name and two `u64` fields backed by a page resource. Resolve the
    `ForeignIdentity` run placement validation failure for `linux_x86_64`.
  - Resolve the native synchronization refusal for callback applications
    (machine 0, tag 152) when building `squalr-tests` for `linux_x86_64`.
    Recheck the earlier `VerifiedValueMissing(ValueId(8))` after admission.
  - Provide the missing Psi host binding for
    `LinuxStripThreadIo::pthread_create_strip` and verify headless execution.
