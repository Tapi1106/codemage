extends "res://scripts/systems/lang/typed_values.gd"
## Přeložené výrazy C# a Javy. Každý uzel zná svůj typ (t), řádek (l) a výšku stromu (h), podle které stroj hlídá zásobník.
## eval(rt, f) vrátí hodnotu; f je rámec metody: slot 0 je this, pak parametry a místní proměnné. Po chybě je rt._failed.

const V = preload("res://scripts/systems/lang/typed_values.gd")


class Expr extends RefCounted:
	var t: Type
	var l := 1
	var h := 1
	var cv: Variant = null          ## hodnota konstantního výrazu
	var name := ""                  ## proměnná, kterou výraz mění, pro záznam běhu
	var shape: Type = null          ## typ volání s neurčenými argumenty, upřesní ho místo, kam výsledek patří

	func eval(_rt, _f: Array) -> Variant:
		return null

	## Vypadne po překladu, aby v paměti nezůstaly kruhy.
	func wipe() -> void:
		pass


class Const extends Expr:
	func eval(rt, _f: Array) -> Variant:
		rt._steps += 1
		return cv


## Hodnota null nebo jiná pevná hodnota, která není konstantou jazyka.
class Fixed extends Expr:
	var v: Variant = null

	func eval(rt, _f: Array) -> Variant:
		rt._steps += 1
		return v


# ---------------------------------------------------------------- místa, do kterých jde přiřadit

## ref() připraví objekt a index jen jednou, load() a store() s nimi pracují. Místní proměnná nic nepřipravuje.
class Place extends Expr:
	var local: Local = null         ## místní proměnná, kterou místo je
	var field: Field = null         ## pole nebo vlastnost, kterou místo je

	func ref(_rt, _f: Array) -> Variant:
		return null

	func fetch(_rt, _f: Array, _r: Variant) -> Variant:
		return null

	func store(_rt, _f: Array, _r: Variant, _v: Variant) -> void:
		pass

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var r: Variant = ref(rt, f)
		return null if rt._failed else fetch(rt, f, r)


class Get extends Place:
	var slot := 0
	var cell := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return f[slot][0] if cell else f[slot]

	func fetch(_rt, f: Array, _r: Variant) -> Variant:
		return f[slot][0] if cell else f[slot]

	func store(rt, f: Array, _r: Variant, v: Variant) -> void:
		if cell:
			f[slot][0] = v
		else:
			f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v)


## Proměnná okolní metody z místní funkce C#.
class Far extends Place:
	var inner: Place

	func eval(rt, f: Array) -> Variant:
		return inner.eval(rt, f[1])

	func fetch(rt, f: Array, r: Variant) -> Variant:
		return inner.fetch(rt, f[1], r)

	func store(rt, f: Array, r: Variant, v: Variant) -> void:
		inner.store(rt, f[1], r, v)


class Frame extends Expr:
	func eval(_rt, f: Array) -> Variant:
		return f


class This extends Expr:
	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return f[0]


## this vnější třídy z vnitřní třídy Javy.
class Outer extends Expr:
	var hops := 1

	func eval(_rt, f: Array) -> Variant:
		var o: Variant = f[0]
		for i in hops:
			if o == null:
				break
			o = o.outer
		return o


## Zachycená proměnná v metodě místní nebo anonymní třídy.
class Captured extends Place:
	var owner: Expr                 ## objekt, který ji drží

	func fetch(rt, f: Array, _r: Variant) -> Variant:
		return owner.eval(rt, f).cap.get(local)


class FieldAt extends Place:
	var a: Expr
	var slot := 0
	var event := false

	func ref(rt, f: Array) -> Variant:
		var o: Variant = a.eval(rt, f)
		if o == null and not rt._failed:
			rt._line = l
			rt.null_error()
		return o

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = a.eval(rt, f)
		if o == null:
			if not rt._failed:
				rt._line = l
				rt.null_error()
			return null
		return o.f[slot]

	func fetch(_rt, _f: Array, r: Variant) -> Variant:
		return r.f[slot]

	func store(rt, _f: Array, r: Variant, v: Variant) -> void:
		r.f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v)


class OwnField extends Place:
	var slot := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return f[0].f[slot]

	func fetch(_rt, f: Array, _r: Variant) -> Variant:
		return f[0].f[slot]

	func store(rt, f: Array, _r: Variant, v: Variant) -> void:
		f[0].f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v)


class StaticAt extends Place:
	var info: Info
	var slot := 0
	var kind: Expr = null           ## C#: každý sestavený typ generické třídy má vlastní statická pole

	func ref(rt, f: Array) -> Variant:
		return rt.statics_of(info, kind.eval(rt, f) if kind != null else null)

	func fetch(_rt, _f: Array, r: Variant) -> Variant:
		return r[slot]

	func store(rt, _f: Array, r: Variant, v: Variant) -> void:
		r[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v)

	func wipe() -> void:
		info = null


## Konstanta výčtu.
class EnumAt extends Expr:
	var info: Info
	var which := ""

	func eval(rt, _f: Array) -> Variant:
		rt._steps += 1
		return rt.enum_constant(info, which)

	func wipe() -> void:
		info = null


## Vlastnost nebo indexer s vlastním kódem, i knihovní.
class PropertyAt extends Place:
	var a: Expr = null              ## null = statická
	var args: Array = []
	var getter: Method
	var setter: Method
	var direct := false             ## base.X: bez hledání přepsané metody

	func ref(rt, f: Array) -> Variant:
		var o: Variant = null
		if a != null:
			o = a.eval(rt, f)
			if rt._failed:
				return null
			if o == null:
				rt._line = l
				rt.null_error()
				return null
		var values := []
		for x: Expr in args:
			values.append(x.eval(rt, f))
			if rt._failed:
				return null
		rt._line = l
		return [o, values]

	func fetch(rt, _f: Array, r: Variant) -> Variant:
		return rt.call_method(getter, r[0], r[1], direct)

	func store(rt, f: Array, r: Variant, v: Variant) -> void:
		rt._line = l
		if r[0] is Vector2:                    # Vec2 je struktura: uloží se zpátky celá
			if a is Place:
				a.store(rt, f, a.ref(rt, f), setter.fn.call(rt, r[0], [v]))
			return
		rt.call_method(setter, r[0], r[1] + [v], direct)
		if rt._trace_limit > 0 and not rt._failed:
			rt.note(name, t, r[0] if not args.is_empty() else v)

	func wipe() -> void:
		getter = null
		setter = null


## Vlastnost nebo indexer knihovní třídy: čtení volá funkci rovnou.
class LibProperty extends PropertyAt:
	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = null
		if a != null:
			o = a.eval(rt, f)
			if rt._failed:
				return null
			if o == null:
				rt._line = l
				rt.null_error()
				return null
		var values := []
		for x: Expr in args:
			values.append(x.eval(rt, f))
			if rt._failed:
				return null
		rt._line = l
		if o is Obj or o is Fn:
			return rt.call_method(getter, o, values, direct)
		rt._want = getter.ret
		return getter.fn.call(rt, o.s if o is JStr else o, values)


class ElementAt extends Place:
	var a: Expr
	var i: Expr

	func ref(rt, f: Array) -> Variant:
		var o: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var at: Variant = i.eval(rt, f)
		if rt._failed:
			return null
		if o == null:
			rt._line = l
			rt.null_error()
			return null
		if at < 0 or at >= o.a.size():
			rt._line = l
			rt.array_bounds(at, o.a.size())
			return null
		return [o, at]

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var at: Variant = i.eval(rt, f)
		if rt._failed:
			return null
		if o == null:
			rt._line = l
			rt.null_error()
			return null
		if at < 0 or at >= o.a.size():
			rt._line = l
			rt.array_bounds(at, o.a.size())
			return null
		return o.a[at]

	func fetch(_rt, _f: Array, r: Variant) -> Variant:
		return r[0].a[r[1]]

	func store(rt, _f: Array, r: Variant, v: Variant) -> void:
		if r[0].t.args[0].kind == CLASS and v != null and not rt.is_type(v, r[0].t.args[0]):
			rt._line = l
			rt.wrong_element(v)
			return
		r[0].a[r[1]] = v
		if rt._trace_limit > 0 and name != "":
			rt.note(name, r[0].t, r[0])


## Prvek pole o více rozměrech C# [,].
class ElementMany extends Place:
	var a: Expr
	var args: Array = []

	func ref(rt, f: Array) -> Variant:
		var o: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		if o == null:
			rt._line = l
			rt.null_error()
			return null
		var at := 0
		for k in args.size():
			var i: Variant = args[k].eval(rt, f)
			if rt._failed:
				return null
			if i < 0 or i >= o.dims[k]:
				rt._line = l
				rt.array_bounds(i, o.dims[k])
				return null
			at = at * o.dims[k] + i
		return [o, at]

	func fetch(_rt, _f: Array, r: Variant) -> Variant:
		return r[0].a[r[1]]

	func store(rt, _f: Array, r: Variant, v: Variant) -> void:
		r[0].a[r[1]] = v
		if rt._trace_limit > 0 and name != "":
			rt.note(name, r[0].t, r[0])


class TupleItem extends Place:
	var a: Expr
	var i := 0

	func ref(rt, f: Array) -> Variant:
		return a.eval(rt, f)

	func fetch(_rt, _f: Array, r: Variant) -> Variant:
		return r.a[i]

	func store(_rt, _f: Array, r: Variant, v: Variant) -> void:
		r.a[i] = v


## _ = výraz
class Discard extends Place:
	pass


# ---------------------------------------------------------------- přiřazení

class Assign extends Expr:
	var to: Place
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var r: Variant = to.ref(rt, f)
		if rt._failed:
			return null
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		to.store(rt, f, r, v)
		return v


## a += b a podobné; op počítá nad pomocnými sloty.
class Compound extends Expr:
	var to: Place
	var a: Expr
	var op: Expr
	var left := 0
	var right := 0
	var post := false               ## x++ vrací starou hodnotu

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var r: Variant = to.ref(rt, f)
		if rt._failed:
			return null
		var old: Variant = to.fetch(rt, f, r)
		if rt._failed:
			return null
		var b: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		f[left] = old
		f[right] = b
		rt._line = l
		var v: Variant = op.eval(rt, f)
		if rt._failed:
			return null
		to.store(rt, f, r, v)
		return old if post else v


## i++, --i a i += konstanta u místní proměnné int: nejčastější krok cyklu.
class Step extends Expr:
	var slot := 0
	var cell := false
	var by: Expr
	var sign := 1
	var post := false
	var checked := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var add: Variant = by.eval(rt, f)
		if rt._failed:
			return null
		var old: int = f[slot][0] if cell else f[slot]
		var v: int = old + sign * add
		if v > 2147483647 or v < -2147483648:
			if checked:
				rt._line = l
				rt.overflow()
				return null
			v = V.wrap32(v)
		if cell:
			f[slot][0] = v
		else:
			f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v)
		return old if post else v


class AssignMissing extends Expr:       ## a ??= b
	var to: Place
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var r: Variant = to.ref(rt, f)
		if rt._failed:
			return null
		var old: Variant = to.fetch(rt, f, r)
		if rt._failed or old != null:
			return old
		var v: Variant = a.eval(rt, f)
		if not rt._failed:
			to.store(rt, f, r, v)
		return v


## (a, b) = hodnota
class Unpack extends Expr:
	var to: Array = []              ## Place, Unpack nebo null
	var a: Expr                     ## u vnořeného rozkladu null
	var convert: Array = []         ## převody prvků, čtou slot temp
	var temp := 0
	var method: Method = null       ## Deconstruct
	var record: Info = null         ## záznam, jehož hlavička dá hodnoty

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if not rt._failed:
			spread(rt, f, v)
		return v

	func spread(rt, f: Array, v: Variant) -> void:
		if v == null:
			rt._line = l
			rt.null_error()
			return
		var items: Array
		if method != null:
			var cells := []
			for i in to.size():
				cells.append([null])
			rt.call_method(method, v, cells)
			if rt._failed:
				return
			items = cells.map(func(c): return c[0])
		elif v is Tup:
			items = v.a.duplicate()
		else:
			items = rt.components(v, record)
			if rt._failed:
				return
		for i in to.size():
			if to[i] == null:
				continue
			if not to[i] is Place:           # ptát se na vlastní třídu nejde, skript by se neuvolnil
				to[i].spread(rt, f, items[i])
			else:
				f[temp] = items[i]
				var x: Variant = convert[i].eval(rt, f)
				var r: Variant = to[i].ref(rt, f)
				if rt._failed:
					return
				to[i].store(rt, f, r, x)

	func wipe() -> void:
		method = null
		record = null


## Deklarace uvnitř výrazu: out int x nebo proměnná vzoru.
class Fresh extends Place:
	var slot := 0
	var cell := false

	func store(rt, f: Array, _r: Variant, v: Variant) -> void:
		if cell:
			f[slot] = [v]
			rt._heap.append(f[slot])
		else:
			f[slot] = v
		if rt._trace_limit > 0:
			rt.note(name, t, v, true)


## Argument ref nebo out: metoda dostane buňku a po volání se hodnota uloží zpátky.
class RefArgument extends Expr:
	var to: Place
	var slot := 0                   ## pomocný slot s připraveným místem
	var out := false

	func eval(rt, f: Array) -> Variant:
		var r: Variant = to.ref(rt, f)
		if rt._failed:
			return null
		f[slot] = [r, [null if out else to.fetch(rt, f, r)]]
		return f[slot][1]

	func finish(rt, f: Array) -> void:
		to.store(rt, f, f[slot][0], f[slot][1][0])


# ---------------------------------------------------------------- řízení uvnitř výrazu

class And extends Expr:
	var a: Expr
	var b: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return a.eval(rt, f) and not rt._failed and b.eval(rt, f)


class Or extends Expr:
	var a: Expr
	var b: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return a.eval(rt, f) or not rt._failed and b.eval(rt, f)


class Not extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		return not a.eval(rt, f)


class Ternary extends Expr:
	var a: Expr
	var b: Expr
	var d: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var test: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		return b.eval(rt, f) if test else d.eval(rt, f)


class Coalesce extends Expr:
	var a: Expr
	var b: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		return b.eval(rt, f) if v == null and not rt._failed else v


## a?.b: hodnota před otazníkem se uloží do slotu, zbytek výrazu ji odtud čte.
class Conditional extends Expr:
	var a: Expr
	var b: Expr
	var slot := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if v == null:
			return null
		f[slot] = v
		return b.eval(rt, f)


class ThrowIt extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if not rt._failed:
			rt._line = l
			rt.throw_value(v)
		return null


## Operace nad int?: když jedna strana chybí, chybí i výsledek (u porovnání je nepravda).
class Lift extends Expr:
	var a: Expr
	var b: Expr = null
	var op: Expr
	var left := 0
	var right := 0
	var missing: Variant = null
	var equality := 0               ## 1 ==, 2 !=
	var decides: Variant = null     ## bool? & a |: false (true) rozhodne, i když druhá hodnota chybí

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f) if b != null else true
		if rt._failed:
			return null
		if x == null or y == null:
			if equality != 0:
				return (x == null and y == null) == (equality == 1)
			if decides != null and (is_same(x, decides) or is_same(y, decides)):
				return decides
			return missing
		f[left] = x
		f[right] = y
		return op.eval(rt, f)


# ---------------------------------------------------------------- počítání

class Pair extends Expr:
	var a: Expr
	var b: Expr


class AddInt extends Pair:
	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		var v: int = x + y
		return v if v <= 2147483647 and v >= -2147483648 else V.wrap32(v)


class SubInt extends Pair:
	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		var v: int = x - y
		return v if v <= 2147483647 and v >= -2147483648 else V.wrap32(v)


class MulInt extends Pair:
	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		var v: int = x * y
		return v if v <= 2147483647 and v >= -2147483648 else V.wrap32(v)


## Dělení a zbytek celých čísel; name je typ výsledku.
class DivInt extends Pair:
	var kind := "int"
	var rest := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		if y == 0:
			rt._line = l
			rt.divided_by_zero()
			return null
		if kind == "ulong":
			return V.divided(x, y)[1 if rest else 0]
		if y == -1:
			if not rt.java and (x == -2147483648 and kind == "int" or kind == "long" and x == -x and x != 0):
				rt._line = l
				rt.overflow()
				return null
			return 0 if rest else V.narrow(-x, kind)
		return x % y if rest else x / y


class Plain extends Pair:               ## double a long, které přetékají samy
	var op := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		match op:
			0:
				return x + y
			1:
				return x - y
			2:
				return x * y
			3:
				return x / y
		if y == 0.0 or not is_finite(x):
			return NAN
		return x if not is_finite(y) else fmod(x, y)


## Celá čísla užší nebo širší než int, posuny, bity a počítání v checked.
class Whole extends Pair:
	var op := ""
	var kind := "int"
	var checked := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		var v := 0
		match op:
			"+":
				v = x + y
			"-":
				v = x - y
			"*":
				v = x * y
			"&":
				return x & y
			"|":
				return x | y
			"^":
				return x ^ y
			"<<", ">>", ">>>":
				return shifted(x, y)
		if checked and (rt.outside(v, kind) or kind == "long" and rt.long_overflow(op, x, y, v)):
			rt._line = l
			rt.overflow()
			return null
		return V.narrow(v, kind)

	func shifted(x: int, y: int) -> int:
		y = y & (63 if kind in ["long", "ulong"] else 31)
		if y == 0:
			return x
		match op:
			"<<":
				return V.narrow(x << y, kind)
			">>":
				return x >> y if x >= 0 else ~(~x >> y)
		if kind == "long":
			return (x >> y) & (9223372036854775807 >> (y - 1))
		return V.narrow((x & 4294967295) >> y, "int")


class BoolOp extends Pair:              ## &, | a ^ nad pravdivostí
	var op := ""

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		return x and y if op == "&" else (x or y if op == "|" else x != y)


class FloatOp extends Pair:
	var op := ""

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		match op:
			"+":
				return Vector3(float(x.x) + float(y.x), 0, 0)
			"-":
				return Vector3(float(x.x) - float(y.x), 0, 0)
			"*":
				return Vector3(float(x.x) * float(y.x), 0, 0)
			"/":
				return Vector3(float(x.x) / float(y.x), 0, 0)
		return Vector3(fmod(x.x, y.x) if y.x != 0.0 else NAN, 0, 0)


class DecimalOp extends Pair:
	var op := ""

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		rt._line = l
		return rt.decimal_op(op, x, y)


class VectorOp extends Pair:
	var op := ""

	func eval(rt, f: Array) -> Variant:
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		return x + y if op == "+" else (x - y if op == "-" else x * y)


class Negate extends Expr:
	var a: Expr
	var kind := ""
	var bits := false
	var checked := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		if v is float or v is Vector3:
			return -v
		if v is int:
			if checked and not bits and (rt.outside(-v, kind) or kind == "long" and v == -v and v != 0):
				rt._line = l
				rt.overflow()
				return null
			return V.narrow(~v if bits else -v, kind)
		return rt.negated(v)


## Porovnání čísel stejného typu: 0 <, 1 <=, 2 >, 3 >=.
class Less extends Pair:
	var op := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		if op == 0:
			return x < y
		if op == 1:
			return x <= y
		if op == 2:
			return x > y
		return x >= y


## ulong má v paměti nejvyšší bit jako znaménko.
class LessUlong extends Pair:
	var op := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		x = x ^ (1 << 63)
		y = y ^ (1 << 63)
		return [x < y, x <= y, x > y, x >= y][op]


## Porovnání decimal a dalších hodnot přes stroj.
class LessBy extends Pair:
	var op := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		var c: int = rt.compare(x, y)
		return [c < 0, c <= 0, c > 0, c >= 0][op]


class Same extends Pair:                ## rovnost jednoduchých hodnot
	var no := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		return (x == y) != no


## Rovnost hodnotou: texty C#, n-tice, záznamy.
class Equal extends Pair:
	var no := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		return rt.equal(x, y) != no


## Totožnost objektů.
class Identical extends Pair:
	var no := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		if rt._failed:
			return null
		return rt.identical(x, y) != no


## Spojení textů v řadě.
class Concat extends Expr:
	var parts: Array = []

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var out := ""
		for p: Expr in parts:
			var v: Variant = p.eval(rt, f)
			if rt._failed:
				return null
			if v is String:
				out += v
			elif v != null or rt.java:
				rt._line = l
				out += rt.text(v)
				if rt._failed:
					return null
		if out.length() > rt.MAX_TEXT:
			rt.too_long()
			return null
		return JStr.new(out) if rt.java else out


class Holes extends Expr:               ## $"…{x,5:F2}…"
	var parts: Array = []           ## String nebo [Expr, šířka, formát]

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var out := ""
		for p in parts:
			if p is String:
				out += p
				continue
			var v: Variant = p[0].eval(rt, f)
			if rt._failed:
				return null
			rt._line = l
			var s: String = rt.formatted(v, p[2], p[0].t)
			if rt._failed:
				return null
			out += s.rpad(mini(-p[1], rt.MAX_TEXT + 1)) if p[1] < 0 else s.lpad(mini(p[1], rt.MAX_TEXT + 1))
		if out.length() > rt.MAX_TEXT:
			rt.too_long()
			return null
		return out


# ---------------------------------------------------------------- převody

class ToDouble extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if v is int:
			return float(v)
		return float(v.x) if v != null and not v is float else v


class Retype extends Expr:              ## stejná hodnota pod jiným typem
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		return a.eval(rt, f)


class Cast extends Expr:                ## číselné převody, které mění zápis hodnoty
	var a: Expr
	var from := ""
	var to := ""
	var checked := false

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if rt._failed or v == null:
			return null
		if checked:
			rt._line = l
		return rt.cast_number(v, from, to, checked)


class Box extends Expr:                 ## long do Object
	var a: Expr
	var as_type: Type

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		return Boxed.new(v, as_type) if v is int else v


## Object, který se v Javě hledá v kolekci Long, Short nebo Byte: ta drží holá čísla.
class Sought extends Expr:
	var a: Expr
	var element: Type
	var int_box: Type

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if v is Boxed and v.t.key == element.key:
			return v.v
		return Boxed.new(v, int_box) if v is int else v


## Rozbalení obalu Javy, u C# hodnota z int?.
class Unbox extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if v == null and not rt._failed:
			rt._line = l
			if rt.java:
				rt.null_error()
			else:
				rt.no_value()
		return v.v if v is Boxed else v


class EnumToInt extends Expr:           ## číslo za konstantou výčtu C#
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		return v.v if v != null else null


class IntToEnum extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		return rt.enum_value(t.info, v) if v != null else null


class CastTo extends Expr:              ## (Typ)hodnota s kontrolou za běhu
	var a: Expr
	var kind: Expr                  ## Actual

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var to: Type = kind.eval(rt, f)
		if v == null:
			if not rt.java and not rt.L.is_ref(to) and to.kind in [PRIM, CLASS, TUPLE]:
				rt._line = l
				rt.null_error()
			return null
		if not rt.is_type(v, to):
			rt._line = l
			rt.bad_cast(v, to)
			return null
		return v.v if v is Boxed and to.kind in [PRIM, NULLABLE] else v


class IsType extends Expr:
	var a: Expr
	var kind: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		return v != null and not rt._failed and rt.is_type(v, kind.eval(rt, f))


class AsType extends Expr:
	var a: Expr
	var kind: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if v == null or rt._failed or not rt.is_type(v, kind.eval(rt, f)):
			return null
		return v.v if v is Boxed else v


class Copy extends Expr:                ## struktura se při přiřazení kopíruje
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		return rt.copied(v) if v is Obj or v is Tup else v


## Převod přes uživatelský operátor nebo metodu ToString apod.
class CallOne extends Expr:
	var a: Expr
	var method: Method

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		rt._line = l
		return rt.invoke(method.code, null, [v])

	func wipe() -> void:
		method = null


class Pairs extends Expr:               ## převod n-tice po prvcích
	var a: Expr
	var items: Array = []
	var temp := 0

	func eval(rt, f: Array) -> Variant:
		var v: Variant = a.eval(rt, f)
		if rt._failed or v == null:
			return null
		var out := Tup.new()
		out.t = t
		for i in items.size():
			f[temp] = v.a[i]
			out.a.append(items[i].eval(rt, f))
		return out


## Skutečný typ za běhu: u typů s typovou proměnnou ji dosadí podle objektu nebo argumentů metody.
class Actual extends Expr:
	var of: Type
	var types: Expr = null          ## skrytý parametr generické metody

	func eval(rt, f: Array) -> Variant:
		if not of.open:
			return of
		var map: Dictionary = {}
		if types != null:
			map = types.eval(rt, f)
		if f[0] is Obj:
			map = map.merged(rt.type_map(f[0].t))
		elif f[0] is Type:                     # statická metoda generické třídy
			map = map.merged(rt.type_map(f[0]))
		return rt.L.subst(of, map)


class TypesOf extends Expr:             ## skrytý argument generické metody C#
	var keys: Array = []
	var kinds: Array = []

	func eval(rt, f: Array) -> Variant:
		var out := {}
		for i in keys.size():
			out[keys[i]] = kinds[i].eval(rt, f)
		return out


class DefaultOf extends Expr:
	var kind: Expr

	func eval(rt, f: Array) -> Variant:
		return rt.default_of(kind.eval(rt, f))


class TypeObject extends Expr:          ## typeof(T), Typ.class
	var kind: Expr

	func eval(rt, f: Array) -> Variant:
		return rt.type_object(kind.eval(rt, f))


# ---------------------------------------------------------------- volání

class Call extends Expr:
	var args: Array = []
	var method: Method
	var refs := false               ## mezi argumenty je ref nebo out

	func values(rt, f: Array) -> Array:
		var out := []
		for x: Expr in args:
			out.append(x.eval(rt, f))
			if rt._failed:
				return out
		return out

	func finish(rt, f: Array) -> void:
		if refs and not rt._failed:
			for x: Expr in args:
				if x is RefArgument:
					x.finish(rt, f)

	func wipe() -> void:
		method = null


class CallStatic extends Call:
	var kind: Expr = null           ## typ, na kterém se metoda generické třídy C# volá

	func eval(rt, f: Array) -> Variant:
		var given := values(rt, f)
		if rt._failed:
			return null
		var home: Variant = kind.eval(rt, f) if kind != null else null
		if method.owner != null and method.owner.wakes:
			rt.statics_of(method.owner, home)
		rt._line = l
		var v: Variant = rt.invoke(method.code, home, given)
		if refs:
			finish(rt, f)
		return v


## Místní funkce C#: home vrátí rámec metody, ve které je napsaná.
class CallLocal extends Call:
	var home: Expr

	func eval(rt, f: Array) -> Variant:
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		var frame: Array = home.eval(rt, f)
		var v: Variant = rt.invoke(method.code, frame[0], given, frame)
		if refs:
			finish(rt, f)
		return v


class CallMethod extends Call:
	var a: Expr
	var direct := false             ## super.x(), soukromé metody

	func eval(rt, f: Array) -> Variant:
		var o: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		if o == null:
			rt.null_error()
			return null
		var v: Variant
		if direct and method.code != null:
			v = rt.invoke(method.code, o, given)
		else:
			v = rt.call_method(method, o, given, direct)
		if refs:
			finish(rt, f)
		return v


## Knihovní metoda. wrap: Java vytvoří nový text.
class CallLib extends Call:
	var a: Expr = null
	var fn: Callable
	var unwrap: Array = []
	var wrap := false
	var want: Type                  ## typ výsledku
	var extra: Expr = null          ## totéž, když závisí na typovém parametru

	func _length(v: Variant) -> int:
		if v is JStr:
			return v.s.length()
		if v is V.Holder:
			v = v.d
		return v.length() if v is String else 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = null
		if a != null:
			o = a.eval(rt, f)
			if rt._failed:
				return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		if a != null and o == null:
			rt.null_error()
			return null
		for i in unwrap:
			if given[i] is JStr:
				given[i] = given[i].s
		rt._want = want if extra == null else extra.eval(rt, f)
		if a != null and (o is Obj or o is Fn):
			var v: Variant = rt.call_method(method, o, given)
			if refs:
				finish(rt, f)
			return v
		var v: Variant
		if rt._frames > rt.LIB_LIMIT:
			var call := func() -> Variant: return fn.call(rt, o.s if o is JStr else o, given)
			v = rt.on_empty_stack(call)
		else:
			rt._frames += rt.LIB_FRAMES
			v = fn.call(rt, o.s if o is JStr else o, given)
			rt._frames -= rt.LIB_FRAMES
		if v is String and v.length() > 1000 or o is String and o.length() > 1000 or o is JStr and o.s.length() > 1000 or o is V.Holder and o.d is String and o.d.length() > 1000:
			rt.spend(_length(o) + _length(v) >> 10)      # práce s dlouhým textem není zadarmo
		if refs:
			finish(rt, f)
		if wrap and v is String:
			return o if o is JStr and o.s == v or o is String and o == v else JStr.new(v)
		return v


class CallDelegate extends Call:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var o: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		if o == null:
			rt.null_error()
			return null
		var v: Variant = rt.call_fn(o, given)
		if refs:
			finish(rt, f)
		return v


class CallGame extends Call:
	var a: Expr = null
	var result := ""

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = a.eval(rt, f) if a != null else null
		if rt._failed:
			return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		if a != null and o == null:
			rt.null_error()
			return null
		return rt.game_call(method.api, o, given, t)


## Pole hodnot pro proměnný počet argumentů.
class Values extends Expr:
	var items: Array = []
	var element: Expr
	var dims: Array = []            ## délky rozměrů pole C# [,]

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var data := []
		for x in items:
			if x is Spread:
				x.into(rt, f, data)
			else:
				data.append(x.eval(rt, f))
			if rt._failed:
				return null
		if not rt.reserve(data.size() + 1):
			return null
		var out: Variant = rt.new_array(element.eval(rt, f), data)
		if not dims.is_empty():
			out.dims = dims
		return out


class Spread extends Expr:
	var a: Expr

	func into(rt, f: Array, out: Array) -> void:
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return
		if v == null:
			rt._line = l
			rt.null_error()
			return
		out.append_array(rt.all(v))


class NewArray extends Expr:
	var sizes: Array = []
	var element: Expr               ## typ prvku celého výsledku
	var rank := 1

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var given := []
		for x: Expr in sizes:
			var n: Variant = x.eval(rt, f)
			if rt._failed:
				return null
			if n < 0:
				rt._line = l
				rt.bad_size(n)
				return null
			given.append(n)
		rt._line = l
		return rt.make_array(element.eval(rt, f), given, rank)


class ListOf extends Expr:              ## [1, 2, ..x] jako List<T>
	var items: Values

	func eval(rt, f: Array) -> Variant:
		var v: Variant = items.eval(rt, f)
		return null if rt._failed else rt.new_list(t, v.a)


class NewObject extends Call:
	var kind: Expr
	var outer: Expr = null
	var sets: Array = []            ## počáteční hodnoty za závorkou: Assign a volání nad slotem
	var slot := -1
	var caps: Array = []            ## [Local, Expr]

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var holder: Variant = null
		if outer != null:
			holder = outer.eval(rt, f)
			if holder == null and not rt._failed:
				rt._line = l
				rt.null_error()
		if rt._failed:
			return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		var type: Type = kind.eval(rt, f)
		var o: Variant
		var maker := method if method != null else rt.plain_constructor(type.info) as Method
		if type.info.lib:
			rt._want = type
			for i in maker.unwrap:
				if given[i] is JStr:
					given[i] = given[i].s
			rt._frames += rt.LIB_FRAMES
			o = maker.fn.call(rt, null, given)
			rt._frames -= rt.LIB_FRAMES
			if o is Obj and o.t == null:
				o.t = type
		else:
			o = rt.new_object(type)
			if o == null:
				return null
			o.outer = holder
			for c in caps:
				o.cap[c[0]] = c[1].eval(rt, f)
			rt.construct(type.info, maker, o, given)
		if refs:
			finish(rt, f)
		if rt._failed:
			return null
		if slot >= 0:
			var before: Variant = f[slot]
			f[slot] = o
			for s: Expr in sets:
				s.eval(rt, f)
				if rt._failed:
					return null
			f[slot] = before
		return o

	func wipe() -> void:
		method = null
		caps = []


## Volání konstruktoru předka nebo jiného konstruktoru téže třídy. setup spustí počáteční hodnoty polí:
## C# je nastaví před voláním předka, Java až po něm.
class Chain extends Call:
	var info: Info
	var type: Expr = null           ## typ předka, když je z knihovny
	var setup: Info = null

	func eval(rt, f: Array) -> Variant:
		if setup != null and not rt.java and setup.setup != null:
			rt.invoke(setup.setup, f[0], [])
			if rt._failed:
				return null
		var given := values(rt, f)
		if rt._failed:
			return null
		rt._line = l
		if type != null:
			rt._want = type.eval(rt, f)
		if info != null:
			if info.wakes and not rt.java:
				rt.statics_of(info, rt.L.as_super(f[0].t, info) if not info.tparams.is_empty() else null)
				if rt._failed:
					return null
			rt.construct(info, method, f[0], given)
		finish(rt, f)
		if setup != null and rt.java and setup.setup != null and not rt._failed:
			rt.invoke(setup.setup, f[0], [])
		return null

	func wipe() -> void:
		method = null
		info = null
		setup = null


class With extends Expr:                ## záznam with { … }
	var a: Expr
	var sets: Array = []
	var slot := 0

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		if v == null:
			rt._line = l
			rt.null_error()
			return null
		f[slot] = rt.copied(v)
		for s: Expr in sets:
			s.eval(rt, f)
			if rt._failed:
				return null
		return f[slot]


class NewTuple extends Expr:
	var items: Array = []

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var out := Tup.new()
		out.t = t
		for x: Expr in items:
			out.a.append(x.eval(rt, f))
			if rt._failed:
				return null
		return out


## Anonymní objekt C#: new { Jmeno = … }
class NewAnonymous extends Expr:
	var items: Array = []

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var out := Obj.new()
		out.t = t
		for x: Expr in items:
			out.f.append(x.eval(rt, f))
			if rt._failed:
				return null
		rt._heap.append(out)
		return out


class MakeLambda extends Expr:
	var code: Code
	var caps: Array = []            ## uzly, které vrátí zachycené buňky nebo hodnoty
	var slots: Array = []
	var key: Method = null          ## odkaz na metodu
	var self_from: Expr = null

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var out := Fn.new()
		out.t = t
		out.code = code
		out.self_value = f[0]
		for c: Expr in caps:
			out.caps.append(c.eval(rt, f))
		out.slots = slots
		if key != null:
			out.key = [key, self_from.eval(rt, f) if self_from != null else null]
		rt._heap.append(out)
		return out

	func wipe() -> void:
		key = null


## Buňka nebo hodnota místní proměnné pro lambdu.
class Cell extends Expr:
	var slot := 0

	func eval(_rt, f: Array) -> Variant:
		return f[slot]


class FarCell extends Expr:
	var inner: Expr

	func eval(rt, f: Array) -> Variant:
		return inner.eval(rt, f[1])


## Přidání a odebrání posluchače: událost += metoda.
class Combine extends Pair:
	var remove := false

	func eval(rt, f: Array) -> Variant:
		var x: Variant = a.eval(rt, f)
		var y: Variant = b.eval(rt, f)
		return null if rt._failed else rt.combine(x, y, remove)


## Hodnota s vedlejším výrazem před ní.
class Sequence extends Expr:
	var first: Array = []
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		for x: Expr in first:
			x.eval(rt, f)
			if rt._failed:
				return null
		return a.eval(rt, f)


class Slice extends Expr:               ## text[1..^1]
	var a: Expr
	var from: Expr = null           ## výraz s číslem, nebo hodnota Index
	var to: Expr = null
	var whole: Expr = null          ## hodnota typu Range

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = a.eval(rt, f)
		var all: Variant = whole.eval(rt, f) if whole != null and not rt._failed else null
		if rt._failed:
			return null
		if o == null:
			rt._line = l
			rt.null_error()
			return null
		var size: int = o.length() if o is String else o.a.size()
		var x: Variant = 0
		var y: Variant = size
		if all != null:
			x = size - all.d[0] if all.d[1] else all.d[0]
			y = size - all.d[2] if all.d[3] else all.d[2]
		if from != null:
			x = from.eval(rt, f)
			if x is Holder and not rt._failed:
				x = size - x.d[0] if x.d[1] else x.d[0]
		if to != null and not rt._failed:
			y = to.eval(rt, f)
			if y is Holder and not rt._failed:
				y = size - y.d[0] if y.d[1] else y.d[0]
		if rt._failed:
			return null
		rt._line = l
		return rt.sliced(o, x, y, size)


class FromEnd extends Expr:             ## ^1 jako hodnota typu Index
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		var n: Variant = a.eval(rt, f)
		return null if rt._failed else rt.end_index(n, true, t)


## a[^1]: index od konce potřebuje délku toho, co je před závorkou.
class IndexFromEnd extends Expr:
	var slot := 0
	var a: Expr
	var stored := false             ## a je hodnota typu Index

	func eval(rt, f: Array) -> Variant:
		var o: Variant = f[slot]
		var n: Variant = a.eval(rt, f)
		if rt._failed or o == null:
			return 0
		if stored:
			if not n.d[1]:
				return n.d[0]
			n = n.d[0]
		return (o.length() if o is String else o.a.size()) - n


class Remember extends Expr:
	var slot := 0
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		f[slot] = a.eval(rt, f)
		return f[slot]


class RangeValue extends Expr:          ## 1..3 jako hodnota typu Range
	var from: Expr = null
	var to: Expr = null

	func eval(rt, f: Array) -> Variant:
		var x: Variant = from.eval(rt, f) if from != null else 0
		var y: Variant = to.eval(rt, f) if to != null and not rt._failed else null
		if rt._failed:
			return null
		var out := Holder.new()
		out.t = t
		out.d = (x.d if x is Holder else [x, false]) + (y.d if y is Holder else [0 if y == null else y, y == null])
		return out


class ArrayLength extends Expr:
	var a: Expr

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var o: Variant = a.eval(rt, f)
		if o == null:
			if not rt._failed:
				rt._line = l
				rt.null_error()
			return null
		return o.a.size()


class SwitchValue extends Expr:         ## výraz switch
	var a: Expr
	var slot := 0
	var arms: Array = []            ## [vzory, podmínka, výsledek (Expr nebo blok)]
	var blocks := false

	func eval(rt, f: Array) -> Variant:
		rt._steps += 1
		var v: Variant = a.eval(rt, f)
		if rt._failed:
			return null
		f[slot] = v
		for arm in arms:
			var hit: bool = arm[0].is_empty()
			for p in arm[0]:
				if p.test(rt, f, v):
					hit = true
					break
				if rt._failed:
					return null
			if hit and (arm[1] == null or arm[1].eval(rt, f)):
				if rt._failed:
					return null
				if arm[2] is Expr:
					return arm[2].eval(rt, f)
				rt._line = l
				var end: int = arm[2].exec(rt, f)
				return rt._value if end == 5 and not rt._failed else null
			if rt._failed:
				return null
		rt._line = l
		rt.no_arm(v)
		return null
