class_name PauseMenu
extends GameWindow
## Pauza (Esc): pokračovat, uložit / načíst (3 sloty + autosave), nastavení, hlavní menu.

signal guide_requested

var _status: Label
var _slots_box: VBoxContainer
var _save_panel: VBoxContainer
var _slots := {}
var _scroll: ScrollContainer
var _row: BoxContainer
var settings_panel: VBoxContainer
var keyboard_panel: VBoxContainer
var _keyboard: KeyboardSettings
var settings_button: Button
var keyboard_button: Button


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
			["ui.keyboard", _toggle_keyboard],
			["ui.quit", func(): close(); get_tree().change_scene_to_file("res://scenes/main/main_menu.tscn")]]:
		var btn := Button.new()
		btn.text = Loc.t(b[0])
		btn.pressed.connect(b[1])
		left.add_child(btn)
		if b[0] == "ui.settings":
			settings_button = btn
		elif b[0] == "ui.keyboard":
			keyboard_button = btn
	for b in [settings_button, keyboard_button]:
		b.toggle_mode = true
		b.action_mode = BaseButton.ACTION_MODE_BUTTON_RELEASE
	var guide := Button.new()
	guide.text = "Příručka" if Loc.language == "cs" else "Guidebook"
	guide.pressed.connect(func():
		close()
		guide_requested.emit())
	left.add_child(guide)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_row.add_child(right)
	_save_panel = VBoxContainer.new()
	right.add_child(_save_panel)
	var heading := label("Uložené pozice" if Loc.language == "cs" else "Saved games", 28)
	heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	_save_panel.add_child(heading)
	_slots_box = VBoxContainer.new()
	_slots_box.add_theme_constant_override("separation", 10)
	_save_panel.add_child(_slots_box)
	for slot in [1, 2, 3, 0]:
		_add_slot(slot)
	_status = label("")
	_save_panel.add_child(_status)
	settings_panel = SettingsPanel.new()
	settings_panel.visible = false
	settings_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_child(settings_panel)
	keyboard_panel = VBoxContainer.new()
	keyboard_panel.hide()
	right.add_child(keyboard_panel)
	var keyboard_heading := label(Loc.t("ui.keyboard"), 32)
	keyboard_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	keyboard_panel.add_child(keyboard_heading)
	_keyboard = KeyboardSettings.new()
	keyboard_panel.add_child(_keyboard)
	_keyboard.close_requested.connect(_toggle_keyboard)


func _ready() -> void:
	super()
	resized.connect(_fit_panel)
	_fit_panel()


func _fit_panel() -> void:
	var viewport_size := get_viewport_rect().size
	var compact := viewport_size.x < 850.0 or viewport_size.aspect() < 1.25
	_row.vertical = compact
	_keyboard.list_min_height = 300.0 if compact else 540.0
	var target := Vector2(640.0, 680.0) if compact else win_size
	var usable := (viewport_size - Vector2(36.0, 36.0)).max(Vector2.ONE)
	var factor := minf(usable.x / target.x, usable.y / target.y)
	panel.pivot_offset = target / 2.0
	panel.scale = Vector2.ONE * factor
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _toggle_settings() -> void:
	keyboard_panel.hide()
	settings_panel.visible = not settings_panel.visible
	_save_panel.visible = not settings_panel.visible
	_mark_section()
	if settings_panel.visible:
		await get_tree().process_frame
		if _row.vertical:
			_scroll.ensure_control_visible(settings_panel)
		else:
			_scroll.scroll_vertical = 0


func _toggle_keyboard() -> void:
	settings_panel.hide()
	keyboard_panel.visible = not keyboard_panel.visible
	_save_panel.visible = not keyboard_panel.visible
	_mark_section()
	if keyboard_panel.visible and _row.vertical:
		await get_tree().process_frame
		_scroll.scroll_vertical = roundi(_row.get_child(1).position.y)


## Zvýrazní tlačítko právě otevřené sekce (Nastavení / Ovládání).
func _mark_section() -> void:
	settings_button.set_pressed_no_signal(settings_panel.visible)
	keyboard_button.set_pressed_no_signal(keyboard_panel.visible)


func _on_open() -> void:
	for slot in _slots:
		_slots[slot].status.text = GameState.save_slot_status(slot)
		_slots[slot].load_button.disabled = not GameState.has_save(slot)


func _add_slot(slot: int) -> void:
	var group := VBoxContainer.new()
	_slots_box.add_child(group)
	var heading := label(("Slot %d" % slot) if slot else ("Automatické uložení" if Loc.language == "cs" else "Autosave"))
	heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	group.add_child(heading)
	var timestamp := label("")
	timestamp.add_theme_font_size_override("font_size", 22)
	group.add_child(timestamp)
	var h := HBoxContainer.new()
	group.add_child(h)
	if slot:
		var s := Button.new()
		s.text = Loc.t("ui.save")
		s.pressed.connect(_save_slot.bind(slot))
		h.add_child(s)
	var load_button := Button.new()
	load_button.text = Loc.t("ui.load")
	load_button.pressed.connect(func(): close(); GameState.load_game(slot))
	h.add_child(load_button)
	_slots[slot] = {"status": timestamp, "load_button": load_button}


func _save_slot(slot: int) -> void:
	if GameState.save_game(slot):
		_status.text = Loc.t("ui.saved")
		_on_open()
	else:
		_status.text = "Pozici se nepodařilo uložit." if Loc.language == "cs" else "Could not save the game."
