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
- **CLI-INPUT-PARITY.** Preserve OS error details on stdin read failures,
  HTTP name resolution and listener bind failures. Lift remaining
  command-specific token limits, symbolic struct bounds and field error
  length limits.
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
  Run the full desktop on native macOS. Verify project opening, item edits,
  settings and layout persistence, rendering and Unicode text measurement.
  Read RandR monitor scales on X11 and handle changes to XSettings
  and moves between monitors. Support scaling on macOS,
  fractional scaling on Wayland and moving between outputs on older
  Wayland compositors.
  Request the minimum client size on macOS.
  Verify resize, drag cancellation and double clicks on macOS.
  Preserve the X11 selection when a suspended `xclip` owner replies after
  the reader has timed out or Squalr has closed.
  Verify live editor copy and paste on Windows and macOS.
  Add the remaining project item editors for target properties and live
  previews in Project Explorer. Include registered plugin types in the
  Details Viewer type picker.
  Verify native folder selection on macOS and KDialog fallback on Linux.
  Test export folder opening in the Linux and macOS desktop sessions.
  Add Struct Viewer runtime properties and scan result selection.
  Supply runtime scalar values to Symbol Tree resolvers.
  Add chain node authoring to the resolver editor and Struct Viewer.
  Complete Element Scanner validation for instruction types, actions and
  result paging. Implement the remaining panes beyond Project
  Explorer, Struct Viewer, Symbol Tree, Symbol Layout Editor, Symbol Resolver Editor,
  Output, Plugins, Element Scanner and Settings.
  Connect plugin changes to process activation and engine events.
  Support keyboard navigation in the remaining panes,
  IME composition and Linux, macOS and Windows ARM64 presentation.
  Verify moving a live window between monitors with different DPIs.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Resolve proof search exhaustion in `hex_digit` in
    `symbolic_pointer_chain.omg` during `omega --check squalr-engine-api/build.omg`.
    Then recheck the earlier binder or region proof failure for
    `SymbolicStructResolverLocalCallbacks` in `symbolic_struct_resolver.omg`.
  - Recheck Linux filesystem calling policy during package review.
  - Resolve the native synchronization refusal for callback applications
    (machine 0, tag 152) when building `squalr-tests` for `linux_x86_64`.
    Recheck the earlier `VerifiedValueMissing(ValueId(8))` after admission.
  - Provide the missing Psi host binding for
    `LinuxStripThreadIo::pthread_create_strip` and verify headless execution.
