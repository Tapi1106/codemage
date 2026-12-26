class_name ProjectRunner
extends RefCounted
## D-286. Volá se z pracovního vlákna až po stisku Zkontrolovat.
## Není to sandbox. Program běží s právy hráče, ale vstupy a pracovní soubory má v dočasné složce.

const TOOLS := {"cpp":["g++", "clang++"], "c":["gcc", "clang"], "python":["py", "python3", "python"],
	"javascript":["node"], "java":["javac"], "csharp":["dotnet"], "sql":["sqlite3", "py", "python3", "python"]}
const LIMIT := CompilerBackend.MAX_OUTPUT
const BUILD_MS := CompilerBackend.COMPILE_TIMEOUT_MS
const RUN_MS := CompilerBackend.RUN_TIMEOUT_MS

var cs := true
var lang: String
var task: Dictionary
var points: Array = []


func _init(language: String, quest: Dictionary, czech: bool) -> void:
	lang = language
	task = quest
	cs = czech


func _point(ok: bool, message: String) -> void:
	points.append({"ok":ok, "message":message})


## Argumenty zůstanou u vlákna i po zavření deníku.
static func run_job(language: String, quest: Dictionary, czech: bool) -> Array:
	return ProjectRunner.new(language, quest, czech).check()


func _find(name: String) -> String:
	var win := CompilerBackend.is_windows()
	var dirs := OS.get_environment("PATH").split(";" if win else ":", false)
	if win and lang in ["cpp", "c"]:
		for exe: String in CompilerBackend.WINDOWS_GNU_PATHS:
			dirs.append(exe.get_base_dir())
	for dir in dirs:
		var path := dir.trim_prefix('"').trim_suffix('"').path_join(name + (".exe" if win else ""))
		if path.is_absolute_path() and not path.to_lower().contains("windowsapps") and FileAccess.file_exists(path):
			return path
	return ""


func detect() -> Dictionary:
	for name: String in TOOLS[lang]:
		if name == "py" and not CompilerBackend.is_windows():
			continue
		var path := _find(name)
		if path.is_empty():
			continue
		var args := []
		var tool := {"path":path, "name":name}
		if lang == "csharp":
			var sdks := CompilerBackend._run_process(path, ["--list-sdks"], 8000, LIMIT)
			var versions := str(sdks.stdout).strip_edges().split("\n", false)
			if versions.is_empty():
				continue
			tool.version = int(versions[-1].get_slice(".", 0))
			if tool.version < 6:
				continue
		elif lang == "java":
			tool.java = _find("java")
			if tool.java == "":
				continue
		elif name in ["py", "python3", "python"]:
			if name == "py":
				args.append("-3")
			var probe := "import sys; assert sys.version_info.major == 3"
			if lang == "sql":
				probe += "; import sqlite3"
			if CompilerBackend._run_process(path, args + ["-c", probe], 5000, LIMIT).exit_code != 0:
				continue
		tool.args = args
		return tool
	return {}


func _review_readme(path: String) -> void:
	var sections := {}
	var section := ""
	for line in ProjectFiles.read_text(path, "README.md").split("\n", false):
		var trimmed := line.strip_edges()
		if trimmed.begins_with("#"):
			section = trimmed.lstrip("#").strip_edges().trim_suffix(":").to_lower()
		elif trimmed != "":
			sections[section] = true
	for pair in [["Pro koho", "Audience"], ["Co umí", "Features"], ["Co neumí", "Non-goals"]]:
		_point(sections.has(pair[0].to_lower()) or sections.has(pair[1].to_lower()), "README.md · " + pair[0 if cs else 1])


func _lines(code: String) -> int:
	var count := 0
	var comment := {"python":"#", "sql":"--"}.get(lang, "//") as String
	for line in code.split("\n", false):
		if not line.strip_edges().is_empty() and not line.strip_edges().begins_with(comment):
			count += 1
	return count


## Kontroluje viditelné znaky projektu, z testů hráče nic nespouští.
func inspect(path: String) -> Dictionary:
	var sources := {}
	var lines := 0
	var has_tests := false
	var all_files := ProjectFiles.sources(lang, path, true)
	for name: String in all_files:
		var code: String = all_files[name]
		if task.get("own_tests", false) and ProjectFiles.is_test(name):
			has_tests = has_tests or _lines(code) > 0
		else:
			sources[name] = code
			lines += _lines(code) if name != "CMakeLists.txt" else 0
	_point(not sources.is_empty(), ("Zdrojové soubory v kořeni složky (nejvýše 128, celkem 2 MiB)" if cs else "Source files in folder root (up to 128, 2 MiB total)"))
	if task.get("commits", 0) > 0:
		var git := ProjectFiles.commits(path)
		_point(git.count >= task.commits, "Git · %d / %d" % [git.count, task.commits] + (" commitů" if cs else " commits"))
		if task.has("days"):
			_point(git.days >= task.days, ("Dny s commitem" if cs else "Days with commits") + " · %d / %d" % [git.days, task.days])
	if task.get("own_tests", false):
		_point(has_tests, "Vlastní testy v souboru test* se zdrojovým kódem" if cs else "Your own tests in a test* source file")
	if task.id == "venku_vlastni":
		_review_readme(path)
		var count := sources.keys().filter(func(name): return name != "CMakeLists.txt" and _lines(sources[name]) > 0).size()
		_point(count >= 3, ("Soubory s kódem" if cs else "Source files") + " · %d / 3" % count)
		_point(lines >= 200, ("Řádky kódu" if cs else "Lines of code") + " · %d / 200" % lines)
	return sources


func check() -> Array:
	points.clear()
	var files := inspect(ProjectFiles.folder(lang, task.id))
	var tool := detect()
	var tip := str(task.get("guide", "")).get_slice("\n", 0)
	_point(not tool.is_empty(), ("Nástroj" if cs else "Tool") + " · " + str(tool.get("name", tip)))
	if tool.is_empty() or files.is_empty():
		_point(false, "Program se nespustil. Zkontroluj složku a instalaci." if cs else "Program did not run. Check the folder and installation.")
	else:
		exercise(tool, files)
	return points


func _write(dir: String, name: String, code: String) -> bool:
	var root := DirAccess.open(dir)
	if not root or root.is_link(name):
		return false
	var f := FileAccess.open(dir.path_join(name), FileAccess.WRITE)
	return f != null and f.store_string(code)


func _build(dir: String, tool: Dictionary, sources: Dictionary) -> Array:
	var args := []
	var run: Array = [tool.path] + tool.args
	match lang:
		"cpp", "c", "java":
			if lang != "java":
				args.append("-std=c++20" if lang == "cpp" else "-std=c17")
			else:
				args.append_array(["-encoding", "UTF-8"])
			for name: String in sources:
				if name.get_extension() == lang:
					args.append(dir.path_join(name))
			if lang == "java":
				run = [tool.java, "-cp", ".", "Main"]
			else:
				var exe := "app.exe" if CompilerBackend.is_windows() else "app"
				args.append_array(["-o", dir.path_join(exe)])
				run = ["./" + exe]
		"csharp":
			var project := '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net%d.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><NuGetAudit>false</NuGetAudit></PropertyGroup></Project>' % tool.version
			if not _write(dir, "App.csproj", project):
				return []
			args = ["build", dir.path_join("App.csproj"), "-o", dir.path_join("out"), "--nologo"]
			run.append("out/App.dll")
		"javascript":
			if task.id == "venku_dilna":
				if not _write(dir, "readline.cjs", ProjectFiles.NODE_INPUT):
					return []
				run.append_array(["-r", "./readline.cjs"])
			run.append("main.js")
		"python":
			run.append_array(["-X", "utf8", "main.py"])
		"sql":
			if tool.name == "sqlite3":
				run.append_array(["-batch", "-bail", "-noheader", "-list", ":memory:" if task.id == "venku_dilna" else "data.db"])
			else:
				if not _write(dir, "_run_sql.py", SQL_PY):
					return []
				run.append_array(["-X", "utf8", "_run_sql.py"])
	if not args.is_empty():
		var result := CompilerBackend._run_process(tool.path, args, BUILD_MS, LIMIT)
		if result.timed_out or result.exit_code != 0:
			_point(false, ("Překlad selhal. " if cs else "Build failed. ") + _diagnostic(result))
			return []
	return run


## Argumenty a názvy vstupu jsou pevné, text hráče se nikdy nevkládá do příkazového řádku.
func _run(dir: String, command: Array, input: String) -> Dictionary:
	if not _write(dir, "_input.txt", input):
		return {"timed_out":false, "exit_code":-1, "stdout":"", "stderr":"_input.txt", "truncated":false}
	if CompilerBackend.is_windows():
		var script := "@echo off\r\ncd /d \"%~dp0\" || exit /b 1\r\n%* < _input.txt\r\nexit /b %errorlevel%\r\n"
		if not _write(dir, "_start.bat", script):
			return {"timed_out":false, "exit_code":-1, "stdout":"", "stderr":"_start.bat", "truncated":false}
		var args := ["/d", "/v:off", "/c", dir.path_join("_start.bat").replace("/", "\\")]
		var fixed := command.duplicate()
		fixed[0] = fixed[0].replace("/", "\\")
		return CompilerBackend._run_process("cmd.exe", args + fixed, RUN_MS, LIMIT)
	return CompilerBackend._run_process("/bin/sh", ["-c", 'cd "$1" || exit 1; shift; exec "$@" < _input.txt', "run", dir] + command, RUN_MS, LIMIT)


func _diagnostic(r: Dictionary) -> String:
	if r.timed_out:
		return "Vypršel čas." if cs else "Time limit exceeded."
	if r.truncated:
		return "Výstup přesáhl limit." if cs else "Output limit exceeded."
	return ("exit %d · " % r.exit_code) + (str(r.stderr) + str(r.stdout)).strip_edges().left(450)


func exercise(tool: Dictionary, files: Dictionary) -> void:
	var scratch := DirAccess.create_temp("CodeMage")
	if scratch == null:
		_point(false, "Chybí dočasná složka." if cs else "Cannot create temporary folder.")
		return
	var dir := scratch.get_current_dir()
	for name: String in files:
		if not ProjectFiles.allowed(lang, name) or not _write(dir, name, files[name]):
			_point(false, ("Nelze zkopírovat " if cs else "Cannot copy ") + name)
			return
	var command := _build(dir, tool, files)
	if command.is_empty() or task.tests.is_empty():
		_point(false, "Kontrolu nelze spustit." if cs else "Cannot start checks.")
		return
	for i in task.tests.size():
		var t: Dictionary = task.tests[i]
		var input := str(t.get("input", ""))
		var expected := str(t.get("expect_output", ""))
		if lang == "sql":
			var sql := _sql(files, t, tool.name == "sqlite3")
			input = sql.input
			expected = sql.expected
		var r := _run(dir, command, input)
		var ok: bool = not r.timed_out and not r.truncated and r.exit_code == 0
		var actual := CompilerBackend.normalize_output(r.stdout)
		if lang == "sql" and t.has("tables"):
			var data := JSON.new()
			if actual.is_empty():
				ok = ok and t.expect.is_empty()
			elif data.parse(actual) == OK and data.data is Array:
				var rows: Array = data.data.map(func(row): return row.values() if row is Dictionary else row)
				ok = ok and Quests.same_value(t.expect, rows, not t.get("ordered", false))
			else:
				ok = false
		elif t.has("expect_pattern"):
			ok = ok and RegEx.create_from_string(t.expect_pattern).search(actual) != null
		elif t.has("expect_output") or t.has("expect"):
			ok = ok and CompilerBackend.normalize_output(expected) == actual
		var label := str(t.get("label", {}).get("cs" if cs else "en", task.get("step", "Test") + " · %d" % (i + 1)))
		if not ok:
			label += "\n" + _diagnostic(r)
			if t.get("visible", true):
				label += ("\nOčekávám " if cs else "\nExpected ") + expected.left(220)
		_point(ok, label)
		if r.timed_out or r.truncated or r.exit_code != 0:
			break


static func _literal(value: Variant) -> String:
	if value == null:
		return "NULL"
	return "'" + value.replace("'", "''") + "'" if value is String else str(value)


## SQLite dostane u Knihy stejná data a kontrolní dotaz jako herní interpret.
## Jiné úkoly čtou řádky z dočasné tabulky vstup, databáze přežije další spuštění.
func _sql(files: Dictionary, t: Dictionary, cli: bool) -> Dictionary:
	var before := "PRAGMA foreign_keys=ON;\n"
	var body := ""
	var after := str(t.get("check", ""))
	var expected := str(t.get("expect_output", ""))
	var ledger: bool = task.id == "venku_dilna"
	if ledger:
		var tables: Dictionary = Quests.json_value(t.get("tables", {}))
		for name in tables:
			var table: Dictionary = tables[name]
			before += "CREATE TABLE %s (%s);\n" % [name, ", ".join(table.columns)]
			for row: Array in table.get("rows", []):
				before += "INSERT INTO %s VALUES (%s);\n" % [name, ", ".join(row.map(_literal))]
		expected = JSON.stringify(t.get("expect", []))
	else:
		before += "CREATE TEMP TABLE vstup(id INTEGER PRIMARY KEY, radek TEXT);\n"
		for line in str(t.input).split("\n", false):
			before += "INSERT INTO vstup(radek) VALUES (%s);\n" % _literal(line)
	for name in files:
		if name.ends_with(".sql"):
			body += files[name] + "\n"
	var input := JSON.stringify([ledger, before, body, after])
	if cli:
		if after != "":
			body = ".output " + ("NUL" if CompilerBackend.is_windows() else "/dev/null") + "\n" + body + ".output stdout\n"
		if ledger:
			body += ".mode json\n"
		input = before + body + after + "\n"
	return {"input":input, "expected":expected}


const SQL_PY := """import json, sqlite3, sys
ledger, before, body, after = json.load(sys.stdin)
db = sqlite3.connect(':memory:' if ledger else 'data.db')
db.executescript(before)
if after:
    db.executescript(body)
    body = after
statement = ''
for char in body + ';':
    statement += char
    if char == ';' and sqlite3.complete_statement(statement):
        cursor = db.execute(statement)
        if ledger and cursor.description:
            print(json.dumps(cursor.fetchall()))
        else:
            for row in cursor:
                print('|'.join('' if cell is None else str(cell) for cell in row))
        statement = ''
db.commit()
"""
