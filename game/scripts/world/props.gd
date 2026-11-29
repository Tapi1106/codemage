class_name Props
extends RefCounted
## 3D rekvizity světa z pixelových textur 16×16: stromy, sloupy, pochodně.
## Textury se opakují po 1 jednotce (16 px = 1 kostka), filtr Nearest, toon stínování.

const TEX := "res://assets/textures/tiles/%s.png"
static var _materials: Dictionary = {}


static func material(tile: String) -> ShaderMaterial:
	if _materials.has(tile):
		return _materials[tile]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/toon_prop.gdshader")
	m.set_shader_parameter("albedo_texture", load(TEX % tile))
	_materials[tile] = m
	return m


## Kvádr se středem podstavy v počátku; UV v jednotkách světa (textura se opakuje).
static func box_mesh(size: Vector3, top_tile: String, side_tile: String) -> ArrayMesh:
	var st := SurfaceTool.new()
	var mesh := ArrayMesh.new()
	var hx := size.x / 2.0
	var hz := size.z / 2.0
	var h := size.y
	# vršek
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_quad(st, Vector3(-hx, h, -hz), Vector3(hx, h, -hz), Vector3(hx, h, hz), Vector3(-hx, h, hz), Vector3.UP, Vector2(size.x, size.z))
	st.set_material(material(top_tile))
	st.commit(mesh)
	# boky
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_quad(st, Vector3(-hx, h, hz), Vector3(hx, h, hz), Vector3(hx, 0, hz), Vector3(-hx, 0, hz), Vector3.BACK, Vector2(size.x, h))
	_quad(st, Vector3(hx, h, -hz), Vector3(-hx, h, -hz), Vector3(-hx, 0, -hz), Vector3(hx, 0, -hz), Vector3.FORWARD, Vector2(size.x, h))
	_quad(st, Vector3(hx, h, hz), Vector3(hx, h, -hz), Vector3(hx, 0, -hz), Vector3(hx, 0, hz), Vector3.RIGHT, Vector2(size.z, h))
	_quad(st, Vector3(-hx, h, -hz), Vector3(-hx, h, hz), Vector3(-hx, 0, hz), Vector3(-hx, 0, -hz), Vector3.LEFT, Vector2(size.z, h))
	st.set_material(material(side_tile))
	st.commit(mesh)
	return mesh


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, uv_size: Vector2) -> void:
	for v in [[a, Vector2(0, 0)], [b, Vector2(uv_size.x, 0)], [c, uv_size], [a, Vector2(0, 0)], [c, uv_size], [d, Vector2(0, uv_size.y)]]:
		st.set_normal(n)
		st.set_uv(v[1])
		st.add_vertex(v[0])


static func _part(parent: Node3D, size: Vector3, y: float, top: String, side: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = box_mesh(size, top, side)
	mi.position.y = y
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi


static func _collider(parent: Node3D, radius: float, height: float) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var shape := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = radius
	cyl.height = height
	shape.shape = cyl
	shape.position.y = height / 2.0
	body.add_child(shape)
	parent.add_child(body)


static func make_tree(seed_value: int) -> Node3D:
	var t := Node3D.new()
	t.name = "Tree"
	t.add_to_group("trees")
	var rnd := RandomNumberGenerator.new()
	rnd.seed = seed_value
	var trunk_h := rnd.randf_range(1.6, 2.2)
	_part(t, Vector3(0.5, trunk_h, 0.5), 0.0, "bark", "bark")
	var crown := rnd.randf_range(1.8, 2.3)
	_part(t, Vector3(crown, 1.25, crown), trunk_h - 0.3, "leaves", "leaves")
	_part(t, Vector3(crown * 0.65, 0.9, crown * 0.65), trunk_h + 0.95, "leaves", "leaves")
	t.rotation_degrees.y = rnd.randf_range(-12, 12)
	_collider(t, 0.35, 2.0)
	return t


static func make_pillar() -> Node3D:
	var p := Node3D.new()
	p.name = "Pillar"
	_part(p, Vector3(1.0, 0.3, 1.0), 0.0, "wall_top", "wall_side")
	_part(p, Vector3(0.65, 3.4, 0.65), 0.3, "wall_top", "pillar_side")
	_part(p, Vector3(1.0, 0.3, 1.0), 3.7, "wall_top", "wall_side")
	_collider(p, 0.45, 4.0)
	return p


static func make_torch(energy := 2.2) -> Node3D:
	var t := Node3D.new()
	t.name = "Torch"
	_part(t, Vector3(0.18, 1.5, 0.18), 0.0, "bark", "bark")
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", 8.0)
	var tex: Texture2D = load("res://assets/sprites/effects/flame.png")
	for i in 4:
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * 8, 0, 8, 12)
		frames.add_frame("default", at)
	var flame := AnimatedSprite3D.new()
	flame.sprite_frames = frames
	flame.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	flame.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	flame.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	flame.pixel_size = 1.0 / 16.0
	flame.shaded = false
	flame.position.y = 1.85
	flame.play()
	t.add_child(flame)
	var light := OmniLight3D.new()
	light.light_color = Color("#f7a33b")
	light.light_energy = energy
	light.omni_range = 5.5
	light.omni_attenuation = 1.2
	light.position.y = 2.0
	light.shadow_enabled = false
	light.set_script(load("res://scripts/world/flicker.gd"))
	t.add_child(light)
	_collider(t, 0.15, 1.5)
	return t
