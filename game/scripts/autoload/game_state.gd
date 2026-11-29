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
var inventory: Array = []         ## ItemData
var materials := 0                ## ruda pro kováře
var xp := 0
var codex: Array = []             ## odemčené záznamy Kodexu
var templates: Dictionary = {}    ## šablony kódu předmětů: jméno → kód
var loot_state: Dictionary = {"seed": 424242, "since_rare": 0, "since_legendary": 0}
var region_scene := "res://scenes/main/village.tscn"
var region := 1
var pending_spawn = null          ## pozice hráče po načtení / přechodu
var pending_stats: Dictionary = {}
var current_slot := 0

signal saved(slot: int)
signal codex_unlocked(id: String)

const SAVE_DIR := "user://saves/"


func _ready() -> void:
	tiers = JSON.parse_string(FileAccess.get_file_as_string("res://data/items/tiers.json"))
	reset()


func reset() -> void:
	inventory.clear()
	materials = 0
	xp = 0
	codex.clear()
	templates.clear()
	loot_state = {"seed": 424242, "since_rare": 0, "since_legendary": 0}
	region_scene = "res://scenes/main/village.tscn"
	region = 1
	pending_spawn = null
	pending_stats = {}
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


func unlock_codex(id: String) -> void:
	if not id in codex:
		codex.append(id)
		codex_unlocked.emit(id)


## Nová hra: fáze 1, základní hůlka a róba s ukázkovým kódem.
func new_game() -> void:
	language_phase = 1
	reset()
	if has_node("/root/Equipment"):
		get_node("/root/Equipment").reset()
	ensure_starter_gear()
	if has_node("/root/Quests"):
		get_node("/root/Quests").reset()


## Startovní hůlka a róba, pokud hráč nemá žádné vybavení (např. scéna spuštěná napřímo).
func ensure_starter_gear() -> void:
	var eq := get_node("/root/Equipment")
	if eq.equipped.wand == null and eq.equipped.armor == null:
		var keep := wand_tier
		eq.equip(ItemData.create("wand", keep))
		eq.equip(ItemData.create("armor", "common"))


# ---------------------------------------------------------------- ukládání (user://saves/, 3 sloty + autosave)

static func save_path(slot: int) -> String:
	return SAVE_DIR + ("autosave.json" if slot == 0 else "slot_%d.json" % slot)


func snapshot() -> Dictionary:
	var player := get_tree().get_first_node_in_group("player") if is_inside_tree() else null
	var data := {
		"version": 1, "phase": language_phase, "wand_tier": wand_tier, "materials": materials, "xp": xp,
		"codex": codex, "templates": templates, "loot_state": loot_state, "region_scene": region_scene,
		"region": region, "grimoire": grimoire.map(func(s): return {"name": s.name, "code": s.code}),
		"inventory": inventory.map(func(i): return i.to_dict()),
		"equipment": get_node("/root/Equipment").to_dict(), "quests": get_node("/root/Quests").to_dict(),
		"time": Time.get_datetime_string_from_system(),
	}
	if player:
		data["player"] = {"x": player.global_position.x, "z": player.global_position.z, "hp": player.hp, "mana": player.mana}
	return data


func save_game(slot: int) -> bool:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	var f := FileAccess.open(save_path(slot), FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(snapshot(), "  "))
	f.close()
	saved.emit(slot)
	return true


func autosave() -> void:
	if is_inside_tree() and get_tree().get_first_node_in_group("player"):
		save_game(0)


static func has_save(slot: int) -> bool:
	return FileAccess.file_exists(save_path(slot))


## Načte data do stavu hry (scénu přepne volající – change_region).
func load_data(slot: int) -> bool:
	if not has_save(slot):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path(slot)))
	if typeof(d) != TYPE_DICTIONARY:
		return false
	reset()
	language_phase = int(d.phase)
	materials = int(d.materials)
	xp = int(d.xp)
	codex = d.codex
	templates = d.templates
	loot_state = d.loot_state
	region_scene = d.region_scene
	region = int(d.region)
	for i in mini(d.grimoire.size(), grimoire.size()):
		grimoire[i].name = d.grimoire[i].name
		grimoire[i].code = d.grimoire[i].code
	recompile_all()
	inventory = d.inventory.map(func(x): return ItemData.from_dict(x))
	get_node("/root/Equipment").from_dict(d.equipment)
	wand_tier = d.get("wand_tier", wand_tier)
	get_node("/root/Quests").from_dict(d.quests)
	if d.has("player"):
		pending_spawn = Vector3(d.player.x, 0.0, d.player.z)
		pending_stats = {"hp": int(d.player.hp), "mana": float(d.player.mana)}
	return true


func load_game(slot: int) -> bool:
	if not load_data(slot):
		return false
	change_region(region_scene, pending_spawn)
	return true


## Přechod mezi regiony (s krátkým zatmavením řeší scéna hry).
func change_region(scene: String, spawn = null) -> void:
	region_scene = scene
	pending_spawn = spawn
	get_tree().paused = false
	Engine.time_scale = 1.0
	get_tree().change_scene_to_file(scene)
