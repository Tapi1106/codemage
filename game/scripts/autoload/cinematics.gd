extends Node
## Filmové předěly (docs/CINEMATICS.md): videa z tools/cinematics/build.py a jejich seznam data/cinematics.json.
## play_trigger() pustí po sobě všechny dosud neviděné filmy spouštěče (podle „order“) a vrátí se, až doběhnou.
## Viděný film má v uložené hře značku cine:<id> a v nastavení se odemkne v galerii hlavního menu.
## Videa dodává FilmFiles (D-297). Chybí-li seznam nebo video, film se tiše přeskočí. V testech, nástrojích a bez obrazu se nic nepřehrává.

const CinematicPlayer = preload("res://scripts/ui/cinematic_player.gd")
const LIST := "res://data/cinematics.json"
const FLAG := "cine:"

var files: FilmFiles             ## stažená videa; bez nich se žádný film nepustí
var films: Dictionary = {}       ## id → {title, duration, order, trigger, captions}, seřazené podle order
var _player: CanvasLayer         ## právě běžící přehrávač (jeden pro celou řadu filmů)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	files = FilmFiles.new()
	add_child(files)
	load_list()
	Skills.element_unlocked.connect(func(id: String): play_trigger.call_deferred("element:" + id))
	Skills.skill_learned.connect(func(id: String): play_trigger.call_deferred(trigger_for_skill(id)))
	Quests.quest_changed.connect(_on_quest_changed)


## Spouštěč filmu živlu pro naučenou dovednost: první dovednost ve větvi živlu pustí jeho film. Arkánu, oheň
## a led hráč umí od začátku, takže by se k jejich filmu přes odemčení živlu nikdy nedostal.
func trigger_for_skill(id: String) -> String:
	var branch := str(Skills.by_id.get(id, {}).get("branch", ""))
	return "element:" + branch if Skills.element_index(branch) >= 0 else ""


## Načte seznam filmů; poškozený nebo chybějící soubor = žádné filmy.
func load_list(path := LIST) -> void:
	films = {}
	if not FileAccess.file_exists(path):
		return
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or typeof(json.data) != TYPE_DICTIONARY:
		return
	var data: Dictionary = json.data
	var ids: Array = data.keys().filter(func(id): return data[id] is Dictionary)
	ids.sort_custom(func(a, b): return [float(data[a].get("order", 100)), str(a)] < [float(data[b].get("order", 100)), str(b)])
	for id in ids:
		films[str(id)] = data[id]


func path_of(id: String) -> String:
	return files.path_of(id) if files != null else ""


## Video filmu je stažené (seznam ho zná a soubor existuje).
func has_video(id: String) -> bool:
	return films.has(id) and path_of(id) != ""


## Filmy jde ukázat jen ve hře s obrazem – ne v testech (GUT), nástrojích ani headless.
func can_show() -> bool:
	return DisplayServer.get_name() != "headless" and not Settings.running_tests() and Settings.data_root() == "user://"


func is_playing() -> bool:
	return is_instance_valid(_player)


func seen(id: String) -> bool:
	return FLAG + id in GameState.flags


## Dosud neviděné filmy spouštěče v pořadí podle order.
func pending(trigger: String) -> Array[String]:
	var out: Array[String] = []
	if trigger.is_empty():
		return out
	for id: String in films:
		if str(films[id].get("trigger", "")) == trigger and not seen(id) and has_video(id):
			out.append(id)
	return out


## Pustí se něco? Volající podle toho rozhodne, jestli na film čekat (jinak vše běží jako dosud).
func has_pending(trigger: String) -> bool:
	return Settings.cinematics and can_show() and not pending(trigger).is_empty()


## Značky jen přibývají: cine:<id> v uložené hře a seznam viděných filmů pro galerii.
func mark_seen(id: String) -> void:
	if not seen(id):
		GameState.flags.append(FLAG + id)
	if not id in Settings.seen_cinematics:
		Settings.seen_cinematics.append(id)
		Settings.save_settings()


## Přehraje dosud neviděné filmy spouštěče a počká na jejich konec. Bez filmů se vrátí hned.
func play_trigger(trigger: String) -> void:
	if not can_show():
		return
	_unlock_missing(trigger)
	if not Settings.cinematics:
		return
	var ids := pending(trigger)
	if ids.is_empty():
		return
	for id in ids:
		mark_seen(id)
	await _show(ids)


## Film, který ještě není stažený, hráč v příběhu mine. Galerie mu ho po stažení nabídne jako odemčený.
func _unlock_missing(trigger: String) -> void:
	var missed := films.keys().filter(func(id): return trigger != "" and str(films[id].get("trigger", "")) == trigger and \
		not has_video(id) and not id in Settings.seen_cinematics)
	if not missed.is_empty():
		Settings.seen_cinematics.append_array(missed)
		Settings.save_settings()


## Uložená hra z doby před filmy: co hráč v příběhu už prošel, má v galerii odemčené. Nic se nepřehrává.
func unlock_past() -> void:
	var fresh := films.keys().filter(func(id): return not id in Settings.seen_cinematics and \
		_happened(str(films[id].get("trigger", ""))))
	if not fresh.is_empty():
		Settings.seen_cinematics.append_array(fresh)
		Settings.save_settings()


func _happened(trigger: String) -> bool:
	var id := trigger.get_slice(":", 1)
	match trigger.get_slice(":", 0):
		"new_game":
			return "prologue_done" in GameState.flags
		"boss":
			return BossIntro.flag_for(id) in GameState.flags or _happened("boss_defeated:" + id)
		"boss_defeated":
			return "arena_reward:boss_r%d" % (BossIntro.EPITHET.keys().find(id) + 1) in GameState.flags
		"element":
			return GameState.skills.any(func(skill): return trigger_for_skill(str(skill)) == trigger) or \
				(id in GameState.known_elements and not id in Skills.data.get("start_elements", []))
		"act2":
			return GameState.region >= 10 or "act2_done" in GameState.flags
		"ending", "post_credits":
			return "act2_done" in GameState.flags
	return false


## Galerie: přehraje film znovu (i viděný, i s vypnutými předěly).
func play(id: String) -> void:
	if not has_video(id) or not can_show():
		return
	await _show([id])


## Položky galerie: všechny filmy, které ve hře jsou; neviděné jsou zamčené.
func gallery() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in films:
		if has_video(id):
			out.append({"id": id, "title": title(id), "seen": id in Settings.seen_cinematics or seen(id)})
	return out


func title(id: String) -> String:
	var names = films.get(id, {}).get("title", {})
	if names is Dictionary:
		return str(names.get(Loc.language, names.get("cs", id)))
	return id


func _show(ids: Array) -> void:
	while is_instance_valid(_player):   # další film počká, až doběhne předchozí řada
		await _player.finished
	var queue: Array = []
	for id in ids:
		queue.append(films[id].merged({"id": id, "path": path_of(id)}))
	var player := CinematicPlayer.new()
	player.films = queue
	_player = player
	add_child(player)
	await player.finished
	if _player == player:
		_player = null


## Konec hry: poslední úkol druhého dějství (odměna flag:act2_done) → závěrečný film a film po titulcích.
func _on_quest_changed(id: String, state: String) -> void:
	if state != "done" or not Quests.defs.has(id):
		return
	if not "flag:act2_done" in Quests.defs[id].get("rewards", {}).get("unlocks", []):
		return
	_play_ending.call_deferred()


func _play_ending() -> void:
	await play_trigger("ending")
	await play_trigger("post_credits")
