class_name GuideBook
extends GameWindow
## Samostatná příručka. Každá záložka má vlastní posuvný obsah.

const CONTENT := "res://data/guidebook.json"
const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
var _tabs: VBoxContainer     ## D-194: obsah vlevo (dřív dvě řady záložek nahoře)
var _search: LineEdit
var _scroll: ScrollContainer
var _page: VBoxContainer
var _buttons: Array[Button] = []
var _chapters: Array = []
var _selected := 0


func _init() -> void:
	super("Příručka mága" if Loc.language == "cs" else "Mage's Guide", "book", Vector2(1240, 680))
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 14)
	body.add_child(split)
	var side := VBoxContainer.new()
	side.custom_minimum_size.x = 250
	side.add_theme_constant_override("separation", 6)
	split.add_child(side)
	_search = LineEdit.new()
	_search.name = "Search"
	_search.placeholder_text = "hledat v příručce…" if Loc.language == "cs" else "search the guide…"
	_search.clear_button_enabled = true
	_search.add_theme_font_size_override("font_size", 20)
	_search.text_changed.connect(_on_search)
	side.add_child(_search)
	var toc := ScrollContainer.new()
	toc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	toc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	side.add_child(toc)
	_tabs = VBoxContainer.new()
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tabs.add_theme_constant_override("separation", 0)
	toc.add_child(_tabs)
	var paper := PanelContainer.new()
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	paper.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var paper_style := UiTheme.panel_style(Color("#f7e7c6"), Color("#ba895d"), 4)
	paper_style.set_content_margin_all(18)
	paper.add_theme_stylebox_override("panel", paper_style)
	split.add_child(paper)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_scroll.focus_mode = Control.FOCUS_ALL
	paper.add_child(_scroll)
	_page = VBoxContainer.new()
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_theme_constant_override("separation", 16)
	_scroll.add_child(_page)


func _ready() -> void:
	super()
	resized.connect(_fit_window)
	_fit_window()


func _fit_window() -> void:
	var available := (get_viewport_rect().size - Vector2(30, 30)).max(Vector2.ONE)
	var factor := clampf(minf(available.x / 680.0, available.y / 500.0), 0.45, 1.65)
	var target := (available / factor).min(win_size)
	panel.scale = Vector2.ONE * factor
	panel.pivot_offset = target / 2.0
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _on_open() -> void:
	if _chapters.is_empty():
		var path := "res://data/guidebook_python.json" if GameState.coding_language == "python" else CONTENT
		_chapters = JSON.parse_string(FileAccess.get_file_as_string(path))
		if GameState.coding_language == "python":
			_chapters.push_front(_python_chapter())
		var group := ButtonGroup.new()
		for i in _chapters.size():
			var button := Button.new()
			button.text = Loc.pick(_chapters[i], "title")
			button.add_theme_font_size_override("font_size", 22)
			UiTheme.style_row(button, false)
			button.toggle_mode = true
			button.button_group = group
			button.pressed.connect(show_chapter.bind(i))
			_tabs.add_child(button)
			_buttons.append(button)
		show_chapter(_selected)
	_buttons[_selected].grab_focus()


func show_chapter(index: int) -> void:
	_selected = index
	_buttons[index].set_pressed_no_signal(true)
	_render_sections(_chapters[index].sections)


## D-194: hledání napříč všemi kapitolami – ukáže odpovídající oddíly s názvem kapitoly.
func _on_search(query: String) -> void:
	var q := query.strip_edges().to_lower()
	if q.is_empty():
		show_chapter(_selected)
		return
	var found: Array = []
	for chapter: Dictionary in _chapters:
		for section: Dictionary in chapter.sections:
			var hay := (Loc.pick(section, "heading") + " " + Loc.pick(section, "text") + " " + str(section.get("code", ""))).to_lower()
			if hay.contains(q):
				var copy := section.duplicate()
				copy["heading_cs"] = Loc.pick(chapter, "title") + " › " + Loc.pick(section, "heading")
				copy["heading_en"] = copy["heading_cs"]
				found.append(copy)
	_render_sections(found)
	if found.is_empty():
		_add_text(_page, "Nic nenalezeno." if Loc.language == "cs" else "Nothing found.", 23, UiTheme.INK)


func search(query: String) -> int:
	_search.text = query
	_on_search(query)
	return _page.get_child_count()


func _render_sections(sections: Array) -> void:
	for child in _page.get_children():
		child.free()
	for section: Dictionary in sections:
		var column := _page
		var slot: String = section.get("slot", "")
		if not slot.is_empty():
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 16)
			_page.add_child(row)
			var illustration := TextureRect.new()
			illustration.texture = GearAppearance.icon(slot, 3)
			illustration.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			illustration.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			illustration.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			illustration.custom_minimum_size = Vector2(80, 80)
			illustration.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			row.add_child(illustration)
			column = VBoxContainer.new()
			column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(column)
		_add_text(column, Loc.pick(section, "heading"), 28, Color("#6c2430"))
		_add_text(column, Loc.pick(section, "text"), 23, UiTheme.INK)
		var example: String = section.get("code", "")
		if not slot.is_empty():
			var template: Dictionary = ItemData.templates().slots[slot]
			if GameState.coding_language == "python":
				if ItemData.PYTHON_HOOKS.has(slot) and example.is_empty():
					example = str(ItemData.PYTHON_HOOKS[slot][0])
			else:
				example = str(template.sample if slot == "armor" else template.signature)
		if not example.is_empty():
			_add_text(column, example, 21, Color("#314c38"))
	_scroll.scroll_vertical = 0


func _python_chapter() -> Dictionary:
	return {"title_cs": "Python", "title_en": "Python", "sections": [
		{"heading_cs": "Funkce a odsazení", "heading_en": "Functions and indentation",
			"text_cs": "Po hlavičce def následuje dvojtečka. Odsazené řádky tvoří tělo funkce. Název proměnné typ nepředepisuje.",
			"text_en": "A def header ends with a colon. Indented lines are the function body. Assign a value without declaring a variable type.",
			"code": GameState.PYTHON_STARTER},
		{"heading_cs": "Dělení a cykly", "heading_en": "Division and loops",
			"text_cs": "Operátor / dává desetinný výsledek, // zaokrouhluje dolů. range(stop) končí před hodnotou stop.",
			"text_en": "/ gives a floating-point result. // rounds down. range(stop) stops before the stop value.",
			"code": "def total(n):\n    result = 0\n    for value in range(1, n + 1):\n        result += value\n    return result"},
		{"heading_cs": "Psaní kódu ve hře", "heading_en": "Writing code in the game",
			"text_cs": "Herní Python podporuje výrazy, funkce, kolekce a výjimky použité v kampani. V konzoli si vyzkoušej input() a print(). Kouzla používají herní API.",
			"text_en": "In-game Python supports the expressions, functions, collections and exceptions used in the campaign. Try input() and print() in the console. Spells use the game API."},
	]}


func _add_text(parent: VBoxContainer, text: String, font_size: int, color: Color) -> void:
	var line := label(text, font_size)
	line.add_theme_color_override("font_color", color)
	parent.add_child(line)


func _input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("guide_book") and not event.is_echo():
		close()
		get_viewport().set_input_as_handled()
		return
	super(event)
