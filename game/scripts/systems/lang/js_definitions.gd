extends RefCounted
## Cíle rozkladu ([a, b] = …), funkce a třídy ve stromu programu. Obyčejné výrazy jsou v js_nodes.gd.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Nodes := preload("res://scripts/systems/lang/js_nodes.gd")


# ---------------------------------------------------------------- rozklad

class WithDefault extends RefCounted:
	var target: RefCounted
	var value: Nodes.Expr
	var height := 1

	func _init(to: RefCounted, default_value: Nodes.Expr) -> void:
		target = to
		value = default_value
		height = maxi(target.height, value.height) + 1

	func assign_to(rt, scope: V.Scope, given: Variant, declaration: bool) -> void:
		if given == null:
			given = value.eval(rt, scope)
		if not rt._failed:
			target.assign_to(rt, scope, given, declaration)


class ArrayPattern extends RefCounted:
	var items: Array                ## null = přeskočená hodnota
	var rest: RefCounted
	var source := ""                ## odkud hodnota je, pro hlášku
	var height := 1

	func _init(targets: Array, tail: RefCounted) -> void:
		items = targets
		rest = tail
		for item in items + [rest]:
			if item != null:
				height = maxi(height, item.height + 1)

	func assign_to(rt, scope: V.Scope, value: Variant, declaration: bool) -> void:
		var cursor: V.Cursor = rt.iterate(value, source)
		if cursor == null:
			return
		var more := true
		for item in items:
			more = more and cursor.next(rt)
			if rt._failed:
				return
			if item != null:
				item.assign_to(rt, scope, cursor.current if more else null, declaration)
			if rt._failed:
				if more:
					rt.close_quietly(cursor)
				return
		if rest == null:
			if more:
				cursor.close(rt)
		else:
			var left := []
			while more and rt.tick() and cursor.next(rt):
				left.append(cursor.current)
			if rt._failed:
				return
			rest.assign_to(rt, scope, rt.new_array(left), declaration)


class ObjectPattern extends RefCounted:
	var entries: Array              ## [klíč, výraz klíče nebo null, cíl]
	var rest: RefCounted
	var source := ""                ## odkud hodnota je, pro hlášku
	var height := 1

	func _init(targets: Array, tail: RefCounted) -> void:
		entries = targets
		rest = tail
		for entry in entries:
			height = maxi(height, entry[2].height + 2)

	func assign_to(rt, scope: V.Scope, value: Variant, declaration: bool) -> void:
		if value == null or value is Vector2i:
			var what := "null" if value != null else "undefined"
			if entries.is_empty() or entries[0][1] != null:
				rt.throw_js("TypeError", "Cannot destructure '%s' as it is %s." % [source if not source.is_empty() else what, what], "Z hodnoty %s nejde nic rozložit." % what, "There is nothing to destructure in %s." % what)
			else:
				rt.throw_js("TypeError", "Cannot destructure property '%s' of '%s' as it is %s." % [entries[0][0], source if not source.is_empty() else what, what],
					"Vlastnost %s nejde vzít z hodnoty %s." % [entries[0][0], what], "%s has no property %s to take." % [what, entries[0][0]])
			return
		var taken := {}
		for entry in entries:
			var key: String = entry[0]
			if entry[1] != null:
				key = rt.to_key(entry[1].eval(rt, scope))
			taken[key] = true
			if rt._failed:
				return
			var part: Variant = rt.get_member(value, key)
			if not rt._failed:
				entry[2].assign_to(rt, scope, part, declaration)
			if rt._failed:
				return
		if rest != null:
			var left: V.JsObject = rt.new_object()
			rt.copy_props(left, value, taken)
			rest.assign_to(rt, scope, left, declaration)


# ---------------------------------------------------------------- funkce a třídy

class FunctionNode extends Nodes.Expr:
	var name := ""
	var label := ""                 ## jméno do záznamu běhu, u bezejmenných podle místa
	var params: Array = []
	var arity := 0
	var data: RefCounted            ## ScopeData parametrů a těla
	var body: Array = []
	var expression: Nodes.Expr            ## tělo šipkové funkce bez složených závorek
	var body_height := 1
	var is_arrow := false
	var is_method := false          ## přes new nejde vytvořit
	var is_async := false
	var is_generator := false
	var special := false            ## async nebo generátor
	var pauses := false             ## tělo obsahuje await nebo yield, takže potřebuje vlastní vlákno
	var slot := -1                  ## kam patří deklarovaná funkce
	var this_slot := -1
	var target_slot := -1
	var name_slot := -1             ## vlastní jméno pojmenovaného funkčního výrazu
	var arguments_slot := -1
	var simple := true              ## parametry jsou jen jména
	var has_rest := false           ## poslední parametr je ...zbytek
	var from := 0
	var to := 0
	var statements := 0

	func eval(rt, scope: V.Scope) -> Variant:
		return rt.make_function(self, scope) if rt.tick() else null


## Metoda nebo pole třídy: kind je method, get, set nebo field.
class ClassMember extends RefCounted:
	var kind := "method"
	var key := ""
	var private_key := ""
	var computed: Nodes.Expr
	var is_static := false
	var value: Nodes.Expr


class ClassNode extends Nodes.Expr:
	var name := ""
	var parent: Nodes.Expr
	var constructor: FunctionNode
	var members: Array = []
	var fields: FunctionNode        ## naplní pole objektu
	var static_fields: FunctionNode
	var data: RefCounted
	var class_slot := -1
	var name_slot := -1
	var from := 0
	var to := 0

	func eval(rt, scope: V.Scope) -> Variant:
		if not rt.tick():
			return null
		var inside: V.Scope = data.enter(rt, scope)
		var base: Variant = null
		if parent != null:
			base = parent.eval(rt, inside)
			if rt._failed:
				return null
			if not rt.is_constructor(base):
				rt.throw_js("TypeError", "Class extends value %s is not a constructor or null" % rt.inspect(base),
					"Dědit jde jen z třídy, %s třída není." % parent.describe(), "You can only extend a class, and %s is not one." % parent.describe())
				return rt.locate(self)
		var cls: V.JsFunction = rt.make_class(self, base, inside)
		inside.vars[class_slot] = cls
		if name_slot >= 0:
			inside.vars[name_slot] = cls
		for member: ClassMember in members:
			var key := member.key
			if member.computed != null:
				key = rt.to_key(member.computed.eval(rt, inside))
				if rt._failed:
					return null
			var function: V.JsFunction = rt.make_function(member.value, inside)
			if member.computed != null:
				function.name = key if not key.begins_with(V.SYMBOL) else "[%s]" % rt.symbol_text(key).trim_prefix("Symbol(").trim_suffix(")")
			var home: V.JsObject = cls if member.is_static else cls.prototype
			if member.kind == "method":
				home.hide(key, function)
			else:
				if home.hidden == null:
					home.hidden = {}
				rt.define_accessor(home.hidden, key, member.kind, function)
		if fields != null:
			cls.fields = rt.make_function(fields, inside)
		if static_fields != null:
			rt.call_function(rt.make_function(static_fields, inside), cls, [])
		return null if rt._failed else cls


## Zápis jednoho pole do nového objektu; tělo funkce ClassNode.fields.
class FieldInit extends RefCounted:
	var line := 1
	var key := ""
	var private_key := ""
	var kind := "field"
	var value: Nodes.Expr                 ## null = undefined
	var self_name: Nodes.Name
	var height := 2

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return 4
		var object: V.JsObject = self_name.peek(rt, scope)
		var content: Variant = value.eval(rt, scope) if value != null else null
		if rt._failed:
			return 4
		if kind == "block":
			rt.call_function(content, object, [])
			return 4 if rt._failed else 0
		if private_key.is_empty():
			object.props[key] = content
			return 0
		if object.privates == null:
			object.privates = {}
		if kind == "get" or kind == "set":
			rt.define_accessor(object.privates, private_key, kind, content)
		else:
			object.privates[private_key] = content
		return 0
