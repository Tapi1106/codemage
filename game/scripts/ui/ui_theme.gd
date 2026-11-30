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


static func font() -> Font:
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
	s.texture = ui_texture(texture_name)
	var m := margin * PIXEL_SCALE
	s.texture_margin_left = m
	s.texture_margin_top = m
	s.texture_margin_right = m
	s.texture_margin_bottom = m
	s.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.set_content_margin_all(content)
	return s


static func parchment_style() -> StyleBoxTexture:
	return nine("parchment", 22)


static func book_style() -> StyleBoxTexture:
	return nine("book", 26)


static func iron_style() -> StyleBoxTexture:
	return nine("iron_frame", 12, 6)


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
	t.set_color("font_color", "CodeEdit", Color("#e8e2d0"))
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
	return t


static func bar_fill(color: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.anti_aliasing = false
	s.expand_margin_top = -6
	s.expand_margin_bottom = -6
	s.expand_margin_left = -6
	s.expand_margin_right = -6
	return s
