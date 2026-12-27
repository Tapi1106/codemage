extends GutTest

var temp: DirAccess


func before_each() -> void:
	temp = DirAccess.create_temp("CodeMageOutside")
	ProjectFiles.documents_override = temp.get_current_dir()
	GameState.new_game("python")


func after_each() -> void:
	ProjectFiles.documents_override = ""
	temp = null
	GameState.new_game()


func test_paths_collision_and_modules() -> void:
	var files := {"main.py":"import prices\n", "prices.py":"cost = 3\n"}
	var code := ProjectFiles.join("python", files)
	assert_eq(ProjectFiles.split("python", code), files)
	ProjectFiles.create("python", "venku_dilna", code)
	var path := ProjectFiles.folder("python", "venku_dilna")
	assert_true(path.ends_with("CodeMage/python/venku_dilna"))
	assert_eq(ProjectFiles.sources("python", path), files)
	var warning := ProjectFiles.create("python", "venku_dilna", "print(2)")
	assert_true(warning.contains("main.py.copy1"))
	assert_eq(ProjectFiles.read_text(path, "main.py.copy1"), "print(2)")
	assert_eq(ProjectFiles.sources("python", path), files)
	ProjectFiles.create("python", "venku_dilna", "print(2)")
	ProjectFiles.create("python", "venku_dilna", code)
	assert_eq(Array(DirAccess.get_files_at(path)), ["main.py", "main.py.copy1", "prices.py"], "stejný obsah se nekopíruje znovu")
	assert_eq(ProjectFiles.folder("../", "venku_dilna", true), "")
	assert_eq(ProjectFiles.folder("cpp", "../outside", true), "")
	ProjectFiles.save("python", "venku_dilna", {"../escape.py":"x"})
	assert_false(FileAccess.file_exists(path.path_join("../escape.py")))
	assert_false(ProjectFiles.allowed("python", "CON.py"))
	ProjectFiles.create("python", "venku_zadani")
	assert_true(DirAccess.get_files_at(ProjectFiles.folder("python", "venku_zadani")).is_empty())


func _history(path: String, n: int) -> void:
	var logs := path.path_join(".git/logs")
	DirAccess.make_dir_recursive_absolute(logs)
	var f := FileAccess.open(logs.path_join("HEAD"), FileAccess.WRITE)
	f.store_line("unrelated\tcommit: text")
	var old := "0".repeat(40)
	for i in n:
		var next := "%040x" % (i + 1)
		var time := 1700000000 + (86400 if i >= 5 else 0)
		var entry := "%s %s Player <p@example.invalid> %d +0100\t" % [old, next, time]
		f.store_line(entry + ("commit (initial): start" if i == 0 else "commit: change"))
		f.store_line(entry + "checkout: ignored")
		f.store_line(entry + "commit: duplicate")
		old = next


func test_git_and_checklist() -> void:
	ProjectFiles.save("python", "venku_vlastni", {"main.py":"a = 1\n".repeat(198), "b.py":"b = 2", "c.py":"c = 3",
		"test_me.py":"assert 1", "README.md":"## Pro koho\nJá\n## Co umí\nPočítá\n## Co neumí\nGrafy"})
	var path := ProjectFiles.folder("python", "venku_vlastni")
	assert_eq(ProjectFiles.commits(path), {"count":0, "days":0})
	_history(path, 10)
	assert_eq(ProjectFiles.commits(path), {"count":10, "days":2})
	var runner := ProjectRunner.new("python", Quests.outside_task("venku_vlastni"), true)
	var sources := runner.inspect(path)
	assert_eq(sources.size(), 3)
	assert_false(sources.has("test_me.py"))
	assert_eq(runner.points.size(), 9)
	assert_true(runner.points.all(func(p): return p.ok), str(runner.points))
	var empty := ProjectRunner.new("python", Quests.outside_task("venku_vlastni"), false)
	empty.inspect("")
	assert_true(empty.points.all(func(p): return not p.ok and p.message != ""))


func test_journal_and_ledger_buttons() -> void:
	assert_false(Quests.available("venku_dilna"))
	Quests.states.kniha_10 = "done"
	Quests.solutions.kniha_10 = "print(10)"
	assert_true(Quests.available("venku_dilna"))
	var journal := Journal.new()
	add_child_autofree(journal)
	journal.refresh()
	assert_true(journal._rows.has("venku_dilna"))
	journal.show_quest("venku_dilna")
	var panel := journal._outside
	assert_true(panel.visible)
	assert_eq(panel._check.get_parent().get_child_count(), 4)
	panel._create()
	var path := ProjectFiles.folder("python", "venku_dilna")
	assert_eq(ProjectFiles.read_text(path, "main.py"), "print(10)")
	Quests.states.kniha_11 = "done"
	assert_eq(Quests.outside_task("venku_dilna").tests, Quests.defs.kniha_11.tests)
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	Quests.start("kniha_12")
	editor.open_quest("kniha_12")
	assert_false(editor._import_btn.visible)
	editor.close()
	panel._finish([{"ok":false, "message":"Git"}])
	assert_eq(Quests.state("venku_dilna"), "active")
	panel._finish([{"ok":true, "message":"Git"}])
	assert_true("git" in GameState.codex)
	assert_true(Codex.bbcode("git").contains("git status"))
	editor.open_quest("kniha_12")
	assert_true(editor._import_btn.visible and editor._export_btn.visible)
	editor.code_panel.set_code("print(12)")
	editor._import_btn.pressed.emit()
	assert_eq(editor.current_code().strip_edges(), "print(12)", "bez potvrzení se kód ve hře nenahradí")
	var confirm: ConfirmationDialog = editor.get_node("ReplaceCode")
	confirm.confirmed.emit()
	assert_eq(editor.current_code().strip_edges(), "print(10)")
	await get_tree().process_frame
	editor._import_btn.pressed.emit()
	assert_false(editor.has_node("ReplaceCode"), "nezměněný kód se načte bez ptaní")
	editor.code_panel.set_code("print(12)")
	editor._export_btn.pressed.emit()
	assert_true(editor._results.text.contains("copy1"))
	editor.close()


func test_unlocks_save_and_review() -> void:
	for lang in CodeLanguage.playable():
		GameState.new_game(lang)
		assert_false(Codex.visible_entries().any(func(e): return e.id == "git"))
		GameState.unlock_codex("git")
		assert_true(Codex.visible_entries().any(func(e): return e.id == "git"))
		assert_true(Codex.bbcode("git").contains("git diff"))
		assert_eq(Quests.defs.has("venku_cizi"), ProjectFiles.has_starter(lang))
	GameState.new_game("python")
	Quests.from_dict({"states":{"kniha_17":"done"}})
	assert_true(Quests.available("venku_zadani"))
	assert_false(Quests.available("venku_cizi"))
	Quests.states.venku_zadani = "done"
	assert_true(Quests.available("venku_cizi"))
	Quests.states.venku_cizi = "done"
	Quests.start("venku_vlastni")
	var panel := OutsidePanel.new()
	add_child_autofree(panel)
	panel.select("venku_vlastni")
	var results := [{"ok":true, "message":"ok"}]
	panel._finish(results)
	panel._questions.get_child(0).button_pressed = true
	assert_false("project_master" in GameState.flags)
	var snapshot: Dictionary = Quests.to_dict().duplicate(true)
	Quests.from_dict(snapshot)
	panel.select("venku_vlastni")
	panel._finish(results)
	assert_true(panel._questions.get_child(0).button_pressed)
	var items := GameState.inventory.size()
	panel._questions.get_child(1).button_pressed = true
	panel._questions.get_child(2).button_pressed = true
	assert_true("project_master" in GameState.flags)
	assert_eq(GameState.inventory.size(), items + 1)
	assert_eq(Quests.state("venku_vlastni"), "done")
	var tree := KnowledgeTree.new()
	add_child_autofree(tree)
	tree.refresh()
	assert_true(tree._titles.text.contains("Python"))


## Jméno profilu ve Windows může mít mezeru, háčky i &, nástroj bývá v Program Files.
func test_tool_runs_from_paths_with_spaces() -> void:
	if not CompilerBackend.is_windows():
		pending("jen Windows")
		return
	var tools := temp.get_current_dir().path_join("Program Files & spol")
	var work := temp.get_current_dir().path_join("Jiří Novák & b")
	for dir in [tools, work]:
		DirAccess.make_dir_recursive_absolute(dir)
	var tool := tools.path_join("findstr.exe")
	assert_eq(DirAccess.copy_absolute(OS.get_environment("SystemRoot").path_join("System32/findstr.exe"), tool), OK)
	var runner := ProjectRunner.new("python", Quests.outside_task("venku_vlastni"), true)
	var r := runner._run(work, [tool, "ahoj"], "ahoj\njiný řádek\n")
	assert_eq(r.stdout, "ahoj\n", str(r))
	assert_eq(r.exit_code, 0)
	var path := OS.get_environment("PATH")
	OS.set_environment("PATH", path + ";" + work.replace("/", "\\"))
	DirAccess.copy_absolute(tool, work.path_join("cm_prekladac.exe"))
	assert_eq(CompilerBackend._where("cm_prekladac"), [work.path_join("cm_prekladac.exe").replace("/", "\\")], "překladač v profilu se najde")
	OS.set_environment("PATH", path)
	var local := OS.get_environment("LOCALAPPDATA")
	var fresh := work.path_join("Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_x/mingw64/bin")
	DirAccess.make_dir_recursive_absolute(fresh)
	DirAccess.copy_absolute(tool, fresh.path_join("cm_prekladac.exe"))
	OS.set_environment("LOCALAPPDATA", work.replace("/", "\\"))
	assert_eq(CompilerBackend._where("cm_prekladac"), [fresh.path_join("cm_prekladac.exe").replace("/", "\\")], "čerstvá instalace nepotřebuje restart hry")
	OS.set_environment("LOCALAPPDATA", local)
	# program z úkolu (2. dějství C++) běží ze složky profilu stejně
	var own := work.path_join("sort.exe")
	assert_eq(DirAccess.copy_absolute(OS.get_environment("SystemRoot").path_join("System32/sort.exe"), own), OK)
	var sorted := CompilerBackend.run(own, "beta\nalfa\ngama\n")
	assert_eq(sorted.stdout, "alfa\nbeta\ngama\n", str(sorted))


## Složka z OneDrive má ve Windows stejný příznak jako odkaz, ale vede sama na sebe.
func test_only_links_leading_elsewhere_are_refused() -> void:
	var root := temp.get_current_dir()
	for dir in ["CodeMage", "jinam"]:
		temp.make_dir(dir)
	var dir := DirAccess.open(root)
	assert_false(ProjectFiles.leads_away(dir, "CodeMage"))
	if CompilerBackend.is_windows():
		assert_eq(dir.read_link("CodeMage").replace("\\", "/").to_lower(), dir.read_link(root).replace("\\", "/").to_lower().path_join("codemage"))
		OS.execute("cmd.exe", ["/d", "/c", "mklink", "/J", root.path_join("odkaz").replace("/", "\\"), root.path_join("jinam").replace("/", "\\")])
	else:
		dir.create_link(root.path_join("jinam"), root.path_join("odkaz"))
	assert_true(dir.is_link("odkaz"))
	assert_true(ProjectFiles.leads_away(dir, "odkaz"))
	dir.remove("odkaz")
