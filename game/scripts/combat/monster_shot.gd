class_name MonsterShot
extends RefCounted
## Pixelový vzhled střely podle druhu monstra.

const SHAPES := {
	"acorn": "acorn",
	"angler": "fish",
	"banshee": "skull",
	"basilisk": "beam",
	"beehive": "bee",
	"bomb": "dynamite",
	"camel": "slime",
	"candle": "ember",
	"cannon": "cannonball",
	"cat": "shadow",
	"cauldron": "bubble",
	"cerberus": "ember",
	"chameleon": "slime",
	"clam": "pearl",
	"crate_golem": "stone",
	"cricket": "note",
	"crystal": "crystal",
	"dandelion": "fluff",
	"demon": "skull",
	"djinn": "gust",
	"dragonfly": "lightning",
	"drake": "ember",
	"drone": "beam",
	"dryad": "arrow",
	"dust_devil": "gust",
	"dwarf": "dynamite",
	"eel": "lightning",
	"eyeball": "beam",
	"firefly": "star",
	"frostling": "ice_cube",
	"furnace": "ember",
	"gnome": "stone",
	"hag": "flask",
	"hourglass": "clock",
	"imp": "ember",
	"jar_brain": "lightning",
	"jellyfish": "lightning",
	"kite": "gust",
	"lantern": "ember",
	"lich": "skull",
	"merman": "trident",
	"mirror": "mirror_shard",
	"moth": "shadow",
	"newt": "bubble",
	"obelisk": "beam",
	"octopus": "shadow",
	"pelican": "fish",
	"penguin": "ice_cube",
	"phoenix": "sun",
	"piggy": "coin",
	"pixie": "star",
	"plague": "flask",
	"prism": "crystal",
	"puffer": "spine",
	"robot": "beam",
	"satyr": "note",
	"scarab": "sun",
	"seahorse": "bubble",
	"siren": "note",
	"snake": "slime",
	"snowman": "snowball",
	"sphinx": "rune",
	"squirrel": "nut",
	"storm": "lightning",
	"sunflower": "beam",
	"terminal": "rune",
	"tome": "rune",
	"triwyrm": "ember",
	"void": "shadow",
	"wisp": "star",
	"wyvern": "lightning",
}

const FRAMES: SpriteFrames = preload("res://assets/sprites/effects/monster_shots.tres")


static func shape_of(kind: String) -> String:
	return SHAPES.get(kind, "")


static func dress(parent: Node3D, shape: String, element: int, size := 1.0) -> Node3D:
	if not FRAMES.has_animation(shape):
		return null
	var sprite := ShotSprite.new()
	sprite.name = "MonsterShot"
	sprite.sprite_frames = FRAMES
	sprite.spins = shape in FRAMES.get_meta("spinning")
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = Visual.SPRITE_PIXEL * 1.15 * size
	sprite.shaded = false
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sprite.modulate = Color.WHITE.lerp(Skills.element_color(element), 0.22)
	sprite.play(shape)
	parent.add_child(sprite)
	return sprite


class ShotSprite extends AnimatedSprite3D:
	var spins := false
	var _last_position := Vector3.ZERO
	var _has_position := false
	var _heading := Vector3.ZERO
	var _roll := 0.0


	func _process(delta: float) -> void:
		var position_now := global_position
		var movement := position_now - _last_position
		if _has_position and movement.length_squared() > 0.000001:
			_heading = movement.normalized()
		_last_position = position_now
		_has_position = true

		var camera := get_viewport().get_camera_3d()
		if camera == null:
			return
		var axes := camera.get_camera_transform().basis.orthonormalized()
		if spins:
			_roll = fposmod(_roll - delta * TAU, TAU)
		elif not _heading.is_zero_approx():
			# Pomocí projekce sedí směr i při perspektivní kameře.
			var ahead := position_now + _heading * 0.1
			if not camera.is_position_behind(position_now) and not camera.is_position_behind(ahead):
				var screen := camera.unproject_position(ahead) - camera.unproject_position(position_now)
				if screen.length_squared() > 0.0001:
					flip_h = screen.x < 0.0
					_roll = atan2(screen.y, -screen.x) if flip_h else atan2(-screen.y, screen.x)

		# Billboard materiálu Godotu vlastní natočení zahodí.
		global_basis = axes * Basis(Vector3.BACK, _roll)
