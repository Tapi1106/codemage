class_name KeyboardSettings
extends VBoxContainer
## Změna hlavní klávesy. Alternativní klávesy a gamepad zůstávají dostupné.

const LABELS := {
	"move_left": ["Pohyb vlevo", "Move left"],
	"move_right": ["Pohyb vpravo", "Move right"],
	"move_up": ["Pohyb nahoru", "Move up"],
	"move_down": ["Pohyb dolů", "Move down"],
	"turn_left": ["Otočit pohled vlevo", "Turn view left"],
	"turn_right": ["Otočit pohled vpravo", "Turn view right"],
	"dash": ["Úskok", "Dash"],
	"jump": ["Skok", "Jump"],
	"toggle_perspective": ["Přepnout pohled kamery", "Switch camera perspective"],
	"interact": ["Interakce", "Interact"],
	"hack": ["Hackování kouzla", "Hack spell"],
	"cast_1": ["Kouzlo 1", "Spell 1"],
	"cast_2": ["Kouzlo 2", "Spell 2"],
	"cast_3": ["Kouzlo 3", "Spell 3"],
	"cast_4": ["Kouzlo 4", "Spell 4"],
	"potion_health": ["Lektvar zdraví", "Health potion"],
	"potion_mana": ["Lektvar many", "Mana potion"],
	"pause": ["Pauza", "Pause"],
	"quest_log": ["Deník", "Journal"],
	"guide_book": ["Příručka", "Guidebook"],
	"inventory": ["Inventář", "Inventory"],
	"character_stats": ["Statistiky postavy", "Character stats"],
	"knowledge": ["Strom Znalostí", "Knowledge tree"],
	"skills": ["Strom dovedností", "Skill tree"],
	"toggle_map": ["Mapa", "Map"],
	"quick_save": ["Rychlé uložení", "Quick save"],
	"quick_load": ["Rychlé načtení", "Quick load"],
}

const ACTION_GROUPS := {
	"ui.keyboard_movement": ["move_left", "move_right", "move_up", "move_down", "turn_left", "turn_right", "dash", "jump", "toggle_perspective"],
	"ui.keyboard_combat": ["cast_1", "cast_2", "cast_3", "cast_4", "hack", "potion_health", "potion_mana"],
	"ui.keyboard_windows": ["pause", "quest_log", "guide_book", "inventory", "character_stats", "knowledge", "skills", "toggle_map"],
	"ui.keyboard_other": ["interact", "quick_save", "quick_load"],
}
const CAPTURE_COLORS := ["font_color", "font_focus_color", "font_hover_color"]

var _standalone := false
var _buttons: Dictionary = {}
var _status: Label
var _capturing := ""
var _list: ScrollContainer
var list_min_height := 300.0:
	set(value):
		list_min_height = value
		if is_instance_valid(_list):
			_list.custom_minimum_size.y = value
signal close_requested


static func open_from(parent: Node) -> void:
	var available := parent.get_viewport().get_visible_rect().size - Vector2(32, 36)
	var window := GameWindow.new(Loc.t("ui.keyboard"), "wood", available.min(Vector2(900, 740)))
	window.pauses = false
	var controls := KeyboardSettings.new()
	controls._standalone = true
	controls.list_min_height = clampf(available.y - 220, 100, 300)
	controls.size_flags_vertical = Control.SIZE_EXPAND_FILL
	window.body.add_child(controls)
	controls.close_requested.connect(window.close)
	window.closed.connect(window.queue_free)
	parent.add_child(window)
	window.open()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_theme_constant_override("separation", 12)
	_list = ScrollContainer.new()
	_list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_ALWAYS
	_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_list.custom_minimum_size.y = list_min_height
	_list.follow_focus = true
	add_child(_list)
	var groups := VBoxContainer.new()
	groups.add_theme_constant_override("separation", 20)
	groups.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_child(groups)
	for key: String in ACTION_GROUPS:
		var rows := VBoxContainer.new()
		rows.add_theme_constant_override("separation", 6)
		groups.add_child(rows)
		var heading := Label.new()
		heading.text = Loc.t(key)
		heading.add_theme_color_override("font_color", UiTheme.ACCENT)
		rows.add_child(heading)
		for action: String in ACTION_GROUPS[key]:
			_add_binding_row(rows, action)

	_status = Label.new()
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_status)
	var footer := HFlowContainer.new()
	footer.add_theme_constant_override("h_separation", 12)
	add_child(footer)
	var reset := Button.new()
	reset.text = Loc.t("ui.keyboard_reset")
	reset.pressed.connect(_reset)
	footer.add_child(reset)
	if _standalone:
		var done := Button.new()
		done.text = Loc.t("ui.close")
		done.pressed.connect(func(): close_requested.emit())
		footer.add_child(done)
	visibility_changed.connect(_cancel_capture)
	_refresh()


func _add_binding_row(rows: VBoxContainer, action: String) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	rows.add_child(row)
	var label := Label.new()
	label.text = _name_for(action)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(label)
	var button := Button.new()
	button.custom_minimum_size.x = 232
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.pressed.connect(_begin_capture.bind(action))
	row.add_child(button)
	_buttons[action] = button


func _name_for(action: String) -> String:
	return LABELS.get(action, [action, action])[0 if Loc.language == "cs" else 1]


func _refresh() -> void:
	for action in _buttons:
		var button: Button = _buttons[action]
		button.text = Controls.key_caption(action) if not Controls.key_caption(action).is_empty() else "—"
		for color_name: String in CAPTURE_COLORS:
			button.remove_theme_color_override(color_name)
	_status.add_theme_color_override("font_color", UiTheme.DIM)
	_status.text = Loc.t("ui.keyboard_help")


func _begin_capture(action: String) -> void:
	_refresh()
	_capturing = action
	var button: Button = _buttons[action]
	button.text = Loc.t("ui.keyboard_waiting")
	for color_name: String in CAPTURE_COLORS:
		button.add_theme_color_override(color_name, UiTheme.ACCENT)
	_status.add_theme_color_override("font_color", UiTheme.ACCENT)
	_status.text = Loc.t("ui.keyboard_press") % _name_for(action)


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if _capturing.is_empty():
		if event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			close_requested.emit()
		return
	if not event.is_pressed() or event.is_echo():
		return
	var key := KEY_NONE
	if event is InputEventKey:
		key = event.physical_keycode
	elif event is InputEventMouseButton and _capturing.begins_with("cast_"):
		key = -int(event.button_index)
	if key == KEY_NONE:
		return
	get_viewport().set_input_as_handled()
	var action := _capturing
	_capturing = ""
	if key == KEY_ESCAPE:
		_refresh()
		return
	var conflict := Controls.conflicting_action(action, key)
	if not conflict.is_empty():
		_refresh()
		_status.text = Loc.t("ui.keyboard_conflict") % _name_for(conflict)
		return
	Settings.keyboard_overrides[action] = key
	Settings.apply()
	Settings.save_settings()
	_refresh()


func _cancel_capture() -> void:
	if not is_visible_in_tree():
		_capturing = ""
		_refresh()


func _reset() -> void:
	_capturing = ""
	Settings.keyboard_overrides = {}
	Settings.apply()
	Settings.save_settings()
	_refresh()
