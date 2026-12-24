class_name BuildEditor
extends GameWindow
## Oltář Sebe (DESIGN 3.8): editor funkce Stats build() s živým přehledem bodů, ceny a výsledných vlastností.

signal build_applied

var code_panel: CodePanel
var _table: RichTextLabel
var _apply: Button
var _status: Label
var _bonus_label: Label
var _mana_regen_label: Label
var _bonus_buttons: Array[Button] = []
var _split: BoxContainer
var _table_box: PanelContainer
var last_eval: Dictionary = {}
var _draft := ""                ## rozepsaný build, který hráč ještě nevtělil


func _init(as_page := false) -> void:
	super("Statistiky postavy", "book", Vector2(1620, 930), as_page)
	visibility_changed.connect(_keep_draft)
	var cs := Loc.language == "cs"
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(scroll)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 12)
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_child(content)
	var intro_text := ""
	if GameState.coding_language == "python":
		intro_text = "Funkce build() vrací slovník s body vlastností." if cs else "The build() function returns a dictionary of stat points."
	else:
		intro_text = ("Tlačítka + utrácejí body za úrovně. Další vlastnosti můžeš nastavit funkcí Stats build(), která smí číst level()." if cs
			else "The + buttons spend level points. You can set further stats with the Stats build() function, which may read level().")
	var intro := label(intro_text)
	intro.add_theme_color_override("font_color", UiTheme.DIM)
	content.add_child(intro)
	var points := HFlowContainer.new()
	points.add_theme_constant_override("h_separation", 32)
	content.add_child(points)
	_bonus_label = Label.new()
	_bonus_label.add_theme_color_override("font_color", UiTheme.ACCENT)
	points.add_child(_bonus_label)
	_mana_regen_label = Label.new()
	points.add_child(_mana_regen_label)
	var bonuses := HFlowContainer.new()
	content.add_child(bonuses)
	for entry in [["hp", "Životy", "Health"], ["speed", "Rychlost", "Speed"], ["magic", "Magie", "Magic"], ["mana", "Mana", "Mana"],
			["regen", "Regenerace many", "Mana regen"]]:
		var button := Button.new()
		button.text = "+ " + str(entry[1 if cs else 2])
		button.pressed.connect(_add_level_point.bind(entry[0]))
		bonuses.add_child(button)
		_bonus_buttons.append(button)
	_split = BoxContainer.new()
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_theme_constant_override("separation", 12)
	content.add_child(_split)
	code_panel = CodePanel.new()
	code_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.custom_minimum_size.y = 360.0
	code_panel.entry_function = "build"
	code_panel.compiled.connect(func(_r): refresh())
	_split.add_child(code_panel)
	_table_box = PanelContainer.new()
	_table_box.add_theme_stylebox_override("panel", UiTheme.section_style())
	_split.add_child(_table_box)
	_table = RichTextLabel.new()
	_table.bbcode_enabled = true
	_table.fit_content = true
	_table.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_table.add_theme_color_override("default_color", UiTheme.TEXT)
	_table_box.add_child(_table)
	scroll.resized.connect(func(): _arrange(scroll.size.x))
	var buttons := HFlowContainer.new()
	buttons.add_theme_constant_override("h_separation", 12)
	content.add_child(buttons)
	_apply = Button.new()
	_apply.text = "Vtělit build" if cs else "Apply build"
	UiTheme.make_primary(_apply)
	_apply.pressed.connect(apply_build)
	buttons.add_child(_apply)
	for ex in ["tank", "runner", "mage"]:
		if GameState.coding_language == "python":
			break
		var b := Button.new()
		b.text = {"tank": "Vzor: tank", "runner": "Vzor: běžec", "mage": "Vzor: mág"}[ex] if cs else {
			"tank": "Sample: tank", "runner": "Sample: runner", "mage": "Sample: mage"}[ex]
		b.pressed.connect(func(): code_panel.set_code(Balance.build.examples[ex]); refresh())
		buttons.add_child(b)
	_status = label("")
	_status.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_status)


func _ready() -> void:
	super()


func _fit_window() -> void:
	fit_panel(Vector2(1000, 640))


## Vedle editoru se tabulka vejde jen v širším okně, jinak jde pod něj.
func _arrange(width: float) -> void:
	_split.vertical = width < 1000.0
	_table_box.custom_minimum_size.x = 0.0 if _split.vertical else 580.0


func _add_level_point(stat: String) -> void:
	if BuildSystem.spend_level_point(stat):
		_status.text = ("Bod přidán." if Loc.language == "cs" else "Point added.")
	else:
		_status.text = ("Bod nelze přidat. Zkontroluj rozpočet a strop vlastnosti." if Loc.language == "cs" else "Cannot add the point. Check the budget and the stat cap.")
	refresh()


## Rozepsaný build přežije odchod do jiného oddílu.
func _keep_draft() -> void:
	if not is_visible_in_tree():
		_draft = code_panel.get_code() if code_panel.get_code() != GameState.build_code else ""


func open_altar() -> void:
	open()


func _on_open() -> void:
	code_panel.python_mode = GameState.coding_language == "python"
	code_panel.flags = {"phase": GameState.language_phase, "api": ["level"]}
	code_panel.language = GameState.language
	code_panel.set_code(GameState.build_code if _draft.is_empty() else _draft)
	_status.text = ""
	refresh()
	code_panel.editor.grab_focus()


func refresh() -> Dictionary:
	last_eval = BuildSystem.evaluate(code_panel.get_code())
	_table.text = format_table(last_eval)
	_refresh_mana_regen()
	_apply.disabled = not last_eval.ok
	var free := GameState.unspent_level_stat_points()
	_bonus_label.text = ("Volné body za úroveň: %d" if Loc.language == "cs" else "Free level points: %d") % free
	for button in _bonus_buttons:
		button.disabled = free == 0
	return last_eval


func _refresh_mana_regen() -> void:
	var player := get_tree().get_first_node_in_group("player") as Player if is_inside_tree() else null
	var base := float(GameState.player_stats.get("regen", Balance.build.stats.regen.base))
	var rate := player.mana_regen if player else BuildSystem.mana_regen_per_second(base)
	var caption := "Aktuální regenerace many" if Loc.language == "cs" else "Current mana regeneration"
	_mana_regen_label.text = "%s · %s" % [caption, _mana_per_second(rate)]


func _mana_per_second(rate: float) -> String:
	var amount := "%.1f" % rate
	return "%s many/s" % amount.replace(".", ",") if Loc.language == "cs" else "%s mana/s" % amount


## Přehled: současné vlastnosti, stav po vtělení buildu z editoru a cena bodů.
func format_table(r: Dictionary) -> String:
	var cs := Loc.language == "cs"
	var dim := UiTheme.DIM.to_html(false)
	var good := UiTheme.OK.to_html(false)
	var bad := UiTheme.ERROR.to_html(false)
	var lines: Array[String] = []
	var over := int(r.cost) > int(r.available)
	lines.append("%s: [color=#%s]%d / %d[/color]" % ["Body pro build" if cs else "Build points", bad if over else good, int(r.cost), int(r.available)])
	lines.append("")
	var names := {"hp": "Životy" if cs else "Health", "speed": "Rychlost" if cs else "Speed", "magic": "Magie" if cs else "Magic",
		"mana": "Mana", "regen": "Regen"}
	var final_keys := {"hp": "max_hp", "speed": "speed", "magic": "magic", "mana": "max_mana", "regen": "regen"}
	var cfg: Dictionary = Balance.build.stats
	var now: Dictionary = GameState.player_stats if not GameState.player_stats.is_empty() else BuildSystem.final_stats({})
	var table := "[table=5]"
	for head in (["Vlastnost", "Teď", "Nově", "Body", "Cena"] if cs else ["Stat", "Now", "New", "Points", "Cost"]):
		table += _cell("[color=#%s]%s[/color]" % [dim, head])
	var changes: Array[String] = []
	var capped_any := false
	for k in BuildSystem.STATS:
		var pts := int(r.points.get(k, 0))
		var bonus := int(GameState.level_stat_points.get(k, 0))
		var before := float(now.get(final_keys[k], cfg[k].base))
		var after := float(r.final.get(final_keys[k], cfg[k].base)) if not r.final.is_empty() else before
		var capped: bool = not r.final.is_empty() and after >= float(cfg[k].cap)
		capped_any = capped_any or capped
		var diff := snappedf(after - before, 0.1)
		var color := UiTheme.TEXT.to_html(false) if is_zero_approx(diff) else (good if diff > 0 else bad)
		table += _cell(str(names[k]))
		table += _cell(_stat_value(k, before))
		table += _cell("[color=#%s]%s%s[/color]" % [color, _stat_value(k, after), "*" if capped else ""])
		table += _cell("%d + %d" % [pts, bonus] if bonus > 0 else str(pts))
		table += _cell(str(BuildSystem.point_cost(maxi(pts, 0))))
		if not is_zero_approx(diff):
			var amount := ("+" if diff > 0 else "") + str(diff).trim_suffix(".0")
			changes.append("[color=#%s]%s %s[/color]" % [color, names[k], amount.replace(".", ",") if cs else amount])
	lines.append(table + "[/table]")
	lines.append("")
	if not changes.is_empty():
		lines.append("%s: %s" % ["Změna po vtělení" if cs else "Change after applying", ", ".join(changes)])
	if capped_any:
		lines.append("[color=#%s]* %s[/color]" % [dim, "strop vlastnosti" if cs else "stat cap"])
	if not r.final.is_empty():
		var m := float(r.final.magic)
		var scale_text := str(snappedf(Balance.magic_scale(m), 0.01))
		lines.append(("Magie %d → efekty ×%s, vybavení +%d řádků" if cs else "Magic %d → effects ×%s, gear +%d lines")
			% [int(m), scale_text.replace(".", ",") if cs else scale_text, Balance.extra_item_lines(m)])
	for e in r.errors:
		lines.append("[color=#%s]! %s[/color]" % [bad, str(e).replace("[", "[lb]")])
	if r.ok:
		lines.append("[color=#%s]%s[/color]" % [good, "Build je platný." if cs else "The build is valid."])
	lines.append("\n[color=#%s]%s[/color]" % [dim, "Cena bodů do jedné vlastnosti: 1.–5. bod po 1, 6.–10. po 2, 11.–15. po 3, dál po 4. Za každou úroveň +3 body."
		if cs else "Cost of points in one stat: 1 each for points 1–5, 2 for 6–10, 3 for 11–15, then 4. Each level gives +3 points."])
	return "\n".join(lines)


func _cell(text: String) -> String:
	return "[cell padding=0,2,12,2]%s[/cell]" % text


func _stat_value(stat: String, value: float) -> String:
	if stat == "regen":
		return _mana_per_second(BuildSystem.mana_regen_per_second(value))
	var shown := str(snappedf(value, 0.1)).trim_suffix(".0")
	return shown.replace(".", ",") if Loc.language == "cs" else shown


func apply_build() -> bool:
	var r := refresh()
	if not r.ok:
		return false
	GameState.build_code = code_panel.get_code()
	_draft = ""
	BuildSystem.apply(r)
	_refresh_mana_regen()
	build_applied.emit()
	Audio.play_sfx("level_up", -4.0)
	_status.text = ("Build vtělen." if Loc.language == "cs" else "Build applied.")
	GameState.autosave()
	return true
