extends Node3D
## Hra vlastní přivolaný objekt. Jeho stav a virtuální metody zůstávají v interpretu.

signal message(text: String, kind: String)

const TICK_SECONDS := 0.25
const TOTAL_TICKS := 60
const OWL_TEXTURE = preload("res://assets/sprites/characters/familiar_owl.png")

var session: RefCounted
var player: Node3D
var multiplier := 1.0
var cast_id := 0
var _elapsed := 0.0
var _ticks := 0


func _ready() -> void:
	var sprite := AnimatedSprite3D.new()
	var frames := SpriteFrames.new()
	frames.add_animation("hover")
	frames.set_animation_speed("hover", 6.0)
	for frame in [0, 1, 2, 1]:
		var texture := AtlasTexture.new()
		texture.atlas = OWL_TEXTURE
		texture.region = Rect2(frame * 32, 0, 32, 32)
		frames.add_frame("hover", texture)
	sprite.sprite_frames = frames
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = false
	sprite.pixel_size = Visual.SPRITE_PIXEL * 1.8
	add_child(sprite)
	sprite.play("hover")
	add_child(Fx.glow(0, 0.65, 2.0))


func _process(delta: float) -> void:
	if session == null:
		return
	if not is_instance_valid(player) or player.is_dead:
		finish()
		return
	_elapsed += delta
	while _elapsed >= TICK_SECONDS and session != null:
		_elapsed -= TICK_SECONDS
		_ticks += 1
		_step()
		if _ticks == TOTAL_TICKS:
			finish()


func _step() -> void:
	var host := SpellHost.new(player)
	host.familiar = self
	var result: Dictionary = session.familiar_step(host.call_api, false)
	for line in host.output:
		message.emit(line, "print")
	if not result.ok:
		if not result.errors.is_empty():
			message.emit(str(result.errors[0].message), "warning")
		session = null
		queue_free()
		return
	for action in host.actions:
		var cost := SpellRules.mana_cost([action], 0)
		if cost > player.mana:
			continue
		player.mana -= cost
		if action.type == "familiar_shoot":
			var direction: Vector2 = action.args[1]
			var damage := int(round(float(action.args[2]) * multiplier))
			var projectile := Projectile.spawn(player.get_parent(), player, global_position,
				Vector3(direction.x, 0, direction.y), damage, int(action.args[0]), "player")
			projectile.cast_id = cast_id
		else:
			var previous_multiplier: float = player.action_multiplier
			var previous_cast: int = player.current_cast_id
			player.action_multiplier = multiplier
			player.current_cast_id = cast_id
			player.perform_action(action)
			player.action_multiplier = previous_multiplier
			player.current_cast_id = previous_cast


func finish() -> void:
	_finalize()
	queue_free()


func _exit_tree() -> void:
	_finalize()


func _finalize() -> void:
	if session == null:
		return
	var host := SpellHost.new(player if is_instance_valid(player) else null)
	host.familiar = self
	host.dry = true
	var result: Dictionary = session.familiar_step(host.call_api, true)
	session = null
	for line in host.output:
		message.emit(line, "print")
	if not result.ok and not result.errors.is_empty():
		message.emit(str(result.errors[0].message), "warning")
