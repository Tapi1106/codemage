class_name Visual
extends RefCounted
## Společné nastavení vzhledu (D-021): měřítko pixel-art spritů ve 3D, blob stín, materiály světa.

## Velikost jednoho pixelu spritu ve světových jednotkách (48px mág ≈ 1,3 m).
const SPRITE_PIXEL := 0.03
const CAMERA_PITCH := 38.0

static var _world_materials: Dictionary = {}


## Svislá kompenzace billboardu FIXED_Y při šikmém pohledu (postava nevypadá zmáčknutá).
static func billboard_y_scale() -> float:
	return 1.0 / cos(deg_to_rad(CAMERA_PITCH))


## Billboard sprite: vzpřímený (FIXED_Y), ostré hrany (alpha DISCARD), filtr Nearest.
## frame_height = výška snímku v px, bottom_padding = průhledné pixely pod nohama.
static func setup_sprite(s: SpriteBase3D, frame_height: int, bottom_padding := 3, scale_mul := 1.0) -> void:
	s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.pixel_size = SPRITE_PIXEL * scale_mul
	s.shaded = false
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var sy := billboard_y_scale()
	s.scale = Vector3(1, sy, 1)
	s.position.y = (frame_height / 2.0 - bottom_padding) * SPRITE_PIXEL * scale_mul * sy


## Měkký tmavý elipsový stín pod postavou.
static func blob_shadow(radius := 0.45) -> Sprite3D:
	var shadow := Sprite3D.new()
	shadow.name = "Shadow"
	shadow.texture = load("res://assets/textures/shadow.png")
	shadow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	shadow.pixel_size = radius * 2.0 / 16.0
	shadow.axis = Vector3.AXIS_Y
	shadow.position.y = 0.02
	shadow.shaded = false
	shadow.modulate = Color(1, 1, 1, 0.75)
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return shadow


static func world_material(pattern := 0, noise_strength := 0.10, line := Color(0, 0, 0, 0.18)) -> ShaderMaterial:
	var key := "%d_%.2f_%s" % [pattern, noise_strength, line.to_html()]
	if _world_materials.has(key):
		return _world_materials[key]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/toon_world.gdshader")
	m.set_shader_parameter("noise", load("res://assets/textures/noise.png"))
	m.set_shader_parameter("pattern", pattern)
	m.set_shader_parameter("noise_strength", noise_strength)
	m.set_shader_parameter("line_color", line)
	_world_materials[key] = m
	return m


## Načte low-poly model (.glb) a nahradí jeho materiál toon shaderem s barvami vrcholů.
static func model(model_name: String) -> Node3D:
	var scene: PackedScene = load("res://assets/models/%s.glb" % model_name)
	var node: Node3D = scene.instantiate()
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = world_material()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return node
