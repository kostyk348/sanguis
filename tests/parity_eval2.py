import pathlib, subprocess, sys, tempfile, os

ROOT = pathlib.Path(__file__).resolve().parent.parent  # sanguis/
REF_DIR = ROOT.parent / "brev-study" / "brev"
PORT = ROOT / "target" / "sanguis.exe"
REF = pathlib.Path(os.environ.get("BREV_REF", str(REF_DIR / "target" / "release" / "brev.exe")))
PORT = ROOT / "target" / "sanguis.exe"

CASES = [
    # regex
    'println(matches?("^a.*c$" "abc"), matches?("z" "abc")).',
    'println(find("[0-9]+" "abc123def456"), find_all("[0-9]+" "abc123def456")).',
    'println(replace("[0-9]+" "X" "a1b22c333"), replace("a" "b" "banana")).',
    'println(split(",", "a,b,,c"), join("|", list("x" "y"))).',
    'println(matches?("\\\\d+" "42")).',
    'println(find("(ab)+" "xababy")).',
    'println(attempt(\\(a) find("[" "x"))).'.replace('\\(a)', '\\()'),
    # json roundtrip и экран
    'v = json_parse("{\\"a\\":true,\\"b\\":null,\\"c\\":1.5,\\"d\\":[1,\\"x\\"]}"). println(v, json_print(v)).',
    'println(json_print(list("a\\"b" "c\\\\d" "e\\nf")), json_print(dict("k" 1.0 "z" -2.5))).',
    'println(json_parse("[1, 2.0, \\"s\\", [3], {}]"), json_parse("null"), json_parse("true")).',
    'println(get("err" attempt(\\(a) json_parse("{bad")))).'.replace('\\(a)', '\\()'),
    # паттерны-конструкторы в клаузах
    'variant Opt(some(x) none). unwrap(some(x)) = x. unwrap(none) = 0. println(unwrap(some(7)), unwrap(none)).',
    'variant Opt(some(x) none). u(x) = case x when some(some(v)) then v when some(v) then v when none then -1. println(u(some(some(4))), u(some(5)), u(none)).',
    'record P(x y). p = P(1 2). println(p:y, get(:x p), case p when P(a b) then add(a b) else 0).',
    # or-паттерн
    'f(0 | 1) = "small". f(_) = "big". println(f(0), f(1), f(5)).',
    # литералы в паттернах
    'f("a") = 1. f(1.5) = 2. f(_) = 3. println(f("a"), f(1.5), f(2)).',
    # variadic ещё раз
    'f(a b ...) = list(a b). println(f(1 2 3)).',
    'f(a b ...) = list(a b). println(f(1)).',
    'f(a ...) = list(a). println(f(1 2 3)).',
    'h(...) = list(args). println(h(1 2) h()).',
    'f(0 xs ...) = list(xs). println(f(0 5 6)).',
    # замыкания и рекурсия
    'fact(n) = 1 when n <= 1. fact(n) = n * fact(n - 1). println(fact(10)).',
    'fib(n) = n when n < 2. fib(n) = fib(n - 1) + fib(n - 2). println(fib(15)).',
    'mk(a) = \\(b) add(a b). g = mk(10). println(g(5)).',
    'compose(f g) = \\(x) f(g(x)). inc(x) = x + 1. dbl(x) = x * 2. println(compose(inc dbl)(5)).',
    # quote/quasi/макросы
    'println(quote (a (b c) 1 "s" :k)).',
    'println(`(add ,(add 1 2) 4)).',
    'macro swap(x y) = list(y x). println(swap(1 2)).',
    'macro unless(c t) = `(if ,c nil ,t). println(unless(false 42), unless(true 42)).',
    # типы значений
    'println(type(identity), type(\\(x) x), type(some)).' if False else 'inc(x) = x. println(type(inc), type(\\(x) x), type(map)).',
    'println(inc(x) = x. inc).' if False else 'inc(x) = x + 0. println(inc).',
    'variant Opt(some(x) none). println(type(some(1)), type(none)).',
    # строки/юникод
    'println(len("п"), len("привет"), slice("привет" 1 3)).',
    'println(rev("абв"), upper("abc")., lower("ABC")).' if False else 'println(rev("абв")).',
    'println("a" < "б", "б" > "a").',
    'println(count_placeholder).' if False else 'println(1 / 2, 3 % 2, 2 * 3.0).',
    # деление на ноль, ошибки
    'println(1 / 0).',
    'println(1 % 0).',
    'println(nth(list() 0)).',
    'println(int("12abc")).',
    'error("boom").',
    # undef/export
    'f(x) = x. println(f(1)). undef f. println(f(2)).',
    'export f. f(x) = x + 1. println(f(1)).',
    # пайпы и места
    'println(range(0 10)|filter(\\(x) x % 2 = 0)|map(\\(x) x * x)|reduce(add 0)).',
    'println(list(3 1 2)|sort|join("-")).',
    'println("a b c"|split(" ")|map(len)).',
    'println(-123|abs).'.replace('-123', '(-123)'),
    # словари и порядок
    'd = dict("b" 2 "a" 1). d = set("b" 9 d). println(keys(d), vals(d), d).',
    'd = dict("a" 1 "b" 2). println(has("a" d), has("z" d), get("z" d)).',
]

def run(exe, case):
    p = subprocess.run([str(exe), "eval", case], capture_output=True, timeout=20)
    return p.returncode, p.stdout

same = 0
bad = []
for c in CASES:
    try:
        rc_r, out_r = run(REF, c)
        rc_p, out_p = run(PORT, c)
    except subprocess.TimeoutExpired:
        bad.append((c, "TIMEOUT"))
        continue
    if rc_r == rc_p and out_r == out_p:
        same += 1
    else:
        bad.append((c, rc_r, out_r, rc_p, out_p))

print(f"{same}/{len(CASES)} eval-cases identical")
for item in bad:
    if len(item) == 2:
        print("TIMEOUT", item[0]); continue
    c, rr, orr, rp, opp = item
    print("----", c)
    print("  ref ", rr, orr[:220])
    print("  port", rp, opp[:220])

# CLI: run --print, eval без точки, отсутствие файла
tmp = ROOT / "target" / "cli_tmp.brev"
tmp.write_text('x = 1 + 2\nprintln("hi", x).\nx * 10\n', encoding="utf-8")
cli_cases = [
    (["run", str(tmp), "--print"], None),
    (["run", str(tmp)], None),
    (["eval", "1 + 2"], None),
    (["run", str(ROOT / "no_such_file.brev")], None),
]
ok_cli = 0
for args, _ in cli_cases:
    a = subprocess.run([str(REF)] + args, capture_output=True, timeout=20)
    b = subprocess.run([str(PORT)] + args, capture_output=True, timeout=20)
    good = a.returncode == b.returncode and a.stdout == b.stdout
    if good: ok_cli += 1
    else:
        print("CLI DIFF", args, "ref", a.returncode, a.stdout[:100], "port", b.returncode, b.stdout[:100])
print(f"{ok_cli}/{len(cli_cases)} cli-cases identical")
