class_name Enemy
extends CharacterBody3D
## Nepřítel se stavovým automatem idle → chase → attack, slabinou vůči elementu a HP.

signal killed(enemy: Enemy)

enum State { IDLE, CHASE, ATTACK, HURT, DEAD }

## Typy nepřátel – ladí se zde (v M6 přesun do dat).
const KINDS := {
	"slime": {"sprite": "slime", "hp": 30, "speed": 1.6, "weakness": 1, "damage": 8, "range": 0.9, "sight": 6.0,
		"cooldown": 1.3, "size": 32, "name": "Glitch Slime", "xp": 10},
	"slime_blue": {"sprite": "slime_blue", "hp": 40, "speed": 1.4, "weakness": 3, "damage": 10, "range": 0.9,
		"sight": 6.0, "cooldown": 1.3, "size": 32, "name": "Modrý Slime", "xp": 14},
	"bug": {"sprite": "bug", "hp": 22, "speed": 2.6, "weakness": 2, "damage": 6, "range": 0.8, "sight": 7.0,
		"cooldown": 0.9, "size": 32, "name": "Bug", "xp": 12},
}

@export var kind := "slime"

var hp := 30
var max_hp := 30
var weakness := 1
var is_boss := false
var state := State.IDLE
var target: Node3D
var config: Dictionary
var sprite: AnimatedSprite3D
var _attack_cd := 0.0
var _hurt_time := 0.0
var _wander := Vector3.ZERO
var _wander_time := 0.0
var _home := Vector3.ZERO
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	config = KINDS[kind]
	max_hp = config.hp
	hp = max_hp
	weakness = config.weakness
	collision_layer = 4
	collision_mask = 1 | 4
	add_to_group("enemies")
	Entities.register(self)
	_home = global_position
	_rng.seed = hash(name)

	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 0.9
	shape.shape = capsule
	shape.position.y = 0.45
	add_child(shape)

	var shadow := Sprite3D.new()
	shadow.texture = load("res://assets/textures/shadow.png")
	shadow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	shadow.pixel_size = 1.0 / 16.0
	shadow.axis = Vector3.AXIS_Y
	shadow.position.y = 0.02
	shadow.shaded = false
	add_child(shadow)

	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = _load_frames(config.sprite)
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = 1.0 / 16.0
	sprite.shaded = false
	var sy := PixelCamera.default_billboard_scale()
	sprite.scale = Vector3(1, sy, 1)
	sprite.position.y = (config.size / 2.0 - 3.0) / 16.0 * sy
	sprite.animation_finished.connect(_on_anim_finished)
	add_child(sprite)
	sprite.play("idle_down")


static func _load_frames(sprite_name: String) -> SpriteFrames:
	# stejný formát jako postavy, jen jiná složka
	var base := "res://assets/sprites/enemies/%s" % sprite_name
	var texture: Texture2D = load(base + ".png")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	var fw: int = meta.frame_size[0]
	var fh: int = meta.frame_size[1]
	for anim in meta.animations:
		var info: Dictionary = meta.animations[anim]
		var n: String = anim + "_down"
		frames.add_animation(n)
		frames.set_animation_speed(n, info.fps)
		frames.set_animation_loop(n, info.loop)
		for i in int(info.frames):
			var at := AtlasTexture.new()
			at.atlas = texture
			at.region = Rect2(i * fw, int(info.row) * fh, fw, fh)
			frames.add_frame(n, at)
	return frames


func is_alive() -> bool:
	return state != State.DEAD


func _physics_process(delta: float) -> void:
	if state == State.DEAD:
		return
	_attack_cd = maxf(0.0, _attack_cd - delta)
	if target == null or not is_instance_valid(target):
		target = get_tree().get_first_node_in_group("player")
	var to_target := Vector3.ZERO
	var dist := INF
	if target and not target.is_dead:
		to_target = target.global_position - global_position
		to_target.y = 0
		dist = to_target.length()
	match state:
		State.HURT:
			_hurt_time -= delta
			velocity = velocity.move_toward(Vector3.ZERO, 20.0 * delta)
			if _hurt_time <= 0.0:
				state = State.IDLE
		State.IDLE:
			_do_wander(delta)
			if dist < config.sight:
				state = State.CHASE
		State.CHASE:
			if dist > config.sight * 1.5:
				state = State.IDLE
			elif dist <= config.range:
				state = State.ATTACK
			else:
				velocity = to_target.normalized() * config.speed
				_play("move")
		State.ATTACK:
			velocity = Vector3.ZERO
			if dist > config.range * 1.3:
				state = State.CHASE
			elif _attack_cd <= 0.0:
				_attack_cd = config.cooldown
				_play("attack")
				target.take_damage(config.damage, 0, self)
	velocity.y = 0.0 if is_on_floor() else velocity.y - 20.0 * delta
	move_and_slide()


func _do_wander(delta: float) -> void:
	_wander_time -= delta
	if _wander_time <= 0.0:
		_wander_time = _rng.randf_range(1.0, 2.5)
		if _rng.randf() < 0.5 or global_position.distance_to(_home) > 3.0:
			_wander = (_home - global_position).normalized() * 0.6 if global_position.distance_to(_home) > 3.0 \
				else Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(-1, 1)).normalized() * 0.6
		else:
			_wander = Vector3.ZERO
	velocity.x = _wander.x
	velocity.z = _wander.z
	_play("move" if _wander.length() > 0.1 else "idle")


func _play(anim: String) -> void:
	if sprite.animation == "attack_down" and sprite.is_playing():
		return
	if sprite.animation != anim + "_down":
		sprite.play(anim + "_down")


## Zásah kouzlem. Slabina = dvojnásobné poškození.
func take_hit(amount: int, element: int, _source: Node) -> int:
	if state == State.DEAD:
		return 0
	var dmg := amount * (2 if element == weakness else 1)
	hp = maxi(0, hp - dmg)
	if hp <= 0:
		_die()
	else:
		state = State.HURT
		_hurt_time = 0.2
		if target:
			velocity = (global_position - target.global_position).normalized() * 3.0
		sprite.play("hit_down")
	return dmg


func _die() -> void:
	state = State.DEAD
	velocity = Vector3.ZERO
	collision_layer = 0
	remove_from_group("enemies")
	sprite.play("death_down")
	killed.emit(self)


func _on_anim_finished() -> void:
	if state == State.DEAD:
		queue_free()
	elif sprite.animation in ["hit_down", "attack_down"]:
		sprite.play("idle_down")
