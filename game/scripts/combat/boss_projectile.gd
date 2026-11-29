class_name BossProjectile
extends Area3D
## Kouzlo bosse letící na cíl. Je hackovatelné: hráč ho může zpomalit (F) a přepsat jeho kód.
## Výsledek (Spell) se vyhodnotí z kódu – původního nebo hacknutého – a určí, co se stane.

signal resolved(projectile: BossProjectile, outcome: String)

var def: BossSpellDef
var boss: Node3D
var player: Node3D
var code := ""                 ## aktuální kód (po hacku upravený)
var hacked := false
var spell: Dictionary = {}     ## vyhodnocený Spell {hit, damage, element, target}
var speed := 3.0
var _target_node: Node3D
var _returning := false
var _missed := false
var _life := 8.0
var _charge := 0.0             ## kouzla na sebe (self_cast) se „nabíjejí“ u bosse
var sprite: AnimatedSprite3D
var aura: Sprite3D


func setup(p_def: BossSpellDef, p_boss: Node3D, p_player: Node3D) -> void:
	def = p_def
	boss = p_boss
	player = p_player
	code = def.source
	speed = float(def.meta.projectile.get("speed", 3.0))
	if def.meta.projectile.get("self_cast", false):
		_charge = 3.0


func _ready() -> void:
	collision_layer = 0
	collision_mask = 0
	var element := int(def.meta.projectile.get("element", 0))
	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = Projectile.frames()
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.pixel_size = Visual.SPRITE_PIXEL * 2.5 * float(def.meta.projectile.get("scale", 1.5))
	sprite.shaded = false
	sprite.play(Projectile.ELEMENT_NAMES[element])
	add_child(sprite)
	aura = Sprite3D.new()
	aura.texture = load("res://assets/sprites/effects/hack_aura.png")
	aura.hframes = 4
	aura.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	aura.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	aura.pixel_size = Visual.SPRITE_PIXEL * 2.0
	aura.shaded = false
	add_child(aura)
	add_child(Fx.trail(6))
	add_child(Fx.glow(element, 2.0, 4.0))
	add_to_group("hackable")
	_evaluate()


## Vyhodnotí aktuální kód. Chyba za běhu = kouzlo zkolabuje (hráč tím bosse omráčí).
func _evaluate() -> Dictionary:
	var host := func(fn: String, args: Array) -> Variant:
		var n := Entities.get_entity(int(args[0])) if args.size() > 0 and fn.begins_with("Target.") else null
		match fn:
			"Target.pos": return SpellHost.to_vec2(n.global_position) if n else Vector2.ZERO
			"Target.hp": return n.hp if n else 0
			"Target.isBoss": return n != null and n.get("is_boss") == true
			"print": return null
		return null
	var r := def.evaluate(code, Entities.id_of(player), Entities.id_of(boss), host)
	if r.ok:
		spell = r.spell
	return r


func is_hackable() -> bool:
	return not hacked and not _returning and not _missed and is_inside_tree()


func target_node() -> Node3D:
	var id := int(spell.get("target", 0))
	var n := Entities.get_entity(id)
	return n as Node3D


## Použije hacknutý kód. Vrací výsledek pro UI.
func apply_hack(new_code: String) -> Dictionary:
	hacked = true
	remove_from_group("hackable")
	aura.modulate = Color("#9bd45c")
	var old_code := code
	code = new_code
	var r := _evaluate()
	if not r.ok:
		if r.error_kind == "compile":
			code = old_code
			_evaluate()
			return {"outcome": "compile_error", "message": r.message}
		# běhová chyba v kouzle bosse – kouzlo zkolabuje
		_crash(r)
		return {"outcome": "crash", "message": r.message}
	return {"outcome": "applied", "spell": spell}


func _crash(r: Dictionary) -> void:
	if boss and boss.has_method("on_spell_crashed"):
		boss.on_spell_crashed(r)
	resolved.emit(self, "crash")
	queue_free()


func _physics_process(delta: float) -> void:
	_life -= delta
	if _life <= 0.0:
		queue_free()
		return
	aura.frame = int(Time.get_ticks_msec() / 90) % 4
	if _charge > 0.0:
		_charge -= delta
		global_position = boss.global_position + Vector3(0, 2.2 + sin(Time.get_ticks_msec() / 200.0) * 0.1, 0)
		if _charge <= 0.0:
			_land(target_node())
		return
	if _missed:
		global_position += Vector3.UP * delta * 2.0
		sprite.modulate.a = maxf(0.0, sprite.modulate.a - delta * 2.0)
		if sprite.modulate.a <= 0.0:
			queue_free()
		return
	_target_node = target_node()
	if _target_node == null or not is_instance_valid(_target_node):
		queue_free()
		return
	if _target_node == boss and not _returning:
		_returning = true
		speed *= 1.6
	var goal := _target_node.global_position + Vector3(0, 0.6 if _target_node == player else 1.4, 0)
	var to := goal - global_position
	if to.length() < 0.45:
		_land(_target_node)
		return
	global_position += to.normalized() * speed * delta


func _land(node: Node3D) -> void:
	if not bool(spell.get("hit", true)):
		_missed = true
		remove_from_group("hackable")
		resolved.emit(self, "miss")
		return
	var dmg := int(spell.get("damage", 0))
	var element := int(spell.get("element", 0))
	var outcome := "hit"
	if node == null:
		queue_free()
		return
	Fx.burst(get_parent(), global_position, int(spell.get("element", 0)), 30)
	if node == boss:
		outcome = "reflected" if dmg > 0 else "boss_healed"
		boss.receive_spell(dmg, element, def, hacked)
	elif node.has_method("take_damage"):
		if dmg >= 0:
			node.take_damage(dmg, element, boss)
		else:
			node.heal(mini(-dmg, 30))
			outcome = "player_healed"
	if hacked and def.meta.has("bonus") and dmg == 0 and def.meta.bonus.when == "zero_damage":
		outcome = "bonus"
		if node == player:
			player.mana = minf(player.max_mana, player.mana + float(def.meta.bonus.get("mana", 0)))
	resolved.emit(self, outcome)
	queue_free()
