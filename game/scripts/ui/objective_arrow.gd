class_name ObjectiveArrow
extends Control
## D-194: kompasová šipka k hlavnímu cíli vedle textu úkolu – míří podle kamery na další bod trasy
## a ukazuje vzdálenost. Hráč nemusí otevírat mapu, aby věděl, kudy jít.

var navigation: RefCounted
var player: Node3D
var camera: Camera3D
var angle := 0.0          ## úhel šipky na obrazovce (0 = nahoru), v radiánech
var distance := -1.0
var _label: Label
var _check := 0.0
var _glyph_scale := 1.0
var _line := 24.0


func _init() -> void:
	name = "ObjectiveArrow"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(90, 52)
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 22)
	_label.add_theme_color_override("font_color", UiTheme.DIM)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_label.offset_top = -23
	_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	add_child(_label)


func set_display_size(font_size: int) -> void:
	_glyph_scale = font_size / float(UiTheme.FONT_SIZE)
	_line = font_size * 12.0 / 11.0
	_label.add_theme_font_size_override("font_size", font_size)
	_label.offset_top = -_line
	custom_minimum_size = Vector2(80.0 * _glyph_scale, 26.0 * _glyph_scale + _line)
	queue_redraw()


## Další bod trasy kousek před hráčem (ne až konečný cíl – šipka pak vede kolem zdí).
static func waypoint(route: Dictionary, from: Vector2) -> Vector2:
	var points: PackedVector2Array = route.get("points", PackedVector2Array())
	if points.is_empty():
		return route.get("marker", from)
	var best := 0
	var best_d := INF
	for i in points.size():
		var d := points[i].distance_to(from)
		if d < best_d:
			best_d = d
			best = i
	return points[mini(best + 3, points.size() - 1)]


## Úhel na obrazovce pro směr ve světě (x, z) při daném natočení kamery (yaw).
static func screen_angle(dir: Vector2, camera_yaw: float) -> float:
	var forward := Vector2(-sin(camera_yaw), -cos(camera_yaw))   # kam se kamera dívá (x, z)
	var right := Vector2(cos(camera_yaw), -sin(camera_yaw))
	return atan2(dir.dot(right), dir.dot(forward))


func _process(delta: float) -> void:
	_check -= delta
	if _check > 0.0:
		return
	_check = 0.1
	if navigation == null or not is_instance_valid(player) or not is_instance_valid(camera):
		visible = false
		return
	var route: Dictionary = navigation.main_route()
	if route.is_empty():
		visible = false
		return
	var here := Vector2(player.global_position.x, player.global_position.z)
	var target: Vector2 = route.get("marker", here)
	var step := waypoint(route, here) - here
	distance = here.distance_to(target)
	visible = distance > 2.0
	if step.length() < 0.01:
		return
	angle = screen_angle(step.normalized(), camera.global_rotation.y)
	_label.text = "%d m" % roundi(distance)
	queue_redraw()


func _draw() -> void:
	var c := Vector2(size.x * 0.5, size.y - _line - 13.0 * _glyph_scale)
	var tip := Vector2(0, -13).rotated(angle) * _glyph_scale
	var left := Vector2(-9, 9).rotated(angle) * _glyph_scale
	var right := Vector2(9, 9).rotated(angle) * _glyph_scale
	var notch := Vector2(0, 4).rotated(angle) * _glyph_scale
	var shape := PackedVector2Array([c + tip, c + right, c + notch, c + left])
	draw_colored_polygon(shape, Color("#171923df"))
	var inner := PackedVector2Array([c + tip * 0.8, c + right * 0.8, c + notch * 0.8, c + left * 0.8])
	draw_colored_polygon(inner, UiTheme.ACCENT)
