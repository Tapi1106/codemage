class_name Hud
extends Control
## HUD: HP, mana, rychlé sloty kouzel, herní konzole (print + chyby).

var player: Player
var _hp_bar: ProgressBar
var _mana_bar: ProgressBar
var _hp_label: Label
var _mana_label: Label
var _slots: Array = []
var _log: RichTextLabel
var _log_lines: Array[String] = []
const MAX_LOG := 7


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UiTheme.get_theme()

	var stats := VBoxContainer.new()
	stats.position = Vector2(16, 16)
	stats.add_theme_constant_override("separation", 4)
	add_child(stats)
	_hp_bar = _make_bar(UiTheme.HP)
	_hp_label = Label.new()
	_mana_bar = _make_bar(UiTheme.MANA)
	_mana_label = Label.new()
	for pair in [[_hp_bar, _hp_label], [_mana_bar, _mana_label]]:
		var row := HBoxContainer.new()
		row.add_child(pair[0])
		row.add_child(pair[1])
		stats.add_child(row)

	var slot_row := HBoxContainer.new()
	slot_row.name = "Slots"
	place(slot_row, Control.PRESET_CENTER_BOTTOM, Vector2(-310, -76), Vector2(620, 60))
	slot_row.add_theme_constant_override("separation", 8)
	add_child(slot_row)
	for i in GameState.SLOT_COUNT:
		var p := PanelContainer.new()
		p.custom_minimum_size = Vector2(148, 56)
		var v := VBoxContainer.new()
		var key := Label.new()
		key.text = "[%d]" % (i + 1)
		key.add_theme_color_override("font_color", UiTheme.DIM)
		key.add_theme_font_size_override("font_size", 12)
		var title := Label.new()
		title.clip_text = true
		v.add_child(key)
		v.add_child(title)
		p.add_child(v)
		slot_row.add_child(p)
		_slots.append({"panel": p, "title": title, "key": key})

	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(16, -270), Vector2(460, 170))
	_log.add_theme_font_size_override("normal_font_size", 14)
	_log.visible = false
	add_child(_log)

	var hint := Label.new()
	hint.text = "Tab – grimoár   1–4 – kouzla   Shift – úskok   Q/R – kamera"
	hint.add_theme_color_override("font_color", UiTheme.DIM)
	hint.add_theme_font_size_override("font_size", 12)
	place(hint, Control.PRESET_TOP_RIGHT, Vector2(-480, 16), Vector2(470, 20))
	add_child(hint)
	GameState.grimoire_changed.connect(func(_s): _refresh_slots())
	_refresh_slots()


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
	_refresh_stats()


func _make_bar(color: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.custom_minimum_size = Vector2(220, 18)
	b.show_percentage = false
	b.add_theme_stylebox_override("fill", UiTheme.bar_fill(color))
	return b


func _refresh_stats() -> void:
	if not player:
		return
	_hp_bar.max_value = player.max_hp
	_hp_bar.value = player.hp
	_hp_label.text = " %d/%d" % [player.hp, player.max_hp] + ("  +%d štít" % player.shield_points if player.shield_points > 0 else "")
	_mana_bar.max_value = player.max_mana
	_mana_bar.value = player.mana
	_mana_label.text = " %d/%d" % [int(player.mana), player.max_mana]


func _refresh_slots() -> void:
	for i in _slots.size():
		var s: SpellData = GameState.grimoire[i]
		var locked := i >= GameState.wand_slot_count()
		_slots[i].title.text = "zamčeno" if locked else (s.name if not s.is_empty() else "—")
		var color := UiTheme.DIM if locked or s.is_empty() else (UiTheme.TEXT if s.ok else UiTheme.ERROR)
		_slots[i].title.add_theme_color_override("font_color", color)


func _process(_delta: float) -> void:
	if not player:
		return
	_mana_bar.value = player.mana
	_mana_label.text = " %d/%d" % [int(player.mana), player.max_mana]
	for i in _slots.size():
		var cd: float = player.caster.cooldowns[i]
		_slots[i].panel.modulate = Color(1, 1, 1, 0.45 if cd > 0.0 else 1.0)


func log_message(text: String, kind := "info") -> void:
	var color: String = {"print": "#9bd45c", "warning": "#f7a33b", "error": "#ff6b6b", "info": "#c2c0d6"}.get(kind, "#c2c0d6")
	var prefix := "> " if kind == "print" else ""
	_log_lines.append("[color=%s]%s%s[/color]" % [color, prefix, text.replace("[", "[lb]")])
	while _log_lines.size() > MAX_LOG:
		_log_lines.pop_front()
	_log.clear()
	_log.append_text("\n".join(_log_lines))
	_log.visible = true


func console_text() -> String:
	return _log.get_parsed_text()
