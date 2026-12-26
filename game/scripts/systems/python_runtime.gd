extends "res://scripts/systems/lang/py_eval.gd"
## Vstup hry. Každý běh má vlastní moduly, objekty a soubory.
const Parser = preload("res://scripts/systems/lang/py_parser.gd")


func compile(code: String, flags := {}, language := "cs") -> Dictionary:
	programs = {}
	entries = {}
	explanations = {}
	var result = super.compile(code, flags, language)
	for diagnostic in result.diagnostics:
		if not diagnostic.has("file"):
			diagnostic.file = "main.py"
	return result


func throw_error(exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		super.throw_error(exception, cs, en, hint_cs, hint_en)
		_error.file = file


func _compile(code: String) -> void:
	var sources = CompilerBackend.split_files(code)
	if sources.size() == 1 and sources.has("main.cpp") and sources["main.cpp"] == code:
		sources = {"main.py": code}
	if not sources.has("main.py"):
		report(1, 1, 1, "SyntaxError", "Chybí main.py.", "Missing main.py.", "Přidej hlavní soubor.", "Add the main file.")
		_diagnostics.back().file = "main.py"
		return
	for path in sources:
		var parser = Parser.new(self, path)
		var body = parser.parse(sources[path])
		if parser.failed:
			return
		programs[path] = body
		_statements += parser.count
		if path == "main.py":
			explanations = parser.explanations
			for n in body:
				if n.t == "def":
					entries[n.a] = n


func _copy_program(other: RefCounted) -> void:
	programs = other.programs
	entries = other.entries
	explanations = other.explanations
	_statements = other._statements


func _arity(key: String) -> int:
	if entries.has(key):
		return entries[key].b.size()
	return 0 if key in ["", "main"] and programs.has("main.py") else -1


func count_statements(fn := "") -> int:
	return entries[fn].count if fn in entries else _statements


func explain_line(line: int) -> String:
	if not explanations.has(line):
		return ""
	match explanations[line]:
		"assign":
			return say("Uloží hodnotu výrazu.", "Store the value of the expression.")
		"return":
			return say("Vrátí výsledek funkce.", "Return the function result.")
	return say("Provede příkaz.", "Execute the statement.")


func run(entry: String, args: Array, opts := {}) -> Dictionary:
	files = opts.get("files", {}).duplicate()
	file = "main.py"
	var result = super.run(entry, args, opts)
	for d in result.errors:
		if not d.has("file"):
			d.file = file
	result.files = files
	env = null
	active_error = null
	returned = null
	modules.clear()
	builtins.clear()
	ids.clear()
	release()
	return result


func _call(entry: String, args: Array, opts: Dictionary) -> Variant:
	_limit = clampi(int(opts.get("max_steps", 10000)), 1, 200000)
	flow = ""
	ran_main = false
	clock_time = 0.0
	init_builtins()
	var main = load_module("__main__")
	var actual = []
	for x in args:
		actual.append(to_game_value(x, true))
	var value
	if not _failed and entry != "" and not (entry == "main" and (ran_main or not main.d.has("main"))):
		value = invoke(main.d.get(entry), actual, {})
	if _exception == "SystemExit" and raised != null and raised.d.get("message", "") in ["", "0", "None"]:
		catch_error()
	if not _failed:
		value = to_game_value(value, false)
		_ref_args = to_game_value(actual, false)
		if _familiar_state is Dictionary and entry == "update" and not _failed and _ref_args[2] is Dictionary:
			_familiar_state = _ref_args[2]
	return value
