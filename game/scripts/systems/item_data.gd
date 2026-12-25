class_name ItemData
extends Resource
## Předmět vybavení s kódem (PLAN 5.5.5): slot, úroveň, limity podle úrovně, kód hráče a jeho kompilace.

const STYLE_COUNT := 6
enum WandStyle { BASIC, WOODLAND, RUNIC, CROWN, ECLIPSE, EMBER }
const STYLES := [["", ""], ["Lesní", "Woodland"], ["Runová", "Runic"], ["Korunní", "Crown"], ["Zatměná", "Eclipse"], ["Žhavá", "Ember"]]
const SLOTS := ["armor", "helmet", "gloves", "boots", "amulet", "ring", "wand"]

@export var id := ""
@export var slot := "armor"
@export var tier := "common"
@export var origin_region := 0
@export var style_index := 0
@export var relic := ""
@export var display_name := ""
@export var code := ""

var runtime = GameState.code_runtime()
var compiled_ok := false
var statements := 0
var diagnostics: Array = []
var overheat := 0.0          ## při překročení kroků se předmět krátce „přehřeje“

static var _templates: Dictionary = {}


static func templates() -> Dictionary:
	if _templates.is_empty():
		_templates = JSON.parse_string(FileAccess.get_file_as_string("res://data/items/item_templates.json"))
	return _templates


static func create(p_slot: String, p_tier: String, with_sample := true, p_origin_region := 0, p_style := 0) -> ItemData:
	var it := ItemData.new()
	it.slot = p_slot
	it.tier = p_tier
	it.origin_region = p_origin_region
	it.style_index = clampi(p_style, 0, STYLE_COUNT - 1) if p_slot in ["armor", "wand"] else 0
	it.id = "%s_%s_%d" % [p_slot, p_tier, Time.get_ticks_usec() % 1000000]
	var t: Dictionary = templates().slots[p_slot]
	it.display_name = "%s (%s)" % [Loc.pick(t, "name"), Loc.pick(GameState.tier_info(p_tier), "name")]
	if it.style_index > 0:
		var style_name: String = STYLES[it.style_index][0 if Loc.language == "cs" else 1]
		it.display_name = style_name + " " + it.display_name
	it.code = it.sample_code() if with_sample else ""
	it.compile()
	return it


func relic_hint() -> String:
	match relic:
		"wisp_lantern":
			return "F7 rozsvítí lucernu a odhalí fosforeskující stopy." if Loc.language == "cs" else "F7 lights the lantern and reveals phosphorescent traces."
		"scribe_seal":
			return "Při odrazu kouzla do bosse vrátí 6 many." if Loc.language == "cs" else "Restores 6 mana when a reflected spell hits the boss."
		GUILD_RELIC:
			return "Zásah do slabiny nepřítele vrátí 3 many, nejvýš jednou za sekundu." if Loc.language == "cs" else "Hitting an enemy's weakness restores 3 mana, at most once per second."
	return ""


static func make_relic(key: String) -> ItemData:
	var lantern := key == "wisp_lantern"
	var item := create("wand" if lantern else "ring", "rare", false, GameState.region, WandStyle.WOODLAND if lantern else 0)
	item.relic = key
	if lantern:
		item.display_name = "Lucerna Bludičkáře" if Loc.language == "cs" else "Wisp Lantern"
	else:
		item.display_name = "Pečetní prsten Písaře" if Loc.language == "cs" else "Scribe's Seal Ring"
	return item


## D-269: památka na příběh cechu, každý jazyk má vlastní předmět.
const GUILD_RELIC := "guild"
static func make_guild_relic(relic_def: Dictionary) -> ItemData:
	var item := create(relic_def.slot, relic_def.tier, false, GameState.region)
	item.relic = GUILD_RELIC
	item.display_name = str(relic_def[Loc.language])
	return item


func wand_trait() -> String:
	var cs := Loc.language == "cs"
	match style_index:
		WandStyle.CROWN:
			return "První střela kouzla do 1 s po úskoku způsobí o 15 % víc poškození." if cs else "The first shot of a spell cast within 1 s after dodging deals 15% more damage."
		WandStyle.ECLIPSE:
			return "Zásah v poslední čtvrtině dostřelu vrátí až 4 many, jednou za seslání." if cs else "A hit in the last quarter of the shot's range refunds up to 4 mana once per cast."
		WandStyle.EMBER:
			return ("Střely od síly %d získají 15 %% poškození navíc. Rychlé sesílání přidává prodlevu." if cs else "Shots of power %d or higher gain 15%% damage. Rapid casting adds recovery time.") % ember_threshold()
	return ""


func ember_threshold() -> int:
	return ceili(int(info().wand_power) * 0.5)


func entry() -> String:
	return str(templates().slots[slot].entry)


func signature() -> String:
	return str(CodeLanguage.current().hook(slot).get("signature", templates().slots[slot].signature))


func sample_code() -> String:
	return str(CodeLanguage.current().hook(slot).get("sample", templates().slots[slot].sample))


## Kód čerstvého předmětu, do kterého hráč ještě nic nenapsal.
func empty_code() -> String:
	return str(CodeLanguage.current().hook(slot).get("empty", signature() + " {\n    \n}\n"))


func info() -> Dictionary:
	return GameState.tier_info(tier)


func max_statements() -> int:
	return int(info().max_statements) + Balance.extra_item_lines(GameState.magic()) + Equipment.set_bonus(self)


func max_steps() -> int:
	return int(info().max_steps)


func reduction_cap() -> float:
	return float(info().damage_reduction_cap)


func color() -> Color:
	return Color(str(info().color))


func code_flags() -> Dictionary:
	var flags := GameState.feature_flags()
	if slot == "ring":
		flags.api = flags.api.duplicate()
		flags.api.append("Mage.recoverMana")
	return flags


## Zkompiluje kód s fází jazyka hráče. Kód přes limit příkazů je neplatný (nejde obejít – počítá se z AST).
func compile() -> bool:
	compiled_ok = false
	statements = 0
	diagnostics = []
	if slot == "wand" or code.strip_edges() == "":
		return false
	var r: Dictionary = runtime.compile(code, code_flags(), GameState.language)
	diagnostics = r.diagnostics
	statements = runtime.count_statements("") if CodeLanguage.current().is_cpp() else int(r.statements)
	if not r.ok:
		return false
	if not runtime.has_function(entry()):
		diagnostics.append({"line": 1, "col": 1, "length": 1, "severity": "error", "code": "missing_entry", "message": CodeLanguage.current().missing_entry(signature()), "hint": ""})
		return false
	if statements > max_statements():
		diagnostics.append({"line": 1, "col": 1, "length": 1, "severity": "error", "code": "over_limit",
			"message": "příliš mnoho příkazů: %d / %d" % [statements, max_statements()], "hint": ""})
		return false
	compiled_ok = true
	return true


func to_dict() -> Dictionary:
	return {"id": id, "slot": slot, "tier": tier, "name": display_name, "code": code, "origin_region": origin_region, "style_index": style_index, "relic": relic}


static func from_dict(d: Dictionary) -> ItemData:
	var it := ItemData.new()
	it.id = d.get("id", "")
	it.slot = d.get("slot", "armor")
	it.tier = d.get("tier", "common")
	it.origin_region = int(d.get("origin_region", 0))
	it.style_index = clampi(int(d.get("style_index", 0)), 0, STYLE_COUNT - 1) if it.slot in ["armor", "wand"] else 0
	it.display_name = d.get("name", "")
	it.relic = str(d.get("relic", ""))
	it.code = d.get("code", "")
	it.compile()
	return it
