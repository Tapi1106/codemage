class_name HudPreview
extends Control
## Schéma obrazovky. Rozměry prvků jsou orientační, mění se se stejnými násobky jako ve hře.

var _highlighted := ""


func _ready() -> void:
	custom_minimum_size.y = 166
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func highlight(part: String) -> void:
	_highlighted = part
	queue_redraw()


func _draw() -> void:
	var window_size := Vector2(get_window().size).max(Vector2.ONE)
	var aspect := window_size.x / window_size.y
	var view_size := Vector2(minf(size.x, size.y * aspect), minf(size.y, size.x / aspect))
	var screen := Rect2(((size - view_size) * 0.5).floor(), view_size)
	draw_rect(screen, UiTheme.FIELD)
	draw_rect(screen, UiTheme.LINE, false, 2.0)

	var map_side := minf(view_size.x * 0.14, view_size.y * 0.16)
	_draw_part(screen, "status", Vector2(0.04, 0.96), Vector2(0, 1), view_size * Vector2(0.20, 0.075))
	_draw_part(screen, "spells", Vector2(0.96, 0.96), Vector2.ONE, view_size * Vector2(0.21, 0.075))
	_draw_part(screen, "map", Vector2(0.96, 0.04), Vector2(1, 0), Vector2(map_side, map_side))
	_draw_part(screen, "quest", Vector2(0.96, 0.40), Vector2(1, 0), view_size * Vector2(0.18, 0.055))
	_draw_part(screen, "messages", Vector2(0.04, 0.76), Vector2(0, 1), view_size * Vector2(0.19, 0.05))


func _draw_part(screen: Rect2, part: String, anchor: Vector2, pivot: Vector2, base_size: Vector2) -> void:
	var part_size := (base_size * Settings.hud_size(part)).round()
	var position := (screen.position + screen.size * anchor - part_size * pivot).round()
	var rect := Rect2(position, part_size)
	var color := UiTheme.ACCENT if part == _highlighted else UiTheme.DIM
	draw_rect(rect, Color(color, 0.30))
	draw_rect(rect, color, false, 2.0)
