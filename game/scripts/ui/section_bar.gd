class_name SectionBar
extends HBoxContainer
## Lišta oddílů (D-266): Deník, Postava, Dovednosti, Znalosti, Mapa a Příručka se chovají jako jedna kniha. Nahoře je
## vždy vidět, kde hráč je a kam může přejít, stejné klávesy přepínají oddíly i při otevřeném okně.

const ACTIONS := {"journal": "quest_log", "character": "inventory", "skills": "skills", "knowledge": "knowledge",
	"map": "toggle_map", "guide": "guide_book"}
const NAMES := {
	"cs": {"journal": "Deník", "character": "Postava", "skills": "Dovednosti", "knowledge": "Znalosti", "map": "Mapa", "guide": "Příručka"},
	"en": {"journal": "Journal", "character": "Character", "skills": "Skills", "knowledge": "Knowledge", "map": "Map", "guide": "Guide"}}

var windows: Dictionary      ## oddíl → GameWindow
var current := ""


## Propojí hlavní okna hry: každé dostane do záhlaví stejnou lištu.
static func link(p_windows: Dictionary) -> void:
	for section: String in p_windows:
		var bar := SectionBar.new(section, p_windows)
		(p_windows[section] as GameWindow).show_sections(bar)


func _init(section: String, p_windows: Dictionary) -> void:
	name = "Sections"
	current = section
	windows = p_windows
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 4)
	for id: String in p_windows:
		var button := Button.new()
		button.name = id
		button.theme_type_variation = "SectionTab"
		button.icon = UiTheme.section_icon(id)
		button.toggle_mode = true
		button.button_pressed = id == section
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(func():
			button.set_pressed_no_signal(id == current)
			go_to(id))
		add_child(button)
	Controls.keyboard_changed.connect(refresh)
	resized.connect(refresh)
	# širší písmo nebo užší obrazovka velikost lišty samy nezmění, popisky by ji držely roztaženou
	(p_windows[section] as GameWindow).resized.connect(refresh, CONNECT_DEFERRED)
	Settings.appearance_changed.connect(refresh, CONNECT_DEFERRED)
	refresh()


## Popisky a klávesy. V úzkém okně zůstanou ostatním oddílům jen ikony.
func refresh() -> void:
	var names: Dictionary = NAMES["cs" if Loc.language == "cs" else "en"]
	var wanted := 0.0
	for button: Button in get_children():
		var id := str(button.name)
		button.text = str(names[id])
		button.tooltip_text = "%s (%s)" % [names[id], Controls.key_caption(ACTIONS[id])]
		wanted += button.get_minimum_size().x + get_theme_constant("separation")
	if wanted > _room():
		for button: Button in get_children():
			if str(button.name) != current:
				button.text = ""


## Místo pro lištu v okně, které se vejde na obrazovku (vedle ní je ještě zavírací tlačítko a okraje).
func _room() -> float:
	var window: GameWindow = windows[current]
	if not window.is_inside_tree():
		return INF
	return minf((window.get_viewport_rect().size.x - 32.0) / window.panel.scale.x, window.win_size.x) - 110.0


func go_to(section: String) -> void:
	if section == current:
		return
	(windows[current] as GameWindow).close()
	(windows[section] as GameWindow).open()


## Klávesa jiného oddílu na něj přepne, klávesa otevřeného oddílu okno zavře. Při psaní do pole se nic neděje.
## Na ovladači přepínají horní tlačítka LB a RB.
func handle_key(event: InputEvent) -> bool:
	if event is InputEventJoypadButton and event.pressed and event.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]:
		var order := windows.keys()
		go_to(order[posmod(order.find(current) + (1 if event.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1), order.size())])
		return true
	if not event is InputEventKey or not event.is_pressed() or event.is_echo():
		return false
	var writing := get_viewport().gui_get_focus_owner()
	if writing is LineEdit or writing is TextEdit:
		return false
	for id: String in windows:
		if event.is_action_pressed(ACTIONS[id]):
			if id == current:
				(windows[current] as GameWindow).close()
			else:
				go_to(id)
			return true
	return false
