extends GutTest
## Interpret JavaScriptu: jazyk, chyby, limity, volání hry a porovnání s výstupem skutečného Node (tests/lang/js/_node.js).

const Runtime := preload("res://scripts/systems/lang/js_runtime.gd")
const Base := preload("res://scripts/systems/lang/lang_runtime.gd")
const Profile := preload("res://scripts/systems/lang/profile_javascript.gd")
const PROGRAMS := "res://tests/lang/js/"


func compiled(code: String, flags := {}, language := "cs") -> Runtime:
	var out := Runtime.new()
	var result := out.compile(code, flags, language)
	assert_true(result.ok, "%s\n%s" % [code.left(200), result.diagnostics])
	return out


## Výstup programu bez posledního konce řádku.
func output(code: String, opts := {}) -> String:
	var run := compiled(code).run("main", [], opts)
	assert_true(run.ok, "%s\n%s" % [code.left(200), run.errors])
	return run.output.trim_suffix("\n")


## Hodnota výrazu, jak ji dostane hra.
func value_of(expression: String) -> Variant:
	var run := compiled("function f() { return %s; }" % expression).run("f", [])
	assert_true(run.ok, "%s\n%s" % [expression, run.errors])
	return run.value


func compile_error(code: String, language := "cs") -> Dictionary:
	var result := Runtime.new().compile(code, {}, language)
	assert_false(result.ok, "má skončit chybou: " + code.left(200))
	var errors: Array = result.diagnostics.filter(func(item): return item.severity == "error")
	return errors[0] if not errors.is_empty() else {"line": 0, "col": 0, "code": "", "message": "", "hint": ""}


func runtime_error(code: String, language := "cs") -> Dictionary:
	var run := compiled(code, {}, language).run("main", [])
	assert_false(run.ok, "má skončit chybou: " + code.left(200))
	return run


## Část hlášky, na které záleží; prázdná znamená, že stačí jakákoli.
func assert_mentions(text: String, part: String, label := "") -> void:
	assert_true(not text.is_empty() and (part.is_empty() or text.contains(part)), "%s: %s má zmínit %s" % [label, text, part])


func programs() -> Array:
	var out := []
	for file in DirAccess.get_files_at(PROGRAMS):
		if file.ends_with(".js") and not file.begins_with("_"):
			out.append(file.get_basename())
	return out


# ---------------------------------------------------------------- porovnání s Node

func test_programs_match_node() -> void:
	var names := programs()
	assert_gte(names.size(), 40)
	for name: String in names:
		var input := FileAccess.get_file_as_string(PROGRAMS + name + ".in") if FileAccess.file_exists(PROGRAMS + name + ".in") else ""
		var runtime := compiled(FileAccess.get_file_as_string(PROGRAMS + name + ".js"))
		var run := runtime.run("main", [], {"input": input, "max_steps": Base.MAX_STEPS})
		assert_true(run.ok, name + str(run.errors))
		assert_eq(run.output, FileAccess.get_file_as_string(PROGRAMS + name + ".txt").replace("\r\n", "\n"), name)


# ---------------------------------------------------------------- jazyk

func test_numbers_and_operators() -> void:
	for item in [["7 / 2", 3.5], ["6 / 2", 3], ["-7 % 3", -1], ["7 % -3", 1], ["2 ** 10", 1024], ["2 ** 3 ** 2", 512], ["1 / 0", INF], ["0.1 + 0.2", 0.1 + 0.2],
			["5 & 3", 1], ["5 | 3", 7], ["5 ^ 3", 6], ["~5", -6], ["1 << 31", -2147483648], ["-1 >>> 0", 4294967295], ["-9 >> 1", -5],
			["'5' * '2'", 10], ["'5' + 2", "52"], ["1 + 2 + '3'", "33"], ["+true", 1], ["null ?? 4", 4], ["0 || 5", 5], ["0 ?? 5", 0],
			["1 < 2 && 'a' < 'b'", true], ["'10' < '9'", true], ["10 < '9'", false], ["NaN === NaN", false], ["null >= 0", true], ["typeof null", "object"],
			["typeof undefined", "undefined"], ["typeof (() => 1)", "function"], ["parseInt('12px')", 12], ["parseFloat('1.5e2x')", 150], ["Number('')", 0],
			["(255).toString(16)", "ff"], ["(1.005).toFixed(2)", "1.00"], ["0x1F + 0b11 + 0o17", 49], ["1_000_000", 1000000], ["(3, 4)", 4]]:
		assert_eq(value_of(item[0]), item[1], item[0])
	assert_true(is_nan(value_of("0 / 0")))
	assert_eq(output("print(0.1 + 0.2, 1e21, 1e-7, -0, [-0], 100, 1/3, NaN, -1/0, String(-0));"),
		"0.30000000000000004 1e+21 1e-7 -0 [ -0 ] 100 0.3333333333333333 NaN -Infinity 0")


func test_equality() -> void:
	for item in [["1 == '1'", true], ["0 == ''", true], ["null == undefined", true], ["null == 0", false], ["true == 1", true], ["'a' == 'a'", true],
			["NaN == NaN", false], ["1 === '1'", false], ["null === undefined", false], ["[] === []", false], ["1 != '1'", false], ["1 !== '1'", true]]:
		assert_eq(value_of(item[0]), item[1], item[0])
	var result := Runtime.new().compile("let a = 1;\nprint(a == 1);")
	assert_true(result.ok)
	assert_eq(result.diagnostics.size(), 1)
	assert_eq([result.diagnostics[0].severity, result.diagnostics[0].line, result.diagnostics[0].col], ["warning", 2, 9])
	assert_string_contains(result.diagnostics[0].hint, "===")


func test_scopes_and_closures() -> void:
	assert_eq(output("const f = []; for (let i = 0; i < 3; i++) f.push(() => i); print(f.map(g => g()).join());"), "0,1,2")
	assert_eq(output("let x = 1; { let x = 2; print(x); } print(x);"), "2\n1")
	assert_eq(output("print(later()); function later() { return 'ok'; }"), "ok")
	assert_eq(output("function counter() { let n = 0; return () => ++n; } const a = counter(), b = counter(); a(); a(); print(a(), b());"), "3 1")
	assert_eq(output("try { print(y); } catch (e) { print(e.name); } let y = 1;"), "ReferenceError")
	assert_eq(output("const make = (a, b = a * 2, ...rest) => [a, b, rest.length]; print(make(1), make(1, 5, 6, 7));"), "[ 1, 2, 0 ] [ 1, 5, 2 ]")


func test_control_flow() -> void:
	assert_eq(output("let s = ''; for (let i = 0; ; i++) { if (i === 2) continue; if (i > 4) break; s += i; } print(s);"), "0134")
	assert_eq(output("let i = 5; do { i--; } while (i > 2); while (i > 0) i--; print(i);"), "0")
	assert_eq(output("for (const k in { b: 1, a: 2, 1: 3 }) print(k); for (const c of 'žá') print(c);"), "1\nb\na\nž\ná")
	assert_eq(output("function f(x) { switch (x) { case 1: return 'a'; case 2: case 3: return 'b'; default: return 'c'; } } print(f(1), f(2), f(3), f('1'));"), "a b b c")
	assert_eq(output("function f() { try { return 'try'; } finally { print('finally'); } } print(f());"), "finally\ntry")
	assert_eq(output("try { null.x; } catch ({ name }) { print(name); } finally { print('end'); }"), "TypeError\nend")


func test_destructuring_and_templates() -> void:
	assert_eq(output("const [a, , b = 9, ...c] = [1, 2, undefined, 4, 5]; print(a, b, c);"), "1 9 [ 4, 5 ]")
	assert_eq(output("const { a, b: { c = 3 } = {}, ...rest } = { a: 1, d: 4 }; print(a, c, rest);"), "1 3 { d: 4 }")
	assert_eq(output("let a = 1, b = 2; [a, b] = [b, a]; print(a, b);"), "2 1")
	assert_eq(output("const f = ({ x, y = 2 }, [z]) => x + y + z; print(f({ x: 1 }, [3]));"), "6")
	assert_eq(output("const n = 2; print(`a${n > 1 ? `b${n}` : ''}c\\n${[1, 2]}`);"), "ab2c\n1,2")
	assert_eq(output("const o = { a: { f() { return 7; } } }; print(o?.a?.f?.(), o.b?.c.d.e, o.a.g?.());"), "7 undefined undefined")


func test_classes() -> void:
	assert_eq(output("""
class Animal {
    #energy = 3;
    static count = 0;
    constructor(name) { this.name = name; Animal.count++; }
    get energy() { return this.#energy; }
    set energy(value) { this.#energy = Math.max(0, value); }
    speak() { return `${this.name}?`; }
}
class Owl extends Animal {
    constructor() { super('sova'); this.wings = 2; }
    speak() { return super.speak() + ' hú'; }
    static make() { return new this(); }
}
const owl = Owl.make();
owl.energy = -5;
print(owl.speak(), owl.energy, Animal.count, Owl.count);
print(owl instanceof Animal, owl instanceof Owl, [] instanceof Array, 'name' in owl);
delete owl.wings;
print(owl, owl.constructor.name);
class Failure extends Error { constructor(m) { super(m); this.name = 'Failure'; } }
try { throw new Failure('x'); } catch (e) { print(e instanceof Error, String(e)); }
"""), "sova? hú 0 1 1\ntrue true true true\nOwl { name: 'sova' } Owl\ntrue Failure: x")


func test_library() -> void:
	for item in [["[3, 1, 10, 2].sort()", [1, 10, 2, 3]], ["[3, 1, 10, 2].sort((a, b) => a - b)", [1, 2, 3, 10]], ["[1, 2, 3, 4].filter(x => x % 2).map(x => x * x)", [1, 9]],
			["[1, 2, 3].reduce((a, b) => a + b)", 6], ["[1, [2, [3]]].flat()", [1, 2, [3]]], ["[1, 2].flatMap(x => [x, x])", [1, 1, 2, 2]], ["[1, 2, 3].at(-1)", 3],
			["[1, 2, 3, 4].splice(1, 2)", [2, 3]], ["[..."+ "'ab'" + "].reverse()", ["b", "a"]], ["Array.from({ length: 3 }, (_, i) => i * 2)", [0, 2, 4]], ["new Array(3).fill(0)", [0, 0, 0]],
			["[1, 2].concat(3, [4])", [1, 2, 3, 4]], ["[5, 6].findIndex(x => x === 6)", 1], ["[1, NaN].includes(NaN)", true], ["[1, NaN].indexOf(NaN)", -1],
			["'a-b-c'.split('-')", ["a", "b", "c"]], ["'abc'.slice(-2)", "bc"], ["'5'.padStart(3, '0')", "005"], ["' x '.trim()", "x"], ["'aXbX'.replaceAll('X', '')", "ab"],
			["'ab'.repeat(2)", "abab"], ["'abc'.charCodeAt(1)", 98], ["'abc'.startsWith('ab') && 'abc'.endsWith('c')", true], ["Object.keys({ b: 1, a: 2 })", ["b", "a"]],
			["Object.entries({ a: 1 })", [["a", 1]]], ["Object.assign({ a: 1 }, { b: 2 })", {"a": 1, "b": 2}], ["JSON.stringify({ a: [1, null, 'x'], b: undefined })", '{"a":[1,null,"x"]}'],
			["JSON.parse('{\"a\": [1, true]}')", {"a": [1, true]}], ["[...new Set([1, 2, 1])].length", 2], ["new Map([['a', 1]]).get('a')", 1], ["Math.max(...[1, 5, 3])", 5], ["Math.round(-2.5)", -2],
			["Math.hypot(3, 4)", 5], ["Math.trunc(-1.5)", -1], ["Math.sign(-3)", -1], ["new Vec2(3, 4).add(new Vec2(1, 1))", Vector2(4, 5)]]:
		assert_eq(value_of(item[0]), item[1], item[0])


func test_event_queue_runs_in_order() -> void:
	assert_eq(output("setTimeout(() => print('c'), 20); setTimeout((x) => print(x), 0, 'b'); queueMicrotask(() => print('a')); const t = setTimeout(() => print('no'), 5); clearTimeout(t); print('0');"),
		"0\na\nb\nc")


func test_semicolons_can_be_left_out() -> void:
	assert_eq(output("let a = 1\nlet b = a\n+ 2\nprint(b)\nlet c = b\nc++\nprint(c)"), "3\n4")


# ---------------------------------------------------------------- chyby překladu

func test_compile_errors_point_to_the_place() -> void:
	for item in [
			["let x = 1;\nif (x = 2) { print(x); }", 2, 5, "assign_in_condition", "==="],
			["let count = 1;\nprint(cuont);", 2, 7, "unknown_name", "count"],
			["function f(a) {\n    print(a;\n}", 3, 1, "bracket", ")"],
			["function f() {\n    print(1);", 1, 14, "bracket", "}"],
			["print(1))", 1, 9, "bracket", ""],
			["\nvar x = 1;", 2, 1, "var", "let"],
			["const x = 1;\nx = 2;", 2, 1, "const", "let"],
			["const c;", 1, 7, "const", "let"],
			["let x = 1;\nlet x = 2;", 2, 5, "duplicate", ""],
			["int x = 5;", 1, 1, "syntax", "let x"],
			["def f(x)", 1, 1, "syntax", "function f"],
			["function f(int x) {}", 1, 12, "syntax", "x"],
			["print(\"abc);", 1, 7, "text", "\""],
			["print(`abc);", 1, 7, "text", "`"],
			["if x > 3 { print(1); }", 1, 4, "syntax", "if (…)"],
			["let a = 1;\nif (a > 0 and a < 3) print(a);", 2, 11, "syntax", "&&"],
			["if (true) {}\nelif (false) {}", 2, 1, "syntax", "else if"],
			["print(True);", 1, 7, "unknown_name", "true"],
			["print(len([1]));", 1, 7, "unknown_name", "length"],
			["print(Math.flor(1.5));", 1, 12, "unknown_member", "floor"],
			["let o = { a = 1 };", 1, 13, "syntax", "a:"],
			["let 5x = 1;", 1, 5, "number", ""],
			["let let = 1;", 1, 5, "name", ""],
			["print(1 +);", 1, 10, "syntax", ""],
			["else {}", 1, 1, "syntax", ""],
			["return 5;", 1, 1, "syntax", ""],
			["break;", 1, 1, "syntax", ""],
			["let a = 1 let b = 2;", 1, 11, "syntax", ""],
			["print(“ahoj”);", 1, 7, "character", "\""],
			["class A { #x = 1; }\nprint(new A().#x);", 2, 15, "private", ""],
			["print(-2 ** 2);", 1, 7, "syntax", "(-2) ** 2"],
			["/* konec", 1, 1, "comment", "*/"]]:
		var error := compile_error(item[0])
		assert_eq([error.line, error.col, error.code], [item[1], item[2], item[3]], "%s\n%s" % [item[0], error.message])
		assert_mentions(error.message + " " + error.hint, item[4], item[0])


func test_unsupported_parts_are_reported() -> void:
	for code in ["async function f() {}", "function* g() { yield 1; }", "let p = new Promise(() => 1);", "let r = /abc/g;", "outer: for (;;) { break outer; }", "print(10n);",
			"import fs from 'fs';", "let d = new Date();", "print(Symbol('a'));", "console.error('x');", "class A { static { print(1); } }", "print(f`a`);", "function f() { print(arguments); }",
			"let o = { *g() {} };", "Object.defineProperty({}, 'a', {});", "eval('1');", "print(globalThis);"]:
		var error := compile_error(code)
		assert_eq(error.code, "unsupported", code + " " + error.message)
		assert_string_contains(error.message, "neumím")
	for code in ["'a'.match('a');", "'a'.localeCompare('b');", "[1].toLocaleString();", "new Set([1]).union(new Set([2]));"]:
		var run := runtime_error(code)
		assert_string_contains(run.errors[0].message, "neumím")
		assert_eq(run.exception, "", code)


func test_warnings_keep_the_program_running() -> void:
	for item in [["function f(a) {\n    a + 1;\n}", 2, "useless"], ["let x = 1;\nx === 2;", 2, "useless"], ["if (true); { print(1); }", 1, "empty_body"],
			["function f() {\n    return\n    1;\n}", 2, "return_newline"], ["function f(a) { return a; }\nf();", 2, "argument_count"], ["let l = [1];\nprint(l.lenght);", 2, "typo"]]:
		var result := Runtime.new().compile(item[0])
		assert_true(result.ok, item[0])
		assert_true(result.diagnostics.any(func(d): return d.severity == "warning" and d.line == item[1] and d.code == item[2]), "%s\n%s" % [item[0], result.diagnostics])


func test_english_messages() -> void:
	var error := compile_error("let count = 1;\nprint(cuont);", "en")
	assert_string_contains(error.message, "unknown")
	assert_string_contains(error.hint, "Did you mean count")
	var run := runtime_error("let u;\nu.push(1);", "en")
	assert_string_contains(run.errors[0].message, "undefined")
	assert_string_contains(run.errors[0].hint, "Check that you have")


func test_broken_program_does_not_run() -> void:
	var runtime := Runtime.new()
	assert_false(runtime.compile("let = ;").ok)
	assert_eq(runtime.run("main", []).error_kind, "compile")
	assert_true(runtime.compile("function f() { return 1; }").ok)
	assert_eq(runtime.run("missing", []).error_kind, "runtime")
	assert_eq(runtime.run("f", []).value, 1)


# ---------------------------------------------------------------- chyby běhu a limity

func test_runtime_errors() -> void:
	for item in [["let n = null;\nprint(n.x);", "TypeError", 2, "x"], ["let q = 5;\n\nq();", "TypeError", 3, ""], ["let t = 'a';\nt.toUppercase();", "TypeError", 2, "toUpperCase"],
			["print([1].length());", "TypeError", 1, "length"], ["print(1);\nthrow new RangeError('moc');", "RangeError", 2, "moc"], ["class A {}\nA();", "TypeError", 2, "new"],
			["const f = Object.freeze({ a: 1 });\nf.a = 2;", "TypeError", 2, ""], ["JSON.parse('{a');", "SyntaxError", 1, ""], ["new Array(-1);", "RangeError", 1, ""],
			["for (const x of 5) print(x);", "TypeError", 1, "5"], ["class B { constructor() {} }\nclass C extends B { constructor() { if (1) this.x = 1; super(); } }\nnew C();", "ReferenceError", 2, "super"],
			["'a'.repeat(-1);", "RangeError", 1, ""], ["let o = {}; o.a = o;\nJSON.stringify(o);", "TypeError", 2, ""]]:
		var run := runtime_error(item[0])
		assert_eq([run.exception, run.errors[0].line, run.error_kind], [item[1], item[2], "runtime"], "%s\n%s" % [item[0], run.errors])
		assert_mentions(run.errors[0].message + run.errors[0].hint, item[3], item[0])
		assert_gt(run.errors[0].col, 0)


func test_limits() -> void:
	var run := runtime_error("while (true) {}")
	assert_eq([run.error_kind, run.steps], ["step_limit", 10000])
	assert_eq(compiled("for (;;);").run("main", [], {"max_steps": 500}).steps, 500)
	run = runtime_error("function f() {\n    return f();\n}\nf();")
	assert_eq([run.error_kind, run.errors[0].line], ["runtime", 2])
	assert_eq(run.stats.recursion_depth, 32)
	# Meze hry nejdou zachytit přes catch.
	for code in ["while (true) { try { f(); } catch (e) {} function f() { f(); } }", "try { while (true) {} } catch (e) { print('ne'); }", "let t = 'a'; while (true) t += t;",
			"let l = [1]; while (true) l = l.concat(l);", "while (true) print('dlouhý text na výstup');", "new Array(1e9).fill(0);", "'a'.repeat(1e8);", "'a'.padEnd(1e9);",
			"let l = []; l[1e7] = 1; l.map(x => x);", "Array.from({ length: 1e9 });", "queueMicrotask(function f() { queueMicrotask(f); });", "setTimeout(function f() { setTimeout(f, 1); });",
			"let o = {}; for (let i = 0; ; i++) o['k' + i] = i;", "[1, 2].map(function f() { return [1, 2].map(f); });", "const o = { get a() { return this.a; } }; o.a;",
			"const o = { toString() { return `${this}`; } }; String(o);", "[3, 1, 2].sort(function f() { return [2, 1].sort(f); });"]:
		run = compiled(code).run("main", [], {"max_steps": Base.MAX_STEPS})
		assert_false(run.ok, code)
		assert_eq(run.exception, "", code)
		assert_false(run.output.contains("ne\n"), code)
		assert_lte(run.output.length(), Base.MAX_OUTPUT)


func test_extreme_programs() -> void:
	for code in ["(".repeat(3000) + "1" + ")".repeat(3000), "[".repeat(3000), "{".repeat(3000), "-".repeat(3000) + "1", "!".repeat(5000) + "1", "let x = " + "1+".repeat(5000) + "1;",
			"let x = " + "`${".repeat(500) + "1" + "}`".repeat(500), "if (1) ".repeat(2000) + ";", "a" + ".b".repeat(5000), "x => ".repeat(2000) + "1", "let x = a" + " ? 1 : a".repeat(2000) + ";",
			"let f = " + "function() { return ".repeat(500) + "1" + "}".repeat(500), "f" + "()".repeat(4000), "let [" + "[".repeat(1000) + "a" + "]".repeat(1000) + "] = 1;", "class A { a = " .repeat(300), "9".repeat(15000),
			"let x = 1" + "0".repeat(400) + ";", "\\u", "\"\\u{ffffffff}\"", "\"\\", "`${", "#", "#a", ".", "...", "=>", "?.", "`", "/", "/*", "0x", "1e", "1e+", "1__0", "\u0000", "a\u2028b", "😀", "let 😀 = 1", ""]:
		var runtime := Runtime.new()
		var result := runtime.compile(code)
		if result.ok:
			runtime.run("main", [], {"max_steps": 2000})
		else:
			assert_gt(result.diagnostics.size(), 0)
			assert_gt(result.diagnostics[0].line, 0)
			assert_gt(result.diagnostics[0].col, 0)
	assert_false(Runtime.new().compile("(".repeat(3000) + "1" + ")".repeat(3000)).ok)
	assert_false(Runtime.new().compile("a".repeat(Base.MAX_CODE + 1)).ok)


func test_strange_values_do_not_break() -> void:
	assert_eq(output("const a = [1]; a.push(a); print(a); const o = { a }; o.self = o; print(o); print(String(a));"),
		"<ref *1> [ 1, [Circular *1] ]\n<ref *2> { a: <ref *1> [ 1, [Circular *1] ], self: [Circular *2] }\n1,")
	assert_eq(output("print(2 ** 53 + 1, 1e308 * 10, 5 % 0, 1 << 40, 1e300 | 0, (-1) ** 0.5, Number.MAX_SAFE_INTEGER, Number('1e1000'));"),
		"9007199254740992 Infinity NaN 256 0 NaN 9007199254740991 Infinity")
	assert_eq(output("const a = []; a[3] = 1; print(a, a.length); a.length = 1; print(a, a[-1], a[99], a[1.5]);"), "[ <3 empty items>, 1 ] 4\n[ <1 empty item> ] undefined undefined undefined")
	var run := compiled("function f() { const o = {}; o.o = o; return o; }").run("f", [])
	assert_false(run.ok)
	assert_eq(run.error_kind, "runtime")
	run = compiled("function f() { let a = [1]; for (let i = 0; i < 30; i++) a = [a, a]; return a; }").run("f", [])
	assert_false(run.ok)


func test_randomly_damaged_programs() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 268
	var sources := programs().map(func(name): return FileAccess.get_file_as_string(PROGRAMS + name + ".js"))
	sources.append(Profile.DATA.help)
	var pieces := ["(", ")", "{", "}", "[", "]", ";", ",", ".", "...", "?.", "=>", "=", "==", "===", "+", "-", "**", "/", "`", "${", "'", "\"", "#", "\\", "\n", " ", "0", "1e", "a", "this", "new", "class",
		"super", "return", "function", "let", "const", "of", "in", "delete", "typeof", "null", "undefined", "get ", "static ", "async ", "🦉", "case", "default:", "x", "..", "&&=", ">>>", "//", "/*"]
	var word := RegEx.create_from_string("[\\w$]+|[^\\w\\s]")
	var ran := 0
	for i in 600:
		var code: String = sources[rng.randi() % sources.size()]
		if i % 2 == 0:
			for change in rng.randi_range(1, 4):
				var at := rng.randi_range(0, code.length())
				code = code.left(at) + pieces[rng.randi() % pieces.size()] + code.substr(at + rng.randi_range(0, 3))
		else:  # slovo nebo znaménko vyměněné za jiné z téhož programu se častěji přeloží a rozbije až běh
			var words := word.search_all(code)
			var target: RegExMatch = words[rng.randi() % words.size()]
			code = code.left(target.get_start()) + words[rng.randi() % words.size()].get_string() + code.substr(target.get_end())
		var runtime := Runtime.new()
		var result := runtime.compile(code)
		if result.ok:
			ran += 1
			var run := runtime.run("main", [], {"max_steps": 3000, "input": "1\nx"})
			assert_true(run.ok or not run.errors[0].message.is_empty(), code)
		elif result.diagnostics.is_empty():
			fail_test("bez hlášky: " + code)
	assert_between(ran, 40, 560, "část programů se má přeložit a část ne")


# ---------------------------------------------------------------- vstup, výstup, převod hodnot

func test_input_and_output() -> void:
	var calls := []
	var runtime := compiled("let n = Number(readline());\nprint(n * 2, 'x');\nconsole.log(readline(), readline(), [readline()]);\nconsole.log();\nconsole.log('%s=%d', 'a', 5);")
	runtime.set_host(func(api, args): calls.append([api, args]))
	var run := runtime.run("main", [], {"input": "21\r\n\r\nend"})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.output, "42 x\n end [ null ]\n\na=5\n")
	assert_eq(calls, [["print", ["42 x"]], ["print", [" end [ null ]"]], ["print", [""]], ["print", ["a=5"]]])


func test_values_from_and_to_the_game() -> void:
	var runtime := compiled("function same(x) { return x; }\nfunction kind(x) { return typeof x; }\nfunction change(list, o, n) { list.push(4); o.a++; n++; return n / 2; }\nfunction nothing() {}")
	for value in [0, 5, -3, 2.5, true, "žluť", "", null, [], [1, [2, "a"]], {"a": 1, "b": [true]}, Vector2(1.5, -2)]:
		var back: Variant = runtime.run("same", [value]).value
		assert_eq(typeof(back), typeof(value), str(value))
		assert_eq(back, value)
	assert_eq(typeof(runtime.run("same", [4.0]).value), TYPE_INT)
	assert_eq(runtime.run("same", [&"jméno"]).value, "jméno")
	assert_eq(runtime.run("same", [PackedInt32Array([1, 2])]).value, [1, 2])
	assert_eq(runtime.run("kind", [3]).value, "number")
	var original := [1, 2]
	var run := runtime.run("change", [original, {"a": 1}, 6])
	assert_eq(run.value, 3.5)
	assert_eq(run.return_value, 3.5)
	assert_eq(run.ref_args, [[1, 2, 4], {"a": 2}, 6])
	assert_eq(original, [1, 2])
	run = runtime.run("nothing", [])
	assert_true(run.ok)
	assert_null(run.value)
	assert_eq(value_of("new Map([['a', 1], [2, [3]]])"), {"a": 1, 2: [3]})
	assert_eq(value_of("new Set([1, 'b'])"), [1, "b"])
	assert_eq(value_of("[undefined, null, () => 1]"), [null, null, null])


func test_statistics() -> void:
	var runtime := compiled("""function cast(me, world) {
    for (let i = 0; i < 3; i++) {
        for (const n of [1, 2]) me.heal(n);
    }
    [1, 2].forEach(() => me.heal(1));
    for (let i = 0; i < 9; i++) world.time();
    down(3);
    function down(n) { if (n === 0) return; me.heal(n); down(n - 1); }
}""")
	runtime.set_host(func(_api, _args): return 0)
	var run := runtime.run("cast", [1, 2])
	assert_true(run.ok, str(run.errors))
	assert_eq(run.stats.actions, 6 + 2 + 3)
	assert_eq(run.stats.recursion_depth, 4)
	assert_eq(run.stats.recursive_actions, 2)
	assert_true(run.stats.nested_loops)
	assert_gte(run.stats.loop_iterations, 9)
	runtime = compiled("function cast(me, world) { let i = 0; while (i < 4) { me.heal(1); i++; } }")
	runtime.set_host(func(_api, _args): return null)
	run = runtime.run("cast", [1, 2])
	assert_eq([run.stats.actions, run.stats.loop_iterations, run.stats.nested_loops, run.stats.recursion_depth], [4, 4, false, 1])


func test_statement_count() -> void:
	var runtime := compiled("""// poznámka
let total = 0;
function add(n) {
    if (n > 0) {
        total += n;
    }
    return total;
}
add(1);""")
	assert_eq(runtime.count_statements("add"), 3)
	assert_eq(runtime.count_statements(), 5)
	assert_eq(runtime.count_statements("missing"), 5)
	assert_true(runtime.has_function("add"))
	assert_false(runtime.has_function("total"))


func test_trace() -> void:
	var code := "let a = 1;\na = a + 1;\nfunction f(n) {\n    const t = 'x' + n;\n    return t;\n}\nf([a]);"
	var run := compiled(code).run("main", [], {"trace": true, "trace_statements": true})
	assert_true(run.ok)
	var variables: Array = run.trace.filter(func(item): return item.has("name"))
	assert_true(variables.any(func(t): return t.name == "a" and t.value == "1" and t.declaration and t.line == 1), str(variables))
	assert_true(variables.any(func(t): return t.name == "a" and t.value == "2" and not t.declaration and t.line == 2))
	assert_true(variables.any(func(t): return t.name == "t" and t.function == "f" and t.line == 4))
	assert_eq(run.trace.filter(func(item): return item.get("statement", false)).map(func(item): return item.line).slice(0, 2), [1, 2])
	assert_eq(compiled(code).run("main", []).trace, [])
	assert_lte(compiled("for (let i = 0; i < 500; i++) { let x = i; }").run("main", [], {"trace": true, "max_trace": 50}).trace.size(), 50)


# ---------------------------------------------------------------- hra

func test_spell_calls_the_game() -> void:
	var calls := []
	var runtime := compiled("""function cast(me, world) {
    const enemy = world.nearestEnemy();
    if (enemy === null || enemy.isBoss()) return;
    const direction = enemy.pos().sub(me.pos());
    me.shoot(Element.FIRE, direction, 5);
    me.shoot(Element.ICE, me.facing(), 2.5, 12);
    print(world.enemies().length, world.enemies()[0] === enemy, enemy.hp(), direction, enemy.weakness() === Element.ICE);
    me.dash({ x: 1, y: 0 });
    wait(0.25);
    print(world.distance(me.pos(), enemy.pos()), rand(3, 3), level());
}""")
	runtime.set_host(func(api, args):
		calls.append([api, args])
		return {"World.nearestEnemy": 7, "World.enemies": [7, 8], "Enemy.isBoss": false, "Enemy.pos": Vector2(3, 4), "Mage.pos": Vector2.ZERO, "Mage.facing": Vector2.RIGHT,
			"Enemy.hp": 20, "Enemy.weakness": 2, "level": 4}.get(api))
	var run := runtime.run("cast", [3, 5])
	assert_true(run.ok, str(run.errors))
	assert_has(calls, ["Mage.shoot", [3, 1, Vector2(3, 4), 5]])
	assert_has(calls, ["Mage.shoot", [3, 2, Vector2.RIGHT, 2.5, 12]])
	assert_has(calls, ["Mage.dash", [3, Vector2.RIGHT]])
	assert_has(calls, ["Enemy.pos", [7]])
	assert_has(calls, ["wait", [0.25]])
	assert_eq(run.stats.actions, 3)
	assert_eq(run.output, "2 true 20 Vec2 { x: 3, y: 4 } true\n5 3 4\n")


func test_no_enemy_is_null() -> void:
	var runtime := compiled("function cast(me, world) { const e = world.nearestEnemy(); print(e, e === null, e?.hp()); print(e.hp()); }")
	runtime.set_host(func(_api, _args): return 0)
	var run := runtime.run("cast", [1, 2])
	assert_eq(run.output, "null true undefined\n")
	assert_eq(run.exception, "TypeError")


func test_game_call_mistakes() -> void:
	for item in [["if (me.hp > 5) me.heal(1);", "()"], ["me.heal('a');", ""], ["me.heal();", ""], ["me.shoot(1);", ""], ["me.shoot('FIRE', me.facing(), 5);", ""], ["me.shoot(Element.FIER, me.facing(), 5);", ""],
			["me.dash(5);", ""], ["me.haal(5);", "heal"], ["me.dash(me.facing);", "()"], ["world.shoot(1);", ""], ["wait(NaN);", ""], ["me.heal(1 / 0);", ""], ["rand(5, 1);", ""], ["const heal = me.heal; heal(5);", ""]]:
		var calls := []
		var runtime := Runtime.new()
		var result := runtime.compile("function cast(me, world) {\n    %s\n}" % item[0])
		var error: Dictionary = result.diagnostics[0] if not result.ok else {}
		if result.ok:
			runtime.set_host(func(api, _args):
				calls.append(api)
				return Vector2.RIGHT if api == "Mage.facing" else 0)
			var run := runtime.run("cast", [1, 2])
			assert_false(run.ok, item[0])
			error = run.errors[0] if not run.ok else {}
		assert_eq(error.get("line"), 2, item[0] + str(error))
		assert_mentions(str(error.get("message")) + str(error.get("hint")), item[1], item[0])
		assert_false(calls.has("Mage.heal") or calls.has("Mage.shoot") or calls.has("Mage.dash"), item[0])


func test_locked_api() -> void:
	var code := "function cast(me, world) {\n    me.heal(1);\n}"
	var runtime := Runtime.new()
	var called := []
	var ok: bool = runtime.compile(code, {"api": ["Mage.shoot"]}).ok
	runtime.set_host(func(api, _args): called.append(api))
	assert_false(ok and runtime.run("cast", [1, 2]).ok)
	assert_eq(called, [])
	runtime = compiled(code, {"api": ["Mage.heal"]})
	runtime.set_host(func(api, _args): called.append(api))
	assert_true(runtime.run("cast", [1, 2]).ok)
	assert_eq(called, ["Mage.heal"])


func test_host_error_stops_the_spell() -> void:
	var runtime := compiled("function cast(me, world) {\n    try { me.heal(1); } catch (e) { print('ne'); }\n    print('dál');\n}")
	runtime.set_host(func(api, _args): return {"_error": "Málo many"} if api == "Mage.heal" else null)
	var run := runtime.run("cast", [1, 2])
	assert_false(run.ok)
	assert_eq([run.errors[0].message, run.errors[0].line, run.output], ["Málo many", 2, ""])


func test_build_and_profile_samples() -> void:
	assert_eq(compiled(Profile.DATA.build).run("build", []).value, {"hp": 0, "speed": 0, "magic": 0, "mana": 0, "regen": 0})
	assert_eq(compiled("const build = () => ({ hp: 2 });").run("build", []).value, {"hp": 2})
	assert_false(compiled("const build = 5;").has_function("build"))
	for key in ["starter", "empty_spell", "help", "smithy", "practice_mana", "practice_beacons"]:
		var code: String = Profile.DATA[key]
		assert_eq(Runtime.new().compile(code).ok, key != "help", key)  # nápověda ukazuje i kus kódu mimo kouzlo
	var calls := []
	var runtime := compiled(Profile.DATA.starter)
	runtime.set_host(func(api, args):
		calls.append([api, args])
		return Vector2.UP)
	assert_true(runtime.run("cast", [1, 2]).ok)
	assert_has(calls, ["Mage.shoot", [1, 1, Vector2.UP, 5]])


func test_gear_hooks() -> void:
	var opts := {"gear_hook": true}
	var hooks: Dictionary = Profile.DATA.hooks
	assert_eq(compiled(hooks.armor.sample).run("onHit", [{"amount": 9, "element": 1}, 5], opts).value, {"amount": 7, "element": 1})
	assert_eq(compiled(hooks.helmet.sample).run("onSpellIncoming", [{"damage": 4}, 5], opts).value.damage, 2)
	assert_eq(compiled(hooks.gloves.sample).run("onCast", [{"damage": 2, "element": 3}, 5], opts).value, {"damage": 3, "element": 3})
	var calls := []
	var host := func(api, args):
		calls.append([api, args])
		return 12
	for item in [["boots", "onDash", [5]], ["amulet", "onTick", [5, 0.5]], ["ring", "onEvent", [Equipment.RingEvent.LOW_HP, 5]]]:
		var runtime := compiled(hooks[item[0]].sample)
		runtime.set_host(host)
		assert_true(runtime.run(item[1], item[2], opts).ok, item[1])
	assert_eq(calls, [["Mage.shield", [5, 3, 0.5]], ["Mage.hp", [5]], ["print", ["12"]], ["Mage.heal", [5, 2]]])
	for slot in hooks:
		assert_true(compiled(hooks[slot].empty).has_function(hooks[slot].signature.get_slice(" ", 1).get_slice("(", 0)), slot)


func test_familiar() -> void:
	var runtime := compiled("""let runs = 0;
function cast(me, world) { world.summon(); }
function update(owl, world, state) {
    runs++;
    state.n = (state.n ?? 0) + 1;
    state.log = [...(state.log ?? []), state.n];
    state.next ??= () => state.n * 10;
    const enemy = world.nearestEnemy();
    if (enemy !== null) owl.shoot(Element.ICE, enemy.pos().sub(owl.pos()), 2);
}
function onFinish(state) { print(state.n, state.log, state.next(), runs); }""")
	var calls := []
	var host := func(api, args):
		calls.append([api, args])
		return {"World.nearestEnemy": 4, "Enemy.pos": Vector2(2, 0), "Familiar.pos": Vector2(1, 0)}.get(api)
	runtime.set_host(host)
	assert_false(runtime.run("cast", [1, 2]).has("familiar"))
	var run := runtime.run("cast", [1, 2], {"keep_familiar": true})
	assert_true(run.has("familiar"), str(run.errors))
	if not run.has("familiar"):
		return
	runtime.compile("")
	for i in 3:
		var step: Dictionary = run.familiar.familiar_step(host, false)
		assert_true(step.ok, str(step.errors))
	assert_has(calls, ["Familiar.shoot", [2, Vector2(1, 0), 2]])
	assert_true(run.familiar.familiar_step(host, true).ok)
	assert_has(calls, ["print", ["3 [ 1, 2, 3 ] 30 0"]])


func test_summon_needs_update() -> void:
	for code in ["function cast(me, world) { world.summon(); }", "function cast(me, world) { world.summon(); }\nfunction update(owl) {}",
			"function cast(me, world) { world.summon(); world.summon(); }\nfunction update(owl, world, state) {}"]:
		var runtime := compiled(code)
		runtime.set_host(func(_api, _args): return null)
		var run := runtime.run("cast", [1, 2], {"keep_familiar": true})
		assert_false(run.ok, code)
		assert_false(run.has("familiar"))


# ---------------------------------------------------------------- opakování a rychlost

func test_runs_are_independent() -> void:
	var runtime := compiled("let n = 0;\nconst seen = [];\nfunction f() { n++; seen.push(n); return [n, seen.length, rand(1, 1000)]; }")
	var first: Array = runtime.run("f", [], {"seed": 5}).value
	assert_eq(first.slice(0, 2), [1, 1])
	assert_eq(runtime.run("f", [], {"seed": 5}).value, first)
	assert_eq(runtime_error("Math.PI = 3;").exception, "TypeError")
	assert_eq(output("print(Math.PI);"), "3.141592653589793")


func test_memory_is_released() -> void:
	var code := """class Node { constructor(v) { this.v = v; this.self = this; this.f = () => this; } }
const list = []; for (let i = 0; i < 20; i++) { const n = new Node(i); n.all = list; list.push(n); }
const m = new Map(); m.set(m, list); setTimeout(() => print(m.size), 1);"""
	for i in 3:
		compiled(code).run("main", [])
	var before := Performance.get_monitor(Performance.OBJECT_COUNT)
	for i in 20:
		var runtime := Runtime.new()
		runtime.compile(code)
		assert_true(runtime.run("main", []).ok)
		runtime.run("main", [], {"max_steps": 100 + i})
	assert_lt(Performance.get_monitor(Performance.OBJECT_COUNT) - before, 100.0)


func test_ten_thousand_steps_are_fast() -> void:
	var runtime := compiled("let s = 0;\nwhile (true) {\n    for (let i = 0; i < 100; i++) { s += i % 7; if (s > 1000) s = 0; }\n}")
	runtime.run("main", [])
	var start := Time.get_ticks_usec()
	var run := runtime.run("main", [])
	var spent := (Time.get_ticks_usec() - start) / 1000.0
	assert_eq(run.error_kind, "step_limit")
	gut.p("10 000 kroků JavaScriptu: %.1f ms" % spent)
	assert_lt(spent, 500.0)
