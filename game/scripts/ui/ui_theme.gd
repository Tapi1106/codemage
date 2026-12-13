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
const PIXEL_SCALE := 3
const FONT_SIZE := 22                 ## 2× nativní velikost fontu (11 px)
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
	if texture_name == "parchment":
		# Preserve the nine-slice frame while lowering texture contrast under long text.
		var paper := Color("#f6e5c4")
		img.convert(Image.FORMAT_RGBA8)
		for y in range(12, img.get_height() - 12):
			for x in range(12, img.get_width() - 12):
				img.set_pixel(x, y, paper.lerp(img.get_pixel(x, y), 0.13))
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
	t.set_stylebox("panel", "Panel", wood_style())
	t.set_stylebox("panel", "PanelContainer", wood_style())
	for state in ["normal", "hover", "pressed", "disabled"]:
		var b := nine("button_" + state, 10, 4)
		b.content_margin_left = 16
		b.content_margin_right = 16
		t.set_stylebox(state, "Button", b)
	var focus := panel_style(Color.TRANSPARENT, ACCENT, 3)
	focus.set_content_margin_all(0)
	t.set_stylebox("focus", "Button", focus)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", ACCENT)
	t.set_color("font_pressed_color", "Button", ACCENT)
	t.set_color("font_color", "Label", TEXT)
	t.set_color("font_outline_color", "Label", Color.BLACK)
	t.set_constant("outline_size", "Label", 4)
	var line := panel_style(Color("#1a1420"), Color("#57412f"), 3)
	t.set_stylebox("normal", "LineEdit", line)
	t.set_stylebox("focus", "LineEdit", panel_style(Color("#1a1420"), ACCENT, 3))
	t.set_color("font_color", "LineEdit", TEXT)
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
