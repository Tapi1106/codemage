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
	var cs := Loc.language == "cs"
	super("Mapa" if cs else "Map", "book", MAIN_SIZE)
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
	location.name = "Okolí" if cs else "Local area"
	location.add_theme_constant_override("separation", 6)
	location.size_flags_vertical = Control.SIZE_EXPAND_FILL
	if whole_world:
		body.add_child(location)
	else:
		tabs = TabContainer.new()
		tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
		body.add_child(tabs)
		tabs.add_child(location)
	_routes_menu = OptionButton.new()
	_routes_menu.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_routes_menu.custom_minimum_size.x = 230.0
	_routes_menu.fit_to_longest_item = false
	_routes_menu.item_selected.connect(_select_route)
	var toolbar := HBoxContainer.new()
	toolbar.add_theme_constant_override("separation", 6)
	location.add_child(toolbar)
	_routes_menu.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	toolbar.add_child(_routes_menu)
	var zoom_tools := [
		["-", "Oddálit" if cs else "Zoom out"],
		["+", "Přiblížit" if cs else "Zoom in"],
		["1×", ("Zobrazit celý svět" if cs else "Show the whole world") if whole_world
			else ("Obnovit přiblížení" if cs else "Reset zoom")]]
	for tool: Array in zoom_tools:
		var button := Button.new()
		button.text = tool[0]
		button.tooltip_text = tool[1]
		button.custom_minimum_size.x = 52.0
		button.pressed.connect(_zoom_button.bind(tool[0]))
		toolbar.add_child(button)
	_local.route_clicked.connect(_select_marker)
	_local.custom_minimum_size.y = 160.0
	_local.size_flags_vertical = Control.SIZE_EXPAND_FILL
	location.add_child(_local)
	_add_legend(location)
	if tabs:
		_add_atlas(tabs, p_region)


func _add_legend(location: VBoxContainer) -> void:
	var cs := Loc.language == "cs"
	var legend := HFlowContainer.new()
	legend.add_theme_constant_override("h_separation", 20)
	legend.add_theme_constant_override("v_separation", 6)
	location.add_child(legend)
	var captions := ["Hlavní úkol", "Vedlejší úkol", "Tvoje poloha", "Přechod", "Cestovní kámen", "Postava", "Obchodník"] if cs \
		else ["Main quest", "Side quest", "Your position", "Passage", "Waystone", "Character", "Vendor"]
	for i in captions.size():
		var line := HBoxContainer.new()
		var symbol := Control.new()
		symbol.custom_minimum_size = Vector2(22, 22)
		symbol.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		symbol.mouse_filter = Control.MOUSE_FILTER_IGNORE
		symbol.draw.connect(_draw_marker.bind(symbol, i))
		line.add_child(symbol)
		var caption := label(captions[i])
		caption.autowrap_mode = TextServer.AUTOWRAP_OFF
		line.add_child(caption)
		legend.add_child(line)
	var help := label("Kliknutí vybere trasu · Kolečko přiblíží · Tažení pravým tlačítkem posune mapu" if cs
		else "Click to select a route · Scroll to zoom · Right-drag to pan")
	help.add_theme_color_override("font_color", UiTheme.DIM)
	location.add_child(help)


## Značky mají stejný tvar a barvu jako na mapě.
func _draw_marker(marker: Control, kind: int) -> void:
	var center := marker.size * 0.5
	match kind:
		0, 4:
			var width := 8 if kind == 0 else 4
			var height := 8 if kind == 0 else 6
			marker.draw_colored_polygon(PackedVector2Array([center + Vector2.UP * height,
				center + Vector2.RIGHT * width, center + Vector2.DOWN * height, center + Vector2.LEFT * width]),
				Color("#82defe") if kind == 0 else Color("#80d9ee"))
		1:
			marker.draw_circle(center, 7.0, Color("#ffda71"))
			marker.draw_line(center + Vector2.UP * 4, center + Vector2.DOWN, UiTheme.BG, 2.0)
			marker.draw_circle(center + Vector2.DOWN * 4, 1.0, UiTheme.BG)
		2:
			marker.draw_colored_polygon(PackedVector2Array([center + Vector2.UP * 8,
				center + Vector2(-5, 5), center + Vector2(5, 5)]), Color.WHITE)
		3:
			marker.draw_rect(Rect2(center - Vector2(4, 4), Vector2(8, 8)), Color("#e0a55d"))
		5:
			marker.draw_circle(center, 3.5, Color("#ead3ad"))
		6:
			marker.draw_circle(center, 3.5, LocalMap.VENDOR)


func _add_atlas(tabs: TabContainer, p_region: int) -> void:
	var regions := ScrollContainer.new()
	regions.name = "Svět" if Loc.language == "cs" else "World"
	tabs.add_child(regions)
	var route := VBoxContainer.new()
	route.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	route.size_flags_vertical = Control.SIZE_EXPAND_FILL
	route.add_theme_constant_override("separation", 6)
	regions.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	regions.add_child(route)
	var atlas := WorldAtlas.new()
	atlas.player = player
	atlas.world = world
	atlas.here = p_region - 1
	atlas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	route.add_child(atlas)
	for key: String in Knowledge.region_order:
		var here := key == region_key
		var suffix := ("  (tady jsi)" if Loc.language == "cs" else "  (you are here)") if here else ""
		var progress := Quests.region_progress(Knowledge.region_order.find(key) + 1)
		if progress.y > 0:
			suffix = ("  ·  úkoly %d/%d" if Loc.language == "cs" else "  ·  quests %d/%d") % [progress.x, progress.y] + suffix
		var line := label(Tutorial.txt(Knowledge.region_names[key]) + suffix)
		line.add_theme_color_override("font_color", UiTheme.ACCENT if here else UiTheme.DIM)
		route.add_child(line)


func _fit_window() -> void:
	fit_panel(Vector2(640, 490))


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
