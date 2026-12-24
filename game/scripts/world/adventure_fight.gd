extends Node3D
## Čtyři terénní střety nad běžnými kouzly, statistikami a nepřáteli.

signal defeated
signal abandoned

const FORGE_PAD_X := [-2.2, 2.2]
const FORGE_PAD_Z := [-2.8, 2.75]
const FORGE_PAD_HALF := 0.95
const HALL_REACH := 22.0      ## síň i s místem pro kameru za hráčem

const FOES := {
	"swamp": ["slime_blue", "Bludičkář", "Will-o'-the-Wisp", 112, "#56d8c8"],
	"mountains": ["golem", "Kamenný obr", "Stone Giant", 95, "#ebae68"],
	"warehouses": ["goblin", "Bednožrout", "Crate Eater", 185, "#e5aa66"],
	"court": ["skeleton", "Písař bez tváře", "Faceless Scribe", 225, "#bd9afb"],
	"memory_forge": ["golem", "Kovář stojatých vod", "Stillwater Smith", 275, "#76d5d9"],
}

class ExitMarker extends Node3D:
	signal requested

	func _ready() -> void:
		add_to_group("interactable")

	func prompt() -> String:
		var action := "Odejít ze síně" if Loc.language == "cs" else "Leave the hall"
		return "[%s] %s" % [Controls.key_caption("interact"), action]

	func interact(_game: Node) -> void:
		requested.emit()


var game: Node
var region_key := ""
var flooded := false
var enemy: Enemy
var _warmup := 2.4
var _countdown := 0.0
var _round := 0
var _target := Vector3.ZERO
var _color := Color.WHITE
var _decoys: Array[Node3D] = []
var _cover: Array[Vector3] = []
var _pads: Array[MeshInstance3D] = []
var _seal := 0
var _stopped := false


func _ready() -> void:
	var spec: Array = FOES[region_key]
	_color = Color(spec[4])
	if region_key in ["court", "memory_forge"]:
		var around := Vector2.ONE * HALL_REACH
		game.world.hall = Rect2(Vector2(global_position.x, global_position.z) - around, around * 2.0)
		_build_hall()
	if region_key == "court":
		game.hud.log_message(_text("Vypočítej číslo pečeti z ukázky a stoupni na odpovídající dlaždici.",
			"Evaluate the seal number from the snippet and stand on the matching tile."))
	var start := global_position + Vector3(0, 0, -1.5)
	enemy = game.spawn_enemy(spec[0], start)
	enemy.config = enemy.config.duplicate()
	enemy.config.name = spec[1 if Loc.language == "cs" else 2]
	enemy.config.no_loot = true
	enemy.max_hp = int(spec[3])
	enemy.hp = enemy.max_hp
	enemy.is_boss = true
	enemy.target = game.player
	if region_key == "memory_forge":
		enemy.config.speed = 1.15 if flooded else 2.45
		if flooded:
			enemy.weakness = 3
			enemy.config.weakness = 3
		game.hud.log_message(_text("Voda vede blesk. Při výboji stůj na kamenném ostrůvku.", "Water conducts lightning. Stand on a stone island during a discharge.") if flooded else
			_text("Kovář se na suchu pohybuje rychleji. Uhni z vyznačeného pásu žáru.", "The Smith moves faster on dry ground. Avoid the marked strip of heat."))
	enemy.sprite.scale *= 1.28
	enemy.sprite.modulate = Color.WHITE.lerp(_color, 0.32)
	var title := _label(enemy, str(enemy.config.name), Vector3(0, 2.5, 0))
	title.modulate = _color.lightened(0.35)
	game.player.died.connect(_abandon)
	enemy.killed.connect(func(_enemy):
		_stopped = true
		defeated.emit.call_deferred())
	Audio.play_sfx_at("charge", start, -6.0)
	game.hud.show_banner(str(enemy.config.name), _color)
	if region_key == "warehouses":
		for x in [-2.0, 0.0, 2.0]:
			var crate := Visual.model("crate", false)
			crate.position = Vector3(x, 0, 1.25)
			add_child(crate)
			_decoys.append(crate)


func _exit_tree() -> void:
	game.world.hall = Rect2()
	if is_instance_valid(enemy):
		game.enemies.erase(enemy)
		if enemy.is_alive():
			enemy.queue_free()


func _physics_process(delta: float) -> void:
	if _stopped or not is_instance_valid(enemy) or not enemy.is_alive():
		return
	if game.player.is_dead or (region_key not in ["court", "memory_forge"] and game.player.global_position.distance_to(global_position) > 25.0):
		_stopped = true
		abandoned.emit.call_deferred()
		return
	if _countdown > 0.0:
		_countdown -= delta
		if _countdown <= 0.0:
			_resolve()
	else:
		_warmup -= delta
		if _warmup <= 0.0:
			_warn()


func _warn() -> void:
	_round += 1
	_target = game.player.global_position
	_countdown = 1.5
	match region_key:
		"swamp":
			_warn_wisp()
		"mountains":
			_warn_rocks()
		"warehouses":
			var crate := _decoys[_round % _decoys.size()]
			enemy.global_position = game.world.grounded(crate.global_position + Vector3(0, 0, -0.75), 0.07)
			enemy.velocity = Vector3.ZERO
			enemy._ward_left = _countdown
			_target = crate.global_position
			var shake := crate.create_tween()
			shake.tween_property(crate, "rotation_degrees:z", 12.0, 0.18)
			shake.tween_property(crate, "rotation_degrees:z", 0.0, 0.19)
			SpellEffects.shockwave(self, _target, 2.35, _color, _countdown)
			_say("Praská bedna. Ustup od ní, Bednožrout vyskočí.", "A crate cracks. Back away before the Crate Eater leaps.")
		"court":
			_warn_seal()
		"memory_forge":
			_warn_forge()
	Audio.play_sfx_at("charge", enemy.global_position, -9.0)


func _warn_wisp() -> void:
	enemy._ward_left = _countdown
	for side in [-1, 0, 1]:
		var place := _target + Vector3(side * 2.4, 0, 0)
		var real: bool = side == (_round % 3) - 1
		var glow := Color("#ffd086") if real else _color
		SpellEffects.shockwave(self, place, 1.65 if real else 0.9, glow, _countdown)
		_light(place, glow)
	_target += Vector3(((_round % 3) - 1) * 2.4, 0, 0)
	_say("Zelená světla klamou. Uhni od zlatého kruhu.", "Green lights are decoys. Dodge the golden ring.")


func _warn_rocks() -> void:
	_cover.clear()
	for side in [-1.0, 1.0]:
		var at: Vector3 = game.world.grounded(global_position + Vector3(side * 1.7, 0, 1.25))
		var rock := Visual.model("rock_big", false)
		add_child(rock)
		rock.global_position = at + Vector3.UP * 1.6
		var drop := rock.create_tween()
		drop.tween_property(rock, "global_position", at, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		drop.tween_interval(4.0)
		drop.tween_callback(rock.queue_free)
		_cover.append(at)
	_target = enemy.global_position
	SpellEffects.shockwave(self, _target, 5.0, _color, _countdown)
	_say("Zem praská. Ustup z kruhu nebo se schovej za balvan.", "The ground cracks. Leave the ring or take cover behind a boulder.")


func _warn_seal() -> void:
	_countdown = 3.2
	var seal_number := _round % 6 + 4
	_seal = seal_number % 3
	var first := "int pecet = %d %% 3;" if GameState.coding_language == "cpp" else "pecet = %d %% 3"
	var code := first % seal_number
	if Loc.language != "cs":
		code = code.replace("pecet", "seal")
	for i in _pads.size():
		var material := _pads[i].material_override as StandardMaterial3D
		material.emission_energy_multiplier = 0.48
	enemy._ward_left = _countdown
	_say(code, code)


func _warn_forge() -> void:
	_countdown = 2.2
	if flooded:
		var left: float = FORGE_PAD_X[0]
		var right: float = FORGE_PAD_X[1]
		var far: float = FORGE_PAD_Z[0]
		var near_edge: float = FORGE_PAD_Z[1]
		_forge_strip(-6.25, left - FORGE_PAD_HALF, -6.6, 6.6)
		_forge_strip(left + FORGE_PAD_HALF, right - FORGE_PAD_HALF, -6.6, 6.6)
		_forge_strip(right + FORGE_PAD_HALF, 6.25, -6.6, 6.6)
		for x: float in FORGE_PAD_X:
			_forge_strip(x - FORGE_PAD_HALF, x + FORGE_PAD_HALF, -6.6, far - FORGE_PAD_HALF)
			_forge_strip(x - FORGE_PAD_HALF, x + FORGE_PAD_HALF, far + FORGE_PAD_HALF, near_edge - FORGE_PAD_HALF)
			_forge_strip(x - FORGE_PAD_HALF, x + FORGE_PAD_HALF, near_edge + FORGE_PAD_HALF, 6.6)
		_say("Výboj ve vodě · rychle na ostrůvek", "Water discharge · get onto an island")
	else:
		_target = Vector3(clampf(_target.x, global_position.x - 4.9, global_position.x + 4.9), 0.0, global_position.z)
		SpellEffects.telegraph(self, _target + Vector3(0, 0, -6.3),
			_target + Vector3(0, 0, 6.3), 2.4, _countdown, Color("#ff9c5e"))
		_say("Žhavý pás · uhni do strany", "Scorching lane · dodge sideways")


func _forge_strip(left: float, right: float, front: float, back: float) -> void:
	var center := (left + right) * 0.5
	var warning := SpellEffects.telegraph(self, global_position + Vector3(center, 0, front),
		global_position + Vector3(center, 0, back), right - left, _countdown, _color)
	warning.name = "ForgeTelegraph_%d" % get_child_count()


func _resolve() -> void:
	_warmup = 4.2
	var player := game.player as Player
	var target_distance := Vector2(player.global_position.x - _target.x, player.global_position.z - _target.z).length()
	var hit := false
	var damage := 0
	match region_key:
		"swamp":
			hit = target_distance <= 1.65
			damage = 23
			SpellEffects.shockwave(self, _target, 1.65, Color("#ffd086"))
		"mountains":
			hit = target_distance <= 5.0 and not _behind_cover(player.global_position)
			damage = 27
			SpellEffects.reaction_shape(self, _target, "ring", _color)
		"warehouses":
			hit = target_distance <= 2.35
			damage = 32
			SpellEffects.reaction_shape(self, _target, "pillar", _color)
		"court":
			var safe: Vector3 = _pads[_seal].global_position
			var offset := player.global_position - safe
			hit = absf(offset.x) > 1.25 or absf(offset.z) > 1.3
			damage = 38
			var material := _pads[_seal].material_override as StandardMaterial3D
			material.emission_energy_multiplier = 2.0
			SpellEffects.shockwave(self, safe, 1.3, _color)
			if not hit:
				enemy.stun_time = 1.4
				_say("Správná pečeť. Písař je omráčený!", "Correct seal. The Scribe is stunned!")
		"memory_forge":
			if flooded:
				hit = not _pads.any(func(pad):
					var offset: Vector3 = player.global_position - pad.global_position
					return absf(offset.x) <= FORGE_PAD_HALF and absf(offset.z) <= FORGE_PAD_HALF)
				damage = 38
				SpellEffects.reaction_shape(self, player.global_position, "bolt" if hit else "ring", _color)
			else:
				hit = absf(player.global_position.x - _target.x) <= 1.2
				damage = 32
				SpellEffects.reaction_shape(self, _target, "pillar", Color("#ff9c5e"))
	Audio.play_sfx_at("boom", _target if region_key not in ["court", "memory_forge"] else enemy.global_position, -5.0)
	if hit and not player.is_dodging():
		player.take_damage(damage, 0, enemy)


func _behind_cover(player_at: Vector3) -> bool:
	var start := Vector2(_target.x, _target.z)
	var finish := Vector2(player_at.x, player_at.z)
	for rock in _cover:
		var center := Vector2(rock.x, rock.z)
		if start.distance_to(center) < start.distance_to(finish) - 0.35 and Geometry2D.get_closest_point_to_segment(center, start, finish).distance_to(center) < 0.68:
			return true
	return false


func _build_hall() -> void:
	add_child(Visual.model("event_hall", false))
	_solid(Vector3(0, -0.28, 0), Vector3(13.0, 0.55, 14.0))
	for x: float in [-5.4, 5.4]:
		for z: float in [-5.5, 5.3]:
			_solid(Vector3(x, 1.0, z), Vector3(0.65, 2.0, 0.65))
			var brazier := OmniLight3D.new()
			brazier.position = Vector3(x, 2.5, z)
			brazier.omni_range = 4.8
			brazier.light_color = Color("#ffc887")
			brazier.light_energy = 1.3
			add_child(brazier)
	for x: float in [-6.4, 6.4]:
		_solid(Vector3(x, 0.78, 0), Vector3(0.4, 1.55, 14))
	for z: float in [-6.8, 6.8]:
		_solid(Vector3(0, 0.78, z), Vector3(13, 1.55, 0.4))
	if region_key == "memory_forge" and flooded:
		var water := _block(Vector3(0, 0.018, 0), Vector3(12.45, 0.035, 13.2), Color("#7fb6c8"))
		(water.material_override as StandardMaterial3D).albedo_texture = preload("res://assets/textures/tiles/water_0.png")
		for x: float in FORGE_PAD_X:
			for z: float in FORGE_PAD_Z:
				_pads.append(_block(Vector3(x, 0.05, z), Vector3(FORGE_PAD_HALF * 2.0, 0.1, FORGE_PAD_HALF * 2.0), Color("#b2a49d")))
	for i in (3 if region_key == "court" else 0):
		var at := Vector3((i - 1) * 3.25, 0.035, 2.0)
		var pad := _block(at, Vector3(2.5, 0.07, 2.6), _color.darkened(0.28))
		var material := pad.material_override as StandardMaterial3D
		material.emission_enabled = true
		material.emission = _color
		material.emission_energy_multiplier = 0.0
		_pads.append(pad)
		_label(self, str(i), at + Vector3.UP * 0.45)
	var gate := ExitMarker.new()
	gate.position = Vector3(-4.2, 0, 5.85)
	add_child(gate)
	gate.add_child(Visual.model("trial_portal", false))
	gate.requested.connect(_abandon)


func _abandon() -> void:
	if not _stopped:
		_stopped = true
		abandoned.emit.call_deferred()


func _block(at: Vector3, extent: Vector3, color: Color) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = extent
	mesh.mesh = box
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	Visual.prop_detail(material, preload("res://assets/textures/tiles/stone_floor.png"))
	mesh.material_override = material
	mesh.position = at
	add_child(mesh)
	return mesh


func _solid(at: Vector3, extent: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var bounds := BoxShape3D.new()
	bounds.size = extent
	shape.shape = bounds
	body.position = at
	body.add_child(shape)
	add_child(body)


func _light(at: Vector3, color: Color) -> void:
	var orb := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 0.14
	mesh.height = 0.28
	orb.mesh = mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	orb.material_override = material
	add_child(orb)
	orb.global_position = game.world.grounded(at, 0.48)
	var tween := orb.create_tween()
	tween.tween_property(orb, "position:y", orb.position.y + 0.6, _countdown)
	tween.tween_callback(orb.queue_free)


func _label(parent: Node3D, title: String, at: Vector3) -> Label3D:
	var label := Label3D.new()
	label.text = title
	label.position = at
	label.font_size = 34
	label.pixel_size = 0.01
	label.outline_size = 8
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)
	return label


func _text(cs: String, en: String) -> String:
	return cs if Loc.language == "cs" else en


func _say(cs: String, en: String) -> void:
	game.hud.show_banner(_text(cs, en), _color, _countdown + 0.35, 38)
