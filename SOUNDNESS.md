# What the proofs show

Rattle checks a proof about each program that it builds. This page says what the proofs here claim, what they rest on
and what they leave open. Rattle's own [threat
model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)
has the details.

## What is proved

**Both functions give exactly what the definition says.** That holds for every `char`. The contracts are in
[`unicode_ident/src/lib.rt`](unicode_ident/src/lib.rt), and the definition is in
[`unicode_ident/specs/Lib.antt`](unicode_ident/specs/Lib.antt): a list of ranges for XID_Start, and one for
XID_Continue.

**What may start an identifier may also follow in one.** This law and those about ASCII are in
[`unicode_ident/specs/Lemmas.antt`](unicode_ident/specs/Lemmas.antt).

**They never panic, and always end.**

**Every program that Bazel builds here has no undefined behaviour, whatever its input.** Those are the ones in
`example`, `tests/vector_test` and `bench`. None reads or writes out of bounds, or uses freed or uninitialised memory.

- The proof covers a program with every crate below it, and with Rattle's standard library.
- It reaches down to the x86-64 executable.
- No crate has `unsafe` code, calls foreign code, sets `proved = False`, lists modules as `unproved` or adds an axiom.

A program of yours that uses the library needs its own build, and gets its own proof.

## What is not proved

| Question | What there is instead |
|:--|:--|
| Are the ranges those of Unicode 18.0.0? | They come from the Rust crate's tests, and agree with the data of Node.js 26.15.1 for every character. Compare them with Unicode's own file by [`tools/from_ucd.py`](tools/from_ucd.py) |
| Is it fast? | [Benchmarks](README.md#benchmarks), and nothing is proved |
| Does the time depend on the data? | Yes, on the character |
| Does it behave as the Rust crate does? | The results are the same for each of the 1,112,064 characters. The contracts say nothing of the crate |
| Is `UNICODE_VERSION` right? | The test compares it with that of the Rust crate. It has no contract |
| Can a program run out of memory or stack? | Nothing. Either one ends the program, and the theorem allows that |

## What the proofs rest on

- **The ranges.** They are data, and nothing proves them. If one is wrong, then the proof is of the wrong thing.
- **The contracts.** A proof shows that the code does what they say, not that they say what you want. There are two,
  with one line each.
- **AnTT**, which checks the proofs. It is new.
- **Rattle's front end**, which turns the source into the form that the proofs are about. It isn't proved correct, and
  is known to compile some programs wrongly. Such a program still gets its proof, but of something other than what the
  source says. The tests run a program that was proved, so they would show a wrong result.
- **The definitions**: what that form means, the logic, and the contracts of the standard library.
- **The machine model**: an x86-64-v3 processor and Linux, as Rattle describes them.
- **The build**: Rattle's own executable, Bazel and its caches.

## Known problems

- Rattle is a research preview. Its authors list known holes, such as stale proof caches, and expect more.
- The proofs were checked with commit `3237c1496` of Rattle only, and on one kind of machine.
- The last check used Bazel's disk cache from earlier builds.

## Check it yourself

The [quickstart](README.md#quickstart) has the steps. Trust Bazel's exit status: `bazel build //...` ends with 0 only
if every proof was accepted. If any axiom was used, Rattle prints it and lists it in `NAME.verdict.axioms`. There
should be none.
