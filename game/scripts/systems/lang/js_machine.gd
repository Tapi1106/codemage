extends "res://scripts/systems/lang/lang_runtime.gd"
## Chování hodnot JavaScriptu za běhu: převody, operátory, vlastnosti, volání funkcí a tvorba objektů.
## Uzly programu (js_nodes.gd, js_statements.gd) a knihovna (js_builtins.gd a další) dostávají tenhle objekt jako rt.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Nodes := preload("res://scripts/systems/lang/js_nodes.gd")
const St := preload("res://scripts/systems/lang/js_statements.gd")
const Builtins := preload("res://scripts/systems/lang/js_builtins.gd")
const Inspect := preload("res://scripts/systems/lang/js_inspect.gd")
const Lists := preload("res://scripts/systems/lang/js_array.gd")
const Hints := preload("res://scripts/systems/lang/js_hints.gd")

const MAX_TEXT := 65536
const MAX_ITEMS := 20000
const MAX_FRAMES := 800             ## vnořená volání GDScriptu; ten jich snese 1024 i s těmi, která už drží hra
const MAX_STRUCTURE := 64           ## vnoření polí a objektů při převodu na text nebo hodnotu hry
const API_OBJECTS := {"Mage": "me", "World": "world", "Enemy": "enemy", "Familiar": "owl"}

var _thrown: Variant = null         ## hodnota z throw
var _return_value: Variant = null
var _receiver: Variant = null       ## this právě vyhodnocené volané funkce
var _unchanged := false             ## a ??= b nechalo proměnnou být
var _unplaced := false              ## chybě ještě chybí přesný sloupec
var _built: Variant = null          ## this po konstruktoru potomka
var _frames := 0
var _structure := 0
var _joining: Array = []             ## pole, která se právě převádějí na text
var _heap: Array = []               ## vše, co se může držet navzájem; po běhu se rozpojí
var _source := ""
static var _decimal := RegEx.create_from_string("^[+-]?(?:[0-9]+\\.?[0-9]*|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")


# ---------------------------------------------------------------- kroky a chyby

## Začátek příkazu. Totéž co trace_statement() a tick(), jen bez zbytečných volání.
func step(line: int) -> bool:
	_line = line
	if _trace_statements:
		trace_statement(line)
	return tick()


func throw_error(exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		super(exception, cs, en, hint_cs, hint_en)
		_unplaced = true


## Chyba, kterou by vyhodil i Node: message je její skutečný text (e.message), hráč uvidí srozumitelnější znění.
func throw_js(type: String, message: String, cs: String, en := "", hint_cs := "", hint_en := "") -> void:
	if not _failed:
		_thrown = new_error(type, message)
		throw_error(type, cs, en if not en.is_empty() else message, hint_cs, hint_en)


func throw_value(value: Variant) -> void:
	if _failed:
		return
	var name := "Uncaught"
	var message := ""
	if value is V.JsObject and is_error(value):
		name = to_text(get_member(value, "name"))
		message = to_text(get_member(value, "message"))
		if _failed:
			return
	else:
		message = inspect(value)
	_thrown = value
	throw_error(name if not name.is_empty() else "Error", message, message, "Chybu vyhodil příkaz throw a nezachytil ji žádný catch.", "This error was thrown and no catch handled it.")


func catch_error() -> bool:
	_unplaced = false
	return super()


## Doplní chybě místo výrazu, ve kterém vznikla. Vrací null, aby šlo psát return rt.locate(self).
func locate(node: Nodes.Expr) -> Variant:
	if _unplaced:
		_unplaced = false
		_error.line = node.line
		_error.col = node.col
	return null


func new_error(type: String, message: String) -> V.JsObject:
	var out := V.JsObject.new(Builtins.error_prototype(type))
	out.kind = "Error"
	out.hide("message", message)
	_heap.append(out)
	return out


func is_error(object: V.JsObject) -> bool:
	return object.kind == "Error"


func not_a_function(call: Nodes.Call, receiver: Variant) -> void:
	var what := call.callee.describe()
	var hint_cs := "Zkontroluj jméno funkce."
	var hint_en := "Check the name of the function."
	var target := call.callee
	if target is Nodes.Chain:
		target = target.value
	if target is Nodes.Member:
		var near := Hints.closest(target.key, Builtins.keys(prototype_for(receiver)))
		if target.key == "length" or target.key == "size":
			hint_cs = "%s je vlastnost, napiš ji bez závorek." % target.key
			hint_en = "%s is a property, write it without brackets." % target.key
		elif not near.is_empty():
			hint_cs = "Nemyslíš .%s()?" % near
			hint_en = "Did you mean .%s()?" % near
		else:
			hint_cs = "Takovou metodu hodnota před tečkou nemá."
			hint_en = "The value before the dot has no such method."
	throw_js("TypeError", what + " is not a function", "%s není funkce." % what, "", hint_cs, hint_en)


## Zavolá se místo funkce, když knihovna dostane místo ní něco jiného.
func need_function(value: Variant) -> bool:
	if value is V.JsFunction:
		return true
	var shown := inspect(value)
	if value is V.JsObject:
		shown = "#<Object>"
	elif value is String:
		shown = "string \"%s\"" % value
	elif value is float:
		shown = "number " + shown
	throw_js("TypeError", shown + " is not a function", "Tady měla být funkce, přišlo %s." % shown, "A function was expected, got %s." % shown,
		"Předej jméno funkce bez závorek, nebo napiš x => ….", "Pass the function name without brackets, or write x => ….")
	return false


func fits_text(text: String) -> bool:
	if text.length() > MAX_TEXT:
		abort("Text je příliš dlouhý.", "The text is too long.")
		return false
	return true


func fits_items(count: int) -> bool:
	if count > MAX_ITEMS:
		abort("Pole je příliš velké, nejvýš smí mít %d prvků." % MAX_ITEMS, "The array is too large; the limit is %d items." % MAX_ITEMS)
		return false
	return true


## Práce s velkým polem nebo textem stojí kroky, aby cyklus nad ním nezdržel hru.
func charge(count: int) -> void:
	_steps += count >> 5


## Vstup do vnořeného pole nebo objektu; po něm vždy leave_structure().
func enter_structure() -> bool:
	_structure += 1
	if _structure > MAX_STRUCTURE:
		abort("Pole nebo objekty jsou do sebe vnořené příliš hluboko.", "The arrays or objects are nested too deeply.")
	return not _failed


func leave_structure() -> void:
	_structure -= 1


func trace_value(name: String, value: Variant, declaration: bool) -> void:
	if _trace.size() < _trace_limit:
		var type := "null" if value is Vector2i else ("array" if value is V.JsArray else type_name(value))
		trace_variable(name, type, Inspect.line(self, value), declaration)


# ---------------------------------------------------------------- nové hodnoty

func new_object() -> V.JsObject:
	var out := V.JsObject.new(Builtins.OBJECT)
	_heap.append(out)
	return out


func new_array(items: Array) -> V.JsArray:
	var out := V.JsArray.new(Builtins.ARRAY, items)
	_heap.append(out)
	return out


func new_vector(x: float, y: float) -> V.JsObject:
	var out := new_object()
	out.kind = "Vec2"
	out.proto = Builtins.VECTOR
	out.props = {"x": x, "y": y}
	return out


func make_function(node: Nodes.FunctionNode, scope: V.Scope) -> V.JsFunction:
	return _function(node.name, node, scope)


func _function(name: String, node: Nodes.FunctionNode, scope: V.Scope) -> V.JsFunction:
	var out := V.JsFunction.new(Builtins.FUNCTION)
	out.kind = "Function"
	out.name = name
	out.node = node
	out.scope = scope
	_heap.append(out)
	if not scope.kept:
		scope.kept = true
		_heap.append(scope)
	return out


func make_class(node: Nodes.ClassNode, parent: Variant, scope: V.Scope) -> V.JsFunction:
	var out := _function(node.name, node.constructor, scope)
	out.class_node = node
	out.prototype = new_object()
	out.prototype.hide("constructor", out)
	if parent != null:
		out.parent = parent
		out.derived = true
		out.proto = parent
		out.prototype.proto = prototype_of(parent)
	return out


## Objekt, ze kterého dědí instance funkce nebo třídy.
func prototype_of(function: V.JsFunction) -> V.JsObject:
	if function.prototype == null and function.node != null and not function.node.is_method:
		function.prototype = new_object()
		function.prototype.hide("constructor", function)
	return function.prototype


func define_accessor(store: Dictionary, key: String, kind: String, function: V.JsFunction) -> void:
	var accessor: V.Accessor = store[key] if store.has(key) and store[key] is V.Accessor else V.Accessor.new()
	if kind == "get":
		accessor.getter = function
	else:
		accessor.setter = function
	store[key] = accessor


# ---------------------------------------------------------------- převody

func type_name(value: Variant) -> String:
	match typeof(value):
		TYPE_NIL:
			return "undefined"
		TYPE_BOOL:
			return "boolean"
		TYPE_FLOAT:
			return "number"
		TYPE_STRING:
			return "string"
	return "function" if value is V.JsFunction else "object"


func truthy(value: Variant) -> bool:
	match typeof(value):
		TYPE_BOOL:
			return value
		TYPE_NIL, TYPE_VECTOR2I:
			return false
		TYPE_FLOAT:
			return value != 0.0 and value == value
		TYPE_STRING:
			return not value.is_empty()
	return not (value is V.JsFunction and _uncalled(value))


func short_circuits(op: String, value: Variant) -> bool:
	if op == "??":
		return not (value == null or value is Vector2i)
	return truthy(value) == (op == "||")


## me.hp bez závorek je funkce a každé porovnání s ní by tiše nevyšlo, proto to je chyba.
func _uncalled(function: V.JsFunction) -> bool:
	if function.api.is_empty():
		return false
	abort("Za %s chybí závorky ()." % _api_label(function.api), "The brackets () are missing after %s." % _api_label(function.api),
		"Napiš %s(…)." % _api_label(function.api), "Write %s(…)." % _api_label(function.api))
	return true


## Objekt převede přes jeho valueOf a toString, ostatní hodnoty vrátí beze změny.
func to_primitive(value: Variant, as_text := false) -> Variant:
	if not value is Object:
		return value
	if value is Handle:
		return "[object %s]" % value.kind
	if value is V.JsFunction and _uncalled(value):
		return null
	for name in (["toString", "valueOf"] if as_text else ["valueOf", "toString"]):
		var function: Variant = get_member(value, name)
		if _failed:
			return null
		if function is V.JsFunction:
			var out: Variant = call_function(function, value, [])
			if _failed or not out is Object:
				return out
	throw_js("TypeError", "Cannot convert object to primitive value", "Tenhle objekt nejde převést na text ani číslo.", "This object cannot be converted to a text or a number.")
	return null


func to_number(value: Variant) -> float:
	match typeof(value):
		TYPE_FLOAT:
			return value
		TYPE_BOOL:
			return 1.0 if value else 0.0
		TYPE_STRING:
			return text_to_number(value)
		TYPE_VECTOR2I:
			return 0.0
		TYPE_NIL:
			return NAN
	var plain: Variant = to_primitive(value)
	return NAN if _failed or plain is Object else to_number(plain)


static func text_to_number(source: String) -> float:
	var text := source.replace(String.chr(0xA0), " ").strip_edges()
	if text.is_empty():
		return 0.0
	if text.length() < 16 and text.is_valid_int() and text != "-0":
		return float(int(text))
	if _decimal.search(text) != null:
		var value := Num.parse(text.trim_prefix("+").trim_prefix("-"))
		return -value if text[0] == "-" else value
	if text.trim_prefix("+").trim_prefix("-") == "Infinity":
		return -INF if text[0] == "-" else INF
	var base: int = {"0x": 16, "0b": 2, "0o": 8}.get(text.left(2).to_lower(), 0)
	if base == 0 or text.length() == 2:
		return NAN
	var out := 0.0
	for c in text.substr(2).to_lower():
		var digit := Num.DIGITS.find(c)
		if digit < 0 or digit >= base:
			return NAN
		out = out * base + digit
	return out


static func to_int32(value: float) -> int:
	if not is_finite(value):
		return 0
	return wrap32(int(fmod(value, 4294967296.0)))


static func wrap32(value: int) -> int:
	var low := value & 0xFFFFFFFF
	return low - 0x100000000 if low >= 0x80000000 else low


## Celé číslo z hodnoty pro pozice a počty; nekonečno zůstane velké.
func to_whole(value: Variant, default_value := 0) -> int:
	if value == null:
		return default_value
	var number := to_number(value)
	return 0 if is_nan(number) else int(clampf(number, -1e15, 1e15))


func to_text(value: Variant) -> String:
	match typeof(value):
		TYPE_STRING:
			return value
		TYPE_FLOAT:
			return Num.to_text(value)
		TYPE_BOOL:
			return "true" if value else "false"
		TYPE_NIL:
			return "undefined"
		TYPE_VECTOR2I:
			return "null"
	var plain: Variant = to_primitive(value, true)
	return "" if _failed or plain is Object else to_text(plain)


func to_key(value: Variant) -> String:
	return value if value is String else to_text(value)


## Klíč, který je zároveň pozicí v poli, jinak -1.
static func to_position(key: String) -> int:
	return int(key) if key.length() < 10 and key.is_valid_int() and str(int(key)) == key and key[0] != "-" else -1


# ---------------------------------------------------------------- operátory

func same(a: Variant, b: Variant) -> bool:
	if typeof(a) != typeof(b):
		if a is V.JsFunction:
			_uncalled(a)
		elif b is V.JsFunction:
			_uncalled(b)
		return false
	return is_same(a, b) if a is Object else a == b


func loose_same(a: Variant, b: Variant) -> bool:
	var a_empty: bool = a == null or a is Vector2i
	var b_empty: bool = b == null or b is Vector2i
	if a_empty or b_empty:
		return a_empty and b_empty
	if typeof(a) == typeof(b):
		return same(a, b)
	if a is Object:
		a = to_primitive(a)
	if b is Object:
		b = to_primitive(b)
	if _failed:
		return false
	return a == b if typeof(a) == typeof(b) else to_number(a) == to_number(b)


func binary(op: int, a: Variant, b: Variant) -> Variant:
	match op:
		V.Op.SAME:
			return same(a, b)
		V.Op.NOT_SAME:
			return not same(a, b)
		V.Op.EQUAL:
			return loose_same(a, b)
		V.Op.NOT_EQUAL:
			return not loose_same(a, b)
		V.Op.IN:
			if not b is V.JsObject:
				throw_js("TypeError", "Cannot use 'in' operator to search for '%s' in %s" % [to_text(a), to_text(b)], "in hledá vlastnost jen v objektu nebo poli.", "in only looks inside an object or an array.",
					"Text nebo hodnotu v poli najde includes.", "Use includes to find a text or a value in an array.")
				return false
			return has_member(b, to_key(a))
		V.Op.INSTANCE_OF:
			return _instance_of(a, b)
	if a is Object:
		a = to_primitive(a)
	if b is Object:
		b = to_primitive(b)
	if _failed:
		return null
	if a is String and b is String:
		match op:
			V.Op.LESS: return a < b
			V.Op.GREATER: return a > b
			V.Op.LESS_EQUAL: return a <= b
			V.Op.GREATER_EQUAL: return a >= b
	if op == V.Op.ADD and (a is String or b is String):
		var joined := to_text(a) + to_text(b)
		return joined if fits_text(joined) else null
	return _calculate(op, to_number(a), to_number(b))


func _calculate(op: int, a: float, b: float) -> Variant:
	match op:
		V.Op.ADD: return a + b
		V.Op.SUB: return a - b
		V.Op.MUL: return a * b
		V.Op.DIV: return a / b
		V.Op.MOD: return fmod(a, b)
		V.Op.POW: return Builtins.Maths.Precise.power(a, b)
		V.Op.LESS: return a < b
		V.Op.GREATER: return a > b
		V.Op.LESS_EQUAL: return a <= b
		V.Op.GREATER_EQUAL: return a >= b
		V.Op.BIT_AND: return float(to_int32(a) & to_int32(b))
		V.Op.BIT_OR: return float(to_int32(a) | to_int32(b))
		V.Op.BIT_XOR: return float(to_int32(a) ^ to_int32(b))
		V.Op.SHIFT_LEFT: return float(wrap32(to_int32(a) << (to_int32(b) & 31)))
		V.Op.SHIFT_RIGHT: return float(to_int32(a) >> (to_int32(b) & 31))
		V.Op.SHIFT_UNSIGNED: return float((to_int32(a) & 0xFFFFFFFF) >> (to_int32(b) & 31))
	return null


func _instance_of(value: Variant, cls: Variant) -> bool:
	if not cls is V.JsFunction:
		throw_js("TypeError", "Right-hand side of 'instanceof' is not %s" % ("callable" if cls is Object else "an object"), "Vpravo od instanceof patří třída.", "Put a class right of instanceof.")
		return false
	var wanted := prototype_of(cls)
	var at: V.JsObject = value.proto if value is V.JsObject else null
	while at != null:
		if is_same(at, wanted):
			return true
		at = at.proto
	return false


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
		if key == "length":
			return float(Builtins.Texts.length(target))
		var at := to_position(key)
		if at >= 0:
			return Builtins.Texts.char_at(target, at)
	elif target == null or target is Vector2i:
		if target != null and target == V.SHORT:
			return target
		var what := "null" if target != null else "undefined"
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
	while at != null:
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
		at = at.proto
	if object is V.JsMap and key == "size":
		return float(object.entries.size())
	if key == "constructor":
		return Builtins.constructor_of(object)
	return V.MISSING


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
	elif fits_items(at + 1):
		while items.size() < at:
			items.append(V.HOLE)
		items.append(value)


func _write(object: V.JsObject, key: String, value: Variant) -> void:
	if object.frozen:
		if has_own(object, key):
			_read_only(object, key)
		else:
			_not_extensible(key)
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
	if object.hidden != null and object.hidden.has(key):
		object.hidden[key] = value
	else:
		object.props[key] = value


func _read_only(object: V.JsObject, key: String) -> void:
	throw_js("TypeError", "Cannot assign to read only property '%s' of object '%s'" % [key, _shape(object)], "Objekt je zmrazený, %s změnit nejde." % key, "The object is frozen, %s cannot be changed." % key,
		"Vytvoř změněnou kopii: { ...objekt } nebo [...pole].", "Make a changed copy: { ...object } or [...list].")


func _not_extensible(key: String) -> void:
	throw_js("TypeError", "Cannot add property %s, object is not extensible" % key, "Objekt je zmrazený, %s přidat nejde." % key, "The object is frozen, %s cannot be added." % key,
		"Vytvoř změněnou kopii: { ...objekt } nebo [...pole].", "Make a changed copy: { ...object } or [...list].")


func delete_member(target: Variant, key: String) -> bool:
	if target == null or target is Vector2i:
		throw_js("TypeError", "Cannot convert undefined or null to object", "Z null a undefined nejde nic smazat.", "Nothing can be deleted from null or undefined.")
		return false
	if not target is V.JsObject:
		return true
	if target.frozen and has_own(target, key):
		throw_js("TypeError", "Cannot delete property '%s' of %s" % [key, _shape(target)], "Objekt je zmrazený, %s smazat nejde." % key, "The object is frozen, %s cannot be deleted." % key)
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
		return range(Builtins.Texts.length(value)).map(func(i): return str(i))
	if not value is V.JsObject:
		return []
	var keys: Array = value.props.keys()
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
	var at: V.JsObject = value.proto if value is V.JsObject else null
	while at != null:
		for key in own_keys(at):
			if not key in keys:
				keys.append(key)
		at = at.proto
	return keys


func copy_props(target: V.JsObject, source: Variant, except: Dictionary) -> void:
	for key in own_keys(source):
		if not except.has(key):
			target.props[key] = get_member(source, key)
		if _failed or not tick():
			return


# ---------------------------------------------------------------- průchod a volání

func iterate(value: Variant, text := "") -> V.Cursor:
	if value is V.JsArray or value is String:
		return V.Cursor.new(value, "values")
	if value is V.JsMap:
		return V.Cursor.new(value, "entries" if value.kind == "Map" else "values")
	if value is V.JsIterator:
		return value.cursor
	var message := text + " is not iterable"
	if text.is_empty():
		text = to_text(value) if value == null or value is Vector2i else ("object" if value is Object else "%s %s" % [type_name(value), to_text(value)])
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
	while cursor != null and not _failed and cursor.next(self):
		out.append(cursor.current)
	charge(out.size())
	return out


## Hodnoty argumentů nebo prvků pole včetně ...rozbalení.
func eval_list(items: Array, scope: V.Scope, for_call := false) -> Array:
	var out := []
	for item in items:
		if item == null:
			out.append(V.HOLE)
		elif item is Nodes.Spread:
			var list: Variant = item.value.eval(self, scope)
			if not _failed:
				if for_call and not (list == null or list is Vector2i or list is V.JsArray or list is String or list is V.JsMap or list is V.JsIterator):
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
		_frames += 5
		var out: Variant = function.native.call(self, receiver, args) if _frames < MAX_FRAMES else _too_deep(function.name)
		_frames -= 5
		return null if _failed else out
	if not function.bound.is_empty():
		return call_function(function.bound[0], function.bound[1], function.bound[2] + args)
	if function.class_node != null:
		throw_js("TypeError", "Class constructor %s cannot be invoked without 'new'" % function.name, "Objekt třídy %s se vytváří přes new." % function.name, "Create an object of the class %s with new." % function.name,
			"Napiš new %s(…)." % function.name, "Write new %s(…)." % function.name)
		return null
	return _invoke(function, receiver, args, null)


func _too_deep(name: String) -> Variant:
	abort("Příliš hluboké volání funkce %s." % name, "Function %s calls itself too deeply." % name,
		"Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion.")
	return null


## Tělo hráčovy funkce. target je třída, kterou vytváří new.
func _invoke(function: V.JsFunction, receiver: Variant, args: Array, target: V.JsFunction) -> Variant:
	var node: Nodes.FunctionNode = function.node
	var frames := node.body_height + 7
	if _frames + frames > MAX_FRAMES:
		return _too_deep(node.label)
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
	for inner in node.data.functions:
		scope.vars[inner.slot] = make_function(inner, scope)
	_bind(node, scope, args)
	var out: Variant = null
	if not _failed:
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


func _bind(node: Nodes.FunctionNode, scope: V.Scope, args: Array) -> void:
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
	_frames += 3
	var out: Variant = _construct(cls, args, target) if _frames < MAX_FRAMES else _too_deep(cls.name)
	_frames -= 3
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
