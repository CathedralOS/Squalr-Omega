# Port contract

## Parity means

Port Squalr's CLI and headless engine first, then its terminal and graphical frontends.
Preserve command/request/response behavior, scan comparisons and numeric edge
cases, address/stride geometry, snapshots, repeated scans, result ordering,
pagination, cancellations and partial target-read failures. Preserve performance
architecture: RLE filters, independently produced result batches, shared snapshot
storage, scalar/SIMD dispatch and region-level parallel work.

Squalr queries the logical CPU count through `system/thread`. The scan
planner bounds the requested partition count to 1–64 and honors the
single-threaded setting. Omega's hosted `strip_pool` package owns native
thread startup and the eight reusable worker slots. The scan packages
select Squalr's SIMD task for each host and keep its per-strip output.

Rust-specific async, trait-object, closure and allocation spellings may translate
to Omega's ordinary mechanisms. Such translation is not permission to weaken a
contract, serially flatten output or delete a supported mode. Unavailable library
or compiler facilities are named blockers, not successful placeholder methods.

The workspace includes the internal dependency closure of the CLI, including
its built-in plugin aggregator. Keep the TUI and GUI as separate consumers of
the shared engine. Route third-party functionality through ordinary Omega
packages and implement each replacement alongside a real consumer. Use
software rendering for graphical views.

The CLI shares argument parsing, the command loop, HTTP IPC and response
formatting across Windows, Linux and macOS. Windows uses the engine's
executable-relative settings store and the same project directory rules
as the desktop. The command wire runs invocation middleware before choosing
an executor and publishes each delivered response to the session listeners.
Settings changes are flushed before the CLI or HTTP client gets the reply.

The Windows CLI supports Settings, Plugins, Registry, Trackable Tasks,
process listing with optional icons, opening and closing, project lifecycle and item edits,
and symbol catalog commands. The Windows CLI and desktop Output share
the session executors for scan reset and pointer scan summary, expansion
and reset. Both support List, Query, Refresh and Delete on stored results.
Process handles support queries only.
A recognized command without a
Windows executor, such as a live scan, fails a one-shot invocation, reports
the error in the interactive loop, or returns HTTP 501 for a valid IPC
request. A middleware rejection or suppressed reply retains the original
mailbox behavior.

Windows CLI item changes use the desktop's command path rules. The CLI
can also promote items to symbols, strip resolved names from pointer
chains, and edit modules, claims, layouts and resolvers. Explicit
`--property target_data` updates can store unresolved names. The viewer
still presents the address editor in place of the serialized field.
The Windows Add executor resolves stored result references against the
session snapshot, writes each address item with the same exclusive file
writer as Create, and saves the manifest order once per batch. It requires
an existing destination under `project_items`. If a write fails, previously
published items remain visible and the command reports failure.
The Windows CLI sends activation requests to the shared project executor.
Live freezes, value writes and target-dependent symbol plugin actions
require additional Windows support.

The desktop and TUI each own a page-backed standalone engine. Its log
dispatcher keeps the latest 4096 events, matching the pinned
`LogHistoryAppender` retention limit. Local and forwarded records use
the same ring. Inserting an event replaces at most one older record.
The Rust dispatchers share a process-wide history. Here each standalone
session owns its history and clears it at initialization. Space for all
4096 event slots is part of the engine allocation. Messages and targets
still use the event format's 512-byte and 256-byte limits.

The desktop and TUI call the engine's startup logger once, before the
first frame. As in [SqualrEngine::initialize](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/squalr_engine.rs#L95-L108),
the three Info records carry the startup notice, CPU vector width and
a message chosen from the pinned list. Omega's `cpu_supports` selects
the feature in Rust's priority order for the executing architecture.
The log describes hardware support, independent of the instructions
chosen for any particular operation.

The message selector uses 16 bytes from Omega's system random service.
It sets the UUID v4 version and variant bits, then computes the same
little-endian remainder as Rust one byte at a time. If the host random
service fails, the first entry is used. CLI output stays unchanged.

The Windows Project Explorer follows the pinned project list executor.
It enumerates immediate child directories in filesystem order and uses
the shared ProjectInfo decoder on each `project.json`. Both the desktop
and the TUI read `project_settings.json` beside the executable on each
refresh. If the file is absent, unreadable or invalid, the reader uses
[SHGetFolderPathW](https://learn.microsoft.com/en-us/windows/win32/api/shlobj_core/nf-shlobj_core-shgetfolderpathw)
to find Documents and appends `Squalr`, with `./Squalr` as the fallback.
Listing does not create directories. The Windows document reader skips
metadata files that are reparse points.

The desktop queues the first listing and subsequent refreshes. As in
the pinned Rust selector, the current rows stay available until the
replacement arrives. A worker owns a snapshot of the directory settings,
its own ProjectInfo scratch space and a second set of rows. It counts
every valid project, grows the rows if necessary and retries the read
without repeating a create, rename or delete. The desktop and TUI share
the growable path storage. Each path still has a 512-byte limit.

The desktop serializes project list reads and opens on one native worker.
Overlapping list requests share one follow-up read. The pump joins before
swapping rows, selecting a saved directory, reporting an error or printing
names for Output. It also joins on shutdown.

List activation, folder selection and Output use the same
[open request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project/open/project_open_request_executor.rs).
The worker resolves the path and loads metadata and items into private
pages. Only the event thread installs a complete tree, applies plugin
settings, synchronizes the symbol catalog and updates the folder watcher.
An unreadable project leaves the active one in place. A newer open
supersedes a pending one. Closing revokes a pending open even if its read
has already finished. The Rust executor holds the project write lock
during loading. The Omega desktop keeps the previous tree visible and
rejects conflicting Output commands until the new project is ready.

The [rename executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project/rename/project_rename_request_executor.rs)
reloads an open project after moving its folder. On the desktop, the
move stops the old watcher and hides the old tree immediately. The
project worker reads the renamed folder. Output waits for publication
before reporting a successful reload. Closing or opening another project
discards a pending reload. A failed reload leaves the folder at its new
path and closes the project. Renaming a different folder leaves the
open project alone.

The native folder dialog, metadata reads during the move, writes and
preview reads can still block the desktop. CLI and TUI opens and renames
stay synchronous.

The selector draws rows starting at the top of the viewport. It keeps
the selected file path separately so a refresh can find it at a new
position or clear the selection if the file disappeared.

Desktop project rows resolve layout names before primitive type names
and use the element icon for an array. They read `evaluated_pointer_path`
and `freeze_data_value_interpreter` from the item's saved properties.
Live refresh and editing through the value cell remain open. Item rows
match the pinned view's 28-pixel height. The saved project list keeps
its 32-pixel rows and separate edit buttons.

Project Explorer uses the pinned Add and Close icons. The software
toolbar retains the project name and operation errors between them.
The row highlight excludes the scrollbar. A pointer path tooltip
can extend across docks and wraps the path below the item name. It
borrows the current project entry during painting and stores no path
in the hover state. The project item menu keeps distinct Cut, Copy
and Paste symbols where the pinned menu uses the same unknown-type icon.

The desktop Details Viewer borrows the first selected project
item's fields. It checks the slot against the stored path and uses the
intersection of field names for multiple selected rows in tree order.
It omits hidden target and address bookkeeping fields according to
`ProjectItemDetailsProjection`. The viewer shares the TUI field display
code. Each word starts with the full Unicode uppercase mapping from
the pinned Rust toolchain. The remaining bytes keep their original
case. Only the displayed label changes. The desktop does not yet
synthesize runtime fields.

For a nested property the pinned `ProjectItemDetailsProjection` uses
`ValuedStruct::get_display_string(false)`. At this revision a scalar
field contributes an empty string. A nested field contributes braces
around its contents, with commas between siblings. For example, two
scalar children appear as a single comma. The desktop follows this
format and the TUI keeps the pinned `<nested>` marker. Both viewers
block direct edits to a nested property.

Both viewers use the format order from the pinned primitive types.
Integers and floats offer binary, decimal and hexadecimal. Booleans
put the word format first, including for read-only lists. The field’s
type determines the choices even after switching to a numeric display.
A numeric field named `address` starts in hexadecimal on Windows. A
format choice lasts until the viewer rebuilds the selection.

The desktop format menu opens over the other docks, aligned with the
value field. Like the pinned [data value box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_view.rs)
it shows one checked format and a second group for writable values.
The software renderer keeps short text labels beside the format icons
and uses a 330-pixel minimum width when space permits to fit the saved
value previews. The rows are 28 logical pixels high unless the entire
client is shorter than the menu.

The two actions describe what the pinned [conversion handler](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_convert_item_view.rs)
does. **Use saved** loads the stored representation. **Read text as**
changes the format while keeping the digits, selection and caret. Outside
an edit, the latter opens a draft from the current display. Only writable
fields offer this action. The pinned viewer also saves a display
preference on address and pointer items. Windows Output and the Linux
CLI can edit `freeze_display_format` directly. The viewer uses the same
property for the typed value preview.

The desktop uses the searchable type selector for a writable text
property named `symbolic_struct_definition_reference`. As in the pinned
[type selection callback](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_entry_view.rs#L158-L180),
a changed type produces a new declaration with the first selected
item's container and active condition. Count and display expressions,
format and offset revert to the constructor defaults. Choosing the
same type skips the write. The port also retains F2 for direct edits.
Plain references accept IDs up to 256 bytes. A type embedded in an
array or another compound declaration has the existing 32-byte limit.

The project item picker follows the pinned
[order of available types](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_entry_view.rs#L375-L393).
It reads up to 128 descriptors from the session registry and appends
up to 128 saved layouts, skipping IDs already in the registry.
A registry refresh closes an open project type picker so a click cannot
apply an option from a different generation.

The Details Viewer uses the same combo box as the layout editor for
layout fields, resolver nodes and writable project data types. Like the
[pinned combo box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/combo_box/combo_box_view.rs),
the whole button accepts a click and shows its label on hover while closed.
The port keeps the arrow usable when the caption cannot fit. A release
opens the list only if the original row, selection and visible button
bounds still match. Project types use the
[element label](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_type_selector/data_type_selector_view.rs).
F2 or a double-click on the property name opens the complete declaration.

The [pinned Struct Viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/view_data/struct_viewer_view_data.rs#L862-L923)
adds **Container Type** after a readable data type declaration and **Array
Size** for arrays. The desktop derives both rows from the same stored
property. They inherit its write permissions and leave room for all 64
stored fields. Element and Array are the two container choices. The size
uses the unsigned 64-bit value editor. Arrays without a fixed length show
one until the user chooses a size. A zero length is raised to one.

The [Rust edit](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/view_data/struct_viewer_view_data.rs#L495-L524)
constructs a fresh field definition. Omega keeps the first item's
`active resolver(...)` condition when changing mode or size so a
container edit cannot silently remove its union condition. Like the
type selector, a batch applies one declaration to all selected items.
Selecting the current mode leaves the original declaration untouched.

The Details Viewer dropdowns use the client area so a short or narrow
dock can still show search and the option list. The searchable lists
follow the [Rust sizing rules](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_entry_view.rs)
for 28-pixel rows, up to twelve visible choices and a width of 240 to
640 logical pixels when the client permits. The port measures labels
once per opening and scale change. It reserves extra space for icons,
the current check mark and the type source column. Filtering keeps the
measured width. Dragging the scrollbar changes the visible rows without
changing the highlighted option. A pointer release applies only if the
same option is still under the pointer in its original rectangle.

Clicking another writable project value starts a draft with its text selected.
The pinned viewer shows a 28-pixel check mark on every writable value.
The port shows it during an edit and ignores a second click from the
opening double-click if the button has appeared under the pointer.
Symbol edits apply to their draft. Project edits use the same dispatcher
as Enter. Drawing and pointer selection share the text bounds, excluding
both buttons and the gaps between them. At 97 logical pixels the value
column fits the input, a compact format label and the check mark. Below
that width the format selector takes priority and Enter still submits.

Like the pinned details callback, the editor parses one value from the
first field and applies it to the selected paths in tree order. It
checks every path, slot and selected row again before the first write.
Windows uses the TUI parser and publishes each file separately. A file
error leaves earlier writes in place and the editor tries the remaining
files. The Rust command modifies the project in memory and saves once.
For ordinary properties its applier can replace the stored type. Windows
requires writable fields with the same type and numeric element count.
The Windows write path decodes the stored value again before replacing
it. If its element count has changed since selection, the write fails.

Both viewers derive the numeric element count from the stored byte
length and the primitive width. As in the pinned `PrimitiveDataTypeNumeric`,
arrays split on commas and Unicode whitespace, ignore empty parts and
require the fixed count before conversion. Each element uses the scalar
codec and byte order. The integer bit parsers retain the signed maximum
check from `BaseSystemConversions`. Float decimal arrays share the existing
scalar precision limits. Both the stored value and edit buffer are
limited to 4,096 bytes. Partial elements and Boolean arrays are read-only.

The Boolean codec follows the pinned `PrimitiveDataTypeBool`. Each
complete primitive is true if any of its bytes is nonzero. Word previews
show `true` or `false`, while binary, decimal and hexadecimal show `1`
or `0`. The pinned codec uses the remainder of the byte count for its
container metadata. Complete lists therefore carry `ContainerType::None`.
Both viewers show every element and refuse to replace a list with the
single value the parser accepts.

Boolean input trims Unicode whitespace and validates all digits before
writing a canonical zero or one. In Boolean and string formats the
parser also accepts the words, ignoring ASCII case. A numeric token
can exceed the storage width because only zero versus nonzero matters.

Both viewers use the pinned `DataTypeStringUtf8` rules for display and
for the initial draft. Lookup uses the base name of the type. As in
`DataTypeRef::has_flag`, flags are comma-separated, trimmed and
case-sensitive. Only `null_terminated` stops decoding at the first zero
byte. The decoder replaces each invalid sequence with U+FFFD, consuming
the valid prefix of an incomplete scalar and leaving the next character
for the following step. If expansion would exceed the 4,096-byte display
buffer, the codec reports an error instead of returning a partial string.

The editors follow the [pinned string conversion](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/data_types/built_in_types/primitive_data_type_string.rs#L15-L31)
by encoding edits with the field's codec. The port also supports the
UTF-16, Shift JIS and Windows-1252 types in Omega. Plain
`string_utf16` uses little-endian code units. The editor preserves
the type identifier and its flags, with no added terminator. An edit
fails if a character has no representation or the encoded value exceeds
4,096 bytes. Type identifiers still have a 32-byte limit.

Names use the Project Explorer rename command. A batch retains the
returned paths across project reloads and restores the selection after
the last rename. Batch edits require files. Rust skips directory names
during a details edit. Windows allows a single folder rename.

The Windows desktop and TUI share the engine's create and rename
executors. The desktop reserves a unique `New Project` directory and
starts inline rename, following the pinned selector. The TUI asks for
a name first. A named create accepts an empty directory. Both paths
publish the default metadata from a new sibling temporary file without
replacing an existing `project.json`. Creation leaves the project closed.
The pinned serializer materializes the item directory on open.

The desktop project name editor follows the pinned
`ProjectSelectorViewData::validate_project_name` before submission. It
checks the trimmed name against every listed project, including rows
outside the viewport. Comparison ignores ASCII case. A match with the
current name closes the editor without a filesystem request. The compact
toolbar uses shorter validation messages than the Rust takeover view.
The Windows restriction on trailing periods also applies during editing.

Rename validates the selected folder and metadata again, then moves
the whole directory without replacing a destination. Windows rejects
names with path separators, control characters, reserved punctuation
or a trailing dot or space. The selector trims surrounding whitespace.
If the resolved directory is the open project, the engine reloads it
at its new path, updates the watch and publishes the changed tree.
As in the pinned rename executor, a failed reload leaves the rename
in place and closes the project. Windows also refuses moves involving
an ancestor or descendant of the open project.

Windows opens a project by its directory or by name under the configured
root. Without either argument it tries the root itself, as in the pinned
open executor. The engine rereads the metadata and stages the entire tree before
installing the project. Like the pinned loader, it creates a missing
`project_items` folder, visits directories, accepts JSON extensions
regardless of ASCII case and fails the load on an unreadable or malformed
item. The Windows walker queues directory indices in the existing loader
workspace and closes each directory before reading the next. It refuses
reparse roots and skips nested reparse points where Rust follows links.
The current bounds are 256 items including the root and 512 bytes per
path. A failed read leaves the active project intact. File change
monitoring is still pending.

The desktop selects its folder provider at build time. On Windows it owns
the modal folder picker so the system dialog
can use the main window as its owner. The pinned Rust engine opens the
dialog inside the request executor. Here the desktop resolves the
selected folder and sends the usual directory request. A cancelled
dialog leaves the list and selection alone. The open tree takes its
title from the chosen directory, which can be outside the saved list.
Windows create, rename and open reserve space for `/project_items`,
which is one byte longer than `/project.json`. A directory can occupy
498 UTF-8 bytes plus an optional trailing slash or backslash. Older
499-byte paths that only fit the metadata file can still be listed,
renamed to a shorter path or deleted.
Windows can reject the item directory path even when it can read the
metadata beside that directory. The Windows executors resolve the
existing project directory and use its extended path for the metadata
file, its temporary file and the item root. Project keys retain their
original spelling. The host still has to accept the project directory
itself and any nested item paths.

The desktop opens the selected project on double-click or keyboard
activation. As in the pinned [project list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_selector/project_entry_view.rs),
the project name and pencil handle separate clicks. Selecting or
opening a project requires a release on the same visible row. Refreshing
the list invalidates a held click even if the new row has the same
position. The port also shows the project path when a name is clipped.

The engine builds the same manifest-ordered path graph for
the desktop and terminal. Both views walk visible rows in preorder and
retain the properties in the session. The desktop caches the item labels
and hides the synthetic root even for an empty project, matching the
pinned desktop tree. The worker loads the tree. The message pump
publishes it and handles Close. The Add menu resolves the selected directory, the selected file's
parent or the hidden root. The empty-space menu always targets the root.
Both offer New Address and New Folder. The former uses address zero and
an empty module name, with the engine defaults for the other properties.
The latter picks the first available numbered name among the siblings.
The desktop selects each new item by path, expands its ancestors and
preserves the other expanded branches.

Project Explorer tracks the focused item and range anchor by graph node.
Clicking a folder arrow rebuilds the visible rows without selecting the
folder. The arrow, a double-click on the name to start renaming, and
the item menu all wait for release on the original target. A tree
rebuild invalidates these clicks. The menu checks its node, destination
and available commands so a change in Paste availability cannot
retarget a click to Delete. A row click applies its selection modifiers
on release over the pressed row. A tree rebuild cancels a pending row
click or drag.

Project Explorer and Symbol Tree share the 28-pixel row geometry from
the [pinned project item view](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_item_entry_view.rs).
Each arrow is 10 pixels across with a 14-pixel square click target.
The project tree indents each level by 18 pixels until it needs the
space for the name. The [inline name field](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_item_inline_rename_view.rs)
is 22 pixels high and ends eight pixels before the content edge.
The renderer and click handling both exclude the scrollbar and its gap.
Each row has an 18-pixel checkbox four pixels before the icon. When fewer
than 72 pixels remain for editing, the field extends across the icon.

The [pinned hierarchy](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_view.rs#L585-L605)
applies a selected item's new check state to the visible selection in
tree order. An unselected item toggles independently. Space activates
a mixed selection. The desktop borrows the selected paths from the
hierarchy graph during synchronous execution, so the CLI string buffer
does not constrain this selection. A changed tree revision or stale path
cancels the action. Drawing reads the current item flags directly from
the engine. A freeze failure leaves the changed flags visible and adds
a warning in the toolbar and Output.

Reopening a branch restores its selection until another selection
is made. Shift+Up and Shift+Down replace the current selection with the
visible range from the anchor, even when Ctrl is held. Ctrl+Shift-click
adds a range instead. Repeated arrow presses follow the focused row.
If a refresh removes the anchor, the next range starts at the surviving
focused item.

The desktop extends the [pinned arrow shortcuts](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_view.rs#L325-L361)
so keyboard users can select across long trees without stepping through
every row. Shift with Home, End, Page Up or Page Down follows the same
range rules. Ctrl+A (Command+A on macOS) selects from the first row to
the last, skipping descendants of collapsed folders.

As in the [pinned hierarchy](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/view_data/project_hierarchy_view_data.rs),
dragging a selected row carries the visible selection in tree order.
Dragging an unselected row carries only that row, even with Ctrl or Shift
held. The drop marker and planner use the same rule. The pinned seven-pixel
bands choose insertion before or after a sibling. The middle of a folder
targets its contents. Space below the rows targets the root after its
last child outside the drag group.

The [pinned list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_list_view.rs#L551-L633)
paints the empty part of the viewport for a root drop. The marker follows
the hovered row or gap independently of the sibling used for ordering.
Folders and the root gap use the selection tint and an inside border.
Sibling insertions use a three-point line with caps inset eight points
from the sides. The viewport clips the caps at the toolbar and scroll
track. If the list is too narrow for both insets, the line spans the
available width.

After a drop the tree keeps selection, focus and the range anchor by
visible path. If the focused path disappears, the first remaining selected
row takes focus. Moving items into a closed folder leaves it closed.
Pasting cut items still reveals and selects the pasted paths.

The desktop stages the new sibling order before dispatch, moves items
from other parents, then commits that order only if all moves succeeded.
Items already in the target directory participate in ordering without
a redundant rename. A drop can move at most 64 paths between directories.
The planner rejects an oversized request before the first rename.

The Windows tree follows the pinned keyboard clipboard controller.
Project Explorer and the text editors share the Windows clipboard
shortcuts from egui-winit 0.33.3. Shift+Delete cuts and plain Delete
still requests confirmation in the tree. The tree accepts Shift+Insert
even when the system text clipboard is empty, since project items use
the open project's own clipboard.
Copy and cut capture the outermost selected rows in visible tree order.
The clipboard holds indices into the current graph. Each refresh remaps
them by path, retaining renamed branches and dropping missing items.
Closing the project or switching to another project clears the clipboard.
The existing 64-source request limit applies after removing descendants.
An oversized selection fails as a whole.

Keyboard paste uses the selected directory, the selected file's parent,
or the hidden root. It selects the pasted paths and focuses the first.
The desktop sends both the source and destination of a copy relative to
the project directory, starting with `project_items`. This lets the Linux
executor resolve each path once even when the projects root is relative.
The planner rejects keys outside the active item root before copying.
Copying into the source folder uses the same snapshot as Output.
Pasting a cut into a directory skips items already there and folders
containing the target.
A failed move leaves the remaining sources available to retry.
The empty-space menu offers Paste only when at least one item can be
copied or moved to the root.

The row menu preserves the selection. Cut, Copy and Delete take the
selected rows in tree order if the clicked row belongs to the selection.
Otherwise they take only that row. A file target inserts the pasted roots
immediately after it. A cut skips the target itself, moves only items
from other parents and orders the resulting siblings in one request.
Copy uses the paths returned by the duplicate executor so the saved order
includes any collision suffixes. The Windows port also opens the menu
with the Menu key or Shift+F10. Runtime actions are pending.

Explorer and Output share the engine's symbol promotion executor.
The [pinned promotion service](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/services/projects/project_item_symbol_promotion.rs)
compares the name, layout and locator before counting reuse. Omega stores
both absolute and module-relative addresses as claims. A new claim records
`source.project_item_path` and `source.project_item_type`. Exact reuse keeps
the saved metadata. Other names in the same scope, including module fields,
reserve their spelling. A collision takes the first free decimal suffix
starting at `_0`.

For a module-relative address the port replaces a numeric offset with the name
only when that name resolves back to the original offset. It preserves
the stored pointer size. A conflicting entry stays unchanged until an
explicit overwrite. Explorer retries the captured paths after confirmation
and rejects a stale tree revision. A mixed selection containing a symbolic
address can offer stripping but cannot promote the other rows.

The module root grows to cover the promoted field. Placement follows the
smallest enclosing child layout, breaking ties by layout ID. Arrays use
the offset within the element. A field at the same offset can be replaced.
A partial overlap leaves the other field intact and reports a warning
while the claim is saved. The port uses the existing module size and the
field's end offset. Rust also considers the loaded module size.

The port currently handles direct addresses. Rust also resolves pointer
items. Claim metadata values can hold a 512-byte path. The port retains
the 64-path request limit, 32-conflict response limit and 256-byte conflict
key limit. If the full set cannot be displayed, Explorer reports the limit
and suppresses the overwrite prompt.

Like the [pinned row menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_project_item_context_menu_view.rs),
Explorer offers **Strip Symbol Information** before the creation commands
if any target has a fully resolvable symbolic offset chain. Explorer uses
the same selection rule as Cut and checks each target on a private copy.
It sends only eligible items to the shared `project-items strip-symbol`
executor, so other selected rows do not consume the 64-path allowance.
Larger eligible selections are refused as a whole. Explorer and Output
preserve the selected rows and refresh Struct Viewer after a change.

F2 and double-clicking the item name follow the pinned single-item rename
workflow. The editor selects just that row, highlights the display name and
accepts Enter or Escape. The port also exposes Save and Cancel in the
pane header. Rejected names stay editable. Successful renames remap
expanded paths before the refresh so nested branches stay open.

The desktop Delete prompt captures the selected paths in visible tree
order. Like the [pinned hierarchy view](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_takeover_host_view.rs),
it centers filenames in a scrolling list up to 160 logical pixels high.
The frame gives way to a plain title below 220 pixels wide or 158 high.
The port also shows the selected count, warns about folder contents
when the selection includes a directory and shows the captured
project-relative path on hover. Keyboard paging scrolls the review
independently of the tree.
Enter confirms the initial Delete choice. Escape and Backspace cancel.
The port requires the warning and actions to fit in the pane before
accepting confirmation. Oversized selections are refused as a whole.
The desktop checks the project root again before submitting the captured
selection.

The Windows New Folder action takes one valid Windows name under a loaded
project directory. The executor checks the ancestors again before
creating a child, reloads the tree and normalizes its order. It updates
only `manifest.sort_order` in the original metadata through an exclusive
`project.tmp` sibling. A failed load or save keeps the previous tree and
tries to remove only the newly created empty directory. The Rust command
allows recursive parent creation and leaves new directories on failure.

Saved project rows follow the pinned `ProjectEntryView`. Cancel and Save
precede the inline rename field. Their 36-pixel hit areas shrink together
in narrow panes. As in `ProjectSelectorViewData::select_project`, choosing
another row discards the draft. Clicking another row's pencil opens
**Edit project** for that folder. Delete discards the draft and asks for
confirmation using the original name. Both editors share validation and
send the same rename request.

[Edit project](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_selector/project_edit_take_over_view.rs)
keeps the 32-pixel header and 260-pixel maximum field width at normal
sizes. To keep validation readable in short docks, the port drops the
Name label first, then uses a single row when the header no longer fits.
The field gets an error underline and the disabled check mark explains
why Save is unavailable. Tab cycles through the name, Save, Cancel and
Delete, skipping disabled or hidden buttons. The event pump rechecks
the draft against the current list before activation even when text entry
and Enter arrive between paints. The rename handler validates again.

The port keeps its folder markers and two toolbar shortcuts for Rename
and Delete outside inline editing. Refresh, Browse and New discard the
inline draft before starting a request. The software renderer draws the
pinned 16×16 icons from packed palette rows.

The [project delete confirmation](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_selector/project_delete_confirmation_take_over_view.rs)
shows the directory from the captured selection, excluding the metadata
filename. The software view reserves up to four lines for the path and
offers a tooltip over the directory. Below 240 logical pixels wide or
266 high, it drops the group border to keep the warning and buttons in
view. Below 190 wide or 138 high, neither Enter nor a click can confirm.
The item list keeps its own scroll position and shares the action buttons.

The desktop Symbol Tree reads the project's catalog and routes create,
rename and delete through the project symbol executors. The pane keeps
root names, expansion state and layout sizes. It borrows the catalog to
build children for visible groups. Module-offset claims can supply a
root even without a module record. That root is read-only.

The [layout target lookup](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/symbol_tree/operations/edit_symbol_layout.rs)
prefers the row's own saved type. An expanded branch already identifies
the closest enclosing layout, so Omega follows the branch index for
nested fields. A direct child can fall back to the module's same-named
layout. A read-only tree row can still open a layout without gaining
Rename or Delete. The desktop checks the target again before switching tabs.

The [Rust action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_command_dispatcher.rs)
loads a draft from the catalog. Omega reuses the active edit for the same
layout and keeps another unfinished draft in place to avoid losing edits.
It displays a reminder in Symbol Tree to save or cancel that draft.

The [number boxes](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_take_over_view_helpers.rs)
for module size and field offset use the same parser. An explicit
`0b` or `0x` overrides the selected base. Both forms offer Binary,
Decimal and Hexadecimal in that order, with a check mark next to the
active interpretation.

In the pinned [format action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_convert_item_view.rs)
both groups set the format without changing the text when no display
values are supplied. These two Rust forms supply none. Omega keeps
the digits for **Interpret as**. For **Convert to** it previews and
rewrites the digits using the same value-preserving conversion as the
existing Left and Right shortcuts. This keeps a valid byte count or
offset unchanged when the user explicitly asks to convert. Invalid
numbers offer only the interpretation rows until they parse again.

The [pinned Define Field view](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_define_field_view.rs)
places the container and type selectors side by side. The software
renderer stacks them below 254 logical pixels of pane width. Forms
scroll independently of the tree and reveal the focused input on Tab.
The new module and field editors keep the action bar visible
when at least one input fits under it.

The [inline rename editor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_inline_rename_view.rs)
keeps the selected row in the scrolling list. It selects the current
name and trims the replacement on Enter. Empty and unchanged names
close the editor without sending a command. Omega keeps the pencil
shortcut and shows validation errors in the toolbar so the user can
correct a duplicate module name without starting over. Tab cancels the
edit and returns focus to the list.

The [Rust list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_list_view.rs)
uses the arrow for expansion and sends a double-click on a named row
to Struct Viewer. Omega also lets a double-click expand or collapse
the branch. This gives narrow docks a larger target. Selection still
updates Struct Viewer.

The [Symbol Tree confirmation](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_delete_confirmation_view.rs)
places Delete on the left and starts with Cancel focused. Project
Explorer puts Cancel on the left. Both panes center 120 by 28 buttons
with a 12-pixel gap and shrink them together in narrow docks. Symbol
Tree keeps the buttons below the scrolling text in short panes and
disables deletion when they cannot fit. The port shows the byte count
and offset when removing unassigned space so the user can review
which range will shift later fields.

At row widths below 268 logical pixels the tree gives the size column
to the name. Below 184 it also moves the row actions into the context
menu. Hovering a row shows its caption, size and, for a field, location.
The column headings disappear when they would crowd out the first row.

The tree shares the layout editor's type icons. A saved layout name
takes precedence over a built-in type of the same name. The
[tree rows](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_entry_view.rs)
use an 18-pixel indent per level where space allows and a 14-pixel
square hit area for expansion. The software renderer centers the
10-pixel arrow inside that target. Compact rows drop the
type icon beside an arrow when the name needs the space.

Absolute claims appear in a final **Absolute / Unmapped** group, sorted
by their full saved addresses. Equal addresses retain catalog order.
There are no gap rows between standalone symbols. The group uses an
empty internal key, distinct from a real module with the same caption.
Its row shows a symbol count. The children use their original locator
keys for rename and delete, and Details Viewer leaves their module empty.

The tree matches a layout field to a stored entry by offset first,
then by name. It derives unassigned ranges from the combined fields.
This differs from the pinned Rust layout path, which can display an
entire unassigned span alongside a field stored inside it. Adjacent
gaps coalesce. Unknown field sizes display a question mark. Rename
uses the pane's text editor. The create form rejects duplicate module
names to avoid resizing an existing module by accident.

Saved structs, unions and arrays of those layouts expand in place.
The tree evaluates referenced expressions once per catalog refresh
using built-in and saved type sizes. Expressions that require runtime
values remain unresolved. A nested union hides inactive members only
when exactly one variant is active and all conditions are known.

Nested arrays use the resolved storage count for byte offsets and the
display count for expansion. Known previews are limited to the stored
length and 256 elements. An unresolved preview falls back to the
declared container. A nested field with an unknown offset appears at
its parent's address. Only fields with a known offset and size advance
the next sequential offset. Nested padding contributes to offsets but
has no row. A cycle ends the current path, so siblings can still expand
the same layout. Primitive arrays and pointers remain leaves. Nested
rows are read-only.

Only expanded paths need storage. The tree derives an array index and
its byte offset directly from the visible row. It caches up to 1,024
branches and reclaims collapsed paths first. The existing scrollbar
uses signed 32-bit pixel positions. Details Viewer builds paths such as
`Points[1].y` from the selected row and its ancestors. If a path exceeds
284 bytes, the viewer shows an ellipsis and the last member or index.

Details Viewer projects the selected row's catalog metadata. A child
selection follows the parent name, entry kind and offset when earlier
rows change. If the field disappears, selection returns to the module.
The [pinned Symbol Tree controller](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_runtime_data_controller.rs#L558-L710)
refreshes previews every 250 ms. The software desktop requests the
selected symbol and visible rows in batches of 16. One growable page
buffer holds the visible text. The tree and Project Explorer reuse the
same snapshot reader with separate query IDs. Reads are synchronous
and skipped during interactive resizing. A process change discards
the previous samples. No value is written back to the project.

The [Rust projection](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/symbol_tree/details/symbol_tree_details_projection.rs#L49-L78)
includes a locator and status when a scalar read fails. Expandable
structures show their fields on expansion. For arrays, the tree keeps
its three-element preview. Details Viewer uses the
[pinned array action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_view.rs#L822-L848)
to open Memory Viewer with the stored byte count. The port labels
the action **Open in Memory Viewer** because values are read-only.
A fresh page query resolves the selected module and offset together.
As in the [Rust viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/view_data/memory_viewer_view_data.rs#L1052-L1084),
the nearest byte on a nonempty page becomes the start of the selection
and the edit cursor stays there. The first page in query order wins
a tie. The selection covers at least one byte and stops at the page
boundary or the [2 MiB limit](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/view_data/memory_viewer_view_data.rs#L1215-L1257).
Live data depends on the Linux byte provider and the existing memory
reader's supported types.

Type and location rows are read-only. Rename a stored field in Symbol
Tree. The port removes one stored field by its exact locator, including
when the field's size is unknown. The pinned GUI uses a byte range for
known sizes, which can also remove another field starting inside that
range. Both paths leave the module size and later offsets unchanged.
Rows sharing a locator stay read-only because a project command cannot
distinguish those definitions.

Removing an unassigned range uses the pinned `ShiftLeft` command.
The pane retains the module name, offset and length through confirmation,
then checks them against the selected row again. It only offers removal
for ranges fully inside the stored module. A gap starting at a field
of unknown size also stays read-only for removal. These checks prevent
the range command from clipping the requested length or removing a
field at the same starting offset. Later stored fields and claims move
left. Independently defined layouts keep their own offsets. The Size
column follows the pinned tree's effective extent. The toolbar also
shows the stored size if the layout or a claim extends beyond it.

Define Field uses the pinned gap-relative offset, generated name and
default `i32` type. The type picker shows the 18 built-ins in two
columns and saved layouts in full-width rows. It shares the layout
editor's type list and Unicode lowercase search. The type and container
menus use the same popup placement and scrollbar as Details Viewer.
They render above the docks and accept a release only on the original
cell. The type menu reserves two 128-pixel columns, a four-pixel gap
and 20 pixels for the scrollbar and its margin when there is room. It
fits eight whole 28-pixel rows within the pinned list's 240-pixel
height limit. Filtering keeps the search box in place. A dismissed
query stays with the current field until the user chooses a type.
A new field starts a fresh search.

Symbol Tree and Symbol Layout Editor follow the pinned
[combo box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/combo_box/combo_box_view.rs)
click behavior. The menu opens on release over the same visible button.
This applies to the field selectors, layout kind and number formats.
The software renderer clips the pressed tint to the scrolling form and
shows the full field type and container on hover. Symbol Tree retains
a separate text input beside the type arrow for direct array entry.

The container menu offers Value and the pointer widths in the active
type registry. Direct type entry also accepts fixed arrays. Both menus preserve a fixed
length. The layout parser and size resolver supply the preview of
the final module offset and field size.
Only types with a known nonzero extent can be saved. A declaration with
a second field name, offset, resolver or display format is rejected.
The form checks for an occupied starting offset because the shared create
command can replace an existing module field at the same location.

The desktop Symbol Resolvers pane uses the project catalog, resolver
JSON codec and project symbol command executors. The list follows the
pinned Rust usage count. A field that references the same resolver for
both count and offset contributes two uses. The project limits of 64
resolvers and 128 nodes per definition apply. The editor visits nodes
in expression order and reuses the slots of replaced descendants.
It edits signed 128-bit decimal literals, local fields, relative and
global symbol fields, relative and global pointer chains, type sizes,
all 18 binary operators and conditionals. The two symbol field kinds
start with `Symbol.Field`.
Global fields also start with the module name `module`. The editor
trims the module and splits the path on dots, skipping empty segments.
It preserves Unicode field names and formats offsets in uppercase hex.

Each definition shares eight path slots between symbol and chain nodes.
Replacing a branch can reuse its paths when no other branch needs them.
A path edit must fit 64 links and 256 bytes of both input and display
text. If the edit would overflow, the draft keeps the previous path.
Longer saved paths are read-only. A global module rename preserves the
links even when the path is read-only or shared with another node.

The node inspector and Details Viewer use the same nine kinds in the
[pinned order](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/symbol_resolvers/symbol_resolver_details.rs).
A new chain starts with one zero link and `Pointer64`. A new global
chain also has the module name `module`. Editing a path preserves the
stored pointer size. As in the [Rust link parser](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/memory/symbolic_pointer_chain.rs),
the editor tries a JSON array of signed integers and strings first.
Otherwise it keeps valid comma-separated names and signed decimal or
hexadecimal offsets. With no valid links the editor supplies one zero.
Omega accepts and displays the exact signed minimum as
`-0x8000000000000000` so a text edit can preserve it. Rust saturates
the absolute value to `0x7FFFFFFFFFFFFFFF` for display.

The pinned [resolver forms](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_resolver_editor/symbol_resolver_takeover_host_view.rs)
separate naming from expression editing. Create saves a zero literal
and returns to the list. Rename requires a changed ID after trimming
and preserves the expression. Delete shows the count of references
that would become unresolved. Omega keeps the buttons visible while
the message scrolls and initially focuses Cancel. In Rust, Enter
confirms deletion immediately. In Omega, Tab moves to Delete before
Enter confirms.

The resolver list and expression tree share their selections with
Details Viewer. List name changes go through the project upsert
command immediately. The node editor applies changes to the same
draft as the inline inspector. The picker uses stable kind and
operator keys and displays their labels. A project switch or external
catalog mutation discards the draft. Omega preserves the signed
128-bit range in both editors. Rust clamps the projected literal to
64 bits. After saving a draft the selected resolver's
name stays visible in Details Viewer. Rust clears the viewer on save.

The [resolver list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_resolver_editor/symbol_resolver_list_view.rs)
reserves 36 points at the right for Rename. Double-clicking the rest of
the row opens the expression. Delete remains on the context menu and
keyboard. The list and expression tree apply clicks on release over the
original control. A catalog refresh invalidates the press even if a
different resolver takes the same place.

The pinned [resolver tree](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_resolver_editor/symbol_resolver_node_tree_view.rs)
scrolls independently of Details Viewer. Omega also offers inline node
editing. Below 358 points of dock height, the ID, one complete tree row
and the inline controls no longer fit together. **Tree** and **Node**
then share the same selection and draft, with separate scroll positions.
The check mark and Cancel remain in the header. The renderer measures
each usage count and aligns it eight points before the pencil. Below
176 points of row width or with fewer than 64 points left for the ID,
the tooltip carries the count. Below 76 points the list also hides the
pencil. The context menu and F2 still work there.

The desktop Symbol Layout Editor uses the project catalog and the
same upsert and delete executors as Output. The list caches IDs, kinds
and reference counts. A project switch or a catalog mutation reloads
the list and discards the old draft. Read-only commands preserve it.

Like the pinned [layout row](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/rows/symbol_layout_row_view.rs),
the row and its rename pencil are separate click targets. Filtering
or refreshing the list cancels a press even when the new row occupies
the same rectangle. The two symbol editors share the 36-point pencil
and keep the name selectable below 76 points by hiding the pencil.
F2 still renames the selection.

The [layout size editor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/controls/symbol_layout_value_box.rs)
shares the number menu and conversion behavior described for Symbol Tree.
The [size parser](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/symbol_layouts/symbol_layout_descriptor_builder.rs)
accepts a leading plus, then checks explicit prefixes before using the
draft format. Field movement, padding, validation and save requests all
use that byte count. Union variants inherit the parent's size text and
format, including when an edit is reopened. The project stores the byte
count and the next editing session opens in decimal. Details Viewer has
no format control for this property, so it presents valid binary and hex
sizes in decimal and converts edits back to the draft's selected base.

The [kind menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/controls/symbol_layout_kind_combo.rs)
and the Details editor share the pinned [variant conversion rules](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/authoring/symbol_layout_field_draft_factory.rs).
Only a change to Union resets the fields. The first other struct in
catalog order supplies the default variant type, regardless of the list
filter. Without one, each variant retains its own type. Padding drops
out and the remaining variants lose containers, count and display count
overrides, and offsets. Active conditions and display formats survive.
Omega also accepts raw declaration edits. If a field is unfinished or
the conversion cannot round-trip through the 32-byte type ID and
280-byte declaration limits, the editor keeps the entire original draft.

As in the pinned [layout row](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/rows/symbol_layout_row_view.rs),
each summary sits beside the rename button. The software painter measures
the summary in the active font and gives the remaining width to the name.
If that would leave fewer than 96 pixels of text, the name gets the row.
Hovering a clipped name or a row with a hidden summary reveals both in a
tooltip. Project Explorer and the layout list share tooltip placement
within the client area.

The pinned [takeover panel](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/takeovers/takeover_panel.rs)
scrolls the form vertically. Omega keeps the list scrollbar when at
least one complete row fits below the controls. In shorter docks one
scrollbar covers the entire form. The draft header or Define Field
buttons stay fixed if that leaves 56 points for the other controls.
Narrow toolbars use icons with tooltips. The saved declaration and
keyboard order are independent of the dock dimensions.

The [field actions](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/rows/symbol_layout_field_context_menu.rs)
and [range actions](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/rows/symbol_layout_unassigned_context_menu.rs)
use a single column 184 points wide. Right-click anchors the menu at
the pointer. A keyboard request anchors it below the selected row.
The [resolver list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_resolver_editor/symbol_resolver_list_view.rs)
uses 160 points. The [Symbol Tree menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_tree/symbol_tree_list_view.rs)
measures **Edit Symbol Layout...** at the active display scale and grows
beyond 160 points when needed. All three menus draw above
the docks and use the same bounds for painting, focus and pointer input.

The editor keeps one editable declaration per row and checks that
stored fields can round-trip through the command grammar. Validation
also prepares the field name, type preview and byte offset for display.
The icon converter uses the pinned data type images and the existing
software painter. As in Rust, project layout IDs take precedence over
built-in type names. Omega shows a hexadecimal offset on named fields
as well as unassigned rows. The declaration editor opens in place.

The existing command limits apply, including 64 entries per layout
and 280 bytes per declaration. The descriptor builder materializes
gaps and trailing padding as unassigned bytes for structs. Union
variants start at zero and share the declared extent.

The GUI follows the pinned `symbol_layout_variant_session.rs` lifecycle.
As in the pinned [field tree](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/rows/symbol_layout_draft_field_tree_view.rs),
each variant is followed by its fields and gaps, indented 20 logical
pixels. The union supplies the child size. Variants sharing a struct
reuse the same field order. The painter reads labels only for visible
children, preferring pending definitions over the project catalog.
The tree can display all 64 variants with 64 children apiece.

The software editor stages child arrow moves directly in the union.
Opening a child, requesting its menu or submitting a property edit
enters the variant editor at that row. This editor retains a separate
Apply and Cancel step and locks the backing layout ID.
A scalar variant gets a new struct with a unique
`.variant_N` suffix. The 32-byte nested type ID limit applies. A variant
whose type is itself a union must be edited in its own layout.

Each union draft keeps up to 64 validated child requests keyed by ID.
Reopening one uses its normalized declarations, including padding.
Validation checks the size and catalog capacity for referenced variants.
Saving writes each referenced child once through the regular layout
executor before writing the union. As in Rust, these are separate writes.
If a later write fails, earlier saves may already be on disk.

The [layout form](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/takeovers/define_field_from_unassigned_takeover.rs)
and Symbol Tree reserve space for the hexadecimal start of the
unassigned range ahead of the name field. The software renderer clips
the ID first and shortens the offset label if its full text would not
fit. The layout editor stacks Type below Container when the dock is
narrower than 280 logical pixels. Its text buttons and type icon need
more width than the editable type field in Symbol Tree.

Both editors follow the [draft analyzer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/authoring/symbol_layout_draft_analyzer.rs)
for placement warnings. The label gives the entire gap's offset range.
The warning uses the chosen field's storage width to show the last
valid start, or the number of available bytes if no start is possible.
The desktop uses singular or plural units and separates the suggestion
into a second sentence. Overflow takes priority over a fit warning.

The layout editor stores the pinned split boundaries as adjacent
`unassigned[n]` declarations. Splitting gives the first row half the
bytes rounded down. Defining a field preserves any leading and trailing
bytes and checks that the replacement fits before altering the draft.

The visible rows follow the pinned `symbol_layout_draft_field_tree_view.rs`.
For known struct spans the editor maps each row to a declaration or to
an implicit gap. Selecting a gap, inspecting it in Details Viewer or
cancelling Define Field leaves the original draft intact. Moving,
splitting, merging or defining a range prepares the replacement
declarations in byte order before publishing them together. Unresolved
structs and unions keep their declaration order. A draft with more than
64 expanded rows falls back to declarations.

Move actions find the next field or unassigned range in byte order,
breaking ties by declaration order as in the pinned Rust editor.
The Omega editor rewrites the draft in that order and keeps separate
padding rows for split ranges. Saving uses the same descriptor builder
as other layout edits. If a width is unknown, an offset needs a resolver
or the expanded draft exceeds 64 entries, only adjacent sequential
declarations can swap. Union variants move in declaration order.

The desktop uses the two 36-point arrow buttons from the pinned
`symbol_layout_field_row_view.rs`. Validation maps each declaration
to its position in byte order so hovering and painting can use the
same neighbors without parsing the text. A struct with unresolved
positions keeps the sequential fallback in its context menu. Rows
narrower than 184 logical pixels give the full width to the editor
and keep movement in the menu.

The layout editor's [Type menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/controls/symbol_layout_define_field_type_combo.rs)
shares its two-column grid, full-width project rows, icons and scroll
behavior with Symbol Tree. Each form owns its query and selection.
The [Container menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/symbol_layout_editor/symbol_layout_editor_view/controls/symbol_layout_define_field_container_selector.rs)
offers Value and all six combinations of pointer width and byte order,
independent of the active registry. Left and Right also cycle through
a closed Container control. Choosing an option revalidates the field.
Only Create changes the layout draft.

Both editors lowercase the trimmed query and the complete type ID before
substring matching.
The desktop uses the pinned Rust Unicode tables, including dotted I
expansion and contextual Greek sigma. For example, `ΟΣ` matches `ος`
and `Straße` does not match `STRASSE`. The main layout list still
uses the pinned ASCII search.

Details Viewer switches between project properties, layout fields and
resolver metadata. It owns the displayed text so catalog replacement
cannot leave a borrowed row behind. The layout field view follows the
draft and includes resolved byte offsets and sizes. It shows the
resolver ID for a computed offset. Details Viewer
applies edits by field ID. Each field edit changes a copy of the parsed
declaration and checks that it can be written and parsed again without
losing names, types, containers or resolver IDs. The layout editor
validates the revised draft before enabling Save.

Details Viewer uses the same type search as Define Field. Count,
display count, activation and offset selectors search the project's
saved resolver IDs. The picker retains indices into the active list
and closes when the projection changes. Resolver searches ignore
ASCII case.

The software viewer draws type icons beside stored property names.
Symbol fields show type, pointer size and operator icons beside the
selected value and in the picker, keeping the label column available
for long names. The Rust viewer uses a separate icon column. The port
hides icons when the remaining cell is narrower than 80 logical pixels.

The port infers element kind from the selected type ID. It exposes layout name and size
in the same draft. A zero or malformed fixed length stays in the editor
for correction. The pinned Rust editor clamps it to one.

The draft keeps the dynamic container selected while its count resolver
is empty. As in Rust, Save requires the resolver. The port also supports
inferred **Pointer Array** declarations and lets users set a count
resolver directly on either inferred array type. Editing a raw declaration
replaces the draft choice with the container written there. A sequential
field can acquire an offset resolver. A static offset must first be removed
in the declaration.
Selecting Default clears the stored display clause. All choices and
direct text edits go through the same draft validation and explicit Save.

The Windows Output prompt and terminal act on submission immediately.
Output requires an explicit name or path and never uses the selected row.
A supplied path takes precedence even if it fails. The Windows executor
requires a closed project with readable metadata and checks that its resolved
path is a direct child of the current project root. This restricts deletion
more than the Rust executor, which also accepts unrelated paths and
synthesizes missing metadata. The Windows filesystem walker refuses a
reparse root and removes nested links without traversing their targets.
Only successful deletion sends the project-deleted notification.

The [pinned scanner](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L131-L145)
queries its results when it receives `ScanResultsUpdated`. The desktop
tracks the revision of the last update it displayed. Output can invalidate
the page and its queued row actions even when the table is hidden or the
pending event queue is full. Details Viewer and Project Explorer reject
the old selection before the scanner refreshes. The view handles a reset
without submitting a second engine request. A toolbar action that already
refreshed the page records the new revision in the same frame.

The desktop Output view reads the session ring directly. It caches each
message's height in its first retained slot. For a message that fits on one
line the same slot records the widest prefix measured by the text wrapper.
When the dock changes width, the view reuses that height if the text still
fits. It remeasures wrapped messages, appends and partial messages at the
ends of the ring. A change of DPI invalidates every measurement.
Measurement, painting and pointer hits use the same
UTF-8 line breaks. The log and multiline fields share a word wrapper that
uses host glyph widths. Breaks can differ from egui, particularly for text
without spaces. As in the pinned
`output_view.rs`, severity controls the color and the view follows the end
of the log until the reader scrolls away. The prompt uses the bottom 28
logical pixels, with four pixels between it and the log.

The pinned desktop renders each message as a selectable egui label. In
Omega the log tracks the first record's sequence number and a byte offset
in the joined message at each end of a selection. Evicting either endpoint
clears the selection before a reused slot can point at unrelated text.
The copy shortcut joins selected messages with a line feed. Continuations
and display wraps add no bytes. The context menu still copies the full log.

The desktop and TUI share the growable edit buffer in the engine API.
The desktop keeps the 128 most recent commands followed by the editable
draft in one allocation. Submission trims Unicode whitespace, preserves
a blank draft and skips adjacent duplicates as in `output_command_state.rs`.
The message loop reads UTF-16 with `PeekMessageW` and combines surrogate
pairs before editing the UTF-8 draft. Caret movement uses Unicode scalars.

Output parses the complete submitted line with the shared shell parser.
It uses the session's `Prompt` invocation source, middleware and response
publisher for Settings, Plugins, Registry and Trackable Tasks. The Windows
host saves Settings with the rest of the message's edits. Output queues
all eight project commands for the message loop. These
use Project Explorer and the shared engine executors because the full
unprivileged dispatcher still links POSIX filesystem operations. The
desktop logs command results, including one name per listed project.
Creating a project from Output skips the selector's inline rename.
Opening, closing or renaming the active project updates the tree and
Details Viewer while focus stays in Output. Session listeners display
results for privileged commands.

Output also queues the parsed `ProjectSymbolsCommand` for the message loop.
It calls the shared catalog executors for list, create, update, rename,
delete, module creation and rename, and layout and resolver upserts and
deletions. The executors save and synchronize the open project. The listing
borrows the response snapshot, logs each module's own fields separately
from standalone claims, then releases the snapshot. This text presentation
is specific to the port. The pinned desktop dispatcher requests a repaint
and leaves the presentation to its views. Symbol value writes and plugin
actions remain unavailable from the Windows prompt.

If a module rename cannot write `project.json`, the executor restores the
module name, matching claim locators, root layout namespace and order, and
the previous dirty flag. The pinned Rust executor mutates the open catalog
before saving and leaves the change in memory on failure. That can put a
rejected name on disk during an unrelated save. Omega keeps the indices of
the reordered layouts and flags for the affected claims so it can undo
the edit without copying the catalog. Once the metadata write succeeds,
a later item or registry failure leaves the stored name in place.

The shared project command parser rejects names longer than 256 bytes
and paths longer than 512 bytes, including inline options such as
`--project-name=...`. Truncating either value could select another folder.

The Windows prompt resolves item paths against the open project.
It accepts a stored key or a path relative to the project directory,
including the `project_items/` prefix. A complete key takes precedence.
It accepts either separator and an optional leading `./`.
The pinned Rust helper normalizes additional path components. Here
`..` and alternate absolute paths to the same item do not match a stored
key. The hidden root cannot be moved or deleted.

The CLI intentionally differs from the pinned Rust one-shot dispatcher,
which reports receipt of a response as success. For `project-items create`,
the Omega CLI prints a failure message and returns exit code 1 in one-shot
mode. Interactive sessions print the same message and keep reading commands.
The engine checks for an open project and a free row before creating files
or directories. The project root occupies one of the 256 rows.

The `project-items create` command creates missing parent directories.
Windows confines folder creation to the open project's `project_items`
tree. It validates the path components before creating any directories.
For files, a parent outside the tree falls back to the item root as in
the pinned Rust helper. The desktop and CLI share item construction.
Windows writes the full JSON to an exclusive `item.tmp` in the project
directory and moves it into place without replacing another file.
If saving the order fails, Explorer shows the new item, keeps the order
dirty and reports the partial change. New parents can remain after an
error.

Rename uses the complete hierarchy and the same executor as inline rename.
If a rename moves the item but the project update fails, Output reports
the partial change and Explorer refreshes from the engine.

Output submits `project-items move`, `reorder` and `delete` in input
order, independently of the current selection. An explicit delete runs
on submission. The keyboard and mouse paths still confirm the selected
items. Windows requires existing sources in the loaded project. A typed
delete skips already missing items as in Rust. An item that disappears
during an Explorer confirmation still produces a warning.
Reordering ignores the hidden root, duplicate paths and missing items.
The parser checks the 512-byte path limit before copying inline options
and accepts the full 64-source request capacity. Overflow rejects the
command before execution. A partial move or deletion refreshes Explorer
and the Details Viewer even if persisting the final order failed.

The privileged session and the local cache both register plugin data
types at startup. Each `registry get-metadata` response filters the sorted
types and layouts by the current plugin flags, preserving the generation.
Only metadata is registered here. Plugin execution is a separate concern.

As in Rust, task list and cancel return empty responses. Cancellation
removes an exact match and accepts missing keys. The manager still
holds 64 tasks with registered IDs of up to 256 bytes. The CLI, HTTP
and desktop borrow the complete cancellation ID from the parser through
synchronous dispatch. A longer key cannot cancel a task whose ID is a
prefix of that key. The CLI omits Rust's debug log for empty task replies.

The desktop and CLI share the engine API's help and error formatter.
The desktop logs compact help and version messages at Info and parser
errors at Error. Only the CLI prints its error preamble and clap's
version banner. The parser uses the line-sized word buffer for command
names so an unknown name retains its entire source span. Rendering
counts the required bytes as it writes and retries with page storage
if the inline buffer is too small.

The Rust log stores a string per message. Here a long command echo or
diagnostic occupies multiple 512-byte records, each ending at a UTF-8
boundary. Each piece counts toward the 4096-record limit. Output and
Copy rejoin the pieces before wrapping or copying the message. If the
oldest piece has been evicted, only the retained suffix is available.

Session warnings include the invocation number and the middleware's
verbatim rejection or suppression reason. Stale registry errors include
the expected generation. The port has only privileged responses, so its
mismatch diagnostic omits Rust's debug dump of the unexpected response.
Local diagnostics reach history before the bounded subscriber queue.
Subscribers share a stored log record and can copy it directly without
materializing a project catalog. If the queue fills, history still retains
the diagnostic.

The desktop drains queued events and paints before calling Omega's
`WindowHost::wait`. A wakeup can also be a native message that produces no
portable event. The loop always polls again, including after an interrupted
wait. While an animation, caret or process icon needs another update,
the desktop checks again after 12 ms. A stalled clipboard transfer
uses 8 ms. On Windows these waits end early when messages arrive,
including unread input that an earlier peek already observed. The
regular event pump still dispatches each message. Linux and macOS
keep their timed sleeps.
Only a change in the caret's visible phase requests a caret repaint.
Losing window focus hides the stroke and stops its timer.

The desktop uses the provider's click count on a left press. AppKit
reports triple clicks directly. Win32 sends a regular press after a
double click, so the desktop checks the preceding two releases. X11
and Wayland leave counting to the desktop. Inferred clicks follow the
[egui 0.33.3 thresholds](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/input_state/mod.rs#L101-L103).
Each press must stay within six logical pixels until release and last
at most 800 ms. The next press must land within six logical pixels of
the release. A double click needs less than 300 ms since that release.
A triple click needs less than 600 ms since the first release. The port
acts on press so dragging can start immediately and resets after the
third press. [egui counts completed clicks](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/input_state/mod.rs#L1214-L1229).

Triple-click selection follows [egui's line boundaries](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/text_selection/text_cursor_state.rs#L143-L176)
on the original UTF-8 text. The editor resolves a pointer position on a
wrapped row before finding the range in the complete input or log
message. A word or line selection replaces any previous selection,
including when Shift is held, and finishes without starting a drag.
The pinned boundary takes one scalar and then the run of breaks or
non-breaks that follows it. This can include an adjacent newline on a
one-character line.

The layout filter and type and resolver pickers follow the pinned
[SearchBoxView](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/search_box.rs).
The tinted 16-pixel icon and its padding take 32 logical pixels. The
software renderer omits the icon in rows narrower than 96 pixels to leave
room for the query. Drawing and pointer selection use the same field
bounds. Hints disappear on the first character and never enter the draft.

The text caret follows [egui 0.33.3's dark style](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/style.rs#L907-L915).
It is two logical pixels wide with a 500 ms visible phase and a 500 ms
hidden phase. Both phases use the same monotonic frame clock. Editing,
selecting, pasting and returning to the window restart the visible phase.
The focused picker search owns the caret while the parent editor keeps
its draft. The port moves the stroke inward at the edges of a field so
clipping preserves its width.

Desktop text fields use the rendered font and horizontal scroll offset to
locate the nearest caret position at a UTF-8 scalar boundary. Project names,
properties, symbol editors and picker searches share the same focused field
for pointer selection and clipboard commands. A press inside editable text
starts a drag. The desktop keeps the anchor in that field and uses the
release position even if the pointer crossed a button or list in the meantime.
While the pointer stays beyond a captured text field, the desktop uses
the last painted scroll position to extend the selection at most once
per 40 ms.
Single-line editors scroll horizontally. A multiline editor advances one
displayed line at a time above or below the field. The timer stops when
the selection stops advancing, the pointer returns or capture ends.
The interval follows the port's animation cadence. The pinned egui
`TextEdit` reevaluates the drag on each frame. Both show the beginning
of a long single-line draft when focus leaves the editor.

Project Explorer recomputes the destination on wheel input and resize,
using the same row and insertion bands as the [pinned project list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_list_view.rs).
The desktop also supports reaching offscreen rows without a wheel. Holding
a dragged item in the top or bottom 14 points of the list for 200 ms
starts scrolling seven points every 40 ms. The edge regions shrink to a
third of the height on very short lists. The scroll track and neighboring
panes stay outside both regions. Each step updates the marker and cursor.
Only release can queue a move.

Omega’s `DragCapture` holds the pointer while the left button is down.
Capture loss cancels the drag without committing a drop. Escape, loss of focus and
mode cancellation dismiss transient UI as well. If the provider refuses
capture, the desktop cancels the drag immediately to avoid a stuck drag.
Double clicks and word editing follow
egui 0.33.3's `text_cursor_state.rs`. The editor walks word segments
from unicode-segmentation 1.12.0, stops at periods and tests underscores
and alphanumeric characters using the pinned Rust core properties.
For backward movement it reverses extended grapheme clusters, then maps
the resulting scalar position back to a UTF-8 offset. Reversal uses a
temporary page allocation for lines over 2048 bytes. If allocation fails
the caret stays in place. The desktop and TUI share the engine API's
grapheme implementation. See the [Unicode checks](tools/terminal-unicode/README.md).

The Output command line, Project Explorer name editors, Details Viewer
and symbol editors follow egui 0.33.3's `TextEdit` and `Undoer`. Each
editor keeps up to 100 checkpoints plus the current changing draft,
with UTF-8 byte offsets for both selection ends. The desktop uses Omega
window event timestamps to check the one-second pause and 30-second
continuous edit interval when processing input. It needs no periodic
wakeup. Editing after undo discards the redo path. Output uses a separate
growable allocation for snapshots. If it cannot grow, the desktop logs
the failure and disables undo and redo for Output for the session.

Project Explorer starts a fresh history with the selected name whenever
an inline editor or **Edit project** opens. The pane shares one archive
across these mutually exclusive editors. Each snapshot fits the existing
256-byte name buffer. Undo changes only the draft and selection. The
same validation and explicit submission still apply.

Details Viewer and each symbol pane reuse one text history across their
fields. Loading another field resets the history. A picker has a separate
history for its search query. The page-backed desktop session reserves
enough space for 101 full drafts per editor, including 4,096 bytes per
Details Viewer draft. Restoring text revalidates the draft or filters the
list. Restoring only the selection leaves validation and previews alone.
Undo never submits a command to write project data.

The desktop uses Omega's AppKit backend ID to select
`SUPER` for Command shortcuts and selection clicks. Wayland, X11 and
Win32 use `CONTROL`. Single-line editors keep Control and Alt separate
from that shortcut modifier, following egui 0.33.3's
[cursor movement](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/text_selection/cursor_range.rs)
and [deletion rules](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/widgets/text_edit/builder.rs).
On AppKit, Option moves by word and Command moves to the line boundary.
Command+W, Command+H, Command+U and Command+K leave the draft intact.

The [Output menus](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/output/output_context_menu_view.rs)
share the toolbar's 160-point content width and 32-point rows.
As in the [pinned menus](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/context_menu/context_menu.rs),
the window bounds the popup. Omega shifts the panel inside the client
and divides the available height between rows if the window is too short.
Output and symbol menus keep the keyboard choice separate from hover.
A pointer press captures an enabled action. Releasing on the same row
runs it only if the command, target and bounds still match. Navigation
keys leave the underlying log in place while its menu is open.

In the command line menu, Cut and Copy need selected text.
Cut waits for successful clipboard publication before
deleting the selection. The keyboard also accepts the Windows shortcuts
Shift+Delete, Ctrl+Insert and Shift+Insert from egui-winit 0.33.3.
Only an explicit paste reads the clipboard. On Windows and macOS, the
Output prompt, project name input and property editor request counted UTF-8 through Omega's
`ClipboardRead`. A short destination triggers a fresh read into a larger
allocation. If the clipboard changes, only the successful read supplies
the text.

Linux uses `wl-copy` and `wl-paste` when `WAYLAND_DISPLAY` is set and
`xclip` for X11. This differs from the pinned in-process clipboard backend.
Copy and cut wait for the helper to publish the selection. Paste starts one
reader for the editor that requested it. Each turn of the window loop reads
at most one available chunk into a growing buffer. After the reader exits
successfully, the app drains any remaining bytes before validating the text.
A key press, text entry, a new click or focus loss cancels the edit.
Motion, resize and key releases leave it pending. After cancellation the app
discards the old reply before starting the newest requested paste. This lets
an X11 owner reply to a live reader. A stalled read times out after five
seconds without data. Missing helpers and invalid UTF-8 fail the operation.
Timeout and shutdown close the reader even if the owner is unresponsive.
An `xclip` owner suspended until after that close can exit with `BadWindow`
when it resumes and tries to deliver the reply. The editor keeps its draft,
but the X11 selection can be lost.

On both systems, the editor treats CRLF as one line break and accepts
lone CR and LF. Multiline fields keep one LF per break. Single-line
fields use one space per break.
Empty input and read failures preserve the selection. The fixed-size
editors still enforce their own insertion limits.

The log's Copy command follows the pinned `build_log_history_copy_text`
and Windows backend (`arboard` 3.6.1 and `clipboard-win` 5.4.1).
Only explicit activation joins the messages with LF in temporary UTF-8
storage. Omega's Windows provider converts the bytes to a terminated
UTF-16 block before opening the clipboard. The provider transfers the
block to Windows on success and frees it on failure. Squalr reports a
failed publication in the local log.

The desktop and TUI share the plugin list service, which applies typed
command responses and keeps selection by plugin ID. When moving a plugin,
the desktop sends a complete ordered list of IDs. It leaves the other
entries in their prior order. Like the pinned `plugin_list_view_data.rs`,
the desktop saves the open project only after an enablement or priority
request reports a change. The message loop finishes the save before
processing the next input. Opening a project refreshes the visible list.

The [desktop shortcut bar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_shortcut_bar_view.rs#L35-L44)
follows process changes. The Plugins pane follows both process and
plugin changes. In Omega each standalone UI drains its own session
queue and applies the latest state once per batch. The session records
these two changes before attempting to queue the payload. A full queue
can drop an event without losing the refresh. HTTP still collects
individual events in order. The desktop updates the selector before
dispatching scanner and viewer actions and invalidates the old icon.

The desktop Plugins pane follows the pinned
[plugin list and details](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/plugins/plugins_view.rs)
with a 28-pixel toolbar, 88-pixel rows and a 132-pixel details area.
When the pane is short, the list gets the first row of space. Each
status label wraps with its value when it fits on a new line. Longer
text, including unbroken plugin IDs, wraps at UTF-8 character boundaries.
The port adds a separate scrollbar and Page Up and Page Down for details
that exceed the available height. Its hit area is valid only for the
selection and bounds used for the last paint.

The refresh button, checkbox and priority arrows use the pinned tooltips.
The context menu and rows dim unavailable directions. As in the pinned
[plugin entry](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/plugins/plugin_entry_view.rs),
selection, enablement and priority changes follow a completed click.
The desktop checks the plugin ID and control under the pointer again
on release. A reordered row cannot inherit a pending click. The priority
menu uses the toolbar's 32-pixel rows and measures both labels at the
current display scale. Painting, pointer hits and keyboard focus use
the whole window so a narrow dock can still offer both actions.
The toolbar uses the desktop's open-project state to show the warning
about unsaved changes. The synchronous refresh has no loading spinner.

The Windows and Linux desktops save dock layouts beside the
executable using the same JSON reader and writer. Settings storage on each
host opens a single file for measurement and reading. Saving writes a
new sibling and replaces the destination only after the write and close
succeed. A failed save leaves the layout available to retry. The Linux
restart check exercises the layout and engine without a window.

Desktop layout uses logical pixels at 96 per inch. The Windows UI thread
requests per-monitor DPI awareness before creating the window and restores
its previous context on exit. The [DPI context API](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setthreaddpiawarenesscontext)
requires Windows 10 version 1607 or later. The pinned
`create_native_options` requests a transparent, undecorated window.
This port draws the title bar inside an opaque client. Windows keeps its
sizing border. The desktop fits the outer window within the monitor's
work area when applying the initial 1280 × 840 client size,
the 512 × 256 minimum or a change of scale.

Growing the Windows client exposes pixels and queues a paint request.
During a drag the desktop can finish drawing the new layout before
the request reaches the event loop. After a successful copy it reads
the current client bounds. If the frame exactly covers the client,
it [validates the update region](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-validaterect)
so the loop can skip a second render. A failed copy, a partial frame
or a further resize leaves the pending paint intact.

The frame check and desktop use the same viewport selection. On Linux
and macOS the viewport follows the client size reported by Omega's
window backend. One Wayland surface unit or AppKit point maps to one
layout unit. Squalr requests the pinned 512 × 256 minimum before the
first frame. X11 uses `WM_NORMAL_HINTS` and Wayland uses
`xdg_toplevel.set_min_size`. If the desktop chooses a smaller size,
layout and input still follow the actual client.

[Omega’s AppKit backend](https://github.com/CathedralOS/Omega/pull/27763)
sets [`contentMinSize`](https://developer.apple.com/documentation/appkit/nswindow/contentminsize?language=objc)
after installing the content view and before showing the window.
Verify on macOS that dragging each edge stops at 512 points wide or
256 points high, including the client-drawn title bar.

On X11, both the client dimensions and pointer positions are physical
pixels. The desktop converts the initial and minimum sizes before showing
the window. It keeps the scale on resize and converts input back to the
logical cell that painted each pixel. At 144 DPI, pixel 626 starts cell 417.

The pinned winit 0.30.13 checks `WINIT_X11_SCALE_FACTOR`, XSettings
`Xft/DPI`, the `Xft.dpi` resource and RandR monitor dimensions. Squalr
checks these in order when the hidden window opens. It asks
[Omega's X11 backend](https://github.com/CathedralOS/Omega/pull/26528)
for the settings on that screen. The integer uses 1/1024 DPI units.
Squalr rounds to whole DPI and falls back to the resource when a setting
is invalid, the snapshot exceeds 64 KiB or the Xlib/XCB bridge is missing.

The case-insensitive `randr` override goes directly to
[monitor geometry](https://github.com/CathedralOS/Omega/pull/30196).
For the hidden window, Squalr chooses the monitor under the pointer
or the first active monitor. Once the window is visible it uses the
monitor covering the largest part of the client, even if the pointer
is elsewhere. It rounds the geometric mean of the two pixel densities
to the nearest 8 DPI, with a minimum of 96 DPI. Missing physical dimensions
and scales too large for the 8192-pixel client limit yield 96 DPI.

Squalr skips malformed numeric overrides that would panic in winit. It
also ignores values with more than six fractional digits or an initial
client wider than 8192 pixels. While the event queue is idle and no UI
drag is active, Squalr checks the scale at most twice a second. This
polling interval bounds X11 traffic and can delay a change compared
with winit's event notifications. XSettings changes and monitor moves
use the same precedence as startup.

When the scale changes, Squalr updates the minimum size hints and asks
the window manager to preserve the logical client size. It scales the
confirmed pixel dimensions by the ratio of new to old DPI, rounds once
and limits each axis to 8192 pixels. The desktop continues to draw and
hit test against the confirmed size until X11 reports the new bounds.
The window manager may constrain or ignore the request.

On Wayland the viewport stores the physical buffer size. A scale change
remeasures text and redraws the desktop, even if the surface size is
unchanged. Squalr keeps pointer coordinates in surface units for hit
testing and uses the render scale for glyph measurement and caret
placement. At 2× a pointer at x = 417 still targets layout position 417.
The new scale and pixel buffer take effect in one surface commit.

Omega follows the [Wayland surface scale preference](https://wayland.freedesktop.org/docs/html/apa.html#protocol-spec-wl_surface-event-preferred_buffer_scale)
when the compositor supports version 6. On versions 3 through 5 it follows
the first advertised output while the surface is on that output. Older
surfaces use 1×. The desktop chooses the largest integer scale up to the
preference that fits the 8192-pixel limit on each axis, with a minimum of
1×. Clients larger than that limit at 1× still exceed the renderer's
capacity. Fractional Wayland scaling and high-resolution backing buffers
on AppKit remain open.

Desktop zoom follows the keyboard shortcuts and limits in the pinned
[egui 0.33.3 zoom handler](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/gui_zoom.rs).
The session counts tenths above or below 100% and rounds the combined
monitor scale and zoom to the nearest integer DPI. The native client size
and Wayland buffer scale stay independent of zoom. Pointer events use the
same rounded transform as drawing, including on Wayland where coordinates
arrive in surface units. Zoom shortcuts are inactive during a drag to
keep the anchor in the same coordinate system.

The Windows host handles sent messages internally. The pump reads the
window DPI and client size after dispatch, including when there is no
queued message. On a DPI change, it preserves the logical size where
space permits. GDI maps the logical coordinates to physical pixels for
text and shapes and returns to pixel coordinates for the final copy.
Hit testing inverts the rounded edges of half-open rectangles. This
keeps a click on the first painted pixel inside a control at fractional
scales, even when the last logical column is only partly visible.

The desktop keeps one software drawing surface per window. GDI grows the
bitmap in 128-pixel steps and gives space back when an axis has at least
256 spare pixels. A small reversal during a drag can reuse the same bitmap.
When the bitmap is wider than the client, BitBlt copies just the visible
rectangle. The packed pixel path still requires an exact row stride.
Cairo keeps the surface at the requested size. Each frame redraws the
whole layout, even when it can reuse the previous allocation. The dock
paints the split guides and the visible panes. Output and Element Scanner
fill their own bodies, so the dock only paints the header and tab strip
behind their controls. Hiding every pane clears the workspace. About
also clears the shortcut bar before painting its card.

The Element Scanner uses the pinned
[view defaults](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/scanner/view_data/element_scanner_view_data.rs)
of i32, Element and Decimal. The desktop follows the pinned
[type selector](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_type_selector/data_type_selector_view.rs)
order for the 21 built-ins, followed by other registered types. It
retains selection order across catalog updates by matching type IDs.
The registry cache bounds the list at 128 descriptors. A drag applies
the first cell's new checked state to compatible entries. The visible
type determines byte width, validation, modes and formats. Removing
it reveals the earliest remaining selection. The picker shows an empty
selection as **Select types** and retains the last type for editing.

The scanner, result rows and project item picker follow the pinned
[registered icon lookup](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/converters/data_type_to_icon_converter.rs).
An empty icon ID falls back to the type ID. A nonempty unknown ID draws the
unknown glyph. Rust looks up the icon when drawing each result. Omega keeps
the icon captured when the engine enriched the row, so a registry change
appears on the next page refresh.

Instruction types use the pinned [74-pixel row](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/scanner/element_scanner_toolbar_view.rs)
and [three-line text editor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_view.rs).
Wrapping uses the host font and prefers spaces and tabs, then UTF-8 scalar
boundaries. Exact breaks can differ from egui. Mouse selection, keyboard
movement and drawing use the same measured rows. The editor scrolls to
keep the caret in view. Enter and Shift+Enter insert a line break.
Ctrl+Enter has no action.
For String input, the desktop validates the visible instruction type
through the built-in ARM, Thumb, ARM64, PowerPC, x86 or x64 assembler.
The session calls the built-in plugin package, which owns the dependencies
on those assemblers. Only validation status and byte count return to the
session. The current parser holds up to 64 instructions and 32 labels
per draft. Accepted mnemonics depend on the ported plugin.

Hexadecimal input follows the [pinned byte parser](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/plugins/instruction_set/instruction_value.rs).
It accepts continuous pairs or individual bytes separated by whitespace,
commas or hyphens. Instruction types have a one-byte unit. The engine's
existing comparison rule requires equality for longer values in either
format. This validates editor input only. It does not execute a scan.

The ARM32 assembler intentionally corrects a sign error in the
[pinned Rust encoder](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/plugins/squalr-plugin-instructions-arm/src/instruction_set.rs#L695-L707).
Rust sets bit 23 in both base opcodes before combining the direction
and magnitude. That encodes `ldr r3, [r9, #-12]` as an addition. Omega
leaves the bit clear for negative offsets and sets it for zero and
positive offsets. The Silicon decoder checks both directions for
word loads and stores in `tools/verify-instructions`.

The [mode dropdown](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/scanner/element_scanner_toolbar_view.rs)
uses 28-pixel rows. Each value editor has a 32-point format button
beside the draft, as in the [pinned value box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_view.rs).
The [two sets of menu entries](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/data_value_box/data_value_box_convert_item_view.rs)
both set the format on an owned draft without rewriting the characters.
Changing it revalidates all rows. Pattern hides the button and uses
hexadecimal until the user returns to a numeric mode. A field narrower
than 64 points uses the entire width for text. Shift+F10 or the Menu key
still opens the format menu.

The pinned 34-pixel top row contains New scan, a 160-pixel type picker,
a 100-pixel mode picker, Collect values and Start scan. The next row
places a 232-pixel comparison beside the 212-pixel value box and a
36-pixel action. Tabs follow the controls from left to right.
The port reduces picker widths in narrow docks. Below 320 logical
pixels, mode, Collect and Start wrap together. Below 224 pixels the
editor moves underneath the comparison and action. A relative
comparison skips this extra line. When the pane overflows vertically,
the port measures it again with room for a scrollbar.

The [comparison menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/scan_constraint_selector/scan_compare_type_selector_view.rs)
groups the same 20 operators under Relative, Immediate, Delta and Binary.
Its 160- and 204-pixel columns use 32-pixel rows. The port scales these
rows down in short windows to keep every comparison reachable.
The first of five possible rows owns Add. Other rows own Remove.
The engine request and each data type's scan plan hold all five comparisons.
Rust's CLI and HTTP requests use growable vectors. The port rejects requests
with more than five comparisons or four data types. The desktop editor can
select more types. Dispatch reports the limit before starting a scan and
preserves the current snapshot. It also rejects invalid or missing operands.
The [pinned buttons](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/scanner/element_scanner_toolbar_view.rs#L363-L390)
both use the Add tooltip. The port labels Remove separately. Adding or
removing a row requires release over the original control. Cancelling
leaves the draft intact.

A relative operator omits the operand while retaining its draft. Numeric
rows share the format selected in any value box. Each draft uses the engine
API's 4096-byte UTF-8 limit. The editor refuses an insertion that would
exceed it. Rust uses an unbounded string. Squalr checks nonempty values
with the engine constraint builder when inputs change. It leaves blank
fields neutral and marks invalid drafts in red.

The Linux desktop follows the pinned [scan action sequence](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/scanner/view_data/element_scanner_view_data.rs).
New scan sends Reset. Collect values locks the type picker when a requested
snapshot has collected bytes. Start scan sends New only for the first pass,
then sends ElementScan. Later passes reuse the snapshot, including after
a successful scan with zero matches. The synchronous executors run on
the event thread and can delay input. Counts come from response metadata.
Opening a different process or closing the current one discards pending
actions and the prior results while retaining the editor drafts.

A press on one process cannot submit a scan on a different PID.
The Linux desktop check uses supplied regions and the same keyboard
actions and engine executors as the application.
For integer equality the Rust scanner can search raw bytes. A decoded
Omega window holds one value per candidate, so the runner uses the existing
scalar iterator when the byte search would read several numeric values
as a single operand. Explicit byte patterns, masked searches and byte-wide
elements retain their byte search. The desktop check verifies two separate
result ranges around a rejected value and their full 64-byte snapshot span.

The [results view](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/element_scanner_results_view.rs)
keeps one engine page in the desktop session. Query resolves the zero-based
index after a scan, page change or page size change. While the pane is
visible, Refresh follows the page's global handles every 50–5000 ms according
to Scan settings. It preserves the selected range and scroll offset. Loading
a page resets both. Reads use the scalar type width. Supplied regions return
the elements overlapping the requested interval, including interior offsets.

The [pinned result filters](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L589-L647)
use the surviving counts for every type, including types hidden by the
current selection. An omitted filter selects all types. An explicitly
empty selection shows no rows. Refinement removes unavailable choices
and selects the surviving types if every checked type disappeared.
Changing the filter clears the row selection and returns to page zero.
Refresh uses the original global handles even for overlapping addresses.

The desktop seeds the result format from the scan editor. Later changes
to the table format apply to both value columns independently of the editor.
The scanner only accepts types with identical format sets. The display
menu lists those shared formats in the pinned order.

List and Query share the same scalar page reader. In Rust, Query can
also read into a template cloned from the current value. Omega's scalar
transport uses the primitive type width for both commands.
Both commands use the configured page size with a minimum of one.
The desktop uses the same page plan. It reserves space for the actual
number of returned rows and reuses the buffers for smaller pages and
timer refreshes. The table stores its pixel offset as a 64-bit value
and draws only the rows intersecting the viewport. Row clicks and freeze
checkbox clicks use separate ranges of input IDs.
A new page or a change to any checkbox cancels a held freeze click.
The desktop displays primitive values
through the existing codec and uses the address formatter for absolute
and module-relative rows.
The [page selection](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L1021-L1096)
stores an anchor and a moving end. Shift-click and Shift with Up or Down
extend the range in either direction. The 64-pixel footer centers the current
page between four arrows above the metric size and count. The page
field accepts decimal digits and commits on Enter. The header and
footer stay visible before a scan. Their result controls activate
when the engine returns types.

The [result selection callback](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L994-L1148)
opens the [five scan result properties](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/scan_results/scan_result.rs#L52-L81)
in Details Viewer. All valued rows share these names. Omega projects
the first selected row in page order and keeps the global handles of
the whole range for edits. The current page supplies the latest value.
Polling preserves the editor draft and display format while the field
remains available. Changes to the process, page, range or handles
invalidate the selection. Value edits use the first row's type and
default format to send text to the existing set-property command.
The Boolean field uses the same freeze command as the table.
Both editors lend all selected references to the engine in one call
and refresh the page once. The freeze registry still holds at most
64 addresses.

The [pinned Add actions](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L1150-L1184)
send the page's scan result references to the project item executor.
The action bar adds the selected range. A double-click adds one row.
On Linux and Windows, the desktop resolves the destination from the selected
directory or the selected file's parent. It refreshes Project Explorer after a save
and preserves the folder selection. The port also warns in the scanner
footer if no project is open or the engine added fewer items than requested.

The Output prompt queues the [pinned add request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/command_line/project_items.rs)
with its explicit global references and optional target directory. The
desktop consumes it once through the same project store as the scanner.
Omitting the destination uses the project root even when a subfolder is
selected. A successful change refreshes the hierarchy and Details Viewer.
The port logs the outcome directly. Rust requests a repaint on receipt.

The shared [destination resolver](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/services/projects/project_item_file_mutation.rs)
uses a selected directory directly or takes the parent of a file. Known
item types take precedence over filename extensions. An out-of-project
selection falls back to the item root. The port rejects parent components
inside the item path to avoid walking outside that root during creation.

The [Rust request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/project_items/add/project_items_add_request.rs)
owns a vector and an optional path. Omega borrows both for synchronous
dispatch. The CLI and Output size reference storage from the argument
count and keep the decoded path in the command's word buffer. Output
retains the submitted line in history until dispatch. Scanner and TUI
actions borrow their selected rows directly. The project store still has
a 256-item limit and 512-byte path buffers. The command can carry longer
paths, but a destination that cannot fit in the project store fails
before any items are written.

The [value editor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/element_scanner_results_action_bar_view.rs#L209-L279)
has a separate draft and numeric format. It validates against the visible
filter. Enter and the check mark both [submit the selected references](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L402-L441)
to the same set-property command. As in Rust, the response carries no
per-row status. The port immediately requests a fresh page to show the
observed values. It shortens the empty field's hint as the column narrows.

The [Rust results shortcuts](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/element_scanner_results_view.rs#L670-L685)
use the window focus manager to keep Space and Delete out of text editors.
The software desktop scopes these shortcuts to the results table. Space
on a focused button activates that button. The page field keeps its draft
until Enter commits it or Escape cancels it.

The [row and selection freeze commands](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L1220-L1335)
send the page's global handles and refresh the displayed state from the
engine. A row checkbox leaves the selection alone. The action bar shows
a mixed selection in either ordering. Rust's initial unchecked state can
miss an unchecked row preceding the first checked one. Both checked and
mixed selections request unfreeze. The footer reports partial failures.

The [pinned freeze task](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-session/src/tasks/snapshot_scan_result_freeze_task.rs)
uses the results-read interval. Omega runs one iteration on the desktop
event loop before a due refresh, including when the pane is hidden. The
interval is independent of page changes. A busy event loop can delay it.
The registry holds 64 addresses, each with up to eight bytes. If a named
module disappears or adding its offset would overflow, that iteration
skips the entry and reports the failed write. Reset clears the registry.

The [pinned Delete action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L1186-L1219)
uses the global handles in the visible range. The desktop runs the
snapshot command synchronously and queries the page again, so it skips
Rust's optimistic removal while waiting for a reply. A partial deletion
shows a warning in the footer. The 32-pixel action bar aligns the trash
button with the type column.

The engine can delete from a retained snapshot after the process closes.
The desktop discards its queued actions when the process changes. Duplicate
and stale handles do not count twice or emit extra update events. The
snapshot coalesces adjacent global indices into half-open ranges. The
next refinement commits the ranges to the filters. A reset clears them.
A single collection uses clipped local offsets directly. For interleaved
types, one forward merge records the offsets at each range boundary.
Counts and filter rebuilding use those same offsets. An empty type
contributes no address to the union of remaining ranges.

The [pinned snapshot](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/snapshots/snapshot.rs)
uses a growable set. Omega retains up to 64 disjoint ranges, each of
which may span multiple pages. At capacity a new isolated range is
declined, but extending or joining existing ranges still works. Near
the 64-filter limit per collection the engine checks a trial rebuild.
If it would lose any surviving rows, the pending set stays unchanged
and the selection reports zero new deletions.

The snapshot retains the byte stride of its decoded elements while
trimming both current and previous values and recollecting pages.
Supplied pages in a merged region share one stride. This storage
stride is independent of the scan alignment.

The [pinned column dividers](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/element_scanner_results_view.rs#L596-L636)
start at 40% and 70% of the table. Dragging the first moves both, while
the second moves independently. The port stores the positions as ratios
of the table width at the last drag. It reserves the scrollbar gutter to
keep both menus and dividers aligned as filters or pages change. Below
316 logical pixels the 36-pixel freeze column collapses and the selection
checkbox remains available in the action bar. Below 280 logical pixels
of usable width the table uses type names without row icons and restores
the saved ratios when the pane widens.

Memory Viewer and Code Viewer use the engine's memory query and byte
reader. Both support supplied pages on Windows and Linux. Live byte
reads still require the Linux provider. Losing the last available
source clears the cached pages even when the pane is hidden.
It follows the [pinned chunk selection](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/view_data/memory_viewer_view_data.rs#L688-L740)
with 16 bytes per row, 256 bytes per request, one extra chunk on each
side and a 500 ms refresh interval. Each chunk records its readable
prefix separately. An unsuccessful read never exposes an earlier value.
The cache covers the viewport of the largest supported software surface.
The page offset and selection endpoints stay 64-bit throughout navigation.
Changing or detaching the process clears the cache even in a hidden tab.

The [selection limit](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/view_data/memory_viewer_view_data.rs#L1244-L1257)
is 2 MiB inclusive in either direction from the anchor. Keyboard navigation
tracks the cursor separately from the active selection endpoint. Select All
leaves the scroll position unchanged and places the cursor at the page start.
Escape clears the grid selection or cancels the active address or page input.

The [copy shortcut](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_view.rs#L134-L148)
uses the complete selected range. It formats each cached byte once, with
`??` for gaps, into a page buffer sized for two digits per byte and one
space per separator. Copy never reads additional target bytes. With no
selection the clipboard stays unchanged.

Memory Viewer and F6 share the engine session's selection cache. Like the
[pinned desktop](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/view_data/memory_viewer_view_data.rs#L1458-L1487)
and [terminal](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/memory_viewer/pane_state.rs#L33-L55),
they index visited chunks by page base and offset. A sparse table grows
with visited chunks. Only a selection extending outside the grid's
current window needs a contiguous buffer for interpretation and copy.
A fresh page query or a change of process clears the table. Rust can
retain a previous sample after a read fails. The port discards the
unreadable suffix on each refresh to keep the grid and selection in
agreement.

The [vertical scrollbar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_view.rs#L748-L757)
tracks the first visible row. The software renderer snaps to whole
20-pixel rows. Dragging or pressing the track moves both byte columns
without changing the selected range. Several rows can share a thumb
position on large pages. Grabbing the thumb preserves the exact row
until the pointer moves.

The [Rust layout](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_view.rs#L57-L80)
can clip bytes in the default dock. Omega adds synchronized horizontal
panning for the two byte columns. The row label follows the first
visible byte and uses a smaller fixed-width font so all 16 digits fit.

This first pass reads synchronously on the desktop event thread while
the pane is visible. The engine returns up to 64 pages and 64 modules.
Address lookup uses that subset. The pane reports unavailable reads on
platforms without a native byte provider. The [interpretation panel](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_interpretation_panel_view.rs)
shows the selection address relative to a known module or as an absolute
address. It previews 16 hex bytes, 80 escaped Unicode characters and up to
eight values per whole-element array. The numeric rows use the same codecs
as scan results. The eight-byte pointer row displays the little-endian
value without following it. The list scrolls independently of the grid.

The panel displays NUL as `\0` to keep embedded zeros visible to the desktop
text backends. Typed rows require the entire selection to be present in
the current page cache. Selecting outside that window produces the same
unreadable notice as a short read.

The [numeric row buttons](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_interpretation_panel_view.rs#L48-L72)
send a project item create request with the first selected address and
the type identifier, including any array extent. The folder follows the
Project Explorer selection. The Memory Viewer checks the process, range
and type again before saving. Failed saves appear in the panel until
the next selection or retry.

The [grid menu](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/memory_viewer/memory_viewer_view.rs#L425-L466)
uses the same project command. A secondary click within the selection
targets its lower endpoint and full length. Elsewhere the target is the
clicked byte. Blank space on a row targets the address in its label,
which follows the first visible byte when panned.
This action only needs an address and a count, so it also works outside
the cache. Editing, paste and long typed previews are pending.

The [Code Viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/code_viewer/view_data/code_viewer_view_data.rs#L532-L595)
uses the same page reader with its own cache, cursor and page index.
It starts decoding up to 128 bytes before a 4096-byte window and stops
at the first unreadable byte. It keeps an index of instruction offsets
within the window. Even a window consisting entirely of one-byte
instructions fits without dropping a row. The renderer requests
assembly text only for visible rows. Address input puts the requested
byte a quarter of the way into the window when the page boundaries
allow it.

The [Code Viewer copy commands](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/code_viewer/code_viewer_view.rs#L1258-L1314)
use the clicked row for the address. The byte and assembly commands
use the entire selected range. The byte range ends immediately after
the last selected instruction. Assembly text joins rows with a semicolon
and a space. A process change or a refresh that removes a selection
endpoint cancels the pending command. The desktop publishes text to
the system clipboard. Rust also retains private copies for its instruction
paste actions, which are still pending here.

The [Code Viewer project action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/code_viewer/view_data/code_viewer_view_data.rs#L1119-L1164)
uses the same selected folder and module lookup as Memory Viewer. It
creates one item at the lowest selected address and includes every byte
of the last instruction. A single multi-byte instruction also gets an
array type. The first decoded line supplies the trimmed preview.

The desktop imports the ARM, PowerPC and x86 plugins directly and checks
the process architecture and the registry's enabled flag. The x86
decoder supplies branch targets for the [jump lanes](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/code_viewer/code_viewer_view.rs#L341-L424).
Its opcode coverage is narrower than Rust's iced-x86. The ARM, Thumb
and PowerPC plugins format one instruction at a time and do not supply
branch targets yet. Unsupported encodings in those plugins appear as
`??`. The two viewers share the same Linux, page count and synchronous
read limitations. Code editing and debugger actions are pending.

The [Debugger Trace pane](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/debugger_trace/debugger_trace_view.rs)
uses the engine's active sessions. It keeps the [Rust ordering and selection keys](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/debugger_trace/view_data/debugger_trace_view_data.rs).
When a session changes, the pane copies just the fields needed to draw
each row. Register snapshots stay in the engine. The session service
currently holds 16 sessions with 16 records each. Reading those groups
directly avoids truncating the entire view to the list command's first
16 records. A revision on the trace store tracks new and repeated hits
even when the event queue is full or another listener drains it.
Reopening the tab refreshes the groups.

Pause, resume and stop call the in-process engine synchronously by
session ID. The desktop still lacks the attach prompt and native trace
collection.

The [value preview](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/debugger_trace/debugger_trace_view.rs#L377-L459)
uses the watched address for a data breakpoint and the accessed address
for an instruction trace. An instruction with no accessed address has
an empty value cell. An unavailable value shows `??`. Every header
edits the same type and format. The pane starts with `i32` and its
registered default format. Changing the type keeps a supported format
or selects the first available format.

The pane combines and sorts unique addresses across sessions for the
`debugger_trace_preview` virtual snapshot. The desktop reads up to 16
addresses per event loop pass using the same scratch space as Project
Explorer and Symbol Tree. A refresh starts every 250 ms while visible.
Repeated hits with unchanged addresses leave the pending batch intact.
New or removed addresses keep samples for the remaining keys. A process
or type change clears the old samples.

When a successful read has bytes but the shared formatter returns no
text, the [trace fallback](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/debugger_trace/debugger_trace_view.rs#L461-L525)
uses the first 16 bytes. Type IDs ending in `be` select big endian.
An initial `i` selects signed decimal, and `f32` and `f64` use the
existing float formatter when enough bytes are present. Hexadecimal
and address formats show the float's bits. A sample holds up to 130
characters for the `0b` prefix and 128 binary digits.

The [trace project action](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/debugger_trace/debugger_trace_view.rs#L1209-L1316)
uses the selected folder and the engine's address resolver. It saves a
module offset when possible. An accessed address takes precedence over
the instruction address and creates an `i32` item named after the offset
or absolute address. Instructions use the architecture on the record,
then the opened process architecture, then the unknown 64-bit default.
Their preview uses the same text or hexadecimal bytes as the row. The
trace action rejects names over the project's 256-byte limit. The menu closes when its
target disappears. The Rust patch and restore actions remain pending.

On Windows and Linux the desktop Process Selector uses the same process
list executors as the TUI. The [pinned toolbar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/process_selector_toolbar_view.rs)
offers Refresh and Windowed. The [28-point process rows](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/process_entry_view.rs)
reserve space for an optional icon. The [full list keeps provider order](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/view_data/process_selector_view_data.rs#L547-L648).
The windowed list sorts by ASCII case-insensitive name and then PID.
The port sorts an index and paints only the visible rows. The entry,
order and icon buffers grow together when a full query reports too many rows.
An incomplete window walk can produce a partial list even with spare capacity.

On Windows and Linux, Output sends `process open` and `process close`
through the selector's session executors. The prompt keeps the submitted
line in history until dispatch so the parser can lend the full decoded
search name to the executor. A successful open updates the shortcut and
requests its icon. A rejected replacement keeps the prior attachment.

The [pinned Output dispatcher](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/output/output_command_dispatcher.rs)
leaves list results to engine logging. The port prints the count after
filters and limits. This synchronous query owns a separate result and
leaves both selector snapshots intact. Output accepts `--fetch-icons`
but skips the pixel lookup because the log only displays text. Windows
engine callers requesting icons still receive them with the rows.

The [pinned shortcut](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_shortcut_bar_view.rs#L179)
requests only windowed programs. A full refresh supplies both views
through a sorted index of its windowed entries. A later shortcut refresh
uses a separate windowed snapshot. Both snapshots grow independently.
The full pane keeps its rows, scroll position, icons and click revision
even if the shortcut needs a larger buffer or its query fails. When
Windowed is checked, the pane and shortcut use the same filtered result.
Like the [pinned selector](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/process_selector_view.rs#L23-L28),
the desktop starts the full list in the background at startup. Switching
filters resets the scroll position. A spinner replaces the rows and
scrollbar from the time the pane requests a list until the reply arrives.
The toolbar remains active. The shortcut keeps cached entries selectable
and shows a spinner in a 32-point row only when waiting with an empty
list. Detach stays above that row when connected.

The software renderer draws the [egui 0.33.3 spinner](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/widgets/spinner.rs)
as an antialiased arc with round caps. The desktop uses the process
worker's existing wakeups to update the animation at most 25 times per
second while visible.

The desktop runs one process worker at a time. The worker has private
provider state and its own page buffer. The UI checks for completion
between frames, joins the worker and publishes only the requested view.
Repeated requests for the same view share a pending query. A different
request replaces the pending choice and discards the superseded reply.
This differs from Rust's separate outstanding requests for each filter.
The desktop runs the same job synchronously if thread creation fails.
It joins outstanding work before the window closes or the event loop
replaces its storage, then retries interrupted work when the loop resumes.

Windows and Linux cache one icon per provider row in each snapshot. Once
input drains, the desktop queues up to 16 distinct rows, starting with
the opened process and then the popup and visible rows. A pending list
request goes first when the current batch finishes. The worker gets
copies of the process names and exclusive use of the lookup tables.
The desktop keeps painting the previous handles until it joins the
worker. A direct lookup for an absent row is discarded if the selection
changed, even if the new selection has the same PID. Failed lookups
become eligible again five seconds after the desktop receives the reply.
The batch size and retry delay follow the [pinned selector](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/view_data/process_selector_view_data.rs).
Rust requests RGBA images asynchronously through the engine. The Windows
worker loads executable icons and returns native handles for drawing
into the software surface. It closes each process handle after
querying the path and destroys cached icons before replacing or releasing
their snapshot. This prevents a reused PID from inheriting an old row icon.

The closed shortcut retains its own reference to the opened process icon
across list refresh, filtering and buffer growth. Linux retains the Cairo
surface and Windows uses CopyIcon. A missing row can be resolved directly
from the opened PID and name. A successful replacement or detach releases
the previous selection. A failed open leaves it alone. The [pinned combo
box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/combo_box/combo_box_view.rs)
uses a 16-point icon and eight points of padding on either side.
The caption recovers the icon space if no image is available.

The Linux desktop and engine share the [pinned process query](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-targets-native/src/process_query/linux/linux_process_query.rs)
lookup order of executable basename, first command argument, comm and
displayed name. GIO supplies installed application entries, so visibility,
directory precedence and duplicate IDs follow the XDG desktop environment.
The port ignores NoDisplay entries and indexes Exec, StartupWMClass,
desktop ID and stem. It tries direct icon paths before indexing the user
and shared icon trees, skipping directory symlinks to avoid loops.
For desktop drawing GdkPixbuf decodes to 16 × 16 pixels. SVG
support depends on a loader such as librsvg. Rows that resolve to the
same icon name share one Cairo surface. Each row owns a reference and
the name index borrows it. Refresh and shutdown discard the index before
releasing the rows. Discovery and decoding run on the process worker.

The [pinned process shortcut](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_shortcut_bar_view.rs)
has its own 32-point row below the menus. The port uses the same four-point
left inset and 224-point selector width. The popup expands to fit
names and keeps Detach above the scrolling rows. As in the [pinned combo
box item](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/combo_box/combo_box_item_view.rs),
the popup leaves eight points on either side of the icon. A pressed row
keeps its tint while the pointer moves outside. The tint follows the
captured choice only while its bounds and list revision still match.
Choosing a shortcut entry or double-clicking in the pane resolves a PID
against the displayed list. On Linux and Windows both controls use
the engine's process commands. The caption changes after a successful
open or close. The macOS provider remains outstanding.

The Windows GUI and TUI resolve the request against a fresh snapshot
with the same PID and name filters as Linux. Unlike the [pinned Rust
provider](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-targets-native/src/process_query/windows/windows_process_query.rs#L242-L273),
selection requests only `PROCESS_QUERY_LIMITED_INFORMATION`. The native
provider imports [IsWow64Process2](https://learn.microsoft.com/en-us/windows/win32/api/wow64apiset/nf-wow64apiset-iswow64process2)
to identify the target architecture and pointer width. This requires Windows
10 version 1709 or newer on desktop systems. The engine owns the
handle. It opens and checks a replacement before releasing the old one,
keeps the existing selection on failure and closes the current handle on
detach or shutdown. Live scans still require a memory provider.

The [title bar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_title_bar_view.rs),
[project list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_selector/project_selector_toolbar_view.rs),
[open project](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_hierarchy_toolbar_view.rs)
and [process list](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/process_selector/process_selector_toolbar_view.rs)
use transparent toolbar buttons. As in the [pinned button](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/button.rs),
the software renderer draws the hover or press tint with four-point
corners before the icon. The button keeps the pressed tint while the
pointer is held outside. Releasing outside cancels the click. The port
retains the extra Rename and Delete shortcuts for a selected project.

The desktop also offers the project folder picker in the center of an
empty or failed list. On failure it points to the diagnostic in Output.
Both shortcuts use the same Browse action.

The desktop represents the 14 pinned windows as tab groups and nested
splits. A singleton uses a one-tab group. Each split has at least two
children, so 14 groups need at most 13 split nodes. Moving a tab removes
empty groups and collapses splits with just one remaining child. A split
along its parent's axis adds a sibling there. The other axis creates a
nested pair. Divider drags keep each neighbor within 10% to 90% of their
combined space. Weights use integer millionths and cumulative boundaries
round down to whole pixels.

Each [dock title bar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/docked_window_title_bar_view.rs)
is 28 pixels high. Its two 36-pixel buttons use the pinned maximize and
close icons. As in Rust, a maximized pane keeps the same icon and adds
the Fullscreen label. The blue main footer has no fixed status text.

A pane with multiple visible tabs reserves 24 pixels per footer row with two pixels
between rows. The [pane titles](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_window_view.rs#L99-L127)
and tab labels share the same names. Saved layouts still use stable
window IDs. The software renderer measures all 14 labels in the heading
font at startup and on DPI changes. It measures labels and toolbar
items under the same transform used to draw them. GDI can round glyph
advances differently on a scaled device and a larger unscaled font.
Each tab has a natural width between 96 and 160 pixels. The
[pinned footer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/docked_window_footer_view.rs#L140-L186)
reserves ten pixels on each side of the caption for both measurement
and drawing. Rust clips the centered text. The software painters use
an ellipsis and show the full name on hover when the measured heading
exceeds the remaining width. The entire tab still accepts clicks and drags.

As in the Rust footer, a greedy pass counts the rows.
The second pass balances the tab count and stretches all rows before
the last to fill the pane.

The footer uses the pinned theme's 2.6-second pulse for tabs that need
attention. Project Explorer keeps the warning tint until a project opens.
Details Viewer tracks new details by revision, including selections with
the same number of fields. Output looks at new log records and gives
errors priority over warnings. It follows the write counter because
the history length stays at 4,096 after the first eviction. The pinned
Rust cursor uses the length and can miss arrivals in a full history.
Opening Output or Details Viewer clears its alert. Hidden tabs retain
their state but do not schedule frames. Alerts are local to the session.

Two cases need extra handling to keep the final tab reachable. For
example, four 96-pixel tabs followed by two 160-pixel tabs fit in three
rows of 288 pixels. The pinned loop takes two, two and one, omitting
the sixth tab. Here the final row takes both remaining tabs and shrinks
them proportionally to 144 pixels each.

On short panes the port reserves at least half the space below the title
for controls, except when even a single tab row needs more room. It
compresses the tabs across the remaining rows. For example, at 512 × 256
the default right pane fits five long tabs in three rows. The top left
pane uses one row so its toolbar remains clickable. The same rectangles
drive painting, selection and drag targets.

Squalr selects its software renderer at build time. On Windows, GDI
writes a top-down DIB. On Linux and macOS, Cairo writes an RGB24 image.
Both painters provide tightly packed 32-bit rows and keep the pixels alive
until Omega's window host returns from presentation. Cairo rejects an image
larger than the host limit of 8192 pixels on either axis. Rectangle
fills and clips use the same edge rounding as pointer hit testing.
The render profile supplies explicit DPI values to check these rules
independently of the scale reported by the window manager.

Windows, Linux and macOS share the desktop event loop, dock layout,
Output prompt and Project Explorer. Linux and macOS use the same
POSIX entry and project commands. When the list outgrows its storage,
the desktop retries with enough space for the counted entries.

The [default project root](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-projects/src/settings/project_settings_config.rs#L58-L66)
and [project list executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project/list/project_list_request_executor.rs#L18-L49)
allow a missing directory on first launch. After a directory open fails,
the port checks metadata to distinguish a missing root from an existing
file or an access error. It includes the path in the session log for
read errors. The command still returns an empty list if the open fails.
The desktop and TUI discard incomplete rows on a stream error so the
user cannot select an entry from a partial refresh.

Linux and macOS use PangoCairo for UTF-8 measurement and drawing. They
request [Noto Sans at the pinned sizes](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/fonts/font_library.rs#L22)
of 9 logical pixels for previews, 13 for body text and 14 for pane titles
and tabs, with system Sans as a fallback. Windows uses Segoe UI at 11,
15 and 16 logical pixels to keep the same size differences with the
desktop's existing body font.

The smaller font is used for project paths and values, symbol sizes
and offsets, layout field types, resolver values, plugin status and
descriptions in the list, and the plugin ID in the details pane.
The [project item row](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/project_explorer/project_hierarchy/project_item_entry_view.rs#L178-L198)
reserves the measured value width plus eight pixels on the right and
a twelve-pixel gap. That same boundary ends the name's double-click
target. The optional pointer path starts ten pixels after the name.

For names in deletion prompts the renderer
requests bold Ubuntu Mono at 16 logical pixels with a system monospace
fallback on Linux and macOS. Windows uses Consolas Bold at the same size.
Fonts come from the host, so glyph coverage and line breaks can differ
from Rust and between systems.

The Mac app and `desktop_render` profile present offscreen pixels through
AppKit. Their Mach-O imports use [Homebrew's standard prefixes](https://docs.brew.sh/Installation)
and require the matching architecture of Pango and its dependencies.
The desktop locates its settings through dyld and uses the same Darwin
file flags as the CLI. The layout check has a separate settings filename.
The Mac desktop and renderer cross-build for ARM64 and x86-64. They
still need native verification, including display scaling, project I/O
and the pasteboard.

The Windows renderer converts counted UTF-8 labels to UTF-16 for both
measurement and drawing. Supplementary characters use surrogate pairs.
Each malformed sequence consumes its longest valid prefix, or one byte
for an invalid lead, and emits U+FFFD. Labels up to 256 bytes use a local
buffer. Longer labels use a temporary `PageBuffer` with space for
one UTF-16 unit per input byte. The renderer releases the pages after the
synchronous call. The GDI wrapper keeps the entire slice borrowed while
passing its address and exact unit count to `DrawTextW`. It rejects
`DT_MODIFYSTRING`, which would allow Windows to write to the shared
buffer. Allocation or conversion failure skips the label.

Maximizing temporarily starts layout at the selected tab group. Other
panes and dividers have no hit areas until the user restores the layout.
The maximized window follows tab selection and stays out of the settings
file. Closing the maximized tab also restores the layout.

The desktop requests the pinned [divider cursors](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/docked_window_view.rs#L106-L148)
and [drop feedback](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/dock_root_view.rs#L150-L152)
through Omega's window API. The split keeps its resize axis during
capture. As in the pinned [dock footer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/docked_window_footer_view.rs),
pressing an inactive tab leaves the selected pane and alerts intact.
Releasing on the original tab selects it. Once the drag crosses the
threshold, only a valid drop changes the layout. The drop uses the same
target as the painted preview. The title buttons capture independently
and require release on the same button of the same pane.
Squalr chooses the shape after input dispatch, even on motion that
does not redraw the surface. The available system shapes vary by host.
For example, Windows uses the same hand for links and draggable titles.
Wayland compositors without cursor shape support keep their existing cursor.

After a 24-pixel drag the desktop paints the pinned
[drop previews and buttons](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/dock_root_view.rs#L159-L235)
over the visible panes. GDI stretches one solid pixel per color with
constant alpha. Cairo uses an RGBA source. The fill and highlight use
disjoint horizontal strips within each layer so the corners do not
darken from overlapping draws. Corners use whole logical pixels and the
1.5-pixel outer preview stroke rounds to two. The
[tab marker](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/docking/docked_window_footer_view.rs#L551-L575)
takes 7% of the tab width, bounded to 6–10 pixels and clipped to the tab.

The Windows menu toggles visibility without deleting the
window or its saved ratio.
A hidden active tab yields to the first visible sibling. A split divides
the available space among visible children in proportion to their weights.

The File menu follows the pinned `main_toolbar_view.rs`. Its export
action requires an open project and requests folder display. It uses
the same pending request as Output and leaves the draft and command
history intact. The Rust menu declares Select Project but has no
matching callback. Here it reveals Project Explorer and focuses the
selector or the open tree. Exit uses normal desktop shutdown.

The [main title bar](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/main_title_bar_view.rs)
uses the original 24-pixel logo, a 32-point bar and three 36-point
controls. The desktop requests a client frame through
[`{system}/window/window.omg`](https://github.com/CathedralOS/Omega/blob/8fed63a5f9c48ae01a6e12c1bd7ecead436d850f/source/library/system/window/README.md).
The standalone window tests share the desktop's bundled `system`
dependency. Their service list excludes clipboard and process listing.
Squalr handles clicks, capture and cancellation locally
and delegates native movement, sizing, minimize and maximize to the
window manager. On Windows the first left press in the title area
starts native move tracking before Squalr takes pointer capture. The
system tracks the drag threshold. A native double-click still requests
maximize or restore. The custom frame uses the current Windows zoom
state or the last committed Wayland configure to turn off resize grips
when maximized. The title and controls then accept presses all the way
to the top edge, including Close in the upper right corner. X11 keeps
the resize grips because its host does not expose maximized state.
Linux waits for motion beyond three logical pixels.
AppKit uses the original press, mirrors the controls and keeps its own
edge resizing. Close follows the same shutdown path as File → Exit Squalr.
The software surface is opaque. It cannot make the outside corners
transparent. The client clip, hit testing and cursor use the same
logical origin inside the frame at each zoom level.

The toolbar follows the pinned order of File, Layout, Windows and Help.
The Plugins pane is available through its dock tab and Windows menu.
The Windows menu uses the Rust labels and groups, with Debugger Trace
appended so a hidden trace pane can be reopened. Saved pane IDs keep
their original order. Short windows wrap the menu into two columns when
there is room. Keyboard navigation continues down the first column and
then down the second. Left and Right switch toolbar menus.

The [toolbar headings](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/toolbar_menu/toolbar_header_item_view.rs)
and enabled commands activate on release. Pointer capture keeps a held
command from switching to a neighboring menu. Release checks the original
menu, row and bounds and whether Export is still available. A resize
that moves the row cancels the click. Escape, lost capture and focus
loss also cancel. Clicking outside still dismisses the popup on press
and consumes the click. Keyboard activation remains immediate.

About replaces the dock between the live toolbar and the blue footer,
as in the pinned `main_window_view.rs`. The layout and drafts stay in memory.
The toolbar remembers the editor that had focus when the menu opened.
Closing About restores that editor only if the pane is still active.
An open toolbar menu receives clicks and keys before the card. Windows and
Layout can update the dock behind About. Select Project closes About
so Project Explorer is visible.
The link and Open Website button use the same fixed URL. For pointer input
the press and release must land on the same control. A failed browser
request leaves the panel open and shows an error.

The [Rust About panel](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/main_window/about_take_over_view.rs)
reads the package version at compile time. This build displays the version
from the pinned `squalr/Cargo.toml` and selects platform and architecture
for the target. Update the version and the decoded `app_icon_small.png`
in `squalr/src/ui/draw/logo.omg` when the pin changes. The software renderer
uses stepped corners for the ten-pixel card radius, the normal UI face
and nearest-neighbor logo sampling. Short windows shrink or hide the logo
and omit the subtitle when necessary to keep the controls accessible.

The pinned egui 0.33.3 focus handling uses Tab, Shift+Tab, Enter and
Space. The software desktop uses the same keys. Its focus order follows
the visible pane titles in screen order. Tab stops inside a pane belong
only to its active view. The tab strip, Settings categories and plugin
list each use a single stop with arrow navigation. This differs from
egui's spatial focus search. The shortcut table in README.md documents
the desktop-specific keys for hiding, maximizing, reordering and editing.

The software desktop adds keyboard equivalents for the pinned
`docked_window_view.rs` divider drags and `dock_root_view.rs` drops.
With a pane title focused, Shift and an arrow move the right or bottom
divider by about 16 logical pixels. At the outside edge the opposite
divider moves. Both directions use the same divider and the pointer
path's weight limits. Ctrl and an arrow move the tab across the midpoint
of the shared edge. Holding Shift as well splits the tab from its group.
On macOS, use Command in place of Ctrl for moving and splitting tabs.
Moving and splitting ignore key repeats. The same drop operations
preserve the selected tab and refresh newly exposed Settings and Plugins.
The blue footer shows a shortcut hint during keyboard title navigation.

The [pinned desktop](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/app.rs#L31-L40)
uses solid 16-point scrollbars with a four-point gap on the inside.
The track ends at the right edge of its viewport. Rows, focus outlines
and drop targets stop before the gap. Output and plugin details keep
space for the bar while measuring text so that showing it does not
change line breaks.

The pinned app disables floating scrollbars but keeps the
[foreground colors](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/style.rs#L580-L650)
from egui's floating style. The software painter uses the dark track
and the idle, hovered and pressed foreground colors with rounded corners.
As in [egui's scroll area](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/containers/scroll_area.rs#L1370-L1442),
only the handle brightens on hover. Pressing anywhere on the track keeps
the handle white until release, even outside the pane. Wheel scrolling
and release recheck the handle under a stationary pointer without
selecting a different picker row.

The [egui grip](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/containers/scroll_area.rs#L1186-L1197)
scales with the visible fraction of the content. Squalr sets its minimum
length to 48 points. On tracks of 48 points or less the port lowers that
minimum to half the track so the grip can still travel.

The pinned desktop uses egui's [40-point wheel step](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/input_state/mod.rs#L100-L109)
and [exponential smoothing](https://github.com/emilk/egui/blob/0.33.3/crates/egui/src/input_state/mod.rs#L463-L528).
The port applies 90% of the remaining distance over 100 ms, with a
16 ms first frame and a 100 ms cap per frame. Vertical point deltas
below eight bypass smoothing. The software renderer carries fractional
points across frames so rounding does not shorten a gesture.

Moving between panes or between the Plugins list and its details
stops the previous motion. Button, key, focus and resize events clear
it too. Pickers still snap to rows. The port applies wheel events
immediately during a drag so the drop target follows the pointer.

The [pinned Details Viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_view.rs)
reserves 32 logical pixels for icons and at least 80 per text column
while dragging. As in the pinned [field row](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_entry_view.rs),
each row is 32 logical pixels tall. A fixed four-pixel divider separates
the icon and name. The name and value share a second, draggable divider.
Below 112 pixels on the name side, the software desktop hides the icon
and fixed divider so the name can use the full width.

The software desktop applies the drag limits to the
scrollable viewport, excluding its scrollbar. Below 192 pixels the
minima no longer fit, so it retains proportional resizing from 10% to
90%. The divider highlights on hover and during the drag. As a keyboard
alternative, Shift+Left and Shift+Right move it by five percentage points
per press. Shift+Home and a double-click on the divider restore automatic
sizing, including the extra space for type pickers. The footer shows the
shortcuts while the viewer has keyboard focus. Text editors and menus
keep their own key handling.

The Windows message loop reads Shift with `GetKeyState` for the queued
Tab event. Navigation repeats while a key is down. Outside text entry,
holding Enter, Space or Delete performs one action. Keyboard edits use
the same typed commands as pointer controls and persist at the end of
the message.

The desktop reads and writes the pinned `DockSettingsConfig` JSON beside
the executable. The reader accepts `Split`, `Tab` and standalone `Window`
nodes. Like the [pinned settings loader](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/models/docking/settings/dockable_window_settings.rs#L124-L168),
it keeps partial layouts, removes the retired symbol table and adds
missing tabs to existing groups anchored by Output, Element Scanner
and Details Viewer. Standalone windows stay standalone. A hidden or
misplaced active tab falls back to the first visible member.

The [Rust visibility toggle](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/models/docking/docking_manager.rs)
requires a window that already exists in the tree. Omega also lets the
Windows menu and direct shortcuts restore omitted panes. The pane joins
the first available neighbor from its default group, then falls back to
a visible group or the first hidden group. When a standalone anchor
gains a sibling, the other missing tabs in its migration list stay
hidden so they do not appear on the next launch.

The reader rounds positive split fractions to millionths. The writer
emits a standalone window for a singleton group. An unknown or repeated
window, a split with fewer than two children, an unsupported ratio or a
tree left empty after migration causes a fallback to the default layout.
The reader stages the tree before replacing the live layout.

Like engine settings, the layout uses page-backed buffers and atomic
sibling replacement on Windows. The desktop coalesces drag changes until
release, loss of capture or shutdown. Loading alone leaves the file alone.
The layout is frontend state and travels separately from engine settings.

The desktop Settings inspector opens on Memory like the pinned view.
Both frontends decode the same typed General, Memory and Scan list
responses. Each desktop edit sets a single request field. The Rust views
listen for list and set responses. In the synchronous standalone engine,
each settings setter advances its category's revision. Before painting,
the desktop checks those revisions and requests the latest values for
changed categories, including changes from commands outside the pane.
Each observer tracks its own reads. Saving settings leaves these revisions
intact. Opening the pane or switching tabs still reads all three lists.
Sliders update the engine while dragging and save the final value on
release, loss of capture or exit.

The desktop uses the pinned [Settings tabs](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/tab_menu/tab_menu_view.rs)
and [group box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/groupbox.rs)
geometry. Each tab is 96 by 28 logical points. Below 288 points the tabs
share the available width so all three remain reachable. A matching release
switches the category and refreshes the values. General and Scan use groups
up to 412 points wide. Memory fills the available width. The border starts
halfway down the title, with 12 points of padding around the controls.
The port reserves space for the scrollbar and uses a fixed 24-point title
line with the desktop heading font.

Settings uses the pinned
[checkbox](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/checkbox.rs)
and [combo box](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/combo_box/combo_box_view.rs)
click behavior. Pressing shows feedback. Releasing over the same control
or menu option commits the choice. A setter that changes the displayed
category while the pointer is held invalidates that click. The port
extends each checkbox's hit area to its row and shows tooltips for
clipped names and menu values. Hovering a slider label or a disabled
setting can show a tooltip without making the label clickable.

The pinned Memory view ties both query checkboxes to the same boolean.
The port makes the alternatives exclusive. All memory clears
`only_query_usermode` and user-mode memory sets it. The custom range row
is disabled because the pinned view has no handler. Settings and Plugins
share the pinned 16-pixel check mark. The software sliders use the
[pinned slider](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/ui/widgets/controls/slider.rs)
ranges, a 128 by 8 pixel track and a round 20-pixel handle. A click sets a
value immediately and dragging continues outside the pane.

Narrow panes stack slider and menu labels above the controls. The dropdown
uses the same button and rows as the other desktop combo boxes. It stays
inside the pane when all 26-pixel rows fit above or below the field. When
space is tight, it uses the full client for placement and paints over
neighboring panes. A client shorter than the entire list still divides
its available height among the choices. The keyboard focus outline, hover
and click targets all use that placement. The first click outside the
menu closes it without activating a control behind it.

In the TUI, the seven-row Info block reads the engine mode, process and
project state. The Plugins pane calls
the same typed list and enablement handlers as the CLI. These return
synchronously. F5 loads the list, and a manual refresh or toggle replaces
the visible states while preserving the selected ID. A successful toggle
saves the open project through the same executor as the CLI. The terminal
uses shorter status messages for a saved change, a session-only change
and a failed save so the outcome fits beside the plugin name. A failed
save leaves the change active in memory. Local engine changes refresh
the list and process compatibility on the next tick.

The terminal Output pane reads the session's 4096-record history in
chronological order. It counts continuation records as part of the same
message and treats the first retained fragment as a line if its prefix
was evicted. The Rust pane clones the log history on every tick. Here
the pane remembers the write count and line limit, then reads only the
tail it needs. It refreshes at startup, on idle polls and on request.
Clearing affects only the preview. Automatic refresh preserves the last
action's status. The status row uses one final period even when the
pinned summary adds another to an already punctuated message.

The terminal follows the pinned ratatui-core 0.1.0 buffer. It clips each
span at an extended grapheme boundary, drops controls and zero-cell
symbols, and treats ambiguous widths as narrow. The tables come from
unicode-segmentation 1.12.0 and unicode-width 0.2.2. See
[the generation instructions](tools/terminal-unicode/README.md).
The renderer writes each visible UTF-8 run through `Console::write_stdout_bytes`.
It sends a cursor position or an erase command in a single write. The system
provider handles short writes. Malformed engine text displays one question
mark per invalid sequence.
Actual glyphs and cursor advances depend on the terminal and font.
For example, tmux 3.2a can clip the second picture in a joined emoji
at the right edge even when the application writes the complete sequence.

POSIX input assembles UTF-8 across polls. Windows pairs UTF-16 key
records across key releases and resize notifications. The guard enables
UTF-8 console output for the session and restores the saved code page on
exit. Invalid input is discarded without swallowing a following command.
As in the Rust panes, process and project search accept printable ASCII
and the project name editor uses its narrower character set.

The F6 grid follows the [pinned Memory Viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/memory_viewer/pane_state.rs).
A refresh keeps the page containing the previous base when possible,
then selects its first byte. Page navigation preserves the cursor offset.
Seeking into a gap chooses the nearest byte, with ties going to the first
page in query order. The desktop and terminal share this lookup. The
default memory query uses `FromUserMode` as in the [Rust request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/memory/query/memory_query_request.rs).
The mode enum itself still defaults to `FromSettings`.

The terminal reads the visible 256-byte chunks and one neighboring chunk
on either side through the same synchronous byte range reader as the
desktop. The window refreshes every 500 ms and when its bounds change.
Each chunk records its readable prefix. A failed refresh discards the
previous bytes in that chunk. Returning to a page refreshes the visible
window and preserves the other cached chunks for interpretation. Closing
a process or changing its ID or handle invalidates the cache and pending
seek even when F6 is hidden.

The seek editor keeps the full draft as it grows and displays its trailing
digits on narrow terminals. As in the pinned parser, the value must fit
in an unsigned 64-bit address. Leading zeroes do not count toward overflow.
The engine currently returns up to 64 pages and 64 modules. On short
terminals the grid takes precedence over the summary. Hex editing remains
unported.

[Memory Interpretation](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/memory_interpretation/pane_state.rs#L145-L315)
shares the desktop byte decoder. The terminal shows up to 16 hex bytes,
six array elements and 32 characters of escaped UTF-8. The desktop keeps
its eight-element and 80-character previews and its pointer row. Both
escape NUL as `\0` so a zero byte stays visible. Unavailable bytes appear
as `??` and numeric rows are withheld until all selected bytes are
cached. The terminal preserves the selected label across
refreshes, including the array length. Adding a typed row uses the lowest
selected address, relative to its module when possible, and creates the
item in the selected folder without an initial preview.

The [project and symbol shortcuts](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_memory.rs)
resolve the selection before switching to F6. Project items use the
[stored root offset and module](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/project_items/built_in_types/project_item_type_address.rs).
A negative or symbolic root gives offset zero, even if a preview resolves
the symbol. Older Omega items without a stored chain use their separate
address and module properties. Claims use their current locator.

The viewer searches the cached module list in order with ASCII case
folding and checks for address overflow. It queries the pages once on a
miss and retries. If the offset still cannot be resolved, Omega reports
the failure in the viewer. The next tick loads bytes at the final cursor
before updating Interpretation.

F7 follows the [pinned Code Viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/code_viewer/pane_state.rs)
and its [project shortcuts](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_code.rs#L160-L244).
A focus request must fall in a mapped page. The decoder starts up to
128 bytes before a 4096-byte window and indexes the instruction starts
inside it. The highlighted row is the first instruction at or after
the requested byte, or the final instruction if none follows. The
requested address stays in the summary until the user moves.

The terminal and desktop share the session's window cache and instruction
index. Both stop at the first missing byte and decode text on demand.
As in F6, Omega refreshes the active window synchronously and discards
failed reads. The Rust terminal retains caches by page. Instruction rows
follow the [pinned width rules](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/app_render.rs#L425-L475).
On short terminals Omega reduces the summary to leave space for instructions.
Narrow terminals use shorter navigation and action hints so all seven
workspace keys fit in 80 columns. The built-in decoders have the same
instruction coverage as the desktop.

The TUI refreshes Project Explorer at startup and on request. Linux shares
the CLI's directory reader. Windows uses the desktop reader. The engine
counts all validated projects and writes paths into a borrowed slice.
If the count exceeds capacity, the TUI allocates room for the reported count
and repeats only the directory read. A create, rename or delete runs once.
Each row holds a path and one index for the filtered list. The pane
preserves selection by directory across refreshes. Search
uses ASCII case folding and a separate growable buffer so switching panes
keeps an unfinished settings edit. Listing and project changes have
separate host bindings. Windows supports navigating, filtering, refreshing,
creating, renaming, deleting, opening and closing projects. The Windows
tree supports folder creation, movement, ordering and deletion. Struct
Viewer edits names and typed fields. The Windows symbol list supports
deleting saved claims. macOS still lacks project storage.

The TUI follows the [pinned project query selection](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/project_explorer/pane_state.rs#L690-L710).
The selection and the rows fitting the current viewport share one
request per item. The reader uses the same header height and centered
row range as the terminal renderer. It samples just the selected item
when the tree is hidden. Each input or timer tick can process one batch
of 16 queries. The idle poll wakes every 100 ms, so short intervals may
take longer. A project reload invalidates samples before slots can be
reused. The next tick refreshes the new selection.

Both clients use the project service to resolve targets, materialize
virtual snapshots and format typed samples. The TUI uses the registry
default format. The desktop also uses item display preferences. Both
request a byte window for instructions. Code Viewer and the project
previews use the same built-in decoders through the session's instruction
service. The pinned Rust GUI declares a direct x86 plugin dependency.
In Omega the built-in plugin package owns the x86, ARM and PowerPC
dependencies. Neither client writes the sample into project properties.

In the pinned TUI, the search field can take the only remaining entry
row. The port omits the blank separator in panes with six or fewer
content rows so a project name can remain visible. In the Windows list,
panes up to eight rows high also condense the summary to the mode,
filtered count and available keys.

The project name editor uses the pinned ASCII character set. It keeps the
search prefix and pending name in the project input buffer. Linux and Windows
create and rename commands submit through the engine and reselect by the
returned path. The UI rejects `.` and `..` as directory names and refuses
names above the engine request limit of 256 bytes. Create, rename and delete
reuse the session's load workspace independently of the opened project.
The pending log holds two project metadata snapshots between drains.
Catalog invalidation and close events use ordinary queue entries, so a
rename can retain both identities and both directory notifications.

On Linux and Windows, project selection invokes open, close and delete synchronously. The active
marker comes from the engine's opened project. The Rust pane clears its
local selection of the active project when that project is deleted. On
Linux the port closes the corresponding engine session too, so the
privileged catalog and watcher cannot retain deleted state. On Windows
the project must be closed before deletion.

Opening and closing a project now run the set-project-symbols request
executor. The pinned Rust `project_symbol_sync.rs` sends an owned catalog
and waits for a reply. Standalone Omega dispatch is synchronous, so
`RegistrySetProjectSymbolsRequest` borrows the live modules, layouts,
resolvers and claims until the executor returns. The registry keeps its
own copies of accepted layouts. An invalid count leaves the registry
unchanged. The default request installs an empty catalog.

On `linux_x86_64`, Omega's `size_of` measured `PrivilegedCommand` at
29,813,296 bytes on `af9a788` and 92,232 bytes on `0a2a285`. The
29,813,280-byte catalog remains in project storage. The `project_storage`
profile overwrites the source after dispatch, tries an invalid count,
checks the installed layout, then clears it and verifies the generation
and notification count.

The pinned `project_symbols_list_request_executor.rs` clones the same
catalog twice, once inside `ProjectInfo` and once on its own. Omega keeps
one owned copy of the project info on pages. The executor always supplies
the two options together, so the open case exposes the catalog inside
that snapshot. The closed case has neither. Failed allocation has its
own diagnostic. A native Linux x86-64 measurement put the inline size of
`ProjectSymbolsListResponse` at 32 bytes, down from 29,989,000.

The command executor gives the process provider a page buffer for up to
256 initial rows, or fewer for a smaller requested limit. If a full
buffer truncates the result, the executor releases it, doubles the
capacity and takes a fresh snapshot. The final response owns those
pages. A list with icons also owns a separate image buffer indexed in
row order. This keeps ordinary process rows small and delays icon lookup
until filtering, limiting and any retries are complete.

On Linux the native provider first captures the socket state and takes
a snapshot of numeric directories in `/proc`. It decodes `getdents64`
records with Omega's POSIX directory reader and appends PIDs to a
`DynamicBuffer<u32>` in enumeration order. The second pass applies PID,
name, window and count filters. A disappearing process can be skipped.
The provider releases the snapshot after each request. A buffer allocation
failure or malformed directory record fails the request. A read error
ends the walk with the IDs seen so far, as in the previous provider.
The terminal pane's separate display limit still applies.

The [pinned icon executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/process/icon/process_icon_request_executor.rs)
collects process IDs in a hash set. Omega's synchronous command borrows
the ID slice for the duration of dispatch. A temporary hash table keeps
the first occurrence of each ID in request order. The response owns one
row per distinct ID, including IDs for which no image was found. Empty
requests allocate no pages. Allocation failure has a distinct result.
The [Rust icon](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/processes/process_icon.rs)
owns a vector of RGBA bytes. Each Omega list or batch reply owns a
single growable byte buffer. Every image records its width, height and
starting offset. Callers borrow the exact pixel range from the reply.
Offsets survive growth and missing icons consume no pixel space. The
separate project metadata codec still uses a 16,384-byte inline image.

On Windows the engine and desktop use the same native executable icon
lookup. The port uses `QueryFullProcessImageNameW` with a limited query
handle. The [pinned provider](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-targets-native/src/process_query/windows/windows_process_query.rs)
uses `K32GetModuleFileNameExW` with a process memory read grant. The
desktop keeps native handles for drawing. For command responses the
engine draws into a temporary top-down bitmap at the system icon size,
flushes GDI, converts BGRA to RGBA and releases the native resources.
The raw memory access is confined to that local bitmap. A failed lookup
leaves its row without an image. Failure to store the pixels releases
the partial batch and returns a failed icon response. The Windows
`process_icons` profile compares the list and batch pixels from Explorer.
The native provider's `windows_icon_pixels` profile uses a shared system
icon and requests a 96 × 80 bitmap even on a standard DPI desktop.

The Linux engine uses GdkPixbuf at the original file size. It strips row
padding, adds opaque alpha to RGB samples and retains the alpha of RGBA
images. A request builds its XDG lookup tables lazily. Rows with the
same icon name share a pixel range in the response. Releasing the tables
and decoded images before publication leaves the reply independent of
the source files. A list without `fetch_icons` skips the lookup entirely.

This adds Linux runtime dependencies on GLib, GObject, GIO and GdkPixbuf
for the CLI. The available formats depend on installed image loaders.
The Linux `process_icons` profile checks missing images and buffer growth.
Its `rgb` and `rgba` modes compare the pixels of the running executable
through both list and icon commands using isolated desktop entries.

The Rust read response contains a valued struct with a vector of fields.
In Omega the materializer keeps its inline value. Publication copies the
roots and their nested properties into one owned page allocation. The
response carries its address and success flag inline. If allocation fails,
the address is retained and the result reports failure. The CLI borrows
the stored value when formatting a successful response. The existing
64-field bound still applies.

Process, memory and registry responses can own pages. Typed readers
return those pages to the next reader on a mismatch. Releasing an unread
mailbox or a discarded command response frees its allocation.

The privileged registry builds each snapshot directly in owned pages.
It sorts the live descriptors there and filters disabled plugins in place.
As in the pinned standalone binding, a registry command also attaches a
catalog to the command result. Consuming the result releases that
attachment before publishing the response. A metadata response retains
its own independent snapshot until the last consumer releases it.
Middleware and session listeners borrow the response. Replacement and
suppression release the previous response. The registry still holds up
to 128 descriptors of each kind. Allocation failure has a distinct case.

The Windows `desktop_check` fills all 16 invocation middleware slots and
verifies that each task and registry command submitted through Output
gets one invocation ID. The registered kinds currently all continue.
The check holds an enabled snapshot while it disables plugins and
fetches a second snapshot. It passes each response through a
different typed handler first, then checks the original generation and
both descriptor tables through the metadata handler.

Unprivileged dispatch transfers the response to its caller. A typed
consumer that requested a different response returns the original pages
to the next consumer. Replacing an unread mailbox releases its contents.
The CLI releases the response after printing and checking export status.
With all three lists on pages, the largest project item response
determines the inline size of `UnprivilegedCommandResponse`. Native Linux
x86-64 measurement put it at 69,440 bytes, down from 4,211,224.

The item tree borrows the standalone engine's opened project on
refresh. It keeps paths and indices into the engine's 256 item slots so
it can restore selection and expanded directories by path without copying
item properties onto the stack. It links parents after sorting to allow
children to precede their parent in the manifest. A single synthetic
`project_items` root is hidden only when it has children.

On Windows and Linux, Space looks up the selected row by its stored
path before toggling activation. This prevents a stale row from toggling
an unrelated item that reused its slot after a reload. The TUI passes
the tree selection directly to the same activation executor as the CLI
and desktop. Numeric address targets use the engine's freeze handler.
Address and pointer rows start with the stored freeze value or `??`,
matching the initial Rust tree.

The session's [virtual snapshot resolver](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-session/src/virtual_snapshots/virtual_snapshot_resolver.rs)
accepts one read response at a time. Within a refresh, completed rows
supply identical reads by requested address, module and full symbolic
layout. Two queries can share a read and retain distinct IDs and pointer
paths. A failed final read retains the resolved target and its failed
response. An unresolved pointer ends its path in `??` and has neither.
The session publishes a complete batch against the version that started
it. A query change during a refresh leaves another refresh due.

Each snapshot holds 16 queries. Query IDs can contain a full 512-byte
project item path. Snapshot pointers hold all 64 offsets supported by the
project chain. An address item's first link supplies its root, leaving
up to 63 offsets. The formatted path has room for a 512-byte root and
64 full-width hexadecimal addresses with separators. The intermediate
read cache refers back to the query for the module name, which keeps
the cache from storing a copy of that name at every step.

Each step uses the declared 24-, 32- or 64-bit unsigned type with its
byte order, provided that layout is registered. As in the [pinned resolver](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-session/src/virtual_snapshots/virtual_snapshot_resolver.rs#L194-L222),
a short read fails the step. The cache distinguishes little-endian and
big-endian pointers at the same address.
The read request allows a 256-byte module name. The resolver skips a
read that would truncate the name.

While Project Explorer is visible, the desktop schedules visible rows
and the selection, including selected rows outside the viewport. The
controller visits up to 16 queries per event loop pass. Reads run
synchronously on the UI thread. The configured interval is clamped
to 50–5000 ms. The live provider runs on Linux. Desktop checks also run
on Windows with a supplied byte source. Both sources read the requested
field width within the engine's 64-byte field limit.

The preview uses the first field of the resolved layout, limits arrays
to four elements and decodes the first instruction for instruction items.
The tree owns the formatted text, evaluated pointer path and bytes for
the Details Viewer format menu. Detaching or changing processes clears
samples. Saved values and freeze targets stay intact.

For one selected address or pointer array, Details Viewer uses the
[declared element size and count](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_view.rs#L806-L820)
to open Memory Viewer. Instruction types keep their separate presentation.
As in [Rust](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_view.rs#L676-L727),
activation resolves the current item after checking the process handle,
project selection and symbol generation. Direct addresses need only a
fresh page list. A pointer uses the existing snapshot reader with an
empty field list. This reads just the pointer chain, discards cached
hops and leaves the periodic preview alone. A failed lookup preserves
the previous selection. Retry resolves the target again immediately.

For an address item, the desktop, terminal and list command resolve the
root and every named offset in a private copy of the target. As in
[Rust's address target](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/project_items/built_in_types/project_item_type_address_target.rs#L112-L155),
the project catalog looks up each name in the target module. If a name
is missing or an offset exceeds the signed range, the preview skips the
read and the stored target stays symbolic. Removing the last resolvable
symbol clears the previous sample on the next refresh.

A pointer item uses its stored segments directly. At the first symbol
the [snapshot resolver](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-session/src/virtual_snapshots/virtual_snapshot_resolver.rs#L120-L142)
retains the resolved prefix and appends `??`. The same rule applies even
if the project has a claim with that name.

On Linux and Windows the tree uses the name editor for new folders and scans
the target's children for the first free name in the sequence
`New Folder`, `New Folder 2`, and so on. It applies the same name limits
as the project editor. Creation and deletion use paths relative
to the opened project directory, including the `project_items` component.
The pane keeps a pending delete confirmation by path across refreshes
while the item exists. Confirming it consumes the pending path. Opening
another project clears it. The pane refuses to remove the synthetic root.

The Windows TUI submits one confirmed item per request. Project Explorer
submits up to 64. Both check the loaded path under the hidden root,
canonical parent, name and file or directory type again before deletion.
Both refuse reparse points. The confirmation flows report a missing item
as a failure. Output and the pinned executor skip it. A selected folder covers its selected
descendants after successful removal. The executor continues after a
failure and reloads once for the completed deletions. Both views report
a partial failure if the order cannot be saved after a successful reload.

On Windows and Linux, sibling reordering walks the full tree in preorder, including collapsed
descendants. Only the links around the selected sibling pair change
during the walk. The live graph stays intact until a successful save.
The TUI passes up to 256 paths to the same sort code as the CLI, whose
request list holds 64. Both normalize paths against the opened directory
and keep the requested spelling of each known item. Windows reads the
latest metadata, ranks the live items in the staging workspace and saves
the new order before updating the session. It does not reload item files.
The pinned executor changes the in-memory manifest before saving.

On Windows and Linux the TUI follows the pinned single-source move workflow. It keeps
a path across navigation and refreshes while the source exists. A file
destination resolves to its parent. The existing item move executor
relocates the item on disk, reloads the project and updates the manifest.
A successful move or a fresh project clears the staged path.
Windows drag and keyboard moves require a loaded destination directory.
As in the pinned command, a typed move creates missing directories.
Windows limits creation to the project item tree and checks each directory
before continuing. Windows checks loaded descendant
path lengths and refuses reparse points. A rename never replaces an existing
item. As in the pinned executor, a batch keeps successful moves even when
another source fails. The engine reports the completed count and reloads
once to prune the old paths and include the new ones. A failed metadata
save after a move leaves the reloaded tree visible.

Project Symbols borrows the opened catalog's claim rows on every draw.
It retains the full locator across refreshes, including the module name,
so equal offsets in different modules stay distinct. The Linux and Windows
commands share the symbol delete and item promotion executors. Before
deleting a symbol the TUI checks that the selected row still has the same
locator. With five or fewer content rows the TUI shortens the header to
keep the selection visible. Promotion leaves overwrite disabled and
requires an open process, as in the pinned executor.

Struct Viewer borrows one selected item's property list on Linux and Windows. It
checks the tree path and project slot before reading or changing a field.
It uses a selection-relative viewport and compresses the pinned summary
to leave space for fields in small terminals. A growable session buffer
stores each visited field's exact UTF-8 name and display index. On a
refresh or item change the viewer looks up names again and clamps each
index to the available formats. Selecting a nested field clears the
choice for its name. Clearing item focus clears the history. These
choices leave the project's saved preview settings unchanged.

The editor supports UTF-8, UTF-16, Shift JIS and Windows-1252 strings,
integers and floats in either byte order, fixed arrays of those numbers,
and single `bool8` and `bool32` values. The pinned TUI submits decimal input with `ContainerType::None`.
This port keeps the field’s numeric element count as the desktop does,
so entering a single number cannot collapse an array. Backspace removes
one scalar like Rust's `String::pop`. The pending line scrolls by
grapheme. An edit that exceeds the byte limit leaves the whole previous
value intact. Decimal input uses the engine numeric parser. The TUI
cycles Boolean previews but always parses Boolean edits in word format.
The desktop parses each draft in the selected format, including Boolean
digits in the chosen base.
Read-only, nested and unsupported fields reject input. Linux submits the
typed details command except for directory names. Windows uses the
typed value for individual fields and the rename command for both files
and folders. The viewer follows the returned path and refuses to rename
the synthetic root.

Windows checks the selected file, parent chain, property type, numeric
element count and read-only flag before publishing a field edit. It
replaces the selected JSON value in the original document and validates
the result with the project decoder. It preserves unrelated fields and
plugin metadata.
A rename reserves no placeholder. It moves the original without replacement
and publishes an edited file through an exclusive `item.tmp` under the
project directory. If publishing fails, it tries to return the original
to its old path. A failed Windows file move leaves the old display name
intact. The pinned details command keeps the name edit after a failed
move. A successful rename reloads
the tree and updates all descendant paths in the manifest. The response
retains the new path even if saving the order fails so both views can
report the failure and follow the completed move.

The TUI initializes the edit line from the selected field's active display
format. Ctrl+U starts an empty edit. Escape restores the stored text.
An edit blocks format changes until saved or discarded. The editor uses
the same 4096-byte limit as DataValue. When only one or two rows fit,
the pending edit takes the place of the selected field. On Windows, the
save command copies the validated properties into the open project and
notifies subscribers after the file has been written.

The port keeps three intentional differences from the pinned TUI.
Changing item or field discards the draft so it cannot be applied to
a different value. Enter on an untouched preview skips the write so a
hex or binary preview cannot be parsed as decimal. An unquoted `r`
refreshes only when there are no unsaved edits. Ctrl+V quotes the next
printable character.

On Linux and Windows the TUI Process Selector loads synchronously at startup
and on request. The engine fills a caller-provided slice through the process
list executor. The pane starts with 256 rows. If the provider fills the
slice and reports truncation, the pane doubles storage for the processes
and their visible indices, then requests a fresh snapshot. Search rebuilds
only the indices. Refresh and search keep the selected PID if it remains
visible, then fall back to the first match or no selection.
The Linux provider reads the name between the
opening and final closing parentheses in `/proc/<pid>/stat`, preserving
spaces and parentheses within the name.

On Windows, Omega's system library supplies the process IDs and UTF-8
executable names. The provider grows temporary row and name buffers until
the snapshot fits, then marks the owners of visible top-level windows.
It applies the request filters before the row limit. The TUI filters the
returned rows locally as the search changes.

The [pinned terminal tick](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/app_tick.rs#L12-L38)
coalesces process and plugin notifications. The standalone Omega terminal
drains its own session queue before drawing. It applies the latest process
selection and refreshes the plugin list once per batch. When the queue
fills, the terminal rereads the session so a missed close cannot leave
the old selection visible. Scan results use their revision and Output
reads the log history independently. Both viewers invalidate their page
maps, cached bytes and selections on a change of process ID or handle,
including while hidden.

The pane reports a partial list if storage cannot grow or the window walk
is incomplete. The shared process name owns up to 777 UTF-8 bytes. This
covers the complete name returned by [Omega's Tool Help reader](https://github.com/CathedralOS/Omega/blob/799ac123573216703fc4532da125b09b985d8a79/source/library/system/process_list/platforms/windows/tool_help.omg).
The field holds 260 UTF-16 units including the terminator. Each remaining
unit needs at most three UTF-8 bytes, and supplementary characters take
four bytes for two units. Keeping the name in the row increases storage
per entry and lets a selection outlive the source snapshot without a
separate allocation for every string.

The [Windows provider](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-targets-native/src/process_query/windows/windows_process_query.rs#L289-L298)
lowercases the search term once and each complete candidate before the
substring comparison. This preserves context for Greek final sigma and
supports mappings that change the byte length. Case-sensitive searches
compare the original bytes. The [Linux provider](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-targets-native/src/process_query/linux/linux_process_query.rs#L256-L266)
and local TUI search retain ASCII-only matching.

The [list and open options](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/command_line/process.rs)
distinguish a missing search term from an explicit empty string. Both
requests borrow the complete decoded term through synchronous dispatch.
The parser keeps its bytes in the command workspace and reads later
flags into the remaining space. Each provider rejects a term that cannot
fit in any candidate after case conversion, without matching a prefix.
The TUI leaves `fetch_icons` off, as in the pinned Rust request.

On Linux and Windows, the first successful process open focuses Project Explorer.
Subsequent opens refresh the active tree without moving focus. Symbol
promotion uses the same opened process in the standalone engine.
macOS still lacks a process provider.

The F2 workspace follows the [pinned scanner state](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/element_scanner/pane_state.rs)
and [pane key handlers](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/pane_key_handlers.rs).
The scanner starts with i32 selected. Results start unfiltered and
adopt the selected types on each toggle and query. The type grid uses declaration
order and the active filter list uses lexical order. Scanner inputs
append to the initial zero. A digit replaces a lone zero in the
[results draft](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/scan_results/pane_state.rs).
Each of the five constraint rows and the results draft keeps a separate
slot in growable page storage.

The terminal follows the [pinned scan and collect handlers](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_scan.rs#L101-L275).
The first `s` prepares a snapshot. Further scans refine the current
results until reset. Collection with selected types and nonzero byte
coverage also starts a result set. The editor sends immediate and delta
operands as decimal scalars. Relative comparisons leave the draft intact
and omit it from the request.

The standalone dispatcher checks for an open process and an available
memory provider before submitting either command. It reports failed
responses and rejects an empty type selection for a scan. Collection
still accepts an empty selection. The shared request holds four types
and 4096 bytes per operand. Oversized requests leave the current page
intact. The Linux provider and supplied data use the same request path.
Windows and macOS still lack a live memory provider.

The [pinned results commands](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_scan.rs)
run synchronously against the standalone session. The TUI uses the same
page plan as the CLI, including the configured stride on a short final page.
It grows the result array and two index columns to fit the actual row count.
The visible slots point into the full page. A parallel array holds their global
handles in display order so Add and Delete can borrow a selection as a slice.
A timer tick reuses the handle array for all loaded rows, refreshes them in
place, then rebuilds the visible index. Reset and exit release all three arrays.

Query filters intersect the scanner grid
with the snapshot's type set so selecting more than four grid cells
still includes every matching snapshot type. An empty filter set in a
query returns no results. Locally it exposes the full loaded page.

Queries restore both selection endpoints by global index, then by
position when possible. Manual and timed refresh use every handle on the page,
including locally hidden rows. Refresh and local filtering clamp the
selection by position. Each Shift movement starts from the previous
cursor position. Rows and the value draft use the shared numeric
codec for decimal display. Narrow panes abbreviate the
[pinned row labels](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/scan_results/entry_rows.rs)
and short panes drop help and repeated totals to keep results visible.

The [pinned tick handler](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/app_tick.rs#L218-L247)
consumes a counter for scan result updates. The standalone port reads the
session's revision before drawing. Multiple changes result in one query,
which takes priority over a timed refresh. A manual query, deletion or
reset that already applied the new revision consumes it immediately.
The first nonempty page is eligible for an immediate refresh. Later
refreshes use elapsed monotonic time since the previous automatic
refresh completed. The interval follows the scan settings and is clamped
to 50–5000 ms. The input loop can wait up to 100 ms between checks.
Automatic updates keep any edited draft. Failed freeze writes show a warning.

In Scan Results, `f` applies the [pinned selection rule](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_scan.rs#L484-L556).
If any visible row in the selection is frozen, the command unfreezes
the entire selection. Enter sends the draft as a decimal scalar to the
`value` field. As on the desktop, the shared executor borrows all
selected handles in page order. The terminal refreshes the whole
page once after the command. The set-property
response is empty, so a refresh does not guarantee every write succeeded.

The standalone terminal runs the session's freeze task on the result-read
clock before refreshing, even after switching pages or hiding a type.
It checks the process ID and handle before editing or restoring values.
A different target invalidates the old writes. The port rejects drafts
over 4096 bytes and preserves the failed freeze count through the refresh.
The current freeze registry can hold 64 addresses. It reports refused
entries as failed toggles.

Both `x` and Delete resolve the visible range in page order and send
its stored global references to the deletion executor. As in Rust, a
reply triggers a query even when some references were stale. The query
adjusts the current page when deletion removes the last row on it.

The [pinned Add command](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch_scan.rs#L560-L626)
uses the same visible range. On Linux and Windows, `a` sends those
references to the open project in page order. Project Explorer supplies
the selected directory or the selected file's parent. Its tree refreshes
after insertion and retains the selected path. Standalone requests run
synchronously, so the TUI shows the final count or failure without a
separate in-progress state or channel timeout.

The [pinned viewer](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/struct_viewer/pane_state.rs)
defines a scan selection source. Its
[key handlers](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/pane_key_handlers.rs)
have no shortcut to activate it from Scan Results. The port adds
`v` to focus the existing Struct Viewer in Project Workspace and Esc
to return. Source refresh reads the loaded page. The results pane
still owns the range and its global handles. Each row has the same
five field names, so projecting only the first row in selection order
from top to bottom gives the [common fields and first values](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/structs/valued_struct.rs)
without building a property list for every selected row.

Result fields use the same renderer and format controls as project
fields. They have their own format history for the five names. This
keeps a pending project edit intact when switching sources. Clearing
the result selection clears that history.

The [pinned commit path](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/command_dispatch.rs#L341-L485)
parses the trimmed draft in the field type's default format. Even with
a hexadecimal display, numeric edits use decimal. The terminal sends
the resulting value through SetProperty or sets an explicit Boolean
through Freeze. Both commands borrow the selected global handles in
page order, refresh once after dispatch and refocus the first field.
SetProperty has no per-row success count. Freeze reports the number
of failed references.

The port keeps unfinished edits through automatic value refreshes and
checks the process, result revision and visible range before submitting.
While editing, `r` is text so that users can enter `true`. Esc cancels
a draft before it can return to Scan Results. The results pane keeps
its own numeric draft throughout.

The port shortens help text and status messages on narrow terminals.
Below 55 content columns, brackets around a type replace its checkbox
so all ten names fit at 80 columns. Short panes reserve space for the
selected row. Long numbers show their latest digits. The TUI omits
controls and telemetry for live operations that are still unavailable.
Reset calls the shared executor synchronously. Replacing or clearing
snapshot regions also clears deleted indices as in
[Rust's set_snapshot_regions](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/snapshots/snapshot.rs).

The TUI reads all three settings categories at standalone startup. F3 uses
the CLI's typed list and set executors synchronously. Edits send the full
selected category. A pending numeric edit grows in page-backed storage.
The Scan page size follows the pinned u32 input range before clamping to
1–1024. The engine stores the resolved memory alignment, so the TUI starts
at the effective value when a file omits alignment. Linux, Windows
and macOS load and save the executable-relative files.

The Info panel reads the active project's directory from `ProjectInfo`
on each draw. Like the [pinned session header](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/app_shell.rs#L197-L254),
it replaces backslashes with slashes. With at most two nonempty path
components it preserves all separators. Otherwise it displays `.../`
and the last two components. The stored path stays unchanged.

The [Project Explorer summary](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/views/project_explorer/summary.rs#L22-L58)
uses the original directory in Hierarchy and Symbols. The selected name
comes from the filtered project list. The active name and directory come
from the open project. In Hierarchy the visible item count follows the
selected path so the project row has room for the directory.

Blocks use the pinned workspace split percentages and the TuiTheme palette.
The terminal renderer rounds cumulative pane boundaries to whole cells.
The event loop checks for dimension changes after input and after a 100 ms
idle wait. Windows uses visible console bounds, and POSIX uses TIOCGWINSZ.
The [pinned loop](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-tui/src/app/app_shell.rs#L119-L129)
draws before polling each event. Omega writes a full terminal frame, so
queued events share a redraw. Each event still passes through the decoder
and dispatcher in order. A resize or an empty queue flushes the pending
frame immediately. With continuous input, the loop repaints once 16 ms
have elapsed or 64 events have deferred the frame. Checking readiness does
not consume a key or expire a partial escape sequence.

The macOS ARM64 binding places the variadic size pointer on the stack per
[Apple's ARM64 calling convention](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms).

The CLI writes help, version information and interactive diagnostics to
stdout. One-shot parse errors, launch argument errors and HTTP bind failures
go to stderr. The port omits Rust's timestamped startup logs and log prefixes.
The CLI still reports generic reasons for name resolution and listener
failures.

The engine API's prompt formatter recognizes Omega's `squalr_cli` product
name alongside Rust's `squalr-cli`. Both can carry the Windows `.exe`
suffix. The one-shot help text retains the pinned spelling.

The interactive CLI processes the final unterminated line once and exits
on EOF. The pinned Rust loop keeps trying to parse empty commands on a
closed input stream. Exiting avoids a busy loop and unbounded error output
when a pipeline ends. A read error stops the session, and invalid UTF-8
is diagnosed before dispatch. The console provider exposes a read-failure
flag without the OS error number. The separate IPC shell continues to wait
independently of standard input.

The nine command options that accept an `AnonymousValueString` use the
same parser for validation and request construction. The rightmost two
semicolons delimit the format and container. The CLI keeps offsets into the
original word until required arguments and help have been checked. It then
decodes the failing word for the diagnostic. A stored anonymous value still
has room for 4096 bytes of text. Some command-specific token buffers are
smaller.

Scan constraints distinguish bare relative operators (`==`, `!=`, `+`, `-`)
from comparisons with a typed operand. For example, `==42;dec;` compares
against decimal 42 and `==42` is invalid. The shared parser trims the whole
constraint and the operand separately. It retains byte offsets during
option validation and builds the stored operand only for the request.
The CLI prints the underlying format or container error before the option
error. Repeated result references are individual unsigned decimal values.

The shared integer parser reports the first invalid digit or overflow for
each target width. Options that accept hexadecimal input recognize `0x` and
`0X` before the optional plus sign. Patch bytes parse as unsigned 64-bit
integers before the separate range check. Diagnostics keep the original
spelling even when request decoding can skip leading zeroes.

When distinct options each have an invalid value, fresh processes of the
pinned Rust CLI can report different options for the same input. Omega
reports the first invalid value in input order. The verifier isolates
these failures and checks ordering within a repeated option.

The CLI decodes symbolic struct definitions in its line-sized word buffer.
A semicolon separates fields. Empty segments are skipped, and an explicitly
empty definition has zero fields. Memory read requests and project layouts
share the field parser, including array counts, pointer widths, offsets,
display formats and unassigned spans. The request retains the current
64-field limit, 256-byte field names and 32-byte type identifiers.
Field errors use the existing 512-byte error buffer. The inline parser
for HTTP requests retains its 512-byte command workspace.

On Linux, the CLI and TUI load `project_settings.json` at startup and
register its root with the project manager. Both list commands and the
name-based create, open and delete commands use that same path. The
configuration file sits beside the executable. A relative root resolves
from the working directory. If that file is missing or invalid, both
front ends look for a `Squalr` folder under XDG Documents.

The pinned `directories` 6.0.0 and `dirs-sys` 0.5.0 read `user-dirs.dirs`
from an absolute `XDG_CONFIG_HOME` or from `$HOME/.config`. The last
valid `XDG_DOCUMENTS_DIR` assignment wins. The port accepts double-quoted
absolute and `$HOME/` paths, treats `$HOME/` alone as disabled and
decodes backslash escapes without running a shell. It falls back to
`./Squalr` when there is no usable entry.

Linux reads `HOME` and `XDG_CONFIG_HOME` from `/proc/self/environ` at
startup. A nonempty `HOME` takes precedence. When it is empty or
unavailable, dirs-sys calls `getpwuid_r` with the real user ID. The
CLI and TUI read that ID from `/proc/self/status` and run
`/usr/bin/getent passwd <uid>` directly to consult the system account
database. This keeps the Linux CLI on Omega's allocated stack. Importing
libc directly requires the entire CLI to fit the 8 MiB loader stack.

The account lookup requires a complete record for the requested ID,
a nonempty home and fewer than 4096 bytes of output. A missing helper,
an unreadable ID or a failed lookup leaves the default at `./Squalr`.
An absolute `XDG_CONFIG_HOME` still selects the directory containing
`user-dirs.dirs`. The configuration file path must fit in 4096 bytes
including the terminator, and the full project root must fit in 512 bytes.

The shared decoder requires both settings and rejects duplicate keys
for either one, trailing data and a trailing comma. The port also
rejects an empty root or a path containing a zero byte. These inputs
cannot safely identify a project directory with the current path
helpers. A failed decode leaves the original settings unchanged. The
Linux and Windows loaders read the full document into page-backed
storage. The folder path holds 512 bytes.

Linux and Windows share the default project name and suffix rules.
Both reserve the folder with a single directory creation and retry
only on a collision, including an existing empty folder. Rust checks
existence before creating the directory. Reserving the name directly
prevents concurrent creators from choosing the same folder.

The Linux project list command reads one directory stream to the end.
It keeps the filesystem's order and skips missing or invalid metadata.
Rust returns a vector of decoded records. Omega stores validated paths
and original JSON bytes in a growing buffer with two end offsets per
project in a separate index. `decode_listed_project` loads any row into
caller storage without reopening the file. The 72-byte response owns both
buffers until the last consumer releases them. Failure to grow the
response discards the partial list and returns `Failed`. As in Rust,
the CLI prints no rows for this command. Each path can hold 512 bytes.

The Linux `project_storage` profile links a saved symbol catalog into 256
project directories, one through a symlink, and writes a 257th with a
full 256-path manifest.
This grows both the index and the document buffer. The test includes a
missing file, a directory and a dangling link named `project.json`,
malformed JSON and an invalid byte after 128 KiB of otherwise valid
input. It removes the source tree,
then checks all 257 names, file paths and catalogs after a typed response
mismatch. It also checks an out-of-range lookup and a missing root.

Project open, rename and item reload stage the directory tree in a shared
session workspace. The directory walk borrows it and closes outstanding
directories on failure. Only the live item prefix is copied into the open
project. The depth-first walk resumes each parent's directory batch after
visiting a child, holding one descriptor per active level. The POSIX
loader borrows child names directly from the parent's directory records.
Omega decodes the record lengths and dot entries. Linux starts names at
byte 19. The [Darwin 64-bit record](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/dirent.h)
adds a name length before the type, so names start at byte 21.
The loader opens directories with the host's `O_DIRECTORY` and children
with `O_NONBLOCK` so a FIFO cannot stall metadata inspection.
It calls `Filesystem::metadata` on the open child descriptor. A directory named
`folder.json` is still a directory. A non-directory with the JSON
extension must resolve to a regular file, including through a symlink.
Other attachments are ignored. The 512-byte path and 256-item limits
(including the root) still apply.
Creation and loading require the complete `project_items` path to fit.
The project directory can use 498 bytes plus an optional trailing slash.
An overlong creation request fails before any directory is created.
Rust uses a recursive walk and a growable map without these bounds.

The CLI and desktop project save command compares the current plugin
list with its defaults before saving. It records only enablement changes
and stores priority only when the order differs. Returning to defaults
removes the configuration. The standalone engine reads the list directly
through its typed executor where Rust waits for a response. If the
configuration cannot fit the stored lists, the command fails without
writing partial settings.

Project saves write `project.json` first, then each existing regular item
file. Ordinary saves skip clean entries. Forced saves rewrite them but
still skip missing items. A direct save of a missing item creates a
directory, even for a name ending in `.json`. Both writers use
`Filesystem::write_all` and preserve existing file permissions on Linux.
A failed item write leaves the dirty flag unchanged and later items
still get a chance to save. Rust also logs the individual error.
The port checks the stored item path against the project's item root
and refuses to write a truncated metadata path. The current path limit
is 512 bytes.

Portable saves and Windows project creation measure the compact
`project.json` encoding before allocating pages and writing the file.
The readers check the byte count and require only whitespace after the
closing brace. The Linux list command retains the bytes it validated.
Project listing and opening use Omega's portable filesystem to check
that the metadata path leads to a regular file before opening it. This
skips FIFOs instead of waiting for a writer. A concurrent rename can
still race that check. The loader measures and reads the same open file,
retrying short reads and rejecting changes in length.
Windows order edits keep the validated document through the tree reload,
measure the replacement and publish it through a temporary file. Only the
sort order changes when it exists. Missing members are inserted without
re-encoding unrelated fields.

The pinned Rust implementation streams each item through serde_json.
Omega's codec operates on byte slices. Item reads use temporary pages
sized from the file metadata. The loader reads up to one extra byte
and rejects a size mismatch. The POSIX tree walk uses the descriptor
it inspected. For writes the encoder measures pretty JSON, allocates
pages and checks the encoded length before opening the destination.
Windows field edits measure the replacement while preserving the rest
of the original document, then decode the complete result before
publication. Each operation releases its pages when finished. The
individual field and item count limits still apply.

The pinned `ProjectItem::load_from_path` calls `serde_json::from_reader`.
The port requires one complete item object, with only whitespace after
it. Both `item_type` and `properties` must be present. Each group needs
a symbolic reference and fields. Every field needs a name, data and
an explicit read-only flag. A scalar requires its type reference and
byte array, even when that array is empty. References must supply their
identifier or namespace. A duplicate recognized member fails decoding.
Unknown members can appear in any order. As in Rust, a full save writes
only the typed members.

The shared JSON reader checks UTF-8, combines escaped UTF-16 surrogate
pairs and rejects lone surrogates and raw control characters in strings.
When skipping a value it checks the nested keys, strings, numbers, literals
and delimiters. The depth of an unknown value is limited by the input
itself. Where serde_json grows a scratch buffer, the Omega reader caches
two blocks of 256 closing delimiters. Each block records the starting
byte of its first container. On returning to an older block, the reader
walks backwards from that position in the child block to recover the
parent delimiters. This lets the reader work on immutable input without
allocating per level. Deep values can require another pass over earlier
siblings. The limits on typed project fields are separate.

The project codec reads `NestedStruct` groups with a queue of reader
positions. Each group owns a range of child fields in the same
`ValuedStruct` as the top-level properties. Root fields grow from the
front and descendants from the back. The existing 64 slots therefore
limit the total fields per item, including descendants. An item that
exceeds this limit fails decoding. A clone retains the descendant
ranges, including the type, bytes, namespace, layout and read-only flags.
As in the pinned serde definition, an omitted `layout_kind` defaults
to `Struct` and the next save writes it explicitly. Unknown field data
variants fail decoding. The port also rejects item type IDs over 64 bytes,
field names or namespaces over 256 bytes and data type IDs over 32 bytes.
This prevents a later save from writing a truncated name or identifier.
The writer visits fields in depth-first order for both measurement and
serialization. Runtime structs continue to use their separate
`ValuedStructPool`.

The pinned `Vec::retain` removes all fields with the requested name.
After dropping or replacing a stored group, or selecting only the fields
common to several structs, the port walks the surviving groups. It packs
their child fields in the original order and adjusts the start of each
range, including empty groups. Editing an ordinary scalar skips this walk.
The port reports a full item when an edit needs another field and checks
room for a missing display name before moving a file. Rust can grow the
vector in both cases.

Project creation uses Omega's `Filesystem::create_dir_all` for parents
and `Filesystem::create_dir` to reserve each generated name. Only
`AlreadyExists` advances the suffix. An explicit or named directory
must return an empty listing before Squalr writes its metadata. The
initial save writes `project.json`. Opening the project creates the
missing `project_items` directory, as in the pinned serializer.

The shared [project loader](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-projects/src/project/serialization/project_serialization.rs)
stages the tree before publishing it. Linux and macOS use directory
descriptors to open each child relative to its parent. Windows uses the
same queued directory walk as the desktop project selector. Each directory
stream closes before the next opens. Both paths clear pending work on
failure so a second open can reuse the same staging storage.

If an item’s parent cannot be created, the port reports failure before
inserting the item. The pinned CLI can leave the rejected item in the
open project until it is reloaded. Both leave the saved project unchanged.
Keeping the rejected row out of the port prevents a later save from
including a path that never existed.

Item creation, duplication and renaming check candidate names with
`Filesystem::symlink_metadata`. Only `NotFound` makes a name available.
Rust’s `Path::exists` follows links and can miss a dangling symlink.
The port keeps that entry and tries the next suffix. Other query errors
stop the operation. New item files use `Filesystem::create_new` before
insertion into the project, so a competing creator keeps its file.
POSIX hosts apply the process umask. Project and item moves use
`Filesystem::rename`. As in Rust, another writer can create an entry
between the destination check and the rename.

For item deletion the CLI follows links when checking the target type.
It skips missing paths and special files, and removes a file link by name.
The port reports metadata failures other than `NotFound` as errors.
Rust’s existence check can treat an inaccessible path as missing.

The Linux project and project item delete commands pass directories to
Omega's `Filesystem::remove_dir_all`. The walk is independent of the loaded
item count and the old 32-level stack. The current POSIX implementation
allows up to 4,096 open levels, subject to the host's file descriptor
limit. It unlinks descendant symlinks and refuses a symlink as the root
of the walk. Rust can remove a root symlink without descending into it.

The `project-items list` response owns a snapshot of the project info,
an optional copy of the original root and a typed page buffer of loaded rows.
The CLI and Windows Output print the populated row count and release
both allocations after display. Output uses the loaded order, including
the root, and shows each item's name, type and stored path. It leaves
Project Explorer's selection and visible rows alone. As with symbol
listings, the desktop text is specific to the port.
A closed project and an open project with no rows remain
distinct. An invalid source count or failed allocation reports a failed
list. The buffer holds one row per source item, up to the project's
current 256 slots. An empty list owns one slot and exposes a zero-length
slice.

As in the pinned [list executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project_items/list/project_items_list_request_executor.rs),
the optional path list selects which cloned rows to refresh. Omitting
the filter refreshes every address and pointer. An explicit empty filter
keeps the original values. Paths match whole components, including the
leaf. Selecting a folder does not refresh its descendants. The root
copy and the open project keep their original properties.

The command reads the session's supplied or native memory source through
the same materializer as the two explorers. It keeps a private reader
and reuses each identical typed query across the whole request, including
failures. No recurring snapshot is registered. Unreadable values become
empty strings in the response. A pointer can still report the steps it
resolved before the failed read. A pointer whose value type cannot be
resolved still shows its path and skips the final value read. The
explorers choose their own visible placeholders. The CLI and desktop
Output continue to print the name, type and path of each item.

The project manifest can store one relative path for each of the 256
project item slots. Requests still carry up to 64 paths at a time.
Normalization keeps the first configured position of each live item and
sorts new entries by path component. A reorder inserts the selected group
at its earliest old position. As in the pinned Rust version, renaming a
configured item can leave a trailing slash in its saved path, including
for a file.

The Linux project item commands compare paths lexically before deleting
or duplicating an item. As in the pinned delete executor, repeated slashes,
`.` and cancellable `..` components cannot disguise the project directory
or its `project_items` root. The comparison preserves leading parent
components and distinguishes absolute paths from relative ones. It does
not resolve symlinks or change the path passed to the filesystem. Rust's
duplicate command only rejects the item root by path equality. The port
shares the stricter delete check so it cannot copy either root into itself.

The item file service follows the pinned `project_item_file_mutation.rs`.
It joins runs of ASCII letters and digits with underscores, falls back to
`project_item` for a name containing no such characters, and tries decimal
suffixes until a filename is available. A file can keep its current name.
Item creation uses exclusive access for new files. File paths still
have a 512-byte limit and the stem buffer holds 256 bytes.

The `name` property in `project-items update-details` changes the display
text and aligns the backing filename. The response includes each path
that changed. A failed move keeps the property edit on the old path.
A directory ignores this property edit. Explicit directory renames take
the last path component and use the resulting directory name for display.
The pinned rename executor replaces only the selected key after moving
a directory. Here the engine also updates descendant keys so the live tree
and manifest still point to the files on disk. It checks that every new
path fits before moving the directory.

The Linux CLI and Windows Output accept up to 64 paths of 512 bytes each
for `project-items update-details`. Property names hold 256 bytes and
decoded text holds 4096 bytes. The parser rejects oversized arguments.
For ordinary properties the pinned details applier stores anonymous values
as UTF-8 text and uses empty text when the value is absent. This operation
can replace a scalar or an entire nested group even when its read-only flag
is set. The flag stays intact. Struct Viewer still requires a writable
scalar of matching type.

The shared details applier converts a typed value once per request.
An explicit property source takes precedence over command-line fields,
even for an empty value. A `DataValue` retains its type and bytes.
Other ordinary values use UTF-8 text, including decimal integers and
lowercase booleans.

For address and pointer items, `freeze_display_format` accepts the
pinned `AnonymousValueStringFormat` spellings and saves the full name.
New preferences are read-only. A replacement preserves the existing
flag. Invalid formats do not count as edits. The port omits the warning
that Rust logs for each invalid item. Other item types use ordinary
property rules, even within the same selection.

Details Viewer follows the [pinned preview conversion](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/view_data/struct_viewer_view_data.rs#L627-L659).
It reads the existing UTF-8 value in the default format for the declared
type and container, then applies the saved display format. Unsupported
preferences fall back to the type default. Empty or invalid text stays
as supplied. The preview uses a read-only typed field in the view.
The format menu and Left or Right send a `DisplayFormat` details edit
to each selected address or pointer item. When a live sample is available,
the viewer applies the preference to its typed bytes. Unreadable samples
use the preview text instead. Runtime value writes remain pending.

For address items, `--property module` follows the pinned
[module setter](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/project_items/built_in_types/project_item_type_address.rs#L145-L180).
Details Viewer displays the target's module even if the stored `module`
property differs. Saving synchronizes that property and `target_data`,
including when the new name is empty. Windows reads the current file
before editing, validates both changes and publishes one document.
Linux prepares the pair before updating the in-memory item.

On a missing target, Omega preserves a legacy eight-byte address as the
first link and removes the old field. Without that address it starts at
zero with `Pointer64`. Rust falls back to zero for malformed targets
as well. Omega refuses the edit when decoding fails or the result
exceeds the storage bounds, to avoid losing existing links.

The CLI and desktop use the pinned
[address target edit rules](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/project_items/details/project_item_details_edit_applier.rs#L93-L119)
for `--address-target-property pointer_size` and `pointer_offsets`.
Typed requests carry the same source separately from the property name.
Both paths skip unknown target fields and other item types, and preserve
any top-level property of the same name. The module mirror is refreshed
from each target when writing a size or offset list.

Standalone `pointer` items use the pinned
[stored property edits](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/projects/project_items/details/project_item_details_edit_applier.rs#L52-L68).
Use `--property pointer_size` or `--property pointer_offsets` in the CLI
and Output. The size is a UTF-8 string such as `24be`, `u32` or `u64be`.
Offsets are a UTF-8 JSON array of signed numbers and symbol names.
The Details Viewer uses the stored rows in their original order and
honors their read-only flags. Each edit preserves the base offset,
module and other properties. An empty stored array opens with one zero
row, and canceling leaves the empty array intact.

Offset input tries a JSON array first, then comma-separated decimal,
hexadecimal and symbolic links. As in Rust, invalid comma-separated
entries are skipped and an empty result leaves the item unchanged.
Omega refuses an over-capacity list or symbol before publication.

The desktop follows the [pinned per-link editor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/struct_viewer/struct_viewer_view.rs#L335-L552).
Each row retains its format and text. Existing symbolic links appear as
strings and prevent acceptance until replaced with numbers or removed.
The editor submits the signed hexadecimal list through the same property
or address target request as Output. F2 retains the whole-list editor as an extension
for symbolic chains. The current store allows 64 links. Moving between
rows requires the current text to fit in 256 bytes. A longer draft
stays in the active field so it can be corrected without truncation.

Windows Output skips missing items and directories and applies each
file edit independently. It splices the
new scalar into the original JSON, replaces a nested `field_data` object
with a `Value` object, or appends a missing property. Explorer
follows the returned path changes. If a name edit cannot be published,
Windows reports the failure and attempts to keep the original file in place.
The Linux command keeps the pending edit if a move fails.

The pinned save path can log an item failure and return success for
the project. The Linux details command reports failure if any regular
item is still dirty after saving. Other items can still save.

Address items store a UTF-8 `target_data` property containing the pinned
`pointer_chain` record. New items also carry the description and read-only
preview fields. The project codec shares link parsing and formatting with
the resolver codec. The create request holds 16 explicit links, the decoded
chain holds 64 and a serialized property holds 4096 bytes. A target that
does not fit fails creation. Stripping symbols publishes the replacement
only after every name resolves, retaining signed offsets and pointer size.

For earlier Omega projects, direct-address readers accept a separate
eight-byte `address` field when `target_data` is absent. A present target
takes precedence, including its module. Promotion and value writes still
require a direct numeric target. They reject malformed and indirect paths.

Project-item activation compares entire path components against the open
project's stored paths. Windows accepts both slashes and backslashes as
separators. On POSIX a backslash is part of the file name. A folder
includes its descendants. Overlapping selections change each item once.
Activation is transient. As in Rust, a failed freeze leaves the activation
flag set. Numeric address items supply one target each, with up to 32
signed offsets after the root. Unresolved symbols, negative roots and
longer chains yield no target. The freeze registry can retain a direct
scalar's address, module and byte width.
It cannot retain an offset chain, so indirect targets fail registration.
Registering the base after reading the final address could otherwise
overwrite the pointer itself on refresh. The same restriction keeps a
thaw from removing an unrelated direct entry for the chain root.

The desktop queues [activation](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project_items/activate/project_items_activate_request_executor.rs)
and [value writes](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/project_items/write_value/project_items_write_value_request_executor.rs)
in Output. It runs the same executors as the CLI. A change to activation
invalidates pending row clicks and refreshes Details even if a freeze failed.
A repeated request with no changes leaves both alone. The desktop logs
the outcome, including the engine's error message on a failed write.
The port uses the built-in type codecs for the direct item's `value`
field. Custom layouts and other fields fail before the write.

The synchronous executor reuses a 64-target request across batches and
notifies subscribers once if anything changed. Rust logs the warning in
the executor and sends an empty response. The standalone port carries a
missing-project flag, a change flag and the failure count in the response
so callers can refresh the view and display the warning. The CLI check
runs with no process open and verifies that an address under a selected
folder produces one failure, including when both folder and address
are selected. A folder containing 65 copies at distinct paths exercises
the second request and checks the combined failure count.

The pinned Rust project open executor calls `rfd` for `--open-file-browser`
before considering a supplied path or name. In the port the local front
end handles the dialog. The GUI and CLI use the same provider in
`squalr-engine/src/command_executors/project/folder_picker.omg`.
On Windows the GUI supplies its owner window and the CLI passes a null
owner. Both convert the Windows Shell selection to UTF-8 and reserve
space for `/project.json`, leaving up to 499 bytes for the directory.
POSIX providers use the dialog and export launchers in
`squalr-engine-projects/src/project`. The Linux provider
launches `zenity --file-selection
--directory` through the same desktop environment as export and tries
`kdialog --getexistingdirectory` only if Zenity is unavailable.

The macOS provider invokes [`choose folder`](https://developer.apple.com/library/archive/documentation/LanguagesUtilities/Conceptual/MacAutomationScriptingGuide/PromptforaFileorFolder.html)
through `/usr/bin/osascript` with fixed arguments. It returns the folder's
POSIX path on standard output and maps only [user cancellation](https://developer.apple.com/library/archive/documentation/AppleScript/Conceptual/AppleScriptLangGuide/reference/ASLR_error_codes.html)
to a separate `0` line. Other dialog errors report the picker as unavailable.
The shared picker removes the final line feed and, on macOS, the folder
alias's trailing slash except for the root directory. On POSIX the CLI
accepts up to 512 bytes and the GUI accepts up to 499 bytes.

On every platform a selection replaces both the name and any explicit
path with a new path-only request. Cancellation, invalid
output and unavailable tools leave the current project unchanged.
Headless requests with an unresolved browser flag fail without opening
a dialog.

Project export writes the full `project_info` and `project_items` records.
The pinned Rust exporter opens the file, then serde_json rejects the
`ProjectItemRef` map keys with `key must be a string`. Even an otherwise
empty project contains its root directory, so the result is incomplete.
Omega uses the reference's single path field as the JSON key and finishes
serialization in a measured page buffer before opening the file. The
exported paths are the keys of the open project, including the root.
This is an intentional format difference. Ordinary `project.json` and
per-item files retain their existing schemas. Linux and Windows use
`Filesystem::write_all` for the export. The destination buffer holds
the full directory, separator, project name and extension. Existing
file permissions are preserved on Linux.

The Windows GUI and CLI handle `--open-export-folder` after the write
succeeds. The shared provider resolves the export directory as a direct child of the
project, rejects redirected targets and passes a UTF-16 path to the
Windows Shell. Opening the folder is best effort and cannot turn a
successful export into a failure.

The CLI checks the flag and the export response before launching a
desktop helper. The shared engine never launches a helper for remote
requests. The CLI uses the export writer's path builder to find the
open project's export folder. On POSIX it passes the path as a single
argument. Relative paths start with `./` so a leading dash or URI scheme stays
part of the filename.

Linux follows the pinned opener's preference for `wslview` under WSL
and `xdg-open` elsewhere. If neither is installed, the port tries
`gio open` in place of the Rust dependency's embedded shell script.
Omega's process service takes an explicit environment. The provider forwards
complete desktop, language and path settings from the first 64 KiB of
its Linux environment. It waits for the helper to exit to reap the
child, so a file manager that stays in the foreground can delay the
next prompt.

The macOS provider uses `/usr/bin/open`. The desktop can now reach it.
Native CLI verification remains blocked by stack use. With the same compiler from Omega PR #16930,
`omega build --target macos_arm64 squalr-cli/build.omg` reported a
1,431,207,520-byte call path for Squalr `af9a788` and 992,184,880 bytes
for `0a2a285` with borrowed project symbols. With one catalog per list
response, Omega `4495bdb15173` reported 789,389,120 bytes. With both list
snapshots on pages, Omega `1dacdb745b2d` reported 654,831,888 bytes.
Moving the directory listing to pages left this maximum unchanged.

With Omega `bb594c3592ca` targeting `macos_x86_64`, moving the privileged
registry snapshots to pages reduced the largest reported CLI call path
from 654,831,904 bytes at `5227a3d` to 119,703,056 bytes at `b34d163`.
Routing session logs directly reduced this to 105,537,456 bytes at
`4df5ffb`. Moving process icon entries to pages reduced it to 23,451,856
bytes at `a131d2c`. Publishing structured values in owned pages brought
it down to 15,647,584 bytes at `32131a7`.

The CLI passes parsed commands and delivered responses straight to
their consumers. The standalone binding constructs the transport result
after the executor returns. With Omega `bb594c3592ca`, the largest
reported call path was 14,491,664 bytes on macOS x86-64. At `b7d79bb`
it was 14,491,632 bytes on ARM64.

The CLI and desktop now own one invocation throughout dispatch. As in
Rust, each middleware borrows it and returns a decision. Replacement
changes only the command, so later middleware sees the original source
and ID. Omega keeps the invocation in the caller and returns the dispatch
plan separately. The wire passes the response straight to the publisher.
On macOS ARM64 this reduced the largest reported call path by 680,496
bytes to 13,811,136 bytes at `e8ae7f2`. The typed HTTP decoder brought
the reported size to 13,811,120 bytes. With plugin IDs borrowed through
dispatch, Omega `bb594c3592ca` reported 13,811,648 bytes. With the registry
executor returning the updated catalog directly to HTTP, it reported
13,811,632 bytes. With HTTP event polling it reported 13,811,936 bytes.
The HTTP reader with page-backed IDs brought that to 13,811,968 bytes.

Pointer validation now borrows its scratch space and replacement results
from one temporary page allocation. The previous session stays available
until commit and survives allocation failure. Start and validation pass
only the populated part of the address buffer, matching the length of
Rust's vector. Otherwise the unused slots count as zero addresses.
This brought the largest macOS ARM64 call path to 13,667,664 bytes.

The trace session table copies the removed row into an owned response
before reusing its slot. Each shift now takes only the table and the slot
index. As in Rust, the queued session update and the immediate reply
both include the closed session's descriptor and records. The existing
limits of 16 sessions and 16 records per session still apply.
The largest reported macOS ARM64 call path fell to 12,942,928 bytes.

Pause and resume now share the same snapshot logic. They copy the
populated rows once for each owner. The queue accepts the finished
event directly and the response takes the service result's rows.
The macOS ARM64 CLI now reports a peak of 12,253,184 bytes.
The loader supplies 8 MiB, including 64 KiB reserved for loader and host
calls.

Project item duplication snapshots each source before creating its copy.
This allows a directory to be copied into itself, as in Rust. Both hosts
use a growing page buffer for relative paths and file contents. Directory
records in the buffer also serve as the queue for enumeration. The
copier checks the 512-byte destination path limit, rejects special files
and detects short reads or extra bytes. Each destination entry is
created exclusively to preserve files created after the name check.

The CLI and Windows Output use one copier built on Omega's directory
streams and file handles. It accepts attachments without an Explorer
row. The CLI follows the selected source path and copies the contents
of links to regular files. A directory link inside a source folder fails
that snapshot before any writes, as in the pinned Rust executor.
The CLI counts dangling links as occupied destination names and tries
the next suffix. New files respect the process umask. Windows restricts
sources to the open project's item tree and refuses reparse points and
dot components. Both hosts check the source type and size before opening
it. Changes to a path between inspection and opening can still affect
the copy.

A target outside the tree falls back to the item root. Linux also falls
back to the root for a target containing a parent traversal below the
root. Windows rejects that target. Both hosts try the sources in order
and keep completed copies if another source fails.

When opening a project by name under a relative projects root, the port
keeps sort paths relative to the project. The pinned CLI can include the
root and project name in those paths and a row for the item root. Opening
the same project later by absolute path can then reorder those entries.

## HTTP command JSON

The CLI decodes the pinned Rust `PrivilegedCommand` tags for process
`Open`, `List`, `Icon` and `Close`, registry
`GetMetadata` and `SetProjectSymbols`, plugin `List`, `SetEnabled` and
`SetOrder`, trackable task `List` and `Cancel`, results `List`, `Query`,
`Refresh`, `Freeze`, `SetProperty` and `Delete`, scan `New`, `Reset`,
`CollectValues` and `ElementScan`, and `List` and `Set` in the general,
memory and scan settings scopes.
These requests enter the engine as typed commands. The text command form
remains a port extension.

The [process commands](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/process/process_command.rs)
go directly to the engine. Open and List borrow the decoded search text
through dispatch. Both require `match_case`. List also requires
`require_windowed` and `fetch_icons`. Null and absent names both mean
no filter, while an empty string is an explicit search. Icon validates
each `process_ids` entry as a `u32` before reserving space for the exact
count. The decoder preserves duplicates and order for the engine.

The process reply includes the nested response record, the complete
process or icon list and an explicit null registry catalog. Images use
the pinned `bytes_rgba`, `width`, `height` field order. The writer reads
each image from its own row in the engine response before the server
releases that response. Open, Close, plugin replies and process change
events share the same opened-process writer. The ordinary Open query
leaves `icon` null because it disables icon fetching, as in
the [pinned executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/process/open/process_open_request_executor.rs).

A provider that supplies an icon uses `opened_process_info_set_icon` to
append RGBA bytes to a buffer it owns for the session. Selections and
queued events copy the dimensions and offset. Appending another image
can move the buffer without invalidating earlier selections. Keep the
bytes intact while any selection, reply or pending event refers to them.
Pass the corresponding slice to `http_ipc_server_run` or directly to
`render_with_icons` and `collect_with_icons`. The server borrows the
slice for the run. A missing range fails encoding and leaves an event
batch queued with its original IDs. Encoded replies and history own their
bytes, so replay needs no access to the source pixels.

For these commands the decoder checks each tag against the pinned enum
before it looks for the colon. For example, `{"Results":{"Find" false}}`
reports the unknown name at the closing quote of `Find`. Replacing `Find`
with `Query` moves the error to the first byte of `false`, where a colon
was expected. This also applies to `List` and `Set` inside a settings scope.
Malformed tags return HTTP 400. Raw command text and `{"command":"..."}`
still use the CLI parser.

A bare known name such as `{"Plugins":"List"}` lacks its request payload.
Serde reports that error without a location at the outer two enum levels.
Inside a settings record it supplies the position reached when closing
the record.

The decoder accepts objects in any field order and sequences in declaration
order. It records field positions in the body, ignores unknown object
fields and rejects repeated known fields and extra enum tags. Missing
and null settings leave values unchanged. `false` and `0` are explicit
updates. Result page size must fit Rust's `u32`.

The [pinned scan commands](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/scan/scan_command.rs)
select the operation by its enum tag. A field inside a Reset request can
contain the string `New` without changing the operation. CollectValues
and ElementScan require `data_type_refs` and preserve its order and
duplicates. ElementScan also requires `scan_constraints`. Empty arrays
are valid at the HTTP boundary. The port rejects requests with more
than four types, type IDs outside 1 to 32 bytes, or more than five
constraints.

The [pinned scan constraint](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/scanning/constraints/anonymous_scan_constraint.rs)
has a required comparison, an optional operand and a pattern flag that
defaults to false. HTTP accepts named fields and positional records.
The operand uses the same text, format and container decoder as result
edits. A relative comparison can omit the operand or use null. The port
rejects a missing operand for an immediate or delta comparison before
dispatch. Rust can deserialize that record because its operand is optional.

The [pinned scan responses](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/scan/scan_response.rs)
nest each result under its variant and response field. New and Reset
return `scan_new_response` and `scan_reset_response`. CollectValues and
ElementScan include `scan_results_metadata` in `scan_value_collector_response`
and `element_scan_response` respectively. A delivered command can report
`success: false` inside a successful HTTP reply. The registry catalog is
null. The port's SuppliedBytes extension keeps both counts directly on
its response.

Results `List` and `Query` require a `u64` page index. An omitted or null
`data_type_filters` selects all types. An empty array selects no rows.
Counts by type and total collected bytes describe the whole snapshot in
either case. HTTP and CLI requests keep the full UTF-8 identifiers in
request storage until dispatch finishes. The engine compares each
distinct snapshot type against that list before paging. Repeating an ID
does not duplicate rows, and unknown IDs do not consume scan type slots.
New element scans still support up to four types with 32-byte IDs.

The [pinned Query executor](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine/src/command_executors/scan_results/query/scan_results_query_request_executor.rs)
uses the configured size with a minimum of one. List and Query clamp the
requested index to the final filtered page before reserving storage.
Up to 64 returned rows stay inline. Larger replies own a page buffer sized
from the remaining visible rows and the requested size. A cursor retains
the merge positions across rows, advancing the global ID for every
candidate and consuming the skip count only for visible matches. Both
HTTP serialization passes borrow the resulting rows. The command
response owns them until the CLI or HTTP writer finishes.

Results `Refresh`, `Freeze`, `SetProperty` and `Delete` require
`scan_result_refs`. Each reference supplies a `u64`
`scan_result_global_index`. The request preserves order and duplicate
indices. An empty list is valid. HTTP refreshes larger than one page
borrow a request-sized array for a single command. The engine skips
missing and deleted indices and retains each resolved row through both
JSON passes. The reply carries the rows in
`scan_results_refresh_response.scan_results` without page metadata.

The CLI and desktop Output prompt size their reference storage from
the option value count. As in the
[pinned Rust parser](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/command_line/scan_results.rs),
all four commands accept repeated decimal indices with `--scan-result-refs`.
Refresh uses `-r`. Delete, Freeze and SetProperty use `-s`.
The decoder checks the entire list before dispatch and lends only the
initialized references to one command. The references stay valid after
the expanded text is released.

The [pinned desktop prompt](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/output/output_command_dispatcher.rs)
submits privileged commands with the Prompt source and leaves responses
with the engine and its listeners. The Omega desktop records scan and
result commands in history on Enter. The same event processes it once, before
the next keystroke. The engine runs the selection through invocation
middleware, publishes the response and releases its pages. List, Query,
Refresh, Delete and Reset work with the stored snapshot. New, CollectValues,
ElementScan, Freeze and SetProperty require a live memory provider or
supplied memory. An unavailable host reports that limitation in Output.

The desktop follows the [pinned scanner's response handler](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr/src/views/element_scanner/results/view_data/element_scanner_results_view_data.rs#L196-L346).
New and Reset clear the result view. CollectValues and ElementScan use
the command's types after middleware replacement. The first successful
element scan locks the type picker even for zero matches. Query sets
the page and counts from the reply. Refresh replaces the visible rows
in response order. Other result replies trigger a query of the current
page. The port clears the row selection when replacing a page so a
queued edit cannot target a different handle at the same position.

The CLI follows the [pinned handlers](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-cli/src/response_handlers/scan_results/mod.rs).
List logs each result at Info. An empty list produces no output.
The [row formatter](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/structures/scan_results/scan_result.rs)
uses the absolute address when the module is empty and the module name
and offset otherwise. The module form ends in a comma and a space, even
inside a vector. Query, Refresh, Freeze, SetProperty and Delete retain
Rust's Debug level, response field order and `Unhandled` text.
A long line spans UTF-8 history records with continuation flags.
Stdout receives a single newline after the message and omits the
timestamp, level and target prefix as elsewhere in the port.
Allocation failures use Error because they have no Rust response value.

Windows CLI and HTTP requests for `List`, `Query`, `Refresh` and `Delete`
use the same result executors as the other hosts. Without a live reader,
HTTP keeps the snapshot value and returns null for `recently_read_value`.
Windows CLI and HTTP still reject target edits at dispatch. The native
HTTP tests use a supplied snapshot for the stored result dispatcher
and supplied memory for the shared edit executors.

The HTTP decoder keeps up to 64 references inline. For larger requests
it validates the complete array before allocating and decoding the IDs
for synchronous dispatch.
The terminal and desktop borrow the selected handles for a single deletion.
The snapshot's range and filter limits still apply to the pending edits.

`Delete` removes rows from the stored snapshot. Its `requested_result_count`
includes duplicate and stale references. Only newly removed rows contribute
to `deleted_result_count`. A nonzero deletion count emits one
`ScanResultsUpdated` event with `is_new_scan` set to `false`.

The [pinned Freeze request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/scan_results/freeze/scan_results_freeze_request.rs)
also requires the Boolean `is_frozen`. Failed references keep request
order and duplicates. For a large request the executor reserves space
for every possible failure before it changes the registry. The reply
owns the populated prefix through both JSON passes.

The [pinned SetProperty request](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/commands/scan_results/set_property/scan_results_set_property_request.rs)
also requires `field_namespace` and a nested `anonymous_value_string`.
The latter contains the text, `anonymous_value_string_format` and
`container_type`. HTTP accepts the Rust enum tags and positional struct
forms. The port rejects namespaces over 64 bytes and decoded text over
4,096 bytes. SetProperty returns an empty response object, including
for unsupported or read-only fields.

Replies use the resolved page index and preserve the snapshot value
independently of the optional recent read. The engine captures the type
icon and supported formats when it enriches each row. HTTP serializes
current, previous and recently read display values in registry order
using the shared primitive codecs. It generates the strings on demand
to keep the page compact. A missing value, an unavailable type or a
failed conversion leaves the corresponding display list empty.

Stored values carry the collection's byte width and fixed array length,
including one-element arrays. The recent read uses its own scalar width.
The port still uses one eight-byte window per value.
A wider stored value is unavailable and serializes as null. Each result
retains the complete icon ID from its type descriptor. Both use the
registry's 256-byte buffer. Longer IDs are treated as absent to avoid
splitting a UTF-8 character or naming a different icon. Rust uses a
growable string. Replies larger than the inline body buffer use the same
owned pages as catalog and plugin responses.

As in the pinned [symbol registry](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-api/src/registries/symbols/symbol_registry.rs),
registering a replacement descriptor updates the existing entry and its
anonymous structure. Removing a descriptor succeeds even if its structure
has already been removed. Removing the same descriptor again returns false.

The CLI and tagged HTTP requests borrow plugin IDs from the caller's
workspace through synchronous dispatch. For an order request, each decoded
UTF-8 string ends with `0xff`, a byte that cannot occur in UTF-8. This
preserves empty strings, embedded NULs and duplicates. Project settings and
the plugin pane lend their existing lists of typed IDs. The registry keeps
the first occurrence of each known ID and appends missing plugins in
registration order. A request that keeps the current state returns `false`
for `did_update` and skips the registry refresh.

Plugin requests have no separate ID size or count limit. Stored project
lists, plugin metadata and inventory responses retain their own bounds.
The text command extension accepts up to 512 bytes.

The server uses the pure `network_http` package from
[Network](https://github.com/CathedralOS/Network/tree/150881f24d5839712a8c386fa9d81b6411936fd6/protocols/http)
to write HTTP/1.1 response headers. Squalr supplies the status, JSON
content type, measured body length and connection policy. It keeps
the pinned Rust request parser's compatibility rules. Network's strict
request framer requires a Host header, rejects duplicate Content-Length
fields and limits the number of fields.

The HTTP server accepts request bodies up to 1,048,576 bytes, the pinned
Rust limit. The request line and headers can span as many reads as needed.
The reader uses the last case-insensitive `Content-Length`, treating a missing
or invalid length as zero. It waits for exactly that many body bytes and
closes the connection without dispatch on an oversized or interrupted
request. The listener polls nonblocking sockets together. Each connection
has 30 seconds to start sending and a fresh 30 seconds after each read.
A slow reader can also receive a reply over multiple writes while other
sockets progress. Engine commands remain serialized. Rust uses a worker
per client. Omega uses a single thread, so a long command can still
delay unrelated health checks and timeout handling.

The client table and poll slots grow together. The first read reserves
8 KiB in a shared page buffer. Each connection keeps offsets for its own
request and the reader resumes scanning at the previous boundary. When
a range fills, the server grows it and copies the live prefixes. After
dispatch it reuses the range for the reply. When a process search, plugin,
task or result page request exceeds 8 KiB, the decoder also borrows
page-backed space for names and IDs until dispatch finishes.

The server rejects malformed updates before dispatch. For the tagged
commands above it reports missing and duplicate fields, wrong types,
invalid integer values, unknown variants, short sequences and extra tags.
The diagnostic uses byte columns within each line, as in serde_json.
Only the schema label is copied. The reader retains offsets into the
body for user input, so even an unknown tag longer than 4 KiB reaches
the same measured response writer as a successful command.

For tagged requests, the decoder checks supplied fields in input order.
It saves errors found while locating a nested request, then checks that
request before reporting a duplicate field or malformed value that follows
it. For example, if a plugin update supplies a number for `is_enabled`
before a broken `plugin_id` string, the response reports the number. A
wrongly typed array or object is identified at its opening delimiter.
The request tests compare complete response bodies, including the line
and byte column.

The four enum fields in `ScanSettingsSetRequest` accept a name or an
object with that name and a null value. A null field leaves the setting
unchanged. The decoder checks the name before reading the colon or value,
so `{"memory_read_mode":{"Other":false}}` reports the unknown mode at the
closing quote of `Other`. For a known mode, a non-null value fails the
unit check. After a tagged value, the error column includes any whitespace
before an unexpected byte.

When a rejected registry request contains a project symbol catalog, the
parser keeps its starting position. The HTTP handler asks the same catalog
decoder used for valid requests to check for an earlier error. Only a
diagnostic at an earlier byte replaces the original. The request stays
rejected even if the catalog is valid. In that case the handler releases
the temporary pages without dispatching the update. If allocation fails,
the original error remains available.

When scanning a nested value, the reader keeps the failing token and
the cursor where scanning stopped. For a malformed UTF-16 escape the
diagnostic counts bytes the way the pinned `serde_json::from_slice`
does. It consumes all four available bytes of a hex unit, even if the
first digit is invalid. A truncated unit ends at EOF. A high surrogate
followed by a closing quote includes that quote in the reported column.
The plain message and its JSON encoding share the same location.

For numeric errors the CLI uses the conversion order of the pinned
`serde_json` 1.0.149. JSON integer tokens stay exact through `u64::MAX`
on the positive side and `i64::MIN` on the negative side. Negative zero,
larger integers, fractions and exponents go through binary64. The reader
rounds the significand before scaling it. This matters for inputs such
as `9007199254740993.0`, reported by Rust as `9007199254740994.0`.

The shared decimal converter finds the shortest decimal in the interval
that rounds to the same binary64 value. It computes exact midpoint bounds
with integer arithmetic. Their storage is bounded by the binary64 format.
The JSON writer keeps a fractional digit for whole numbers in fixed
notation and uses scientific notation for decimal exponents below -5
or above 15. Out-of-range exponents report the byte that overflowed.

Project files and HTTP requests share the symbol catalog decoder.
For HTTP requests it retains spans into the original command so the
position includes the registry envelope. The decoder visits supplied
members in input order before reporting a later duplicate, short sequence
or missing field. For internally tagged layout fields, an unknown kind
points at the tag. Rust buffers the payload and reports errors within it
at the next sequence delimiter. The Omega decoder follows that convention.

The field kind determines which payload keys matter. A padding field
reads only its size, so repeated keys for a defined field are ignored.
A defined field decodes the type, container, storage count, display
count, offset, activation condition and format independently. Stored
resolver IDs retain every byte, including surrounding whitespace and
empty strings. The constructor for an authored reference trims the ID.

Inside a buffered field, a unit variant accepts its name as a string or
as a single key with a null or empty object payload. Fixed pointer arrays
require two elements in order, the pointer size and the array length.
Surplus elements count toward the reported length. The writer uses the
canonical strings and tuples when saving the layout.

Binary and conditional resolver nodes accept named fields or positional
arrays. The reader visits fields in input order and stores each operand
or branch by its declared role. The writer emits named fields in Rust
order. The catalog holds up to 128 nodes per definition. Since each
compound node has at least two children, the reader needs at most 63
compound frames plus the root. The writer reserves one operation per
node and one per edge so a deep tree can use the same storage as a
balanced tree.

Resolver fields, paths and chains also accept named or positional
records. Each layer reports its own field names and JSON positions.
Direct pointer size tags accept a name or a one-key object with a null
value. Storage limits can still produce a generic error. Syntax errors
and requests with several problems can differ in which error the two
readers report first.

Plugin and settings replies carry the pinned response tags, nested fields
and an explicit null `privileged_registry_catalog`. Settings preserve
the `Ok`, `Err` and `ReadFailure` variants. Plugin metadata uses the
declared variant names in the sorted capability and permission sets.
Each plugin reply includes the selected process and any icon supplied
with it, or a null `opened_process_info` when the session has no selection.

Send `{"TrackableTasks":{"List":{"trackable_tasks_list_request":{}}}}`
or `{"TrackableTasks":{"Cancel":{"trackable_tasks_cancel_request":{"task_id":"job β"}}}}`
to `POST /command`. A successful reply uses the corresponding tagged
response with an empty object and a null registry catalog. Cancellation
of a missing task has the same acknowledgment as a hit.

Send `{"Registry":{"GetMetadata":{"registry_get_metadata_request":{}}}}`
to `POST /command` for the current registry. The standalone binding
releases its transport attachment before delivering the response. The
HTTP writer uses the response's own snapshot for both the nested catalog
and the result's `privileged_registry_catalog`. Both carry the same
generation and sorted lists of enabled descriptors. Layouts use the same
JSON writer as saved projects. If capture fails, the server returns HTTP
500 instead of publishing an empty registry.

`Registry::SetProjectSymbols` takes `registry_set_project_symbols_request`
with a required `project_symbol_catalog`. The handler decodes all four
lists into pages owned by the request. The shared project reader rejects
missing required fields, duplicate known fields and null lists. Omitted
lists default to empty, so sending `{}` as the catalog clears project
symbols. Malformed input returns HTTP 400 before changing the registry.

The session installs project layouts as in the pinned engine. The HTTP
handler keeps the full command result through serialization so the reply
includes the success flag and the updated `privileged_registry_catalog`.
It releases both the input and snapshot before writing to the socket.
The 1 MiB HTTP body limit and project catalog limits still apply.

The JSON writer measures escaped bytes before encoding. Replies of up to
4 KiB use the CLI's existing body buffer. Larger process, registry, plugin
and settings replies own pages until the socket write finishes. The server releases
the mailbox after encoding and sends headers separately from the body,
as in the pinned Rust `write_json`. A failed allocation or encoding returns
HTTP 500 before sending a success header.

On Linux x86-64 the CLI matched the pinned Rust build's status and
response bytes on 75 successful requests. The comparison included
updates in all three settings scopes, integers through `18446744073709551615`,
repeated plugin changes and list requests after rejected updates.
Both servers returned HTTP 400 for 21 malformed updates.

The plugin request checks also cover a list of 1,550 empty IDs followed
by `builtin.symbols.binary`. Both servers placed that plugin first.
A non-string entry after the first 64 IDs still rejects the entire update.
The terminal prints each plugin's capability labels in metadata order,
joined with commas, for list, enablement and priority responses.

## Plugin status for the selected process

List, enablement and priority replies use the same
[process activation rules](https://github.com/Squalr/Squalr/blob/568aa7589b68b2fd4621cc66c6dde23fa14c7f50/squalr-engine-session/src/plugins/plugin_registry.rs#L190-L276).
With no process selected, every row is idle. With a process selected,
the registry asks the built-in packages which targets they support.
An enabled compatible memory view takes precedence over a compatible
debugger. The selection is independent of the order of those two rows.
The current built-ins include one package of each kind.

The selected package reports `Activating`. A compatible package that
was not selected reports `Available`, even when disabled. An active
plugin ID for the same process takes precedence and reports `Activated`.
The session can read that ID from its debugger cache. There is no live
memory view instance to supply an active ID yet. Listing plugins only
reads session state and does not start a runtime instance.

## HTTP event polling

`GET /events` returns privileged session events in publication order.
Alongside registry, plugin, process and scan result changes, it forwards
queued log records, task progress, project lifecycle and catalog changes,
project item paths and debugger notifications. The stream covers events
published to that session. Local view notifications and CLI output stay
with their own subscribers.

A successful open or replacement publishes
`ProcessChanged` with the selected process in `process_info`. A successful
close publishes `null` in that field. The close command itself still
returns the previous process. Each event retains the process details and
registry generation from the time of the change.

A plugin toggle that takes effect publishes a registry change followed
by a plugin change. Both carry the same registry generation. An unchanged
toggle sends neither. A project symbol update publishes a registry change.

Event IDs start at 1. Polling leaves the history intact. Send the previous
`latest_event_id` as `GET /events?after=2` to receive only newer events.
As in the pinned server, the last `after=` value wins. Missing, invalid
and overflowing values select zero. A client behind the 4,096-event
retention window receives all retained events. Even an empty poll
includes the latest ID.

The standalone CLI drains the session queue before dispatching each
request. Rust runs a separate collector thread. The session queue holds
64 events between drains, including at most two full project snapshots
and eight debugger notifications. Existing bounds on the session's
payloads still apply. The collector encodes each batch into page-backed
storage and indexes each event's starting byte. Polls copy the requested
suffix. When space runs out the collector drops the evicted prefix and
reclaims its storage. A failed allocation leaves the queue intact for
retry. Larger polls use the same measured response pages as commands.

On Linux x86-64, 43 commands and 24 polls matched the pinned Rust
status codes and response bytes. The Windows x86-64 native HTTP test
checks both ends of a 578,388-byte reply after 4,099 events. After
mixed event batches and another full ring of changes, the test checks
the 581,682-byte replay of IDs 4,118 through 8,213.

## Module root layouts

Module creation and resizing materialize the matching root layout before
updating the module. As in the pinned catalog, field spans include nested
layouts and fixed arrays. A pointer occupies its pointer width. The builder
uses one byte when a field's size cannot be resolved, including a cycle.
Overlapping struct fields keep their original definitions. Equal-offset
union fields sort by name. Renames update the root namespace and append the
renamed layout before the stable ASCII case-insensitive sort.

Module field creation and updates resolve sizes against the project's layout
catalog. A single pointer needs only its width. A pointer array requires a
known element type and uses the pointer width times its fixed count, or one
slot for a dynamic array. A field can replace another at the same offset.
Any overlap with another known field rejects the edit. The pinned engine
can grow a module in memory before rejecting an overlap. A rejected edit
does not itself write the project file.

Symbolic fields accept an inferred, fixed or resolver-backed array length.
The optional modifiers follow the pinned grammar, for example
`items:Entity*(u32)[resolver(count)] display resolver(shown) active resolver(alive) format address @ resolver(offset)`.
The display count is independent of the storage count. The CLI accepts all 64
fields in its request list. A longer list is refused before the edit runs.

Resolver edits use the project JSON decoder and validate named fields in
each layout. A cycle prevents saving and syncing. The pinned Rust engine
has already changed the open catalog when it detects a cycle. The next
edit observes that state and can repair it. Omega traverses fields in
declaration order, so a cycle message may start at a different field than
Rust's hash map iteration.

Resolver JSON represents all nine node variants. Literal values use the
full signed 128-bit range. Decimal conversion operates on the two 64-bit
words already used by the evaluator. Relative and global symbol fields
wrap the same chain as the two pointer variants. A global field's module
name is independent of the module inside its chain. A missing link list
defaults to `[0]`, while an explicit `[]` stays empty. Numeric links must
fit a signed 64-bit offset. Rust treats negative zero and numbers with a
fraction or exponent as floating point and rejects them as links. String
links keep their stored spelling.

The current arena holds eight paths per definition, 64 links per chain
and 256 bytes per module or symbol name. The decoder rejects larger
values. Resolver upserts trim the ID for storage and echo the supplied
ID in the command response. The CLI and desktop Output show the decoder's
first error with its line and byte column in the original JSON argument.
The HTTP writer escapes the same diagnostic inside its JSON envelope.
Unexpected strings use the pinned Rust debug character tables, so
nonprinting characters and combining marks appear as Unicode escapes.
The generator and input checksums are in `tools/terminal-unicode`.

A failed resolver upsert owns its message until the last consumer
releases the response. The executor measures JSON diagnostics before
allocating pages so quoted values can exceed 512 bytes. Successful
responses allocate no error storage. Allocation failure gets a fixed
message. If the decoder reaches a storage limit without a diagnostic,
the command reports a generic parse failure. Malformed nested values
can still differ from Rust in which syntax error takes precedence.

Layout upserts sort identifiers stably using ASCII case folding. Renames
and deletions retarget exact type references in claims, module fields and
nested layouts. A nested pointer or array keeps its container and uses the
replacement element type. A claim with the literal type `Seed*` is unchanged
when `Seed` moves. The pinned Rust field constructor resets the optional
display format on a retargeted field. The port follows that behavior.
Nested `DataTypeRef` identifiers still hold 32 bytes, so the port rejects
an oversized replacement before changing any matching nested field.

Display names are case-sensitive. Absolute addresses have a shared name
scope. Each module has its own scope for both fields and claims. A duplicate
takes the first free decimal suffix starting at `_0`. Creation reserves the
old name even when replacing a field at the same offset. Rename and update
ignore records with the exact locator key being edited. If a suffix would
take the name beyond 256 bytes, the port rejects the edit. Rust strings grow.

A module locator key can occupy 280 bytes. The `module:` prefix and
separator take eight bytes, a stored module name takes up to 256, and
the hexadecimal offset takes up to 16. Command buffers and catalog lookups
keep the entire key. Project string lists have 64 slots of 280 bytes each.
They reject oversized entries so a prefix cannot select a different symbol
or project item. The CLI tokenizer also rejects a word that overflows
a command's destination buffer. For example, deleting a 280-byte key
with an extra byte reports an unrecognized command. Rust accepts the
longer string and reports zero matches. Both leave the claim intact.

The CLI and desktop Output decode resolver options into successive
slices of the shell buffer sized for the command line. The request
borrows those slices through execution. Desktop Output queues the
validated command head and decodes the submitted history entry before
the next input event. This keeps the full JSON argument available for
parsing and error positions, including whitespace inside shell quotes.
The catalog and response still store resolver IDs in 256-byte fields.
The CLI rejects longer IDs before dispatch. The executor checks both
IDs on direct requests before any catalog change. Rust accepts longer IDs.

Deletion matches trimmed, case-sensitive locator keys and removes all matching
claims. As in Rust, the CLI exposes keys and module names. Engine requests
can also shift byte ranges left or clear them to unassigned space. Shifts
run first, from high offsets to low. A range selects fields and claims by
their start offset, and counts once even if it covers an empty gap.

The catalog still holds 64 modules, 128 layouts and 64 fields per layout.
A root edit that would exceed those limits fails before publishing a
partial definition. Rust uses growable vectors. Sizing caches results by
catalog position and visits unresolved dependencies until no new size is
known.

## Settings files

The Linux CLI, IPC shell and TUI locate the executable directory through
`/proc/self/exe`. On macOS they call [`_NSGetExecutablePath`](https://github.com/apple-oss-distributions/dyld/blob/main/include/mach-o/dyld.h)
at startup. The directory comes from the returned C string, preserving
the spelling supplied by dyld as in [Rust's Apple implementation](https://github.com/rust-lang/rust/blob/1.93.0/library/std/src/sys/pal/unix/os.rs#L387-L405).
A failed lookup, relative path or missing terminator disables storage.
The macOS CLI uses a separate entry point so Linux startup needs only
filesystem metadata access to locate its settings.

The settings reader and exclusive writer use the [Darwin open flags](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/fcntl.h)
on both Mac architectures. A valid `project_settings.json` supplies the
root directly. Otherwise the desktop, CLI and TUI follow the pinned
`directories` 6.0.0 macOS rule and append `Documents/Squalr` to the home
directory. Like `dirs-sys` 0.5.0, they prefer a nonempty `HOME`, including
a relative one. For an empty or missing variable the port uses Apple's
[`/usr/bin/id -P`](https://github.com/apple-oss-distributions/shell_cmds/blob/main/id/id.c#L602-L614)
for the real user in place of calling `getpwuid_r` directly. Only the
home field of a single complete record from a successful lookup is used.
If lookup fails or the full root exceeds 512 bytes the default remains
`./Squalr`. No directory has to exist at startup.

The native Linux x86-64 storage check ran in a separate working
directory with a Unicode executable path. The TUI loaded a delay of 17,
saved 23, and a new CLI process read 23. On macOS, verification covers
the x86-64 TUI and ARM64 storage check builds and their dyld imports.
Both still need to run on a Mac. The full ARM64 CLI keeps its startup
path on the application's pages. The command dispatch path still exceeds
the 8 MiB loader stack.

The Windows desktop and TUI use `GetModuleFileNameW` and strict UTF-8
conversion. A truncated path or invalid encoding leaves storage
disabled. Windows reads reject reparse points. The writer creates
a new sibling with exclusive access, then moves it into place after a
complete write and close. A pre-existing temporary file is left alone.

Engine sessions opt in to storage explicitly. Lists leave the directory
untouched. A settings update saves each changed configuration once. As
in Rust, an update response indicates that the in-memory values changed.
A failed disk write can leave the previous settings in effect after restart.
For each settings file, the loader measures the opened descriptor and
allocates enough pages for that document. It requires an exact read and
end of file before decoding. A change in length during the read discards
the document. Missing or undecodable documents use the configuration
defaults. Saving measures and writes the same JSON into page-backed
storage before publishing the file. The executable path still needs to
fit in a 4096-byte buffer.

The pinned Rust `GeneralSettingsConfig` and `ScanSettingsStore` both use
`scan_settings.json`. Each can overwrite the other's settings. Omega writes
`general_settings.json` separately and keeps the Rust names
`scan_settings.json` and `memory_settings.json`. When no general file is
readable, Omega also checks the scan file for a legacy general delay.
Before replacing such a file with a scan update, it publishes the nonzero
delay to the new location without overwriting any existing general file.
If migration fails, the old scan file stays intact.

## Executable progression

1. Preserve primitive region/filter geometry and cross-package headless tests.
2. Port the supplied-byte scalar scan through snapshots, comparison dispatch,
   RLE output and querying. Exercise repeated scans over the same snapshot.
3. Connect existing CLI commands and file/captured-input test adapters to that
   engine. Keep test-only commands out of the public CLI grammar.
4. Read a controlled child process through the existing target boundary;
   exercise short/failed reads and disappearing pages without inventing valid bytes.
5. Restore SIMD and parallel paths, cancellation and deterministic publication;
   compare exact results and measure allocation volume and throughput.
6. Exercise the terminal and graphical frontends against the same sessions.
   Compare focus, key handling, command dispatch, updates and rendered output
   with the pinned source. Verify interactive input as well as piped fixtures.

## Evidence and compiler pressure

For each increment, retain the exact Rust source mapping, ordinary Omega command,
input and expected result. Use Rust differential checks plus small independent
fixtures. Include empty input, no/all matches, overlapping candidates, tails,
address overflow, repeat filtering and failure cases as each behavior is ported.

Compiler work must keep the authored application intact and fix the owning
general representation/operation. Do not lower to a test-only route, flatten
packages, switch to interpretation as the completion bar, or constrain input
to hide a missing feature. Record the earliest current blocker with the actual
diagnostic and owner; do not guess downstream failures from it.

The root is a workspace, not a synthetic combined executable. Per-package build
evaluation, std's named Git member, source closure and independent application
acceptance are part of the customer. A second application's approval must not be
borrowed from the first. Shared workspace lock limitations remain compiler work.

## Reference updates

upstream.json records a clean Rust commit. Before updating it, inspect upstream
behavior changes and compare the internal package edges. Preserve attribution
and the upstream license. Implementation mappings belong beside source or in
the active task; do not copy an ever-growing historical ledger into this file.

## Nested machines and compiler failures

Use nested `machine` declarations, not the retired `state` spelling. Nesting
scopes helper names; it does not capture runtime locals or grant the enclosing
machine's entry facts. Pass runtime data explicitly and state the helper's
required contract. Ordinary calls return to their caller; terminal calls forward
completion, with constant-stack cycles preserved by the compiler.

Keep the application's data flow and contracts when migrating declarations.
Historical compiler failures around parameter substitution, mutable borrows and
helper results are not language restrictions. Reproduce a current failure with
the pinned compiler and fix its general compiler operation; do not rename locals,
clone records, move obligations into caller guards, or reshape calls merely to
satisfy an old checker limitation. Record exact current diagnostics with their
producer revision rather than perpetuating workaround instructions.
