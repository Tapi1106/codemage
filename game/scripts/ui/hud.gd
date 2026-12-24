class_name Hud
extends Control
## HUD: HP, mana, rychlé sloty kouzel, herní konzole (print + chyby).

signal character_stats_requested
signal camera_perspective_requested
signal layout_changed

var _perspective_button: Button

var player: Player
var map_available := false
var _hp_bar: ProgressBar
var _mana_bar: ProgressBar
var _hp_label: Label
var _mana_label: Label
var _level_label: Label
var _xp_bar: ProgressBar
var _shown_xp := -1
var _hp_warning := false
var layout: Dictionary
var _slot_row: GridContainer
var _vitals: PanelContainer
var _face: TextureRect
var _log_right := INF
var _banner_font_size := 66
var _stats_button: Button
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
const EDGE := 18.0
const COLUMN_GAP := 12.0
const LOG_WIDTH := 560.0
var _log_lines: Array[String] = []
const MAX_LOG := 7


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UiTheme.get_theme()

	_build_vitals()

	_slot_row = GridContainer.new()
	_slot_row.name = "Slots"
	_slot_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_slot_row.add_theme_constant_override("h_separation", 6)
	_slot_row.add_theme_constant_override("v_separation", 6)
	add_child(_slot_row)
	for i in GameState.SLOT_COUNT:
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", hud_frame())
		p.size_flags_horizontal = Control.SIZE_SHRINK_END
		p.size_flags_vertical = Control.SIZE_SHRINK_END
		p.mouse_filter = Control.MOUSE_FILTER_PASS
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var head := HBoxContainer.new()
		head.mouse_filter = Control.MOUSE_FILTER_IGNORE
		head.add_theme_constant_override("separation", 6)
		var icon := TextureRect.new()
		icon.name = "ElementIcon"
		var ia := AtlasTexture.new()
		ia.atlas = UiTheme.ui_texture("element_icons", 2)
		ia.region = Rect2(32, 0, 32, 32)
		icon.texture = ia
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icon.custom_minimum_size = Vector2(32, 32)
		head.add_child(icon)
		var key := _label(UiTheme.ACCENT)
		key.custom_minimum_size.x = 34
		key.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		key.add_theme_stylebox_override("normal", vital_track())
		key.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		head.add_child(key)
		var spell_type := _label(UiTheme.DIM)
		spell_type.custom_minimum_size.x = 62
		spell_type.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		head.add_child(spell_type)
		var title := _label(UiTheme.TEXT)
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
		_slot_row.add_child(p)
		_slots.append({"panel": p, "title": title, "key": key, "type": spell_type, "icon": ia, "shade": shade, "cd_max": 0.0})

	_slot_row.minimum_size_changed.connect(_fit_slots, CONNECT_DEFERRED)

	# --- herní konzole (výstup print a chyby) vlevo nad portrétem
	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# D-194: panel jen tak vysoký jako text, roste nahoru a po chvíli zmizí (dřív velký prázdný box navždy)
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(EDGE, -144), Vector2(LOG_WIDTH, 0))
	_log.add_theme_stylebox_override("normal", hud_frame(10))
	_log.scroll_active = true
	_log.custom_minimum_size.y = 0
	_log.visible = false
	add_child(_log)
	_log_timer = Timer.new()
	_log_timer.one_shot = true
	_log_timer.wait_time = LOG_SECONDS
	_log_timer.timeout.connect(_fade_log)
	add_child(_log_timer)

	_hint = Label.new()
	_hint.name = "ShortcutHint"
	_hint.add_theme_stylebox_override("normal", hud_frame())
	_hint.add_theme_color_override("font_color", UiTheme.DIM)
	_hint.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.mouse_filter = Control.MOUSE_FILTER_PASS
	_hint.mouse_entered.connect(func(): _hint_hovered = true)
	_hint.mouse_exited.connect(func(): _hint_hovered = false)
	add_child(_hint)
	Controls.keyboard_changed.connect(_refresh_shortcuts)
	if not map_available:
		_fit_hint = func():
			var rect: Rect2 = layout.quest
			var font := _hint.get_theme_font("font")
			var text_width := font.get_string_size(_hint.text, HORIZONTAL_ALIGNMENT_LEFT, -1,
				_hint.get_theme_font_size("font_size")).x + 16.0
			var width := minf(text_width, rect.size.x)
			place(_hint, Control.PRESET_TOP_LEFT, Vector2(rect.end.x - width, rect.position.y), Vector2(width, 0))
		_hint.minimum_size_changed.connect(func(): _hint.size.y = _hint.get_minimum_size().y)
	resized.connect(_fit_layout)
	Settings.hud_changed.connect(_fit_layout)
	_fit_layout()
	_refresh_shortcuts()
	GameState.grimoire_changed.connect(_on_grimoire_changed)


# Stejný tmavý rám pro krátké údaje v HUDu. Kompaktní okraje nechávají místo písmu.
static func hud_frame(padding := 8) -> StyleBoxTexture:
	var style := UiTheme.frame_style()
	style.set_content_margin_all(padding)
	return style


static func vital_track() -> StyleBoxFlat:
	var style := UiTheme.panel_style(UiTheme.FIELD, UiTheme.LINE, 1)
	style.set_content_margin_all(0)
	return style


static func vital_fill(color: Color) -> StyleBoxFlat:
	var style := UiTheme.bar_fill(color)
	style.expand_margin_left = 0
	style.expand_margin_right = 0
	style.expand_margin_top = 0
	style.expand_margin_bottom = 0
	style.border_width_top = 2
	return style


static func _label(color: Color) -> Label:
	var label := Label.new()
	label.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	label.add_theme_color_override("font_color", color)
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return label


func _build_vitals() -> void:
	_vitals = PanelContainer.new()
	var panel := _vitals
	panel.name = "Vitals"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", hud_frame())
	place(panel, Control.PRESET_BOTTOM_LEFT, Vector2(EDGE, -132), Vector2(322, 114))
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(panel)

	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 8)
	panel.add_child(row)
	_face = TextureRect.new()
	var face := _face
	_portrait_texture = AtlasTexture.new()
	_portrait_texture.atlas = load("res://assets/sprites/characters/player.png")
	_portrait_texture.region = Rect2(13, 8, 38, 38)
	face.texture = _portrait_texture
	face.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	face.custom_minimum_size = Vector2(54, 54)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(face)

	var bars := VBoxContainer.new()
	bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bars.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bars.add_theme_constant_override("separation", 4)
	row.add_child(bars)
	# Světlá stopa po zásahu pomalu dojíždí za aktuálním zdravím.
	_hp_ghost = _make_bar(Color("#f3d2b0"), 28)
	_hp_bar = _make_bar(UiTheme.HP, 28)
	_hp_bar.add_theme_stylebox_override("background", StyleBoxEmpty.new())
	_hp_bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hp_ghost.add_child(_hp_bar)
	bars.add_child(_hp_ghost)
	_mana_bar = _make_bar(UiTheme.MANA, 28)
	bars.add_child(_mana_bar)

	_hp_label = _bar_caption(_hp_bar)
	_mana_label = _bar_caption(_mana_bar)

	var footer := HBoxContainer.new()
	footer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	footer.add_theme_constant_override("separation", 6)
	bars.add_child(footer)
	_level_label = _label(UiTheme.ACCENT)
	_level_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	footer.add_child(_level_label)
	_stats_button = Button.new()
	_stats_button.icon = UiTheme.section_icon("character", 1)
	_stats_button.focus_mode = Control.FOCUS_NONE
	_stats_button.flat = true
	_stats_button.pressed.connect(character_stats_requested.emit)
	footer.add_child(_stats_button)

	_perspective_button = Button.new()
	_perspective_button.name = "CameraPerspective"
	_perspective_button.focus_mode = Control.FOCUS_NONE
	_perspective_button.flat = true
	_perspective_button.add_theme_color_override("font_color", UiTheme.DIM)
	_perspective_button.pressed.connect(camera_perspective_requested.emit)
	footer.add_child(_perspective_button)
	show_camera_perspective(Settings.first_person)

	_xp_bar = _make_bar(UiTheme.ACCENT, 4)
	_xp_bar.mouse_filter = Control.MOUSE_FILTER_PASS
	bars.add_child(_xp_bar)
	_show_level(GameState.level)
	GameState.level_up.connect(_show_level)


func _bar_caption(bar: ProgressBar) -> Label:
	var label := _label(UiTheme.TEXT)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	label.offset_left = 4
	label.offset_right = -4
	bar.add_child(label)
	return label


## Rozvržení v logických jednotkách okna. Spodní řada sdílí šířku, mapa s úkoly
## využijí výšku nad kouzly a konzole končí nad stavem hráče.
static func calculate_layout(view: Vector2, parts: Dictionary, with_map := true) -> Dictionary:
	# Malý náhradní viewport při startu headless Godotu ještě nemá rozměry okna.
	view = view.max(Vector2(640, 480))
	var status_size := float(parts.get("status", 1.0))
	var spell_size := float(parts.get("spells", 1.0))
	var map_size := float(parts.get("map", 1.0))
	var quest_size := float(parts.get("quest", 1.0))
	var message_size := float(parts.get("messages", 1.0))
	var right := view.x - EDGE
	var bottom := view.y - EDGE
	var status_width := roundf(clampf(286.0 + 66.0 * (status_size - 0.5), 286.0, view.x * 0.46))
	var status_height := 120.0 if status_size < 1.5 or view.x < 800.0 else 148.0
	var spell_width := roundf(156.0 + 52.0 * (spell_size - 0.5))
	var spell_space := right - EDGE - status_width - COLUMN_GAP
	var columns := 4 if 4.0 * spell_width + 18.0 <= spell_space else 2
	spell_width = minf(spell_width, floorf((spell_space - 6.0 * (columns - 1)) / columns))
	var spell_font := 33 if spell_size >= 1.5 and spell_width >= 184.0 else UiTheme.FONT_SIZE
	var rows := ceilf(4.0 / columns)
	var card_height := (88.0 if spell_font == 33 else 74.0) + roundf(8.0 * (spell_size - 0.5))
	var bar_height := rows * card_height + (rows - 1) * 6.0
	var bar_width := columns * spell_width + (columns - 1) * 6.0
	var spell_rect := Rect2(right - bar_width, bottom - bar_height, bar_width, bar_height)
	var status_rect := Rect2(EDGE, bottom - status_height, status_width, status_height)

	var right_width := clampf(roundf(264.0 + 112.0 * (map_size - 0.5)), 232.0, view.x * 0.4)
	var right_bottom := spell_rect.position.y - COLUMN_GAP
	var sidebar_height := right_bottom - EDGE
	var quest_font := 33 if quest_size >= 1.5 and sidebar_height >= 420.0 else UiTheme.FONT_SIZE
	var quest_height := (246.0 if quest_font == 33 else 180.0) + 32.0 * (quest_size - 0.5)
	var map_height := clampf(roundf(110.0 + 134.0 * (map_size - 0.5)), 92.0,
		maxf(92.0, sidebar_height - COLUMN_GAP - quest_height))
	var map_rect := Rect2(right - right_width, EDGE, right_width, map_height)
	var quest_top := map_rect.end.y + COLUMN_GAP
	var quest_rect := Rect2(map_rect.position.x, quest_top, right_width, right_bottom - quest_top)
	if not with_map:
		map_rect = Rect2()
		quest_rect = Rect2(right - minf(680.0, view.x - EDGE * 2.0), clampf(view.y * 0.075, 12.0, 52.0),
			minf(680.0, view.x - EDGE * 2.0), 0)

	var log_width := minf(roundf(280.0 + (LOG_WIDTH - 280.0) * (message_size - 0.5)), floorf(view.x * 0.42))
	var log_height := minf(roundf(84.0 + 116.0 * (message_size - 0.5)), status_rect.position.y - EDGE - COLUMN_GAP)
	var log_rect := Rect2(EDGE, status_rect.position.y - COLUMN_GAP - log_height, log_width, log_height)
	# Diegetické výzvy zůstávají co nejblíž středu, mimo navigaci a levou konzoli.
	var center_right := map_rect.position.x - COLUMN_GAP if with_map else right
	var center_left := minf(log_rect.end.x + COLUMN_GAP, center_right - 180.0)
	if center_left < log_rect.end.x + COLUMN_GAP:
		log_rect.size.x = center_left - COLUMN_GAP - log_rect.position.x
	var center_width := center_right - center_left
	var boss_width := minf(580.0, center_width)
	var boss_left := clampf((view.x - boss_width) * 0.5, center_left, center_right - boss_width)
	var prompt_top := minf(floorf(view.y * 0.64), spell_rect.position.y - 66.0 - COLUMN_GAP)

	return {
		"status": status_rect, "spells": spell_rect, "map": map_rect, "quest": quest_rect,
		"messages": log_rect, "boss": Rect2(boss_left, EDGE, boss_width, 82.0),
		"banner": Rect2(center_left, 112.0, center_width, 104.0),
		"prompt": Rect2(center_left, prompt_top, center_width, 66.0),
		"slot_columns": columns, "slot_width": spell_width, "slot_height": card_height,
		"slot_font": spell_font, "quest_font": quest_font,
		"message_font": 33 if message_size >= 1.5 else UiTheme.FONT_SIZE,
		"status_font": 33 if status_height == 148.0 else UiTheme.FONT_SIZE,
	}


func _fit_layout() -> void:
	var parts := {}
	for part in ["status", "spells", "map", "quest", "messages"]:
		parts[part] = Settings.hud_size(part)
	layout = calculate_layout(size, parts, map_available)
	var status_rect: Rect2 = layout.status
	place(_vitals, Control.PRESET_TOP_LEFT, status_rect.position, status_rect.size)
	_face.custom_minimum_size.x = 72.0 if layout.status_font == 33 else 54.0
	for label in [_hp_label, _mana_label, _level_label]:
		label.add_theme_font_size_override("font_size", layout.status_font)
	var height := 35.0 if layout.status_font == 33 else 28.0
	for bar in [_hp_ghost, _hp_bar, _mana_bar]:
		bar.custom_minimum_size.y = height
	_slot_row.columns = layout.slot_columns
	_refresh_slots()
	_fit_slots()
	_log.add_theme_font_size_override("normal_font_size", layout.message_font)
	_fit_log()
	_hint.add_theme_font_size_override("font_size", layout.quest_font)
	if _fit_hint.is_valid():
		_fit_hint.call()
	if _banner:
		_fit_banner()
	if _prompt:
		_fit_prompt()
	layout_changed.emit()


func _fit_slots() -> void:
	var bounds: Rect2 = layout.spells
	var row_size := _slot_row.get_combined_minimum_size()
	place(_slot_row, Control.PRESET_TOP_LEFT, bounds.end - row_size, row_size)


func _refresh_xp() -> void:
	_shown_xp = GameState.xp
	var start := GameState.xp_for_level(GameState.level)
	var target := GameState.xp_for_level(GameState.level + 1)
	_xp_bar.visible = target > start
	if _xp_bar.visible:
		_xp_bar.max_value = target - start
		_xp_bar.value = _shown_xp - start
		_xp_bar.tooltip_text = "XP %d/%d" % [int(_xp_bar.value), int(_xp_bar.max_value)]


func _on_grimoire_changed(_slot: int) -> void:
	_refresh_slots()


func _show_level(level: int) -> void:
	_level_label.text = ("Úroveň %d" if Loc.language == "cs" else "Level %d") % level
	_refresh_xp()


func _refresh_shortcuts() -> void:
	_stats_button.tooltip_text = ("Statistiky (%s)" if Loc.language == "cs" else "Stats (%s)") % Controls.key_caption("character_stats")
	show_camera_perspective(Settings.first_person)
	_hint.add_theme_color_override("font_color", UiTheme.ACCENT if not _combat_tip.is_empty() else UiTheme.DIM)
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


func show_camera_perspective(first_person: bool) -> void:
	var alternate_view: String
	if Loc.language == "cs":
		_perspective_button.text = "1." if first_person else "3."
		alternate_view = "Přepnout na %s osobu. Ctrl uvolní kurzor." % ("3." if first_person else "1.")
	else:
		_perspective_button.text = "1st" if first_person else "3rd"
		alternate_view = "Switch to %s person. Ctrl releases the cursor." % ("third" if first_person else "first")
	_perspective_button.tooltip_text = "%s · %s" % [Controls.key_caption("toggle_perspective"), alternate_view]


## Umístí prvek ke kotvě (offsety relativně ke kotvě).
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


func _make_bar(color: Color, height: float) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.custom_minimum_size.y = height
	bar.show_percentage = false
	bar.step = 0.0
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_theme_stylebox_override("background", vital_track())
	bar.add_theme_stylebox_override("fill", vital_fill(color))
	return bar


func _refresh_stats() -> void:
	if not player:
		return
	_hp_bar.max_value = player.max_hp
	_hp_bar.value = player.hp
	_hp_label.text = "HP %d/%d" % [player.hp, player.max_hp] + (("  +%d štít" if Loc.language == "cs" else "  +%d shield") % player.shield_points if player.shield_points > 0 else "")
	var low := player.hp <= player.max_hp * DangerOverlay.LOW
	if low != _hp_warning:
		_hp_warning = low
		_hp_bar.add_theme_stylebox_override("fill", vital_fill(UiTheme.ERROR if low else UiTheme.HP))
		_hp_label.add_theme_color_override("font_color", Color("#ffe4aa") if low else UiTheme.TEXT)
	_mana_bar.max_value = player.max_mana
	_mana_bar.value = player.mana
	_mana_label.text = "Mana %d/%d" % [int(player.mana), player.max_mana]


func _refresh_slots() -> void:
	var types := SpellRules.slot_types(GameState.wand_tier)
	for i in _slots.size():
		var s: SpellData = GameState.grimoire[i]
		var locked := i >= GameState.wand_slot_count()
		var tname := SpellRules.type_name(types[i]) if i < types.size() else ""
		_slots[i].title.visible = not locked
		_slots[i].panel.custom_minimum_size = Vector2(48, 48) if locked else Vector2(layout.slot_width, layout.slot_height)
		_slots[i].key.add_theme_font_size_override("font_size", layout.slot_font)
		_slots[i].title.add_theme_font_size_override("font_size", layout.slot_font)
		_slots[i].title.text = s.name if not s.is_empty() else ("volný slot" if Loc.language == "cs" else "empty slot")
		_slots[i].icon.region = Rect2(slot_icon(s, locked) * 32, 0, 32, 32)
		_slots[i].panel.self_modulate = Color(0.6, 0.6, 0.66) if locked else Color.WHITE
		var key := Controls.key_caption("cast_%d" % (i + 1))
		_slots[i].key.visible = not locked
		_slots[i].key.text = key
		_slots[i].type.visible = not locked
		_slots[i].type.text = tname
		_slots[i].panel.tooltip_text = (("Zamčený slot · " if Loc.language == "cs" else "Locked slot · ") + key
			if locked else "%s · %s · %s" % [key, _slots[i].title.text, tname])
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
	if int(_mana_bar.value) != int(player.mana):
		_mana_label.text = "Mana %d/%d" % [int(player.mana), player.max_mana]
	_mana_bar.value = player.mana
	if _shown_xp != GameState.xp:
		_refresh_xp()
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
	_fit_log.call_deferred()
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
	if _log_right != right_x:
		_log_right = right_x
		_fit_log()


func _fit_log() -> void:
	var rect: Rect2 = layout.messages
	var width := rect.size.x
	if _log_right != INF:
		width = clampf(_log_right - rect.position.x - COLUMN_GAP, minf(width * 0.75, 160.0), width)
	# get_content_height se po změně šířky přepočítá z nového zalomení.
	_log.size.x = width
	var height := minf(rect.size.y, maxf(32.0, _log.get_content_height()))
	place(_log, Control.PRESET_TOP_LEFT, Vector2(rect.position.x, rect.end.y - height), Vector2(width, height))


func _fade_log() -> void:
	_log_tween = create_tween()
	_log_tween.tween_property(_log, "modulate:a", 0.0, 0.8)
	_log_tween.tween_callback(func(): _log.visible = false; _log_lines.clear())


var _prompt: Label
var _banner: Label
var _banner_tween: Tween


## Krátký nápis v horní části obrazovky (např. „Kouzlo rozbito!“).
func show_banner(text: String, color := UiTheme.ACCENT, seconds := 2.5, font_size := 66) -> void:
	if _banner == null:
		_banner = Label.new()
		_banner.name = "Banner"
		_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_banner.max_lines_visible = 2
		_banner.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_banner.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_banner.add_theme_stylebox_override("normal", hud_frame(10))
		add_child(_banner)
	_banner.text = text
	_banner_font_size = font_size
	_banner.add_theme_color_override("font_color", color)
	_banner.modulate.a = 1.0
	_fit_banner()
	if _banner_tween:
		_banner_tween.kill()
	_banner_tween = create_tween()
	_banner_tween.tween_interval(seconds)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.5)


func _fit_banner() -> void:
	var bounds: Rect2 = layout.banner
	var requested := 22 if layout.message_font == 22 and Settings.hud_size("messages") < 1.0 else _banner_font_size
	var font_size := clampi(requested, UiTheme.FONT_SIZE, 44 if bounds.size.x >= 410.0 else 33)
	var font := _banner.get_theme_font("font")
	_banner.add_theme_font_size_override("font_size", font_size)
	var width := minf(ceilf(font.get_multiline_string_size(_banner.text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x) + 22.0,
		bounds.size.x)
	var left := clampf(roundf((size.x - width) * 0.5), bounds.position.x, bounds.end.x - width)
	place(_banner, Control.PRESET_TOP_LEFT, Vector2(left, bounds.position.y), Vector2(width, 0))


func banner_text() -> String:
	return _banner.text if _banner and _banner.modulate.a > 0.01 else ""


## Nápověda k interakci („[E] Mluvit“) dole uprostřed.
func set_prompt(text: String) -> void:
	if _prompt == null:
		_prompt = Label.new()
		_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_prompt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_prompt.max_lines_visible = 2
		_prompt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_prompt.add_theme_color_override("font_color", UiTheme.ACCENT)
		_prompt.add_theme_color_override("font_shadow_color", Color.BLACK)
		_prompt.add_theme_constant_override("shadow_offset_x", 2)
		_prompt.add_theme_constant_override("shadow_offset_y", 2)
		_prompt.add_theme_font_size_override("font_size", 33)
		add_child(_prompt)
		_fit_prompt()
	_prompt.text = text.replace("[E]", "[%s]" % Controls.key_caption("interact"))


func _fit_prompt() -> void:
	var bounds: Rect2 = layout.prompt
	place(_prompt, Control.PRESET_TOP_LEFT, bounds.position, bounds.size)


func console_text() -> String:
	return _log.get_parsed_text()
