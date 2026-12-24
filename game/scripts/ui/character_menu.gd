extends GameWindow
## Nabídka postavy drží náhled výstroje vedle inventáře i statistik.

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const SMALLEST := Vector2(760, 680)
const NARROW := 1100.0         ## pod touto šířkou okna je postava nad záložkami, ne vlevo
const SUMMARY_HEIGHT := 800.0  ## od této výšky je pod postavou i přehled vlastností

var inventory_page: InventoryUI
var stats_page: BuildEditor
var _tabs: TabContainer
var _preview: AnimatedSprite2D
var _preview_area: Control
var _side: PanelContainer
var _left_slots: GridContainer
var _right_slots: GridContainer
var _split: BoxContainer
var _summary: GridContainer
var _heading: Label
var _opened_pages := {}


func _init(p_inventory: InventoryUI, p_stats: BuildEditor) -> void:
	var cs := Loc.language == "cs"
	super("Postava" if cs else "Character", "book", MAIN_SIZE)
	inventory_page = p_inventory
	stats_page = p_stats
	inventory_page.page_host = self
	stats_page.page_host = self
	_split = BoxContainer.new()
	_split.add_theme_constant_override("separation", 20)
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_split)

	_side = PanelContainer.new()
	_side.add_theme_stylebox_override("panel", UiTheme.section_style())
	_split.add_child(_side)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	_side.add_child(column)
	_heading = label("", UiTheme.TITLE_SIZE)
	_heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	column.add_child(_heading)
	var fitting := HBoxContainer.new()
	fitting.add_theme_constant_override("separation", 12)
	column.add_child(fitting)
	_left_slots = _slot_column(fitting)
	inventory_page.add_slots(_left_slots, ["helmet", "armor", "gloves", "boots"])
	_preview_area = Control.new()
	_preview_area.custom_minimum_size = Vector2(200, 190)
	_preview_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_preview_area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_preview_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fitting.add_child(_preview_area)
	_preview = AnimatedSprite2D.new()
	_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_preview_area.add_child(_preview)
	_preview_area.resized.connect(_fit_preview)
	_right_slots = _slot_column(fitting)
	inventory_page.add_slots(_right_slots, ["wand", "amulet", "ring1", "ring2"])
	_summary = GridContainer.new()
	_summary.columns = 2
	_summary.add_theme_constant_override("h_separation", 32)
	_summary.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(_summary)

	_tabs = TabContainer.new()
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_child(_tabs)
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
	stats_page.build_applied.connect(_refresh_preview)


func _slot_column(parent: Container) -> GridContainer:
	var grid := GridContainer.new()
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 4)
	grid.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	parent.add_child(grid)
	return grid


func _fit_window() -> void:
	fit_panel(SMALLEST)
	_arrange()


## Široké okno: postava se sloty vlevo, záložky vpravo. Úzké: postava nahoře a sloty po dvou vedle sebe.
func _arrange() -> void:
	var target := panel.pivot_offset * 2.0   # cílová velikost z fit_panel; panel.size může ještě držet starší obsah
	var narrow := target.x < NARROW
	var in_bag := _tabs.current_tab == inventory_page.get_index()
	_split.vertical = narrow
	_left_slots.columns = 2 if narrow else 1
	_right_slots.columns = 2 if narrow else 1
	_left_slots.visible = in_bag
	_right_slots.visible = in_bag
	_heading.visible = not narrow
	_summary.visible = not narrow and target.y >= SUMMARY_HEIGHT
	# statistiky potřebují v užším okně celou šířku
	_side.visible = not inventory_page.is_editing() if in_bag else target.x >= 1500.0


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
	_refresh_summary()


func _refresh_summary() -> void:
	for child in _summary.get_children():
		child.free()
	var cs := Loc.language == "cs"
	var values: Dictionary = GameState.player_stats if not GameState.player_stats.is_empty() else BuildSystem.final_stats({})
	for entry in [["Životy" if cs else "Health", "max_hp"], ["Mana", "max_mana"],
			["Rychlost" if cs else "Speed", "speed"], ["Magie" if cs else "Magic", "magic"]]:
		var shown := str(snappedf(float(values.get(entry[1], 0)), 0.1)).trim_suffix(".0")
		for pair in [[entry[0], UiTheme.DIM], [shown.replace(".", ",") if cs else shown, UiTheme.TEXT]]:
			var cell := Label.new()
			cell.text = pair[0]
			cell.add_theme_color_override("font_color", pair[1])
			_summary.add_child(cell)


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
