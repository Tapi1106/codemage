class_name GameWindow
extends Control
## Základ herních oken (pergamen / kniha / dřevo): ztmavení pozadí, titulek, tělo, zavírání Esc.
## Okno pozastaví hru (kromě hackování) a vrací fokus po zavření.

signal closed

## Hlavní okna (lišta oddílů) mají jednu velikost, takže při přepínání nic neposkakuje.
const MAIN_SIZE := Vector2(1640, 920)

var body: VBoxContainer
var title_label: Label
var panel: PanelContainer
var style := "parchment"
var pauses := true
var _focus_below: Control      ## co mělo fokus v okně pod tímhle (kód úkolu pod kodexem)
var dismissible := true:
	set(value):
		dismissible = value
		if _close_button:
			_close_button.visible = value
var _close_button: Button
var page_host: Control
var _embedded := false
var win_size := Vector2(1200, 760)
var sections: SectionBar      ## lišta oddílů, jen u hlavních oken (D-266)


func _init(p_title := "", p_style := "parchment", p_size := Vector2(1200, 760), as_page := false) -> void:
	style = p_style
	win_size = p_size
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_embedded = as_page
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if as_page:
		body = VBoxContainer.new()
		body.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		body.add_theme_constant_override("separation", 10)
		add_child(body)
		return
	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.03, 0.06, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	panel = PanelContainer.new()
	# D-193: dva sjednocené styly – pergamen pro čtení, štíhlý rám pro ostatní okna (dřív kniha / dřevo / pergamen)
	var sb: StyleBox = UiTheme.parchment_style() if style == "parchment" else UiTheme.frame_style()
	panel.add_theme_stylebox_override("panel", sb)
	Hud.place(panel, Control.PRESET_CENTER, -p_size / 2.0, p_size)
	add_child(panel)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 12)
	panel.add_child(body)
	var head := HBoxContainer.new()
	head.name = "Head"
	body.add_child(head)
	title_label = Label.new()
	title_label.text = p_title
	title_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_label.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	title_label.add_theme_color_override("font_color", UiTheme.INK if style == "parchment" else UiTheme.ACCENT)
	head.add_child(title_label)
	_close_button = Button.new()
	_close_button.name = "Close"
	_close_button.icon = UiTheme.icon("widgets", 7, 2)
	_close_button.theme_type_variation = "IconButton"
	_close_button.tooltip_text = "Zavřít (Esc)" if Loc.language == "cs" else "Close (Esc)"
	_close_button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_close_button.visible = dismissible
	_close_button.pressed.connect(close)
	_close_button.focus_mode = Control.FOCUS_NONE
	head.add_child(_close_button)
	# tenká zlatá linka pod titulkem místo těžkých rámů kolem každé části (styl titulku – nemění pořadí dětí okna)
	var rule := StyleBoxFlat.new()
	rule.bg_color = Color(0, 0, 0, 0)
	rule.border_color = Color(UiTheme.ACCENT, 0.35) if style != "parchment" else Color(UiTheme.INK, 0.25)
	rule.border_width_bottom = 2
	rule.content_margin_bottom = 6
	title_label.add_theme_stylebox_override("normal", rule)


func _ready() -> void:
	theme = UiTheme.get_theme()
	if panel:
		resized.connect(_fit_window)
		_fit_window()


## Lišta oddílů nahradí titulek: název otevřeného oddílu je v ní zvýrazněný.
func show_sections(bar: SectionBar) -> void:
	sections = bar
	title_label.hide()
	body.get_node("Head").add_child(bar)
	body.get_node("Head").move_child(bar, 0)


func _fit_window() -> void:
	fit_panel(win_size)


## Okno doprostřed obrazovky, nejvýš win_size.
func fit_panel(smallest: Vector2) -> void:
	fit_control(panel, get_viewport_rect().size, smallest, win_size)


## Na větší ploše dostane víc místa obsah. Celé rozhraní zvětšuje jedině Settings.fit_interface (D-267), jinak by se
## okna při ručně zvolené malé velikosti zvětšila podruhé. Když se nevejde ani nejmenší použitelná velikost, prvek se zmenší.
static func fit_control(control: Control, view: Vector2, smallest: Vector2, largest: Vector2) -> void:
	var usable := (view - Vector2(32, 32)).max(Vector2.ONE)
	var factor := minf(1.0, minf(usable.x / smallest.x, usable.y / smallest.y))
	var target := (usable / factor).min(largest)
	control.pivot_offset = target * 0.5
	control.scale = Vector2.ONE * factor
	Hud.place(control, Control.PRESET_CENTER, -target * 0.5, target)


func ink() -> Color:
	return UiTheme.INK if style == "parchment" else UiTheme.TEXT


func label(text: String, size := 22) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", ink())
	l.add_theme_font_size_override("font_size", size)
	return l


func open() -> void:
	if is_instance_valid(page_host):
		page_host.open_page(self)
		return
	# Psaní nesmí končit v kódu, který tohle okno zakrylo.
	if not visible:
		_focus_below = get_viewport().gui_get_focus_owner()
		if _focus_below:
			_focus_below.release_focus()
	visible = true
	move_to_front()      # okno otevřené z jiného patří před něj a první dostává klávesy
	if pauses:
		get_tree().paused = true
	Audio.play_sfx("page_open", -9.0)   # D-195: šustnutí stránky
	_on_open()


func _on_open() -> void:
	pass


func close() -> void:
	if is_instance_valid(page_host):
		page_host.close()
		return
	if not visible:
		return
	visible = false
	if pauses:
		resume(get_tree())
	if is_instance_valid(_focus_below) and _focus_below.is_visible_in_tree():
		_focus_below.grab_focus()
	_focus_below = null
	Audio.play_sfx("page_close", -11.0)
	closed.emit()


## Je přes prvek otevřené jiné okno? Zakryté okno nesmí reagovat na své zkratky.
static func covered(control: Control) -> bool:
	var game := control.get_tree().get_first_node_in_group("game_root")
	if game == null:
		return false
	for w in game.windows:
		if is_instance_valid(w) and w.visible and w.get_parent() == control.get_parent() and w.get_index() > control.get_index():
			return true
	return false


## Po zavření okna hra běží dál, jen když pod ním není otevřené jiné, které ji zastavilo (úkol pod kodexem).
static func resume(tree: SceneTree) -> void:
	var game := tree.get_first_node_in_group("game_root")
	var below: Array = [] if game == null else game.windows.filter(func(w) -> bool: return w.pauses)
	if game:
		below += [game.spell_editor, game.dialog]
	tree.paused = below.any(func(w: Control) -> bool: return is_instance_valid(w) and w.is_visible_in_tree())


func _input(event: InputEvent) -> void:
	if not visible or covered(self):
		return
	if sections and visible and sections.handle_key(event):
		get_viewport().set_input_as_handled()
		return
	if dismissible and not _embedded and visible and (event.is_action_pressed("pause") or (event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE)):
		close()
		get_viewport().set_input_as_handled()
