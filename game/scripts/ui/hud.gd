class_name Hud
extends Control
## HUD: HP, mana, rychlé sloty kouzel, herní konzole (print + chyby).

signal character_stats_requested
signal camera_perspective_requested

var _perspective_button: Button

var player: Player
var map_available := false
var _hp_bar: ProgressBar
var _mana_bar: ProgressBar
var _hp_label: Label
var _mana_label: Label
var _level_label: Label
var _portrait_texture: AtlasTexture
var _slots: Array = []
var _hp_ghost: ProgressBar
var _hint_age := 0.0
var _hint_hovered := false
var _hint_expanded := true
var _fit_hint: Callable
## D-181: element (pořadí enumu Element) → ikona v atlasu element_icons
const ELEMENT_ICON := [11, 1, 2, 3, 4, 7, 8, 9, 10]
const ICON_EMPTY := 0
const ICON_LOCKED := 12
var _hint: Label
var _combat_tip := ""
var _log: RichTextLabel
const LOG_WIDTH := 560.0
var _log_lines: Array[String] = []
const MAX_LOG := 7


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UiTheme.get_theme()

	# --- portrét + HP/mana vlevo dole (jako ve vzoru, středověké železo)
	var portrait_box := Control.new()
	place(portrait_box, Control.PRESET_BOTTOM_LEFT, Vector2(20, -150), Vector2(520, 130))
	add_child(portrait_box)
	var face := TextureRect.new()
	var at := AtlasTexture.new()
	at.atlas = load("res://assets/sprites/characters/player.png")
	at.region = Rect2(13, 8, 38, 38)
	face.texture = at
	_portrait_texture = at
	face.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.position = Vector2(22, 20)
	face.size = Vector2(84, 84)
	var frame := TextureRect.new()
	frame.texture = UiTheme.ui_texture("portrait_frame", 2)
	frame.position = Vector2(0, 0)
	frame.size = Vector2(128, 128)
	portrait_box.add_child(frame)
	portrait_box.add_child(face)   # obličej až nad tmavým středem rámečku
	# D-181: „stín“ ztraceného zdraví – světlý pruh, který po zásahu pomalu dojede za skutečným HP
	_hp_ghost = _make_bar(Color("#f3d2b0"), Vector2(290, 34))
	_hp_ghost.position = Vector2(132, 26)
	portrait_box.add_child(_hp_ghost)
	_hp_bar = _make_bar(UiTheme.HP, Vector2(290, 34))
	_hp_bar.position = Vector2(132, 26)
	_hp_bar.add_theme_stylebox_override("background", StyleBoxEmpty.new())
	portrait_box.add_child(_hp_bar)
	_mana_bar = _make_bar(UiTheme.MANA, Vector2(250, 28))
	_mana_bar.position = Vector2(132, 66)
	portrait_box.add_child(_mana_bar)
	_hp_label = Label.new()
	_hp_label.position = Vector2(146, 30)
	portrait_box.add_child(_hp_label)
	_mana_label = Label.new()
	_mana_label.position = Vector2(146, 67)
	_mana_label.add_theme_font_size_override("font_size", 22)
	portrait_box.add_child(_mana_label)

	_level_label = Label.new()
	_level_label.position = Vector2(132, 99)
	_level_label.add_theme_color_override("font_color", UiTheme.ACCENT)
	_level_label.add_theme_color_override("font_outline_color", Color("#161720"))
	_level_label.add_theme_constant_override("outline_size", 5)
	portrait_box.add_child(_level_label)
	_show_level(GameState.level)
	GameState.level_up.connect(_show_level)
	# tlačítka vedle úrovně v řadě: pevná pozice přepínače pohledu překrývala konec „Statistiky“
	var link_row := HBoxContainer.new()
	link_row.position = Vector2(265, 96)
	link_row.add_theme_constant_override("separation", 6)
	portrait_box.add_child(link_row)
	var stats_button := Button.new()
	stats_button.focus_mode = Control.FOCUS_NONE
	stats_button.flat = true   # D-194: tichý odkaz u úrovně místo samostatného tlačítka
	stats_button.add_theme_color_override("font_color", UiTheme.DIM)
	stats_button.add_theme_color_override("font_hover_color", UiTheme.ACCENT)
	stats_button.text = "Statistiky" if Loc.language == "cs" else "Stats"
	stats_button.tooltip_text = ("Otevři statistiky (%s)" if Loc.language == "cs" else "Open stats (%s)") % Controls.key_caption("character_stats")
	stats_button.pressed.connect(character_stats_requested.emit)
	link_row.add_child(stats_button)

	_perspective_button = Button.new()
	_perspective_button.name = "CameraPerspective"
	_perspective_button.focus_mode = Control.FOCUS_NONE
	_perspective_button.pressed.connect(camera_perspective_requested.emit)
	link_row.add_child(_perspective_button)
	show_camera_perspective(Settings.first_person)

	# --- sloty kouzel vpravo dole
	var slot_row := HBoxContainer.new()
	slot_row.name = "Slots"
	place(slot_row, Control.PRESET_BOTTOM_RIGHT, Vector2(-860, -110), Vector2(840, 92))
	slot_row.alignment = BoxContainer.ALIGNMENT_END
	slot_row.add_theme_constant_override("separation", 8)
	add_child(slot_row)
	for i in GameState.SLOT_COUNT:
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", UiTheme.iron_style())
		p.custom_minimum_size = Vector2(200, 88)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		var head := HBoxContainer.new()
		var icon := TextureRect.new()
		icon.name = "ElementIcon"
		var ia := AtlasTexture.new()
		ia.atlas = UiTheme.ui_texture("element_icons", 2)
		ia.region = Rect2(32, 0, 32, 32)
		icon.texture = ia
		icon.custom_minimum_size = Vector2(32, 32)
		head.add_child(icon)
		var key := Label.new()
		key.add_theme_color_override("font_color", UiTheme.ACCENT)
		head.add_child(key)
		var spell_type := Label.new()
		spell_type.add_theme_color_override("font_color", UiTheme.ACCENT)
		head.add_child(spell_type)
		var title := Label.new()
		title.clip_text = true
		title.custom_minimum_size = Vector2(170, 0)
		v.add_child(head)
		v.add_child(title)
		p.add_child(v)
		# D-181: cooldown jako tmavá clona, která se stahuje odspodu nahoru
		var shade := ProgressBar.new()
		shade.name = "Cooldown"
		shade.show_percentage = false
		shade.fill_mode = ProgressBar.FILL_BOTTOM_TO_TOP
		shade.max_value = 1.0
		shade.value = 0.0
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		shade.add_theme_stylebox_override("background", StyleBoxEmpty.new())
		var shade_fill := StyleBoxFlat.new()
		shade_fill.bg_color = Color(0.02, 0.02, 0.06, 0.62)
		shade.add_theme_stylebox_override("fill", shade_fill)
		p.add_child(shade)
		slot_row.add_child(p)
		_slots.append({"panel": p, "title": title, "key": key, "type": spell_type, "icon": ia, "shade": shade, "cd_max": 0.0})

	var fit_bottom := func():
		if not is_inside_tree():
			return
		var slot_width := slot_row.get_combined_minimum_size().x
		var width := get_viewport_rect().size.x
		var factor := clampf((width - 52.0) / (540.0 + slot_width), 0.05, 1.0)
		portrait_box.pivot_offset.y = portrait_box.size.y
		portrait_box.scale = Vector2.ONE * factor
		slot_row.pivot_offset = slot_row.size
		slot_row.scale = Vector2.ONE * factor
	resized.connect(fit_bottom)
	slot_row.resized.connect(fit_bottom)
	slot_row.minimum_size_changed.connect(fit_bottom, CONNECT_DEFERRED)
	fit_bottom.call()

	# --- herní konzole (výstup print a chyby) vlevo nad portrétem
	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# D-194: panel jen tak vysoký jako text, roste nahoru a po chvíli zmizí (dřív velký prázdný box navždy)
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(20, -180), Vector2(LOG_WIDTH, 10))
	_log.fit_content = true
	_log.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_log.custom_minimum_size.y = 0
	_log.visible = false
	add_child(_log)
	_log_timer = Timer.new()
	_log_timer.one_shot = true
	_log_timer.wait_time = LOG_SECONDS
	_log_timer.timeout.connect(_fade_log)
	add_child(_log_timer)

	_hint = Label.new()
	# D-181: tmavý poloprůhledný podklad – nápověda je čitelná i na světlé zemi (Hory, Město)
	var hint_bg := StyleBoxFlat.new()
	hint_bg.bg_color = Color(0.05, 0.04, 0.08, 0.55)
	hint_bg.set_corner_radius_all(4)
	hint_bg.content_margin_left = 10
	hint_bg.content_margin_right = 10
	hint_bg.content_margin_top = 3
	hint_bg.content_margin_bottom = 3
	_hint.add_theme_stylebox_override("normal", hint_bg)
	_hint.add_theme_color_override("font_color", UiTheme.TEXT)
	_hint.add_theme_color_override("font_outline_color", Color("#161720"))
	_hint.add_theme_constant_override("outline_size", 5)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.mouse_filter = Control.MOUSE_FILTER_PASS
	_hint.mouse_entered.connect(func(): _hint_hovered = true)
	_hint.mouse_exited.connect(func(): _hint_hovered = false)
	add_child(_hint)
	Controls.keyboard_changed.connect(_refresh_shortcuts)
	var fit_hint := func():
		var width := clampf(get_viewport_rect().size.x - 28.0, 1.0, 520.0 if map_available else 680.0)
		# D-181: podklad jen tak široký jako text (ne pruh přes půl obrazovky)
		var font := _hint.get_theme_font("font")
		if font:
			var text_width := font.get_string_size(_hint.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _hint.get_theme_font_size("font_size")).x + 24.0
			width = minf(width, text_width)
		var top := 108.0 if map_available else 52.0
		if map_available:
			_hint.add_theme_font_size_override("font_size", 22)   # D-194: pixelové písmo pod 22 px se zmenší na polovinu
		else:
			top = clampf(get_viewport_rect().size.y * 0.075, 12.0, 52.0)
			_hint.add_theme_font_size_override("font_size", clampi(roundi(width / 34.0), 12, 24))
		place(_hint, Control.PRESET_TOP_RIGHT, Vector2(-width - 14.0, top), Vector2(width, 26))
	resized.connect(fit_hint)
	_fit_hint = fit_hint
	fit_hint.call()
	_hint.minimum_size_changed.connect(func(): _hint.size.y = _hint.get_minimum_size().y)
	_refresh_shortcuts()
	GameState.grimoire_changed.connect(_on_grimoire_changed)
	_refresh_slots()


func _on_grimoire_changed(_slot: int) -> void:
	_refresh_slots()


func _show_level(level: int) -> void:
	_level_label.text = ("Úroveň %d" if Loc.language == "cs" else "Level %d") % level


func _refresh_shortcuts() -> void:
	if not _combat_tip.is_empty():
		_hint.text = _combat_tip
	elif _hint_expanded:
		_hint.text = ("%s grimoár   %s příručka" if Loc.language == "cs" else "%s grimoire   %s guide") % [
			Controls.key_caption("open_editor"), Controls.key_caption("guide_book")]
	else:
		_hint.text = "Zkratky" if Loc.language == "cs" else "Shortcuts"
	_hint.tooltip_text = _keyboard_hint() if _combat_tip.is_empty() else ""
	if _fit_hint.is_valid():
		_fit_hint.call()
	_refresh_slots()


func set_combat_tip(text: String) -> void:
	if _combat_tip == text:
		return
	_combat_tip = text
	_refresh_shortcuts()


func _keyboard_hint() -> String:
	var spell_keys: PackedStringArray = []
	for i in range(1, 5):
		spell_keys.append(Controls.key_caption("cast_%d" % i))
	var labels := "%s grimoár  %s kouzla  %s úskok  %s skok  %s hack  ·  Myš pohled · Ctrl kurzor" if Loc.language == "cs" else "%s grimoire  %s spells  %s dash  %s jump  %s hack  ·  Mouse look · Ctrl cursor"
	var hint := labels % [Controls.key_caption("open_editor"), "/".join(spell_keys), Controls.key_caption("dash"),
		Controls.key_caption("jump"), Controls.key_caption("hack")]
	hint += "  %s %s" % [Controls.key_caption("toggle_perspective"), "změna pohledu" if Loc.language == "cs" else "camera view"]
	if map_available:
		hint += "  %s %s" % [Controls.key_caption("toggle_map"), "mapa" if Loc.language == "cs" else "map"]
	hint += "  %s %s" % [Controls.key_caption("guide_book"), "příručka" if Loc.language == "cs" else "guide"]
	return hint


func shortcut_hint() -> Label:
	return _hint


## Umístí prvek ke kotvě (offsety relativně ke kotvě).
func show_camera_perspective(first_person: bool) -> void:
	var alternate_view: String
	if Loc.language == "cs":
		_perspective_button.text = "1. osoba" if first_person else "3. osoba"
		alternate_view = "Přepnout na %s osobu. Ctrl uvolní kurzor." % ("3." if first_person else "1.")
	else:
		_perspective_button.text = "1st person" if first_person else "3rd person"
		alternate_view = "Switch to %s person. Ctrl releases the cursor." % ("third" if first_person else "first")
	_perspective_button.tooltip_text = alternate_view


static func place(c: Control, preset: int, offset: Vector2, size: Vector2) -> void:
	c.set_anchors_preset(preset)
	c.offset_left = offset.x
	c.offset_top = offset.y
	c.offset_right = offset.x + size.x
	c.offset_bottom = offset.y + size.y


func bind_player(p: Player) -> void:
	player = p
	p.caster.message.connect(log_message)
	p.stats_changed.connect(_refresh_stats)
	p.appearance_changed.connect(_refresh_player_portrait)
	_refresh_player_portrait()
	_refresh_stats()


func _refresh_player_portrait() -> void:
	var idle := player.sprite.sprite_frames.get_frame_texture("idle_down", 0) as AtlasTexture
	if idle:
		_portrait_texture.atlas = idle.atlas


func _make_bar(color: Color, size_px := Vector2(220, 18)) -> ProgressBar:
	var b := ProgressBar.new()
	b.size = size_px
	b.custom_minimum_size = size_px
	b.show_percentage = false
	b.add_theme_stylebox_override("fill", UiTheme.bar_fill(color))
	return b


func _refresh_stats() -> void:
	if not player:
		return
	_hp_bar.max_value = player.max_hp
	_hp_bar.value = player.hp
	_hp_label.text = "%d/%d" % [player.hp, player.max_hp] + (("  +%d štít" if Loc.language == "cs" else "  +%d shield") % player.shield_points if player.shield_points > 0 else "")
	_mana_bar.max_value = player.max_mana
	_mana_bar.value = player.mana
	_mana_label.text = "%d/%d" % [int(player.mana), player.max_mana]


func _refresh_slots() -> void:
	for i in _slots.size():
		var s: SpellData = GameState.grimoire[i]
		var locked := i >= GameState.wand_slot_count()
		var types := SpellRules.slot_types(GameState.wand_tier)
		var tname := SpellRules.type_name(types[i]) if i < types.size() else ""
		_slots[i].title.visible = not locked
		_slots[i].panel.custom_minimum_size = Vector2(62, 54) if locked else Vector2(200, 88)
		_slots[i].title.text = s.name if not s.is_empty() else ("volný slot" if Loc.language == "cs" else "empty slot")
		_slots[i].icon.region = Rect2(slot_icon(s, locked) * 32, 0, 32, 32)
		_slots[i].panel.self_modulate = Color(0.6, 0.6, 0.66) if locked else Color.WHITE
		var key := Controls.key_caption("cast_%d" % (i + 1))
		_slots[i].key.text = " " + key if not locked else ""
		_slots[i].type.visible = not locked
		_slots[i].type.text = tname
		_slots[i].panel.tooltip_text = ("Zamčený slot · " if Loc.language == "cs" else "Locked slot · ") + key if locked else ""
		var color := UiTheme.DIM if locked or s.is_empty() else (UiTheme.TEXT if s.ok else UiTheme.ERROR)
		_slots[i].title.add_theme_color_override("font_color", color)


## Index ikony ve slotu: zámek, prázdný slot, nebo element první střely kouzla.
static func slot_icon(s: SpellData, locked: bool) -> int:
	if locked:
		return ICON_LOCKED
	if s == null or s.is_empty():
		return ICON_EMPTY
	var element := int(s.analysis.get("element", -1))
	return ELEMENT_ICON[element] if element >= 0 and element < ELEMENT_ICON.size() else ICON_EMPTY


func _process(delta: float) -> void:
	if not player:
		return
	_mana_bar.value = player.mana
	_mana_label.text = "%d/%d" % [int(player.mana), player.max_mana]
	if _hp_ghost.value < _hp_bar.value or _hp_ghost.max_value != _hp_bar.max_value:
		_hp_ghost.max_value = _hp_bar.max_value
		_hp_ghost.value = _hp_bar.value
	elif _hp_ghost.value > _hp_bar.value:
		_hp_ghost.value = move_toward(_hp_ghost.value, _hp_bar.value, maxf(4.0, _hp_bar.max_value * 0.35) * delta)
	for i in _slots.size():
		var cd: float = player.caster.cooldowns[i]
		var slot: Dictionary = _slots[i]
		if cd > slot.cd_max or cd <= 0.0:
			slot.cd_max = cd
		slot.shade.value = cd / slot.cd_max if slot.cd_max > 0.0 else 0.0
		slot.panel.modulate = Color(1, 1, 1, 0.8 if cd > 0.0 else 1.0)
	# nápověda: po minutě hraní ustoupí do pozadí (zůstane čitelná, ale neruší); bojová rada svítí naplno
	_hint_age += delta
	var expanded := _hint_age < 12.0
	if _hint_expanded != expanded:
		_hint_expanded = expanded
		_refresh_shortcuts()
	_hint.modulate.a = 1.0 if not _combat_tip.is_empty() or _hint_expanded or _hint_hovered else 0.7


func log_message(text: String, kind := "info") -> void:
	var color: String = {"print": "#9bd45c", "warning": "#f7a33b", "error": "#ff7b5c", "info": "#fff0c8"}.get(kind, "#fff0c8")
	var prefix := "> " if kind == "print" else ""
	_log_lines.append("[color=%s]%s%s[/color]" % [color, prefix, text.replace("[", "[lb]")])
	while _log_lines.size() > MAX_LOG:
		_log_lines.pop_front()
	_log.clear()
	_log.append_text("\n".join(_log_lines))
	_log.visible = true
	_log.modulate.a = 1.0
	if _log_tween:
		_log_tween.kill()
	_log_timer.start(LOG_SECONDS if kind != "print" else LOG_SECONDS * 2.0)


const LOG_SECONDS := 7.0
var _log_timer: Timer
var _log_tween: Tween


## Levý okraj lišty kouzel na obrazovce (ruka s holí v první osobě se drží vlevo od ní), bez slotů INF.
func slots_left() -> float:
	var left := INF
	for slot in _slots:
		var panel: Control = slot.panel
		if panel.is_visible_in_tree():
			left = minf(left, panel.get_global_rect().position.x)
	return left


## V první osobě končí log zpráv před levou rukou (dřív ji při sesílání překrýval); INF = plná šířka.
func set_log_limit(right_x: float) -> void:
	var width := LOG_WIDTH if right_x == INF else clampf(right_x - _log.offset_left - 12.0, 320.0, LOG_WIDTH)
	if not is_equal_approx(_log.offset_right - _log.offset_left, width):
		_log.offset_right = _log.offset_left + width


func _fade_log() -> void:
	_log_tween = create_tween()
	_log_tween.tween_property(_log, "modulate:a", 0.0, 0.8)
	_log_tween.tween_callback(func(): _log.visible = false; _log_lines.clear())


var _prompt: Label
var _banner: Label
var _banner_tween: Tween


## Velký nápis uprostřed obrazovky (např. „Kouzlo rozbito!“), na pár sekund.
func show_banner(text: String, color := UiTheme.ACCENT, seconds := 2.5, font_size := 66) -> void:
	if _banner == null:
		_banner = Label.new()
		_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_banner.add_theme_color_override("font_outline_color", Color("#1a0f0a"))
		_banner.add_theme_constant_override("outline_size", 14)
		place(_banner, Control.PRESET_CENTER_TOP, Vector2(-700, 118), Vector2(1400, 80))
		add_child(_banner)
	_banner.text = text
	_banner.add_theme_font_size_override("font_size", font_size)
	_banner.add_theme_color_override("font_color", color)
	_banner.modulate.a = 1.0
	_banner.scale = Vector2.ONE
	if _banner_tween:
		_banner_tween.kill()
	_banner_tween = create_tween()
	_banner_tween.tween_interval(seconds)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.5)


func banner_text() -> String:
	return _banner.text if _banner and _banner.modulate.a > 0.01 else ""


## Nápověda k interakci („[E] Mluvit“) dole uprostřed.
func set_prompt(text: String) -> void:
	if _prompt == null:
		_prompt = Label.new()
		_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_prompt.add_theme_color_override("font_color", UiTheme.ACCENT)
		_prompt.add_theme_color_override("font_shadow_color", Color.BLACK)
		_prompt.add_theme_constant_override("shadow_offset_x", 2)
		_prompt.add_theme_constant_override("shadow_offset_y", 2)
		_prompt.add_theme_font_size_override("font_size", 33)
		place(_prompt, Control.PRESET_CENTER_BOTTOM, Vector2(-300, -260), Vector2(600, 40))
		add_child(_prompt)
	_prompt.text = text.replace("[E]", "[%s]" % Controls.key_caption("interact"))


func console_text() -> String:
	return _log.get_parsed_text()
