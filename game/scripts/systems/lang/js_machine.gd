extends "res://scripts/systems/lang/lang_runtime.gd"
## Chování hodnot JavaScriptu za běhu: chyby, tvorba objektů, převody a operátory. Vlastnosti a volání přidává js_members.gd.
## Uzly programu (js_nodes.gd, js_statements.gd) a knihovna (js_builtins.gd a další) dostávají tenhle objekt jako rt.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Nodes := preload("res://scripts/systems/lang/js_nodes.gd")
const Defs := preload("res://scripts/systems/lang/js_definitions.gd")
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


# ---------------------------------------------------------------- doplní potomek

func prototype_for(_value: Variant) -> V.JsObject:
	return null


func get_member(_target: Variant, _key: String) -> Variant:
	return null


func has_member(_object: V.JsObject, _key: String) -> bool:
	return false


func call_function(_function: V.JsFunction, _receiver: Variant, _args: Array) -> Variant:
	return null


func inspect(_value: Variant, _levels := Inspect.MAX_LEVEL) -> String:
	return ""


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


func make_function(node: Defs.FunctionNode, scope: V.Scope) -> V.JsFunction:
	return _function(node.name, node, scope)


func _function(name: String, node: Defs.FunctionNode, scope: V.Scope) -> V.JsFunction:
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


func make_class(node: Defs.ClassNode, parent: Variant, scope: V.Scope) -> V.JsFunction:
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
