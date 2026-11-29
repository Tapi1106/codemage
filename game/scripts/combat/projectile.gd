class_name Projectile
extends Area3D
## Střela kouzla. Element určuje barvu (sprite) a bonus proti slabině nepřítele.

const SPEED := 9.0
const LIFETIME := 1.6
const ELEMENT_NAMES := ["neutral", "fire", "water", "lightning", "earth", "heal", "hack"]

var direction := Vector3.FORWARD
var damage := 8
var element := 0
var team := "player"           ## player | enemy
var source: Node
var _life := LIFETIME

static var _frames: SpriteFrames


static func spawn(parent: Node, p_source: Node, pos: Vector3, dir: Vector3, p_damage: int, p_element: int, p_team: String) -> Projectile:
	var p := Projectile.new()
	p.source = p_source
	p.direction = dir.normalized() if dir.length() > 0.001 else Vector3.FORWARD
	p.damage = p_damage
	p.element = clampi(p_element, 0, 6)
	p.team = p_team
	parent.add_child(p)
	p.global_position = pos
	return p


static func frames() -> SpriteFrames:
	if _frames:
		return _frames
	_frames = SpriteFrames.new()
	_frames.remove_animation("default")
	var tex: Texture2D = load("res://assets/sprites/effects/projectiles.png")
	for row in ELEMENT_NAMES.size():
		var n: String = ELEMENT_NAMES[row]
		_frames.add_animation(n)
		_frames.set_animation_speed(n, 12.0)
		for i in 4:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(i * 8, row * 8, 8, 8)
			_frames.add_frame(n, at)
	return _frames


func _ready() -> void:
	collision_layer = 8
	collision_mask = 1 | (4 if team == "player" else 2)
	monitoring = true
	var shape := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.22
	shape.shape = sphere
	add_child(shape)
	var sprite := AnimatedSprite3D.new()
	sprite.sprite_frames = frames()
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = Visual.SPRITE_PIXEL * 2.0
	sprite.shaded = false
	sprite.play(ELEMENT_NAMES[element])
	add_child(sprite)
	add_child(Fx.trail(element))
	add_child(Fx.glow(element))
	body_entered.connect(_on_body_entered)
	Audio.play_sfx("fire", -6.0, 0.9 + 0.05 * element)


func _physics_process(delta: float) -> void:
	global_position += direction * SPEED * delta
	_life -= delta
	if _life <= 0.0:
		queue_free()


func _on_body_entered(body: Node) -> void:
	if body == source:
		return
	Fx.burst(get_parent(), global_position, element)
	if team == "player" and body.is_in_group("enemies"):
		if body.is_alive():
			body.take_hit(damage, element, source)
			queue_free()
	elif team == "enemy" and body.is_in_group("player"):
		body.take_damage(damage, element, source)
		queue_free()
	elif body is GridMap or body is StaticBody3D:
		queue_free()
