class_name PixelViewport
extends Control
## 3D svět vykreslený v nízkém rozlišení (480×270) a zobrazený s celočíselným škálováním.
## Obraz je o 2 px větší než cílové rozlišení, aby šel posunout o subpixel kamery.

@export var base_size := Vector2i(480, 270)
@export var palette_enabled := true

var viewport: SubViewport
var display: TextureRect
var camera: PixelCamera
var scale_factor := 1


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	viewport = SubViewport.new()
	viewport.name = "World"
	viewport.size = base_size + Vector2i(2, 2)
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	viewport.msaa_3d = Viewport.MSAA_DISABLED
	viewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	viewport.own_world_3d = true
	add_child(viewport)

	display = TextureRect.new()
	display.name = "Display"
	display.texture = viewport.get_texture()
	display.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	display.stretch_mode = TextureRect.STRETCH_SCALE
	display.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	display.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/palette_post.gdshader")
	mat.set_shader_parameter("palette", load("res://assets/palette.png"))
	mat.set_shader_parameter("enabled", palette_enabled)
	display.material = mat
	add_child(display)


func _ready() -> void:
	resized.connect(_layout)
	_layout()


func set_render_size(size_px: Vector2i) -> void:
	base_size = size_px
	viewport.size = base_size + Vector2i(2, 2)
	if camera:
		camera.render_height = base_size.y
		camera.apply_projection()
	_layout()


func set_palette_enabled(enabled: bool) -> void:
	palette_enabled = enabled
	(display.material as ShaderMaterial).set_shader_parameter("enabled", enabled)


## Největší celé měřítko, při kterém se obraz vejde do okna (min. 1).
static func integer_scale(window: Vector2, base: Vector2i) -> int:
	return maxi(1, mini(int(window.x) / base.x, int(window.y) / base.y))


func _layout() -> void:
	scale_factor = integer_scale(size, base_size)
	var shown := Vector2(viewport.size) * scale_factor
	var origin := ((size - Vector2(base_size) * scale_factor) / 2.0).floor()
	display.size = shown
	display.position = origin - Vector2.ONE * scale_factor


func _process(_delta: float) -> void:
	if camera:
		# posun o subpixelový zbytek kamery – plynulý pohyb i s přichycenými pixely
		var origin := ((size - Vector2(base_size) * scale_factor) / 2.0).floor()
		display.position = (origin - Vector2.ONE * scale_factor - camera.subpixel_offset * scale_factor).round()
