extends RefCounted
## Společný základ interpretů JavaScriptu, C#, Javy, C a SQL (docs/LANGUAGES.md): hlášení chyb, limity,
## záznam běhu a volání hry. Potomek doplní metody označené VIRTUAL. Nic nespouští proces ani kód Godotu.

const ELEMENTS := ["ARCANE", "FIRE", "ICE", "LIGHTNING", "EARTH", "POISON", "WIND", "LIGHT", "SHADOW"]
const ACTIONS := ["Mage.shoot", "Mage.heal", "Mage.shield", "Mage.dash", "World.summon", "Familiar.shoot"]
## Argumenty volání hry: e element, v vektor, n číslo, co stojí za otazníkem, je nepovinné.
const API := {
	"Mage.shoot": "evn?n", "Mage.heal": "n", "Mage.shield": "nn", "Mage.dash": "v", "Mage.recoverMana": "n",
	"Mage.hp": "", "Mage.maxHp": "", "Mage.mana": "", "Mage.maxMana": "", "Mage.pos": "", "Mage.facing": "",
	"World.nearestEnemy": "", "World.enemies": "", "World.time": "", "World.distance": "vv", "World.summon": "",
	"Enemy.hp": "", "Enemy.maxHp": "", "Enemy.pos": "", "Enemy.weakness": "", "Enemy.isBoss": "",
	"Familiar.pos": "", "Familiar.shoot": "evn",
	"wait": "n", "rand": "nn", "level": "",
}
## Kolikátý argument háčku výbavy je mág.
const GEAR_MAGE_ARGUMENT := {"onHit": 1, "onSpellIncoming": 1, "onCast": 1, "onDash": 0, "onTick": 0, "onEvent": 1}
const NUMBER_LIMIT := 9007199254740991 * 1.0   ## zapsané jako desetinné číslo se přečte o 1 menší
const MAX_CODE := 60000   ## velký projekt (Kniha cechu) se do 16 000 znaků nevešel bez krkolomného zkracování
const MAX_OUTPUT := 8192
const MAX_STEPS := 20000
const PROJECT_STEPS := 200000   ## strop pro projekt přes celou hru (Kniha cechu), jinde platí MAX_STEPS
const MAX_DEPTH := 256         ## vnoření volání, stejně jako v C++ (viz on_fresh_stack)
const MAX_DIAGNOSTICS := 20


## Objekt hry v ruce hráčova kódu. Stejný nepřítel je v jednom běhu vždy tentýž objekt.
class Handle extends RefCounted:
	var kind: String           ## Mage, World, Enemy nebo Familiar
	var id: int

	func _init(handle_kind: String, entity_id: int) -> void:
		kind = handle_kind
		id = entity_id


var _language := "cs"          ## jazyk hlášek
var _diagnostics: Array = []
var _statements := 0
var _compiled := false
var _allowed_api: Array = []
var _host: Callable
var _failed := false           ## běh se má co nejdřív zastavit
var _error := {}               ## diagnostika chyby běhu
var _exception := ""           ## druh chyby v řeči jazyka; prázdný nejde zachytit
var _out_of_steps := false
var _line := 1                 ## právě prováděný řádek
var _steps := 0
var _limit := 0
var _loops := 0
var _stack: Array[String] = []
var _stats := {}
var _trace: Array = []
var _trace_limit := 0
var _trace_statements := false
var _output := ""
var _printed := 0              ## kolik znaků výstupu už hra vypsala
var _input := ""
var _input_at := 0
var _ref_args: Array = []
var _rng := RandomNumberGenerator.new()
var _handles := {}
var _summoned := false
var _familiar_state: Variant = null


# ---------------------------------------------------------------- VIRTUAL: doplní potomek

## Přeloží kód. Chyby hlásí přes report(), počet příkazů zapíše do _statements.
func _compile(_code: String) -> void:
	pass


## Zavolá funkci s hodnotami hry (celá a desetinná čísla, texty, pole, slovníky, Handle, Vector2) a vrátí hodnotu
## hry. Pole předaná funkci po doběhnutí uloží do _ref_args.
func _call(_name: String, _args: Array, _opts: Dictionary) -> Variant:
	return null


## Počet parametrů funkce nebo -1, když neexistuje.
func _arity(_name: String) -> int:
	return -1


## Název vstupního bodu hry (cast, build, onHit, update, on_finish) v daném jazyce.
func _entry_name(entry: String) -> String:
	return entry


## Hláška [česky, anglicky], že program nemá vstupní bod.
func _missing_entry(entry: String) -> Array:
	return ["Program nemá funkci %s." % _entry_name(entry), "The program has no function %s." % _entry_name(entry)]


## Volání hry tak, jak ho píše hráč, například "me.shoot".
func _api_label(api: String) -> String:
	return api


## Prázdná paměť pomocníka.
func _new_familiar_state() -> Variant:
	return {}


## Převezme přeložený program jiné instance (pomocník žije dál, i když hráč kód mezitím změní).
func _copy_program(_from: RefCounted) -> void:
	pass


# ---------------------------------------------------------------- rozhraní pro hru

func compile(code: String, flags := {}, language := "cs") -> Dictionary:
	_language = language
	_diagnostics = []
	_statements = 0
	_compiled = false
	_allowed_api = flags.get("api", [])
	if code.length() > MAX_CODE:
		report(1, 1, 1, "too_long", "Program je příliš dlouhý.", "The program is too long.")
	else:
		_compile(code.replace("\r\n", "\n"))
	_compiled = not has_errors()
	return {"ok": _compiled, "diagnostics": _diagnostics.duplicate(), "statements": _statements}


func is_compiled() -> bool:
	return _compiled


func has_function(name: String) -> bool:
	return _arity(_entry_name(name)) >= 0


func count_statements(_function := "") -> int:
	return _statements


func explain_line(_number: int) -> String:
	return ""


func set_host(host: Callable) -> void:
	_host = host


func run(entry: String, args: Array, opts := {}) -> Dictionary:
	if not _compiled:
		return {"ok": false, "steps": 0, "errors": _diagnostics.duplicate(), "error_kind": "compile", "value": null,
			"return_value": null, "exception": "", "stats": {}, "output": "", "trace": [], "ref_args": []}
	_begin(opts)
	var value: Variant = null
	if not has_function(entry):
		var missing_text := _missing_entry(entry)
		abort(missing_text[0], missing_text[1])
	else:
		var values := _game_arguments(entry, args, opts)
		if not _failed:
			value = _call(_entry_name(entry), values, opts)
	_flush_output()
	var result := {"ok": not _failed, "steps": _steps, "errors": [_error] if _failed else [],
		"error_kind": "" if not _failed else ("step_limit" if _out_of_steps else "runtime"),
		"value": null if _failed else value, "return_value": null if _failed else value, "exception": _exception,
		"stats": _stats, "output": _output, "trace": _trace.duplicate(), "ref_args": _ref_args}
	if result.ok and _summoned and opts.get("keep_familiar", false):
		var session = get_script().new()
		session._language = _language
		session._allowed_api = _allowed_api.duplicate()
		session._compiled = true
		session._copy_program(self)
		session._familiar_state = session._new_familiar_state()
		session._rng.seed = _rng.randi()
		result.familiar = session
	return result


## Jeden krok vyvolaného pomocníka; finish = pomocník končí.
func familiar_step(host: Callable, finish: bool) -> Dictionary:
	set_host(host)
	var luck := _rng.randi()   # náhoda pokračuje, jinak by každý krok házel stejně
	if finish:
		return run("on_finish", [_familiar_state], {"max_steps": 4000, "seed": luck}) if has_function("on_finish") else {"ok": true, "errors": []}
	return run("update", [Handle.new("Familiar", 0), Handle.new("World", Entities.WORLD_ID), _familiar_state], {"max_steps": 4000, "seed": luck})


func _begin(opts: Dictionary) -> void:
	_failed = false
	_error = {}
	_exception = ""
	_out_of_steps = false
	_line = 1
	_steps = 0
	_limit = clampi(int(opts.get("max_steps", 10000)), 1, PROJECT_STEPS if opts.get("project", false) else MAX_STEPS)
	_loops = 0
	_stack.clear()
	_stats = {"actions": 0, "loop_iterations": 0, "recursion_depth": 0, "recursive_actions": 0, "nested_loops": false}
	_trace.clear()
	_trace_limit = int(opts.get("max_trace", 200)) if opts.get("trace", false) else 0
	_trace_statements = opts.get("trace_statements", false)
	_output = ""
	_printed = 0
	_input = str(opts.get("input", "")).replace("\r\n", "\n")
	_input_at = 0
	_ref_args = []
	_rng.seed = int(opts.get("seed", 1))
	_handles.clear()
	_summoned = false


func _game_arguments(entry: String, args: Array, opts: Dictionary) -> Array:
	var out := args.duplicate()
	var kinds := {}   # kolikátý argument je jaký objekt hry
	if entry == "cast" and args.size() == 2:
		kinds = {0: "Mage", 1: "World"}
	elif opts.get("gear_hook", false) and GEAR_MAGE_ARGUMENT.has(entry) and GEAR_MAGE_ARGUMENT[entry] < args.size():
		kinds = {GEAR_MAGE_ARGUMENT[entry]: "Mage"}
	for at: int in kinds:
		if not (args[at] is int or args[at] is float):
			abort("%d. hodnota pro %s není objekt hry." % [at + 1, _entry_name(entry)],
				"Value %d for %s is not a game object." % [at + 1, _entry_name(entry)])
			return out
		out[at] = handle(kinds[at], int(args[at]))
	return out


# ---------------------------------------------------------------- hlášení chyb

func say(cs: String, en: String) -> String:
	return cs if _language == "cs" else en


func has_errors() -> bool:
	return _diagnostics.any(func(d): return d.severity == "error")


## Chyba překladu. Řádky a sloupce od 1.
func report(line: int, col: int, length: int, code: String, cs: String, en: String, hint_cs := "", hint_en := "",
		severity := "error") -> void:
	if _diagnostics.size() < MAX_DIAGNOSTICS:
		_diagnostics.append({"line": maxi(line, 1), "col": maxi(col, 1), "length": maxi(length, 1), "severity": severity,
			"code": code, "message": say(cs, en), "hint": say(hint_cs, hint_en)})


## Chyba běhu, kterou jde v kódu zachytit. exception je její jméno v daném jazyce ("TypeError").
func throw_error(exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		_failed = true
		_exception = exception
		var message := say(cs, en)
		_error = {"line": _line, "col": 1, "length": 1, "severity": "error", "code": "runtime",
			"message": message if exception.is_empty() else exception + (": " + message if not message.is_empty() else ""),
			"hint": say(hint_cs, hint_en)}


## Chyba běhu, kterou zachytit nejde (limity, chybné použití hry).
func abort(cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	throw_error("", cs, en, hint_cs, hint_en)


## Potomek volá před spuštěním bloku catch. Vrací false, když chyba zachytit nejde.
func catch_error() -> bool:
	if not _failed or _exception.is_empty():
		return false
	_failed = false
	_error = {}
	_exception = ""
	return true


# ---------------------------------------------------------------- průběh programu

## Krok programu: volá se u každého příkazu a výrazu. false = zastavit.
func tick() -> bool:
	_steps += 1
	if _steps >= _limit and not _failed:
		abort("Překročen limit kroků programu.", "The program ran out of steps.",
			"Nekončí cyklus nebo rekurze?", "Does the loop or the recursion ever end?")
		_out_of_steps = true
	return not _failed


## GDScript snese v jednom vlákně jen 1024 vnořených volání a interpret jich na jedno volání hráčovy funkce spotřebuje víc.
## Když jich interpretu zbývá málo, pokračuje v novém vlákně s prázdným zásobníkem a volající vlákno počká,
## takže kód pořád běží jen jednou. Vrací, co vrátila práce.
static func on_fresh_stack(work: Callable) -> Variant:
	var thread := Thread.new()
	thread.start(func() -> Variant:
		Thread.set_thread_safety_checks_enabled(false)   # hlavní vlákno stojí, do scény proto smí i tohle
		return work.call())
	return thread.wait_to_finish()


func enter_function(name: String) -> bool:
	if _stack.size() >= MAX_DEPTH:
		abort("Příliš hluboké volání funkce %s." % name, "Function %s calls itself too deeply." % name,
			"Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion.")
		return false
	_stack.append(name)
	_stats.recursion_depth = maxi(_stats.recursion_depth, _stack.count(name))
	return true


func leave_function() -> void:
	_stack.pop_back()


## Cyklus: enter_loop(), po každém průchodu těla loop_pass(počet akcí před ním), nakonec leave_loop().
func enter_loop() -> void:
	_loops += 1


func loop_pass(actions_before: int) -> void:
	if _stats.actions > actions_before:
		_stats.loop_iterations += 1
		_stats.nested_loops = _stats.nested_loops or _loops > 1


func leave_loop() -> void:
	_loops -= 1


func trace_statement(line: int) -> void:
	_line = line
	if _trace_statements and _trace.size() < _trace_limit:
		_trace.append({"line": line, "statement": true})


func trace_variable(name: String, type: String, value: String, declaration: bool) -> void:
	if _trace.size() < _trace_limit:
		_trace.append({"line": _line, "name": name, "type": type, "value": value, "declaration": declaration,
			"depth": _stack.size(), "function": _stack.back() if not _stack.is_empty() else ""})


## Výstup programu. Hra dostává celé řádky.
func write(part: String) -> void:
	if _output.length() + part.length() > MAX_OUTPUT:
		abort("Výstup je příliš dlouhý.", "The output is too long.")
		return
	_output += part
	if _host.is_valid():
		var end := _output.find("\n", _printed)
		while end >= 0:
			_host.call("print", [_output.substr(_printed, end - _printed)])
			_printed = end + 1
			end = _output.find("\n", _printed)


func _flush_output() -> void:
	if _host.is_valid() and _printed < _output.length():
		_host.call("print", [_output.substr(_printed)])
		_printed = _output.length()


## Další řádek vstupu, nebo null na konci.
func read_line() -> Variant:
	if _input_at >= _input.length():
		return null
	var end := _input.find("\n", _input_at)
	if end < 0:
		end = _input.length()
	var line := _input.substr(_input_at, end - _input_at)
	_input_at = end + 1
	return line


# ---------------------------------------------------------------- volání hry

func handle(kind: String, id: int) -> Handle:
	var key := "%s:%d" % [kind, id]
	if not _handles.has(key):
		_handles[key] = Handle.new(kind, id)
	return _handles[key]


## Zavolá hru. api je klíč z API ("Mage.shoot"), object objekt před tečkou (u wait, rand a level null). Argumenty musí být
## hodnoty hry: element celé číslo, vektor Vector2. Nepřátelé se vrací jako Handle, žádný nepřítel jako null.
func api_call(api: String, object: Handle, args: Array) -> Variant:
	if _failed or not _check_api(api, args):
		return null
	match api:
		"World.distance":
			return args[0].distance_to(args[1])
		"rand":
			if args[0] > args[1] or absf(float(args[0])) > 2147483647.0 or absf(float(args[1])) > 2147483647.0:
				abort("%s potřebuje rozsah od menšího čísla k většímu." % _api_label(api),
					"%s needs a range from the smaller number to the larger one." % _api_label(api))
				return null
			return _rng.randi_range(int(args[0]), int(args[1]))
		"World.summon":
			if _stack.is_empty() or _stack.front() != _entry_name("cast") or _summoned or _arity(_entry_name("update")) != 3:
				abort("Vyvolej nejvýš jednoho pomocníka za kouzlo a přidej funkci %s se třemi parametry." % _entry_name("update"),
					"Summon at most one helper per spell and add the function %s with three parameters." % _entry_name("update"))
				return null
			_summoned = true
	if not _host.is_valid():
		abort("%s funguje jen ve hře." % _api_label(api), "%s only works in the game." % _api_label(api))
		return null
	if api in ACTIONS:
		_stats.actions += 1
		if not _stack.is_empty() and _stack.count(_stack.back()) > 1:
			_stats.recursive_actions += 1
	var value: Variant = _host.call(api, args if object == null or api == "Familiar.shoot" else [object.id] + args)
	if value is Dictionary and value.has("_error"):
		abort(str(value._error), str(value._error))
		return null
	if api == "World.nearestEnemy":
		return null if value == null or int(value) == 0 else handle("Enemy", int(value))
	if api == "World.enemies" and value is Array:
		return value.map(func(id): return handle("Enemy", int(id)))
	return value


func api_available(api: String) -> bool:
	return _allowed_api.is_empty() or api in _allowed_api or api.begins_with("Familiar.")


func _check_api(api: String, args: Array) -> bool:
	var label := _api_label(api)
	if not api_available(api):
		abort("Volání %s ještě nemáš odemčené." % label, "You have not unlocked %s yet." % label)
		return false
	var kinds: String = API[api]
	var required := kinds.find("?")
	kinds = kinds.replace("?", "")
	if args.size() > kinds.length() or args.size() < (required if required >= 0 else kinds.length()):
		abort("%s dostalo špatný počet hodnot (%d)." % [label, args.size()], "%s got the wrong number of values (%d)." % [label, args.size()])
		return false
	for i in args.size():
		var value: Variant = args[i]
		var number := value is int or value is float
		match kinds[i]:
			"v":
				if not value is Vector2 or not value.is_finite():
					abort("%s: %d. hodnota musí být směr nebo pozice." % [label, i + 1], "%s: value %d must be a direction or a position." % [label, i + 1])
					return false
			"n":
				if not number or not is_finite(float(value)) or absf(float(value)) > NUMBER_LIMIT:
					abort("%s: %d. hodnota musí být číslo." % [label, i + 1], "%s: value %d must be a number." % [label, i + 1])
					return false
			"e":
				if not number or int(value) < 0 or int(value) >= ELEMENTS.size():
					abort("%s: %d. hodnota musí být element." % [label, i + 1], "%s: value %d must be an element." % [label, i + 1])
					return false
				if not Skills.knows_element(int(value)):
					abort("Tento element ještě neumíš.", "You do not know this element yet.")
					return false
	return true
