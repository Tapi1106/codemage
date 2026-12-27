extends GutTest
## D-295: nástroje jazyků vedle hry. Stahování samo se zkouší v tools/install/test_update.py.

var temp: DirAccess
var base: String
var path_before: String


func before_each() -> void:
	temp = DirAccess.create_temp("CodeMageTools")
	base = temp.get_current_dir()
	path_before = OS.get_environment("PATH")


func after_each() -> void:
	OS.set_environment("PATH", path_before)


func _touch(path: String) -> void:
	var full := base.path_join(path)
	DirAccess.make_dir_recursive_absolute(full.get_base_dir())
	FileAccess.open(full, FileAccess.WRITE).store_string("x")


func _exe(name: String) -> String:
	return name + (".exe" if CompilerBackend.is_windows() else "")


func test_folders_follow_each_archive_layout() -> void:
	_touch("gcc-1/mingw64/bin/" + _exe("g++"))
	_touch("java-1/jdk-1+2/bin/" + _exe("javac"))
	_touch("node-1/node-v1/" + _exe("node"))
	_touch("dotnet-1/" + _exe("dotnet"))
	_touch("git-1/cmd/" + _exe("git"))
	_touch("python-1/readme.txt")               # rozbité rozbalení se nepřidá
	_touch("v0.1.42-playtest/" + _exe("node"))   # verze hry není nástroj
	_touch("java/" + _exe("javac"))
	var found := LanguageTools.folders(base).map(func(folder): return folder.trim_prefix(base + "/"))
	found.sort()
	assert_eq(found, ["dotnet-1", "gcc-1/mingw64/bin", "git-1/cmd", "java-1/jdk-1+2/bin", "node-1/node-v1"])


func test_path_prefers_game_tools_but_keeps_players_git() -> void:
	_touch("java-1/jdk/bin/" + _exe("javac"))
	_touch("git-1/cmd/" + _exe("git"))
	LanguageTools.add_to_path(base)
	LanguageTools.add_to_path(base)
	var win := CompilerBackend.is_windows()
	var entries := Array(OS.get_environment("PATH").replace("\\", "/").split(";" if win else ":", false))
	assert_eq(entries[0], base + "/java-1/jdk/bin")
	assert_eq(entries[-1], base + "/git-1/cmd")
	assert_eq(entries.count(base + "/java-1/jdk/bin"), 1, "druhé volání nic nepřidá")
	assert_eq(ProjectRunner.new("java", {}, true)._find("javac").replace("\\", "/"), base + "/java-1/jdk/bin/" + _exe("javac"))


func test_root_matches_installer() -> void:
	_touch("v0.1.42-playtest/hra")
	assert_eq(LanguageTools.root(base + "/v0.1.42-playtest"), base + "/v0.1.42-playtest", "přenosná hra")
	_touch("active.txt")
	assert_eq(LanguageTools.root(base + "/v0.1.42-playtest"), base, "instalovaná hra")
	assert_eq(LanguageTools.root(base + "/CodeMage"), base + "/CodeMage")


func test_missing_tools_and_java_version() -> void:
	OS.set_environment("PATH", base)
	for lang in ["python", "javascript", "java", "csharp", "sql"]:
		assert_true(LanguageTools.missing(lang), lang)
	assert_eq(LanguageTools.java_version("javac 25.0.5.1\n"), 25)
	assert_eq(LanguageTools.java_version("javac 1.8.0_402"), 1)
	assert_eq(LanguageTools.java_version("nesmysl"), 0)


func test_tests_and_editor_never_download() -> void:
	assert_false(LanguageTools.enabled())
	LanguageTools.ensure("java")
	assert_false(LanguageTools.is_processing())
	assert_false(LanguageTools.downloading())
	assert_false(LanguageTools.open_terminal(base + "/neni"))


func test_messages_name_the_language() -> void:
	LanguageTools._queue = ["java"]
	LanguageTools._tell("Stahuji nástroje jazyka %s.", "Downloading %s tools.")
	assert_eq(LanguageTools._messages.size(), 1, "zpráva čeká na hru")
	assert_true("Java" in LanguageTools._messages[0])
	LanguageTools._queue.clear()
	LanguageTools._messages.clear()
