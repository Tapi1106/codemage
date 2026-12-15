extends Control
## Půdorys aktuální scény ve světových souřadnicích X/Z.

signal route_clicked(id: String)

const TILE := 5
const TERRAIN_META := &"local_map_terrain"
const INK := Color("#121724")
const BUILDINGS := "HJhVFKQDM"
const TREES := "TYAk"

var player: Player
var world: GridWorld
var navigation: RefCounted
var detailed := false
var _zoom := 1.0
var _offset := Vector2.ZERO
var _dragging := false
var _terrain: ImageTexture
var _last_position := Vector3.INF
var _last_facing := Vector3.ZERO


func bind(p_world: GridWorld, p_player: Player, p_navigation: RefCounted) -> void:
	world = p_world
	player = p_player
	navigation = p_navigation
	_terrain = world.get_meta(TERRAIN_META) if world.has_meta(TERRAIN_META) else \
		(_build_world_terrain() if world.view_rect.size != Vector2i.ZERO else _build_terrain())
	world.set_meta(TERRAIN_META, _terrain)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_STOP if detailed else Control.MOUSE_FILTER_IGNORE
	clip_contents = detailed
	queue_redraw()


## D-227: ve světě mapa ukazuje i přírodu kolem regionu – podklad z barev dálky (world_lod.png), region podrobně.
static var _world_cache: Dictionary = {}

func _build_world_terrain() -> ImageTexture:
	var area := world.view()
	var key := "%s:%s" % [world.style_name if world.style_name != "" else str(world.get_meta(&"scene_path", "")), area]
	if _world_cache.has(key):
		return _world_cache[key]
	var lod := (load("res://data/maps/world_lod.png") as Texture2D).get_image()
	if lod.is_compressed():
		lod.decompress()
	lod.convert(Image.FORMAT_RGBA8)
	var origin: Vector2i = world.get_meta(&"world_origin", Vector2i.ZERO)
	var from := (origin + area.position) / 4
	var span := (area.size + Vector2i(3, 3)) / 4
	var crop := Image.create_empty(span.x, span.y, false, Image.FORMAT_RGBA8)
	crop.blit_rect(lod, Rect2i(from, span), Vector2i.ZERO)
	crop.resize(area.size.x * TILE, area.size.y * TILE, Image.INTERPOLATE_BILINEAR)
	var detail := _build_terrain().get_image()
	crop.blit_rect(detail, Rect2i(Vector2i.ZERO, detail.get_size()), -area.position * TILE)
	var texture := ImageTexture.create_from_image(crop)
	_world_cache[key] = texture
	return texture


func _v(p: Vector2) -> Vector2:
	return p - Vector2(world.view().position)


func _build_terrain() -> ImageTexture:
	var map_image := Image.create_empty(world.map_size.x * TILE, world.map_size.y * TILE, false, Image.FORMAT_RGBA8)
	for z in world.map_size.y:
		for x in world.map_size.x:
			var cell := world.cell_char(x, z)
			if cell == " ":
				continue
			var ground := world.ground_char(x, z)
			var color := Color(str(GridWorld.GROUND[ground][1]))
			if world.has_relief() and ground in [".", ",", "d", "m"]:
				var height := world.height_at(x + 0.5, z + 0.5)
				var slope := height - world.height_at(x + 0.5, z - 0.5)
				color = color.lerp(Color("#a69d7a"), clampf(height / 22.0, 0.0, 0.63))
				color = color.darkened(clampf(slope, 0.0, 0.27))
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
	var dimensions := Vector2(world.view().size)
	var margin := 16.0 if detailed else 12.0
	var ratio := minf((size.x - margin) / dimensions.x, (size.y - margin) / dimensions.y)
	var extent := dimensions * maxf(0.0, ratio) * _zoom
	var limit := ((extent - size) * 0.5).max(Vector2.ZERO)
	return Rect2((size - extent) * 0.5 + _offset.clamp(-limit, limit), extent)


func zoom_at(multiplier: float, point: Vector2) -> void:
	var old := _map_rect()
	var next := clampf(_zoom * multiplier, 1.0, 6.0)
	var extent := old.size * (next / _zoom)
	_offset = point - (point - old.position) * (next / _zoom) - (size - extent) * 0.5
	_zoom = next
	_offset = _map_rect().position - (size - extent) * 0.5
	refresh()


func reset_zoom() -> void:
	_zoom = 1.0
	_offset = Vector2.ZERO
	refresh()


func _gui_input(event: InputEvent) -> void:
	if not detailed or not world:
		return
	if event is InputEventMouseButton:
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom_at(1.25 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.8, event.position)
			accept_event()
		elif event.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_dragging = event.pressed
			accept_event()
		elif event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			var id := _marker_at(event.position)
			if not id.is_empty():
				route_clicked.emit(id)
				accept_event()
	elif event is InputEventMouseMotion and _dragging:
		_offset += event.relative
		var map := _map_rect()
		_offset = map.position - (size - map.size) * 0.5
		refresh()
		accept_event()


func _marker_at(point: Vector2) -> String:
	var map := _map_rect()
	var ratio := map.size.x / world.view().size.x
	if ratio <= 0.0:
		return ""
	var closest := 14.0
	var id := ""
	for route in navigation.routes():
		var marker: Vector2 = route.get("marker", route.points[-1])
		var distance := point.distance_to(map.position + _v(marker) * ratio)
		if distance < closest:
			closest = distance
			id = route.id
	return id


func _draw() -> void:
	if _terrain == null:
		return
	var map := _map_rect()
	var ratio := map.size.x / world.view().size.x
	if ratio <= 0.0:
		return
	draw_rect(Rect2(Vector2.ZERO, size), INK)
	draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color("#9c7750"), false, 2.0)
	draw_texture_rect(_terrain, map, false)
	if not detailed:
		# D-181: kovový rámeček s nýty v rozích (minimapa ladí s rámy HUDu)
		draw_rect(Rect2(Vector2(3, 3), size - Vector2(6, 6)), Color("#e8b23a", 0.55), false, 1.0)
		for corner in [Vector2(0, 0), Vector2(size.x - 8, 0), Vector2(0, size.y - 8), size - Vector2(8, 8)]:
			draw_rect(Rect2(corner, Vector2(8, 8)), INK)
			draw_rect(Rect2(corner + Vector2(2, 2), Vector2(4, 4)), Color("#c9a35a"))
	for npc in world.npcs:
		var pos := map.position + _v(Vector2(npc.pos.x, npc.pos.z)) * ratio
		draw_circle(pos, 3.5 if detailed else 2.5, INK, true, -1.0, true)
		draw_circle(pos, 2.5 if detailed else 1.5, Color("#ead3ad"), true, -1.0, true)
	for exit in navigation.portal_markers() if navigation != null else world.portals:
		var pos := map.position + _v(Vector2(exit.x, exit.z)) * ratio
		draw_rect(Rect2(pos - Vector2(4, 4), Vector2(8, 8)), INK)
		draw_rect(Rect2(pos - Vector2(3, 3), Vector2(6, 6)), Color("#e0a55d"))
	if world.waystone != Vector3.INF:
		var stone := map.position + _v(Vector2(world.waystone.x, world.waystone.z)) * ratio
		draw_colored_polygon(PackedVector2Array([stone + Vector2(0, -6), stone + Vector2(4, 0), stone + Vector2(0, 6), stone + Vector2(-4, 0)]), Color("#80d9ee"))
	if navigation:
		var routes: Array = navigation.visible_routes(detailed)
		for i in range(routes.size() - 1, -1, -1):
			var route: Dictionary = routes[i]
			var screen := PackedVector2Array()
			for cell in route.points:
				screen.append(map.position + _v(cell) * ratio)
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
	if navigation and detailed:
		for gate in navigation.named_portals():
			var gate_pos: Vector2 = map.position + _v(gate.point) * ratio
			if _zoom >= 1.5:
				draw_string(get_theme_default_font(), gate_pos + Vector2(9, -6), gate.title,
					HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("#ffe4aa") if gate.open else Color("#bcadb7"))
		for route in navigation.routes():
			if not route.get("available", false) and not route.get("main", false):
				continue
			var pos: Vector2 = map.position + _v(route.marker) * ratio
			if route.get("main", false):
				var r := 10.0
				draw_colored_polygon(PackedVector2Array([pos + Vector2.UP * r, pos + Vector2.RIGHT * r, pos + Vector2.DOWN * r, pos + Vector2.LEFT * r]), INK)
				r = 7.0
				draw_colored_polygon(PackedVector2Array([pos + Vector2.UP * r, pos + Vector2.RIGHT * r, pos + Vector2.DOWN * r, pos + Vector2.LEFT * r]), Color("#82defe"))
				continue
			draw_circle(pos, 9.0, INK)
			draw_circle(pos, 7.0, Color("#ffda71"))
			draw_line(pos + Vector2.UP * 4, pos + Vector2.DOWN, INK, 2.0)
			draw_circle(pos + Vector2.DOWN * 4, 1.0, INK)
	var marker := map.position + _v(Vector2(player.position.x, player.position.z)) * ratio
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
	var ratio := map.size.x / world.view().size.x
	if ratio <= 0.0:
		return ""
	var hit := (at_position - map.position) / ratio + Vector2(world.view().position)
	var descriptions: PackedStringArray = []
	var id := _marker_at(at_position)
	for route in navigation.routes():
		if route.id == id and (route.get("available", false) or route.get("main", false)):
			return route.title + " · " + route.detail
	for gate in navigation.named_portals():
		if hit.distance_to(gate.point) * ratio <= 11.0:
			return gate.title if gate.open else gate.title + (" · zamčeno" if Loc.language == "cs" else " · locked")
	for route in navigation.visible_routes(true):
		var points: PackedVector2Array = route.points
		var distance := hit.distance_to(points[-1])
		for i in range(1, points.size()):
			var closest := Geometry2D.get_closest_point_to_segment(hit, points[i - 1], points[i])
			distance = minf(distance, hit.distance_to(closest))
		if distance * ratio <= 10.0:
			descriptions.append(route.title + " · " + route.detail)
	return "\n".join(descriptions)
