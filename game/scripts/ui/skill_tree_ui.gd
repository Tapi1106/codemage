class_name SkillTreeUI
extends GameWindow
## Strom dovedností (D-122): větve elementů, Arkána, Alchymie a nápověda k reakcím.

const SkillGraph = preload("res://scripts/ui/skill_graph.gd")

var _points: Label
var _graph: Control
var _split: BoxContainer
var _card: PanelContainer
var _branch: OptionButton
var _branch_list: VBoxContainer
var _branch_title: Label
var _help: Button
var _detail: RichTextLabel
var _learn: Button
var _selected := ""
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
	_split = BoxContainer.new()
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_theme_constant_override("separation", 20)
	body.add_child(_split)
	_branch_list = VBoxContainer.new()
	_branch_list.custom_minimum_size.x = 200
	_branch_list.add_theme_constant_override("separation", 2)
	_split.add_child(_branch_list)
	var tree := VBoxContainer.new()
	tree.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tree.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tree.add_theme_constant_override("separation", 6)
	_split.add_child(tree)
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
	_help.pressed.connect(_show_intro)
	nav.add_child(_help)
	_graph = SkillGraph.new()
	_graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph.chosen.connect(select)
	tree.add_child(_graph)
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", UiTheme.section_style())
	_split.add_child(_card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	_card.add_child(column)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", ink())
	column.add_child(_detail)
	_learn = UiTheme.make_primary(Button.new())
	_learn.pressed.connect(func(): learn(_selected))
	column.add_child(_learn)
	Skills.changed.connect(_on_skills_changed)


func _on_skills_changed() -> void:
	if visible:
		refresh()


func _fit_window() -> void:
	fit_panel(Vector2(640, 645 if Settings.readable_font else 620))
	var available := get_viewport_rect().size - Vector2(32, 32)
	_split.vertical = available.x < 1300
	_branch_list.visible = not _split.vertical
	_branch.visible = _split.vertical
	_card.custom_minimum_size = Vector2(0, 246) if _split.vertical else Vector2(380, 0)
	_graph.custom_minimum_size.y = clampf(available.y - 394, 180, 400) if available.x < 930 else 160.0


func _change_branch(index: int) -> void:
	_set_branch(index)
	_show_intro()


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
	var focus := _selected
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
	if _selected.is_empty():
		_show_intro()
	else:
		select(_selected)


func _show_intro() -> void:
	_selected = ""
	_graph.refresh("")
	var cs := Loc.language == "cs"
	var lines: Array = ["[b]%s[/b]" % ("Mixování elementů (reakce)" if cs else "Element mixing (reactions)")]
	lines.append(("Zasáhni nepřítele jedním elementem a do %d s jiným – vznikne reakce. Funguje od začátku; uzel „Zesílené mixování“ v Alchymii ji zesílí." if cs else
		"Hit an enemy with one element and within %d s with another – a reaction happens. It works from the start; “Stronger mixing” in Alchemy makes it stronger.") % int(Skills.MARK_SECONDS))
	var parts: Array = []
	for r in Skills.reaction_list():
		parts.append("%s+%s = [b]%s[/b]" % [Skills.element_name(Skills.element_index(r.pair[0])), Skills.element_name(Skills.element_index(r.pair[1])), Skills.txt(r.name)])
	# D-193: tabulka reakcí jen v bublině (a v Příručce) – okno zůstane klidné
	lines.append("[color=#9a8fb0]%s[/color]" % ("Vyber uzel ve stromu. Najeď sem myší pro tabulku všech %d reakcí (je i v Příručce)." if cs else
		"Pick a node. Hover here for the table of all %d reactions (also in the Guide).") % parts.size())
	_detail.text = "\n".join(lines)
	var plain: Array = []
	for part in parts:
		plain.append(str(part).replace("[b]", "").replace("[/b]", ""))
	_detail.tooltip_text = "\n".join(plain)
	_help.tooltip_text = _detail.tooltip_text
	_learn.hide()
	_detail.scroll_to_line(0)
	_learn.disabled = true


func _choose_branch(id: String) -> void:
	var branch := SkillGraph.branch_of(Skills.by_id[id])
	for i in _branch.item_count:
		if _branch.get_item_metadata(i) == branch:
			_set_branch(i)
			return


func select(id: String) -> void:
	if not Skills.by_id.has(id):
		return
	_selected = id
	_choose_branch(id)
	_detail.tooltip_text = ""
	_graph.refresh(id)
	var cs := Loc.language == "cs"
	var n: Dictionary = Skills.by_id[id]
	var why: String = Skills.blocked_reason(id)
	var lines: Array = ["[color=#e8b23a][b]%s[/b][/color]\n%s %d   ·   %s %d" % [Skills.txt(n.name),
		"cena" if cs else "cost", int(n.cost), "úroveň" if cs else "level", int(n.level)]]
	lines.append(Skills.txt(n.desc))
	if not n.requires.is_empty():
		lines.append(("Vyžaduje: " if cs else "Requires: ") + ", ".join(n.requires.map(func(r): return Skills.txt(Skills.by_id[r].name))))
	if n.branch == "gate":
		var rank := Skills.element_rank(Skills.element_index(str(n.params.element)))
		var growth: Dictionary = Balance.elements.growth
		lines.append(("Základní síla elementu +%d %%. Naučením navíc zesílí všechna tvoje kouzla o %d %%." if cs else
			"Base element power +%d %%. Learning it also makes all your spells %d %% stronger.") % [roundi(rank * float(growth.step) * 100), roundi(float(growth.mastery) * 100)])
		var e := Skills.element_info(Skills.element_index(str(n.params.element)))
		lines.append("[color=%s]%s – %s[/color]" % [e.color, Skills.element_code(e.enum), Skills.txt(e.effect)])
	var learned: bool = Skills.has(id) or (n.branch == "gate" and str(n.params.element) in GameState.known_elements)
	if learned:
		lines.append("[color=#a0dc8b][b]%s[/b][/color]" % ("Koupeno – už to funguje." if cs else "Bought – it already works."))
	elif why != "":
		lines.append("[color=#ef9c87]%s[/color]" % why)
	else:
		var cost := int(n.cost)
		var points_word := _points_word(cost) if cs else ("point" if cost == 1 else "points")
		lines.append("[color=#efbd73][b]%s[/b][/color]" % (("Můžeš koupit za %d %s." if cs else
			"You can buy it for %d %s.") % [cost, points_word]))
	if n.has("use"):
		lines.append("[b]%s[/b] %s" % ["Jak to použít:" if cs else "How to use it:", Skills.txt(n.use)])
	if str(n.get("code", "")) != "":
		lines.append("[code]%s[/code]" % str(n.code).replace("[", "[lb]"))
	_detail.text = "\n".join(lines)
	_detail.scroll_to_line(0)
	_learn.show()
	_learn.disabled = why != "" or learned
	_learn.text = ("Naučeno" if cs else "Learned") if learned else ("Naučit se" if cs else "Learn")


static func _points_word(n: int) -> String:
	return "bod" if n == 1 else ("body" if n < 5 else "bodů")


func learn(id: String) -> bool:
	if id == "" or not Skills.learn(id):
		return false
	Audio.play_sfx("skill_learn", -3.0)
	refresh()
	return true
