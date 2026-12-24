class_name HudPreview
extends Control
## Zmenšená herní obrazovka: kde a jak velké budou jednotlivé části při současném nastavení.

var _highlighted := ""


func _ready() -> void:
	custom_minimum_size.y = 166
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func highlight(part: String) -> void:
	_highlighted = part
	queue_redraw()


## Totéž rozvržení, které použije HUD v tomto okně.
func layout() -> Dictionary:
	return Hud.calculate_layout(get_viewport_rect().size, Settings.hud_sizes, true, GameState.wand_slot_count())


func _draw() -> void:
	var view := get_viewport_rect().size.max(Hud.SMALLEST_VIEW)
	var ratio := minf(size.x / view.x, size.y / view.y)
	var screen := Rect2(((size - view * ratio) * 0.5).floor(), view * ratio)
	draw_rect(screen, UiTheme.FIELD)
	draw_rect(screen, UiTheme.LINE, false, 2.0)
	var parts := layout()
	for part: String in Settings.HUD_PARTS:
		var rect: Rect2 = parts[part]
		if part == "quest":     # místo pod mapou je volné pro rozbalené úkoly, vidět je jen horní část
			rect.size.y = minf(rect.size.y, Hud.quest_height(parts.fit.quest))
		rect = Rect2((screen.position + rect.position * ratio).round(), (rect.size * ratio).round())
		var color := UiTheme.ACCENT if part == _highlighted else UiTheme.DIM
		draw_rect(rect, Color(color, 0.30))
		draw_rect(rect, color, false, 2.0)
