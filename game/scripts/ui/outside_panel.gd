class_name OutsidePanel
extends VBoxContainer
## Ovládání práce ve vlastní složce pod zadáním v deníku.

signal completed(id: String)
signal report(message: String)

var id := ""
var lang := ""
var _check: Button
var _job: Thread
var _game_id := ""
var _questions := VBoxContainer.new()


func _init() -> void:
	var cs := Loc.language == "cs"
	add_child(_questions)
	var row := HFlowContainer.new()
	row.alignment = FlowContainer.ALIGNMENT_END
	add_child(row)
	for action in [["Vytvořit složku", "Create folder", _create], ["Otevřít složku", "Open folder", _open],
			["Terminál", "Terminal", _terminal], ["Zkontrolovat", "Check", _start]]:
		var button := Button.new()
		button.text = action[0 if cs else 1]
		button.pressed.connect(action[2])
		row.add_child(button)
		_check = button
	_check.theme_type_variation = "PrimaryButton"
	set_process(false)
	hide()


func select(quest: String) -> void:
	reset()
	id = quest
	lang = CodeLanguage.current().id
	_check.visible = Quests.state(id) != "done"
	show()


func reset() -> void:
	hide()
	id = ""
	set_process(false)
	if _job != null:
		Quests.retire_native_job(_job)
		_job = null
	_check.disabled = false
	for child in _questions.get_children():
		_questions.remove_child(child)
		child.queue_free()


func _exit_tree() -> void:
	if _job != null:
		Quests.retire_native_job(_job)
		_job = null


func _begin() -> void:
	if Quests.available(id):
		Quests.start(id)
		GameState.autosave()


func _create() -> void:
	_begin()
	var code := str(Quests.solutions.get(Quests.last_ledger(), "")) if id == "venku_dilna" else ""
	report.emit(ProjectFiles.create(lang, id, code))


func _open() -> void:
	var path := ProjectFiles.folder(lang, id)
	if path == "" or OS.shell_open(path) != OK:
		report.emit("Nejdřív vytvoř složku." if Loc.language == "cs" else "Create the folder first.")


func _terminal() -> void:
	var cs := Loc.language == "cs"
	var path := ProjectFiles.folder(lang, id)
	if path == "" or not DirAccess.dir_exists_absolute(path):
		report.emit("Nejdřív vytvoř složku." if cs else "Create the folder first.")
	elif not LanguageTools.open_terminal(path):
		report.emit("Terminál se nepodařilo otevřít. Otevři si ho ve složce projektu sám." if cs
			else "Could not open a terminal. Open one in the project folder yourself.")


func _start() -> void:
	if _job != null or Quests.state(id) == "done":
		return
	_begin()
	if Quests.state(id) != "active":
		return
	var cs := Loc.language == "cs"
	if LanguageTools.downloading():
		report.emit("Nástroje jazyka se ještě stahují. Zkus to za chvíli." if cs else "The language tools are still downloading. Try again in a moment.")
		return
	LanguageTools.ensure(lang, true)
	if Quests.native_job_pending():
		report.emit("Předchozí kontrola ještě běží." if cs else "The previous check is still running.")
		return
	select(id)
	_game_id = GameState.game_id
	_job = Thread.new()
	if _job.start(ProjectRunner.run_job.bind(lang, Quests.outside_task(id), cs)) != OK:
		_job = null
		report.emit("Kontrolu se nepodařilo spustit." if cs else "Could not start checks.")
		return
	_check.disabled = true
	set_process(true)
	report.emit("Kontroluji kopii programu…" if cs else "Checking a copy of your program…")


func _process(_delta: float) -> void:
	if _job != null and not _job.is_alive():
		var points: Array = _job.wait_to_finish()
		_job = null
		set_process(false)
		_check.disabled = false
		if _game_id == GameState.game_id:
			_finish(points)


func _finish(points: Array) -> void:
	if id == "" or lang != CodeLanguage.current().id or Quests.state(id) != "active":
		return
	var lines: PackedStringArray = []
	for point in points:
		lines.append(("✓ " if point.ok else "× ") + point.message)
	if not points.is_empty() and points.all(func(p): return p.ok):
		if Quests.defs[id].has("questions"):
			_review()
		else:
			_complete()
	elif LanguageTools.pending():
		lines.append("Hra právě stahuje chybějící nástroje. Za chvíli to zkus znovu." if Loc.language == "cs"
			else "The game is downloading the missing tools. Try again in a moment.")
	report.emit("\n".join(lines))


func _review() -> void:
	var mask := int(Quests.progress.get(id, 0))
	var questions: Array = Quests.defs[id].questions
	for i in questions.size():
		var box := CheckBox.new()
		box.text = Tutorial.txt(questions[i])
		box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		box.button_pressed = (mask & (1 << i)) != 0
		box.toggled.connect(_mark.bind(i))
		_questions.add_child(box)


func _mark(checked: bool, index: int) -> void:
	var mask := int(Quests.progress.get(id, 0))
	var bit := 1 << index
	mask = mask | bit if checked else mask & ~bit
	Quests.progress[id] = mask
	if mask == (1 << _questions.get_child_count()) - 1:
		_complete()
	else:
		GameState.autosave()


func _complete() -> void:
	var done := id
	Quests.complete(done, 3)
	completed.emit(done)
