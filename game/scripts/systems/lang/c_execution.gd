extends "res://scripts/systems/lang/c_bridge.gd"
## Jeden běh programu: rámce funkcí, kroky, záznam. Uzly programu ho dostávají jako m.

const LangBase := preload("res://scripts/systems/lang/lang_runtime.gd")
const Lower := preload("res://scripts/systems/lang/c_lower.gd")
const MAX_FRAMES := 780           ## vnořená volání GDScriptu v jednom vlákně, ten jich snese 1024
const SETUP_STEPS := 200000      ## na počáteční hodnoty statických proměnných, do kroků programu se nepočítají
const LIBRARY_FRAMES := 24        ## kolik jich potřebuje funkce knihovny
var fns: Array
var statics: Array = []

var strings := {}
var noted := {}                   ## statické proměnné, které už jsou v záznamu běhu
var tracing := false              ## zapisují se hodnoty proměnných
var watch := false                ## zapisuje se každý příkaz
var jump := ""                    ## kam míří goto
var returned: Variant = 0


func run(program: RefCounted, runtime: RefCounted, name: String, args: Array) -> Variant:
	rt = runtime
	input = Reader.new()
	input.bytes = rt._input.to_utf8_buffer()
	records = program.records
	arrays = program.arrays
	functions = program.functions
	signatures = program.signatures
	nicknames = program.nicknames
	api_names = program.api_names
	fns = program.code.functions
	var fn: Dictionary = functions[name]
	if name == "main" and args.is_empty() and fn.args.size() >= 2:
		args = [1,["./program",null]]
	if args.size() != fn.args.size():
		rt.abort("Zkontroluj počet parametrů funkce %s." % name,"Check the number of parameters of %s." % name)
		return null
	statics.resize(program.statics)
	limit = SETUP_STEPS
	for s in program.code.setup:
		if s.has_method("place"):
			s.place(self,statics)
	for s in program.code.setup:
		# Statické proměnné funkcí se do záznamu dostanou, až k nim program dojde.
		tracing = rt._trace_limit > 0 and s.name != ""
		watch = rt._trace_statements and s.name != ""
		s.run(self,statics)
		if halt:
			return null
	limit = rt._limit
	tracing = rt._trace_limit > 0
	watch = rt._trace_statements
	steps = 0
	effort = 0
	var values := []
	for i in args.size():
		values.append(import_value(fn.params[i],args[i]))
	var result: Variant = invoke(fn.id,values)
	_run_hooks()
	flush_text()
	rt._steps = mini(steps,limit)
	halt = rt._failed
	var value: Variant = status if exited else export_value(fn.t,result,true)
	if not halt and not exited:
		_export_arguments(fn,args,values)
	_check_leaks()
	return value


## Funkce z atexit, poslední přidaná první.
func _run_hooks() -> void:
	while hooks and not rt._failed:
		halt = false
		steps += 1
		if steps >= limit:
			pause(line)
		var hook := checked_target(hooks.pop_back(),"@hook")
		if not halt:
			invoke(hook,[])
	halt = rt._failed


func _export_arguments(fn: Dictionary, args: Array, values: Array) -> void:
	for i in args.size():
		var t: String = fn.params[i]
		var v: Variant = args[i]
		if v is Array and pointer(t):
			v = export_array(values[i],sub(t),v.size())
			if is_same(args[i],rt._familiar_state):
				rt._familiar_state = v
		elif v is String and t in ["char*","char!*"]:
			v = c_string(values[i])
		elif v is Object and "id" in v:
			v = v.id
		rt._ref_args.append(v)


func _check_leaks() -> void:
	if halt or heap.is_empty():
		return
	var lines := PackedStringArray()
	for where in heap.values():
		if str(where) not in lines:
			lines.append(str(where))
		if lines.size() == 8:
			break
	fail_at(heap.values()[0],"Neuvolněná paměť. Počet bloků: %d. Řádky: %s." % [heap.size(),", ".join(lines)],
		"Memory leak. Blocks: %d. Lines: %s." % [heap.size(),", ".join(lines)],
		"Pro každý blok zavolej free.","Call free for each block.")


# ---------------------------------------------------------------- volání funkcí

## Zavolá funkci číslo id. types jsou typy hodnot navíc pro parametry za ... .
func invoke(id: int, args: Array, types := []) -> Variant:
	var fn: Lower.Function = fns[id] if id > 0 and id < fns.size() else null
	if fn == null:
		fail("Neplatný ukazatel na funkci.","Invalid function pointer.")
		return 0
	if fn.library:
		call_types = types
		call_format = {}
		if fn.game:
			return game_call(fn.name,args)
		var v: Variant = callv(StringName(fn.library),args)
		return convert_to(v,FLOAT) if fn.single else v
	if halt:
		return 0
	rt._line = line
	if not rt.enter_function(fn.name):
		halt = true
		return 0
	var before := frames
	var result: Variant
	if frames+fn.height+LIBRARY_FRAMES > MAX_FRAMES:
		# Dochází zásobník GDScriptu, další volání poběží v novém vlákně.
		frames = fn.height
		result = LangBase.on_fresh_stack(_enter.bind(fn,args,types))
	else:
		frames += fn.height
		result = _enter(fn,args,types)
	frames = before
	rt.leave_function()
	return result


func _enter(fn: Lower.Function, args: Array, types: Array) -> Variant:
	var mark := locals.size()
	var f := []
	f.resize(fn.slots)
	for i in fn.params.size():
		var param: Array = fn.params[i]
		var v: Variant = args[i]
		if param[1] >= 0:
			var p := alloc(param[2])
			if param[1] == RECORD:
				put_bytes(p,v.bytes,v.init)
			elif not halt:
				write(p,param[1],v)
			v = p
		f[param[0]] = v
	if fn.extra >= 0:
		f[fn.extra] = [args.slice(fn.params.size()),types]
	for s in fn.before:
		s.run(self,f)
	returned = null
	var flow: int = fn.body.run(self,f) if not halt else 0
	unwind(mark)
	if halt:
		return 0
	var result: Variant = returned
	returned = null
	if flow != 3 and not fn.is_void:
		if fn.name == "main":
			return 0
		fail("Funkce %s skončila bez return." % fn.name,"The function %s ended without return." % fn.name)
	return 0 if result == null else result


## Ověří ukazatel na funkci před voláním. signature je typ, podle kterého se volá.
func checked_target(id: int, signature_id: String) -> int:
	if id <= 0 or id >= fns.size() or fns[id] == null:
		if id == 0:
			fail("Voláš funkci přes NULL.","Calling a function through NULL.","Nejdřív do ukazatele ulož funkci.","Store a function in the pointer first.")
		else:
			fail("Neplatný ukazatel na funkci.","Invalid function pointer.")
	elif not _callable_as(fns[id].signature,signature_id):
		fail("Nesouhlasí typ ukazatele na funkci.","Incompatible function pointer.")
	return id


## Volání přes ukazatel int (*f)(): počet a typy hodnot jde ověřit až proti skutečné funkci.
func open_call(id: int, values: Array, types: Array) -> Variant:
	var fn: Dictionary = functions[fns[id].name]
	var count: int = fn.params.size()
	if values.size() < count or (values.size() > count and not fn.variadic):
		fail("Funkce %s čeká argumentů: %d, dostává: %d." % [fn.name,count,values.size()],"Function %s expects %d arguments, got %d." % [fn.name,count,values.size()])
		return 0
	for i in count:
		var want := type_code(fn.params[i])
		var have := type_code(types[i])
		if fn.params[i] == "?" or not (want == have or (want < FLOAT and have < FLOAT and WIDTHS[want] <= WIDTHS[have])) or (want == RECORD and plain(fn.params[i]) != plain(types[i])):
			fail("Funkce %s čeká %s, dostává %s." % [fn.name,label(fn.params[i]),label(types[i])],"Function %s expects %s, got %s." % [fn.name,label(fn.params[i]),label(types[i])])
			return 0
		values[i] = convert_to(values[i],want,have)
	return invoke(id,values,types.slice(count))


## Ukazatele různých typů mají stejný tvar, čísla musí souhlasit.
func _callable_as(own: String, used: String) -> bool:
	if own == used:
		return true
	var a: Dictionary = signatures[own]
	var b: Dictionary = signatures[used]
	if a.get("open",false) or b.get("open",false):
		return _same_shape(a.t,b.t)
	if a.params.size() != b.params.size() or not _same_shape(a.t,b.t) or a.get("variadic",false) != b.get("variadic",false):
		return false
	for i in a.params.size():
		if not _same_shape(a.params[i],b.params[i]):
			return false
	return true


func _same_shape(x: String, y: String) -> bool:
	return plain(x) == plain(y) or (pointer(x) and pointer(y))


# ---------------------------------------------------------------- kroky a záznam

## Došly kroky, nebo se zapisuje každý příkaz.
func pause(where: int) -> void:
	line = where
	if steps >= limit:
		if not halt:
			steps = limit
			rt._steps = limit-1
			rt._line = where
			rt.tick()
			halt = true
	elif watch:
		rt.trace_statement(where)


func trace_assign(where: int, name: String, type: String, v: Variant, declaration := false) -> void:
	if name and rt._trace.size() < rt._trace_limit:
		rt._line = where
		rt.trace_variable(name,label(type),display(v,type),declaration)


func display(v: Variant, t: String) -> String:
	if type_code(t) in [RECORD,ARRAY]:
		return label(t)
	if pointer(t):
		return "NULL" if v == 0 else "#%d+%d" % [v >> 32,v & MASK]
	return str(v)


func outside(i: int, count: int) -> void:
	fail("Index %d je mimo pole, platí 0 až %d." % [i,count-1],"Index %d is outside the array, use 0 to %d." % [i,count-1],
		"Zkontroluj index a délku pole.","Check the index and array length.")


## Zápisy složené hodnoty do připravené nulové paměti, viz Lower._items.
func set_items(p: int, items: Array, f: Array) -> void:
	for item in items:
		if halt:
			return
		var where: int = p+item[0]
		if item[1] == ARRAY:
			put_bytes(where,item[3])
			continue
		var v: Variant = item[2].ev(self,f)
		if halt:
			return
		line = item[2].line
		if item[4]:
			store_bits(where,item[5],item[4],v)
		elif item[1] == RECORD:
			put_bytes(where,v.bytes,v.init)
		else:
			write(where,item[1],v)
