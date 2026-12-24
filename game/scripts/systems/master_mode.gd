class_name MasterMode
extends RefCounted
## Režim Mistra (DESIGN_ONBOARDING §14.5): po dohrání Mistrovského díla generované algoritmické výzvy s místním žebříčkem.
## Výzvy jsou v data/master/challenges.json (generuje tools/data/master_content.py). Každé kolo: generátor vstupu
## (C++, semínko na stdin) a referenční řešení se přeloží hráčovým kompilátorem, skryté testy vzniknou z několika
## semínek a očekávané výstupy spočítá reference – kolo je pokaždé jiné a nezávisí na rychlosti počítače.

const DATA := "res://data/master/challenges.json"
static var save_path := "user://master_mode.json"   ## testy používají vlastní soubor
const TOP := 5

static var _data: Dictionary = {}


static func unlocked() -> bool:
	return "masterwork_done" in GameState.flags


static func data() -> Dictionary:
	if not CodeLanguage.current().is_cpp():
		return CodeLanguage.current().data("master")
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


static func challenges() -> Array:
	return data().get("challenges", [])


static func challenge(id: String) -> Dictionary:
	for c in challenges():
		if c.id == id:
			return c
	return {}


static func text(d: Variant) -> String:
	if d is Dictionary:
		return str(d.get(Loc.language, d.get("cs", "")))
	return str(d)


## Připraví kolo výzvy jako quest typu native (ukázkové testy viditelné, generované skryté). Vrací {error} při chybě.
static func make_round(id: String, seed_value: int) -> Dictionary:
	var ch := challenge(id)
	if ch.is_empty():
		return {"error": "neznámá výzva " + id}
	if not CodeLanguage.current().is_cpp():
		return _interpreted_round(ch, seed_value)
	var c := Quests.native_compiler()
	if c.is_empty():
		return {"error": "V počítači chybí kompilátor C++: " + CompilerBackend.local_install_command()}
	var gen := CompilerBackend.cached_build(c, {"main.cpp": str(ch.generator)})
	if not gen.ok:
		return {"error": "generátor nejde přeložit: " + str(gen.output).left(300)}
	var ref := CompilerBackend.cached_build(c, {"main.cpp": str(ch.solution)})
	if not ref.ok:
		return {"error": "referenční řešení nejde přeložit: " + str(ref.output).left(300)}
	var tests: Array = []
	for s in ch.get("samples", []):
		tests.append({"input": s.input, "expect_output": s.expect_output, "visible": true})
	for i in int(data().get("hidden_tests", 4)):
		var input := CompilerBackend.run(gen.exe, str(seed_value + i * 7919), 20000, 64 * 1024 * 1024)
		var expected := CompilerBackend.run(ref.exe, input.stdout, 20000, 16 * 1024 * 1024)
		tests.append({"input": input.stdout, "expect_output": expected.stdout, "visible": false,
			"category": "generovaný test %d" % (i + 1) if Loc.language == "cs" else "generated test %d" % (i + 1)})
	return {"id": "master_" + id, "type": "native", "master": id, "difficulty": int(ch.get("difficulty", 1)),
		"title": text(ch.title), "story": text(ch.story), "starter_code": str(ch.starter_code), "solution": str(ch.solution),
		"tests": tests, "constraints": {}, "concepts": [], "phase": 8}


## Kolo v jazyce s vestavěným interpretem: vstupy vygeneruje hra, výsledky spočítá vzorové řešení.
static func _interpreted_round(ch: Dictionary, seed_value: int) -> Dictionary:
	var language := CodeLanguage.current()
	var runtime := language.runtime()
	var compiled: Dictionary = runtime.compile(str(ch.solution))
	if not compiled.ok:
		return {"error": compiled.diagnostics[0].message}
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var samples: Array = ch.samples.duplicate(true)
	var tests := []
	for i in samples.size() + int(data().get("hidden_tests", 4)):
		var test: Dictionary = language.master_case(ch, samples[i] if i < samples.size() else _sample(ch.id, rng))
		var result: Dictionary = runtime.run(ch.entry, Quests.json_value(test.args), Quests.run_options(test, 20000))
		if not result.ok:
			return {"error": result.errors[0].message}
		test.expect = result.return_value
		test.visible = i < samples.size()
		tests.append(test)
	return {"id": "master_" + ch.id, "type": "write_function", "code_language": language.id, "master": ch.id,
		"entry": ch.entry, "phase": 8, "difficulty": int(ch.difficulty), "title": text(ch.title),
		"story": text(ch.story), "starter_code": ch.starter_code, "solution": ch.solution,
		"tests": tests, "constraints": {"max_steps": 20000}, "concepts": []}


static func _numbers(rng: RandomNumberGenerator, count: int, low: int, high: int) -> Array:
	var values := []
	for i in count:
		values.append(rng.randi_range(low, high))
	return values


static func _sample(id: String, rng: RandomNumberGenerator) -> Array:
	match id:
		"m_primes":
			var lower := rng.randi_range(0, 60)
			return [lower, lower + rng.randi_range(0, 30)]
		"m_brackets":
			var text_value := ""
			for i in rng.randi_range(1, 7):
				text_value = str(["()", "[]", "{}"][rng.randi_range(0, 2)]).insert(1, text_value)
			return [text_value if rng.randi_range(0, 1) == 1 else text_value + "]"]
		"m_pairs":
			return [_numbers(rng, 12, -6, 6), rng.randi_range(-8, 8)]
		"m_islands", "m_maze":
			var rows := []
			var width := rng.randi_range(3, 5)
			var height := rng.randi_range(3, 5)
			for y in height:
				var row := ""
				for x in width:
					if id == "m_islands":
						row += str(rng.randi_range(0, 1))
					else:
						var corner := (x == 0 and y == 0) or (x == width - 1 and y == height - 1)
						row += "." if corner or rng.randi_range(0, 2) != 0 else "#"
				rows.append(row)
			return [rows]
		"m_knapsack":
			return [_numbers(rng, 6, 1, 7), _numbers(rng, 6, 1, 12), rng.randi_range(5, 14)]
	return [_numbers(rng, rng.randi_range(3, 18), -9, 9)]


static func board_path() -> String:
	return save_path if CodeLanguage.current().is_cpp() else "%s_%s.json" % [save_path.get_basename(), GameState.coding_language]


## Body: 100 za každý stupeň obtížnosti + až 100 za rychlost (ztrácí se za 30 minut) − 10 za každý neúspěšný běh testů;
## nejméně polovina základu.
static func score(difficulty: int, seconds: int, failed_runs: int) -> int:
	var base := 100 * difficulty
	var bonus := maxi(0, 100 - seconds / 18)
	return maxi(base / 2, base + bonus - 10 * failed_runs)


static func load_board() -> Dictionary:
	if not FileAccess.file_exists(board_path()):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(board_path()))
	return d if d is Dictionary else {}


## Zapíše výsledek do místního žebříčku (nejlepších TOP pro každou výzvu). Vrací pořadí výsledku (1 = nejlepší, 0 = mimo).
static func record(id: String, seconds: int, failed_runs: int) -> int:
	var ch := challenge(id)
	var entry := {"score": score(int(ch.get("difficulty", 1)), seconds, failed_runs), "seconds": seconds,
		"failed": failed_runs, "date": Time.get_date_string_from_system()}
	var board := load_board()
	var list: Array = board.get(id, [])
	list.append(entry)
	list.sort_custom(func(a, b): return int(a.score) > int(b.score) or (int(a.score) == int(b.score) and int(a.seconds) < int(b.seconds)))
	var rank := list.find(entry) + 1
	board[id] = list.slice(0, TOP)
	var f := FileAccess.open(board_path(), FileAccess.WRITE)
	f.store_string(JSON.stringify(board, " "))
	f.close()
	return rank if rank <= TOP else 0


static func best(id: String) -> int:
	var list: Array = load_board().get(id, [])
	return int(list[0].score) if not list.is_empty() else 0


static func total() -> int:
	var s := 0
	for c in challenges():
		s += best(str(c.id))
	return s
