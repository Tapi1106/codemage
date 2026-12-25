extends RefCounted

const FIRST_MARKER := 0xE100
const VARIANT_COUNT := 96
static var _entries: Dictionary = {}
static var _frames: Dictionary = {}


static func is_marker(token: String) -> bool:
	var code := token.unicode_at(0)
	return code >= FIRST_MARKER and code < FIRST_MARKER + VARIANT_COUNT


static func entry(marker: String) -> Dictionary:
	if marker.is_empty():
		return {}
	if _entries.is_empty():
		_entries = JSON.parse_string(FileAccess.get_file_as_string("res://data/bestiary.json"))
	return _entries.get(marker, {})


## Všechny podoby jednoho druhu (slime, boar…).
static func of_family(family: String) -> Array:
	entry("-")
	return _entries.values().filter(func(e: Dictionary) -> bool: return e.family == family)


static func frames(variation: Dictionary) -> SpriteFrames:
	var id: String = variation.id
	if not _frames.has(id):
		var texture: Texture2D = load("res://assets/sprites/bestiary/%s.png" % id)
		var path := "res://assets/sprites/%s/%s.json" % [variation.directory, variation.sprite]
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		if _frames.size() >= 24:
			_frames.erase(_frames.keys()[0])
		_frames[id] = CharacterFrames.from_texture(texture, meta)
	return _frames[id]
