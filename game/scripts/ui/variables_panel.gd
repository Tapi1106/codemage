class_name VariablesPanel
extends PanelContainer
## Panel proměnných (DESIGN_ONBOARDING §5): proměnná = označená krabička s hodnotou.
## U cyklu ukáže hodnoty po krocích („0 → 1 → 3 → 6“). Data jsou trace z interpretu (run s limits.trace).

const MAX_HISTORY := 8

var _flow: HFlowContainer
var _title: Label
var boxes: Dictionary = {}     ## jméno → {value, type, history}


func _init() -> void:
	add_theme_stylebox_override("panel", UiTheme.panel_style(Color("#2a2034"), Color("#6b5a3a"), 2))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	add_child(v)
	_title = Label.new()
	_title.text = "Krabičky (proměnné)" if Loc.language == "cs" else "Boxes (variables)"
	_title.add_theme_color_override("font_color", UiTheme.ACCENT)
	_title.add_theme_font_size_override("font_size", 20)
	v.add_child(_title)
	_flow = HFlowContainer.new()
	_flow.add_theme_constant_override("h_separation", 10)
	_flow.add_theme_constant_override("v_separation", 8)
	v.add_child(_flow)
	custom_minimum_size = Vector2(0, 96)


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


var python_mode := false


func _rebuild(order: Array, note: String) -> void:
	for c in _flow.get_children():
		c.queue_free()
	if order.is_empty():
		var l := Label.new()
		var cs := Loc.language == "cs"
		var example := ("sila = 5" if python_mode else "int sila = 5;") if cs else ("power = 5" if python_mode else "int power = 5;")
		l.text = note if note != "" else (("Zatím žádné krabičky – vytvoř proměnnou, např. %s" if cs else
			"No boxes yet – create a variable, e.g. %s") % example)
		l.add_theme_color_override("font_color", UiTheme.DIM)
		l.add_theme_font_size_override("font_size", 18)
		_flow.add_child(l)
		return
	for key in order:
		_flow.add_child(_box(key, boxes[key]))


func _box(key: String, b: Dictionary) -> Control:
	var p := PanelContainer.new()
	p.name = "Box_" + key.validate_node_name()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#8a5a2e")
	sb.border_color = Color("#3d2321")
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(2)
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 4
	sb.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", sb)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	p.add_child(v)
	var name_l := Label.new()
	name_l.text = "%s  [%s]" % [key, b.type] if b.type != "" else key
	name_l.add_theme_color_override("font_color", Color("#f4e6c4"))
	name_l.add_theme_font_size_override("font_size", 16)
	v.add_child(name_l)
	var val := Label.new()
	val.name = "Value"
	val.text = str(b.value)
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	val.add_theme_color_override("font_color", Color("#ffe28a") if b.value != "?" else UiTheme.ERROR)
	val.add_theme_font_size_override("font_size", 28)
	v.add_child(val)
	var h: Array = b.history
	if h.size() > 1:
		var shown := h.slice(maxi(0, h.size() - MAX_HISTORY))
		var hl := Label.new()
		hl.name = "History"
		hl.text = ("… → " if h.size() > MAX_HISTORY else "") + " → ".join(shown)
		hl.add_theme_color_override("font_color", Color("#e8d7b0"))
		hl.add_theme_font_size_override("font_size", 15)
		v.add_child(hl)
	return p


func value_of(name: String) -> String:
	return str(boxes.get(name, {}).get("value", ""))


func history_of(name: String) -> Array:
	return boxes.get(name, {}).get("history", [])
