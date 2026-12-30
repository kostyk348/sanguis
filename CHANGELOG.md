# Changelog

## 0.2.0 — полный BREV 0.27.0 на Blood 0.0.23 (S-expr ядро)

Переписан рантайм с «M0-подмножества» на форму AST эталона — S-выражения, один-в-один
с `crates/brev-core` (лексер → прескан арностей → парсер → eval → 85 билтинов).

Модули (namespace `sanguis`, 5 530 строк Blood → `target/sanguis.exe` 864 768 Б):

- `src/lex.blood` — токены, лексер (числа, `\n \t \r \0 \" \\`, `:key`, `...`, `#` комментарии),
  прескан арностей (включая alternative/attaches и variadic), таблица 85 билтинов
  (`name:arity:cap`, `:any`-аннотация, `is`).
- `src/ast.blood` — `Pat` (Wild/Var/Lit/List/Map/Or/Ctor), `Val` (nil/bool/int/float/str/
  sym/key/list/map/fn/builtin), `FnClause`/`Closure`, `Item` (Clause/Bind/Expr/Contract/
  Record/Variant/Macro/Export/Undef), `State`; печать значений `show`/`render` по эталону.
- `src/parse.blood` — все формы и правила: фазовые ключевые слова (`export`/`undef`/
  `contract`/`variant`/`record`/`macro`), паттерны `[a b | tail]` `{a b}` `0|1` `some(x)`,
  пайпы с `_` → lambda и частичным применением, `case ... when ... then ... else`,
  `quote`/квазицитаты `` `(... ,expr) ``, лямбды `\(a b) body`, инфикс `x is int`.
- `src/eval.blood` — спецформы `if cond case quote lambda and or caps dbg quasiquote call`
  (вызов как форма), макросы, конструкторы вариантов/записей, `bind_pat`/`bind_clause`
  (variadic), `match_case_pat`, fuel/глубина, `caps`-гейт, загрузка образа (`load`-семантика:
  варианты → группы клауз → контракты → определения → исполнение пунктов, `undef`).
- `src/builtins.blood` — 85 билтинов эталона (без сетевых): арифметика, сравнения, строки,
  списки, словари, JSON, регэксп, `attempt`/`try`, `type`/`is`/`int`/`float`/`error`/`eval`,
  ФС (`read write load ls glob exists? is_dir? is_file? mkdir size basename dirname path_join
  ext`), `exec` (через `std.sys.Process`), `env`, `args`, `now`, `rand`.
- `src/rxx.blood` — порт regex-движка `rx.rs` (диалект без групп/`|`/ленивых, построчные
  `^`/`$`, русские ошибки).
- `src/jsonx.blood` — порт `json.rs` (глубина 128, ошибки `json: ... at char N`, дубли ключей,
  экранирование по эталону) + UTF-8 декодер.
- `src/main.blood` — CLI: `run FILE [--print] [--fuel N] [--max-depth N] [-- passthrough...]`,
  `eval SRC`, `repl`, `--version`; REPL портирован (баннер, «brev> » / «  ...> », `complete`,
  `needs_blank`, авто-`.`, `(help)/(quit)`).

Соответствие эталону (Windows 11 x64, Blood 0.0.23, Rust `brev` 0.27.0):

- корпус `brev/examples` 68 файлов: **68/68** совпадение stdout+rc (`run`), **68/68** с `--print`;
- дифференциальные `eval`-пробы: **48/48** и **49/49**; CLI **4/4**; REPL **3/3**;
- собственные тесты `tests/diff.py`: **10/10**.

Известные границы: `rand` → 0.5, `now` → 0, сетевые билтины отсутствуют, `exec` при
ненулевом коде → `code:-1`, `upper/lower` только ASCII, `--assert` контракты не проверяются,
бюджеты аллокаций не проверяются, большие целые float печатаются как `1e18`.

## 0.1.0 (M0) — BREV M0 subset in Blood 0.0.23

- `src/brev.blood`: lexer, arity prescan, clause parser (guards, pipes with `_` placeholder,
  `cond`/`if`, `and`/`or`/`not`, `<=`/`>=`, commas as noise), eval with fuel 200 000 / depth 400,
  25 builtins, errors `E-*`, `caps(...).` accepted and ignored.
- CLI: `brev run FILE [--print]`, `brev eval SRC`, `brev repl` (hot redefinition of clause groups).
- Tests: 10/10 byte-identical stdout vs Rust `brev` 0.27.0 (`tests/diff.py`).
- Numbers (Windows 11, Blood 0.0.23): 1523 LOC, `target/sanguis.exe` 308 224 B, clean build 2.7 s.
