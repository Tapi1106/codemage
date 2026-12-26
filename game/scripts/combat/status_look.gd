class_name StatusLook
extends Node3D
## Stav na těle monstra: plamínky při hoření, ledové krystaly při zmrazení, hvězdičky nad hlavou při omráčení.

const SPIN := 3.2
const FRONT := 0.34          ## před tělem, jinak by je zakryla vlastní kresba monstra
var _spins := false


static func make(body: Node3D, status: String, height: float) -> StatusLook:
	var look := StatusLook.new()
	body.add_child(look)
	match status:
		"burn":
			for i in 5:
				look._sprite(MonsterMagic._flame_frames(), "default", i, Vector3(-0.32 + 0.16 * i, 0.03 + 0.14 * (i % 2), FRONT), 0.04 + 0.01 * (i % 3), 5.0)
		"frozen":
			for i in 4:
				look._sprite(MonsterMagic.part_frames(), "1", i, Vector3(-0.36 + 0.24 * i, 0.0, FRONT), 0.022 + 0.007 * (i % 2), 14.0)
		"stun":
			look._spins = true
			for i in 3:
				look._sprite(MonsterMagic.part_frames(), "5", i, Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 3.0) * 0.34 + Vector3.UP * (height - 0.14), 0.016, 0.0)
	look._process(0.0)
	return look


func _sprite(frames: SpriteFrames, animation: String, index: int, at: Vector3, pixel: float, lift: float) -> AnimatedSprite3D:
	var sprite := AnimatedSprite3D.new()
	sprite.sprite_frames = frames
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED if lift == 0.0 else BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.shaded = false
	sprite.pixel_size = pixel
	sprite.offset.y = lift
	sprite.position = at
	add_child(sprite)
	sprite.play(animation)
	sprite.frame = index % 4
	return sprite


func _process(delta: float) -> void:
	if _spins:
		rotate_y(SPIN * delta)
		return
	var camera := get_viewport().get_camera_3d()
	if camera:
		var to := camera.global_position - global_position
		global_rotation.y = atan2(to.x, to.z)
