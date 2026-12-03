extends "res://scripts/ui/graph_canvas.gd"
## Map of skill requirements.

const NODE_SIZE := Vector2(220, 40)
const BOARD := Vector2(2680, 470)
const ROW := 88.0
const STEP := 232.0


var _positions := {}
var _branches: Array = []
var _icons := {}


func _ready() -> void:
	board = BOARD
	super()
	_build()


func _build() -> void:
	var gates := {}
	for node in Skills.data.nodes:
		if node.branch == "gate":
			gates[node.params.element] = node
	var depths := {}
	var index := 0
	for branch in Skills.data.branches:
		if branch.id == "gate":
			continue
		var lane := Vector2(floorf(index / 5.0) * BOARD.x / 2.0, 56.0 + (index % 5) * ROW)
		_branches.append({"data": branch, "lane": lane})
		index += 1
		var columns := {}
		if gates.has(branch.id):
			var gate: Dictionary = gates[branch.id]
			depths[gate.id] = 0
			columns[0] = [gate]
		for node in Skills.data.nodes:
			if node.branch != branch.id:
				continue
			var depth := 0
			for requirement in node.requires:
				depth = maxi(depth, int(depths[requirement]) + 1)
			depths[node.id] = depth
			var column: Array = columns.get_or_add(depth, [])
			column.append(node)
		for depth in columns:
			var column: Array = columns[depth]
			for i in column.size():
				var center := lane + Vector2(265 + depth * STEP, (i - (column.size() - 1) / 2.0) * 42.0)
				_add_node(column[i], center)


func _add_node(node: Dictionary, center: Vector2) -> void:
	_positions[node.id] = center
	var button := Button.new()
	button.position = center - NODE_SIZE / 2.0
	button.size = NODE_SIZE
	button.mouse_filter = Control.MOUSE_FILTER_PASS
	button.clip_text = true
	button.add_theme_font_size_override("font_size", 22)
	button.add_theme_constant_override("icon_max_width", 16)
	button.add_theme_constant_override("h_separation", 3)
	button.icon = _branch_icon(str(node.params.get("element", "")) if node.branch == "gate" else node.branch)
	button.pressed.connect(func(): chosen.emit(node.id))
	_canvas.add_child(button)
	buttons[node.id] = button


func _branch_icon(branch: String) -> Texture2D:
	if _icons.has(branch):
		return _icons[branch]
	var img := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	var tint := _branch_color(branch).lightened(0.25)
	for y in range(2, 14):
		for x in range(2, 14):
			var dx := absf(x - 7.5)
			var dy := absf(y - 7.5)
			var edge := dx + dy <= 6.5 and dx + dy >= 4.5
			var stroke := dx < 1.0 or dy < 1.0
			if branch in ["fire", "lightning", "wind"]:
				stroke = absf(float(x - y)) < 1.5
			elif branch in ["earth", "poison", "shadow"]:
				stroke = dx + dy <= 3.0
			if edge or stroke and dx + dy < 6.5:
				img.set_pixel(x, y, tint)
	_icons[branch] = ImageTexture.create_from_image(img)
	return _icons[branch]


func focus_node(id: String) -> void:
	var position_on_board: Vector2 = _positions.get(id, board * Vector2(0.25, 0.35))
	focus_point(position_on_board, 1.65)


func refresh(selected: String) -> void:
	_selected = selected
	for id in buttons:
		var node: Dictionary = Skills.by_id[id]
		var button: Button = buttons[id]
		var known := _known(id)
		var available: bool = Skills.blocked_reason(id).is_empty()
		var tint := _branch_color(node.branch) if known else (GOLD if available else MUTED)
		button.text = "%s %s" % ["★" if known else ("+" if available else "·"), Skills.txt(node.name)]
		button.tooltip_text = "%s\n%s" % [Skills.txt(node.name), Skills.txt(node.desc)]
		button.add_theme_color_override("font_color", tint.lightened(0.25))
		_style_node(button, tint, id == _selected)
	queue_redraw()


func _known(id: String) -> bool:
	var node: Dictionary = Skills.by_id[id]
	return Skills.has(id) or (node.branch == "gate" and str(node.params.element) in GameState.known_elements)


func _branch_color(id: String) -> Color:
	for branch in Skills.data.branches:
		if branch.id == id:
			return Color(str(branch.color))
	return GOLD


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), PAPER)
	var ratio := _scale()
	var origin := _canvas.position
	for fraction in [0.25, 0.75]:
		var center := origin + BOARD * Vector2(fraction, 0.5) * ratio
		for radius in [105, 166, 221]:
			draw_arc(center, radius * ratio, 0.0, TAU, 72, Color("#343544"), 1.0, true)
	var font := get_theme_default_font()
	for branch in _branches:
		var lane: Vector2 = branch.lane
		var color := Color(str(branch.data.color))
		var left := origin + (lane + Vector2(16, 0)) * ratio
		draw_rect(Rect2(left - Vector2(3, 39) * ratio, Vector2(1178, 80) * ratio), Color(color, 0.045))
		draw_rect(Rect2(left - Vector2(3, 30) * ratio, Vector2(3, 60) * ratio), color.darkened(0.18))
		left.x += 8 * ratio
		draw_string(font, left + Vector2(0, 6) * ratio, Skills.txt(branch.data.name), HORIZONTAL_ALIGNMENT_LEFT, -1, maxi(1, roundi(21 * ratio)), color.lightened(0.2))
	for id in _positions:
		var endpoint: Vector2 = _positions[id] - Vector2(NODE_SIZE.x / 2.0, 0)
		for required in Skills.by_id[id].requires:
			var start: Vector2 = _positions[required] + Vector2(NODE_SIZE.x / 2.0, 0)
			var mid := (start.x + endpoint.x) / 2.0
			var color := GOLD if id == _selected or _known(required) else Color("#5a566b")
			var path := PackedVector2Array([start, Vector2(mid, start.y), Vector2(mid, endpoint.y), endpoint])
			for i in path.size():
				path[i] = origin + path[i] * ratio
			draw_polyline(path, color, maxf(1.0, ratio * 2.0), true)
	draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color("#796041"), false, 2.0)
