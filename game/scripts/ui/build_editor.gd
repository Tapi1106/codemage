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
var last_eval: Dictionary = {}


func _init(as_page := false) -> void:
	super("Statistiky postavy", "book", Vector2(1620, 930), as_page)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(scroll)
	var content := VBoxContainer.new()
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_child(content)
	var intro := label("Funkce build() vrací slovník s body vlastností." if GameState.coding_language == "python"
		else "Tlačítka + utrácejí body za úrovně. Další vlastnosti můžeš nastavit funkcí Stats build(), která smí číst level().")
	intro.add_theme_color_override("font_color", UiTheme.TEXT)
	content.add_child(intro)
	_mana_regen_label = label("")
	_mana_regen_label.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_mana_regen_label)
	_bonus_label = Label.new()
	_bonus_label.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_bonus_label)
	var bonuses := HFlowContainer.new()
	content.add_child(bonuses)
	for entry in [["hp", "Životy"], ["speed", "Rychlost"], ["magic", "Magie"], ["mana", "Mana"], ["regen", "Regenerace many" if Loc.language == "cs" else "Mana regen"]]:
		var button := Button.new()
		button.text = "+ " + entry[1]
		button.pressed.connect(_add_level_point.bind(entry[0]))
		bonuses.add_child(button)
		_bonus_buttons.append(button)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.custom_minimum_size.y = 370.0
	split.add_theme_constant_override("separation", 14)
	content.add_child(split)
	code_panel = CodePanel.new()
	code_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	code_panel.entry_function = "build"
	code_panel.compiled.connect(func(_r): refresh())
	split.add_child(code_panel)
	_table = RichTextLabel.new()
	_table.bbcode_enabled = true
	_table.custom_minimum_size = Vector2(390, 0)
	_table.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_table.add_theme_color_override("default_color", UiTheme.INK)
	split.add_child(_table)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	content.add_child(buttons)
	_apply = Button.new()
	_apply.text = ("Vtělit build" if Loc.language == "cs" else "Apply build")
	_apply.pressed.connect(apply_build)
	buttons.add_child(_apply)
	for ex in ["tank", "runner", "mage"]:
		if GameState.coding_language == "python":
			break
		var b := Button.new()
		b.text = {"tank": "Vzor: tank", "runner": "Vzor: běžec", "mage": "Vzor: mág"}[ex]
		b.pressed.connect(func(): code_panel.set_code(Balance.build.examples[ex]); refresh())
		buttons.add_child(b)
	_status = label("")
	_status.add_theme_color_override("font_color", UiTheme.ACCENT)
	buttons.add_child(_status)


func _ready() -> void:
	super()
	if not _embedded:
		resized.connect(_fit_window)
		_fit_window()


func _fit_window() -> void:
	var available := (get_viewport_rect().size - Vector2(36.0, 36.0)).max(Vector2.ONE)
	var factor := clampf(minf(available.x / 1260.0, available.y / 700.0), 0.48, 1.8)
	var target := (available / factor).min(win_size)
	panel.pivot_offset = target / 2.0
	panel.scale = Vector2.ONE * factor
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _add_level_point(stat: String) -> void:
	if BuildSystem.spend_level_point(stat):
		_status.text = ("Bod přidán." if Loc.language == "cs" else "Point added.")
	else:
		_status.text = ("Bod nelze přidat. Zkontroluj rozpočet a strop vlastnosti." if Loc.language == "cs" else "Cannot add the point. Check the budget and the stat cap.")
	refresh()


func open_altar() -> void:
	open()


func _on_open() -> void:
	code_panel.python_mode = GameState.coding_language == "python"
	code_panel.flags = {"phase": GameState.language_phase, "api": ["level"]}
	code_panel.language = GameState.language
	code_panel.set_code(GameState.build_code)
	_status.text = ""
	refresh()
	code_panel.editor.grab_focus()


func refresh() -> Dictionary:
	last_eval = BuildSystem.evaluate(code_panel.get_code())
	_table.text = format_table(last_eval)
	_refresh_mana_regen()
	_apply.disabled = not last_eval.ok
	var free := GameState.unspent_level_stat_points()
	_bonus_label.text = "Volné body za úroveň: %d" % free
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


func format_table(r: Dictionary) -> String:
	var lines: Array[String] = []
	lines.append("[font_size=34][b]Úroveň %d[/b][/font_size]\nBody pro build: [b]%d / %d[/b]" % [GameState.level, int(r.cost), int(r.available)])
	lines.append("")
	var names := {"hp": "Životy", "speed": "Rychlost", "magic": "Magie", "mana": "Mana",
		"regen": "Regenerace many" if Loc.language == "cs" else "Mana regeneration"}
	var final_keys := {"hp": "max_hp", "speed": "speed", "magic": "magic", "mana": "max_mana", "regen": "regen"}
	var cfg: Dictionary = Balance.build.stats
	lines.append("[b]Vlastnost · body · cena[/b]")
	for k in BuildSystem.STATS:
		var pts := int(r.points.get(k, 0))
		var bonus := int(GameState.level_stat_points.get(k, 0))
		var val = r.final.get(final_keys[k], cfg[k].base) if not r.final.is_empty() else cfg[k].base
		var capped: bool = not r.final.is_empty() and float(val) >= float(cfg[k].cap)
		var point_text := "%d + %d" % [pts, bonus] if bonus > 0 else str(pts)
		var total := str(snappedf(float(val), 0.1)).replace(".", ",")
		if k == "regen":
			total = _mana_per_second(BuildSystem.mana_regen_per_second(float(val)))
		lines.append("[b]%s[/b] %s%s  ·  %s b. / %d" % [
			names[k], total, " (strop)" if capped else "", point_text, BuildSystem.point_cost(maxi(pts, 0))])
	lines.append("")
	if not r.final.is_empty():
		var m := float(r.final.magic)
		lines.append("Magie %d → efekty ×%s, vybavení +%d řádků" % [int(m), str(snappedf(Balance.magic_scale(m), 0.01)).replace(".", ","), Balance.extra_item_lines(m)])
	for e in r.errors:
		lines.append("[color=#7a1f2b]⚠ %s[/color]" % str(e).replace("[", "[lb]"))
	if r.ok:
		lines.append("[color=#2f6b3a]Build je platný.[/color]")
	lines.append("\n[color=#6b3a2e]Cena bodů do jedné vlastnosti: 1.–5. bod po 1, 6.–10. po 2, 11.–15. po 3, dál po 4. Za každou úroveň +3 body.[/color]")
	return "\n".join(lines)


func apply_build() -> bool:
	var r := refresh()
	if not r.ok:
		return false
	GameState.build_code = code_panel.get_code()
	BuildSystem.apply(r)
	_refresh_mana_regen()
	build_applied.emit()
	Audio.play_sfx("level_up", -4.0)
	_status.text = ("Build vtělen." if Loc.language == "cs" else "Build applied.")
	GameState.autosave()
	return true
