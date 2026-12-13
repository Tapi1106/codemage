class_name Lessons
extends RefCounted
## D-155: minilekce před úkoly. Data v data/tutorial/lessons.json (tools/data/lessons_content.py).
## Lekce se ukáže jednou na pojem (příznak „lesson:<pojem>“) před prvním úkolem, který ho přináší.

static var _data: Dictionary = {}


static func data() -> Dictionary:
	if GameState.coding_language == "python":
		return Knowledge.python_curriculum()
	if _data.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/lessons.json"))
		_data = d if d is Dictionary else {"lessons": {}, "aliases": {}}
	return _data


static func lesson(concept: String) -> Dictionary:
	var d := data()
	var id := concept
	if not d.lessons.has(id):
		id = str(d.aliases.get(concept, ""))
	return d.lessons.get(id, {})


static func has_lesson(concept: String) -> bool:
	return not lesson(concept).is_empty()


## Pojmy úkolu, které hráč ještě v minilekci neviděl (v pořadí úkolu, bez duplicit přes aliasy).
static func new_concepts(concepts: Array) -> Array:
	var out: Array = []
	var seen := {}
	for c in concepts:
		var l := lesson(str(c))
		if l.is_empty() or GameState.flags.has("lesson:" + str(c)):
			continue
		var key := str(l.text.cs).substr(0, 24)
		if seen.has(key):
			continue
		seen[key] = true
		out.append(str(c))
	return out


static func mark_seen(concept: String) -> void:
	if not GameState.flags.has("lesson:" + concept):
		GameState.flags.append("lesson:" + concept)
	Knowledge.mark_familiar(concept)
	if Codex.has_entry(concept):
		GameState.unlock_codex(concept)


static func txt(d: Variant) -> String:
	if d is Dictionary:
		return str(d.get(Loc.language, d.get("cs", "")))
	return str(d)


## Krátká zásada pojmu (1. nápověda, rada po neúspěchu). Prázdné, když lekce není.
static func tip(concept: String) -> String:
	var l := lesson(concept)
	return txt(l.get("tip", "")) if not l.is_empty() else ""


static func mistake(concept: String) -> String:
	var l := lesson(concept)
	return txt(l.get("mistake", "")) if not l.is_empty() else ""


## Spustí příklad lekce s hodnotou v → {ok, text} (vrácená hodnota nebo výpis, případně chyba).
static func run_example(concept: String, v: Variant) -> Dictionary:
	var ex: Dictionary = lesson(concept).get("example", {})
	if ex.is_empty():
		return {"ok": false, "text": ""}
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)):
		v = int(v)
	var code := str(ex.code).replace("{v}", str(v))
	var rt := GameState.code_runtime()
	var c: Dictionary = rt.compile(code, CppLiteRuntime.flags_for_phase(8), Loc.language)
	if not c.ok:
		var msg := str(c.diagnostics[0].message) if not c.diagnostics.is_empty() else "?"
		return {"ok": false, "text": msg}
	rt.set_host(func(_fn, _a): return null)
	var r: Dictionary = rt.run(str(ex.entry), [], {"max_steps": 20000})
	if not r.ok:
		return {"ok": false, "text": str(r.get("message", r.get("error_kind", "")))}
	var out := str(r.get("output", "")).strip_edges()
	var value: Variant = r.get("return_value")
	var shown := out if out != "" else _fmt(value)
	return {"ok": true, "text": shown, "value": value}


static func _fmt(v: Variant) -> String:
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)) and absf(v) < 1e9:
		return str(int(v)) + (".0" if typeof(v) == TYPE_FLOAT else "")
	if typeof(v) == TYPE_BOOL:
		return ("True" if v else "False") if GameState.coding_language == "python" else ("true" if v else "false")
	return str(v)
