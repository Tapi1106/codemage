class_name ScrollPickup
extends Node3D
## Svitek, který upustil nepřítel (D-122): zářící svitek se vznáší, hráč ho sebere, když k němu dojde.
## kind = "element" (další neznámý element) | "wisdom" (+1 bod dovedností).

const PICKUP_RADIUS := 1.1

var player: Player
var kind := "element"
var _t := 0.0
var _sprite: MeshInstance3D
var sparkle_enabled := true
var _pending_flag := ""


static func spawn(parent: Node, pos: Vector3, target: Player, p_kind: String, with_sparkle := true, pending_flag := "") -> ScrollPickup:
	var s := ScrollPickup.new()
	s.name = "ScrollPickup"
	s.player = target
	s.kind = p_kind
	s.sparkle_enabled = with_sparkle
	s._pending_flag = pending_flag
	parent.add_child(s)
	s.global_position = pos
	return s


func _ready() -> void:
	add_to_group("scroll_pickups")
	var color := Color("#e8d27a") if kind == "wisdom" else Color("#c9a0ff")
	_sprite = MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.42, 0.12, 0.12)       # srolovaný pergamen
	_sprite.mesh = box
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#efe0b8")
	m.emission_enabled = true
	m.emission = color
	m.emission_energy_multiplier = 0.8
	_sprite.material_override = m
	add_child(_sprite)
	var seal := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.06
	sm.height = 0.12
	seal.mesh = sm
	var m2 := StandardMaterial3D.new()
	m2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m2.albedo_color = color
	seal.material_override = m2
	seal.position = Vector3(0, 0, 0.07)
	_sprite.add_child(seal)
	var light := Fx.glow(6, 1.6, 3.0)
	light.light_color = color
	add_child(light)
	if sparkle_enabled:
		add_child(Fx.trail(6, color, 16))


func _physics_process(delta: float) -> void:
	_t += delta
	_sprite.rotation.y += delta * 1.8
	_sprite.position.y = 0.15 + sin(_t * 3.0) * 0.08
	if not is_instance_valid(player) or player.is_dead:
		return
	var d := Vector2(player.global_position.x - global_position.x, player.global_position.z - global_position.z).length()
	if d <= PICKUP_RADIUS:
		var text := Skills.grant_scroll(kind)
		if not _pending_flag.is_empty():
			GameState.flags.erase(_pending_flag)
			GameState.autosave()
		SpellEffects.float_text(get_parent(), global_position, "Svitek!" if Loc.language == "cs" else "Scroll!", Color("#e8d27a"), 64)
		Audio.play_sfx("item", -4.0)
		var game := get_tree().get_first_node_in_group("game_root")
		if game == null:
			game = get_tree().current_scene
		if game and "hud" in game and game.hud:
			game.hud.log_message(text, "print")
		queue_free()
