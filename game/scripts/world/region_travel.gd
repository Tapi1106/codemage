extends RefCounted
## Návaznost dvou stran regionů a pozice obelisků z generátoru map.

const PATH := "res://scenes/main/"
const MAPS := ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower",
	"core", "compiler_gate", "headers_city", "warehouses", "memory_forge", "court",
	"tool_workshop", "academy", "council_hall"]
const DATA_FILE := "res://data/maps/travel.json"
static var _data: Dictionary = {}


static func _layout(id: String) -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA_FILE))
	if id == "village" and not Quests.check("quest_done:r1_boss"):
		id = "village_core"
	return _data.get(id, {})


static func arrival(target: String, origin: String, fallback: Vector3, inset := false) -> Vector3:
	var layout := _layout(target.get_file().get_basename())
	var gates: Dictionary = layout.get("gates", {})
	var cell: Array = gates.get(origin.get_file().get_basename(), [])
	if inset:
		cell = layout.get("arrivals", {}).get(origin.get_file().get_basename(), cell)
	return fallback if cell.is_empty() else Vector3(float(cell[0]) + 0.5, 0, float(cell[1]) + 0.5)


static func stone_destination(id: String) -> Vector3:
	var cell: Array = _layout(id).get("stone", [])
	return Vector3.INF if cell.is_empty() else Vector3(float(cell[0]) + 0.5, 0, float(cell[1]) + 0.5)


static func label_for(scene: String) -> String:
	var name := scene.get_file().get_basename()
	if name.begins_with("boss_"):
		return "Portál do arény" if Loc.language == "cs" else "Arena portal"
	var index := MAPS.find(name)
	return "" if index < 0 else LearningProgress.region_name(index + 1)


static func entrance_direction(world: GridWorld, player_pos: Vector3) -> Vector3:
	var inward := 1.0 if player_pos.x < float(world.map_size.x) * 0.5 else -1.0
	return Vector3(inward, 0.0, inward * 0.27).normalized()


static func entrance_landmark(scene: String) -> String:
	var name := scene.get_file().get_basename()
	return {
		"forest": "conifer_2", "mountains": "mountain_cairn", "city": "city_arcade",
		"swamp": "lantern_post", "abyss": "crystal_2", "citadel": "banner_1",
		"tower": "rune_stone_1", "core": "dungeon_pillar", "compiler_gate": "forge_chimney",
		"headers_city": "notice_board", "warehouses": "cart", "memory_forge": "forge_chimney",
		"court": "banner_2", "tool_workshop": "woodpile", "academy": "rune_stone_2",
		"council_hall": "pillar"
	}.get(name, "")
