class_name GuideBook
extends GameWindow
## Samostatná příručka se seznamem kapitol a hledáním napříč obsahem.

const CONTENT := "res://data/guidebook.json"
const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const READING_WIDTH := 880
var _tabs: VBoxContainer
var _search: LineEdit
var _result_count: Label
var _scroll: ScrollContainer
var _margin: MarginContainer
var _page: VBoxContainer
var _buttons: Array[Button] = []
var _chapters: Array = []
var _selected := 0


func _init() -> void:
	super("Příručka mága" if Loc.language == "cs" else "Mage's Guide", "book", MAIN_SIZE)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	body.add_child(split)
	var side := VBoxContainer.new()
	side.custom_minimum_size.x = 254
	side.add_theme_constant_override("separation", 6)
	split.add_child(side)
	_search = LineEdit.new()
	_search.name = "Search"
	_search.placeholder_text = "Hledat…" if Loc.language == "cs" else "Search…"
	_search.clear_button_enabled = true
	_search.text_changed.connect(_on_search)
	side.add_child(_search)
	_result_count = label("")
	_result_count.add_theme_color_override("font_color", UiTheme.ACCENT)
	_result_count.hide()
	side.add_child(_result_count)
	var toc := ScrollContainer.new()
	toc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	toc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	side.add_child(toc)
	_tabs = VBoxContainer.new()
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tabs.add_theme_constant_override("separation", 2)
	toc.add_child(_tabs)
	var paper := PanelContainer.new()
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	paper.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	paper.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	split.add_child(paper)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_scroll.focus_mode = Control.FOCUS_ALL
	_scroll.resized.connect(_fit_reading_column)
	paper.add_child(_scroll)
	_margin = MarginContainer.new()
	_margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_margin)
	_page = VBoxContainer.new()
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_theme_constant_override("separation", 12)
	_margin.add_child(_page)


func _fit_window() -> void:
	fit_panel(Vector2(640, 500))


func _fit_reading_column() -> void:
	var padding := maxi(0, floori((_scroll.size.x - READING_WIDTH) / 2.0))
	_margin.add_theme_constant_override("margin_left", padding)
	_margin.add_theme_constant_override("margin_right", padding)


func _on_open() -> void:
	if _chapters.is_empty():
		var language := CodeLanguage.current()
		_chapters = JSON.parse_string(FileAccess.get_file_as_string(CONTENT)) if language.is_cpp() else language.data("guidebook").duplicate()
		if language.id == "python":
			_chapters.push_front(_python_chapter())
		var elements := _chapters.find_custom(func(chapter): return chapter.title_en == "Elements")
		_chapters.insert(elements + 1, _mixing_chapter(_chapters[elements]))
		var group := ButtonGroup.new()
		for i in _chapters.size():
			var button := UiTheme.make_menu_item(Button.new())
			var heading := label(Loc.pick(_chapters[i], "title"))
			heading.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.accessibility_name = heading.text
			button.tooltip_text = heading.text
			button.toggle_mode = true
			button.button_group = group
			button.pressed.connect(show_chapter.bind(i))
			_tabs.add_child(button)
			button.add_child(heading)
			heading.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			heading.offset_left = 18
			heading.offset_right = -14
			heading.offset_top = 6
			heading.offset_bottom = -6
			button.custom_minimum_size.y = 42
			heading.minimum_size_changed.connect(func():
				button.custom_minimum_size.y = heading.get_combined_minimum_size().y + 12)
			_buttons.append(button)
		show_chapter(_selected)
	_buttons[_selected].grab_focus()


## Otevře příručku rovnou na kapitole, třeba ze stromu dovedností.
func open_at(title_en: String) -> void:
	open()
	var index := _chapters.find_custom(func(chapter): return chapter.title_en == title_en)
	show_chapter(index)
	if index >= 0:
		_buttons[index].grab_focus()


func show_chapter(index: int) -> void:
	if index < 0 or index >= _chapters.size():
		return
	_selected = index
	_search.text = ""
	_result_count.hide()
	for i in _buttons.size():
		_buttons[i].set_pressed_no_signal(i == index)
		_buttons[i].get_child(0).add_theme_color_override("font_color", UiTheme.ACCENT if i == index else UiTheme.TEXT)
	_render_sections(_chapters[index].sections)


## D-194: hledání napříč všemi kapitolami – ukáže odpovídající oddíly s názvem kapitoly.
func _on_search(query: String) -> int:
	var q := query.strip_edges().to_lower()
	if q.is_empty():
		show_chapter(_selected)
		return 0
	for button in _buttons:
		button.set_pressed_no_signal(false)
		button.get_child(0).add_theme_color_override("font_color", UiTheme.TEXT)
	var found: Array = []
	for chapter: Dictionary in _chapters:
		for section: Dictionary in chapter.sections:
			var hay := (Loc.pick(section, "heading") + " " + Loc.pick(section, "text") + " " + str(section.get("code", ""))).to_lower()
			if hay.contains(q):
				var copy := section.duplicate()
				copy["heading_cs"] = Loc.pick(chapter, "title") + " > " + Loc.pick(section, "heading")
				copy["heading_en"] = copy["heading_cs"]
				found.append(copy)
	_render_sections(found)
	_result_count.text = ("Nalezené oddíly: %d" if Loc.language == "cs" else "Matching sections: %d") % found.size()
	_result_count.show()
	if found.is_empty():
		_add_text(_page, "Nic nenalezeno." if Loc.language == "cs" else "Nothing found.", UiTheme.FONT_SIZE, UiTheme.INK)
	return found.size()


func search(query: String) -> int:
	_search.text = query
	return _on_search(query)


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
		if section.has("clip"):
			var flow := HFlowContainer.new()       # v úzkém okně text přejde pod video
			flow.add_theme_constant_override("h_separation", 18)
			flow.add_theme_constant_override("v_separation", 8)
			_page.add_child(flow)
			flow.add_child(ClipPlayer.make("reactions", section.clip, 384))
			column = VBoxContainer.new()
			column.custom_minimum_size.x = 300
			column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			flow.add_child(column)
		_add_text(column, Loc.pick(section, "heading"), UiTheme.TITLE_SIZE, Color("#6c2430"))
		if section.has("pair"):
			column.add_child(_pair_row(section.pair))
		_add_text(column, Loc.pick(section, "text"), UiTheme.FONT_SIZE, UiTheme.INK)
		var example: String = section.get("code", "")
		if not slot.is_empty():
			var template: Dictionary = ItemData.templates().slots[slot]
			var hook := CodeLanguage.current().hook(slot)
			if not CodeLanguage.current().is_cpp():
				if example.is_empty():
					example = str(hook.get("signature", ""))
			else:
				example = str(template.sample if slot == "armor" else template.signature)
		if not example.is_empty():
			_add_text(column, example, UiTheme.FONT_SIZE, Color("#314c38"))
		if section.has("gallery"):
			var gallery := HFlowContainer.new()
			gallery.add_theme_constant_override("h_separation", 14)
			gallery.add_theme_constant_override("v_separation", 12)
			_page.add_child(gallery)
			for element: int in section.gallery:
				var cell := VBoxContainer.new()
				cell.custom_minimum_size.x = 224
				gallery.add_child(cell)
				cell.add_child(ClipPlayer.make("elements", Skills.element_id(element), 224))
				_add_text(cell, Skills.element_name(element), UiTheme.FONT_SIZE, UiTheme.INK)
	_scroll.scroll_vertical = 0


## Ikona a název prvního elementu + ikona a název druhého.
func _pair_row(pair: Array) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	for i in pair.size():
		var element := Skills.element_index(pair[i])
		if i > 0:
			row.add_child(_ink_word("+"))
		var cut := AtlasTexture.new()
		cut.atlas = UiTheme.ui_texture("element_icons", 2)
		cut.region = Rect2(Hud.ELEMENT_ICON[element] * 32, 0, 32, 32)
		var icon := TextureRect.new()
		icon.texture = cut
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		row.add_child(icon)
		row.add_child(_ink_word(Skills.element_name(element)))
	return row


func _ink_word(text: String) -> Label:
	var word := label(text)
	word.autowrap_mode = TextServer.AUTOWRAP_OFF
	word.add_theme_color_override("font_color", UiTheme.INK)
	return word


## Kapitola se skládá z dat reakcí, takže platí pro všechny jazyky a nová reakce v ní nechybí.
## Příklad kódu si bere z oddílu Mixing elements v daném jazyce a mění v něm Led a Oheň za svou dvojici.
func _mixing_chapter(elements: Dictionary) -> Dictionary:
	var sample := ""
	for section: Dictionary in elements.sections:
		if section.heading_en == "Mixing elements":
			sample = str(section.get("code", "")).strip_edges()
	var sections: Array = [
		{"heading_cs": "Jak míchat kouzla", "heading_en": "How to mix spells",
			"text_cs": "1. Zasáhni nepřítele jedním elementem. Na %d sekundy zůstane označený.\n2. Než značka zmizí, zasáhni ho jiným elementem. Vznikne reakce a rána je silnější.\n\nNejjednodušší je napsat do jednoho kouzla dvě střely za sebou. Nebo si dej každý element do jiného slotu a sešli je rychle po sobě. Musíš umět oba elementy: Oheň a Led máš od začátku, další odemkneš ve Stromu dovedností (%s). Uzly Alchymie reakce zesilují." % [int(Skills.MARK_SECONDS), Controls.key_caption("skills")],
			"text_en": "1. Hit an enemy with one element. It stays marked for %d seconds.\n2. Before the mark fades, hit it with a different element. A reaction happens and the hit is stronger.\n\nThe easiest way is two shots in one spell. Or put each element in a different slot and cast them quickly one after the other. You need to know both elements: you start with Fire and Ice and unlock more in the Skill tree (%s). Alchemy nodes make reactions stronger." % [int(Skills.MARK_SECONDS), Controls.key_caption("skills")]},
	]
	for reaction: Dictionary in Skills.reaction_list():
		var section := {"clip": reaction.id, "pair": reaction.pair, "code": _mixed_code(sample, reaction.pair)}
		for lang in ["cs", "en"]:
			var times := str(reaction.mult)
			section["heading_" + lang] = reaction.name[lang]
			section["text_" + lang] = ("%s\nPoškození druhého zásahu: ×%s\nKdy se hodí: %s" if lang == "cs" else "%s\nSecond hit damage: ×%s\nWhen to use it: %s") % [
				reaction.desc[lang], times.replace(".", ",") if lang == "cs" else times, reaction.use[lang]]
		sections.append(section)
	sections.append({"heading_cs": "Kouzla monster", "heading_en": "Monster spells",
		"text_cs": "Monstra, která střílí, nechávají na zemi stopu svého elementu. Oheň zapálí zem, led zpomalí, vítr tě odhodí. Některá umí i míchat, poznáš je podle dvou barevných kuliček kolem střely. Stopa začne zraňovat až po půl vteřině, takže z ní stihneš uskočit nebo vyskočit.",
		"text_en": "Monsters that shoot leave a trace of their element on the ground. Fire burns, ice slows, wind throws you away. Some can mix too: look for two coloured orbs circling the shot. A trace starts hurting only after half a second, so you can dodge or jump out.",
		"gallery": range(Skills.element_ids.size())})
	return {"title_cs": "Míchání kouzel", "title_en": "Mixing spells", "sections": sections}


## Led = první element dvojice, Oheň = druhý; zachová zápis Ice / ICE / ice podle jazyka.
func _mixed_code(sample: String, pair: Array) -> String:
	var code := sample
	var forms := func(word: String) -> Array: return [word.capitalize(), word.to_upper(), word]
	for i in 2:
		for k in 3:
			code = code.replace(forms.call(["ice", "fire"][i])[k], "<%d%d>" % [i, k])
	for i in 2:
		for k in 3:
			code = code.replace("<%d%d>" % [i, k], forms.call(pair[i])[k])
	return code


func _python_chapter() -> Dictionary:
	return {"title_cs": "Python", "title_en": "Python", "sections": [
		{"heading_cs": "Funkce a odsazení", "heading_en": "Functions and indentation",
			"text_cs": "Po hlavičce def následuje dvojtečka. Odsazené řádky tvoří tělo funkce. Název proměnné typ nepředepisuje.",
			"text_en": "A def header ends with a colon. Indented lines are the function body. Assign a value without declaring a variable type.",
			"code": CodeLanguage.of("python").starter},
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
	var writing := get_viewport().gui_get_focus_owner() is LineEdit
	if visible and not writing and event.is_action_pressed("guide_book") and not event.is_echo():
		close()
		get_viewport().set_input_as_handled()
		return
	super(event)
