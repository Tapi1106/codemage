extends GameWindow
## Nabídka postavy drží náhled výstroje vedle inventáře i statistik.

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")

var inventory_page: InventoryUI
var stats_page: BuildEditor
var _tabs: TabContainer
var _preview: AnimatedSprite2D
var _preview_area: Control
var _side: PanelContainer
var _left_slots: VBoxContainer
var _right_slots: VBoxContainer
var _heading: Label
var _opened_pages := {}


func _init(p_inventory: InventoryUI, p_stats: BuildEditor) -> void:
	var cs := Loc.language == "cs"
	super("Postava" if cs else "Character", "book", Vector2(1570, 900))
	inventory_page = p_inventory
	stats_page = p_stats
	inventory_page.page_host = self
	stats_page.page_host = self
	var split := HBoxContainer.new()
	split.add_theme_constant_override("separation", 20)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(split)

	_side = PanelContainer.new()
	_side.custom_minimum_size.x = 290.0
	_side.add_theme_stylebox_override("panel", UiTheme.iron_style())
	split.add_child(_side)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	_side.add_child(column)
	_heading = label("", 33)
	_heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	column.add_child(_heading)
	var fitting := HBoxContainer.new()
	fitting.size_flags_vertical = Control.SIZE_EXPAND_FILL
	fitting.add_theme_constant_override("separation", 20)
	column.add_child(fitting)
	_left_slots = VBoxContainer.new()
	fitting.add_child(_left_slots)
	inventory_page.add_slots(_left_slots, ["helmet", "armor", "gloves", "boots"])
	_preview_area = Control.new()
	_preview_area.custom_minimum_size.x = 192.0
	_preview_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_preview_area.custom_minimum_size.y = 230.0
	_preview_area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_preview_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fitting.add_child(_preview_area)
	_preview = AnimatedSprite2D.new()
	_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_preview_area.add_child(_preview)
	_preview_area.resized.connect(_fit_preview)
	_right_slots = VBoxContainer.new()
	fitting.add_child(_right_slots)
	inventory_page.add_slots(_right_slots, ["wand", "amulet", "ring1", "ring2"])

	_tabs = TabContainer.new()
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(_tabs)
	inventory_page.name = "Výbava a inventář" if cs else "Gear and inventory"
	stats_page.name = "Statistiky" if cs else "Stats"
	_tabs.add_child(inventory_page)
	_tabs.add_child(stats_page)
	_tabs.tab_changed.connect(_page_changed)
	inventory_page.editing_changed.connect(_sync_outfit_layout)
	closed.connect(_stop_preview)


func _ready() -> void:
	super()
	Equipment.changed.connect(_refresh_preview)
	resized.connect(_fit_window)
	_fit_window()


func _fit_window() -> void:
	var available := (get_viewport_rect().size - Vector2(36.0, 36.0)).max(Vector2.ONE)
	var ideal := Vector2(1240, 780) if _tabs.current_tab == inventory_page.get_index() and available.x < 1200.0 else win_size
	var factor := clampf(minf(available.x / ideal.x, available.y / ideal.y), 0.30, 2.0)
	var target := (available / factor).min(win_size)
	panel.scale = Vector2.ONE * factor
	panel.pivot_offset = target / 2.0
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _fit_preview() -> void:
	_preview.position = _preview_area.size * 0.5
	var extent := minf(_preview_area.size.x, _preview_area.size.y)
	_preview.scale = Vector2.ONE * clampf(floorf(extent / 64.0), 1.0, 5.0)


func _refresh_preview() -> void:
	if not visible:
		return
	_preview.sprite_frames = GearAppearance.frames()
	_preview.play("idle_down")
	_heading.text = "Úroveň %d" % GameState.level if Loc.language == "cs" else "Level %d" % GameState.level


func _stop_preview() -> void:
	_preview.stop()


func open_page(page: Control) -> void:
	var index := page.get_index()
	if visible:
		if _tabs.current_tab != index:
			_tabs.current_tab = index
		return
	_tabs.current_tab = index
	open()


func _on_open() -> void:
	_opened_pages.clear()
	_refresh_preview()
	_page_changed(_tabs.current_tab)


func _sync_outfit_layout() -> void:
	var in_bag := _tabs.current_tab == inventory_page.get_index()
	_side.visible = not in_bag or not inventory_page.is_editing()
	_left_slots.visible = in_bag
	_right_slots.visible = in_bag
	if is_inside_tree():
		_fit_window()


func _page_changed(index: int) -> void:
	_sync_outfit_layout()
	if not visible or _opened_pages.has(index):
		return
	_opened_pages[index] = true
	if index == inventory_page.get_index():
		inventory_page._on_open()
	else:
		stats_page._on_open()
