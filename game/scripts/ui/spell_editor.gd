class_name SpellEditor
extends Control
## Grimoár: editor kouzel ve 4 rychlých slotech. Otevírá se klávesou Tab, hra se pozastaví.

const SpellRange = preload("res://scripts/ui/spell_range.gd")

signal closed
signal saved(slot: int)

var code_panel: CodePanel
var _panel: PanelContainer
var _main_column: VBoxContainer
var _slots_column: VBoxContainer
var _api_button: Button
var _api_back: Button
var _api_column: VBoxContainer
var _show_compact_api := false
var _name_edit: LineEdit
var _slot_buttons: Array = []
var _slot := 0
var _info: Label                 ## zprávy (rozepsané, uloženo, přehrání)
var _wand: Label                 ## hůlka a fáze jazyka pod sloty
var _revert_button: Button
var _save_button: Button
var _summary: Label              ## „Typ: Rituál (cyklus, 8 iterací) | Síla ×1,6 | Cooldown 3,4 s | Mana 22 | Řádky 5/8“
var _preview := SpellData.new()
var _range: GameWindow
var _recipes: GameWindow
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
	_panel.add_theme_stylebox_override("panel", UiTheme.frame_style())
	add_child(_panel)
	# D-193: tři sloupce – sloty vlevo, kód uprostřed, nápověda vpravo; dole jedna lišta akcí
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 20)
	_panel.add_child(root)

	var slots := VBoxContainer.new()
	_slots_column = slots
	slots.name = "Slots"
	slots.custom_minimum_size.x = 250
	slots.add_theme_constant_override("separation", 6)
	root.add_child(slots)
	var title := Label.new()
	title.text = "Grimoár" if Loc.language == "cs" else "Grimoire"
	title.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	slots.add_child(title)
	var rule := ColorRect.new()
	rule.color = Color(UiTheme.ACCENT, 0.35)
	rule.custom_minimum_size = Vector2(0, 2)
	slots.add_child(rule)
	for i in GameState.SLOT_COUNT:
		var b := Button.new()
		b.name = "Slot%d" % i
		b.toggle_mode = true
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(0, 74)
		b.clip_text = true
		b.expand_icon = false
		b.focus_mode = Control.FOCUS_ALL
		b.pressed.connect(select_slot.bind(i))
		slots.add_child(b)
		_slot_buttons.append(b)
	var grow := Control.new()
	grow.size_flags_vertical = Control.SIZE_EXPAND_FILL
	slots.add_child(grow)
	_wand = _note_label(UiTheme.DIM)
	_wand.custom_minimum_size = Vector2(120, 0)
	slots.add_child(_wand)

	var left := VBoxContainer.new()
	_main_column = left
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 6)
	root.add_child(left)

	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	left.add_child(header)
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = "jméno kouzla" if Loc.language == "cs" else "spell name"
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_edit.custom_minimum_size.x = 150.0
	header.add_child(_name_edit)
	_name_edit.text_changed.connect(func(_t): _remember_draft())
	_api_button = Button.new()
	_api_button.text = "Nápověda" if Loc.language == "cs" else "Help"
	_api_button.focus_mode = Control.FOCUS_ALL
	_api_button.pressed.connect(func(): _show_compact_api = true; _fit_window())
	header.add_child(_api_button)
	var close_x := Button.new()
	close_x.name = "Close"
	close_x.icon = UiTheme.icon("widgets", 7, 2)
	close_x.theme_type_variation = "IconButton"
	close_x.tooltip_text = "Zavřít (Esc)" if Loc.language == "cs" else "Close (Esc)"
	close_x.focus_mode = Control.FOCUS_NONE
	close_x.pressed.connect(close)
	header.add_child(close_x)

	code_panel = CodePanel.new()
	code_panel.entry_function = "cast"
	code_panel.check_elements = true
	code_panel.trace_provider = CodePanel.spell_trace
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.compiled.connect(func(_r): refresh_summary())
	left.add_child(code_panel)
	code_panel.editor.text_changed.connect(_remember_draft)
	code_panel.editor.wrap_mode = TextEdit.LINE_WRAPPING_NONE
	code_panel.status.visible = false   # stav kompilace je v jednom stavovém řádku dole

	_summary = _note_label(UiTheme.TEXT)
	_summary.name = "Summary"
	_summary.mouse_filter = Control.MOUSE_FILTER_STOP
	left.add_child(_summary)
	_info = _note_label(UiTheme.WARN)
	left.add_child(_info)

	# vlevo vedlejší akce, vpravo „Zkusit“ a hlavní „Uložit“ (D-266); v úzkém okně se pravá skupina zalomí celá
	var bar := HFlowContainer.new()
	bar.name = "StatusBar"
	bar.add_theme_constant_override("h_separation", 6)
	bar.add_theme_constant_override("v_separation", 6)
	left.add_child(bar)
	# D-175: Uložit rovnou exportuje .cpp; vedlejší akce jsou tiché, hlavní je jen Uložit
	_revert_button = _bar_button(bar, "Revert", "Vrátit" if Loc.language == "cs" else "Revert", revert_draft,
		"Zahodí rozepsané změny tohoto slotu a vrátí uloženou verzi." if Loc.language == "cs" else "Discard unsaved changes in this slot.")
	_bar_button(bar, "Recipes", "Receptář" if Loc.language == "cs" else "Recipes", _open_recipes,
		"Uložené recepty kouzel." if Loc.language == "cs" else "Saved spell recipes.")
	_bar_button(bar, "Replay", "Přehrát seslání" if Loc.language == "cs" else "Replay cast", _replay_cast,
		"Projde poslední seslání ve světě krok za krokem." if Loc.language == "cs" else "Step through your last cast in the world.")
	_bar_button(bar, "Practice", "Střelnice" if Loc.language == "cs" else "Range", _open_range,
		"Vyzkoušej kouzlo na figuríně." if Loc.language == "cs" else "Try the spell on a dummy.")
	var main_actions := HBoxContainer.new()
	main_actions.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	main_actions.alignment = BoxContainer.ALIGNMENT_END
	main_actions.add_theme_constant_override("separation", 12)
	bar.add_child(main_actions)
	var quick := Button.new()
	quick.name = "QuickTest"
	quick.text = "Zkusit (F5)" if Loc.language == "cs" else "Try (F5)"
	quick.focus_mode = Control.FOCUS_NONE
	quick.tooltip_text = "Porovnat rozepsané a uložené kouzlo na jednom nebo dvou terčích." if Loc.language == "cs" else "Compare the draft and saved spell against one or two targets."
	quick.pressed.connect(_open_quick_test)
	main_actions.add_child(quick)
	_save_button = UiTheme.make_primary(Button.new())
	_save_button.name = "Save"
	_save_button.text = "Uložit" if Loc.language == "cs" else "Save"
	_save_button.tooltip_text = "Ctrl+S – uloží a exportuje grimoár" if Loc.language == "cs" else "Ctrl+S – save and export"
	_save_button.custom_minimum_size.x = 150
	_save_button.pressed.connect(save)
	main_actions.add_child(_save_button)

	_api_column = VBoxContainer.new()
	_api_column.name = "Help"
	_api_column.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_api_column.add_theme_constant_override("separation", 6)
	root.add_child(_api_column)
	_api_back = Button.new()
	_api_back.text = "Zpět ke kouzlu" if Loc.language == "cs" else "Back to spell"
	_api_back.pressed.connect(func(): _show_compact_api = false; _fit_window(); code_panel.editor.grab_focus())
	_api_column.add_child(_api_back)
	_api_column.add_child(_build_reference())
	resized.connect(_fit_window)
	_panel.minimum_size_changed.connect(_fit_window, CONNECT_DEFERRED)
	Settings.appearance_changed.connect(_apply_code_size)
	_apply_code_size()


func _note_label(color: Color) -> Label:
	var l := Label.new()
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", color)
	return l


## Tiché vedlejší tlačítko v liště akcí.
func _bar_button(parent: Control, node_name: String, text: String, action: Callable, tip: String) -> Button:
	var b := Button.new()
	b.name = node_name
	b.text = text
	b.tooltip_text = tip
	b.flat = true
	b.focus_mode = Control.FOCUS_ALL
	b.add_theme_color_override("font_color", UiTheme.DIM)
	b.pressed.connect(func(): action.call())
	parent.add_child(b)
	return b


## D-193: nápověda jako hledatelný seznam – klik na položku ji vloží do kódu na místo kurzoru.
func _build_reference() -> Control:
	var box := VBoxContainer.new()
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 4)
	var head := Label.new()
	head.text = "Nápověda" if Loc.language == "cs" else "Reference"
	head.add_theme_color_override("font_color", UiTheme.ACCENT)
	box.add_child(head)
	var search := LineEdit.new()
	search.name = "Search"
	search.placeholder_text = "hledat…" if Loc.language == "cs" else "search…"
	search.clear_button_enabled = true
	box.add_child(search)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_reference_list = VBoxContainer.new()
	_reference_list.name = "Entries"
	_reference_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_reference_list.add_theme_constant_override("separation", 2)
	scroll.add_child(_reference_list)
	search.text_changed.connect(_filter_reference)
	_fill_reference()
	var foot := Label.new()
	foot.text = "Klik = vložit do kódu" if Loc.language == "cs" else "Click = insert into code"
	foot.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	foot.add_theme_color_override("font_color", UiTheme.DIM)
	box.add_child(foot)
	return box


var _reference_list: VBoxContainer


## [skupina, vkládaný text, popis] – podle jazyka kouzel.
func reference_entries() -> Array:
	if GameState.coding_language == "python":
		return [["me", "me.shoot(Element.FIRE, me.facing(), 5, 12)", "výstřel: element, směr, síla, volitelný dosah v metrech"],
			["me", "me.heal(10)", "vyléčení"], ["me", "me.shield(10, 1.0)", "štít: síla, sekundy"],
			["me", "me.dash(me.facing())", "úskok"], ["me", "me.hp()", "tvoje životy"], ["me", "me.mana()", "tvoje mana"],
			["me", "me.pos()", "kde stojíš"], ["me", "me.facing()", "kam se díváš"],
			["world", "world.nearest_enemy()", "nejbližší nepřítel (nebo None)"],
			["world", "world.distance(a, b)", "vzdálenost dvou bodů"],
			["enemy", "enemy.pos()", "pozice nepřítele"], ["enemy", "enemy.hp()", "životy nepřítele"],
			["další", "wait(0.2)", "počkej (s)"], ["další", "print(hodnota)", "vypiš"], ["další", "vec2(0, 0)", "bod / směr"]]
	var out: Array = []
	var groups := {"Mage": "me.", "World": "world.", "Enemy": "e->"}
	for group in groups:
		for entry in CodePanel.API_COMPLETIONS[group]:
			out.append([group, str(groups[group]) + str(entry[0]), str(entry[1])])
	for entry in CodePanel.GLOBAL_COMPLETIONS:
		if int(entry[2]) <= GameState.language_phase and str(entry[0]).find("\n") < 0 and str(entry[0]).ends_with(")"):
			out.append(["Ostatní" if Loc.language == "cs" else "Other", str(entry[0]), str(entry[1])])
	for el in CodePanel.ELEMENTS:
		out.append(["Element", "Element::" + str(el[0]), str(el[1])])
	return out


func _fill_reference() -> void:
	for c in _reference_list.get_children():
		c.queue_free()
	var last_group := ""
	for entry in reference_entries():
		if entry[0] != last_group:
			last_group = entry[0]
			var g := Label.new()
			g.name = "Group_" + str(last_group)
			g.text = str(last_group)
			g.add_theme_color_override("font_color", UiTheme.ACCENT)
			_reference_list.add_child(g)
		var b := Button.new()
		b.flat = true
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = str(entry[1])
		b.tooltip_text = str(entry[2])
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.focus_mode = Control.FOCUS_NONE
		b.set_meta("search", (str(entry[1]) + " " + str(entry[2]) + " " + str(entry[0])).to_lower())
		b.pressed.connect(insert_snippet.bind(str(entry[1])))
		_reference_list.add_child(b)


func _filter_reference(query: String) -> void:
	var q := query.strip_edges().to_lower()
	for c in _reference_list.get_children():
		if c is Button:
			c.visible = q.is_empty() or str(c.get_meta("search", "")).contains(q)
		else:
			c.visible = q.is_empty()


## Vloží text do kódu na místo kurzoru (klik v nápovědě).
func insert_snippet(text: String) -> void:
	code_panel.insert_snippet(text)
	if _show_compact_api:   # nápověda překrývala kód – po vložení ať je vidět, co přibylo
		_show_compact_api = false
		_fit_window()
		code_panel.editor.grab_focus()


func _apply_code_size() -> void:
	code_panel.editor.add_theme_font_size_override("font_size", Settings.grimoire_font_size)
	_fit_window()


## Místo pro nejdelší řádek z úvodních kouzel i s číslem řádku, posuvníkem a okraji okna.
func _code_line_width() -> float:
	var font := code_panel.editor.get_theme_font("font")
	var line := "    me.shoot(Element::Fire, me.facing(), sila);"
	return font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, Settings.grimoire_font_size).x + 150.0


func _fit_window() -> void:
	var viewport_size := get_viewport_rect().size
	# D-266: písmo se zvětšuje jen celočíselně; teprve v příliš malé ploše se okno zmenší celé
	var usable := (viewport_size - Vector2(24, 24)).max(Vector2.ONE)
	var scale_factor := minf(usable.x / 760.0, usable.y / 620.0)
	if scale_factor >= 1.0:
		scale_factor = maxf(1.0, floorf(minf(viewport_size.x / 1920.0, viewport_size.y / 1080.0)))
	var outer_margin := Vector2(12.0, 12.0) * scale_factor
	var panel_size := (viewport_size - 2.0 * outer_margin).max(Vector2.ONE) / scale_factor
	var slots_width := clampf(panel_size.x * 0.18, 240.0, 260.0)
	var api_width := clampf(panel_size.x * 0.26, 320.0, 440.0)
	# Nápověda stojí vedle kódu, jen když se do něj pořád vejde celý běžný řádek; jinak je pod tlačítkem
	var compact := panel_size.x - slots_width - api_width < _code_line_width() or panel_size.x < 1050.0
	var allow_api := not Tutorial.active
	_panel.position = outer_margin
	_panel.scale = Vector2.ONE * scale_factor
	_api_column.custom_minimum_size.x = 0.0 if compact else api_width
	_slots_column.visible = _main_column.visible if compact else true
	_slots_column.custom_minimum_size.x = slots_width
	_api_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL if compact else Control.SIZE_FILL
	_api_button.visible = compact and allow_api
	_api_back.visible = compact
	_main_column.visible = not (compact and allow_api and _show_compact_api)
	_slots_column.visible = _main_column.visible
	_api_column.visible = allow_api and (not compact or _show_compact_api)
	code_panel.diagnostics_view.custom_minimum_size.y = clampf(panel_size.y * 0.16, 80.0, 140.0)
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
 me.shoot(Element e, Vec2 dir, int power, double range)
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
	if is_instance_valid(_recipes) and _recipes.visible:
		_recipes.close()
	if is_instance_valid(_range) and _range.visible:
		_range.close()
	visible = false
	GameWindow.resume(get_tree())
	closed.emit()


func select_slot(i: int) -> void:
	_slot = i
	var types := SpellRules.slot_types(GameState.wand_tier)
	for j in _slot_buttons.size():
		_slot_buttons[j].button_pressed = j == i
		_slot_buttons[j].disabled = j >= types.size()
		var spell: SpellData = GameState.grimoire[j] if j < GameState.grimoire.size() else null
		var locked := j >= types.size()
		var cs := Loc.language == "cs"
		var keys := Controls.key_caption("cast_%d" % (j + 1))
		if locked:
			_slot_buttons[j].text = ("%s · zamčeno\nlepší hůlka" if cs else "%s · locked\nbetter wand") % keys
			_slot_buttons[j].tooltip_text = "Tenhle slot otevře lepší hůlka." if cs else "A better wand opens this slot."
		else:
			var spell_name := spell.name if spell and not spell.is_empty() else ("volný slot" if cs else "empty slot")
			_slot_buttons[j].text = "%s · %s\n%s" % [keys, SpellRules.type_name(types[j]), spell_name]
			_slot_buttons[j].tooltip_text = "%s\n%s" % [spell_name, "Přepínání slotů: Ctrl+Page Up / Ctrl+Page Down" if cs else "Switch slots: Ctrl+Page Up / Ctrl+Page Down"]
		var icon := AtlasTexture.new()
		icon.atlas = UiTheme.ui_texture("element_icons", 2)
		icon.region = Rect2(Hud.slot_icon(spell, locked) * 32, 0, 32, 32)
		_slot_buttons[j].icon = icon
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
	var cs := Loc.language == "cs"
	var tier: Dictionary = GameState.tier_info(GameState.wand_tier)
	_wand.text = ("Hůlka: %s\nFáze jazyka %d" if cs else "Wand: %s\nLanguage phase %d") % [str(tier.get("name_" + Loc.language, tier.name_cs)), GameState.language_phase]
	_revert_button.disabled = not has_draft()
	_say(("Rozepsané, neuložené změny." if cs else "Draft with unsaved changes.") if has_draft() else "")


## Zpráva pod stavovým řádkem (prázdná se schová).
func _say(text: String, tip := "", color := UiTheme.WARN) -> void:
	_info.text = text
	_info.tooltip_text = tip
	_info.visible = not text.is_empty()
	_info.add_theme_color_override("font_color", color)


## Suchý běh aktuálního kódu → živý řádek s typem, silou, cooldownem a manou (DESIGN 3.10.3).
func refresh_summary() -> String:
	_preview.code = code_panel.get_code()
	_preview.compile(GameState.feature_flags(), GameState.language)
	var limit := GameState.wand_statement_limit()
	if not _preview.ok:
		var errs := code_panel.diagnostics().filter(func(d): return d.severity == "error").size()
		_summary.text = ("✗ chyby: %d  ·  Řádky %d/%d" if Loc.language == "cs" else "✗ errors: %d  ·  Lines %d/%d") % [maxi(errs, 1), _preview.statements, limit]
		_summary.add_theme_color_override("font_color", UiTheme.ERROR)
		_summary.tooltip_text = ""
		return _summary.text
	_summary.add_theme_color_override("font_color", UiTheme.TEXT)
	_summary.text = "✓ " + _preview.summary(limit)
	var a := _preview.analysis
	var tip := SpellRules.explain(a.get("type", "reflex"), a.get("stats", {})) if a.get("ok", false) else ""
	var mage := get_tree().get_first_node_in_group("player") as Player
	if mage and a.get("ok", false) and not a.get("power_was_limited", false):
		tip += ("\nMáš %d/%d many." if Loc.language == "cs" else "\nMana available %d/%d.") % [int(mage.mana), mage.max_mana]
	tip += ("\nLimit síly jedné střely: %d." if Loc.language == "cs" else "\nShot power limit: %d.") % GameState.wand_power_limit()
	if a.get("power_was_limited", false):
		_summary.text = "⚠ " + str(a.power_error) + "  ·  " + _summary.text.trim_prefix("✓ ")
		tip += "\n" + str(a.power_error)
	if GameState.magic() > 0.0:
		tip += ("\nMagie %d: všechny efekty navíc ×%s." if Loc.language == "cs" else "\nMagic %d: all effects also ×%s.") % [int(GameState.magic()), str(snappedf(Balance.magic_scale(GameState.magic()), 0.01)).replace(".", ",")]
	if str(a.get("invalid", "")) != "":
		_summary.text += "  ·  ⚠ neplatné" if Loc.language == "cs" else "  ·  ⚠ not allowed"
		tip += "\n" + str(a.invalid)
	var slot_type: String = SpellRules.slot_types(GameState.wand_tier)[_slot] if _slot < GameState.wand_slot_count() else "reflex"
	if a.get("ok", false) and not SpellRules.slot_allows(slot_type, a.type):
		_summary.text += ("  ·  ⚠ slot je jen pro %s" if Loc.language == "cs" else "  ·  ⚠ this slot only takes %s") % SpellRules.type_name(slot_type)
	_summary.tooltip_text = tip
	return _summary.text


## D-194: rychlé „zkusit seslat“ – suchý běh na figuríně bez otevírání Střelnice.
func _open_quick_test() -> void:
	quick_test()
	_open_range()


func quick_test() -> String:
	var mage := get_tree().get_first_node_in_group("player") as Player if is_inside_tree() else null
	var mana := int(mage.mana) if mage else 100
	var r: Dictionary = SpellRange.measure(code_panel.get_code(), _slot, 6.0, 0, mana)
	var cs := Loc.language == "cs"
	var text := str(r.get("message", ""))
	if r.has("hits"):
		text = ("Zkouška: %d/%d zásahů · poškození %d · mana %d · seslání %.2f s" if cs else "Test: %d/%d hits · damage %d · mana %d · cast %.2f s") % [
			r.hits, r.shots, r.damage, r.cost, r.cast_time]
		if int(r.shots) == 0:
			text += "  ·  nic nevystřelilo" if cs else "  ·  nothing was fired"
	_summary.text = text
	_summary.tooltip_text = text
	_summary.add_theme_color_override("font_color", UiTheme.OK if int(r.get("hits", 0)) > 0 else UiTheme.WARN)
	return text


func _open_recipes() -> void:
	if not is_instance_valid(_recipes):
		var cs := Loc.language == "cs"
		_recipes = SmallWindow.new("Receptář kouzel" if cs else "Spell recipes", "book", Vector2(720, 430))
		_recipes.pauses = false
		add_child(_recipes)
		var recipes := OptionButton.new()
		_recipes.body.add_child(recipes)
		var title := LineEdit.new()
		title.max_length = 48
		title.placeholder_text = "Název receptu" if cs else "Recipe name"
		_recipes.body.add_child(title)
		var status := _recipes.label("")
		status.add_theme_color_override("font_color", UiTheme.DIM)
		_recipes.body.add_child(status)
		var refresh := func():
			recipes.clear()
			var names := GameState.spell_recipes.keys()
			names.sort()
			for name in names:
				recipes.add_item(name)
		var store := Button.new()
		store.text = "Přidat nový recept" if cs else "Add new recipe"
		store.pressed.connect(func():
			var name := title.text.strip_edges()
			if name.is_empty() or GameState.spell_recipes.has(name) or GameState.spell_recipes.size() >= 40:
				status.text = "Zadej nový název. Nejvýše 40 receptů." if cs else "Use a new name. Limit: 40 recipes."
				return
			GameState.spell_recipes[name] = code_panel.get_code()
			GameState.autosave()
			refresh.call()
			status.text = "Recept uložen." if cs else "Recipe saved.")
		_recipes.body.add_child(store)
		var restore: Button = UiTheme.make_primary(Button.new())
		restore.text = "Použít recept jako koncept" if cs else "Use recipe as draft"
		restore.pressed.connect(func():
			if recipes.selected < 0:
				return
			var name := recipes.get_item_text(recipes.selected)
			_name_edit.text = name
			code_panel.set_code(GameState.spell_recipes[name])
			_remember_draft()
			_recipes.close())
		_recipes.body.add_child(restore)
		_recipes.visibility_changed.connect(func():
			if _recipes.visible:
				title.text = _name_edit.text
				status.text = ""
				refresh.call())
	_recipes.open()


## Malé okno nad grimoárem: nezvětšuje se, jen se zmenší, když se nevejde.
class SmallWindow extends GameWindow:
	func _fit_window() -> void:
		var usable := (get_viewport_rect().size - Vector2(32, 32)).max(Vector2.ONE)
		var factor := minf(1.0, minf(usable.x / win_size.x, usable.y / win_size.y))
		panel.pivot_offset = win_size * 0.5
		panel.scale = Vector2.ONE * factor
		Hud.place(panel, Control.PRESET_CENTER, -win_size * 0.5, win_size)


func _replay_cast() -> void:
	var mage := get_tree().get_first_node_in_group("player") as Player
	var replay: Dictionary = mage.caster.last_replay if mage else {}
	if replay.is_empty():
		_say("Nejdřív sešli kouzlo ve světě." if Loc.language == "cs" else "Cast a spell in the world first.")
		return
	if replay.code != code_panel.get_code():
		_say(("Přepni na nezměněný kód kouzla ze slotu %d." if Loc.language == "cs" else "Open the unchanged spell from slot %d.") % (replay.slot + 1))
		return
	code_panel.replay_recording(replay.run)
	var outcomes: Array = replay.get("outcomes", [])
	var told := str(replay.summary) + (" · " + " · ".join(outcomes) if not outcomes.is_empty() else "")
	_say(told, told, UiTheme.TEXT)


func summary_text() -> String:
	return _summary.text


## Uloží kouzlo do slotu. Kouzlo s chybou se uloží, ale nepůjde seslat; přes limit se neuloží.
func save() -> bool:
	var r := code_panel.compile_now()
	if r.get("over_limit", false):
		_say("Nelze uložit: překročen limit příkazů hůlky." if Loc.language == "cs" else "Cannot save: the wand statement limit is exceeded.", "", UiTheme.ERROR)
		return false
	if _preview.ok and _preview.analysis.get("power_was_limited", false):
		_say(("Nelze uložit: " if Loc.language == "cs" else "Cannot save: ") + str(_preview.analysis.power_error), "", UiTheme.ERROR)
		return false
	GameState.set_spell(_slot, _name_edit.text.strip_edges() if _name_edit.text.strip_edges() != "" else "Kouzlo %d" % (_slot + 1), code_panel.get_code())
	GameState.spell_drafts.erase(str(_slot))
	_loading = true
	_name_edit.text = GameState.grimoire[_slot].name
	_loading = false
	var path := GrimoireExport.export_files()
	var told := "Uloženo." if r.ok else "Uloženo s chybami – kouzlo nepůjde seslat."
	var filename := "grimoar.py" if GameState.coding_language == "python" else "grimoar.cpp"
	told += (" Exportováno do %s." if path != "" else " Export do %s se nepovedl.") % filename if Loc.language == "cs" \
		else (" Exported to %s." if path != "" else " Export to %s failed.") % filename
	_say(told, path, UiTheme.OK if r.ok and path != "" else UiTheme.WARN)
	_revert_button.disabled = true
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
	if (is_instance_valid(_range) and _range.visible) or (is_instance_valid(_recipes) and _recipes.visible):
		return
	if visible and event is InputEventKey and event.pressed:
		if event.keycode == KEY_S and event.ctrl_pressed:
			save()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_ESCAPE:
			close()
			get_viewport().set_input_as_handled()
		elif event.ctrl_pressed and event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
			var count := GameState.wand_slot_count()
			if count > 0:
				select_slot(posmod(_slot + (-1 if event.keycode == KEY_PAGEUP else 1), count))
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_F5:
			_open_quick_test()
			get_viewport().set_input_as_handled()
