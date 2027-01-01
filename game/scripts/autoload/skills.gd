extends Node
## Elementy, Strom dovedností a reakce (D-122). Data v data/skills/skill_tree.json (tools/data/skills_content.py),
## stav hráče v GameState (known_elements, skills, bonus_skill_points – ukládá se se hrou).
##
## Hráč začíná se dvěma elementy (Oheň, Led); Arkána je čistá magie a umí ji vždy. Další elementy odemkne
## Svitek elementu (bedna, kořist, boss) nebo uzel větve „Elementální brána“. Body dovedností: 2 za úroveň
## + Svitky vědění. Mixování elementů (reakce) odemkne uzel „Mixování elementů“.

signal changed
signal element_unlocked(id: String)
signal skill_learned(id: String)   ## naučená dovednost stromu (filmy živlů, Cinematics)

const DATA := "res://data/skills/skill_tree.json"
const MARK_SECONDS := 4.0

var data: Dictionary = {}
var by_id: Dictionary = {}
var element_ids: Array = []       ## pořadí = enum Element
var _reactions: Dictionary = {}   ## "a|b" (seřazené) → reakce


static func element_code(enum_name: String) -> String:
	return CodeLanguage.current().element(enum_name)


func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for n in data.nodes:
		by_id[n.id] = n
	for e in data.elements:
		element_ids.append(e.id)
	for r in data.reactions:
		var pair: Array = r.pair.duplicate()
		pair.sort()
		_reactions["%s|%s" % pair] = r


func txt(d: Variant) -> String:
	return str(d.get(Loc.language, d.get("cs", ""))) if d is Dictionary else str(d)


# ---------------------------------------------------------------- elementy

func element_id(index: int) -> String:
	return element_ids[index] if index >= 0 and index < element_ids.size() else "arcane"


func element_index(id: String) -> int:
	return element_ids.find(id)


func element_info(index: int) -> Dictionary:
	return data.elements[clampi(index, 0, data.elements.size() - 1)]


func element_name(index: int) -> String:
	return txt(element_info(index).name)


func element_color(index: int) -> Color:
	return Color(str(element_info(index).color))


func knows_element(index: int) -> bool:
	var info := element_info(index)
	return bool(info.get("always", false)) or info.id in GameState.known_elements


## Odemkne element (svitek nebo uzel stromu). Vrací true, když byl nový.
func unlock_element(id: String) -> bool:
	if id in GameState.known_elements or element_index(id) < 0:
		return false
	GameState.known_elements.append(id)
	element_unlocked.emit(id)
	changed.emit()
	return true


## Kolikátý v pořadí učení element je: Arkána, Oheň a Led 0, pak Blesk 1 až Stín 6.
func element_rank(index: int) -> int:
	return maxi(0, index - 2)


## Násobek síly kouzel (D-276): pozdější elementy jsou silnější a každý naučený element posílí i ty předchozí.
func element_power(index: int) -> float:
	var growth: Dictionary = Balance.elements.growth
	var learned := 0
	for id in GameState.known_elements:
		learned += int(element_rank(element_index(id)) > 0)
	return (1.0 + element_rank(index) * float(growth.step)) * (1.0 + learned * float(growth.mastery))


## „+15 %“ do popisků.
func element_power_text(index: int) -> String:
	return "+%d %%" % roundi((element_power(index) - 1.0) * 100.0)


## Dosud neznámé elementy v doporučeném pořadí (podle uzlů Elementální brány).
func locked_elements() -> Array:
	var out: Array = []
	for n in data.nodes:
		if n.branch == "gate" and not str(n.params.element) in GameState.known_elements:
			out.append(str(n.params.element))
	return out


# ---------------------------------------------------------------- body a uzly

func total_points() -> int:
	return int(data.points_per_level) * (GameState.level - 1) + GameState.bonus_skill_points


func spent_points() -> int:
	var s := 0
	for id in GameState.skills:
		s += int(by_id.get(id, {}).get("cost", 0))
	return s


func free_points() -> int:
	return maxi(0, total_points() - spent_points())


func has(id: String) -> bool:
	return id in GameState.skills


func param(id: String, key: String, default: Variant = 0.0) -> Variant:
	return by_id[id].params.get(key, default) if has(id) else default


## Proč nejde uzel naučit ("" = jde). Uzel elementu, který už hráč zná ze svitku, je zdarma hotový.
func blocked_reason(id: String) -> String:
	var n: Dictionary = by_id[id]
	if has(id):
		return "Už umíš." if Loc.language == "cs" else "Already learned."
	if n.branch == "gate" and str(n.params.element) in GameState.known_elements:
		return "Element už znáš ze svitku." if Loc.language == "cs" else "You already know this element from a scroll."
	if GameState.level < int(n.level):
		return ("Potřebuješ úroveň %d." if Loc.language == "cs" else "Requires level %d.") % int(n.level)
	for r in n.requires:
		if not has(r):
			return ("Nejdřív: %s." if Loc.language == "cs" else "First: %s.") % txt(by_id[r].name)
	if n.branch not in ["gate", "arcane", "alchemy"] and not knows_element(element_index(n.branch)):
		return ("Nejdřív se nauč element %s." if Loc.language == "cs" else "Learn the %s element first.") % txt(element_info(element_index(n.branch)).name)
	if free_points() < int(n.cost):
		return ("Chybí body dovedností (%d/%d)." if Loc.language == "cs" else "Not enough skill points (%d/%d).") % [free_points(), int(n.cost)]
	return ""


func learn(id: String) -> bool:
	if not by_id.has(id) or blocked_reason(id) != "":
		return false
	GameState.skills.append(id)
	var n: Dictionary = by_id[id]
	if n.branch == "gate":
		unlock_element(str(n.params.element))
	skill_learned.emit(id)
	changed.emit()
	BuildSystem.apply_saved()   # rychlost, regenerace many…
	GameState.autosave()
	return true


# ---------------------------------------------------------------- svitky (bedny, kořist, boss)

## Hod na svitek: "element" (další neznámý element), "wisdom" (+1 bod dovedností) nebo "".
## source: chest | enemy | boss. r1/r2 = náhodná čísla 0–1 (testy je dají pevně).
func roll_scroll(source: String, r1 := -1.0, r2 := -1.0) -> String:
	var cfg: Dictionary = data.scrolls
	r1 = randf() if r1 < 0.0 else r1
	r2 = randf() if r2 < 0.0 else r2
	var locked := locked_elements()
	if source == "boss" and bool(cfg.boss_element) and not locked.is_empty():
		return "element"
	var el_chance := float(cfg.chest_element_chance) if source == "chest" else float(cfg.enemy_element_chance)
	if not locked.is_empty() and r1 < el_chance:
		return "element"
	var wis_chance := float(cfg.chest_wisdom_chance) if source in ["chest", "boss"] else float(cfg.enemy_wisdom_chance)
	return "wisdom" if r2 < wis_chance else ""


## Použije svitek a vrátí text pro hráče.
func grant_scroll(kind: String) -> String:
	var cs := Loc.language == "cs"
	if kind == "element":
		var locked := locked_elements()
		if locked.is_empty():
			kind = "wisdom"
		else:
			var id: String = locked[0]
			unlock_element(id)
			var name := element_name(element_index(id))
			return ("Svitek elementu: %s! Teď umíš %s, síla %s. Zesílila i ostatní kouzla." if cs else "Element scroll: %s! You now know %s, power %s. Your other spells grew stronger too.") % [name, element_code(str(element_info(element_index(id)).enum)), element_power_text(element_index(id))]
	if kind == "wisdom":
		GameState.bonus_skill_points += 1
		changed.emit()
		return "Svitek vědění: +1 bod dovedností (N)." if cs else "Scroll of wisdom: +1 skill point (N)."
	return ""


# ---------------------------------------------------------------- reakce

func reaction(a: int, b: int) -> Dictionary:
	# D-165: reakce fungují od začátku (hráč začíná s Ohněm a Ledem); uzel Zesílené mixování je jen zesílí
	if a == b or a < 0 or b < 0:
		return {}
	var pair := [element_id(a), element_id(b)]
	pair.sort()
	return _reactions.get("%s|%s" % pair, {})


func reaction_list() -> Array:
	return data.reactions
