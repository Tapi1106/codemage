class_name NoticeBoardUI
extends GameWindow
## Nástěnka ve vesnici: opakovací výzvy, kódový souboj a lov.

const HuntTrail = preload("res://scripts/world/hunt_trail.gd")

var quest_editor: QuestEditor
var _hunt_button: Button
var _list: VBoxContainer
var _duel_button: Button
var _start_button: Button
var _heading: Label
var _description: Label
var _reward: Label
var _selected: Dictionary = {}
var _rows: Dictionary = {}


func _init() -> void:
	var cs := Loc.language == "cs"
	super("Nástěnka" if cs else "Noticeboard", "book", Vector2(1100, 640))
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 20)
	body.add_child(split)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_stretch_ratio = 0.8
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	split.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 6)
	scroll.add_child(_list)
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
	_description = label("")
	content.add_child(_description)
	_reward = label("")
	_reward.add_theme_color_override("font_color", UiTheme.ACCENT)
	content.add_child(_reward)
	_hunt_button = UiTheme.make_primary(Button.new())
	_hunt_button.pressed.connect(_accept_hunt)
	right.add_child(_hunt_button)
	_duel_button = UiTheme.make_primary(Button.new())
	_duel_button.text = "Zahájit souboj" if cs else "Start duel"
	_duel_button.pressed.connect(start_duel)
	right.add_child(_duel_button)
	_start_button = UiTheme.make_primary(Button.new())
	_start_button.text = "Otevřít výzvu" if cs else "Open challenge"
	_start_button.pressed.connect(func(): start(_selected))
	right.add_child(_start_button)


func _fit_window() -> void:
	fit_panel(Vector2(640, 490))


func _on_open() -> void:
	refresh()


func _accept_hunt() -> void:
	if not GameState.flags.has(HuntTrail.ACTIVE):
		GameState.flags.append(HuntTrail.ACTIVE)
		GameState.autosave()
	refresh()
	if _rows.has("hunt"):
		_rows.hunt.grab_focus()


func refresh() -> void:
	var cs := Loc.language == "cs"
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_rows.clear()
	_list.add_child(label("Procvičování" if cs else "Practice"))
	if Knowledge.board.is_empty():
		var empty := label("Nové výzvy přibydou, až se vrátíš do vesnice." if cs else "New challenges appear when you return to the village.")
		empty.add_theme_color_override("font_color", UiTheme.DIM)
		_list.add_child(empty)
	var entries: Dictionary = {}
	for challenge: Dictionary in Knowledge.board:
		entries[challenge.id] = challenge
		_add_row(challenge)
	_list.add_child(label("Další výzvy" if cs else "Other challenges"))
	if not GameState.flags.has(HuntTrail.COMPLETE):
		var hunt := {"id": "hunt", "title": "Lov: Stříbrný vlk" if cs else "Hunt: Silver Wolf"}
		entries.hunt = hunt
		_add_row(hunt)
	var duel := {"id": "duel", "title": "Kódový souboj s učitelem" if cs else "Code duel with the teacher"}
	entries.duel = duel
	_add_row(duel)
	_show_challenge(entries.get(_selected.get("id", ""), entries.values()[0]))


func _add_row(entry: Dictionary) -> void:
	var cs := Loc.language == "cs"
	var button := UiTheme.make_menu_item(Button.new())
	var summary := ""
	match entry.id:
		"hunt": summary = "35 zl." if cs else "35 gold"
		"duel": summary = ("%d s  ·  +%d zl." if cs else "%d s  ·  +%d gold") % [int(Knowledge.DUEL_SECONDS), Knowledge.DUEL_GOLD]
		_:
			summary = ("Fáze %d  ·  %d XP" if cs else "Phase %d  ·  %d XP") % [int(entry.get("phase", 1)), Knowledge.reward_xp(entry)]
	button.text = entry.title + "\n" + summary
	button.tooltip_text = button.text
	button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	button.toggle_mode = true
	button.pressed.connect(_show_challenge.bind(entry))
	_list.add_child(button)
	_rows[entry.id] = button


func _show_challenge(entry: Dictionary) -> void:
	_selected = entry
	for id in _rows:
		_rows[id].set_pressed_no_signal(id == entry.id)
	var cs := Loc.language == "cs"
	_heading.text = entry.title
	_hunt_button.visible = entry.id == "hunt"
	_hunt_button.disabled = GameState.flags.has(HuntTrail.ACTIVE)
	_hunt_button.text = ("Lov přijat" if cs else "Hunt accepted") if _hunt_button.disabled else ("Přijmout lov" if cs else "Accept hunt")
	_duel_button.visible = entry.id == "duel"
	_start_button.visible = not _hunt_button.visible and not _duel_button.visible
	match entry.id:
		"hunt":
			_description.text = ("Hledej první stopu v Lese Podmínek. Stopy uvidíš i na mapě." if cs
				else "Look for the first track in the Forest of Conditions. The trail is marked on the map.")
			_reward.text = "Odměna  ·  35 zl." if cs else "Reward  ·  35 gold"
		"duel":
			_description.text = ("Vyřeš vylosovanou úlohu do %d sekund a získáš zlatý bonus." if cs
				else "Solve a random challenge within %d seconds to earn bonus gold.") % int(Knowledge.DUEL_SECONDS)
			_reward.text = ("Odměna  ·  %d XP  ·  1 runa  ·  %d zl. v limitu" if cs
				else "Reward  ·  %d XP  ·  1 rune  ·  %d gold within the time limit") % [Knowledge.BOARD_XP.practice, Knowledge.DUEL_GOLD]
		_:
			var concepts: Array = entry.concepts.map(func(c): return Knowledge.name_of(c))
			var review: bool = entry.get("review", false)
			_description.text = ("Učivo z fáze %d\n%s\n\n%s" if cs else "Phase %d concepts\n%s\n\n%s") % [
				int(entry.get("phase", 1)), ", ".join(concepts), entry.story]
			_reward.text = ("Odměna  ·  %d XP  ·  1 runa" if cs else "Reward  ·  %d XP  ·  1 rune") % Knowledge.reward_xp(entry)
			if review:
				_reward.text += "  ·  15 zl." if cs else "  ·  15 gold"


func start_duel() -> void:
	var ch := Knowledge.make_duel()
	if ch.is_empty():
		_description.text = ("Vrať se po odemčení dalších pojmů." if Loc.language == "cs"
			else "Come back after unlocking more concepts.")
		return
	close()
	quest_editor.open_challenge(ch)


func start(ch: Dictionary) -> void:
	close()
	quest_editor.open_challenge(ch)
