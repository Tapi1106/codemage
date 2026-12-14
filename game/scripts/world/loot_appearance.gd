extends Node3D
## Embossed pixel-art pickups. Equipment uses the exact art from the inventory.

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const PIXEL_IMAGES := {
	"ore": ["...dd...", "..dhcd..", ".dhhcdd.", "dhcchcsd", "dcccsssd", ".dssssd.", "..dddd.."],
	"scroll": ["..dddd..", ".dhhhhd.", ".dhhpdd.", "..dhhhd.", "..dhddd.", ".dhhhd..", ".dddd..."],
	"coin": ["..dddd..", ".dhhhhd.", "dhccchsd", "dhchchsd", "dhccchsd", ".dssssd.", "..dddd.."],
	"xp": ["...dd...", "..dhcd..", ".dhccsd.", "dhccccsd", ".dcsssd.", "..dssd..", "...dd..."],
}
const COLORS := {
	"ore": ["#342937", "#edbc88", "#a57a6e", "#6e4852", "#ac6791"],
	"scroll": ["#51312f", "#fff1bd", "#e7bb80", "#aa7752", "#ac4278"],
	"coin": ["#644025", "#fff09a", "#eaae37", "#a15924", "#9d693a"],
	"xp": ["#245547", "#e8ffa8", "#a3f075", "#58ae6b", "#94df93"],
}

static var _meshes: Dictionary = {}
static var _material: StandardMaterial3D
static var _halo_texture: GradientTexture2D

var _model: MeshInstance3D
var _halo: Sprite3D
var _time := 0.0
var _hover_height := 0.24
var settling := false


func setup(kind: String, item: ItemData = null, aura := Color.TRANSPARENT) -> void:
	name = "LootAppearance"
	var size := 0.48
	var color := aura
	var key := kind
	if item:
		var rank := maxi(1, GameState.tiers.order.find(item.tier) + 1)
		key = "%s_%d_%d" % [item.slot, rank, item.style_index]
		if not _meshes.has(key):
			var icon := GearAppearance.icon(item.slot, rank, item.style_index) as AtlasTexture
			var image := icon.atlas.get_image().get_region(Rect2i(icon.region))
			_meshes[key] = _emboss(image)
		size = 0.96 if item.slot == "wand" else 0.72
		color = item.color()
	elif not _meshes.has(key):
		_meshes[key] = _emboss(_pixel_image(kind))

	_add_model(size, key)
	if color.a > 0.0:
		_add_halo(color, item != null and item.tier in ["legendary", "mythic"])


func _add_model(size: float, key: String) -> void:
	_model = MeshInstance3D.new()
	_model.name = "ItemModel"
	_model.mesh = _meshes[key]
	_model.scale = Vector3.ONE * size
	_model.rotation.x = 0.18
	_model.rotation.y = 0.48
	_model.position.y = _hover_height
	_model.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_model)


func _process(delta: float) -> void:
	_time += delta
	_model.rotation.y = fposmod(_model.rotation.y + delta * 1.1, TAU)
	var height := 0.0 if settling else _hover_height + sin(_time * 2.45) * 0.09
	_model.position.y = move_toward(_model.position.y, height, delta * 2.4)
	if _halo:
		_halo.position.y = _model.position.y


func _add_halo(color: Color, high_tier: bool) -> void:
	if not _halo_texture:
		var gradient := Gradient.new()
		gradient.offsets = PackedFloat32Array([0.0, 0.32, 0.7, 1.0])
		gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.68), Color(1, 1, 1, 0.16), Color(1, 1, 1, 0)])
		_halo_texture = GradientTexture2D.new()
		_halo_texture.gradient = gradient
		_halo_texture.fill = GradientTexture2D.FILL_RADIAL
		_halo_texture.fill_from = Vector2(0.5, 0.5)
		_halo_texture.fill_to = Vector2(1.0, 0.5)
	_halo = Sprite3D.new()
	_halo.name = "RarityGlow"
	_halo.texture = _halo_texture
	_halo.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_halo.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_halo.pixel_size = 0.029 if high_tier else 0.022
	_halo.modulate = Color(color, 0.75 if high_tier else 0.54)
	_halo.position.y = _hover_height
	add_child(_halo)


static func _pixel_image(kind: String) -> Image:
	var rows: Array = PIXEL_IMAGES[kind]
	var ink: Array = COLORS[kind]
	var image := Image.create_empty(rows[0].length(), rows.size(), false, Image.FORMAT_RGBA8)
	image.fill(Color.TRANSPARENT)
	for y in rows.size():
		for x in rows[y].length():
			var index := "dhcsp".find(rows[y][x])
			if index >= 0:
				image.set_pixel(x, y, Color(ink[index]))
	return image


static func _emboss(image: Image) -> ArrayMesh:
	var bounds := image.get_used_rect()
	var unit := 1.0 / float(maxi(bounds.size.x, bounds.size.y))
	var front := Vector3(0, 0, 0.055)
	var back := -front
	var step_x := Vector3.RIGHT * unit
	var step_y := Vector3.DOWN * unit
	var edge_steps := [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for y in range(bounds.position.y, bounds.end.y):
		for x in range(bounds.position.x, bounds.end.x):
			var color := image.get_pixel(x, y)
			if color.a < 0.5:
				continue
			var point := Vector2(Vector2i(x, y) - bounds.position) - Vector2(bounds.size) * 0.5
			var corner := Vector3(point.x * unit, -point.y * unit, 0)
			var corners := [corner, corner + step_x, corner + step_x + step_y, corner + step_y]
			_quad(surface, corners[0] + front, corners[1] + front, corners[2] + front, corners[3] + front, color)
			_quad(surface, corners[0] + back, corners[1] + back, corners[2] + back, corners[3] + back, color.darkened(0.12))
			for edge in edge_steps.size():
				var neighbor: Vector2i = Vector2i(x, y) + edge_steps[edge]
				if not bounds.has_point(neighbor) or image.get_pixelv(neighbor).a < 0.5:
					var a: Vector3 = corners[edge]
					var b: Vector3 = corners[(edge + 1) % corners.size()]
					_quad(surface, a + front, a + back, b + back, b + front, color.darkened(0.28))
	if not _material:
		_material = StandardMaterial3D.new()
		_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_material.cull_mode = BaseMaterial3D.CULL_DISABLED
		_material.vertex_color_use_as_albedo = true
		_material.vertex_color_is_srgb = true
	surface.set_material(_material)
	return surface.commit()


static func _quad(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, color: Color) -> void:
	surface.set_color(color)
	for vertex in [a, b, c, a, c, d]:
		surface.add_vertex(vertex)
