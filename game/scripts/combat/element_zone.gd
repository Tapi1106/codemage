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


func _ready() -> void:
	add_to_group("element_zones")
	var element := element_index()
	var color: Color = Skills.element_color(element)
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


func _physics_process(delta: float) -> void:
	_life += delta
	if _life >= seconds:
		queue_free()
		return
	_mat.albedo_color.a = 0.55 * (1.0 - _life / seconds) + 0.1 * sin(_life * 9.0)
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = TICK
	for e in SpellEffects.enemies_near(get_tree(), global_position, radius):
		match kind:
			"fire":
				e.take_hit(2, 1, source, true)
			"poison":
				e.take_hit(1, 5, source, true)
			"bog":
				e.take_hit(1, 5, source, true)
				e.slow_time = maxf(e.slow_time, 1.0)
