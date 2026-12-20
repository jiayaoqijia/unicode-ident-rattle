---
name: unicode-ident-rattle
description: "Use unicode-ident-rattle, proved XID_Start and XID_Continue for Rattle. Use when Rattle code (.rt files) has to know which characters an identifier may start with or go on with, such as in a lexer, a parser or a template engine, when porting Rust code that uses the `unicode-ident` or `unicode-xid` crate, or when a proof has to say what a name is."
license: GPL-3.0-only
---

# unicode-ident-rattle

The Unicode properties XID_Start and XID_Continue, version 18.0.0. The contracts are proved for every character, so
your own proofs can build on them.

## Set up

Rattle builds on x86-64 Linux only. On another system, work in a Linux machine that has a built checkout of
[Rattle](https://github.com/anthropics/rattle). This library is proved with Rattle's commit `3237c1496`.

1. Look for a checkout of `unicode-ident-rattle`. If there is none, clone `https://github.com/jiayaoqijia/unicode-ident-rattle.git` beside
   the project.
2. Add this to the project's `MODULE.bazel`, with the real paths. Every module has to use the same `rattle`.

   ```starlark
   bazel_dep(name = "rattle")
   local_path_override(module_name = "rattle", path = "../rattle/rattle")

   bazel_dep(name = "unicode_ident_rattle")
   local_path_override(module_name = "unicode_ident_rattle", path = "../unicode-ident-rattle")
   ```

3. Add `"@unicode_ident_rattle//unicode_ident"` to the `deps` of the target in `BUILD.bazel`, beside
   `"@rattle//library/std"`.

[`example`](../../example) is a whole program with a contract and its proof. Copy from it, since every build of the
library checks it.

## Call it

```rattle
use unicode_ident::{is_xid_continue, is_xid_start};

is_xid_start('é')       // true
is_xid_start('1')       // false
is_xid_continue('1')    // true
is_xid_continue('-')    // false
```

- **Both take a `char`**, not a byte and not a text. For a text, use `text.chars()`.
- **`_` doesn't have XID_Start**, but it has XID_Continue. Most languages let a name start with it, so write
  `ch == '_' || is_xid_start(ch)`.
- **Keywords and normalization aren't covered.** Two names that look the same can have different characters.
- `UNICODE_VERSION` is `(18, 0, 0)`.

## Prove with it

`Rattle.unicode_ident.specs` has the definitions, on the number of a character:

| Word | Meaning |
|:--|:--|
| `XID_Start c`, `XID_Continue c` | A `Bool`: whether `c` is in one of the ranges |
| `is_in ranges c` | The same for any list of ranges, with both ends in the range |
| `start_ranges`, `continue_ranges` | The lists. A tactic sees them only with `unfolding start_ranges`, and seldom needs them |

After `let b = is_xid_start(ch)`, the fact is `known.is_xid_start.ensures.value : result ≡ XID_Start ch`.

`Rattle.unicode_ident.specs.Lemmas` has the laws that callers need:

| Lemma | Says |
|:--|:--|
| `start-continue c is` | `XID_Continue c ≡ true`, from `is : XID_Start c ≡ true` |
| `start-ascii c small` | `XID_Start c ≡ is_ascii_alphabetic c`, for `small : c < 128` |
| `continue-ascii c small` | `XID_Continue c ≡ (is_ascii_alphanumeric c \|\| eqb c 0x5F)`, for the same |
| `start_apart`, `continue_apart` | The ranges are in order, with a gap between each two |

Don't let the proof checker unfold the lists for an unknown character: it can't compute `is_in` there, and the terms get
large. For a fixed character, `refl` with `unfolding start_ranges` works.

[`example`](../../example) proves that a loop over `text.chars()` tells exactly the names. Its
[invariant](../../example/proofs/Invariants.antt) says that the characters that are left decide the answer, and
[`first_of`](../../example/proofs/Lib.antt) turns a step of `next` into a step of `characters_of`.

## Check your work

- `bazel run //PACKAGE:NAME.dev` lists open goals in seconds to minutes, but gives no verdict. Only `bazel build` with
  exit status 0 does.
- The first build also checks Rattle's standard library, which takes about half an hour on 8 cores.
- If a goal stays open, strengthen an invariant or add a lemma. Don't weaken a contract, and don't use `unproved`,
  `proved = False` or an axiom, because then the proof says nothing.
- Rattle's own `rattle` and `antt` skills explain contracts, invariants and tactics.

## License

The library is under GPL-3.0. Tell the user if their project isn't under a compatible license, because a program that
contains the library can then not be distributed.
