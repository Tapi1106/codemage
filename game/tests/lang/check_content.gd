extends SceneTree
## Zkouška rozpracovaného obsahu jazyka (tools/data/languages). Pustí ve hře všechno, co už je sestavené,
## a vypíše jen chyby. Celek zkouší test_languages.gd.
##   godot --headless --path game -s res://tests/lang/check_content.gd -- c [r1 r2 field_01 riddles repair topics]
##   … -- c alternatives [r1 …]   jiná správná řešení z tests/lang/alternatives/c.txt

var bad := 0
var done := 0
var quests: Node


func _initialize() -> void:
	await process_frame
	quests = root.get_node("Quests")
	var args := OS.get_cmdline_user_args()
	if quests == null or quests.get("defs") == null:
		print("Hra se nenačetla, nejspíš chybí knihovna v game/bin.")
		quit(1)
		return
	var language: String = args[0]
	var only := args.slice(1)
	if not only.is_empty() and only[0] == "alternatives":
		_alternatives(language, only.slice(1))
		print("Zkoušek: %d, chyb: %d" % [done, bad])
		quit(1 if bad > 0 else 0)
		return
	var dir := "res://data/languages/%s/" % language
	var variants := _json(dir + "quests.json")
	for id: String in variants:
		if not _wanted(id, only) or not variants[id].has("solution"):
			continue
		var quest := _json("res://data/quests/%s.json" % id)
		quest.merge(variants[id], true)
		_solve(id, quest)
	var field := _json(dir + "field_quests.json")
	for region: String in field.get("tasks", {}):
		for i in field.tasks[region].size():
			var id := "field_%02d_%d" % [int(region), i + 1]
			if _wanted(id, only):
				_solve(id, _exercise(language, field.tasks[region][i]))
	var lessons := _json(dir + "field_lessons.json")      # Python má polní úkoly společné s C++
	for id: String in lessons:
		if _wanted(id, only):
			_solve(id, _exercise(language, lessons[id]))
	for quest in field.get("quests", []):
		if quest.has("riddle") and (_wanted("riddles", only) or _wanted(quest.id, only)):
			_solve(quest.id, riddle_quest(language, quest.riddle))
	var repairs := _json(dir + "repairs.json")
	var things: Array = _json("res://data/tutorial/broken_things.json").values()
	things.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/forest_golem.json")))
	for thing in things:
		if repairs.has(thing.entry) and _wanted("repair", only):
			thing.merge(repairs[thing.entry], true)
			_solve("oprava " + str(thing.entry), _exercise(language, thing))
	if _wanted("topics", only):
		_topics(language, _json(dir + "curriculum.json"))
	print("Zkoušek: %d, chyb: %d" % [done, bad])
	quit(1 if bad > 0 else 0)


func _wanted(id: String, only: PackedStringArray) -> bool:
	return only.is_empty() or Array(only).any(func(part): return id == part or id.begins_with(part + "_"))


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}


func _exercise(language: String, lesson: Dictionary) -> Dictionary:
	return {"type": "write_function", "code_language": language, "entry": lesson.entry, "tests": lesson.tests,
		"solution": lesson.solution, "starter_code": lesson.template}


## Jiná správná řešení: [[id úkolu, kód], …]. V souboru každé začíná řádkem „### id“.
static func alternatives(language: String) -> Array:
	var out := []
	var path := "res://tests/lang/alternatives/%s.txt" % language
	if FileAccess.file_exists(path):
		for part in ("\n" + FileAccess.get_file_as_string(path).replace("\r\n", "\n")).split("\n### ").slice(1):
			var cut := part.find("\n")
			out.append([part.left(cut).strip_edges(), part.substr(cut + 1)])
	return out


func _alternatives(language: String, only: PackedStringArray) -> void:
	var variants := _json("res://data/languages/%s/quests.json" % language)
	var tasks: Dictionary = _json("res://data/languages/%s/field_quests.json" % language).get("tasks", {})
	var lessons := _json("res://data/languages/%s/field_lessons.json" % language)   # Python: úlohy podle id polního úkolu
	for pair in alternatives(language):
		var id: String = pair[0]
		if not _wanted(id, only):
			continue
		var quest := _json("res://data/quests/%s.json" % id)
		if variants.has(id):
			quest.merge(variants[id], true)
		elif lessons.has(id):
			quest = _exercise(language, lessons[id])
		elif id.begins_with("field_"):
			var place := id.split("_")
			quest = _exercise(language, tasks[str(int(place[1]))][int(place[2]) - 1])
		done += 1
		var result: Dictionary = quests.evaluate_def(quest, pair[1])
		if not result.passed:
			_fail("%s: jiné řešení neprojde. %s\n%s" % [id, _why(result), pair[1]])


## Hádanka polního úkolu jako předpověď výpisu.
static func riddle_quest(language: String, riddle: Dictionary) -> Dictionary:
	return {"type": "predict_output", "code_language": language, "entry": "main", "code": riddle.code, "tests": [],
		"tables": riddle.get("tables", {}), "solution": riddle.answers[int(riddle.correct)]}


func _solve(id: String, quest: Dictionary) -> void:
	done += 1
	var result: Dictionary = quests.evaluate_def(quest, quest.solution)
	if not result.passed:
		_fail("%s: řešení neprojde. %s" % [id, _why(result)])
	if quest.type not in ["demo", "predict_output", "parsons"] and quests.evaluate_def(quest, quest.starter_code).passed:
		_fail("%s: šablona projde" % id)


func _topics(language: String, curriculum: Dictionary) -> void:
	for topic in curriculum.get("lessons", {}):
		done += 1
		var lesson: Dictionary = curriculum.lessons[topic]
		var runtime: RefCounted = load("res://scripts/systems/lang/code_language.gd").of(language).runtime()
		var start: Variant = lesson.example.start
		var code := str(lesson.example.code).replace("{v}", str(int(start) if start is float else start))
		var compiled: Dictionary = runtime.compile(code)
		if not compiled.ok:
			_fail("ukázka %s: %s" % [topic, compiled.diagnostics[0]])
			continue
		var result: Dictionary = runtime.run(lesson.example.entry, [], {"max_steps": 20000})
		var printed := str(result.output).strip_edges()
		if not result.ok or printed != str(lesson.question.options[lesson.question.correct]):
			_fail("ukázka %s vypíše „%s“ %s" % [topic, printed, result.errors])
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for template in curriculum.get("challenges", []):
		for attempt in 3:
			var challenge: Dictionary = root.get_node("Knowledge").instantiate(template, rng)
			_solve("výzva %s" % template.id, challenge)


func _fail(text: String) -> void:
	bad += 1
	print("CHYBA  " + text)


func _why(result: Dictionary) -> String:
	var parts: Array = result.compile_errors.map(func(d): return "řádek %d, sloupec %d: %s %s" % [d.line, d.col, d.message, d.get("hint", "")])
	parts.append_array(result.violations)
	for test in result.results:
		if not test.passed:
			parts.append("test %d: vstup %s, vyšlo %s, čekáno %s" % [test.index, test.get("tables", test.get("input", test.args)), test.actual, test.expect])
	return "; ".join(parts)
