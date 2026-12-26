class_name Journal
extends GameWindow
## Deník úkolů, odemčených stránek Kodexu a uložených kouzel.

var trackable: Callable
var tracked_id: Callable
var _tab := "quests"
var _selected := ""
var _rows: Dictionary = {}
var _tab_buttons := ButtonGroup.new()
var _list: VBoxContainer
var _sidebar: VBoxContainer
var _detail: RichTextLabel
var _actions: HFlowContainer
var _spell_actions: HFlowContainer
var _open_btn: Button
var _track_btn: Button
var _stats: Label
var _outside := OutsidePanel.new()
var _outside_story := ""


func _init() -> void:
	super(Loc.t("ui.journal"), "book", MAIN_SIZE)
	_stats = label("")
	_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_stats.autowrap_mode = TextServer.AUTOWRAP_OFF
	_stats.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	body.add_child(_stats)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	body.add_child(split)
	_sidebar = VBoxContainer.new()
	_sidebar.add_theme_constant_override("separation", 12)
	split.add_child(_sidebar)
	var tabs := HFlowContainer.new()
	_sidebar.add_child(tabs)
	var captions := {"quests": Loc.t("ui.quests"), "codex": Loc.t("ui.codex"),
		"spells": "Moje kouzla" if Loc.language == "cs" else "My spells"}
	for id: String in captions:
		var b := Button.new()
		b.name = id
		b.text = captions[id]
		b.theme_type_variation = "SectionTab"
		b.toggle_mode = true
		b.button_group = _tab_buttons
		b.button_pressed = id == _tab
		b.pressed.connect(show_tab.bind(id))
		tabs.add_child(b)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_sidebar.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)

	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 12)
	split.add_child(right)
	var sheet := PanelContainer.new()
	sheet.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(sheet)
	var inset := MarginContainer.new()
	for side in ["top", "bottom", "left", "right"]:
		inset.add_theme_constant_override("margin_" + side, 12)
	sheet.add_child(inset)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", UiTheme.INK)
	inset.add_child(_detail)
	_detail.selection_enabled = true
	right.add_child(_outside)
	_outside.report.connect(func(message: String):
		_detail.text = message.replace("[", "[lb]") + "\n\n" + _outside_story
		_detail.scroll_to_line(0))
	_outside.completed.connect(func(id: String):
		refresh()
		show_quest(id))

	_actions = HFlowContainer.new()
	_actions.alignment = FlowContainer.ALIGNMENT_END
	right.add_child(_actions)
	_open_btn = Button.new()
	_open_btn.pressed.connect(_open_selected)
	_actions.add_child(_open_btn)
	_track_btn = Button.new()
	_track_btn.pressed.connect(func():
		var id := _selected
		close()
		Quests.request_ui.emit("track_quest", id))
	_actions.add_child(_track_btn)
	_spell_actions = HFlowContainer.new()
	_spell_actions.alignment = FlowContainer.ALIGNMENT_END
	right.add_child(_spell_actions)
	_clear_detail()


func _fit_window() -> void:
	fit_panel(Vector2(740, 570))
	_sidebar.custom_minimum_size.x = clampf((get_viewport_rect().size.x - 32.0) * 0.32, 235.0, 480.0)


func _on_open() -> void:
	refresh()


func show_tab(tab: String) -> void:
	if _tab != tab:
		_selected = ""
	_tab = tab
	refresh()


func refresh() -> void:
	for b in _tab_buttons.get_buttons():
		b.set_pressed_no_signal(str(b.name) == _tab)
	_clear(_list)
	_rows.clear()
	_clear_detail()
	var stars := 0
	for value in GameState.stars.values():
		stars += int(value)
	var cs := Loc.language == "cs"
	_stats.text = ("Úroveň %d · XP %d · Zlato %d · Runy %d · ★ %d"
		if cs else "Level %d · XP %d · Gold %d · Runes %d · ★ %d") % [
		GameState.level, GameState.xp, GameState.gold, GameState.hint_runes, stars]
	_stats.tooltip_text = _stats.text
	match _tab:
		"quests": _fill_quests()
		"spells":
			var names: Array = GameState.spellbook.keys()
			names.sort()
			for spell_name: String in names:
				_add_row(spell_name, spell_name, show_spell)
			if names.is_empty():
				_detail.text = ("Tady najdeš funkční kouzla, která napíšeš a uložíš v grimoáru." if cs
					else "Spells you write and successfully save in the grimoire appear here.")
			else:
				show_spell(_selected if _rows.has(_selected) else names[0])
		"codex":
			for e in Codex.visible_entries():
				if e.id in GameState.codex:
					_add_row(e.id, Codex.title(e.id), show_codex)
			if _rows.is_empty():
				_detail.text = ("Stránky Kodexu odemykáš při výuce a plnění úkolů." if cs
					else "New Codex pages unlock as you study and complete quests.")
			else:
				show_codex(_selected if _rows.has(_selected) else _rows.keys()[0])


func _fill_quests() -> void:
	var groups := [[], [], [], [], []]
	var cs := Loc.language == "cs"
	var tracked := str(tracked_id.call()) if tracked_id.is_valid() else ""
	for id: String in Quests.order:
		var state := Quests.state(id)
		var main: bool = Quests.defs[id].get("main", false)
		var main_offer: bool = state == "inactive" and main and trackable.is_valid() and trackable.call(id)
		if state != "inactive" or Quests.available(id) or main_offer:
			var project: bool = Quests.defs[id].get("project", false) or Quests.defs[id].type == "outside"
			var group := 0 if state == "ready" else (4 if state == "done" else (2 if project else (1 if main else 3)))
			groups[group].append(id)
	var captions := ["K odevzdání", "Hlavní", "Můj projekt", "Vedlejší", "Hotové"] if cs else ["Ready to turn in", "Main", "My project", "Side", "Completed"]
	for i in groups.size():
		if groups[i].is_empty():
			continue
		var heading := label("%s (%d)" % [captions[i], groups[i].size()])
		heading.add_theme_color_override("font_color", UiTheme.DIM if i == 4 else UiTheme.ACCENT)
		_list.add_child(heading)
		for id: String in groups[i]:
			var row := _add_row(id, ("✓ " if i == 4 else "") + Quests.title(id), show_quest)
			if id == tracked:
				row.icon = UiTheme.icon("widgets", 5)
				row.tooltip_text += " · " + ("Sledovaný úkol" if cs else "Tracked quest")
				row.add_theme_color_override("font_color", UiTheme.ACCENT)
			elif i == 4:
				row.add_theme_color_override("font_color", UiTheme.DIM)
	if _rows.is_empty():
		_detail.text = ("Nové úkoly získáš rozhovorem s postavami a průzkumem světa." if cs
			else "Talk to characters and explore the world to find new quests.")
	else:
		var first: String = tracked if _rows.has(tracked) else _rows.keys()[0]
		show_quest(first)


func _add_row(id: String, caption: String, action: Callable) -> Button:
	var b := UiTheme.make_menu_item(Button.new())
	b.text = caption
	b.tooltip_text = caption
	b.toggle_mode = true
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.pressed.connect(action.bind(id))
	_list.add_child(b)
	_rows[id] = b
	return b


func _select(id: String) -> void:
	_selected = id
	for key in _rows:
		_rows[key].set_pressed_no_signal(key == id)
	_detail.scroll_to_line(0)


func _clear(container: Container) -> void:
	for child in container.get_children():
		container.remove_child(child)
		child.queue_free()


func _clear_detail() -> void:
	_outside.reset()
	_detail.text = ""
	_actions.hide()
	_open_btn.hide()
	_track_btn.hide()
	_clear(_spell_actions)
	_spell_actions.hide()


## Kód kouzla a vrácení do slotu grimoáru (D-163).
func show_spell(spell_name: String) -> void:
	_clear_detail()
	_select(spell_name)
	var e: Dictionary = GameState.spellbook.get(spell_name, {})
	var title := spell_name.replace("[", "[lb]")
	var code := str(e.get("code", ""))
	var content := _heading(title) + "\n\n[code]%s[/code]" % code.replace("[", "[lb]")
	_detail.text = content
	for slot in GameState.SLOT_COUNT:
		var b := Button.new()
		b.text = ("Do slotu %d" if Loc.language == "cs" else "To slot %d") % (slot + 1)
		b.pressed.connect(func():
			GameState.set_spell(slot, spell_name, code)
			_detail.text = content + "\n\n[color=#2f6b3a]%s[/color]" % (
				("Kouzlo je ve slotu %d." if Loc.language == "cs" else "The spell is in slot %d.") % (slot + 1)))
		_spell_actions.add_child(b)
	_spell_actions.show()


func show_codex(id: String) -> void:
	if _tab != "codex":
		show_tab("codex")
	_clear_detail()
	_select(id)
	_detail.text = Codex.bbcode(id).replace("[font_size=40]", "[font_size=%d]" % UiTheme.TITLE_SIZE)


func show_quest(id: String) -> void:
	if _tab != "quests":
		show_tab("quests")
	_clear_detail()
	_select(id)
	var q: Dictionary = Quests.defs[id]
	var cs := Loc.language == "cs"
	var state := Quests.state(id)
	var stars := int(GameState.stars.get(id, 0))
	var sections: PackedStringArray = [_heading(Quests.title(id))]
	var giver: Array = DialogBox.NPC_NAMES.get(q.get("giver", ""), [])
	if not giver.is_empty():
		sections.append(("[b]Zadal:[/b] %s" if cs else "[b]Quest giver:[/b] %s") % giver[0 if cs else 1])
	if state == "done":
		sections.append(("Splněno" if cs else "Completed") + ("  ·  " + "★".repeat(stars) if stars > 0 else ""))
		if Quests.can_retake(id):
			sections.append("Tenhle úkol jsi dokončil s poslední nápovědou, proto se nepočítá do procvičení. Zopakuj ho bez ní a získáš i druhou polovinu odměny." if cs
				else "You finished this quest with the last hint, so it does not count as practice. Repeat it without hints to earn the other half of the reward.")
		sections.append(Quests.story(id))
	else:
		var step := Quests.story(id)
		if state == "ready" and q.type != "field":
			step = "Vrať se k zadavateli pro odměnu." if cs else "Return to the quest giver for your reward."
		sections.append(("[b]Co udělat teď[/b]\n" if cs else "[b]What to do now[/b]\n") + step)
		if state == "ready" and q.type != "field":
			sections.append(Quests.story(id))
		var progress := _quest_progress(id, q)
		if not progress.is_empty():
			sections.append(progress)
	var reward := _quest_reward(q, stars)
	if not reward.is_empty():
		sections.append(("[b]Odměna[/b]\n" if cs else "[b]Reward[/b]\n") + reward)
	_detail.text = "\n\n".join(sections)
	if q.type == "outside":
		_outside_story = _detail.text
		_outside.select(id)
		return

	var can_start: bool = (q.type == "program" or q.get("project", false)) and Quests.available(id)
	_open_btn.text = ("Začít úkol" if cs else "Start task") if can_start else ("Otevřít úkol" if cs else "Open task")
	_open_btn.visible = Quests.is_code_quest(id) and (state == "active" or can_start)
	if Quests.can_retake(id):
		_open_btn.text = "Zopakovat bez nápovědy" if cs else "Repeat without hints"
		_open_btn.visible = true
	_track_btn.visible = trackable.is_valid() and trackable.call(id)
	_track_btn.text = "Sledovat na mapě" if cs else "Track on map"
	_actions.visible = _open_btn.visible or _track_btn.visible
	var open_first: bool = _open_btn.visible and (not _track_btn.visible or not q.get("main", false))
	_open_btn.theme_type_variation = "PrimaryButton" if open_first else ""
	_track_btn.theme_type_variation = "PrimaryButton" if not open_first else ""
	_actions.move_child(_open_btn if open_first else _track_btn, -1)


func close() -> void:
	_outside.reset()
	super()


func _heading(title: String) -> String:
	return "[font_size=%d][b]%s[/b][/font_size]" % [UiTheme.TITLE_SIZE, title]


func _quest_progress(id: String, q: Dictionary) -> String:
	var cs := Loc.language == "cs"
	if q.type == "combat":
		return ("Poražení nepřátelé: %d / %d" if cs else "Enemies defeated: %d / %d") % [
			int(Quests.progress.get(id, 0)), int(q.goal.kills)]
	if q.type == "talk":
		var required: Array = q.get("requires", [])
		if not required.is_empty():
			return ("Splněno %d / %d úkolů." if cs else "Quests completed: %d / %d") % [
				required.filter(func(quest): return Quests.state(quest) == "done").size(), required.size()]
	if q.type == "field" and q.action in ["gather", "defend"] and Quests.state(id) == "active":
		var gather: bool = q.action == "gather"
		var label := ("Nalezeno: %d / %d" if cs else "Found: %d / %d") if gather else ("Odražené vlny: %d / %d" if cs else "Waves repelled: %d / %d")
		return label % [int(Quests.progress.get(id, 0)), int(q.count) if gather else q.waves.size()]
	if q.type == "field" and q.action in ["cache", "hunt"] and Quests.state(id) == "active":
		return ("Poražení nepřátelé: %d / %d" if cs else "Enemies defeated: %d / %d") % [
			int(Quests.progress.get(id, 0)), int(q.guards)]
	return ""


func _quest_reward(q: Dictionary, stars: int) -> String:
	var cs := Loc.language == "cs"
	var key := "name_cs" if cs else "name_en"
	var rewards: Dictionary = q.get("rewards", {})
	var parts: PackedStringArray = []
	var xp := int(rewards.get("xp", 0))
	var gold := int(rewards.get("gold", 0))
	if xp > 0:
		parts.append("%d XP" % roundi(xp * (1.0 + 0.25 * maxi(stars - 1, 0))))
	if gold > 0:
		parts.append(("%d zl." if cs else "%d gold") % gold)
	if stars >= 3:
		parts.append("1 runa nápovědy" if cs else "1 hint rune")
	for it in rewards.get("items", []):
		var slot: Dictionary = ItemData.templates().slots.get(it.slot, {})
		var tier: Dictionary = GameState.tiers.tiers.get(it.tier, {})
		parts.append("%s (%s)" % [slot.get(key, it.slot), str(tier.get(key, it.tier)).to_lower()])
	if rewards.has("relic"):
		parts.append(str(rewards.relic[Loc.language]))
	return "  ·  ".join(parts)


func _open_selected() -> void:
	if Quests.state(_selected) == "inactive":
		if not Quests.available(_selected):
			return
		Quests.start(_selected)
	close()
	Quests.request_ui.emit("retake_quest" if Quests.can_retake(_selected) else "open_quest", _selected)
