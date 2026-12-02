extends Node3D
## Kořist leží na místě porážky, dokud se k ní živý hráč nepřiblíží.

const MAGNET_RADIUS := 2.6
const PICKUP_RADIUS := 0.22

var player: Player
var experience := 0
var gold := 0
var item: ItemData
var claim := ""
var _pulling := false
var _collected := false
var _visual: MeshInstance3D
var _bob_time := 0.0


static func spawn(parent: Node, world_position: Vector3, target: Player,
		xp := 0, equipment: ItemData = null, coins := 0, claim_id := "") -> Node3D:
	var pickup = load("res://scripts/world/loot_pickup.gd").new()
	pickup.name = "LootPickup"
	pickup.player = target
	pickup.experience = xp
	pickup.gold = coins
	pickup.item = equipment
	pickup.claim = claim_id
	parent.add_child(pickup)
	pickup.global_position = world_position
	return pickup


func _ready() -> void:
	add_to_group("loot_pickups")
	_visual = MeshInstance3D.new()
	_visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if item:
		var gem := BoxMesh.new()
		gem.size = Vector3(0.15, 0.47, 0.15) if item.slot == "wand" else Vector3(0.31, 0.31, 0.31)
		_visual.mesh = gem
		_visual.rotation.z = PI / 4.0
	else:
		var orb := SphereMesh.new()
		orb.radius = 0.12
		orb.height = 0.24
		orb.radial_segments = 8
		orb.rings = 4
		_visual.mesh = orb
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = item.color().lightened(0.28) if item else Color("#bcf56e")
	_visual.material_override = material
	add_child(_visual)


func _physics_process(delta: float) -> void:
	if _collected or not is_instance_valid(player) or player.is_dead:
		return
	_bob_time += delta
	_visual.rotation.y += delta * 2.0
	_visual.position.y = sin(_bob_time * 4.0) * 0.07 if not _pulling else 0.0
	var target := player.global_position + Vector3.UP * 0.7
	var distance := global_position.distance_to(target)
	if not _pulling and distance <= MAGNET_RADIUS:
		var ray := PhysicsRayQueryParameters3D.create(global_position, target, 1)
		_pulling = get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	if not _pulling:
		return
	global_position = global_position.move_toward(target, delta * lerpf(7.0, 15.0, 1.0 - clampf(distance / MAGNET_RADIUS, 0.0, 1.0)))
	if global_position.distance_to(target) <= PICKUP_RADIUS:
		_collect()


func _collect() -> void:
	_collected = true
	if not claim.is_empty():
		if GameState.flags.has(claim):
			queue_free()
			return
		GameState.flags.append(claim)
	if item:
		GameState.inventory.append(item)
		player.caster.message.emit("%s · %s" % [Loc.t("ui.new_item"), item.display_name], "print")
		Audio.play_sfx("hack_ok" if item.tier in ["epic", "legendary", "mythic"] else "cast", -11.0)
	if experience > 0:
		GameState.add_xp(experience)
		player.caster.message.emit("+%d XP" % experience, "print")
	if gold > 0:
		GameState.gold += gold
		player.caster.message.emit(("+%d zl." if Loc.language == "cs" else "+%d gold") % gold, "print")
	queue_free()
