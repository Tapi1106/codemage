class_name QuestEditor
extends GameWindow

signal showcase_shown(giver: String, text: String, ok: bool)   ## D-158: scénka výsledku ve světě
## Kniha úkolu (DESIGN 2): zadání, editor, spuštění testů s výsledky (viditelné / skryté), nápovědy za runy,
## odevzdání s hvězdami. Typy: napiš / oprav / doplň / předpověz výstup / puzzle / hack.
## Stejné okno slouží pro zámky beden (open_function + on_solved).

var code_panel: CodePanel
var _story: Label
var _compiler_check: Button
var _meta: Label
var _results: RichTextLabel
var _tables: RichTextLabel         ## SQL: tabulky, se kterými úkol začíná
var _tables_heading: Label
var _results_column: VBoxContainer
var _hints: RichTextLabel
var _replay_case := -1
var _local_hint_level := 0
var _answer: LineEdit
var _answer_box: VBoxContainer
var _code_view: CodeEdit
var _turn_in: Button
var _hint_btn: Button
var _run_btn: Button
var _program_console: VBoxContainer
var _program_input: TextEdit
var _restore_btn: Button
var _export_btn := Button.new()
var _import_btn := Button.new()
var _field_draft_id := ""
var _folder_code := ""             ## kód naposledy uložený do složky projektu nebo z ní načtený
var _program_output: TextEdit
var _program_status: Label
var _parsons: ParsonsPanel
var _choices_box: VBoxContainer
var _choice := -1
var _adaptive: RichTextLabel
var _help_timer: Timer
var on_challenge: Callable
var failed_runs := 0               ## Režim Mistra: neúspěšné běhy testů v tomto okně
var quest_id := ""
var qdef: Dictionary = {}
var on_solved: Callable
var last_result: Dictionary = {}
var _file_tabs: TabBar             ## 2. dějství: soubory projektu (main.cpp, .h, .cpp)
var _native_file_row: HBoxContainer
var _new_file_name: LineEdit
var _native_files: Dictionary = {}
var _native_current := ""
var _build_thread: Thread          ## překlad skutečným kompilátorem běží mimo hlavní vlákno (hra nezamrzne)
var _build_code := ""
var _tested_code := ""             ## kód, pro který platí last_result (odevzdání ho nepřekládá znovu)
var duel_left := 0.0               ## D-161: kódový souboj – zbývající čas (0 = bez limitu / vypršel)
var _duel_title := ""
var lesson_panel: LessonPanel      ## D-155: minilekce před úkolem s novým pojmem
var _main: VBoxContainer           ## obsah knihy úkolu (schová se, když běží minilekce)
var _split: BoxContainer           ## kód a výsledky vedle sebe, v úzkém okně pod sebou
var _code_heading: Label


func _init() -> void:
	super("", "book", Vector2(1840, 1030))
	# zadání: vlastní podklad, pod ním kód a výsledky jako dva oddíly s nadpisem (D-266)
	var task := PanelContainer.new()
	task.add_theme_stylebox_override("panel", UiTheme.section_style())
	body.add_child(task)
	var task_box := VBoxContainer.new()
	task_box.add_theme_constant_override("separation", 6)
	task.add_child(task_box)
	_story = label("")
	task_box.add_child(_story)
	_compiler_check = Button.new()
	_compiler_check.hide()
	_compiler_check.pressed.connect(func(): _update_compiler_status(true))
	LanguageTools.changed.connect(_tools_changed)
	task_box.add_child(_compiler_check)
	_meta = label("")
	_meta.add_theme_color_override("font_color", UiTheme.DIM)
	task_box.add_child(_meta)
	_split = BoxContainer.new()
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_theme_constant_override("separation", 20)
	body.add_child(_split)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 6)
	_split.add_child(left)
	_code_heading = _heading("")
	left.add_child(_code_heading)
	_native_file_row = HBoxContainer.new()
	_native_file_row.hide()
	left.add_child(_native_file_row)
	_file_tabs = TabBar.new()
	_file_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_file_tabs.name = "FileTabs"
	_file_tabs.tab_changed.connect(_on_file_tab)
	_native_file_row.add_child(_file_tabs)
	_new_file_name = LineEdit.new()
	_new_file_name.placeholder_text = "dil.cpp"
	_new_file_name.max_length = 64
	_new_file_name.hide()
	_new_file_name.text_submitted.connect(_submit_new_file)
	_native_file_row.add_child(_new_file_name)
	var add_file := Button.new()
	add_file.text = "Přidat soubor" if Loc.language == "cs" else "Add file"
	add_file.pressed.connect(func():
		if _new_file_name.visible:
			_submit_new_file(_new_file_name.text)
		else:
			_new_file_name.show()
			_new_file_name.grab_focus()
	)
	_native_file_row.add_child(add_file)
	code_panel = CodePanel.new()
	code_panel.minimum_editor_lines = 5
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.trace_provider = _quest_trace
	left.add_child(code_panel)
	_parsons = ParsonsPanel.new()
	_parsons.visible = false
	left.add_child(_parsons)
	# předpověz výstup: kód jen ke čtení + pole pro odpověď
	_answer_box = VBoxContainer.new()
	_answer_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_answer_box.visible = false
	left.add_child(_answer_box)
	_code_view = CodeEdit.new()
	_code_view.editable = false
	_code_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_code_view.syntax_highlighter = LanguageHighlighter.new()
	_code_view.gutters_draw_line_numbers = true
	_answer_box.add_child(_code_view)
	var al := label("Co se vypíše?" if Loc.language == "cs" else "What is printed?")
	al.add_theme_color_override("font_color", UiTheme.TEXT)
	_answer_box.add_child(al)
	_answer = LineEdit.new()
	_answer.placeholder_text = ("výstup…" if Loc.language == "cs" else "output…")
	_answer_box.add_child(_answer)
	_choices_box = VBoxContainer.new()
	_answer_box.add_child(_choices_box)
	var right := VBoxContainer.new()
	_results_column = right
	right.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 6)
	_split.add_child(right)
	_tables_heading = _heading("Tabulky" if Loc.language == "cs" else "Tables")
	right.add_child(_tables_heading)
	_tables = RichTextLabel.new()
	_tables.bbcode_enabled = true
	_tables.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_tables.custom_minimum_size.y = 130
	_tables.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_tables.add_theme_color_override("default_color", UiTheme.INK)
	right.add_child(_tables)
	right.add_child(_heading("Výsledky testů" if Loc.language == "cs" else "Test results"))
	_results = RichTextLabel.new()
	_results.bbcode_enabled = true
	_results.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_results.size_flags_stretch_ratio = 1.4
	_results.custom_minimum_size.y = 190
	_results.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_results.add_theme_color_override("default_color", UiTheme.INK)
	_results.meta_clicked.connect(_on_result_meta)
	right.add_child(_results)
	_add_program_console(right)
	_hints = RichTextLabel.new()
	_hints.bbcode_enabled = true
	_hints.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_hints.custom_minimum_size.y = 110
	_hints.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_hints.add_theme_color_override("default_color", UiTheme.INK)
	_hints.visible = false
	right.add_child(_hints)
	_adaptive = RichTextLabel.new()
	_adaptive.name = "Adaptive"
	_adaptive.bbcode_enabled = true
	_adaptive.fit_content = true
	_adaptive.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_adaptive.add_theme_color_override("default_color", UiTheme.INK)
	_adaptive.visible = false
	_adaptive.meta_clicked.connect(_on_adaptive_meta)
	right.add_child(_adaptive)
	_help_timer = Timer.new()
	_help_timer.one_shot = true
	_help_timer.process_callback = Timer.TIMER_PROCESS_IDLE
	_help_timer.timeout.connect(_offer_timed_help)
	add_child(_help_timer)
	# vlevo pomoc, vpravo hlavní akce: Spustit testy, po úspěchu Odevzdat
	var buttons := HFlowContainer.new()
	buttons.add_theme_constant_override("h_separation", 12)
	buttons.add_theme_constant_override("v_separation", 6)
	body.add_child(buttons)
	_hint_btn = Button.new()
	_hint_btn.pressed.connect(take_hint)
	buttons.add_child(_hint_btn)
	_restore_btn.flat = true
	_restore_btn.add_theme_color_override("font_color", UiTheme.DIM)
	buttons.add_child(_restore_btn)
	_export_btn.text = "Uložit do složky" if Loc.language == "cs" else "Save to folder"
	_import_btn.text = "Načíst ze složky" if Loc.language == "cs" else "Load from folder"
	_export_btn.pressed.connect(_save_project)
	_import_btn.pressed.connect(_load_project)
	buttons.add_child(_export_btn)
	buttons.add_child(_import_btn)
	var main_actions := HBoxContainer.new()
	main_actions.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	main_actions.alignment = BoxContainer.ALIGNMENT_END
	main_actions.add_theme_constant_override("separation", 12)
	buttons.add_child(main_actions)
	_run_btn = Button.new()
	_run_btn.text = Loc.t("ui.run_tests")
	_run_btn.custom_minimum_size.x = 200
	_run_btn.pressed.connect(_on_run_pressed)
	main_actions.add_child(_run_btn)
	_turn_in = Button.new()
	_turn_in.text = Loc.t("ui.turn_in")
	_turn_in.disabled = true
	_turn_in.custom_minimum_size.x = 200
	_turn_in.pressed.connect(turn_in)
	main_actions.add_child(_turn_in)
	resized.connect(_resize_quest_panel)
	panel.minimum_size_changed.connect(_queue_quest_resize)
	# D-155: obsah do jednoho kontejneru, aby ho minilekce mohla dočasně nahradit
	_main = VBoxContainer.new()
	_main.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_main.add_theme_constant_override("separation", body.get_theme_constant("separation"))
	for c in body.get_children():
		body.remove_child(c)
		_main.add_child(c)
	body.add_child(_main)
	lesson_panel = LessonPanel.new()
	lesson_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lesson_panel.finished.connect(_on_lesson_finished)
	body.add_child(lesson_panel)


func _heading(text: String) -> Label:
	var l := label(text)
	l.add_theme_color_override("font_color", UiTheme.ACCENT)
	return l


## Jediná zlatá akce: dokud testy neprošly „Spustit testy“, potom „Odevzdat“.
func _mark_main_action(passed: bool) -> void:
	_run_btn.theme_type_variation = "" if passed else "PrimaryButton"
	_turn_in.theme_type_variation = "PrimaryButton" if passed else ""


func _add_program_console(parent: VBoxContainer) -> void:
	var cs := Loc.language == "cs"
	_program_console = VBoxContainer.new()
	_program_console.visible = false
	parent.add_child(_program_console)
	_program_console.add_child(label("Vstup (stdin)" if cs else "Input (stdin)"))
	_restore_btn = Button.new()
	_restore_btn.text = "Obnovit zadání" if cs else "Reset starter"
	_restore_btn.pressed.connect(_confirm_restore_starter)
	_program_input = TextEdit.new()
	_program_input.placeholder_text = "Např. 3 4" if cs else "E.g. 3 4"
	_program_input.custom_minimum_size.y = 70
	_program_console.add_child(_program_input)
	var run := Button.new()
	run.text = "Spustit program" if cs else "Run program"
	run.pressed.connect(run_program)
	_program_console.add_child(run)
	_program_console.add_child(label("Výstup (stdout)" if cs else "Output (stdout)"))
	_program_output = TextEdit.new()
	_program_output.editable = false
	_program_output.add_theme_color_override("font_readonly_color", UiTheme.TEXT)
	_program_output.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_program_output.custom_minimum_size.y = 96
	_program_console.add_child(_program_output)
	_program_status = label("")
	_program_console.add_child(_program_status)


func run_program() -> Dictionary:
	if qdef.get("type") == "native":
		return _run_native_program()
	if qdef.get("type") != "program":
		return {}
	var rt := CodeLanguage.for_quest(qdef).runtime()
	var c: Dictionary = rt.compile(current_code(), Quests.flags_for(qdef), GameState.language)
	_program_output.text = ""
	_program_status.text = ""
	if not c.ok:
		for d in c.diagnostics:
			if d.severity == "error":
				_program_status.text = "%d:%d  %s" % [d.line, d.col, d.message]
				break
		return {"ok": false}
	var r := Quests.run_program(qdef, rt, _program_input.text)
	_program_output.text = r.output
	if not r.ok:
		_program_status.text = Quests.program_error(r)
	return r


## 2. dějství: přelož projekt skutečným kompilátorem a spusť ho s vlastním vstupem.
func _run_native_program() -> Dictionary:
	_program_output.text = ""
	_program_status.text = ""
	if _build_thread != null or Quests.native_job_pending():
		_program_status.text = "Nejdřív nech doběhnout předchozí překlad." if Loc.language == "cs" else "Wait for the previous build to finish."
		return {"ok": false}
	var c := Quests.native_compiler()
	if c.is_empty():
		_program_status.text = "Chybí kompilátor C++: " + CompilerBackend.local_install_command()
		return {"ok": false}
	var id := str(qdef.get("id", "native"))
	var sources := CompilerBackend.write_project(id, Quests.native_files(qdef, current_code()))
	var comp := CompilerBackend.compile(c, sources, CompilerBackend.exe_path(id) if not sources.is_empty() else "")
	if not comp.ok:
		var diags := CompilerErrors.parse(comp.output)
		_program_status.text = (str(diags[0].message) if not diags.is_empty() else comp.output).left(300)
		return {"ok": false, "diagnostics": diags}
	var r := CompilerBackend.run(comp.exe, _program_input.text)
	_program_output.text = r.stdout
	if r.timed_out:
		_program_status.text = "Program běžel moc dlouho a byl ukončen." if Loc.language == "cs" else "The program ran too long and was stopped."
	elif int(r.exit_code) != 0:
		_program_status.text = "Návratový kód %d" % int(r.exit_code)
	return {"ok": not r.timed_out, "output": r.stdout, "exit_code": r.exit_code}


func open_quest(id: String) -> void:
	_keep_draft()
	_field_draft_id = ""
	quest_id = id
	var q: Dictionary = Quests.defs[id]
	var starter := Quests.starting_code(id)
	var code := str(Quests.solutions.get(id, starter))
	if CodeLanguage.for_quest(q).id == "python" and q.type not in ["predict_output", "demo"] and _legacy_cpp_draft(code):
		code = starter
	_open(q, Quests.title(id), Quests.story(id), code)
	_maybe_lesson(q)


func _legacy_cpp_draft(code: String) -> bool:
	var declaration := RegEx.create_from_string("(?m)^\\s*(?:#include\\b|(?:int|void|bool|double|Spell)\\s+\\w+\\s*\\()")
	return declaration.search(code) != null


## D-157: zlatá okénka místo prázdné funkce – jen ve fázi 1 a jen pro čerstvě otevřený úkol (ne rozpracovaný kód).
static func uses_guided_template(q: Dictionary, code: String) -> bool:
	return q.has("guided_template") and GameState.language_phase <= 1 \
		and (code == str(q.get("starter_code", "")) or code == "")


## D-155: úkol přináší pojem, který hráč ještě nezná → nejdřív minilekce (jednou na pojem).
func _maybe_lesson(q: Dictionary) -> void:
	if q.get("type", "") in Lessons.WITHOUT_LESSON:
		return
	var fresh := Lessons.new_concepts(q.get("concepts", []))
	if fresh.is_empty():
		return
	_main.visible = false
	lesson_panel.start(fresh, giver_name(str(q.get("giver", ""))))


static func giver_name(giver: String) -> String:
	if DialogBox.NPC_NAMES.has(giver):
		var n: Array = DialogBox.NPC_NAMES[giver]
		return str(n[0] if Loc.language == "cs" else n[1])
	return ""


func _on_lesson_finished() -> void:
	_main.visible = true
	_refresh_hints()
	if code_panel.visible and code_panel.has_template():
		code_panel.focus_first_hole()
	elif code_panel.visible:
		code_panel.editor.grab_focus()


## Zámek bedny: {entry, phase, template, tests, desc_*}.
func open_function(title: String, desc: String, fdef: Dictionary, code: String, solved := Callable(), field_draft_id := "") -> void:
	_keep_draft()
	quest_id = ""
	_field_draft_id = field_draft_id
	code = str(Quests.solutions.get(field_draft_id, code)) if not field_draft_id.is_empty() else code
	var q := {"id": "", "type": "write_function", "entry": fdef.entry, "phase": int(fdef.get("phase", 1)),
		"code_language": fdef.get("code_language", "cpp"), "starter_code": fdef.template, "tests": fdef.tests, "constraints": {}, "hints": fdef.get("hints", [])}
	_open(q, title, desc, code)
	on_solved = solved


## Výzva z nástěnky (DESIGN_ONBOARDING §7): stejné okno, odměna přes Knowledge.
func open_challenge(ch: Dictionary) -> void:
	_keep_draft()
	_field_draft_id = ""
	quest_id = ""
	on_challenge = func():
		ch["in_time"] = duel_left > 0.0
		Knowledge.on_challenge_completed(ch)
	_open(ch, str(ch.title), str(ch.story), str(ch.starter_code))
	duel_left = float(ch.get("time_limit", 0.0))
	_duel_title = str(ch.title)


## Splněný úkol znovu od začátku a bez nápověd, aby se započítal do procvičení (Quests.can_retake).
func open_retake(id: String) -> void:
	_keep_draft()
	_field_draft_id = ""
	quest_id = ""
	var q: Dictionary = Quests.defs[id].duplicate(true)
	q.erase("hints")
	on_challenge = func():
		Quests.solutions[id] = _tested_code
		Quests.complete_retake(id)
	var cs := Loc.language == "cs"
	_open(q, (Quests.title(id) + (" – bez nápovědy" if cs else " – without hints")), Quests.story(id), str(q.get("starter_code", "")))


## Režim Mistra: vygenerované kolo výzvy (quest typu native bez id) – po vyřešení zavolá on_done.
func open_master(q: Dictionary, on_done: Callable) -> void:
	_keep_draft()
	_field_draft_id = ""
	quest_id = ""
	on_challenge = on_done
	_open(q, str(q.title), str(q.story), str(q.starter_code))


## Stahování kompilátoru skončilo: hráč nemusí mačkat tlačítko.
func _tools_changed() -> void:
	if _compiler_check.is_visible_in_tree():
		_update_compiler_status(false)


func _update_compiler_status(rescan: bool) -> void:
	if not _compiler_check.visible:
		return
	if rescan:
		Quests.rescan_compilers()
	var compiler := Quests.native_compiler()
	var cs := Loc.language == "cs"
	_compiler_check.text = "Znovu zkontrolovat C++" if cs else "Check for C++ again"
	if compiler.is_empty() and rescan:
		LanguageTools.ensure("cpp", true)
	if compiler.is_empty() and LanguageTools.pending():
		_story.text = "Hra zkouší stáhnout kompilátor C++. Chvíli počkej." if cs \
			else "The game is trying to download a C++ compiler. Wait a moment."
	elif compiler.is_empty():
		_story.text = ("Kompilátor C++ chybí. Nainstaluj ho v terminálu a potom stiskni Znovu zkontrolovat C++.\n"
			if cs else "No C++ compiler found. Install it in a terminal, then select Check for C++ again.\n") + CompilerBackend.local_install_command()
	else:
		_story.text = ("Kompilátor nalezen (%s). Stiskni Spustit testy a ověř první překlad."
			if cs else "Compiler found (%s). Select Run tests to check your first build.") % str(compiler.get("name", compiler.kind))


func _open(q: Dictionary, title: String, story: String, code: String) -> void:
	_retire_build()
	qdef = q
	code_panel.code_language = CodeLanguage.for_quest(q)
	(_code_view.syntax_highlighter as LanguageHighlighter).language = code_panel.code_language
	duel_left = 0.0
	_main.visible = true
	lesson_panel.visible = false
	on_solved = Callable()
	_local_hint_level = 0
	_replay_case = -1
	_run_btn.disabled = false
	code_panel.hint_line = -1
	code_panel.early_steps = _can_replay_case()
	failed_runs = int(q.get("used_tries", 0))   # zkouška z nástěnky: zavření okna pokusy nevrací
	last_result = {}
	title_label.text = title
	_story.text = story
	_tables.text = SqlTables.of_quest(q)
	_tables.scroll_to_line(0)
	_tables.visible = not _tables.text.is_empty()
	_tables_heading.visible = _tables.visible
	_compiler_check.visible = q.type == "native" and str(q.get("id", "")) == "r10_kovarna"
	if _compiler_check.visible:
		_update_compiler_status.call_deferred(false)
	_meta.text = _meta_line(q)
	var predict: bool = q.type == "predict_output"
	var parsons: bool = q.type == "parsons"
	code_panel.visible = not predict and not parsons
	_parsons.visible = parsons
	_answer_box.visible = predict
	_program_console.visible = q.type in ["program", "native"]
	_resize_quest_panel()
	_restore_btn.visible = (not quest_id.is_empty() or not _field_draft_id.is_empty()) and q.type != "demo"
	_export_btn.visible = q.get("project", false) and Quests.state("venku_dilna") == "done"
	_import_btn.visible = _export_btn.visible
	_program_input.text = ""
	_program_input.placeholder_text = ""
	for sample in q.get("tests", []):
		if sample.get("visible", true) and not str(sample.get("input", "")).is_empty():
			_program_input.placeholder_text = str(sample.input).trim_suffix("\n")
			break
	_program_output.text = ""
	_program_status.text = ""
	_run_btn.text = ("Spustit ukázku" if Loc.language == "cs" else "Run the demo") if q.type == "demo" else Loc.t("ui.run_tests")
	_adaptive.visible = false
	code_panel.original_code = str(q.get("starter_code", "")) if q.type in ["fix_bug", "modify", "hack"] else ""
	code_panel.history.clear()
	var wait := float(Settings.mode().get("help_after", 0))
	if wait > 0.0 and quest_id != "":
		_help_timer.start(wait)
	if parsons:
		_parsons.setup(q.lines, q.get("distractors", []), hash(q.id) % 1000)
		if Quests.solutions.has(quest_id):
			for line in str(Quests.solutions[quest_id]).split("\n", false):
				_parsons.add_line(line if CodeLanguage.for_quest(q).id == "python" else line.strip_edges())
	elif predict:
		_code_view.text = q.code
		_answer.text = str(Quests.solutions.get(quest_id, "")) if quest_id != "" else ""
		_answer.visible = not q.has("choices")
		for c in _choices_box.get_children():
			c.queue_free()
		_choice = -1
		if q.has("choices"):
			var group := ButtonGroup.new()
			for i in q.choices.size():
				var b := CheckBox.new()
				b.name = "Choice%d" % i
				b.button_group = group
				b.text = str(q.choices[i]).replace("\n", " / ")
				b.toggled.connect(func(on): if on: _choice = i)
				_choices_box.add_child(b)
				if str(q.choices[i]).replace("\\n", "\n") == _answer.text and not _answer.text.is_empty():
					b.button_pressed = true
	else:
		code_panel.flags = Quests.flags_for(q)
		code_panel.entry_function = str(q.get("entry", ""))
		code_panel.statement_limit = int(q.get("constraints", {}).get("max_statements", -1))
		code_panel.locked_lines = []
		if q.type == "hack":
			var lines: PackedStringArray = str(q.starter_code).split("\n")
			for i in lines.size():
				if not lines[i].contains("[EDIT]"):
					code_panel.locked_lines.append(i)
		code_panel.native = q.type == "native"
		code_panel.palette_enabled = not code_panel.native and q.type != "program"
		if code_panel.native:
			_open_native_files(code)
		elif uses_guided_template(q, code):
			# D-157: v 1. regionu se píše jen do zlatých okének – zbytek funkce je hotový a zamčený
			code_panel.set_template(str(q.guided_template))
			_meta.text += ("   ·   Piš do zlatého pole v kódu." if Loc.language == "cs"
				else "   ·   Type in the golden field in the code.")
		else:
			code_panel.set_code(code)
		code_panel.set_variables_visible(q.type not in ["hack", "program", "native"])
		code_panel.refresh_palette()
	_native_file_row.visible = q.type == "native"
	_results.text = "[color=#6b3a2e]%s[/color]" % ("Spusť testy. Skryté případy uvidíš jen jako čísla." if Loc.language == "cs" else "Run the tests. Hidden cases appear as numbers.")
	_turn_in.disabled = true
	_mark_main_action(false)
	_code_heading.visible = not parsons
	var cs := Loc.language == "cs"
	_code_heading.text = ("Kód" if cs else "Code") if predict else ("Tvůj kód" if cs else "Your code")
	_resize_quest_panel()
	_refresh_hints()
	open()
	if predict:
		_answer.grab_focus()
	elif code_panel.visible and code_panel.has_template():
		code_panel.focus_first_hole()
	else:
		code_panel.editor.grab_focus()


func _save_project() -> void:
	_folder_code = current_code()
	_results.text = ProjectFiles.create(CodeLanguage.current().id, "venku_dilna", _folder_code).replace("[", "[lb]")


func _load_project() -> void:
	var lang := CodeLanguage.current().id
	var files := ProjectFiles.sources(lang, ProjectFiles.folder(lang, "venku_dilna"), true)
	if files.is_empty():
		_results.text = "Ve složce chybí čitelný kód." if Loc.language == "cs" else "No readable code in the folder."
		return
	var code := ProjectFiles.join(lang, files)
	if current_code() in [code, _folder_code]:
		_take_project(code)
		return
	var confirm := ConfirmationDialog.new()
	confirm.name = "ReplaceCode"
	confirm.dialog_text = ("Kód ve hře se od složky liší. Nahradit celý kód ve hře soubory ze složky?\n%s" if Loc.language == "cs"
		else "The code in the game differs from the folder. Replace all of it with the files from the folder?\n%s") % ", ".join(files.keys())
	confirm.confirmed.connect(func():
		_take_project(code)
		confirm.queue_free())
	confirm.canceled.connect(confirm.queue_free)
	add_child(confirm)
	confirm.popup_centered()


func _take_project(code: String) -> void:
	_retire_build()
	code_panel.remember()
	if qdef.type == "native":
		_open_native_files(code)
	else:
		code_panel.set_code(code)
	_folder_code = current_code()
	last_result = {}
	_turn_in.disabled = true
	_mark_main_action(false)
	_results.text = ("Načteno. Spusť testy." if Loc.language == "cs" else "Loaded. Run the tests.")


## 2. dějství: projekt z více souborů – záložka na soubor, editor ukazuje vybraný soubor.
func _open_native_files(code: String) -> void:
	_new_file_name.hide()
	_new_file_name.clear()
	_new_file_name.tooltip_text = ""
	_new_file_name.placeholder_text = "dil.cpp" if Loc.language == "cs" else "part.cpp"
	_native_files = {}   # přidání záložek vyvolá tab_changed – bez souborů ho _on_file_tab ignoruje
	_file_tabs.clear_tabs()
	var files := CompilerBackend.split_files(code)
	for name in files:
		_file_tabs.add_tab(str(name))
	_native_files = files
	_native_current = str(files.keys()[0])
	_file_tabs.current_tab = 0
	code_panel.set_code(str(_native_files[_native_current]))


func _submit_new_file(value: String) -> void:
	var name := value.strip_edges()
	var taken := _native_files.keys() + Array(qdef.get("bundled", []))
	if not CompilerBackend.project_file_allowed(name) or taken.any(func(file): return str(file).to_lower() == name.to_lower()):
		_new_file_name.tooltip_text = "Zadej jedinečný název, např. dil.cpp nebo dil.h." if Loc.language == "cs" else "Enter a unique name, such as part.cpp or part.h."
		_new_file_name.placeholder_text = "Neplatný název" if Loc.language == "cs" else "Invalid name"
		_new_file_name.clear()
		_new_file_name.grab_focus()
		return
	_native_files[name] = ""
	_file_tabs.add_tab(name)
	select_file(name)
	_new_file_name.clear()
	_new_file_name.hide()
	code_panel.editor.grab_focus()


func _on_file_tab(index: int) -> void:
	if not code_panel.native or index < 0 or index >= _native_files.size():
		return
	if str(_native_files.keys()[index]) == _native_current:
		return
	_native_files[_native_current] = code_panel.get_code()
	_native_current = str(_native_files.keys()[index])
	code_panel.set_code(str(_native_files[_native_current]))


## Testy / skriptovaný hráč: přepni na soubor podle jména.
func select_file(name: String) -> bool:
	var i := _native_files.keys().find(name)
	if i < 0:
		return false
	_file_tabs.current_tab = i
	_on_file_tab(i)
	return true


func _queue_quest_resize() -> void:
	if is_inside_tree() and not get_tree().process_frame.is_connected(_resize_quest_panel):
		get_tree().process_frame.connect(_resize_quest_panel, CONNECT_ONE_SHOT)


func _resize_quest_panel() -> void:
	var available_size := (get_viewport_rect().size - Vector2(36, 36)).max(Vector2.ONE)
	var narrow := available_size.x < 1180.0
	_split.vertical = narrow
	# D-267: okno se samo nezvětšuje; když se nevejde ani nejmenší, zmenší se celé
	var smallest := Vector2(760, 820) if narrow else Vector2(1180, 660)
	var factor := minf(1.0, minf(available_size.x / smallest.x, available_size.y / smallest.y))
	var target := (available_size / factor).max(Vector2.ONE).min(win_size)
	# pod sebou je málo výšky, oddíly si vystačí s menším minimem a posouvají se
	_results.custom_minimum_size.y = 120.0 if narrow else 190.0
	_hints.custom_minimum_size.y = 70.0 if narrow else 110.0
	_results_column.custom_minimum_size = Vector2(0.0, 200.0) if narrow else Vector2(minf(620.0, target.x * 0.33), 0.0)
	# D-193: obsah (např. minilekce) může chtít víc místa, než je cíl – pak okno zmenšíme, aby nepřeteklo z obrazovky
	var need := panel.get_combined_minimum_size()
	if need.x > target.x or need.y > target.y:
		factor = clampf(minf(available_size.x / maxf(need.x, target.x), available_size.y / maxf(need.y, target.y)), 0.4, factor)
		target = target.max(need)
	panel.pivot_offset = target / 2.0
	panel.scale = Vector2.ONE * factor
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _meta_line(q: Dictionary) -> String:
	var parts: Array = []
	var cs := Loc.language == "cs"
	var type_names := {"write_function": ["Napiš funkci", "Write a function"], "fix_bug": ["Oprav chybu", "Fix the bug"],
		"fill_blanks": ["Doplň kód", "Fill in the code"], "predict_output": ["Předpověz výstup", "Predict the output"],
		"puzzle": ["Puzzle", "Puzzle"], "hack": ["Hack", "Hack"], "combat": ["Bojová výzva", "Combat challenge"],
		"parsons": ["Seřaď řádky", "Order the lines"], "demo": ["Ukázka", "Demo"], "modify": ["Uprav kód", "Change the code"],
		"program": ["Napiš program", "Write a program"],
		"native": ["Skutečný program – přeloží ho tvůj kompilátor", "Real program – your compiler builds it"]}
	if q.get("code_language", "") == "sql":
		type_names.write_function = ["Napiš SQL", "Write SQL"]
	parts.append(type_names[q.type][0 if cs else 1] if type_names.has(q.type) else str(q.type))
	if q.get("signature", "") != "":
		parts.append(q.signature)
	var c: Dictionary = q.get("constraints", {})
	if c.has("max_statements"):
		parts.append(("max. %d příkazů" if cs else "max. %d statements") % int(c.max_statements))
	if c.has("max_changes"):
		parts.append(("max. %d úprav" if cs else "max. %d changes") % int(c.max_changes))
	if q.has("hack_points"):
		parts.append("%d Hack Points" % int(q.hack_points))
	var things := {"loops": ["cykly", "cyklus", "loops"], "conditions": ["podmínky", "podmínku", "conditions"]}
	for f in c.get("forbidden", []):
		parts.append(("zakázáno: " if cs else "forbidden: ") + str(things[f][0 if cs else 2] if things.has(f) else f))
	for f in c.get("must_use", []):
		parts.append(("použij: " if cs else "use: ") + str(things[f][1 if cs else 2] if things.has(f) else f))
	if q.get("stars", {}).has("statements_le"):
		parts.append(("★★★ za ≤ %d příkazů" if cs else "★★★ for ≤ %d statements") % int(q.stars.statements_le))
	return "  ·  ".join(parts)


func close() -> void:
	_keep_draft()
	_retire_build()
	super()


## Rozepsané řešení se uloží při zavření i při otevření úkolu přes deník, když tu už nějaký otevřený je.
func _keep_draft() -> void:
	var draft_id := quest_id if not quest_id.is_empty() else _field_draft_id
	if visible and not draft_id.is_empty() and (quest_id.is_empty() or Quests.state(draft_id) == "active"):
		var code := current_code()
		if code != Quests.solutions.get(draft_id, null):
			Quests.solutions[draft_id] = code
			GameState.autosave()


func _confirm_restore_starter() -> void:
	var confirm := ConfirmationDialog.new()
	confirm.dialog_text = "Nahradit rozepsané řešení původní šablonou?" if Loc.language == "cs" else "Replace your draft with the original starter?"
	confirm.confirmed.connect(func():
		if not quest_id.is_empty():
			var id := quest_id
			quest_id = ""      # rozepsaný kód se teď nemá uložit zpátky
			Quests.solutions.erase(id)
			open_quest(id)
			GameState.autosave()
		elif not _field_draft_id.is_empty():
			Quests.solutions.erase(_field_draft_id)
			code_panel.set_code(str(qdef.starter_code))
			GameState.autosave()
		confirm.queue_free())
	confirm.canceled.connect(confirm.queue_free)
	add_child(confirm)
	confirm.popup_centered()


func current_code() -> String:
	match qdef.get("type", ""):
		"predict_output":
			if qdef.has("choices"):
				return str(qdef.choices[_choice]).replace("\\n", "\n") if _choice >= 0 else ""
			return _answer.text
		"parsons": return _parsons.code()
		"native":
			_native_files[_native_current] = code_panel.get_code()
			return CompilerBackend.join_files(_native_files)
	return code_panel.get_code()


## Skriptovaný hráč / testy: vyber odpověď z možností.
func choose(index: int) -> void:
	_choice = index
	var b: CheckBox = _choices_box.get_node_or_null("Choice%d" % index)
	if b:
		b.button_pressed = true


func parsons_panel() -> ParsonsPanel:
	return _parsons


func _can_replay_case() -> bool:
	return qdef.get("type", "") not in ["hack", "program", "native", "parsons", "predict_output", "demo"] \
		and qdef.has("entry") and not str(qdef.entry).is_empty() and qdef.has("tests") \
		and not qdef.tests.any(func(test): return test.has("fixture"))


## Panel proměnných používá vybraný viditelný test nebo první viditelný test v zadání.
func _quest_trace(rt: RefCounted, statements: bool) -> Dictionary:
	if qdef.is_empty() or not qdef.has("entry"):
		return {}
	var case := {}
	var tests: Array = qdef.get("tests", [])
	if _replay_case >= 0:
		case = tests[_replay_case]
	else:
		for t in tests:
			if t.get("visible", true):
				case = t
				break
	var args: Array = case.get("args", [])
	var options := {"max_steps": 20000, "trace": true, "trace_statements": statements, "max_trace": 200}
	if not CodeLanguage.for_quest(qdef).is_cpp():
		args = Quests.json_value(args)
		options.merge(Quests.run_options(case, 20000))
	rt.set_host(func(_fn, _a): return null)
	return rt.run(str(qdef.entry), args, options)


func _on_run_pressed() -> void:
	if qdef.get("type", "") == "native":
		run_tests_async()
	else:
		run_tests()


## 2. dějství: překlad a testy ve vlákně, okno mezitím ukazuje „Překládám…“.
func run_tests_async() -> void:
	if _build_thread != null:
		return
	if Quests.native_job_pending():
		_results.text = "Dobíhá předchozí překlad. Zkus to za chvíli." if Loc.language == "cs" else "An earlier build is finishing. Try again shortly."
		return
	code_panel.remember()
	_build_code = current_code()
	_run_btn.disabled = true
	_turn_in.disabled = true
	_mark_main_action(false)
	_results.text = "[color=#6b3a2e]%s[/color]" % ("Překládám a spouštím testy…" if Loc.language == "cs" else "Compiling and running tests…")
	var q := qdef.duplicate(true)
	var code := _build_code
	_build_thread = Thread.new()
	if _build_thread.start(Quests.evaluate_def.bind(q, code)) != OK:
		_build_thread = null
		_run_btn.disabled = false
		_results.text = "Překlad se nepodařilo spustit." if Loc.language == "cs" else "Could not start the build."


func _process(delta: float) -> void:
	if duel_left > 0.0 and visible:
		duel_left = maxf(0.0, duel_left - delta)
		var cs := Loc.language == "cs"
		if duel_left > 0.0:
			title_label.text = ("Souboj: %s – zbývá %d s" if cs else "Duel: %s – %d s left") % [_duel_title, ceili(duel_left)]
		else:
			title_label.text = ("Souboj: %s – čas vypršel (dokonči bez bonusu)" if cs else "Duel: %s – time is up (finish without bonus)") % _duel_title
	if _build_thread != null and not _build_thread.is_alive():
		var r: Dictionary = _build_thread.wait_to_finish()
		_build_thread = null
		_run_btn.disabled = false
		if visible and current_code() == _build_code:
			_apply_result(r, _build_code)
		else:
			_results.text = "Kód se změnil. Spusť testy znovu." if Loc.language == "cs" else "The code changed. Run the tests again."


func _retire_build() -> void:
	if _build_thread != null:
		Quests.retire_native_job(_build_thread)
		_build_thread = null
		_run_btn.disabled = false


func _exit_tree() -> void:
	_retire_build()


func run_tests() -> Dictionary:
	if qdef.get("type", "") not in ["predict_output", "parsons"]:
		code_panel.remember()
	var code := current_code()
	var r: Dictionary = Quests.evaluate(quest_id, code) if quest_id != "" else Quests.evaluate_def(qdef, code)
	return _apply_result(r, code)


func _apply_result(r: Dictionary, code: String) -> Dictionary:
	last_result = r
	_tested_code = code
	if not r.passed:
		failed_runs += 1
	if not r.passed and quest_id != "":
		Quests.note_test_failure(quest_id)
	_results.text = format_results(r)
	_turn_in.disabled = not r.passed
	if qdef.has("exam") and not r.passed:
		_exam_attempt_failed()
	_mark_main_action(r.passed)
	Audio.play_sfx("tests_pass" if r.passed else "tests_fail", -5.0)   # D-195
	if r.passed:
		_help_timer.stop()
	_refresh_adaptive()
	return r


## Zkouška z nástěnky má omezený počet spuštění testů. Po posledním se vrátí později.
func _exam_attempt_failed() -> void:
	var cs := Loc.language == "cs"
	qdef.used_tries = failed_runs
	var left := int(qdef.tries) - failed_runs
	if left > 0:
		_results.text += "\n\n" + (("Zbývá pokusů: %d." if cs else "Attempts left: %d.") % left)
		return
	_run_btn.disabled = true
	Knowledge.on_exam_failed(qdef)
	_results.text += "\n\n" + (("Zkouška dnes nevyšla. Zopakuj si pojem „%s“ v Kodexu, za dva další úkoly se vrátí na nástěnku." if cs
		else "Not this time. Review “%s” in the Codex. The exam returns to the board after two more quests.") % Knowledge.name_of(str(qdef.exam)))


## Adaptivní pomoc: po 3 neúspěších nápověda zdarma, po 5 podobný vyřešený příklad.
func _refresh_adaptive() -> void:
	if quest_id == "":
		_adaptive.visible = false
		return
	match Quests.adaptive_offer(quest_id):
		"hint":
			_adaptive.text = ("[b]Nedaří se?[/b] To je normální. [url=hint][color=#7a1f2b]Ukaž první nápovědu (zdarma)[/color][/url]" if Loc.language == "cs" else "[b]Stuck?[/b] That is normal. [url=hint][color=#7a1f2b]Show the first hint (free)[/color][/url]")
			_adaptive.visible = true
		"example":
			var sim: Dictionary = qdef.similar
			_adaptive.text = "[b]Podobný příklad[/b] – jiná úloha, stejný princip:\n%s\n[code]%s[/code]\n[i]%s[/i]" % [
				Tutorial.txt(sim.title), str(sim.code).replace("[", "[lb]"), Tutorial.txt(sim.explain)]
			_adaptive.visible = true
		"solution":
			_adaptive.text = ("[b]Pořád to nejde?[/b] [url=solution][color=#7a1f2b]Ukaž hotové řešení[/color][/url] a projdi si ho řádek po řádku. Úkol pak v deníku zopakuj bez nápovědy." if Loc.language == "cs"
				else "[b]Still stuck?[/b] [url=solution][color=#7a1f2b]Show the full solution[/color][/url] and read it line by line. Then repeat the quest without hints from your journal.")
			_adaptive.visible = true
		_:
			_adaptive.visible = false


func _on_adaptive_meta(meta) -> void:
	if str(meta) == "hint" and quest_id != "":
		Quests.reveal_free_hint(quest_id)
		_refresh_hints()
		_adaptive.visible = false
	elif str(meta) == "solution" and quest_id != "":
		_adaptive.text = "[code]%s[/code]" % str(qdef.solution).replace("[", "[lb]")


## Režim Učeň: 90 s bez úspěchu → nabídka pomoci.
func _offer_timed_help() -> void:
	if not visible or quest_id == "" or last_result.get("passed", false):
		return
	_adaptive.text = ("[b]Potřebuješ pomoct?[/b] [url=hint][color=#7a1f2b]Ukaž nápovědu[/color][/url]  ·  Najeď myší na slova v kódu – každé má vysvětlení." if Loc.language == "cs" else "[b]Need help?[/b] [url=hint][color=#7a1f2b]Show a hint[/color][/url]  ·  Hover over words in the code – each one has an explanation.")
	_adaptive.visible = true


## Výsledky pro hráče: viditelné testy se vstupem, očekávanou a skutečnou hodnotou, skryté jen číslo + kategorie.
func format_results(r: Dictionary) -> String:
	var lines: Array[String] = []
	if not r.compile_errors.is_empty():
		var linker_only: bool = r.compile_errors.all(func(d): return d.get("stage", "") == "linker")
		lines.append("[color=#7a1f2b][b]%s[/b][/color]" % ("Překlad prošel, ale linker nesestavil program:" if linker_only else "Kód se nezkompiloval:"))
		for d in r.compile_errors:
			# D-193: hláška herního kompilátoru je i s vysvětlením pod kódem – tady stačí krátký řádek
			if d.has("explanation_cs"):
				lines.append(_diag_line(d))
			else:
				lines.append("[color=#7a1f2b]✗[/color] %s %d · %s" % ["Řádek" if Loc.language == "cs" else "Line", int(d.get("line", 0)), CodePanel.inline_message(d).replace("[", "[lb]")])
		if not r.compile_errors.any(func(d): return d.has("explanation_cs")):
			lines.append("[color=#6b3a2e]%s[/color]" % ("Jak to opravit, najdeš pod kódem." if Loc.language == "cs" else "How to fix it is shown below the code."))
	if not r.get("warnings", []).is_empty():
		lines.append("[color=#8a5a00][b]Varování kompilátoru:[/b][/color]")
		for d in r.warnings:
			lines.append(_diag_line(d))
	for v in r.violations:
		lines.append("[color=#7a1f2b]⚠ %s[/color]" % v)
	for note in r.get("info", []):
		lines.append("[color=#1d3b2a]ℹ %s[/color]" % str(note).replace("[", "[lb]"))
	if qdef.type == "demo":
		for t in r.results:
			lines.append("[b]Výstup:[/b]\n[code]%s[/code]" % str(t.actual).replace("[", "[lb]"))
		lines.append("\n[color=#2f6b3a]Ukázka proběhla. Zkus v kódu něco změnit a spustit znovu – pak odevzdej.[/color]")
		return "\n".join(lines)
	var entry: String = qdef.get("entry", "")
	if not r.results.is_empty() and qdef.type not in ["predict_output"]:
		var passed_count: int = r.results.filter(func(t): return t.passed).size()
		var cs := Loc.language == "cs"
		var verdict := "[color=#2f6b3a]✓ %s[/color]" % ("prošlo" if cs else "passed") if passed_count == r.results.size() \
			else "[color=#7a1f2b]✗ %s[/color]" % ("neprošlo" if cs else "failed")
		lines.append("[b]%s %d / %d[/b]  %s\n" % ["Testy" if cs else "Tests", passed_count, r.results.size(), verdict])
	for t in r.results:
		var ok: bool = t.passed
		var mark := "[color=#2f6b3a]✓[/color]" if ok else "[color=#7a1f2b]✗[/color]"
		if qdef.type == "predict_output":
			lines.append("%s tvoje odpověď: „%s“%s" % [mark, t.actual, "" if ok else "  – zkus kód projít řádek po řádku"])
		elif qdef.type == "hack":
			lines.append("%s %s  (cíl: %s)" % [mark, t.actual, t.expect])
		elif t.visible and qdef.type in ["program", "native"]:
			lines.append("%s stdin: [code]%s[/code]\nstdout: [code]%s[/code]" % [
				mark, str(t.input).c_escape().replace("[", "[lb]"), str(t.actual).c_escape().replace("[", "[lb]")])
			if not ok:
				lines.append(("Očekáváno: " if Loc.language == "cs" else "Expected: ") + "[code]%s[/code]" % str(t.expect).c_escape().replace("[", "[lb]"))
				if not t.message.is_empty():
					lines.append(str(t.message).replace("[", "[lb]"))
		elif t.visible and t.has("tables"):
			lines.append(_table_result(t, mark))
		elif t.visible:
			var call := "%s(%s)" % [entry, ", ".join(t.args.map(func(a): return _fmt(a)))]
			if ok:
				lines.append("%s %s → %s" % [mark, call, _fmt(t.actual)])
			else:
				var wording := "[b]Pro vstup %s[/b]\n     očekáváno: [color=#2f6b3a][b]%s[/b][/color]\n     dostal jsi: [color=#7a1f2b][b]%s[/b][/color]" if Loc.language == "cs" \
					else "[b]For %s[/b]\n     expected: [color=#2f6b3a][b]%s[/b][/color]\n     you got: [color=#7a1f2b][b]%s[/b][/color]"
				lines.append(mark + " " + wording % [call, _fmt(t.expect), _fmt(t.actual)])
				if _can_replay_case():
					var replay := "Přehrát tento případ krok za krokem" if Loc.language == "cs" else "Step through this case"
					lines.append("[url=case:%d][color=#653900]%s[/color][/url]" % [int(t.index), replay])
		else:
			if ok:
				lines.append("%s skrytý test č. %d" % [mark, t.index])
			else:
				var cat: String = t.category if bool(Settings.mode().get("hidden_test_categories", true)) else ""
				lines.append("%s skrytý test č. %d selhal%s" % [mark, t.index, (" (%s)" % cat) if cat != "" else ""])
	var scene := showcase_text(qdef, r)
	if scene != "":
		lines.append("\n[color=#3a2a6b][b]%s[/b] %s[/color]" % ["Ve světě:" if Loc.language == "cs" else "In the world:", scene.replace("[", "[lb]")])
	if not r.passed and qdef.type not in ["predict_output", "hack", "demo", "program", "native"]:
		for m in EditorHelp.test_mistakes(current_code(), r):
			lines.append("[color=#1d3b2a]Tip: %s[/color]" % m)
		# D-159: lidská rada podle pojmu úkolu (stejná zásada jako v minilekci)
		for c in qdef.get("concepts", []):
			var mistake := Lessons.mistake(str(c))
			if mistake != "":
				lines.append("[color=#1d3b2a]%s %s[/color]" % ["Častá chyba:" if Loc.language == "cs" else "Common mistake:", mistake.replace("[", "[lb]")])
				break
		var quip := npc_quip(str(qdef.get("giver", "")), not r.compile_errors.is_empty())
		if quip != "":
			lines.append("[i]%s[/i]" % quip.replace("[", "[lb]"))
		if failed_runs >= 2 and _can_replay_case():
			var first := _first_failed_visible(r)
			if first > 0:
				lines.append("[url=case:%d][b][color=#653900]> %s[/color][/b][/url]" % [first,
					"Ukaž mi, co se stalo – projdi kód krok za krokem" if Loc.language == "cs" else "Show me what happened – step through the code"])
	if r.has("statements") and int(r.statements) > 0:
		lines.append("\n[color=#6b3a2e]Příkazů: %d[/color]" % int(r.statements))
	if r.passed:
		var preview := Quests.compute_stars(quest_id, r) if quest_id != "" else 1
		lines.append("\n[color=#2f6b3a][b]Všechny testy prošly![/b][/color]  %s" % ("★".repeat(preview) + "☆".repeat(3 - preview)))
	return "\n".join(lines)


func _first_failed_visible(r: Dictionary) -> int:
	for t in r.get("results", []):
		if not t.passed and t.get("visible", false):
			return int(t.index)
	return 0


## D-158: scénka „co tvůj kód udělal ve světě“ – z prvního viditelného testu a skutečného výsledku.
static func showcase_text(q: Dictionary, r: Dictionary) -> String:
	var sc: Dictionary = q.get("showcase", {})
	if sc.is_empty() or not r.get("compile_errors", []).is_empty():
		return ""
	var t: Dictionary = {}
	for x in r.get("results", []):
		if x.get("visible", false):
			t = x
			break
	if t.is_empty():
		return ""
	var cs := Loc.language == "cs"
	var ok: bool = t.passed
	var key := ("cs" if cs else "en") if ok or not sc.has("bad_cs") else ("bad_cs" if cs else "bad_en")
	var text := str(sc.get(key, ""))
	var args: Array = t.get("args", [])
	var actual: Variant = t.get("actual")
	if t.has("tables"):   # SQL: první řádek první tabulky a poslední sloupec prvního řádku výsledku
		var first: Dictionary = t.tables.values()[0] if not t.tables.is_empty() else {}
		args = first.rows[0] if not first.get("rows", []).is_empty() else []
		if actual is Array:
			actual = actual[0][-1] if not actual.is_empty() else ("nic" if cs else "nothing")
	for i in args.size():
		var shown := _fmt(args[i])
		text = text.replace("{%d}" % i, shown.trim_prefix("\"").trim_suffix("\"") if t.has("tables") else shown)
	text = text.replace("{result}", _fmt(actual).trim_prefix("\"").trim_suffix("\""))
	if sc.has("words") and typeof(actual) == TYPE_BOOL:
		var w: Array = sc.words["true" if actual else "false"]
		text = text.replace("{result_word}", str(w[0] if cs else w[1]))
	return text


## D-159: vtipná hláška zadavatele, když kód nefunguje (technický popis zůstává nad ní).
const QUIPS := {
	"smith": [["Kovář: „Tohle se neukove. Bez středníku je to jak kladivo bez násady.“", "Kovář: „Pruty pořád nesedí. Změř to znovu, učni.“"],
		["Smith: “This won't forge. Without a semicolon it's a hammer without a handle.”", "Smith: “The bars still don't match. Measure again, apprentice.”"]],
	"merchant": [["Obchodník: „S takovým kódem bych prodával jablka zadarmo!“", "Obchodník: „Čísla nesedí. Zákazník mi utíká!“"],
		["Merchant: “With code like this I'd give apples away for free!”", "Merchant: “The numbers are off. My customer is leaving!”"]],
	"baker": [["Pekař: „Těsto mi zase spadlo. Kouzlo se ani nerozpéklo.“", "Pekař: „Bochníky jsou křivé. Zkus to ještě jednou.“"],
		["Baker: “My dough collapsed again. The spell didn't even rise.”", "Baker: “The loaves are lopsided. Try again.”"]],
	"elder": [["Stařešina: „Pokladnice se ani nehnula. Podívej se na to klidně ještě jednou.“", "Stařešina: „Počty nesedí, ale nikam nespěcháme.“"],
		["Elder: “The treasury didn't budge. Take another calm look.”", "Elder: “The count is off, but there is no hurry.”"]],
	"guard": [["Strážný: „Stůj! Tohle kouzlo nemá propustku – nezkompiluje se.“", "Strážný: „Pokladna nesedí. Přepočítej to.“"],
		["Guard: “Halt! This spell has no pass – it doesn't compile.”", "Guard: “The chest doesn't add up. Count again.”"]],
	"villager": [["Vesničanka: „Vajíčka mi vypadla z košíku!“", "Vesničanka: „Hm, to se nepočítá tak, jak myslíš.“"],
		["Villager: “The eggs fell out of my basket!”", "Villager: “Hm, that's not how it adds up.”"]],
	"well": [["Studna jen zabublá. Runy se nerozsvítily.", "Mříž zaskřípe, ale nepohne se."],
		["The well just gurgles. The runes stay dark.", "The grate creaks but doesn't move."]],
}


static func npc_quip(giver: String, compile_error: bool) -> String:
	if not QUIPS.has(giver):
		return ""
	var pair: Array = QUIPS[giver][0 if Loc.language == "cs" else 1]
	return str(pair[0] if compile_error else pair[1])


## Hláška kompilátoru: skutečný kompilátor (soubor:řádek, originální text, české vysvětlení), herní interpret jen řádek.
static func _diag_line(d: Dictionary) -> String:
	if not d.has("explanation_cs"):
		return CodePanel.format_diagnostic(d, true)
	var line := int(d.get("line", 0))
	var file := str(d.get("file", ""))
	var where := "linker" if d.get("stage", "") == "linker" else ("%s:%d" % [file, line] if line > 0 else file)
	where = where.replace("[", "[lb]")
	if line > 0:
		where = "[url=native:%d:%d:%s]%s[/url]" % [line, int(d.get("col", 1)), file.uri_encode(), where]
	var detail := str(d.get("message", "")).replace("[", "[lb]")
	var explanation: String = d.explanation_cs if Loc.language == "cs" else d.explanation_en
	return "%s\n[b]%s[/b]\n[code]%s[/code]" % [where, explanation.replace("[", "[lb]"), detail] if not explanation.is_empty() else "%s\n[code]%s[/code]" % [where, detail]


func _on_result_meta(meta: Variant) -> void:
	var link := str(meta)
	if link.begins_with("case:"):
		if not _can_replay_case():
			return
		var index := link.substr(5).to_int() - 1
		var tests: Array = qdef.tests
		if index >= 0 and index < tests.size() and tests[index].get("visible", true):
			_replay_case = index
			code_panel.replay_trace()
		return
	if not link.begins_with("native:"):
		code_panel._on_meta(link)
		return
	var file := link.get_slice(":", 3).uri_decode().replace("\\", "/")
	if qdef.type == "native":
		if not select_file(file) and not select_file(file.get_file()):
			return
	code_panel.go_to_line(int(link.get_slice(":", 1)), int(link.get_slice(":", 2)))


## Výsledek testu v SQL: co dotaz vrátil, při chybě i co měl vrátit a z jakých tabulek.
func _table_result(t: Dictionary, mark: String) -> String:
	var cs := Loc.language == "cs"
	var got: String = SqlTables.rows(t.columns, t.actual) if t.actual is Array else "[color=#7a1f2b][b]%s[/b][/color]" % str(t.actual).replace("[", "[lb]")
	if t.passed:
		return "%s [b]%s %d[/b]\n%s" % [mark, "Test", int(t.index), got]
	var expected := SqlTables.rows(t.columns if t.actual is Array and _same_width(t) else [], t.expect)
	return "%s [b]%s %d[/b]\n%s\n%s\n[color=#2f6b3a][b]%s[/b][/color]\n%s\n[color=#7a1f2b][b]%s[/b][/color]\n%s" % [mark, "Test", int(t.index),
		"Pro tyto tabulky:" if cs else "For these tables:", SqlTables.view(t.tables), "očekáváno:" if cs else "expected:", expected,
		"dostal jsi:" if cs else "you got:", got]


static func _same_width(t: Dictionary) -> bool:
	return t.expect.is_empty() or t.expect[0].size() == t.columns.size()


## Čísla z JSONu jsou float – celá čísla vypisuj bez „.0“.
static func _fmt(v) -> String:
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)) and absf(v) < 1e9:
		return str(int(v))
	if typeof(v) == TYPE_DICTIONARY:
		return "{" + ", ".join(v.keys().map(func(k): return "%s: %s" % [k, _fmt(v[k])])) + "}"
	if typeof(v) == TYPE_STRING:
		return "\"%s\"" % v
	return str(v).replace("[", "[lb]")


func take_hint() -> String:
	if quest_id == "":
		var hints: Array = qdef.get("hints", [])
		if _local_hint_level >= hints.size():
			return ""
		var hint := Tutorial.txt(hints[_local_hint_level]) if hints[_local_hint_level] is Dictionary else str(hints[_local_hint_level])
		_local_hint_level += 1
		_refresh_hints()
		return hint
	var text := Quests.reveal_hint(quest_id)
	if text == "":
		Audio.play_sfx("error", -6.0)
	_refresh_hints()
	return text


func _refresh_hints() -> void:
	if quest_id == "":
		var hints: Array = qdef.get("hints", [])
		_hint_btn.visible = not hints.is_empty()
		_hint_btn.disabled = _local_hint_level >= hints.size()
		_hints.visible = _local_hint_level > 0
		_hint_btn.text = ("Nápověda %d/%d" if Loc.language == "cs" else "Hint %d/%d") % [mini(_local_hint_level + 1, hints.size()), hints.size()]
		var lines: Array[String] = []
		for i in _local_hint_level:
			var text := Tutorial.txt(hints[i]) if hints[i] is Dictionary else str(hints[i])
			lines.append("%d. %s" % [i + 1, text.replace("[", "[lb]")])
		_hints.text = "\n".join(lines)
		return
	if Quests.defs[quest_id].get("hints", []).is_empty():
		_hint_btn.visible = false
		_hints.visible = false
		return
	_hint_btn.visible = true
	var level := int(Quests.hint_level.get(quest_id, 0))
	var total: int = Quests.defs[quest_id].hints.size()
	if level >= total:
		_hint_btn.disabled = true
		_hint_btn.text = ("Nápovědy vyčerpány" if Loc.language == "cs" else "No hints left")
	else:
		var cost := Quests.hint_cost(level + 1)
		_hint_btn.disabled = GameState.hint_runes < cost
		var cs := Loc.language == "cs"
		var price := ("zdarma" if cs else "free") if cost == 0 else (("%d runa" if cost == 1 else "%d runy") if cs else ("%d rune" if cost == 1 else "%d runes")) % cost
		_hint_btn.text = ("Nápověda %d/%d (%s)  · runy: %d" if cs else "Hint %d/%d (%s)  · runes: %d") % [level + 1, total, price, GameState.hint_runes]
	var shown := Quests.revealed_hints(quest_id)
	_hints.visible = not shown.is_empty()
	code_panel.show_hint_line(Quests.hint_line(qdef) if level >= 1 else -1)
	var lines: Array = []
	for i in shown.size():
		lines.append("[b]%d.[/b] %s" % [i + 1, str(shown[i]).replace("[", "[lb]")])
	var notice := ""
	if level >= Quests.LAST_HINT:
		notice = "Úkol dá 1★ a polovinu odměny a do procvičení se nepočítá. Zbytek získáš, když ho pak v deníku zopakuješ bez nápovědy." if Loc.language == "cs" \
			else "This quest gives 1★ and half the reward, and does not count as practice. Repeat it without hints from your journal to earn the rest."
	elif level == Quests.LAST_HINT - 1 and total >= Quests.LAST_HINT and Quests.max_hint_level() >= Quests.LAST_HINT:
		notice = "Další nápověda ukáže velkou část řešení. Úkol pak dá polovinu odměny a do procvičení se započítá, až ho zopakuješ bez ní." if Loc.language == "cs" \
			else "The next hint reveals much of the solution. The quest then gives half the reward and counts as practice only after you repeat it without hints."
	if notice != "":
		lines.append("[i][color=#7a1f2b]%s[/color][/i]" % notice)
	_hints.text = "\n".join(lines)


## D-160: odznaky stylu po odevzdání – hvězdy se ukážou i s tím, za co jsou.
signal badges_earned(text: String)


func _announce_badges(r: Dictionary) -> void:
	if quest_id == "":
		return
	var cs := Loc.language == "cs"
	var got: Array[String] = []
	var stars_cfg: Dictionary = qdef.get("stars", {})
	if stars_cfg.get("no_hints", false) and int(Quests.hint_level.get(quest_id, 0)) == 0:
		got.append("bez nápovědy" if cs else "no hints")
	if stars_cfg.get("first_try", false) and failed_runs == 0:
		got.append("na první pokus" if cs else "first try")
	if stars_cfg.has("statements_le") and int(r.get("statements", 99)) <= int(stars_cfg.statements_le):
		got.append("nejkratší řešení" if cs else "shortest solution")
	var stars := Quests.compute_stars(quest_id, r)
	var text := ("%s  %s" % ["★".repeat(stars) + "☆".repeat(3 - stars), "  ·  ".join(got)]).strip_edges()
	badges_earned.emit(text)


func turn_in() -> bool:
	if _build_thread != null or (qdef.get("type") == "native" and Quests.native_job_pending()):
		return false
	if quest_id != "":
		var code := current_code()
		# skutečný kompilátor: kód, který právě prošel testy, se znovu nepřekládá
		var reuse: bool = qdef.get("type", "") == "native" and code == _tested_code and bool(last_result.get("passed", false))
		var r := Quests.submit_result(quest_id, code, last_result) if reuse else Quests.submit(quest_id, code)
		last_result = r
		_results.text = format_results(r)
		if not r.passed:
			return false
		var scene := showcase_text(qdef, r)
		if scene != "":
			showcase_shown.emit(str(qdef.get("giver", "")), scene, true)
		_announce_badges(r)
	else:
		var r := run_tests()
		if not r.passed:
			return false
	if on_solved.is_valid():
		on_solved.call()
		on_solved = Callable()
	if on_challenge.is_valid():
		on_challenge.call()
		on_challenge = Callable()
	quest_id = ""
	close()
	return true
