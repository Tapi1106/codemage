extends "res://tests/lang/js_case.gd"
## Novější části JavaScriptu (generátory, sliby, regulární výrazy, BigInt, datum), hluboká rekurze, limity a paměť.


## Programy, které mají skončit chybou: stejný výstup jako v Node a potom stejná chyba.
func test_programs_that_end_with_an_error() -> void:
	var checked := 0
	for file in DirAccess.get_files_at(PROGRAMS + "errors"):
		if not file.ends_with(".js"):
			continue
		var run := compiled(FileAccess.get_file_as_string(PROGRAMS + "errors/" + file)).run("main", [], {"max_steps": Base.MAX_STEPS})
		var expected := FileAccess.get_file_as_string(PROGRAMS + "errors/" + file.get_basename() + ".txt").replace("\r\n", "\n")
		assert_eq("%s!! %s\n" % [run.output, run.exception], expected, file + str(run.errors))
		assert_eq([run.ok, run.error_kind], [false, "runtime"], file)
		assert_gt(run.errors[0].line, 0)
		checked += 1
	assert_gte(checked, 7)


func test_repeated_function_declarations() -> void:
	assert_eq(output("print(f()); function f() { return 1; } function f() { return 2; }"), "2")
	assert_eq(output("function g() { return h(); function h() { return 'a'; } function h() { return 'b'; } } print(g());"), "b")
	# V bloku je to ve striktním režimu chyba i v Node.
	assert_eq(compile_error("{ function f() {} function f() {} }").code, "duplicate")
	assert_eq(compile_error("let f = 1; function f() {}").code, "duplicate")


func test_generators() -> void:
	assert_eq(output("function* g() { const x = yield 1; print('dostal', x); try { yield 2; } finally { print('úklid'); } } const i = g(); print(i.next(), i.next('a'), i.return(9), i.next());"),
		"dostal a\núklid\n{ value: 1, done: false } { value: 2, done: false } { value: 9, done: true } { value: undefined, done: true }")
	assert_eq(output("const o = { *[Symbol.iterator]() { yield* [1, 2]; yield 3; } }; print([...o], Math.max(...o)); const [a, ...b] = o; print(a, b);"), "[ 1, 2, 3 ] 3\n1 [ 2, 3 ]")
	assert_eq(output("function* n() { let i = 0; while (true) yield i++; } for (const x of n()) { if (x > 2) break; print(x); }"), "0\n1\n2")
	assert_eq(output("function* g() { try { yield 1; } catch (e) { print(e.message); yield 5; } } const i = g(); i.next(); print(i.throw(new Error('x')).value);"), "x\n5")


func test_promises_run_in_the_order_of_node() -> void:
	assert_eq(output("""print('1');
setTimeout(() => print('8'), 0);
Promise.resolve().then(() => print('4')).then(() => print('7'));
(async () => { print('2'); await null; print('5'); })();
queueMicrotask(() => print('6'));
print('3');"""), "1\n2\n3\n4\n5\n6\n7\n8")
	assert_eq(output("""const wait = (ms, v) => new Promise(r => setTimeout(r, ms, v));
(async () => {
    print(await Promise.all([wait(20, 'a'), wait(5, 'b'), 3]), await Promise.race([wait(9, 'x'), wait(3, 'y')]));
    print((await Promise.allSettled([Promise.reject(new Error('n')), 1])).map(r => r.status));
    print(await Promise.any([Promise.reject(1), wait(1, 'any')]));
    try { await Promise.reject(new RangeError('r')); } catch (e) { print(e.name); } finally { print('konec'); }
    for await (const v of [wait(2, 1), 2]) print(v);
})();"""), "[ 'a', 'b', 3 ] y\n[ 'rejected', 'fulfilled' ]\nany\nRangeError\nkonec\n1\n2")


func test_new_values() -> void:
	for item in [["String(2n ** 64n)", "18446744073709551616"], ["String(-7n / 2n)", "-3"], ["typeof 1n", "bigint"], ["10n > 9", true], ["1n == 1", true], ["Number(5n) + 1", 6],
			["'2024-03-09'.replace(/(\\d+)-(\\d+)-(\\d+)/, '$3.$2.$1')", "09.03.2024"], ["'a1b22'.match(/\\d+/g)", ["1", "22"]], ["/(?<y>\\d{4})/.exec('v roce 1989').groups.y", "1989"],
			["'ab,c;d'.split(/[,;]/)", ["ab", "c", "d"]], ["[...'x1y2'.matchAll(/[a-z](\\d)/g)].map(m => m[1])", ["1", "2"]], ["/^\\p{Lu}/u.test('Žluť')", true], ["'aBc'.replace(/b/i, m => m + m)", "aBBc"],
			["['čáp', 'cibule', 'chata', 'hrad', 'ďas', 'dub'].sort((a, b) => a.localeCompare(b, 'cs'))", ["cibule", "čáp", "ďas", "dub", "hrad", "chata"]], ["'a'.localeCompare('b')", -1],
			["(1234567.891).toLocaleString('cs-CZ')", "1\u00a0234\u00a0567,891"], ["new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(1234.5)", "$1,234.50"],
			["new Date(2024, 1, 29).toISOString()", "2024-02-29T00:00:00.000Z"], ["new Date(Date.UTC(2020, 0, 31)).getUTCDay()", 5],
			["Object.groupBy([1, 2, 3], x => x % 2 ? 'odd' : 'even')", {"odd": [1, 3], "even": [2]}], ["structuredClone({ a: [1, { b: 2 }] })", {"a": [1, {"b": 2}]}],
			["(() => { const s = Symbol('id'); return { [s]: 1 }[s] + s.description; })()", "1id"], ["new Error('a', { cause: 'b' }).cause", "b"],
			["(function () { return arguments.length; })(1, 2, 3)", 3], ["(() => { outer: for (const a of [1, 2, 3]) { for (const b of [1, 2]) { if (a * b === 4) return [a, b]; if (b === a) continue outer; } } })()", [2, 2]]]:
		assert_eq(value_of(item[0]), item[1], item[0])
	assert_true(is_nan(value_of("new Date('2024-02-32').getTime()")))
	assert_eq(output("console.table([{ a: 1, b: 'x' }]);"), "┌─────────┬───┬─────┐\n│ (index) │ a │ b   │\n├─────────┼───┼─────┤\n│ 0       │ 1 │ 'x' │\n└─────────┴───┴─────┘")
	assert_eq(output("class A { static #n = 0; static { A.#n = 5; } #x = 1; static has(o) { return #x in o; } static get n() { return A.#n; } } print(A.n, A.has(new A()), A.has({}));"), "5 true false")


# ---------------------------------------------------------------- hloubka

func test_big_integers_compare_with_text() -> void:
	assert_eq(output("console.log(10n < '0x1f', 5n == ' 5 ', 5n == 'x', '9' > 10n, 0n == '', 'İ'.toLowerCase().length);"), "true true false false true 2")


func test_deep_recursion() -> void:
	for depth in [16, 64, 128, 200, 250]:
		var run := compiled("function f(n) { return n === 0 ? 0 : 1 + f(n - 1); }\nprint(f(%d));" % depth).run("main", [])
		assert_eq([run.ok, run.output], [true, "%d\n" % depth])
		run = compiled("function f(n) { if (n === 0) return [0]; for (const x of [n]) { try { return [x].map(y => [...f(y - 1), y]).flat(); } finally { } } }\nprint(f(%d).length);" % (depth / 3)).run("main", [])
		assert_eq(run.output, "%d\n" % (depth / 3 + 1), str(run.errors))
	# Hlouběji skončí hláškou, kterou jde i zachytit, stejně jako v Node.
	var deep := runtime_error("function f(n) {\n    return f(n + 1);\n}\nf(0);")
	assert_eq([deep.error_kind, deep.exception, deep.errors[0].line], ["runtime", "RangeError", 2])
	assert_string_contains(deep.errors[0].message, "Maximum call stack size exceeded")
	assert_false(str(deep.errors[0].hint).is_empty())
	assert_eq(deep.stats.recursion_depth, Base.MAX_DEPTH)
	for code in ["function f() { f(); } f();", "[1, 2].map(function f() { return [1, 2].map(f); });", "const o = { get a() { return this.a; } }; o.a;",
			"const o = { toString() { return `${this}`; } }; String(o);", "[3, 1, 2].sort(function f() { return [2, 1].sort(f); });", "class A { constructor() { new A(); } } new A();",
			"const o = { toJSON() { return JSON.stringify(this); } }; JSON.stringify(o);", "'a'.replace(/a/, function f() { return 'a'.replace(/a/, f); });", "function* g() { yield* g(); } [...g()];"]:
		assert_eq(output("try { %s } catch (e) { print(e instanceof RangeError, e.message); }" % code, {"max_steps": Base.MAX_STEPS}), "true Maximum call stack size exceeded", code)


func test_deep_structures_and_expressions() -> void:
	assert_eq(output("let a = []; for (let i = 0; i < 800; i++) a = [a]; print(JSON.stringify(a).length, JSON.stringify(structuredClone(a)).length, a.flat(Infinity)); print(a);", {"max_steps": Base.MAX_STEPS}),
		"1602 1602 []\n[ [ [ [Array] ] ] ]")
	assert_eq(output("print(JSON.stringify(JSON.parse('['.repeat(900) + ']'.repeat(900))).length);", {"max_steps": Base.MAX_STEPS}), "1800")
	for shape in [["(", "1", ")"], ["[", "1", "]"], ["- ", "1", ""], ["(() => ", "1", ")()"], ["1 + (", "1", ")"], ["{ a: ", "1", " }.a"], ["`${", "1", "}`"], ["true ? ", "1", " : 0"], ["f(", "1", ")"]]:
		for depth in [30, 100, 190, 350, 3000]:
			var code: String = "const f = x => x; const v = " + shape[0].repeat(depth) + shape[1] + shape[2].repeat(depth) + "; print('ok');"
			if code.length() > Base.MAX_CODE:
				continue
			var runtime := Runtime.new()
			var result := runtime.compile(code)
			if result.ok:
				var run := runtime.run("main", [], {"max_steps": Base.MAX_STEPS})
				assert_eq(run.output, "ok\n", shape[0] + str(depth) + str(run.errors))
			else:
				assert_gt(depth, 30, shape[0])
				assert_string_contains(result.diagnostics[0].message, "příliš")


# ---------------------------------------------------------------- limity a paměť

func test_limits_of_new_parts() -> void:
	for item in [["function* g() { while (true) yield 1; } [...g()];", "kroků"], ["function* g() { while (true) yield 1; } for (const x of g()) ;", "kroků"],
			["const f = () => Promise.resolve().then(f); f();", "kroků"], ["setInterval(() => {}, 1);", "kroků"], ["(async () => { while (true) await null; })();", "kroků"],
			["(async () => { while (true) { try { await Promise.reject(1); } catch (e) {} } })();", "kroků"], ["let b = 2n; while (true) b *= b;", "BigInt"], ["2n ** 100000000n;", "BigInt"],
			["let k = 0; for (let i = 0; i < 2000; i++) (async () => { await null; k++; })();", "generátorů"], ["const a = [1]; for (const x of a) a.push(x);", "kroků"],
			["let s = 'x'; while (true) s = s.replace(/x/g, 'xx');", ""], ["console.table(Array.from({ length: 3000 }, (_, i) => ({ a: i })));", "Výstup"]]:
		var run := compiled(item[0]).run("main", [], {"max_steps": Base.MAX_STEPS})
		assert_false(run.ok, item[0])
		assert_eq(run.exception, "", item[0])
		assert_mentions(str(run.errors[0].message), item[1], item[0])


func test_catastrophic_regex_does_not_freeze() -> void:
	for code in ["/^(a+)+$/.test('a'.repeat(40) + 'b');", "/(x+x+)+y/.test('x'.repeat(60));", "/^(\\w+\\s?)*$/.test('slovo '.repeat(20) + '!');", "'a'.repeat(5000).match(/(a|aa)+$b/);"]:
		var start := Time.get_ticks_msec()
		var run := compiled(code).run("main", [], {"max_steps": Base.MAX_STEPS})
		assert_lt(Time.get_ticks_msec() - start, 2000, code)
		assert_false(run.ok, code)
		assert_mentions(run.errors[0].message, "", code)


func test_unfinished_work_leaves_nothing_behind() -> void:
	var codes := ["function* g() { try { yield 1; } finally { print('ne'); } } const i = g(); i.next(); const o = { i }; o.o = o;",
		"const p = new Promise(() => {}); (async () => { await p; })(); p.self = p;", "class A { #a = this; b = () => this.#a; } const a = new A(); const list = [a];",
		"const m = new Map(); const f = () => m; m.set(f, m); let t = setInterval(() => { if (m.size > 3) clearInterval(t); m.set({ m }, t); }, 1);",
		"async function* a() { yield 1; yield 2; } (async () => { for await (const x of a()) { if (x === 1) await new Promise(() => {}); } })();"]
	for code in codes:
		compiled(code).run("main", [])
	var before := Performance.get_monitor(Performance.OBJECT_COUNT)
	for i in 10:
		for code in codes:
			var runtime := Runtime.new()
			runtime.compile(code)
			var run := runtime.run("main", [])
			assert_eq([run.ok, run.output], [true, ""], code + str(run.errors))
			runtime.run("main", [], {"max_steps": 5 + i})
	assert_eq(Performance.get_monitor(Performance.OBJECT_COUNT) - before, 0.0)


func test_wrong_game_arguments_are_reported() -> void:
	var runtime := compiled("function cast(me, world) { print(me); }\nfunction onHit(hit, me) { print(me); return hit; }")
	for args in [["a", 2], [null, 2], [1, []], [{}, {}]]:
		var run := runtime.run("cast", args)
		assert_eq([run.ok, run.error_kind, run.output], [false, "runtime", ""], str(args))
		assert_string_contains(run.errors[0].message, "cast")
	assert_false(runtime.run("onHit", [{}, "x"], {"gear_hook": true}).ok)
	# Největší přesné celé číslo hra ještě vezme, další už ne.
	var healed := []
	runtime = compiled("function cast(me, world) { me.heal(Number.MAX_SAFE_INTEGER); me.heal(2 ** 53); }")
	runtime.set_host(func(api, args): healed.append([api, args[1]]))
	assert_false(runtime.run("cast", [1, 2]).ok)
	assert_eq(healed, [["Mage.heal", 9007199254740991]])
