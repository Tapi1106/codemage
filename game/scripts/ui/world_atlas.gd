extends Control
## Atlas používá skutečné mapy oblastí. Cesta mezi nimi pokračuje přes okraje.

const Travel = preload("res://scripts/world/region_travel.gd")
const COLUMNS := 4
const SLOT_HEIGHT := 146.0
static var _tiles: Dictionary = {}

var player: Player
var world: GridWorld
var here: int


static var _world_map: Texture2D


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	resized.connect(_update_layout)
	_update_layout()


func _update_layout() -> void:
	custom_minimum_size.y = 420.0 if _in_world() else SLOT_HEIGHT * ceili(float(Travel.MAPS.size()) / _columns())
	queue_redraw()


func _columns() -> int:
	return COLUMNS if size.x >= 920.0 else 3


## D-231: v jednom světě atlas ukazuje skutečnou mapu světa (regiony, řeky, hory) a hráče na ní.
func _in_world() -> bool:
	return is_instance_valid(world) and world.view_rect.size != Vector2i.ZERO and WorldTerrain.available()


func _process(_delta: float) -> void:
	if _in_world() and is_visible_in_tree():
		queue_redraw()


func _draw_world() -> void:
	if _world_map == null:
		var image := (load("res://data/maps/world_map.png") as Texture2D).get_image()
		if image.is_compressed():
			image.decompress()
		_world_map = ImageTexture.create_from_image(image)
	WorldTerrain.load_data()
	var full := Vector2(WorldTerrain.size)
	var scale_factor := minf(size.x / full.x, size.y / full.y)
	var rect := Rect2((size - full * scale_factor) * 0.5, full * scale_factor)
	draw_texture_rect(_world_map, rect, false)
	draw_rect(rect, UiTheme.LINE, false, 2.0)
	var font := get_theme_default_font()
	for i in WorldTerrain.sectors().size():
		var s: Dictionary = WorldTerrain.sectors()[i]
		var center := Vector2(float(s.origin[0]) + float(s.size[0]) * 0.5, float(s.origin[1]) + float(s.size[1]) * 0.5)
		var at := rect.position + center * scale_factor
		var label := Travel.label_for(str(s.scene))
		var width := font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.FONT_SIZE).x
		var back := Rect2(at - Vector2(width * 0.5 + 6, 14), Vector2(width + 12, 28))
		back.position.x = clampf(back.position.x, 0.0, maxf(0.0, size.x - back.size.x))
		draw_rect(back, Color(UiTheme.BG, 0.9))
		draw_string(font, back.position + Vector2(6, 21), label, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.FONT_SIZE,
			UiTheme.ACCENT if i == here else UiTheme.TEXT)
	if is_instance_valid(player):
		var origin: Vector2i = world.get_meta(&"world_origin", Vector2i.ZERO)
		var p := rect.position + (Vector2(player.global_position.x, player.global_position.z) + Vector2(origin)) * scale_factor
		var to := Vector2(player.facing_vector().x, player.facing_vector().z).normalized()
		var arrow := PackedVector2Array([p + to * 9.0, p - to * 5.0 - to.orthogonal() * 6.0, p - to * 5.0 + to.orthogonal() * 6.0])
		draw_colored_polygon(arrow, Color.WHITE)
		arrow.append(arrow[0])
		draw_polyline(arrow, Color("#171923"), 1.5, true)


static func _tile(region: String) -> Texture2D:
	if _tiles.has(region):
		return _tiles[region]
	var rows := FileAccess.get_file_as_string("res://data/maps/%s.txt" % region).strip_edges().split("\n")
	var width := rows[0].length()
	var map := Image.create_empty(width, rows.size(), false, Image.FORMAT_RGBA8)
	for z in rows.size():
		for x in width:
			var ch := rows[z][x] if x < rows[z].length() else " "
			var info: Array = GridWorld.GROUND.get(ch, GridWorld.GROUND.get(GridWorld.UNDER.get(ch, ".")))
			var color := Color(info[1])
			if ch in ["#", "Q", "K", "\uE19B"]:
				color = Color("#d0c7ba")
			elif ch in ["h", "H", "J", "\uE198"]:
				color = Color("#7d4031")
			elif ch in ["T", "Y", "A"]:
				color = Color("#365329")
			elif ch in ["=", "c", "\uE190", "\uE191", "\uE192"]:
				color = Color("#d0b77a")
			map.set_pixel(x, z, color)
	_tiles[region] = ImageTexture.create_from_image(map)
	return _tiles[region]


func _draw() -> void:
	if _in_world():
		_draw_world()
		return
	var columns := _columns()
	var spacing := size.x / columns
	var rows := ceili(float(Travel.MAPS.size()) / columns)
	var row_height := size.y / rows
	var font := get_theme_default_font()
	var names := []
	var points := PackedVector2Array()
	for i in Travel.MAPS.size():
		var row := i / columns
		var column := i % columns
		if row % 2 != 0:
			column = columns - 1 - column
		points.append(Vector2((column + 0.5) * spacing, (row + 0.4) * row_height))
		names.append(Travel.label_for(Travel.PATH + Travel.MAPS[i] + ".tscn"))
	draw_polyline(points, UiTheme.LINE, 5.0, true)
	for i in points.size():
		var is_here := i == here
		var texture := _tile(Travel.MAPS[i])
		var card_size := Vector2(maxf(spacing - 24.0, 1.0), row_height * 0.58)
		var scale_factor := minf(card_size.x / texture.get_width(), card_size.y / texture.get_height())
		var image_size := texture.get_size() * scale_factor
		var card := Rect2(points[i] - image_size * 0.5, image_size)
		draw_rect(card.grow(3), UiTheme.ACCENT if is_here else UiTheme.LINE)
		draw_texture_rect(texture, card, false)
		var title: String = names[i]
		var text := TextParagraph.new()
		text.alignment = HORIZONTAL_ALIGNMENT_CENTER
		text.width = maxf(spacing - 8.0, 1.0)
		text.break_flags = TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE
		text.add_string(title, font, UiTheme.FONT_SIZE)
		text.draw(get_canvas_item(), Vector2(points[i].x - text.width * 0.5, points[i].y + row_height * 0.30),
			UiTheme.ACCENT if is_here else UiTheme.TEXT)
		if is_here and is_instance_valid(player) and is_instance_valid(world):
			var spot := Vector2(player.position.x, player.position.z) / Vector2(world.map_size)
			var marker := card.position + spot.clamp(Vector2.ZERO, Vector2.ONE) * card.size
			draw_circle(marker, 5.5, Color("#251a23"))
			draw_circle(marker, 3.2, Color("#fff1b0"))
