extends "res://scripts/systems/lang/js_machine.gd"
## Interpret výukové podmnožiny JavaScriptu (docs/LANGUAGES.md). Kód přeloží js_parser.gd na strom, který se při každém
## běhu projde znovu: nejdřív příkazy mimo funkce, pak vstupní funkce hry a nakonec fronta setTimeout a queueMicrotask.

const Parser := preload("res://scripts/systems/lang/js_parser.gd")
const MAX_CONVERTED := 100000       ## hodnot při převodu do hry; jedno pole vložené mnohokrát by jinak narostlo bez mezí

var _program: Nodes.FunctionNode = null
var _functions := {}                ## funkce na nejvyšší úrovni: jméno -> FunctionNode
var _microtasks: Array = []
var _timers: Array = []             ## [čas v ms, pořadí, funkce, argumenty, objekt pro clearTimeout]
var _now := 0
var _queued := 0
var _converted := 0


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for item in _heap:  # metodu už rušený objekt zavolat nejde
			item.clear()


# ---------------------------------------------------------------- program

func _compile(code: String) -> void:
	_source = code
	var parser := Parser.new()
	_program = parser.parse(code, self)
	_functions = parser.functions
	_statements = parser.statements


func _copy_program(from: RefCounted) -> void:
	_program = from._program
	_functions = from._functions
	_source = from._source
	_statements = from._statements


## Program "main" jsou příkazy mimo funkce, ty má každý kód.
func _arity(name: String) -> int:
	if name == "main":
		return 0
	return _functions[name].params.size() if _functions.has(name) else -1


func _entry_name(entry: String) -> String:
	return "onFinish" if entry == "on_finish" else entry


func count_statements(function := "") -> int:
	return _functions[function].statements if _functions.has(function) else _statements


func _new_familiar_state() -> Variant:
	return new_object()


# ---------------------------------------------------------------- běh

func _begin(opts: Dictionary) -> void:
	super(opts)
	_unchanged = false
	_unplaced = false
	_frames = 0
	_structure = 0
	_joining.clear()
	_now = 0
	_queued = 0
	_converted = 0


func _call(name: String, args: Array, _opts: Dictionary) -> Variant:
	var given := args.map(from_game)
	var out: Variant = _execute(name, given)
	_drain()
	var value: Variant = to_game(out)
	if not _failed:
		_ref_args = given.map(to_game)
	_release()
	_steps = mini(_steps, _limit)
	return value


func _execute(name: String, args: Array) -> Variant:
	var globals := V.Scope.new(_program.data.template.duplicate(), null)
	globals.kept = true
	_heap.append(globals)
	for node in _program.data.functions:
		globals.vars[node.slot] = make_function(node, globals)
	_frames = _program.body_height
	St.Statement.run_list(self, _program.body, globals)
	if _failed or name == "main":
		return null
	var function: Variant = globals.vars[_functions[name].slot]
	if not function is V.JsFunction:
		abort("%s už není funkce." % name, "%s is no longer a function." % name)
		return null
	return call_function(function, null, args)


## Fronta událostí: nejdřív queueMicrotask v pořadí zařazení, pak časovač s nejbližším časem. Čas se nečeká, jen posouvá.
func _drain() -> void:
	while tick():
		if not _microtasks.is_empty():
			call_function(_microtasks.pop_front(), null, [])
			continue
		if _timers.is_empty():
			_steps -= 1
			break
		charge(_timers.size())
		var next: Array = _timers[0]
		for timer in _timers:
			if timer[0] < next[0] or (timer[0] == next[0] and timer[1] < next[1]):
				next = timer
		_timers.erase(next)
		_now = next[0]
		call_function(next[2], next[4], next[3])


func add_microtask(function: V.JsFunction) -> void:
	if fits_items(_microtasks.size() + 1):
		_microtasks.append(function)


func add_timer(function: V.JsFunction, delay: int, args: Array) -> V.JsObject:
	var out := new_object()
	out.kind = "Timeout"
	if fits_items(_timers.size() + 1):
		_timers.append([_now + delay, _queued, function, args, out])
		_queued += 1
	return out


func drop_timer(which: Variant) -> void:
	if which is V.JsObject:
		_timers = _timers.filter(func(timer): return not is_same(timer[4], which))


func random() -> float:
	return _rng.randi() / 4294967296.0


## Rozpojí vše, co se může držet navzájem (funkce a její proměnné, objekt v sobě), jinak by paměť po běhu zůstala obsazená.
## Paměť pomocníka přežívá mezi kroky i s tím, na co ukazuje.
func _release() -> void:
	_microtasks.clear()
	_timers.clear()
	_joining.clear()
	_receiver = null
	_return_value = null
	_built = null
	_thrown = null
	var kept := _reachable(_familiar_state) if _familiar_state is V.JsObject else {}
	for item in _heap:
		if not kept.has(item):
			item.clear()
	_heap = kept.keys()


func _reachable(from: Variant) -> Dictionary:
	var found := {}
	var waiting := [from]
	while not waiting.is_empty():
		var item: Variant = waiting.pop_back()
		if not item is Object or found.has(item):
			continue
		if item is V.Accessor:
			waiting.append_array([item.getter, item.setter])
			continue
		if item is V.Scope:
			found[item] = true
			waiting.append_array(item.vars)
			waiting.append(item.parent)
			continue
		# Zmrazené vestavěné objekty jsou společné všem běhům a uklízet se nesmějí.
		if not item is V.JsObject or (item is V.JsFunction and not item.native.is_null()) or item.kind.begins_with(Builtins.PROTOTYPE):
			continue
		found[item] = true
		waiting.append_array(item.props.values())
		waiting.append(item.proto)
		for store in [item.hidden, item.privates]:
			if store != null:
				waiting.append_array(store.values())
		if item is V.JsArray:
			waiting.append_array(item.items)
		elif item is V.JsMap:
			waiting.append_array(item.entries.keys())
			waiting.append_array(item.entries.values())
		elif item is V.JsIterator:
			waiting.append(item.cursor.source)
		elif item is V.JsFunction:
			waiting.append_array([item.scope, item.parent, item.fields, item.prototype])
			if not item.bound.is_empty():
				waiting.append_array([item.bound[0], item.bound[1]] + item.bound[2])
	return found


# ---------------------------------------------------------------- hodnoty hry

func from_game(value: Variant) -> Variant:
	match typeof(value):
		TYPE_NIL:
			return V.NULL
		TYPE_INT, TYPE_FLOAT:
			return float(value)
		TYPE_BOOL, TYPE_STRING:
			return value
		TYPE_STRING_NAME:
			return str(value)
		TYPE_VECTOR2, TYPE_VECTOR2I:
			return new_vector(value.x, value.y)
		TYPE_DICTIONARY:
			var out := new_object()
			if enter_structure():
				for key in value:
					out.props[str(key)] = from_game(value[key])
			leave_structure()
			return out
	if value is Array or typeof(value) >= TYPE_PACKED_BYTE_ARRAY:
		var items := []
		if enter_structure():
			for item in value:
				items.append(from_game(item))
		leave_structure()
		return new_array(items)
	return value if value is Handle or value is V.JsObject else V.NULL


## Celé číslo dostane hra jako int, undefined i null jako null, Map a objekt jako slovník.
func to_game(value: Variant) -> Variant:
	_converted += 1
	if _converted > MAX_CONVERTED:
		abort("Výsledek je příliš velký.", "The result is too large.")
	if _failed or value == null or value is Vector2i or value is V.JsFunction:
		return null
	if value is float:
		return int(value) if value == floorf(value) and absf(value) <= V.MAX_SAFE else value
	if not value is V.JsObject:
		return value
	if value.kind == "Vec2":
		return _vector_of(value)
	var out: Variant = null
	if enter_structure():
		if value is V.JsArray:
			out = range(value.items.size()).map(func(i): return to_game(item_at(value.items, i)))
		elif value is V.JsMap and value.kind == "Set":
			out = value.entries.keys().map(to_game)
		elif value is V.JsMap:
			out = {}
			for key in value.entries:
				out[to_game(key)] = to_game(value.entries[key])
		else:
			out = {}
			for key in own_keys(value):
				out[key] = to_game(get_member(value, key))
	leave_structure()
	return null if _failed else out


## Vector2 z objektu s čísly x a y, jinak null.
func _vector_of(value: Variant) -> Variant:
	if not value is V.JsObject:
		return null
	var x: Variant = get_member(value, "x")
	var y: Variant = get_member(value, "y")
	return Vector2(x, y) if x is float and y is float else null


## Volání hry z vestavěné funkce (me.shoot, wait…).
func call_game(api: String, object: Variant, args: Array) -> Variant:
	var kinds: String = API[api]
	var optional := kinds.find("?")
	kinds = kinds.replace("?", "")
	while optional >= 0 and args.size() > optional and args.back() == null:
		args.pop_back()
	var given := []
	for i in args.size():
		var value: Variant = args[i]
		if value is V.JsFunction and _uncalled(value):
			return null
		match kinds.substr(i, 1):
			"v":
				value = _vector_of(value)
			"e":
				value = int(value) if value is float and value == floorf(value) and absf(value) < 100.0 else -1
			_:
				value = to_game(value) if value is float else null
		given.append(value)
	var out: Variant = api_call(api, object if object is Handle else null, given)
	if _failed or (out == null and api != "World.nearestEnemy"):
		return null
	return from_game(out)
