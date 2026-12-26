extends "res://scripts/systems/lang/lang_runtime.gd"
## Základ běhu Pythonu: výjimky, účtování práce, hloubka vnoření, úklid paměti a zjištění typu hodnoty.
## Vrstvy nad ním: py_equal (rovnost, hash), py_format (repr, format), py_attributes, py_calls, py_operators,
## py_actions a py_machine (instrukce). Vestavěné funkce a metody typů dostávají běh jako rt a jsou v py_type_*.gd.
##
## Nativní funkce vrací hodnotu, FAIL (výjimka je v exc), nebo CALL, když výsledek teprve spočítá rámec _top.
## Kdo potřebuje výsledek hned, zavolá call() nebo settle(); ty spustí vnořený běh.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const FAIL := O.FAIL
const DONE := O.DONE
const UNSET := O.UNSET
const CALL := O.CALL

const MAX_FRAMES := 1000            ## vnořených volání, dál je RecursionError jako v CPythonu
const ROOM := 32                    ## vnořených běhů a kolekcí v jednom vlákně, viz nested()
const MAX_ITEMS := 2000000
const MAX_TEXT := 10000000
const HEAP_CHECK := 20000

var exc: O.Exc = null               ## výjimka, která se právě šíří
var builtins := {}
var _frame: O.Frame = null          ## právě prováděný rámec
var _top: O.Frame = null            ## rámec, který dodá výsledek CALL
var _depth := 0
var _spare := 0                     ## práce, ze které ještě není celý krok
var _nest := 0
var _room := ROOM
var _heap: Array = []               ## objekty, které mohou být v cyklu; po běhu se rozpojí
var _heap_limit := HEAP_CHECK
var _place := true                  ## chyba, kterou nejde zachytit, už má řádek


# ---------------------------------------------------------------- VIRTUAL: doplní vyšší vrstvy

func enter(_fn: Variant, _args: Array, _kw: Variant = null) -> Variant:
	return FAIL


func _run(_from: O.Frame, _failing := false) -> Variant:
	return FAIL


func attribute(_object: Variant, _name: String) -> Variant:
	return FAIL


func iterate(_value: Variant) -> Variant:
	return FAIL


# ---------------------------------------------------------------- výjimky

func fail(type: Variant, message := "", info: Variant = null) -> Variant:
	return fail_with(type, [message], info)


## Výjimka s danými args. type je jméno vestavěné výjimky nebo Type.
func fail_with(type: Variant, args: Array, info: Variant = null) -> Variant:
	if not _failed:
		var out := O.Exc.new()
		out.cls = type if type is O.Type else O.types[type]
		out.args = args
		out.info = info
		exc = out
	return FAIL


## Pohltí výjimku daného druhu; false = šíří se jiná nebo běh skončil.
func caught(type: String) -> bool:
	if _failed or exc == null or not exc.cls.all.has(O.types[type]):
		return false
	exc = null
	return true


func throw_error(exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		super(exception, cs, en, hint_cs, hint_en)
		_place = false


# ---------------------------------------------------------------- práce

## Účtuje n jednoduchých průchodů uvnitř vestavěné funkce, osm je jeden krok. false = běh se zastavil.
func work(n: int) -> bool:
	_spare += n
	if _spare >= 8:
		_steps += _spare >> 3
		_spare &= 7
		if _steps >= _limit:
			return stop()
	return not _failed


func stop() -> bool:
	if not _failed:
		abort("Překročen limit kroků programu.", "The program ran out of steps.",
			"Nekončí cyklus nebo rekurze?", "Does the loop or the recursion ever end?")
		_out_of_steps = true
	return false


## Smí vzniknout kolekce s n prvky?
func roomy(n: int) -> bool:
	if n > MAX_ITEMS or n < 0:
		fail_with("MemoryError", [])
		return false
	return work(n >> 2)


func roomy_text(n: int) -> bool:
	if n > MAX_TEXT or n < 0:
		fail_with("MemoryError", [])
		return false
	return work(n >> 5)


# ---------------------------------------------------------------- hloubka

## Provede práci, která se může vnořovat do sebe (vnořený běh, výpis seznamu v seznamu). GDScript snese 1024 volání
## v jednom vlákně, proto se po ROOM vnořeních pokračuje v novém.
func nested(job: Callable) -> Variant:
	if _nest >= MAX_FRAMES:
		return fail("RecursionError", "maximum recursion depth exceeded")
	_nest += 1
	_room -= 1
	var out: Variant
	if _room <= 0 and work(400):
		var room := _room
		_room = ROOM
		out = on_fresh_stack(job)
		_room = room
	else:
		out = job.call()
	_room += 1
	_nest -= 1
	return out


## Zavolá funkci Pythonu a počká na výsledek.
func call_now(fn: Variant, args: Array, kw: Variant = null) -> Variant:
	return settle(enter(fn, args, kw))


## Dopočítá odložený výsledek.
func settle(value: Variant) -> Variant:
	if value is Vector2i and value == CALL:
		return nested(_run_top)
	return value


func _run_top() -> Variant:
	var frame := _frame
	_top.back = frame
	_top.base = true
	_top.plain = false
	var out: Variant = _run(_top)
	_frame = frame
	return out


# ---------------------------------------------------------------- paměť

## Zapamatuje si objekt, který může být součástí cyklu odkazů.
func keep(object: O.Obj) -> void:
	_heap.append(object)
	if _heap.size() > _heap_limit:
		var used := _heap.filter(func(item: O.Obj) -> bool: return item.get_reference_count() > 2)
		for item: O.Obj in _heap:
			if item.get_reference_count() <= 2 and (item is O.List or item is O.Dict):
				item.kept = false
		_heap = used
		_heap_limit = maxi(HEAP_CHECK, used.size() * 2)


## Do kolekce přibyla hodnota; když je to objekt, mohl vzniknout cyklus.
func hold(owner: O.Obj, value: Variant) -> void:
	if value is O.Obj and not owner.kept:
		owner.kept = true
		keep(owner)


## Množina objektů; samotná množina kept nemá, zapamatuje si ji podle prvního objektu.
func hold_set(owner: O.SetObj, value: Variant) -> void:
	if value is O.Obj and owner.key == null:
		owner.key = true
		keep(owner)


func new_list(items: Array) -> O.List:
	var out := O.list(items)
	out.deep = _deep(items)
	if out.deep > O.DEEP:
		out.kept = true
		keep(out)
	return out


func new_tuple(items: Array) -> O.Tuple:
	var out := O.tuple(items)
	out.deep = _deep(items)
	if out.deep > O.DEEP:
		keep(out)
	return out


## Hloubka vnoření kolekcí. Dlouhé seznamy se kontrolují jen na začátku; hluboký řetěz z nich nevznikne.
func _deep(items: Array) -> int:
	var out := 0
	for i in mini(items.size(), 8):
		var item: Variant = items[i]
		if item is O.List or item is O.Tuple or item is O.Dict:
			out = maxi(out, item.deep + 1)
	return 0 if out > O.DEEP + 1 else out


## Rozpojí všechno, co po běhu zbylo.
func release() -> void:
	exc = null
	_frame = null
	_top = null
	var heap := _heap
	_heap = []
	_heap_limit = HEAP_CHECK
	builtins = {}
	tear(heap)


static func tear(heap: Array) -> void:
	for item: O.Obj in heap:
		if item is O.List:
			item.a.clear()
		elif item is O.Dict:
			item.m.clear()
			item.odd.clear()
		elif item is O.Cell:
			item.v = null
		elif item is O.Func:
			item.globals = {}
			item.cells = []
			item.defaults = []
			item.kw_defaults = {}
		elif item is O.Generator:
			item.inner = null
			if item.frame != null:
				item.frame.r = []
				item.frame.back = null
				item.frame.generator = null
				item.frame = null
		elif item is O.Partial:
			item.fn = null
			item.args = []
		elif item is O.SetObj:
			item.m.clear()
		elif item is O.Type:
			item.ns.clear()
			item.cache.clear()
			item.children.clear()
			item.mro = []
			item.bases = []
			item.all.clear()
		elif item is O.Exc:
			item.args = []
			item.cause = null
			item.context = null
			item.info = null
		item.d = null


# ---------------------------------------------------------------- typy

static var _kinds := _kind_table()


static func _kind_table() -> Array:
	var out := []
	out.resize(TYPE_MAX)
	out[TYPE_NIL] = O.NONE
	out[TYPE_BOOL] = O.BOOL
	out[TYPE_INT] = O.INT
	out[TYPE_FLOAT] = O.FLOAT
	out[TYPE_STRING] = O.STR
	out[TYPE_VECTOR2] = O.VECTOR
	out[TYPE_PACKED_INT32_ARRAY] = O.INT
	return out


func type_of(value: Variant) -> O.Type:
	if value is O.Obj:
		return value.cls
	if value is Handle:
		return O.HANDLE[value.kind]
	return _kinds[typeof(value)]


func type_name(value: Variant) -> String:
	return type_of(value).name


func is_a(value: Variant, type: O.Type) -> bool:
	return type_of(value).all.has(type)


## Metoda, kterou si napsal hráč, jinak null. Vestavěné chování (object.__eq__) se sem nepočítá.
func hook(value: Variant, name: String) -> Variant:
	if not value is O.Obj:
		return null
	var type: O.Type = value.cls
	if not type.user:
		return null
	var found: Variant = type.find(name)
	return null if found is Vector2i or found is O.Native else found


## Hodnota bez obalu potomka: MujText("a") -> "a".
func plain(value: Variant) -> Variant:
	return value.v if value is O.Value else value


func is_int(value: Variant) -> bool:
	return value is int or value is bool or value is PackedInt32Array


## Celé číslo z hodnoty, která ho má zastupovat (index, počet). FAIL, když to nejde.
func index_of(value: Variant, message := "'%s' object cannot be interpreted as an integer") -> Variant:
	if value is int:
		return value
	if value is bool:
		return int(value)
	value = plain(value)
	if is_int(value):
		return value if not value is bool else int(value)
	var fn: Variant = hook(value, "__index__")
	if fn == null:
		return fail("TypeError", message % type_name(value) if message.contains("%s") else message)
	var out: Variant = call_now(fn, [value])
	if out is Vector2i or is_int(out):
		return out
	return fail("TypeError", "__index__ returned non-int (type %s)" % type_name(out))


## Jako index_of, ale čísla mimo 64 bitů srazí na mez.
func small_index(value: Variant, message := "'%s' object cannot be interpreted as an integer") -> Variant:
	var out: Variant = index_of(value, message)
	if out is PackedInt32Array:
		return N.MIN_INT if N.compare(out, 0) < 0 else N.MAX_INT
	return out


## Pravdivost: bool, nebo FAIL.
func truth(value: Variant) -> Variant:
	match typeof(value):
		TYPE_BOOL:
			return value
		TYPE_NIL:
			return false
		TYPE_INT:
			return value != 0
		TYPE_FLOAT:
			return value != 0.0
		TYPE_STRING:
			return value != ""
		TYPE_OBJECT:
			if not value is O.Obj:
				return true
			if value.cls.user:
				var fn: Variant = hook(value, "__bool__")
				if fn != null:
					var out: Variant = call_now(fn, [value])
					if out is bool or out is Vector2i:
						return out
					return fail("TypeError", "__bool__ should return bool, returned %s" % type_name(out))
				fn = hook(value, "__len__")
				if fn != null:
					var count: Variant = length(value)
					return count if count is Vector2i else count != 0
			if value is O.List or value is O.Tuple:
				return not value.a.is_empty()
			if value is O.Dict or value is O.SetObj:
				return not value.m.is_empty()
			if value is O.Value:
				return truth(value.v)
			if value is O.RangeObj:
				return value.count > 0
			if value is O.View:
				return not value.of.m.is_empty()
			return true
	return true


## len(): počet, nebo FAIL.
func length(value: Variant) -> Variant:
	if value is String:
		return value.length()
	if value is O.Obj:
		if value.cls.user:
			var fn: Variant = hook(value, "__len__")
			if fn != null:
				var out: Variant = call_now(fn, [value])
				if out is Vector2i:
					return out
				out = index_of(out)
				if out is int and out < 0:
					return fail("ValueError", "__len__() should return >= 0")
				return out
		if value is O.List or value is O.Tuple:
			return value.a.size()
		if value is O.Dict or value is O.SetObj:
			return value.m.size()
		if value is O.RangeObj:
			return value.count
		if value is O.View:
			return value.of.m.size()
		if value is O.Value and value.v is String:
			return value.v.length()
	return fail("TypeError", "object of type '%s' has no len()" % type_name(value))
