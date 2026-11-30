extends GameWindow

const LocalMap = preload("res://scripts/ui/local_map.gd")

var world: GridWorld
var player: Player
var region_key: String
var _local := LocalMap.new()


func _init(p_world: GridWorld, p_player: Player, p_region: int) -> void:
	super("Mapa" if Loc.language == "cs" else "Map", "parchment", Vector2(1060, 580))
	world = p_world
	player = p_player
	if p_region > 0 and p_region <= Knowledge.region_order.size():
		region_key = Knowledge.region_order[p_region - 1]
	var tabs := TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(tabs)
	var location := VBoxContainer.new()
	location.name = "Okolí" if Loc.language == "cs" else "Local area"
	tabs.add_child(location)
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
	var legend := label("Bílá tečka = hráč, zlatý čtverec = brána" if Loc.language == "cs" else "White dot = player, gold square = gate", 18)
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
		_local.bind(world, player)


func _input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("toggle_map") and not event.is_echo():
		close()
		get_viewport().set_input_as_handled()
		return
	super(event)
