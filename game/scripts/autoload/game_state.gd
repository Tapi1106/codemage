extends Node
## Stav hráče mimo scénu: odemčené prvky jazyka, grimoár, vybavení (rozšiřuje M6).

signal grimoire_changed(slot: int)
signal phase_changed(phase: int)

const SLOT_COUNT := 4
const STARTER_SPELL := """void cast(Mage& me, World& world) {
    // Síla kouzla je proměnná – zkus ji změnit.
    int sila = 5;
    me.shoot(Element::Fire, me.facing(), sila);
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
var level := 1
var level_stat_points: Dictionary = {}
var known_elements: Array = []    ## elementy, které hráč umí (D-122; Arkána je vždy)
var skills: Array = []            ## naučené uzly Stromu dovedností
var bonus_skill_points := 0       ## body ze Svitků vědění
var gold := 0
var spell_recipes: Dictionary = {}
var spell_drafts: Dictionary = {}  ## D-175: rozepsaná kouzla v grimoáru – "slot" → {name, code}
var spellbook: Dictionary = {}    ## D-163: Kniha mých kouzel – jméno → {code, type}; každé funkční uložené kouzlo
var potions: Dictionary = {"health": 0, "mana": 0}   ## lektvary od alchymistů (D-273)
var market: Dictionary = {}       ## co už si hráč vzal z nabídky obchodníků (Market.remember)
var hint_runes := 3               ## runy nápovědy (DESIGN 2.5)
var stars: Dictionary = {}        ## quest → počet hvězd
var flags: Array = []             ## herní příznaky (např. "grand_ritual")
var build_code := ""              ## Stats build() hráče (DESIGN 3.8)
var player_stats: Dictionary = {} ## výsledek buildu: max_hp, speed, magic, max_mana, regen
signal level_up(new_level: int)
var codex: Array = []             ## odemčené záznamy Kodexu
var templates: Dictionary = {}    ## šablony kódu předmětů: jméno → kód
var loot_state: Dictionary = {"seed": 424242, "since_rare": 0, "since_legendary": 0}
var pending_chest_loot: Dictionary = {}  ## scéna → nezvednuté odměny
var region_scene := "res://scenes/main/village.tscn"
var region := 1
var pending_spawn = null          ## pozice hráče po načtení / přechodu
## D-223: celá hra v jedné mapě (scenes/main/world.tscn); scény regionů slouží jen jako nastavení a pro testy
var open_world := true
var pending_world_sector := ""     ## region, do kterého se ve světě přichází (souřadnice pending_spawn jsou jeho)
var pending_camera_yaw = null       ## natočení kamery přes hranici regionu (plynulá chůze)
var pending_gate_arrival := false
var _region_change_pending := false
var pending_stats: Dictionary = {}
var current_slot := 0
var tutorial_step := -1           ## krok prologu (−1 = mimo prolog / hotovo)

signal saved(slot: int)
signal codex_unlocked(id: String)

## Složka uložených her; testy a nástroje mají vlastní (Settings.data_root).
static func save_dir() -> String:
	return Settings.data_root() + "saves/"


const SAVE_NAME_LENGTH := 48
const PYTHON_AUTOSAVE := -1
## Každý jazyk má vlastní automatické uložení.
const AUTOSAVES := {"cpp": 0, "python": PYTHON_AUTOSAVE, "javascript": -6, "csharp": -7, "java": -8, "c": -9, "sql": -10}
const LOWEST_SLOT := -10
## Sloty: ≥ 1 ruční (slot_%d.json), AUTOSAVES automatické, -2…-4 starší automatické, -5 rychlé uložení.
const OLD_AUTOSAVES := [-2, -3, -4]
const QUICK_SAVE := -5
const NO_SAVE := -100
## Automatické uložení starší než tohle se před přepsáním odloží stranou.
const AUTOSAVE_KEEP_SECONDS := 600
const THUMBNAIL_SIZE := Vector2i(480, 270)
var coding_language := "cpp"
var game_id := ""                 ## náhodné číslo rozehrané hry – podle něj se pozná, že autosave patří jinam
var play_time := 0.0              ## odehrané sekundy (bez hlavního menu a pauzy)
static var _thumbnail_tasks: Array[int] = []
var _last_thumbnail: Image
var _last_thumbnail_key := ""


func code_runtime() -> RefCounted:
	return CodeLanguage.of(coding_language).runtime()


## Výchozí build() v jazyce hry.
func default_build() -> String:
	return str(Balance.build.default_code) if coding_language == "cpp" else CodeLanguage.of(coding_language).build


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS   # čas běží i v oknech, která hru pozastaví (editor kouzel)
	tiers = JSON.parse_string(FileAccess.get_file_as_string("res://data/items/tiers.json"))
	reset()


## Čas se počítá, jen když je ve scéně hráč a není otevřené menu pauzy.
func _process(delta: float) -> void:
	var tree := get_tree()
	if tree.get_first_node_in_group("player") == null:
		return
	var menu := tree.get_first_node_in_group("pause_menu") as CanvasItem
	if menu and menu.visible:
		return
	play_time += minf(delta / maxf(Engine.time_scale, 0.01), 1.0)


func _exit_tree() -> void:
	flush_thumbnails()


func reset() -> void:
	play_time = 0.0
	spellbook = {}
	spell_recipes.clear()
	spell_drafts = {}
	inventory.clear()
	materials = 0
	xp = 0
	level = 1
	level_stat_points.clear()
	known_elements = Skills.data.get("start_elements", ["fire", "ice"]).duplicate()
	skills = []
	bonus_skill_points = 0
	gold = 0
	hint_runes = 3
	potions = {"health": 0, "mana": 0}
	market = {}
	stars = {}
	flags = []
	build_code = default_build()
	player_stats = {}
	codex.clear()
	templates.clear()
	loot_state = {"seed": 424242, "since_rare": 0, "since_legendary": 0}
	pending_chest_loot = {}
	region_scene = "res://scenes/main/village.tscn"
	region = 1
	pending_spawn = null
	pending_stats = {}
	grimoire.clear()
	for i in SLOT_COUNT:
		var s := SpellData.new()
		s.name = starter_spell_name() if i == 0 else ("Prázdný slot %d" if Loc.language == "cs" else "Empty slot %d") % (i + 1)
		s.code = CodeLanguage.of(coding_language).starter if i == 0 else ""
		grimoire.append(s)
	recompile_all()


func tier_info(tier: String) -> Dictionary:
	return tiers.tiers.get(tier, tiers.tiers.common)


## Feature flagy + odemčené svitky API pro kód hráče (kouzla, vybavení, build).
## D-152: noční oblasti (Bažina, Propast) – tma skrývá, světlo kouzla prozrazuje.
const NIGHT_SCENES := ["res://scenes/main/swamp.tscn", "res://scenes/main/abyss.tscn"]


func is_night() -> bool:
	return region_scene in NIGHT_SCENES


func feature_flags() -> Dictionary:
	return {"phase": language_phase, "api": Balance.scrolls_for_phase(language_phase)}


func magic() -> float:
	return float(player_stats.get("magic", 0))


## XP → úrovně (data/balance/levels.json). Při level-upu se znovu spustí build().
func add_xp(amount: int) -> void:
	xp += amount
	var table: Array = Balance.levels.xp_to_next
	while level - 1 < table.size() and xp >= xp_for_level(level + 1):
		level += 1
		level_up.emit(level)
		BuildSystem.apply_saved()


static func xp_for_level(target_level: int) -> int:
	var table: Array = Balance.levels.xp_to_next
	var total := 0
	for i in mini(target_level - 1, table.size()):
		total += int(table[i])
	return total


func build_points() -> int:
	return int(Balance.build.start_points) + int(Balance.build.points_per_level) * (level - 1)


## Přímé body za úrovně jsou oddělené od rozpočtu C++ buildu.
func unspent_level_stat_points() -> int:
	var spent := 0
	for points in level_stat_points.values():
		spent += int(points)
	return maxi(0, level - 1 - spent)


## Kolik příkazů smí mít kouzlo s aktuální hůlkou.
func wand_statement_limit() -> int:
	return int(tier_info(wand_tier).wand_statements)


func wand_power_limit() -> int:
	return int(tier_info(wand_tier).wand_power)


## Počet slotů grimoáru = typované sloty hůlky (data/balance/spells.json).
func wand_slot_count() -> int:
	return SpellRules.slot_types(wand_tier).size()


func set_phase(phase: int) -> void:
	language_phase = clampi(phase, 1, 8)
	recompile_all()
	phase_changed.emit(language_phase)


func set_spell(slot: int, spell_name: String, code: String) -> void:
	var s: SpellData = grimoire[slot]
	s.name = spell_name
	s.code = code
	s.compile(feature_flags(), language)
	if s.ok and spell_name.strip_edges() != "":
		spellbook[spell_name.strip_edges()] = {"code": code}
	grimoire_changed.emit(slot)


func recompile_all() -> void:
	for s in grimoire:
		s.compile(feature_flags(), language)


func unlock_codex(id: String) -> void:
	if not id in codex:
		codex.append(id)
		codex_unlocked.emit(id)


## Nová hra: fáze 1, základní hůlka a róba s ukázkovým kódem.
func new_game(code_language := "cpp") -> void:
	var previous_language := coding_language
	coding_language = CodeLanguage.valid_id(code_language)
	language_phase = 1
	reset()
	game_id = "%08x%08x" % [randi(), randi()]
	wand_tier = "common"   # nová hra nedědí hůlku z předchozí hry v téže relaci
	if has_node("/root/Equipment"):
		get_node("/root/Equipment").reset()
	ensure_starter_gear()
	if previous_language != coding_language:
		if has_node("/root/Knowledge"):
			get_node("/root/Knowledge").load_curriculum()
		if has_node("/root/Tutorial"):
			get_node("/root/Tutorial").load_curriculum(coding_language)
	if has_node("/root/Quests"):
		if previous_language != coding_language:
			get_node("/root/Quests").load_defs(coding_language)
		get_node("/root/Quests").reset()
	if has_node("/root/Knowledge"):
		get_node("/root/Knowledge").reset()
	tutorial_step = -1


## Startovní hůlka a róba, pokud hráč nemá žádné vybavení (např. scéna spuštěná napřímo).
func ensure_starter_gear() -> void:
	var eq := get_node("/root/Equipment")
	if eq.equipped.wand == null and eq.equipped.armor == null:
		var keep := wand_tier
		eq.equip(ItemData.create("wand", keep))
		eq.equip(ItemData.create("armor", "common"))


# ---------------------------------------------------------------- ukládání (user://saves/)

static func save_path(slot: int) -> String:
	var language: Variant = AUTOSAVES.find_key(slot)
	if language != null:
		return save_dir() + ("autosave.json" if slot == 0 else "autosave_%s.json" % language)
	match slot:
		QUICK_SAVE: return save_dir() + "quicksave.json"
		-2, -3, -4: return save_dir() + "autosave_old_%d.json" % (-slot - 1)
		_: return save_dir() + "slot_%d.json" % slot


func current_autosave_slot() -> int:
	return AUTOSAVES[coding_language]


static func thumbnail_path(slot: int) -> String:
	return save_path(slot).get_basename() + ".jpg"


static func save_kind(slot: int) -> String:
	if slot >= 1:
		return "manual"
	if slot == QUICK_SAVE:
		return "quick"
	return "old" if slot in OLD_AUTOSAVES else "auto"


## Čísla slotů všech uložení na disku; dočasné a cizí soubory se přeskočí.
static func _slots_on_disk() -> Array[int]:
	var found: Array[int] = []
	var folder := DirAccess.open(save_dir())
	if folder == null:
		return found
	for file in folder.get_files():
		var slot := NO_SAVE
		for special: int in AUTOSAVES.values() + [QUICK_SAVE] + OLD_AUTOSAVES:
			if file == save_path(special).get_file():
				slot = special
		if slot == NO_SAVE and file.begins_with("slot_"):
			var number := file.trim_prefix("slot_").to_int()
			if number >= 1 and file == "slot_%d.json" % number:
				slot = number
		if slot != NO_SAVE:
			found.append(slot)
	return found


## Všechna uložení od nejnovějšího: údaje ze save_slot_info + slot, kind a cesta k náhledu.
static func saves() -> Array:
	flush_thumbnails()
	var list: Array = []
	for slot in _slots_on_disk():
		var info := save_slot_info(slot)
		info.slot = slot
		info.kind = save_kind(slot)
		var picture := thumbnail_path(slot)
		info.thumbnail = picture if FileAccess.file_exists(picture) else ""
		list.append(info)
	list.sort_custom(func(a, b): return a.slot > b.slot if a.modified == b.modified else a.modified > b.modified)
	return list


## Slot nejnovějšího platného uložení, nebo NO_SAVE.
static func latest_save_slot() -> int:
	for entry in saves():
		if not entry.damaged:
			return entry.slot
	return NO_SAVE


static func next_slot() -> int:
	var highest := 0
	for slot in _slots_on_disk():
		highest = maxi(highest, slot)
	return highest + 1


func snapshot() -> Dictionary:
	var player := get_tree().get_first_node_in_group("player") if is_inside_tree() else null
	var data := {
		"version": 3, "coding_language": coding_language, "phase": language_phase, "wand_tier": wand_tier, "materials": materials, "xp": xp,
		"level": level, "level_stat_points": level_stat_points.duplicate(),
		"known_elements": known_elements.duplicate(), "skills": skills.duplicate(), "bonus_skill_points": bonus_skill_points, "gold": gold, "spellbook": spellbook, "spell_drafts": spell_drafts.duplicate(true), "spell_recipes": spell_recipes.duplicate(true), "hint_runes": hint_runes, "potions": potions.duplicate(), "market": market.duplicate(true), "stars": stars, "flags": flags, "build_code": build_code,
		"codex": codex, "templates": templates, "loot_state": loot_state, "region_scene": region_scene,
		"region": region, "grimoire": grimoire.map(func(s): return {"name": s.name, "code": s.code}),
		"pending_chest_loot": pending_chest_loot,
		"inventory": inventory.map(func(i): return i.to_dict()),
		"equipment": get_node("/root/Equipment").to_dict(), "quests": get_node("/root/Quests").to_dict(),
		"knowledge": get_node("/root/Knowledge").to_dict(), "tutorial_step": tutorial_step,
		"time": Time.get_datetime_string_from_system(), "saved_at": Time.get_unix_time_from_system(), "game_id": game_id, "play_time": int(play_time),
	}
	if player:
		var position: Vector3 = player.get_meta("adventure_save_position", player.global_position)
		data["player"] = {"x": position.x, "z": position.z, "hp": player.hp, "mana": player.mana}
	return data


## picture = false: náhled se pořídí až později (_refresh_thumbnail).
func save_game(slot: int, save_name := "", picture := true) -> bool:
	if DirAccess.make_dir_recursive_absolute(save_dir()) != OK:
		return false
	var data := snapshot()
	# automatické a rychlé uložení si nechá jméno, které mu hráč dal (dokud patří stejné hře)
	var title := _clean_save_name(save_name)
	if slot <= 0:
		var previous := save_slot_info(slot)
		title = str(previous.save_name) if previous.game_id == game_id else ""
	if slot in AUTOSAVES.values() and not _set_aside_autosave(slot):
		push_warning("Automatické uložení přeskočeno: pozici jiné hry se nepodařilo odložit.")
		return false
	if not title.is_empty():
		data["save_name"] = title
	if not _write_save_file(save_path(slot), data):
		return false
	_store_thumbnail(slot, _capture_for(slot) if picture else null)
	saved.emit(slot)
	return true


## Autosave jiné rozehrané hry (nebo starší než 10 minut) se odsune mezi starší; drží se nejvýš 3.
## false = pozici jiné hry nejde odložit (soubor drží jiný program), takže se nesmí přepsat.
func _set_aside_autosave(slot: int) -> bool:
	var info := save_slot_info(slot)
	if not info.exists or info.damaged:
		return true
	var same_game: bool = info.game_id == game_id
	if same_game and Time.get_unix_time_from_system() - info.modified <= AUTOSAVE_KEEP_SECONDS:
		return true
	flush_thumbnails()
	# místo uvolní prázdná pozice, pak nejstarší záloha téže hry, potom hry, která jich má víc,
	# a teprve nakonec jediná záloha jiné rozehrané hry
	var free := OLD_AUTOSAVES.size() - 1
	var games := OLD_AUTOSAVES.map(func(old: int) -> String: return str(save_slot_info(old).game_id))
	for wanted: Callable in [func(id: String) -> bool: return id != "" and id == info.game_id, func(id: String) -> bool: return id != "" and games.count(id) > 1]:
		var last := -1
		for i in games.size():
			if wanted.call(games[i]):
				last = i
		if last >= 0:
			free = last
			break
	for i in OLD_AUTOSAVES.size():
		if not has_save(OLD_AUTOSAVES[i]):
			free = i
			break
	for i in range(free, 0, -1):
		if not _move_save(OLD_AUTOSAVES[i - 1], OLD_AUTOSAVES[i]):
			return same_game
	return _move_save(slot, OLD_AUTOSAVES[0]) or same_game


## Přejmenování souboru zachová čas změny, takže se nezmění řazení. false = soubor zůstal na místě.
static func _move_save(from: int, to: int) -> bool:
	if not has_save(from):
		return true
	if DirAccess.rename_absolute(save_path(from), save_path(to)) != OK:
		return false
	DirAccess.remove_absolute(thumbnail_path(to))
	if FileAccess.file_exists(thumbnail_path(from)):
		DirAccess.rename_absolute(thumbnail_path(from), thumbnail_path(to))
	return true


## Snímek herní scény bez HUD a oken. V headless režimu a mimo hru vrací null. Rozhraní se jen jednou nevykreslí;
## skrýt ho nejde, otevřené okno by přišlo o fokus uprostřed psaní nebo nákupu.
func capture_thumbnail() -> Image:
	if DisplayServer.get_name() == "headless" or not is_inside_tree() \
			or get_tree().get_first_node_in_group("game_root") == null:
		return null
	var screen := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_disable_2d(screen, true)
	RenderingServer.force_draw(false)
	var image := get_viewport().get_texture().get_image()
	RenderingServer.viewport_set_disable_2d(screen, false)
	return image


## Více automatických uložení těsně po sobě (odměna za úkol) sdílí jeden snímek.
func _capture_for(slot: int) -> Image:
	var key := "%s|%s|%d" % [game_id, region_scene, Time.get_ticks_msec() / 5000]
	if slot in AUTOSAVES.values() and key == _last_thumbnail_key and _last_thumbnail:
		return _last_thumbnail.duplicate()
	var image := capture_thumbnail()
	_last_thumbnail = image.duplicate() if image else null
	_last_thumbnail_key = key
	return image


## Bez snímku se starý náhled smaže, ať neukazuje jiné místo. Zmenšení a JPG běží mimo hlavní vlákno.
static func _store_thumbnail(slot: int, image: Image) -> void:
	flush_thumbnails()
	if image == null or image.is_empty():
		DirAccess.remove_absolute(thumbnail_path(slot))
		return
	_thumbnail_tasks.append(WorkerThreadPool.add_task(_encode_thumbnail.bind(thumbnail_path(slot), image)))


static func _encode_thumbnail(path: String, image: Image) -> void:
	image.convert(Image.FORMAT_RGB8)
	# ořez na 16:9 ze středu (okno může mít poměr 3:2 i jiný)
	var size := image.get_size()
	var crop := Vector2i(mini(size.x, size.y * 16 / 9), mini(size.y, size.x * 9 / 16))
	image = image.get_region(Rect2i((size - crop) / 2, crop))
	image.resize(THUMBNAIL_SIZE.x, THUMBNAIL_SIZE.y, Image.INTERPOLATE_BILINEAR)
	var temporary := path + ".tmp.jpg"
	if image.save_jpg(temporary, 0.85) != OK or DirAccess.rename_absolute(temporary, path) != OK:
		DirAccess.remove_absolute(temporary)


static func flush_thumbnails() -> void:
	for task in _thumbnail_tasks:
		WorkerThreadPool.wait_for_task_completion(task)
	_thumbnail_tasks.clear()


## Po příchodu do oblasti se autosave vyfotí, až je scéna opravdu vykreslená.
func _refresh_thumbnail(slot: int) -> void:
	var image := capture_thumbnail()
	if image and has_save(slot):
		_store_thumbnail(slot, image)


## F5 / F9 při hraní (game.gd volá jen bez otevřeného okna).
func quick_key(game: Node, saving: bool) -> void:
	if _region_change_pending or game.player.is_dead or game.dialog.visible:
		return
	var cs := Loc.language == "cs"
	var message := ""
	if saving:
		message = ("Rychle uloženo" if cs else "Quick saved") if save_game(QUICK_SAVE) \
			else ("Uložení se nepodařilo" if cs else "Could not save")
	elif not has_save(QUICK_SAVE):
		message = "Žádné rychlé uložení" if cs else "No quick save"
	elif load_game(QUICK_SAVE):
		return
	else:
		message = "Uložení se nepodařilo načíst" if cs else "Could not load the save"
	game.hud.show_banner(message, UiTheme.ACCENT, 1.4, 44)


static func rename_save(slot: int, new_name: String) -> bool:
	if slot < LOWEST_SLOT:
		return false
	var path := save_path(slot)
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary or not _valid_save(data):
		return false
	var title := _clean_save_name(new_name)
	if title.is_empty():
		data.erase("save_name")
	else:
		data["save_name"] = title
	if not _save_number(data.get("original_modified")) and not _save_number(data.get("saved_at")):
		data["original_modified"] = FileAccess.get_modified_time(path)
	return _write_save_file(path, data)


static func delete_save(slot: int) -> bool:
	if slot < LOWEST_SLOT or DirAccess.remove_absolute(save_path(slot)) != OK:
		return false
	flush_thumbnails()
	DirAccess.remove_absolute(thumbnail_path(slot))
	return true


static func _write_save_file(path: String, data: Dictionary) -> bool:
	var temporary := "%s.%d.%d.tmp" % [path, OS.get_process_id(), Time.get_ticks_usec()]
	var file := FileAccess.open(temporary, FileAccess.WRITE)
	if file == null:
		return false
	var written := file.store_string(JSON.stringify(data, "  ", true, true))
	file.flush()
	var write_error := file.get_error()
	file.close()
	if not written or write_error != OK or DirAccess.rename_absolute(temporary, path) != OK:
		DirAccess.remove_absolute(temporary)
		return false
	return true


func autosave(picture := true) -> void:
	if is_inside_tree() and get_tree().get_first_node_in_group("player"):
		save_game(current_autosave_slot(), "", picture)


static func has_save(slot: int) -> bool:
	return FileAccess.file_exists(save_path(slot))


## Název startovního kouzla v jazyce hry (ukládá se do pozice jako jméno slotu).
static func starter_spell_name() -> String:
	return "Ohnivá střela" if Loc.language == "cs" else "Fire Bolt"


static func _clean_save_name(value: Variant) -> String:
	if not value is String:
		return ""
	return value.replace("\r", " ").replace("\n", " ").replace("\t", " ").strip_edges().left(SAVE_NAME_LENGTH).strip_edges()


## D-175: rozepsaná kouzla z uložené pozice (staré pozice je nemají).
static func drafts_from(d: Dictionary) -> Dictionary:
	var out := {}
	var raw = d.get("spell_drafts", {})
	if raw is Dictionary:
		for k in raw:
			if raw[k] is Dictionary and raw[k].has("code"):
				out[str(k)] = {"name": str(raw[k].get("name", "")), "code": str(raw[k].code)}
	return out


## D-174: údaje o uložené pozici pro seznam Uložené hry: existuje, datum, čas, region a úroveň.
static func save_slot_info(slot: int) -> Dictionary:
	return save_file_info(save_path(slot))


static func save_file_info(path: String) -> Dictionary:
	var info := {"exists": FileAccess.file_exists(path), "damaged": false, "date": "", "time": "", "utc": false,
		"region": 0, "level": 0, "save_name": "", "coding_language": "cpp", "modified": 0,
		"day": "", "play_time": 0, "game_id": ""}
	if not info.exists:
		return info
	var json := JSON.new()   # parse_string by u poškozeného souboru psal chybu při každém otevření seznamu
	var data: Variant = json.data if json.parse(FileAccess.get_file_as_string(path)) == OK else null
	if not data is Dictionary:
		info.damaged = true
		return info
	# čas souboru je jen na celé sekundy; ruční a rychlé uložení těsně po sobě by se nedala seřadit
	info.modified = FileAccess.get_modified_time(path)
	for key in ["original_modified", "saved_at"]:
		if _save_number(data.get(key)):
			info.modified = float(data[key])
			break
	info.region = int(data.region) if _save_number(data.get("region")) else 0
	info.level = int(data.level) if _save_number(data.get("level")) else 1
	info.save_name = _clean_save_name(data.get("save_name", ""))
	info.coding_language = CodeLanguage.valid_id(data.get("coding_language"))
	info.damaged = not _valid_save(data)
	info.play_time = int(data.play_time) if _save_number(data.get("play_time")) else 0
	info.game_id = str(data.get("game_id", ""))
	var saved_time := str(data.get("time", ""))
	if saved_time.length() < 16 or saved_time[4] != "-" or saved_time[7] != "-" or saved_time[13] != ":":
		var modified := int(info.modified)
		if modified <= 0:
			return info
		saved_time = Time.get_datetime_string_from_unix_time(modified)
		info.utc = true
	var cs := Loc.language == "cs"
	info.date = "%d. %d. %s" % [saved_time.substr(8, 2).to_int(), saved_time.substr(5, 2).to_int(), saved_time.left(4)] if cs else saved_time.left(10)
	info.time = saved_time.substr(11, 5) + (" UTC" if info.utc else "")
	info.day = saved_time.left(10)
	return info


static func _valid_save(data: Dictionary) -> bool:
	for key in ["phase", "materials", "xp", "region"]:
		if not _save_number(data.get(key)):
			return false
	for key in ["loot_state", "equipment", "quests"]:
		if not data.get(key) is Dictionary:
			return false
	for key in ["spellbook", "templates", "stars", "pending_chest_loot", "knowledge"]:
		if not data.get(key, {}) is Dictionary:
			return false
	for key in ["codex", "grimoire", "inventory"]:
		if not data.get(key) is Array:
			return false
	for key in ["flags", "known_elements", "skills"]:
		if not data.get(key, []) is Array:
			return false
	for key in ["states", "progress", "solutions", "attempts", "hint_level", "test_failures"]:
		if not data.quests.get(key, {}) is Dictionary:
			return false
	if not _save_number(data.quests.get("assignments", 1)):
		return false
	for spell in data.grimoire:
		if not spell is Dictionary or not spell.get("name") is String or not spell.get("code") is String:
			return false
	if data.inventory.any(func(item): return not _valid_saved_item(item)):
		return false
	if data.equipment.values().any(func(item): return item != null and not _valid_saved_item(item)):
		return false
	for key in ["level", "bonus_skill_points", "gold", "hint_runes", "tutorial_step"]:
		if data.has(key) and not _save_number(data[key]):
			return false
	for key in ["build_code", "wand_tier"]:
		if data.has(key) and not data[key] is String:
			return false
	if not data.get("knowledge", {}).get("progress", {}) is Dictionary:
		return false
	for key in ["clock", "board_round"]:
		if not _save_number(data.get("knowledge", {}).get(key, 0)):
			return false
	if data.has("player"):
		var player_data = data.player
		if not player_data is Dictionary:
			return false
		for key in ["x", "z", "hp", "mana"]:
			if not _save_number(player_data.get(key)):
				return false
	var scene = data.get("region_scene")
	return scene is String and scene.begins_with("res://scenes/main/") and scene.ends_with(".tscn") and ResourceLoader.exists(scene, "PackedScene")


static func _valid_saved_item(item: Variant) -> bool:
	return item is Dictionary and item.get("slot", "armor") in ItemData.SLOTS and item.get("id", "") is String and \
		item.get("tier", "common") is String and item.get("name", "") is String and item.get("code", "") is String and \
		_save_number(item.get("origin_region", 0)) and _save_number(item.get("style_index", 0))


## Paměť obchodů z uložené hry; poškozený kus se zahodí, hra se kvůli němu načte dál.
static func _saved_market(saved: Variant) -> Dictionary:
	var book := {}
	if not saved is Dictionary:
		return book
	if _save_number(saved.get("rotation")):
		book.rotation = int(saved.rotation)
	for part in ["bought", "forever"]:
		var list = saved.get(part, {})
		book[part] = {}
		if list is Dictionary:
			for key in list:
				if _save_number(list[key]):
					book[part][str(key)] = int(list[key])
	return book


static func _save_number(value: Variant) -> bool:
	return (value is int or value is float) and is_finite(float(value))


## Načte data do stavu hry (scénu přepne volající – change_region).
func load_data(slot: int) -> bool:
	if not has_save(slot):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path(slot)))
	if not d is Dictionary or not _valid_save(d):
		return false
	var previous_language := coding_language
	coding_language = CodeLanguage.valid_id(d.get("coding_language"))
	if previous_language != coding_language:
		Knowledge.load_curriculum()
		Tutorial.load_curriculum(coding_language)
		Quests.load_defs(coding_language)
	reset()
	# starší uložení číslo hry nemá; náhradní zaručí, že se autosave jiné hry před přepsáním odloží
	game_id = str(d.get("game_id", "legacy-%d-%d" % [slot, FileAccess.get_modified_time(save_path(slot))]))
	play_time = float(d.play_time) if _save_number(d.get("play_time")) else 0.0
	language_phase = int(d.phase)
	materials = int(d.materials)
	xp = int(d.xp)
	level = int(d.get("level", 1))
	var saved_points = d.get("level_stat_points", {})
	if saved_points is Dictionary:
		for stat in BuildSystem.STATS:
			var value = saved_points.get(stat, 0)
			if typeof(value) in [TYPE_INT, TYPE_FLOAT]:
				level_stat_points[stat] = clampi(int(value), 0, unspent_level_stat_points())
	if d.has("known_elements"):
		known_elements = Array(d.known_elements)
		skills = Array(d.get("skills", []))
		bonus_skill_points = int(d.get("bonus_skill_points", 0))
	else:
		# starší uložená hra (před D-122): elementy odpovídající dosažené úrovni zůstanou dostupné
		for n in Skills.data.nodes:
			if n.branch == "gate" and int(n.level) <= level and not str(n.params.element) in known_elements:
				known_elements.append(str(n.params.element))
	gold = int(d.get("gold", 0))
	spellbook = d.get("spellbook", {})
	spell_drafts = drafts_from(d)
	spell_recipes.clear()
	var recipes = d.get("spell_recipes", {})
	if recipes is Dictionary:
		for key in recipes:
			if key is String and recipes[key] is String and spell_recipes.size() < 40:
				spell_recipes[key.left(48)] = recipes[key]
	hint_runes = int(d.get("hint_runes", 3))
	var saved_potions = d.get("potions", {})
	for what in potions:
		var amount = saved_potions.get(what, 0) if saved_potions is Dictionary else 0
		potions[what] = clampi(int(amount), 0, Market.POTION_LIMIT) if _save_number(amount) else 0
	market = _saved_market(d.get("market", {}))
	stars = d.get("stars", {})
	flags = d.get("flags", [])
	build_code = d.get("build_code", build_code)
	BuildSystem.apply_saved()
	codex = d.codex
	templates = d.get("templates", {})
	loot_state = d.loot_state
	pending_chest_loot = d.get("pending_chest_loot", {})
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
	get_node("/root/Knowledge").from_dict(d.get("knowledge", {}))
	tutorial_step = int(d.get("tutorial_step", -1))
	if d.has("player"):
		pending_spawn = Vector3(d.player.x, 0.0, d.player.z)
		pending_stats = {"hp": int(d.player.hp), "mana": float(d.player.mana)}
	return true


func load_game(slot: int) -> bool:
	if _region_change_pending or not load_data(slot):
		return false
	Cinematics.unlock_past()
	change_region(region_scene, pending_spawn)
	return true


## D-223: scéna regionu se ve hře otevírá jako místo v jednom světě (souřadnice zůstávají regionu).
func resolve_scene(scene: String) -> String:
	if open_world and WorldTerrain.has_sector_scene(scene):
		pending_world_sector = scene.get_file().get_basename()
		return WorldTerrain.SCENE
	return scene


## Přechod mezi regiony (s krátkým zatmavením řeší scéna hry).
func change_region(scene: String, spawn = null, save_on_arrival := false, gate_arrival := false, carried_stats := {}) -> void:
	if _region_change_pending:
		return
	_region_change_pending = true
	_change_region.call_deferred(scene, spawn, save_on_arrival, gate_arrival, carried_stats)


func _change_region(scene: String, spawn: Variant, save_on_arrival: bool, gate_arrival: bool, carried_stats: Dictionary) -> void:
	var tree := get_tree()
	var previous_spawn: Variant = pending_spawn
	var previous_stats := pending_stats
	pending_spawn = spawn
	if not carried_stats.is_empty():
		pending_stats = carried_stats
	pending_gate_arrival = gate_arrival
	tree.paused = false
	Engine.time_scale = 1.0
	var shade: ColorRect
	var transition: CanvasLayer
	if not carried_stats.is_empty() and DisplayServer.get_name() != "headless":
		transition = CanvasLayer.new()
		transition.layer = 100
		transition.process_mode = Node.PROCESS_MODE_ALWAYS
		tree.root.add_child(transition)
		shade = ColorRect.new()
		shade.color = Color("#17191c")
		shade.modulate.a = 0.0
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		transition.add_child(shade)
		shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		await shade.create_tween().tween_property(shade, "modulate:a", 1.0, 0.18).finished
	scene = resolve_scene(scene)
	tree.call_group("world_terrain", "detach")
	var error := tree.change_scene_to_file(scene)
	if error != OK:
		pending_spawn = previous_spawn
		pending_stats = previous_stats
		pending_gate_arrival = false
		_region_change_pending = false
		if transition:
			transition.queue_free()
		push_error("Nelze načíst scénu %s: %s" % [scene, error_string(error)])
		return
	await tree.scene_changed
	_region_change_pending = false
	if save_on_arrival:
		autosave(false)   # scéna ještě není vykreslená, snímek se pořídí za chvíli
		tree.create_timer(0.8).timeout.connect(_refresh_thumbnail.bind(current_autosave_slot()))
	if transition:
		var reveal := shade.create_tween()
		reveal.tween_property(shade, "modulate:a", 0.0, 0.32)
		reveal.tween_callback(transition.queue_free)
