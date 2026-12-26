class_name SkillTreeUI
extends GameWindow
## Strom dovedností (D-122): větve elementů, Arkána, Alchymie a nápověda k reakcím.

const SkillGraph = preload("res://scripts/ui/skill_graph.gd")
const CARD_GRACE := 0.2

signal reactions_requested

var _points: Label
var _graph: SkillGraph
var _skill_card: SkillCard
var _branch: OptionButton
var _branch_list: VBoxContainer
var _branch_title: Label
var _help: Button
var _selected := ""
var _last_selected := ""
var _pinned := false
var _focus_preview := false
var _restoring_focus := false
var _outside_for := 0.0
var _card_bounds := Rect2()
var _card_anchor := Rect2()
var buttons: Dictionary = {}     ## id uzlu → Button


func _init() -> void:
	var cs := Loc.language == "cs"
	super("Strom dovedností" if cs else "Skill tree", "book", MAIN_SIZE)
	var toolbar := HFlowContainer.new()
	toolbar.add_theme_constant_override("h_separation", 20)
	toolbar.add_theme_constant_override("v_separation", 6)
	body.add_child(toolbar)
	_points = label("")
	_points.autowrap_mode = TextServer.AUTOWRAP_OFF
	toolbar.add_child(_points)
	for state in [[0, "Naučeno", "Learned", UiTheme.OK], [1, "Dostupné", "Available", UiTheme.ACCENT],
			[9, "Zamčeno", "Locked", UiTheme.DIM]]:
		var key := HBoxContainer.new()
		var marker := TextureRect.new()
		marker.texture = UiTheme.icon("widgets", state[0])
		marker.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
		key.add_child(marker)
		var caption := label(state[1] if cs else state[2])
		caption.autowrap_mode = TextServer.AUTOWRAP_OFF
		caption.add_theme_color_override("font_color", state[3])
		key.add_child(caption)
		toolbar.add_child(key)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	body.add_child(split)
	_branch_list = VBoxContainer.new()
	_branch_list.custom_minimum_size.x = 200
	_branch_list.add_theme_constant_override("separation", 2)
	split.add_child(_branch_list)
	var tree := VBoxContainer.new()
	tree.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tree.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tree.add_theme_constant_override("separation", 6)
	split.add_child(tree)
	var nav := HBoxContainer.new()
	tree.add_child(nav)
	_branch = OptionButton.new()
	_branch.custom_minimum_size.x = 188
	var group := ButtonGroup.new()
	for branch: Dictionary in Skills.data.branches:
		if branch.id != "gate":
			_branch.add_item(Skills.txt(branch.name))
			var index := _branch.item_count - 1
			_branch.set_item_metadata(index, branch.id)
			var item := UiTheme.make_menu_item(Button.new())
			item.text = Skills.txt(branch.name)
			var element_index := Skills.element_index(branch.id)
			if element_index >= 0:
				var element := Skills.element_info(element_index)
				item.tooltip_text = "%s – %s" % [Skills.element_code(element.enum), Skills.txt(element.effect)]
				_branch.set_item_tooltip(index, item.tooltip_text)
				if index == 0:
					_branch.tooltip_text = item.tooltip_text
			item.toggle_mode = true
			item.button_group = group
			item.set_pressed_no_signal(index == 0)
			item.pressed.connect(_change_branch.bind(index))
			_branch_list.add_child(item)
			var count := Label.new()
			count.name = "Count"
			count.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 10)
			count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			count.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			count.mouse_filter = Control.MOUSE_FILTER_IGNORE
			item.add_child(count)
	_branch.item_selected.connect(_change_branch)
	nav.add_child(_branch)
	_branch_title = label("")
	_branch_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_branch_title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_branch_title.autowrap_mode = TextServer.AUTOWRAP_OFF
	_branch_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	nav.add_child(_branch_title)
	_help = Button.new()
	_help.text = "Reakce elementů" if cs else "Element reactions"
	_help.tooltip_text = _reaction_tooltip()
	_help.pressed.connect(_open_reactions)
	nav.add_child(_help)
	_graph = SkillGraph.new()
	_graph.custom_minimum_size.y = 160.0
	_graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph.chosen.connect(_pin_card)
	_graph.hovered.connect(_on_node_hover)
	_graph.focused.connect(_on_node_focus)
	tree.add_child(_graph)
	_skill_card = SkillCard.new()
	_skill_card.learn_requested.connect(func(): learn(_selected))
	add_child(_skill_card)
	visibility_changed.connect(func():
		if not visible:
			_hide_card())
	set_process(false)
	Skills.changed.connect(_on_skills_changed)


func _on_skills_changed() -> void:
	if visible:
		refresh()


func _fit_window() -> void:
	fit_panel(Vector2(640, 510))
	var available := get_viewport_rect().size - Vector2(32, 32)
	_branch_list.visible = available.x >= 1300
	_branch.visible = not _branch_list.visible
	_branch_title.visible = not _branch.visible


func _change_branch(index: int) -> void:
	_hide_card()
	_set_branch(index)


func _set_branch(index: int) -> void:
	_branch.select(index)
	_branch.tooltip_text = _branch.get_item_tooltip(index)
	for i in _branch_list.get_child_count():
		_branch_list.get_child(i).set_pressed_no_signal(i == index)
	_graph.show_branch(_branch.get_item_metadata(index))
	# V širokém okně nahrazuje rozbalovací seznam: co větev umí, ne jen jak se jmenuje.
	var element := Skills.element_index(_branch.get_item_metadata(index))
	_branch_title.visible = not _branch.visible
	_branch_title.text = _branch.get_item_text(index) if element < 0 else "%s (%s %s) – %s" % [_branch.get_item_text(index),
		"síla" if Loc.language == "cs" else "power", Skills.element_power_text(element), Skills.txt(Skills.element_info(element).effect)]
	_branch_title.tooltip_text = _branch_title.text


func _on_open() -> void:
	refresh()
	var focus := _last_selected
	if focus.is_empty() and Skills.free_points() > 0:
		for node in Skills.data.nodes:
			if Skills.blocked_reason(node.id).is_empty():
				focus = node.id
				break
	if Skills.by_id.has(focus):
		_choose_branch(focus)
	_graph.reset_zoom()


func refresh() -> void:
	var cs := Loc.language == "cs"
	var points := Skills.free_points()
	_points.text = ("Body k utracení: %d" if cs else "Points to spend: %d") % points
	_points.add_theme_color_override("font_color", UiTheme.ACCENT if points > 0 else UiTheme.DIM)
	buttons = _graph.buttons
	for i in _branch_list.get_child_count():
		var progress: Vector2i = _graph.progress(_branch.get_item_metadata(i))
		var count: Label = _branch_list.get_child(i).get_node("Count")
		count.text = "%d/%d" % [progress.x, progress.y]
		count.add_theme_color_override("font_color", UiTheme.OK if progress.x == progress.y else UiTheme.DIM)
	_graph.refresh(_selected)
	_set_branch(_branch.selected)
	if not _selected.is_empty():
		_skill_card.show_skill(_selected)
		_place_card(true)


func _reaction_tooltip() -> String:
	var cs := Loc.language == "cs"
	var lines: PackedStringArray = [
		("Zasáhni nepřítele dvěma různými elementy do %d s." if cs else
		"Hit an enemy with two different elements within %d s.") % int(Skills.MARK_SECONDS),
		"Reakce fungují od začátku. „Zesílené mixování“ v Alchymii je posílí." if cs else
		"Reactions work from the start. “Stronger mixing” in Alchemy boosts them.",
		"Kliknutím otevřeš příručku." if cs else "Click to open the Guide.",
		""]
	for r in Skills.reaction_list():
		lines.append("%s + %s = %s" % [Skills.element_name(Skills.element_index(r.pair[0])),
			Skills.element_name(Skills.element_index(r.pair[1])), Skills.txt(r.name)])
	return "\n".join(lines)


func _open_reactions() -> void:
	close()
	reactions_requested.emit()


func _choose_branch(id: String) -> void:
	var branch := SkillGraph.branch_of(Skills.by_id[id])
	for i in _branch.item_count:
		if _branch.get_item_metadata(i) == branch:
			_set_branch(i)
			return


func select(id: String) -> void:
	if not Skills.by_id.has(id):
		return
	_choose_branch(id)
	_graph.reveal_node(id)
	_pin_card(id)


func _show_card(id: String) -> void:
	_outside_for = 0.0
	if id == _selected:
		return
	_selected = id
	_last_selected = id
	_graph.highlight(id)
	_skill_card.show_skill(id)
	_place_card(true)
	_skill_card.show()
	set_process(true)


func _pin_card(id: String) -> void:
	_pinned = true
	_show_card(id)


func _on_node_hover(id: String) -> void:
	if not _pinned:
		_focus_preview = false
		_show_card(id)


func _on_node_focus(id: String) -> void:
	if _restoring_focus or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		return
	_pinned = false
	_focus_preview = true
	_graph.reveal_node(id)
	_show_card(id)


func _hide_card() -> void:
	_selected = ""
	_pinned = false
	_focus_preview = false
	_skill_card.hide()
	_graph.highlight("")
	set_process(false)


func _place_card(force := false) -> bool:
	var button := buttons.get(_selected) as Button
	if not is_instance_valid(button) or not button.is_visible_in_tree():
		return false
	var inverse := get_global_transform().affine_inverse()
	var anchor := inverse * button.get_global_rect().intersection(_graph.get_global_rect())
	if not anchor.has_area():
		return false
	var bounds := (inverse * panel.get_global_rect()).intersection(Rect2(Vector2.ZERO, size)).grow(-12)
	if force or anchor != _card_anchor or bounds != _card_bounds:
		_card_anchor = anchor
		_card_bounds = bounds
		_skill_card.place(anchor, bounds)
	return true


func _process(delta: float) -> void:
	if covered(self) or not _place_card():
		_hide_card()
		return
	var mouse := get_local_mouse_position()
	if _pinned or (_focus_preview and _graph.focused_id() == _selected) or _card_anchor.has_point(mouse) \
			or _skill_card.get_rect().has_point(mouse):
		_outside_for = 0.0
	else:
		_outside_for += delta
		if _outside_for >= CARD_GRACE:
			_hide_card()


func _input(event: InputEvent) -> void:
	if not visible or covered(self):
		return
	var pad := event as InputEventJoypadButton
	var pad_cancel := pad != null and pad.pressed and pad.button_index == JOY_BUTTON_B
	if pad_cancel or event.is_action_pressed("ui_cancel", true) or event.is_action_pressed("pause", true):
		if not event.is_echo():
			if _pinned:
				var button := buttons.get(_selected) as Button
				_hide_card()
				if is_instance_valid(button) and button.is_visible_in_tree():
					_restoring_focus = true
					button.grab_focus()
					_restoring_focus = false
			else:
				close()
		get_viewport().set_input_as_handled()
		return
	var pad_accept := pad != null and pad.is_action_pressed("interact")
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var mouse: Vector2 = get_global_transform_with_canvas().affine_inverse() * event.position
		if _pinned and not _skill_card.get_rect().has_point(mouse) and not _card_anchor.has_point(mouse):
			_hide_card()
	elif pad_accept or event.is_action_pressed("ui_accept"):
		var id := _graph.focused_id()
		if not id.is_empty():
			_pin_card(id)
			_skill_card.focus_action()
			get_viewport().set_input_as_handled()
			return
		if pad_accept and _skill_card.learn_button.has_focus():
			learn(_selected)
			get_viewport().set_input_as_handled()
			return
	if get_viewport().gui_get_focus_owner() == null and _is_arrow(event):
		_focus_first()
		get_viewport().set_input_as_handled()
		return
	if _skill_card.visible and _skill_card.scroll_from_focus(event):
		get_viewport().set_input_as_handled()
		return
	super(event)


static func _is_arrow(event: InputEvent) -> bool:
	return ["ui_left", "ui_right", "ui_up", "ui_down"].any(func(action: String) -> bool: return event.is_action_pressed(action))


## Kdo hraje bez myši, začne šipkou nebo páčkou na naposledy vybraném uzlu, jinak na prvním viditelném.
func _focus_first() -> void:
	var shown: Array = buttons.keys().filter(func(id: String) -> bool: return buttons[id].is_visible_in_tree())
	if not shown.is_empty():
		(buttons[_last_selected if _last_selected in shown else shown[0]] as Button).grab_focus()


func learn(id: String) -> bool:
	if id == "" or not Skills.learn(id):
		return false
	Audio.play_sfx("skill_learn", -3.0)
	if not visible:
		refresh()
	return true
