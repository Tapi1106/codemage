class_name SkillTreeUI
extends GameWindow
## Strom dovedností (D-122, klávesa N): body dovedností za úrovně a Svitky vědění, větve elementů,
## Arkána a Alchymie (mixování elementů). Nahoře elementy, které hráč umí, a tabulka reakcí.

var _points: Label
var _elements: HBoxContainer
var _columns: HBoxContainer
var _detail: RichTextLabel
var _learn: Button
var _selected := ""
var buttons: Dictionary = {}     ## id uzlu → Button (testy)


func _init() -> void:
	super("Strom dovedností" if Loc.language == "cs" else "Skill tree", "book", Vector2(1780, 980))
	_points = label("", 24)
	_points.add_theme_color_override("font_color", UiTheme.ACCENT)
	body.add_child(_points)
	_elements = HBoxContainer.new()
	_elements.add_theme_constant_override("separation", 10)
	body.add_child(_elements)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	body.add_child(scroll)
	_columns = HBoxContainer.new()
	_columns.add_theme_constant_override("separation", 12)
	scroll.add_child(_columns)
	var bottom := HBoxContainer.new()
	body.add_child(bottom)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.fit_content = false
	_detail.scroll_active = true
	_detail.custom_minimum_size = Vector2(0, 250)
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", ink())
	_detail.add_theme_font_size_override("normal_font_size", 21)
	bottom.add_child(_detail)
	_learn = Button.new()
	_learn.custom_minimum_size = Vector2(300, 64)
	_learn.pressed.connect(func(): learn(_selected))
	bottom.add_child(_learn)
	Skills.changed.connect(func(): if visible: refresh())


func _on_open() -> void:
	refresh()


func refresh() -> void:
	var cs := Loc.language == "cs"
	_points.text = ("Body k utracení: %d   (celkem %d · 2 za každou úroveň, další ze Svitků vědění)   ·   barevné = koupené, šedé = ještě ne" if cs else
		"Points to spend: %d   (total %d · 2 per level, more from scrolls of wisdom)   ·   coloured = bought, grey = not yet") % [Skills.free_points(), Skills.total_points()]
	_points.add_theme_font_size_override("font_size", 28 if Skills.free_points() > 0 else 24)
	for c in _elements.get_children():
		c.queue_free()
	for i in Skills.data.elements.size():
		var e: Dictionary = Skills.data.elements[i]
		var known := Skills.knows_element(i)
		var chip := Label.new()
		chip.text = ("★ " if known else "") + Skills.txt(e.name)
		chip.tooltip_text = "Element::%s – %s" % [e.enum, Skills.txt(e.effect)]
		chip.mouse_filter = Control.MOUSE_FILTER_STOP
		chip.add_theme_color_override("font_color", Color(str(e.color)) if known else Color(0.45, 0.42, 0.5))
		chip.add_theme_font_size_override("font_size", 22)
		_elements.add_child(chip)
	for c in _columns.get_children():
		c.queue_free()
	buttons.clear()
	for b in Skills.data.branches:
		var col := VBoxContainer.new()
		col.custom_minimum_size = Vector2(230, 0)
		col.add_theme_constant_override("separation", 6)
		var head := Label.new()
		head.text = Skills.txt(b.name)
		head.tooltip_text = Skills.txt(b.desc)
		head.mouse_filter = Control.MOUSE_FILTER_STOP
		head.add_theme_color_override("font_color", Color(str(b.color)))
		head.add_theme_font_size_override("font_size", 24)
		head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(head)
		for n in Skills.data.nodes:
			if n.branch != b.id:
				continue
			var btn := Button.new()
			var learned: bool = Skills.has(n.id) or (n.branch == "gate" and str(n.params.element) in GameState.known_elements)
			var why: String = Skills.blocked_reason(n.id)
			btn.text = ("★ %s" % Skills.txt(n.name)) if learned else ("%s %s  (%d)" % ["+" if why == "" else "·", Skills.txt(n.name), int(n.cost)])
			btn.custom_minimum_size = Vector2(230, 46)
			btn.clip_text = true
			## D-169: koupené uzly mají barvu větve, ostatní jsou šedé (dostupné o něco světlejší)
			btn.modulate = Color(str(b.color)).lerp(Color.WHITE, 0.35) if learned else (Color(0.72, 0.7, 0.76) if why == "" else Color(0.42, 0.4, 0.46))
			btn.tooltip_text = Skills.txt(n.desc)
			btn.pressed.connect(select.bind(n.id))
			buttons[n.id] = btn
			col.add_child(btn)
		_columns.add_child(col)
	if _selected == "":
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
	lines.append(" · ".join(parts))
	_detail.text = "\n".join(lines)
	_learn.text = "Vyber uzel" if cs else "Pick a node"
	_learn.disabled = true


func select(id: String) -> void:
	_selected = id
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
		lines.append("[color=%s]Element::%s – %s[/color]" % [e.color, e.enum, Skills.txt(e.effect)])
	var learned: bool = Skills.has(id) or (n.branch == "gate" and str(n.params.element) in GameState.known_elements)
	if learned:
		lines.append("[color=#3f7a2a][b]%s[/b][/color]" % ("Koupeno – už to funguje." if cs else "Bought – it already works."))
	elif why != "":
		lines.append("[color=#8a3a2a]%s[/color]" % why)
	else:
		lines.append("[color=#865217][b]%s[/b][/color]" % (("Můžeš koupit za %d %s." if cs else "You can buy it for %d point(s).") % [int(n.cost), _points_word(int(n.cost))]))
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
	Audio.play_sfx("hack_ok")
	refresh()
	return true
