extends Control
## Půdorys aktuální scény ve světových souřadnicích X/Z.

const TILE := 5
const TERRAIN_META := &"local_map_terrain"
const INK := Color("#121724")
const BUILDINGS := "HJhVFKQDM"
const TREES := "TYAk"

var player: Player
var world: GridWorld
var navigation: RefCounted
var detailed := false
var _terrain: ImageTexture
var _last_position := Vector3.INF
var _last_facing := Vector3.ZERO


func bind(p_world: GridWorld, p_player: Player, p_navigation: RefCounted) -> void:
	world = p_world
	player = p_player
	navigation = p_navigation
	_terrain = world.get_meta(TERRAIN_META) if world.has_meta(TERRAIN_META) else _build_terrain()
	world.set_meta(TERRAIN_META, _terrain)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_STOP if detailed else Control.MOUSE_FILTER_IGNORE
	queue_redraw()


func _build_terrain() -> ImageTexture:
	var map_image := Image.create_empty(world.map_size.x * TILE, world.map_size.y * TILE, false, Image.FORMAT_RGBA8)
	for z in world.map_size.y:
		for x in world.map_size.x:
			var cell := world.cell_char(x, z)
			if cell == " ":
				continue
			var ground := world.ground_char(x, z)
			var color := Color(str(GridWorld.GROUND[ground][1]))
			var origin := Vector2i(x, z) * TILE
			map_image.fill_rect(Rect2i(origin, Vector2i(TILE, TILE)), color)
			if BUILDINGS.contains(cell):
				map_image.fill_rect(Rect2i(origin, Vector2i(TILE, TILE)), Color("#473339"))
				map_image.fill_rect(Rect2i(origin + Vector2i(1, 0), Vector2i(4, 4)), Color("#c6805a"))
				map_image.fill_rect(Rect2i(origin + Vector2i(1, 1), Vector2i(4, 1)), Color("#edb477"))
			elif TREES.contains(cell):
				map_image.fill_rect(Rect2i(origin + Vector2i(1, 1), Vector2i(4, 4)), Color("#273e32"))
				map_image.fill_rect(Rect2i(origin + Vector2i(1, 0), Vector2i(3, 3)), Color("#559255"))
			elif cell == "B":
				map_image.fill_rect(Rect2i(origin + Vector2i(1, 0), Vector2i(3, TILE)), Color("#d7ad72"))
			elif ground == "~":
				map_image.fill_rect(Rect2i(origin + Vector2i((z + x) % 3, 2), Vector2i(2, 1)), Color("#60a5c5"))
			elif cell in GridWorld.BLOCKING:
				map_image.fill_rect(Rect2i(origin + Vector2i(0, 0), Vector2i(TILE, 3)), color.darkened(0.55))
			else:
				map_image.set_pixel(origin.x + (x + z) % 4, origin.y + (x * 3 + z) % 4, color.lightened(0.16))
	return ImageTexture.create_from_image(map_image)


func refresh() -> void:
	queue_redraw()


func _process(_delta: float) -> void:
	if not is_visible_in_tree() or not is_instance_valid(player):
		return
	var facing := player.facing_vector()
	if _last_position != player.position or _last_facing != facing:
		_last_position = player.position
		_last_facing = facing
		queue_redraw()


func _map_rect() -> Rect2:
	var dimensions := Vector2(world.map_size)
	var margin := 16.0 if detailed else 12.0
	var ratio := minf((size.x - margin) / dimensions.x, (size.y - margin) / dimensions.y)
	var extent := dimensions * maxf(0.0, ratio)
	return Rect2((size - extent) * 0.5, extent)


func _draw() -> void:
	if _terrain == null:
		return
	var map := _map_rect()
	var ratio := map.size.x / world.map_size.x
	if ratio <= 0.0:
		return
	draw_rect(Rect2(Vector2.ZERO, size), INK)
	draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color("#9c7750"), false, 2.0)
	draw_texture_rect(_terrain, map, false)
	for npc in world.npcs:
		var pos := map.position + Vector2(npc.pos.x, npc.pos.z) * ratio
		draw_circle(pos, 3.5 if detailed else 2.5, INK, true, -1.0, true)
		draw_circle(pos, 2.5 if detailed else 1.5, Color("#ead3ad"), true, -1.0, true)
	for exit in world.portals:
		var pos := map.position + Vector2(exit.x, exit.z) * ratio
		draw_rect(Rect2(pos - Vector2(4, 4), Vector2(8, 8)), INK)
		draw_rect(Rect2(pos - Vector2(3, 3), Vector2(6, 6)), Color("#e0a55d"))
	if navigation:
		var routes: Array = navigation.visible_routes(detailed)
		for i in range(routes.size() - 1, -1, -1):
			var route: Dictionary = routes[i]
			var screen := PackedVector2Array()
			for cell in route.points:
				screen.append(map.position + cell * ratio)
			var width := 3.0 if detailed else 2.0
			if screen.size() > 1:
				draw_polyline(screen, INK, width + 3.0, true)
				draw_polyline(screen, route.color, width, true)
			var goal := screen[-1]
			var r := 7.0 if detailed else 5.0
			var diamond := PackedVector2Array([goal + Vector2.UP * r, goal + Vector2.RIGHT * r,
				goal + Vector2.DOWN * r, goal + Vector2.LEFT * r])
			draw_colored_polygon(diamond, route.color)
			diamond.append(diamond[0])
			draw_polyline(diamond, INK, 2.0, true)
	var marker := map.position + Vector2(player.position.x, player.position.z) * ratio
	var forward := player.facing_vector()
	var to := Vector2(forward.x, forward.z).normalized()
	var right := to.orthogonal()
	var arrow := PackedVector2Array([marker + to * 8.0, marker - to * 4.0 - right * 5.0, marker - to * 4.0 + right * 5.0])
	draw_colored_polygon(arrow, Color.WHITE)
	arrow.append(arrow[0])
	draw_polyline(arrow, INK, 1.5, true)


func _get_tooltip(at_position: Vector2) -> String:
	if not detailed or not navigation or not world:
		return ""
	var map := _map_rect()
	var ratio := map.size.x / world.map_size.x
	if ratio <= 0.0:
		return ""
	var hit := (at_position - map.position) / ratio
	var descriptions: PackedStringArray = []
	for route in navigation.visible_routes(true):
		var points: PackedVector2Array = route.points
		var distance := hit.distance_to(points[-1])
		for i in range(1, points.size()):
			var closest := Geometry2D.get_closest_point_to_segment(hit, points[i - 1], points[i])
			distance = minf(distance, hit.distance_to(closest))
		if distance * ratio <= 10.0:
			descriptions.append(route.title + " · " + route.detail)
	return "\n".join(descriptions)
