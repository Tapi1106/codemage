class_name Hud
extends Control
## HUD: HP, mana, rychlé sloty kouzel, herní konzole (print + chyby).

signal character_stats_requested

var player: Player
var map_available := false
var _hp_bar: ProgressBar
var _mana_bar: ProgressBar
var _hp_label: Label
var _mana_label: Label
var _level_label: Label
var _portrait_texture: AtlasTexture
var _slots: Array = []
var _hint: Label
var _combat_tip := ""
var _log: RichTextLabel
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
	_hp_bar = _make_bar(UiTheme.HP, Vector2(290, 34))
	_hp_bar.position = Vector2(132, 26)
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
	var stats_button := Button.new()
	stats_button.position = Vector2(265, 96)
	stats_button.focus_mode = Control.FOCUS_NONE
	stats_button.text = "Statistiky" if Loc.language == "cs" else "Stats"
	stats_button.tooltip_text = ("Otevři statistiky (%s)" if Loc.language == "cs" else "Open stats (%s)") % Controls.key_caption("character_stats")
	stats_button.pressed.connect(character_stats_requested.emit)
	portrait_box.add_child(stats_button)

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
		var ia := AtlasTexture.new()
		ia.atlas = UiTheme.ui_texture("element_icons", 2)
		ia.region = Rect2(32, 0, 32, 32)
		icon.texture = ia
		icon.custom_minimum_size = Vector2(32, 32)
		head.add_child(icon)
		var key := Label.new()
		key.add_theme_color_override("font_color", UiTheme.ACCENT)
		head.add_child(key)
		var title := Label.new()
		title.clip_text = true
		title.custom_minimum_size = Vector2(170, 0)
		v.add_child(head)
		v.add_child(title)
		p.add_child(v)
		slot_row.add_child(p)
		_slots.append({"panel": p, "title": title, "key": key})

	var fit_bottom := func():
		var slot_width := maxf(slot_row.get_combined_minimum_size().x, 840.0)
		var width := get_viewport_rect().size.x
		var factor := clampf((width - 52.0) / (422.0 + slot_width), 0.05, 1.0)
		portrait_box.pivot_offset.y = portrait_box.size.y
		portrait_box.scale = Vector2.ONE * factor
		slot_row.pivot_offset = slot_row.size
		slot_row.scale = Vector2.ONE * factor
	resized.connect(fit_bottom)
	slot_row.resized.connect(fit_bottom)
	fit_bottom.call()

	# --- herní konzole (výstup print a chyby) vlevo nad portrétem
	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(20, -370), Vector2(560, 200))
	_log.visible = false
	add_child(_log)

	_hint = Label.new()
	_hint.add_theme_color_override("font_color", UiTheme.TEXT)
	_hint.add_theme_color_override("font_outline_color", Color("#161720"))
	_hint.add_theme_constant_override("outline_size", 5)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_hint)
	Controls.keyboard_changed.connect(_refresh_shortcuts)
	var fit_hint := func():
		var width := clampf(get_viewport_rect().size.x - 28.0, 1.0, 900.0 if map_available else 1040.0)
		var top := 108.0 if map_available else 52.0
		if not map_available:
			top = clampf(get_viewport_rect().size.y * 0.075, 12.0, 52.0)
			_hint.add_theme_font_size_override("font_size", clampi(roundi(width / 34.0), 12, 24))
		place(_hint, Control.PRESET_TOP_RIGHT, Vector2(-width - 14.0, top), Vector2(width, 26))
	resized.connect(fit_hint)
	fit_hint.call()
	_hint.minimum_size_changed.connect(func(): _hint.size.y = _hint.get_minimum_size().y)
	_refresh_shortcuts()
	GameState.grimoire_changed.connect(func(_s): _refresh_slots())
	_refresh_slots()


func _show_level(level: int) -> void:
	_level_label.text = ("Úroveň %d" if Loc.language == "cs" else "Level %d") % level


func _refresh_shortcuts() -> void:
	_hint.text = _keyboard_hint() if _combat_tip.is_empty() else _combat_tip
	for i in _slots.size():
		_slots[i].key.text = " " + Controls.key_caption("cast_%d" % (i + 1))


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
	if map_available:
		hint += "  %s %s" % [Controls.key_caption("toggle_map"), "mapa" if Loc.language == "cs" else "map"]
	hint += "  %s %s" % [Controls.key_caption("guide_book"), "příručka" if Loc.language == "cs" else "guide"]
	return hint


func shortcut_hint() -> Label:
	return _hint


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
	_hp_label.text = "%d/%d" % [player.hp, player.max_hp] + ("  +%d štít" % player.shield_points if player.shield_points > 0 else "")
	_mana_bar.max_value = player.max_mana
	_mana_bar.value = player.mana
	_mana_label.text = "%d/%d" % [int(player.mana), player.max_mana]


func _refresh_slots() -> void:
	for i in _slots.size():
		var s: SpellData = GameState.grimoire[i]
		var locked := i >= GameState.wand_slot_count()
		var types := SpellRules.slot_types(GameState.wand_tier)
		var tname := SpellRules.type_name(types[i]) if i < types.size() else ""
		_slots[i].title.text = "zamčeno" if locked else (s.name if not s.is_empty() else "—")
		_slots[i].key.text = " %d  %s" % [i + 1, tname] if not locked else " %d" % (i + 1)
		var color := UiTheme.DIM if locked or s.is_empty() else (UiTheme.TEXT if s.ok else UiTheme.ERROR)
		_slots[i].title.add_theme_color_override("font_color", color)


func _process(_delta: float) -> void:
	if not player:
		return
	_mana_bar.value = player.mana
	_mana_label.text = "%d/%d" % [int(player.mana), player.max_mana]
	for i in _slots.size():
		var cd: float = player.caster.cooldowns[i]
		_slots[i].panel.modulate = Color(1, 1, 1, 0.45 if cd > 0.0 else 1.0)


func log_message(text: String, kind := "info") -> void:
	var color: String = {"print": "#9bd45c", "warning": "#f7a33b", "error": "#ff7b5c", "info": "#fff0c8"}.get(kind, "#fff0c8")
	var prefix := "> " if kind == "print" else ""
	_log_lines.append("[color=%s]%s%s[/color]" % [color, prefix, text.replace("[", "[lb]")])
	while _log_lines.size() > MAX_LOG:
		_log_lines.pop_front()
	_log.clear()
	_log.append_text("\n".join(_log_lines))
	_log.visible = true


var _prompt: Label
var _banner: Label
var _banner_tween: Tween


## Velký nápis uprostřed obrazovky (např. „Kouzlo rozbito!“), na pár sekund.
func show_banner(text: String, color := UiTheme.ACCENT, seconds := 2.5) -> void:
	if _banner == null:
		_banner = Label.new()
		_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_banner.add_theme_font_size_override("font_size", 66)
		_banner.add_theme_color_override("font_outline_color", Color("#1a0f0a"))
		_banner.add_theme_constant_override("outline_size", 14)
		place(_banner, Control.PRESET_CENTER_TOP, Vector2(-700, 118), Vector2(1400, 80))
		add_child(_banner)
	_banner.text = text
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
