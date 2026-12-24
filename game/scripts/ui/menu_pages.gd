class_name MenuPages
extends HBoxContainer
## Nabídka vlevo a otevřený oddíl vpravo (hlavní menu a pauza, D-266).
## Na úzké obrazovce je vidět buď nabídka, nebo oddíl s tlačítkem Zpět.

signal page_changed(id: String)

var current := ""             ## otevřený oddíl, "" = žádný
var compact := false:
	set(value):
		compact = value
		_layout()
var nav: VBoxContainer
var frame: PanelContainer     ## podklad oddílu
var _title: Label
var _back: Button
var _close: Button
var _host: VBoxContainer
var _closable := false        ## široké rozvržení má u oddílu křížek (hlavní menu)
var _item_size := UiTheme.FONT_SIZE
var _pages: Dictionary = {}   ## id → prvek v _host (stránka nebo její posuvník)
var _items: Dictionary = {}   ## id → tlačítko nabídky


func _init(nav_width: float, frame_style: StyleBox, closable := false, item_size := UiTheme.FONT_SIZE) -> void:
	_closable = closable
	_item_size = item_size
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 24)
	nav = VBoxContainer.new()
	nav.name = "Nav"
	nav.custom_minimum_size.x = nav_width
	nav.add_theme_constant_override("separation", 4)
	add_child(nav)
	frame = PanelContainer.new()
	frame.name = "Page"
	frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	frame.add_theme_stylebox_override("panel", frame_style)
	add_child(frame)
	_host = VBoxContainer.new()
	_host.add_theme_constant_override("separation", 12)
	frame.add_child(_host)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	_host.add_child(head)
	_back = Button.new()
	_back.name = "Back"
	_back.text = "Zpět" if Loc.language == "cs" else "Back"
	_back.pressed.connect(close)
	head.add_child(_back)
	_title = Label.new()
	_title.name = "Title"
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title.clip_text = true
	_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_title.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	_title.add_theme_color_override("font_color", UiTheme.ACCENT)
	head.add_child(_title)
	_close = Button.new()
	_close.name = "ClosePage"
	_close.theme_type_variation = "IconButton"
	_close.icon = UiTheme.icon("widgets", 7, 2)
	_close.tooltip_text = "Zavřít (Esc)" if Loc.language == "cs" else "Close (Esc)"
	_close.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_close.pressed.connect(close)
	head.add_child(_close)
	_layout()


## Položka, která rovnou něco udělá.
func add_action(id: String, text: String, action: Callable, icon := "") -> Button:
	var b := UiTheme.make_menu_item(Button.new())
	b.name = id
	b.text = text
	if _item_size != UiTheme.FONT_SIZE:
		b.add_theme_font_size_override("font_size", _item_size)
	if not icon.is_empty():
		b.icon = UiTheme.section_icon(icon)
	b.pressed.connect(action)
	nav.add_child(b)
	_items[id] = b
	return b


## Položka, která otevře oddíl. scrolls = stránka je dlouhá a posouvá se celá.
func add_page(id: String, text: String, page: Control, icon := "", scrolls := false) -> Button:
	var b := add_action(id, text, func(): toggle(id), icon)
	b.toggle_mode = true
	set_page(id, page, scrolls)
	return b


func set_page(id: String, page: Control, scrolls := false) -> void:
	if _pages.has(id):
		_pages[id].queue_free()
	page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	page.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var holder := page
	if scrolls:
		var scroll := ScrollContainer.new()
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
		scroll.follow_focus = true
		scroll.add_child(page)
		holder = scroll
	holder.visible = id == current
	_pages[id] = holder
	_host.add_child(holder)


func is_open(id: String) -> bool:
	return current == id


## Hlavní menu: druhé kliknutí oddíl zavře. Pauza má vždy nějaký otevřený, proto tam zavírá jen na úzké obrazovce.
func toggle(id: String) -> void:
	open("" if current == id and (_closable or compact) else id)


func close() -> void:
	open("")


func open(id: String) -> void:
	var before := current
	current = id
	for key: String in _pages:
		_pages[key].visible = key == id
		(_items[key] as Button).set_pressed_no_signal(key == id)
	if _items.has(id):
		_title.text = (_items[id] as Button).text
		if _pages[id] is ScrollContainer:
			_pages[id].scroll_vertical = 0
	_layout()
	if id.is_empty() and _items.has(before) and is_visible_in_tree():
		(_items[before] as Button).grab_focus()
	page_changed.emit(id)


func scroll_of(id: String) -> ScrollContainer:
	return _pages[id] as ScrollContainer


func _layout() -> void:
	if not _back:
		return
	var opened := not current.is_empty()
	frame.visible = opened
	nav.visible = not (compact and opened)
	nav.size_flags_horizontal = Control.SIZE_EXPAND_FILL if compact else Control.SIZE_FILL
	_back.visible = compact
	_close.visible = _closable and not compact
