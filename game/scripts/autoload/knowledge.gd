extends Node
## KnowledgeSystem (DESIGN_ONBOARDING §7): Strom Znalostí, stav pojmů a výběr opakovacích výzev.
## Pojem: neznámý → seznámen (prošel ukázkou / prologem) → procvičený (≥ 3 questy s pojmem bez nápovědy 3. úrovně, v kódu
## "mastered", stačí na bosse) → zvládnutý (zkouška z nástěnky: vlastní kód bez nápovědy, s odstupem). Zkouška se vrací.
## Data o pokroku zůstávají jen lokálně v savu.

signal concept_changed(id: String, status: String)
signal board_refreshed

const DATA := "res://data/knowledge/concepts.json"
const CHALLENGES := "res://data/knowledge/challenges.json"
const BOARD_SIZE := 3
const REVIEW_AGE := 6        ## D-162: po kolika dokončených úlohách je pojem „dávno“ (opakování ×2)
const EXAM_WAIT := 4          ## po kolika dalších úlohách se z procvičeného pojmu dá skládat zkouška
const EXAM_TRIES := 3         ## kolikrát smí hráč při zkoušce spustit testy
const BOARD_XP := {"practice": 25, "review": 45, "exam": 60}
const DUEL_SECONDS := 60.0   ## D-161: časový limit kódového souboje
const DUEL_GOLD := 25

var concepts: Array = []
var by_id: Dictionary = {}
var mastery_quests := 3
var boss_requires: Dictionary = {}
var region_names: Dictionary = {}
var region_order: Array = []
var templates: Array = []
## id → {familiar: bool, quests: [quest/výzva], errors: int, last_used: int, exams: int, exam_at: int}
var progress: Dictionary = {}
var clock := 0                 ## počítadlo dokončených úloh (stáří pojmů)
var board: Array = []          ## aktuální výzvy na nástěnce (definice ve formátu questu)
var board_round := 0
var titled := false           ## titul Arcimág získaný ve starší verzi, kdy stačilo procvičení


func _ready() -> void:
	load_curriculum()


func load_curriculum() -> void:
	var language := CodeLanguage.current()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA)) if language.is_cpp() else language.curriculum()
	by_id.clear()
	concepts = d.concepts
	mastery_quests = int(d.get("mastery_quests", 3))
	boss_requires = d.get("boss_requires", {})
	region_names = d.get("regions", {})
	region_order = d.get("region_order", [])
	for c in concepts:
		by_id[c.id] = c
	var ch: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CHALLENGES)) if language.is_cpp() else d
	templates = ch.challenges


func reset() -> void:
	progress = {}
	clock = 0
	board = []
	board_round = 0
	titled = false


func _entry(id: String) -> Dictionary:
	if not progress.has(id):
		progress[id] = {"familiar": false, "quests": [], "errors": 0, "last_used": 0}
	return progress[id]


func name_of(id: String) -> String:
	var c: Dictionary = by_id.get(id, {})
	return Tutorial.txt(c.get("name", id)) if not c.is_empty() else id


func status(id: String) -> String:
	if not progress.has(id):
		return "unknown"
	var e: Dictionary = progress[id]
	if e.quests.size() >= mastery_quests:
		return "mastered"
	if e.familiar or not e.quests.is_empty():
		return "familiar"
	return "unknown"


## Stav pro hráče: procvičený pojem se zkouškou je „proven“.
func stage(id: String) -> String:
	return "proven" if proven(id) else status(id)


func proven(id: String) -> bool:
	return status(id) == "mastered" and int(progress[id].get("exams", 0)) > 0


## Zkoušet jde jen pojem, pro který existuje výzva v odemčené fázi. Hlavní pojem výzvy je první.
func exam_templates(id: String) -> Array:
	return templates.filter(func(t): return t.concepts[0] == id and int(t.get("phase", 1)) <= GameState.language_phase)


func exam_due(id: String) -> bool:
	return status(id) == "mastered" and clock >= int(progress[id].get("exam_at", 0)) and not exam_templates(id).is_empty()


## Kolik úloh zbývá do další zkoušky (0 = hned).
func exam_wait(id: String) -> int:
	return maxi(0, int(progress.get(id, {}).get("exam_at", 0)) - clock)


## Po úspěchu se odstup zdvojnásobí, po neúspěchu se zkouška vrátí brzy.
func on_exam_finished(id: String, passed: bool) -> void:
	var e := _entry(id)
	if passed:
		e.exams = int(e.get("exams", 0)) + 1
		e.exam_at = clock + EXAM_WAIT * int(pow(2, mini(int(e.exams), 5)))
	else:
		e.exam_at = clock + 2
		e.errors += 1
	concept_changed.emit(id, status(id))


func on_exam_failed(ch: Dictionary) -> void:
	on_exam_finished(str(ch.exam), false)
	board = board.filter(func(b): return b.id != ch.id)
	board_refreshed.emit()


func mark_familiar(id: String) -> void:
	if not by_id.has(id):
		return
	var e := _entry(id)
	if not e.familiar:
		e.familiar = true
		concept_changed.emit(id, status(id))


## Quest dokončen: pojmy jsou „seznámené“; bez nápovědy 3. úrovně se quest počítá do zvládnutí.
func on_quest_completed(quest_id: String, quest_concepts: Array, hint_level: int, demo := false) -> void:
	clock += 1
	for c in quest_concepts:
		if not by_id.has(c):
			continue
		var before := status(c)
		var e := _entry(c)
		e.familiar = true
		e.last_used = clock
		if not demo and hint_level < 3 and not quest_id in e.quests:
			e.quests.append(quest_id)
		if status(c) != before:
			if status(c) == "mastered":
				e.exam_at = clock + EXAM_WAIT
			concept_changed.emit(c, status(c))


## Neúspěšný pokus: chyby v pojmu → nástěnka ho bude nabízet častěji.
func on_failure(quest_concepts: Array) -> void:
	for c in quest_concepts:
		if by_id.has(c):
			_entry(c).errors += 1


## Smí hráč vyzvat bosse? {ok, missing: [pojmy, které ještě nejsou zvládnuté]}.
func boss_ready(boss_quest: String) -> Dictionary:
	var missing: Array = []
	for c in boss_requires.get(boss_quest, []):
		if status(c) != "mastered":
			missing.append(c)
	return {"ok": missing.is_empty(), "missing": missing}


func missing_text(missing: Array) -> String:
	var parts: Array = []
	for c in missing:
		var e: Dictionary = progress.get(c, {})
		var text := "%s (%d/%d)" % [name_of(c), e.get("quests", []).size(), mastery_quests]
		var again := Quests.retakes_for(c)
		if not again.is_empty():
			text += (" – v deníku zopakuj „%s“" if Loc.language == "cs" else " – repeat “%s” from your journal") % Quests.title(again[0])
		parts.append(text)
	return ", ".join(parts)


func concepts_of_region(region: String) -> Array:
	return concepts.filter(func(c): return str(c.region) == region)


func counts() -> Dictionary:
	var out := {"unknown": 0, "familiar": 0, "mastered": 0, "proven": 0}
	for c in concepts:
		out[stage(c.id)] += 1
	return out


## Titul Arcimág: každý pojem procvičený a u těch, které zkouška umí ověřit, i zvládnutý (DESIGN_ONBOARDING §14.4).
func archmage() -> bool:
	return titled or concepts.all(func(c): return proven(c.id) or status(c.id) == "mastered" and not _examinable(c.id))


func _examinable(id: String) -> bool:
	return templates.any(func(t): return t.concepts[0] == id)


# ---------------------------------------------------------------- nástěnka (opakování)

## Nové výzvy při návratu do vesnice. Preferuje pojmy, které hráč dlouho nepoužil nebo v nich chyboval.
func refresh_board(seed_value := -1) -> Array:
	board_round += 1
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value if seed_value >= 0 else 9173 + board_round * 7919 + clock * 131
	var phase := GameState.language_phase
	var scored: Array = []
	for t in templates:
		if int(t.get("phase", 1)) > phase:
			continue
		var score := 0.0
		for c in t.concepts:
			var e: Dictionary = progress.get(c, {})
			if e.is_empty():
				continue     # neznámé pojmy se neopakují
			score += float(clock - int(e.last_used)) + 3.0 * float(e.errors)
		if score == 0.0 and not t.concepts.any(func(c): return progress.has(c)):
			continue
		scored.append([score + rng.randf() * 2.0, t])
	scored.sort_custom(func(a, b): return a[0] > b[0])
	board = []
	# nejdřív zkoušky z procvičených pojmů (nejvýš dvě, nejdéle čekající první), zbytek procvičování
	var due: Array = concepts.map(func(c): return c.id).filter(exam_due)
	due.sort_custom(func(a, b): return int(progress[a].get("exam_at", 0)) < int(progress[b].get("exam_at", 0)))
	var used := {}
	for id in due.slice(0, BOARD_SIZE - 1):
		var pool := exam_templates(id)
		var t: Dictionary = pool[rng.randi_range(0, pool.size() - 1)]
		used[t.id] = true
		board.append(make_exam(id, t, rng))
	for entry in scored:
		if board.size() < BOARD_SIZE and not used.has(entry[1].id):
			board.append(instantiate(entry[1], rng))
	board_refreshed.emit()
	return board


func make_exam(id: String, t: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var ch := instantiate(t, rng)
	var cs := Loc.language == "cs"
	ch.id = "exam_%s_%d" % [t.id, board_round]
	ch.exam = id
	ch.review = false
	ch.tries = EXAM_TRIES
	ch.title = ("Zkouška: " if cs else "Exam: ") + name_of(id)
	ch.story += ("\n\nZkouška je bez nápověd. Testy smíš spustit %d×, tak si kód nejdřív projdi v hlavě." if cs
		else "\n\nThe exam has no hints. You may run the tests %d times, so walk through your code first.") % EXAM_TRIES
	return ch


static func reward_xp(ch: Dictionary) -> int:
	return BOARD_XP["exam" if ch.has("exam") else "review" if ch.get("review", false) else "practice"]


## Text s dosazenou hodnotou; samotné číslo zůstane číslem.
func _filled(cell: Variant, sub: Callable) -> Variant:
	if not cell is String or not cell.contains("{"):
		return cell
	var value: String = sub.call(cell)
	return int(value) if value.is_valid_int() else value


## Argument testu výzvy. Samotný text je vždy číslo k dosazení. Uvnitř seznamů a slovníků je číslem
## jen holý parametr "{a}"; jiný text tam zůstane textem, i když se do něj číslo dosadí ("{a} 2").
func _argument(a: Variant, sub: Callable, nested := false) -> Variant:
	if a is Array:
		return a.map(func(item): return _argument(item, sub, true))
	if a is Dictionary:
		var filled := {}
		for key in a:
			filled[key] = _argument(a[key], sub, true)
		return filled
	if a is String:
		var value: String = sub.call(a)
		var bare: bool = a.begins_with("{") and a.ends_with("}") and value.is_valid_int()
		return int(value) if bare or not nested else value
	return a


## Šablona výzvy → konkrétní úloha: dosadí čísla a dopočítá očekávané výsledky referenčním řešením.
func instantiate(t: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var vals := {}
	for k in t.get("params", {}):
		var r: Array = t.params[k]
		vals[k] = rng.randi_range(int(r[0]), int(r[1]))
	var sub := func(s: String) -> String:
		for k in vals:
			s = s.replace("{%s}" % k, str(vals[k]))
		return s
	var solution: String = sub.call(str(t.solution))
	var tests: Array = []
	var rt := CodeLanguage.for_quest(t).runtime()
	rt.compile(solution, CppLiteRuntime.flags_for_phase(8), "cs")
	rt.set_host(func(_fn, _a): return null)
	for tt in t.tests:
		var args: Array = []
		for a in tt.get("args", []):
			args.append(_argument(a, sub))
		if t.has("code_language"):   # stejně jako při kontrole řešení: 3.0 z JSON je celé číslo 3
			args = Quests.json_value(args)
		var test: Dictionary = tt.duplicate(true)
		test.args = args
		test.visible = tt.get("visible", true)
		test.category = tt.get("category", "")
		if tt.has("tables"):   # SQL: čísla výzvy se dosadí i do řádků tabulek
			for table in test.tables.values():
				table.rows = table.rows.map(func(row): return row.map(func(cell): return _filled(cell, sub)))
		var r: Dictionary = rt.run(str(t.entry), args, Quests.run_options(test, 10000))
		test.expect = r.return_value
		tests.append(test)
	# D-162: pojem dlouho nepoužitý → „Opakování“ s dvojnásobnou odměnou
	var stale: bool = t.concepts.all(func(c): return progress.has(c) and clock - int(progress[c].last_used) >= REVIEW_AGE)
	var title_prefix := ("Opakování ×2: " if Loc.language == "cs" else "Review ×2: ") if stale else ""
	return {"id": "board_%s_%d" % [t.id, board_round], "template": t.id, "type": "write_function", "entry": t.entry, "review": stale,
		"code_language": t.get("code_language", "cpp"), "signature": t.signature, "phase": int(t.get("phase", 1)), "concepts": t.concepts,
		"title": title_prefix + sub.call(Tutorial.txt(t.title)), "story": sub.call(Tutorial.txt(t.story)),
		"starter_code": sub.call(str(t.starter_code)), "solution": solution, "tests": tests, "constraints": {}}


func on_challenge_completed(ch: Dictionary) -> void:
	on_quest_completed(str(ch.id), ch.concepts, 0)
	board = board.filter(func(b): return b.id != ch.id)
	var review: bool = ch.get("review", false)
	if ch.has("exam"):
		on_exam_finished(str(ch.exam), true)
	GameState.add_xp(reward_xp(ch))
	GameState.hint_runes += 1
	if review:
		GameState.gold += 15
	if ch.get("duel", false) and ch.get("in_time", false):
		GameState.gold += DUEL_GOLD
		GameState.flags.append("duel_won")
	board_refreshed.emit()


## D-161: kódový souboj s učitelem – náhodná známá výzva s časovým limitem; v limitu bonus zlata.
func make_duel(seed_value := -1) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value if seed_value >= 0 else Time.get_ticks_usec()
	var pool: Array = templates.filter(func(t): return int(t.get("phase", 1)) <= GameState.language_phase \
		and t.concepts.all(func(c): return progress.has(c)))
	if pool.is_empty():
		pool = templates.filter(func(t): return int(t.get("phase", 1)) <= GameState.language_phase)
	if pool.is_empty():
		return {}
	var ch := instantiate(pool[rng.randi_range(0, pool.size() - 1)], rng)
	ch.id = "duel_%d" % rng.randi()
	ch.duel = true
	ch.review = false
	ch.time_limit = DUEL_SECONDS
	ch.title = ("Souboj s učitelem: " if Loc.language == "cs" else "Duel with the teacher: ") + str(ch.title).replace("Opakování ×2: ", "").replace("Review ×2: ", "")
	return ch


func to_dict() -> Dictionary:
	return {"progress": progress, "clock": clock, "board_round": board_round, "titled": titled, "exams": true}


func from_dict(d: Dictionary) -> void:
	reset()
	progress = d.get("progress", {})
	clock = int(d.get("clock", 0))
	board_round = int(d.get("board_round", 0))
	titled = d.get("titled", false) or false   # poškozená uložená hra tu může mít i jiný typ
	if d.has("exams") or progress.is_empty():
		return
	# Hra z v0.1.41 a starší: titul platil za tehdejší pojmy. Pojmy, které hotové úkoly dostaly až potom,
	# hráč aspoň zná, jinak by je nástěnka nikdy nenabídla.
	var needed := concepts.size() if CodeLanguage.current().first_topics == 0 else CodeLanguage.current().first_topics
	titled = titled or concepts.filter(func(c): return status(c.id) == "mastered").size() >= needed
	for id in Quests.states:
		if Quests.states[id] == "done":
			for c in Quests.defs[id].get("concepts", []):
				if by_id.has(c):
					_entry(c).familiar = true
