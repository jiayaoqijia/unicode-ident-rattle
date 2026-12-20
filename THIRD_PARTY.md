# Third-party sources

What is new here is under the [GNU General Public License, version 3](LICENSE). This page lists what comes from
elsewhere, and whose terms still hold for it.

## The Rust crate `unicode-ident`

By David Tolnay, under the [MIT](licenses/unicode-ident/LICENSE-MIT) or
[Apache-2.0](licenses/unicode-ident/LICENSE-APACHE) license, as you choose. Its data is under the Unicode License v3,
as the next section says.

| Files | Follow |
|:--|:--|
| `unicode_ident/src/lib.rt` | The interface and the design of version 1.0.27, in its `src/lib.rs` |
| `unicode_ident/src/tables.rt` | The tables are copied from its `src/tables.rs` |
| `unicode_ident/specs/Lib.antt` | The ranges are those of its `tests/tables/tables.rs`, written in another form |
| `bench/src/times.rs` | What is timed is that of its `benches/xid.rs`. The code is new |

`tests/oracle` and `bench/rust` depend on the crate, and `cargo` downloads it.

## The Unicode Character Database

Copyright (c) 1991-2023 Unicode, Inc., under the [Unicode License v3](licenses/unicode-ident/LICENSE-UNICODE). This is
the text that comes with the Rust crate.

| Files | Have |
|:--|:--|
| `unicode_ident/specs/Lib.antt` | The properties XID_Start and XID_Continue of version 18.0.0, as in `DerivedCoreProperties.txt` |
| `unicode_ident/src/tables.rt` | The same data, packed |

The data came by way of the Rust crate, and no file of Unicode is in this repository. A program that contains the
tables contains that data. Unicode and the Unicode Logo are registered trademarks of Unicode, Inc.

## The same crate elsewhere in Rattle

The [README](README.md) names a project that compiles it. Nothing here comes from there.

## The random numbers of the benchmark

`bench/src/times.rs` has a linear congruential generator with the multiplier and the increment that Donald Knuth gives
for MMIX.

## Needed to build

[Rattle](https://github.com/anthropics/rattle) and its standard library are under the Apache License 2.0. They aren't
part of this repository, but a program that you build contains parts of them.
