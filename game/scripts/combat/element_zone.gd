extends Node3D
## Oblast elementu na zemi (D-122): hořící zem / magma ("fire"), jedový mrak ("poison"), močál ("bog").
## Každé půl sekundy zasáhne nepřátele uvnitř vedlejším zásahem (hoří, je otrávený, zpomalí se).

const TICK := 0.5

var kind := "fire"
var radius := 1.3
var seconds := 3.0
var source: Node
var _tick := 0.0
var _life := 0.0
var _disc: MeshInstance3D
var _mat: StandardMaterial3D
var _drift := Vector3.ZERO


func _ready() -> void:
	add_to_group("element_zones")
	var element := element_index()
	var color := Color("#afdcf6") if kind == "steam" else Skills.element_color(element)
	_disc = MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = 0.02
	mesh.radial_segments = 24
	_disc.mesh = mesh
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_mat.albedo_color = Color(color.r, color.g, color.b, 0.55)
	_disc.material_override = _mat
	_disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_disc)
	if kind == "steam":
		add_to_group("steam_clouds")
		var cloud := SphereMesh.new()
		cloud.radius = radius
		cloud.height = radius * 2.0
		cloud.radial_segments = 12
		cloud.rings = 5
		_disc.mesh = cloud
		_disc.scale.y = 0.62
		_disc.position.y = 0.65
		_mat.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	if Settings.graphics_quality == Settings.Graphics.PERFORMANCE:
		return
	var rise := GPUParticles3D.new()
	rise.amount = int(18 * radius)
	rise.lifetime = 0.9
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = radius * 0.85
	pm.direction = Vector3.UP
	pm.spread = 12.0
	pm.initial_velocity_min = 0.6
	pm.initial_velocity_max = 1.6
	pm.gravity = Vector3(0, 0.4 if kind == "fire" else 0.1, 0)
	pm.color = color.lerp(Color.WHITE, 0.4)
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture1D.new()
	gt.gradient = fade
	pm.color_ramp = gt
	rise.process_material = pm
	rise.draw_pass_1 = Fx.spark_mesh(Fx.vis(element))
	add_child(rise)
	var light := Fx.glow(Fx.vis(element), 1.4, radius * 2.5)
	light.light_color = color
	light.position.y = 0.5
	add_child(light)


func element_index() -> int:
	return {"fire": 1, "poison": 5, "bog": 5}.get(kind, 1)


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
	_mat.albedo_color.a = 0.55 * (1.0 - _life / seconds) + 0.1 * sin(_life * 9.0)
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
