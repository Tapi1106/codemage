extends "res://scripts/systems/lang/js_promises.gd"
## Interpret výukové podmnožiny JavaScriptu (docs/LANGUAGES.md). Kód přeloží js_parser.gd na strom, který se při každém
## běhu projde znovu: nejdřív příkazy mimo funkce, pak vstupní funkce hry a nakonec fronta setTimeout a queueMicrotask.

const Parser := preload("res://scripts/systems/lang/js_parser.gd")
const MAX_CONVERTED := 50000       ## hodnot při převodu do hry; jedno pole vložené mnohokrát by jinak narostlo bez mezí

var _program: Defs.FunctionNode = null
var _functions := {}                ## funkce na nejvyšší úrovni: jméno -> FunctionNode
var _converted := 0
var _quiet := false                ## převod nesmí nic zavolat, vlastnost s getterem se vynechá
var _group := 0                     ## vnoření console.group
var _counts := {}                   ## console.count
var _clocks := {}                   ## console.time
var _patterns := {}                 ## přeložené regulární výrazy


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
	_hints = 0
	_spare = 0
	_joining.clear()
	_now = 0
	_queued = 0
	_converted = 0
	_quiet = false
	_label = ""
	_group = 0
	_counts = {}
	_clocks = {}


func _call(name: String, args: Array, _opts: Dictionary) -> Variant:
	var given := args.map(from_game)
	var out: Variant = _execute(name, given)
	_drain()
	if out is V.JsPromise:
		out = out.result if out.state == V.JsPromise.DONE else null
	var value: Variant = to_game(out)
	if not _failed:
		# Paměť pomocníka zůstává v interpretu, převádět ji netřeba a mohla by obsahovat sama sebe.
		_quiet = true
		for i in args.size():
			_ref_args.append(to_game(given[i]) if not args[i] is V.JsObject else null)
		_quiet = false
	_release()
	_steps = mini(_steps, _limit)
	return value


func _execute(name: String, args: Array) -> Variant:
	var globals := V.Scope.new(_program.data.template.duplicate(), null)
	globals.kept = true
	_heap.append(globals)
	for node in _program.data.functions:
		globals.vars[node.slot] = make_function(node, globals)
	if _program.body_height > MAX_FRAMES / 2:
		deeper(_run_main.bind(globals))
	else:
		_run_main(globals)
	if _failed or name == "main":
		return null
	var function: Variant = globals.vars[_functions[name].slot]
	if not function is V.JsFunction:
		abort("%s už není funkce." % name, "%s is no longer a function." % name)
		return null
	return call_function(function, null, args)


func _run_main(globals: V.Scope) -> void:
	_frames += _program.body_height
	St.Statement.run_list(self, _program.body, globals)
	_frames -= _program.body_height


func random() -> float:
	return _rng.randi() / 4294967296.0


## Rozpojí vše, co se může držet navzájem (funkce a její proměnné, objekt v sobě), jinak by paměť po běhu zůstala obsazená.
## Paměť pomocníka přežívá mezi kroky i s tím, na co ukazuje.
func _release() -> void:
	_stop_threads()
	_microtasks.clear()
	_next_microtask = 0
	_rejected.clear()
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
		if item is Array:
			waiting.append_array(item)
			continue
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
		if item is V.Flow:
			found[item] = true
			waiting.append_array([item.value, item.returning] + item.body.get_bound_arguments())
			continue
		if item is V.Cursor:
			found[item] = true
			waiting.append_array([item.source, item.current, item.get("flow"), item.get("inner"), item.get("function")])
			continue
		if not item is V.JsObject or (item is V.JsFunction and not item.native.is_null() and item.data.is_empty()) or item.kind.begins_with(Builtins.PROTOTYPE):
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
			waiting.append(item.cursor)
		elif item is V.JsPromise:
			waiting.append(item.result)
			for reaction in item.reactions:
				waiting.append_array(reaction)
		elif item is V.JsAsyncGenerator:
			waiting.append(item.flow)
		elif item is V.JsFunction:
			waiting.append_array([item.scope, item.parent, item.fields, item.prototype] + item.data)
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
	if value is PackedInt32Array:
		var small: Variant = Big.to_int(value)
		return small if small != null else Big.to_float(value)
	if value is String:
		return Builtins.Texts.shown(value)
	if value is StringName:
		return symbol_text(value)
	if value is V.JsDate:
		return Builtins.Dates.iso(value.time) if not is_nan(value.time) else null
	if not value is V.JsObject:
		return value
	if value.kind == "Vec2":
		return _vector_of(value)
	var out: Variant = nested(5, _structure_to_game.bind(value)) if enter_structure() else null
	leave_structure()
	return null if _failed else out


func _structure_to_game(value: V.JsObject) -> Variant:
	if value is V.JsArray:
		return range(value.items.size()).map(func(i): return to_game(item_at(value.items, i)))
	if value is V.JsMap and value.kind.ends_with("Set"):
		return value.entries.keys().map(to_game)
	var out := {}
	if value is V.JsMap:
		for key in value.entries:
			out[to_game(key)] = to_game(value.entries[key])
	else:
		for key in own_keys(value):
			var item: Variant = value.props[key] if _quiet else get_member(value, key)
			if not item is V.Accessor:
				out[key] = to_game(item)
	return out


## Vector2 z objektu s čísly x a y, jinak null.
func _vector_of(value: Variant) -> Variant:
	if not value is V.JsObject:
		return null
	var x: Variant = value.props.get("x") if _quiet else get_member(value, "x")
	var y: Variant = value.props.get("y") if _quiet else get_member(value, "y")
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
