extends VBoxContainer

const RollingScroll = preload("res://scripts/ui/rolling_scroll.gd")

var _rows: VBoxContainer
var _expanded: Dictionary = {}


func _ready() -> void:
	name = "QuestScrolls"
	_rows = VBoxContainer.new()
	_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(_rows)
	Quests.quest_changed.connect(_refresh)
	_refresh()


func _refresh(_id := "", _state := "") -> void:
	for child in _rows.get_children():
		child.free()
	for id in Quests.order:
		if Quests.state(id) not in ["active", "ready"]:
			continue
		var row := VBoxContainer.new()
		_rows.add_child(row)
		var header := Button.new()
		header.text = Quests.title(id)
		header.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		header.toggle_mode = true
		header.alignment = HORIZONTAL_ALIGNMENT_LEFT
		header.icon = UiTheme.section_icon("journal")
		header.button_pressed = _expanded.get(id, false)
		row.add_child(header)
		var parchment := PanelContainer.new()
		parchment.add_theme_stylebox_override("panel", UiTheme.parchment_style())
		var description := Label.new()
		description.text = Quests.story(id)
		description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		description.add_theme_color_override("font_color", UiTheme.INK)
		parchment.add_child(description)
		var scroll := RollingScroll.new()
		row.add_child(scroll)
		scroll.setup(parchment, header.button_pressed)
		header.toggled.connect(func(open: bool):
			_expanded[id] = open
			scroll.roll(open)
		)
