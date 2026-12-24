extends RefCounted
## Výrazy JavaScriptu jako strom. Každý uzel umí eval(běh, proměnné). Výraz po chybě vrací null a volající se před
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


class ArrayLiteral extends Expr:
	var items: Array                ## null = vynechané místo

	func _init(values: Array) -> void:
		items = values
		over(items, 2)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: Array = rt.eval_list(items, scope)
		return null if rt._failed else rt.new_array(out)

	func describe() -> String:
		return "[%s]" % ",".join(items.map(func(item): return shown(item) if item != null else ""))


class Spread extends Expr:
	var value: Expr

	func _init(list: Expr) -> void:
		value = list
		over([value])


## Položka objektu: kind je value, spread, proto, get nebo set.
class Property extends RefCounted:
	var kind := "value"
	var key := ""
	var computed: Expr
	var value: Expr
	var height := 1


class ObjectLiteral extends Expr:
	var entries: Array

	func _init(properties: Array) -> void:
		entries = properties
		over(entries)

	func describe() -> String:
		return "{%s}" % "(intermediate value)".repeat(entries.size()) if entries.size() < 20 else "(intermediate value)"

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: V.JsObject = rt.new_object()
		for entry: Property in entries:
			var key := entry.key
			if entry.computed != null:
				var raw: Variant = entry.computed.eval(rt, scope)
				key = rt.to_key(raw) if not rt._failed else ""
			var value: Variant = entry.value.eval(rt, scope)
			if rt._failed:
				return null
			match entry.kind:
				"value":
					if key.begins_with(V.SYMBOL):
						out.hide(key, value)
						if value is V.JsFunction and value.name.is_empty():
							value.name = "[%s]" % rt.symbol_text(key).trim_prefix("Symbol(").trim_suffix(")")
					else:
						out.props[key] = value
						if entry.computed != null and value is V.JsFunction and value.name.is_empty():
							value.name = key
				"proto":
					if value is V.JsObject or value is Vector2i:
						out.proto = value if value is V.JsObject else null
				"spread":
					rt.copy_props(out, value, {})
				_:
					if key.begins_with(V.SYMBOL) and out.hidden == null:
						out.hidden = {}
					rt.define_accessor(out.hidden if key.begins_with(V.SYMBOL) else out.props, key, entry.kind, value)
			if rt._failed:
				return rt.locate(self)
		return out


## Společné pro tečku, hranaté závorky a soukromá pole: objekt před a klíč za.
class Access extends Expr:
	var object: Expr
	var optional := false

	# Dotaz "je to Access?" sem nepatří: třída, která se ptá sama na sebe, drží po skončení hry v paměti svůj skript.
	func innermost() -> Expr:
		return object.innermost()

	## Klíč, jednou za vyhodnocení.
	func key_of(_rt, _scope: V.Scope) -> Variant:
		return null

	func load_from(_rt, _target: Variant, _key: Variant) -> Variant:
		return null

	func save_to(_rt, _target: Variant, _key: Variant, _value: Variant) -> void:
		pass

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		return eval_callee(rt, scope)

	func eval_callee(rt, scope: V.Scope) -> Variant:
		var target: Variant = object.eval(rt, scope)
		if rt._failed:
			return null
		if target == null or target is Vector2i:
			if target != null and target == V.SHORT:
				return target
			if optional:
				return V.SHORT
		var key: Variant = key_of(rt, scope)
		if rt._failed:
			return null
		var value: Variant = load_from(rt, target, key)
		rt._receiver = target
		return rt.locate(self) if rt._failed else value

	func assign_to(rt, scope: V.Scope, value: Variant, _declaration: bool) -> void:
		var target: Variant = object.eval(rt, scope)
		var key: Variant = key_of(rt, scope) if not rt._failed else null
		store(rt, scope, target, key, value)

	func store(rt, scope: V.Scope, target: Variant, key: Variant, value: Variant) -> void:
		if rt._failed:
			return
		save_to(rt, target, key, value)
		if rt._failed:
			rt.locate(self)
		elif rt._trace_limit > 0:
			var base := innermost()
			if base is Name:
				rt.trace_value(base.name, base.peek(rt, scope), false)


class Member extends Access:
	var key: String

	func _init(target: Expr, name: String) -> void:
		object = target
		key = name
		over([object], 2)

	func key_of(_rt, _scope: V.Scope) -> Variant:
		return key

	func load_from(rt, target: Variant, name: Variant) -> Variant:
		return rt.get_member(target, name)

	func save_to(rt, target: Variant, name: Variant, value: Variant) -> void:
		rt.set_member(target, name, value)

	func describe() -> String:
		return shown(object) + ("?." if optional else ".") + key


class Index extends Access:
	var index: Expr

	func _init(target: Expr, position: Expr) -> void:
		object = target
		index = position
		over([object, index], 2)

	func key_of(rt, scope: V.Scope) -> Variant:
		return index.eval(rt, scope)

	func load_from(rt, target: Variant, at: Variant) -> Variant:
		return rt.get_index(target, at)

	func save_to(rt, target: Variant, at: Variant, value: Variant) -> void:
		rt.set_index(target, at, value)

	func describe() -> String:
		if index is Literal and index.value is String:
			return shown(object) + "." + index.value
		return "%s[%s]" % [shown(object), shown(index)]


class Private extends Access:
	var name: String                ## s mřížkou
	var key: String                 ## jméno a třída, které pole patří

	func _init(target: Expr, text: String) -> void:
		object = target
		name = text
		over([object], 2)

	func key_of(_rt, _scope: V.Scope) -> Variant:
		return key

	func load_from(rt, target: Variant, _key: Variant) -> Variant:
		if not (target is V.JsObject and target.privates != null and target.privates.has(key)):
			_missing(rt, "read", "from")
			return null
		var value: Variant = target.privates[key]
		if value is V.Accessor:
			if value.getter == null:
				rt.throw_js("TypeError", "'%s' was defined without a getter" % name, "%s nejde číst, chybí getter." % name, "%s has no getter." % name)
				return null
			return rt.call_function(value.getter, target, [])
		return value

	func save_to(rt, target: Variant, _key: Variant, value: Variant) -> void:
		if not (target is V.JsObject and target.privates != null and target.privates.has(key)):
			_missing(rt, "write", "to")
			return
		var old: Variant = target.privates[key]
		if old is V.Accessor:
			if old.setter == null:
				rt.throw_js("TypeError", "'%s' was defined without a setter" % name, "%s nejde změnit, chybí setter." % name, "%s has no setter." % name)
			else:
				rt.call_function(old.setter, target, [value])
			return
		target.privates[key] = value

	func _missing(rt, what: String, side: String) -> void:
		rt.throw_js("TypeError", "Cannot %s private member %s %s an object whose class did not declare it" % [what, name, side],
			"Tenhle objekt soukromé pole %s nemá." % name, "This object has no private field %s." % name)

	func describe() -> String:
		return shown(object) + "." + name


## #x in objekt
class PrivateIn extends Expr:
	var name: String
	var key: String                 ## jméno a třída, které pole patří
	var value: Expr

	func _init(text: String, object: Expr) -> void:
		name = text
		value = object
		over([value])

	func eval(rt, scope: V.Scope) -> Variant:
		var object: Variant = value.eval(rt, scope) if rt.tick() else null
		return object is V.JsObject and object.privates != null and object.privates.has(key)


## super.metoda uvnitř třídy.
class SuperMember extends Expr:
	var key: String
	var owner: Name
	var self_name: Name
	var is_static := false

	func _init(name: String, class_name_node: Name, this_node: Name, static_part: bool) -> void:
		key = name
		owner = class_name_node
		self_name = this_node
		is_static = static_part
		height = 3

	func eval(rt, scope: V.Scope) -> Variant:
		return eval_callee(rt, scope) if rt.tick() else null

	func eval_callee(rt, scope: V.Scope) -> Variant:
		var self_value: Variant = self_name.peek(rt, scope)
		if rt._failed:
			return null
		var parent: V.JsFunction = owner.peek(rt, scope).parent
		var value: Variant = null
		if parent != null or not is_static:
			value = rt.read(parent if is_static else (rt.prototype_of(parent) if parent != null else rt.Builtins.OBJECT), key, self_value)
		rt._receiver = self_value
		return rt.locate(self) if rt._failed else value

	func describe() -> String:
		return "(intermediate value)." + key


class Call extends Expr:
	var callee: Expr
	var args: Array
	var optional := false

	func _init(function: Expr, values: Array) -> void:
		callee = function
		args = values
		over([callee] + args, 2)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var function: Variant = callee.eval_callee(rt, scope)
		var receiver: Variant = rt._receiver
		if rt._failed:
			return null
		if not function is V.JsFunction and (function == null or function is Vector2i):
			if function != null and function == V.SHORT:
				return function
			if optional:
				return V.SHORT
		var values: Array = rt.eval_list(args, scope, true)
		if rt._failed:
			return null
		if not function is V.JsFunction:
			rt.not_a_function(self, receiver)
			return rt.locate(self)
		var result: Variant = rt.call_function(function, receiver, values)
		return rt.locate(self) if rt._failed else result

	func describe() -> String:
		return shown(callee) + "(...)"


class SuperCall extends Expr:
	var args: Array
	var owner: Name
	var self_name: Name
	var target: Name

	func _init(values: Array, class_name_node: Name, this_node: Name, target_node: Name) -> void:
		args = values
		owner = class_name_node
		self_name = this_node
		target = target_node
		over(args, 3)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var cls: V.JsFunction = owner.peek(rt, scope)
		var values: Array = rt.eval_list(args, scope, true)
		if rt._failed:
			return null
		var made: Variant = rt.construct(cls.parent, values, target.peek(rt, scope))
		if rt._failed:
			return rt.locate(self)
		var up := self_name.hops
		while up > 0:
			scope = scope.parent
			up -= 1
		if not scope.vars[self_name.slot] is Vector2i:
			rt.throw_js("ReferenceError", "Super constructor may only be called once", "super(…) zavolej v konstruktoru jen jednou.", "Call super(…) only once in a constructor.")
			return rt.locate(self)
		scope.vars[self_name.slot] = made
		rt.fill_fields(cls, made)
		return made


class New extends Expr:
	var callee: Expr
	var args: Array

	func _init(function: Expr, values: Array) -> void:
		callee = function
		args = values
		over([callee] + args, 2)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var function: Variant = callee.eval(rt, scope)
		if rt._failed:
			return null
		var values: Array = rt.eval_list(args, scope, true)
		if rt._failed:
			return null
		if not rt.is_constructor(function):
			rt.throw_js("TypeError", callee.describe() + " is not a constructor", "Přes new jde vytvořit jen objekt třídy, %s třída není." % callee.describe(),
				"new needs a class, and %s is not one." % callee.describe())
			return rt.locate(self)
		var made: Variant = rt.construct(function, values, function)
		return rt.locate(self) if rt._failed else made


class Unary extends Expr:
	var op: String
	var value: Expr

	func _init(operator: String, operand: Expr) -> void:
		op = operator
		value = operand
		over([value], 2)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var operand: Variant = value.eval(rt, scope)
		if rt._failed:
			return null
		var out: Variant = null
		match op:
			"!":
				out = not operand if operand is bool else not rt.truthy(operand)
			"-":
				out = operand if operand is float else rt.to_numeric(operand)
				if not rt._failed:
					out = rt.Big.negate(out) if out is PackedInt32Array else -out
			"+":
				out = rt.to_number(operand)
			"typeof":
				out = rt.type_name(operand)
			"~":
				out = rt.to_numeric(operand)
				if not rt._failed:
					out = rt.Big.sub(rt.Big.from_int(-1), out) if out is PackedInt32Array else float(~rt.to_int32(out))
		return rt.locate(self) if rt._failed else out

	func describe() -> String:
		return "(%s %s)" % [op, shown(value)] if op.length() > 1 else "(%s%s)" % [op, shown(value)]


class Delete extends Expr:
	var target: Access

	func _init(access: Access) -> void:
		target = access
		over([target])

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var object: Variant = target.object.eval(rt, scope)
		var key: Variant = target.key_of(rt, scope) if not rt._failed else null
		if rt._failed:
			return null
		if (target.optional and (object == null or object is Vector2i)) or (object is Vector2i and object == V.SHORT):
			return true
		var done: bool = rt.delete_member(object, rt.to_key(key))
		return rt.locate(self) if rt._failed else done


class Binary extends Expr:
	var op: int
	var sign_text: String
	var left: Expr
	var right: Expr

	func _init(text: String, a: Expr, b: Expr) -> void:
		sign_text = text
		op = V.OPERATORS[text]
		left = a
		right = b
		over([left, right])

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var a: Variant = left.eval(rt, scope)
		var b: Variant = right.eval(rt, scope)
		if rt._failed:
			return null
		if a is float and b is float:
			match op:
				V.Op.ADD: return a + b
				V.Op.SUB: return a - b
				V.Op.MUL: return a * b
				V.Op.LESS: return a < b
				V.Op.GREATER: return a > b
				V.Op.LESS_EQUAL: return a <= b
				V.Op.GREATER_EQUAL: return a >= b
				V.Op.SAME, V.Op.EQUAL: return a == b
				V.Op.NOT_SAME, V.Op.NOT_EQUAL: return a != b
				V.Op.DIV: return a / b
				V.Op.MOD: return fmod(a, b)
		var out: Variant = rt.binary(op, a, b)
		return rt.locate(self) if rt._failed else out

	func describe() -> String:
		return "(%s %s %s)" % [shown(left), sign_text, shown(right)]


## && || a ?? vyhodnotí pravou stranu, jen když je potřeba.
class Logical extends Expr:
	var op: String
	var left: Expr
	var right: Expr

	func _init(text: String, a: Expr, b: Expr) -> void:
		op = text
		left = a
		right = b
		over([left, right])

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var a: Variant = left.eval(rt, scope)
		if rt._failed or rt.short_circuits(op, a):
			return a
		return right.eval(rt, scope)


class Conditional extends Expr:
	var condition: Expr
	var yes: Expr
	var no: Expr

	func _init(test: Expr, a: Expr, b: Expr) -> void:
		condition = test
		yes = a
		no = b
		over([condition, yes, no])

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var value: Variant = condition.eval(rt, scope)
		if rt._failed:
			return null
		return yes.eval(rt, scope) if rt.truthy(value) else no.eval(rt, scope)

	func describe() -> String:
		return "(intermediate value)".repeat(3)


class Assign extends Expr:
	var target: Expr                ## Name nebo Access
	var op: String                  ## prázdné u =, jinak operátor před rovnítkem
	var value: Expr

	func _init(to: Expr, operator: String, what: Expr) -> void:
		target = to
		op = operator
		value = what
		over([target, value], 3)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		if target is Name:
			var next: Variant = value.eval(rt, scope) if op.is_empty() else _combine(rt, scope, target.peek(rt, scope))
			if rt._failed:
				return null
			if not rt._unchanged:
				target.assign_to(rt, scope, next, false)
			rt._unchanged = false
			return next
		var object: Variant = target.object.eval(rt, scope)
		if rt._failed:
			return null
		var key: Variant = target.key_of(rt, scope)
		if rt._failed:
			return null
		var out: Variant = null
		if op.is_empty():
			out = value.eval(rt, scope)
		else:
			var old: Variant = target.load_from(rt, object, key)
			if rt._failed:
				return rt.locate(target)
			out = _combine(rt, scope, old)
		if rt._failed:
			return null
		if not rt._unchanged:
			target.store(rt, scope, object, key, out)
		rt._unchanged = false
		return out

	func _combine(rt, scope: V.Scope, old: Variant) -> Variant:
		if rt._failed:
			return null
		if op in ["&&", "||", "??"]:
			if rt.short_circuits(op, old):
				rt._unchanged = true
				return old
			return value.eval(rt, scope)
		var other: Variant = value.eval(rt, scope)
		if rt._failed:
			return null
		var out: Variant = rt.binary(V.OPERATORS[op], old, other)
		return rt.locate(self) if rt._failed else out


## [a, b] = [b, a] a ({ x } = objekt)
class AssignPattern extends Expr:
	var pattern: RefCounted
	var value: Expr

	func _init(to: RefCounted, what: Expr) -> void:
		pattern = to
		pattern.source = what.describe()
		value = what
		over([pattern, value])

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var out: Variant = value.eval(rt, scope)
		if not rt._failed:
			pattern.assign_to(rt, scope, out, false)
		return rt.locate(self) if rt._failed else out


## ++ a --
class Update extends Expr:
	var target: Expr
	var by: float
	var prefix: bool

	func _init(what: Expr, step: float, before: bool) -> void:
		target = what
		by = step
		prefix = before
		over([target], 3)

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		if target is Name:
			var old: Variant = target.peek(rt, scope)
			if rt._failed:
				return null
			if not old is float:
				old = rt.to_numeric(old)
				if rt._failed:
					return rt.locate(self)
				if old is PackedInt32Array:
					var next: Variant = rt.Big.add(old, rt.Big.from_int(int(by)))
					target.assign_to(rt, scope, next, false)
					return next if prefix else old
			target.assign_to(rt, scope, old + by, false)
			return old + by if prefix else old
		var object: Variant = target.object.eval(rt, scope)
		if rt._failed:
			return null
		var key: Variant = target.key_of(rt, scope)
		if rt._failed:
			return null
		var before: Variant = target.load_from(rt, object, key)
		if not rt._failed:
			before = rt.to_numeric(before)
		if rt._failed:
			return rt.locate(self)
		var after: Variant = rt.Big.add(before, rt.Big.from_int(int(by))) if before is PackedInt32Array else before + by
		target.store(rt, scope, object, key, after)
		return after if prefix else before


class Sequence extends Expr:
	var items: Array

	func _init(list: Array) -> void:
		items = list
		over(items)

	func eval(rt, scope: V.Scope) -> Variant:
		var out: Variant = null
		if rt.tick():
			for item in items:
				out = item.eval(rt, scope)
		return out


## Obal řetězu s ?. Přeskočený zbytek se tady změní na undefined.
class Chain extends Expr:
	var value: Expr

	func _init(expression: Expr) -> void:
		value = expression
		over([value])

	func eval(rt, scope: V.Scope) -> Variant:
		return _finish(value.eval(rt, scope))

	func eval_callee(rt, scope: V.Scope) -> Variant:
		return _finish(value.eval_callee(rt, scope))

	func _finish(out: Variant) -> Variant:
		return null if out is Vector2i and out == V.SHORT else out

	func describe() -> String:
		return shown(value)
