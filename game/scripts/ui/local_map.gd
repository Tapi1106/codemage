extends Control
## Půdorys aktuální scény ve světových souřadnicích X/Z.

signal route_clicked(id: String)

const TILE := 5
const RegionTravel = preload("res://scripts/world/region_travel.gd")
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
var _terrain: Texture2D
var _last_position := Vector3.INF
var _last_facing := Vector3.ZERO
## Plátno mapy s ořezem: přiblížený podklad nesmí přetéct přes HUD (popisky pod mapou jsou děti mapy, proto se
## neořezává celý ovládací prvek, jen tohle plátno pod nimi).
var _view := Control.new()


func _init() -> void:
	_view.name = "MapView"
	_view.clip_contents = true
	_view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_view, false, Node.INTERNAL_MODE_FRONT)
	_view.draw.connect(_paint)
	draw.connect(_view.queue_redraw)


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
static var _world_map: Texture2D

func _build_world_terrain() -> Texture2D:
	# D-231/D-232: ve světě je mapa celý svět (world_map.png, 1 pixel = 1 pole, stínovaný reliéf); okno mapy
	# se přiblíží na okolí hráče, minimapa jede s hráčem
	if _world_map == null:
		_world_map = load("res://data/maps/world_map.png")      # zůstane v paměti, načtení při každém přechodu trvalo 60 ms
	return _world_map


func in_world() -> bool:
	return world != null and world.view_rect.size != Vector2i.ZERO and world.has_meta(&"world_origin")


## Zobrazená oblast v souřadnicích regionu: ve světě celý svět, jinak mapa regionu.
func _display() -> Rect2i:
	if in_world():
		var origin: Vector2i = world.get_meta(&"world_origin")
		return Rect2i(-origin, WorldTerrain.size)
	return world.view()


## Přiblíží mapu tak, aby šířka ukazovala `span` metrů, a vycentruje ji na hráče.
func focus_player(span: float) -> void:
	if size.x <= 0.0 or not is_instance_valid(player):
		return
	var dims := Vector2(_display().size)
	var margin := 16.0 if detailed else 12.0
	var ratio := minf((size.x - margin) / dims.x, (size.y - margin) / dims.y)
	if ratio <= 0.0:
		return
	_zoom = clampf((size.x / span) / ratio, 1.0, 60.0)
	var extent := dims * ratio * _zoom
	var at := _v(Vector2(player.position.x, player.position.z)) * ratio * _zoom
	_offset = size * 0.5 - at - (size - extent) * 0.5
	queue_redraw()


func _v(p: Vector2) -> Vector2:
	return p - Vector2(_display().position)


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


func _follow_player() -> void:
	var dims := Vector2(_display().size)
	var ratio := minf((size.x - 12.0) / dims.x, (size.y - 12.0) / dims.y)
	if ratio <= 0.0:
		return
	# Výřez vždy vyplní celou minimapu, i když je kraj menší než 190 m nebo jiného tvaru.
	_zoom = clampf(maxf(size.x / 190.0, maxf(size.x / dims.x, size.y / dims.y)) / ratio, 1.0, 60.0)
	var extent := dims * ratio * _zoom
	_offset = size * 0.5 - _v(Vector2(player.position.x, player.position.z)) * ratio * _zoom - (size - extent) * 0.5


func refresh() -> void:
	queue_redraw()


## D-264: minimapa se při pohybu překreslí nejvýš 20× za sekundu (v režimu Výkon 10×), ne v každém snímku.
var _paint_wait := 0.0
const VENDOR := Color("#7be08c")      ## obchodníci (D-273)
const VENDOR_NAMES := 4.0             ## od kolika bodů na metr se u nich píšou jména


func _process(delta: float) -> void:
	_paint_wait -= delta
	if _paint_wait > 0.0 and not detailed or not is_visible_in_tree() or not is_instance_valid(player):
		return
	var facing := player.facing_vector()
	if _last_position != player.position or _last_facing != facing:
		_last_position = player.position
		_last_facing = facing
		_paint_wait = 0.1 if Settings.graphics_quality == Settings.Graphics.PERFORMANCE else 0.05
		queue_redraw()


func _map_rect() -> Rect2:
	var dimensions := Vector2(_display().size)
	var margin := 16.0 if detailed else 12.0
	var ratio := minf((size.x - margin) / dimensions.x, (size.y - margin) / dimensions.y)
	var extent := dimensions * maxf(0.0, ratio) * _zoom
	var limit := ((extent - size) * 0.5).max(Vector2.ZERO)
	return Rect2((size - extent) * 0.5 + _offset.clamp(-limit, limit), extent)


func zoom_at(multiplier: float, point: Vector2) -> void:
	var old := _map_rect()
	var next := clampf(_zoom * multiplier, 1.0, 60.0 if in_world() else 6.0)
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
	var ratio := map.size.x / _display().size.x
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


func _paint() -> void:
	if _terrain == null:
		return
	if not detailed:
		_follow_player()
	var map := _map_rect()
	var ratio := map.size.x / _display().size.x
	if ratio <= 0.0:
		return
	var base := map.position - Vector2(_display().position) * ratio      # bod mapy na obrazovku: base + bod × ratio
	_view.draw_rect(Rect2(Vector2.ZERO, size), INK)
	_view.draw_texture_rect(_terrain, map, false)
	for npc in world.npcs:
		var pos := base + Vector2(npc.pos.x, npc.pos.z) * ratio
		_view.draw_circle(pos, 3.5 if detailed else 2.5, INK, true, -1.0, true)
		var vendor := Market.is_vendor(str(npc.get("type", "")))
		_view.draw_circle(pos, 2.5 if detailed else 1.5, VENDOR if vendor else Color("#ead3ad"), true, -1.0, true)
		if vendor and detailed and ratio >= VENDOR_NAMES:
			_view.draw_string(get_theme_default_font(), pos + Vector2(8, 6), str(npc.display_name), HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.FONT_SIZE, VENDOR)
	for exit in navigation.portal_markers() if navigation != null else world.portals:
		var pos := base + Vector2(exit.x, exit.z) * ratio
		_view.draw_rect(Rect2(pos - Vector2(4, 4), Vector2(8, 8)), INK)
		_view.draw_rect(Rect2(pos - Vector2(3, 3), Vector2(6, 6)), Color("#e0a55d"))
	if world.waystone != Vector3.INF:
		var stone := base + Vector2(world.waystone.x, world.waystone.z) * ratio
		_view.draw_colored_polygon(PackedVector2Array([stone + Vector2(0, -6), stone + Vector2(4, 0), stone + Vector2(0, 6), stone + Vector2(-4, 0)]), Color("#80d9ee"))
	if navigation:
		var routes: Array = navigation.visible_routes(detailed)
		for i in range(routes.size() - 1, -1, -1):
			var route: Dictionary = routes[i]
			var screen := PackedVector2Array()
			for cell in route.points:
				screen.append(base + cell * ratio)
			var width := 3.0 if detailed else 2.0
			if screen.size() > 1:
				_view.draw_polyline(screen, INK, width + 3.0, true)
				_view.draw_polyline(screen, route.color, width, true)
			var goal := screen[-1]
			var r := 7.0 if detailed else 5.0
			var diamond := PackedVector2Array([goal + Vector2.UP * r, goal + Vector2.RIGHT * r,
				goal + Vector2.DOWN * r, goal + Vector2.LEFT * r])
			_view.draw_colored_polygon(diamond, route.color)
			diamond.append(diamond[0])
			_view.draw_polyline(diamond, INK, 2.0, true)
	if navigation and detailed:
		for gate in navigation.named_portals():
			var gate_pos: Vector2 = base + gate.point * ratio
			if _zoom >= 1.5:
				_view.draw_string(get_theme_default_font(), gate_pos + Vector2(9, -6), gate.title,
					HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.FONT_SIZE, UiTheme.TEXT if gate.open else UiTheme.DIM)
		for route in navigation.routes():
			if not route.get("available", false) and not route.get("main", false):
				continue
			var pos: Vector2 = base + route.marker * ratio
			if route.get("main", false):
				var r := 10.0
				_view.draw_colored_polygon(PackedVector2Array([pos + Vector2.UP * r, pos + Vector2.RIGHT * r, pos + Vector2.DOWN * r, pos + Vector2.LEFT * r]), INK)
				r = 7.0
				_view.draw_colored_polygon(PackedVector2Array([pos + Vector2.UP * r, pos + Vector2.RIGHT * r, pos + Vector2.DOWN * r, pos + Vector2.LEFT * r]), Color("#82defe"))
				continue
			_view.draw_circle(pos, 9.0, INK)
			_view.draw_circle(pos, 7.0, Color("#ffda71"))
			_view.draw_line(pos + Vector2.UP * 4, pos + Vector2.DOWN, INK, 2.0)
			_view.draw_circle(pos + Vector2.DOWN * 4, 1.0, INK)
	if detailed and in_world():
		var origin: Vector2i = world.get_meta(&"world_origin")
		var font := get_theme_default_font()
		for sector: Dictionary in WorldTerrain.sectors():
			var center := Vector2(float(sector.origin[0]) + float(sector.size[0]) * 0.5,
				float(sector.origin[1]) + float(sector.size[1]) * 0.5) - Vector2(origin)
			var at := base + center * ratio
			var text := RegionTravel.label_for(str(sector.scene))
			var font_size := UiTheme.FONT_SIZE
			var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
			_view.draw_rect(Rect2(at - Vector2(width * 0.5 + 5, font_size * 0.75), Vector2(width + 10, font_size + 6)), Color("#171923c8"))
			_view.draw_string(font, at + Vector2(-width * 0.5, font_size * 0.45), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("#ffe4aa"))
	var marker := base + Vector2(player.position.x, player.position.z) * ratio
	var forward := player.facing_vector()
	var to := Vector2(forward.x, forward.z).normalized()
	var right := to.orthogonal()
	var arrow := PackedVector2Array([marker + to * 8.0, marker - to * 4.0 - right * 5.0, marker - to * 4.0 + right * 5.0])
	_view.draw_colored_polygon(arrow, Color.WHITE)
	arrow.append(arrow[0])
	_view.draw_polyline(arrow, INK, 1.5, true)

	_view.draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), INK, false, 2.0)
	_view.draw_rect(Rect2(Vector2(2, 2), size - Vector2(4, 4)), Color(UiTheme.ACCENT, 0.7), false, 1.0)


func _get_tooltip(at_position: Vector2) -> String:
	if not detailed or not navigation or not world:
		return ""
	var map := _map_rect()
	var ratio := map.size.x / _display().size.x
	if ratio <= 0.0:
		return ""
	var hit := (at_position - map.position) / ratio + Vector2(_display().position)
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
