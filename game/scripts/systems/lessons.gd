class_name Lessons
extends RefCounted
## D-155: minilekce před úkoly. Data v data/tutorial/lessons.json (tools/data/lessons_content.py).
## Lekce se ukáže jednou na pojem (příznak „lesson:<pojem>“) před prvním úkolem, který ho přináší.

## Úkoly bez editoru nebo s vlastním oknem začínají rovnou, lekce by jen překážela.
const WITHOUT_LESSON := ["talk", "boss", "combat", "hack"]

static var _data: Dictionary = {}


static func data() -> Dictionary:
	if not CodeLanguage.current().is_cpp():
		return CodeLanguage.current().curriculum()
	if _data.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/lessons.json"))
		_data = d if d is Dictionary else {"lessons": {}, "aliases": {}}
	return _data


static func lesson(concept: String) -> Dictionary:
	return data().lessons.get(_lesson_id(concept), {})


## Pojem bez vlastní lekce může odkazovat na lekci jiného pojmu.
static func _lesson_id(concept: String) -> String:
	var d := data()
	return concept if d.lessons.has(concept) else str(d.aliases.get(concept, ""))


static func has_lesson(concept: String) -> bool:
	return not lesson(concept).is_empty()


## Pojmy úkolu, které hráč ještě v minilekci neviděl (v pořadí úkolu, bez duplicit přes aliasy).
static func new_concepts(concepts: Array) -> Array:
	var out: Array = []
	var seen := _practised()
	for c in concepts:
		var id := _lesson_id(str(c))
		if id == "" or seen.has(id) or GameState.flags.has("lesson:" + str(c)) or GameState.flags.has("lesson:" + id):
			continue
		seen[id] = true
		out.append(str(c))
	return out


## Lekce pojmů ze splněných úkolů. Starší uložená hra k nim lekci mít nemusela, hráč je ale už použil.
static func _practised() -> Dictionary:
	var out := {}
	for quest_id in Quests.states:
		if Quests.state(quest_id) != "done" or not Quests.defs.has(quest_id):
			continue
		var q: Dictionary = Quests.defs[quest_id]
		if not q.get("type", "") in WITHOUT_LESSON:
			for c in q.get("concepts", []):
				out[_lesson_id(str(c))] = true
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


## Program 2. dějství patří skutečnému kompilátoru, lekce ho jen ukáže s hotovým výstupem.
static func is_live(concept: String) -> bool:
	return lesson(concept).get("example", {}).has("entry")


## Spustí příklad lekce s hodnotou v → {ok, text} (vrácená hodnota nebo výpis, případně chyba).
static func run_example(concept: String, v: Variant) -> Dictionary:
	var ex: Dictionary = lesson(concept).get("example", {})
	if ex.is_empty():
		return {"ok": false, "text": ""}
	if not is_live(concept):
		return {"ok": true, "text": str(ex.output)}
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)):
		v = int(v)
	var code := str(ex.code).replace("{v}", str(v))
	var rt := GameState.code_runtime()
	var flags: Dictionary = CppLiteRuntime.flags_for_phase(int(ex.get("phase", 8)))
	for feature in ex.get("features", []):
		flags[feature] = true
	var c: Dictionary = rt.compile(code, flags, Loc.language)
	if not c.ok:
		var msg := str(c.diagnostics[0].message) if not c.diagnostics.is_empty() else "?"
		return {"ok": false, "text": msg}
	rt.set_host(func(_fn, _a): return null)
	var r: Dictionary = rt.run(str(ex.entry), [], {"max_steps": 20000, "input": str(ex.get("stdin", "")).replace("{v}", str(v))})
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
		return CodeLanguage.current().profile["true" if v else "false"]
	return str(v)
