class_name DustPuff
extends RefCounted
## D-181: obláček prachu pod nohama – při chůzi drobný, po dopadu ze skoku větší kroužek.
## Barva podle povrchu (tráva, hlína, dlažba, voda…). Jednorázové CPU částice, po dohrání se smažou.

const COLORS := {
	"grass": Color("#9aa46a"), "dirt": Color("#b39a74"), "stone": Color("#aaa6b4"), "wood": Color("#a58a6c"),
	"water": Color("#cfeeff"), "sand": Color("#e2cc9c"), "mud": Color("#7d6a50"),
}
static var _material: StandardMaterial3D
static var _mesh: QuadMesh


static func _shared() -> void:
	if _material != null:
		return
	_material = StandardMaterial3D.new()
	_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	_material.vertex_color_use_as_albedo = true
	_material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_mesh = QuadMesh.new()
	_mesh.size = Vector2(0.16, 0.16)
	_mesh.material = _material


## big = dopad ze skoku (kroužek do stran), jinak krok.
static func spawn(parent: Node, pos: Vector3, surface: String, big := false) -> CPUParticles3D:
	if parent == null or not parent.is_inside_tree():
		return null
	if Settings.graphics_quality == Settings.Graphics.PERFORMANCE and not big:
		return null
	_shared()
	var p := CPUParticles3D.new()
	p.name = "DustPuff"
	p.mesh = _mesh
	p.one_shot = true
	p.explosiveness = 0.9
	p.amount = 14 if big else 5
	p.lifetime = 0.55 if big else 0.4
	p.direction = Vector3.UP
	p.spread = 85.0 if big else 50.0
	p.initial_velocity_min = 1.2 if big else 0.4
	p.initial_velocity_max = 2.2 if big else 0.9
	p.gravity = Vector3(0, -1.5, 0)
	p.damping_min = 2.0
	p.damping_max = 3.0
	p.scale_amount_min = 0.8
	p.scale_amount_max = 1.6 if big else 1.2
	var base: Color = COLORS.get(surface, COLORS.dirt)
	var fade := Gradient.new()
	fade.set_color(0, Color(base, 0.75))
	fade.set_color(1, Color(base, 0.0))
	p.color_ramp = fade
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING if big else CPUParticles3D.EMISSION_SHAPE_SPHERE
	if big:
		p.emission_ring_axis = Vector3.UP
		p.emission_ring_radius = 0.35
		p.emission_ring_inner_radius = 0.2
		p.emission_ring_height = 0.02
	else:
		p.emission_sphere_radius = 0.12
	p.position = pos + Vector3(0, 0.06, 0)
	parent.add_child(p)
	p.emitting = true
	p.finished.connect(p.queue_free)
	return p
