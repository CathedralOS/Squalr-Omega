# Terminal Unicode tables

The pinned Rust TUI uses ratatui-core 0.1.0. Its Unicode data comes from
`unicode-width` 0.2.2 and `unicode-segmentation` 1.12.0. Verify the crate
archives against the SHA-256 checksums in the pinned Cargo.lock.

This tool reads the original files from those unpacked archives. The offsets
and lengths refer to those exact bytes, including their LF line endings.
Mount each crate's `src` directory read-only. From the workspace root run

```sh
omega run --psi-work-budget 2000000000 \
  --run-directories-readonly "$WIDTH/src::/width" \
  --run-directories-readonly "$SEGMENTATION/src::/segmentation" \
  tools/terminal-unicode/build.omg > unicode_tables.omg
```

On success put the output in `squalr-tui/src/terminal/unicode_tables.omg`
and run `omega source format` on that file. Keep the original license
in `squalr-tui/UNICODE-LICENSE`. Both input files are named `tables.rs`.

| Source | SHA-256 of tables.rs |
| --- | --- |
| unicode-width | `4c3e673da24634c269562ca4d3652b494542c78cafe56da69d23df9178adffd4` |
| unicode-segmentation | `e229fbbc93599c5df42c174bdf77602ced0789e1e1c73f7b979a725a56c92da1` |

Width and emoji tables keep their original byte order, with two hex
digits per byte. Grapheme and Indic ranges use six hex digits per
inclusive endpoint. The grapheme table also stores the original category
ordinal in a final hex digit. The runtime reads these literals directly.
