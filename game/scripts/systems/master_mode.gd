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


## Body: 100 za každý stupeň obtížnosti + až 100 za rychlost (ztrácí se za 30 minut) − 10 za každý neúspěšný běh testů;
## nejméně polovina základu.
static func score(difficulty: int, seconds: int, failed_runs: int) -> int:
	var base := 100 * difficulty
	var bonus := maxi(0, 100 - seconds / 18)
	return maxi(base / 2, base + bonus - 10 * failed_runs)


static func load_board() -> Dictionary:
	if not FileAccess.file_exists(save_path):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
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
	var f := FileAccess.open(save_path, FileAccess.WRITE)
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
