class_name Hud
extends Control
## HUD: HP, mana, rychlé sloty kouzel, herní konzole (print + chyby).

signal character_stats_requested
signal camera_perspective_requested
signal layout_changed

var _perspective_button: Button

var player: Player
var map_available := false
var _hp_bar: ProgressBar
var _mana_bar: ProgressBar
var _hp_potions: Label         ## lektvary u ukazatele, jen když nějaké jsou (D-273)
var _mana_potions: Label
var _hp_label: Label
var _mana_label: Label
var _level_label: Label
var _xp_bar: ProgressBar
var _shown_xp := -1
var _hp_warning := false
var layout: Dictionary
var _side_panel := Rect2()      ## svitek Ady vpravo, výzva a nápis se mu vyhnou
var _slot_row: GridContainer
var _vitals: PanelContainer
var _face: TextureRect
var _log_right := INF
var _banner_font_size := 66
var _stats_button: Button
var _footer: HBoxContainer
var _portrait_texture: AtlasTexture
var _slots: Array = []
var _hp_ghost: ProgressBar
var _hint_age := 0.0
var _hint_hovered := false
var _hint_expanded := true
var _fit_hint: Callable
## D-181: element (pořadí enumu Element) → ikona v atlasu element_icons
const ELEMENT_ICON := [11, 1, 2, 3, 4, 7, 8, 9, 10]
const ICON_EMPTY := 0
const ICON_LOCKED := 12
var _hint: Label
var _combat_tip := ""
var _log: RichTextLabel
const EDGE := 18.0
const COLUMN_GAP := 12.0
const LOG_WIDTH := 440.0
const SLOT_GAP := 6.0
const SMALLEST_VIEW := Vector2(800, 560)
const LOCKED_SLOT := 48.0
var _log_lines: Array[String] = []
const MAX_LOG := 7


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UiTheme.get_theme()

	_build_vitals()

	_slot_row = GridContainer.new()
	_slot_row.name = "Slots"
	_slot_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_slot_row.add_theme_constant_override("h_separation", int(SLOT_GAP))
	_slot_row.add_theme_constant_override("v_separation", int(SLOT_GAP))
	add_child(_slot_row)
	for i in GameState.SLOT_COUNT:
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", hud_frame())
		p.size_flags_horizontal = Control.SIZE_SHRINK_END
		p.size_flags_vertical = Control.SIZE_SHRINK_END
		p.mouse_filter = Control.MOUSE_FILTER_PASS
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var head := HBoxContainer.new()
		head.mouse_filter = Control.MOUSE_FILTER_IGNORE
		head.add_theme_constant_override("separation", 6)
		var icon := TextureRect.new()
		icon.name = "ElementIcon"
		var ia := AtlasTexture.new()
		ia.atlas = UiTheme.ui_texture("element_icons", 2)
		ia.region = Rect2(32, 0, 32, 32)
		icon.texture = ia
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		head.add_child(icon)
		var key := _label(UiTheme.ACCENT)
		key.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		key.add_theme_stylebox_override("normal", vital_track())
		key.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(key)
		var spell_type := _label(UiTheme.DIM)
		spell_type.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		spell_type.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		head.add_child(spell_type)
		var title := _label(UiTheme.TEXT)
		v.add_child(head)
		v.add_child(title)
		p.add_child(v)
		# D-181: cooldown jako tmavá clona, která se stahuje odspodu nahoru
		var shade := ProgressBar.new()
		shade.name = "Cooldown"
		shade.show_percentage = false
		shade.fill_mode = ProgressBar.FILL_BOTTOM_TO_TOP
		shade.max_value = 1.0
		shade.value = 0.0
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		shade.add_theme_stylebox_override("background", StyleBoxEmpty.new())
		var shade_fill := StyleBoxFlat.new()
		shade_fill.bg_color = Color(0.02, 0.02, 0.06, 0.62)
		shade.add_theme_stylebox_override("fill", shade_fill)
		p.add_child(shade)
		_slot_row.add_child(p)
		_slots.append({"panel": p, "title": title, "key": key, "type": spell_type, "icon": ia, "picture": icon, "shade": shade, "cd_max": 0.0})

	_slot_row.minimum_size_changed.connect(_fit_slots, CONNECT_DEFERRED)

	# --- herní konzole (výstup print a chyby) vlevo nad portrétem
	_log = RichTextLabel.new()
	_log.name = "Console"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# D-194: panel jen tak vysoký jako text, roste nahoru a po chvíli zmizí (dřív velký prázdný box navždy)
	place(_log, Control.PRESET_BOTTOM_LEFT, Vector2(EDGE, -144), Vector2(LOG_WIDTH, 0))
	_log.add_theme_stylebox_override("normal", hud_frame(10))
	_log.scroll_active = true
	_log.custom_minimum_size.y = 0
	_log.visible = false
	add_child(_log)
	_log_timer = Timer.new()
	_log_timer.one_shot = true
	_log_timer.wait_time = LOG_SECONDS
	_log_timer.timeout.connect(_fade_log)
	add_child(_log_timer)

	_hint = Label.new()
	_hint.name = "ShortcutHint"
	_hint.add_theme_stylebox_override("normal", hud_frame())
	_hint.add_theme_color_override("font_color", UiTheme.DIM)
	_hint.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.mouse_filter = Control.MOUSE_FILTER_PASS
	_hint.mouse_entered.connect(func(): _hint_hovered = true)
	_hint.mouse_exited.connect(func(): _hint_hovered = false)
	add_child(_hint)
	Controls.keyboard_changed.connect(_refresh_shortcuts)
	if not map_available:
		_fit_hint = func():
			var rect: Rect2 = layout.quest
			var width := minf(_hint_width(), rect.size.x)
			rect = clear_of_boss(Rect2(rect.end.x - width, rect.position.y, width, 0))
			place(_hint, Control.PRESET_TOP_LEFT, rect.position, rect.size)
		_hint.minimum_size_changed.connect(func(): _hint.size.y = _hint.get_minimum_size().y)
	resized.connect(_fit_layout)
	Settings.hud_changed.connect(_fit_layout)
	_fit_layout()
	_refresh_shortcuts()
	GameState.grimoire_changed.connect(_on_grimoire_changed)
	Equipment.changed.connect(_fit_layout)      # nová hůlka odemkne další sloty


# Stejný tmavý rám pro krátké údaje v HUDu. Kompaktní okraje nechávají místo písmu.
static func hud_frame(padding := 8) -> StyleBoxTexture:
	var style := UiTheme.frame_style()
	style.set_content_margin_all(padding)
	return style


static func vital_track() -> StyleBoxFlat:
	var style := UiTheme.panel_style(UiTheme.FIELD, UiTheme.LINE, 1)
	style.set_content_margin_all(0)
	return style


static func vital_fill(color: Color) -> StyleBoxFlat:
	var style := UiTheme.bar_fill(color)
	style.expand_margin_left = 0
	style.expand_margin_right = 0
	style.expand_margin_top = 0
	style.expand_margin_bottom = 0
	style.border_width_top = 2
	return style


static func _label(color: Color) -> Label:
	var label := Label.new()
	label.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	label.add_theme_color_override("font_color", color)
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return label


func _build_vitals() -> void:
	_vitals = PanelContainer.new()
	var panel := _vitals
	panel.name = "Vitals"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", hud_frame())
	place(panel, Control.PRESET_BOTTOM_LEFT, Vector2(EDGE, -132), Vector2(322, 114))
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(panel)

	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 8)
	panel.add_child(row)
	_face = TextureRect.new()
	var face := _face
	_portrait_texture = AtlasTexture.new()
	_portrait_texture.atlas = load("res://assets/sprites/characters/player.png")
	_portrait_texture.region = Rect2(13, 8, 38, 38)
	face.texture = _portrait_texture
	face.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	face.custom_minimum_size = Vector2(54, 54)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(face)

	var bars := VBoxContainer.new()
	bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bars.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bars.add_theme_constant_override("separation", 4)
	row.add_child(bars)
	# Světlá stopa po zásahu pomalu dojíždí za aktuálním zdravím.
	_hp_ghost = _make_bar(Color("#f3d2b0"), 28)
	_hp_bar = _make_bar(UiTheme.HP, 28)
	_hp_bar.add_theme_stylebox_override("background", StyleBoxEmpty.new())
	_hp_bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hp_ghost.add_child(_hp_bar)
	bars.add_child(_hp_ghost)
	_mana_bar = _make_bar(UiTheme.MANA, 28)
	bars.add_child(_mana_bar)

	_hp_label = _bar_caption(_hp_bar)
	_mana_label = _bar_caption(_mana_bar)
	_hp_potions = _bar_caption(_hp_bar)
	_mana_potions = _bar_caption(_mana_bar)
	for potions in [_hp_potions, _mana_potions]:
		potions.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT

	_footer = HBoxContainer.new()
	var footer := _footer
	footer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	footer.add_theme_constant_override("separation", 6)
	bars.add_child(footer)
	_level_label = _label(UiTheme.ACCENT)
	_level_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	footer.add_child(_level_label)
	_stats_button = Button.new()
	_stats_button.focus_mode = Control.FOCUS_NONE
	_flat(_stats_button)
	_stats_button.pressed.connect(character_stats_requested.emit)
	footer.add_child(_stats_button)

	_perspective_button = Button.new()
	_perspective_button.name = "CameraPerspective"
	_perspective_button.focus_mode = Control.FOCUS_NONE
	_flat(_perspective_button)
	_perspective_button.add_theme_color_override("font_color", UiTheme.DIM)
	_perspective_button.pressed.connect(camera_perspective_requested.emit)
	footer.add_child(_perspective_button)
	show_camera_perspective(Settings.first_person)

	_xp_bar = _make_bar(UiTheme.ACCENT, 4)
	_xp_bar.mouse_filter = Control.MOUSE_FILTER_PASS
	bars.add_child(_xp_bar)
	_show_level(GameState.level)
	GameState.level_up.connect(_show_level)


# Tlačítka v řádku s úrovní nesmějí řádek zvýšit, proto nemají okraje motivu.
static func _flat(button: Button) -> void:
	button.flat = true
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	button.add_theme_color_override("font_hover_color", UiTheme.ACCENT)
	button.add_theme_color_override("icon_hover_color", Color(1.35, 1.35, 1.35))


func _bar_caption(bar: ProgressBar) -> Label:
	var label := _label(UiTheme.TEXT)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	label.offset_left = 4
	label.offset_right = -4
	bar.add_child(label)
	return label


## Rozvržení v logických jednotkách okna. `parts` jsou velikosti z Nastavení (Settings.HUD_PARTS), `unlocked` počet
## použitelných slotů kouzel. Každá část má rozměr úměrný své velikosti; když se nevejdou, zmenšuje se po krocích
## vždy ta největší, takže se části nikdy nepřekryjí.
static func calculate_layout(view: Vector2, parts: Dictionary, with_map := true, unlocked := 4) -> Dictionary:
	# Malý náhradní viewport při startu headless Godotu ještě nemá rozměry okna.
	view = view.max(SMALLEST_VIEW)
	var fit := {}
	for part: String in Settings.HUD_PARTS:
		fit[part] = float(parts.get(part, 1.0))
	var right := view.x - EDGE
	var bottom := view.y - EDGE

	# Spodní řada: stav a kouzla se dělí o šířku.
	var status := _status_size(fit.status)
	var spells := _spells_size(fit.spells, unlocked, right - EDGE - COLUMN_GAP - status.x, view.y)
	while status.x + COLUMN_GAP + spells.x > right - EDGE and (_can_shrink(fit, "status") or _can_shrink(fit, "spells")):
		_shrink_larger(fit, "status", "spells")
		status = _status_size(fit.status)
		spells = _spells_size(fit.spells, unlocked, right - EDGE - COLUMN_GAP - status.x, view.y)
	var status_rect := Rect2(EDGE, bottom - status.y, status.x, status.y)
	var spell_rect := Rect2(right - spells.x, bottom - spells.y, spells.x, spells.y)

	# Pravý sloupec: mapa a úkoly se dělí o výšku nad kouzly.
	var column := spell_rect.position.y - COLUMN_GAP - EDGE
	var widest := floorf(view.x * 0.42)
	while _map_size(fit.map).y + COLUMN_GAP + _quest_size(fit.quest).y > column and (_can_shrink(fit, "map") or _can_shrink(fit, "quest", 1.0)):
		if _can_shrink(fit, "quest", 1.0) and (fit.quest >= fit.map or not _can_shrink(fit, "map")):
			fit.quest = _smaller(fit.quest)
		else:
			fit.map = _smaller(fit.map)
	var map := _map_size(fit.map).min(Vector2(widest, maxf(92.0, column - COLUMN_GAP - _quest_size(fit.quest).y)))
	var quest := minf(_quest_size(fit.quest).x, widest)
	var map_rect := Rect2(right - map.x, EDGE, map.x, map.y)
	var quest_top := map_rect.end.y + COLUMN_GAP
	var quest_rect := Rect2(right - quest, quest_top, quest, spell_rect.position.y - COLUMN_GAP - quest_top)
	if not with_map:
		var width := minf(680.0, view.x - EDGE * 2.0)
		map_rect = Rect2()
		quest_rect = Rect2(right - width, clampf(view.y * 0.075, 12.0, 52.0), width, 0)

	# Zprávy rostou od stavu nahoru.
	var log_size := Vector2(minf(LOG_WIDTH * fit.messages, floorf(view.x * 0.42)),
		minf(maxf(68.0, 140.0 * fit.messages), status_rect.position.y - EDGE - COLUMN_GAP))
	if spell_rect.position.y < status_rect.position.y:
		log_size.x = minf(log_size.x, spell_rect.position.x - COLUMN_GAP - EDGE)
	var log_rect := Rect2(Vector2(EDGE, status_rect.position.y - COLUMN_GAP - log_size.y), log_size)

	var taken: Array[Rect2] = [status_rect, spell_rect, map_rect, quest_rect, log_rect]
	var boss := _centered(view, EDGE, 82.0, 580.0, taken)
	var banner := _centered(view, 112.0, 104.0, view.x, taken)
	var prompt := _centered(view, minf(floorf(view.y * 0.64), spell_rect.position.y - 66.0 - COLUMN_GAP), 66.0, 760.0, taken)
	return {
		"status": status_rect, "spells": spell_rect, "map": map_rect, "quest": quest_rect, "messages": log_rect,
		"boss": boss, "banner": banner, "prompt": prompt, "fit": fit,
		"slot_columns": _spell_columns(fit.spells, unlocked, right - EDGE - COLUMN_GAP - status.x), "slot": _spell_card(fit.spells),
		"status_font": font_for(fit.status), "slot_font": font_for(fit.spells), "map_font": UiTheme.FONT_SIZE,
		"quest_font": font_for(fit.quest), "message_font": font_for(fit.messages),
	}


## Pixelové písmo je ostré jen v násobcích, proto roste po skocích a pod 22 px nejde.
static func font_for(part_size: float) -> int:
	return 44 if part_size >= 2.0 else (33 if part_size >= 1.5 else UiTheme.FONT_SIZE)


static func _status_size(part_size: float) -> Vector2:
	if part_size < 0.75:
		return Vector2(220, 84)
	return Vector2(300, 112) if part_size < 1.0 else (Vector2(340, 120) * part_size).round()


## Karta slotu. Malá velikost ukazuje jen ikonu a klávesu, název je v bublině.
static func _spell_card(part_size: float) -> Vector2:
	if part_size < 0.75:
		return Vector2(92, 48)
	return Vector2(160, 72) if part_size < 1.0 else (Vector2(184, 78) * part_size).round()


static func _spell_columns(part_size: float, unlocked: int, room: float) -> int:
	return GameState.SLOT_COUNT if _spell_row(part_size, unlocked) <= room else 2


## Šířka jedné řady: použitelné sloty jsou karty, zamčené jen malé zámky.
static func _spell_row(part_size: float, unlocked: int) -> float:
	return unlocked * _spell_card(part_size).x + (GameState.SLOT_COUNT - unlocked) * LOCKED_SLOT + (GameState.SLOT_COUNT - 1) * SLOT_GAP


static func _spells_size(part_size: float, unlocked: int, room: float, height: float) -> Vector2:
	var card := _spell_card(part_size)
	if _spell_columns(part_size, unlocked, room) == GameState.SLOT_COUNT:
		return Vector2(_spell_row(part_size, unlocked), card.y)
	var rows := Vector2(card.x * 2.0 + SLOT_GAP, card.y * 2.0 + SLOT_GAP)
	# Nad dvěma řadami musí zbýt místo aspoň na mapu a úkol v základní velikosti (v malém okně na zmenšené).
	var tallest := maxf(height * 0.3, height - EDGE * 2.0 - COLUMN_GAP * 2.0 - _map_size(1.0).y - _quest_size(1.0).y)
	return rows if rows.y <= tallest or part_size <= Settings.HUD_SIZES[0] else Vector2(INF, rows.y)


static func _map_size(part_size: float) -> Vector2:
	return Vector2(208, 130) if part_size < 0.75 else (Vector2(264, 165) if part_size < 1.0 else (Vector2(320, 200) * part_size).round())


## Šířka a nejmenší výška: třířádkový cíl, zkratky a jeden svitek.
static func _quest_size(part_size: float) -> Vector2:
	return Vector2(maxf(264.0, roundf(320.0 * part_size)), quest_height(part_size))


static func quest_height(part_size: float) -> float:
	return font_for(part_size) * 12.0 / 11.0 * 5.0 + 72.0


static func _smaller(part_size: float) -> float:
	return Settings.HUD_SIZES[maxi(0, Settings.HUD_SIZES.find(part_size) - 1)] if part_size in Settings.HUD_SIZES else floorf(part_size * 4.0) / 4.0


static func _can_shrink(fit: Dictionary, part: String, smallest: float = Settings.HUD_SIZES[0]) -> bool:
	return fit[part] > smallest


static func _shrink_larger(fit: Dictionary, a: String, b: String) -> void:
	var part := a if fit[a] >= fit[b] and _can_shrink(fit, a) or not _can_shrink(fit, b) else b
	fit[part] = _smaller(fit[part])


## Pruh uprostřed obrazovky mezi tím, co je v dané výšce vlevo a vpravo.
static func _centered(view: Vector2, top: float, height: float, widest: float, taken: Array[Rect2]) -> Rect2:
	var left := EDGE
	var right := view.x - EDGE
	for rect in taken:
		if rect.has_area() and rect.position.y < top + height and rect.end.y > top:
			if rect.position.x <= EDGE:
				left = maxf(left, rect.end.x + COLUMN_GAP)
			else:
				right = minf(right, rect.position.x - COLUMN_GAP)
	var middle := view.x * 0.5
	var half := minf(middle - left, right - middle)
	# V úzkém okně je důležitější, aby se text vešel, než aby byl přesně uprostřed.
	if half * 2.0 < minf(360.0, right - left):
		middle = (left + right) * 0.5
		half = (right - left) * 0.5
	half = floorf(minf(half, widest * 0.5))
	return Rect2(middle - half, top, half * 2.0, height)


func _measure_layout() -> void:
	var parts := {}
	for part: String in Settings.HUD_PARTS:
		parts[part] = Settings.hud_size(part)
	layout = calculate_layout(size, parts, map_available, clampi(GameState.wand_slot_count(), 1, GameState.SLOT_COUNT))
	_avoid_side_panel()


func _fit_layout() -> void:
	_measure_layout()
	var status_rect: Rect2 = layout.status
	place(_vitals, Control.PRESET_TOP_LEFT, status_rect.position, status_rect.size)
	var status: float = layout.fit.status
	var font: int = layout.status_font
	# Portrét má 38 bodů, násobky ho drží ostrý.
	_face.visible = status >= 0.75
	_face.custom_minimum_size.x = 38.0 * maxf(2.0, floorf(status * 2.0))
	_footer.visible = status >= 0.75
	_perspective_button.visible = status >= 1.0
	for label: Control in [_hp_label, _mana_label, _hp_potions, _mana_potions, _level_label, _perspective_button]:
		label.add_theme_font_size_override("font_size", font)
	_stats_button.icon = UiTheme.section_icon("character", maxi(2, font / UiTheme.FONT_SIZE * 2))
	for bar in [_hp_ghost, _hp_bar, _mana_bar]:
		bar.custom_minimum_size.y = maxf(26.0, 28.0 * status)
	_slot_row.columns = layout.slot_columns
	_refresh_slots()
	_fit_slots()
	_log.add_theme_font_size_override("normal_font_size", layout.message_font)
	_fit_log()
	_hint.add_theme_font_size_override("font_size", layout.quest_font)
	_refresh_shortcuts()
	if _banner:
		_fit_banner()
	if _prompt:
		_fit_prompt()
	layout_changed.emit()


## Rada vpravo nahoře se vedle lišty bosse zalomí do volného místa, v úzkém okně jde pod ni.
func clear_of_boss(rect: Rect2) -> Rect2:
	var bar: Control = get_node_or_null("BossBar")
	var taken: Rect2 = layout.boss
	if bar == null or not bar.visible or rect.position.x >= taken.end.x + COLUMN_GAP:
		return rect
	var room := rect.end.x - taken.end.x - COLUMN_GAP
	if room >= 260.0:
		return Rect2(rect.end.x - room, rect.position.y, room, rect.size.y)
	return Rect2(rect.position.x, taken.end.y + COLUMN_GAP, rect.size.x, rect.size.y)


## Svitek Ady zabírá pravou stranu: výzva „[E] Mluvit“ a nápis se vejdou vedle něj, ne za něj.
func set_side_panel(rect: Rect2) -> void:
	if rect == _side_panel:
		return
	_side_panel = rect
	_measure_layout()
	if _banner:
		_fit_banner()
	if _prompt:
		_fit_prompt()


func _avoid_side_panel() -> void:
	if not _side_panel.has_area():
		return
	var taken: Array[Rect2] = [layout.status, layout.spells, layout.messages, _side_panel]
	layout.prompt = _centered(size, layout.prompt.position.y, 66.0, 760.0, taken)
	if layout.prompt.size.x < 240.0:      # mezi zprávami a svitkem není místo, výzva jde nad zprávy
		layout.prompt = _centered(size, maxf(EDGE, layout.messages.position.y - COLUMN_GAP - 66.0), 66.0, 760.0, taken)
	layout.banner = _centered(size, layout.banner.position.y, 104.0, size.x, taken)


func _fit_slots() -> void:
	var bounds: Rect2 = layout.spells
	var row_size := _slot_row.get_combined_minimum_size()
	place(_slot_row, Control.PRESET_TOP_LEFT, bounds.end - row_size, row_size)


func _refresh_xp() -> void:
	_shown_xp = GameState.xp
	var start := GameState.xp_for_level(GameState.level)
	var target := GameState.xp_for_level(GameState.level + 1)
	_xp_bar.visible = target > start
	if _xp_bar.visible:
		_xp_bar.max_value = target - start
		_xp_bar.value = _shown_xp - start
		_xp_bar.tooltip_text = "XP %d/%d" % [int(_xp_bar.value), int(_xp_bar.max_value)]


func _on_grimoire_changed(_slot: int) -> void:
	_refresh_slots()


func _show_level(level: int) -> void:
	_level_label.text = ("Úroveň %d" if Loc.language == "cs" else "Level %d") % level
	_refresh_xp()


func _refresh_shortcuts() -> void:
	_stats_button.tooltip_text = ("Statistiky (%s)" if Loc.language == "cs" else "Stats (%s)") % Controls.key_caption("character_stats")
	show_camera_perspective(Settings.first_person)
	_hint.add_theme_color_override("font_color", UiTheme.ACCENT if not _combat_tip.is_empty() else UiTheme.DIM)
	if not _combat_tip.is_empty():
		_hint.text = _combat_tip
	elif _hint_expanded:
		var keys := [Controls.key_caption("open_editor"), Controls.key_caption("guide_book")]
		_hint.text = ("%s grimoár   %s příručka" if Loc.language == "cs" else "%s grimoire   %s guide") % keys
		if _hint_width() > layout.quest.size.x:     # radši dvě řádky než klávesa odtržená od svého slova
			_hint.text = _hint.text.replace("   ", "\n")
	else:
		_hint.text = "Zkratky" if Loc.language == "cs" else "Shortcuts"
	_hint.tooltip_text = _keyboard_hint() if _combat_tip.is_empty() else ""
	if _fit_hint.is_valid():
		_fit_hint.call()
	_refresh_slots()


func _hint_width() -> float:
	return _hint.get_theme_font("font").get_string_size(_hint.text, HORIZONTAL_ALIGNMENT_LEFT, -1,
		_hint.get_theme_font_size("font_size")).x + 16.0


func set_combat_tip(text: String) -> void:
	if _combat_tip == text:
		return
	_combat_tip = text
	_refresh_shortcuts()


func _keyboard_hint() -> String:
	var spell_keys: PackedStringArray = []
	for i in range(1, 5):
		spell_keys.append(Controls.key_caption("cast_%d" % i))
	var labels := "%s grimoár  %s kouzla  %s úskok  %s skok  %s hack  ·  Myš%s pohled · Ctrl kurzor" if Loc.language == "cs" else "%s grimoire  %s spells  %s dash  %s jump  %s hack  ·  Mouse%s look · Ctrl cursor"
	var turn := " ".join([Controls.key_caption("turn_left"), Controls.key_caption("turn_right")]).strip_edges()
	var hint := labels % [Controls.key_caption("open_editor"), "/".join(spell_keys), Controls.key_caption("dash"),
		Controls.key_caption("jump"), Controls.key_caption("hack"), "" if turn.is_empty() else " / " + turn]
	hint += "  %s %s" % [Controls.key_caption("toggle_perspective"), "změna pohledu" if Loc.language == "cs" else "camera view"]
	if map_available:
		hint += "  %s %s" % [Controls.key_caption("toggle_map"), "mapa" if Loc.language == "cs" else "map"]
	hint += "  %s %s" % [Controls.key_caption("guide_book"), "příručka" if Loc.language == "cs" else "guide"]
	return hint


func shortcut_hint() -> Label:
	return _hint


func show_camera_perspective(first_person: bool) -> void:
	var alternate_view: String
	if Loc.language == "cs":
		_perspective_button.text = "1. os." if first_person else "3. os."
		alternate_view = "Přepnout na %s osobu. Ctrl uvolní kurzor." % ("3." if first_person else "1.")
	else:
		_perspective_button.text = "1st" if first_person else "3rd"
		alternate_view = "Switch to %s person. Ctrl releases the cursor." % ("third" if first_person else "first")
	_perspective_button.tooltip_text = "%s · %s" % [Controls.key_caption("toggle_perspective"), alternate_view]


## Umístí prvek ke kotvě (offsety relativně ke kotvě).
static func place(c: Control, preset: int, offset: Vector2, size: Vector2) -> void:
	c.set_anchors_preset(preset)
	c.offset_left = offset.x
	c.offset_top = offset.y
	c.offset_right = offset.x + size.x
	c.offset_bottom = offset.y + size.y


func bind_player(p: Player) -> void:
	player = p
	p.caster.message.connect(log_message)
	p.stats_changed.connect(_refresh_stats)
	p.appearance_changed.connect(_refresh_player_portrait)
	_refresh_player_portrait()
	_refresh_stats()


func _refresh_player_portrait() -> void:
	var idle := player.sprite.sprite_frames.get_frame_texture("idle_down", 0) as AtlasTexture
	if idle:
		_portrait_texture.atlas = idle.atlas


func _make_bar(color: Color, height: float) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.custom_minimum_size.y = height
	bar.show_percentage = false
	bar.step = 0.0
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_theme_stylebox_override("background", vital_track())
	bar.add_theme_stylebox_override("fill", vital_fill(color))
	return bar


func _refresh_stats() -> void:
	if not player:
		return
	_hp_bar.max_value = player.max_hp
	_hp_bar.value = player.hp
	_hp_label.text = "HP %d/%d" % [player.hp, player.max_hp]
	if player.shield_points > 0:
		var shield := ("  +%d štít" if Loc.language == "cs" else "  +%d shield") % player.shield_points
		var width := _hp_label.get_theme_font("font").get_string_size(_hp_label.text + shield, HORIZONTAL_ALIGNMENT_LEFT, -1, layout.status_font).x
		if int(GameState.potions.health) > 0:   # vpravo stojí počet lektvarů
			width += _hp_potions.get_theme_font("font").get_string_size(_potion_count("health"), HORIZONTAL_ALIGNMENT_LEFT, -1, layout.status_font).x
		_hp_label.text += shield if width <= _hp_bar.size.x - 8.0 else "  +%d" % player.shield_points
	var low := player.hp <= player.max_hp * DangerOverlay.LOW
	if low != _hp_warning:
		_hp_warning = low
		_hp_bar.add_theme_stylebox_override("fill", vital_fill(UiTheme.ERROR if low else UiTheme.HP))
		_hp_label.add_theme_color_override("font_color", Color("#ffe4aa") if low else UiTheme.TEXT)
	_mana_bar.max_value = player.max_mana
	_mana_bar.value = player.mana
	_mana_label.text = "Mana %d/%d" % [int(player.mana), player.max_mana]
	_hp_potions.text = _potion_count("health")
	_mana_potions.text = _potion_count("mana")
	for pair in [[_hp_label, _hp_potions], [_mana_label, _mana_potions]]:
		pair[0].horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if pair[1].text != "" else HORIZONTAL_ALIGNMENT_CENTER


func _potion_count(what: String) -> String:
	var amount := int(GameState.potions[what])
	return "%s ×%d" % [Controls.key_caption("potion_" + what), amount] if amount > 0 else ""


func _refresh_slots() -> void:
	var types := SpellRules.slot_types(GameState.wand_tier)
	var font: int = layout.slot_font
	var small: bool = layout.fit.spells < 0.75
	for i in _slots.size():
		var s: SpellData = GameState.grimoire[i]
		var locked := i >= GameState.wand_slot_count()
		var tname := SpellRules.type_name(types[i]) if i < types.size() else ""
		_slots[i].title.visible = not locked and not small
		_slots[i].panel.custom_minimum_size = Vector2.ONE * LOCKED_SLOT if locked else layout.slot
		_slots[i].picture.custom_minimum_size = Vector2.ONE * (32.0 if locked else 32.0 * font / UiTheme.FONT_SIZE)
		_slots[i].key.custom_minimum_size.x = 34.0 * font / UiTheme.FONT_SIZE
		for label: Label in [_slots[i].key, _slots[i].title, _slots[i].type]:
			label.add_theme_font_size_override("font_size", font)
		_slots[i].title.text = s.name if not s.is_empty() else ("volný slot" if Loc.language == "cs" else "empty slot")
		_slots[i].icon.region = Rect2(slot_icon(s, locked) * 32, 0, 32, 32)
		_slots[i].panel.self_modulate = Color(0.6, 0.6, 0.66) if locked else Color.WHITE
		var key := Controls.key_caption("cast_%d" % (i + 1))
		_slots[i].key.visible = not locked
		_slots[i].key.text = key
		_slots[i].type.visible = not locked and layout.fit.spells >= 1.0
		_slots[i].type.text = tname
		_slots[i].panel.tooltip_text = (("Zamčený slot · " if Loc.language == "cs" else "Locked slot · ") + key
			if locked else "%s · %s · %s" % [key, _slots[i].title.text, tname])
		var color := UiTheme.DIM if locked or s.is_empty() else (UiTheme.TEXT if s.ok else UiTheme.ERROR)
		_slots[i].title.add_theme_color_override("font_color", color)


## Index ikony ve slotu: zámek, prázdný slot, nebo element první střely kouzla.
static func slot_icon(s: SpellData, locked: bool) -> int:
	if locked:
		return ICON_LOCKED
	if s == null or s.is_empty():
		return ICON_EMPTY
	var element := int(s.analysis.get("element", -1))
	return ELEMENT_ICON[element] if element >= 0 and element < ELEMENT_ICON.size() else ICON_EMPTY


func _process(delta: float) -> void:
	if not player:
		return
	if int(_mana_bar.value) != int(player.mana):
		_mana_label.text = "Mana %d/%d" % [int(player.mana), player.max_mana]
	_mana_bar.value = player.mana
	if _shown_xp != GameState.xp:
		_refresh_xp()
	if _hp_ghost.value < _hp_bar.value or _hp_ghost.max_value != _hp_bar.max_value:
		_hp_ghost.max_value = _hp_bar.max_value
		_hp_ghost.value = _hp_bar.value
	elif _hp_ghost.value > _hp_bar.value:
		_hp_ghost.value = move_toward(_hp_ghost.value, _hp_bar.value, maxf(4.0, _hp_bar.max_value * 0.35) * delta)
	for i in _slots.size():
		var cd: float = player.caster.cooldowns[i]
		var slot: Dictionary = _slots[i]
		if cd > slot.cd_max or cd <= 0.0:
			slot.cd_max = cd
		slot.shade.value = cd / slot.cd_max if slot.cd_max > 0.0 else 0.0
	# nápověda: po minutě hraní ustoupí do pozadí (zůstane čitelná, ale neruší); bojová rada svítí naplno
	_hint_age += delta
	var expanded := _hint_age < 12.0
	if _hint_expanded != expanded:
		_hint_expanded = expanded
		_refresh_shortcuts()
	_hint.modulate.a = 1.0 if not _combat_tip.is_empty() or _hint_expanded or _hint_hovered else 0.7


func log_message(text: String, kind := "info") -> void:
	var color: String = {"print": "#9bd45c", "warning": "#f7a33b", "error": "#ff7b5c", "info": "#fff0c8"}.get(kind, "#fff0c8")
	var prefix := "> " if kind == "print" else ""
	_log_lines.append("[color=%s]%s%s[/color]" % [color, prefix, text.replace("[", "[lb]")])
	while _log_lines.size() > MAX_LOG:
		_log_lines.pop_front()
	_write_log(0)
	_log.visible = true
	_fit_log.call_deferred()
	_log.modulate.a = 1.0
	if _log_tween:
		_log_tween.kill()
	_log_timer.start(LOG_SECONDS if kind != "print" else LOG_SECONDS * 2.0)


const LOG_SECONDS := 7.0
var _log_timer: Timer
var _log_tween: Tween


## Levý okraj lišty kouzel na obrazovce (ruka s holí v první osobě se drží vlevo od ní), bez slotů INF.
func slots_left() -> float:
	var left := INF
	for slot in _slots:
		var panel: Control = slot.panel
		if panel.is_visible_in_tree():
			left = minf(left, panel.get_global_rect().position.x)
	return left


## V první osobě končí log zpráv před levou rukou (dřív ji při sesílání překrýval); INF = plná šířka.
func set_log_limit(right_x: float) -> void:
	if _log_right != right_x:
		_log_right = right_x
		_fit_log()


func _write_log(first: int) -> void:
	_log.clear()
	_log.append_text("\n".join(_log_lines.slice(first)))


func _fit_log() -> void:
	var rect: Rect2 = layout.messages
	var width := rect.size.x
	if _log_right != INF:
		width = clampf(_log_right - rect.position.x - COLUMN_GAP, minf(width * 0.75, 160.0), width)
	# get_content_height se po změně šířky přepočítá z nového zalomení.
	_log.size.x = width
	var frame := _log.get_theme_stylebox("normal").get_minimum_size().y
	# Nejstarší zprávy, které se nevejdou celé, se neukazují (dřív byl nahoře vidět uříznutý řádek).
	var first := 0
	_write_log(first)
	while _log.get_content_height() + frame > rect.size.y and first < _log_lines.size() - 1:
		first += 1
		_write_log(first)
	var height := minf(rect.size.y, maxf(32.0, _log.get_content_height() + frame))
	place(_log, Control.PRESET_TOP_LEFT, Vector2(rect.position.x, rect.end.y - height), Vector2(width, height))


func _fade_log() -> void:
	_log_tween = create_tween()
	_log_tween.tween_property(_log, "modulate:a", 0.0, 0.8)
	_log_tween.tween_callback(func(): _log.visible = false; _log_lines.clear())


var _prompt: Label
var _banner: Label
var _banner_tween: Tween


## Krátký nápis v horní části obrazovky (např. „Kouzlo rozbito!“).
func show_banner(text: String, color := UiTheme.ACCENT, seconds := 2.5, font_size := 66) -> void:
	if _banner == null:
		_banner = Label.new()
		_banner.name = "Banner"
		_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_banner.max_lines_visible = 2
		_banner.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_banner.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_banner.add_theme_stylebox_override("normal", hud_frame(10))
		add_child(_banner)
	_banner.text = text
	_banner_font_size = font_size
	_banner.add_theme_color_override("font_color", color)
	_banner.modulate.a = 1.0
	_fit_banner()
	if _banner_tween:
		_banner_tween.kill()
	_banner_tween = create_tween()
	_banner_tween.tween_interval(seconds)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.5)


func _fit_banner() -> void:
	var bounds: Rect2 = layout.banner
	var requested := 22 if layout.message_font == 22 and Settings.hud_size("messages") < 1.0 else _banner_font_size
	var font_size := clampi(requested, UiTheme.FONT_SIZE, 44 if bounds.size.x >= 410.0 else 33)
	var font := _banner.get_theme_font("font")
	_banner.add_theme_font_size_override("font_size", font_size)
	var width := minf(ceilf(font.get_multiline_string_size(_banner.text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x) + 22.0,
		bounds.size.x)
	var left := clampf(roundf((size.x - width) * 0.5), bounds.position.x, bounds.end.x - width)
	place(_banner, Control.PRESET_TOP_LEFT, Vector2(left, bounds.position.y), Vector2(width, 0))


func banner_text() -> String:
	return _banner.text if _banner and _banner.modulate.a > 0.01 else ""


## Nápověda k interakci („[E] Mluvit“) dole uprostřed.
func set_prompt(text: String) -> void:
	if _prompt == null:
		_prompt = Label.new()
		_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_prompt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_prompt.max_lines_visible = 2
		_prompt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_prompt.add_theme_color_override("font_color", UiTheme.ACCENT)
		_prompt.add_theme_color_override("font_shadow_color", Color.BLACK)
		_prompt.add_theme_constant_override("shadow_offset_x", 2)
		_prompt.add_theme_constant_override("shadow_offset_y", 2)
		_prompt.add_theme_font_size_override("font_size", 33)
		add_child(_prompt)
		_fit_prompt()
	_prompt.text = text.replace("[E]", "[%s]" % Controls.key_caption("interact"))


func _fit_prompt() -> void:
	var bounds: Rect2 = layout.prompt
	place(_prompt, Control.PRESET_TOP_LEFT, bounds.position, bounds.size)


func console_text() -> String:
	return _log.get_parsed_text()
