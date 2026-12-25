extends "res://scripts/systems/lang/typed_nodes.gd"
## Přeložené příkazy a vzory. exec(rt, f) vrátí, jak příkaz skončil.

enum {NORMAL, BREAK, CONTINUE, RETURN, FAIL, GIVE, PAUSE, GOTO}


class Stmt extends RefCounted:
	var l := 1
	var h := 1

	func exec(_rt, _f: Array) -> int:
		return NORMAL

	func wipe() -> void:
		pass


class Block extends Stmt:
	var list: Array = []

	func exec(rt, f: Array) -> int:
		for s: Stmt in list:
			if not rt.step(s.l):
				return FAIL
			var end := s.exec(rt, f)
			if end != NORMAL:
				return end
		return NORMAL


class MarkedBlock extends Block:        ## blok s cíli příkazu goto
	var marks := {}                 ## návěstí -> pořadí příkazu

	func exec(rt, f: Array) -> int:
		var at := 0
		while at < list.size():
			if not rt.step(list[at].l):
				return FAIL
			var end: int = list[at].exec(rt, f)
			if end == GOTO and marks.has(rt._label):
				at = marks[rt._label]
				rt._label = ""
				continue
			if end != NORMAL:
				return end
			at += 1
		return NORMAL


class Run extends Stmt:                 ## výraz jako příkaz
	var a: Expr

	func exec(rt, f: Array) -> int:
		a.eval(rt, f)
		return FAIL if rt._failed else NORMAL


class Declare extends Stmt:
	var a: Expr = null
	var slot := 0
	var cell := false
	var name := ""
	var t: Type

	func exec(rt, f: Array) -> int:
		if a == null:
			f[slot] = [null] if cell else null
			if cell:
				rt._heap.append(f[slot])
			return NORMAL
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return FAIL
		if cell:
			f[slot] = [v]
			rt._heap.append(f[slot])
		else:
			f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v, true)
		return NORMAL


class If extends Stmt:
	var tests: Array = []
	var bodies: Array = []
	var other: Block = null

	func exec(rt, f: Array) -> int:
		for i in tests.size():
			var test: Variant = tests[i].eval(rt, f)
			if rt._failed:
				return FAIL
			if test:
				return bodies[i].exec(rt, f)
			if i + 1 < tests.size() and not rt.step(tests[i + 1].l):
				return FAIL
		return other.exec(rt, f) if other != null else NORMAL


## Cyklus. label je návěstí, na které smí mířit break a continue v Javě.
class Loop extends Stmt:
	var a: Expr = null
	var body: Block
	var steps: Array = []
	var label := ""
	var after := false              ## do … while
	var shared: Array = []          ## sloty proměnných for, které Java i C# sdílí s lambdou

	func exec(rt, f: Array) -> int:
		rt.enter_loop()
		var end := NORMAL
		var first := after
		while rt.step(l):
			if first:
				first = false
			elif a != null:
				var test: Variant = a.eval(rt, f)
				if rt._failed or not test:
					break
			var before: int = rt._stats.actions
			end = body.exec(rt, f)
			rt.loop_pass(before)
			if end != NORMAL:
				if end == CONTINUE and rt.is_mine(label):
					end = NORMAL
				elif end == BREAK and rt.is_mine(label):
					end = NORMAL
					break
				else:
					break
			for s: Expr in steps:
				s.eval(rt, f)
			if rt._failed:
				break
		rt.leave_loop()
		return FAIL if rt._failed else end


class Each extends Stmt:
	var a: Expr
	var to: Expr                    ## Fresh nebo Unpack
	var convert: Expr               ## převod prvku, čte slot temp
	var temp := 0
	var body: Block
	var label := ""

	func exec(rt, f: Array) -> int:
		var source: Variant = a.eval(rt, f)
		if rt._failed:
			return FAIL
		if source == null:
			rt._line = l
			rt.null_error()
			return FAIL
		if source is Arr:
			return walk_array(rt, f, source)
		var it: Variant = rt.iterate(source)
		if rt._failed:
			return FAIL
		rt.enter_loop()
		var end := NORMAL
		while rt.step(l):
			if not it.move(rt) or rt._failed:
				break
			end = pass_with(rt, f, it.cur)
			if end != NORMAL:
				break
		rt.leave_loop()
		if not rt._failed or rt._exception != "":
			rt.dispose_iterator(it)
		if rt._failed:
			return FAIL
		return NORMAL if end == BREAK and rt.is_mine(label) else end

	func walk_array(rt, f: Array, source: Arr) -> int:
		rt.enter_loop()
		var end := NORMAL
		var i := 0
		while rt.step(l) and i < source.a.size():
			end = pass_with(rt, f, source.a[i])
			if end != NORMAL:
				break
			i += 1
		rt.leave_loop()
		if rt._failed:
			return FAIL
		return NORMAL if end == BREAK and rt.is_mine(label) else end

	func pass_with(rt, f: Array, v: Variant) -> int:
		f[temp] = v
		if convert != null:
			v = convert.eval(rt, f)
			if rt._failed:
				return FAIL
		if to is Unpack:
			to.spread(rt, f, v)
		else:
			to.store(rt, f, null, v)
		if rt._failed:
			return FAIL
		var before: int = rt._stats.actions
		var end := body.exec(rt, f)
		rt.loop_pass(before)
		return NORMAL if end == CONTINUE and rt.is_mine(label) else end


class Jump extends Stmt:
	var kind := BREAK
	var label := ""

	func exec(rt, _f: Array) -> int:
		rt._label = label
		return kind


class Return extends Stmt:
	var a: Expr = null

	func exec(rt, f: Array) -> int:
		rt._value = a.eval(rt, f) if a != null else null
		return FAIL if rt._failed else RETURN


class Give extends Stmt:                ## yield hodnota ve switch Javy
	var a: Expr

	func exec(rt, f: Array) -> int:
		rt._value = a.eval(rt, f)
		return FAIL if rt._failed else GIVE


class Throw extends Stmt:
	var a: Expr = null
	var slot := -1                  ## samotné throw; hodí znovu zachycenou výjimku

	func exec(rt, f: Array) -> int:
		var v: Variant = a.eval(rt, f) if a != null else f[slot]
		if not rt._failed:
			rt._line = l
			rt.throw_value(v)
		return FAIL


class Assert extends Stmt:
	var a: Expr
	var b: Expr = null

	func exec(rt, f: Array) -> int:
		var test: Variant = a.eval(rt, f)
		if not rt._failed and not test:
			var message: Variant = b.eval(rt, f) if b != null else null
			rt._line = l
			rt.fail("AssertionError", rt.text(message) if b != null else null, "Podmínka za assert neplatí.", "The assert condition is false.")
		return FAIL if rt._failed else NORMAL


class Labeled extends Stmt:
	var body: Block
	var label := ""

	func exec(rt, f: Array) -> int:
		var end := body.exec(rt, f)
		if end == BREAK and rt._label == label:
			rt._label = ""
			return NORMAL
		return end


class Switch extends Stmt:
	var a: Expr
	var slot := 0
	var arms: Array = []            ## [vzory, podmínka, Block, výchozí]
	var arrows := false

	func exec(rt, f: Array) -> int:
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return FAIL
		if rt.java and v == null and not arms.any(func(arm): return arm[0].any(func(p): return p is IsNull)):
			rt._line = l
			rt.null_error()
			return FAIL
		f[slot] = v
		var at := find(rt, f, v)
		while at >= 0:
			var end: int = arms[at][2].exec(rt, f)
			if end == GOTO and rt._label == "":
				at = find(rt, f, rt._value, true)
				continue
			if end == BREAK and rt._label == "":
				return NORMAL
			if end != NORMAL or arrows:
				return end
			at += 1
			if at >= arms.size():
				break
		return FAIL if rt._failed else NORMAL

	func find(rt, f: Array, v: Variant, go := false) -> int:
		var fallback := -1
		for i in arms.size():
			if arms[i][3]:
				fallback = i
			if go and v is Array:
				continue
			for p in arms[i][0]:
				if p.test(rt, f, v) and (arms[i][1] == null or arms[i][1].eval(rt, f)):
					return -1 if rt._failed else i
				if rt._failed:
					return -1
		return fallback


class MakeConstant extends Stmt:        ## konstanta výčtu Javy, při první práci s výčtem
	var info: Info                  ## výčet
	var sub: Info                   ## třída konstanty s vlastním tělem
	var name := ""
	var number := 0
	var method: Method
	var args: Array = []

	func exec(rt, f: Array) -> int:
		var given := []
		for x: Expr in args:
			given.append(x.eval(rt, f))
			if rt._failed:
				return FAIL
		rt.new_constant(info, sub, name, number, method, given)
		return FAIL if rt._failed else NORMAL

	func wipe() -> void:
		info = null
		sub = null
		method = null


class Goto extends Stmt:                ## goto case x; goto default; goto konec;
	var a: Expr = null
	var to := ""

	func exec(rt, f: Array) -> int:
		if to != "":
			rt._label = to
			return GOTO
		rt._value = a.eval(rt, f) if a != null else []
		return FAIL if rt._failed else GOTO


class Try extends Stmt:
	var body: Block
	var catches: Array = []         ## [typy, Fresh nebo null, slot pro samotné throw, podmínka, Block]
	var cleanup: Block = null

	func exec(rt, f: Array) -> int:
		var end := body.exec(rt, f)
		if rt._failed and rt._exception != "":
			end = handle(rt, f, end)
		if cleanup == null or rt._failed and rt._exception == "":
			return end
		return finish(rt, f, end)

	func handle(rt, f: Array, end: int) -> int:
		for c in catches:
			if not c[0].is_empty() and not c[0].any(func(t): return rt.is_type(rt._thrown, t)):
				continue
			var saved: Array = rt.take_error()
			f[c[2]] = saved[0]
			if c[1] != null:
				c[1].store(rt, f, null, saved[0])
			if c[3] != null:
				var fits: Variant = c[3].eval(rt, f)
				if rt._failed or not fits:
					if rt._failed and rt._exception == "":
						return FAIL
					rt.give_error(saved)
					continue
			return c[4].exec(rt, f)
		return end

	func finish(rt, f: Array, end: int) -> int:
		var saved: Array = rt.take_error() if rt._failed else []
		var value: Variant = rt._value
		var label: String = rt._label
		var last := cleanup.exec(rt, f)
		if last != NORMAL:
			return last
		rt._value = value
		rt._label = label
		if not saved.is_empty():
			rt.give_error(saved)
			return FAIL
		return end


## using a try se zdrojem: zdroje se zavřou v opačném pořadí.
class Using extends Stmt:
	var list: Array = []            ## Declare
	var body: Block

	func exec(rt, f: Array) -> int:
		return open(rt, f, 0)

	func open(rt, f: Array, at: int) -> int:
		if at >= list.size():
			return body.exec(rt, f)
		if list[at].exec(rt, f) != NORMAL:
			return FAIL
		var end := open(rt, f, at + 1)
		var resource: Variant = f[list[at].slot]
		if list[at].cell:
			resource = resource[0]
		if resource == null or rt._failed and rt._exception == "":
			return end
		var saved: Array = rt.take_error() if rt._failed else []
		var value: Variant = rt._value
		rt.dispose(resource)
		rt._value = value
		if not saved.is_empty():
			if rt._failed:
				if rt._exception == "":
					return FAIL
				var second: Array = rt.take_error()
				if rt.java:
					rt.suppress(saved[0], second[0])
				else:
					saved = second
			rt.give_error(saved)
			return FAIL
		return FAIL if rt._failed else end


# ---------------------------------------------------------------- iterátory C#: příkazy, které umí pokračovat

## Metoda s yield return se vrací s PAUSE a po dalším zavolání exec pokračuje tam, kde skončila. Kde to je, drží slot.

class YieldReturn extends Stmt:
	var a: Expr
	var slot := 0

	func exec(rt, f: Array) -> int:
		if f[slot] != null:
			f[slot] = null
			return RETURN if rt._closing else NORMAL
		rt._value = a.eval(rt, f)
		if rt._failed:
			return FAIL
		f[slot] = true
		return PAUSE


class YieldBlock extends Stmt:
	var list: Array = []
	var slot := 0

	func exec(rt, f: Array) -> int:
		var at: int = f[slot] if f[slot] != null else 0
		var resumed: bool = f[slot] != null
		while at < list.size():
			if not resumed and not rt.step(list[at].l):
				return FAIL
			resumed = false
			var end: int = list[at].exec(rt, f)
			if end != NORMAL:
				f[slot] = at if end == PAUSE else null
				return end
			at += 1
		f[slot] = null
		return NORMAL


class YieldIf extends Stmt:
	var tests: Array = []
	var bodies: Array = []          ## poslední může být větev else
	var slot := 0

	func exec(rt, f: Array) -> int:
		var at: int = -1
		if f[slot] != null:
			at = f[slot]
		else:
			for i in tests.size():
				var test: Variant = tests[i].eval(rt, f)
				if rt._failed:
					return FAIL
				if test:
					at = i
					break
			if at < 0:
				if bodies.size() == tests.size():
					return NORMAL
				at = bodies.size() - 1
		var end: int = bodies[at].exec(rt, f)
		f[slot] = at if end == PAUSE else null
		return end


class YieldLoop extends Stmt:
	var a: Expr = null
	var start: Array = []           ## počáteční příkazy for
	var body: Stmt
	var steps: Array = []
	var after := false
	var slot := 0

	func exec(rt, f: Array) -> int:
		var inside: bool = f[slot] != null
		var first := after
		if not inside:
			for s: Stmt in start:
				if s.exec(rt, f) != NORMAL:
					return FAIL
		while true:
			if not inside:
				if not rt.step(l):
					return FAIL
				if first:
					first = false
				elif a != null:
					var test: Variant = a.eval(rt, f)
					if rt._failed:
						return FAIL
					if not test:
						break
			inside = false
			var end := body.exec(rt, f)
			if end == PAUSE:
				f[slot] = true
				return PAUSE
			if end == BREAK:
				break
			if end != NORMAL and end != CONTINUE:
				f[slot] = null
				return end
			for s: Expr in steps:
				s.eval(rt, f)
			if rt._failed:
				return FAIL
		f[slot] = null
		return NORMAL


class YieldEach extends Stmt:
	var each: Each
	var body: Stmt
	var slot := 0

	func exec(rt, f: Array) -> int:
		var inside: bool = f[slot] != null
		if not inside:
			var source: Variant = each.a.eval(rt, f)
			if rt._failed:
				return FAIL
			if source == null:
				rt._line = l
				rt.null_error()
				return FAIL
			f[slot] = rt.iterate(source)
			if rt._failed:
				return FAIL
		var it: Variant = f[slot]
		while true:
			if not inside:
				if not rt.step(l):
					return FAIL
				if not it.move(rt) or rt._failed:
					break
				f[each.temp] = it.cur
				var v: Variant = it.cur
				if each.convert != null:
					v = each.convert.eval(rt, f)
				if each.to is Unpack:
					each.to.spread(rt, f, v)
				elif not rt._failed:
					each.to.store(rt, f, null, v)
				if rt._failed:
					return FAIL
			inside = false
			var end := body.exec(rt, f)
			if end == PAUSE:
				return PAUSE
			if end == BREAK:
				break
			if end != NORMAL and end != CONTINUE:
				f[slot] = null
				return end
		f[slot] = null
		return FAIL if rt._failed else NORMAL


class YieldTry extends Stmt:
	var body: Stmt
	var cleanup: Block = null
	var using: Declare = null
	var slot := 0

	func exec(rt, f: Array) -> int:
		if f[slot] == null:
			f[slot] = true
			if using != null and using.exec(rt, f) != NORMAL:
				return FAIL
		var end := body.exec(rt, f)
		if end == PAUSE:
			return PAUSE
		f[slot] = null
		if rt._failed and rt._exception == "":
			return FAIL
		var saved: Array = rt.take_error() if rt._failed else []
		if using != null:
			rt.dispose(f[using.slot][0] if using.cell else f[using.slot])
		else:
			cleanup.exec(rt, f)
		if rt._failed:
			return FAIL
		if not saved.is_empty():
			rt.give_error(saved)
			return FAIL
		return end


# ---------------------------------------------------------------- vzory

class Pattern extends RefCounted:
	var l := 1
	var h := 1

	func test(_rt, _f: Array, _v: Variant) -> bool:
		return true

	func wipe() -> void:
		pass


class IsAny extends Pattern:
	pass


class IsNull extends Pattern:
	func test(_rt, _f: Array, v: Variant) -> bool:
		return v == null


class IsConst extends Pattern:
	var a: Expr

	func test(rt, f: Array, v: Variant) -> bool:
		if v == null:
			return false
		var other: Variant = a.eval(rt, f)
		if v is Boxed:
			return other is int and v.t.key == a.t.key and v.v == other
		if v is JStr:
			v = v.s
		if typeof(v) != typeof(other):
			return false
		return rt.equal(v, other)


class Relation extends Pattern:
	var a: Expr
	var op := 0

	func test(rt, f: Array, v: Variant) -> bool:
		if v == null:
			return false
		var other: Variant = a.eval(rt, f)
		if v is Boxed or v is EnumVal:
			v = v.v
		if typeof(v) != typeof(other):
			return false
		var c: int = rt.compare(v, other)
		return [c < 0, c <= 0, c > 0, c >= 0][op]


class Both extends Pattern:
	var a: Pattern
	var b: Pattern
	var either := false

	func test(rt, f: Array, v: Variant) -> bool:
		if either:
			return a.test(rt, f, v) or b.test(rt, f, v)
		return a.test(rt, f, v) and b.test(rt, f, v)


class IsNot extends Pattern:
	var a: Pattern

	func test(rt, f: Array, v: Variant) -> bool:
		return not a.test(rt, f, v)


## Typ, proměnná, rozklad a vlastnosti dohromady.
class Matches extends Pattern:
	var kind: Expr = null           ## Actual, null = jen se hodnota nesmí rovnat null
	var convert: Expr = null        ## rozbalení hodnoty, čte slot temp
	var temp := 0
	var to: Fresh = null
	var parts: Array = []           ## [Expr čtoucí slot temp, Pattern]
	var positions: Array = []       ## Pattern pro prvky n-tice nebo Deconstruct
	var method: Method = null
	var record: Info = null         ## záznam, jehož hlavička dá hodnoty
	var nulls := false              ## var x bere i null

	func test(rt, f: Array, v: Variant) -> bool:
		if v == null and not nulls:
			return false
		if kind != null and not rt.is_type(v, kind.eval(rt, f)):
			return false
		if v is Boxed and kind != null:
			v = v.v
		if to != null:
			to.store(rt, f, null, v)
		if not positions.is_empty():
			var items: Array
			if method != null:
				var cells := positions.map(func(_p): return [null])
				rt.call_method(method, v, cells)
				if rt._failed:
					return false
				items = cells.map(func(c): return c[0])
			elif v is Obj:
				items = rt.components(v, record)
				if rt._failed:
					return false
			else:
				items = v.a
			for i in positions.size():
				if not positions[i].test(rt, f, items[i]):
					return false
		for p in parts:
			f[temp] = v
			var x: Variant = p[0].eval(rt, f)
			if rt._failed or not p[1].test(rt, f, x):
				return false
		return true

	func wipe() -> void:
		method = null
		record = null


class IsList extends Pattern:
	var items: Array = []
	var slice := -1                 ## kde je ..
	var to: Fresh = null

	func test(rt, f: Array, v: Variant) -> bool:
		if v == null:
			return false
		var data: Array
		if v is String:
			for c in v:
				data.append(Vector2i(c.unicode_at(0), 1))
		else:
			data = v.a
		var fixed := items.size() - int(slice >= 0)
		if data.size() < fixed or slice < 0 and data.size() != fixed:
			return false
		for i in items.size():
			if i == slice:
				if items[i] != null:
					var rest: Variant = rt.sliced(v, i, data.size() - (items.size() - 1 - i), data.size())
					if not items[i].test(rt, f, rest):
						return false
				continue
			var at := i if slice < 0 or i < slice else data.size() - (items.size() - i)
			if not items[i].test(rt, f, data[at]):
				return false
		if to != null:
			to.store(rt, f, null, v)
		return true


class IsExpression extends Expr:
	var a: Expr
	var p: Pattern

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		return not rt._failed and p.test(rt, f, v) and not rt._failed
