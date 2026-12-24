extends "res://scripts/ui/graph_canvas.gd"
## Přehled regionů v pořadí kampaně. Výběr otevře podrobnosti regionu.

const CARD_HEIGHT := 82.0
const SPACING := 8.0
var _order: Array[String] = []


func _ready() -> void:
	super()
	resized.connect(_layout_cards)


func refresh(rows: Array, selected: String) -> void:
	_selected = selected
	for row: Dictionary in rows:
		var id := str(row.region)
		var button: Button = buttons.get(id)
		if button == null:
			button = Button.new()
			button.mouse_filter = Control.MOUSE_FILTER_PASS
			button.pressed.connect(chosen.emit.bind(id))
			var title := Label.new()
			title.name = "RegionName"
			title.position = Vector2(8, 3)
			title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			title.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(title)
			var subtitle := Label.new()
			subtitle.name = "RegionStatus"
			subtitle.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(subtitle)
			_canvas.add_child(button)
			buttons[id] = button
			_order.append(id)
		var tint := MUTED
		if row.status == "here":
			tint = GOLD
		elif row.boss_done:
			tint = UiTheme.OK
		elif row.status == "visited":
			tint = UiTheme.MANA.lightened(0.25)
		var title := button.get_node("RegionName") as Label
		title.text = "%d · %s" % [row.region, row.name]
		title.add_theme_color_override("font_color", UiTheme.TEXT if tint != MUTED else UiTheme.DIM)
		var subtitle := button.get_node("RegionStatus") as Label
		var cs := Loc.language == "cs"
		var summary := "%d / %d %s" % [row.quests_done, row.quests_total, "úkolů" if cs else "quests"]
		if row.status == "here":
			summary = ("%d/%d · Zde" if cs else "%d/%d · Here") % [row.quests_done, row.quests_total]
		elif row.boss_done:
			summary = "★ " + summary
		subtitle.text = summary
		subtitle.add_theme_color_override("font_color", tint.lightened(0.18))
		button.accessibility_name = title.text + " · " + summary
		button.tooltip_text = button.accessibility_name
		_style_node(button, tint, id == selected, row.boss_done)
	_layout_cards()


func _layout_cards() -> void:
	var width := maxf(size.x - 26.0, 430.0)
	var height := CARD_HEIGHT + (22.0 if Settings.readable_font else 0.0)      # čitelné písmo má vyšší řádky
	var columns := clampi(floori(width / 222.0), 2, 4)
	var card_width := minf(282.0, (width - (columns - 1) * SPACING) / columns)
	for i in _order.size():
		var button: Button = buttons[_order[i]]
		button.position = Vector2(i % columns * (card_width + SPACING),
			floori(float(i) / columns) * (height + SPACING))
		button.size = Vector2(card_width, height)
		(button.get_node("RegionStatus") as Label).position = Vector2(8, height - (30.0 if Settings.readable_font else 24.0))
		(button.get_node("RegionName") as Label).size.x = card_width - 16.0
	var lane_count := ceili(float(_order.size()) / columns)
	board = Vector2(columns * (card_width + SPACING) - SPACING, maxf(1, lane_count * (height + SPACING) - SPACING))
	custom_minimum_size.y = board.y + 20
	_update_view()


## Karty jsou v mřížce, která se přizpůsobí šířce a posouvá se kolečkem. Přiblížení ani tažení tu není potřeba.
func _gui_input(_event: InputEvent) -> void:
	pass
