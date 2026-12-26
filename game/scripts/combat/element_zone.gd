extends Node3D
## Oblast elementu na zemi (D-122): hořící zem / magma ("fire"), jedový mrak ("poison"), močál ("bog").
## Každé půl sekundy zasáhne nepřátele uvnitř vedlejším zásahem (hoří, je otrávený, zpomalí se).
## Vzhled jí dává MonsterMagic.show_look() jako potomek, takže se posouvá s ní.

const TICK := 0.5

var kind := "fire"
var radius := 1.3
var seconds := 3.0
var source: Node
var _tick := 0.0
var _life := 0.0
var _drift := Vector3.ZERO


func _ready() -> void:
	add_to_group("element_zones")
	if kind == "steam":
		add_to_group("steam_clouds")


func push_cloud(direction: Vector3) -> void:
	if kind == "steam":
		_drift = direction * 3.2


func _move_cloud(delta: float) -> void:
	if _drift.length_squared() > 0.01:
		var step := _drift * delta
		var height := Vector3.UP * 0.6
		var ray := PhysicsRayQueryParameters3D.create(global_position + height, global_position + height + step, 1)
		if get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
			global_position += step
			_drift = _drift.move_toward(Vector3.ZERO, delta * 4.0)
		else:
			_drift = Vector3.ZERO


func _physics_process(delta: float) -> void:
	_life += delta
	if _life >= seconds:
		queue_free()
		return
	_move_cloud(delta)
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = TICK
	for e in SpellEffects.enemies_near(get_tree(), global_position, radius):
		match kind:
			"steam":
				e.wet_time = maxf(e.wet_time, 3.0)
			"fire":
				e.take_hit(2, 1, source, true)
			"poison":
				e.take_hit(1, 5, source, true)
			"bog":
				e.wet_time = maxf(e.wet_time, 3.0)
				e.take_hit(1, 5, source, true)
				e.slow_time = maxf(e.slow_time, 1.0)
