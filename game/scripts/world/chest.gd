class_name Chest
extends Node3D
## Bedna (PLAN 5.5.4b): dřevěná se otevře hned, železná/zlatá mají zámek s kódem (funkce unlock,
## ověřená testy), prokletá spustí vlnu nepřátel, bossova dá garantovaný lepší loot.

signal opened(chest: Chest, item: ItemData)

const CampEscort = preload("res://scripts/world/camp_escort.gd")
const LootPickup = preload("res://scripts/world/loot_pickup.gd")
const HINGE := Vector3(0, 0.43, -0.31)
const OPEN_ANGLE := -105.0
const BODY := Vector3(1.0, 0.72, 0.72)   ## pevná část truhly (D-271)

const LOCKS := {
	"iron": {"entry": "unlock", "phase": 1,
		"desc_cs": "Zámek: kombinace je a krát b plus 7. Napiš int unlock(int a, int b).",
		"desc_en": "Lock: the combination is a times b plus 7. Write int unlock(int a, int b).",
		"template": "int unlock(int a, int b) {\n    return 0;\n}\n",
		"tests": [{"args": [2, 3], "expect": 13}, {"args": [5, 1], "expect": 12}, {"args": [0, 9], "expect": 7}]},
	"gold": {"entry": "unlock", "phase": 1,
		"desc_cs": "Zlatý zámek: kombinace je celočíselný průměr tří čísel. Napiš int unlock(int a, int b, int c).",
		"desc_en": "Golden lock: the combination is the integer average of three numbers. Write int unlock(int a, int b, int c).",
		"template": "int unlock(int a, int b, int c) {\n    return 0;\n}\n",
		"tests": [{"args": [3, 6, 9], "expect": 6}, {"args": [1, 2, 4], "expect": 2}, {"args": [10, 10, 11], "expect": 10}]},
}
const RITUAL := {"entry": "ritual", "phase": 1,
	"desc_cs": "Tři krystaly dodávají rituálu energii. Vrať celkový příkon a + b + c snížený o 10. Stráže zůstanou v táboře i po vypnutí.",
	"desc_en": "Three crystals power the ritual. Return their combined input a + b + c reduced by 10. The guards remain even after the ritual is disabled.",
	"template": "int ritual(int a, int b, int c) {\n    return a + b + c;\n}\n",
	"tests": [{"args": [8, 2, 0], "expect": 0}, {"args": [12, 4, 3], "expect": 9}, {"args": [10, 4, 2], "expect": 6, "visible": false}]}
## Zadání pro ostatní jazyky: nesmí jmenovat typy ani hlavičku z C++.
const PLAIN_LOCKS := {
	"iron": {"desc_cs": "Železný zámek: kombinace je a krát b plus 7.", "desc_en": "Iron lock: the combination is a times b plus 7."},
	"gold": {"desc_cs": "Zlatý zámek: kombinace je průměr tří čísel. Desetinnou část zahoď.",
		"desc_en": "Golden lock: the combination is the average of three numbers. Drop the fraction."},
}
const SOURCES := {"guarded": "chest_guarded", "wood": "chest_wood", "iron": "chest_iron", "gold": "chest_gold", "cursed": "chest_cursed", "boss": "boss_chest"}

@export var kind := "wood"
var is_open := false
var objective := ""
var _objective_done := false
var _camp_marker: Label3D
var _escort: Node3D
var _prisoner: Node3D
var _model: Node3D
var _guarded_key := ""
var _open_key := ""
var _solid: CollisionShape3D


func _ready() -> void:
	add_to_group("interactable")
	add_to_group("chests")
	var location := "%s:%d:%d" % [GameState.region_scene, floori(position.x), floori(position.z)]
	_guarded_key = "guarded_chest:" + location if kind == "guarded" else ""
	_open_key = _guarded_key if kind == "guarded" else "open_chest:%s:%s" % [kind, location]
	is_open = _open_key in GameState.flags
	_model = make_model(_model_kind(), is_open)
	add_child(_model)
	_build_body()
	if not objective.is_empty() and not is_open:
		_camp_marker = Label3D.new()
		_camp_marker.position.y = 1.4
		_camp_marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_camp_marker.font_size = 34
		_camp_marker.outline_size = 8
		_camp_marker.pixel_size = 0.008
		_camp_marker.visibility_range_end = 17.0
		_camp_marker.text = _objective_name()
		add_child(_camp_marker)
		if objective == "rescue":
			_prisoner = CampEscort.Member.new()
			_prisoner.position = Vector3(0.75, 0.0, 0.5)
			add_child(_prisoner)


## Truhlou se nedá projít. Zpevní se, až když v ní hráč nestojí (uložená pozice, truhla po bossovi), aby ho neuvěznila.
func _build_body() -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.collision_mask = 0
	_solid = CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = BODY
	_solid.shape = box
	_solid.position.y = BODY.y * 0.5
	_solid.disabled = true
	body.add_child(_solid)
	add_child(body)


func _physics_process(_delta: float) -> void:
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player:
		var offset := to_local(player.global_position)
		if absf(offset.x) < BODY.x * 0.5 + 0.3 and absf(offset.z) < BODY.z * 0.5 + 0.3 and absf(offset.y) < 1.5:
			return
	_solid.disabled = false
	set_physics_process(false)


func _objective_name() -> String:
	var titles := {"ritual": ["Rituál", "Ritual"], "alarm": ["Poplašný zvon", "Alarm bell"],
		"rescue": ["Osvobodit zajatce", "Free the prisoner"], "escort": ["Doprovod karavany", "Escort caravan"]}
	return titles[objective][0 if Loc.language == "cs" else 1]


func prompt() -> String:
	if is_open:
		return ""
	if not objective.is_empty() and not _objective_done:
		return "[%s] %s" % [Controls.key_caption("interact"), _objective_name()]
	return Loc.t("ui.interact_open")


func _model_kind() -> String:
	return "gold" if kind == "guarded" else kind


static func make_model(kind: String, opened := false) -> Node3D:
	var name_prefix := "chest_" + kind
	var model := Visual.model(name_prefix + ("_open" if opened else ""))
	if not opened:
		var hinge := Node3D.new()
		hinge.name = "Lid"
		hinge.position = HINGE
		model.add_child(hinge)
		hinge.add_child(Visual.model(name_prefix + "_lid"))
	return model


func _guards_alive() -> bool:
	if kind != "guarded":
		return false
	for node in get_parent().get_children():
		if node is Enemy and node.is_alive() and not node.is_queued_for_deletion() and node._home.distance_squared_to(global_position) <= 25.0:
			return true
	return false


func interact(game: Node) -> void:
	if is_open:
		return
	if not _objective_done and objective == "ritual":
		var solved := func():
			_complete_objective()
			open_now(game)
		var ritual := RITUAL.duplicate()
		_translate(ritual, ["a", "b", "c"], "a + b + c")
		game.quest_editor.open_function(_objective_name(), Loc.pick(ritual, "desc"), ritual, ritual.template, solved)
		return
	if is_instance_valid(_escort):
		return
	if _guards_alive():
		game.hud.log_message("Truhlu ještě střeží nestvůry." if Loc.language == "cs" else "Monsters are still guarding this chest.", "warning")
		return
	if not _objective_done and objective == "alarm":
		_complete_objective()
		Audio.play_sfx("charge")
		var cs := Loc.language == "cs"
		game.hud.log_message("Zvon přivolal posily. Odraz je a pak otevři truhlu." if cs else "The bell called reinforcements. Defeat them to open the chest.", "warning")
		for offset in [Vector3.LEFT, Vector3.RIGHT]:
			game.spawn_enemy("bandit", global_position + offset * 2.0)
		return
	if not _objective_done and objective == "rescue":
		_prisoner.queue_free()
		_complete_objective()
		game.hud.log_message("Zajatec je volný. Nechal ti klíč k truhle." if Loc.language == "cs" else "The prisoner is free and left you the chest key.", "print")
	if not _objective_done and objective == "escort":
		_escort = CampEscort.new()
		_escort.game = game
		add_child(_escort)
		_escort.finished.connect(_escort_finished.bind(game))
		return
	if LOCKS.has(kind):
		var lock: Dictionary = LOCKS[kind].duplicate()
		if not CodeLanguage.current().is_cpp():
			lock.merge(PLAIN_LOCKS[kind], true)
			_translate(lock, ["a", "b", "c"].slice(0, lock.tests[0].args.size()), "0")
		game.quest_editor.open_function(Loc.t("ui.locked_chest"), Loc.pick(lock, "desc"), lock, lock.template, func(): open_now(game))
	else:
		open_now(game)


## Přepíše úlohu zámku do jazyka hry; v C++ zůstává původní.
func _translate(lock: Dictionary, params: Array, result: String) -> void:
	var language := CodeLanguage.current()
	if not language.is_cpp():
		lock.merge(language.puzzle(lock.entry, params, lock.tests.map(func(t): return [t.args, t.expect, t.get("visible", true)]), result), true)


func _escort_finished(success: bool, game: Node) -> void:
	_escort.queue_free()
	_escort = null
	var cs := Loc.language == "cs"
	if success:
		_complete_objective()
		game.hud.log_message("Oba kupci dorazili v pořádku." if cs else "Both merchants made it to safety.", "print")
		open_now(game)
	else:
		game.hud.log_message("Posádka padla. Až budeš připravený, zkus doprovod znovu." if cs else "A crew member fell. Try the escort again when ready.", "warning")


func _complete_objective() -> void:
	_objective_done = true
	if is_instance_valid(_camp_marker):
		_camp_marker.hide()
	SpellEffects.shockwave(get_parent(), global_position, 2.0, Color("#b587dc"))


## Otevře bednu a vylosuje loot (seedovaný RNG, pity). Vrací předmět.
func open_now(game: Node) -> ItemData:
	if not is_instance_valid(game) or not is_instance_valid(game.player) or is_open or _guards_alive() or (not objective.is_empty() and not _objective_done):
		return null
	is_open = true
	var hinge := _model.get_node("Lid") as Node3D
	var opening := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	opening.tween_property(hinge, "rotation_degrees:x", OPEN_ANGLE, 0.42).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var item := LootSystem.roll(SOURCES[kind], GameState.region, GameState.loot_state)
	Audio.play_sfx_at("chest_open", global_position, -2.0)   # D-195: vrznutí víka
	if item:
		var light := Fx.glow(0, 3.0 if item.tier in ["legendary", "mythic"] else 1.6, 3.5)
		light.light_color = item.color()
		light.position.y = 0.8
		add_child(light)
		_animate_reward(light)
		Audio.play_sfx("item", -2.0 if item.tier in ["epic", "legendary", "mythic"] else -6.0)
	_drop_rewards(game, item, Skills.roll_scroll("chest"))
	if kind == "cursed":
		for i in 3:
			game.spawn_enemy(["skeleton", "goblin", "bandit"][i], global_position + Vector3(cos(i * 2.1) * 2.5, 0, sin(i * 2.1) * 2.5))
	GameState.flags.append(_open_key)
	GameState.autosave()
	opened.emit(self, item)
	return item


func _drop_rewards(game: Node, item: ItemData, scroll: String) -> void:
	var drops: Array[Dictionary] = [{"ore": 1}]
	if item:
		drops.push_front({"item": item.to_dict()})
	if not scroll.is_empty():
		drops.append({"scroll": scroll})
	var scene := GameState.region_scene
	var rewards: Dictionary = GameState.pending_chest_loot.get_or_add(scene, {})
	var landing_spots: Array[Vector3] = []
	for direction in [Vector3.BACK, Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD]:
		var point: Vector3 = global_position + direction * 0.9
		if game.world.is_walkable(Vector2i(floori(point.x), floori(point.z))):
			landing_spots.append(point)
	if landing_spots.is_empty():
		landing_spots.append(global_position)
	for i in drops.size():
		var point := landing_spots[i % landing_spots.size()]
		var data := drops[i]
		data.position = [point.x, point.z]
		var id := "%s:%d" % [_open_key, i]
		rewards[id] = data
		LootPickup.spawn_chest_reward(get_parent(), game.player, id, data, global_position + Vector3.UP * 0.74)


func _animate_reward(light: OmniLight3D) -> void:
	var effect := Node3D.new()
	effect.name = "ChestReward"
	effect.position.y = 0.65
	add_child(effect)
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.055, 0.08, 0.045)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = light.light_color.lightened(0.4)
	mesh.material = material
	var tween := effect.create_tween().set_parallel().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	var count := 12 if kind == "boss" else 8
	for i in count:
		var spark := MeshInstance3D.new()
		spark.mesh = mesh
		effect.add_child(spark)
		var angle := TAU * float(i) / count
		var direction := Vector3(cos(angle), 0.0, sin(angle))
		var apex := direction * 0.45 + Vector3.UP * (0.75 + 0.22 * (i % 3))
		tween.tween_property(spark, "position", apex, 0.29).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_property(spark, "position", direction * 0.9 - Vector3.UP * 0.45, 0.46).set_delay(0.29).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.tween_property(spark, "scale", Vector3.ZERO, 0.33).set_delay(0.42)
	tween.tween_property(light, "light_energy", 0.0, 0.75)
	tween.chain().tween_callback(light.queue_free)
	tween.chain().tween_callback(effect.queue_free)
