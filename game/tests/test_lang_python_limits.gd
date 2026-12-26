extends GutTest

const Runtime = preload("res://scripts/systems/python_runtime.gd")
const HEAVY = [
	"while True: pass",
	"while True: 'abc'.replace('a','x'*1000)",
	"while True: sorted(range(300),key=lambda x:-x)",
	"while True: [x**2 for x in range(500)]",
	"while True: [0]*1000000000",
	"while True: 'a'*9223372036854775807",
	"while True: sum(range(1000000000))",
	"while True: list(zip(range(10000000),range(10000000)))",
	"while True: '{:99999999}'.format(1)",
	"while True: [1,2,3]*9999999",
	"a=[]\nwhile True: a.append(a); repr(a)",
	"a=[]; b=[]; a.append(a); b.append(b)\nprint(a==b)",
	"import json\nwhile True: json.dumps([1]*400,indent=2)",
	"import json\na=[]; a.append(a); json.dumps(a)",
	"import re\nwhile True: re.search('(a+)+$', 'a'*100+'!')",
	"import re\nwhile True: re.findall('.*z', 'x'*2000)",
	"import re\nwhile True: re.sub('a','x'*1000,'a'*1000)",
	"import itertools\nlist(itertools.count())",
	"import itertools\nlist(itertools.product('abc',repeat=1000000000))",
	"def f(): return f()\nf()",
	"def f():\n    try: f()\n    finally: f()\nf()",
	"def f(): yield from f()\nnext(f())",
	"class X:\n    def __repr__(self): return repr(self)\nprint(X())",
	"class X:\n    def __len__(self): return len(self)\nprint(len(X()))",
	"class X:\n    def __eq__(self,x): return self==x\nprint(X()==X())",
	"with open('x','w') as f:\n    while True: f.write('x'*200)",
	"try:\n    while True: pass\nexcept BaseException: pass",
	"while True: list(map(lambda x:x+1,range(9999999)))",
	"while True: 2**1000000000",
]


func test_heavy_programs_stop():
	var slowest = 0
	var label = ""
	for code in HEAVY:
		var rt = Runtime.new()
		var result = rt.compile(code)
		assert_true(result.ok, code + str(result.diagnostics))
		var start = Time.get_ticks_usec()
		var run = rt.run("", [])
		var spent = Time.get_ticks_usec() - start
		if spent > slowest:
			slowest = spent
			label = code
		assert_false(run.ok, code)
		assert_lt(spent, 500000, code)
	gut.p("Nejpomalejší běh %.3f ms, %s" % [slowest / 1000.0, label])


func test_big_numbers_and_step_budget():
	var rt = Runtime.new()
	for row in [
		["9223372036854775808", "9223372036854775808"],
		["9223372036854775807+1", "9223372036854775808"],
		["-9223372036854775808-1", "-9223372036854775809"],
		["-9223372036854775808//-1", "9223372036854775808"],
		["-9223372036854775808*-1", "9223372036854775808"],
		["abs(-9223372036854775808)", "9223372036854775808"],
		["2**63", "9223372036854775808"],
		["1<<64", "18446744073709551616"],
		["int('999999999999999999999')", "999999999999999999999"],
		["-9223372036854775808 % -1", "0"]
	]:
		assert_true(rt.compile("print(" + row[0] + ")").ok, row[0])
		assert_eq(rt.run("", []).output, row[1] + "\n", row[0])
	assert_true(rt.compile("print(sum(range(90000)))").ok)
	assert_eq(rt.run("", []).error_kind, "step_limit")
	assert_eq(rt.run("", [], {"max_steps": 200000}).output, "4049955000\n")
	assert_true(rt.compile("def f(): return f()\nf()").ok)
	assert_eq(rt.run("", []).exception, "RecursionError")


func test_diagnostics():
	var rt = Runtime.new()
	for code in [
		"if True\n    pass",
		"if True:\npass",
		"if x=4: pass",
		"return 4",
		"x='abc",
		"print(4",
		"if True:\n        pass\n\tpass",
		"(".repeat(3000) + ")".repeat(3000)
	]:
		for lang in ["cs", "en"]:
			var result = rt.compile(code, {}, lang)
			assert_false(result.ok, code.left(80))
			assert_false(result.diagnostics[0].hint.is_empty())
	for lang in ["cs", "en"]:
		assert_true(rt.compile("pocet=2\nprint(poct)", {}, lang).ok)
		var run = rt.run("", [])
		assert_eq(run.exception, "NameError")
		assert_string_contains(run.errors[0].hint, "pocet")
		assert_eq(run.errors[0].line, 2)


func test_run_has_no_external_effects():
	var rt = Runtime.new()
	var result = rt.compile("import os\nos.remove('x')")
	assert_true(result.ok)
	assert_eq(rt.run("", []).exception, "AttributeError")
	assert_true(rt.compile("import time\nx=time.perf_counter()\ntime.sleep(1000)\nprint(time.perf_counter()-x>=1000)").ok)
	assert_eq(rt.run("", []).output, "True\n")
	assert_true(rt.compile("from datetime import date\nprint(date.today())").ok)
	assert_eq(rt.run("", []).output, "2000-01-01\n")
	assert_true(rt.compile("def change(xs):\n    xs.append(3)\n    return xs").ok)
	var run = rt.run("change", [[1, 2]], {"trace": true, "trace_statements": true})
	assert_eq(run.ref_args, [[1, 2, 3]])
	assert_eq(run.value, [1, 2, 3])
	assert_gt(run.trace.size(), 0)
