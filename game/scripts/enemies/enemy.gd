class_name Enemy
extends CharacterBody3D
## Nepřítel se stavovým automatem idle → chase → attack, slabinou vůči elementu a HP.

signal killed(enemy: Enemy)

enum State { IDLE, CHASE, ATTACK, HURT, DEAD }

## Typy nepřátel – ladí se zde (v M6 přesun do dat).
const KINDS := {
	"slime": {"sprite": "slime", "hp": 30, "speed": 1.6, "weakness": 1, "damage": 8, "range": 0.9, "sight": 6.0,
		"cooldown": 1.3, "size": 48, "name": "Glitch Slime", "xp": 10},
	"slime_blue": {"sprite": "slime_blue", "hp": 40, "speed": 1.4, "weakness": 3, "damage": 10, "range": 0.9,
		"sight": 6.0, "cooldown": 1.3, "size": 48, "name": "Modrý Slime", "xp": 14},
	"bug": {"sprite": "bug", "hp": 22, "speed": 2.6, "weakness": 2, "damage": 6, "range": 0.8, "sight": 7.0,
		"cooldown": 0.9, "size": 48, "name": "Bug", "xp": 12},
	"wolf": {"sprite": "wolf", "hp": 28, "speed": 3.2, "weakness": 1, "damage": 7, "range": 1.0, "sight": 8.0,
		"cooldown": 1.0, "size": 64, "name": "Vlk", "xp": 12, "side_view": true},
	"skeleton": {"sprite": "enemy_skeleton", "hp": 34, "speed": 1.8, "weakness": 5, "damage": 9, "range": 1.0,
		"sight": 7.0, "cooldown": 1.2, "size": 64, "name": "Kostlivec", "xp": 15, "humanoid": true},
	"goblin": {"sprite": "enemy_goblin", "hp": 26, "speed": 2.4, "weakness": 2, "damage": 8, "range": 1.0,
		"sight": 7.0, "cooldown": 1.0, "size": 64, "name": "Skřet", "xp": 12, "humanoid": true},
	"bandit": {"sprite": "enemy_bandit", "hp": 38, "speed": 2.2, "weakness": 3, "damage": 10, "range": 1.0,
		"sight": 7.0, "cooldown": 1.1, "size": 64, "name": "Bandita", "xp": 16, "humanoid": true},
	"golem": {"sprite": "golem", "hp": 80, "speed": 1.0, "weakness": 2, "damage": 16, "range": 1.4, "sight": 6.0,
		"cooldown": 1.8, "size": 96, "name": "Golem", "xp": 30, "scale": 1.1},
}
## humanoidní sprity mají animace postav: move → walk, attack → cast
const HUMANOID_ANIMS := {"idle": "idle", "move": "walk", "attack": "cast", "hit": "hit", "death": "death"}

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

	add_child(Visual.blob_shadow(0.4))

	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = CharacterFrames.load_frames(config.sprite) if config.get("humanoid", false) else _load_frames(config.sprite)
	Visual.setup_sprite(sprite, int(config.size), 2 if config.get("humanoid", false) else 4, float(config.get("scale", 1.0)))
	sprite.animation_finished.connect(_on_anim_finished)
	add_child(sprite)
	_play("idle")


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


func _anim_name(anim: String) -> String:
	if config.get("humanoid", false):
		var dir := "down"
		if absf(velocity.x) > absf(velocity.z) * 1.1:
			dir = "side"
			sprite.flip_h = velocity.x < 0.0
		elif velocity.z < -0.1:
			dir = "up"
		return "%s_%s" % [HUMANOID_ANIMS[anim], dir]
	if config.get("side_view", false) and absf(velocity.x) > 0.05:
		sprite.flip_h = velocity.x < 0.0
	return anim + "_down"


func _play(anim: String) -> void:
	if sprite.animation.begins_with(_anim_name("attack").get_slice("_", 0)) and sprite.is_playing() and anim != "death" and anim != "hit":
		return
	var n := _anim_name(anim)
	if sprite.animation != n:
		sprite.play(n)


## Zásah kouzlem. Slabina = dvojnásobné poškození.
func take_hit(amount: int, element: int, _source: Node) -> int:
	if state == State.DEAD:
		return 0
	var dmg := amount * (2 if element == weakness else 1)
	Audio.play_sfx("hit", -3.0, 1.2 if element == weakness else 1.0)
	hp = maxi(0, hp - dmg)
	if hp <= 0:
		_die()
	else:
		state = State.HURT
		_hurt_time = 0.2
		if target:
			velocity = (global_position - target.global_position).normalized() * 3.0
		sprite.play(_anim_name("hit"))
	return dmg


func _die() -> void:
	state = State.DEAD
	velocity = Vector3.ZERO
	collision_layer = 0
	remove_from_group("enemies")
	sprite.play(_anim_name("death"))
	Audio.play_sfx("death")
	Quests.on_enemy_killed(kind)
	var p := get_tree().get_first_node_in_group("player")
	if p:
		Equipment.fire_event(1, p)    # Event::EnemyKilled
	var drop := LootSystem.roll("elite" if kind in ["golem", "bandit"] else "enemy", GameState.region, GameState.loot_state)
	if drop:
		GameState.inventory.append(drop)
	killed.emit(self)


func _on_anim_finished() -> void:
	if state == State.DEAD:
		queue_free()
	elif sprite.animation.begins_with("hit") or sprite.animation.begins_with("attack") or sprite.animation.begins_with("cast"):
		sprite.play(_anim_name("idle"))
