class_name Journal
extends GameWindow
## Deník (J): úkoly (aktivní / hotové, s hvězdami) a Kodex – herní encyklopedie C++ pojmů (DESIGN 2.7).

var _list: VBoxContainer
var _detail: RichTextLabel
var _open_btn: Button
var _track_btn: Button
var trackable: Callable
var tracked_id: Callable
var _tab := "quests"
var _selected := ""
var _stats: Label
var _quest_list: ScrollContainer


func _init() -> void:
	super(Loc.t("ui.journal"), "parchment", Vector2(1500, 860))
	var tabs := HFlowContainer.new()
	body.add_child(tabs)
	for t in [["quests", "ui.quests"], ["codex", "ui.codex"], ["spells", ""]]:
		var b := Button.new()
		b.text = Loc.t(t[1]) if t[1] != "" else ("Moje kouzla" if Loc.language == "cs" else "My spells")
		b.pressed.connect(func(): show_tab(t[0]))
		tabs.add_child(b)
	var tree := Button.new()
	tree.text = "Strom Znalostí (K)" if Loc.language == "cs" else "Knowledge (K)"
	tree.pressed.connect(func():
		close()
		var g := get_tree().get_first_node_in_group("game_root")
		if g:
			g.knowledge_tree.open())
	tabs.add_child(tree)
	_stats = Label.new()
	_stats.add_theme_color_override("font_color", UiTheme.INK)
	_stats.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_stats.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(_stats)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 18)
	body.add_child(split)
	_quest_list = ScrollContainer.new()
	_quest_list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	split.add_child(_quest_list)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_quest_list.add_child(_list)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(right)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", UiTheme.INK)
	right.add_child(_detail)
	_open_btn = Button.new()
	_open_btn.text = "Otevřít úkol" if Loc.language == "cs" else "Open task"
	_open_btn.visible = false
	_open_btn.pressed.connect(_open_selected)
	right.add_child(_open_btn)
	_track_btn = Button.new()
	_track_btn.text = "Sledovat na mapě" if Loc.language == "cs" else "Track on map"
	_track_btn.hide()
	_track_btn.pressed.connect(func():
		var id := _selected
		close()
		Quests.request_ui.emit("track_quest", id))
	right.add_child(_track_btn)


func _ready() -> void:
	super()
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	var extent := win_size.min((get_viewport_rect().size - Vector2(32, 32)).max(Vector2.ONE))
	Hud.place(panel, Control.PRESET_CENTER, -extent * 0.5, extent)
	_quest_list.custom_minimum_size.x = clampf(extent.x * 0.32, 170.0, 470.0)


func _on_open() -> void:
	refresh()


func show_tab(tab: String) -> void:
	_tab = tab
	refresh()


func refresh() -> void:
	for c in _list.get_children():
		c.queue_free()
	_detail.text = ""
	_open_btn.visible = false
	_track_btn.hide()
	var stars := 0
	for id in GameState.stars:
		stars += int(GameState.stars[id])
	_stats.text = "Úroveň %d  ·  XP %d  ·  %d zl.  ·  Runy nápovědy %d  ·  ★ %d" % [
		GameState.level, GameState.xp, GameState.gold, GameState.hint_runes, stars]
	if _tab == "quests":
		var groups := [[], [], [], []]
		var cs := Loc.language == "cs"
		for id in Quests.order:
			var st := Quests.state(id)
			var main_offer: bool = st == "inactive" and Quests.defs[id].get("main", false) and trackable.is_valid() and trackable.call(id)
			if st != "inactive" or Quests.available(id) or main_offer:
				var group := 0 if st == "ready" else (3 if st == "done" else (1 if Quests.defs[id].get("main", false) else 2))
				groups[group].append(id)
		var sections := ["K odevzdání", "Hlavní", "Vedlejší", "Hotové"] if cs else ["Ready to turn in", "Main", "Side", "Completed"]
		for i in groups.size():
			if groups[i].is_empty():
				continue
			var head := label(sections[i], 17)
			head.add_theme_color_override("font_color", Color("#7a1f2b") if style == "parchment" else UiTheme.ACCENT)
			_list.add_child(head)
			for id in groups[i]:
				var b := Button.new()
				var st := Quests.state(id)
				var mark: String = {"active": "▸ ", "ready": "! ", "done": "✓ ", "inactive": "· "}.get(st, "")
				b.text = mark + Quests.title(id) + ("  " + "★".repeat(int(GameState.stars.get(id, 0))) if st == "done" else "")
				b.alignment = HORIZONTAL_ALIGNMENT_LEFT
				b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
				b.tooltip_text = b.text
				UiTheme.style_row(b, style == "parchment")
				if st == "done":
					b.add_theme_color_override("font_color", Color(ink(), 0.6))
				b.pressed.connect(show_quest.bind(id))
				_list.add_child(b)
		var tracked := str(tracked_id.call()) if tracked_id.is_valid() else ""
		if Quests.defs.has(tracked) and Quests.state(tracked) != "done":
			show_quest(tracked)
		elif not groups[1].is_empty():
			show_quest(groups[1][0])
		elif not groups[0].is_empty():
			show_quest(groups[0][0])
		elif not groups[2].is_empty():
			show_quest(groups[2][0])   # D-193: ať pravá strana není prázdná
	elif _tab == "spells":
		if GameState.spellbook.is_empty():
			_detail.text = "Tady se sbírá každé kouzlo, které napíšeš, uložíš a funguje. Zatím je kniha prázdná." if Loc.language == "cs" \
				else "Every spell you write, save and that works is collected here. The book is empty so far."
		var names: Array = GameState.spellbook.keys()
		names.sort()
		for n in names:
			var b := Button.new()
			b.text = str(n)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			b.tooltip_text = b.text
			UiTheme.style_row(b, style == "parchment")
			b.pressed.connect(show_spell.bind(str(n)))
			_list.add_child(b)
	else:
		for e in Codex.visible_entries():
			if not e.id in GameState.codex:
				continue
			var b := Button.new()
			b.text = Codex.title(e.id)
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			b.tooltip_text = b.text
			UiTheme.style_row(b, style == "parchment")
			b.pressed.connect(show_codex.bind(e.id))
			_list.add_child(b)


## D-163: Kniha mých kouzel – kód kouzla a tlačítka pro vrácení do slotu grimoáru.
func show_spell(spell_name: String) -> void:
	_selected = ""
	var e: Dictionary = GameState.spellbook.get(spell_name, {})
	_detail.text = "[font_size=40][b]%s[/b][/font_size]\n\n[code]%s[/code]" % [spell_name.replace("[", "[lb]"), str(e.get("code", "")).replace("[", "[lb]")]
	_open_btn.visible = false
	for c in _list.get_children():
		if c.has_meta("slot_button"):
			c.queue_free()
	var row := HBoxContainer.new()
	row.set_meta("slot_button", true)
	for slot in GameState.SLOT_COUNT:
		var b := Button.new()
		b.text = ("Do slotu %d" if Loc.language == "cs" else "To slot %d") % (slot + 1)
		b.pressed.connect(func():
			GameState.set_spell(slot, spell_name, str(e.get("code", "")))
			_detail.text += "\n\n[color=#2f6b3a]%s[/color]" % (("Kouzlo je ve slotu %d." if Loc.language == "cs" else "The spell is in slot %d.") % (slot + 1)))
		row.add_child(b)
	_list.add_child(row)


func show_codex(id: String) -> void:
	_tab = "codex"
	_detail.text = Codex.bbcode(id)
	_open_btn.visible = false


func show_quest(id: String) -> void:
	_selected = id
	var q: Dictionary = Quests.defs[id]
	var extra := ""
	if q.type == "combat":
		extra = "\n\n%d / %d" % [int(Quests.progress.get(id, 0)), int(q.goal.kills)]
	if q.type == "talk":
		var done := 0
		for r in q.get("requires", []):
			done += 1 if Quests.state(r) == "done" else 0
		extra = "\n\nSplněno %d / %d úkolů." % [done, q.get("requires", []).size()]
	if q.type == "field":
		var cs := Loc.language == "cs"
		if q.action in ["cache", "hunt"] and Quests.state(id) == "active":
			extra = ("\n\nPoražení nepřátelé: %d / %d" if cs else "\n\nEnemies defeated: %d / %d") % [int(Quests.progress.get(id, 0)), int(q.guards)]
		extra += ("\n\nOdměna: %d XP, %d zl." if cs else "\n\nReward: %d XP, %d gold") % [q.rewards.xp, q.rewards.gold]
		if q.rewards.has("items"):
			var names: Array = []
			for it in q.rewards.items:
				var slot: Dictionary = ItemData.templates().slots.get(it.slot, {})
				var tier: Dictionary = GameState.tiers.tiers.get(it.tier, {})
				names.append("%s (%s)" % [slot.get("name_cs" if cs else "name_en", it.slot), str(tier.get("name_cs" if cs else "name_en", it.tier)).to_lower()])
			extra += (" a výbava: " if cs else " and equipment: ") + ", ".join(names)
	var stars := "  " + "★".repeat(int(GameState.stars.get(id, 0))) if Quests.state(id) == "done" else ""
	_detail.text = "[font_size=40][b]%s[/b][/font_size]%s\n\n%s%s" % [Quests.title(id), stars, Quests.story(id), extra]
	var can_start: bool = q.type == "program" and Quests.available(id)
	_open_btn.text = ("Začít úkol" if Loc.language == "cs" else "Start task") if can_start else ("Otevřít úkol" if Loc.language == "cs" else "Open task")
	_track_btn.visible = trackable.is_valid() and trackable.call(id)
	_open_btn.visible = Quests.is_code_quest(id) and (Quests.state(id) == "active" or can_start)


func _open_selected() -> void:
	if Quests.state(_selected) == "inactive":
		if not Quests.available(_selected):
			return
		Quests.start(_selected)
	close()
	Quests.request_ui.emit("open_quest", _selected)
