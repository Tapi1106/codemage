class_name SpellHost
extends RefCounted
## Herní API pro kouzla. Kouzlo se spustí celé najednou nad „snímkem“ světa:
## dotazy (hp, pozice, nearestEnemy) odpovídají okamžitě, akce (shoot, heal, ...) se
## zapisují na časovou osu podle wait() a hra je pak přehraje v reálném čase.
##
## Souřadnice: Vec2(x, y) v C++ = světové (x, z).

const PHANTOM_ID := 999999     ## „fantomový“ nepřítel pro suchý běh v editoru
const MAX_ACTIONS := 64

var caster: Node3D             ## hráč (Mage)
var power_limit: int
var requested_power := 0
var power_was_limited := false
var actions: Array = []        ## [{t, type, args}]
var output: Array[String] = []
var time := 0.0
var familiar: Node3D
var practice: Dictionary = {}
var aimed_at: Array[String] = []
var accepts_guard_recovery := false
var guard_recovery := 0
var dry := false               ## suchý běh (odhad typu/many v editoru) – bez živého světa


func _init(p_caster: Node3D) -> void:
	caster = p_caster
	power_limit = GameState.wand_power_limit()


static func to_vec2(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


static func to_world(v: Vector2) -> Vector3:
	return Vector3(v.x, 0.0, v.y)


func _record(type: String, args: Array) -> Variant:
	if actions.size() >= MAX_ACTIONS:
		return {"_error": "příliš mnoho akcí v jednom kouzle (max. %d)" % MAX_ACTIONS}
	actions.append({"t": time, "type": type, "args": args})
	return null


## Mana za akce bez kroků (vybavení); kouzla používají SpellRules.mana_cost včetně kroků.
func action_cost() -> int:
	return SpellRules.mana_cost(actions, 0)


func timeline_length() -> float:
	return time


func _limit_shot_power(requested: int) -> int:
	requested_power = maxi(requested_power, requested)
	power_was_limited = requested_power > power_limit
	return clampi(requested, 0, power_limit)


func power_limit_message() -> String:
	return ("Hůlka unese sílu střely nejvýše %d, kouzlo požaduje %d." if Loc.language == "cs"
		else "Your wand allows shot power up to %d. This spell requests %d.") % [power_limit, requested_power]


func call_api(fn: String, args: Array) -> Variant:
	match fn:
		"print":
			output.append(str(args[0]))
			return null
		"wait":
			if is_instance_valid(familiar):
				return {"_error": "update() se volá pravidelně. Čas mezi voláními neřiď přes wait()."}
			var s: float = args[0]
			if s < 0.0:
				return {"_error": "wait() nemůže čekat záporný čas"}
			time += s
			if time > float(Balance.spells.max_duration):
				return {"_error": "kouzlo je příliš dlouhé (max. %s s)" % str(Balance.spells.max_duration)}
			return null
		"World.summon":
			return _record("summon", [])
		"Familiar.pos":
			if is_instance_valid(familiar):
				return to_vec2(familiar.global_position)
			return to_vec2(caster.global_position) if is_instance_valid(caster) else Vector2.ZERO
		"Familiar.shoot":
			if not dry and not is_instance_valid(familiar):
				return {"_error": "Pomocník může střílet až ve svém update()."}
			var dir: Vector2 = args[1]
			if dir.is_zero_approx():
				dir = Vector2(0, 1)
			return _record("familiar_shoot", [int(args[0]), dir.normalized(), _limit_shot_power(int(args[2]))])
		# --- Mage
		"Mage.shoot":
			var power := _limit_shot_power(int(args[3]))
			var dir: Vector2 = args[2]
			var facing := to_vec2(caster.facing_vector()) if is_instance_valid(caster) else Vector2(0, 1)
			dir = facing if dir.length() < 0.001 else dir.normalized()
			var reach := Projectile.programmed_range(float(args[4])) if args.size() > 4 else -1.0
			var aim := Vector3(dir.x, 0.0, dir.y)
			var from_eye := false
			if not dry and caster is Player:
				if dir.is_equal_approx(facing):
					aim = caster.spell_aim_direction(reach if reach > 0 else Projectile.SPEED * Projectile.LIFETIME)
					from_eye = is_instance_valid(caster.camera) and caster.camera.first_person
				elif is_instance_valid(caster.camera) and not caster.camera.first_person:
					aim = caster.terrain_spell_direction(aim)
			return _record("shoot", [int(args[1]), dir, power, reach, aim, from_eye])
		"Mage.heal":
			return _record("heal", [clampi(int(args[1]), 0, 100)])
		"Mage.shield":
			return _record("shield", [clampi(int(args[1]), 0, 100), clampf(args[2], 0.0, 5.0)])
		"Mage.dash":
			return _record("dash", [args[1]])
		"level": return GameState.level
		"Mage.hp": return caster.hp if is_instance_valid(caster) else 100
		"Mage.maxHp": return caster.max_hp if is_instance_valid(caster) else 100
		"Mage.recoverMana":
			if not accepts_guard_recovery:
				var event_name := "Event.SHIELD_BLOCK" if GameState.coding_language == "python" else "Event::ShieldBlock"
				return {"_error": ("Mana se takto vrací jen z prstenu při %s." if Loc.language == "cs"
					else "Only a ring can recover mana this way, during %s.") % event_name}
			guard_recovery = clampi(guard_recovery + clampi(int(args[1]), 0, 4), 0, 4)
			return null
		"Mage.mana": return int(practice.mana) if not practice.is_empty() else (int(caster.mana) if is_instance_valid(caster) else 100)
		"Mage.maxMana": return caster.max_mana if is_instance_valid(caster) else 100
		"Mage.pos": return to_vec2(caster.global_position) if is_instance_valid(caster) else Vector2.ZERO
		"Mage.facing": return to_vec2(caster.facing_vector()) if is_instance_valid(caster) else Vector2(0, 1)
		# --- World
		"World.nearestEnemy":
			if dry:
				return PHANTOM_ID
			var e := _nearest_enemy()
			_note_aim(e)
			return Entities.id_of(e) if e else 0
		"World.enemies":
			if dry:
				return [PHANTOM_ID, PHANTOM_ID - 1] if practice.get("second", false) else [PHANTOM_ID]
			return _enemies_by_distance().map(func(e): return Entities.id_of(e))
		"World.time":
			return float(Time.get_ticks_msec()) / 1000.0
	# --- Enemy / Target
	if fn.begins_with("Enemy.") and (int(args[0]) == PHANTOM_ID or
			(practice.get("second", false) and int(args[0]) == PHANTOM_ID - 1)):
		var alternate := int(args[0]) != PHANTOM_ID
		match fn.get_slice(".", 1):
			"hp", "maxHp": return 12 if alternate else 30
			"pos":
				if not practice.is_empty():
					return Vector2(2, float(practice.distance) + 2.0) if alternate else Vector2(0, float(practice.distance))
				return to_vec2(caster.global_position) + Vector2(3, 0) if is_instance_valid(caster) else Vector2(3, 0)
			"weakness": return 1
			"isBoss": return false
	if fn.begins_with("Enemy.") or fn.begins_with("Target."):
		var node := Entities.get_entity(int(args[0]))
		if node == null:
			return {"_error": "nepřítel už neexistuje"}
		match fn.get_slice(".", 1):
			"hp": return node.hp
			"maxHp": return node.max_hp
			"pos":
				_note_aim(node)
				return to_vec2(node.global_position)
			"weakness": return node.weakness
			"isBoss": return node.is_boss
	return {"_error": "neznámá funkce herního API: " + fn}


func _note_aim(node: Node3D) -> void:
	if not is_instance_valid(node) or aimed_at.size() >= 6:
		return
	var title := str(node.name)
	if node is Enemy:
		title = str(node.config.get("name", title))
	elif node is Boss:
		title = node.display_name
	if title not in aimed_at:
		aimed_at.append(title)


func _enemies_by_distance() -> Array:
	var origin: Vector3 = familiar.global_position if is_instance_valid(familiar) else caster.global_position
	var list: Array = caster.get_tree().get_nodes_in_group("enemies").filter(
		func(e): return e.is_alive() and e.global_position.distance_to(origin) < 20.0)
	list.sort_custom(func(a, b):
		return a.global_position.distance_squared_to(origin) < b.global_position.distance_squared_to(origin))
	return list


func _nearest_enemy() -> Node3D:
	var list := _enemies_by_distance()
	return list[0] if not list.is_empty() else null
