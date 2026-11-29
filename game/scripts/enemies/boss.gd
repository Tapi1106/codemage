class_name Boss
extends CharacterBody3D
## Boss: imunní vůči běžným kouzlům (Typový štít), zranitelný jen vlastními hacknutými kouzly.
## Fáze podle HP určují, která kouzla sesílá a jak rychle.

signal defeated(boss: Boss)
signal health_changed(hp: int, max_hp: int)
signal announce(text: String, kind: String)

@export var boss_id := "type_guardian"
@export var display_name := "Strážce Typů"
@export var sprite_name := "type_guardian"
@export var max_hp := 240
## fáze: [hranice HP v %, seznam kouzel, interval sesílání]
@export var phases: Array = [
	[1.00, ["r1_int_strike"], 4.2],
	[0.66, ["r1_int_strike", "r1_divide"], 3.8],
	[0.33, ["r1_int_strike", "r1_divide", "r1_self_heal"], 3.3],
]

var hp := 240
var is_boss := true
var weakness := -1
var target: Node3D
var sprite: AnimatedSprite3D
var _cast_timer := 2.5
var _stun := 0.0
var _defs: Dictionary = {}
var _cast_index := 0
var _dead := false
var spell_log: Array = []     ## [{spell, outcome}] – statistika pro testy a výsledky


func _ready() -> void:
	hp = max_hp
	collision_layer = 4
	collision_mask = 1
	add_to_group("enemies")
	add_to_group("bosses")
	Entities.register(self)
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.9
	capsule.height = 2.4
	shape.shape = capsule
	shape.position.y = 1.2
	add_child(shape)
	var shadow := Sprite3D.new()
	shadow.texture = load("res://assets/textures/shadow.png")
	shadow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	shadow.pixel_size = 1.0 / 16.0 * 3.0
	shadow.axis = Vector3.AXIS_Y
	shadow.position.y = 0.02
	shadow.shaded = false
	add_child(shadow)
	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = Enemy._load_frames(sprite_name)
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = 1.0 / 16.0
	sprite.shaded = false
	var sy := PixelCamera.default_billboard_scale()
	sprite.scale = Vector3(1, sy, 1)
	sprite.position.y = (32.0 - 3.0) / 16.0 * sy
	sprite.animation_finished.connect(_on_anim_finished)
	add_child(sprite)
	sprite.play("idle_down")
	for phase in phases:
		for id in phase[1]:
			if not _defs.has(id):
				_defs[id] = BossSpellDef.load_def(id)


func is_alive() -> bool:
	return not _dead


func current_phase() -> Array:
	var ratio := float(hp) / float(max_hp)
	var chosen: Array = phases[0]
	for p in phases:
		if ratio <= float(p[0]) + 0.0001:
			chosen = p
	return chosen


func _physics_process(delta: float) -> void:
	if _dead:
		return
	if target == null:
		target = get_tree().get_first_node_in_group("player")
	if _stun > 0.0:
		_stun -= delta
		sprite.modulate = Color(0.6, 0.6, 1.0)
		return
	sprite.modulate = Color.WHITE
	_cast_timer -= delta
	if _cast_timer <= 0.0 and target and not target.is_dead:
		var phase := current_phase()
		_cast_timer = float(phase[2])
		var list: Array = phase[1]
		cast_spell(list[_cast_index % list.size()])
		_cast_index += 1


func cast_spell(spell_id: String) -> BossProjectile:
	var p := BossProjectile.new()
	p.setup(_defs[spell_id], self, target)
	get_parent().add_child(p)
	p.global_position = global_position + Vector3(0, 1.6, 0)
	p.resolved.connect(_on_projectile_resolved)
	sprite.play("attack_down")
	announce.emit("%s sesílá „%s“ – stiskni F a hackni ho!" % [display_name, _defs[spell_id].display_name()], "warning")
	return p


func _on_projectile_resolved(p: BossProjectile, outcome: String) -> void:
	spell_log.append({"spell": p.def.id, "outcome": outcome, "hacked": p.hacked})
	match outcome:
		"miss": announce.emit("Kouzlo minulo!", "info")
		"reflected": announce.emit("Odraženo! Strážce zasažen vlastní magií.", "print")
		"bonus": announce.emit(str(p.def.meta.bonus.text), "print")


## Běžná kouzla hráče bossovi neublíží – Typový štít.
func take_hit(_amount: int, _element: int, _source: Node) -> int:
	if _dead:
		return 0
	sprite.play("hit_down")
	announce.emit("Typový štít pohltil kouzlo. Porazíš ho jen jeho vlastní magií – hackuj!", "info")
	return 0


## Zásah vlastním (hacknutým) kouzlem. Typový štít tlumí přehnané hodnoty.
func receive_spell(damage: int, _element: int, def: BossSpellDef, was_hacked: bool) -> void:
	if _dead:
		return
	if damage < 0:
		hp = mini(max_hp, hp - damage)
	else:
		var cap := 60 if was_hacked else 0
		var dealt := mini(damage, cap)
		hp = maxi(0, hp - dealt)
		sprite.play("hit_down")
	health_changed.emit(hp, max_hp)
	if hp <= 0:
		_die()


## Hráč v kouzle způsobil chybu za běhu (např. dělení nulou) – kouzlo zkolabuje a zraní bosse.
func on_spell_crashed(r: Dictionary) -> void:
	if _dead:
		return
	_stun = 2.5
	hp = maxi(0, hp - 30)
	health_changed.emit(hp, max_hp)
	announce.emit("Kouzlo zkolabovalo (%s)! Strážce je omráčený." % r.get("message", "chyba"), "print")
	if hp <= 0:
		_die()


func _die() -> void:
	_dead = true
	remove_from_group("enemies")
	collision_layer = 0
	for p in get_tree().get_nodes_in_group("hackable"):
		p.queue_free()
	sprite.play("death_down")
	announce.emit("%s poražen!" % display_name, "print")
	defeated.emit(self)


func _on_anim_finished() -> void:
	if not _dead:
		sprite.play("idle_down")
