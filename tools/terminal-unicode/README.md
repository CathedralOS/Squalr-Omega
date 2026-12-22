# Unicode data for text editing and terminal rendering

Use the crate versions in the pinned Cargo.lock and the Rust sources from
nightly-2026-02-07 in rust-toolchain.toml. These tools read the published
tables directly. All byte offsets assume the original LF line endings.
Verify the crate archives against Cargo.lock before unpacking them.

Set `WIDTH` and `SEGMENTATION` to the unpacked crate directories and
`RUST_UNICODE` to the toolchain's
`lib/rustlib/src/rust/library/core/src/unicode` directory. The latter
comes with the rust-src component. Verify these SHA-256 digests before
running the generators.

| Input | SHA-256 |
| --- | --- |
| unicode-width 0.2.2, `src/tables.rs` | `4c3e673da24634c269562ca4d3652b494542c78cafe56da69d23df9178adffd4` |
| unicode-segmentation 1.12.0, `src/tables.rs` | `e229fbbc93599c5df42c174bdf77602ced0789e1e1c73f7b979a725a56c92da1` |
| unicode-segmentation 1.12.0, `tests/testdata/mod.rs` | `55fb33f7a58da36923124ac94d06030e573f9083eae95300c4ab2012ca899298` |
| Rust core, `unicode_data.rs` | `a752707da8595375500e314571d9b69f4ecc9c1ec4e390d583cb5685428b6460` |
| Rust core, `printable.rs` | `491bb78890521eab319bd4c45c6c33ab4c3eedd6aff4b5de2b8ddfda8abe7d78` |

## Generate the tables

From the workspace root, capture the two outputs separately.

```sh
omega run --psi-work-budget 2000000000 \
  --run-directories-readonly "$WIDTH/src::/width" \
  tools/terminal-unicode/build.omg > width_tables.omg

omega run --psi-work-budget 2000000000 --profile segmentation \
  --run-directories-readonly "$SEGMENTATION/src::/segmentation" \
  --run-directories-readonly "$RUST_UNICODE::/rust" \
  tools/terminal-unicode/build.omg > segmentation_tables.omg
```

After each run succeeds, put the width output in
`squalr-tui/src/terminal/unicode_tables.omg` and the segmentation output
in `squalr-engine-api/src/utils/unicode_tables.omg`. Run `omega source format`
and its check on both files. Keep the notices in `squalr-tui/UNICODE-LICENSE`
and `squalr-engine-api/UNICODE-LICENSE`.

Width and emoji sequences use two hex digits per byte. Segmentation
tables use six hex digits per inclusive endpoint. Grapheme and word
classes add one and two hex digits respectively. The two Rust character
properties store alternating start and exclusive end points. The generator
checks the number of ranges and total membership of each property.

## Generate uppercase mappings

The Struct Viewer capitalizes the first scalar of each field-name word
using the same Rust core file and checksum listed above.

```sh
omega run --psi-work-budget 2000000000 --profile uppercase \
  --run-directories-readonly "$RUST_UNICODE::/rust" \
  tools/terminal-unicode/build.omg > uppercase_tables.omg
```

After a successful run, place the output in
`squalr-engine-api/src/utils/unicode_case_tables.omg`. Run
`omega source format` and its check on the generated source.

The first table holds 1,554 sorted pairs of six-digit hex numbers.
Each key is a non-ASCII scalar. Each value is an uppercase scalar or
a Rust expansion index with the 0x400000 bit set. The second table
contains all 102 expansions, each padded with zeroes to three scalars.
ASCII letters use the direct mapping in `unicode_properties.omg`.

## Generate lowercase mappings

The desktop type picker follows Rust `str::to_lowercase`. Use the same
`unicode_data.rs` as the uppercase generator.

```sh
omega run --psi-work-budget 2000000000 --profile lowercase \
  --run-directories-readonly "$RUST_UNICODE::/rust" \
  tools/terminal-unicode/build.omg > unicode_lowercase_tables.omg
```

After a successful run, put the output in
`squalr-engine-api/src/utils/unicode_lowercase_tables.omg`. Format it
and check it with `omega source format --check`.

The generator emits 1,462 non-ASCII mappings and one expansion for
U+0130. The final two tables contain 459 Case_Ignorable ranges and
156 Cased ranges. Each range has a six-digit start and an exclusive
six-digit end. The runtime uses these properties to select the final
form of Greek sigma in the original string.

## Generate string diagnostic tables

Serde quotes unexpected strings using Rust debug formatting. The CLI,
desktop and HTTP server escape nonprinting scalars and grapheme extenders
in these strings. Keep the property data in sync with the pinned Rust
toolchain.

```sh
omega run --psi-work-budget 2000000000 --profile debug_characters \
  --run-directories-readonly "$RUST_UNICODE::/rust" \
  tools/terminal-unicode/build.omg > unicode_debug_tables.omg
```

After a successful run, put the output in
`squalr-engine-api/src/utils/unicode_debug_tables.omg`. Format the file
and run the formatter check. The generator reads the compressed spans
and singleton tables in `printable.rs` and the Grapheme_Extend offsets in
`unicode_data.rs`. All three outputs use pairs of six-digit hexadecimal
endpoints with an exclusive upper bound. The generator verifies both
interval counts and totals before returning success.

## Check the word splitter

The verifier reads all 1826 cases in the crate's `TEST_WORD` array and
checks each expected segment against the engine API, including the end
of the input. It prints the first failing case and exits with an error
if the file or case count changes.

```sh
omega run --psi-work-budget 4000000000 \
  --run-directories-readonly "$SEGMENTATION/tests/testdata::/testdata" \
  tools/verify-word-boundaries/build.omg
```

The desktop tests separately check egui 0.33.3's dot handling, forward
and backward cursor movement, double clicks and shortcut behavior.
