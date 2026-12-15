class_name SkillTreeUI
extends GameWindow
## Strom dovedností (D-122, klávesa N): body dovedností za úrovně a Svitky vědění, větve elementů,
## Arkána a Alchymie (mixování elementů). Nahoře elementy, které hráč umí, a tabulka reakcí.

var _points: Label
var _elements: HBoxContainer
const SkillGraph = preload("res://scripts/ui/skill_graph.gd")

var _graph: Control
var _detail: RichTextLabel
var _learn: Button
var _selected := ""
var buttons: Dictionary = {}     ## id uzlu → Button (testy)


func _init() -> void:
	super("Strom dovedností" if Loc.language == "cs" else "Skill tree", "book", Vector2(1780, 980))
	var toolbar := HBoxContainer.new()
	body.add_child(toolbar)
	_points = label("", 24)
	_points.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_points.add_theme_color_override("font_color", UiTheme.ACCENT)
	toolbar.add_child(_points)
	_graph = SkillGraph.new()
	for caption in ["-", "+", "1×"]:
		var zoom := Button.new()
		zoom.text = caption
		zoom.pressed.connect(_zoom.bind(caption))
		toolbar.add_child(zoom)
	_elements = HBoxContainer.new()
	_elements.add_theme_constant_override("separation", 10)
	body.add_child(_elements)
	_graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph.custom_minimum_size.y = 300
	_graph.chosen.connect(select)
	body.add_child(_graph)
	var help := label("Kolečko přiblíží · pravým nebo prostředním tlačítkem posuneš" if Loc.language == "cs" else
		"Wheel to zoom · drag with right or middle mouse button", 20)
	body.add_child(help)
	var bottom := HBoxContainer.new()
	body.add_child(bottom)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.fit_content = false
	_detail.scroll_active = true
	_detail.custom_minimum_size = Vector2(0, 170)
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", ink())
	_detail.add_theme_font_size_override("normal_font_size", 21)
	bottom.add_child(_detail)
	_learn = Button.new()
	_learn.custom_minimum_size = Vector2(230, 64)
	_learn.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_learn.pressed.connect(func(): learn(_selected))
	bottom.add_child(_learn)
	Skills.changed.connect(_on_skills_changed)


func _on_skills_changed() -> void:
	if visible:
		refresh()


func _ready() -> void:
	super()
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	var room := (get_viewport_rect().size - Vector2(36, 36)).max(Vector2.ONE)
	var factor := minf(1.0, minf(room.x / win_size.x, room.y / win_size.y))
	panel.pivot_offset = win_size / 2.0
	panel.scale = Vector2.ONE * factor


func _zoom(caption: String) -> void:
	if caption == "1×":
		_graph.reset_zoom()
	else:
		_graph.zoom_at(1.25 if caption == "+" else 0.8, _graph.size / 2.0)


func _on_open() -> void:
	refresh()
	var focus := _selected
	if focus.is_empty() and Skills.free_points() > 0:
		for node in Skills.data.nodes:
			if Skills.blocked_reason(node.id).is_empty() and not Skills.has(node.id):
				focus = node.id
				break
	_graph.focus_node.call_deferred(focus)


func refresh() -> void:
	var cs := Loc.language == "cs"
	_points.text = ("Body k utracení: %d   ·   ★ naučeno   + dostupné   · zamčeno" if cs else
		"Points to spend: %d   ·   ★ learned   + available   · locked") % Skills.free_points()
	_points.add_theme_font_size_override("font_size", 28 if Skills.free_points() > 0 else 24)
	for c in _elements.get_children():
		c.queue_free()
	for i in Skills.data.elements.size():
		var e: Dictionary = Skills.data.elements[i]
		var known := Skills.knows_element(i)
		var chip := Label.new()
		chip.text = ("★ " if known else "") + Skills.txt(e.name)
		chip.tooltip_text = "%s – %s" % [Skills.element_code(e.enum), Skills.txt(e.effect)]
		chip.mouse_filter = Control.MOUSE_FILTER_STOP
		chip.add_theme_color_override("font_color", Color(str(e.color)) if known else Color(0.45, 0.42, 0.5))
		chip.add_theme_font_size_override("font_size", 22)
		_elements.add_child(chip)
	buttons = _graph.buttons
	if _selected == "":
		_graph.refresh(_selected)
		_show_intro()
	else:
		select(_selected)


func _show_intro() -> void:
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
	_learn.text = "Vyber uzel" if cs else "Pick a node"
	_learn.disabled = true


func select(id: String) -> void:
	_selected = id
	_detail.tooltip_text = ""
	_graph.refresh(id)
	var cs := Loc.language == "cs"
	var n: Dictionary = Skills.by_id[id]
	var why: String = Skills.blocked_reason(id)
	var lines: Array = ["[font_size=28][b]%s[/b][/font_size]   %s %d   ·   %s %d" % [Skills.txt(n.name),
		"cena" if cs else "cost", int(n.cost), "úroveň" if cs else "level", int(n.level)]]
	lines.append(Skills.txt(n.desc))
	if not n.requires.is_empty():
		lines.append(("Vyžaduje: " if cs else "Requires: ") + ", ".join(n.requires.map(func(r): return Skills.txt(Skills.by_id[r].name))))
	if n.branch == "gate":
		var e := Skills.element_info(Skills.element_index(str(n.params.element)))
		lines.append("[color=%s]%s – %s[/color]" % [e.color, Skills.element_code(e.enum), Skills.txt(e.effect)])
	var learned: bool = Skills.has(id) or (n.branch == "gate" and str(n.params.element) in GameState.known_elements)
	if learned:
		lines.append("[color=#a0dc8b][b]%s[/b][/color]" % ("Koupeno – už to funguje." if cs else "Bought – it already works."))
	elif why != "":
		lines.append("[color=#ef9c87]%s[/color]" % why)
	else:
		lines.append("[color=#efbd73][b]%s[/b][/color]" % (("Můžeš koupit za %d %s." if cs else "You can buy it for %d point(s).") % [int(n.cost), _points_word(int(n.cost))]))
	if n.has("use"):
		lines.append("[b]%s[/b] %s" % ["Jak to použít:" if cs else "How to use it:", Skills.txt(n.use)])
	if str(n.get("code", "")) != "":
		lines.append("[code]%s[/code]" % str(n.code).replace("[", "[lb]"))
	_detail.text = "\n".join(lines)
	_learn.disabled = why != "" or learned
	_learn.text = ("Koupeno" if cs else "Bought") if learned else (("Koupit (%d)" if cs else "Buy (%d)") % int(n.cost))


static func _points_word(n: int) -> String:
	return "bod" if n == 1 else ("body" if n < 5 else "bodů")


func learn(id: String) -> bool:
	if id == "" or not Skills.learn(id):
		return false
	Audio.play_sfx("skill_learn", -3.0)
	refresh()
	return true
