extends GameWindow

signal route_selected

const LocalMap = preload("res://scripts/ui/local_map.gd")
const WorldAtlas = preload("res://scripts/ui/world_atlas.gd")

var world: GridWorld
var player: Player
var region_key: String
var _local := LocalMap.new()
var _navigation: RefCounted
var _routes_menu: OptionButton


func _init(p_world: GridWorld, p_player: Player, p_region: int, navigation: RefCounted) -> void:
	super("Mapa" if Loc.language == "cs" else "Map", "parchment", Vector2(1420, 860))
	world = p_world
	player = p_player
	_navigation = navigation
	_local.detailed = true
	if p_region > 0 and p_region <= Knowledge.region_order.size():
		region_key = Knowledge.region_order[p_region - 1]
	# D-232: v jednom světě je mapa jedna – celý svět přes celou obrazovku, přiblížená na okolí hráče
	var whole_world := p_world.view_rect.size != Vector2i.ZERO
	var tabs: TabContainer
	var location := VBoxContainer.new()
	location.name = "Okolí" if Loc.language == "cs" else "Local area"
	location.size_flags_vertical = Control.SIZE_EXPAND_FILL
	if whole_world:
		body.add_child(location)
	else:
		tabs = TabContainer.new()
		tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
		tabs.add_theme_stylebox_override("panel", UiTheme.panel_style(Color("#f7e7c6"), Color("#ba895d"), 2))
		body.add_child(tabs)
		tabs.add_child(location)
	_routes_menu = OptionButton.new()
	_routes_menu.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_routes_menu.custom_minimum_size.x = 230.0
	_routes_menu.item_selected.connect(_select_route)
	var toolbar := HBoxContainer.new()
	location.add_child(toolbar)
	_routes_menu.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	toolbar.add_child(_routes_menu)
	for caption: String in ["-", "+", "1×"]:
		var button := Button.new()
		button.text = caption
		button.pressed.connect(_zoom_button.bind(caption))
		toolbar.add_child(button)
	_local.route_clicked.connect(_select_marker)
	_local.custom_minimum_size.y = 160.0
	_local.size_flags_vertical = Control.SIZE_EXPAND_FILL
	location.add_child(_local)
	var legend := label("Modrá značka: hlavní úkol · ! Vedlejší · Klikni pro trasu · Kolečko přiblíží · Pravým posuneš" if Loc.language == "cs" else "Blue marker: main quest · ! Side quest · Click to navigate · Scroll to zoom · Right-drag to pan", 22)
	body.add_child(legend)
	if whole_world:
		legend.text += "  ·  1× = celý svět" if Loc.language == "cs" else "  ·  1× = whole world"
	else:
		_add_atlas(tabs, p_region)
		tabs.tab_changed.connect(func(index: int): legend.visible = index == 0)


func _add_atlas(tabs: TabContainer, p_region: int) -> void:
	var regions := ScrollContainer.new()
	regions.name = "Svět" if Loc.language == "cs" else "World"
	tabs.add_child(regions)
	var route := VBoxContainer.new()
	route.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	regions.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	regions.add_child(route)
	var atlas := WorldAtlas.new()
	atlas.player = player
	atlas.world = world
	atlas.here = p_region - 1
	route.add_child(atlas)
	for key: String in Knowledge.region_order:
		var here := key == region_key
		var prefix := "> " if here else "   "
		var suffix := ("  (tady jsi)" if Loc.language == "cs" else "  (you are here)") if here else ""
		var progress := Quests.region_progress(Knowledge.region_order.find(key) + 1)
		if progress.y > 0:
			suffix = ("  ·  úkoly %d/%d" if Loc.language == "cs" else "  ·  quests %d/%d") % [progress.x, progress.y] + suffix
		var line := label(prefix + Tutorial.txt(Knowledge.region_names[key]) + suffix)
		line.add_theme_color_override("font_color", UiTheme.INK)
		route.add_child(line)


func _ready() -> void:
	super()
	resized.connect(_fit_panel)
	_fit_panel()


func _fit_panel() -> void:
	# D-194: mapa využije skoro celou obrazovku (dřív malý čtverec uprostřed velkého okna)
	var extent := Vector2(1820, 1020).min(get_viewport_rect().size - Vector2(32, 32))
	if world != null and world.view_rect.size != Vector2i.ZERO:
		extent = get_viewport_rect().size - Vector2(12, 12)   # D-232: přes celou obrazovku
	Hud.place(panel, Control.PRESET_CENTER, -extent * 0.5, extent)


func _on_open() -> void:
	if _local.world == null:
		_local.bind(world, player, _navigation)
	refresh_map()
	if _local.in_world():
		_focus.call_deferred()


func _focus() -> void:
	await get_tree().process_frame
	_local.focus_player(maxf(650.0, float(world.view_rect.size.x) * 1.3))


func refresh_map() -> void:
	_local.refresh()
	if not visible:
		return
	_routes_menu.clear()
	_routes_menu.add_item("Všechny aktivní trasy" if Loc.language == "cs" else "All active routes")
	_routes_menu.set_item_metadata(0, "")
	_routes_menu.select(0)
	for route in _navigation.routes():
		_routes_menu.add_item(("! " if route.available else "") + route.title)
		var index := _routes_menu.item_count - 1
		_routes_menu.set_item_metadata(index, route.id)
		if route.id == _navigation.selected_id:
			_routes_menu.select(index)
	_routes_menu.disabled = _routes_menu.item_count == 1


func _zoom_button(caption: String) -> void:
	if caption == "1×":
		_local.reset_zoom()
	else:
		_local.zoom_at(1.25 if caption == "+" else 0.8, _local.size * 0.5)


func _select_marker(id: String) -> void:
	if _navigation.selected_id == id:
		_routes_menu.select(0)
		_select_route(0)
		return
	for i in _routes_menu.item_count:
		if _routes_menu.get_item_metadata(i) == id:
			_routes_menu.select(i)
			_select_route(i)
			return


func _select_route(index: int) -> void:
	_navigation.selected_id = _routes_menu.get_item_metadata(index)
	_local.refresh()
	route_selected.emit()


func _input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("toggle_map") and not event.is_echo():
		close()
		get_viewport().set_input_as_handled()
		return
	super(event)
