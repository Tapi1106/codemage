class_name UiTheme
extends RefCounted
## Středověké UI (D-022): pergamen, dřevo, železné kování, kožená kniha kouzel, vlastní pixelový font.
## 9-slice textury z tools/art/ui.py se zvětšují 3× (ostré pixely).

const BG := Color("#0d0b14")
const PANEL := Color("#1f1a2e")
const BORDER := Color("#5d5778")
const TEXT := Color("#fff0c8")
const INK := Color("#3d2321")         ## text na pergamenu
const DIM := Color("#c2b89a")
const ACCENT := Color("#e8b23a")
const OK := Color("#9bd45c")
const WARN := Color("#f7a33b")
const ERROR := Color("#f06e3c")
const HACK := Color("#a95bd1")
const HP := Color("#c2353f")
const MANA := Color("#3a8fd6")
const FIELD := Color("#120f1a")       ## pole k psaní a posuvníky
const LINE := Color("#57412f")        ## tenké linky a rámečky polí
const PIXEL_SCALE := 3
const FONT_SIZE := 22                 ## 2× nativní velikost fontu (11 px)
## Pixelové písmo se zvětšuje jen celočíselně (11, 22, 33, 44, 66 px). Nic menšího než 22 px se v oknech nepoužívá,
## důležitost textu odlišuje barva (D-266).
const TITLE_SIZE := 33
const CODE_FONT_SIZE := 22

static var _theme: Theme
static var _textures: Dictionary = {}
static var _contrast_textures: Dictionary = {}
static var _style_sources: Array[Array] = []
static var _contrast_active := false


static func font() -> Font:
	if Settings.readable_font:
		return load("res://assets/fonts/AtkinsonHyperlegibleMono.ttf")
	var path := "res://assets/fonts/codemage_pixel.fnt"
	if ResourceLoader.exists(path):
		var f: FontFile = load(path)
		f.fixed_size = 11
		f.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_INTEGER_ONLY
		return f
	return ThemeDB.fallback_font


## Textura z assets/ui zvětšená nearest (pixel art).
static func ui_texture(texture_name: String, scale := PIXEL_SCALE) -> Texture2D:
	var key := "%s@%d" % [texture_name, scale]
	if _textures.has(key):
		return _textures[key]
	var img: Image = (load("res://assets/ui/%s.png" % texture_name) as Texture2D).get_image()
	img.resize(img.get_width() * scale, img.get_height() * scale, Image.INTERPOLATE_NEAREST)
	var tex := ImageTexture.create_from_image(img)
	_textures[key] = tex
	return tex


static func nine(texture_name: String, content := 14, margin := 12) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	var original := ui_texture(texture_name)
	s.texture = _contrast_texture(texture_name, original) if Settings.high_contrast else original
	if _style_sources.size() % 128 == 127:
		_style_sources = _style_sources.filter(func(source): return source[0].get_ref() != null)
	_style_sources.append([weakref(s), texture_name, original])
	var m := margin * PIXEL_SCALE
	s.texture_margin_left = m
	s.texture_margin_top = m
	s.texture_margin_right = m
	s.texture_margin_bottom = m
	s.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.set_content_margin_all(content)
	return s


static func _contrast_texture(key: String, original: Texture2D) -> Texture2D:
	if not _contrast_textures.has(key):
		var paper := key == "parchment"
		var fill := Color("#fff7df") if paper else Color("#111111")
		if key == "button_hover" or key == "button_pressed":
			fill = Color("#383838")
		if key.begins_with("button_primary"):
			fill = Color("#ffd23f") if key == "button_primary" else Color("#ffe89a")   # tmavý text hlavní akce
		if key == "button_disabled":
			fill = Color("#252525")
		var image := Image.create(original.get_width(), original.get_height(), false, Image.FORMAT_RGBA8)
		image.fill(Color("#332416") if paper else Color("#ececec"))
		image.fill_rect(Rect2i(3, 3, image.get_width() - 6, image.get_height() - 6), fill)
		_contrast_textures[key] = ImageTexture.create_from_image(image)
	return _contrast_textures[key]


static func refresh_appearance() -> void:
	if _theme:
		var family := font()
		_theme.default_font = family
		_theme.set_font("font", "CodeEdit", family)
		_theme.set_font("normal_font", "RichTextLabel", family)
		_theme.set_font_size("font_size", "CodeEdit", Settings.editor_font_size)
		var contrast := Settings.high_contrast
		_theme.set_color("font_color", "CodeEdit", Color.WHITE if contrast else Color("#efe7f5"))   # D-187 světlejší text, vysoký kontrast = bílá
		_theme.set_color("line_number_color", "CodeEdit", Color("#bcbcbc") if contrast else Color("#6a5f78"))
		_theme.set_color("selection_color", "CodeEdit", Color("#274673") if contrast else Color("#4a3a5a"))
		if _contrast_active != contrast:
			var page := _theme.get_stylebox("normal", "CodeEdit") as StyleBoxFlat
			page.bg_color = Color.BLACK if contrast else Color("#14111c")
			page.border_color = Color.WHITE if contrast else Color("#2a2233")
	var live_styles: Array[Array] = []
	for source in _style_sources:
		var box := (source[0] as WeakRef).get_ref() as StyleBoxTexture
		if box:
			live_styles.append(source)
			if _contrast_active != Settings.high_contrast:
				box.texture = _contrast_texture(source[1], source[2]) if Settings.high_contrast else source[2]
	_style_sources = live_styles
	_contrast_active = Settings.high_contrast


static func parchment_style() -> StyleBoxTexture:
	return nine("parchment", 22)


static func book_style() -> StyleBoxTexture:
	return nine("book", 26)


static func iron_style() -> StyleBoxTexture:
	return nine("iron_frame", 12, 6)


## D-193: štíhlý středověký rám oken (tenké kování, tmavá plocha) – společný styl všech oken.
static func frame_style() -> StyleBoxTexture:
	return nine("frame", 20, 6)


## Ikona 16×16 z řady (assets/ui/widgets.png, section_icons.png) zvětšená na ostré pixely.
static func icon(sheet: String, index: int, scale := 1) -> AtlasTexture:
	var part := AtlasTexture.new()
	part.atlas = ui_texture(sheet, scale)
	part.region = Rect2(index * 16 * scale, 0, 16 * scale, 16 * scale)
	return part


## Pořadí ikon oddílů v section_icons.png (tools/art/ui.py).
const SECTIONS := ["journal", "character", "skills", "knowledge", "map", "guide", "grimoire", "save", "settings", "keys",
	"resume", "quit"]


static func section_icon(section: String, scale := 2) -> AtlasTexture:
	return icon("section_icons", SECTIONS.find(section), scale)


## Hlavní akce okna (jedna na obrazovku): zlaté tlačítko.
static func make_primary(b: Button) -> Button:
	b.theme_type_variation = "PrimaryButton"
	return b


## Položka svislé nabídky (hlavní menu, pauza, seznam kapitol): bez rámečku, vybraná má zlatý proužek vlevo.
static func make_menu_item(b: Button) -> Button:
	b.theme_type_variation = "MenuItem"
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	return b


## D-193: řádek seznamu (deník, kodex…) – bez rámu, jen jemná linka a zvýraznění pod myší.
static func style_row(b: Button, on_paper := true) -> void:
	var ink := INK if on_paper else TEXT
	var line := Color(INK, 0.18) if on_paper else Color(ACCENT, 0.18)
	for state in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0, 0, 0, 0)
		if state in ["hover", "hover_pressed"]:
			sb.bg_color = Color(ACCENT, 0.18) if not on_paper else Color("#7a1f2b", 0.10)
		if state == "pressed":
			sb.bg_color = Color(ACCENT, 0.28) if not on_paper else Color("#7a1f2b", 0.16)
		sb.border_color = line if state != "focus" else ACCENT
		sb.border_width_bottom = 1
		if state == "focus":
			sb.set_border_width_all(2)
			sb.bg_color = Color(0, 0, 0, 0)
		sb.content_margin_left = 10
		sb.content_margin_right = 10
		sb.content_margin_top = 6
		sb.content_margin_bottom = 6
		sb.anti_aliasing = false
		b.add_theme_stylebox_override(state, sb)
	b.add_theme_color_override("font_color", ink)
	b.add_theme_color_override("font_hover_color", Color("#7a1f2b") if on_paper else ACCENT)
	b.add_theme_color_override("font_pressed_color", Color("#7a1f2b") if on_paper else ACCENT)
	b.add_theme_color_override("font_focus_color", ink)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT


## Plochý tmavý podklad sekce uvnitř okna (minimalistické oddělení bez dalších rámů).
static func section_style() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.04, 0.03, 0.06, 0.45)
	s.border_color = Color("#3b2e3a")
	s.set_border_width_all(1)
	s.set_content_margin_all(10)
	s.anti_aliasing = false
	return s


static func wood_style() -> StyleBoxTexture:
	return nine("wood_panel", 18)


## Ploché pozadí (zpětná kompatibilita – např. stránka editoru uvnitř knihy).
static func panel_style(bg := PANEL, border := BORDER, width := 2) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(width)
	s.set_corner_radius_all(0)
	s.set_content_margin_all(8)
	s.anti_aliasing = false
	return s


static func get_theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = FONT_SIZE
	t.set_stylebox("panel", "Panel", frame_style())
	t.set_stylebox("panel", "PanelContainer", frame_style())
	_style_buttons(t)
	_style_choices(t)
	_style_tabs_and_popups(t)
	t.set_color("font_color", "Label", TEXT)
	t.set_color("font_outline_color", "Label", Color.BLACK)
	t.set_constant("outline_size", "Label", 4)
	var line := panel_style(FIELD, LINE, 2)
	line.set_content_margin_all(9)
	var line_focus := panel_style(FIELD, ACCENT, 2)
	line_focus.set_content_margin_all(9)
	t.set_stylebox("normal", "LineEdit", line)
	t.set_stylebox("focus", "LineEdit", line_focus)
	t.set_color("font_color", "LineEdit", TEXT)
	t.set_color("font_placeholder_color", "LineEdit", Color(DIM, 0.7))
	t.set_color("caret_color", "LineEdit", ACCENT)
	var page := panel_style(Color("#14111c"), Color("#2a2233"), 2)
	page.set_content_margin_all(10)
	t.set_stylebox("normal", "CodeEdit", page)
	t.set_stylebox("focus", "CodeEdit", page)
	t.set_font("font", "CodeEdit", font())
	t.set_font_size("font_size", "CodeEdit", CODE_FONT_SIZE)
	t.set_color("font_color", "CodeEdit", Color("#efe7f5"))
	t.set_color("caret_color", "CodeEdit", ACCENT)
	t.set_color("current_line_color", "CodeEdit", Color("#221b2c"))
	t.set_color("line_number_color", "CodeEdit", Color("#6a5f78"))
	t.set_color("selection_color", "CodeEdit", Color("#4a3a5a"))
	var rich := panel_style(Color(0.07, 0.05, 0.09, 0.82), Color("#57412f"), 2)
	rich.set_content_margin_all(10)
	t.set_stylebox("normal", "RichTextLabel", rich)
	t.set_font("normal_font", "RichTextLabel", font())
	t.set_font_size("normal_font_size", "RichTextLabel", FONT_SIZE)
	var bar_bg := iron_style()
	bar_bg.set_content_margin_all(0)
	t.set_stylebox("background", "ProgressBar", bar_bg)
	_theme = t
	_contrast_active = not Settings.high_contrast
	refresh_appearance()
	return t


static func _style_buttons(t: Theme) -> void:
	for state in ["normal", "hover", "pressed", "disabled"]:
		var b := _button_box("button_" + state)
		for type in ["Button", "OptionButton", "MenuButton"]:
			t.set_stylebox(state, type, b)
		if state == "pressed":
			t.set_stylebox("hover_pressed", "Button", b)
	t.set_type_variation("PrimaryButton", "Button")
	for state in ["normal", "hover", "pressed"]:
		t.set_stylebox(state, "PrimaryButton", _button_box("button_primary" + ("" if state == "normal" else "_" + state)))
	t.set_stylebox("disabled", "PrimaryButton", _button_box("button_disabled"))
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(state, "PrimaryButton", Color("#2a1608"))
	t.set_type_variation("MenuItem", "Button")
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var item := StyleBoxFlat.new()
		var chosen: bool = state in ["pressed", "hover_pressed"]
		item.bg_color = Color(ACCENT, 0.16 if chosen else 0.09) if state in ["hover", "pressed", "hover_pressed"] else Color.TRANSPARENT
		item.border_color = ACCENT if chosen else Color(ACCENT, 0.55)
		item.border_width_left = 4 if state in ["hover", "pressed", "hover_pressed"] else 0
		item.content_margin_left = 18
		item.content_margin_right = 14
		item.content_margin_top = 9
		item.content_margin_bottom = 9
		item.anti_aliasing = false
		t.set_stylebox(state, "MenuItem", item)
	var item_focus := panel_style(Color(ACCENT, 0.09), Color(ACCENT, 0.55), 0)
	item_focus.border_width_left = 4
	t.set_stylebox("focus", "MenuItem", item_focus)
	# karta: řádek uložené hry, výběr jazyka, Pokračovat v hlavním menu
	t.set_type_variation("Card", "Button")
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
		var picked: bool = state in ["pressed", "hover_pressed"]
		var card := panel_style(Color(0.04, 0.03, 0.06, 0.55), LINE, 2)
		if picked or state == "hover":
			card.bg_color = Color("#3a2a1c") if picked else Color("#2a2028")
			card.border_color = ACCENT if picked else Color(ACCENT, 0.6)
		elif state == "focus":
			card.draw_center = false
			card.border_color = TEXT
		t.set_stylebox(state, "Card", card)
	# oddíl v záhlaví okna: ikona a název, otevřený má zlatou linku dole
	t.set_type_variation("SectionTab", "Button")
	t.set_type_variation("IconButton", "Button")
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var tab := StyleBoxFlat.new()
		var open: bool = state in ["pressed", "hover_pressed"]
		tab.bg_color = Color(ACCENT, 0.14 if open else 0.08) if state != "normal" else Color.TRANSPARENT
		tab.border_color = ACCENT if open else Color(ACCENT, 0.2)
		tab.border_width_bottom = 3 if open else 1
		tab.content_margin_left = 12
		tab.content_margin_right = 14
		tab.content_margin_top = 6
		tab.content_margin_bottom = 6
		tab.anti_aliasing = false
		t.set_stylebox(state, "SectionTab", tab)
		var small := StyleBoxFlat.new()
		small.bg_color = Color(ACCENT, 0.16) if state in ["hover", "pressed", "hover_pressed"] else Color.TRANSPARENT
		small.set_content_margin_all(6)
		t.set_stylebox(state, "IconButton", small)
	t.set_color("font_color", "SectionTab", DIM)
	var focus := panel_style(Color.TRANSPARENT, ACCENT, 2)
	focus.set_content_margin_all(0)
	focus.set_expand_margin_all(2)
	focus.draw_center = false
	for type in ["Button", "OptionButton", "MenuButton", "CheckBox", "CheckButton"]:
		t.set_stylebox("focus", type, focus)
	for type in ["Button", "OptionButton", "MenuButton"]:
		t.set_color("font_color", type, TEXT)
		t.set_color("font_focus_color", type, TEXT)
		t.set_color("font_hover_color", type, Color.WHITE)
		t.set_color("font_pressed_color", type, ACCENT)
		t.set_color("font_hover_pressed_color", type, ACCENT)
		t.set_color("font_disabled_color", type, Color(DIM, 0.45))
		t.set_color("icon_disabled_color", type, Color(1, 1, 1, 0.35))
	t.set_constant("h_separation", "Button", 10)
	t.set_icon("arrow", "OptionButton", icon("widgets", 4, 2))
	t.set_constant("arrow_margin", "OptionButton", 6)


static func _button_box(texture_name: String) -> StyleBoxTexture:
	var b := nine(texture_name, 9, 4)
	b.content_margin_left = 16
	b.content_margin_right = 16
	return b


static func _style_choices(t: Theme) -> void:
	for type in ["CheckBox", "CheckButton"]:
		for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			var row := StyleBoxFlat.new()
			row.bg_color = Color(ACCENT, 0.08) if state in ["hover", "hover_pressed"] else Color.TRANSPARENT
			row.set_content_margin_all(4)
			t.set_stylebox(state, type, row)
		t.set_color("font_color", type, TEXT)
		t.set_color("font_hover_color", type, Color.WHITE)
		t.set_color("font_pressed_color", type, TEXT)
		t.set_color("font_hover_pressed_color", type, Color.WHITE)
		t.set_constant("h_separation", type, 10)
	for pair in [["checked", 0], ["unchecked", 1], ["radio_checked", 2], ["radio_unchecked", 3]]:
		t.set_icon(pair[0], "CheckBox", icon("widgets", pair[1], 2))
		t.set_icon(pair[0] + "_disabled", "CheckBox", icon("widgets", pair[1], 2))
	for axis in ["HSlider", "VSlider"]:
		var track := panel_style(FIELD, LINE, 1)
		track.set_content_margin_all(4)
		var filled := panel_style(Color("#b07c26"), ACCENT, 1)
		filled.set_content_margin_all(4)
		t.set_stylebox("slider", axis, track)
		t.set_stylebox("grabber_area", axis, filled)
		t.set_stylebox("grabber_area_highlight", axis, filled)
		t.set_icon("grabber", axis, icon("widgets", 5, 2))
		t.set_icon("grabber_highlight", axis, icon("widgets", 6, 2))
		t.set_icon("grabber_disabled", axis, icon("widgets", 5, 2))
	for axis in ["HScrollBar", "VScrollBar"]:
		var rail := panel_style(Color(0, 0, 0, 0.25), Color.TRANSPARENT, 0)
		rail.set_content_margin_all(5)
		t.set_stylebox("scroll", axis, rail)
		t.set_stylebox("scroll_focus", axis, rail)
		for pair in [["grabber", Color("#6f5532")], ["grabber_highlight", ACCENT], ["grabber_pressed", ACCENT]]:
			var thumb := panel_style(pair[1], Color.TRANSPARENT, 0)
			thumb.set_content_margin_all(5)
			t.set_stylebox(pair[0], axis, thumb)


static func _style_tabs_and_popups(t: Theme) -> void:
	for type in ["TabBar", "TabContainer"]:
		for pair in [["tab_unselected", 0.0], ["tab_hovered", 0.08], ["tab_selected", 0.16], ["tab_disabled", 0.0]]:
			var tab := StyleBoxFlat.new()
			tab.bg_color = Color(ACCENT, pair[1])
			tab.border_color = ACCENT if pair[0] == "tab_selected" else Color(ACCENT, 0.25)
			tab.border_width_bottom = 3 if pair[0] == "tab_selected" else 1
			tab.content_margin_left = 18
			tab.content_margin_right = 18
			tab.content_margin_top = 8
			tab.content_margin_bottom = 8
			tab.anti_aliasing = false
			t.set_stylebox(pair[0], type, tab)
		var tab_focus := panel_style(Color.TRANSPARENT, Color(ACCENT, 0.7), 1)
		tab_focus.draw_center = false
		t.set_stylebox("tab_focus", type, tab_focus)
		t.set_color("font_selected_color", type, ACCENT)
		t.set_color("font_unselected_color", type, DIM)
		t.set_color("font_hovered_color", type, TEXT)
		t.set_color("font_disabled_color", type, Color(DIM, 0.4))
	var page := StyleBoxEmpty.new()
	page.content_margin_top = 12
	t.set_stylebox("panel", "TabContainer", page)
	t.set_stylebox("tabbar_background", "TabContainer", StyleBoxEmpty.new())
	var menu := panel_style(Color("#1b1626"), Color("#8a6a34"), 2)
	menu.set_content_margin_all(8)
	menu.shadow_color = Color(0, 0, 0, 0.5)
	menu.shadow_size = 6
	t.set_stylebox("panel", "PopupMenu", menu)
	var picked := panel_style(Color(ACCENT, 0.18), Color.TRANSPARENT, 0)
	t.set_stylebox("hover", "PopupMenu", picked)
	t.set_color("font_color", "PopupMenu", TEXT)
	t.set_color("font_hover_color", "PopupMenu", Color.WHITE)
	t.set_constant("v_separation", "PopupMenu", 10)
	t.set_constant("item_start_padding", "PopupMenu", 8)
	t.set_constant("item_end_padding", "PopupMenu", 12)
	for pair in [["checked", 0], ["unchecked", 1], ["radio_checked", 2], ["radio_unchecked", 3]]:
		t.set_icon(pair[0], "PopupMenu", icon("widgets", pair[1], 1))
	t.set_stylebox("panel", "PopupPanel", menu)
	t.set_stylebox("panel", "TooltipPanel", menu)
	t.set_color("font_color", "TooltipLabel", TEXT)
	t.set_font_size("font_size", "TooltipLabel", FONT_SIZE)
	# dialogy (potvrzení, přejmenování): stejný rám jako okna hry
	var dialog := frame_style()
	dialog.set_expand_margin_all(8)
	dialog.expand_margin_top = 46
	t.set_stylebox("embedded_border", "Window", dialog)
	t.set_stylebox("embedded_unfocused_border", "Window", dialog)
	t.set_constant("title_height", "Window", 40)
	t.set_font_size("title_font_size", "Window", FONT_SIZE)
	t.set_color("title_color", "Window", ACCENT)
	t.set_icon("close", "Window", icon("widgets", 7, 2))
	t.set_icon("close_pressed", "Window", icon("widgets", 7, 2))
	t.set_constant("close_h_offset", "Window", 36)
	t.set_constant("close_v_offset", "Window", 36)
	var inside := StyleBoxEmpty.new()
	inside.set_content_margin_all(14)
	t.set_stylebox("panel", "AcceptDialog", inside)
	t.set_constant("buttons_separation", "AcceptDialog", 14)


static func bar_fill(color: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.anti_aliasing = false
	# D-181: jednoduchý reliéf – světlejší horní hrana (lišta nevypadá jako holý obdélník)
	s.border_width_top = 3
	s.border_color = color.lightened(0.28)
	s.expand_margin_top = -6
	s.expand_margin_bottom = -6
	s.expand_margin_left = -6
	s.expand_margin_right = -6
	return s
