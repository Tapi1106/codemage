extends GameWindow

signal route_selected

const LocalMap = preload("res://scripts/ui/local_map.gd")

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
	var tabs := TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(tabs)
	var location := VBoxContainer.new()
	location.name = "Okolí" if Loc.language == "cs" else "Local area"
	tabs.add_child(location)
	_routes_menu = OptionButton.new()
	_routes_menu.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_routes_menu.custom_minimum_size.x = 230.0
	_routes_menu.item_selected.connect(_select_route)
	location.add_child(_routes_menu)
	_local.size_flags_vertical = Control.SIZE_EXPAND_FILL
	location.add_child(_local)
	var regions := ScrollContainer.new()
	regions.name = "Regiony" if Loc.language == "cs" else "Regions"
	tabs.add_child(regions)
	var route := VBoxContainer.new()
	regions.add_child(route)
	for key: String in Knowledge.region_order:
		var here := key == region_key
		var prefix := "◆ " if here else "·  "
		var suffix := ("  ← tady jsi" if Loc.language == "cs" else "  ← you are here") if here else ""
		var line := label(prefix + Tutorial.txt(Knowledge.region_names[key]) + suffix)
		line.add_theme_color_override("font_color", Color.WHITE)
		route.add_child(line)
	var legend := label("Bílá šipka = hráč · Zlatý čtverec = brána · Najetím na trasu zobrazíš úkol" if Loc.language == "cs" else "White arrow = player · Gold square = gate · Hover over a route for the quest", 18)
	body.add_child(legend)
	tabs.tab_changed.connect(func(index: int): legend.visible = index == 0)


func _ready() -> void:
	super()
	resized.connect(_fit_panel)
	_fit_panel()


func _fit_panel() -> void:
	var extent := win_size.min(get_viewport_rect().size - Vector2(32, 32))
	Hud.place(panel, Control.PRESET_CENTER, -extent * 0.5, extent)


func _on_open() -> void:
	if _local.world == null:
		_local.bind(world, player, _navigation)
	refresh_map()


func refresh_map() -> void:
	_local.refresh()
	if not visible:
		return
	_routes_menu.clear()
	_routes_menu.add_item("Všechny aktivní trasy" if Loc.language == "cs" else "All active routes")
	_routes_menu.set_item_metadata(0, "")
	_routes_menu.select(0)
	for route in _navigation.routes():
		_routes_menu.add_item(route.title)
		var index := _routes_menu.item_count - 1
		_routes_menu.set_item_metadata(index, route.id)
		if route.id == _navigation.selected_id:
			_routes_menu.select(index)
	_routes_menu.disabled = _routes_menu.item_count == 1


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
