extends "res://scripts/ui/graph_canvas.gd"
## Connected map of the 17 learning regions.

const CARD := Vector2(220, 76)
const STEP := Vector2(253, 140)
const FIRST := Vector2(24, 43)
var _centers: Array[Vector2] = []
var _colors: Array[Color] = []


func _ready() -> void:
	board = Vector2(1534, 400)
	super()


func refresh(rows: Array, selected: String) -> void:
	_selected = selected
	_colors.clear()
	for i in rows.size():
		var row: Dictionary = rows[i]
		var id := str(row.region)
		var button: Button = buttons.get(id)
		if button == null:
			var lane := floori(i / 6.0)
			var column := i % 6 if lane % 2 == 0 else 5 - i % 6
			var point := FIRST + Vector2(column, lane) * STEP
			_centers.append(point + CARD / 2.0)
			button = Button.new()
			button.position = point
			button.size = CARD
			button.clip_text = true
			button.mouse_filter = Control.MOUSE_FILTER_PASS
			button.add_theme_font_size_override("font_size", 17)
			button.pressed.connect(chosen.emit.bind(id))
			var title := Label.new()
			title.name = "RegionName"
			title.position = Vector2(6, 2)
			title.size = Vector2(CARD.x - 12, 49)
			title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			title.add_theme_font_size_override("font_size", 17)
			title.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(title)
			var subtitle := Label.new()
			subtitle.name = "RegionStatus"
			subtitle.position = Vector2(0, 51)
			subtitle.size.x = CARD.x
			subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			subtitle.add_theme_font_size_override("font_size", 15)
			subtitle.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(subtitle)
			_canvas.add_child(button)
			buttons[id] = button
		var tint := MUTED
		if row.status == "here":
			tint = GOLD
		elif row.boss_done:
			tint = Color("#a3d695")
		elif row.status == "visited":
			tint = Color("#8ab9d4")
		_colors.append(tint)
		var marker := ">" if row.status == "here" else ("★" if row.boss_done else "·")
		var title := button.get_node("RegionName") as Label
		title.text = row.name
		title.add_theme_color_override("font_color", tint.lightened(0.25))
		var subtitle := button.get_node("RegionStatus") as Label
		subtitle.text = "%s %02d  ·  %d / %d %s" % [marker, row.region, row.quests_done, row.quests_total,
			"úkolů" if Loc.language == "cs" else "quests"]
		subtitle.add_theme_color_override("font_color", tint)
		button.tooltip_text = row.name
		_style_node(button, tint, id == selected)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), PAPER)
	var ratio := _scale()
	var origin := _canvas.position
	var center := origin + board * ratio / 2.0
	for radius in [102, 158, 196]:
		draw_arc(center, radius * ratio, 0, TAU, 70, Color("#333343"), 1.0, true)
	for i in range(1, _centers.size()):
		var a := origin + _centers[i - 1] * ratio
		var b := origin + _centers[i] * ratio
		draw_line(a, b, _colors[i - 1].darkened(0.28), maxf(2, 4 * ratio), true)
	draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color("#796041"), false, 2.0)
