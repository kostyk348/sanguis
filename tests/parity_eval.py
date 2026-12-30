import os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent  # sanguis/
REF_DIR = ROOT.parent / "brev-study" / "brev"
PORT = ROOT / "target" / "sanguis.exe"
REF = pathlib.Path(os.environ.get("BREV_REF", str(REF_DIR / "target" / "release" / "brev.exe")))
PORT = ROOT / "target" / "sanguis.exe"

CASES = [
    # числа и операторы
    'println(2 + 3 * 4, (2 + 3) * 4, 10 - 3 - 2).',
    'println(1 / 3, -7 / 2, 7 / -2, 7 % -3).',
    'println(1.5 + 2, 3 * 2.5, 7 / 2.0, 7.0 / 2).',
    'println(1 = 1.0, 1 < 2, 2.0 >= 2, "a" < "b", "abc" = "abc").',
    'println(not nil, not 0, not false, 0 and 1, nil or 5).',
    # строки
    'println(len("привет"), upper("abC"), lower("AbC"), trim("  x  ")).',
    'println("a,b,c"|split(","), join("-", list("a" "b")), format("{} + {} = {}", 2, 3, 5)).',
    'println(slice("abcdef" 1 4), repeat("ab" 3), index_of("cd" "abcdef")).',
    'println(contains?("bc" "abc"), starts?("ab" "abc"), ends?("bc" "abc")).',
    'println(str(1, "x", nil, true), rev("abc"), replace("a" "x" "banana")).',
    # списки
    'xs = list(3 1 2). println(xs, sort(xs), rev(xs), len(xs)).',
    'println(nth(list(10 20 30) 1), push(list(1 2) 3), cons(0 list(1 2))).',
    'println(concat(list(1 2) list(3)), range(2 6), reduce(add 0 range(1 6))).',
    'println(map(\\(x) x * 2 list(1 2 3)), filter(\\(x) x % 2 = 0 range(0 6))).',
    'println(min(list(3 1 2)), max(list(3 1 2)), abs(-5), abs(-2.5)).',
    'println(round(2.5), round(-2.5), floor(1.9), ceil(1.1)).',
    # словари
    'd = dict("a" 1 "b" 2). println(d, get("a" d), has("c" d), keys(d), vals(d)).',
    'd = dict("a" 1). println(set("b" 2 d), del("a" d), len(d)).',
    'println(json_print(dict("k" list(1 true nil) "s" "x")), json_parse("{\\"a\\":[1,2.5,null]}")).',
    # ошибки как значения
    'println(get("code" attempt(\\(a) 1)), get("ok" attempt(\\(a) 42))).'.replace('\\(a)', '\\()'),
    'println(get("code" attempt(\\() 1 / 0)), get("err" attempt(\\() 1 / 0))).',
    'println(get("err" attempt(\\() error("boom")))), get("code" attempt(\\() error("boom")))).'.replace('))))', ')))'),
    'println(try(\\() error("boom") \\(e) e), try(\\() 7 \\(e) 0)).',
    'println(get("err" attempt(\\() nth(list(1) 5)))).',
    'println(get("err" attempt(\\() int("zz")))).',
    # условия, case, паттерны
    'println(if true then 1 else 2, if nil then 1 else 2, if 1 then "t" else "f").',
    'x = 5. println(cond x > 10 then "big" x > 3 then "mid" else "small").',
    'p(x) = cond x < 0 then "neg" x = 0 then "zero" else "pos". println(p(-2), p(0), p(7)).',
    'f(n) = case n when 0 then "zero" when 1 then "one" else "many". println(f(0), f(1), f(9)).',
    'g(xs) = case xs when [] then 0 when [h|t] then h + len(t). println(g(list())).',
    'h(xs) = case xs when [h|t] then h + len(t) else -1. println(h(list(5 6 7)), h(nil)).',
    'v(x) = case x when {a} then get("a" x) else 0. println(v(dict("a" 9)), v(dict("b" 1))).',
    # варианты и записи
    'variant Opt(some(x) none). println(some(3), none, case some(4) when some(v) then v else 0).',
    'variant Opt(some(x) none). u(o) = case o when some(v) then v when none then 0. println(u(none), u(some(8))).',
    'record P(x y). p = P(1 2). println(p, get(:x p) + get(:y p), p:x).',
    # лямбды, пайпы, замыкания
    'inc = \\(x) x + 1. println(inc(5), list(1 2)|map(inc)|join(",")).',
    'base = 10. addb = \\(x) x + base. println(addb(5)).',
    'println(range(0 5)|filter(\\(x) x > 2)|map(\\(x) x * x)|reduce(add 0)).',
    # макросы, цитаты
    'println(quote (1 a "s")).',
    'println(`(a ,(add 1 2) b)).',
    'macro twice(x) = `(add ,x ,x). println(twice(4), twice("ab")).',
    # хвосты/вариадик
    'sum(xs ...) = len(xs). println(sum(1 2 3), sum()).',
    'f(a b ...) = list(a b). println(f(1 2 3)).',
    'add(a b) = a + b. println(add(2 3)).',
    # типы и is
    'println(type(1), type(1.5), type("s"), type(nil), type(list()), type(dict()), type(println)).',
    'println(1 is int, 1 is nat, -1 is pos, 1.5 is float, "s" is str).',
    # капсы
    'println(attempt(\\() read("nope"))).',
    'caps(:time). println(try(\\() 1 \\(e) 0)).',
]

def run(exe, case):
    p = subprocess.run([str(exe), "eval", case], capture_output=True, timeout=15)
    return p.returncode, p.stdout

same = 0
bad = []
for c in CASES:
    rc_r, out_r = run(REF, c)
    rc_p, out_p = run(PORT, c)
    if rc_r == rc_p and out_r == out_p:
        same += 1
    else:
        bad.append((c, rc_r, out_r, rc_p, out_p))

print(f"{same}/{len(CASES)} eval-cases identical")
for c, rr, orr, rp, opp in bad:
    print("----", c)
    print("  ref ", rr, orr[:200])
    print("  port", rp, opp[:200])
