extends SceneTree
## Natočí ukázky dovedností, reakcí a stop elementů z první osoby na rovné louce.
## Spouští ho tools/art/build_clips.py (režim --write-movie), který záznam rozstříhá podle řádků CLIP.
## Za -- jdou volitelně názvy ukázek, které se mají natočit (skills/fire_ground …).

const FIELD := Vector2(304.5, 344.5)      ## rovná louka bez stromů a polí
const NEAR := 0.78                       ## monstra blíž, ať je efekt v malém videu vidět
const FIRE := 1
const ICE := 2
const LIGHTNING := 3
const EARTH := 4
const POISON := 5
const WIND := 6
const LIGHT := 7
const SHADOW := 8

var _game: Node
var _player: Node
var _state: Node
var _skills: Node
var _shots: GDScript             ## třídy hry se načtou až po autoloadech
var _spot: Vector3
var _bar: ProgressBar
var _shield: ProgressBar          ## štít přes ukazatel životů
var _bar_of := ""
var _mobs: Array = []
var _only: PackedStringArray


func _initialize() -> void:
	_only = OS.get_cmdline_user_args()
	await process_frame
	_state = root.get_node("GameState")
	_skills = root.get_node("Skills")
	_shots = load("res://scripts/combat/projectile.gd")
	var settings = root.get_node("Settings")
	settings.first_person = true
	settings.first_person_fov = 62.0
	settings.graphics_quality = settings.Graphics.HIGH
	settings.apply()
	_state.new_game()
	_state.flags.append("first_reaction")
	_state.pending_world_sector = "village"
	_game = load("res://scenes/main/world.tscn").instantiate()
	root.add_child(_game)
	current_scene = _game
	await _wait(1.5)
	for window in _game.windows:
		window.hide()
	paused = false
	for i in 3:      # přesun do jiné oblasti vymění celou scénu a s ní počátek souřadnic
		_game = current_scene
		_player = _game.player
		_game.wild_spawner.set_process(false)
		_spot = _game.world.grounded(Vector3(FIELD.x, 0, FIELD.y) - _game.sector_origin, 0.05)
		_player.global_position = _spot
		_game.terrain.ensure_around(Vector3(FIELD.x, 0, FIELD.y), 3)
		await _wait(3.0)
	for window in _game.windows:
		window.hide()
	paused = false
	_make_bar()
	process_frame.connect(_tidy)
	await _skill_clips()
	await _reaction_clips()
	await _element_clips()
	quit()


# ---------------------------------------------------------------- režie

func _wait(seconds: float) -> void:
	await create_timer(seconds).timeout


## Každý snímek schová HUD, minimapu a nápisy, zůstanou jen ruce s hůlkou; čísla poškození zůstanou, jsou pro všechny jazyky stejná.
func _tidy() -> void:
	for item in _game.ui.get_children():
		if item is CanvasItem and item != _game._first_person_hands:
			item.hide()
	_game._first_person_hands.show()
	for text: Label3D in _game.find_children("*", "Label3D", true, false):
		if not text.text.is_valid_int():
			text.hide()
	_shield.visible = _bar_of == "hp" and _player.shield_points > 0
	if _bar_of != "":
		_bar.max_value = _player.get("max_" + _bar_of)
		_bar.value = _player.get(_bar_of)
		_shield.value = 100.0 * _player.shield_points / _player.max_hp * 2.0


func _make_bar() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 90
	root.add_child(layer)
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.position = Vector2(96, 24)
	_bar.size = Vector2(300, 30)
	layer.add_child(_bar)
	_shield = ProgressBar.new()
	_shield.show_percentage = false
	_shield.position = Vector2(96, 60)
	_shield.size = Vector2(300, 18)
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("#8fe4ff")
	_shield.add_theme_stylebox_override("fill", fill)
	layer.add_child(_shield)


func _watch(what: String) -> void:
	_bar_of = what
	_bar.visible = what != ""
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("#3d8fe0") if what == "mana" else Color("#d23c46")
	var back := StyleBoxFlat.new()
	back.bg_color = Color("#1c1626")
	back.border_color = Color("#e8c477")
	back.set_border_width_all(3)
	back.set_expand_margin_all(3)
	_bar.add_theme_stylebox_override("fill", fill)
	_bar.add_theme_stylebox_override("background", back)


## Vyčistí louku, naučí jen danou dovednost s předchůdci, spustí scénu a zapíše její místo v záznamu.
func _clip(group: String, id: String, scene: Callable, bar := "", pitch := -10.0) -> void:
	if not _only.is_empty() and not group + "/" + id in _only:
		return
	for body in get_nodes_in_group("enemies") + get_nodes_in_group("element_zones") + get_nodes_in_group("monster_zones") + get_nodes_in_group("reaction_looks"):
		body.queue_free()
	for item in _game.root3d.get_children():
		if item.get_script() in [_shots, load("res://scripts/combat/boss_projectile.gd")]:
			item.queue_free()
	_mobs.clear()
	for prop: Node3D in _game.terrain.find_children("Batch_*", "MultiMeshInstance3D", true, false):
		prop.hide()        # stromy a kameny v okolí, vzdálený les zůstane
	_state.skills.clear()
	if group == "skills":
		_learn(id)
	_player.hp = _player.max_hp
	_player.mana = float(_player.max_mana)
	_player.shield_points = 0
	_player.global_position = _spot
	_player.velocity = Vector3.ZERO
	_game.camera._target_yaw = 0.0
	_game.camera.yaw_degrees = 0.0
	_game.camera._eye_pitch = pitch
	_watch(bar)
	seed(hash(id))
	await _wait(0.5)
	var from := Engine.get_frames_drawn() + 3      # první snímky ještě dorovnávají ukazatel
	await scene.call()
	print("CLIP %s/%s %d %d" % [group, id, from, Engine.get_frames_drawn()])


func _learn(id: String) -> void:
	for needed: String in _skills.by_id[id].requires:
		_learn(needed)
	if not id in _state.skills:
		_state.skills.append(id)


## Monstrum na louce: right a ahead jsou metry od hráče. Stojí, dokud nedostane rychlost.
func _mob(right: float, ahead: float, kind := "slime", hp := 900, speed := 0.0) -> Node:
	var mob = load("res://scripts/enemies/enemy.gd").new()
	mob.kind = kind
	_game.root3d.add_child(mob)
	mob.config = mob.config.duplicate()
	mob.config.speed = speed
	mob.config.no_loot = true
	mob.config.sight = 40.0
	mob.config.erase("ranged")
	mob._attack_cd = 999.0        # neútočí, střely monster řídí scéna
	mob.max_hp = hp
	mob.hp = hp
	mob.global_position = _game.world.grounded(_spot + Vector3(right, 0, -ahead * NEAR), 0.05)
	mob.target = _player
	_mobs.append(mob)
	return mob


## Vystřelí z hůlky jako hráč: nápřah rukou, pak střela přesně na cíl.
func _cast(element: int, target: Node3D, damage := 12, pause := 0.7) -> void:
	_player.caster.cast_started.emit(element, 0.22)
	await _wait(0.22)
	var camera: Camera3D = _game.camera
	var from: Vector3 = camera.global_position + camera.global_basis * Vector3(0.5, -0.12, -1.7)
	var aim: Vector3 = (target.global_position + Vector3.UP * 0.5 if is_instance_valid(target) else _spot + Vector3(0, 0.5, -8)) - from
	_shots.spawn(_game.root3d, _player, from, aim, damage, element, "player", 16.0)
	await _wait(pause)


# ---------------------------------------------------------------- dovednosti

func _skill_clips() -> void:
	for element in ["lightning", "earth", "poison", "wind", "light", "shadow"]:
		await _clip("skills", "unlock_" + element, _show_element.bind(_skills.element_index(element)))
	await _clip("skills", "fire_heat", _one.bind([FIRE], 3.2))
	await _clip("skills", "fire_ground", _one.bind([FIRE], 3.2))
	await _clip("skills", "fire_explosion", _group_hit.bind(FIRE))
	await _clip("skills", "fire_inferno", _group_hit.bind(FIRE))
	await _clip("skills", "ice_chill", _runners.bind([ICE]))
	await _clip("skills", "ice_freeze", _runners.bind([ICE, ICE, ICE]))
	await _clip("skills", "ice_shatter", _one.bind([ICE, ICE, ICE, FIRE], 1.2))
	await _clip("skills", "ice_nova", _pack_runs.bind(ICE, 3))
	await _clip("skills", "lightning_arc", _spread.bind(LIGHTNING, 2.0))
	await _clip("skills", "lightning_conduct", _spread.bind(LIGHTNING, 2.0))
	await _clip("skills", "lightning_overload", _runners.bind([LIGHTNING, LIGHTNING, LIGHTNING, LIGHTNING]))
	await _clip("skills", "lightning_storm", _spread.bind(LIGHTNING, 4.2))
	await _clip("skills", "earth_weight", _one.bind([EARTH, EARTH], 1.4))
	await _clip("skills", "earth_quake", _runners.bind([EARTH, EARTH]))
	await _clip("skills", "earth_skin", _under_fire, "hp")
	await _clip("skills", "earth_fissure", _group_hit.bind(EARTH))
	await _clip("skills", "poison_potent", _one.bind([POISON, POISON, POISON, POISON, POISON], 1.2))
	await _clip("skills", "poison_cloud", _poison_death)
	await _clip("skills", "poison_wither", _one.bind([POISON, FIRE], 1.6))
	await _clip("skills", "wind_gust", _line)
	await _clip("skills", "wind_haste", _run, "", -8.0)
	await _clip("skills", "wind_tornado", _far)
	await _clip("skills", "light_bless", _heal.bind(0.35), "hp")
	await _clip("skills", "light_purge", _undead)
	await _clip("skills", "light_halo", _heal.bind(1.0), "hp")
	await _clip("skills", "shadow_reap", _finish)
	await _clip("skills", "shadow_leech", _leech, "mana")
	await _clip("skills", "shadow_dread", _scare)
	await _clip("skills", "arcane_focus", _mana_shots, "mana")
	await _clip("skills", "arcane_flow", _refill, "mana")
	await _clip("skills", "arcane_haste", _rapid)
	await _clip("skills", "arcane_crit", _crit)
	await _clip("skills", "arcane_epic", _one.bind([0, FIRE, ICE], 1.0))
	await _clip("skills", "alchemy_mix", _one.bind([ICE, FIRE], 2.4))
	await _clip("skills", "alchemy_master", _one.bind([ICE, LIGHTNING], 2.0))
	await _clip("skills", "alchemy_chain", _one.bind([ICE, FIRE, WIND], 2.2))
	await _clip("skills", "alchemy_grand", _grand)


func _one(elements: Array, rest: float) -> void:
	var mob := _mob(0, 5.0)
	await _wait(0.3)
	for element: int in elements:
		await _cast(element, mob, 12, 0.75)
	await _wait(rest)


func _show_element(element: int) -> void:
	await _spread(element, 2.0)


func _spread(element: int, gap: float) -> void:
	var first := _mob(-gap * 0.6, 5.0)
	_mob(gap * 0.4, 5.0 + gap * 0.5)
	_mob(gap * 1.2, 5.0 + gap * 0.9)
	_mob(-gap * 0.3, 5.0 + gap * 1.5)
	await _wait(0.3)
	for i in 3:
		await _cast(element, first, 12, 1.0)


func _group_hit(element: int) -> void:
	var mob := _mob(0, 5.4)
	_mob(-1.3, 5.7)
	_mob(1.3, 5.7)
	await _wait(0.3)
	await _cast(element, mob, 20, 1.5)
	await _cast(element, mob, 20, 1.9)


func _runners(elements: Array) -> void:
	var mob := _mob(0, 7.6, "slime", 900, 1.4)
	await _wait(0.5)
	for element: int in elements:
		await _cast(element, mob, 8, 0.62)
	await _wait(1.8)


func _pack_runs(element: int, shots: int) -> void:
	var mob := _mob(0, 8.0, "slime", 900, 1.3)
	_mob(-1.6, 8.4, "slime", 900, 1.3)
	_mob(1.6, 8.4, "slime", 900, 1.3)
	await _wait(0.4)
	for i in shots:
		await _cast(element, mob, 8, 0.6)
	await _wait(1.8)


func _under_fire() -> void:
	var mob := _mob(0.0, 6.0, "wisp")
	await _wait(0.4)
	for i in 3:
		mob.sprite.play(mob._anim_name("attack"))
		await _wait(0.35)
		var from: Vector3 = mob.global_position + Vector3(0, 0.75, 0.4)
		_shots.spawn(_game.root3d, mob, from, _player.global_position + Vector3.UP * 0.8 - from, 14, ICE, "enemy", 12.0)
		await _wait(0.95)


func _poison_death() -> void:
	var mob := _mob(0, 5.0, "slime", 26)
	_mob(-1.1, 5.5)
	_mob(1.1, 5.5)
	await _wait(0.3)
	await _cast(POISON, mob, 8, 0.7)
	await _cast(POISON, mob, 40, 2.8)


func _line() -> void:
	var first := _mob(-0.6, 4.2)
	for i in 3:
		_mob(-0.6 - 0.9 * (i + 1), 6.0 + i * 1.7)      # řada stojí v dráze střely
	await _wait(0.3)
	for i in 2:
		await _cast(WIND, first, 12, 1.5)


func _run() -> void:
	for i in 4:
		_mob(-2.0 if i % 2 else 2.0, 6.0 + i * 2.5)
	Input.action_press("move_up")
	await _wait(3.4)
	Input.action_release("move_up")
	await _wait(0.2)


func _far() -> void:
	var mob := _mob(0, 8.8)
	_mob(1.3, 9.8)
	await _wait(0.3)
	for i in 3:
		await _cast(WIND, mob, 12, 1.0)


func _heal(health: float) -> void:
	_player.hp = roundi(_player.max_hp * health)
	var mob := _mob(0, 5.0)
	await _wait(0.4)
	for i in 3:
		await _cast(LIGHT, mob, 40, 0.95)


func _undead() -> void:
	var mob := _mob(0, 7.0, "skeleton")
	await _wait(0.4)
	for i in 3:
		await _cast(LIGHT, mob, 14, 0.9)


func _finish() -> void:
	var mob := _mob(0, 5.0, "slime", 60)
	await _wait(0.4)
	for i in 3:
		await _cast(SHADOW, mob, 18, 0.9)
	await _wait(0.6)


func _leech() -> void:
	_player.mana = _player.max_mana * 0.3
	var mob := _mob(0, 5.0)
	await _wait(0.4)
	for i in 3:
		await _cast(SHADOW, mob, 90, 0.9)


func _scare() -> void:
	var mob := _mob(0, 4.6, "slime", 10, 0.1)
	for side in [-1.4, 1.4, 0.4]:
		_mob(side, 5.6, "slime", 900, 1.6)
	await _wait(0.35)
	await _cast(SHADOW, mob, 60, 2.7)


func _mana_shots() -> void:
	var mob := _mob(0, 5.0)
	await _wait(0.4)
	for i in 4:
		_player.mana = maxf(0.0, _player.mana - 0.9 * _player.max_mana * 0.2)
		await _cast(0, mob, 10, 0.6)
	await _wait(0.4)


func _refill() -> void:
	_player.mana = _player.max_mana * 0.1
	var mob := _mob(0, 5.0)
	await _cast(0, mob, 10, 0.4)
	for i in 100:
		_player.mana = minf(_player.max_mana, _player.mana + _player.max_mana * 0.0075)
		await process_frame
	await _cast(0, mob, 10, 0.5)


func _rapid() -> void:
	var mob := _mob(0, 5.0)
	await _wait(0.3)
	for i in 8:
		await _cast([0, FIRE][i % 2], mob, 8, 0.2)
	await _wait(0.6)


func _crit() -> void:
	var mob := _mob(0, 5.0)
	var chance: float = _skills.by_id.arcane_crit.params.chance
	await _wait(0.3)
	for i in 3:
		_skills.by_id.arcane_crit.params.chance = 1.0 if i == 2 else 0.0      # třetí rána je kritická
		await _cast(0, mob, 15, 0.85)
	_skills.by_id.arcane_crit.params.chance = chance
	await _wait(0.5)


func _grand() -> void:
	var mob := _mob(0, 5.4)
	_mob(-1.5, 5.8)
	_mob(1.5, 5.8)
	await _wait(0.3)
	await _cast(ICE, mob, 20, 0.8)
	await _cast(FIRE, mob, 20, 2.4)


# ---------------------------------------------------------------- reakce a stopy

## Nejdřív kouzlo prvního elementu, pak druhého, pak je vidět reakce.
func _reaction_clips() -> void:
	for reaction: Dictionary in _skills.reaction_list():
		await _clip("reactions", reaction.id, _react.bind(_skills.element_index(reaction.pair[0]), _skills.element_index(reaction.pair[1]), reaction))


func _react(first: int, second: int, reaction: Dictionary) -> void:
	var area := reaction.has("explode") or reaction.has("spread") or reaction.has("slow_area") or reaction.has("knock_area") or reaction.has("chain_bonus")
	var mob := _mob(0, 4.8, "slime", 900)
	if area:
		_mob(-1.7, 5.6)
		_mob(1.7, 5.6)
	await _wait(0.35)
	await _cast(first, mob, 12, 1.15)
	await _cast(second, mob, 12, 1.0)
	await _wait(2.2 if reaction.has("zone") else 1.0)


func _element_clips() -> void:
	for id: String in _skills.element_ids:
		await _clip("elements", id, _trace.bind(_skills.element_index(id)), "", -14.0)


## Střela monstra dopadne kus před hráče, aby byla vidět celá stopa.
func _trace(element: int) -> void:
	var kinds := {0: "tome", 1: "imp", 2: "wisp", 3: "storm", 4: "crate_golem", 5: "snake", 6: "djinn", 7: "candle", 8: "eyeball"}
	var kind: String = kinds[element]
	var mob := _mob(0, 7.0, kind if load("res://scripts/enemies/enemy.gd").KINDS.has(kind) else "wisp")
	await _wait(0.4)
	mob.sprite.play(mob._anim_name("attack"))
	await _wait(0.4)
	var from: Vector3 = mob.global_position + Vector3(0, 0.75, 0.6)
	var shot = _shots.spawn(_game.root3d, mob, from, Vector3(0, -0.12, 1), 6, element, "enemy", 2.0, load("res://scripts/combat/monster_shot.gd").shape_of(mob.kind))
	shot.leaves_zone = true
	await _wait(3.6)
