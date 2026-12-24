class_name VariablesPanel
extends PanelContainer
## Panel proměnných (DESIGN_ONBOARDING §5): proměnná = označená krabička s hodnotou.
## U cyklu ukáže hodnoty po krocích („0 → 1 → 3 → 6“). Data jsou trace z interpretu (run s limits.trace).

const MAX_HISTORY := 8
const MAX_VALUE := 72
const MAX_HEIGHT := 150.0       ## víc krabiček se posouvá, jinak by vytlačily editor

var _flow: HFlowContainer
var _title: Label
var boxes: Dictionary = {}     ## jméno → {value, type, history}


func _init() -> void:
	add_theme_stylebox_override("panel", UiTheme.section_style())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	_title = Label.new()
	_title.text = "Krabičky\n(proměnné)" if Loc.language == "cs" else "Boxes\n(variables)"
	_title.add_theme_color_override("font_color", UiTheme.DIM)
	_title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_title)
	_flow = HFlowContainer.new()
	_flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_flow.add_theme_constant_override("h_separation", 8)
	_flow.add_theme_constant_override("v_separation", 6)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_RESERVE  # jinak lišta přeskládá krabičky a zase zmizí, donekonečna
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_flow)
	row.add_child(scroll)
	_flow.minimum_size_changed.connect(func(): scroll.custom_minimum_size.y = minf(_flow.get_combined_minimum_size().y, MAX_HEIGHT))
	custom_minimum_size = Vector2(0, 84)


## trace = pole záznamů {line, name, type, value, declaration, depth, function}.
func set_trace(trace: Array, note := "") -> void:
	boxes.clear()
	var order: Array = []
	for t in trace:
		var key := str(t.name)
		if int(t.get("depth", 1)) > 1:
			key = "%s (v %s)" % [t.name, t.function]
		if not boxes.has(key):
			boxes[key] = {"value": "", "type": str(t.type), "history": []}
			order.append(key)
		var b: Dictionary = boxes[key]
		b.value = str(t.value)
		var h: Array = b.history
		if h.is_empty() or str(h.back()) != str(t.value) or not bool(t.get("declaration", false)):
			h.append(str(t.value))
	_rebuild(order, note)


func clear_boxes(note := "") -> void:
	boxes.clear()
	_rebuild([], note)


var language := CodeLanguage.of("cpp")


func _rebuild(order: Array, note: String) -> void:
	for c in _flow.get_children():
		c.queue_free()
	if order.is_empty():
		var l := Label.new()
		var cs := Loc.language == "cs"
		var example := Loc.pick(language.profile, "variable")
		l.text = note if note != "" else (("Zatím žádné krabičky – vytvoř proměnnou, např. %s" if cs else
			"No boxes yet – create a variable, e.g. %s") % example)
		l.add_theme_color_override("font_color", UiTheme.DIM)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.custom_minimum_size.x = 200.0
		_flow.add_child(l)
		return
	for key in order:
		_flow.add_child(_box(key, boxes[key]))


## Krabička: nahoře „jméno [typ]  hodnota“, pod tím historie hodnot (u cyklu).
func _box(key: String, b: Dictionary) -> Control:
	var p := PanelContainer.new()
	p.name = "Box_" + key.validate_node_name()
	var sb := StyleBoxFlat.new()
	sb.bg_color = UiTheme.FIELD
	sb.border_color = UiTheme.LINE
	sb.set_border_width_all(2)
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 4
	sb.content_margin_bottom = 4
	sb.anti_aliasing = false
	p.add_theme_stylebox_override("panel", sb)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	p.add_child(v)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	v.add_child(head)
	var name_l := Label.new()
	name_l.text = _short("%s [%s]" % [key, b.type] if b.type != "" else key, 48)
	name_l.add_theme_color_override("font_color", UiTheme.DIM)
	head.add_child(name_l)
	var val := Label.new()
	val.name = "Value"
	val.text = _short(str(b.value), MAX_VALUE)
	val.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	val.add_theme_color_override("font_color", UiTheme.ACCENT if b.value != "?" else UiTheme.ERROR)
	head.add_child(val)
	var h: Array = b.history
	if h.size() > 1:
		var shown := h.slice(maxi(0, h.size() - MAX_HISTORY))
		var hl := Label.new()
		hl.name = "History"
		hl.text = ("… → " if h.size() > MAX_HISTORY else "") + " → ".join(shown.map(func(x): return _short(str(x), MAX_VALUE / shown.size())))
		hl.add_theme_color_override("font_color", UiTheme.TEXT)
		v.add_child(hl)
	# celé hodnoty (objekt, slovník, dlouhý text) ukáže nápověda pod myší
	p.tooltip_text = "\n".join(h) if h.size() > 1 else str(b.value)
	return p


## Dlouhá hodnota nesmí roztáhnout celé okno úkolu.
static func _short(text: String, longest: int) -> String:
	text = text.replace("\n", " ")
	return text if text.length() <= longest else text.left(longest - 1) + "…"


func value_of(name: String) -> String:
	return str(boxes.get(name, {}).get("value", ""))


func history_of(name: String) -> Array:
	return boxes.get(name, {}).get("history", [])
