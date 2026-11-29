class_name UiTheme
extends RefCounted
## Retro terminálové UI: tmavé panely, ostré okraje, barvy z palety. Font = pixelový (M5).

const BG := Color("#0d0b14")
const PANEL := Color("#1f1a2e")
const BORDER := Color("#5d5778")
const TEXT := Color("#f4f1ea")
const DIM := Color("#8a86a3")
const ACCENT := Color("#6fd0f0")
const OK := Color("#9bd45c")
const WARN := Color("#f7a33b")
const ERROR := Color("#c2353f")
const HACK := Color("#a95bd1")
const HP := Color("#c2353f")
const MANA := Color("#3a8fd6")

static var _theme: Theme


static func font() -> Font:
	var path := "res://assets/fonts/codemage_pixel.fnt"
	if ResourceLoader.exists(path):
		return load(path)
	return ThemeDB.fallback_font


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
	t.default_font_size = 16
	t.set_stylebox("panel", "Panel", panel_style())
	t.set_stylebox("panel", "PanelContainer", panel_style())
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		var b := panel_style(PANEL if state != "hover" else Color("#3a3352"), ACCENT if state in ["hover", "focus"] else BORDER)
		b.set_content_margin_all(6)
		t.set_stylebox(state, "Button", b)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", ACCENT)
	t.set_color("font_color", "Label", TEXT)
	t.set_stylebox("normal", "LineEdit", panel_style(BG, BORDER))
	t.set_stylebox("focus", "LineEdit", panel_style(BG, ACCENT))
	t.set_stylebox("normal", "CodeEdit", panel_style(BG, BORDER, 2))
	t.set_stylebox("focus", "CodeEdit", panel_style(BG, ACCENT, 2))
	t.set_color("font_color", "CodeEdit", Color("#d6deeb"))
	t.set_color("caret_color", "CodeEdit", OK)
	t.set_color("current_line_color", "CodeEdit", Color("#1f1a2e"))
	t.set_color("line_number_color", "CodeEdit", Color("#5d5778"))
	t.set_color("selection_color", "CodeEdit", Color("#3a3352"))
	t.set_stylebox("normal", "RichTextLabel", panel_style(Color(0.05, 0.04, 0.08, 0.85), BORDER, 1))
	var bar_bg := panel_style(BG, BORDER, 2)
	bar_bg.set_content_margin_all(0)
	t.set_stylebox("background", "ProgressBar", bar_bg)
	_theme = t
	return t


static func bar_fill(color: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.anti_aliasing = false
	return s
