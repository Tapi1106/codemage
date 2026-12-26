class_name SpellRules
extends RefCounted
## Pravidla kouzel (DESIGN 3.2, 3.10): typ podle chování za běhu, mana, cooldown, sloty grimoáru.
## Čísla jsou v data/balance/spells.json.


## Typ kouzla ze statistik běhu (cpplite RunStats). Typ nad aktuální fází se sníží na nejvyšší dostupný.
## Prázdný cyklus ani cyklus s akcí jen v jedné iteraci se nepočítá (produktivní iterace ≥ 2).
static func classify(stats: Dictionary, phase: int, flags: Array = []) -> String:
	var types: Dictionary = Balance.spells.types
	var candidate := "reflex"
	if int(stats.get("recursion_depth", 0)) >= int(types.ancient.min_depth) and int(stats.get("recursive_actions", 0)) > 0:
		candidate = "ancient"
	elif bool(stats.get("nested_loops", false)):
		candidate = "grand_ritual"
	elif int(stats.get("loop_iterations", 0)) >= int(types.ritual.min_iterations):
		candidate = "ritual"
	return downgrade(candidate, phase, flags)


static func is_unlocked(type: String, phase: int, flags: Array) -> bool:
	var t: Dictionary = Balance.spells.types[type]
	if phase < int(t.min_phase):
		return false
	return not t.has("requires_flag") or str(t.requires_flag) in flags


static func downgrade(type: String, phase: int, flags: Array) -> String:
	var order: Array = Balance.spells.type_rank
	var i := order.find(type)
	while i > 0 and not is_unlocked(order[i], phase, flags):
		i -= 1
	return order[maxi(i, 0)]


static func type_name(type: String) -> String:
	return Loc.pick(Balance.spells.types[type], "name")


static func rank(type: String) -> int:
	return Balance.spells.type_rank.find(type)


## Překročení počtu akcí → kouzlo je neplatné (ochrana proti ručnímu rozbalení smyčky).
static func validate(type: String, stats: Dictionary) -> String:
	var max_actions := int(Balance.spells.types[type].max_actions)
	var actions := int(stats.get("actions", 0))
	if actions > max_actions:
		if Loc.language != "cs":
			var advice := " Use a loop (Ritual) for more shots." if type == "reflex" else ""
			return "%s allows at most %d actions, this spell has %d.%s" % [type_name(type), max_actions, actions, advice]
		if type == "reflex":
			return "%s smí mít nejvýš %d akce, kouzlo jich má %d. Na víc střel použij cyklus (Rituál)." % [type_name(type), max_actions, actions]
		return "%s smí mít nejvýš %d akcí, kouzlo jich má %d." % [type_name(type), max_actions, actions]
	return ""


## Mana = Σ cena akcí + ceil(kroky / 100).
static func mana_cost(actions: Array, steps: int) -> int:
	var c: Dictionary = Balance.spells.costs
	var total := 0.0
	for a in actions:
		match a.type:
			"shoot", "familiar_shoot": total += float(c.shoot_base) + float(c.shoot_per_power) * float(a.args[2])
			"heal": total += float(a.args[0]) * float(c.heal_factor)
			"shield": total += float(a.args[0]) * float(a.args[1]) * float(c.shield_factor)
			"dash": total += float(c.dash)
			"summon": total += float(c.summon)
	return int(ceil(total)) + int(ceil(float(_weighted(steps)) / float(Balance.spells.steps_per_mana)))


## Cooldown = základ typu + délka ActionQueue + 0,1 s za každých 100 kroků.
static func cooldown(type: String, timeline: float, steps: int) -> float:
	return float(Balance.spells.types[type].cooldown) + timeline + float(Balance.spells.cooldown_per_100_steps) * float(_weighted(steps)) / 100.0


## Kroky přepočtené na společnou míru jazyků (CodeLanguage.step_weight), aby stejné kouzlo stálo všude podobně.
static func _weighted(steps: int) -> int:
	return steps * CodeLanguage.current().step_weight


static func multiplier(type: String) -> float:
	return float(Balance.spells.types[type].mult)


static func slot_types(wand_tier: String) -> Array:
	return Balance.spells.slots_by_wand.get(wand_tier, ["reflex", "reflex"])


## Do slotu vyššího typu jde dát i slabší kouzlo, ne naopak.
static func slot_allows(slot_type: String, spell_type: String) -> bool:
	var st := rank(slot_type)
	var sp := rank(spell_type)
	if spell_type == "grand_ritual":
		sp = rank("ritual")
	return sp <= st


## Vysvětlení pro tooltip editoru: proč je kouzlo daného typu a co by ho změnilo.
static func explain(type: String, stats: Dictionary) -> String:
	var czech: bool = Loc.language == "cs"
	match type:
		"reflex":
			return "Reflex: kouzlo nemá cyklus, který by proběhl s akcí aspoň 2×. Rychlé (cooldown 0,5 s), ale max. 3 akce. Cyklus s akcemi z něj udělá Rituál." if czech \
				else "Reflex: no loop ran an action at least twice. Fast (0.5 s cooldown), but at most 3 actions. A loop with actions turns it into a Ritual."
		"ritual":
			return ("Rituál: cyklus proběhl s akcí %d×. Síla ×1,6, ale delší cooldown a sesílání 0,4 s (stojíš)." if czech \
				else "Ritual: the loop ran an action %d times. Power ×1.6, but a longer cooldown and a 0.4 s cast (you stand still).") % int(stats.get("loop_iterations", 0))
		"grand_ritual":
			return "Velký rituál: vnořené cykly, oba aspoň 2 produktivní iterace. Síla ×1,9, cooldown 5 s." if czech \
				else "Grand Ritual: nested loops, both with at least 2 productive iterations. Power ×1.9, 5 s cooldown."
		"ancient":
			return ("Prastaré kouzlo: rekurze hloubky %d s akcemi uvnitř. Síla ×2,5, max. 2× za souboj." if czech \
				else "Ancient spell: recursion %d deep with actions inside. Power ×2.5, at most twice per fight.") % int(stats.get("recursion_depth", 0))
	return ""
