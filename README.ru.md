# Sanguis

**BREV 0.27.0, реализованный на [Blood](https://github.com/anomalyco/blood) 0.0.23 — без Rust в рантайме.**

[English version](README.md)

Язык с клаузульным синтаксисом (`fact(n) = 1 when n <= 1.`) — эталонная реализация
[kostyk348/brev](https://github.com/kostyk348/brev) (Rust, 0.27.0) переписана на Blood:
один нативный exe, ноль сторонних зависимостей в рантайме. Rust-`brev` используется только
как **эталон-оракул** в дифференциальных тестах.

```brev
fact(n) = 1 when n <= 1.
fact(n) = n * fact(n - 1).
println("6! =", fact(6)).
```
```
$ ./target/sanguis.exe run tests/fact.brev
6! = 720
```

## Соответствие эталону (замеры: Windows 11 x64, Blood 0.0.23, BREV 0.27.0)

| Контур | Результат |
|---|---|
| Корпус `brev/examples` — 68 файлов, `run` | **68/68** — stdout и код возврата совпадают побайтно |
| Тот же корпус, `run --print` | **68/68** |
| Дифференциальные `eval`-пробы (97 выражений: арифметика, строки, списки, словари, JSON, regex, варианты, записи, макросы, цитаты, variadic, паттерны, ошибки как значения) | **48/48** + **49/49** |
| CLI-кейсы (`run --print`, `eval` без точки, отсутствующий файл) | **4/4** |
| REPL (многострочный ввод, `(help)`, `(quit)`, multi-clause paste) | **3/3** побайтно |
| Собственные диф-тесты `tests/diff.py` | **10/10** |

В корпус входят 26 файлов, на которых сам эталон завершается с ошибкой (нехватка файлов/каталогов,
`/proc/meminfo`, намеренные ошибки): Sanguis воспроизводит и их код возврата/stdout.

## Что реализовано

- **Лексер, прескан арностей, парсер — 1:1 с эталоном.** AST — S-выражения (`Val`): арность
  из прескана закрывает список аргументов (`)` опционален), жадные аргументы, пайпы `|`
  с value-last и `_ → lambda`, `when`-охраны, `if/cond/case`, лямбды `\(...)`, `quote` и
  квазицитаты `` `(... ,x) ``, макросы (формы подставляются лениво), `variant`/`record`
  с конструкторами, `contract ... needs/ensures`, `export`/`undef`, инфикс `is`,
  `caps(:fs :proc :time :rand :env :net)` — реально гейтит билтины (`E-CAP`).
- **Паттерны:** литералы, `_`, имена (повтор требует равенства), списки `[a b | tail]`,
  словари `{a b}`, альтернативы `0 | 1`, конструкторы `some(x)`, вложенные.
- **Значения:** `nil/bool/int(i64)/float(f64)/str/sym/key/list/map/closure/builtin`;
  печать 1:1 (`name(a b)`, `dict("k" v)`, `#<fn name>`, `#<builtin name>`).
- **Вычислитель:** замыкания как данные (клон окружения), fuel (200 000, `--fuel 0` = без
  лимита), глубина 512 (`--max-depth N`), коды ошибок
  `E-LEX E-READ E-ARITY E-UNBOUND E-TYPE E-RUNTIME E-FUEL E-DEPTH E-IO E-CAP`.
- **Билтины (85):** арифметика/сравнения, строки (`len upper lower trim split join format
  slice repeat index_of contains? starts? ends?`), списки/словари (`list nth push cons concat
  rev range map filter reduce dict get set del has keys vals sort min max`), JSON
  (`json_parse/json_print`), регэксп (`matches? find find_all replace`), `attempt/try`,
  `type/is/int/float/error/eval/str`, ФС (`read write load ls glob exists? is_dir? is_file?
  mkdir size basename dirname path_join ext`), `exec`, `args`, `env`, `now`, `rand`.
- **JSON** — порт `json.rs`: глубина 128, дубли ключей (последний побеждает, позиция
  сохраняется), сообщения `json: ... at char N`.
- **Regex** — порт `rx.rs`: `.` `*` `+` `?` классы `[a-z]` `[^...]` `\d \w \s \D \W \S`,
  построчные `^`/`$`, русские сообщения об ошибках; групп/`|`/ленивых квантификаторов нет
  (как в эталоне).
- **CLI:** `run FILE [--print] [--fuel N] [--max-depth N] [-- passthrough...]`, `eval SRC`,
  `repl`, `--version`.

## Отличия и границы (честный список)

- `rand()` возвращает константу 0.5 — xorshift-сид эталона не воспроизведён (кап `:rand`);
- `now()` возвращает 0 — в Blood std есть только монотонные часы (кап `:time`);
- `exec(prog args...)` идёт через `std.sys.Process.run`: успешный процесс даёт настоящие
  `{code out err}`; ненулевой код/отсутствие программы → `{code:-1, out:"", err:"exec failed"}`
  (эталон возвращает реальные code/out/err и для ненулевых);
- нет сетевых билтинов эталона `http_get`, `net_connect`, `tcp_*`;
- `upper`/`lower` — только ASCII (кириллицу не меняют);
- очень большие целые float печатаются в экспоненциальной форме (`1e18` вместо
  `1000000000000000000.0`) — отличие печати f64 в Blood;
- лимиты аллокаций (`--max-alloc`, `E-LIMIT`) не проверяются;
- `contract` парсится и хранится, но `--assert`-режим не проверяет контракты на вызовах;
- формат stderr-диагностик отличается (stdout и коды возврата совпадают);
- `load` дедуплицирует по строке пути, а не по каноническому пути.

## Структура

```
src/lex.blood        711   токены, лексер, прескан арностей, таблица 85 билтинов
src/ast.blood        311   Pat/Val/Closure/Item/State, печать значений
src/parse.blood     1141   парсер S-выражений (все формы и правила эталона)
src/eval.blood       936   вычислитель, спецформы, паттерны, загрузка образа, caps
src/builtins.blood  1346   билтины (диспетчер + реализации)
src/rxx.blood        340   порт regex-движка rx.rs
src/jsonx.blood      341   порт json.rs + UTF-8 декодер
src/main.blood       404   CLI: run / eval / repl, опции
tests/                    10 диф-тестов + 3 паритет-скрипта против эталона
```
**5 530 строк Blood** → `target/sanguis.exe` **864 768 байт**.

## Сборка и проверка

```sh
source <bloodshot>/target/win/env.sh      # PATH к blood + BLOOD_STD_STORE
blood check .
blood build sanguis.main -o target/sanguis.exe

python3 tests/diff.py            # 10/10: свои тесты против Rust-эталона
python3 tests/parity_eval.py     # 48/48: набор eval-проб
python3 tests/parity_eval2.py    # 49/49 + 4/4 CLI
python3 tests/parity_sweep.py    # 68/68: весь корпус examples
```
Путь к эталону: `BREV_REF=/path/to/brev(.exe)` или соседняя папка `../brev-study/brev`
(по умолчанию `../brev-study/brev/target/release/brev.exe`, корпус `../brev-study/brev/examples`).

## Лицензия

MIT (см. [LICENSE](LICENSE)).
