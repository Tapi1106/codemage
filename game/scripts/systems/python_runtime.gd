extends "res://scripts/systems/lang/py_machine.gd"
## Python 3.12 ve hře: překlad souborů hráče, moduly a převod hodnot mezi hrou a programem.
## Postup: py_lexer a py_parser udělají strom, py_symbols určí, čí je která proměnná, py_compiler vyrobí instrukce
## (py_ops) a py_machine je provádí. Každý běh má vlastní moduly, objekty a soubory; přeložený program je společný.

const Parser := preload("res://scripts/systems/lang/py_parser.gd")
const Symbols := preload("res://scripts/systems/lang/py_symbols.gd")
const Compiler := preload("res://scripts/systems/lang/py_compiler.gd")
const Functions := preload("res://scripts/systems/lang/py_functions.gd")
const Library := preload("res://scripts/systems/lang/py_modules.gd")
const Advice := preload("res://scripts/systems/lang/py_advice.gd")
const MAX_RUN_STEPS := 200000
const LIBRARY_STEPS := 1000000      ## import knihovny se do kroků programu nepočítá
const MAX_MADE_CODE := 400


## Jeden soubor programu. Instrukce se překládají, až když je běh potřebuje; varianta určuje, co zapisují navíc.
class Source extends RefCounted:
	var body: Array
	var symbols: Symbols
	var scope: Symbols.Scope
	var codes := {}                 ## varianta -> O.Code


static var _library_code := {}      ## jméno modulu -> přeložený zdroj z py_stdlib.gd
static var _made_code := {}         ## text -> funkce, kterou knihovna složila za běhu

var modules := {}
var files := {}                     ## soubory, které program vidí: cesta -> text
var open_files: Array = []
var clock_time := 0.0
var declared := 0                   ## třídy založené knihovnou v tomto běhu, viz _declare v py_modules.gd
var _sources := {}                  ## cesta -> Source
var _entries := {}                  ## funkce na nejvyšší úrovni main.py -> uzel def
var _explanations := {}
var _variant := 0
var _ran_main := false
var _kept_handles := {}
var _session := false               ## pomocník: moduly a stav žijí mezi jednotlivými běhy


# ---------------------------------------------------------------- překlad

func compile(code: String, flags := {}, language := "cs") -> Dictionary:
	_sources = {}
	_entries = {}
	_explanations = {}
	var result: Dictionary = super(code, flags, language)
	for diagnostic: Dictionary in result.diagnostics:
		if not diagnostic.has("file"):
			diagnostic.file = "main.py"
	return result


func _compile(code: String) -> void:
	var texts: Dictionary = CompilerBackend.split_files(code)
	if texts.size() == 1 and texts.has("main.cpp") and texts["main.cpp"] == code:
		texts = {"main.py": code}
	if not texts.has("main.py"):
		report(1, 1, 1, "SyntaxError", "Chybí main.py.", "Missing main.py.", "Přidej hlavní soubor.", "Add the main file.")
		return
	for path: String in texts:
		if not on_fresh_stack(_read_source.bind(path, texts[path])):
			return


func _read_source(path: String, text: String) -> bool:
	var parser := Parser.new(self, path)
	var source := Source.new()
	source.body = parser.parse(text)
	if not parser.failed:
		source.symbols = Symbols.new(parser)
		source.scope = source.symbols.read(source.body)
	if parser.failed:
		return false
	source.symbols.parser = null
	_sources[path] = source
	_statements += parser.count
	if path == "main.py":
		_explanations = parser.explanations
		for node: Parser.Ast in source.body:
			if node.t == "def":
				_entries[node.a] = node
	return true


func _copy_program(other: RefCounted) -> void:
	_sources = other._sources
	_entries = other._entries
	_explanations = other._explanations
	_statements = other._statements


func _arity(name: String) -> int:
	if _entries.has(name):
		return _entries[name].b.size()
	return 0 if name in ["", "main"] and _sources.has("main.py") else -1


func count_statements(function := "") -> int:
	return _entries[function].count if _entries.has(function) else _statements


func explain_line(line: int) -> String:
	if not _explanations.has(line):
		return ""
	match _explanations[line]:
		"assign":
			return say("Uloží hodnotu výrazu.", "Store the value of the expression.")
		"return":
			return say("Vrátí výsledek funkce.", "Return the function result.")
	return say("Provede příkaz.", "Execute the statement.")


# ---------------------------------------------------------------- běh

func run(entry: String, args: Array, opts := {}) -> Dictionary:
	files = opts.get("files", {}).duplicate()
	open_files = []
	var result: Dictionary = super(entry, args, opts)
	save_files()
	open_files = []
	for diagnostic: Dictionary in result.errors:
		if not diagnostic.has("file"):
			diagnostic.file = "main.py"
	result.files = files
	if not _session:
		_forget()
	return result


func familiar_step(host: Callable, finish: bool) -> Dictionary:
	var result: Dictionary = super(host, finish)
	if finish or not result.ok:
		_forget()
	return result


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:   # volat jde už jen statické funkce
		for module: O.Module in modules.values():
			module.d.clear()
		tear(_heap)


func _forget() -> void:
	for module: O.Module in modules.values():
		module.d.clear()
	modules = {}
	_twins = {}
	virtual_children = {}
	release()


func _call(entry: String, args: Array, opts: Dictionary) -> Variant:
	_limit = clampi(int(opts.get("max_steps", 10000)), 1, MAX_RUN_STEPS)
	_variant = (Compiler.TRACE if _trace_limit > 0 else 0) | (Compiler.GAME if _host.is_valid() else 0)
	_spare = 0
	_depth = 0
	_deepest = 0
	_nest = 0
	_room = ROOM
	_place = true
	_frame = null
	exc = null
	_ran_main = false
	if modules.is_empty():
		builtins = Functions.names()
		clock_time = 0.0
		declared = 0
	var values: Array = args.map(to_python)
	var value: Variant = null
	var main: Variant = settle(import_module("__main__"))
	if not main is Vector2i and entry != "" and not (entry == "main" and (_ran_main or not main.d.has("main"))):
		value = call_now(main.d.get(entry), values) if main.d.has(entry) else unknown_name(entry)
	if exc != null and not _failed:
		_finish_exception()
		value = null
	if not _failed:
		value = to_game(value)
		_ref_args = values.map(to_game)
		if exc != null:
			_finish_exception()
	_stats.recursion_depth = maxi(_deepest, _stats.recursion_depth)
	return value


func start(fn: O.Func, r: Array) -> Variant:
	_ran_main = _ran_main or fn.code.watched
	return super(fn, r)


## Nezachycená výjimka ukončí program. exit() bez chyby je úspěch.
func _finish_exception() -> void:
	var error := exc
	exc = null
	if error.cls.all.has(O.types.SystemExit):
		var code: Variant = error.args[0] if error.args.size() == 1 else null
		if code == null or is_same(code, 0) or is_same(code, false) or is_same(code, ""):
			return
	var text: Variant = text_of(error)
	exc = null
	if _failed:
		return
	var advice: Array = Advice.explain(self, error, str(text) if text is String else "")
	var name := error.cls.name
	throw_error(name, _with_reason(text, advice[0]), _with_reason(text, advice[1]), advice[2], advice[3])
	_place = true
	_error.line = maxi(error.line, 1)
	_error.file = error.file if error.file != "" else "main.py"


## Původní zpráva Pythonu a za ní vysvětlení v jazyce hry.
static func _with_reason(text: Variant, reason: String) -> String:
	var original := str(text).replace("\n", " ") if text is String else ""
	if original == "" or reason == "":
		return original + reason
	return original + (" " if original[-1] in ".!?:" else ". ") + reason


func save_files() -> void:
	for file: Object in open_files:
		file.save(self)


# ---------------------------------------------------------------- moduly

func import_module(name: String) -> Variant:
	if modules.has(name):
		return modules[name]
	var path := _module_path(name)
	if path != "":
		return _run_module(name, path)
	if _sources.keys().any(func(file: String) -> bool: return file.begins_with(name.replace(".", "/") + "/")):
		modules[name] = O.module(name, {"__name__": name, "__path__": O.list([])})
		return _bind_parent(modules[name])
	return _library(name)


func _code_of(path: String, name: String) -> O.Code:
	var source: Source = _sources[path]
	if not source.codes.has(_variant):
		source.codes[_variant] = on_fresh_stack(func() -> O.Code: return Compiler.new(source.symbols, path, _variant).module(source.body, source.scope, name))
	return source.codes[_variant]


func _module_path(name: String) -> String:
	if name == "__main__":
		return "main.py"
	for path: String in [name.replace(".", "/") + ".py", name.replace(".", "/") + "/__init__.py"]:
		if _sources.has(path):
			return path
	return ""


func _run_module(name: String, path: String) -> Variant:
	if name.contains("."):
		var parent: Variant = settle(import_module(name.get_base_dir() if name.contains("/") else name.left(name.rfind("."))))
		if parent is Vector2i:
			return parent
	var code := _code_of(path, name)
	var module := O.module(name, {"__name__": name, "__file__": path, "__doc__": code.doc})
	module.path = path
	modules[name] = module
	if name == "__main__":
		for value: Variant in code.registers:
			if value is O.Code and value.name == "main" and value.kind == "def":
				value.watched = true
				value.plain = false
	return after(_execute(code, module), func(_out: Variant) -> Variant: return _bind_parent(module), func() -> Variant:
		if name != "__main__":       # jména hlavního souboru ještě poslouží radě k chybě
			modules.erase(name)
		return FAIL)


## Připraví rámec s tělem modulu.
func _execute(code: O.Code, module: O.Module) -> Variant:
	var fn := O.Func.new()
	fn.cls = O.FUNCTION
	fn.name = "<module>"
	fn.qualname = fn.name
	fn.code = code
	fn.globals = module.d
	var out: Variant = start(fn, code.registers.duplicate())
	if out is Vector2i and out == CALL:
		_top.space = module.d
	return out


func _bind_parent(module: O.Module) -> O.Module:
	var dot := module.name.rfind(".")
	if dot >= 0 and modules.has(module.name.left(dot)):
		modules[module.name.left(dot)].d[module.name.substr(dot + 1)] = module
	return module


## Modul knihovny: hotové funkce z py_modules.gd a zdroj v Pythonu z py_stdlib.gd.
func _library(name: String) -> Variant:
	var content: Variant = Library.content(self, name)
	if content == null:
		return fail("ModuleNotFoundError", "No module named '%s'" % name, name)
	content["__name__"] = name
	var module := O.module(name, content)
	modules[name] = module
	var code := library_code(name)
	if code != null:
		var depth := _depth
		var deepest := _deepest
		_depth = 0
		var out: Variant = unpaid(func() -> Variant: return settle(_execute(code, module)))
		_depth = depth
		_deepest = deepest
		if out is Vector2i:
			modules.erase(name)
			return out
	return _bind_parent(module)


## Provede práci knihovny, která se do kroků programu nepočítá.
func unpaid(job: Callable, most := LIBRARY_STEPS) -> Variant:
	var before := [_steps, _spare, _limit]
	_limit = most + _steps
	var out: Variant = job.call()
	if not _out_of_steps:
		_steps = before[0]
		_spare = before[1]
	_limit = before[2]
	return out


static func library_code(name: String) -> O.Code:
	if not _library_code.has(name):
		var text: String = Library.source(name)
		if text == "":
			return null
		_library_code[name] = on_fresh_stack(_compile_library.bind(name, text))
	return _library_code[name]


## Funkce, kterou si knihovna složila jako text (metody dataclass, namedtuple). `names` jsou její globální jména.
func define(text: String, names: Dictionary, name: String) -> Variant:
	if not work(text.length()):
		return FAIL
	if not _made_code.has(text):
		if _made_code.size() >= MAX_MADE_CODE:
			_made_code.clear()
		_made_code[text] = on_fresh_stack(_compile_library.bind(name, text))
	var module := O.module(name, names)
	return after(_execute(_made_code[text], module), func(_out: Variant) -> Variant: return module.d[name])


static func _compile_library(name: String, text: String) -> O.Code:
	var log := new_log()
	var parser := Parser.new(log, "<%s>" % name)
	var body := parser.parse(text)
	var symbols := Symbols.new(parser)
	var scope := symbols.read(body) if not parser.failed else null
	if parser.failed:
		push_error("Knihovna Pythonu %s: %s" % [name, log._diagnostics])
		return O.Code.new()
	return Compiler.new(symbols, "<%s>" % name, 0, true).module(body, scope, name)


static func new_log() -> RefCounted:
	return load("res://scripts/systems/lang/lang_runtime.gd").new()


# ---------------------------------------------------------------- hodnoty hry

## Hodnota hry jako hodnota Pythonu. Co už je z Pythonu (stav pomocníka), zůstane.
func to_python(value: Variant) -> Variant:
	if value is Dictionary:
		var out := O.dict()
		for key: Variant in value:
			dict_set(out, to_python(key), to_python(value[key]))
		return out
	if value is StringName or value is NodePath:
		return str(value)
	if value is Array or typeof(value) >= TYPE_PACKED_BYTE_ARRAY:
		return new_list(Array(value).map(to_python))
	return value


## Hodnota Pythonu jako hodnota hry: kolekce -> Array, slovník a objekt -> Dictionary.
func to_game(value: Variant, level := 0) -> Variant:
	if level > 48:
		fail("RecursionError", "the result is nested too deeply")
		return null
	if value is PackedInt32Array:
		return N.Big.to_float(value)
	if not value is O.Obj:
		return value
	if value is O.Value:
		return value.v
	if value is O.List or value is O.Tuple or value is O.SetObj or value is O.View or value is O.RangeObj:
		var items: Variant = collect(value)
		return items.map(to_game.bind(level + 1)) if items is Array else null
	if value is O.Dict:
		var out := {}
		for key: Variant in value.m:
			if not work(1):
				return null
			out[to_game(value.original(key), level + 1)] = to_game(value.m[key], level + 1)
		return out
	if value is O.Type or value is O.Func or value is O.Module or value is O.Native or value is O.Bound or value is O.Iter or not value.d is Dictionary:
		return null
	if value.cls.library and not value.cls.find("__iter__") is Vector2i:
		var items: Variant = collect(value)
		return items.map(to_game.bind(level + 1)) if items is Array else null
	if value.d.has("_value_"):
		return to_game(value.d["_value_"], level + 1)
	var out := {}
	for key: Variant in value.d:
		out[key] = to_game(value.d[key], level + 1)
	return out


## Pomocník má pro stejného nepřítele tentýž objekt i v dalším kroku.
func handle(kind: String, id: int) -> Handle:
	var key := "%s:%d" % [kind, id]
	if _session and _kept_handles.has(key):
		_handles[key] = _kept_handles[key]
	var out := super(kind, id)
	if _session:
		_kept_handles[key] = out
	return out


func _new_familiar_state() -> Variant:
	_session = true
	return O.dict()

