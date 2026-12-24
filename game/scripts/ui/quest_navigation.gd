extends RefCounted
## Sdílené cíle a trasy pro minimapu i velkou mapu. Trasy se přepočtou při změně políčka nebo stavu úkolů.

const SCENE_DIR := "res://scenes/main/"
const COLORS := [Color("#ffe071"), Color("#92e8ff"), Color("#f8abec"), Color("#c8f19a")]
const Travel = preload("res://scripts/world/region_travel.gd")

var selected_id := ""
var _world: GridWorld
var _player: Player
var _scene: Node
var _grid := AStarGrid2D.new()
var _scene_graph: Dictionary = {}
var _map_givers: Dictionary = {}
var _route_cache: Array[Dictionary] = []
var _last_cell := Vector2i(-1, -1)
var _dirty := true


## „žádné pole“ – ve světě jsou záporné souřadnice platné (příroda západně a severně od regionu)
const NONE := Vector2i(-1048576, -1048576)
static var _grid_cache: Dictionary = {}
static var _touched: Dictionary = {}   ## buňky, které se v mřížce regionu měnily (překážky polních úkolů)
var _cache_key := ""


func _init(world: GridWorld, player: Player, scene: Node) -> void:
	_world = world
	_player = player
	_scene = scene
	# D-227: ve světě i okolní příroda (úkoly v ní); mřížka regionu se pamatuje pro další návštěvy
	var area := world.view()
	var key := "%s:%s" % [str(scene.get("scene_path")), area]
	_cache_key = key if world.view_rect.size != Vector2i.ZERO else ""
	if _cache_key != "" and _grid_cache.has(key):
		_grid = _grid_cache[key]
		var touched: Dictionary = _touched.get(key, {})
		for cell: Vector2i in world.field_blockers:
			touched[cell] = true
		for cell: Vector2i in touched:
			if _grid.is_in_boundsv(cell):
				_grid.set_point_solid(cell, not world.is_walkable(cell))
		_touched[key] = touched
		return
	_grid.region = area
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.update()
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var cell := Vector2i(x, y)
			_grid.set_point_solid(cell, not world.is_walkable(cell))
	if _cache_key != "":
		_grid_cache[key] = _grid
		_touched[key] = {}
		for cell: Vector2i in world.field_blockers:
			_touched[key][cell] = true


func invalidate(_id := "", _state := "") -> void:
	_dirty = true


func update_tile(cell: Vector2i) -> void:
	if not _grid.is_in_boundsv(cell):
		return
	_grid.set_point_solid(cell, not _world.is_walkable(cell))
	if _cache_key != "":
		_touched[_cache_key][cell] = true
	invalidate()


func routes() -> Array[Dictionary]:
	var position := _player.position
	var cell := Vector2i(floori(position.x), floori(position.z))
	if cell == _last_cell and not _dirty:
		return _route_cache
	_last_cell = cell
	_dirty = false
	_route_cache.clear()
	var start := _walkable_near(cell)
	if start == NONE:
		return _route_cache
	if is_instance_valid(_scene.hunt_trail):
		var clue: Dictionary = _scene.hunt_trail.route()
		if not clue.is_empty():
			_add_route(start, clue.position, "silver_wolf", clue.title, clue.detail)
	if is_instance_valid(_scene.region_adventure):
		var adventure: Dictionary = _scene.region_adventure.route()
		if not adventure.is_empty():
			_add_route(start, adventure.position, adventure.id, adventure.title, adventure.detail, true)
	if is_instance_valid(_scene.expedition):
		var expedition: Dictionary = _scene.expedition.route()
		if not expedition.is_empty():
			_add_route(start, expedition.position, expedition.id, expedition.title, expedition.detail, true)
	# Připravené odevzdání a jednotlivé úkoly mají přednost před souhrnným hlavním úkolem.
	for group in [0, 1, 2]:
		for id in Quests.order:
			var state := Quests.state(id)
			if state not in ["active", "ready"]:
				continue
			var q: Dictionary = Quests.defs[id]
			var priority := 0 if state == "ready" else (2 if q.get("main", false) else 1)
			if priority != group:
				continue
			var goal := _objective(id)
			if goal.is_empty():
				continue
			_add_route(start, goal.position, id, Quests.title(id), goal.detail)
	for id in Quests.order:
		var q: Dictionary = Quests.defs[id]
		if int(q.get("region", 1)) != _scene.region or not q.has("giver"):
			continue
		var offered_main := false
		if q.get("main", false) and Quests.state(id) == "inactive":
			var dialog := Quests.pick_node(q.giver)
			offered_main = dialog.get("choices", []).any(func(choice): return ("start_quest:" + id) in str(choice.get("action", "")).split(";"))
		if not Quests.available(id) and not offered_main:
			continue
		var goal := _find_goal(q, _scene.region, "inactive")
		if not goal.is_empty():
			var prefix := "Nový úkol – jdi za postavou " if Loc.language == "cs" else "New quest – talk to "
			_add_route(start, goal.position, id, Quests.title(id), prefix + goal.detail, true)
	for i in mini(_scene.portals.size(), _world.portals.size()):
		var gate: Dictionary = _scene.portals[i]
		var destination := Travel.MAPS.find(str(gate.scene).get_file().get_basename())
		var label := Travel.label_for(gate.scene)
		if _world.portals[i] != null and destination == _scene.region and not label.is_empty() and _gate_open(gate):
			var detail := ("Pokračuj do regionu %s" if Loc.language == "cs" else "Continue to %s") % label
			_add_route(start, _world.portals[i], gate.scene, label, detail)
	return _route_cache


func portal_markers() -> Array:
	var markers: Array = []
	for i in _world.portals.size():
		if _world.portals[i] != null and (i >= _scene.portals.size() or not Quests.check(_scene.portals[i].get("hide_after", ""))):
			markers.append(_world.portals[i])
	return markers


func _add_route(start: Vector2i, point: Vector3, id: String, title: String, detail: String, offered := false) -> void:
	var destination := _walkable_near(Vector2i(floori(point.x), floori(point.z)))
	if destination == NONE or not _grid.is_in_boundsv(start):
		return
	var path := _grid.get_id_path(start, destination)
	if path.is_empty():
		return
	var points := PackedVector2Array()
	for tile in path:
		points.append(Vector2(tile) + Vector2(0.5, 0.5))
	var main := bool(Quests.defs.get(id, {}).get("main", false))
	var route_color: Color = Color("#82defe") if main else COLORS[_route_cache.size() % COLORS.size()]
	_route_cache.append({"id": id, "title": title, "detail": detail, "points": points,
		"color": route_color, "available": offered, "main": main, "marker": Vector2(point.x, point.z)})


func visible_routes(detailed: bool) -> Array:
	var available := routes()
	if not selected_id.is_empty():
		for route in available:
			if route.id == selected_id:
				return [route]
	var active := available.filter(func(route): return not route.available)
	if detailed:
		return active
	var main := main_route()
	return [main] if not main.is_empty() else active.slice(0, 1)


func main_route() -> Dictionary:
	var next_region := {}
	for route in routes():
		if route.get("main", false):
			return route
		if str(route.id).begins_with(SCENE_DIR):
			next_region = route
	return next_region


func named_portals() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for i in mini(_world.portals.size(), _scene.portals.size()):
		var gate: Dictionary = _scene.portals[i]
		var point = _world.portals[i]
		if point == null or Quests.check(gate.get("hide_after", "")):
			continue
		var title := Travel.label_for(gate.scene)
		if not title.is_empty():
			result.append({"point": Vector2(point.x, point.z), "title": title, "open": _gate_open(gate)})
	return result


func _walkable_near(cell: Vector2i) -> Vector2i:
	for radius in [0, 1, 2]:
		var best := NONE
		var distance := 999
		for y in range(cell.y - radius, cell.y + radius + 1):
			for x in range(cell.x - radius, cell.x + radius + 1):
				var tile := Vector2i(x, y)
				var offset := tile - cell
				if _grid.is_in_boundsv(tile) and not _grid.is_point_solid(tile) and offset.length_squared() < distance:
					distance = offset.length_squared()
					best = tile
		if best != NONE:
			return best
	return NONE


func _objective(id: String) -> Dictionary:
	var q: Dictionary = Quests.defs[id]
	var region := int(q.get("region", _scene.region))
	var state := Quests.state(id)
	if q.type == "talk" and state == "active":
		for requirement in q.get("requires", []):
			if not Quests.defs.has(requirement) or Quests.state(requirement) == "done":
				continue
			if Quests.state(requirement) not in ["active", "ready"] and not Quests.available(requirement):
				continue
			var sub: Dictionary = Quests.defs[requirement]
			var target := _find_goal(sub, int(sub.get("region", region)), Quests.state(requirement))
			if not target.is_empty():
				target.detail = Quests.title(requirement) + " · " + target.detail
				return target
	return _find_goal(q, region, state)


func _find_goal(q: Dictionary, region: int, state: String) -> Dictionary:
	if q.type == "boss" and state != "ready":
		if is_instance_valid(_scene.boss) and _scene.region == region and _scene.boss.is_alive():
			return {"position": _scene.boss.position, "detail": _scene.boss.display_name}
		return _gate_towards(region, true)
	var giver: String = q.get("giver", "")
	if region != _scene.region:
		return _gate_towards(region, false, giver)
	if q.type == "field" and state == "active":
		var site := Vector3(float(q.site[0]) + 0.5, 0.0, float(q.site[1]) + 0.5)
		var objectives := {"scout": ["Rozcestník", "Signpost"], "delivery": ["Čekající hlídka", "Waiting patrol"],
			"repair": ["Čarodějka u překážky", "Mage by the obstruction"], "cache": ["Střežená bedna", "Guarded chest"],
			"hunt": ["Prapor nestvůr", "Monster banner"], "trial": ["Zkušební runa", "Trial rune"]}
		var goal: String = q.goal_name[Loc.language] if q.has("goal_name") else objectives.get(q.action, [Quests.title(q.id)])[0 if Loc.language == "cs" else -1]
		return {"position": site, "detail": goal}
	if q.type == "combat" and state == "active":
		var kind: String = q.get("goal", {}).get("kind", "")
		var closest := Vector3.INF
		for spawn in _world.spawns:
			if spawn.kind == kind and _player.position.distance_squared_to(spawn.pos) < _player.position.distance_squared_to(closest):
				closest = spawn.pos
		if closest != Vector3.INF:
			return {"position": closest, "detail": "Místo boje" if Loc.language == "cs" else "Fight location"}
	for npc in _world.npcs:
		var npc_type: String = npc.get("type", "")
		if npc_type.is_empty():
			npc_type = str(npc.sprite).trim_prefix("npc_")
		if not giver.is_empty() and giver == npc_type:
			var names: Array = DialogBox.NPC_NAMES.get(giver, [giver, giver])
			return {"position": npc.pos, "detail": npc.get("display_name", names[0] if Loc.language == "cs" else names[1])}
	return _gate_towards(region, false, giver) if not giver.is_empty() else {}


func _gate_towards(region: int, boss_goal: bool, giver := "") -> Dictionary:
	if _scene_graph.is_empty():
		for file in ResourceLoader.list_directory(SCENE_DIR):
			if not file.ends_with(".tscn"):
				continue
			var path := SCENE_DIR + file
			var packed := load(path) as PackedScene
			if not packed:
				continue
			var state := packed.get_state()
			var info := {"region": 1, "portals": [], "map_path": ""}
			for i in state.get_node_property_count(0):
				var key := str(state.get_node_property_name(0, i))
				if info.has(key):
					info[key] = state.get_node_property_value(0, i)
			_scene_graph[path] = info
	var queue: Array = []
	var visited := {str(_scene.get("scene_path") if _scene.get("scene_path") else _scene.scene_file_path): true}
	for i in mini(_scene.portals.size(), _world.portals.size()):
		var gate: Dictionary = _scene.portals[i]
		if _world.portals[i] != null and _gate_open(gate):
			queue.append({"path": gate.scene, "first": i})
	var head := 0
	while head < queue.size():
		var entry: Dictionary = queue[head]
		head += 1
		if visited.has(entry.path) or not _scene_graph.has(entry.path):
			continue
		visited[entry.path] = true
		var info: Dictionary = _scene_graph[entry.path]
		var is_boss := str(entry.path).get_file().begins_with("boss_")
		if info.region == region and is_boss == boss_goal and _contains_giver(info.map_path, giver):
			var detail := "Průchod do další oblasti" if Loc.language == "cs" else "Gate to the next area"
			if region > 0 and region <= Knowledge.region_order.size():
				detail += " · " + Tutorial.txt(Knowledge.region_names[Knowledge.region_order[region - 1]])
			return {"position": _world.portals[entry.first], "detail": detail}
		for gate in info.portals:
			if _gate_open(gate):
				queue.append({"path": gate.scene, "first": entry.first})
	return {}


func _contains_giver(map_path: String, giver: String) -> bool:
	if giver.is_empty():
		return true
	if not _map_givers.has(map_path):
		var givers := {}
		if FileAccess.file_exists(map_path):
			var map_text := FileAccess.get_file_as_string(map_path)
			for key in GridWorld.NPCS:
				if not map_text.contains(key):
					continue
				var parts: PackedStringArray = str(GridWorld.NPCS[key]).split("|")
				givers[parts[1] if parts.size() > 1 else parts[0].trim_prefix("npc_")] = true
		_map_givers[map_path] = givers
	return _map_givers[map_path].has(giver)


func _gate_open(gate: Dictionary) -> bool:
	var requirement: String = gate.get("requires", "")
	return requirement.is_empty() or Quests.check(requirement) or (not str(gate.scene).get_file().begins_with("boss_") and Quests.check(requirement.replace("active", "done")))
