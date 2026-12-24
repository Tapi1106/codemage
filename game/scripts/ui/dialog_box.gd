class_name DialogBox
extends Control
## Dialog s NPC: pergamenový pruh dole, portrét, jméno, text a volby (data/dialogs/*.json).

const NPC_NAMES := {"elder": ["Stařešina", "Elder"], "villager": ["Vesničanka", "Villager"], "merchant": ["Obchodník", "Merchant"],
	"smith": ["Kovář", "Smith"], "guard": ["Strážný", "Guard"], "monk": ["Mnich", "Monk"], "knight": ["Rytíř", "Knight"],
	"baker": ["Pekař", "Baker"], "teacher": ["Učitel magie", "Magic teacher"], "ada": ["Mistryně Ada", "Mistress Ada"],
	"board": ["Nástěnka", "Noticeboard"],
	"meadow_patrol": ["Luční hlídka", "Meadow Patrol"], "road_mender": ["Cestářka", "Road Mender"],
	"field_keeper": ["Správce polní svatyně", "Field Shrine Keeper"],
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

signal shop_requested(vendor: String)

var npc := ""
var sprite_name := ""
var _text: Label
var _name: Label
var _portrait: TextureRect
var _choices: VBoxContainer
var _first_choice: Button
var _panel: PanelContainer
var _scroll: ScrollContainer
var _reveal: Button
var _revealed := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	add_child(_panel)
	resized.connect(_place_panel)
	# portrét vlevo; vpravo jméno, replika a pod ní svislá nabídka odpovědí (D-266)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	_panel.add_child(row)
	var frame := PanelContainer.new()
	var back := StyleBoxFlat.new()
	back.bg_color = Color(UiTheme.INK, 0.12)
	back.border_color = UiTheme.LINE
	back.set_border_width_all(3)
	back.set_content_margin_all(6)
	back.anti_aliasing = false
	frame.add_theme_stylebox_override("panel", back)
	frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(frame)
	_portrait = TextureRect.new()
	_portrait.custom_minimum_size = Vector2(140, 140)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	frame.add_child(_portrait)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 6)
	row.add_child(col)
	_name = Label.new()
	_name.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	_name.add_theme_color_override("font_color", Color("#7a1f2b"))
	col.add_child(_name)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.get_v_scroll_bar().focus_mode = Control.FOCUS_ALL
	col.add_child(_scroll)
	_text = Label.new()
	_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING
	_text.add_theme_color_override("font_color", UiTheme.INK)
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_text)
	_text.resized.connect(_place_panel, CONNECT_DEFERRED)
	_reveal = Button.new()
	_reveal.size_flags_horizontal = Control.SIZE_SHRINK_END
	_reveal.pressed.connect(_finish_reveal)
	col.add_child(_reveal)
	_choices = VBoxContainer.new()
	_choices.add_theme_constant_override("separation", 2)
	col.add_child(_choices)
	set_process(false)
	_place_panel()


## Výška podle obsahu: replika a odpovědi, delší text se posouvá.
func _place_panel() -> void:
	var viewport := get_viewport_rect().size
	var width := minf(1200.0, viewport.x - 36.0)
	var bottom := clampf(viewport.y * 0.18, 92.0, 160.0)
	var portrait_size := clampf(width * 0.12, 64.0, 150.0)
	_portrait.custom_minimum_size = Vector2(portrait_size, portrait_size)
	var line := float(_text.get_line_height())
	var wanted := maxf(line, _text.get_line_count() * (line + _text.get_theme_constant("line_spacing")))
	_scroll.custom_minimum_size.y = 0.0
	var rest := _panel.get_combined_minimum_size().y
	var room := maxf(line * 2.0, viewport.y - bottom - 24.0 - rest)
	_scroll.custom_minimum_size.y = minf(wanted, room)
	var height := maxf(portrait_size + 60.0, _panel.get_combined_minimum_size().y)
	Hud.place(_panel, Control.PRESET_CENTER_BOTTOM, Vector2(-width / 2.0, -bottom - height), Vector2(width, height))


## D-195: „hlas“ postavy – krátké slabiky při vypisování textu (výška podle postavy, jako v RPG).
static func voice_for(sprite: String) -> String:
	var low := ["elder", "smith", "guard", "knight", "merchant", "monk"]
	var high := ["villager", "ada", "baker"]
	for k in low:
		if sprite.contains(k):
			return "voice_low"
	for k in high:
		if sprite.contains(k):
			return "voice_high"
	return "voice_mid"


var _syllable := 0


func _process(delta: float) -> void:
	var before := int(_revealed)
	_revealed += delta * Settings.dialogue_speed
	_text.visible_characters = int(_revealed)
	if int(_revealed) / 3 != before / 3:
		var ch := _text.text.substr(mini(int(_revealed), _text.text.length() - 1), 1)
		if ch.strip_edges() != "" and ".,!?…–".find(ch) < 0:
			_syllable += 1
			Audio.play_sfx(voice_for(sprite_name), -14.0, 0.92 + 0.16 * float((_syllable * 7) % 5) / 4.0)
	if _revealed >= _text.get_total_character_count() or Settings.dialogue_speed <= 0:
		_finish_reveal()


func _finish_reveal() -> void:
	var move_focus := _reveal.has_focus()
	_text.visible_characters = -1
	_reveal.hide()
	set_process(false)
	_place_panel.call_deferred()
	if move_focus:
		_focus_dialog()


func _focus_dialog() -> void:
	if not is_inside_tree() or not visible:
		return
	var target := _reveal if _reveal.visible else _first_choice
	if is_instance_valid(target):
		target.grab_focus()


func start(p_npc: String, p_sprite: String, speaker := "") -> void:
	npc = p_npc
	sprite_name = p_sprite
	var at := AtlasTexture.new()
	at.atlas = load("res://assets/sprites/characters/%s.png" % p_sprite)
	at.region = Rect2(13, 8, 38, 38)
	_portrait.texture = at
	var names: Array = NPC_NAMES.get(npc, [npc, npc])
	_name.text = speaker if not speaker.is_empty() else str(names[0] if Loc.language == "cs" else names[1])
	var node := Quests.pick_node(npc)
	if node.is_empty() and npc in GearShop.VENDORS:
		node = {"cs": "Podívej se, jakou mám výstroj.", "en": "Have a look at my gear."}
	show_node(node)


func show_node(node: Dictionary) -> void:
	if node.is_empty():
		close()
		return
	visible = true
	get_tree().paused = true
	var text := str(node.get(Loc.language, node.get("cs", "")))
	if text.contains("{missing}"):
		text = text.replace("{missing}", Knowledge.missing_text(Knowledge.boss_ready(str(node.get("boss", "r1_boss"))).missing))
	_text.add_theme_font_size_override("font_size", Settings.dialogue_font_size)
	_text.text = text
	_scroll.scroll_vertical = 0
	_revealed = 0.0
	var animate := Settings.dialogue_speed > 0 and not text.is_empty()
	_text.visible_characters = 0 if animate else -1
	_reveal.text = Loc.t("ui.dialogue_reveal")
	_reveal.visible = animate
	set_process(animate)
	_first_choice = null
	for c in _choices.get_children():
		c.hide()
		c.queue_free()
	var choices: Array = node.get("choices", [])
	if choices.is_empty():
		choices = [{"cs": "…", "en": "…", "next": ""}]
	for ch in choices:
		var b := Button.new()
		b.text = str(ch.get(Loc.language, ch.get("cs", "")))
		b.pressed.connect(_choose.bind(ch))
		_add_choice(b)
		if _first_choice == null:
			_first_choice = b
	if npc in GearShop.VENDORS:
		var shop := Button.new()
		shop.text = "Prohlédnout výstroj" if Loc.language == "cs" else "Browse gear"
		shop.pressed.connect(func():
			close()
			shop_requested.emit(npc))
		_add_choice(shop)
		if _first_choice == null:
			_first_choice = shop
	_place_panel.call_deferred()
	_focus_dialog.call_deferred()


## Odpověď jako řádek svislé nabídky na pergamenu; šipky vybírají, Enter potvrdí.
func _add_choice(b: Button) -> void:
	UiTheme.style_row(b)
	b.text = "> " + b.text
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_choices.add_child(b)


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
		set_process(false)
		GameWindow.resume(get_tree())


func _input(event: InputEvent) -> void:
	if visible and (event.is_action_pressed("pause") or (event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE)):
		close()
		get_viewport().set_input_as_handled()
