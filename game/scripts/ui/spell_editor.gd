class_name SpellEditor
extends Control
## Grimoár: editor kouzel ve 4 rychlých slotech. Otevírá se klávesou Tab, hra se pozastaví.

signal closed

var code_panel: CodePanel
var _name_edit: LineEdit
var _slot_buttons: Array = []
var _slot := 0
var _info: Label
var _save_button: Button


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UiTheme.get_theme()
	visible = false

	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.04, 0.08, 0.82)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)

	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiTheme.book_style())
	panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel.offset_left = 60
	panel.offset_top = 40
	panel.offset_right = -60
	panel.offset_bottom = -40
	add_child(panel)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 12)
	panel.add_child(root)

	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 8)
	root.add_child(left)

	var header := HBoxContainer.new()
	left.add_child(header)
	var title := Label.new()
	title.text = "GRIMOÁR"
	title.add_theme_font_size_override("font_size", 33)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	header.add_child(title)
	for i in GameState.SLOT_COUNT:
		var b := Button.new()
		b.text = " %d " % (i + 1)
		b.toggle_mode = true
		b.pressed.connect(select_slot.bind(i))
		header.add_child(b)
		_slot_buttons.append(b)
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = "jméno kouzla"
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(_name_edit)

	code_panel = CodePanel.new()
	code_panel.entry_function = "cast"
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(code_panel)

	var buttons := HBoxContainer.new()
	left.add_child(buttons)
	_save_button = Button.new()
	_save_button.text = "Uložit (Ctrl+S)"
	_save_button.pressed.connect(save)
	buttons.add_child(_save_button)
	var close_b := Button.new()
	close_b.text = "Zavřít (Esc)"
	close_b.pressed.connect(close)
	buttons.add_child(close_b)
	_info = Label.new()
	_info.add_theme_color_override("font_color", UiTheme.DIM)
	buttons.add_child(_info)

	var help := RichTextLabel.new()
	help.custom_minimum_size = Vector2(400, 0)
	help.bbcode_enabled = true
	help.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	help.add_theme_color_override("default_color", UiTheme.INK)
	help.add_theme_font_size_override("normal_font_size", 22)
	help.text = _api_help()
	root.add_child(help)


func _api_help() -> String:
	return """[color=#7a1f2b]HERNÍ API[/color]
[color=#1d3b2a]void cast(Mage& me, World& world)[/color]

[color=#7a1f2b]Mage[/color]
 me.shoot(Element e, Vec2 dir, int power)
 me.heal(int amount)
 me.shield(int strength, double s)
 me.dash(Vec2 dir)
 me.hp()  me.mana()  me.pos()  me.facing()

[color=#7a1f2b]World[/color]
 Enemy* world.nearestEnemy()
 world.distance(Vec2 a, Vec2 b)

[color=#7a1f2b]Enemy*[/color]
 e->hp()  e->pos()  e->weakness()  e->isBoss()

[color=#7a1f2b]Ostatní[/color]
 wait(double s)   rand(min, max)
 print(...)       Vec2(x, y)
 Element::Fire Water Lightning Earth Heal

[color=#6b3a2e]Mana = cena akcí + 1 za každých 250 kroků.
Efektivní kód je levnější.[/color]"""


func open(slot := -1) -> void:
	if slot >= 0:
		_slot = slot
	visible = true
	get_tree().paused = true
	code_panel.flags = GameState.feature_flags()
	code_panel.language = GameState.language
	code_panel.statement_limit = GameState.wand_statement_limit()
	select_slot(_slot)
	code_panel.editor.grab_focus()


func close() -> void:
	visible = false
	get_tree().paused = false
	closed.emit()


func select_slot(i: int) -> void:
	_slot = i
	for j in _slot_buttons.size():
		_slot_buttons[j].button_pressed = j == i
		_slot_buttons[j].disabled = j >= GameState.wand_slot_count()
	var s: SpellData = GameState.grimoire[i]
	_name_edit.text = s.name
	code_panel.set_code(s.code if not s.is_empty() else "void cast(Mage& me, World& world) {\n    \n}\n")
	_info.text = "Fáze jazyka %d · hůlka: %s" % [GameState.language_phase, GameState.tier_info(GameState.wand_tier).name_cs]


## Uloží kouzlo do slotu. Kouzlo s chybou se uloží, ale nepůjde seslat; přes limit se neuloží.
func save() -> bool:
	var r := code_panel.compile_now()
	if r.get("over_limit", false):
		_info.text = "Nelze uložit: překročen limit příkazů hůlky."
		return false
	GameState.set_spell(_slot, _name_edit.text.strip_edges() if _name_edit.text.strip_edges() != "" else "Kouzlo %d" % (_slot + 1), code_panel.get_code())
	_info.text = "Uloženo." if r.ok else "Uloženo s chybami – kouzlo nepůjde seslat."
	return true


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		if event.is_action_pressed("open_editor") and not get_tree().paused:
			open()
			get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed:
		if event.keycode == KEY_ESCAPE:
			close()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_S and event.ctrl_pressed:
			save()
			get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	# Ctrl+S / Esc i když má fokus CodeEdit
	if visible and event is InputEventKey and event.pressed:
		if event.keycode == KEY_S and event.ctrl_pressed:
			save()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_ESCAPE:
			close()
			get_viewport().set_input_as_handled()
