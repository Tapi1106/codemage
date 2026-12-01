class_name CharacterFrames
extends RefCounted
## Sestaví SpriteFrames ze sprite sheetu vygenerovaného tools/art/characters.py.
## Animace se jmenují "<anim>_<směr>", směry: down, up, side (vlevo = zrcadlení).

static var _cache: Dictionary = {}


static func load_frames(name: String) -> SpriteFrames:
	if _cache.has(name):
		return _cache[name]
	var base := "res://assets/sprites/characters/%s" % name
	var texture: Texture2D = load(base + ".png")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	var frames := from_texture(texture, meta)
	_cache[name] = frames
	return frames


static func from_texture(texture: Texture2D, meta: Dictionary) -> SpriteFrames:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	var fw: int = meta.frame_size[0]
	var fh: int = meta.frame_size[1]
	var directions: Array = meta.directions
	for anim in meta.animations:
		var info: Dictionary = meta.animations[anim]
		for d in directions.size():
			var anim_name := "%s_%s" % [anim, directions[d]]
			frames.add_animation(anim_name)
			frames.set_animation_speed(anim_name, info.fps)
			frames.set_animation_loop(anim_name, info.loop)
			var row: int = int(info.row) + d
			for i in int(info.frames):
				var atlas := AtlasTexture.new()
				atlas.atlas = texture
				atlas.region = Rect2(i * fw, row * fh, fw, fh)
				frames.add_frame(anim_name, atlas)
	return frames
