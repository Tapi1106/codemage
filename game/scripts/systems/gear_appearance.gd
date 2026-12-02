extends RefCounted
## Sestaví společný vzhled pro pohled ve hře a živý náhled v nabídce Postava.

const ART := "res://assets/sprites/characters/"
const SLOTS := ["armor", "boots", "gloves", "amulet", "ring1", "ring2", "helmet", "wand"]
const CACHE_LIMIT := 8

static var _cache: Dictionary = {}


static func frames() -> SpriteFrames:
	var ranks := PackedInt32Array()
	var styles := PackedInt32Array()
	var custom := false
	for slot in SLOTS:
		var item: ItemData = Equipment.equipped.get(slot)
		var rank: int = GameState.tiers.order.find(item.tier) + 1 if item else 0
		ranks.append(rank)
		var style := item.style_index if item else 0
		styles.append(style)
		custom = custom or _needs_layer(slot, rank, style)
	if not custom:
		return CharacterFrames.load_frames("player")
	var key := str(ranks) + str(styles)
	if _cache.has(key):
		return _cache[key]
	var original: Texture2D = load(ART + "player.png")
	var result := original.get_image()
	var size := result.get_size()
	var full := Rect2i(Vector2i.ZERO, size)
	for i in SLOTS.size():
		if not _needs_layer(SLOTS[i], ranks[i], styles[i]):
			continue
		var suffix := "_%d" % styles[i] if styles[i] > 0 else ""
		var atlas: Texture2D = load(ART + "equipment_%s%s.png" % [SLOTS[i], suffix])
		var layers := atlas.get_image()
		var offset := ranks[i] * size.x
		var colors := layers.get_region(Rect2i(Vector2i(offset, 0), size))
		var mask := layers.get_region(Rect2i(Vector2i(offset, size.y), size))
		result.blit_rect_mask(colors, mask, full, Vector2i.ZERO)
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ART + "player.json"))
	var combined := CharacterFrames.from_texture(ImageTexture.create_from_image(result), meta)
	if _cache.size() >= CACHE_LIMIT:
		_cache.erase(_cache.keys()[0])
	_cache[key] = combined
	return combined


static func _needs_layer(slot: String, rank: int, style: int) -> bool:
	return rank != 1 or style > 0 if slot in ["armor", "wand"] else rank > 0

static func icon(slot: String, rank: int, style := 0) -> Texture2D:
	var sprite_slot := "ring" if slot.begins_with("ring") else slot
	var row := ["helmet", "boots", "gloves", "amulet", "ring"].find(sprite_slot) + 2 * ItemData.STYLE_COUNT
	if sprite_slot == "armor" or sprite_slot == "wand":
		row = style + (ItemData.STYLE_COUNT if sprite_slot == "wand" else 0)
	var frame := 48
	var texture := AtlasTexture.new()
	texture.atlas = preload(ART + "equipment_icons.png")
	texture.region = Rect2((rank - 1) * frame, row * frame, frame, frame)
	return texture
