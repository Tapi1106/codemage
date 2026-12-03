extends Node3D
## Visual verification of a passed lesson. Finished runes and the cleared checkpoint survive scene reloads.

var kind := "watch"
var completed := false
var _runes: Array[Node3D] = []
var _barrier: Node3D


func _ready() -> void:
	if kind == "beacons":
		for x in [-1.0, 0.0, 1.0]:
			var rune := Visual.model("rune_stone_0")
			rune.scale = Vector3.ONE * 0.43
			rune.position.x = x
			add_child(rune)
			_runes.append(rune)
			if completed:
				_light(rune)
		if not completed:
			_barrier = Visual.model("rock_big")
			_barrier.scale = Vector3.ONE * 0.8
			_barrier.position.z = 0.5
			add_child(_barrier)
	else:
		var rune := Visual.model("rune_stone_1")
		rune.position.x = -1.15
		rune.scale = Vector3.ONE * 0.55
		add_child(rune)
		_runes.append(rune)
		if completed:
			_light(rune)
		else:
			_barrier = Visual.model("fence")
			add_child(_barrier)


func demonstrate() -> void:
	completed = true
	if kind == "beacons":
		for i in _runes.size():
			var rune := _runes[i]
			for _pulse in i + 1:
				SpellEffects.shockwave(self, rune.global_position, 0.7, Color("#88dbff"), 0.3)
				await get_tree().create_timer(0.35, false).timeout
			_light(rune)
		if is_instance_valid(_barrier):
			var clear := create_tween()
			clear.tween_property(_barrier, "position:y", -0.75, 0.45)
			clear.tween_callback(_barrier.queue_free)
			await clear.finished
		return

	var wolf := _actor(Enemy._load_frames("wolf"), "move_down", true, Vector3(2.2, 0, 0.25), 90, 4)
	var traveler := _actor(CharacterFrames.load_frames("npc_villager"), "walk_side", true, Vector3(2.5, 0, 0.85), 64, 2)
	_light(_runes[0])
	var approach := create_tween().set_parallel()
	approach.tween_property(wolf, "position:x", 0.6, 0.65)
	approach.tween_property(traveler, "position:x", 0.75, 0.85)
	await approach.finished
	SpellEffects.shockwave(self, wolf.global_position, 0.8, Color("#ffcf76"), 0.5)
	var cs := Loc.language == "cs"
	SpellEffects.float_text(self, wolf.global_position + Vector3.UP * 1.7, "Vlk zastaven" if cs else "Wolf stopped", Color("#ffcf76"))
	wolf.flip_h = false
	var retreat := create_tween()
	retreat.tween_property(wolf, "position:x", 2.4, 0.65)
	retreat.tween_callback(wolf.queue_free)
	if is_instance_valid(_barrier):
		var raise := create_tween()
		raise.tween_property(_barrier, "position:y", 1.9, 0.35)
		raise.tween_callback(_barrier.queue_free)
		await raise.finished
	SpellEffects.float_text(self, traveler.global_position + Vector3.UP * 1.7,
		"Pocestný prošel" if cs else "Traveler passed", Color("#84e0be"))
	var passage := create_tween()
	passage.tween_property(traveler, "position:x", -2.4, 1.05)
	passage.tween_callback(traveler.queue_free)


static func _light(rune: Node3D) -> void:
	var glow := OmniLight3D.new()
	glow.light_color = Color("#84e0be")
	glow.light_energy = 1.35
	glow.omni_range = 2.0
	glow.position.y = 0.7
	rune.add_child(glow)


func _actor(frames: SpriteFrames, animation: String, reverse: bool, at: Vector3, height: int, padding: int) -> AnimatedSprite3D:
	var actor := AnimatedSprite3D.new()
	actor.sprite_frames = frames
	Visual.setup_sprite(actor, height, padding)
	actor.position += at
	actor.flip_h = reverse
	add_child(actor)
	actor.play(animation if frames.has_animation(animation) else "idle_down")
	return actor
