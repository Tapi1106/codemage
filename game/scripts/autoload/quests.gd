extends Node
## QuestSystem (DESIGN 2): questy z res://data/quests/*.json, ověřování kódu přes cpplite TestRunner,
## omezení, nápovědy za runy, hvězdy, odměny a prerekvizity. Dialogy NPC jsou z dat + generované z questů.
## Stav questu: inactive → active → ready (připraveno odevzdat, jen talk) → done.

signal quest_changed(id: String, state: String)
signal request_ui(kind: String, arg: String)     ## open_quest / open_smithy / open_altar / toast
signal reward_message(text: String)

const DIR := "res://data/quests/"
const PRACTICE_DIR := "res://data/practice/"   ## nepovinné mezikroky 2. dějství v C++ (tools/data/act2_practice.py), jazyk na ně smí mít vlastní variantu
const PROJECT := "res://data/projects/ledger.json"
const OUTSIDE := "res://data/projects/outside.json"
const BLANK := "____"
const ASSIGNMENTS := 2  ## verze zadání. Úkol, jehož "revision" je vyšší než verze v uložené hře, dostal od té doby nové zadání.
const LAST_HINT := 3   ## od této úrovně nápovědy se úkol nepočítá do procvičení a dává polovinu odměny

var defs: Dictionary = {}          ## id → definice
var order: Array = []              ## pořadí questů (podle id)
var states: Dictionary = {}        ## id → stav
var progress: Dictionary = {}      ## id → číslo (bojové questy)
var solutions: Dictionary = {}     ## id → poslední kód / odpověď hráče
var attempts: Dictionary = {}      ## id → počet neúspěšných odevzdání
var hint_level: Dictionary = {}    ## id → nejvyšší odhalená nápověda (0–3)
var test_failures: Dictionary = {} ## id → neúspěšná spuštění testů (adaptivní pomoc, DESIGN_ONBOARDING §6)
var _dialogs: Dictionary = {}
var field_by_map: Dictionary = {}
var _combat_kills: Dictionary = {} ## cast_id → počet zabitých panáků
var _cast_statements: Dictionary = {}
var _retired_native_jobs: Array[Thread] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	load_defs()
	_dialogs = {}
	for f in DirAccess.get_files_at("res://data/dialogs/"):   # region1.json, region2.json … (NPC mají různé klíče)
		if f.ends_with(".json"):
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/dialogs/" + f))
			for npc in d:
				_dialogs[npc] = _dialogs.get(npc, []) + d[npc]
	reset()


func retire_native_job(job: Thread) -> void:
	_retired_native_jobs.append(job)
	set_process(true)


func native_job_pending() -> bool:
	return not _retired_native_jobs.is_empty()


func _process(_delta: float) -> void:
	for i in range(_retired_native_jobs.size() - 1, -1, -1):
		var job := _retired_native_jobs[i]
		if not job.is_alive():
			job.wait_to_finish()
			_retired_native_jobs.remove_at(i)
	if _retired_native_jobs.is_empty():
		set_process(false)


func _exit_tree() -> void:
	for job in _retired_native_jobs:
		job.wait_to_finish()


## D-227: část polních úkolů se v jednom světě odehrává v přírodě kolem regionu (data/maps/world_field_sites.json,
## souřadnice regionu). Scény regionů (testy, starší postup) používají původní místa.
var _world_sites_on := false
func use_world_sites(enabled: bool) -> void:
	if enabled == _world_sites_on:
		return
	_world_sites_on = enabled
	var path := "res://data/maps/world_field_sites.json"
	if not FileAccess.file_exists(path):
		return
	var sites: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for id in field_place:
		var q: Dictionary = defs[id]
		if not sites.has(field_place[id]):
			continue
		if not q.has("region_site"):
			q.region_site = q.site
		q.site = sites[field_place[id]] if enabled else q.region_site


var own_idle := {}      ## zadavatel polních úkolů jazyka → co říká, když pro hráče nic nemá
var field_place := {}   ## polní úkol → úkol z field_quests.json, na jehož místě se odehrává


## D-269: každý další jazyk má vlastní polní úkoly a příběh cechu (tools/data/languages/<id>). Python má příběh
## společný s C++ a k němu vlastní úlohy (field_lessons).
## Místa jsou vždy z field_quests.json, takže zůstávají dostupná.
func _load_field(language: CodeLanguage) -> Array:
	field_place.clear()
	own_idle = {}
	if not language.is_cpp() and language.has_data("field_quests"):
		var own: Dictionary = language.data("field_quests")
		var field: Array = own.quests.duplicate(true)
		own_idle = own.idle
		for q in field:
			field_place[q.id] = q.place
			if q.has("task"):
				q.lesson = own.tasks[str(int(q.region))][int(q.task)].duplicate(true)
				q.lesson.code_language = language.id
		return field
	var shared: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/field_quests.json"))
	var lessons: Dictionary = language.data("field_lessons") if language.has_data("field_lessons") else {}
	for q in shared:
		field_place[q.id] = q.id
		if lessons.has(q.id):
			var variant: Dictionary = lessons[q.id].duplicate(true)
			q.concepts = variant.get("concepts", q.get("concepts", []))
			variant.erase("concepts")
			q.lesson.merge(variant, true)
			q.lesson.code_language = language.id
	return shared


## D-273: úkoly velkých měst jsou ve všech jazycích stejné, není v nich kód.
func _town_quests() -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/town_quests.json"))


func load_defs(code_language := "cpp") -> void:
	defs.clear()
	var language := CodeLanguage.of(code_language)
	var variants: Dictionary = {} if language.is_cpp() else language.data("quests")
	for dir: String in [DIR, PRACTICE_DIR]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".json"):
				# mezikrok, který jazyk nemá vlastní, by zůstal v C++, proto se v něm nenačte
				if dir == PRACTICE_DIR and not language.is_cpp() and not variants.get(f.get_basename(), {}).has("solution"):
					continue
				var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + f))
				defs[q.id] = q
	field_by_map.clear()
	_world_sites_on = false
	for q in _load_field(language) + _town_quests():
		defs[q.id] = q
		if not field_by_map.has(q.map):
			field_by_map[q.map] = []
		field_by_map[q.map].append(q)
	if not language.is_cpp():
		for id in variants:
			if not defs.has(id):
				continue
			var q: Dictionary = defs[id]
			if variants[id].has("solution"):   # celý úkol v jiném jazyce, ne jen upravené prerekvizity
				for key in ["guided_template", "similar", "features_required", "choices"]:
					q.erase(key)
				if variants[id].has("own_title"):   # vlastní příběh, takže neplatí ani scénka a soubory původního úkolu
					for key in ["showcase", "solution_order", "bundled", "starter_needs_sanitizer", "starter_passes"]:
						q.erase(key)
				q.hints = []
				q.code_language = language.id
			q.merge(variants[id].duplicate(true), true)
		_adapt_progression(language)
	_load_project(language)
	_load_outside(language)
	order = defs.keys()
	order.sort()


## D-285: Kniha cechu, jeden projekt přes celou hru. Krok otevře vlastní kód hráče z předchozího kroku.
func _load_project(language: CodeLanguage) -> void:
	var data: Dictionary = language.data("project") if not language.is_cpp() and language.has_data("project") \
		else JSON.parse_string(FileAccess.get_file_as_string(PROJECT))
	if not data.starters.has(language.id):
		return
	var before := ""
	for stage: Dictionary in data.stages:
		var region := int(stage.region)
		# C++ má od Brány Překladače skutečný kompilátor. Čtení po řádcích umí až on, proto krok 9 čeká na něj.
		var native := language.is_cpp() and region >= 9
		if native:
			region = maxi(region, 10)
		var q := {"id": stage.id, "project": true, "region": region, "phase": mini(region, 8), "own_title": stage.title, "own_story": {},
			"hints": stage.hints, "tests": stage.tests.duplicate(true), "prerequisites": [] if before == "" else [before], "features_required": [],
			"constraints": {"max_steps": int(data.max_steps)}.merged(stage.get("constraints", {})), "stars": {"no_hints": true, "first_try": true},
			"rewards": {"xp": 40 + 8 * int(stage.region), "gold": 20 + 5 * int(stage.region)}, "starter_code": data.starters[language.id]}
		if not language.is_cpp():
			q.code_language = language.id
		q.concepts = stage.get("cpp_concepts", []) if language.is_cpp() else [language.curriculum().primary[str(int(stage.region))]]
		q.type = "native" if native else ("program" if stage.entry == "main" else "write_function")
		q.entry = stage.entry
		var signature := ""
		if data.get("functions", {}).get(language.id, {}).has(stage.entry):
			var function: Dictionary = data.functions[language.id][stage.entry]
			q.entry = function.name
			signature = function.signature
		q.signature = signature
		for text in stage.story:
			q.own_story["text_" + text] = str(stage.story[text]).replace("{signature}", signature.trim_suffix(":"))
		for test: Dictionary in q.tests:
			if test.has("category"):
				test.category = Tutorial.txt(test.category)
		defs[q.id] = q
		before = q.id


func _load_outside(language: CodeLanguage) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OUTSIDE))
	var guide: Dictionary = data.guides[language.id]["windows" if CompilerBackend.is_windows() else "linux"]
	for stage: Dictionary in data.stages:
		if not defs.has(stage.after) or (stage.id == "venku_cizi" and not ProjectFiles.has_starter(language.id)):
			continue
		var q := stage.duplicate(true)
		q.type = "outside"
		q.prerequisites = [stage.after]
		q.region = 10 if q.id == "venku_dilna" else 17
		q.own_title = stage.title
		q.own_story = {}
		q.guide_text = guide
		for locale in ["cs", "en"]:
			var body := str(stage.get("story", guide)[locale])
			if q.id != "venku_dilna":
				body += "\n\n" + str(data.files[locale]) % ProjectFiles.MAIN[language.id]
				if q.get("own_tests", false):
					body += " " + str(data.own_tests[locale])
				if language.id == "sql":
					body += "\n" + str(data.sql[locale])
			q.own_story["text_" + locale] = body + "\n\n" + str(data.warning[locale])
		defs[q.id] = q


func last_ledger() -> String:
	for n in range(17, 9, -1):
		var id := "kniha_%02d" % n
		if state(id) == "done":
			return id
	return ""


func outside_task(id: String) -> Dictionary:
	var task: Dictionary = defs[id].duplicate(true)
	task.guide = Tutorial.txt(task.guide_text)
	if id == "venku_dilna":
		var step := last_ledger()
		task.tests = defs[step].tests.duplicate(true)
		task.step = title(step)
	return task


## Kód, se kterým se úkol poprvé otevře: u projektu vlastní řešení předchozího kroku, jinak zadání.
## Mezikrok s continues pokračuje v souborech hráče z předchozího kroku, ze zadání přibudou jen soubory, které ještě nemá.
func starting_code(id: String) -> String:
	var q: Dictionary = defs[id]
	if q.has("continues") and solutions.has(q.continues):
		var files := ProjectFiles.split(CodeLanguage.for_quest(q).id, solutions[q.continues])
		return CompilerBackend.join_files(files.merged(CompilerBackend.split_files(q.starter_code)))
	if q.get("project", false) and not q.prerequisites.is_empty():
		return str(solutions.get(q.prerequisites[0], q.starter_code))
	return str(q.get("starter_code", ""))


## Úkol přeložený do jazyka hry (ne původní v C++).
func _adapted(q: Dictionary) -> bool:
	return q.has("code_language")


func _adapt_progression(language: CodeLanguage) -> void:
	var curriculum := language.curriculum()
	for q in defs.values():
		if q.get("town", false) or not _adapted(q) and q.type not in ["field", "boss", "combat"]:
			continue
		var primary := str(curriculum.primary.get(str(int(q.get("region", 1))), "variables"))
		var topics := [primary]
		for id in q.get("concepts", []):
			var topic: String = curriculum.aliases.get(id, id)
			if curriculum.lessons.has(topic) and not topic in topics:
				topics.append(topic)
		q.concepts = q.get("topics", topics)
		if _adapted(q):
			if q.hints.is_empty():
				q.hints = [curriculum.lessons[q.concepts[0]].tip]
			if q.has("starter_code") and q.type not in ["predict_output", "demo"]:
				if q.hints.size() < 2:
					q.hints.append({"cs": "Zkontroluj výsledek pro každý z viditelných testů.",
						"en": "Check the result for each visible test."})
				var skeleton := HintSkeleton.of(str(q.solution), str(q.starter_code), language.id)
				q.hints.append({"cs": "Kostra řešení, mezery doplň sám:\n" + skeleton, "en": "Skeleton of the solution, fill in the gaps:\n" + skeleton})
	var combat: Dictionary = defs.r1_q07
	var lightning := language.element("Lightning")
	combat.own_story = {"cs": "Poraz tři cvičné terče jediným sesláním. Blesk %s přeskočí mezi blízkými cíli." % lightning,
		"en": "Defeat three dummies with a single cast. %s chains between nearby targets." % lightning}
	combat.hints = []
	for id in defs:
		var quest: Dictionary = defs[id]
		if _adapted(quest) and quest.has("prerequisites"):
			quest.prerequisites = quest.prerequisites.filter(_adapted_requirement)
		if id.ends_with("_main") and quest.has("requires"):
			quest.requires = quest.requires.filter(_adapted_requirement)
			if not quest.has("own_story"):
				quest.own_story = {"cs": "Dokonči hlavní úkoly oblasti. Pak se vrať pro místní zkoušku.",
					"en": "Complete the region's main assignments, then return for the regional trial."}


func _adapted_requirement(id: String) -> bool:
	var quest: Dictionary = defs.get(id, {})
	return _adapted(quest) or quest.get("type", "") in ["talk", "combat", "boss"]


func reset() -> void:
	states.clear()
	progress.clear()
	solutions.clear()
	attempts.clear()
	hint_level.clear()
	test_failures.clear()
	_combat_kills.clear()
	for id in defs:
		states[id] = "inactive"


func state(id: String) -> String:
	return states.get(id, "inactive")


func title(id: String) -> String:
	var q: Dictionary = defs[id]
	if q.has("own_title"):
		return Tutorial.txt(q.own_title)
	return Loc.pick(q, "title") if q.type == "field" else Loc.t(q.title_key)


func story(id: String) -> String:
	var q: Dictionary = defs[id]
	if q.has("own_story"):
		return Loc.pick(q.own_story, "text")
	if q.type != "field":
		return Loc.t(q.story_key)
	if state(id) == "ready":
		return "Vrať se k zadavateli pro odměnu." if Loc.language == "cs" else "Return to the quest giver for your reward."
	return Loc.pick(q, "story")


func is_code_quest(id: String) -> bool:
	return defs[id].type in ["write_function", "fix_bug", "fill_blanks", "puzzle", "predict_output", "hack", "parsons", "demo", "modify", "program", "native"]


func prerequisites_met(id: String) -> bool:
	for r in defs[id].get("prerequisites", []):
		if state(r) != "done":
			return false
	return true


## D-194: kolik úkolů potřebných k bossovi regionu je hotových – Vector2i(hotovo, celkem); (0, 0) když region nemá hlavní úkol.
func region_progress(region: int) -> Vector2i:
	var main_id := "r%d_main" % region
	if not defs.has(main_id):
		return Vector2i.ZERO
	var needed: Array = defs[main_id].get("requires", [])
	var done := needed.filter(func(id): return state(str(id)) == "done").size()
	return Vector2i(done, needed.size())


## Quest je k dispozici: neaktivní, prerekvizity splněné a hlavní quest regionu běží.
func available(id: String) -> bool:
	if state(id) != "inactive" or not prerequisites_met(id) or defs[id].get("main", false):
		return false
	if defs[id].type == "outside":
		return true
	var region := int(defs[id].get("region", 1))
	if defs[id].type == "field":
		return GameState.region == region and GameState.language_phase >= int(defs[id].get("lesson", {}).get("phase", 1))
	if defs[id].get("project", false):   # krok projektu čeká, dokud hráč oblast neotevře, pak jde splnit odkudkoli
		return GameState.language_phase >= int(defs[id].phase) and (GameState.region >= region or state("r%d_boss" % (region - 1)) == "done")
	var main_id := "r%d_main" % region
	if region != 1 and (not defs.has(main_id) or not defs[id].has("giver")):   # deníkové questy (r4_program)
		return GameState.region == region and GameState.language_phase >= int(defs[id].get("phase", 1))
	return state(main_id) != "inactive"


func start(id: String) -> void:
	if state(id) != "inactive":
		return
	states[id] = "active"
	if defs[id].has("starter_code") and not solutions.has(id):
		solutions[id] = starting_code(id)
	_teach_quest_elements(id)
	_check_ready(id)
	quest_changed.emit(id, states[id])
	if defs[id].type == "field":
		GameState.autosave()


## D-122: bojový úkol, který učí nový element (r1_q07 – blesk), dá hráči jeho Svitek elementu, jinak by
## úkol nešel splnit (hráč začíná jen s Ohněm a Ledem).
func _teach_quest_elements(id: String) -> void:
	if defs[id].get("type", "") != "combat":
		return
	var re := RegEx.create_from_string("Element(?:::|\\.)(\\w+)")
	for m in re.search_all(str(defs[id].get("solution", ""))):
		for e in Skills.data.elements:
			if str(e.enum).nocasecmp_to(m.get_string(1)) == 0 and Skills.unlock_element(str(e.id)):
				reward_message.emit(("Učitel ti dal Svitek elementu: %s (%s)." if Loc.language == "cs" else
					"The teacher gave you an element scroll: %s (%s).") % [Skills.txt(e.name), Skills.element_code(e.enum)])


func field_clear_guard(id: String, hunt_target := 0) -> void:
	if state(id) != "active":
		return
	progress[id] = int(progress.get(id, 0)) + 1
	var next := "ready" if hunt_target > 0 and int(progress[id]) >= hunt_target else "active"
	states[id] = next
	quest_changed.emit(id, next)
	GameState.autosave()


func field_report_ready(id: String) -> void:
	if state(id) != "active":
		return
	states[id] = "ready"
	quest_changed.emit(id, "ready")
	GameState.autosave()


func _check_ready(id: String) -> void:
	var q: Dictionary = defs[id]
	if state(id) != "active" or q.type != "talk":
		return
	for r in q.get("requires", []):
		if state(r) != "done":
			return
	states[id] = "ready"


# ---------------------------------------------------------------- ověření kódu (DESIGN 2.3)

## Feature flagy questu: fáze hráče + features_required (např. podmínky v r1_q03).
func flags_for(q: Dictionary) -> Dictionary:
	var f: Dictionary = CppLiteRuntime.flags_for_phase(maxi(GameState.language_phase, int(q.get("phase", 1))))
	for feat in q.get("features_required", []):
		f[feat] = true
	f["phase"] = GameState.language_phase
	return f


## Spustí testy questu. Vrací {passed, compile_errors[], violations[], results[{passed, visible, index, args,
## expect, actual, category, message}], statements, changes}.
func evaluate(id: String, code: String) -> Dictionary:
	solutions[id] = code
	return evaluate_def(defs[id], code)


## Ověří kód proti definici (quest nebo zámek bedny ve stejném formátu).
func evaluate_def(q: Dictionary, code: String) -> Dictionary:
	var out := {"passed": false, "compile_errors": [], "violations": [], "results": [], "statements": 0, "changes": 0}
	if q.type == "predict_output":
		return _evaluate_prediction(q, code, out)
	if q.type == "hack":
		return evaluate_hack(q, code)
	if q.type == "demo":
		return _evaluate_demo(q, code, out)
	if not CodeLanguage.for_quest(q).is_cpp():
		return _evaluate_adapted(q, code, out)
	if q.type == "native":
		return _evaluate_native(q, code, out)
	if q.type == "fill_blanks" and code.contains(BLANK):
		out.violations.append("doplň všechna místa ____")
	var rt := CppLiteRuntime.new()
	var c: Dictionary = rt.compile(code, flags_for(q), GameState.language)
	out.compile_errors = c.diagnostics.filter(func(d): return d.severity == "error")
	if not c.ok:
		return out
	if not rt.has_function(q.entry):
		out.violations.append("chybí funkce %s" % q.get("signature", q.entry))
		return out
	if q.type == "program":
		return _evaluate_program(q, rt, out)
	var cons: Dictionary = q.get("constraints", {})
	if cons.has("max_changes"):
		out.changes = CppLiteRuntime.token_diff(q.starter_code, code)
		if out.changes > int(cons.max_changes):
			out.violations.append("příliš mnoho úprav: %d / %d" % [out.changes, int(cons.max_changes)])
	rt.set_host(func(_fn, _a): return null)
	# U výzev vzniká očekávaná hodnota za běhu. Převod zpět do CppLite
	# by z char vytvořil string a z long long jen 32bitový int.
	var signature := str(q.get("signature", ""))
	if q.has("template") and (signature.begins_with("char ") or signature.begins_with("long long ")):
		out.statements = c.statements
		return _evaluate_values(q, rt, out, true)
	var r: Dictionary = rt.run_tests(q.entry, q.tests, cons)
	out.statements = r.statements
	out.violations.append_array(r.violations)
	for i in r.results.size():
		var t: Dictionary = q.tests[i]
		var tr: Dictionary = r.results[i]
		out.results.append({"passed": tr.passed, "visible": tr.visible, "index": i + 1, "args": t.args,
			"expect": t.get("expect", t.get("expect_output", "")), "actual": tr.actual if str(tr.error_kind) in ["", "none"] else tr.message,
			"category": tr.category, "output": tr.actual_output})
	out.passed = r.passed and out.violations.is_empty()
	return out


## Úkol v jiném jazyce než C++: spustí vestavěný interpret a porovná hodnoty.
func _evaluate_adapted(q: Dictionary, code: String, out: Dictionary) -> Dictionary:
	var language := CodeLanguage.for_quest(q)
	var rt := language.runtime()
	var compiled: Dictionary = rt.compile(code, {}, GameState.language)
	out.compile_errors = compiled.diagnostics.filter(func(d): return d.severity == "error")
	out.statements = compiled.statements
	if not compiled.ok:
		return out
	if not rt.has_function(q.entry):
		out.violations.append(language.missing_entry(q.entry))
		return out
	out.violations.append_array(_rule_violations(q, code, language))
	if q.type == "program":
		_evaluate_program(q, rt, out)
		out.passed = out.passed and out.violations.is_empty()
		return out
	if not q.tests.is_empty() and q.tests[0].has("fixture"):
		return _evaluate_adapted_unit_tests(q, code, out)
	return _evaluate_values(q, rt, out)


func _evaluate_values(q: Dictionary, rt: Object, out: Dictionary, exact := false) -> Dictionary:
	out.passed = not q.tests.is_empty() and out.violations.is_empty()
	for i in q.tests.size():
		var test: Dictionary = q.tests[i]
		var result: Dictionary = rt.run(q.entry, json_value(test.get("args", [])), run_options(test, int(q.get("constraints", {}).get("max_steps", 10000))))
		# úkol, který mění pole na místě, porovnává argumenty po doběhnutí
		var in_place := test.has("expect_args")
		var expected: Variant = json_value(test.expect_args if in_place else test.expect)
		var actual: Variant = result.get("ref_args", []) if in_place else result.return_value
		if test.get("partial", false) and expected is Dictionary and actual is Dictionary:
			var whole: Dictionary = actual
			actual = {}
			for key in expected:
				actual[key] = whole.get(key)
		var passed: bool = result.ok
		if passed and exact:
			passed = typeof(expected) == typeof(actual) and expected == actual
		elif passed:
			passed = same_value(expected, actual, test.has("tables") and not test.get("ordered", false))
		out.passed = out.passed and passed
		var shown := {"passed": passed, "visible": test.get("visible", true), "index": i + 1,
			"args": test.get("args", []), "expect": expected, "actual": actual if result.ok else result.errors[0].message,
			"category": test.get("category", ""), "output": result.output}
		if test.has("tables"):
			shown.tables = json_value(test.tables)
			shown.columns = result.get("columns", [])
		out.results.append(shown)
	return out


## Volby běhu jednoho testu: SQL dostane tabulky, háčky výbavy skutečného mága.
static func run_options(test: Dictionary, max_steps: int) -> Dictionary:
	var options := {"max_steps": max_steps, "gear_hook": true}
	for key in ["tables", "check"]:
		if test.has(key):
			options[key] = json_value(test[key])
	return options


## Pravidla úkolu: constraints.uses / avoid = [{pattern, cs, en}] hledá v kódu bez komentářů a textů.
func _rule_violations(q: Dictionary, code: String, language: CodeLanguage) -> Array:
	var rules: Dictionary = q.get("constraints", {})
	var out: Array = []
	if not rules.has("uses") and not rules.has("avoid"):
		return out
	var plain := language.without_comments(code)
	for key in ["uses", "avoid"]:
		for rule in rules.get(key, []):
			var found := RegEx.create_from_string(str(rule.pattern)).search(plain) != null
			if found != (key == "uses"):
				out.append(Loc.pick(rule, "text"))
	return out


## Stejná hodnota: celé a desetinné číslo se rovnají, u nesetříděných řádků nezáleží na pořadí.
static func same_value(expected: Variant, actual: Variant, any_order := false) -> bool:
	if typeof(expected) in [TYPE_INT, TYPE_FLOAT] and typeof(actual) in [TYPE_INT, TYPE_FLOAT]:
		return is_equal_approx(float(expected), float(actual))
	if typeof(expected) != typeof(actual):
		return false
	if expected is Array:
		if expected.size() != actual.size():
			return false
		var rest: Array = actual.duplicate()
		for i in expected.size():
			var at: int = i
			if any_order:
				at = rest.find_custom(func(row): return same_value(expected[i], row))
			if at < 0 or not same_value(expected[i], rest[at]):
				return false
			if any_order:
				rest.remove_at(at)
		return true
	if expected is Dictionary:
		if expected.size() != actual.size():
			return false
		for key in expected:
			if not actual.has(key) or not same_value(expected[key], actual[key]):
				return false
		return true
	return expected == actual


func _evaluate_adapted_unit_tests(q: Dictionary, code: String, out: Dictionary) -> Dictionary:
	var cs := Loc.language == "cs"
	out.passed = true
	for i in q.tests.size():
		var test: Dictionary = q.tests[i]
		var runtime := CodeLanguage.for_quest(q).runtime()
		var compiled: Dictionary = runtime.compile(code + "\n\n" + str(test.fixture), {}, GameState.language)
		if not compiled.ok:
			out.passed = false
			out.compile_errors = compiled.diagnostics
			return out
		var result: Dictionary = runtime.run(q.entry, [], {"max_steps": int(q.get("constraints", {}).get("max_steps", 10000))})
		var failed_assert: bool = str(result.exception) != ""
		var passed: bool = failed_assert if test.expect_failure else result.ok
		var expected := ("testy musí najít chybu" if cs else "tests must catch the bug") if test.expect_failure else ("testy musí projít" if cs else "tests must pass")
		var actual := ("Testy prošly" if cs else "Tests passed") if result.ok else str(result.errors[0].message)
		out.results.append({"passed": passed, "visible": test.visible, "index": i + 1,
			"args": [], "expect": expected, "actual": actual, "category": test.category, "output": result.output})
		out.passed = out.passed and passed
	return out


## JSON ukládá čísla jako float; hodnoty bez desetinné části jsou v úkolech celočíselné.
static func json_value(value: Variant) -> Variant:
	if value is Array:
		return value.map(json_value)
	if value is Dictionary:
		var result := {}
		for key in value:
			result[key] = json_value(value[key])
		return result
	return int(value) if value is float and value == floorf(value) else value


## Program: každý případ má vlastní stdin a srovnává přesný stdout včetně konců řádků.
func _evaluate_program(q: Dictionary, rt: RefCounted, out: Dictionary) -> Dictionary:
	out.statements = rt.count_statements()
	var tests: Array = q.get("tests", [])
	out.passed = not tests.is_empty()
	var too_long := false
	for i in tests.size():
		var t: Dictionary = tests[i]
		if too_long:   # nekonečný cyklus stačí ukázat jednou, další testy by jen zdržovaly
			out.results.append({"passed": false, "visible": false, "index": i + 1, "args": [], "input": t.input, "expect": t.expect_output,
				"actual": "", "output": "", "category": t.get("category", ""), "message": ""})
			continue
		var r := run_program(q, rt, t.input)
		too_long = str(r.get("error_kind", "")) == "step_limit"
		var passed: bool = r.ok and (RegEx.create_from_string(t.expect_pattern).search(r.output) != null if t.has("expect_pattern")
			else r.output == t.expect_output)
		out.results.append({"passed": passed, "visible": t.get("visible", true), "index": i + 1,
			"args": [], "input": t.input, "expect": t.expect_output, "actual": r.output,
			"output": r.output, "category": t.get("category", ""), "message": program_error(r)})
		out.passed = out.passed and passed
	return out


# ---------------------------------------------------------------- 2. dějství: skutečný kompilátor (M10)

var _native_compiler := {}
var _native_detected := false
var native_compilers: Array = []   ## všechny nalezené (pro výběr v nastavení)


## Kompilátor hráče: zvolený v nastavení (Settings.compiler_path), jinak první nalezený. Detekce jednou za běh
## nebo po rescan_compilers(). Prázdný slovník = žádný.
func native_compiler() -> Dictionary:
	if not _native_detected:
		rescan_compilers()
	return _native_compiler


## Výběr z nastavení: cesta zvoleného kompilátoru ("" = první nalezený). Bez předchozího hledání nejdřív hledá.
func select_compiler(path: String) -> void:
	if native_compilers.is_empty():
		rescan_compilers()
		return
	_native_compiler = native_compilers[0]
	for c in native_compilers:
		if path != "" and str(c.path) == path:
			_native_compiler = c


## Znovu vyhledá kompilátory (po instalaci bez restartu hry) a vybere podle nastavení.
func rescan_compilers() -> Array:
	_native_detected = true
	native_compilers = CompilerBackend.detect()
	_native_compiler = {}
	for c in native_compilers:
		if Settings.compiler_path != "" and str(c.path) == Settings.compiler_path:
			_native_compiler = c
	if _native_compiler.is_empty() and not native_compilers.is_empty():
		_native_compiler = native_compilers[0]
	return native_compilers


## Přibyl kompilátor: příští použití ho najde.
func forget_compilers() -> void:
	_native_detected = false
	native_compilers = []


func set_native_compiler(c: Dictionary) -> void:
	_native_compiler = c
	_native_detected = true


## Quest „native“: soubory projektu (řešení = text se značkami souborů) přeloží skutečný kompilátor
## a testy pošlou vstup na stdin a porovnají stdout a návratový kód.
func _evaluate_native(q: Dictionary, code: String, out: Dictionary) -> Dictionary:
	out.warnings = []
	var c := native_compiler()
	if c.is_empty():
		out.violations.append("V počítači chybí kompilátor C++ – nainstaluj ho (Kovárna Překladače): " + CompilerBackend.local_install_command())
		return out
	var tests: Array = []
	for t in q.get("tests", []):
		if t.get("perf", false):
			var p := _prepare_perf_test(c, q, t)
			if p.has("error"):
				out.violations.append(p.error)
				return out
			tests.append(p)
		elif t.has("mutant"):   # Dílna Nástrojů: hráčovy testy musí odhalit chybnou verzi souboru (doctest skončí s chybou)
			tests.append({"stdin": t.get("input", ""), "expect_fail": true})
		elif t.has("expect_pattern"):
			tests.append({"stdin": t.get("input", ""), "expect_pattern": str(t.expect_pattern), "expect_exit": int(t.get("expect_exit", 0))})
		elif t.has("expect_contains"):   # např. výstup doctestu: stačí, že obsahuje „Status: SUCCESS!“
			tests.append({"stdin": t.get("input", ""), "expect_contains": str(t.expect_contains), "expect_exit": int(t.get("expect_exit", 0))})
		else:
			tests.append({"stdin": t.get("input", ""), "expect_stdout": t.get("expect_output", ""), "expect_exit": int(t.get("expect_exit", 0))})
	var limit := int(q.get("constraints", {}).get("timeout_ms", CompilerBackend.RUN_TIMEOUT_MS))
	var files := native_files(q, code)
	out.violations.append_array(file_rule_violations(q, files))
	var sanitize: bool = bool(q.get("constraints", {}).get("sanitize", false))
	var san_flags: Array = []
	if bool(q.get("constraints", {}).get("werror", false)):   # Dílna Nástrojů: varování = chyba
		san_flags = ["/WX"] if c.kind == "msvc" else ["-Werror"]
	if sanitize:
		if CompilerBackend.sanitizer_available(c):
			san_flags = san_flags + CompilerBackend.SANITIZE_FLAGS
			out.info = ["Kontrola paměti: program běží s AddressSanitizerem (úniky, použití uvolněné paměti, dvojí delete)."]
		else:
			out.info = ["Kontrola paměti (sanitizer) není s tímto kompilátorem dostupná – testy ověřily jen výstup. Na Linuxu s g++ ji hra zapne sama."]
	# Testy se překládají po skupinách: test smí mít vlastní výběr .cpp souborů (sources – projekt se dvěma programy,
	# např. aplikace a testy s doctestem) nebo podvržený soubor (mutant). Bez toho jedna skupina = celý projekt.
	var groups: Array = []
	var by_key := {}
	for i in tests.size():
		var src: Dictionary = q.tests[i]
		var key := JSON.stringify(src.get("sources", [])) + JSON.stringify(src.get("mutant", {}))
		if not by_key.has(key):
			by_key[key] = groups.size()
			groups.append({"files": _test_files(files, src), "tests": [], "idx": []})
		groups[by_key[key]].tests.append(tests[i])
		groups[by_key[key]].idx.append(i)
	if groups.is_empty():
		groups.append({"files": files, "tests": [], "idx": []})
	var results: Array = []
	results.resize(tests.size())
	for gi in groups.size():
		var g: Dictionary = groups[gi]
		var r := CompilerBackend.run_tests(c, str(q.id) + ("" if gi == 0 else "_%d" % gi), g.files, g.tests, limit, san_flags)
		var mutant: bool = not g.idx.is_empty() and q.tests[g.idx[0]].has("mutant")
		if not r.compiled and mutant and out.compile_errors.is_empty():
			for k in g.idx.size():   # podvržený soubor nejde s hráčovými testy přeložit – testy ho neodhalily správně
				results[g.idx[k]] = {"passed": false, "actual": r.compile_output.left(300), "exit_code": -1, "timed_out": false}
			continue
		if gi == 0 or not r.compiled:
			for d in CompilerErrors.parse(r.compile_output):
				(out.compile_errors if d.severity == "error" else out.warnings).append(d)
		if not r.compiled:
			if out.compile_errors.is_empty():
				out.compile_errors.append({"line": 0, "col": 0, "file": "", "severity": "error", "stage": "compiler",
					"message": r.compile_output if r.compile_output != "" else "překlad selhal", "explanation_cs": "", "explanation_en": "", "notes": []})
			return out
		for k in g.idx.size():
			results[g.idx[k]] = r.results[k]
	out.passed = not tests.is_empty()
	for i in results.size():
		var t: Dictionary = results[i]
		var src: Dictionary = q.tests[i]
		var msg := ""
		if src.has("mutant"):
			if not t.passed:
				msg = str(src.get("message", "Tvoje testy neodhalily chybnou verzi kódu – přidej test, který by ji chytil."))
		elif not san_flags.is_empty() and int(t.exit_code) == CompilerBackend.SANITIZER_EXIT:
			msg = CompilerBackend.sanitizer_message(str(t.get("stderr", "")))
		elif t.timed_out and src.get("perf", false):
			msg = "Výkonový test: program byl pomalejší než %d ms (%d× referenční řešení na tvém počítači). Zkus vhodnější kontejner nebo algoritmus." % [int(tests[i].timeout_ms), int(src.get("factor", 5))]
		elif t.timed_out:
			msg = "Program běžel déle než %d ms – nekonečný cyklus, nebo čeká na vstup, který nepřišel?" % limit
		elif int(t.exit_code) != int(src.get("expect_exit", 0)):
			msg = "Návratový kód %d, čekáno %d (main vrací 0, když je vše v pořádku)." % [int(t.exit_code), int(src.get("expect_exit", 0))]
		var shown_input: String = str(src.get("input", "")) if not src.get("perf", false) else "(velký vygenerovaný vstup)"
		var expect: String = str(tests[i].get("expect_stdout", src.get("expect_output", "… " + str(tests[i].get("expect_contains", "")) + " …")))
		if src.has("mutant"):
			shown_input = "(testy proti chybné verzi: " + ", ".join(PackedStringArray(src.mutant.keys())) + ")"
			expect = "testy selžou"
		out.results.append({"passed": t.passed, "visible": src.get("visible", true), "index": i + 1, "args": [],
			"input": shown_input, "expect": expect, "actual": str(t.get("actual", "")), "output": str(t.get("actual", "")),
			"category": src.get("category", ""), "message": msg})
		out.passed = out.passed and t.passed
	out.passed = out.passed and out.violations.is_empty()
	return out


## Výkonový test (Sklady STL, DESIGN_ONBOARDING §14.3): velký vstup vyrobí generátor (C++ v questu), očekávaný výstup
## a čas spočítá referenční řešení přeložené stejným kompilátorem na stejném počítači. Limit = factor × čas reference
## + rezerva, takže test nezávisí na rychlosti počítače. Test: {perf: true, generator: "<C++>", factor: 5, category}.
func _prepare_perf_test(c: Dictionary, q: Dictionary, t: Dictionary) -> Dictionary:
	var gen := CompilerBackend.cached_build(c, {"main.cpp": str(t.generator)})
	if not gen.ok:
		return {"error": "generátor výkonového testu nejde přeložit: " + str(gen.output).left(200)}
	var input := CompilerBackend.run(gen.exe, "", 20000, 64 * 1024 * 1024)
	var ref := CompilerBackend.cached_build(c, CompilerBackend.split_files(str(q.solution)))
	if not ref.ok:
		return {"error": "referenční řešení nejde přeložit: " + str(ref.output).left(200)}
	var best := 1 << 30
	var expected := ""
	for i in 2:   # lepší ze dvou běhů – první bývá zpomalený studenou cache
		var t0 := Time.get_ticks_msec()
		var r := CompilerBackend.run(ref.exe, input.stdout, 20000)
		best = mini(best, Time.get_ticks_msec() - t0)
		expected = r.stdout
	var factor := float(t.get("factor", 5))
	return {"stdin": input.stdout, "expect_stdout": expected, "expect_exit": 0, "timeout_ms": int(best * factor) + 500}


## Soubory pro jednu skupinu testů: test.sources = které .cpp se překládají (hlavičky a ostatní soubory zůstanou),
## test.mutant = {soubor: obsah} podvrhne chybnou verzi souboru.
func _test_files(files: Dictionary, src: Dictionary) -> Dictionary:
	var out := {}
	var only: Array = src.get("sources", [])
	for name in files:
		if not only.is_empty() and str(name).ends_with(".cpp") and not (name in only):
			continue
		out[name] = files[name]
	for name in src.get("mutant", {}):
		out[name] = src.mutant[name]
	return out


## Soubory projektu questu: soubory z editoru + přibalené soubory (q.bundled, např. doctest.h z data/compiler/),
## které hráč v editoru nevidí, ale překlad je potřebuje.
func native_files(q: Dictionary, code: String) -> Dictionary:
	var files := CompilerBackend.split_files(code)
	for b in q.get("bundled", []):
		if not files.has(b):
			files[b] = FileAccess.get_file_as_string("res://data/compiler/" + str(b))
	return files


## Pravidla pro soubory projektu (Město Hlaviček): constraints.files = [{file, contains_any: [...], forbid: [...],
## matches: "regex", message}].
## Testy ověří chování, pravidla ověří, že je kód rozdělený tak, jak quest chce (deklarace v .h, definice v .cpp …).
func file_rule_violations(q: Dictionary, files: Dictionary) -> Array:
	var out: Array = []
	for rule in q.get("constraints", {}).get("files", []):
		var name := str(rule.file)
		var text := str(files.get(name, ""))
		var ok := files.has(name)
		if ok and rule.has("contains_any"):
			ok = Array(rule.contains_any).any(func(x): return text.contains(str(x)))
		if ok and rule.has("forbid"):
			ok = not Array(rule.forbid).any(func(x): return text.contains(str(x)))
		if ok and rule.has("matches"):
			var re := RegEx.create_from_string(str(rule.matches))
			ok = re != null and re.search(text) != null
		if not ok:
			out.append("%s: %s" % [name, str(rule.get("message", "soubor neodpovídá zadání"))])
	return out


## Běh terminálu bez přístupu k hernímu hostu. Používá se pro náhled i testy.
func run_program(q: Dictionary, rt: RefCounted, input: String) -> Dictionary:
	return rt.run("main", [], {"input": input, "max_steps": int(q.get("constraints", {}).get("max_steps", 10000)), "project": q.get("project", false)})


func program_error(r: Dictionary) -> String:
	if r.ok:
		return ""
	return r.errors[0].message if not r.errors.is_empty() else r.error_kind


## Ukázka (žebřík §4, krok 1): hotový kód se jen spustí a hráč vidí výstup.
func _evaluate_demo(q: Dictionary, code: String, out: Dictionary) -> Dictionary:
	var rt := CodeLanguage.for_quest(q).runtime()
	var c: Dictionary = rt.compile(code, flags_for(q), GameState.language)
	out.compile_errors = c.diagnostics.filter(func(d): return d.severity == "error")
	if not c.ok:
		return out
	rt.set_host(func(_fn, _a): return null)
	var r: Dictionary = rt.run(q.entry, [], run_options(q, 10000))
	out.results.append({"passed": r.ok, "visible": true, "index": 1, "args": [], "expect": "",
		"actual": r.output if r.ok else (r.errors[0].message if not r.errors.is_empty() else r.error_kind), "category": "", "output": r.output})
	out.passed = r.ok
	return out


func _evaluate_prediction(q: Dictionary, answer: String, out: Dictionary) -> Dictionary:
	var rt := CodeLanguage.for_quest(q).runtime()
	rt.compile(q.code, flags_for(q), GameState.language)
	rt.set_host(func(_fn, _a): return null)
	var r: Dictionary = rt.run(q.entry, [], run_options(q, 10000))
	var expected: String = r.output if r.ok else ""
	var ok := answer.strip_edges() == expected.strip_edges()
	out.results.append({"passed": ok, "visible": true, "index": 1, "args": [], "expect": expected.strip_edges(),
		"actual": answer.strip_edges(), "category": "", "output": ""})
	out.passed = ok
	return out


## Hack quest: zamčené řádky, Hack Points a cíl (poškození ≤ max_damage, nebo minutí / odraz na sesílatele).
func evaluate_hack(q: Dictionary, code: String) -> Dictionary:
	var out := {"passed": false, "compile_errors": [], "violations": [], "results": [], "statements": 0, "changes": 0}
	var src: String = q.starter_code
	var a := src.split("\n")
	var b := code.split("\n")
	if a.size() != b.size():
		out.violations.append("počet řádků se nesmí měnit")
	else:
		for i in a.size():
			if not a[i].contains("[EDIT]") and a[i] != b[i]:
				out.violations.append("řádek %d je zamčený" % (i + 1))
				break
	if not CodeLanguage.for_quest(q).is_cpp():
		var spell := BossSpellDef.new()
		spell.source = src
		spell.language = CodeLanguage.for_quest(q)
		for i in a.size():
			if a[i].contains("[EDIT]"):
				spell.editable_lines.append(i)
		out.changes = spell.hack_points_used(code)
	else:
		out.changes = CppLiteRuntime.token_diff(src, code)
	if out.changes > int(q.hack_points):
		out.violations.append("moc úprav: %d / %d Hack Points" % [out.changes, int(q.hack_points)])
	var rt := CodeLanguage.for_quest(q).runtime()
	var c: Dictionary = rt.compile(code, flags_for(q), GameState.language)   # fáze questu (r3: cykly)
	out.compile_errors = c.diagnostics.filter(func(d): return d.severity == "error")
	if not c.ok:
		return out
	const PLAYER := 1
	const TEACHER := 2
	rt.set_host(func(_fn, _a): return null)
	var r: Dictionary = rt.run(q.entry, [PLAYER, TEACHER], {"max_steps": 5000})
	var result := {"passed": false, "visible": true, "index": 1, "args": [], "expect": "poškození ≤ %d" % int(q.goal.max_damage),
		"actual": "", "category": "", "output": ""}
	if not r.ok:
		result.actual = "kouzlo se rozbilo: " + (r.errors[0].message if not r.errors.is_empty() else r.error_kind)
		result.passed = true      # rozbité kouzlo nikoho nezraní
	else:
		var s: Dictionary = r.return_value
		var dmg := int(s.get("damage", 0))
		var reflected := int(s.get("target", PLAYER)) == TEACHER
		result.actual = "poškození %d%s%s" % [dmg, ", mine" if not bool(s.get("hit", true)) else "", ", odraženo na učitele!" if reflected else ""]
		result.passed = dmg <= int(q.goal.max_damage) or not bool(s.get("hit", true)) or reflected
		result["reflected"] = reflected
	out.results.append(result)
	out.passed = result.passed and out.violations.is_empty()
	return out


## Odevzdání řešení. Vrací výsledek evaluate + stars. Neúspěch jen zvýší počet pokusů (bez trestu).
func submit(id: String, code: String) -> Dictionary:
	return submit_result(id, code, evaluate(id, code))


## Odevzdání s už spočítaným výsledkem testů (2. dějství – překlad je pomalý, okno ho nedělá dvakrát).
func submit_result(id: String, code: String, r: Dictionary) -> Dictionary:
	solutions[id] = code
	if not r.passed:
		record_failure(id)
		return r
	r.stars = compute_stars(id, r)
	complete(id, r.stars)
	return r


## Hvězdy (DESIGN 2.4): 1★ splněno; +1★ bez nápovědy nebo na první pokus; +1★ krátké řešení.
## Nápověda úrovně 3 ruší 2★ a 3★.
func compute_stars(id: String, r: Dictionary) -> int:
	var q: Dictionary = defs[id]
	var st: Dictionary = q.get("stars", {})
	if int(hint_level.get(id, 0)) >= LAST_HINT:
		return 1
	var stars := 1
	var no_hints := int(hint_level.get(id, 0)) <= 1
	var first := int(attempts.get(id, 0)) == 0
	if (st.get("no_hints", false) and no_hints) or (st.get("first_try", false) and first):
		stars += 1
	if st.has("statements_le"):
		if int(r.get("statements", 99)) <= int(st.statements_le):
			stars += 1
	elif no_hints and first:
		stars += 1
	return mini(stars, 3)


# ---------------------------------------------------------------- nápovědy (DESIGN 2.5)

## Cena nápovědy v runách: 1. zdarma (Kodex), 2. = 1 runa, 3. = 2 runy. Režim Učeň: 1. a 2. zdarma.
static func hint_cost(level: int) -> int:
	if level <= int(Settings.mode().get("free_hint_levels", 1)):
		return 0
	return [0, 0, 1, 2][clampi(level, 0, 3)]


## Nejvyšší dostupná úroveň nápovědy podle režimu (Arcimág: jen 1.).
static func max_hint_level() -> int:
	return int(Settings.mode().get("max_hint_level", 3))


## Neúspěšný pokus (spuštění testů nebo odevzdání) – pro adaptivní pomoc a Strom Znalostí.
func record_failure(id: String) -> void:
	attempts[id] = int(attempts.get(id, 0)) + 1
	Knowledge.on_failure(defs[id].get("concepts", []))


## Neúspěšné spuštění testů (bez vlivu na hvězdy).
func note_test_failure(id: String) -> void:
	test_failures[id] = int(test_failures.get(id, 0)) + 1
	Knowledge.on_failure(defs[id].get("concepts", []))


## Adaptivní pomoc (DESIGN_ONBOARDING §6): "" / "hint" (po 3 neúspěších) / "example" (po 5).
func adaptive_offer(id: String) -> String:
	var a: Dictionary = Balance.difficulty.get("adaptive", {})
	var n := int(test_failures.get(id, 0)) + int(attempts.get(id, 0))
	if n >= int(a.get("offer_example_after_failures", 5)) and defs[id].has("similar"):
		return "example"
	# dlouho bez úspěchu i s poslední nápovědou: hra ukáže řešení, úkol se ale do procvičení nepočítá
	if n >= int(a.get("offer_solution_after_failures", 10)) and int(hint_level.get(id, 0)) >= LAST_HINT and defs[id].has("solution"):
		return "solution"
	if n >= int(a.get("offer_hint_after_failures", 3)) and int(hint_level.get(id, 0)) == 0 and not defs[id].get("hints", []).is_empty():
		return "hint"
	return ""


## Splněný úkol, který se kvůli poslední nápovědě nezapočítal do procvičení. Jde zopakovat bez nápověd.
func can_retake(id: String) -> bool:
	return state(id) == "done" and int(hint_level.get(id, 0)) >= LAST_HINT and is_code_quest(id) and defs[id].type != "demo" \
		and defs[id].get("concepts", []).any(func(c): return Knowledge.by_id.has(c) and not id in Knowledge.progress.get(c, {}).get("quests", []))


func retakes_for(concept: String) -> Array:
	return defs.keys().filter(func(id): return concept in defs[id].get("concepts", []) and can_retake(id))


## Zopakovaný úkol se započítá a hráč dostane druhou polovinu odměny.
func complete_retake(id: String) -> void:
	if not can_retake(id):
		return
	Knowledge.on_quest_completed(id, defs[id].concepts, 0)
	var rewards: Dictionary = defs[id].get("rewards", {})
	GameState.gold += _hinted_share(int(rewards.get("gold", 0)))
	GameState.add_xp(_hinted_share(int(rewards.get("xp", 0))))
	GameState.stars[id] = maxi(int(GameState.stars.get(id, 0)), 2)
	reward_message.emit(("Zopakováno bez nápovědy: %s" if Loc.language == "cs" else "Repeated without hints: %s") % title(id))
	quest_changed.emit(id, "done")
	GameState.autosave()


static func _hinted_share(amount: int) -> int:
	return amount / 2


## Adaptivní nabídka: první nápověda zdarma, i když by stála runy.
func reveal_free_hint(id: String) -> String:
	var runes := GameState.hint_runes
	GameState.hint_runes += hint_cost(int(hint_level.get(id, 0)) + 1)
	var t := reveal_hint(id)
	if t == "":
		GameState.hint_runes = runes
	return t


## Odhalí další nápovědu. Vrací text, nebo "" když nejsou runy.
func reveal_hint(id: String) -> String:
	var next := int(hint_level.get(id, 0)) + 1
	var hints: Array = defs[id].get("hints", [])
	if next > hints.size() or next > max_hint_level():
		return ""
	if GameState.hint_runes < hint_cost(next):
		return ""
	GameState.hint_runes -= hint_cost(next)
	hint_level[id] = next
	if next == 1:
		for c in defs[id].get("concepts", []):
			if Codex.has_entry(c):
				GameState.unlock_codex(c)
	return hint_text(defs[id], next, _localized_hint(hints[next - 1]))


func _localized_hint(hint: Variant) -> String:
	return Tutorial.txt(hint) if hint is Dictionary else Loc.t(hint)


func revealed_hints(id: String) -> Array:
	var out: Array = []
	var hints: Array = defs[id].get("hints", [])
	for i in mini(int(hint_level.get(id, 0)), hints.size()):
		out.append(hint_text(defs[id], i + 1, _localized_hint(hints[i])))
	return out


## D-156: 1. nápověda = „kde hledat“ + zásada pojmu místo pouhého odkazu do Kodexu.
static func hint_text(q: Dictionary, level: int, raw: String) -> String:
	if level != 1 or not (raw.begins_with("Kodex") or raw.begins_with("Codex")):
		return raw
	var cs := Loc.language == "cs"
	var parts: Array[String] = []
	var line := hint_line(q)
	if line >= 0:
		var code_line := _hint_source(q).split("\n")[line].strip_edges().replace("[[", "").replace("]]", "")
		parts.append(("Podívej se na řádek %d: „%s“." if cs else "Look at line %d: “%s”.") % [line + 1, code_line])
	for c in q.get("concepts", []):
		var t := Lessons.tip(str(c))
		if t != "":
			parts.append(t)
			break
	if parts.is_empty():
		return raw
	parts.append("(%s)" % raw)
	return " ".join(parts)


## Kód, který hráč vidí: zlatá okénka v 1. regionu (D-157), jinak startovní kód.
static func _hint_source(q: Dictionary) -> String:
	if q.has("guided_template") and GameState.language_phase <= 1:
		return str(q.guided_template)
	return str(q.get("starter_code", ""))


## Řádek startovního kódu (0-based), kde se liší od referenčního řešení – tam má hráč hledat. -1 = neznámý.
static func hint_line(q: Dictionary) -> int:
	if q.get("type", "") in ["predict_output", "parsons", "combat", "talk", "boss"]:
		return -1
	var a: PackedStringArray = _hint_source(q).split("\n")
	var b: PackedStringArray = str(q.get("solution", "")).split("\n")
	if a.size() <= 1 or b.size() <= 1:
		return -1
	for i in a.size():
		if i >= b.size() or a[i].strip_edges() != b[i].strip_edges():
			# komentář „tvůj kód“ / „vrať…“ je typické místo, kam se píše
			return i
	return -1


# ---------------------------------------------------------------- boj (r1_q07) a hlášení ze hry

## Hráč zabil nepřítele (cast_id = kouzlo, které ho zabilo).
func on_enemy_killed(kind: String, cast_id := 0) -> void:
	for id in defs:
		var q: Dictionary = defs[id]
		if q.type != "combat" or state(id) != "active" or q.goal.kind != kind:
			continue
		if q.goal.get("one_cast", false):
			if cast_id <= 0:
				continue
			_combat_kills[cast_id] = int(_combat_kills.get(cast_id, 0)) + 1
			progress[id] = maxi(int(progress.get(id, 0)), int(_combat_kills[cast_id]))
			var stm := int(_cast_statements.get(cast_id, 99))
			if _combat_kills[cast_id] >= int(q.goal.kills) and stm <= int(q.constraints.get("max_statements", 99)):
				complete(id, compute_stars(id, {"statements": stm}))
		else:
			progress[id] = int(progress.get(id, 0)) + 1
			if progress[id] >= int(q.goal.kills):
				complete(id, compute_stars(id, {}))
		if state(id) != "done":   # complete() už „done“ vyslalo
			quest_changed.emit(id, state(id))


func on_spell_cast(cast_id: int, statements: int) -> void:
	_cast_statements[cast_id] = statements


func on_boss_defeated(boss_id: String) -> void:
	for id in order:   # boss quest má boss_id (bez něj je to Strážce Typů z Regionu 1)
		if defs[id].type == "boss" and defs[id].get("boss_id", "type_guardian") == boss_id and state(id) == "active":
			complete(id)
			return


# ---------------------------------------------------------------- dokončení a odměny

func complete(id: String, stars := 1) -> void:
	if state(id) == "done":
		return
	states[id] = "done"
	GameState.stars[id] = maxi(int(GameState.stars.get(id, 0)), stars)
	var topics: Array = defs[id].get("concepts", [])
	Knowledge.on_quest_completed(id, topics, int(hint_level.get(id, 0)), defs[id].type == "demo")
	if not CodeLanguage.current().is_cpp():
		for topic in topics:
			if Codex.has_entry(topic):
				GameState.unlock_codex(topic)
	_give_rewards(defs[id], stars)
	quest_changed.emit(id, "done")
	reward_message.emit("%s: %s  %s" % [Loc.t("ui.quest_done"), title(id), "★".repeat(stars)])
	for other in defs:
		_check_ready(other)
		if state(other) == "ready":
			quest_changed.emit(other, "ready")
	GameState.autosave()


## XP bonus za hvězdy: +25 % za každou hvězdu nad první.
func _give_rewards(q: Dictionary, stars: int) -> void:
	var r: Dictionary = q.get("rewards", {})
	var gold := int(r.get("gold", 0))
	var xp := int(r.get("xp", 0))
	if int(hint_level.get(q.id, 0)) >= LAST_HINT:   # druhá polovina čeká na zopakování bez nápovědy
		gold -= _hinted_share(gold)
		xp -= _hinted_share(xp)
	GameState.gold += gold
	GameState.hint_runes += 1 if stars >= 3 else 0
	GameState.add_xp(int(round(float(xp) * (1.0 + 0.25 * (stars - 1)))))
	for it in r.get("items", []):
		var item := ItemData.create(it.slot, it.tier, true, int(q.get("region", GameState.region)))
		GameState.inventory.append(item)
		reward_message.emit("%s: %s" % [Loc.t("ui.new_item"), item.display_name])
	if r.has("relic"):   # D-269: odměna za příběh cechu
		var relic := ItemData.make_guild_relic(r.relic)
		GameState.inventory.append(relic)
		reward_message.emit("%s: %s" % [Loc.t("ui.new_item"), relic.display_name])
	for u in r.get("unlocks", []):
		var kv: PackedStringArray = str(u).split(":")
		match kv[0]:
			"codex": GameState.unlock_codex(kv[1])
			"flag":
				if not kv[1] in GameState.flags:
					GameState.flags.append(kv[1])
			"phase":
				if int(kv[1]) > GameState.language_phase:
					GameState.set_phase(int(kv[1]))
					reward_message.emit(Loc.t("ui.phase_unlocked"))


# ---------------------------------------------------------------- dialogy

func dialog_for(npc: String) -> Array:
	if npc.begins_with(RIDDLE):
		return _riddle_nodes(npc.trim_prefix(RIDDLE))
	# nejdřív nabídky a rozpracované questy NPC, pak uzly z dat (úvod, čekání, předání bosse)
	var nodes: Array = _quest_nodes(npc)
	var language := CodeLanguage.current()
	var own: Dictionary = {} if language.is_cpp() else language.data("dialogue")
	if own_idle.has(npc):
		var earlier := _earlier_step(npc)
		if earlier.is_empty():
			nodes.append({"id": "idle"}.merged(own_idle[npc]))
		else:
			var place := LearningProgress.region_name(int(defs[earlier].region))
			nodes.append({"id": "earlier", "cs": "Ještě ne. Příběh cechu na tebe nejdřív čeká jinde: „%s“ (%s)." % [defs[earlier].title_cs, place],
				"en": "Not yet. The guild's story is waiting for you elsewhere first: “%s” (%s)." % [defs[earlier].title_en, place]})
	for node in _dialogs.get(npc, []):
		var key := npc + "." + str(node.id)
		if own.has(key):
			var localized: Dictionary = node.duplicate()
			localized.merge(own[key], true)
			nodes.append(localized)
		else:
			nodes.append(node)
	return nodes


## Krok dřívější kapitoly cechu, bez kterého zadavatel nemá co nabídnout; prázdný text = na nic takového nečeká.
func _earlier_step(npc: String) -> String:
	for id in order:
		if defs[id].get("giver", "") != npc or state(id) == "done":
			continue
		var step := ""
		while not prerequisites_met(id):
			id = defs[id].prerequisites.filter(func(before): return state(before) != "done")[0]
			if defs[id].type != "field":
				break
			step = id
		return step if step != "" and defs[step].giver != npc else ""
	return ""


## Uzly dialogu generované z questů, které NPC zadává (nabídka, rozpracovaný quest).
## Nepovinný mezikrok nesmí zakrýt úkol, na který příběh čeká: jde až za něj a vede k němu poslední odpověď.
func _quest_nodes(npc: String) -> Array:
	var out: Array = []
	var practice: Array = []
	for id in order:
		var q: Dictionary = defs[id]
		if q.get("giver", "") != npc or q.get("main", false):
			continue
		var into := practice if q.get("practice", false) else out
		if available(id):
			into.append({"id": "offer_" + id, "if": "quest_available:" + id, "cs": story(id), "en": story(id),
				"choices": [{"cs": "Pustím se do toho.", "en": "I'm on it.", "action": ("start_quest:%s;open_quest:%s" % [id, id]) if is_code_quest(id) else "start_quest:" + id, "next": ""},
					{"cs": "Později.", "en": "Later.", "next": ""}]})
		elif q.type == "field" and state(id) == "ready":
			var thanks: Dictionary = q.get("thanks", {"cs": "Díky, to nám pomůže. Tady je slíbená odměna.", "en": "Thanks, that will help us. Here's your reward."})
			into.append({"id": "ready_" + id, "if": "quest_ready:" + id, "cs": thanks.cs, "en": thanks.en,
				"choices": [{"cs": "Převzít odměnu", "en": "Collect reward", "action": "complete_quest:" + id, "next": ""}]})
		elif state(id) == "active":
			var text := story(id) if q.type != "combat" else "%s\n(%d / %d)" % [story(id), int(progress.get(id, 0)), int(q.goal.kills)]
			var choices: Array = [{"cs": "Zatím ne.", "en": "Not yet.", "next": ""}]
			if q.type not in ["combat", "field"]:
				choices.push_front({"cs": "Ukaž mi úkol.", "en": "Show me the task.", "action": "open_quest:" + id, "next": ""})
			into.append({"id": "active_" + id, "if": "quest_active:" + id, "cs": text, "en": text, "choices": choices})
	if not practice.is_empty():
		for node: Dictionary in out:
			node.choices.append({"cs": "Máš něco menšího na procvičení?", "en": "Got something smaller to practise on?", "next": practice[0].id})
	return out + practice


## D-269: hádanka polního úkolu. Postava ukáže kousek kódu a chce vědět, co vypíše.
const RIDDLE := "riddle_"
func _riddle_nodes(id: String) -> Array:
	var riddle: Dictionary = defs[id].riddle
	var ask := {"id": "ask", "if": "quest_active:" + id, "choices": []}
	var right := {"id": "right", "only_next": true}
	var wrong := {"id": "wrong", "only_next": true, "choices": [
		{"cs": "Zkusím to znovu.", "en": "Let me try again.", "next": "ask"}, {"cs": "Později.", "en": "Later.", "next": ""}]}
	var shown := str(riddle.code).strip_edges(false)
	for table: String in riddle.get("tables", {}):   # SQL: dotaz bez tabulky by nešel rozluštit
		var rows: Array = [riddle.tables[table].columns] + riddle.tables[table].rows
		shown += "\n\n%s:\n%s" % [table, "\n".join(rows.map(func(row): return " | ".join(row.map(func(cell): return str(json_value(cell))))))]
	for lang in ["cs", "en"]:
		ask[lang] = "%s\n\n%s" % [riddle.question[lang], shown]
		right[lang] = "%s\n\n%s" % [riddle.why[lang], defs[id].thanks[lang]]
		wrong[lang] = str(riddle.hint[lang])
	for i in riddle.answers.size():
		var correct: bool = i == int(riddle.correct)
		ask.choices.append({"cs": str(riddle.answers[i]), "en": str(riddle.answers[i]),
			"action": "complete_quest:" + id if correct else "", "next": "right" if correct else "wrong"})
	return [ask, right, wrong]


## Vybere první uzel dialogu, jehož podmínky platí.
func pick_node(npc: String) -> Dictionary:
	for n in dialog_for(npc):
		if n.get("only_next", false):
			continue   # uzel dosažitelný jen přes „next“ z jiného uzlu
		if n.has("if") and not check(n["if"]):
			continue
		if n.has("if_not") and check(n["if_not"]):
			continue
		return n
	return {}


func node_by_id(npc: String, id: String) -> Dictionary:
	for n in dialog_for(npc):
		if n.id == id:
			return n
	return {}


func check(cond: String) -> bool:
	if cond.contains("&"):
		for c in cond.split("&"):
			if not check(c):
				return false
		return true
	if cond.begins_with("!"):
		return not check(cond.substr(1))
	var parts := cond.split(":")
	var id := parts[1] if parts.size() > 1 else ""
	match parts[0]:
		"quest_started": return state(id) != "inactive"
		"quest_active": return state(id) == "active"
		"quest_ready": return state(id) == "ready"
		"quest_done": return state(id) == "done"
		"quest_available": return available(id)
		"flag": return id in GameState.flags
		"boss_ready": return Knowledge.boss_ready(id).ok
	return false


func run_actions(actions: String) -> void:
	for a in actions.split(";", false):
		var p := a.split(":")
		match p[0]:
			"start_quest": start(p[1])
			"complete_quest": complete(p[1])
			"open_quest": request_ui.emit("open_quest", p[1])
			"open_smithy": request_ui.emit("open_smithy", "")
			"open_altar": request_ui.emit("open_altar", "")


func to_dict() -> Dictionary:
	return {"states": states, "progress": progress, "solutions": solutions, "attempts": attempts, "hint_level": hint_level,
		"test_failures": test_failures, "assignments": ASSIGNMENTS}


func from_dict(d: Dictionary) -> void:
	reset()
	for id in d.get("states", {}):
		if defs.has(id):
			states[id] = d.states[id]
	progress = d.get("progress", {})
	solutions = d.get("solutions", {})
	attempts = d.get("attempts", {})
	hint_level = d.get("hint_level", {})
	test_failures = d.get("test_failures", {})
	_update_drafts(int(d.get("assignments", 1)))


## Úkoly, které mají od uložení hry nové zadání (D-290): nápovědy a neúspěchy patřily ke starému, takže začnou znovu.
## Rozepsaný kód se nemaže, zůstane v komentáři pod novým zadáním. Hotové úkoly se nemění.
func _update_drafts(saved: int) -> void:
	for id in defs:
		var task: Dictionary = defs[id].get("lesson", defs[id])
		if int(task.get("revision", 1)) <= saved or state(id) in ["ready", "done"]:
			continue
		for counts: Dictionary in [attempts, hint_level, test_failures]:
			counts.erase(id)
		if solutions.has(id):
			solutions[id] = _with_new_assignment(task, str(solutions[id]))


static func _with_new_assignment(task: Dictionary, old: String) -> String:
	var fresh := str(task.get("template", task.get("starter_code", "")))
	# hack má cizí řádky zamčené a odpověď na otázku není kód, tam se začíná znovu
	if task.get("type", "") in ["hack", "predict_output", "parsons", "demo"] or old.strip_edges().is_empty():
		return fresh
	var mark := CodeLanguage.for_quest(task).comment
	var note := "Úkol má nové zadání. Tvůj dřívější kód:" if Loc.language == "cs" else "This quest has a new assignment. Your earlier code:"
	var lines := Array(old.strip_edges().split("\n")).map(func(line): return ("%s %s" % [mark, line]).strip_edges(false, true))
	return "%s\n\n%s %s\n%s\n" % [fresh.strip_edges(false, true), mark, note, "\n".join(lines)]
