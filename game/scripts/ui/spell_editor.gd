class_name SpellEditor
extends Control
## Grimoár: editor kouzel ve 4 rychlých slotech. Otevírá se klávesou Tab, hra se pozastaví.

const SpellRange = preload("res://scripts/ui/spell_range.gd")

signal closed
signal saved(slot: int)

var code_panel: CodePanel
var _panel: PanelContainer
var _main_column: VBoxContainer
var _api_button: Button
var _api_back: Button
var _api_column: VBoxContainer
var _show_compact_api := false
var _name_edit: LineEdit
var _slot_buttons: Array = []
var _slot := 0
var _info: Label
var _save_button: Button
var _summary: Label              ## „Typ: Rituál (cyklus, 8 iterací) | Síla ×1,6 | Cooldown 3,4 s | Mana 22 | Řádky 5/8“
var _preview := SpellData.new()
var _range: GameWindow
var _loading := false   ## D-175: při načítání slotu se nezapisuje rozepsaná verze
const EMPTY_SPELL := "void cast(Mage& me, World& world) {\n    \n}\n"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UiTheme.get_theme()
	visible = false

	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.04, 0.08, 0.82)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)

	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", UiTheme.book_style())
	add_child(_panel)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 12)
	_panel.add_child(root)

	var left := VBoxContainer.new()
	_main_column = left
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 8)
	root.add_child(left)

	var header := HFlowContainer.new()
	left.add_child(header)
	var title := Label.new()
	title.text = "GRIMOÁR"
	title.add_theme_font_size_override("font_size", 33)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	header.add_child(title)
	for i in GameState.SLOT_COUNT:
		var b := Button.new()
		b.text = " %d " % (i + 1)
		b.toggle_mode = true
		b.pressed.connect(select_slot.bind(i))
		header.add_child(b)
		_slot_buttons.append(b)
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = "jméno kouzla"
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_edit.custom_minimum_size.x = 150.0
	header.add_child(_name_edit)
	_name_edit.text_changed.connect(func(_t): _remember_draft())
	_api_button = Button.new()
	_api_button.text = "Herní API" if Loc.language == "cs" else "Game API"
	_api_button.pressed.connect(func(): _show_compact_api = true; _fit_window())
	header.add_child(_api_button)

	code_panel = CodePanel.new()
	code_panel.entry_function = "cast"
	code_panel.check_elements = true
	code_panel.trace_provider = CodePanel.spell_trace
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.compiled.connect(func(_r): refresh_summary())
	left.add_child(code_panel)
	code_panel.editor.text_changed.connect(_remember_draft)
	code_panel.editor.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY

	_summary = Label.new()
	_summary.name = "Summary"
	_summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # dlouhý řádek nesmí roztáhnout okno
	_summary.mouse_filter = Control.MOUSE_FILTER_STOP
	_summary.add_theme_color_override("font_color", UiTheme.ACCENT)
	_summary.add_theme_font_size_override("font_size", 26)
	left.add_child(_summary)

	var buttons := HFlowContainer.new()
	left.add_child(buttons)
	_save_button = Button.new()
	_save_button.text = "Uložit (Ctrl+S)"
	_save_button.pressed.connect(save)
	buttons.add_child(_save_button)
	# D-175: Uložit rovnou exportuje .cpp, samostatné tlačítko pro export není potřeba
	var revert_b := Button.new()
	revert_b.name = "Revert"
	revert_b.text = "Vrátit uložené" if Loc.language == "cs" else "Revert"
	revert_b.tooltip_text = "Zahodí rozepsané změny tohoto slotu a vrátí uloženou verzi." if Loc.language == "cs" else "Discard unsaved changes in this slot."
	revert_b.pressed.connect(revert_draft)
	buttons.add_child(revert_b)
	var practice := Button.new()
	practice.text = "Střelnice" if Loc.language == "cs" else "Practice range"
	practice.pressed.connect(_open_range)
	buttons.add_child(practice)
	var close_b := Button.new()
	close_b.text = "Zavřít (Esc)"
	close_b.pressed.connect(close)
	buttons.add_child(close_b)
	_info = Label.new()
	_info.add_theme_color_override("font_color", UiTheme.DIM)
	_info.clip_text = true
	_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_info.custom_minimum_size = Vector2(120, 0)
	left.add_child(_info)

	_api_column = VBoxContainer.new()
	_api_column.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_api_column)
	_api_back = Button.new()
	_api_back.text = "Zpět ke kouzlu" if Loc.language == "cs" else "Back to spell"
	_api_back.pressed.connect(func(): _show_compact_api = false; _fit_window(); code_panel.editor.grab_focus())
	_api_column.add_child(_api_back)
	var help := RichTextLabel.new()
	help.size_flags_vertical = Control.SIZE_EXPAND_FILL
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	help.bbcode_enabled = true
	help.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	help.add_theme_color_override("default_color", UiTheme.INK)
	help.add_theme_font_size_override("normal_font_size", 22)
	help.text = _api_help()
	_api_column.add_child(help)
	resized.connect(_fit_window)
	_panel.minimum_size_changed.connect(_fit_window, CONNECT_DEFERRED)
	Settings.appearance_changed.connect(_apply_code_size)
	_apply_code_size()
	_fit_window()


func _apply_code_size() -> void:
	code_panel.editor.add_theme_font_size_override("font_size", Settings.grimoire_font_size)


func _fit_window() -> void:
	var viewport_size := get_viewport_rect().size
	var scale_factor := clampf(minf(viewport_size.x / 1280.0, viewport_size.y / 720.0), 0.60, 2.5)
	var outer_margin := Vector2(20.0, 16.0) * scale_factor
	var panel_size := (viewport_size - 2.0 * outer_margin).max(Vector2.ONE) / scale_factor
	var compact := viewport_size.x < 1050.0 or panel_size.x < 1050.0
	var allow_api := not Tutorial.active
	_panel.position = outer_margin
	_panel.scale = Vector2.ONE * scale_factor
	_api_column.custom_minimum_size.x = 0.0 if compact else clampf(panel_size.x * 0.30, 330.0, 460.0)
	_api_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL if compact else Control.SIZE_FILL
	_api_button.visible = compact and allow_api
	_api_back.visible = compact
	_main_column.visible = not (compact and allow_api and _show_compact_api)
	_api_column.visible = allow_api and (not compact or _show_compact_api)
	code_panel.diagnostics_view.custom_minimum_size.y = clampf(panel_size.y * 0.14, 52.0, 110.0)
	_panel.size = panel_size


func _api_help() -> String:
	if GameState.coding_language == "python":
		return """[b]Python · herní API[/b]
def cast(me, world):
    me.shoot(Element.FIRE, me.facing(), 5)

me.heal(amount)  ·  me.shield(strength, seconds)
me.dash(direction)  ·  me.hp()  ·  me.mana()
enemy = world.nearest_enemy()
if enemy is not None:
    direction = enemy.pos() - me.pos()

wait(seconds) · print(value) · vec2(x, y)
%s""" % ("\nworld.summon() volá update(owl, world, state)." if GameState.language_phase >= 7 else "")
	return """[color=#7a1f2b]HERNÍ API[/color]
[color=#1d3b2a]void cast(Mage& me, World& world)[/color]

Účinky elementů najdeš v Příručce. Zkratku ukazuje HUD.

[color=#7a1f2b]Mage[/color]
 me.shoot(Element e, Vec2 dir, int power)
 me.heal(int amount)
 me.shield(int strength, double s)
 me.dash(Vec2 dir)
 me.hp()  me.mana()  me.pos()  me.facing()

[color=#7a1f2b]World[/color]
 Enemy* world.nearestEnemy()
 world.distance(Vec2 a, Vec2 b)

[color=#7a1f2b]Enemy*[/color]
 e->hp()  e->pos()  e->weakness()  e->isBoss()

[color=#7a1f2b]Ostatní[/color]
 wait(double s)   rand(min, max)
 print(...)       Vec2(x, y)

[color=#7a1f2b]TYPY KOUZEL[/color]
 Reflex – bez cyklu, max 3 akce, 0,5 s
 Rituál – cyklus s akcemi ≥2×, síla ×1,6
 Velký rituál – vnořené cykly, ×1,9
 Prastaré – rekurze, ×2,5, 2× za boj

[color=#6b3a2e]Mana za střelu = 2 + síla.
Sečti cenu akcí a přičti 1 za každých započatých 100 kroků kódu. Příklady najdeš v Příručce.[/color]"""


func open(slot := -1) -> void:
	if slot >= 0:
		_slot = slot
	visible = true
	get_tree().paused = true
	code_panel.flags = GameState.feature_flags()
	code_panel.python_mode = GameState.coding_language == "python"
	code_panel.language = GameState.language
	code_panel.statement_limit = GameState.wand_statement_limit()
	code_panel.refresh_palette()
	_show_compact_api = false
	_fit_window()
	select_slot(_slot)
	code_panel.editor.grab_focus()


func close() -> void:
	if is_instance_valid(_range) and _range.visible:
		_range.close()
	visible = false
	get_tree().paused = false
	closed.emit()


func select_slot(i: int) -> void:
	_slot = i
	var types := SpellRules.slot_types(GameState.wand_tier)
	for j in _slot_buttons.size():
		_slot_buttons[j].button_pressed = j == i
		_slot_buttons[j].disabled = j >= types.size()
		_slot_buttons[j].text = " %d %s " % [j + 1, SpellRules.type_name(types[j]) if j < types.size() else "—"]
	var s: SpellData = GameState.grimoire[i]
	var draft: Dictionary = {} if Tutorial.active else GameState.spell_drafts.get(str(i), {})
	_loading = true
	_name_edit.text = str(draft.get("name", s.name))
	var tut := Tutorial.editor_config() if Tutorial.active else {}
	if not tut.is_empty() and i == 0:
		# prolog: zamčený kód s okénky (DESIGN_ONBOARDING §3); rozpracovaná verze zůstane
		code_panel.set_template(tut.template)
		if s.code != code_panel.get_code():
			code_panel.type_text(s.code)
		code_panel.set_variables_visible(tut.variables)
	else:
		code_panel.set_code(str(draft.code) if draft.has("code") else (s.code if not s.is_empty() else _empty_spell()))
		code_panel.set_variables_visible(not Tutorial.active)
	code_panel.refresh_palette()
	for j in _slot_buttons.size():
		if Tutorial.active and j > 0:
			_slot_buttons[j].disabled = true
	_name_edit.editable = not Tutorial.active
	_loading = false
	_show_status()
	refresh_summary()


## D-175: rozepsaný kód (i jméno) se pamatuje pro každý slot zvlášť – přepnutí slotu, Esc ani uložení hry ho nesmaže.
func _empty_spell() -> String:
	return "def cast(me, world):\n    pass\n" if GameState.coding_language == "python" else EMPTY_SPELL


func _remember_draft() -> void:
	if _loading or Tutorial.active or _slot >= GameState.grimoire.size():
		return
	var s: SpellData = GameState.grimoire[_slot]
	var saved_code := s.code if not s.is_empty() else _empty_spell()
	var code := code_panel.get_code()
	var name_now := _name_edit.text
	if code == saved_code and name_now == s.name:
		GameState.spell_drafts.erase(str(_slot))
	else:
		GameState.spell_drafts[str(_slot)] = {"name": name_now, "code": code}
	_show_status()


func has_draft() -> bool:
	return GameState.spell_drafts.has(str(_slot))


## Zahodí rozepsané změny slotu a vrátí uloženou verzi.
func revert_draft() -> void:
	GameState.spell_drafts.erase(str(_slot))
	select_slot(_slot)


func _show_status() -> void:
	var base := "Fáze jazyka %d · hůlka: %s" % [GameState.language_phase, GameState.tier_info(GameState.wand_tier).name_cs]
	if has_draft():
		base += "  ·  rozepsané, neuložené" if Loc.language == "cs" else "  ·  unsaved draft"
	_info.text = base
	_info.tooltip_text = ""


## Suchý běh aktuálního kódu → živý řádek s typem, silou, cooldownem a manou (DESIGN 3.10.3).
func refresh_summary() -> String:
	_preview.code = code_panel.get_code()
	_preview.compile(GameState.feature_flags(), GameState.language)
	var limit := GameState.wand_statement_limit()
	if not _preview.ok:
		_summary.text = "Typ: —  |  kouzlo obsahuje chyby  |  Řádky %d/%d" % [_preview.statements, limit]
		_summary.tooltip_text = ""
		return _summary.text
	_summary.text = _preview.summary(limit)
	var a := _preview.analysis
	var mage := get_tree().get_first_node_in_group("player") as Player
	if mage and a.get("ok", false) and not a.get("power_was_limited", false):
		_summary.text += ("  |  Máš %d/%d many" if Loc.language == "cs" else "  |  Mana available %d/%d") % [int(mage.mana), mage.max_mana]
	_summary.text += ("  |  Limit střely %d" if Loc.language == "cs" else "  |  Shot limit %d") % GameState.wand_power_limit()
	var tip := SpellRules.explain(a.get("type", "reflex"), a.get("stats", {})) if a.get("ok", false) else ""
	if a.get("power_was_limited", false):
		_summary.text += "\n" + str(a.power_error)
		tip += "\n" + str(a.power_error)
	if GameState.magic() > 0.0:
		tip += "\nMagie %d: všechny efekty navíc ×%s." % [int(GameState.magic()), str(snappedf(Balance.magic_scale(GameState.magic()), 0.01)).replace(".", ",")]
	if str(a.get("invalid", "")) != "":
		_summary.text += "  |  ⚠ neplatné"
		tip += "\n" + str(a.invalid)
	var slot_type: String = SpellRules.slot_types(GameState.wand_tier)[_slot] if _slot < GameState.wand_slot_count() else "reflex"
	if a.get("ok", false) and not SpellRules.slot_allows(slot_type, a.type):
		_summary.text += "  |  ⚠ slot je jen pro %s" % SpellRules.type_name(slot_type)
	_summary.tooltip_text = tip
	return _summary.text


func summary_text() -> String:
	return _summary.text


## Uloží kouzlo do slotu. Kouzlo s chybou se uloží, ale nepůjde seslat; přes limit se neuloží.
func save() -> bool:
	var r := code_panel.compile_now()
	if r.get("over_limit", false):
		_info.text = "Nelze uložit: překročen limit příkazů hůlky."
		return false
	if _preview.ok and _preview.analysis.get("power_was_limited", false):
		_info.text = "Nelze uložit: " + str(_preview.analysis.power_error) if Loc.language == "cs" else "Cannot save: " + str(_preview.analysis.power_error)
		return false
	GameState.set_spell(_slot, _name_edit.text.strip_edges() if _name_edit.text.strip_edges() != "" else "Kouzlo %d" % (_slot + 1), code_panel.get_code())
	GameState.spell_drafts.erase(str(_slot))
	_loading = true
	_name_edit.text = GameState.grimoire[_slot].name
	_loading = false
	var path := GrimoireExport.export_files()
	_info.text = "Uloženo." if r.ok else "Uloženo s chybami – kouzlo nepůjde seslat."
	var filename := "grimoar.py" if GameState.coding_language == "python" else "grimoar.cpp"
	_info.text += (" Exportováno do %s." if path != "" else " Export do %s se nepovedl.") % filename if Loc.language == "cs" \
		else (" Exported to %s." if path != "" else " Export to %s failed.") % filename
	_info.tooltip_text = path
	code_panel.remember()
	saved.emit(_slot)
	return true


func open_field_practice(trial: String) -> void:
	open(0)
	var example := "void cast(Mage& me, World& world) {\n    if (me.mana() >= 20) me.shoot(Element::Fire, me.facing(), 5);\n}\n"
	if trial == "beacons":
		example = "void cast(Mage& me, World& world) {\n    int sila = 0;\n    for (int i = 1; i <= 3; i++) sila += i;\n    me.shoot(Element::Fire, me.facing(), sila);\n}\n"
	if GameState.coding_language == "python":
		example = "def cast(me, world):\n    if me.mana() >= 20:\n        me.shoot(Element.FIRE, me.facing(), 5)\n"
		if trial == "beacons":
			example = "def cast(me, world):\n    sila = 0\n    for i in range(1, 4):\n        sila += i\n    me.shoot(Element.FIRE, me.facing(), sila)\n"
	_open_range(example)


func _open_range(example := "") -> void:
	if not is_instance_valid(_range):
		_range = SpellRange.new()
		_range.closed.connect(func(): code_panel.editor.grab_focus())
		add_child(_range)
	var candidate := code_panel.get_code() if example.is_empty() else example
	_range.begin(candidate, GameState.grimoire[_slot].code, _slot, not example.is_empty())


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		if event.is_action_pressed("open_editor") and not get_tree().paused:
			open()
			get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed:
		if event.keycode == KEY_ESCAPE:
			close()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_S and event.ctrl_pressed:
			save()
			get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	# Ctrl+S / Esc i když má fokus CodeEdit
	if is_instance_valid(_range) and _range.visible:
		return
	if visible and event is InputEventKey and event.pressed:
		if event.keycode == KEY_S and event.ctrl_pressed:
			save()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_ESCAPE:
			close()
			get_viewport().set_input_as_handled()
