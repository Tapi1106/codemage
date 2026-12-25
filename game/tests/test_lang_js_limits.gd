extends "res://tests/lang/js_case.gd"
## Žádný program nesmí hru zdržet, zaplnit paměť ani projít s chybou v zápisu.

## Na vývojovém počítači se každý program zastaví do půl sekundy. Rezerva je pro pomalé a vytížené stroje.
const TIME_LIMIT := 4000

## Každý program v nekonečném cyklu opakuje jednu drahou operaci knihovny nad největší hodnotou, jakou smí mít.
const HEAVY := [
	# texty
	"Object.values('x'.repeat(65536))", "const a = '😀'.repeat(32000); for (;;) a.slice();", "for (;;) '😀'.repeat(10000).split('', 1);",
	"const a = '😀'.repeat(9000); for (;;) for (const c of a) ;", "const a = 'x'.repeat(65000); for (;;) a.replaceAll('x', 'y');",
	"const a = 'x'.repeat(65000) + 'a', b = 'x'.repeat(65000) + 'b'; for (;;) a < b;", "const a = 'č'.repeat(19000); for (;;) a < a + 'x';",
	"const a = '\"'.repeat(30000); for (;;) JSON.stringify(a);", "const a = 'č'.repeat(19000); for (;;) a.localeCompare(a + 'x', 'cs');",
	"const a = 'x'.repeat(65000); for (;;) encodeURIComponent(a);", "const a = '\\n'.repeat(65000); for (;;) a.trim();", "const a = '9'.repeat(65000) + 'q'; for (;;) Number(a);",
	# pole
	"Array(18000).fill('x'.repeat(65000)).sort();", "const a = Array(20000); for (;;) a.join('');", "const a = Array(20000); for (;;) Object.keys(a);",
	"const a = Array(20000); for (;;) a.reduce((x, y) => x, 0);", "const a = Array(20000); for (;;) a.copyWithin(0, 0);", "const a = []; for (;;) { a.length = 20000; a.length = 0; }",
	"const a = []; for (;;) { a[19999] = 1; a.length = 0; }", "const a = Array(20000).fill(1e-300 / 3); for (;;) a.join();", "const a = Array(20000).fill(1e-300 / 3); for (;;) a.toLocaleString();",
	"const a = Array(100).fill(1 / 3); for (;;) `${a}`;", "const a = Array(20000).fill([]); for (;;) Math.max(...a);", "const a = Array(100).fill(Array(100).fill(1)); for (;;) a.flat();",
	"const a = Array(20000).fill('x'.repeat(65000)); for (;;) new Set(a);", "const a = Array(20000).fill('x'.repeat(65000)); for (;;) Object.groupBy(a, x => x);",
	"for (;;) Array(20000);", "const a = []; for (;;) a.push(Array(20000));", "const a = Array(20000).fill(1); for (;;) structuredClone(a);",
	# objekty a řetěz předků
	"const k = 'x'.repeat(65000), o = { [k]: 1 }; for (;;) ({ ...o });", "let o = {}; for (let i = 0; i < 900; i++) o = Object.create(o); for (;;) o.nic;",
	"let o = {}; for (let i = 0; i < 900; i++) o = Object.create(o); for (;;) for (const k in o) ;", "let o = {}; for (let i = 0; i < 900; i++) o = Object.create(o); for (;;) ({}).isPrototypeOf(o);",
	"const o = {}; for (let i = 0; i < 1500; i++) o['k' + i] = i; for (;;) Object.entries(o);",
	# regulární výrazy
	"const p = 'a'.repeat(5000); for (;;) new RegExp(p);", "for (let i = 0; ; i++) new RegExp('a'.repeat(4000) + i);", "const a = 'x'.repeat(65000); for (;;) /.*y/.test(a);",
	"const a = 'x'.repeat(65000); for (;;) /(.)*b/g.test(a);", "const a = 'x'.repeat(65000); for (;;) /\\w+$/i.test(a);", "const a = 'x'.repeat(20000); for (;;) a.replace(/x/g, '$&$&');",
	"const a = 'ab'.repeat(9000); for (;;) a.split(/(b)/);", "for (;;) try { /(a+)+b/.test('a'.repeat(60)); } catch (e) {}",
	# čísla
	"for (;;) 1n << 20000n;", "const a = 9n ** 7000n; for (;;) a.toString(2);", "const a = 9n ** 7000n; for (;;) a.toLocaleString();", "let a = 3n; for (;;) a = a * a % (9n ** 6000n);",
	"for (;;) String(1e-300 / 3);", "for (;;) (1e-300 / 3).toExponential();", "for (;;) parseFloat('2.2250738585072011e-308');", "for (;;) BigInt('9'.repeat(6000));",
	"for (;;) 0n < '0x' + 'f'.repeat(4000);", "0n < '0x' + 'f'.repeat(60000);", "0n == ' '.repeat(300) + '0x' + 'f'.repeat(20000);", "const a = '9'.repeat(60000); for (;;) 0n < a;",
	# chyby zachytávané v cyklu
	"const a = Array(100).fill('a\\n'.repeat(300)); for (;;) try { Object.fromEntries(a); } catch (e) {}", "for (;;) try { new Date(0).intersection(1); } catch (e) {}",
	"for (;;) try { ({}).hasOwnPropertx(1); } catch (e) {}", "for (;;) try { null.x; } catch (e) { e.stack; }", "for (;;) try { throw new Error('x'.repeat(65000)); } catch (e) {}",
	"const f = n => { try { f(n + 1); } finally { f(n + 1); } }; f(0);",
	# výpis, sliby a časovače
	"const o = Array.from({ length: 100 }, (_, i) => ({ i, b: 'x'.repeat(200) })); for (;;) console.log(o);", "const o = Array.from({ length: 100 }, (_, i) => ({ i })); for (;;) console.table(o);",
	"for (;;) Promise.resolve(1).then(() => 0);", "for (;;) setTimeout(() => 0, 0);", "const f = () => setTimeout(f, 0); f();",
	"for (;;) new Date(0).toLocaleString('cs', { dateStyle: 'full', timeStyle: 'full' });", "for (;;) (1234567.891).toLocaleString('cs-CZ');",
]


func test_heavy_programs_do_not_freeze() -> void:
	var slowest := [0, ""]
	for code: String in HEAVY:
		var runtime := compiled(code)
		var start := Time.get_ticks_msec()
		runtime.run("main", [])
		var spent := Time.get_ticks_msec() - start
		assert_lt(spent, TIME_LIMIT, code)
		if spent > slowest[0]:
			slowest = [spent, code]
	gut.p("Nejpomalejší program: %d ms, %s" % slowest)


## Hledání podobných jmen pro radu něco stojí a chybných jmen může být program plný.
func test_heavy_compilation_does_not_freeze() -> void:
	var names := "".join(range(1500).map(func(i): return "jmeno%d;" % i))
	for code: String in [names, "Math.abc;".repeat(1700), "(".repeat(8000), "[".repeat(190) + "a" + "]".repeat(190) + "=[];", "`${".repeat(150) + "1" + "}`".repeat(150), "/" + "(a|".repeat(3000) + "/;",
			"function f(a=1){".repeat(300) + "}".repeat(300), "a=>".repeat(3000) + "1", "let a=1;" + "a+".repeat(7000) + "a", "class A{" + "x=1;".repeat(3500) + "}"]:
		var start := Time.get_ticks_msec()
		Runtime.new().compile(code, {}, "cs")
		assert_lt(Time.get_ticks_msec() - start, TIME_LIMIT, code.left(60))


## Hodnoty zahozené v cyklu se uvolní až po běhu, takže je musí včas zastavit kroky.
func test_memory_stays_small() -> void:
	if OS.get_static_memory_usage() == 0:
		pending("Tahle verze Godotu paměť neměří.")
		return
	for code: String in ["Array(20000);", "const a = []; a.length = 20000;", "'x'.repeat(65000);", "s + i;", "new RegExp('x'.repeat(4000) + i);", "[...s.slice(0, 15000)];", "s.slice(0, 15000).split('');"]:
		var peak := [0]
		var runtime := compiled("function cast(me, world) { const s = 'x'.repeat(30000); me.mana(); for (let i = 0; ; i++) { %s me.mana(); } }" % code)
		runtime.set_host(func(_api, _args):
			peak[0] = maxi(peak[0], OS.get_static_memory_usage())
			return 1.0)
		var before := OS.get_static_memory_usage()
		runtime.run("cast", [1, 2])
		assert_between(peak[0] - before, 1, 100_000_000, code)
		assert_lt(OS.get_static_memory_usage() - before, 5_000_000, "po běhu: " + code)
		gut.p("%s nejvýš %.1f MB" % [code, (peak[0] - before) / 1e6])


## Přeložené výrazy zůstávají v paměti mezi běhy, ale jen omezený počet.
func test_pattern_cache_is_bounded() -> void:
	var runtime := compiled("function f(i) { return new RegExp('ab' + i).test('ab' + i); }")
	for i in 450:
		assert_true(runtime.run("f", [i]).value)
	assert_lte(runtime._patterns.size(), runtime.Builtins.Regex.MAX_KEPT)


# ---------------------------------------------------------------- pomocník

func _steps_of_familiar(update: String, count := 12) -> Array:
	var runtime := compiled("function cast(me, world) { world.summon(); }\nfunction update(owl, world, state) { %s }" % update)
	var calls := []
	var host := func(api, _args):
		calls.append(api)
		return Vector2(1, 0) if api == "Familiar.pos" else null
	runtime.set_host(host)
	var run := runtime.run("cast", [1, 2], {"keep_familiar": true})
	calls.clear()
	var held := 0
	for i in count:
		var step: Dictionary = run.familiar.familiar_step(host, false)
		assert_true(step.ok, "%s\n%s" % [update, step.errors])
		if i == 1:
			held = run.familiar._heap.size()
	assert_lte(run.familiar._heap.size(), held, "paměť pomocníka roste: " + update)
	return calls


## Stav zůstává v interpretu, takže smí držet i iterátor nebo sám sebe a nic z něj se samo nečte.
func test_familiar_state_can_hold_anything() -> void:
	for update in ["state.i = [1].values();", "state.i = new Map([[1, 2]]).entries(); state.i.next();", "state.self = state;", "state.i = 'ab'[Symbol.iterator](); delete state.i;",
			"state.p = Promise.resolve(state); state.d = new Date(0); state.f = () => state;", "state.i = [1, 2].values().map(x => x);"]:
		assert_eq(_steps_of_familiar(update), [], update)
	assert_eq(_steps_of_familiar("state.a = { get x() { owl.shoot(Element.FIRE, owl.pos(), 1); return 1; } };"), [])
	assert_eq(_steps_of_familiar("Object.defineProperty(state, 'p', { enumerable: true, configurable: true, get() { throw new Error('nečteno'); } });"), [])


func test_arguments_do_not_call_getters() -> void:
	var run := compiled("function f(a) { Object.defineProperty(a, 'p', { enumerable: true, get() { throw new Error('nečteno'); } }); a.push(3); return a.length; }").run("f", [[1, 2]])
	assert_eq([run.ok, run.value], [true, 3], str(run.errors))


# ---------------------------------------------------------------- zápis, který JavaScript nezná

func test_wrong_programs_do_not_compile() -> void:
	for item in [["for (let a, b of []) {}", 13], ["for (var i = 0, b in {}) {}", 17], ["function f(a = 2) { 'use strict'; return a; }", 21], ["const f = ({ a }) => { \"use strict\"; };", 24],
			["const o = { __proto__: null, '__proto__': null };", 30], ["class C { static prototype = 3 }", 18], ["class C { static prototype() {} }", 18], ["class C { constructor = 1 }", 11],
			["class C { 'constructor' = 1 }", 11], ["class C { async constructor() {} }", 17], ["class C { *constructor() {} }", 12], ["class C { get constructor() { return 1; } }", 15],
			["class C { #constructor() {} }", 11], ["/a/uv;", 1], ["/[&&]/v;", 1], ["/[a--b]/v;", 1], ["const o = {}; new o?.f();", 20], ["function f(a = 1) { let a; }", 25],
			["function f(a = 1) { let b; var b; }", 32], ["const f = (a, ...b) => { class b {} };", 32], ["const a = '\\u{E800}';", 0], ["`\\uE0F0`;", 0]]:
		var error := compile_error(item[0])
		assert_true(not error.message.is_empty() and error.line == 1 and (item[1] == 0 or error.col == item[1]), "%s: %s" % [item[0], error])
	for code in ["const o = { __proto__: null, ['__proto__']: null, __proto__() {} };", "class C { prototype = 3; static constructor() {} ['constructor']() {} }", "/[a-z&\\-\\&]/v;",
			"function f(a = 1) { { let a; } var a; }", "function f(a) { 'use strict'; }", "if (1) /a/.test('a');", "const o = { if() { return 8; } }; o.if() / 2 / 1;"]:
		assert_true(compiled(code).run("main", []).ok, code)
