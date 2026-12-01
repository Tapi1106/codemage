class_name GameWindow
extends Control
## Základ herních oken (pergamen / kniha / dřevo): ztmavení pozadí, titulek, tělo, zavírání Esc.
## Okno pozastaví hru (kromě hackování) a vrací fokus po zavření.

signal closed

var body: VBoxContainer
var title_label: Label
var panel: PanelContainer
var style := "parchment"
var pauses := true
var dismissible := true:
	set(value):
		dismissible = value
		if _close_button:
			_close_button.visible = value
var _close_button: Button
var page_host: Control
var _embedded := false
var win_size := Vector2(1200, 760)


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
	var sb: StyleBox = UiTheme.parchment_style() if style == "parchment" else (UiTheme.book_style() if style == "book" else UiTheme.wood_style())
	panel.add_theme_stylebox_override("panel", sb)
	Hud.place(panel, Control.PRESET_CENTER, -p_size / 2.0, p_size)
	add_child(panel)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 10)
	panel.add_child(body)
	var head := HBoxContainer.new()
	body.add_child(head)
	title_label = Label.new()
	title_label.text = p_title
	title_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_label.add_theme_font_size_override("font_size", 33)
	title_label.add_theme_color_override("font_color", UiTheme.INK if style == "parchment" else UiTheme.ACCENT)
	head.add_child(title_label)
	_close_button = Button.new()
	_close_button.text = "×"
	_close_button.visible = dismissible
	_close_button.pressed.connect(close)
	head.add_child(_close_button)


func _ready() -> void:
	theme = UiTheme.get_theme()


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
	visible = true
	if pauses:
		get_tree().paused = true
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
		get_tree().paused = false
	closed.emit()


func _input(event: InputEvent) -> void:
	if dismissible and not _embedded and visible and (event.is_action_pressed("pause") or (event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE)):
		close()
		get_viewport().set_input_as_handled()
