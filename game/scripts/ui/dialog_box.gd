class_name DialogBox
extends Control
## Dialog s NPC: pergamenový pruh dole, portrét, jméno, text a volby (data/dialogs/*.json).

const NPC_NAMES := {"elder": ["Stařešina", "Elder"], "villager": ["Vesničanka", "Villager"], "merchant": ["Obchodník", "Merchant"],
	"smith": ["Kovář", "Smith"], "guard": ["Strážný", "Guard"], "monk": ["Mnich", "Monk"], "knight": ["Rytíř", "Knight"],
	"baker": ["Pekař", "Baker"], "teacher": ["Učitel magie", "Magic teacher"], "ada": ["Mistryně Ada", "Mistress Ada"],
	"board": ["Nástěnka", "Noticeboard"],
	"ranger": ["Hraničářka Vela", "Ranger Vela"], "hermit": ["Poustevník", "Hermit"], "woodcutter": ["Dřevorubec", "Woodcutter"],
	"herbalist": ["Bylinkářka", "Herbalist"], "scout": ["Zvěd u brodu", "Ford scout"],
	"sage": ["Horský mudrc Orm", "Mountain sage Orm"], "miner": ["Horník", "Miner"], "shepherd": ["Pastevkyně", "Shepherdess"],
	"builder": ["Stavitel mostů", "Bridge builder"], "pass_guard": ["Strážce průsmyku", "Pass guard"],
	"librarian": ["Knihovnice Lexa", "Librarian Lexa"], "scribe": ["Písař", "Scribe"], "alchemist": ["Alchymistka", "Alchemist"],
	"messenger": ["Posel", "Messenger"], "architect": ["Architekt", "Architect"],
	"witch": ["Čarodějnice Runa", "Witch Runa"], "fisher": ["Rybář", "Fisher"], "trader": ["Obchodník s bylinami", "Herb trader"],
	"ferryman": ["Převozník", "Ferryman"], "runesmith": ["Runař", "Runesmith"],
	"warden": ["Strážkyně Vesna", "Warden Vesna"], "cartographer": ["Kartograf", "Cartographer"], "forger": ["Kovářka haldy", "Heap smith"],
	"collector": ["Sběratel", "Collector"], "lamplighter": ["Lampář", "Lamplighter"],
	"castellan": ["Kastelánka Ilsa", "Castellan Ilsa"], "squire": ["Panoš", "Squire"], "armorer": ["Zbrojíř", "Armorer"],
	"herald": ["Hlasatel", "Herald"], "scholar": ["Učenec", "Scholar"],
	"archmage": ["Arcimág Tobiáš", "Archmage Tobias"], "apprentice": ["Učeň", "Apprentice"], "enchanter": ["Zaklínačka", "Enchantress"],
	"golemsmith": ["Kovář golemů", "Golemsmith"], "oracle": ["Věštkyně", "Oracle"],
	"keeper": ["Strážce Jádra", "Keeper of the Core"], "pilgrim": ["Poutnice", "Pilgrim"], "debugger": ["Ladička", "Debugger"],
	"chronicler": ["Kronikář", "Chronicler"], "sentinel": ["Hlídka", "Sentinel"],
	"gatekeeper": ["Strážkyně Brány", "Gatekeeper"], "forgemaster": ["Kovář Překladače", "Forgemaster"], "translator": ["Tlumočnice", "Translator"],
	"linker": ["Spojovač", "Linker"], "courier": ["Kurýr", "Courier"],
	"mayor": ["Starostka Ota", "Mayor Ota"], "notary": ["Notářka", "Notary"], "watchman": ["Strážný", "Watchman"],
	"bridgekeeper": ["Mostař", "Bridgekeeper"], "surveyor": ["Zeměměřička", "Surveyor"],
	"quartermaster": ["Správkyně skladů Mira", "Quartermaster Mira"], "clerk": ["Písař skladu", "Clerk"], "dispatcher": ["Výdejčí", "Dispatcher"],
	"accountant": ["Účetní", "Accountant"],
	"memsmith": ["Mistr kovář Brok", "Master smith Brok"], "melter": ["Tavič", "Melter"], "jeweler": ["Klenotnice", "Jeweler"], "assayer": ["Zkoušeč", "Assayer"],
	"judge": ["Soudkyně Lex", "Judge Lex"], "recorder": ["Zapisovatel", "Recorder"], "advocate": ["Advokát", "Advocate"], "bailiff": ["Soudní sluha", "Bailiff"],
	"toolmaster": ["Mistryně Ida", "Master Ida"], "mechanic": ["Mechanik", "Mechanic"], "inspector": ["Kontrolor", "Inspector"], "tester": ["Zkoušečka strojů", "Tester"],
	"dean": ["Děkanka Moderna", "Dean Moderna"], "lecturer": ["Docent", "Lecturer"], "student": ["Studentka", "Student"], "examiner": ["Zkoušející", "Examiner"],
	"grandmaster": ["Velmistr Rady", "Grandmaster of the Council"], "artisan": ["Mistrová Vela", "Artisan Vela"]}

var npc := ""
var sprite_name := ""
var _text: Label
var _name: Label
var _portrait: TextureRect
var _choices: VBoxContainer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	Hud.place(panel, Control.PRESET_CENTER_BOTTOM, Vector2(-760, -330), Vector2(1520, 210))
	add_child(panel)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	panel.add_child(row)
	_portrait = TextureRect.new()
	_portrait.custom_minimum_size = Vector2(140, 140)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	row.add_child(_portrait)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(col)
	_name = Label.new()
	_name.add_theme_color_override("font_color", Color("#7a1f2b"))
	col.add_child(_name)
	_text = Label.new()
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.add_theme_color_override("font_color", UiTheme.INK)
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(_text)
	_choices = VBoxContainer.new()
	_choices.custom_minimum_size = Vector2(380, 0)
	row.add_child(_choices)


func start(p_npc: String, p_sprite: String) -> void:
	npc = p_npc
	sprite_name = p_sprite
	var at := AtlasTexture.new()
	at.atlas = load("res://assets/sprites/characters/%s.png" % p_sprite)
	at.region = Rect2(13, 8, 38, 38)
	_portrait.texture = at
	var names: Array = NPC_NAMES.get(npc, [npc, npc])
	_name.text = names[0] if Loc.language == "cs" else names[1]
	show_node(Quests.pick_node(npc))


func show_node(node: Dictionary) -> void:
	if node.is_empty():
		close()
		return
	visible = true
	get_tree().paused = true
	var text := str(node.get(Loc.language, node.get("cs", "")))
	if text.contains("{missing}"):
		text = text.replace("{missing}", Knowledge.missing_text(Knowledge.boss_ready(str(node.get("boss", "r1_boss"))).missing))
	_text.text = text
	for c in _choices.get_children():
		c.queue_free()
	var choices: Array = node.get("choices", [])
	if choices.is_empty():
		choices = [{"cs": "…", "en": "…", "next": ""}]
	for ch in choices:
		var b := Button.new()
		b.text = str(ch.get(Loc.language, ch.get("cs", "")))
		b.pressed.connect(_choose.bind(ch))
		_choices.add_child(b)
	_choices.get_child(0).grab_focus.call_deferred()


func choose(index: int) -> void:
	var choices: Array = Quests.pick_node(npc).get("choices", [])
	if index < choices.size():
		_choose(choices[index])


func _choose(ch: Dictionary) -> void:
	var next: String = ch.get("next", "")
	close()
	if ch.has("action"):
		Quests.run_actions(ch.action)
	if next != "":
		show_node(Quests.node_by_id(npc, next))


func close() -> void:
	if visible:
		visible = false
		get_tree().paused = false


func _input(event: InputEvent) -> void:
	if visible and event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		close()
		get_viewport().set_input_as_handled()
