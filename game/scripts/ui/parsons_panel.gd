class_name ParsonsPanel
extends HBoxContainer
## Skládačka (Parsons problém, DESIGN_ONBOARDING §4): rozházené řádky v zásobě, hráč je kliknutím
## přesouvá do své funkce a tažením myší řadí. Falešné řádky (distraktory) do řešení nepatří.
## Odsazení se dopočítá podle složených závorek.

signal changed(code: String)

var pool: Array[String] = []        ## řádky v zásobě (v zamíchaném pořadí)
var answer: Array[String] = []      ## řádky v řešení (v pořadí hráče)
var _pool_box: VBoxContainer
var _answer_box: VBoxContainer
var _seed := 1
var _preserve_indent := false


func _init() -> void:
	add_theme_constant_override("separation", 16)
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	_pool_box = _column("Zásoba řádků (klikni = přidat)" if Loc.language == "cs" else "Line pool (click = add)")
	_answer_box = _column("Tvoje funkce (táhni = přesunout, klikni = vrátit)" if Loc.language == "cs" else "Your function (drag = move, click = remove)")


func _column(title: String) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	var l := Label.new()
	l.text = title
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", UiTheme.ACCENT)
	v.add_child(l)
	var panel := PanelContainer.new()
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel", UiTheme.section_style())
	v.add_child(panel)
	var box := _DropBox.new()
	box.owner_panel = self
	box.is_answer = v.get_index() == 1
	box.add_theme_constant_override("separation", 4)
	panel.add_child(box)
	return box


## lines = správné řádky v pořadí, distractors = falešné. Zásoba se deterministicky zamíchá.
func setup(lines: Array, distractors: Array = [], seed_value := 7) -> void:
	_seed = seed_value
	_preserve_indent = not lines.is_empty() and str(lines[0]).begins_with("def ")
	pool.clear()
	answer.clear()
	for l in lines:
		pool.append(_line_text(l))
	for l in distractors:
		pool.append(_line_text(l))
	var rng := RandomNumberGenerator.new()
	rng.seed = _seed
	for i in range(pool.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp := pool[i]
		pool[i] = pool[j]
		pool[j] = tmp
	# zamíchané pořadí nesmí být náhodou správné
	if pool.slice(0, lines.size()) == lines.map(_line_text) and pool.size() > 1:
		pool.reverse()
	_rebuild()


## Přesune řádek ze zásoby (podle textu) na konec řešení.
func add_line(text: String) -> bool:
	var i := pool.find(text)
	if i < 0:
		return false
	pool.remove_at(i)
	answer.append(text)
	_rebuild()
	return true


func remove_line(index: int) -> void:
	if index < 0 or index >= answer.size():
		return
	pool.append(answer[index])
	answer.remove_at(index)
	_rebuild()


func move_line(from: int, to: int) -> void:
	if from < 0 or from >= answer.size():
		return
	var t := answer[from]
	answer.remove_at(from)
	answer.insert(clampi(to, 0, answer.size()), t)
	_rebuild()


## Nastaví řešení podle pořadí původních řádků (skriptovaný hráč): order = indexy do lines.
func arrange(lines: Array, order: Array) -> void:
	for i in order:
		add_line(_line_text(lines[int(i)]))


func code() -> String:
	if _preserve_indent:
		return "\n".join(answer) + "\n"
	var out: Array[String] = []
	var depth := 0
	for l in answer:
		if l.begins_with("}"):
			depth = maxi(0, depth - 1)
		out.append("    ".repeat(depth) + l)
		if l.ends_with("{"):
			depth += 1
	return "\n".join(out) + "\n"


func _line_text(value: Variant) -> String:
	return str(value).strip_edges(not _preserve_indent, true)


func _rebuild() -> void:
	for box in [_pool_box, _answer_box]:
		for c in box.get_children():
			c.queue_free()
	for i in pool.size():
		_pool_box.add_child(_line_button(pool[i], false, i))
	var depth := 0
	for i in answer.size():
		var l := answer[i]
		if l.begins_with("}"):
			depth = maxi(0, depth - 1)
		var b := _line_button(l, true, i)
		b.text = "%2d  %s%s" % [i + 1, "    ".repeat(depth), l]
		_answer_box.add_child(b)
		if l.ends_with("{"):
			depth += 1
	if answer.is_empty():
		var empty := Label.new()
		empty.text = "Klikni na řádek vlevo a přidá se sem." if Loc.language == "cs" else "Click a line on the left to add it here."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty.add_theme_color_override("font_color", UiTheme.DIM)
		_answer_box.add_child(empty)
	changed.emit(code())


func _line_button(text: String, in_answer: bool, index: int) -> Button:
	var b := _LineButton.new()
	b.text = text
	b.line_index = index
	b.in_answer = in_answer
	b.owner_panel = self
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.clip_text = true
	b.tooltip_text = text.strip_edges()
	b.focus_mode = Control.FOCUS_NONE
	if in_answer:
		b.pressed.connect(remove_line.bind(index))
	else:
		b.pressed.connect(add_line.bind(text))
	return b


class _LineButton extends Button:
	var line_index := 0
	var in_answer := false
	var owner_panel: ParsonsPanel

	func _get_drag_data(_at: Vector2) -> Variant:
		var preview := Label.new()
		preview.text = text.strip_edges()
		preview.add_theme_color_override("font_color", UiTheme.ACCENT)
		set_drag_preview(preview)
		return {"parsons": true, "text": text.strip_edges(), "from_answer": in_answer, "index": line_index}

	func _can_drop_data(_at: Vector2, d: Variant) -> bool:
		return typeof(d) == TYPE_DICTIONARY and d.get("parsons", false) and in_answer

	func _drop_data(at: Vector2, d: Variant) -> void:
		var to := line_index + (1 if at.y > size.y / 2.0 else 0)
		if d.from_answer:
			if int(d.index) < to:
				to -= 1
			owner_panel.move_line(int(d.index), to)
		else:
			owner_panel.add_line(str(d.text))
			owner_panel.move_line(owner_panel.answer.size() - 1, to)


class _DropBox extends VBoxContainer:
	var owner_panel: ParsonsPanel
	var is_answer := false

	func _can_drop_data(_at: Vector2, d: Variant) -> bool:
		return typeof(d) == TYPE_DICTIONARY and d.get("parsons", false)

	func _drop_data(_at: Vector2, d: Variant) -> void:
		if is_answer:
			if d.from_answer:
				owner_panel.move_line(int(d.index), owner_panel.answer.size())
			else:
				owner_panel.add_line(str(d.text))
		elif d.from_answer:
			owner_panel.remove_line(int(d.index))
