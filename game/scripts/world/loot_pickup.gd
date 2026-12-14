extends Node3D
## Kořist leží na místě porážky, dokud se k ní živý hráč nepřiblíží.

const MAGNET_RADIUS := 2.6
const PICKUP_RADIUS := 0.22

var player: Player
var experience := 0
var gold := 0
var item: ItemData
var claim := ""
var _chest_id := ""
var _chest_scene := ""
var _ore := 0
var _scroll := ""
var _landing := false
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


static func spawn_chest_reward(parent: Node, target: Player, id: String, data: Dictionary, launch := Vector3.INF) -> Node3D:
	var pickup = load("res://scripts/world/loot_pickup.gd").new()
	pickup.name = "ChestLoot"
	pickup.player = target
	pickup._chest_id = id
	pickup._chest_scene = GameState.region_scene
	pickup._ore = int(data.get("ore", 0))
	pickup._scroll = data.get("scroll", "")
	if data.has("item"):
		pickup.item = ItemData.from_dict(data.item)
	var point: Array = data.position
	var landing := Vector3(float(point[0]), 0.21, float(point[1]))
	if target.world != null and target.world.has_relief():
		landing = target.world.grounded(landing, 0.21)
	pickup._landing = launch != Vector3.INF
	parent.add_child(pickup)
	pickup.global_position = landing
	if pickup._landing:
		pickup._fall_from(launch, landing)
	return pickup


func _fall_from(start: Vector3, landing: Vector3) -> void:
	global_position = start
	var fly := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	fly.tween_method(func(t: float):
		global_position = start.lerp(landing, t) + Vector3.UP * sin(PI * t) * 0.58, 0.0, 1.0, 0.55)
	fly.tween_callback(func(): _landing = false)


func _ready() -> void:
	add_to_group("loot_pickups")
	_visual = MeshInstance3D.new()
	_visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if item:
		var gem := BoxMesh.new()
		gem.size = Vector3(0.15, 0.47, 0.15) if item.slot == "wand" else Vector3(0.31, 0.31, 0.31)
		_visual.mesh = gem
		_visual.rotation.z = PI / 4.0
	elif _ore > 0 or not _scroll.is_empty():
		var parcel := BoxMesh.new()
		parcel.size = Vector3(0.23, 0.19, 0.23) if _ore > 0 else Vector3(0.32, 0.11, 0.14)
		_visual.mesh = parcel
		_visual.rotation.z = PI / 7.0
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
	if _ore > 0:
		material.albedo_color = Color("#d9925b")
	elif not _scroll.is_empty():
		material.albedo_color = Color("#f0d7a4")
	_visual.material_override = material
	add_child(_visual)


func _physics_process(delta: float) -> void:
	if _collected or _landing or not is_instance_valid(player) or player.is_dead:
		return
	_bob_time += delta
	_visual.rotation.y += delta * 2.0
	_visual.position.y = sin(_bob_time * 4.0) * 0.07 if not _pulling else 0.0
	var target := player.global_position + Vector3.UP * 0.7
	var distance := global_position.distance_to(target)
	var radius := MAGNET_RADIUS if _chest_id.is_empty() else 1.15
	if not _pulling and distance <= radius:
		var ray := PhysicsRayQueryParameters3D.create(global_position, target, 1)
		_pulling = get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	if not _pulling:
		return
	global_position = global_position.move_toward(target, delta * lerpf(7.0, 15.0, 1.0 - clampf(distance / MAGNET_RADIUS, 0.0, 1.0)))
	if global_position.distance_to(target) <= PICKUP_RADIUS:
		_collect()


func _collect() -> void:
	_collected = true
	if not _chest_id.is_empty():
		var rewards: Dictionary = GameState.pending_chest_loot.get(_chest_scene, {})
		if not rewards.erase(_chest_id):
			queue_free()
			return
		if rewards.is_empty():
			GameState.pending_chest_loot.erase(_chest_scene)
	if not claim.is_empty():
		if GameState.flags.has(claim):
			queue_free()
			return
		GameState.flags.append(claim)
	if item:
		GameState.inventory.append(item)
		player.caster.message.emit("%s · %s" % [Loc.t("ui.new_item"), item.display_name], "print")
		Audio.play_sfx("item", -4.0 if item.tier in ["epic", "legendary", "mythic"] else -8.0)
	if experience > 0:
		GameState.add_xp(experience)
		player.caster.message.emit("+%d XP" % experience, "print")
	if gold > 0:
		Audio.play_sfx("coin", -7.0, randf_range(0.95, 1.08))
		GameState.gold += gold
		player.caster.message.emit(("+%d zl." if Loc.language == "cs" else "+%d gold") % gold, "print")
	if _ore > 0:
		GameState.materials += _ore
		player.caster.message.emit(("+%d ruda" if Loc.language == "cs" else "+%d ore") % _ore, "print")
	if not _scroll.is_empty():
		player.caster.message.emit(Skills.grant_scroll(_scroll), "print")
	if not _chest_id.is_empty():
		GameState.autosave()
	queue_free()
