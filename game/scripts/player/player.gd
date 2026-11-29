class_name Player
extends CharacterBody3D
## Hráč: 8směrný pohyb relativně ke kameře, dash, billboard sprite se 4 směry.

signal died
signal stats_changed

@export var max_hp := 100
@export var max_mana := 100
@export var mana_regen := 6.0   ## many za sekundu

var hp := 100
var mana := 100.0
var shield_points := 0
var _shield_time := 0.0
var _stun_time := 0.0
var _invuln := 0.0
var caster: SpellCaster
var _shield_sprite: Sprite3D

@export var speed := 4.0
@export var dash_speed := 13.0
@export var dash_time := 0.14
@export var dash_cooldown := 0.6
@export var character := "player"

var camera: PixelCamera
var sprite: AnimatedSprite3D
var facing := "down"          ## down | up | side
var facing_left := false
var move_input := Vector2.ZERO
var is_dead := false
var _action_anim := ""        ## cast / hit / death – přebíjí chůzi, dokud nedohraje
var _dash_left := 0.0
var _dash_cd := 0.0
var _dash_dir := Vector3.ZERO
var _visual_root: Node3D
const SPRITE_PIXEL := 1.0 / 16.0


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.0
	shape.shape = capsule
	shape.position.y = 0.5
	add_child(shape)

	_visual_root = Node3D.new()
	_visual_root.name = "Visual"
	add_child(_visual_root)

	var shadow := Sprite3D.new()
	shadow.name = "Shadow"
	shadow.texture = load("res://assets/textures/shadow.png")
	shadow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	shadow.pixel_size = SPRITE_PIXEL
	shadow.axis = Vector3.AXIS_Y
	shadow.position.y = 0.02
	shadow.shaded = false
	shadow.alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED
	_visual_root.add_child(shadow)

	sprite = AnimatedSprite3D.new()
	sprite.name = "Sprite"
	sprite.sprite_frames = CharacterFrames.load_frames(character)
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = SPRITE_PIXEL
	sprite.shaded = false
	sprite.animation_finished.connect(_on_animation_finished)
	_visual_root.add_child(sprite)
	_apply_billboard_scale()
	play_anim("idle")

	_shield_sprite = Sprite3D.new()
	_shield_sprite.texture = load("res://assets/sprites/effects/shield.png")
	_shield_sprite.hframes = 4
	_shield_sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_shield_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_shield_sprite.pixel_size = SPRITE_PIXEL * 1.2
	_shield_sprite.shaded = false
	_shield_sprite.position.y = 0.9
	_shield_sprite.visible = false
	_visual_root.add_child(_shield_sprite)

	add_to_group("player")
	Entities.register(self)
	hp = max_hp
	mana = max_mana
	caster = SpellCaster.new()
	caster.name = "SpellCaster"
	caster.player = self
	add_child(caster)


func _apply_billboard_scale() -> void:
	var sy := camera.billboard_y_scale() if camera else PixelCamera.default_billboard_scale()
	sprite.scale = Vector3(1.0, sy, 1.0)
	# nohy postavy (2 px nad spodkem 32px snímku) stojí na zemi
	sprite.position.y = 14.0 * SPRITE_PIXEL * sy


func set_camera(cam: PixelCamera) -> void:
	camera = cam
	if sprite:
		_apply_billboard_scale()


## Vstup jako vektor obrazovky (x doprava, y dolů) – lze nastavit i z testů.
func read_input() -> Vector2:
	return Input.get_vector("move_left", "move_right", "move_up", "move_down")


func _physics_process(delta: float) -> void:
	if is_dead:
		velocity = Vector3.ZERO
		return
	_tick_stats(delta)
	move_input = read_input() if _stun_time <= 0.0 else Vector2.ZERO
	var world_dir := screen_to_world(move_input)
	_dash_cd = maxf(0.0, _dash_cd - delta)
	if Input.is_action_just_pressed("dash") and _dash_cd <= 0.0 and world_dir.length() > 0.1:
		start_dash(world_dir)
	if _dash_left > 0.0:
		_dash_left -= delta
		velocity = _dash_dir * dash_speed
	else:
		velocity.x = world_dir.x * speed
		velocity.z = world_dir.z * speed
	velocity.y = 0.0 if is_on_floor() else velocity.y - 20.0 * delta
	move_and_slide()
	_update_facing(move_input)
	_update_animation()


func start_dash(world_dir: Vector3) -> void:
	_dash_dir = world_dir.normalized()
	_dash_left = dash_time
	_dash_cd = dash_cooldown


func is_dashing() -> bool:
	return _dash_left > 0.0


## Směr ze vstupu obrazovky do světa podle natočení kamery.
func screen_to_world(input: Vector2) -> Vector3:
	if input.length() < 0.01:
		return Vector3.ZERO
	var yaw := deg_to_rad(camera.yaw_degrees) if camera else 0.0
	var v := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, yaw)
	return v.limit_length(1.0)


func _update_facing(input: Vector2) -> void:
	if input.length() < 0.2:
		return
	if absf(input.x) > absf(input.y) * 0.9:
		facing = "side"
		facing_left = input.x < 0.0
	else:
		facing = "up" if input.y < 0.0 else "down"


func _update_animation() -> void:
	if _action_anim != "":
		return
	play_anim("walk" if move_input.length() > 0.1 else "idle")


func play_anim(anim: String) -> void:
	var anim_name := "%s_%s" % [anim, facing]
	sprite.flip_h = facing == "side" and facing_left
	if sprite.animation != anim_name or not sprite.is_playing():
		sprite.play(anim_name)


## Jednorázová animace (cast, hit, death).
func play_action(anim: String) -> void:
	_action_anim = anim
	sprite.flip_h = facing == "side" and facing_left
	sprite.play("%s_%s" % [anim, facing])


func die() -> void:
	is_dead = true
	play_action("death")
	died.emit()


func _on_animation_finished() -> void:
	if _action_anim == "death":
		return
	_action_anim = ""
	_update_animation()


func _process(_delta: float) -> void:
	_snap_visual()


## Vizuál přichycený k mřížce pixelů kamery – sprite se při pohybu nevlní.
func _snap_visual() -> void:
	if not camera or not camera.snap_enabled:
		_visual_root.position = Vector3.ZERO
		return
	var b := camera.global_transform.basis
	var snapped := camera.snap_to_texels(global_position, b)
	_visual_root.global_position = snapped


# ---------------------------------------------------------------- staty a akce kouzel

func _tick_stats(delta: float) -> void:
	_stun_time = maxf(0.0, _stun_time - delta)
	_invuln = maxf(0.0, _invuln - delta)
	var before := int(mana)
	mana = minf(float(max_mana), mana + mana_regen * delta)
	if _shield_time > 0.0:
		_shield_time -= delta
		_shield_sprite.frame = int(Time.get_ticks_msec() / 120) % 4
		if _shield_time <= 0.0:
			shield_points = 0
			_shield_sprite.visible = false
	if int(mana) != before:
		stats_changed.emit()


## Jednotkový vektor směru pohledu ve světě (x, z).
func facing_vector() -> Vector3:
	var v := Vector2.ZERO
	match facing:
		"down": v = Vector2(0, 1)
		"up": v = Vector2(0, -1)
		"side": v = Vector2(-1 if facing_left else 1, 0)
	return screen_to_world(v)


func stun(seconds: float) -> void:
	_stun_time = maxf(_stun_time, seconds)


func heal(amount: int) -> void:
	hp = mini(max_hp, hp + amount)
	stats_changed.emit()


func add_shield(strength: int, seconds: float) -> void:
	shield_points = maxi(shield_points, strength)
	_shield_time = maxf(_shield_time, seconds)
	_shield_sprite.visible = shield_points > 0
	stats_changed.emit()


## Zásah hráče. element = pořadí enumu Element. Vrací skutečně utržené poškození.
func take_damage(amount: int, element: int, source: Node) -> int:
	if is_dead or _invuln > 0.0:
		return 0
	var dmg := amount
	if has_node("/root/Equipment"):
		dmg = get_node("/root/Equipment").filter_incoming_damage(self, dmg, element, source)
	if shield_points > 0:
		var absorbed := mini(shield_points, dmg)
		shield_points -= absorbed
		dmg -= absorbed
		if shield_points <= 0:
			_shield_sprite.visible = false
	hp = maxi(0, hp - dmg)
	_invuln = 0.25
	stats_changed.emit()
	if hp <= 0:
		die()
	elif dmg > 0:
		play_action("hit")
	return dmg


## Provede akci z časové osy kouzla (volá ActionQueue).
func perform_action(a: Dictionary) -> void:
	if is_dead:
		return
	match a.type:
		"shoot":
			var dir2: Vector2 = a.args[1]
			Projectile.spawn(get_parent(), self, global_position + Vector3(0, 0.5, 0),
				Vector3(dir2.x, 0, dir2.y), int(a.args[2]), int(a.args[0]), "player")
		"heal":
			heal(int(a.args[0]))
		"shield":
			add_shield(int(a.args[0]), float(a.args[1]))
		"dash":
			var d: Vector2 = a.args[0]
			if d.length() > 0.01:
				start_dash(Vector3(d.x, 0, d.y))
