# Port execution

The target covers the pinned CLI, headless engine, TUI and GUI. See PORTING.md
and upstream.json.

- **NATIVE-CLI-AND-DIFFERENTIAL-VERIFICATION.** Finish comparing the native
  `linux_x86_64` CLI with pinned Rust revision
  `568aa7589b68b2fd4621cc66c6dde23fa14c7f50`. Cover pointer items and lift
  the 32-offset freeze target limit for project-item activation.
- **PROJECT-SYMBOLS.** Lift the module, layout, resolver and field limits,
  including 256-byte resolver IDs, 32-byte nested type identifiers and
  the path, link and name bounds on stored chains.
  Complete pointer-item promotion and include loaded module size hints
  when growing layouts. Lift the conflict count, key and metadata limits.
- **CLI-INPUT-PARITY.** Preserve OS error details on stdin read failures,
  HTTP name resolution and listener bind failures. Lift remaining
  command-specific token limits, symbolic struct bounds and field error
  length limits.
  Lift the five-comparison and four-type limits on element scan requests
  and their per-type execution plans.
  Verify command-specific request construction against the pinned definitions.
  Match the pinned scan result handlers' CLI formatting and log levels.
  Support concurrent HTTP clients and the pinned server's 30-second read
  timeout.
  Check serde_json error priority in the remaining HTTP command families
  as they move from text translation to typed decoding.
  Preserve global result indices between scans.
  Decode typed HTTP result requests for Freeze and SetProperty.
  Support result values wider than eight bytes in HTTP pages.
  Lift the registry's 256-byte limit on data type icon IDs.
  Serialize the remaining memory, scan and pointer scan HTTP responses
  beyond the fixed buffers. Preserve an icon supplied by an opened
  process in Open, Close and plugin replies and in process change events.
  Forward debugger, log, project, project item and task events through
  `GET /events` and support asynchronous delivery beyond the session's
  64-event queue.
  Lift the manager's 64-task limit and 256-byte registered ID limit.
- **PROJECT-STORAGE.** Move the remaining large project and command
  temporaries off the native stack. Lift the path, request path count,
  project item and total property field limits. Lift the 64-byte item
  type identifier limit and the 16,384-byte project metadata icon limit.
  Once the CLI fits the macOS loader stack, verify project selection and
  cancellation in the system dialog, export paths and folder opening.
  Lift the link count and serialized property limits on address and
  pointer items. Support indirect item targets.
  Refresh display values for requested paths in project item list snapshots.
- **UNBOUNDED-SNAPSHOT-MULTI-REGION-STORAGE.** Wire
  `LiveProcessRegionScanner` (`StripPool` 8-worker 256-bit SIMD +
  `VirtualMemoryByteBuffer` `OsPageMemory` pages) directly into
  `Snapshot` / `ElementScanRequestExecutor` / `ScanResultsListRequestExecutor`
  so live multi-region scans and repeated scans lift the legacy 1-region inline
  `Snapshot` bound end-to-end without fixed-capacity limits.
- **SQUALR-TESTS-NATIVE-PSI-AGREEMENT.** Compare the full headless
  application on native Linux and Psi after the host and synchronization
  checks below pass.
- **CROSS-HOST-NATIVE-TARGETS.** Connect the remaining Windows CLI command
  groups, including live scans, fresh process values, result edits, pointer scan
  start and validation, memory, patches
  and debugger commands. Support item activation, live writes and
  symbol plugin actions.
  Run the CLI on Windows ARM64.
  Verify settings storage, TUI persistence and the default project root
  with and without `HOME` on native macOS.
  Port remaining filesystem operations to `WindowsFilesystemHost`.
  Complete non-Linux live OS process/memory target providers (`macos_*`,
  `windows_*`) and run native host verification across hosted targets.
- **TUI.** Add IPC launch and refresh from remote engine events. Complete pane commands,
  summaries and entry lists beyond Plugins, Settings, Process Selector,
  Output and Project Explorer. Add freeze toggling and value commits for the
  selected result rows.
  Support property commits for single results and ranges in Struct
  Viewer, remaining field types and live value updates. Add
  memory and code viewer commands for items and symbols.
  Connect live item previews to virtual snapshots. Port activation to
  Windows and the project store to macOS.
  Clear memory and code viewer state on process changes as those
  panes come online.
  Verify interactive terminal modes and resize events on macOS and
  ARM64 hosts.
- **GUI.** Finish Output dispatch for the remaining commands, including
  project item activation and value writes.
  Revisit [Manuscript](https://github.com/CathedralOS/Manuscript/blob/main/DESIGN.md),
  [Illumination](https://github.com/CathedralOS/Illumination/blob/main/DESIGN.md)
  and [Scribe](https://github.com/CathedralOS/Scribe/blob/main/DESIGN.md)
  as their other consumers mature. Check that pinned Git dependencies work
  from a clean checkout. Compare one control's pixels, text measurement
  and hit testing at multiple scales before expanding adoption.
  Port the macOS process provider.
  Run the full desktop on native macOS. Verify project opening, item edits,
  settings and layout persistence, rendering and Unicode text measurement.
  Update the X11 scale on XSettings changes and moves between monitors.
  Support scaling on macOS, fractional scaling on Wayland and moving
  between outputs on older Wayland compositors.
  Verify resizing down to the 512 × 256 minimum client size, drag
  cancellation and double clicks on macOS.
  Preserve the X11 selection when a suspended `xclip` owner replies after
  the reader has timed out or Squalr has closed.
  Verify live editor copy and paste on Windows and macOS.
  Add live previews in Project Explorer.
  Verify native folder selection on macOS and KDialog fallback on Linux.
  Test export folder opening in the Linux and macOS desktop sessions.
  Add Struct Viewer runtime properties.
  Supply runtime scalar values to Symbol Tree resolvers.
  Lift the 64-address freeze limit.
  Lift the snapshot's limit of 64 disjoint deletion ranges and the
  64-filter limit on the surviving spans of each type.
  Lift the 64-row desktop and terminal table limits, including selection
  and timer refresh. Support variable-width result values.
  Move scans, result refreshes and freeze updates off the desktop event thread.
  Enable scans on Windows and macOS when
  the native providers support opening and reading a process.
  Move Memory Viewer reads off the event thread, lift the 64-page and
  module limits and enable Windows and macOS byte providers.
  Finish Memory Viewer editing and paste support.
  Support long selections across cache windows.
  Finish Code Viewer editing, paste and breakpoint actions.
  Extend x86 instruction coverage and supply address-aware ARM, Thumb
  and PowerPC block disassembly with branch targets.
  Implement Debugger Trace and Pointer Scanner.
  Connect live memory view instances to the session's active plugin ID.
  Support keyboard navigation in the remaining panes,
  IME composition and Linux, macOS and Windows ARM64 presentation.
  Run the full desktop and `desktop_render` checks on Windows ARM64.
  Verify moving a live window between monitors with different DPIs.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Recheck the workspace with the Omega-written compiler when it can build
    all packages under the [terminal dispatch rules](https://github.com/CathedralOS/Omega/issues/29279).
  - Recheck Linux filesystem calling policy during package review.
  - Restore `omega packages update --target windows_x86_64 --offline` in
    `squalr-engine-api`. Review stops at `SnapshotRegionFilterEquality` when
    retaining its conformance. Recheck `tools/verify-instructions` afterward.
  - Provide the missing Psi host binding for
    `LinuxStripThreadIo::pthread_create_strip` and verify headless execution.
