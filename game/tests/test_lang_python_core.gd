extends GutTest
## Jádro Pythonu: cena v krocích, sledování, hloubka volání, stav pomocníka a hlášky pro hráče.
## Shodu výpisů s Pythonem 3.12 hlídá test_lang_python.gd.

const Runtime = preload("res://scripts/systems/python_runtime.gd")
const BUILD = """def build():
    stats = {"hp": 0, "speed": 0, "magic": 0, "mana": 0, "regen": 0}
    for i in range(20):
        if i % 3 == 0:
            stats["hp"] += 1
        elif i % 3 == 1:
            stats["magic"] += 1
        else:
            stats["mana"] += 1
    return stats"""
const ON_CAST = """def onCast(spell, me):
    for i in range(8):
        spell["damage"] += me.hp() // 5
    return spell"""


func _run(source: String, entry := "", args := [], opts := {}, host := Callable()) -> Dictionary:
	var rt = Runtime.new()
	var compiled = rt.compile(source, {}, "en")
	assert_true(compiled.ok, source.left(80) + str(compiled.get("diagnostics")))
	rt.set_host(host)
	return rt.run(entry, args, opts)


func _host(method, _args):
	return 50 if method == "Mage.hp" else null


## Strop kroků u výbavy a build() je naladěný na 289 a 62 kroků původního interpretu, nový smí stát nejvýš tolik.
func test_steps_fit_saved_limits():
	var run = _run(BUILD, "build")
	assert_true(run.ok, str(run.errors))
	assert_eq(run.value, {"hp": 7, "speed": 0, "magic": 7, "mana": 6, "regen": 0})
	assert_between(run.steps, 60, 289)
	run = _run(ON_CAST, "onCast", [{"damage": 1}, Runtime.Handle.new("Mage", 1)], {"max_steps": 200}, _host)
	assert_true(run.ok, str(run.errors))
	assert_eq(run.value, {"damage": 81})
	assert_between(run.steps, 15, 62)


func test_text_and_library_steps():
	var letters = _run("s = ''\nfor i in range(3000):\n    s += 'x'\nprint(len(s))")
	assert_eq(letters.output, "3000\n")
	assert_lt(letters.steps, 9000)
	var short = _run("print(sorted([3, 1, 2]))").steps
	var long = _run("print(len(sorted(range(20000))))", "", [], {"max_steps": 200000}).steps
	assert_lt(short, 10)
	assert_gt(long, 500, "práce knihovny se počítá")
	assert_lt(_run("import dataclasses, typing, enum, json, re").steps, 20, "import knihovny je zdarma")
	assert_lt(_run("from dataclasses import dataclass\n@dataclass\nclass A:\n    x: int\n    y: int = 3\nprint(A(1))").steps, 40, "dekorátor je jeden příkaz")
	assert_eq(_run("from dataclasses import dataclass\nwhile True:\n    @dataclass\n    class A:\n        x: int").error_kind, "step_limit")


func test_trace_does_not_change_steps():
	for source in [
		"def main():\n    a = []\n    for i in range(100):\n        a = a + [i]\n    print(a[-1])\nmain()",
		"class A:\n    def __repr__(self):\n        print('repr')\n        return 'A'\ndef main():\n    a = [A(), A()]\n    b = a\n    print(len(b))\nmain()",
		BUILD + "\nprint(build())",
	]:
		var plain = _run(source)
		var traced = _run(source, "", [], {"trace": true, "trace_statements": true})
		assert_true(plain.ok, str(plain.errors))
		assert_eq(traced.steps, plain.steps, source)
		assert_eq(traced.output, plain.output, source)
		assert_gt(traced.trace.size(), 3)


func test_deep_calls():
	var run = _run("def f(n): return 0 if n == 0 else 1 + f(n - 1)\nprint(f(950))")
	assert_eq(run.output, "950\n", str(run.errors))
	for body in ["sorted([n], key=lambda x: f(n - 1))", "[f(n - 1)]", "list(map(f, [n - 1]))", "max([n], key=lambda x: f(x - 1))", "str(X(n))"]:
		run = _run("""class X:
    def __init__(self, n): self.n = n
    def __str__(self): return str(f(self.n - 1))
def f(n):
    if n > 0: %s
    return n
print(f(200))""" % body, "", [], {"max_steps": 100000})
		assert_eq(run.output, "200\n", body + str(run.errors))
	# Bez konce: vždy výjimka v rozumném čase, nikdy pád.
	for source in [
		"def f(): return f()\nf()", "def f(): return sorted([1], key=lambda x: f())\nf()",
		"class A:\n    def __eq__(self, o): return [self] == [o]\nA() == A()",
		"class A:\n    def __getattr__(self, k): return getattr(self, k + 'x')\nA().a",
		"def f():\n    class X:\n        y = f()\nf()", "def f(): return [x for x in f()]\nf()", "def f(): yield from f()\nlist(f())",
		"class A:\n    def __repr__(self): return repr([self])\nprint(A())", "class A:\n    def __init__(self): self.a = A()\nA()",
	]:
		var start = Time.get_ticks_msec()
		run = _run(source, "", [], {"max_steps": 200000})
		assert_eq(run.exception, "RecursionError", source + str(run.errors))
		assert_lt(Time.get_ticks_msec() - start, 1500, source)


func test_familiar_state_keeps_types():
	var rt = Runtime.new()
	assert_true(rt.compile("""class Memory:
    def __init__(self): self.n = 0
    def step(self): self.n += 1
def cast(me, world):
    world.summon()
def update(owl, world, state):
    state.setdefault('seen', set()).add(1.0)
    state[(1, 2)] = state.get((1, 2), 0) + 1
    if 'm' not in state: state['m'] = Memory()
    state['m'].step()
    state['f'] = state.get('f', 1.0)
    same = state.get('foe', owl) == owl
    state['foe'] = owl
    print(state["seen"], state[(1, 2)], state['m'].n, state['f'], same)
""").ok)
	rt.set_host(func(_method, _args): return null)
	var run = rt.run("cast", [1, Entities.WORLD_ID], {"keep_familiar": true})
	assert_true(run.ok, str(run.errors))
	var session = run.get("familiar")
	assert_not_null(session)
	if session == null:
		return
	for i in range(1, 4):
		var tick = session.familiar_step(func(_method, _args): return null, false)
		assert_true(tick.ok, str(tick.errors))
		assert_eq(tick.output, "{1.0} %d %d 1.0 True\n" % [i, i])
	session.familiar_step(func(_method, _args): return null, true)


func test_values_keep_types_between_game_and_program():
	assert_eq(_run("def f(x): return f'{x} {x * 2}'", "f", [1.0]).value, "1.0 2.0")
	assert_eq(_run("def f(x): return (x, {1, 2}, {'a': (3,)}, range(2))", "f", [2]).value, [2, [1, 2], {"a": [3]}, [0, 1]])
	assert_eq(_run("def f(e): print(e)", "f", [Runtime.Handle.new("Enemy", 5)]).output, "<Enemy>\n")


## Řádek, na který editor ukáže: místo v souboru hráče, i když chyba vznikla v knihovně nebo na dalším řádku výrazu.
func test_errors_point_to_player_line():
	for row in [
		["import math\n\nprint(math.factorial(-1))", 3, "ValueError"],
		["import statistics\nx = 1\nprint(statistics.mean([]))", 3, "StatisticsError"],
		["from math import squareroot", 1, "ImportError"],
		["total = (1 +\n         2 +\n         nic)", 3, "NameError"],
		["import json\njson.loads('{')", 2, "JSONDecodeError"],
		["def f():\n    return 1 / 0\nf()", 2, "ZeroDivisionError"],
	]:
		var run = _run(row[0])
		assert_eq(run.exception, row[2], row[0])
		assert_eq(run.errors[0].line, row[1], row[0])
		assert_eq(run.errors[0].file, "main.py", row[0])


## Původní zpráva Pythonu zůstává v každém jazyce hry, za ní následuje vysvětlení.
func test_uncaught_errors_keep_python_text():
	var rt = Runtime.new()
	for row in [
		["score = 1\ndef f():\n    score += 1\nf()", "UnboundLocalError: cannot access local variable 'score' where it is not associated with a value", 3],
		["d = {1: 1}\nfor k in d:\n    d[k + 1] = 1", "RuntimeError: dictionary changed size during iteration", 2],
		["print('a', ends='')", "TypeError: 'ends' is an invalid keyword argument for print()", 1],
		["[3].sort(reversed=True)", "TypeError: 'reversed' is an invalid keyword argument for sort()", 1],
		["f'{\"a\":d}'", "ValueError: Unknown format code 'd' for object of type 'str'", 1],
		["{'a': 1}['b']", "KeyError: 'b'", 1],
	]:
		for language in ["cs", "en"]:
			assert_true(rt.compile(row[0], {}, language).ok, row[0])
			var error = rt.run("", []).errors[0]
			assert_string_contains(error.message, row[1])
			assert_gt(error.message.length() + error.hint.length(), row[1].length() + 10)
			assert_eq(error.line, row[2], row[0])


func test_messages_explain_the_mistake():
	for row in [
		["x = true", "True"], ["x = null", "None"], ["import maths", "math"], ["math.sqrt(4)", "import math"], ["'5' + 5", "str("],
		["pocet = 1\nprint(poce)", "pocet"], ["[1, 2].appendd(3)", "append"],
	]:
		var run = _run(row[0])
		assert_string_contains(run.errors[0].message + run.errors[0].hint, row[1])
	var rt = Runtime.new()
	for source in ["print \"hello\"", "print(“ahoj”)", "if x = 4:\n    pass", "x = 5 5", "for i in range(3)\n    print(i)", "print('a'", "x = [1, 2", "def f(:\n    pass",
			"else:\n    pass", "class A\n    pass", "return 5", "x == 5 = 3", "i++", "a = 1 +", "break", "def f():\nx = 1"]:
		for language in ["cs", "en"]:
			var result = rt.compile(source, {}, language)
			assert_false(result.ok, source)
			if not result.ok:
				var text: String = result.diagnostics[0].message + result.diagnostics[0].hint
				assert_false(text.contains("\n"), source)
				assert_gt(result.diagnostics[0].hint.length(), 5, source)


## Co odmítne Python, odmítne i hra, a stejnými slovy.
func test_invalid_programs_are_refused():
	for row in [
		["def f(*a, *b): pass", "* argument may appear only once"], ["def f(a, /, b, /): pass", "/ may appear only once"], ["def f(a=1, b): pass", "parameter without a default"],
		["def f(): return *a", "can't use starred expression here"], ["x := 1", "invalid syntax"], ["[x := 1 for x in y]", "cannot rebind comprehension iteration variable 'x'"],
		["match x:\n    case a | 1: pass", "name capture 'a' makes remaining patterns unreachable"], ["match x:\n    case [a, a]: pass", "multiple assignments to name 'a' in pattern"],
		["match x:\n    case [a] | [b]: pass", "alternative patterns bind different names"], ["x = 1\nfrom __future__ import annotations", "must occur at the beginning of the file"],
		["f(a=1, 2)", "positional argument follows keyword argument"], ["def f():\n    print(x)\n    global x", "name 'x' is used prior to global declaration"], ["def f():\n    nonlocal x", "no binding for nonlocal 'x' found"],
	]:
		var result = Runtime.new().compile(row[0], {}, "en")
		assert_false(result.ok, row[0])
		if not result.ok:
			assert_string_contains(result.diagnostics[0].message, row[1])
	for source in ["match x:\n    case [a, 1] | [1, a]: pass\n    case -1 | \"a\" | None: pass\n    case _: pass", "if (x := 1) and [y := 2]: pass", "f(x := 1)", "\"doc\"\nfrom __future__ import annotations", "def f(a, /, b, *, c): return *a, b"]:
		var result = Runtime.new().compile(source, {}, "en")
		assert_true(result.ok, source + " " + str(result.get("diagnostics")))


## Hledání buď najde správný výsledek, nebo skončí jasnou chybou.
func test_regex_long_repeats():
	var run = _run("""import re
print(re.fullmatch(r"(a|b)+", "ab" * 100) is not None)
print(re.fullmatch(r"(\\d+,)*\\d+", ",".join(str(i) for i in range(200))) is not None)
print(re.fullmatch(r"[a-z]+(-[a-z]+)*", "-".join(["ab"] * 130)) is not None)
print(len(re.search(r"<b>(.*?)</b>", "<b>" + "x" * 3000 + "</b>")[1]))
print(re.search(r"(x+x+)+y", "x" * 12) is None)""", "", [], {"max_steps": 200000})
	assert_eq(run.output, "True\nTrue\nTrue\n3000\nTrue\n", str(run.errors))
	run = _run("import re\nprint(re.search(r'(a+)+$', 'a' * 60 + '!'))", "", [], {"max_steps": 200000})
	assert_true(run.output == "None\n" or not run.ok, str(run.output))


func test_program_with_full_budget_is_fast():
	var start = Time.get_ticks_usec()
	var run = _run("n = 0\nwhile True:\n    n += 1\n    if n % 3 == 0:\n        n += 2", "", [], {"max_steps": 200000})
	var spent = (Time.get_ticks_usec() - start) / 1000.0
	assert_eq(run.error_kind, "step_limit")
	assert_lt(spent, 1500.0)
	gut.p("200 000 kroků za %.0f ms" % spent)
