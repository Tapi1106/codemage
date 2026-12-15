extends Control
## Atlas používá skutečné mapy oblastí. Cesta mezi nimi pokračuje přes okraje.

const Travel = preload("res://scripts/world/region_travel.gd")
const COLUMNS := 4
const SLOT_HEIGHT := 130.0
static var _tiles: Dictionary = {}

var player: Player
var world: GridWorld
var here: int


func _ready() -> void:
	custom_minimum_size = Vector2(560, SLOT_HEIGHT * ceili(float(Travel.MAPS.size()) / COLUMNS))
	resized.connect(queue_redraw)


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
	var spacing := size.x / COLUMNS
	var font := get_theme_default_font()
	var names := []
	var points := PackedVector2Array()
	for i in Travel.MAPS.size():
		var row := i / COLUMNS
		var column := i % COLUMNS
		if row % 2 != 0:
			column = COLUMNS - 1 - column
		points.append(Vector2((column + 0.5) * spacing, (row + 0.42) * SLOT_HEIGHT))
		names.append(Travel.label_for(Travel.PATH + Travel.MAPS[i] + ".tscn"))
	draw_polyline(points, Color("#6a492f"), 5.0, true)
	for i in points.size():
		var is_here := i == here
		var texture := _tile(Travel.MAPS[i])
		var card_size := Vector2(minf(spacing - 20.0, 170.0), 86.0)
		var scale_factor := minf(card_size.x / texture.get_width(), card_size.y / texture.get_height())
		var image_size := texture.get_size() * scale_factor
		var card := Rect2(points[i] - image_size * 0.5, image_size)
		draw_rect(card.grow(3), Color("#f0ba54") if is_here else Color("#675343"))
		draw_texture_rect(texture, card, false)
		var title: String = names[i]
		var text_width := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		draw_string(font, Vector2(points[i].x - minf(text_width, spacing - 8.0) * 0.5, points[i].y + 60.0),
			title, HORIZONTAL_ALIGNMENT_LEFT, spacing - 8.0, 17, UiTheme.INK)
		if is_here and is_instance_valid(player) and is_instance_valid(world):
			var spot := Vector2(player.position.x, player.position.z) / Vector2(world.map_size)
			var marker := card.position + spot.clamp(Vector2.ZERO, Vector2.ONE) * card.size
			draw_circle(marker, 5.5, Color("#251a23"))
			draw_circle(marker, 3.2, Color("#fff1b0"))
