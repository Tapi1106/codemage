class_name PauseMenu
extends GameWindow
## Pauza (Esc): pokračovat, uložit / načíst (3 sloty + autosave), nastavení, hlavní menu.

signal guide_requested

var _status: Label
var _slots_box: VBoxContainer
var _scroll: ScrollContainer
var _row: BoxContainer
var settings_panel: VBoxContainer


func _init() -> void:
	super(Loc.t("ui.paused"), "wood", Vector2(1100, 820))
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.follow_focus = true
	body.add_child(_scroll)
	_row = BoxContainer.new()
	_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_row.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_row.add_theme_constant_override("separation", 20)
	_scroll.add_child(_row)
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(360, 0)
	_row.add_child(left)
	for b in [["ui.resume", close], ["ui.settings", _toggle_settings],
			["ui.keyboard", func(): KeyboardSettings.open_from(self)],
			["ui.quit", func(): close(); get_tree().change_scene_to_file("res://scenes/main/main_menu.tscn")]]:
		var btn := Button.new()
		btn.text = Loc.t(b[0])
		btn.pressed.connect(b[1])
		left.add_child(btn)
	var guide := Button.new()
	guide.text = "Příručka" if Loc.language == "cs" else "Guidebook"
	guide.pressed.connect(func():
		close()
		guide_requested.emit())
	left.add_child(guide)
	_slots_box = VBoxContainer.new()
	left.add_child(_slots_box)
	_status = label("")
	left.add_child(_status)
	settings_panel = SettingsPanel.new()
	settings_panel.visible = false
	settings_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_row.add_child(settings_panel)


func _ready() -> void:
	super()
	resized.connect(_fit_panel)
	_fit_panel()


func _fit_panel() -> void:
	var viewport_size := get_viewport_rect().size
	var compact := viewport_size.x < 850.0 or viewport_size.aspect() < 1.25
	_row.vertical = compact
	var target := Vector2(640.0, 680.0) if compact else win_size
	var usable := (viewport_size - Vector2(36.0, 36.0)).max(Vector2.ONE)
	var factor := minf(usable.x / target.x, usable.y / target.y)
	panel.pivot_offset = target / 2.0
	panel.scale = Vector2.ONE * factor
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _toggle_settings() -> void:
	settings_panel.visible = not settings_panel.visible
	if settings_panel.visible and _row.vertical:
		await get_tree().process_frame
		_scroll.scroll_vertical = roundi(settings_panel.position.y)


func _on_open() -> void:
	for c in _slots_box.get_children():
		c.queue_free()
	for slot in [1, 2, 3]:
		var h := HBoxContainer.new()
		var s := Button.new()
		s.text = "%s %d" % [Loc.t("ui.save"), slot]
		s.pressed.connect(func(): GameState.save_game(slot); _status.text = Loc.t("ui.saved"); _on_open())
		h.add_child(s)
		var l := Button.new()
		l.text = "%s %d" % [Loc.t("ui.load"), slot]
		l.disabled = not GameState.has_save(slot)
		l.pressed.connect(func(): close(); GameState.load_game(slot))
		h.add_child(l)
		_slots_box.add_child(h)
	var a := Button.new()
	a.text = "%s autosave" % Loc.t("ui.load")
	a.disabled = not GameState.has_save(0)
	a.pressed.connect(func(): close(); GameState.load_game(0))
	_slots_box.add_child(a)
