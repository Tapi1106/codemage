class_name KnowledgeTree
extends GameWindow
## Strom pojmů po regionech s přehledem výuky a podrobnostmi vybraného pojmu.

const ProgressGraph = preload("res://scripts/ui/progress_graph.gd")
const COLUMN_GAP := 20
const COLUMN_MIN_WIDTH := 272
const STATUS := {
	"unknown": ["Neznámý", "Unknown", UiTheme.DIM, 9],
	"familiar": ["Seznámen", "Familiar", UiTheme.ACCENT, 2],
	"mastered": ["Procvičený", "Practised", UiTheme.OK, 2],
	"proven": ["Zvládnutý", "Mastered", UiTheme.OK, 0],
}

var view: HBoxContainer
var _detail: RichTextLabel
var _summary: Label
var _titles: Label
var _scroll: ScrollContainer
var progress_view: RichTextLabel
var _tabs: TabContainer
var _split: BoxContainer
var _region_picker: OptionButton
var _progress_panel: BoxContainer
var _progress_scroll: ScrollContainer
var _progress_graph: Control
var _progress_details: VBoxContainer
var _progress_heading: Label
var _selected_region := 0
var _selected_concept := ""
var _columns := {}
var _concept_buttons := {}


func _init() -> void:
	var cs := Loc.language == "cs"
	super("Strom Znalostí" if cs else "Tree of Knowledge", "book", MAIN_SIZE)
	_tabs = TabContainer.new()
	_tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_tabs)
	var concepts := VBoxContainer.new()
	concepts.add_theme_constant_override("separation", 12)
	_tabs.add_child(concepts)
	_tabs.set_tab_title(0, "Strom pojmů" if cs else "Concept tree")
	var toolbar := HFlowContainer.new()
	toolbar.add_theme_constant_override("h_separation", 20)
	concepts.add_child(toolbar)
	_region_picker = OptionButton.new()
	_region_picker.fit_to_longest_item = false
	_region_picker.clip_text = true
	_region_picker.custom_minimum_size.x = 420
	_region_picker.item_selected.connect(_jump_to_region)
	toolbar.add_child(_region_picker)
	_summary = label("")
	_summary.autowrap_mode = TextServer.AUTOWRAP_OFF
	_summary.mouse_filter = Control.MOUSE_FILTER_STOP
	_summary.add_theme_color_override("font_color", UiTheme.DIM)
	toolbar.add_child(_summary)
	_titles = label("")
	_titles.autowrap_mode = TextServer.AUTOWRAP_OFF
	toolbar.add_child(_titles)
	_split = BoxContainer.new()
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_theme_constant_override("separation", 20)
	concepts.add_child(_split)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_scroll.resized.connect(_resize_columns)
	_split.add_child(_scroll)
	view = HBoxContainer.new()
	view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	view.add_theme_constant_override("separation", COLUMN_GAP)
	_scroll.add_child(view)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", UiTheme.TEXT)
	_detail.meta_clicked.connect(_on_meta)
	_split.add_child(_detail)
	_progress_panel = BoxContainer.new()
	_progress_panel.add_theme_constant_override("separation", 20)
	_tabs.add_child(_progress_panel)
	_tabs.set_tab_title(1, "Postup a co umím" if cs else "Progress and what I know")
	_progress_scroll = ScrollContainer.new()
	_progress_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_progress_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_progress_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_progress_scroll.follow_focus = true
	_progress_panel.add_child(_progress_scroll)
	_progress_graph = ProgressGraph.new()
	_progress_graph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_progress_graph.chosen.connect(func(id: String): _show_region(int(id)))
	_progress_scroll.add_child(_progress_graph)
	_progress_details = VBoxContainer.new()
	_progress_details.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_progress_details.add_theme_constant_override("separation", 6)
	_progress_panel.add_child(_progress_details)
	_progress_heading = label("", UiTheme.TITLE_SIZE)
	_progress_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	_progress_details.add_child(_progress_heading)
	progress_view = RichTextLabel.new()
	progress_view.bbcode_enabled = true
	progress_view.selection_enabled = true
	progress_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	progress_view.add_theme_color_override("default_color", UiTheme.TEXT)
	_progress_details.add_child(progress_view)
	_tabs.tab_changed.connect(_apply_tab)
	_apply_tab(0)


func _fit_window() -> void:
	fit_panel(Vector2(640, 580))
	var width := get_viewport_rect().size.x - 32
	_split.vertical = width < 720
	_detail.custom_minimum_size = Vector2(0, 208) if _split.vertical else Vector2(320, 0)
	_progress_panel.vertical = width < 1020
	_progress_details.custom_minimum_size = Vector2(0, 222) if _progress_panel.vertical else Vector2(420, 0)


func _show_region(region: int) -> void:
	_selected_region = region
	_progress_graph.refresh(LearningProgress.region_rows(), str(region))
	_progress_heading.text = LearningProgress.region_name(region)
	progress_view.text = LearningProgress.bbcode(region).replace("[font_size=30]", "[font_size=33]").replace("[font_size=25]", "[font_size=22]")
	progress_view.scroll_to_line(0)


func _on_open() -> void:
	refresh()


func refresh() -> void:
	_rebuild_columns()
	var n := Knowledge.counts()
	_summary.text = ("Zvládnuto %d z %d · Procvičeno %d · Seznámení %d" if Loc.language == "cs" else
		"Mastered %d of %d · Practised %d · Familiar %d") % [n.proven, Knowledge.concepts.size(), n.mastered, n.familiar]
	var title := "Arcimág %s" if Loc.language == "cs" else "%s Archmage"
	_summary.tooltip_text = title % CodeLanguage.current().label
	_summary.tooltip_text += (" · získán" if Loc.language == "cs" else " · earned") if Knowledge.archmage() else (
		" · zvládni celý strom pojmů" if Loc.language == "cs" else " · master the whole concept tree")
	_titles.visible = "project_master" in GameState.flags
	if _titles.visible:
		var master := ("Mistr %s" if Loc.language == "cs" else "%s Master") % CodeLanguage.current().label
		_titles.text = ((title % CodeLanguage.current().label) + " · " if Knowledge.archmage() else "") + master
		_summary.tooltip_text += "\n" + master
	_summary.accessibility_description = _summary.tooltip_text
	if progress_view.visible:
		_show_region(_selected_region)
	var region := str(GameState.region)
	if _concept_buttons.has(_selected_concept):
		_show(_selected_concept)
		region = str(Knowledge.by_id[_selected_concept].region)
	else:
		_selected_concept = ""
		_detail.text = ("[b]Vyber pojem[/b]\nZobrazí se jeho stav, související pojmy a další krok.\n\n"
			+ "Procvičování najdeš na nástěnce ve vesnici." if Loc.language == "cs" else
			"[b]Choose a concept[/b]\nSee its status, related concepts and your next step.\n\n"
			+ "Find practice challenges on the village board.")
	var index := Knowledge.region_order.find(region)
	if index >= 0:
		_region_picker.select(index)
		_jump_to_region.call_deferred(index)


func _rebuild_columns() -> void:
	for child in view.get_children():
		child.free()
	_region_picker.clear()
	_columns.clear()
	_concept_buttons.clear()
	var group := ButtonGroup.new()
	for region: String in Knowledge.region_order:
		var title := Tutorial.txt(Knowledge.region_names.get(region, region))
		_region_picker.add_item(("%s · " % region if region.is_valid_int() else "") + title)
		var column := VBoxContainer.new()
		column.custom_minimum_size.x = COLUMN_MIN_WIDTH
		column.add_theme_constant_override("separation", 6)
		view.add_child(column)
		_columns[region] = column
		var heading := label(_region_picker.get_item_text(_region_picker.item_count - 1))
		heading.custom_minimum_size.y = 56
		heading.add_theme_color_override("font_color", UiTheme.ACCENT)
		column.add_child(heading)
		var rows := ScrollContainer.new()
		rows.name = "Concepts"
		rows.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rows.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		rows.follow_focus = true
		column.add_child(rows)
		var list := VBoxContainer.new()
		list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rows.add_child(list)
		for concept: Dictionary in Knowledge.concepts_of_region(region):
			var id: String = concept.id
			var state: Array = STATUS[Knowledge.stage(id)]
			var button := UiTheme.make_menu_item(Button.new())
			button.custom_minimum_size.y = 76
			button.toggle_mode = true
			button.button_group = group
			button.pressed.connect(_show.bind(id))
			button.accessibility_name = Knowledge.name_of(id) + " · " + state[0 if Loc.language == "cs" else 1]
			list.add_child(button)
			_concept_buttons[id] = button
			var contents := VBoxContainer.new()
			contents.mouse_filter = Control.MOUSE_FILTER_IGNORE
			contents.add_theme_constant_override("separation", 0)
			button.add_child(contents)
			contents.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			contents.offset_left = 12
			contents.offset_right = -12
			contents.offset_top = 2
			contents.add_child(label(Knowledge.name_of(id)))
			var badge := HBoxContainer.new()
			badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
			contents.add_child(badge)
			var status := label(state[0 if Loc.language == "cs" else 1])
			status.autowrap_mode = TextServer.AUTOWRAP_OFF
			status.add_theme_color_override("font_color", state[2])
			var marker := TextureRect.new()
			marker.texture = UiTheme.icon("widgets", state[3])
			marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
			marker.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
			badge.add_child(marker)
			badge.add_child(status)
			contents.minimum_size_changed.connect(func():
				button.custom_minimum_size.y = contents.get_combined_minimum_size().y + 6)
			button.tooltip_text = button.accessibility_name
	_resize_columns()


func _resize_columns() -> void:
	var visible_columns := maxi(1, floori((_scroll.size.x + COLUMN_GAP) / (COLUMN_MIN_WIDTH + COLUMN_GAP)))
	var width := maxf(COLUMN_MIN_WIDTH, floorf((_scroll.size.x - (visible_columns - 1) * COLUMN_GAP) / visible_columns))
	for column: Control in _columns.values():
		column.custom_minimum_size.x = width


func _jump_to_region(index: int) -> void:
	var column: Control = _columns.get(Knowledge.region_order[index])
	if column == null:
		return
	_scroll.scroll_horizontal = roundi(column.position.x)
	(column.get_node("Concepts") as ScrollContainer).scroll_vertical = 0


## Přepne mezi stromem pojmů a podrobným postupem.
func show_progress(on: bool) -> void:
	var tab := int(on)
	if _tabs.current_tab == tab:
		_apply_tab(tab)
	else:
		_tabs.current_tab = tab


func _apply_tab(tab: int) -> void:
	var on := tab == 1
	_scroll.visible = not on
	_detail.visible = not on
	progress_view.visible = on
	if on:
		_show_region(_selected_region if _selected_region > 0 else clampi(GameState.region, 1, LearningProgress.REGION_COUNT))


## Kdy a kde se dá pojem ověřit zkouškou.
func _exam_note(id: String, cs: bool) -> String:
	if Knowledge.exam_templates(id).is_empty():
		return "Pojem máš procvičený." if cs else "You've practised this concept."
	var wait := Knowledge.exam_wait(id)
	if wait > 0:
		return ("Další zkouška bez nápověd bude na nástěnce. Zbývá úloh: %d." if cs
			else "The next exam without hints will be on the village board. Quests to go: %d.") % wait
	return ("Pojem čeká na zkoušku bez nápověd. Najdeš ji na nástěnce ve vesnici." if cs
		else "This concept is ready for an exam without hints. Find it on the village board.")


func _show(id: String) -> void:
	var c: Dictionary = Knowledge.by_id[id]
	var st := Knowledge.stage(id)
	var e: Dictionary = Knowledge.progress.get(id, {})
	var state: Array = STATUS[st]
	var cs := Loc.language == "cs"
	if _selected_concept != id and _concept_buttons.has(_selected_concept):
		_concept_buttons[_selected_concept].set_pressed_no_signal(false)
	_selected_concept = id
	_concept_buttons[id].set_pressed_no_signal(true)
	var region_index := Knowledge.region_order.find(str(c.region))
	if region_index >= 0:
		_region_picker.select(region_index)
	var title := Knowledge.name_of(id).replace("[", "[lb]")
	var lines: Array = ["[color=#e8b23a][b]%s[/b][/color]" % title,
		"[color=#%s]%s[/color] · %s" % [(state[2] as Color).to_html(false), state[0 if cs else 1],
			Tutorial.txt(Knowledge.region_names.get(str(c.region), str(c.region)))]]
	lines.append(("Úlohy bez nápovědy 3. úrovně: %d / %d" if cs else "Quests without tier 3 hints: %d / %d") % [
		e.get("quests", []).size(), Knowledge.mastery_quests])
	if int(e.get("errors", 0)) > 0:
		lines.append(("Chyby: %d" if cs else "Errors: %d") % int(e.errors))
	match st:
		"unknown":
			lines.append("\n" + ("Seznam se s pojmem v lekci nebo úloze v tomto regionu." if cs else
				"Meet this concept in a lesson or quest in this region."))
		"familiar":
			lines.append("\n" + ("Splň další úlohy s tímto pojmem. Opakování nabízí nástěnka ve vesnici." if cs else
				"Complete more quests using this concept. Find practice on the village board."))
		"mastered":
			lines.append("\n" + _exam_note(id, cs))
		"proven":
			lines.append("\n" + (("Zkoušky splněné: %d. " if cs else "Exams passed: %d. ") % int(e.exams)) + _exam_note(id, cs))
	if not c.requires.is_empty():
		lines.append("\n" + ("Navazuje na" if cs else "Builds on") + "\n" + ", ".join(c.requires.map(_concept_link)))
	var next := Knowledge.concepts.filter(func(other): return id in other.requires)
	if not next.is_empty():
		lines.append("\n" + ("Navazující pojmy" if cs else "Related next concepts") + "\n"
			+ ", ".join(next.map(func(other): return _concept_link(other.id))))
	if Codex.has_entry(id) and id in GameState.codex:
		lines.append("[url=codex:%s][color=#e8b23a]Kodex ▸ %s[/color][/url]" % [id, Codex.title(id)])
	if int(c.get("act", 1)) == 2:
		lines.append("2. dějství „Za Branou“ – se skutečným kompilátorem." if cs else
			"Act II: Beyond the Gate, with a real compiler.")
	_detail.text = "\n".join(lines)
	_detail.scroll_to_line(0)


func _concept_link(id: String) -> String:
	return "[url=concept:%s][color=#e8b23a]%s[/color][/url]" % [id, Knowledge.name_of(id).replace("[", "[lb]")]


func _on_meta(meta) -> void:
	var s := str(meta)
	if s.begins_with("codex:"):
		close()
		Codex.request_open(s.substr(6))
	elif s.begins_with("concept:"):
		select(s.substr(8))


func select(id: String) -> void:
	if not _concept_buttons.has(id):
		return
	_show(id)
	if _scroll.is_visible_in_tree():
		_scroll_concept_into_view.call_deferred(id)


func _scroll_concept_into_view(id: String) -> void:
	var button: Button = _concept_buttons.get(id)
	if button == null:
		return
	var rows := button.get_parent().get_parent() as ScrollContainer
	var row := roundi(button.position.y)
	var column := roundi((rows.get_parent() as Control).position.x)
	if column < _scroll.scroll_horizontal or column + button.size.x > _scroll.scroll_horizontal + _scroll.size.x:
		_scroll.scroll_horizontal = column
	if row < rows.scroll_vertical or row + button.size.y > rows.scroll_vertical + rows.size.y:
		rows.scroll_vertical = row
