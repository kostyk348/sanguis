# Changelog

## 0.1.0 (M0) — BREV M0 subset in Blood 0.0.23

- `src/brev.blood`: lexer, arity prescan, clause parser (guards, pipes with `_` placeholder,
  `cond`/`if`, `and`/`or`/`not`, `<=`/`>=`, commas as noise), eval with fuel 200 000 / depth 400,
  25 builtins, errors `E-*`, `caps(...).` accepted and ignored.
- CLI: `brev run FILE [--print]`, `brev eval SRC`, `brev repl` (hot redefinition of clause groups).
- Tests: 10/10 byte-identical stdout vs Rust `brev` 0.27.0 (`tests/diff.py`).
- Numbers (Windows 11, Blood 0.0.23): 1523 LOC, `target/brev.exe` 308 224 B, clean build 2.7 s.
