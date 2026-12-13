class_name MasterModeUI
extends GameWindow
## Tabule Mistrů v Síni Mistrů (Režim Mistra, DESIGN_ONBOARDING §14.5): generované výzvy a místní žebříček.

var quest_editor: QuestEditor
var _list: VBoxContainer
var _status: Label
var _round_start := 0


func _init() -> void:
	super("Tabule Mistrů – Režim Mistra" if Loc.language == "cs" else "Masters' Board – Master Mode", "parchment", Vector2(1150, 700))
	body.add_child(label("Algoritmické výzvy v jazyce tvé uložené hry. Každé kolo má nové skryté testy. Body: obtížnost, rychlost a co nejméně neúspěšných pokusů. Žebříček je jen v tomto počítači."
		if Loc.language == "cs" else "Algorithmic challenges in your save’s language. Every round has new hidden tests. Score: difficulty, speed and few failed attempts. The leaderboard stays on this computer."))
	_status = label("")
	body.add_child(_status)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 8)
	scroll.add_child(_list)


func _on_open() -> void:
	refresh()


func refresh() -> void:
	for c in _list.get_children():
		c.queue_free()
	if not MasterMode.unlocked():
		_status.text = "Tabule se otevře, až Rada uzná tvé Mistrovské dílo." if Loc.language == "cs" else "The board opens once the Council recognises your Masterwork."
		return
	_status.text = ("Celkem bodů: %d" if Loc.language == "cs" else "Total score: %d") % MasterMode.total()
	var board := MasterMode.load_board()
	for ch in MasterMode.challenges():
		var row := HBoxContainer.new()
		var top: Array = board.get(ch.id, []).map(func(e): return str(int(e.score)))
		var l := label("%s  %s   —   %s" % ["★".repeat(int(ch.difficulty)), MasterMode.text(ch.title),
			("nejlepší: " + ", ".join(PackedStringArray(top))) if not top.is_empty() else ("zatím nesplněno" if Loc.language == "cs" else "not solved yet")])
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		var b := Button.new()
		b.text = "Výzva" if Loc.language == "cs" else "Challenge"
		b.pressed.connect(start.bind(str(ch.id)))
		row.add_child(b)
		_list.add_child(row)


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
