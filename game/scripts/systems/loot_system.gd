class_name LootSystem
extends RefCounted
## Losování lootu (PLAN 5.5.4b): úroveň podle zdroje, slot podle vah, pity (Rare+ / Legendary),
## bonus regionu. RNG je seedovaný a jeho stav se ukládá – loot nejde „přeloadovat“.

static var _tables: Dictionary = {}


static func tables() -> Dictionary:
	if _tables.is_empty():
		_tables = JSON.parse_string(FileAccess.get_file_as_string("res://data/loot/loot_tables.json"))
	return _tables


## Pravděpodobnosti úrovní po bonusu regionu (každý region +1 % do Epic+, ubírá se z Common).
static func tier_weights(source: String, region: int) -> Array:
	var w: Array = tables().sources[source].tiers.duplicate()
	var bonus := float(tables().region_bonus_per_region) * maxi(0, region - 1)
	for i in range(3, w.size()):
		var take := minf(bonus, float(w[0]))
		if take <= 0.0:
			break
		w[0] = float(w[0]) - take
		w[i] = float(w[i]) + take
	return w


static func _rand(rng_state: Dictionary) -> float:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(rng_state.get("seed", 12345))
	rng.state = int(rng_state.get("state", 0)) if rng_state.has("state") else rng.state
	var v := rng.randf()
	rng_state["state"] = rng.state
	return v


static func _pick(weights: Array, r: float) -> int:
	var total := 0.0
	for w in weights:
		total += float(w)
	var acc := 0.0
	for i in weights.size():
		acc += float(weights[i]) / total
		if r < acc:
			return i
	return weights.size() - 1


## Vylosuje předmět (nebo null, pokud zdroj nic nedá). state = GameState.loot_state (rng + pity).
static func roll(source: String, region: int, state: Dictionary) -> ItemData:
	var src: Dictionary = tables().sources[source]
	if _rand(state) * 100.0 >= float(src.drop_chance):
		return null
	var order: Array = tables().tier_order
	var idx := _pick(tier_weights(source, region), _rand(state))
	var is_chest := source.begins_with("chest") or source.ends_with("boss") or source == "boss_chest"
	if is_chest:
		state["since_rare"] = int(state.get("since_rare", 0)) + 1
		state["since_legendary"] = int(state.get("since_legendary", 0)) + 1
		if state.since_rare >= int(tables().pity.rare_after) and idx < 2:
			idx = 2
		if state.since_legendary >= int(tables().pity.legendary_after) and idx < 4:
			idx = 4
		if idx >= 2:
			state["since_rare"] = 0
		if idx >= 4:
			state["since_legendary"] = 0
	var slots: Dictionary = tables().slots
	var slot_names := slots.keys()
	var slot_idx := _pick(slot_names.map(func(k): return slots[k]), _rand(state))
	var slot: String = slot_names[slot_idx]
	var style := mini(ItemData.STYLE_COUNT - 1, floori(_rand(state) * ItemData.STYLE_COUNT)) if slot in ["armor", "wand"] else 0
	return ItemData.create(slot, order[idx], true, region, style)
