extends Control
## Canvas shared by the skill and learning progression maps.

signal chosen(id: String)

const PAPER := UiTheme.FIELD
const GOLD := UiTheme.ACCENT
const MUTED := Color("#8a849a")

var board := Vector2.ONE
var buttons := {}
var _canvas := Control.new()
var _zoom := 1.0
var _pan := Vector2.ZERO
var _dragging := false
var _selected := ""


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_canvas)
	resized.connect(_update_view)
	_update_view()


func _style_node(button: Button, tint: Color, selected: bool, filled := false) -> void:
	var frame := StyleBoxFlat.new()
	frame.bg_color = tint.darkened(0.63) if filled else PAPER
	frame.border_color = tint
	frame.set_border_width_all(2)
	if selected:
		frame.border_width_left = 5
		frame.shadow_color = Color(UiTheme.TEXT, 0.65)
		frame.shadow_size = 2
	frame.set_content_margin_all(6)
	frame.anti_aliasing = false
	button.add_theme_stylebox_override("normal", frame)
	var hover := frame.duplicate() as StyleBoxFlat
	hover.bg_color = frame.bg_color.lightened(0.15)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", hover)


func _scale() -> float:
	var room := (size - Vector2(24, 20)).max(Vector2.ONE)
	return minf(1.0, minf(room.x / board.x, room.y / board.y)) * _zoom


func _update_view() -> void:
	var extent := board * _scale()
	var limit := ((extent - size) / 2.0 + Vector2(16, 16)).max(Vector2.ZERO)
	_pan = _pan.clamp(-limit, limit)
	_canvas.position = (size - extent) / 2.0 + _pan
	_canvas.scale = Vector2.ONE * _scale()
	queue_redraw()


func zoom_at(multiplier: float, point: Vector2) -> void:
	var previous := _zoom
	_zoom = clampf(_zoom * multiplier, 0.8, 4.0)
	_pan = point - size / 2.0 - (point - size / 2.0 - _pan) * (_zoom / previous)
	_update_view()


func focus_point(point: Vector2, zoom: float) -> void:
	_zoom = clampf(zoom, 0.8, 4.0)
	_pan = (board * 0.5 - point) * _scale()
	_update_view()


func reset_zoom() -> void:
	_zoom = 1.0
	_pan = Vector2.ZERO
	_update_view()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom_at(1.25 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.8, event.position)
			accept_event()
		elif event.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_dragging = event.pressed
			accept_event()
	elif event is InputEventMouseMotion and _dragging:
		_pan += event.relative
		_update_view()
		accept_event()
