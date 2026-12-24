extends ScrollContainer

const RollingScroll = preload("res://scripts/ui/rolling_scroll.gd")

var _rows: VBoxContainer
var _expanded: Dictionary = {}
var _label_size := UiTheme.FONT_SIZE


func _ready() -> void:
	name = "QuestScrolls"
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	follow_focus = true
	add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_rows = VBoxContainer.new()
	_rows.add_theme_constant_override("separation", 6)
	_rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(_rows)
	Quests.quest_changed.connect(_refresh)
	_refresh()


func set_label_size(font_size: int) -> void:
	if _label_size != font_size:
		_label_size = font_size
		_refresh()


func _refresh(_id := "", _state := "") -> void:
	for child in _rows.get_children():
		child.free()
	for id in Quests.order:
		if Quests.state(id) not in ["active", "ready"]:
			continue
		var row := VBoxContainer.new()
		_rows.add_child(row)
		row.add_theme_constant_override("separation", 0)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var header := Button.new()
		header.alignment = HORIZONTAL_ALIGNMENT_LEFT
		header.add_theme_font_size_override("font_size", _label_size)
		header.icon = UiTheme.icon("widgets", 4)
		header.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		header.text = Quests.title(id)
		header.tooltip_text = header.text
		header.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		header.toggle_mode = true
		header.button_pressed = _expanded.get(id, false)
		row.add_child(header)
		var parchment := PanelContainer.new()
		var paper_style := UiTheme.parchment_style()
		paper_style.set_content_margin_all(12)
		parchment.add_theme_stylebox_override("panel", paper_style)
		parchment.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var description := Label.new()
		description.text = Quests.story(id)
		description.add_theme_font_size_override("font_size", _label_size)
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
	mouse_filter = Control.MOUSE_FILTER_PASS if _rows.get_child_count() > 0 else Control.MOUSE_FILTER_IGNORE
