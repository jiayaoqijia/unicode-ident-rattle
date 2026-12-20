<p align="center">
  <img src="docs/logo.svg" width="112" alt="" />
</p>

<h1 align="center">unicode-ident-rattle</h1>

<p align="center">
  <strong>Which characters an identifier may have, proved correct</strong>
  <br />
  The Rust crate <a href="https://github.com/dtolnay/unicode-ident"><code>unicode-ident</code></a>, rewritten in <a href="https://github.com/anthropics/rattle">Rattle</a>
</p>

<p align="center">
  <a href="#formal-verification"><img src="https://img.shields.io/badge/proofs-machine--checked-brightgreen" alt="proofs: machine-checked" /></a>
  <img src="https://img.shields.io/badge/unsafe-none-brightgreen" alt="unsafe: none" />
  <img src="https://img.shields.io/badge/axioms-none-brightgreen" alt="axioms: none" />
  <a href="#tests"><img src="https://img.shields.io/badge/tested%20against%20unicode--ident%201.0.27-every%20character-blue" alt="tested against unicode-ident 1.0.27: every character" /></a>
  <a href="#security"><img src="https://img.shields.io/badge/status-research%2C%20unaudited-orange" alt="status: research, unaudited" /></a>
</p>

<p align="center">
  <a href="https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56"><img src="https://img.shields.io/badge/Rattle-3237c1496-blue?logo=anthropic&amp;logoColor=white" alt="Rattle: 3237c1496" /></a>
  <a href="https://github.com/dtolnay/unicode-ident"><img src="https://img.shields.io/badge/port%20of-unicode--ident-dea584?logo=rust&amp;logoColor=white" alt="port of: unicode-ident" /></a>
  <img src="https://img.shields.io/badge/platform-x86--64%20Linux-555555?logo=linux&amp;logoColor=white" alt="platform: x86-64 Linux" />
  <a href="#use-it-with-an-ai-model"><img src="https://img.shields.io/badge/AI%20skill-included-d97757?logo=claude&amp;logoColor=white" alt="AI skill: included" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-a42e2b?logo=gnu&amp;logoColor=white" alt="license: GPL-3.0" /></a>
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> &middot;
  <a href="#formal-verification">Formal verification</a> &middot;
  <a href="#what-it-took">What it took</a> &middot;
  <a href="#design">Design</a> &middot;
  <a href="#api">API</a> &middot;
  <a href="#tests">Tests</a> &middot;
  <a href="#benchmarks">Benchmarks</a> &middot;
  <a href="#use-it-with-an-ai-model">AI skill</a> &middot;
  <a href="#faq">FAQ</a>
</p>

---

> [!WARNING]
> **This is a research project, and it isn't ready for production.** Rattle is itself a research preview, and
> nobody has audited this code for security. The interface may change without notice.

A compiler, a macro or a template engine has to know where a name ends. In many languages that is decided by two
properties from the Unicode standard: XID_Start, for the characters that a name may start with, and XID_Continue, for
those that may follow. This library answers both for any character, from 10 KB of packed tables. A wrong bit in such a
table is hard to see. Here the proof checker unpacks them, and compares them with the plain list of ranges from Unicode
18.0.0.

```rust
use unicode_ident::{is_xid_continue, is_xid_start};

assert!(is_xid_start('a') && is_xid_start('é') && is_xid_start('名'));
assert!(!is_xid_start('1') && !is_xid_start('_') && !is_xid_start('-'));
assert!(is_xid_continue('1') && is_xid_continue('_') && !is_xid_continue('-'));
```

| Claim | Basis |
|:--|:--|
| For every `char`, both functions give exactly what the [definition](#formal-verification) says: whether the character is in one of the listed ranges | **Proved**, with no exception |
| The listed ranges are those of Unicode 18.0.0 | [**Compared**](#the-definition-is-data) with other data, and not proved |
| Both give the same results as the Rust crate | **Tested**, for each of the 1,112,064 characters |
| Both calls together take 1.5 to 2.6 ns for a `char` from an array with up to 10 % outside ASCII, and the Rust crate takes 2.4 to 3.3 ns. Outside ASCII only, this crate is [the slower one](#benchmarks) | **Measured**, on one machine |

**Related work.**
[vibed-and-tested/rust-on-rattle](https://github.com/vibed-and-tested/rust-on-rattle/tree/8ad378bc96b941671083a5199745f0a90546e1f8)
compiles the Rust crate itself, unchanged, in [a small
program](https://github.com/vibed-and-tested/rust-on-rattle/blob/8ad378bc96b941671083a5199745f0a90546e1f8/libraries/src/bin/unicode_ident.rs).
Its notes say that the crate's unchecked table lookup needs a proof by hand. This port has a proof for that lookup, and
contracts that say what the answers are.

## Features

- **Proved for every character** against a list of ranges that a person can read and compare with Unicode's file.
- **No unchecked lookups.** The Rust crate reads its last table with `unsafe` code. Here it is plain indexing, and the
  proof shows that the index is always in the table, so no check is left in the program.
- **Proved laws for callers**: what may start an identifier may also follow in one, and what the answers are in ASCII.
- **The design of the Rust crate**: the same three tables of 10 KB in all, and two numbers for ASCII.
- **The whole interface of the Rust crate.**

## Quickstart

You need x86-64 Linux with AVX2, gcc, Python 3 and [Bazelisk](https://bazel.build/install/bazelisk), installed as
`bazel`. Rattle has no package manager and no binary release, so build its compiler from source first. That takes four
to six hours, needs [rustup](https://rustup.rs) and 32 GiB of memory, and has to be done once. Rattle's
[README](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source)
says more.

```bash
# Rattle, at the commit that this repository is proved with
git clone https://github.com/anthropics/rattle.git
git -C rattle checkout 3237c1496
(cd rattle/antt && rustup target add x86_64-unknown-linux-musl)
(cd rattle/rattle && ./bootstrap.sh)
```

Then get this repository beside it, check every proof, and run the tests:

```bash
git clone https://github.com/jiayaoqijia/unicode-ident-rattle.git
cd unicode-ident-rattle
bazel build //...
bazel run //example

# Write the Rust crate's answers for every character, and compare them with those of the proved program
cargo run --release --manifest-path tests/oracle/Cargo.toml -- tests/vectors/all.txt
bazel run //tests/vector_test -- $PWD/tests/vectors/all.txt
```

The first build also checks the proofs of Rattle's standard library, which took about half an hour on 8 cores. This
library's own proofs take less than a minute more.

### In your own project

Add both modules to your `MODULE.bazel`, with the paths of your checkouts:

```starlark
bazel_dep(name = "rattle")
local_path_override(module_name = "rattle", path = "../rattle/rattle")

bazel_dep(name = "unicode_ident_rattle")
local_path_override(module_name = "unicode_ident_rattle", path = "../unicode-ident-rattle")
```

and depend on the library in your `BUILD.bazel`:

```starlark
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "app",
    deps = [
        "@rattle//library/std",
        "@unicode_ident_rattle//unicode_ident",
    ],
)
```

## Formal verification

`bazel build` checks the proof of every contract, and makes no executable if one fails. This is the definition that the
contracts rest on, from [`unicode_ident/specs/Lib.antt`](unicode_ident/specs/Lib.antt). A character is its number, and
`∷` puts one range in front of a list:

```
is_in [] _ = false
is_in (range ∷ rest) c = (leb range.0 c && leb c range.1) || is_in rest c

start_ranges = [
    (0x0041, 0x005A), (0x0061, 0x007A), (0x00AA, 0x00AA), (0x00B5, 0x00B5), …          -- 702 ranges
]

continue_ranges = [
    (0x0030, 0x0039), (0x0041, 0x005A), (0x005F, 0x005F), (0x0061, 0x007A), …          -- 821 ranges
]

XID_Start c = is_in start_ranges c
XID_Continue c = is_in continue_ranges c
```

```mermaid
flowchart LR
    src["<b>unicode_ident/src</b><br/>code with contracts"] --> rattle["<b>rattle</b><br/>the compiler"]
    specs["<b>unicode_ident/specs</b><br/>the ranges of Unicode"] --> rattle
    rattle --> goals["proof goals"]
    goals --> antt{"<b>AnTT</b><br/>the proof checker"}
    proofs["<b>unicode_ident/proofs</b><br/>answers to the goals"] --> antt
    antt -- "each goal is proved" --> exe["x86-64 executable"]
    antt -- "a goal is open" --> stop["no executable"]
    classDef good fill:#d3f9d8,stroke:#2b8a3e,color:#1b1b1b
    classDef bad fill:#ffe3e3,stroke:#c92a2a,color:#1b1b1b
    class exe good
    class stop bad
```

### What is proved

| Function | Promise |
|:--|:--|
| `is_xid_start(ch)` | The result is `XID_Start ch`, for every `char` |
| `is_xid_continue(ch)` | The result is `XID_Continue ch`, for every `char` |

Nothing panics, and every call ends. [`unicode_ident/specs/Lemmas.antt`](unicode_ident/specs/Lemmas.antt) has laws for
callers:

| Lemma | Says |
|:--|:--|
| `start-continue` | A character with XID_Start also has XID_Continue |
| `start-ascii` | In ASCII, exactly the letters have XID_Start |
| `continue-ascii` | In ASCII, exactly the letters, the digits and `_` have XID_Continue |
| `start_apart`, `continue_apart` | The ranges are in order, and there is a gap between each two |

[`example`](example) has a function that tells whether a text is a name, with its contract and proof.

### The definition is data

> [!IMPORTANT]
> Nothing can prove that the list of ranges is the right one. If a range in it is wrong, then the proof is of the wrong
> thing, and both functions are wrong in the same way.

The ranges were taken from the tests of the Rust crate 1.0.27, where `ucd-generate` had written them from the data of
Unicode 18.0.0. They have not been compared with Unicode's own file, since nothing was downloaded for this port. You can
do that. Get `DerivedCoreProperties.txt` for 18.0.0 from Unicode, and then:

```bash
python3 tools/from_ucd.py DerivedCoreProperties.txt --compare   # says which characters differ
python3 tools/from_ucd.py DerivedCoreProperties.txt             # prints the lists as they are in the definition
```

So far, the script has only read files that were made up to test it. As a second opinion,
[`tests/second_opinion.py`](tests/second_opinion.py) compares the definition with the Unicode data of other programs:

| Program | Unicode | Compared | Differences |
|:--|:--|--:|--:|
| Node.js 26.15.1 | 18.0 | all 1,112,064 characters | **0** |
| Python 3.12.3 | 15.0.0 | the 286,719 that it has assigned | 4 |
| Perl | 15.0.0 | the 286,719 that it has assigned | the same 4 |

The four are U+200C, U+200D, U+30FB and U+FF65. They have XID_Continue here and in Node.js, and don't have it in the
older data.

### What the proofs rest on

> [!NOTE]
> Formal verification is never absolute. It moves the trust from the code to a smaller set of things.

- **The definition and the contracts.** A proof shows that the code does what they say, not that they say what you
  want. They are the part to review: the ones in [`unicode_ident/src/lib.rt`](unicode_ident/src/lib.rt), and [the
  ranges](#the-definition-is-data).
- **Rattle.** The proof is as good as AnTT's checker, the front end that reads the source, the contracts of the
  standard library, and the model of the processor and of Linux. Rattle's [threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)
  lists these, with the holes that are known.
- **The whole program.** Rattle gives its guarantee to an executable, and the contracts of a library hold in one that
  it has verified. [`tests/vector_test`](tests/vector_test) is such a program.

The proofs say nothing about how long a call takes or what can be learnt from its timing. A program can still end
because it has no stack or heap left.

[SOUNDNESS.md](SOUNDNESS.md) has the whole list.

## What it took

Lines, without comments and blank ones:

| | Code | Contracts and specification | Proofs |
|:--|--:|--:|--:|
| Tables and ranges | 649 | 341 | |
| The rest | 53 | 23 | 565 |

Trying all 1.1 million code points one by one would be too much for the proof checker. So it looks at 512 of them at a
time: the bits of one chunk of the table are one large number, and the ranges give another, which has to be equal. One
general lemma says that such a step is right for each of the 512.

## Design

This is the design of the Rust crate, by David Tolnay. A character in ASCII is a bit in a number of 128 bits. For any
other one, its upper bits pick a byte in a first table, the trie. That byte says which chunk of the second table has its
bit:

```mermaid
flowchart LR
    ch["character"] --> ascii{"ASCII?"}
    ascii -- "yes" --> num["<b>bit in a number</b><br/>of 128 bits"]
    ascii -- "no" --> trie["<b>trie</b><br/>a byte for 512 characters"]
    trie -- "which chunk" --> leaf["<b>leaves</b><br/>64 bytes each"]
    ch -- "lowest 9 bits" --> leaf
    num --> out["yes or no"]
    leaf --> out
    classDef look fill:#d0ebff,stroke:#1971c2,color:#1b1b1b
    classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#1b1b1b
    class num,trie,leaf look
    class out done
```

Equal chunks are there only once, and a chunk may start in the middle of another one, which saves more. Both properties
share the second table. Past the end of its trie, a property has no characters, and the code takes a chunk of zeros.

There are two differences to the Rust crate. For ASCII, the code picks the half of the number that has the bit, and
shifts only that. And the last lookup isn't `unsafe`.

The proof follows the same steps. The checker walks along the trie and the list of ranges together. It compares each
chunk with the ranges that fall into it, and at the end of the trie, it sees that no range is left. That covers every
character after it.

## API

| Part | What it is |
|:--|:--|
| `is_xid_start(ch: char) -> bool` | Whether the character has the property XID_Start |
| `is_xid_continue(ch: char) -> bool` | Whether the character has the property XID_Continue |
| `UNICODE_VERSION: (u8, u8, u8)` | `(18, 0, 0)` |

That is all that the Rust crate has. What a language allows can differ a little: many also let an identifier start with
`_`, which doesn't have XID_Start. The rules for that are in [Unicode Standard Annex
#31](https://www.unicode.org/reports/tr31/).

### What is missing

- Other properties, such as ID_Start, and normalization. The Rust crate doesn't have them either.
- A `no_std` build, and other systems than x86-64 Linux.

## Use it with an AI model

[`skills/unicode-ident-rattle`](skills/unicode-ident-rattle/SKILL.md) is a skill for Claude Code and other tools that read [Agent
Skills](https://agentskills.io). It tells the model how to add the library to a project, what each function promises,
and how to use that in a proof. In Claude Code:

```
/plugin marketplace add jiayaoqijia/unicode-ident-rattle
/plugin install unicode-ident-rattle@unicode-ident-rattle
```

Or copy the folder into your tool's folder of skills:

```bash
cp -r skills/unicode-ident-rattle ~/.claude/skills/
```

Then ask for what you need, for example:

> Split a text into names and other characters, and prove that each name is as long as it can be.

Rattle's own [two skills](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills)
help with the language and its proofs, so install them too.

## Layout

| Folder | Contents |
|:--|:--|
| [`unicode_ident/src`](unicode_ident/src) | The code with its contracts, and the tables |
| [`unicode_ident/specs`](unicode_ident/specs) | The ranges, and laws for callers |
| [`unicode_ident/proofs`](unicode_ident/proofs) | The proofs |
| [`example`](example) | A small program with a contract and its proof, to start from |
| [`skills`](skills) | The [skill for AI models](#use-it-with-an-ai-model) |
| [`tests/oracle`](tests/oracle) | A Rust program that writes the Rust crate's answer for every character |
| [`tests/vector_test`](tests/vector_test) | The proved program that compares its own answers with them |
| [`tests/second_opinion.py`](tests/second_opinion.py) | Compares the ranges with the Unicode data of other programs |
| [`tools/from_ucd.py`](tools/from_ucd.py) | Prints the ranges from Unicode's own file, or compares them |
| [`bench`](bench) | The benchmarks, here and in Rust |

## Tests

The proved program gives its answers for each of the 1,112,064 characters, and all are those of the Rust crate 1.0.27:
158,716 characters have XID_Start, and 162,081 have XID_Continue. The [quickstart](#quickstart) has the commands.

<details>
<summary><b>Sixteen planted bugs, and the build refused each of them</b></summary>

A contract can be proved and still say too little. As a check on that, these bugs were planted one at a time:

- a bit is set in a leaf, so that U+2044 may start an identifier
- a bit is lost in a leaf, so that U+13400 may not follow in one
- the trie of XID_Start has a wrong chunk for U+0800 to U+09FF
- the trie of XID_Continue has a wrong chunk for U+C800 to U+C9FF
- the trie of XID_Start is one entry short at the end
- the trie of XID_Continue is one entry short at the end
- `is_xid_start` looks in the trie of XID_Continue
- `is_xid_start` lets a place through that is one past the end of the trie
- `is_xid_continue` looks in the leaves of XID_Start
- `is_xid_start` has the number for ASCII of XID_Continue
- the upper half of the number for ASCII is shifted by 63 and not by 64
- past the end of the trie of XID_Start, the code takes a chunk that isn't empty
- `is_xid_start` counts the chunks in steps of 64 bytes and not of 32
- `is_xid_start` finds the byte of a chunk as if a chunk had 32 bytes
- `is_xid_continue` takes the bit by the remainder of 7 and not of 8
- `is_xid_continue` looks at two bits and not at one

Some proofs name the steps of the code, so a build also refuses a change there that does no harm. Each bug was
therefore read against its contract too, and breaks it.

</details>

## Benchmarks

Both functions on each of 500,000 characters, as in the benchmark of the Rust crate: the time for one character,
which includes reading it, and the lower the better. `Rust` is `unicode-ident` 1.0.27, compiled by rustc 1.97 with LTO.
Rattle always assumes a processor with AVX2, and the last column lets rustc assume it too.

| Characters from | Outside ASCII | This crate | Rust | Rust with AVX2 |
|:--|--:|--:|--:|--:|
| a text in UTF-8 | 0 % | **2.08 ns** | 2.15 ns | 2.67 ns |
| | 1 % | **2.19 ns** | 2.28 ns | 2.78 ns |
| | 10 % | **3.23 ns** | 3.41 ns | 3.94 ns |
| | 100 % | 5.79 ns | **5.65 ns** | 6.84 ns |
| an array of `char` | 0 % | **1.55 ns** | 2.38 ns | 2.67 ns |
| | 1 % | **1.65 ns** | 2.46 ns | 2.74 ns |
| | 10 % | **2.62 ns** | 3.25 ns | 3.43 ns |
| | 100 % | 3.88 ns | 3.56 ns | **2.93 ns** |

For a text, that is about the time of the Rust crate or less. For an array, this crate takes up to 35 % less time if most
characters are in ASCII. If none is, it takes 9 % more, and 32 % more than with AVX2.

These are the best of 164 runs on a shared cloud machine (Intel Xeon at 2.2 GHz). Such short loops also depend on where
the compiler puts them. Adding the second half of this benchmark moved the first half of the same Rust program by up to
24 %, so small differences mean little. The characters outside ASCII are random, and most of them are unassigned. `bazel
run //bench` and `cargo run --release` in `bench/rust` time the same source. They also print the time of a single call,
as the Rust crate's page gives it, where the time to read a character is subtracted.

## FAQ

### What happens if Unicode gets a new version?

The answers stay those of 18.0.0 until somebody changes the ranges and the tables. [CONTRIBUTING.md](CONTRIBUTING.md)
says how. If only one of the two is changed, then the build fails.

### Is it ready for production?

No. Rattle is a research preview, and this code has had no security audit and has no users yet.

### Can I use it from Rust or C?

No. Rattle looks like Rust, but it's a language of its own, and there is no C interface. Use
`unicode-ident` there.

### Do I have to read the proofs?

No. Each build checks them, and refuses a proof with a hole or with an axiom that the build file doesn't list. None
is listed here. Read the two contracts in `src/lib.rt` and the ranges in `specs/Lib.antt`.

### What happens if I change the code?

The build fails until the proofs fit again. `bazel run //unicode_ident:unicode_ident.dev` is faster than a build and
lists the goals that are open, but it gives no verdict.

### Why is there no CI badge?

There is no CI. Checking the proofs needs a large machine, so each version is built and tested on a Linux machine
before it is pushed.

## Security

Nobody has audited this code. If you think that you have found a security bug, please report it
[privately](https://github.com/jiayaoqijia/unicode-ident-rattle/security/advisories/new), and not in a public issue.
[SECURITY.md](SECURITY.md) says what counts as one. A contract that is proved but says the wrong thing does, and so does
a wrong range in the definition.

## Contributing

Issues and pull requests are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) says what a change needs.

## License and credits

unicode-ident-rattle is free software under the [GNU General Public License, version 3](LICENSE). You may use, study,
change and share it. If you distribute a program that contains it, that program has to be under a compatible license,
with its source.

The design, the interface and the tables are those of [`unicode-ident`](https://github.com/dtolnay/unicode-ident) by
David Tolnay, which is under the MIT or Apache-2.0 license, as you choose. The data in the tables and in the definition
is from the Unicode Character Database, copyright (c) Unicode, Inc., under the [Unicode License
v3](licenses/unicode-ident/LICENSE-UNICODE). That notice has to go along with the data. Neither the author of the crate
nor Unicode has a part in this port. [THIRD_PARTY.md](THIRD_PARTY.md) says what comes from where.

The layout of this page follows [mlkem-native](https://github.com/pq-code-package/mlkem-native) and
[ETH2030](https://github.com/alt-research/eth2030).
