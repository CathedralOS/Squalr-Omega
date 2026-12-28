# Port execution

The target covers the pinned CLI, headless engine, TUI and GUI. See PORTING.md
and upstream.json.

- **NATIVE-CLI-AND-DIFFERENTIAL-VERIFICATION.** Finish comparing the native
  `linux_x86_64` CLI with pinned Rust revision
  `568aa7589b68b2fd4621cc66c6dde23fa14c7f50`. Cover pointer items and lift
  the 32-offset freeze target limit for project-item activation.
  Supply Linux process icons through the engine and lift the 64-ID request and
  16,384-byte RGBA image limits.
- **PROJECT-SYMBOLS.** Lift the module, layout, resolver and field limits,
  including 256-byte resolver IDs, 32-byte nested type identifiers and
  the path, link and name bounds on stored chains.
- **CLI-INPUT-PARITY.** Preserve OS error details on stdin read failures,
  HTTP name resolution and listener bind failures. Lift remaining
  command-specific token limits, symbolic struct bounds and field error
  length limits.
  Lift the five-comparison and four-type limits on element scan requests
  and their per-type execution plans.
  Verify command-specific request construction against the pinned definitions.
  Support concurrent HTTP clients and the pinned server's 30-second read
  timeout.
  Match serde_json error priority for remaining multiply invalid inputs,
  including malformed command tags and nested settings commands.
  Preserve omitted, empty and populated `data_type_filters` in HTTP
  Results List and Query requests and return per-type counts in replies.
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
  groups, including live scans, results, memory, patches
  and debugger commands. Support adding scan results to projects, item
  activation, live writes and symbol plugin actions.
  Run the CLI on Windows ARM64.
  Verify settings storage, TUI persistence and the default project root
  with and without `HOME` on native macOS.
  Port remaining filesystem operations to `WindowsFilesystemHost`. Complete non-Linux
  live OS process/memory target providers (`macos_*`, `windows_*`) and run
  native host verification across hosted targets.
- **TUI.** Add IPC launch and engine event refresh. Complete pane commands,
  summaries and entry lists beyond Plugins, Settings, Process Selector,
  Output and Project Explorer. Connect Struct Viewer to scan results and support
  combined selections, remaining field types and live value updates. Add
  memory and code viewer commands for items and symbols.
  Connect live item previews to virtual snapshots. Port activation to
  Windows and the project store to macOS. Grow the TUI process rows
  and visible indices beyond 16,384 entries. Lift the Windows process
  display name limit, match Unicode case folding in name queries and
  add process icons.
  Connect plugin changes to process activation.
  Verify interactive terminal modes and resize events on macOS and
  ARM64 hosts.
- **GUI.** Finish Output dispatch for the remaining command groups.
  Revisit [Manuscript](https://github.com/CathedralOS/Manuscript/blob/main/DESIGN.md),
  [Illumination](https://github.com/CathedralOS/Illumination/blob/main/DESIGN.md)
  and [Scribe](https://github.com/CathedralOS/Scribe/blob/main/DESIGN.md)
  as their other consumers mature. Check that pinned Git dependencies work
  from a clean checkout. Compare one control's pixels, text measurement
  and hit testing at multiple scales before expanding adoption.
  Port the macOS process provider.
  Run the full desktop on native macOS. Verify project opening, item edits,
  settings and layout persistence, rendering and Unicode text measurement.
  Read RandR monitor scales on X11 and handle changes to XSettings
  and moves between monitors. Support scaling on macOS,
  fractional scaling on Wayland and moving between outputs on older
  Wayland compositors.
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
  Lift the snapshot's 64-index pending deletion limit.
  Lift the 64-row engine page limit and support variable-width values.
  Move scans, result refreshes and freeze updates off the desktop event thread.
  Enable scans on Windows and macOS when
  the native providers support opening and reading a process.
  Move Memory Viewer reads off the event thread, lift the 64-page and
  module limits and enable Windows and macOS byte providers.
  Finish Memory Viewer editing, clipboard and project actions, array and
  pointer interpretations, long selections and the vertical scrollbar.
  Finish Code Viewer editing, clipboard, breakpoint and project actions.
  Extend x86 instruction coverage and supply address-aware ARM, Thumb
  and PowerPC block disassembly with branch targets.
  Implement Debugger Trace and Pointer Scanner.
  Connect plugin changes to process activation and engine events.
  Support keyboard navigation in the remaining panes,
  IME composition and Linux, macOS and Windows ARM64 presentation.
  Verify moving a live window between monitors with different DPIs.
- **UPSTREAM-OMEGA-COMPILER-BLOCKERS.** Track and clear remaining upstream
  `CathedralOS/Omega` issues affecting standalone package checks and execution:
  - Recheck `omega build --target windows_arm64 squalr/build.omg` and the
    `desktop_render` profile after Omega fixes `ObligationUnknownInPsi`.
    Both stop in native verification on Omega 486afbb945f4d, before PE emission.
    Run both executables on Windows ARM64.
  - Recheck the workspace with the Omega-written compiler when it can build
    all packages under the [terminal dispatch rules](https://github.com/CathedralOS/Omega/issues/29279).
  - Recheck Linux filesystem calling policy during package review.
  - Restore `omega packages update --target windows_x86_64 --offline` in
    `squalr-engine-api`. Review stops at `SnapshotRegionFilterEquality` when
    retaining its conformance. Recheck `tools/verify-instructions` afterward.
  - Provide the missing Psi host binding for
    `LinuxStripThreadIo::pthread_create_strip` and verify headless execution.
