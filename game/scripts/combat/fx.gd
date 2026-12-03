class_name Fx
extends RefCounted
## Částicové efekty kouzel (GPUParticles3D) s pixelovými jiskrami 4×4, barvy podle elementu.

const ELEMENTS := ["neutral", "fire", "water", "lightning", "earth", "heal", "hack"]
const LIGHT_COLORS := [Color("#c2c0d6"), Color("#f06e3c"), Color("#3a8fd6"), Color("#ffd15c"),
	Color("#a8603f"), Color("#9bd45c"), Color("#a95bd1")]
static var _meshes: Dictionary = {}
## herní element (Arcane, Fire, Ice, Lightning, Earth, Poison, Wind, Light, Shadow) → vizuální index jisker
## (fialová, oheň, voda/led, blesk, země, zelená, neutrální, blesk, fialová); odstín dorovná barva elementu (tint)
const VIS_OF_ELEMENT := [6, 1, 2, 3, 4, 5, 0, 3, 6]


static func vis(element: int) -> int:
	return VIS_OF_ELEMENT[clampi(element, 0, VIS_OF_ELEMENT.size() - 1)]


static func spark_mesh(element: int) -> QuadMesh:
	if _meshes.has(element):
		return _meshes[element]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = load("res://assets/sprites/effects/spark_%s.png" % ELEMENTS[clampi(element, 0, 6)])
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	var q := QuadMesh.new()
	q.size = Vector2(0.25, 0.25)
	q.material = m
	_meshes[element] = q
	return q


static func _process_material(spread: float, speed: Vector2, gravity: float, tint := Color.WHITE) -> ParticleProcessMaterial:
	var p := ParticleProcessMaterial.new()
	p.color = tint
	p.direction = Vector3(0, 1, 0)
	p.spread = spread
	p.initial_velocity_min = speed.x
	p.initial_velocity_max = speed.y
	p.gravity = Vector3(0, gravity, 0)
	p.scale_min = 0.6
	p.scale_max = 1.2
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1))
	fade.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture1D.new()
	gt.gradient = fade
	p.color_ramp = gt
	return p


## Stopa za letícím kouzlem.
static func trail(element: int, tint := Color.WHITE, amount := 24) -> GPUParticles3D:
	var g := GPUParticles3D.new()
	g.name = "Trail"
	g.amount = amount
	g.lifetime = 0.45
	g.local_coords = false
	g.process_material = _process_material(180.0, Vector2(0.1, 0.5), -1.0, tint)
	g.draw_pass_1 = spark_mesh(element)
	return g


## Výbuch jisker v místě zásahu (sám se po dohrání smaže).
static func burst(parent: Node, pos: Vector3, element: int, amount := 18, tint := Color.WHITE) -> GPUParticles3D:
	var g := GPUParticles3D.new()
	g.amount = amount
	g.lifetime = 0.5
	g.one_shot = true
	g.explosiveness = 0.95
	g.process_material = _process_material(180.0, Vector2(1.5, 3.5), -6.0, tint)
	g.draw_pass_1 = spark_mesh(element)
	parent.add_child(g)
	g.global_position = pos
	g.emitting = true
	g.finished.connect(g.queue_free)
	parent.get_tree().create_timer(1.0, true, false, true).timeout.connect(g.queue_free)
	return g


## Malé světlo „záře kouzla“.
static func glow(element: int, energy := 1.2, radius := 3.0) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = LIGHT_COLORS[clampi(element, 0, 6)]
	l.light_energy = energy
	l.omni_range = radius
	l.shadow_enabled = false
	return l
