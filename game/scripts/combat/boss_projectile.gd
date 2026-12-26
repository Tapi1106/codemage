class_name BossProjectile
extends Area3D
## Kouzlo bosse nebo střela monstra (D-275) letící na cíl. Je hackovatelné: hráč ho může zpomalit (F) a přepsat jeho kód.
## Rozbité kouzlo (chyba za běhu, poškození ≤ 0 nebo hit == false) se rozpadne a bosse omráčí.

signal resolved(projectile: BossProjectile, outcome: String)

var def: BossSpellDef
var boss: Node3D
var player: Node3D
var code := ""                 ## aktuální kód (po hacku upravený)
var hacked := false
var leaves_zone := false     ## jen středová střela monstra z divočiny
var mix := -1
var spell: Dictionary = {}     ## vyhodnocený Spell {hit, damage, element, target}
var speed := 3.0
var _target_node: Node3D
var practice := false
var _returning := false
var _missed := false
var _life := 8.0
var _harmless := false         ## hacknuté na sílu 0 nebo mimo cíl: doletí, ale nic neudělá
var _power := 0                ## síla neupraveného kouzla
var _charge := 0.0
var _windup := 0.0
var _charge_ring: MeshInstance3D
var _beam_ring: MeshInstance3D
var _direction := Vector3.ZERO
var sprite: AnimatedSprite3D
var aura: Sprite3D
var _aim: MeshInstance3D


func setup(p_def: BossSpellDef, p_boss: Node3D, p_player: Node3D) -> void:
	def = p_def
	boss = p_boss
	player = p_player
	code = def.source
	speed = float(def.meta.projectile.get("speed", 3.0))
	_windup = float(def.meta.projectile.get("charge_seconds", 0.0))
	_charge = 3.0 if def.meta.projectile.get("self_cast", false) else _windup


func _ready() -> void:
	collision_layer = 0
	collision_mask = 0
	var element := Fx.vis(int(def.meta.projectile.get("element", 0)))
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
	_aim = _build_aim()
	if Settings.graphics_quality != Settings.Graphics.PERFORMANCE:
		add_child(Fx.trail(6))
		add_child(Fx.glow(element, 2.0, 4.0))
	add_to_group("hackable")
	_evaluate()
	_power = maxi(1, int(spell.get("damage", 0)))
	if _windup > 0.0:
		_charge_ring = _make_ring(Color("#ff8b38"))
		_beam_ring = _make_ring(Color("#ffcf67"))


## Střela monstra má jeho vlastní tvar, záře hacknutelnosti zůstává (D-281).
func wear(shape: String) -> void:
	var look := MonsterShot.dress(self, shape, int(spell.get("element", 0)), 1.25)
	if look:
		sprite.queue_free()
		sprite = look as AnimatedSprite3D


func _build_aim() -> MeshInstance3D:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p in [Vector3(-0.09, 0, 0), Vector3(0.09, 0, 0), Vector3(0.09, 0, -0.75),
			Vector3(-0.09, 0, 0), Vector3(0.09, 0, -0.75), Vector3(-0.09, 0, -0.75),
			Vector3(-0.24, 0, -0.75), Vector3(0.24, 0, -0.75), Vector3(0, 0, -1.0)]:
		mesh.add_vertex(p)
	var node := MeshInstance3D.new()
	node.name = "AttackDirection"
	node.mesh = mesh.commit()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.albedo_color = Color("#ffc276")
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


func _refresh_combat_signs() -> void:
	var hackable := is_within_hack_range(player)
	aura.visible = hackable
	aura.modulate = Color("#96fbff")
	var toward := _direction if not _returning and not bool(def.meta.projectile.get("homing", true)) and _direction.length_squared() > 0.01 else Vector3.ZERO
	var goal := target_node()
	if toward == Vector3.ZERO and is_instance_valid(goal):
		toward = goal.global_position - global_position
	toward.y = 0.0
	_aim.visible = (goal == player or goal == boss) and not _missed and not is_charging() and toward.length_squared() > 0.04
	if _aim.visible:
		_aim.global_position = Vector3(global_position.x, _ground() + 0.07, global_position.z)
		_aim.rotation.y = atan2(-toward.x, -toward.z)
		_aim.scale.z = clampf(toward.length(), 1.35, 3.0)
		(_aim.material_override as StandardMaterial3D).albedo_color = Color("#aef9a0") if _returning else (Color("#8deeff") if hackable else Color("#ffc276"))


## Výška země pod hráčem: aréna je v nule, krajina ne.
func _ground() -> float:
	return player.global_position.y - (player.jump_height() if player is Player else 0.0) if is_instance_valid(player) else 0.0


func is_charging() -> bool:
	return _windup > 0.0 and _charge > 0.0


func _make_ring(color: Color) -> MeshInstance3D:
	var ring := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.inner_radius = 0.89
	mesh.outer_radius = 1.0
	mesh.rings = 24
	mesh.ring_segments = 8
	ring.mesh = mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	ring.material_override = material
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ring)
	return ring


## Vyhodnotí aktuální kód. Chyba za běhu = kouzlo zkolabuje (hráč tím bosse omráčí).
func _evaluate() -> Dictionary:
	var host := func(fn: String, args: Array) -> Variant:
		if fn == "level":
			return GameState.level
		var n := Entities.get_entity(int(args[0])) if args.size() > 0 and fn.begins_with("Target.") else null
		match fn:
			"Target.pos": return SpellHost.to_vec2(n.global_position) if n else Vector2.ZERO
			"Target.hp": return n.hp if n else 0
			"Target.isBoss": return n != null and n.get("is_boss") == true
			"print": return null
		return null
	var r := def.evaluate(code, Entities.id_of(player), host, Entities.id_of(boss))
	if r.ok:
		spell = r.spell
	return r


func is_hackable() -> bool:
	return not hacked and not _returning and not _missed and is_inside_tree()


func is_within_hack_range(observer: Node3D) -> bool:
	return is_instance_valid(observer) and is_hackable() and global_position.distance_to(observer.global_position) < float(def.meta.projectile.get("hack_range", HackSystem.RANGE))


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
		if r.error_kind in BACKFIRE:
			code = old_code
			_evaluate()
			return _backfire(str(r.message))
		# běhová chyba (přetečení, dělení nulou…) – kouzlo se rozbije
		_break(r.message)
		return {"outcome": "broken", "reason": r.error_kind, "message": r.message}
	var why := broken_reason(spell)
	if why != "":
		_defuse(why)
		return {"outcome": "broken", "reason": why, "message": why}
	if target_node() == boss:
		aura.modulate = Color("#7ad3f5")
		return {"outcome": "reflected", "spell": spell}
	return {"outcome": "applied", "spell": spell}


## Hack, který nejde přeložit nebo nevrátí kouzlo, vybuchne hráči v rukou plnou silou (D-276).
## Chyba za běhu (přetečení, dělení nulou, nekonečný cyklus) je naopak poctivý způsob, jak kouzlo zničit.
const BACKFIRE := ["compile", "invalid"]

func _backfire(why: String) -> Dictionary:
	var hurt := 0
	if is_instance_valid(player):
		SpellEffects.explosion(get_parent(), player.global_position + Vector3(0, 0.9, 0), int(spell.get("element", 0)), 1.5)
		SpellEffects.shake(self, 0.3, 0.35)
		if player is Player and not practice and not bool(def.meta.get("freeze", false)):
			hurt = player.take_damage(maxi(1, int(spell.get("damage", 0))), int(spell.get("element", 0)), boss)
	var cs := Loc.language == "cs"
	resolved.emit(self, "backfired")
	queue_free()
	return {"outcome": "failed", "reason": "backfired", "damage": hurt, "message":
		("Hackování selhalo! Kouzlo vybuchlo a ubralo ti %d životů. (%s)" if cs else "The hack failed! The spell exploded and took %d health. (%s)") % [hurt, why]}


## Je kouzlo „rozbité“? Vrací důvod nebo "".
static func broken_reason(s: Dictionary) -> String:
	if not bool(s.get("hit", true)):
		return "kouzlo mine"
	if int(s.get("damage", 0)) <= 0:
		return "poškození %d" % int(s.get("damage", 0))
	return ""


## Kód se za běhu zhroutil (přetečení, dělení nulou): kouzlo se rozletí ve vzduchu.
func _break(reason: String) -> void:
	if boss and boss.has_method("on_spell_broken"):
		boss.on_spell_broken(reason)
	SpellEffects.explosion(get_parent(), global_position, int(spell.get("element", 0)))
	resolved.emit(self, "broken")
	queue_free()


## Kód dává smysl, jen má sílu 0 nebo nemíří do cíle: kouzlo letí dál, ale neublíží.
func _defuse(reason: String) -> void:
	_harmless = true
	if boss and boss.has_method("on_spell_broken"):
		boss.on_spell_broken(reason)
	if is_charging():
		_charge = 0.0
		_charge_ring.hide()
		_beam_ring.hide()
		sprite.scale = Vector3.ONE
	sprite.modulate = Color(0.75, 0.75, 0.8, 0.55)
	aura.hide()
	resolved.emit(self, "broken")


func _physics_process(delta: float) -> void:
	_life -= delta
	if _life <= 0.0 or not is_instance_valid(boss):      # padlé monstrum bere svou střelu s sebou
		if is_instance_valid(boss) and not _missed:
			_leave_zone(global_position)
		queue_free()
		return
	aura.frame = int(Time.get_ticks_msec() / 90) % 4
	_refresh_combat_signs()
	if _charge > 0.0:
		_charge -= delta
		global_position = boss.global_position + Vector3(0, 2.2 + sin(Time.get_ticks_msec() / 200.0) * 0.1, 0)
		if _windup > 0.0:
			_animate_windup()
			if _charge <= 0.0:
				_charge_ring.hide()
				_beam_ring.hide()
				sprite.scale = Vector3.ONE
				if boss and is_instance_valid(boss) and boss.has_method("on_charge_released"):
					boss.on_charge_released(self)
				Fx.burst(get_parent(), global_position, Fx.vis(int(spell.get("element", 0))), 42)
		elif _charge <= 0.0:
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
		Audio.play_sfx("bell", -5.0, 1.35)
		Fx.burst(get_parent(), global_position, Fx.vis(int(spell.get("element", 0))), 14, Color("#aef9a0"))
		_refresh_combat_signs()
	var goal := _target_node.global_position + Vector3(0, 0.6 if _target_node == player else 1.4, 0)
	if _target_node == player:
		goal.y = _ground() + 0.6     # D-164: kouzlo letí nízko nad zemí – skokem ho přeskočíš
	if _returning and _windup > 0.0 and boss is Boss:
		goal = boss.reflected_charge_goal()
	if not def.meta.projectile.get("homing", true) and not _returning:
		_fly_straight(delta, goal)
		return
	var to := goal - global_position
	if to.length() < 0.45:
		if _jumped_over(_target_node):
			return
		_land(_target_node)
		return
	global_position += to.normalized() * speed * delta


func _animate_windup() -> void:
	var progress := clampf(1.0 - _charge / _windup, 0.0, 1.0)
	var pulse := 1.0 + 0.08 * sin(progress * TAU * 7.0)
	_charge_ring.position.y = boss.global_position.y + 0.045 - global_position.y
	_charge_ring.scale = Vector3.ONE * lerpf(3.3, 0.9, progress) * pulse
	_beam_ring.rotation = Vector3(progress * TAU, progress * TAU * 2.0, PI * 0.3)
	_beam_ring.scale = Vector3.ONE * lerpf(0.65, 1.25, progress)
	sprite.scale = Vector3.ONE * lerpf(0.65, 1.6, progress) * pulse


func _leave_zone(pos: Vector3) -> void:
	if leaves_zone and not (hacked or _harmless or _returning or practice):
		MonsterMagic.spawn(get_parent(), pos, int(spell.element), mix, int(spell.damage), boss)


func _fly_straight(delta: float, goal: Vector3) -> void:
	if _direction == Vector3.ZERO:
		_direction = (goal - global_position).normalized()
	var next := global_position + _direction * speed * delta
	var collision := get_world_3d().direct_space_state.intersect_ray(
		PhysicsRayQueryParameters3D.create(global_position, next, 1))
	if not collision.is_empty():
		_leave_zone(collision.position)
		Fx.burst(get_parent(), collision.position, Fx.vis(int(spell.get("element", 0))), 12)
		if not _harmless:
			resolved.emit(self, "miss")
		queue_free()
		return
	if Geometry3D.get_closest_point_to_segment(goal, global_position, next).distance_to(goal) < 0.55:
		if _jumped_over(_target_node):
			return
		_land(_target_node)
		return
	global_position = next


## D-164: hráč je ve vzduchu dost vysoko → kouzlo proletí pod ním a mine.
func _jumped_over(node: Node3D) -> bool:
	if node != player or not node is Player or not node.is_jumping() or node.jump_height() < Player.JUMP_CLEAR:
		return false
	SpellEffects.float_text(get_parent(), node.global_position + Vector3(0, 1.6, 0), "Přeskočeno!" if Loc.language == "cs" else "Jumped!", Color("#9ef0ff"))
	_missed = true
	remove_from_group("hackable")
	if not _harmless:
		resolved.emit(self, "jumped")
	return true


func _land(node: Node3D) -> void:
	if _harmless:
		if bool(spell.get("hit", true)) and is_instance_valid(node):
			SpellEffects.float_text(get_parent(), node.global_position + Vector3(0, 1.6, 0), "0", Color("#c2c0d6"))
		Fx.burst(get_parent(), global_position, 0, 10)
		queue_free()
		return
	if not bool(spell.get("hit", true)):
		_missed = true
		remove_from_group("hackable")
		resolved.emit(self, "miss")
		return
	var dmg := int(spell.get("damage", 0))
	var element := int(spell.get("element", 0))
	var outcome := "hit"
	if practice and node == player:
		resolved.emit(self, "practice")
		queue_free()
		return
	if node == null:
		queue_free()
		return
	SpellEffects.explosion(get_parent(), global_position, element)
	if node == player and node is Player and _windup > 0.0 and node.is_dodging():
		# D-150: dobře načasovaný úskok – nabitý útok tě mine
		SpellEffects.float_text(get_parent(), node.global_position + Vector3(0, 2.0, 0), "Úskok!" if Loc.language == "cs" else "Dodged!", Color("#9ef0ff"))
		Audio.play_sfx("swing", 0.0, 1.3)
		resolved.emit(self, "dodged")
		queue_free()
		return
	if node == player and node is Player and node.can_take_damage():
		dmg = Equipment.filter_boss_spell(node, spell)
	if node == boss and boss.has_method("on_spell_reflected"):
		dmg = mini(dmg, _power * 2)      # upravit jde cokoliv, ale zesílit kouzlo na jednu ránu ne
		outcome = "reflected"
		if hacked and is_instance_valid(player) and player is Player:
			Equipment.on_spell_reflected(player)
		if _windup > 0.0 and boss is Boss:
			boss.on_charge_reflected(maxi(0, dmg), element)
		else:
			boss.on_spell_reflected(maxi(0, dmg), element)
	elif node != boss and node.has_method("take_damage"):
		if node == player:
			_leave_zone(global_position)
		if not Enemy.protected_by_town(boss, node):
			node.take_damage(maxi(0, dmg), element, boss)
	resolved.emit(self, outcome)
	queue_free()
