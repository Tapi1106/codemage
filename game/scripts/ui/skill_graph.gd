extends "res://scripts/ui/graph_canvas.gd"
## Vždy zobrazí celou jednu větev; názvy uzlů se vejdou i při čitelném písmu.

signal hovered(id: String)
signal focused(id: String)

const CARD := Vector2(188, 68)
const GAP := 20.0

var _positions := {}
var _lanes := {}
var _branch := "fire"
var _vertical := false
var _state := {}


func _ready() -> void:
	super()
	var depths := {}
	for node in Skills.data.nodes:
		_add_node(node)
		var columns: Dictionary = _lanes.get_or_add(branch_of(node), {})
		var depth := 0
		for requirement in node.requires:
			depth = maxi(depth, int(depths[requirement]) + 1)
		depths[node.id] = depth
		var column: Array = columns.get_or_add(depth, [])
		column.append(node.id)
	resized.connect(_layout_branch)
	_layout_branch()


static func branch_of(node: Dictionary) -> String:
	return str(node.params.element) if node.branch == "gate" else node.branch


func _add_node(node: Dictionary) -> void:
	var button := Button.new()
	button.size = CARD
	button.mouse_filter = Control.MOUSE_FILTER_PASS
	button.pressed.connect(chosen.emit.bind(str(node.id)))
	button.mouse_entered.connect(hovered.emit.bind(str(node.id)))
	button.focus_entered.connect(focused.emit.bind(str(node.id)))
	var marker := TextureRect.new()
	marker.name = "NodeState"
	marker.position = Vector2(6, (CARD.y - 16) / 2.0)
	marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(marker)
	var title := Label.new()
	title.name = "NodeTitle"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title.position = Vector2(24, 2)
	title.size = CARD - Vector2(30, 4)
	button.add_child(title)
	_canvas.add_child(button)
	buttons[node.id] = button


func show_branch(branch: String) -> void:
	if not _lanes.has(branch) or branch == _branch:
		return
	_branch = branch
	_layout_branch()
	reset_zoom()


func _layout_branch() -> void:
	if _lanes.is_empty():
		return
	var current: Dictionary = _lanes[_branch]
	_vertical = size.x < (CARD.x + GAP) * current.size() + 16
	for branch: String in _lanes:
		var columns: Dictionary = _lanes[branch]
		var vertical := branch == _branch and _vertical
		var breadth := 1
		for ids: Array in columns.values():
			breadth = maxi(breadth, ids.size())
		var cells := Vector2(breadth, columns.size()) if vertical else Vector2(columns.size(), breadth)
		var gap := Vector2.ONE * GAP
		if not vertical:
			gap.x = clampf((size.x - 60 - cells.x * CARD.x) / maxf(cells.x - 1, 1), GAP, 84)
			gap.y = clampf((size.y - 80 - cells.y * CARD.y) / cells.y, GAP, 72)
		var extent := cells * (CARD + gap) - gap
		for depth: int in columns:
			var ids: Array = columns[depth]
			for i in ids.size():
				var cross := i + (breadth - ids.size()) / 2.0
				var cell := Vector2(cross, depth) if vertical else Vector2(depth, cross)
				var id: String = ids[i]
				var button: Button = buttons[id]
				button.visible = branch == _branch
				button.position = cell * (CARD + gap)
				_positions[id] = button.position + CARD / 2.0
		if branch == _branch:
			board = extent
	_update_view()


func focus_node(id: String) -> void:
	if Skills.by_id.has(id):
		show_branch(branch_of(Skills.by_id[id]))
	reset_zoom()


func focused_id() -> String:
	var id: Variant = buttons.find_key(get_viewport().gui_get_focus_owner())
	return "" if id == null else str(id)


func reveal_node(id: String) -> void:
	var button := buttons.get(id) as Button
	if button and not get_global_rect().intersects(button.get_global_rect()):
		focus_point(_positions[id], _zoom)


func highlight(id: String) -> void:
	var previous := _selected
	_selected = id
	for changed: String in [previous, id]:
		if _state.has(changed):
			_style_node(buttons[changed], _state[changed], changed == id, _known(changed))


func refresh(selected: String) -> void:
	_selected = selected
	for id: String in buttons:
		var node: Dictionary = Skills.by_id[id]
		var button: Button = buttons[id]
		var known := _known(id)
		var reason := Skills.blocked_reason(id)
		var tint := _branch_color(branch_of(node)) if known else (GOLD if reason.is_empty() else MUTED)
		_state[id] = tint
		var marker := button.get_node("NodeState") as TextureRect
		marker.texture = UiTheme.icon("widgets", 0 if known else (1 if reason.is_empty() else 9))
		marker.modulate = UiTheme.DIM if reason.is_empty() and not known else Color.WHITE
		var title := button.get_node("NodeTitle") as Label
		title.text = Skills.txt(node.name)
		title.add_theme_color_override("font_color", UiTheme.TEXT if known or reason.is_empty() else UiTheme.DIM)
		button.accessibility_name = title.text
		_style_node(button, tint, id == _selected, known)
	queue_redraw()


## Kolik uzlů větve už hráč umí a kolik jich je.
func progress(branch: String) -> Vector2i:
	var done := Vector2i.ZERO
	for ids: Array in _lanes[branch].values():
		done += Vector2i(ids.filter(_known).size(), ids.size())
	return done


func _known(id: String) -> bool:
	var node: Dictionary = Skills.by_id[id]
	return Skills.has(id) or (node.branch == "gate" and str(node.params.element) in GameState.known_elements)


func _branch_color(id: String) -> Color:
	for branch in Skills.data.branches:
		if branch.id == id:
			return Color(str(branch.color))
	return GOLD


func _draw() -> void:
	if not _lanes.has(_branch):
		return
	draw_rect(Rect2(Vector2.ZERO, size), PAPER)
	var ratio := _scale()
	var cap := Vector2(0, CARD.y / 2.0) if _vertical else Vector2(CARD.x / 2.0, 0)
	for ids: Array in _lanes[_branch].values():
		for id: String in ids:
			var endpoint: Vector2 = _positions[id] - cap
			for required: String in Skills.by_id[id].requires:
				var start: Vector2 = _positions[required] + cap
				var middle := (start + endpoint) / 2.0
				var a := Vector2(start.x, middle.y) if _vertical else Vector2(middle.x, start.y)
				var b := Vector2(endpoint.x, middle.y) if _vertical else Vector2(middle.x, endpoint.y)
				var path := PackedVector2Array([start, a, b, endpoint])
				for i in path.size():
					path[i] = _canvas.position + path[i] * ratio
				draw_polyline(path, _state.get(id, MUTED) if _known(required) else UiTheme.BORDER, 2.0)
