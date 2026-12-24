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
var _xp_bar: ProgressBar
var _shown_xp := -1
var _hp_warning := false
var _slot_row: GridContainer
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
const COMPACT_WIDTH := 1120.0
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

	resized.connect(_fit_bottom)
	_slot_row.minimum_size_changed.connect(_fit_bottom, CONNECT_DEFERRED)

	# --- herní konzole (výstup print a chyby) vlevo nad portrétem
	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# D-194: panel jen tak vysoký jako text, roste nahoru a po chvíli zmizí (dřív velký prázdný box navždy)
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(EDGE, -144), Vector2(LOG_WIDTH, 0))
	_log.add_theme_stylebox_override("normal", hud_frame(10))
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
			var font := _hint.get_theme_font("font")
			var text_width := font.get_string_size(_hint.text, HORIZONTAL_ALIGNMENT_LEFT, -1,
				_hint.get_theme_font_size("font_size")).x + 16.0
			var width := minf(text_width, clampf(size.x - 2.0 * EDGE, 1.0, 680.0))
			var top := clampf(size.y * 0.075, 12.0, 52.0)
			place(_hint, Control.PRESET_TOP_RIGHT, Vector2(-width - EDGE, top), Vector2(width, 0))
		resized.connect(_fit_hint)
		_hint.minimum_size_changed.connect(func(): _hint.size.y = _hint.get_minimum_size().y)
	_refresh_shortcuts()
	GameState.grimoire_changed.connect(_on_grimoire_changed)
	_fit_bottom()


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
	var panel := PanelContainer.new()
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
	var face := TextureRect.new()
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


func _fit_bottom() -> void:
	_slot_row.columns = 2 if size.x < COMPACT_WIDTH else GameState.SLOT_COUNT
	var row_size := _slot_row.get_combined_minimum_size()
	place(_slot_row, Control.PRESET_BOTTOM_RIGHT, Vector2(-EDGE - row_size.x, -EDGE - row_size.y), row_size)


static func sidebar_width(view_width: float) -> float:
	return clampf(view_width * 0.25, 300.0, 380.0)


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


## Umístí prvek ke kotvě (offsety relativně ke kotvě).
func show_camera_perspective(first_person: bool) -> void:
	var alternate_view: String
	if Loc.language == "cs":
		_perspective_button.text = "1." if first_person else "3."
		alternate_view = "Přepnout na %s osobu. Ctrl uvolní kurzor." % ("3." if first_person else "1.")
	else:
		_perspective_button.text = "1st" if first_person else "3rd"
		alternate_view = "Switch to %s person. Ctrl releases the cursor." % ("third" if first_person else "first")
	_perspective_button.tooltip_text = "%s · %s" % [Controls.key_caption("toggle_perspective"), alternate_view]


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
		_slots[i].panel.custom_minimum_size = Vector2(48, 48) if locked else Vector2(182, 0)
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
	var width := LOG_WIDTH if right_x == INF else clampf(right_x - _log.offset_left - COLUMN_GAP, 160.0, LOG_WIDTH)
	if not is_equal_approx(_log.offset_right - _log.offset_left, width):
		_log.offset_right = _log.offset_left + width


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
		_banner.add_theme_stylebox_override("normal", hud_frame(10))
		add_child(_banner)
		resized.connect(_fit_banner)
	_banner.text = text
	_banner.add_theme_font_size_override("font_size", font_size)
	_banner.add_theme_color_override("font_color", color)
	_banner.modulate.a = 1.0
	_fit_banner()
	if _banner_tween:
		_banner_tween.kill()
	_banner_tween = create_tween()
	_banner_tween.tween_interval(seconds)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.5)


# Uprostřed, pokud se nápis vejde vedle mapy. Jinak využije volné místo nalevo od ní.
func _fit_banner() -> void:
	var font_size := _banner.get_theme_font_size("font_size")
	var font := _banner.get_theme_font("font")
	var right := size.x - EDGE
	if map_available:
		right -= sidebar_width(size.x) + COLUMN_GAP
	var width := minf(font.get_multiline_string_size(_banner.text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + 20.0,
		maxf(1.0, right - EDGE))
	var left := maxf(EDGE, minf((size.x - width) * 0.5, right - width))
	place(_banner, Control.PRESET_TOP_LEFT, Vector2(roundf(left), 108), Vector2(ceilf(width), 0))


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
