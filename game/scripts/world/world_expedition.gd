extends Node3D
## Výprava přes regiony, jednorázová karavana a příprava kovárny.

const MAPS := ["warehouses", "swamp", "mountains", "forest", "memory_forge"]
const Escort = preload("res://scripts/world/camp_escort.gd")
const Fight = preload("res://scripts/world/adventure_fight.gd")
const LIST := "obelisk_manifest"
const CARGO := "obelisk_cargo"
const LEDGER := "obelisk_ledger"
const FIXED := "obelisk_code_fixed"
const DONE := "obelisk_expedition_done"
const CARAVAN_WON := "caravan_flare_saved"
const CARAVAN_LOST := "caravan_flare_lost"
const CARAVAN_CACHE := "caravan_flare_cache"
const FORGE_DONE := "flooded_forge_done"
const FORGE_DRAINED := "flooded_forge_drained"

class Marker extends Node3D:
	var expedition: Node
	var action := ""
	var label: Label3D

	func _ready() -> void:
		add_to_group("interactable")

	func prompt() -> String:
		var action_text: String = expedition.caption(action)
		return "" if action_text.is_empty() else "[%s] %s" % [Controls.key_caption("interact"), action_text]

	func interact(_game: Node) -> void:
		if not prompt().is_empty():
			expedition.interact_at(self)


var game: Node
var map_key := ""
var _markers: Dictionary = {}
var _escort: Node3D
var _fight: Node3D
var _hideout_guard: Enemy
var _return := Vector3.ZERO
var _flare_time := -1.0
var _optional_reveal := false


static func grant_legacy_relics() -> void:
	for pair in [["adventure_swamp_done", "wisp_lantern"], ["adventure_court_done", "scribe_seal"]]:
		if pair[0] in GameState.flags and not ("relic:" + pair[1]) in GameState.flags:
			GameState.inventory.append(ItemData.make_relic(pair[1]))
			GameState.flags.append("relic:" + pair[1])


static func light_lantern(player: Player, expedition: Node) -> void:
	if player.is_dead or player.has_node("WispLanternLight"):
		return
	var light := OmniLight3D.new()
	light.name = "WispLanternLight"
	light.position.y = 1.4
	light.light_color = Color("#9ffff4")
	light.light_energy = 2.4
	light.omni_range = 7.0
	player.add_child(light)
	var tween := light.create_tween()
	tween.tween_interval(5.5)
	tween.tween_property(light, "light_energy", 0.0, 0.5)
	tween.tween_callback(light.queue_free)
	if is_instance_valid(expedition):
		expedition._reveal_trace()


func _ready() -> void:
	name = "Expedition_" + map_key
	var hub: Vector3 = game.world.waystone if game.world.waystone != Vector3.INF else game.world.player_start
	match map_key:
		"warehouses":
			_add("manifest", hub, 5, "notice_board")
			_add("merchant", hub, 9, "cart")
			_add("guard", hub, 12, "banner_2")
		"swamp":
			_add("cargo", hub, 7, "crate")
			_add("trace", hub, 11, "chest_wood")
		"mountains":
			_add("ledger", hub, 6, "notice_board")
		"forest":
			_add("flare", game.world.player_start, 13, "banner_1", 2)
			_add("hideout", game.world.player_start, 24, "chest_wood")
		"memory_forge":
			_add("seal", hub, 9, "trial_portal")
			_add("valve", hub, 6, "barrel")
	_update()
	if DONE in GameState.flags:
		_add_arrival()
	if CARAVAN_LOST in GameState.flags:
		_guard_hideout()


func _add(action: String, origin: Vector3, radius: int, prop: String, clearance := 0) -> void:
	var start := Vector2i(floori(origin.x), floori(origin.z))
	var start_candidates: Array[Vector2i] = [start, start + Vector2i.DOWN, start + Vector2i.UP, start + Vector2i.LEFT, start + Vector2i.RIGHT]
	var cells: Array[Vector2i] = start_candidates.filter(func(cell): return game.world.is_walkable(cell)).slice(0, 1)
	if cells.is_empty():
		return
	var visited := {cells[0]: true}
	var best := INF
	var position_found := Vector3.INF
	var cursor := 0
	while cursor < cells.size():
		var cell := cells[cursor]
		cursor += 1
		for step in [Vector2i.DOWN, Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT]:
			var next: Vector2i = cell + step
			if not visited.has(next) and start.distance_squared_to(next) <= 35 * 35 and game.world.is_walkable(next):
				cells.append(next)
				visited[next] = true
		var distance := start.distance_to(cell)
		var error := absf(distance - radius)
		if distance < 3 or error >= best:
			continue
		if game.world.cell_char(cell.x, cell.y) not in [".", ",", "=", "c", "s", "p", "m", "d", "_"]:
			continue
		var at: Vector3 = game.world.grounded(Vector3(cell.x + 0.5, 0, cell.y + 0.5))
		if _markers.values().any(func(marker): return marker.global_position.distance_to(at) < 3.2):
			continue
		if is_instance_valid(game.region_adventure) and game.region_adventure.get_children().any(
			func(node): return node is Node3D and node.global_position.distance_to(at) < 2.7):
			continue
		var clear := true
		for x in range(-clearance, clearance + 1):
			for z in range(-clearance, clearance + 3):
				clear = clear and game.world.is_walkable(cell + Vector2i(x, z))
		if clear:
			best = error
			position_found = at
	if position_found == Vector3.INF:
		return
	var marker := Marker.new()
	marker.expedition = self
	marker.action = action
	marker.position = position_found
	add_child(marker)
	marker.add_child(Visual.model(prop, false))
	marker.label = Label3D.new()
	marker.label.position.y = 2.0
	marker.label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	marker.label.font_size = 27
	marker.label.pixel_size = 0.007
	marker.label.outline_size = 8
	marker.label.visibility_range_end = 17.0
	marker.add_child(marker.label)
	_markers[action] = marker


func _text(cs: String, en: String) -> String:
	return cs if Loc.language == "cs" else en


func caption(action: String) -> String:
	match action:
		"manifest":
			if DONE not in GameState.flags:
				return _text("Ukradený obelisk", "The Stolen Obelisk")
		"cargo":
			if LIST in GameState.flags and CARGO not in GameState.flags:
				return _text("Vyšetřit zásilku u obelisku", "Inspect the cargo by the obelisk")
		"trace":
			if _optional_reveal and "obelisk_trace_reward" not in GameState.flags:
				return _text("Otevřít skrytou bedýnku", "Open the hidden cache")
		"ledger":
			if CARGO in GameState.flags and LEDGER not in GameState.flags:
				return _text("Porovnat identifikátory obelisků", "Compare the obelisk IDs")
		"merchant":
			if FIXED in GameState.flags and DONE not in GameState.flags:
				return _text("Obnovit přístup kupcům", "Restore merchant access")
		"guard":
			if FIXED in GameState.flags and DONE not in GameState.flags:
				return _text("Obnovit přístup hlídce", "Restore patrol access")
		"flare":
			if not is_instance_valid(_escort) and not _caravan_resolved():
				return _text("Zachránit karavanu", "Rescue the caravan")
		"hideout":
			if CARAVAN_LOST in GameState.flags and CARAVAN_CACHE not in GameState.flags:
				return _text("Prověřit tábor únosců", "Investigate the kidnappers’ camp") if is_instance_valid(_hideout_guard) and _hideout_guard.is_alive() else _text("Prohledat úkryt u stop kol", "Search the hideout by the wheel tracks")
		"arrival_merchant":
			return _text("Nakoupit výstroj", "Shop for gear")
		"arrival_guard":
			if "obelisk_patrol_report" not in GameState.flags:
				return _text("Převzít hlášení hlídky", "Collect the patrol report")
		"valve":
			if FORGE_DONE not in GameState.flags and not is_instance_valid(_fight):
				return _text("Napustit kovárnu", "Flood the forge") if FORGE_DRAINED in GameState.flags else _text("Vypustit vodu", "Drain the forge")
		"seal":
			if FORGE_DONE not in GameState.flags and not is_instance_valid(_fight):
				return _text("Vstoupit do kovárny", "Enter the forge")
	return ""


func route() -> Dictionary:
	for key in ["trace", "cargo", "ledger", "merchant", "manifest", "hideout", "flare", "seal"]:
		if not _markers.has(key) or caption(key).is_empty():
			continue
		var title := _text("Ukradený obelisk", "The Stolen Obelisk") if key in ["trace", "cargo", "ledger", "merchant", "manifest"] else (
			_text("Zatopená kovárna", "Flooded Forge") if key == "seal" else _text("Světlice karavany", "Caravan Flare"))
		return {"position": _markers[key].global_position, "id": "expedition:" + map_key, "title": title, "detail": caption(key)}
	return {}


func _physics_process(delta: float) -> void:
	if map_key != "forest" or _caravan_resolved() or is_instance_valid(_escort) or not _markers.has("flare"):
		return
	var flare := _markers["flare"] as Marker
	if _flare_time < 0 and not game.player.is_dead and flare.global_position.distance_to(game.player.global_position) < 14:
		_flare_time = 22.0
		SpellEffects.reaction_shape(self, flare.global_position, "pillar", Color("#ff9463"))
		_note("Nouzová světlice! Karavana potřebuje pomoc.", "A distress flare! The caravan needs help.")
	if _flare_time >= 0:
		_flare_time -= delta
		if _flare_time <= 0:
			_caravan_finished(false)


func _caravan_resolved() -> bool:
	return CARAVAN_WON in GameState.flags or CARAVAN_LOST in GameState.flags


func _update() -> void:
	for id in _markers:
		var marker := _markers[id] as Marker
		marker.label.text = caption(id)
		marker.visible = not caption(id).is_empty()
	game._refresh_quest_map()


func _reveal_trace() -> void:
	if map_key == "swamp" and LIST in GameState.flags and _markers.has("trace") and 			game.player.global_position.distance_to(_markers.trace.global_position) < 12.0:
		_optional_reveal = true
		_update()
		SpellEffects.shockwave(self, _markers.trace.global_position, 1.5, Color("#9ffff4"))
		_note("Lucerna odhalila fosforeskující stopu u bedýnky.", "The lantern revealed a phosphorescent trail to a cache.")


func interact_at(marker: Marker) -> void:
	match marker.action:
		"manifest":
			if LEDGER in GameState.flags and FIXED not in GameState.flags:
				_repair()
			elif FIXED in GameState.flags:
				_note("U dvou značek vyber, komu otevřeš přístup jako prvnímu.", "Choose which group gets access first at the two markers.")
			elif CARGO in GameState.flags:
				_note("U obelisku v Horách porovnej zápisy v knize.", "Compare the ledger entries by the Mountains obelisk.")
			else:
				_flag(LIST)
				_note("Zásilka zmizela. Hledej značku bedny u obelisku v Bažině.", "The shipment vanished. Look for its crate by the Swamp obelisk.")
		"cargo":
			_flag(CARGO)
			_note("Na bedně je stejné jméno dvakrát. Čísla obelisků jsou v knize v Horách.", "The crate lists one name twice. The Mountains ledger has the obelisk numbers.")
		"trace":
			_reward("obelisk_trace_reward", 22, 24)
		"ledger":
			_flag(LEDGER)
			_note("Obelisky mají stejné jméno, ale různá čísla. Oprav směrování ve Skladech.", "The obelisks share a name but have different IDs. Repair the routing in the Warehouses.")
		"merchant", "guard":
			_choose(marker.action)
		"flare":
			_escort = Escort.new()
			_escort.game = game
			marker.add_child(_escort)
			_escort.finished.connect(_caravan_finished)
			_update()
		"hideout":
			if is_instance_valid(_hideout_guard) and _hideout_guard.is_alive():
				_note("Nejdřív poraz banditu, který hlídá kořist.", "Defeat the bandit guarding the stolen cargo first.")
			else:
				_reward(CARAVAN_CACHE, 32, 45)
		"arrival_merchant":
			game.gear_shop.open_for("trader")
		"arrival_guard":
			_reward("obelisk_patrol_report", 18, 30)
			_note("Hlídka zkontrolovala obnovenou trasu. Obelisk je v pořádku.", "The patrol inspected the route. The obelisk works.")
		"valve":
			if FORGE_DRAINED in GameState.flags:
				GameState.flags.erase(FORGE_DRAINED)
			else:
				GameState.flags.append(FORGE_DRAINED)
			_update()
			GameState.autosave()
		"seal":
			_start_forge(marker.global_position)


func _repair() -> void:
	var py := GameState.coding_language == "python"
	var template := "def smer(registrace, nouzovy):\n    return 0\n" if py else "int smer(int registrace, int nouzovy) {\n    return 0;\n}\n"
	var tests := [{"args": [12, 4], "expect": 12}, {"args": [0, 4], "expect": 4},
		{"args": [-1, 13], "expect": 13}, {"args": [5, 12], "expect": 5}]
	var definition := {"entry": "smer", "phase": 2, "python": py, "template": template, "tests": tests}
	game.quest_editor.open_function(_text("Směrování obelisku", "Obelisk routing"),
		_text("Vrať kladné registrační číslo cíle. Jestli je nulové nebo záporné, vrať nouzové číslo.",
			"Return the positive registered destination ID. If it is zero or negative, return the fallback ID."),
		definition, template, func(): _flag(FIXED), "expedition_obelisk_draft")


func _choose(action: String) -> void:
	var flag := "obelisk_access_" + action
	GameState.flags.append(flag)
	var region := "swamp" if action == "merchant" else "mountains"
	var destination := "obelisk:" + region
	if destination not in GameState.flags:
		GameState.flags.append(destination)
	_reward(DONE, 115, 145)
	if action == "merchant":
		_note("Kupci mají přístup první. U skladiště se objevil obchodník.", "Merchants got access first. A trader has arrived.")
	else:
		_note("Hlídka má přístup první. U skladiště se objevil strážný.", "The patrol got access first. A guard has arrived.")
	_add_arrival()


func _add_arrival() -> void:
	var merchant := "obelisk_access_merchant" in GameState.flags
	var key := "merchant" if merchant else "guard"
	if map_key != "warehouses" or not _markers.has(key) or has_node("Arrival"):
		return
	var resident := NpcFigure.new()
	resident.name = "Arrival"
	resident.sprite_name = "npc_merchant" if merchant else "npc_guard"
	resident.display_name = _text("Příchozí obchodník", "Arriving trader") if merchant else _text("Obnovená hlídka", "Restored patrol")
	resident.position = _markers[key].position + Vector3.RIGHT
	var arrival := Marker.new()
	arrival.name = "Arrival"
	arrival.expedition = self
	arrival.action = "arrival_merchant" if merchant else "arrival_guard"
	arrival.position = resident.position
	resident.position = Vector3.ZERO
	add_child(arrival)
	arrival.add_child(resident)
	resident.remove_from_group("npcs")
	resident.remove_from_group("interactable")


func _caravan_finished(success: bool) -> void:
	if is_instance_valid(_escort):
		_escort.queue_free()
		_escort = null
	if success:
		_reward(CARAVAN_WON, 62, 70)
	else:
		_guard_hideout()
		_flag(CARAVAN_LOST)
		_note("Karavana zmizela. Stopy kol vedou k úkrytu. Značka je na mapě.", "The caravan vanished. Wheel tracks lead to the hideout marked on your map.")


func _guard_hideout() -> void:
	if not _markers.has("hideout") or "caravan_hideout_guard" in GameState.flags or is_instance_valid(_hideout_guard):
		return
	_hideout_guard = game.spawn_enemy("bandit", _markers.hideout.global_position)
	_hideout_guard.killed.connect(func(_enemy): _flag("caravan_hideout_guard"))


func _start_forge(at: Vector3) -> void:
	_return = at
	game.player.set_meta("adventure_save_position", _return)
	_fight = Fight.new()
	_fight.game = game
	_fight.region_key = "memory_forge"
	_fight.flooded = FORGE_DRAINED not in GameState.flags
	_fight.position = Vector3(game.world.map_size.x + 45, 0, game.world.map_size.y * 0.5)
	add_child(_fight)
	_fight.defeated.connect(func(): _leave_forge(true))
	_fight.abandoned.connect(func(): _leave_forge(false))
	_move_player(_fight.position + Vector3(0, 0, 4.65))
	_update()
	game._refresh_hud_windows()


func _leave_forge(won: bool) -> void:
	game.player.remove_meta("adventure_save_position")
	if not game.player.is_dead:
		_move_player(_return)
	_fight.queue_free()
	_fight = null
	if won:
		_reward(FORGE_DONE, 155, 210)
	else:
		_update()
	game._refresh_hud_windows()


func _move_player(at: Vector3) -> void:
	game.player.global_position = at + Vector3.UP * 0.08
	game.player.velocity = Vector3.ZERO
	game.camera.snap_to_target()


func _note(cs: String, en: String) -> void:
	game.hud.log_message(_text(cs, en) if en != "" else cs)


func _flag(key: String) -> void:
	if key not in GameState.flags:
		GameState.flags.append(key)
	_update()
	GameState.autosave()


func _reward(key: String, gold: int, xp: int) -> void:
	if key in GameState.flags:
		return
	GameState.gold += gold
	GameState.add_xp(xp)
	if key in [DONE, FORGE_DONE]:
		GameState.inventory.append(ItemData.create("amulet", "rare", true, GameState.region))
	_note("+%d zlata · +%d XP" % [gold, xp], "+%d gold · +%d XP" % [gold, xp])
	Audio.play_sfx("coin")
	_flag(key)
