extends "res://scripts/systems/lang/js_threads.gd"
## Vlastnosti objektů, průchod hodnotami a volání funkcí. Převody a operátory jsou v js_machine.gd.

const Iterators := preload("res://scripts/systems/lang/js_iterators.gd")


# ---------------------------------------------------------------- vlastnosti

## Kde mají hodnoty svého druhu metody.
func prototype_for(value: Variant) -> V.JsObject:
	match typeof(value):
		TYPE_STRING:
			return Builtins.TEXT
		TYPE_FLOAT:
			return Builtins.NUMBER
		TYPE_BOOL:
			return Builtins.BOOLEAN
		TYPE_STRING_NAME:
			return Builtins.SYMBOL
		TYPE_PACKED_INT32_ARRAY:
			return Builtins.BIGINT
	if value is Handle:
		return Builtins.HANDLES[value.kind]
	return value if value is V.JsObject else null


func get_member(target: Variant, key: String) -> Variant:
	if target is V.JsObject:
		if target is V.JsArray:
			if key == "length":
				return float(target.items.size())
			var at := to_position(key)
			if at >= 0:
				return item_at(target.items, at)
		return read(target, key, target)
	if target is String:
		charge_text(target.length())
		if key == "length":
			return float(Builtins.Texts.length(target))
		var at := to_position(key)
		if at >= 0:
			return Builtins.Texts.char_at(target, at)
	elif target == null or target is Vector2i:
		if target != null and target == V.SHORT:
			return target
		var what := "null" if target != null else "undefined"
		key = shown_key(key)
		throw_js("TypeError", "Cannot read properties of %s (reading '%s')" % [what, key], "Hodnota před .%s je %s." % [key, what] if to_position(key) < 0 else "Hodnota před [%s] je %s." % [key, what],
			"The value before .%s is %s." % [key, what] if to_position(key) < 0 else "The value before [%s] is %s." % [key, what],
			"Nejdřív ověř, že hodnotu máš: if (x !== %s) nebo x?.%s." % [what, key], "Check that you have the value first: if (x !== %s) or x?.%s." % [what, key])
		return null
	var value: Variant = read(prototype_for(target), key, target)
	if value == null and target is Handle:
		_unknown_api(target, key)
	return value


func _unknown_api(target: Handle, key: String) -> void:
	var name: String = API_OBJECTS[target.kind]
	var near := Hints.closest(key, Builtins.keys(Builtins.HANDLES[target.kind]))
	throw_js("TypeError", "%s.%s is not a function" % [name, key], "%s.%s neexistuje." % [name, key], "%s.%s does not exist." % [name, key],
		"Nemyslíš %s.%s()?" % [name, near] if not near.is_empty() else "", "Did you mean %s.%s()?" % [name, near] if not near.is_empty() else "")


func get_index(target: Variant, index: Variant) -> Variant:
	if index is float and target is V.JsArray and index >= 0.0 and index == floorf(index):
		return item_at(target.items, int(minf(index, 1e15)))
	return get_member(target, to_key(index))


static func item_at(items: Array, at: int) -> Variant:
	if at >= items.size():
		return null
	var value: Variant = items[at]
	return null if value is Vector2i and value == V.HOLE else value


## Vlastnost objektu nebo jeho předků. receiver je this pro gettery.
func read(object: V.JsObject, key: String, receiver: Variant) -> Variant:
	var value: Variant = _find(object, key)
	if value is V.Accessor:
		return call_function(value.getter, receiver, []) if value.getter != null else null
	return null if value is Vector2i and value == V.MISSING else value


func _find(object: V.JsObject, key: String) -> Variant:
	var at := object
	var hops := 0
	while at != null:
		hops += 1
		if hops & 31 == 0:
			_steps += 1  # dlouhý řetěz předků
		if at.props.has(key):
			return at.props[key]
		if at.hidden != null and at.hidden.has(key):
			return at.hidden[key]
		if at is V.JsFunction and key in ["name", "length", "prototype"]:
			match key:
				"name":
					return at.name
				"length":
					return float(arity_of(at))
			var found := prototype_of(at)
			return found if found != null else V.MISSING
		at = parent_of(at)
	if key == "size" and object is V.JsMap and not object.kind.begins_with("Weak"):
		return float(object.entries.size())
	if key == "constructor":
		return Builtins.constructor_of(object)
	return V.MISSING


## Totéž co Builtins.parent_of, kvůli rychlosti opsané sem.
func parent_of(object: V.JsObject) -> V.JsObject:
	return Builtins.FUNCTION if object.proto == null and object is V.JsFunction and object.node == null else object.proto


## Klíč tak, jak ho vypisují hlášky; symbol jako Symbol(popis).
static func shown_key(key: String) -> String:
	return symbol_text(key) if key.begins_with(V.SYMBOL) else key


static func symbol_text(symbol: String) -> String:
	return "Symbol(%s)" % symbol.get_slice("\uE0F1", 1) if symbol.contains("\uE0F1") else "Symbol()"


static func arity_of(function: V.JsFunction) -> int:
	return function.node.arity if function.node != null else function.arity


func has_member(object: V.JsObject, key: String) -> bool:
	if object is V.JsArray:
		var at := to_position(key)
		if at >= 0:
			return at < object.items.size() and not (object.items[at] is Vector2i and object.items[at] == V.HOLE)
		if key == "length":
			return true
	var value: Variant = _find(object, key)
	return not (value is Vector2i and value == V.MISSING)


func has_own(object: Variant, key: String) -> bool:
	if object is String:
		return key == "length" or (to_position(key) >= 0 and to_position(key) < Builtins.Texts.length(object))
	if not object is V.JsObject:
		return false
	if object is V.JsArray and (to_position(key) >= 0 or key == "length"):
		return has_member(object, key)
	return object.props.has(key) or (object.hidden != null and object.hidden.has(key)) or (object is V.JsFunction and key in ["name", "length", "prototype"])


## Jméno objektu v chybových zprávách Node.
func _shape(object: V.JsObject) -> String:
	return "[object Array]" if object is V.JsArray else "#<%s>" % Inspect.class_name_of(self, object)


func set_member(target: Variant, key: String, value: Variant) -> void:
	if target is V.JsArray and (to_position(key) >= 0 or key == "length"):
		if key == "length":
			Lists.set_length(self, target, value)
		else:
			_set_item(target, to_position(key), value)
		return
	if target is V.JsObject:
		_write(target, key, value)
	elif target == null or target is Vector2i:
		var what := "null" if target != null else "undefined"
		throw_js("TypeError", "Cannot set properties of %s (setting '%s')" % [what, key], "Do hodnoty %s nejde nic uložit." % what, "Nothing can be stored in %s." % what,
			"Nejdřív vytvoř objekt nebo pole.", "Create an object or an array first.")
	elif target is Handle:
		abort("%s.%s změnit nejde." % [API_OBJECTS[target.kind], key], "%s.%s cannot be changed." % [API_OBJECTS[target.kind], key],
			"Hru ovlivníš jen voláním metod.", "You can only affect the game by calling methods.")
	elif target is String and (to_position(key) >= 0 or key == "length"):
		throw_js("TypeError", "Cannot assign to read only property '%s' of string '%s'" % [key, target], "Znaky textu změnit nejde.", "The characters of a text cannot be changed.",
			"Slož nový text, třeba přes slice nebo replace.", "Build a new text, for example with slice or replace.")
	else:
		throw_js("TypeError", "Cannot create property '%s' on %s '%s'" % [key, type_name(target), to_text(target)], "Číslo, text ani true a false nemůžou mít vlastnosti navíc.", "Numbers, texts, true and false cannot hold extra properties.")


func set_index(target: Variant, index: Variant, value: Variant) -> void:
	if index is float and target is V.JsArray and index >= 0.0 and index == floorf(index):
		_set_item(target, int(minf(index, 1e15)), value)
	else:
		set_member(target, to_key(index), value)


func _set_item(array: V.JsArray, at: int, value: Variant) -> void:
	var items := array.items
	if array.frozen:
		if at < items.size():
			_read_only(array, str(at))
		else:
			_not_extensible(str(at))
	elif at < items.size():
		items[at] = value
	elif array.closed:
		_not_extensible(str(at))
	elif fits_items(at + 1) and charge((at - items.size()) * 2):
		while items.size() < at:
			items.append(V.HOLE)
		items.append(value)


func _write(object: V.JsObject, key: String, value: Variant) -> void:
	if (object.frozen or object.closed or object.locked != null) and _refuses(object, key):
		return
	if object.props.has(key) and not object.props[key] is V.Accessor:
		object.props[key] = value
		return
	if object is V.JsFunction and key in ["name", "length"]:
		throw_js("TypeError", "Cannot assign to read only property '%s' of function" % key, "Vlastnost %s funkce změnit nejde." % key, "The property %s of a function cannot be changed." % key)
		return
	if object is V.JsFunction and key == "prototype":
		if object.class_node == null and object.native.is_null() and value is V.JsObject:
			object.prototype = value
		else:
			_read_only(object, key)
		return
	var old: Variant = _find(object, key)
	if old is V.Accessor:
		if old.setter == null:
			throw_js("TypeError", "Cannot set property %s of %s which has only a getter" % [key, _shape(object)], "%s má jen getter, změnit ho nejde." % key, "%s has only a getter and cannot be changed." % key,
				"Doplň set %s(hodnota) { … }." % key, "Add set %s(value) { … }." % key)
		else:
			call_function(old.setter, object, [value])
		return
	if object is V.JsMap and key == "size":
		_read_only(object, key)
		return
	if (object.hidden != null and object.hidden.has(key)) or key.begins_with(V.SYMBOL):
		object.hide(key, value)
	else:
		object.props[key] = value


## Zamčený objekt změnu odmítne. Setter smí zavolat i tak.
func _refuses(object: V.JsObject, key: String) -> bool:
	var own := has_own(object, key)
	if own and not object.frozen and (object.locked == null or not object.locked.get(key, 0) & 1):
		return false
	if (not own and not object.frozen and not object.closed) or _find(object, key) is V.Accessor:
		return false
	if own:
		_read_only(object, key)
	else:
		_not_extensible(key)
	return true


func _read_only(object: V.JsObject, key: String) -> void:
	throw_js("TypeError", "Cannot assign to read only property '%s' of object '%s'" % [key, _shape(object)], "%s je jen ke čtení, změnit nejde." % shown_key(key), "%s is read-only and cannot be changed." % shown_key(key),
		"Vytvoř změněnou kopii: { ...objekt } nebo [...pole].", "Make a changed copy: { ...object } or [...list].")


func _not_extensible(key: String) -> void:
	throw_js("TypeError", "Cannot add property %s, object is not extensible" % key, "Objekt je zamčený, %s přidat nejde." % shown_key(key), "The object is locked, %s cannot be added." % shown_key(key),
		"Vytvoř změněnou kopii: { ...objekt } nebo [...pole].", "Make a changed copy: { ...object } or [...list].")


func delete_member(target: Variant, key: String) -> bool:
	if target == null or target is Vector2i:
		throw_js("TypeError", "Cannot convert undefined or null to object", "Z null a undefined nejde nic smazat.", "Nothing can be deleted from null or undefined.")
		return false
	if not target is V.JsObject:
		return true
	if (target.frozen or target.sealed or (target.locked != null and target.locked.get(key, 0) & 2)) and has_own(target, key):
		throw_js("TypeError", "Cannot delete property '%s' of %s" % [key, _shape(target)], "Objekt je zamčený, %s smazat nejde." % shown_key(key), "The object is locked, %s cannot be deleted." % shown_key(key))
		return false
	if target is V.JsArray and to_position(key) >= 0:
		if to_position(key) < target.items.size():
			target.items[to_position(key)] = V.HOLE
		return true
	target.props.erase(key)
	if target.hidden != null:
		target.hidden.erase(key)
	return true


## Vlastní klíče v pořadí JavaScriptu: nejdřív celá čísla podle velikosti, pak ostatní podle přidání.
func own_keys(value: Variant) -> Array:
	if value is String:
		var size: int = Builtins.Texts.length(value)
		return range(size).map(func(i): return str(i)) if fits_items(size) and charge(size * 2) else []
	if not value is V.JsObject:
		return []
	var keys: Array = value.props.keys()
	if not charge(keys.size() * 2 + (value.items.size() * 3 if value is V.JsArray else 0)):
		return []
	if value is V.JsArray:
		var found := []
		for i in value.items.size():
			if not (value.items[i] is Vector2i and value.items[i] == V.HOLE):
				found.append(str(i))
		return found + keys
	var numbers := []
	for key: String in keys:
		if to_position(key) >= 0:
			numbers.append(int(key))
	if numbers.is_empty():
		return keys
	numbers.sort()
	return numbers.map(func(n): return str(n)) + keys.filter(func(key): return to_position(key) < 0)


## Klíče pro for…in: i zděděné, metody tříd ne.
func enumerable_keys(value: Variant) -> Array:
	var keys := own_keys(value)
	var at := parent_of(value) if value is V.JsObject else null
	var known := {}
	while at != null and charge(16):
		if known.is_empty() and not at.props.is_empty():
			for key in keys:
				known[key] = true
		for key in own_keys(at):
			if not known.has(key):
				known[key] = true
				keys.append(key)
		at = parent_of(at)
	return keys


func copy_props(target: V.JsObject, source: Variant, except: Dictionary) -> void:
	for key in own_keys(source):
		if not except.has(key):
			target.props[key] = get_member(source, key)
		if _failed or not tick():
			return
	for key in own_symbols(source):
		if not except.has(key):
			target.hide(key, get_member(source, key))


func own_symbols(value: Variant) -> Array:
	return value.hidden.keys().filter(func(key): return key.begins_with(V.SYMBOL)) if value is V.JsObject and value.hidden != null else []


# ---------------------------------------------------------------- průchod a volání

## Průchod hodnotou podle Symbol.iterator. Obyčejná pole, texty, Map a Set mají rychlou cestu.
func iterate(value: Variant, text := "") -> V.Cursor:
	if value is String or (value is V.JsArray and is_same(value.proto, Builtins.ARRAY) and value.hidden == null):
		return V.Cursor.new(value, "values")
	if value is V.JsObject:
		var make: Variant = get_member(value, V.ITERATOR)
		if _failed:
			return null
		if make is V.JsFunction:
			var made: Variant = call_function(make, value, [])
			if _failed:
				return null
			if made is V.JsIterator:
				return made.cursor
			if made is V.JsObject:
				return Iterators.Walker.new(self, made)
			throw_js("TypeError", "Result of the Symbol.iterator method is not an object", "Metoda [Symbol.iterator]() má vrátit objekt s metodou next().",
				"[Symbol.iterator]() should return an object with a method next().")
			return null
	var message := text + " is not iterable"
	if text.is_empty():
		text = to_text(value) if value == null else ("object" if value is Object else "%s %s" % [type_name(value), to_text(value)])
		message = text + " is not iterable (cannot read property Symbol(Symbol.iterator))"
	var hint := ["Projít jde pole, text, Map nebo Set.", "You can loop over an array, a text, a Map or a Set."]
	if value is V.JsObject:
		hint = ["Objekt projdeš přes Object.keys(…) nebo Object.entries(…).", "Loop over an object with Object.keys(…) or Object.entries(…)."]
	elif value is float:
		hint = ["Počítání zapiš for (let i = 0; i < n; i++).", "Count with for (let i = 0; i < n; i++)."]
	throw_js("TypeError", message, "%s nejde procházet po prvcích." % text, "%s cannot be looped over." % text, hint[0], hint[1])
	return null


func iterate_all(value: Variant, text := "") -> Array:
	if value is V.JsArray:
		var items: Array = value.items.duplicate()
		charge(items.size())
		for i in items.size():
			if items[i] is Vector2i and items[i] == V.HOLE:
				items[i] = null
		return items
	var out := []
	var cursor := iterate(value, text)
	while cursor != null and tick() and cursor.next(self) and fits_items(out.size() + 1):
		out.append(cursor.current)
	charge(out.size())
	return out


func is_iterable(value: Variant) -> bool:
	return value is String or (value is V.JsObject and _find(value, V.ITERATOR) is V.JsFunction)


## Zavře průchod po chybě v těle cyklu; chyba ze zavírání se ztratí a platí ta původní.
func close_quietly(cursor: V.Cursor) -> void:
	if _exception.is_empty():
		return
	var state := [_error, _exception, _thrown, _unplaced]
	clear_failure()
	cursor.close(self)
	if _failed and _exception.is_empty():
		return
	_failed = true
	_error = state[0]
	_exception = state[1]
	_thrown = state[2]
	_unplaced = state[3]


## Hodnoty argumentů nebo prvků pole včetně ...rozbalení.
func eval_list(items: Array, scope: V.Scope, for_call := false) -> Array:
	var out := []
	for item in items:
		if item == null:
			out.append(V.HOLE)
		elif item is Nodes.Spread:
			var list: Variant = item.value.eval(self, scope)
			if not _failed:
				if for_call and not (list == null or list is Vector2i or is_iterable(list)):
					throw_js("TypeError", "Spread syntax requires ...iterable[Symbol.iterator] to be a function", "Rozbalit přes ... jde pole, text, Map nebo Set.",
						"Only an array, a text, a Map or a Set can be spread with ....")
				out.append_array(iterate_all(list, item.value.describe()))
			if _failed or not fits_items(out.size()):
				locate(item)
		else:
			out.append(item.eval(self, scope))
		if _failed:
			return out
	return out


func call_function(function: V.JsFunction, receiver: Variant, args: Array) -> Variant:
	if _failed:
		return null
	if not function.native.is_null():
		if function.owner != 0 and not Builtins.accepts(self, function, receiver):
			return null
		if _frames + 8 > MAX_FRAMES:
			return deeper(call_function.bind(function, receiver, args))
		_frames += 8
		var out: Variant = function.native.call(self, receiver, args)
		_frames -= 8
		return null if _failed else out
	if not function.bound.is_empty():
		charge(function.bound[2].size() + args.size())
		return call_function(function.bound[0], function.bound[1], function.bound[2] + args)
	if function.class_node != null:
		throw_js("TypeError", "Class constructor %s cannot be invoked without 'new'" % function.name, "Objekt třídy %s se vytváří přes new." % function.name, "Create an object of the class %s with new." % function.name,
			"Napiš new %s(…)." % function.name, "Write new %s(…)." % function.name)
		return null
	return _invoke(function, receiver, args, null)


## Hloubku hlídá počet hráčových volání, ne místo na zásobníku: když dojde, pokračuje se na novém vlákně.
func enter_function(name: String) -> bool:
	if _stack.size() >= MAX_DEPTH:
		throw_js("RangeError", "Maximum call stack size exceeded", "Funkce %s volá sama sebe příliš hluboko (Maximum call stack size exceeded)." % name,
			"Function %s calls itself too deeply (Maximum call stack size exceeded)." % name, "Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion.")
		return false
	return super(name)


## Tělo hráčovy funkce. target je třída, kterou vytváří new.
func _invoke(function: V.JsFunction, receiver: Variant, args: Array, target: V.JsFunction) -> Variant:
	var node: Defs.FunctionNode = function.node
	var frames := node.body_height + 7
	if _frames + frames > MAX_FRAMES:
		return deeper(_invoke.bind(function, receiver, args, target))
	if not enter_function(node.label):
		return null
	var line := _line
	_frames += frames
	var scope := V.Scope.new(node.data.template.duplicate(), function.scope)
	if node.this_slot >= 0:
		scope.vars[node.this_slot] = receiver
	if node.target_slot >= 0:
		scope.vars[node.target_slot] = target
	if node.name_slot >= 0:
		scope.vars[node.name_slot] = function
	if node.arguments_slot >= 0:
		scope.vars[node.arguments_slot] = _arguments(args)
	for inner in node.data.functions:
		scope.vars[inner.slot] = make_function(inner, scope)
	_bind(node, scope, args)
	var out: Variant = null
	if node.special:
		out = _start_special(function, scope)
	elif not _failed:
		if node.expression != null:
			out = node.expression.eval(self, scope)
		elif St.Statement.run_list(self, node.body, scope) == St.RETURN:
			out = _return_value
			_return_value = null
	if node.target_slot >= 0:
		_built = scope.vars[node.this_slot]
	_frames -= frames
	leave_function()
	_line = line
	_unplaced = false
	return null if _failed else out


func _arguments(args: Array) -> V.JsArray:
	var out := new_array(args.duplicate())
	out.kind = "Arguments"
	out.proto = Builtins.OBJECT
	out.hide(V.ITERATOR, Builtins.ARRAY.hidden["values"])
	return out


## Volání generátoru nebo async funkce; doplní js_promises.gd.
func _start_special(_function: V.JsFunction, _scope: V.Scope) -> Variant:
	return null


func _bind(node: Defs.FunctionNode, scope: V.Scope, args: Array) -> void:
	var count := args.size()
	if node.simple:
		for i in mini(count, node.params.size()):
			scope.vars[node.params[i].slot] = args[i]
		return
	for i in node.params.size():
		if node.has_rest and i == node.params.size() - 1:
			node.params[i].assign_to(self, scope, new_array(args.slice(i)), true)
		else:
			node.params[i].assign_to(self, scope, args[i] if i < count else null, true)
		if _failed:
			return


func is_constructor(value: Variant) -> bool:
	return value is V.JsFunction and (value.class_node != null or not value.builds.is_empty() or (value.node != null and not value.node.is_method))


## new cls(…args). target je třída za new, u super(…) tedy potomek.
func construct(cls: V.JsFunction, args: Array, target: V.JsFunction) -> Variant:
	if not cls.builds.is_empty():
		return Builtins.Library.build(self, cls.builds, args, prototype_of(target))
	if _frames + 4 > MAX_FRAMES:
		return deeper(construct.bind(cls, args, target))
	_frames += 4
	var out: Variant = _construct(cls, args, target)
	_frames -= 4
	return null if _failed else out


func _construct(cls: V.JsFunction, args: Array, target: V.JsFunction) -> Variant:
	if cls.derived:
		if cls.node == null:
			var made: Variant = construct(cls.parent, args, target)
			fill_fields(cls, made)
			return made
		var result: Variant = _invoke(cls, V.TDZ, args, target)
		if _failed or result is V.JsObject:
			return result
		if _built is Vector2i:
			throw_js("ReferenceError", "Must call super constructor in derived class before accessing 'this' or returning from derived constructor",
				"Konstruktor třídy %s nezavolal super(…)." % cls.name, "The constructor of %s did not call super(…)." % cls.name)
		return _built
	var object := new_object()
	object.proto = prototype_of(target)
	fill_fields(cls, object)
	if cls.node != null and not _failed:
		var result: Variant = _invoke(cls, object, args, target)
		if result is V.JsObject:
			return result
	return object


func fill_fields(cls: V.JsFunction, object: Variant) -> void:
	if cls.fields != null and not _failed:
		_invoke(cls.fields, object, [], null)


func inspect(value: Variant, levels := Inspect.MAX_LEVEL) -> String:
	return Inspect.text(self, value, levels)


func _api_label(api: String) -> String:
	return "%s.%s" % [API_OBJECTS[api.get_slice(".", 0)], api.get_slice(".", 1)] if api.contains(".") else api
