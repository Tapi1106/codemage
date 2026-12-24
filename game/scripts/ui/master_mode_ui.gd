class_name MasterModeUI
extends GameWindow
## Tabule Mistrů v Síni Mistrů (DESIGN_ONBOARDING §14.5): generované výzvy a místní žebříček.

var quest_editor: QuestEditor
var _list: VBoxContainer
var _status: Label
var _heading: Label
var _difficulty: Label
var _description: Label
var _ranking: Label
var _start_button: Button
var _rows: Dictionary = {}
var _board: Dictionary = {}
var _selected_id := ""
var _round_start := 0


func _init() -> void:
	var cs := Loc.language == "cs"
	super("Tabule Mistrů" if cs else "Masters' Board", "book", Vector2(1150, 700))
	_status = label("")
	body.add_child(_status)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	body.add_child(split)
	var list_scroll := ScrollContainer.new()
	list_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list_scroll.size_flags_stretch_ratio = 0.8
	list_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	split.add_child(list_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 6)
	list_scroll.add_child(_list)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 12)
	split.add_child(right)
	var details := ScrollContainer.new()
	details.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	details.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(details)
	var content := VBoxContainer.new()
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	content.add_theme_constant_override("separation", 12)
	details.add_child(content)
	_heading = label("", UiTheme.TITLE_SIZE)
	_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_heading)
	_difficulty = label("")
	_difficulty.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_difficulty)
	_description = label("")
	content.add_child(_description)
	_ranking = label("")
	_ranking.add_theme_color_override("font_color", UiTheme.DIM)
	content.add_child(_ranking)
	_start_button = UiTheme.make_primary(Button.new())
	_start_button.text = "Zahájit výzvu" if cs else "Start challenge"
	_start_button.pressed.connect(func(): start(_selected_id))
	right.add_child(_start_button)


func _fit_window() -> void:
	fit_panel(Vector2(640, 490))


func _on_open() -> void:
	refresh()


func refresh() -> void:
	var cs := Loc.language == "cs"
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_rows.clear()
	_start_button.hide()
	_heading.text = ""
	_difficulty.text = ""
	_description.text = ""
	_ranking.text = ""
	if not MasterMode.unlocked():
		_status.text = "Tabule se otevře, až Rada uzná tvé Mistrovské dílo." if cs else "The board opens once the Council recognises your Masterwork."
		return
	var challenges := MasterMode.challenges()
	if challenges.is_empty():
		_status.text = ("Pro jazyk této uložené hry zatím nejsou připravené mistrovské výzvy." if cs
			else "Master challenges are not yet available in this save’s language.")
		return
	_status.text = ("Celkem bodů: %d" if cs else "Total score: %d") % MasterMode.total()
	_board = MasterMode.load_board()
	for challenge: Dictionary in challenges:
		var b := UiTheme.make_menu_item(Button.new())
		var title := MasterMode.text(challenge.title)
		var difficulty := int(challenge.difficulty)
		var reward := "%s  ·  %d XP" % ["★".repeat(difficulty), 20 * difficulty]
		b.text = title + "\n" + reward
		b.tooltip_text = b.text
		b.toggle_mode = true
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.pressed.connect(_show_challenge.bind(challenge))
		_list.add_child(b)
		_rows[challenge.id] = b
	_show_challenge(MasterMode.challenge(_selected_id) if _rows.has(_selected_id) else challenges[0])


func _show_challenge(challenge: Dictionary) -> void:
	var cs := Loc.language == "cs"
	_selected_id = challenge.id
	for id in _rows:
		_rows[id].set_pressed_no_signal(id == _selected_id)
	_status.text = ("Celkem bodů: %d" if cs else "Total score: %d") % MasterMode.total()
	_heading.text = MasterMode.text(challenge.title)
	var difficulty := int(challenge.difficulty)
	_difficulty.text = ("Obtížnost %s  ·  Odměna %d XP" if cs else "Difficulty %s  ·  Reward %d XP") % [
		"★".repeat(difficulty), 20 * difficulty]
	_description.text = MasterMode.text(challenge.story)
	var scores: Array = _board.get(_selected_id, []).map(func(entry): return str(int(entry.score)))
	_ranking.text = ("Místní žebříček: zatím nesplněno" if cs else "Local leaderboard: no results yet") if scores.is_empty() \
		else ("Místní žebříček: %s" if cs else "Local leaderboard: %s") % ", ".join(PackedStringArray(scores))
	_start_button.show()


func start(id: String) -> bool:
	var q := MasterMode.make_round(id, int(Time.get_unix_time_from_system()) % 1000000)
	if q.has("error"):
		_status.text = str(q.error)
		return false
	close()
	_round_start = Time.get_ticks_msec()
	quest_editor.open_master(q, func():
		var secs := int((Time.get_ticks_msec() - _round_start) / 1000)
		var rank := MasterMode.record(id, secs, quest_editor.failed_runs)
		GameState.add_xp(20 * int(q.difficulty))
		var msg := ("Režim Mistra: %d bodů" if Loc.language == "cs" else "Master Mode: %d points") % MasterMode.best(id)
		if rank > 0:
			msg = ("Režim Mistra: %d. místo v žebříčku!" if Loc.language == "cs" else "Master Mode: rank %d!") % rank
		Quests.reward_message.emit(msg))
	return true
