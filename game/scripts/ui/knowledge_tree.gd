class_name KnowledgeTree
extends GameWindow
## Strom Znalostí (DESIGN_ONBOARDING §7, §14): všechny pojmy C++ jako uzly po regionech.
## Stav uzlu: neznámý (šedý) → seznámen (jantar) → zvládnutý (zelený ★). Hrany = „navazuje na“.

var view: _TreeView
var _detail: RichTextLabel
var _summary: Label
var _scroll: ScrollContainer
var progress_view: RichTextLabel   ## D-168: záložka Postup
const ProgressGraph = preload("res://scripts/ui/progress_graph.gd")
var _progress_panel: VBoxContainer
var _progress_graph: Control
var _progress_zoom: HBoxContainer
var _selected_region := 0
var _tab_tree: Button
var _tab_progress: Button


func _init() -> void:
	super("Strom Znalostí" if Loc.language == "cs" else "Tree of Knowledge", "book", Vector2(1780, 960))
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 10)
	body.add_child(tabs)
	_tab_tree = Button.new()
	_tab_tree.text = "Strom pojmů" if Loc.language == "cs" else "Concept tree"
	_tab_progress = Button.new()
	_tab_progress.text = "Postup a co umím" if Loc.language == "cs" else "Progress and what I know"
	for b in [_tab_tree, _tab_progress]:
		b.toggle_mode = true
		b.add_theme_font_size_override("font_size", 24)
		tabs.add_child(b)
	_tab_tree.pressed.connect(show_progress.bind(false))
	_tab_progress.pressed.connect(show_progress.bind(true))
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.add_child(spacer)
	_progress_zoom = HBoxContainer.new()
	tabs.add_child(_progress_zoom)
	for caption in ["-", "+", "1×"]:
		var zoom := Button.new()
		zoom.text = caption
		zoom.pressed.connect(_zoom_progress.bind(caption))
		_progress_zoom.add_child(zoom)
	_summary = label("", 22)
	_summary.add_theme_color_override("font_color", UiTheme.ACCENT)
	body.add_child(_summary)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	body.add_child(_scroll)
	view = _TreeView.new()
	view.selected.connect(_show)
	_scroll.add_child(view)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.fit_content = true
	_detail.custom_minimum_size = Vector2(0, 120)
	_detail.add_theme_color_override("default_color", UiTheme.TEXT)
	_detail.add_theme_font_size_override("normal_font_size", 21)
	body.add_child(_detail)
	_progress_panel = VBoxContainer.new()
	_progress_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_progress_panel)
	_progress_graph = ProgressGraph.new()
	_progress_graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_progress_graph.custom_minimum_size.y = 290
	_progress_graph.chosen.connect(func(id: String): _show_region(int(id)))
	_progress_panel.add_child(_progress_graph)
	_progress_panel.add_child(label("Klikni na region · kolečko přiblíží · pravým nebo prostředním tlačítkem posuneš" if Loc.language == "cs" else
		"Pick a region · wheel to zoom · drag with right or middle mouse button", 20))
	progress_view = RichTextLabel.new()
	progress_view.bbcode_enabled = true
	progress_view.scroll_active = true
	progress_view.selection_enabled = true
	progress_view.custom_minimum_size.y = 230
	progress_view.add_theme_color_override("default_color", UiTheme.TEXT)
	progress_view.add_theme_font_size_override("normal_font_size", 22)
	progress_view.add_theme_font_size_override("bold_font_size", 22)
	progress_view.add_theme_font_size_override("mono_font_size", 20)
	_progress_panel.add_child(progress_view)
	progress_view.hide()
	_progress_panel.hide()
	_progress_zoom.hide()
	_mark_tab()


func _ready() -> void:
	super()
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	var room := (get_viewport_rect().size - Vector2(36, 36)).max(Vector2.ONE)
	var factor := minf(1.0, minf(room.x / win_size.x, room.y / win_size.y))
	panel.pivot_offset = win_size / 2.0
	panel.scale = Vector2.ONE * factor


func _zoom_progress(caption: String) -> void:
	if caption == "1×":
		_progress_graph.reset_zoom()
	else:
		_progress_graph.zoom_at(1.25 if caption == "+" else 0.8, _progress_graph.size / 2.0)


func _show_region(region: int) -> void:
	_selected_region = region
	_progress_graph.refresh(LearningProgress.region_rows(), str(region))
	progress_view.text = LearningProgress.bbcode(region)
	progress_view.scroll_to_line(0)


func _on_open() -> void:
	refresh()


func refresh() -> void:
	view.rebuild()
	var n := Knowledge.counts()
	_summary.text = "Zvládnuto %d · seznámen %d · neznámých %d z %d pojmů   ·   titul „Arcimág %s“: %s" % [
		n.mastered, n.familiar, n.unknown, Knowledge.concepts.size(), GameState.coding_language_label(GameState.coding_language), "ZÍSKÁN" if Knowledge.archmage() else "celý strom zvládnutý"]
	if progress_view.visible:
		_show_region(_selected_region)
	_detail.text = "[color=#c2b89a]Klikni na uzel. Zvládnutý pojem = aspoň %d úlohy s ním bez nápovědy 3. úrovně. Nástěnka ve vesnici nabízí opakování.[/color]" % Knowledge.mastery_quests


## Přepne mezi stromem pojmů a podrobným postupem (co smíš v kódu, co je zamčené, regiony).
func show_progress(on: bool) -> void:
	_progress_panel.visible = on
	_progress_zoom.visible = on
	progress_view.visible = on
	_scroll.visible = not on
	_detail.visible = not on
	if on:
		_show_region(_selected_region if _selected_region > 0 else clampi(GameState.region, 1, LearningProgress.REGION_COUNT))
	_mark_tab()


func _mark_tab() -> void:
	_tab_tree.set_pressed_no_signal(not progress_view.visible)
	_tab_progress.set_pressed_no_signal(progress_view.visible)


func _show(id: String) -> void:
	var c: Dictionary = Knowledge.by_id[id]
	var st := Knowledge.status(id)
	var e: Dictionary = Knowledge.progress.get(id, {})
	var names := {"unknown": "neznámý", "familiar": "seznámen", "mastered": "zvládnutý ★"}
	var lines: Array = ["[font_size=30][b]%s[/b][/font_size]   [color=#e8b23a]%s[/color]   %s" % [Knowledge.name_of(id), names[st],
		Tutorial.txt(Knowledge.region_names.get(str(c.region), str(c.region)))]]
	lines.append("Úlohy bez nápovědy 3. úrovně: %d / %d%s" % [e.get("quests", []).size(), Knowledge.mastery_quests,
		("   ·   chyby: %d" % int(e.errors)) if int(e.get("errors", 0)) > 0 else ""])
	if not c.requires.is_empty():
		lines.append("Navazuje na: " + ", ".join(c.requires.map(func(r): return Knowledge.name_of(r))))
	if Codex.has_entry(id) and id in GameState.codex:
		lines.append("[url=codex:%s][color=#e8b23a]Kodex ▸ %s[/color][/url]" % [id, Codex.title(id)])
	if int(c.get("act", 1)) == 2:
		lines.append("[color=#a95bd1]2. dějství „Za Branou“ – se skutečným kompilátorem.[/color]")
	_detail.text = "\n".join(lines)
	if not _detail.meta_clicked.is_connected(_on_meta):
		_detail.meta_clicked.connect(_on_meta)


func _on_meta(meta) -> void:
	var s := str(meta)
	if s.begins_with("codex:"):
		close()
		Codex.request_open(s.substr(6))


func select(id: String) -> void:
	_show(id)


class _TreeView extends Control:
	signal selected(id: String)
	# D-194: širší a vyšší uzly s čitelným písmem (22 px) a názvem na dva řádky – dřív useknuté „Konstruktory, des“
	const COL_W := 300.0
	const NODE_W := 272.0
	const NODE_H := 62.0
	const ROW_H := 72.0
	const TOP := 54.0
	var rects: Dictionary = {}      ## id → Rect2
	var columns: Array = []

	func rebuild() -> void:
		rects.clear()
		columns = Knowledge.region_order.duplicate()
		var max_rows := 0
		for ci in columns.size():
			var list := Knowledge.concepts_of_region(columns[ci])
			max_rows = maxi(max_rows, list.size())
			for ri in list.size():
				rects[list[ri].id] = Rect2(Vector2(14 + ci * COL_W, TOP + ri * ROW_H), Vector2(NODE_W, NODE_H))
		custom_minimum_size = Vector2(columns.size() * COL_W + 20, TOP + max_rows * ROW_H + 10)
		queue_redraw()

	func _draw() -> void:
		var font := UiTheme.font()
		for ci in columns.size():
			var x := 14 + ci * COL_W
			var act2 := ci >= Knowledge.region_order.find("9")
			draw_rect(Rect2(Vector2(x - 6, 4), Vector2(COL_W - 16, size.y - 8)), Color(0.42, 0.25, 0.55, 0.12) if act2 else Color(1, 1, 1, 0.04))
			var title := Tutorial.txt(Knowledge.region_names.get(columns[ci], columns[ci]))
			var prefix: String = ("R%s " % columns[ci]) if columns[ci].is_valid_int() else ""
			draw_string(font, Vector2(x, 34), prefix + title, HORIZONTAL_ALIGNMENT_LEFT, NODE_W, 22, UiTheme.HACK if act2 else UiTheme.ACCENT)
		# hrany
		for c in Knowledge.concepts:
			if not rects.has(c.id):
				continue
			var to: Rect2 = rects[c.id]
			for r in c.requires:
				if not rects.has(r):
					continue
				var from: Rect2 = rects[r]
				var a := from.position + Vector2(from.size.x, from.size.y / 2) if from.position.x < to.position.x else from.position + Vector2(from.size.x / 2, from.size.y)
				var b := to.position + Vector2(0, to.size.y / 2) if from.position.x < to.position.x else to.position + Vector2(to.size.x / 2, 0)
				var col := Color(0.61, 0.83, 0.36, 0.55) if Knowledge.status(r) == "mastered" else Color(0.76, 0.72, 0.6, 0.22)
				draw_line(a, b, col, 2.0, true)
		# uzly
		for c in Knowledge.concepts:
			if not rects.has(c.id):
				continue
			var rect: Rect2 = rects[c.id]
			var st := Knowledge.status(c.id)
			var bg := Color("#2a2533")
			var border := Color("#5d5778")
			var fg := Color("#8a849a")
			match st:
				"familiar":
					bg = Color("#4a3a1c")
					border = UiTheme.ACCENT
					fg = UiTheme.TEXT
				"mastered":
					bg = Color("#24451f")
					border = UiTheme.OK
					fg = Color("#eaffd8")
			var sb := StyleBoxFlat.new()
			sb.bg_color = bg
			sb.border_color = border
			sb.set_border_width_all(3 if bool(c.get("main", false)) else 2)
			sb.set_corner_radius_all(8)
			draw_style_box(sb, rect)
			var name := Knowledge.name_of(c.id)
			if st == "mastered":
				name = "★ " + name
			draw_multiline_string(font, rect.position + Vector2(10, 24), name, HORIZONTAL_ALIGNMENT_LEFT, NODE_W - 20, 22, 2, fg)
			var e: Dictionary = Knowledge.progress.get(c.id, {})
			if st == "familiar":
				var n: int = e.get("quests", []).size()
				for k in Knowledge.mastery_quests:
					draw_circle(rect.position + Vector2(NODE_W - 16 - k * 12, NODE_H - 8), 4.0, UiTheme.OK if k < n else Color(1, 1, 1, 0.18))

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			for id in rects:
				if rects[id].has_point(event.position):
					selected.emit(id)
					accept_event()
					return
