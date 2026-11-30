extends Control
## Půdorys aktuální scény ve světových souřadnicích X/Z.

var player: Player
var world: GridWorld
var _terrain: ImageTexture
var _last_position := Vector3.INF


func bind(p_world: GridWorld, p_player: Player) -> void:
	world = p_world
	player = p_player
	var map_image := Image.create_empty(world.map_size.x, world.map_size.y, false, Image.FORMAT_RGBA8)
	for z in world.map_size.y:
		for x in world.map_size.x:
			var cell := world.cell_char(x, z)
			if cell == " ":
				continue
			var ground := world.ground_char(x, z)
			var color := Color(str(GridWorld.GROUND[ground][1]))
			if cell in GridWorld.BLOCKING and cell != "~":
				color = color.darkened(0.45)
			map_image.set_pixel(x, z, color)
	_terrain = ImageTexture.create_from_image(map_image)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	queue_redraw()


func _process(_delta: float) -> void:
	if is_visible_in_tree() and is_instance_valid(player) and _last_position != player.position:
		_last_position = player.position
		queue_redraw()


func _draw() -> void:
	if _terrain == null:
		return
	var dimensions := Vector2(world.map_size)
	var ratio := minf((size.x - 8.0) / dimensions.x, (size.y - 8.0) / dimensions.y)
	if ratio <= 0.0:
		return
	var extent := dimensions * ratio
	var origin := (size - extent) * 0.5
	draw_rect(Rect2(Vector2.ZERO, size), Color("#161720"))
	draw_texture_rect(_terrain, Rect2(origin, extent), false)
	for exit in world.portals:
		var pos := origin + Vector2(exit.x, exit.z) * ratio
		draw_rect(Rect2(pos - Vector2(4, 4), Vector2(8, 8)), Color("#14121d"))
		draw_rect(Rect2(pos - Vector2(3, 3), Vector2(6, 6)), Color("#ffd36d"))
	var marker := origin + Vector2(player.position.x, player.position.z) * ratio
	draw_circle(marker, 5, Color("#14121d"))
	draw_circle(marker, 3, Color.WHITE)
