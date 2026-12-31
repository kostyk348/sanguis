<p align="center"><img src="docs/icon.svg" width="88" height="88" alt="sanguis icon"></p>

<p align="center"><img src="docs/banner.svg" alt="sanguis" width="100%"></p>

<p align="center"><img src="docs/badge-blood.svg" alt="blood 0.0.28"> <img src="docs/badge-version.svg" alt="version 0.1.0"> <img src="docs/badge-license.svg" alt="MIT"> <img src="docs/badge-tests.svg" alt="tests see README"> <img src="docs/badge-stack.svg" alt="brev 0.27"></p>

# Sanguis

**BREV 0.27.0 implemented in [Blood](https://github.com/anomalyco/blood) 0.0.23 — no Rust at runtime.**

[Русская версия](README.ru.md)

A clause-syntax language (`fact(n) = 1 when n <= 1.`) — the reference implementation
[kostyk348/brev](https://github.com/kostyk348/brev) (Rust, 0.27.0) rewritten in Blood:
one native exe, zero third-party runtime dependencies. Rust `brev` is only the **oracle**
for differential tests.

```brev
fact(n) = 1 when n <= 1.
fact(n) = n * fact(n - 1).
println("6! =", fact(6)).
```
```
$ ./target/sanguis.exe run tests/fact.brev
6! = 720
```

## Parity vs the reference (measured: Windows 11 x64, Blood 0.0.23, BREV 0.27.0)

| Suite | Result |
|---|---|
| `brev/examples` corpus — 68 files, `run` | **68/68** — stdout and exit code byte-identical |
| Same corpus, `run --print` | **68/68** |
| Differential `eval` probes (97 expressions: arithmetic, strings, lists, dicts, JSON, regex, variants, records, macros, quotes, variadics, patterns, errors-as-values) | **48/48** + **49/49** |
| CLI cases (`run --print`, `eval` without trailing dot, missing file) | **4/4** |
| REPL (multiline input, `(help)`, `(quit)`, multi-clause paste) | **3/3** byte-identical |
| Own diff tests `tests/diff.py` | **10/10** |

The corpus includes 26 files on which the reference itself exits with an error (missing
files/dirs, `/proc/meminfo`, deliberate errors): Sanguis reproduces their exit code and stdout too.

## Implemented

- **Lexer, arity prescan, parser — 1:1 with the reference.** AST is S-expressions (`Val`):
  the prescanned arity closes argument lists (`)` optional), greedy arguments, `|` pipes with
  value-last and `_ → lambda`, `when` guards, `if/cond/case`, `\(...)` lambdas, `quote` and
  quasiquote `` `(... ,x) ``, macros (forms substituted lazily), `variant`/`record` with
  constructors, `contract ... needs/ensures`, `export`/`undef`, infix `is`,
  `caps(:fs :proc :time :rand :env :net)` — actually gates builtins (`E-CAP`).
- **Patterns:** literals, `_`, names (repeated name must be equal), lists `[a b | tail]`,
  dicts `{a b}`, alternatives `0 | 1`, constructors `some(x)`, nested.
- **Values:** `nil/bool/int(i64)/float(f64)/str/sym/key/list/map/closure/builtin`;
  printing 1:1 (`name(a b)`, `dict("k" v)`, `#<fn name>`, `#<builtin name>`).
- **Evaluator:** closures-as-data (environment clone), fuel (200 000, `--fuel 0` = unlimited),
  depth 512 (`--max-depth N`), error codes
  `E-LEX E-READ E-ARITY E-UNBOUND E-TYPE E-RUNTIME E-FUEL E-DEPTH E-IO E-CAP`.
- **Builtins (85):** arithmetic/comparison, strings (`len upper lower trim split join format
  slice repeat index_of contains? starts? ends?`), lists/dicts (`list nth push cons concat
  rev range map filter reduce dict get set del has keys vals sort min max`), JSON
  (`json_parse/json_print`), regex (`matches? find find_all replace`), `attempt/try`,
  `type/is/int/float/error/eval/str`, filesystem (`read write load ls glob exists? is_dir?
  is_file? mkdir size basename dirname path_join ext`), `exec`, `args`, `env`, `now`, `rand`.
- **JSON** — port of `json.rs`: depth 128, duplicate keys (last wins, position kept),
  messages `json: ... at char N`.
- **Regex** — port of `rx.rs`: `.` `*` `+` `?` classes `[a-z]` `[^...]` `\d \w \s \D \W \S`,
  line-oriented `^`/`$`, Russian error messages; no groups/`|`/lazy quantifiers (same as reference).
- **CLI:** `run FILE [--print] [--fuel N] [--max-depth N] [-- passthrough...]`, `eval SRC`,
  `repl`, `--version`.

## Known differences and boundaries

- `rand()` returns a constant 0.5 — the reference xorshift seed is not reproduced (cap `:rand`);
- `now()` returns 0 — Blood std only exposes a monotonic clock (cap `:time`);
- `exec(prog args...)` goes through `std.sys.Process.run`: a successful process yields real
  `{code out err}`; non-zero exit / missing program → `{code:-1, out:"", err:"exec failed"}`
  (the reference reports real code/out/err even for non-zero exits);
- the reference's network builtins `http_get`, `net_connect`, `tcp_*` are not implemented;
- `upper`/`lower` are ASCII-only (Cyrillic case is unchanged);
- very large integral floats print in exponent form (`1e18` instead of
  `1000000000000000000.0`) — Blood f64 printing difference;
- allocation budgets (`--max-alloc`, `E-LIMIT`) are not enforced;
- `contract` is parsed and stored, but `--assert` call-time checking is not implemented;
- stderr diagnostic format differs (stdout and exit codes match);
- `load` dedupes by raw path string, not canonical path.

## Layout

```
src/lex.blood        711   tokens, lexer, arity prescan, table of 85 builtins
src/ast.blood        311   Pat/Val/Closure/Item/State, value printing
src/parse.blood     1141   S-expression parser (all reference forms and rules)
src/eval.blood       936   evaluator, special forms, patterns, image loading, caps
src/builtins.blood  1346   builtins (dispatcher + implementations)
src/rxx.blood        340   port of the rx.rs regex engine
src/jsonx.blood      341   port of json.rs + UTF-8 decoder
src/main.blood       404   CLI: run / eval / repl, options
tests/                    10 diff tests + 3 parity scripts against the reference
```
**5 530 lines of Blood** → `target/sanguis.exe` **864 768 bytes**.

## Build and verify

```sh
source <bloodshot>/target/win/env.sh      # PATH to blood + BLOOD_STD_STORE
blood check .
blood build sanguis.main -o target/sanguis.exe

python3 tests/diff.py            # 10/10: own tests vs the Rust reference
python3 tests/parity_eval.py     # 48/48: eval probes
python3 tests/parity_eval2.py    # 49/49 + 4/4 CLI
python3 tests/parity_sweep.py    # 68/68: the whole examples corpus
```
Reference location: `BREV_REF=/path/to/brev(.exe)` or the sibling folder
`../brev-study/brev` (default binary `../brev-study/brev/target/release/brev.exe`,
corpus `../brev-study/brev/examples`).

## License

MIT (see [LICENSE](LICENSE)).
