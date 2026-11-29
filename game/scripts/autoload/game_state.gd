extends Node
## Stav hráče mimo scénu: odemčené prvky jazyka, grimoár, vybavení (rozšiřuje M6).

signal grimoire_changed(slot: int)
signal phase_changed(phase: int)

const SLOT_COUNT := 4
const STARTER_SPELL := """void cast(Mage& me, World& world) {
    // Vystřel ohnivou střelu směrem, kam se díváš.
    me.shoot(Element::Fire, me.facing(), 8);
}
"""

var language_phase := 1
var wand_tier := "common"
var language := "cs"
var grimoire: Array = []          ## SpellData pro každý rychlý slot
var tiers: Dictionary = {}


func _ready() -> void:
	tiers = JSON.parse_string(FileAccess.get_file_as_string("res://data/items/tiers.json"))
	reset()


func reset() -> void:
	grimoire.clear()
	for i in SLOT_COUNT:
		var s := SpellData.new()
		s.name = "Ohnivá střela" if i == 0 else "Prázdný slot %d" % (i + 1)
		s.code = STARTER_SPELL if i == 0 else ""
		grimoire.append(s)
	recompile_all()


func tier_info(tier: String) -> Dictionary:
	return tiers.tiers.get(tier, tiers.tiers.common)


func feature_flags() -> Dictionary:
	return {"phase": language_phase}


## Kolik příkazů smí mít kouzlo s aktuální hůlkou.
func wand_statement_limit() -> int:
	return int(tier_info(wand_tier).wand_statements)


func wand_slot_count() -> int:
	return int(tier_info(wand_tier).wand_slots)


func set_phase(phase: int) -> void:
	language_phase = clampi(phase, 1, 8)
	recompile_all()
	phase_changed.emit(language_phase)


func set_spell(slot: int, spell_name: String, code: String) -> void:
	var s: SpellData = grimoire[slot]
	s.name = spell_name
	s.code = code
	s.compile(feature_flags(), language)
	grimoire_changed.emit(slot)


func recompile_all() -> void:
	for s in grimoire:
		s.compile(feature_flags(), language)
