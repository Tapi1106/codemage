extends Node3D
## Dobrodružství přístupná přes rekvizity v terénu. Klíče postupu patří k uložené hře.

const Fight = preload("res://scripts/world/adventure_fight.gd")
const DIRECTIONS := [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.DOWN, Vector2i.UP]
const DATA := {
	"swamp": ["Kdo zhasíná světla", "Who Puts Out the Lights", ["lantern_post", "lantern_post", "lantern_post"], "lantern_post", 65, 110],
	"mountains": ["Zvony pod lavinou", "Bells Under the Avalanche", ["rock_big", "banner_2", "rock_big"], "rock_big", 55, 90],
	"warehouses": ["Zásilka, která se hýbe", "The Moving Shipment", ["crate", "crate", "crate"], "cart", 115, 150],
	"court": ["Ztracený rozsudek", "The Missing Verdict", ["notice_board", "notice_board", "notice_board"], "trial_portal", 145, 190],
	"forest": ["Dluh u starého dubu", "A Debt at the Old Oak", ["log", "tree_1", "notice_board"], "tree_2", 40, 65],
}
const CLUES := {
	"swamp": [["První lucerna zhasla. Na skle zbyla zelená stopa.", "The first lantern went out. Green residue coats the glass."],
		["Druhý plamen se přestěhoval na vodu. Sleduj závěrečnou lucernu.", "The second flame moved over the water. Follow it to the last lantern."],
		["Oheň hoří jen při dostatku many. U posledního stojanu oprav světelnou runu.", "The flame needs enough mana. Repair its rune at the final stand."]],
	"mountains": [["První zvon má značku 1. Zvony se mají ozvat od nejnižšího čísla.", "The first bell is marked 1. Ring the bells from the lowest number."],
		["Druhý zvon chybí. Jeho stopa vede od závěje ke zvonu 3.", "The second bell is missing. Its trail leads from the snowdrift to bell 3."],
		["Pod úlomky leží zvon 2. U závěje obnov pořadí zvonění.", "Bell 2 lies under the rubble. Restore the ringing order by the snowdrift."]],
	"warehouses": [["Cedule A. Bedna je prázdná, přesto se kýve.", "Tag A. The empty crate is rocking."],
		["Cedule B. Na víku jsou nové rýhy od drápů.", "Tag B. Fresh claw marks score the lid."],
		["Cedule C. Jeřáb ji zvedá, ačkoli je brzda zatažená.", "Tag C. The crane lifts it with the brake engaged."]],
	"court": [["Svědek tvrdí, že byl rozsudek vydán v poledne.", "A witness claims the verdict was issued at noon."],
		["Strážný slyšel pečeť v noci. Denní kniha ji vůbec neeviduje.", "The guard heard the seal at night. The day ledger has no entry."],
		["Opis říká, že se po půlnoci změnilo číslo pečeti. Portál vede k Písaři.", "The copy says the seal number changed after midnight. The portal leads to the Scribe."]],
	"forest": [["Dřevorubec chce skácet dub, aby zprůchodnil cestu.", "The woodcutter wants the oak down to reopen the road."],
		["Strážkyně: kořeny drží břeh pohromadě. Voda se dá odvést kolem nich.", "The warden says the roots hold the bank. Water can be diverted around them."],
		["Níže v údolí lze otevřít druhou stezku. U dubu zvol, kterou cestu obnovit.", "A second path can be opened in the valley. Choose at the oak."]],
}

class Point extends Node3D:
	var adventure: Node
	var action := ""
	var index := 0
	var caption: Label3D
	var model: Node3D

	func _ready() -> void:
		add_to_group("interactable")

	func prompt() -> String:
		var text: String = adventure.point_prompt(action, index)
		return "" if text.is_empty() else "[%s] %s" % [Controls.key_caption("interact"), text]

	func interact(_game: Node) -> void:
		adventure.use_point(self)


var game: Node
var region_key := ""
var _clues: Array[Point] = []
var _entrance: Point
var _choice: Point
var _flicker_time := 0.0
var _routes: Array[Point] = []
var _fight: Node3D
var _arena_return := Vector3.ZERO
var _clue_mask := 0
var _repair := false


func _key(suffix: String) -> String:
	return "adventure_%s_%s" % [region_key, suffix]


func _done() -> bool:
	return _key("done") in GameState.flags


func _text(cs: String, en: String) -> String:
	return cs if Loc.language == "cs" else en


func _title() -> String:
	return DATA[region_key][0 if Loc.language == "cs" else 1]


func _ready() -> void:
	name = "Adventure_" + region_key
	for i in 3:
		if _key("clue%d" % i) in GameState.flags:
			_clue_mask |= 1 << i
	_repair = _key("repaired") in GameState.flags
	var origin := Vector2i(floori(game.world.player_start.x), floori(game.world.player_start.z))
	var cells := _reachable(origin)
	var entrance := _site(cells, origin, 15.0, [], 3)
	if entrance == Vector2i(-1, -1):
		return
	var chosen: Array[Vector2i] = [entrance]
	for i in 3:
		var target := _site(cells, origin, 6.0 + i * 4.0, chosen, 0)
		if target == Vector2i(-1, -1):
			queue_free()
			return
		chosen.append(target)
		_clues.append(_point(target, "clue", i, DATA[region_key][2][i]))
	_entrance = _point(entrance, "start", 0, DATA[region_key][3])
	if region_key in ["swamp", "forest", "mountains"]:
		for i in (2 if region_key == "forest" else 1):
			var exit := _site(cells, entrance, 23.0 + i * 10.0, chosen, 0)
			if exit != Vector2i(-1, -1):
				chosen.append(exit)
				_routes.append(_point(exit, "return", i, "lantern_post" if region_key == "swamp" else "banner_1"))
		if region_key == "forest":
			var choice := _site(cells, entrance, 4.5, chosen, 0)
			if choice != Vector2i(-1, -1):
				_choice = _point(choice, "choice", 0, "banner_0")
	_refresh()
	if _done():
		_show_completed_landmark(false)


func _reachable(origin: Vector2i) -> Array[Vector2i]:
	var start: Vector2i = origin
	if not game.world.is_walkable(start):
		for step: Vector2i in DIRECTIONS:
			if game.world.is_walkable(start + step):
				start += step
				break
	var queue: Array[Vector2i] = [start]
	var seen := {start: true}
	var head := 0
	while head < queue.size():
		var cell := queue[head]
		head += 1
		for step: Vector2i in DIRECTIONS:
			var next := cell + step
			if not seen.has(next) and origin.distance_squared_to(next) <= 42 * 42 and game.world.is_walkable(next):
				seen[next] = true
				queue.append(next)
	return queue


func _site(cells: Array[Vector2i], origin: Vector2i, radius: float, chosen: Array[Vector2i], clearance: int) -> Vector2i:
	var result := Vector2i(-1, -1)
	var best := INF
	for cell in cells:
		var distance := origin.distance_to(cell)
		if distance < 3 or chosen.any(func(other): return other.distance_to(cell) < 3.5):
			continue
		if game.world.cell_char(cell.x, cell.y) not in [".", ",", "=", "c", "s", "p", "m", "d", "_"]:
			continue
		var error := absf(distance - radius)
		if error >= best:
			continue
		var clear := true
		for z in range(-clearance, clearance + 1):
			for x in range(-clearance, clearance + 1):
				clear = clear and game.world.is_walkable(cell + Vector2i(x, z))
		if clear:
			result = cell
			best = error
	return result


func _point(cell: Vector2i, action: String, index: int, prop: String) -> Point:
	var point := Point.new()
	point.adventure = self
	point.action = action
	point.index = index
	point.position = game.world.grounded(Vector3(cell.x + 0.5, 0.0, cell.y + 0.5))
	add_child(point)
	point.model = Visual.model(prop, false)
	point.add_child(point.model)
	var label := Label3D.new()
	label.position.y = 2.2
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.pixel_size = 0.007
	label.font_size = 28
	label.outline_size = 8
	label.visibility_range_end = 16.0
	point.add_child(label)
	point.caption = label
	if region_key == "court" and action == "clue" and index < 2:
		_attach_resident(point, "npc_villager" if index == 0 else "npc_guard",
			_text("Svědkyně", "Witness") if index == 0 else _text("Noční stráž", "Night guard"), Vector3(0.7, 0, 0))
	return point


func route() -> Dictionary:
	if not is_instance_valid(_entrance) or _done():
		return {}
	var next := _entrance
	var detail := _text("Prozkoumej místo dobrodružství", "Investigate the adventure site")
	if (_key("started") in GameState.flags or _clue_mask > 0) and _clue_mask != 7:
		for point in _clues:
			if (_clue_mask & (1 << point.index)) == 0:
				next = point
				break
		detail = _text("Prozkoumej další stopu", "Investigate the next clue")
	elif _clue_mask == 7:
		detail = _text("Vrať se k závěrečnému místu", "Return to the encounter site")
	return {"id": _key("route"), "title": _title(), "position": next.global_position, "detail": detail}


func point_prompt(action: String, index: int) -> String:
	match action:
		"clue":
			return _text("Prozkoumat stopu", "Inspect clue") if not _done() and not (_clue_mask & (1 << index)) else ""
		"return":
			return _text("Projít zpět zkratkou", "Take shortcut back") if _route_is_open(index) else ""
		"choice":
			return _text("Otevřít stezku údolím", "Open the valley trail") if not _done() and _clue_mask == 7 and _routes.size() >= 2 else ""
		"start":
			if is_instance_valid(_fight):
				return ""
			if _done():
				return _text("Projít otevřenou cestou", "Take the open route") if not _routes.is_empty() else ""
			if _clue_mask != 7:
				return _text("Přečíst zadání", "Read the quest")
			if region_key == "forest":
				return _text("Odvést vodu a zachránit dub", "Divert water and save the oak")
			if region_key in ["swamp", "mountains", "warehouses"] and not _repair:
				return _text("Opravit kouzlo", "Repair the spell")
			return _text("Vstoupit do síně pečetí", "Enter the Seal Hall") if region_key == "court" else _text("Zahájit souboj", "Start the encounter")
	return ""


func _route_is_open(index: int) -> bool:
	return _done() and (region_key != "forest" or index == (1 if _key("valley") in GameState.flags else 0))


func _process(delta: float) -> void:
	if region_key != "swamp" or _done():
		return
	_flicker_time += delta
	for point in _clues:
		var light := point.get_node_or_null("Flame") as OmniLight3D
		if light and (_clue_mask & (1 << point.index)) == 0:
			var pulse := fposmod(_flicker_time + point.index * 1.4, 4.2)
			light.light_energy = 1.05 if pulse > 0.8 else 0.0


func _refresh() -> void:
	for point in _clues:
		var available := not point.prompt().is_empty()
		var tags := {"swamp": _text("Lucerna", "Lantern"), "mountains": _text("Zvon", "Bell"),
			"warehouses": _text("Bedna", "Crate"), "court": _text("Svědectví", "Testimony"), "forest": _text("Stopa", "Clue")}
		point.caption.text = "◆ %s %d/3" % [tags[region_key], point.index + 1] if available else ""
		if region_key == "swamp":
			var light := point.get_node_or_null("Flame") as OmniLight3D
			if not light:
				light = OmniLight3D.new()
				light.name = "Flame"
				light.position.y = 1.6
				light.light_color = Color("#ffc666")
				light.omni_range = 4.0
				point.add_child(light)
			light.light_energy = 1.9 if _done() else (0.65 if available else 0.0)
	for point in _routes:
		point.visible = _route_is_open(point.index)
		point.caption.text = _text("Otevřená cesta", "Open route")
	_entrance.caption.text = _title() if not _done() else (_text("Zkratka", "Shortcut") if not _routes.is_empty() else "")
	if is_instance_valid(_choice):
		_choice.visible = not _done()
		_choice.caption.text = _text("Stezka údolím", "Valley trail") if _clue_mask == 7 else ""
	if _done() and region_key == "court":
		_entrance.model.hide()


func use_point(point: Point) -> void:
	if point.prompt().is_empty():
		return
	match point.action:
		"clue":
			_clue_mask |= 1 << point.index
			GameState.flags.append(_key("clue%d" % point.index))
			game.hud.log_message(CLUES[region_key][point.index][0 if Loc.language == "cs" else 1])
			if region_key == "mountains":
				Audio.play_sfx_at("bell", point.global_position, -4.0, 0.8 + point.index * 0.14)
			if _clue_mask == 7:
				game.hud.show_banner(_text("Stopy nalezeny · vrať se k úkolu", "Clues found · return to the quest"))
			_refresh()
			game._refresh_quest_map()
			GameState.autosave()
		"return":
			_move_player(_entrance.global_position)
		"choice":
			_complete(true)
		"start":
			if _done():
				var index := 1 if _key("valley") in GameState.flags else 0
				_move_player(_routes[index].global_position)
			elif _clue_mask != 7:
				if _key("started") not in GameState.flags:
					GameState.flags.append(_key("started"))
					game._refresh_quest_map()
					GameState.autosave()
				game.hud.log_message(("%s · Prozkoumej tři stopy v okolí (%d/3)." if Loc.language == "cs" else
					"%s · Inspect the three nearby clues (%d/3).") % [_title(), _clues.filter(func(p): return (_clue_mask & (1 << p.index)) != 0).size()])
			elif region_key == "forest":
				_complete(false)
			elif region_key in ["swamp", "mountains", "warehouses"] and not _repair:
				_open_repair()
			else:
				_start_fight()


func _open_repair() -> void:
	var py := GameState.coding_language == "python"
	var entry := ""
	var parameters := ""
	var instruction := ""
	var cases: Array = []
	match region_key:
		"swamp":
			entry = "zapal"
			parameters = "mana" if py else "int mana"
			instruction = _text("Vrať 1 při nejméně 8 manách, jinak 0.", "Return 1 with at least 8 mana, otherwise 0.")
			cases = [[[0], 0], [[7], 0], [[8], 1], [[21], 1]]
		"mountains":
			entry = "dalsi"
			parameters = "zvon" if py else "int zvon"
			instruction = _text("Vrať číslo dalšího zvonu v pořadí 1 → 2 → 3 → 1.", "Return the next bell in the sequence 1 → 2 → 3 → 1.")
			cases = [[[1], 2], [[2], 3], [[3], 1]]
		"warehouses":
			entry = "vyber"
			parameters = "a, b, c" if py else "int a, int b, int c"
			instruction = _text("Vrať číslo bedny s nejvyšší hmotností. Bedny mají různou hmotnost, A = 1, B = 2, C = 3.",
				"Return the number of the heaviest crate. Weights differ, A = 1, B = 2, C = 3.")
			cases = [[[9, 3, 5], 1], [[3, 11, 6], 2], [[2, 4, 9], 3], [[29, 3, 15], 1]]
	var template := ("def %s(%s):\n    return 0\n" if py else "int %s(%s) {\n    return 0;\n}\n") % [entry, parameters]
	var tests := cases.map(func(pair): return {"args": pair[0], "expect": pair[1]})
	var definition := {"entry": entry, "phase": 2, "python": py, "template": template, "tests": tests}
	game.quest_editor.open_function(_title(), instruction, definition, template, _on_repaired, _key("draft"))


func _on_repaired() -> void:
	if _repair:
		return
	_repair = true
	GameState.flags.append(_key("repaired"))
	SpellEffects.shockwave(self, _entrance.global_position, 2.2, Color("#ffd086"))
	Audio.play_sfx_at("bell", _entrance.global_position, -4.0)
	game.hud.log_message(_text("Kouzlo funguje. Připrav se a znovu použij místo.", "The spell works. Get ready, then use the site again."))
	GameState.autosave()


func _start_fight() -> void:
	_fight = Fight.new()
	_fight.game = game
	_fight.region_key = region_key
	_fight.position = _entrance.global_position
	if region_key == "court":
		_arena_return = game.player.global_position
		game.player.set_meta("adventure_save_position", _arena_return)
		var arena := Vector3(game.world.map_size.x + 42, 0.0, game.world.map_size.y * 0.5)
		_fight.position = arena
	add_child(_fight)
	_fight.defeated.connect(_finish_fight)
	_fight.abandoned.connect(_abandon_fight)
	if region_key == "court":
		_move_player(_fight.position + Vector3(0, 0, 4.65))
		game._refresh_hud_windows()


func _finish_fight() -> void:
	if region_key == "court":
		_return_from_arena()
	_fight.queue_free()
	_fight = null
	_complete(false)


func _abandon_fight() -> void:
	if region_key == "court":
		_return_from_arena()
	_fight.queue_free()
	_fight = null


func _return_from_arena() -> void:
	game.player.remove_meta("adventure_save_position")
	if not game.player.is_dead:
		_move_player(_arena_return)
	game._refresh_hud_windows()


func _move_player(destination: Vector3) -> void:
	game.player.global_position = destination + Vector3.UP * 0.08
	game.player.velocity = Vector3.ZERO
	game.camera.snap_to_target()


func _complete(valley: bool) -> void:
	if _done():
		return
	GameState.flags.append(_key("done"))
	if valley:
		GameState.flags.append(_key("valley"))
	var data: Array = DATA[region_key]
	GameState.gold += int(data[4])
	GameState.add_xp(int(data[5]))
	var slot := "wand" if region_key in ["swamp", "court"] else "ring"
	var reward := ItemData.create(slot, "rare" if region_key in ["court", "warehouses"] else "uncommon", false, GameState.region)
	if region_key in ["swamp", "court"]:
		var key := "wisp_lantern" if region_key == "swamp" else "scribe_seal"
		reward = ItemData.make_relic(key)
		GameState.flags.append("relic:" + key)
	GameState.inventory.append(reward)
	Audio.play_sfx("coin")
	game.hud.show_banner(_title() + _text(" · hotovo", " · complete"))
	game.hud.log_message(("+%d zlata · +%d XP · předmět do inventáře" if Loc.language == "cs" else
		"+%d gold · +%d XP · item added to inventory") % [data[4], data[5]], "print")
	_refresh()
	_show_completed_landmark(true)
	game._refresh_quest_map()
	GameState.autosave()


func _show_completed_landmark(animate: bool) -> void:
	if _routes.is_empty():
		return
	match region_key:
		"swamp":
			var bridge := Visual.model("bridge", false)
			bridge.position = Vector3(0, -0.02, 0.5)
			_routes[0].add_child(bridge)
			_routes[0].caption.text = _text("Osvětlená lávka", "Lamplit walkway")
		"mountains":
			_routes[0].caption.text = _text("Stará strážnice", "Old watch post")
			var tent := Visual.model("banner_2", false)
			tent.position = Vector3(1.25, 0, 0.65)
			_routes[0].add_child(tent)
			if animate:
				var roll := create_tween()
				roll.tween_property(_entrance.model, "position:x", 1.6, 0.7)
				roll.parallel().tween_property(_entrance.model, "rotation_degrees:z", 50.0, 0.7)
			else:
				_entrance.model.position.x = 1.6
				_entrance.model.rotation_degrees.z = 50.0
		"forest":
			var valley := _key("valley") in GameState.flags
			var index := 1 if valley else 0
			if index < _routes.size():
				var endpoint := _routes[index]
				_add_resident(endpoint, valley)
				endpoint.caption.text = _text("Stezka údolím", "Valley trail") if valley else _text("Cesta kolem dubu", "Oak bank trail")
				var marker := Visual.model("gate_open" if valley else "bridge", false)
				marker.position.z = 0.66
				endpoint.add_child(marker)
			if not valley:
				var channel := MeshInstance3D.new()
				var plane := PlaneMesh.new()
				plane.size = Vector2(0.52, 2.05)
				channel.mesh = plane
				channel.position = Vector3(0.9, 0.035, -0.4)
				var surface := StandardMaterial3D.new()
				surface.albedo_color = Color("#417d86")
				surface.roughness = 0.24
				channel.material_override = surface
				_entrance.add_child(channel)
				if animate:
					channel.scale.z = 0.05
					var flow := create_tween()
					flow.tween_property(channel, "scale:z", 1.0, 0.85)


func _add_resident(point: Point, valley: bool) -> void:
	if point.has_node("Resident"):
		return
	_attach_resident(point, "npc_merchant" if valley else "npc_guard",
		_text("Kupec z údolí", "Valley merchant") if valley else _text("Lesní strážkyně", "Forest warden"), Vector3(-1.3, 0, 0))


func _attach_resident(point: Point, sprite: String, title: String, at: Vector3) -> void:
	var figure := NpcFigure.new()
	figure.name = "Resident"
	figure.sprite_name = sprite
	figure.display_name = title
	figure.position = at
	point.add_child(figure)
	if game.world.has_relief():
		figure.global_position = game.world.grounded(figure.global_position)
	figure.remove_from_group("interactable")
	figure.remove_from_group("npcs")
