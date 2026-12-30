# brev-on-blood

**BREV (M0-подмножество), реализованный на [Blood](https://github.com/anomalyco/blood) 0.0.23.**

[English version](README.md)

Язык с клаузульным синтаксисом — клауза заканчивается `.`, список аргументов закрывается
арностью, `|`-пайп кладёт значение последним, `_` — лямбда на пять токенов, `when`-охраны
вместо лестниц `if/else` — переписан одной нативной программой на Blood. В рантайме нет
зависимости от Rust-реализации: Rust-`brev` — только **эталон-оракул** для дифф-тестов.

```brev
fact(n) = 1 when n <= 1.
fact(n) = n * fact(n - 1).
println("6! =", fact(6)).
```
```
$ brev.exe run tests/fact.brev
6! = 720
```

## Статус: M0-подмножество, не замена

Это R&D-витрина, а не drop-in замена [kostyk348/brev](https://github.com/kostyk348/brev)
(Rust, 23 kLOC, 0.27.0). Замороженный срез: семантика уровня **BREV 0.27.0 M0**.

Реализовано:
- лексер: целые (i64), строки с `\n \t \r \" \\`, имена (включая `_`, `?`, `_name`),
  `#`-комментарии, операторы `+ - * / % = < <= > >= and or not`, слова `when then else if cond true false nil`;
- парсер: прескан арностей → список аргументов закрывается арностью, `)` опционален;
  жадные аргументы; клаузы с `when`; привязки; `cond`/`if`; `,` — шум; `caps(...).` парсится и игнорируется;
- пайпы: стадия получает значение последним аргументом, частичное применение в стадии,
  `_` → лямбда с одним аргументом, голая стадия `5|sq`;
- eval: целые как в Rust (усечение к нулю, `%` со знаком делимого), `+` строк, сравнения,
  равенство (включая списки), короткое `and`/`or`, рекурсия; **fuel** 200 000, **depth** 400;
- замыкания — **данные** (`FnDef { clauses, env }`; в Blood нет хранимых захватывающих замыканий);
- билтины: `add sub mul div mod eq lt le gt ge not len range filter map reduce cons list rev str nth
  println prn print`;
- CLI: `run FILE [--print]`, `eval SRC`, `repl` (пустая строка — сабмит; клаузы переопределяются в живом образе — переопредели `sq`, и следующий вызов увидит новую группу клауз);
- ошибки: `E-LEX E-READ E-ARITY E-UNBOUND E-TYPE E-RUNTIME E-FUEL E-DEPTH E-IO` → stderr, exit 1.

Числа на этой машине (Windows 11, Blood 0.0.23, LLVM 23.1.7 + xwin CRT/SDK):

| метрика | значение |
|---|---|
| исходник на Blood | **1523 LOC** в одном файле `src/brev.blood` |
| бинарь | **308 224 байта** (`target/brev.exe`) |
| чистая сборка | **2.7 с** (`blood build brev.main -o target/brev.exe`) |
| дифф-тесты против эталона | **10/10 PASS** (`python3 tests/diff.py`, stdout совпадает побайтно) |
| примеры верхнего уровня Rust-`brev` | 3/16 совпали (`fact`, `pipeline`, `cond`), 5 требуют caps/fs, 8 — вне M0 |

## Чего в M0 нет (честные дыры)

паттерны в головах (`fact(0) = 1.`, `[x|rest]`, `{x y}`), float, `dict`/JSON, `try`/`attempt`/`exec`,
гейтинг `caps(:fs)` (парсится-игнорируется), `load`/модули, records/variants/case/macros/цитаты,
`\(x)`-лямбды, вариадик `add/sub/mul/str`, `fmt`/`dump`/`tokens`, флаги `--fuel`, `spawn`,
байткод-VM; нет `Rc` — среды клонируются (`Vec<Map<str, Val>>`). Это интерпретатор «сначала
корректность», а не «сначала скорость».

## Сборка

Нужен тулчейн Blood 0.0.23 (см. `docs/setup.md` в bloodshot; Windows x64 экспериментальный:
LLVM 19+, заголовки/библиотеки MSVC CRT + Windows SDK, либо xwin-путь, которым получены числа выше).

```bash
cd <workspace>/bloodshot-test/bloodshot
source target/win/env.sh            # PATH/BLOOD_CC/INCLUDE/LIB для нативной линковки Blood
cd ../../brev-on-blood
blood check .
blood build brev.main -o target/brev.exe
./target/brev.exe run tests/fact.brev
```

Тест против Rust-эталона:

```bash
git clone https://github.com/kostyk348/brev && (cd brev && cargo build --release)
export BREV_REF=../brev/target/release/brev.exe   # либо путь-сосед по умолчанию
python3 tests/diff.py   # 10/10 passed
```

## Структура

```
package.blood        Package { name: "brevonblood" }
src/brev.blood       всё: токены, прескан, парсер, eval, билтины, REPL, CLI
tests/*.brev         10 оракул-тестов (fact, pipeline, cond + 7 фичевых файлов)
tests/diff.py        дифф-раннер против Rust brev
```

## Лицензия

MIT (см. `LICENSE`). Файлы `tests/fact.brev`, `tests/pipeline.brev`, `tests/cond.brev` взяты из
[kostyk348/brev](https://github.com/kostyk348/brev) (© Konstantin Parashchuk).
Реализация на Blood — независимая переработка, Rust-код не копировался.
