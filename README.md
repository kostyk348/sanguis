# brev-on-blood

**BREV (M0 subset) implemented in [Blood](https://github.com/anomalyco/blood) 0.0.23.**

[Русская версия](README.ru.md)

A clause-syntax language — clauses end with `.`, argument lists close by arity, `|` pipes put the
value last, `_` is a one-argument lambda, `when` guards replace `if/else` ladders — reimplemented
as a single native Blood program. Zero dependency on the Rust implementation at runtime: Rust
`brev` is only the **oracle** for diff tests.

```blood
fact(n) = 1 when n <= 1.
fact(n) = n * fact(n - 1).
println("6! =", fact(6)).
```
```
$ brev run examples/fact.brev
6! = 720
```

## Status: M0 subset, not a replacement

This is an R&D showcase, not a drop-in replacement for [kostyk348/brev](https://github.com/kostyk348/brev)
(Rust, 23 kLOC, 0.27.0). Frozen subset: semantics comparable to BREV **0.27.0 M0**.

Implemented:
- lexer: ints (i64), strings with `\n \t \r \" \\` escapes, names (incl. `_`, `?`, `_name`),
  `#` comments, operators `+ - * / % = < <= > >= and or not`, keywords `when then else if cond true false nil`;
- parser: arity prescan → argument lists close by arity, `)` optional; greedy arguments;
  clauses with `when` guards; bindings; `cond`/`if`; `<=`/`>=`; `,` is noise; `caps(...).` accepted and ignored;
- pipes: value-last stage, partial application in the stage, `_` placeholder → one-arg lambda,
  bare stage `5|sq`;
- eval: integers in Rust semantics (truncating `/`, `%` sign of dividend), string `+`,
  comparisons, equality incl. lists, short-circuit `and`/`or`, recursion;
  **fuel** 200 000, **depth** 400 (same defaults as the Rust VM's --fuel/--max-depth);
- closures as **data** (`FnDef { clauses, env }` — Blood has no capturing stored closures);
- builtins: `add sub mul div mod eq lt le gt ge not len range filter map reduce cons list rev str nth
  println prn print`;
- CLI: `run FILE [--print]`, `eval SRC`, `repl` (blank line submits; clauses reload in place — redefine `sq` and the next call sees the new clause group);
- errors: `E-LEX E-READ E-ARITY E-UNBOUND E-TYPE E-RUNTIME E-FUEL E-DEPTH E-IO` → stderr, exit 1.

Numbers on this machine (Windows 11, Blood 0.0.23, LLVM 23.1.7 + xwin CRT/SDK):

| metric | value |
|---|---|
| Blood source | **1523 LOC** in one file `src/brev.blood` |
| binary | **308 224 bytes** (`target/brev.exe`) |
| clean build | **2.7 s** (`blood build brev.main -o target/brev.exe`) |
| oracle diff tests | **10/10 PASS** (`python3 tests/diff.py`, identical stdout) |
| top-level examples of Rust brev | 3/16 identical (`fact`, `pipeline`, `cond`), 5 need caps/fs, 8 use features outside M0 |

## Not in M0 (honest gaps)

pattern heads (`fact(0) = 1.`, `[x|rest]`, `{x y}`), floats, `dict`/JSON, `try`/`attempt`/`exec`,
`caps(:fs)` gating (accepted-and-ignored), `load`/modules, records/variants/case/macros/quotes,
`\(x)` lambdas, variadic `add/sub/mul/str` folding, `fmt`/`dump`/`tokens`, `--fuel` flags,
`spawn`, `vm` bytecode; no `Rc` — environments are cloned (`Vec<Map<str, Val>>`), so this is a
correctness-first interpreter, not a speed one.

## Build

Needs a Blood 0.0.23 toolchain (see `bloodshot` `docs/setup.md`; Windows x64 is experimental:
LLVM 19+, MSVC CRT + Windows SDK headers/libs, or the xwin path used for the numbers above).

```bash
cd <workspace>/bloodshot-test/bloodshot
source target/win/env.sh            # PATH/BLOOD_CC/INCLUDE/LIB for the Blood native link
cd ../../brev-on-blood
blood check .
blood build brev.main -o target/brev.exe
./target/brev.exe run tests/fact.brev
```

Test against the Rust oracle:

```bash
git clone https://github.com/kostyk348/brev && (cd brev && cargo build --release)
export BREV_REF=../brev/target/release/brev.exe   # or the default sibling path
python3 tests/diff.py   # 10/10 passed
```

## Layout

```
package.blood        Package { name: "brevonblood" }
src/brev.blood       everything: tokens, prescan, parser, eval, builtins, REPL, CLI
tests/*.brev         10 oracle tests (fact, pipeline, cond + 7 feature files)
tests/diff.py        diff runner vs Rust brev
```

## License

MIT (see `LICENSE`). Test files `tests/fact.brev`, `tests/pipeline.brev`, `tests/cond.brev`
are copied from [kostyk348/brev](https://github.com/kostyk348/brev) (© Konstantin Parashchuk).
The Blood implementation is an independent reimplementation; no Rust code was copied.
