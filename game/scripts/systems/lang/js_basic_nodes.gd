extends RefCounted
## Výrazy JavaScriptu jako strom: hodnoty, šablony, jména, await a yield; ostatní přidává js_nodes.gd. Každý uzel umí eval(běh, proměnné). Výraz po chybě vrací null a volající se před
## vedlejším účinkem zeptá na rt._failed.

const V := preload("res://scripts/systems/lang/js_values.gd")


class Expr extends RefCounted:
	var line := 1
	var col := 1
	var height := 1                 ## kolik vnořených volání GDScriptu výraz nejvýš potřebuje

	func eval(_rt, _scope: V.Scope) -> Variant:
		return null

	## Vyhodnotí volanou funkci a do rt._receiver uloží, co bude this.
	func eval_callee(rt, scope: V.Scope) -> Variant:
		rt._receiver = null
		return eval(rt, scope)

	## Výraz, ze kterého se vlastnost bere: u a.b[0].c je to a.
	func innermost() -> Expr:
		return self

	## Text výrazu pro hlášky.
	func describe() -> String:
		return "(intermediate value)"

	## Popis části výrazu; příliš složitou nerozepisuje.
	static func shown(part: Expr) -> String:
		return part.describe() if part.height < 60 else "(intermediate value)"

	func over(parts: Array, extra := 1) -> void:
		var tallest := 0
		for part in parts:
			if part != null:
				tallest = maxi(tallest, part.height)
		height = tallest + extra


class Literal extends Expr:
	var value: Variant

	func _init(constant: Variant) -> void:
		value = constant

	func eval(rt, _scope: V.Scope) -> Variant:
		rt.tick()
		return value

	func describe() -> String:
		if value is String:
			return '"%s"' % value
		if value is float:
			return V.Num.to_text(value)
		if value is PackedInt32Array:
			return "(intermediate value)"
		if value is bool:
			return str(value)
		return "null" if value is Vector2i else "undefined"


class RegexLiteral extends Expr:
	var pattern: String
	var flags: String

	func _init(text: String, switches: String) -> void:
		pattern = text
		flags = switches

	func eval(rt, _scope: V.Scope) -> Variant:
		return rt.Builtins.Regex.create(rt, pattern, flags) if rt.tick() else null

	func describe() -> String:
		return "/%s/%s" % [pattern, flags]


class Await extends Expr:
	var value: Expr

	func _init(what: Expr) -> void:
		value = what
		over([value], 4)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: Variant = value.eval(rt, scope)
		return null if rt._failed else rt.wait_for(out)


class Yield extends Expr:
	var value: Expr
	var all := false                ## yield*
	var asynchronous := false

	func _init(what: Expr, delegate: bool, in_async: bool) -> void:
		value = what
		all = delegate
		asynchronous = in_async
		over([value], 8)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: Variant = value.eval(rt, scope) if value != null else null
		if rt._failed:
			return null
		if all:
			out = rt.delegate(out, value.describe(), asynchronous)
			return rt.locate(self) if rt._failed else out
		return rt.yield_async(out) if asynchronous else rt.pause(out, false)


## f`text ${hodnota}`: funkce dostane pole textů (i s jejich zápisem raw) a hodnoty.
class Tagged extends Expr:
	var function: Expr
	var texts: Array
	var raws: Array
	var values: Array

	func _init(what: Expr, template: Template, sources: Array) -> void:
		function = what
		texts = template.texts
		values = template.values
		raws = sources
		over([function] + values, 2)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var tag: Variant = function.eval_callee(rt, scope)
		var receiver: Variant = rt._receiver
		if rt._failed:
			return null
		var parts: V.JsArray = rt.new_array(texts.duplicate())
		parts.hide("raw", rt.new_array(raws.duplicate()))
		var args: Array = [parts] + rt.eval_list(values, scope)
		if rt._failed:
			return null
		if not tag is V.JsFunction:
			rt.throw_js("TypeError", function.describe() + " is not a function", "%s není funkce." % function.describe())
			return rt.locate(self)
		var out: Variant = rt.call_function(tag, receiver, args)
		return rt.locate(self) if rt._failed else out


class Template extends Expr:
	var texts: Array
	var values: Array

	func _init(chunks: Array, expressions: Array) -> void:
		texts = chunks
		values = expressions
		over(values)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: String = texts[0]
		for i in values.size():
			var value: Variant = values[i].eval(rt, scope)
			if rt._failed:
				return null
			out += rt.to_text(value) + texts[i + 1]
			if rt._failed or not rt.fits_text(out):
				return rt.locate(self)
		rt.charge_text(out.length())
		return rt.Builtins.Texts.mend(rt, out)

	func describe() -> String:
		return "".join(values.map(shown)) if not values.is_empty() else JSON.stringify(texts[0])


## Proměnná, this nebo vestavěné jméno.
class Name extends Expr:
	var name: String
	var hops := -1                  ## o kolik rozsahů výš proměnná je; -1 = vestavěná hodnota
	var slot := 0
	var kind := ""
	var check := false              ## může být použitá před deklarací
	var constant: Variant = null

	func _init(text: String) -> void:
		name = text

	func place(up: int, at: int, what: String) -> void:
		hops = up
		slot = at
		kind = what

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		return peek(rt, scope)

	## Hodnota bez započtení kroku.
	func peek(rt, scope: V.Scope) -> Variant:
		if hops < 0:
			return constant
		var up := hops
		while up > 0:
			scope = scope.parent
			up -= 1
		var value: Variant = scope.vars[slot]
		if value is Vector2i and value == V.TDZ:
			return _too_early(rt)
		return value

	func assign_to(rt, scope: V.Scope, value: Variant, declaration: bool) -> void:
		var up := hops
		while up > 0:
			scope = scope.parent
			up -= 1
		if check and not declaration:
			var old: Variant = scope.vars[slot]
			if old is Vector2i and old == V.TDZ:
				_too_early(rt)
				return
		scope.vars[slot] = value
		if rt._trace_limit > 0:
			rt.trace_value(name, value, declaration)

	func _too_early(rt) -> Variant:
		if name == "this":
			rt.throw_js("ReferenceError", "Must call super constructor in derived class before accessing 'this' or returning from derived constructor",
				"V potomkovi zavolej nejdřív super(…), teprve potom použij this.", "Call super(…) before you use this in a child class.")
		else:
			rt.throw_js("ReferenceError", "Cannot access '%s' before initialization" % name,
				"Proměnnou %s používáš dřív, než ji program vytvořil." % name, "You use the variable %s before it is created." % name,
				"Přesuň deklaraci výš.", "Move the declaration up.")
		return rt.locate(self)

	func describe() -> String:
		return name
