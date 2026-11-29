class_name KnowledgeTree
extends GameWindow
## Strom Znalostí (DESIGN_ONBOARDING §7, §14): všechny pojmy C++ jako uzly po regionech.
## Stav uzlu: neznámý (šedý) → seznámen (jantar) → zvládnutý (zelený ★). Hrany = „navazuje na“.

var view: _TreeView
var _detail: RichTextLabel
var _summary: Label
var _scroll: ScrollContainer


func _init() -> void:
	super("Strom Znalostí" if Loc.language == "cs" else "Tree of Knowledge", "book", Vector2(1780, 960))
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


func _on_open() -> void:
	refresh()


func refresh() -> void:
	view.rebuild()
	var n := Knowledge.counts()
	_summary.text = "Zvládnuto %d · seznámen %d · neznámých %d z %d pojmů   ·   titul „Arcimág C++“: %s" % [
		n.mastered, n.familiar, n.unknown, Knowledge.concepts.size(), "ZÍSKÁN" if Knowledge.archmage() else "celý strom zvládnutý"]
	_detail.text = "[color=#c2b89a]Klikni na uzel. Zvládnutý pojem = aspoň %d úlohy s ním bez nápovědy 3. úrovně. Nástěnka ve vesnici nabízí opakování.[/color]" % Knowledge.mastery_quests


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
	const COL_W := 250.0
	const NODE_W := 222.0
	const NODE_H := 46.0
	const ROW_H := 56.0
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
			draw_string(font, Vector2(x, 34), prefix + title, HORIZONTAL_ALIGNMENT_LEFT, NODE_W, 18, UiTheme.HACK if act2 else UiTheme.ACCENT)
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
			draw_string(font, rect.position + Vector2(10, 29), name, HORIZONTAL_ALIGNMENT_LEFT, NODE_W - 16, 17, fg)
			var e: Dictionary = Knowledge.progress.get(c.id, {})
			if st == "familiar":
				var n: int = e.get("quests", []).size()
				for k in Knowledge.mastery_quests:
					draw_circle(rect.position + Vector2(NODE_W - 16 - k * 12, 39), 4.0, UiTheme.OK if k < n else Color(1, 1, 1, 0.18))

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			for id in rects:
				if rects[id].has_point(event.position):
					selected.emit(id)
					accept_event()
					return
