extends Node
## Vybavení s kódem (PLAN 5.5): při herních událostech volá funkce předmětů v interpretu
## s limity jejich úrovně. Strop snížení poškození, limit kroků (přehřátí), mana za akce.

signal changed
signal message(text: String, kind: String)

enum RingEvent { LOW_HP, ENEMY_KILLED, MANA_EMPTY, HIT, CAST, DASH, LEVEL_UP, SHIELD_BLOCK, PRECISE_HIT }

const EQUIP_SLOTS := ["armor", "helmet", "gloves", "boots", "amulet", "ring1", "ring2", "wand"]
const TICK_INTERVAL := 0.25
const OVERHEAT := 3.0

var equipped: Dictionary = {}       ## slot → ItemData
var _tick := 0.0
var _low_hp_fired := false
var _active_hooks: Dictionary = {}


func _ready() -> void:
	reset()


func reset() -> void:
	equipped.clear()
	_low_hp_fired = false
	for s in EQUIP_SLOTS:
		equipped[s] = null


static func slot_kind(equip_slot: String) -> String:
	return "ring" if equip_slot.begins_with("ring") else equip_slot


func equip(item: ItemData, equip_slot := "") -> String:
	if equip_slot == "":
		equip_slot = item.slot
		if item.slot == "ring":
			equip_slot = "ring1" if equipped.ring1 == null else "ring2"
	if slot_kind(equip_slot) != item.slot:
		return ""
	var old: ItemData = equipped[equip_slot]
	if old:
		GameState.inventory.append(old)
	GameState.inventory.erase(item)
	equipped[equip_slot] = item
	if item.slot == "wand":
		GameState.wand_tier = item.tier
	_refresh_set_limits(old)
	changed.emit()
	return equip_slot


func unequip(equip_slot: String) -> void:
	var it: ItemData = equipped[equip_slot]
	if it == null:
		return
	equipped[equip_slot] = null
	GameState.inventory.append(it)
	if equip_slot == "wand":
		GameState.wand_tier = "common"
	_refresh_set_limits(it)
	changed.emit()


func set_bonus(item: ItemData) -> int:
	if item.origin_region <= 0 or item.slot == "wand" or item not in equipped.values():
		return 0
	for other: ItemData in equipped.values():
		if other != null and other != item and other.origin_region == item.origin_region:
			return 2
	return 0


func _refresh_set_limits(removed: ItemData = null) -> void:
	if removed and removed.origin_region > 0 and removed.slot != "wand":
		removed.compile()
	for item: ItemData in equipped.values():
		if item and item.origin_region > 0 and item.slot != "wand":
			item.compile()


func _process(delta: float) -> void:
	for s in equipped:
		var it: ItemData = equipped[s]
		if it and it.overheat > 0.0:
			it.overheat = maxf(0.0, it.overheat - delta)
	var player := get_tree().get_first_node_in_group("player")
	if player == null or get_tree().paused or player.is_dead:
		return
	_tick -= delta
	if _tick <= 0.0:
		_tick = TICK_INTERVAL
		call_hook("amulet", [Entities.id_of(player), TICK_INTERVAL], player)
	if player.hp < player.max_hp * 0.3:
		if not _low_hp_fired:
			_low_hp_fired = true
			fire_event(RingEvent.LOW_HP, player)
	else:
		_low_hp_fired = false


## Spustí funkci předmětu. Vrací výsledek runu nebo {} (předmět chybí / neplatný / přehřátý).
func call_hook(equip_slot: String, args: Array, player: Node3D) -> Dictionary:
	var it: ItemData = equipped.get(equip_slot)
	if it == null or not it.compiled_ok or it.overheat > 0.0 or _active_hooks.has(equip_slot):
		return {}
	_active_hooks[equip_slot] = true
	var host := SpellHost.new(player)
	host.accepts_guard_recovery = equip_slot.begins_with("ring") and not args.is_empty() and args[0] == RingEvent.SHIELD_BLOCK
	it.runtime.set_host(host.call_api)
	var r: Dictionary = it.runtime.run(it.entry(), args, {"max_steps": it.max_steps(), "seed": Time.get_ticks_msec(), "gear_hook": true})
	if not r.ok:
		_active_hooks.erase(equip_slot)
		if r.error_kind == "step_limit":
			it.overheat = OVERHEAT
			message.emit("%s se přehřál (limit %d kroků)." % [it.display_name, it.max_steps()], "warning")
		else:
			message.emit("%s: %s" % [it.display_name, r.errors[0].message if not r.errors.is_empty() else r.error_kind], "error")
		return {}
	# akce předmětu (štít, léčení…) stojí manu jako kouzla a provedou se hned
	var cost := host.action_cost()
	if cost > 0:
		if cost > player.mana:
			_active_hooks.erase(equip_slot)
			return r
		player.mana -= cost
		var saved: float = player.action_multiplier
		player.action_multiplier = Balance.magic_scale(GameState.magic())
		for a in host.actions:
			player.perform_action(a)
		player.action_multiplier = saved
	for line in host.output:
		message.emit(line, "print")
	_active_hooks.erase(equip_slot)
	r.guard_recovery = host.guard_recovery
	if not CodeLanguage.current().is_cpp() and equip_slot in ["helmet", "gloves"]:   # C++ mění kouzlo přes referenci
		var change: Variant = r.return_value
		r.ref_args = [change] if change is Dictionary and change.get("damage") is int else []
	return r


## Brnění (onHit): vrátí upravené poškození, ale s maximálním snížením podle úrovně.
func filter_incoming_damage(player: Node3D, amount: int, element: int, _source: Node) -> int:
	var it: ItemData = equipped.armor
	if it == null:
		return amount
	var dmg := CppLiteRuntime.make_struct("Damage")
	dmg.amount = amount
	dmg.element = element
	var r := call_hook("armor", [dmg, Entities.id_of(player)], player)
	if r.is_empty() or typeof(r.return_value) != TYPE_DICTIONARY:
		return amount
	return _bounded_damage(it, amount, int(r.return_value.get("amount", amount)))


## Helma (onSpellIncoming): před zásahem hráče upraví poškození letícího kouzla.
func filter_boss_spell(player: Node3D, incoming: Dictionary) -> int:
	var amount := maxi(0, int(incoming.get("damage", 0)))
	var it: ItemData = equipped.helmet
	if it == null or amount == 0:
		return amount
	var spell := CppLiteRuntime.make_struct("Spell")
	spell.merge(incoming, true)
	var r := call_hook("helmet", [spell, Entities.id_of(player)], player)
	if r.is_empty() or r.ref_args.is_empty():
		return amount
	return _bounded_damage(it, amount, int(r.ref_args[0].get("damage", amount)))


func _bounded_damage(it: ItemData, amount: int, wanted: int) -> int:
	# magie zesiluje efekt brnění, strop snížení podle úrovně ale platí dál (DESIGN 3.9)
	var reduction := float(amount - wanted) * Balance.magic_scale(GameState.magic())
	wanted = int(round(float(amount) - reduction))
	var floor_dmg := int(ceil(amount * (1.0 - it.reduction_cap())))
	return clampi(wanted, floor_dmg, amount * 3)


## Rukavice (onCast): upraví vlastní kouzlo hráče (max. dvojnásobek poškození).
func modify_cast(player: Node3D, damage: int, element: int) -> int:
	if equipped.gloves == null:
		return damage
	var spell := CppLiteRuntime.make_struct("Spell")
	spell.damage = damage
	spell.element = element
	spell.hit = true
	var r := call_hook("gloves", [spell, Entities.id_of(player)], player)
	if r.is_empty() or r.ref_args.is_empty():
		return damage
	return clampi(int(r.ref_args[0].get("damage", damage)), 0, damage * 2)


var _precise_cd := 0.0


## D-154: zásah do slabiny nepřítele – prsteny dostanou Event::PreciseHit (nejvýš 4× za sekundu).
var _relic_cd := 0.0
func on_precise_hit(player: Node3D) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now < _precise_cd:
		return
	_precise_cd = now + 0.25
	if has_relic(ItemData.GUILD_RELIC) and now >= _relic_cd:
		_relic_cd = now + 1.0
		player.mana = minf(player.max_mana, player.mana + 3.0)
		player.stats_changed.emit()
	fire_event(RingEvent.PRECISE_HIT, player)


func has_relic(key: String) -> bool:
	return equipped.values().any(func(item): return item != null and item.relic == key)


func on_spell_reflected(player: Player) -> void:
	if not player.is_dead and has_relic("scribe_seal"):
		player.mana = minf(player.max_mana, player.mana + 6.0)
		player.stats_changed.emit()


func on_dash(player: Node3D) -> void:
	call_hook("boots", [Entities.id_of(player)], player)
	fire_event(RingEvent.DASH, player)


## Prsteny (onEvent) přijímají stejné pořadí hodnot jako Event v interpretu.
func fire_event(event: int, player: Node3D) -> void:
	var refund := 0
	for s in ["ring1", "ring2"]:
		var result := call_hook(s, [event, Entities.id_of(player)], player)
		refund = maxi(refund, int(result.get("guard_recovery", 0)))
	if refund > 0:
		player.recover_guard_mana(refund)


func to_dict() -> Dictionary:
	var d := {}
	for s in equipped:
		d[s] = equipped[s].to_dict() if equipped[s] else null
	return d


func from_dict(d: Dictionary) -> void:
	reset()
	for s in d:
		if d[s] != null and equipped.has(s):
			equipped[s] = ItemData.from_dict(d[s])
	GameState.wand_tier = equipped.wand.tier if equipped.wand else "common"
	_refresh_set_limits()
	changed.emit()
