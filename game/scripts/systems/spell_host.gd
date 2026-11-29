class_name SpellHost
extends RefCounted
## Herní API pro kouzla. Kouzlo se spustí celé najednou nad „snímkem“ světa:
## dotazy (hp, pozice, nearestEnemy) odpovídají okamžitě, akce (shoot, heal, ...) se
## zapisují na časovou osu podle wait() a hra je pak přehraje v reálném čase.
##
## Souřadnice: Vec2(x, y) v C++ = světové (x, z).

const MAX_TIMELINE := 10.0     ## nejdelší povolená časová osa kouzla (s)
const MAX_ACTIONS := 64
const MAX_POWER := 50

var caster: Node3D             ## hráč (Mage)
var actions: Array = []        ## [{t, type, args}]
var output: Array[String] = []
var time := 0.0


func _init(p_caster: Node3D) -> void:
	caster = p_caster


static func to_vec2(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


static func to_world(v: Vector2) -> Vector3:
	return Vector3(v.x, 0.0, v.y)


func _record(type: String, args: Array) -> Variant:
	if actions.size() >= MAX_ACTIONS:
		return {"_error": "příliš mnoho akcí v jednom kouzle (max. %d)" % MAX_ACTIONS}
	actions.append({"t": time, "type": type, "args": args})
	return null


## Mana za akce (kroky interpretu se připočítávají zvlášť).
func action_cost() -> int:
	var cost := 0
	for a in actions:
		match a.type:
			"shoot": cost += 1 + int(ceil(a.args[2] / 2.0))
			"heal": cost += int(ceil(a.args[0] * 0.8))
			"shield": cost += int(ceil(a.args[0] * a.args[1] * 0.5))
			"dash": cost += 4
	return cost


func timeline_length() -> float:
	return time


func call_api(fn: String, args: Array) -> Variant:
	match fn:
		"print":
			output.append(str(args[0]))
			return null
		"wait":
			var s: float = args[0]
			if s < 0.0:
				return {"_error": "wait() nemůže čekat záporný čas"}
			time += s
			if time > MAX_TIMELINE:
				return {"_error": "kouzlo by trvalo déle než %d s" % int(MAX_TIMELINE)}
			return null
		# --- Mage
		"Mage.shoot":
			var power := clampi(int(args[3]), 0, MAX_POWER)
			var dir: Vector2 = args[2]
			if dir.length() < 0.001:
				dir = to_vec2(caster.facing_vector())
			return _record("shoot", [int(args[1]), dir.normalized(), power])
		"Mage.heal":
			return _record("heal", [clampi(int(args[1]), 0, 100)])
		"Mage.shield":
			return _record("shield", [clampi(int(args[1]), 0, 100), clampf(args[2], 0.0, 5.0)])
		"Mage.dash":
			return _record("dash", [args[1]])
		"Mage.hp": return caster.hp
		"Mage.maxHp": return caster.max_hp
		"Mage.mana": return int(caster.mana)
		"Mage.maxMana": return caster.max_mana
		"Mage.pos": return to_vec2(caster.global_position)
		"Mage.facing": return to_vec2(caster.facing_vector())
		# --- World
		"World.nearestEnemy":
			var e := _nearest_enemy()
			return Entities.id_of(e) if e else 0
		"World.enemies":
			return _enemies_by_distance().map(func(e): return Entities.id_of(e))
		"World.time":
			return float(Time.get_ticks_msec()) / 1000.0
	# --- Enemy / Target
	if fn.begins_with("Enemy.") or fn.begins_with("Target."):
		var node := Entities.get_entity(int(args[0]))
		if node == null:
			return {"_error": "nepřítel už neexistuje"}
		match fn.get_slice(".", 1):
			"hp": return node.hp
			"maxHp": return node.max_hp
			"pos": return to_vec2(node.global_position)
			"weakness": return node.weakness
			"isBoss": return node.is_boss
	return {"_error": "neznámá funkce herního API: " + fn}


func _enemies_by_distance() -> Array:
	var list: Array = caster.get_tree().get_nodes_in_group("enemies").filter(
		func(e): return e.is_alive() and e.global_position.distance_to(caster.global_position) < 20.0)
	list.sort_custom(func(a, b):
		return a.global_position.distance_squared_to(caster.global_position) < b.global_position.distance_squared_to(caster.global_position))
	return list


func _nearest_enemy() -> Node3D:
	var list := _enemies_by_distance()
	return list[0] if not list.is_empty() else null
