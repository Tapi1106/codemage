extends Node
## Skutečné překladače a Git pro 2. dějství C++ a projekty mimo hru (D-295).
## Stahuje je instalátor. Hra je najde vedle sebe, přidá do PATH a chybějící si vyžádá od jeho přibalené kopie.

const PROGRAMS := {"gcc": "g++", "java": "javac", "dotnet": "dotnet", "node": "node", "python": "python", "sqlite": "sqlite3", "git": "git"}
const COMMANDS := {"cpp": "g++", "c": "gcc", "python": "python", "javascript": "node", "java": "javac", "sql": "sqlite3"}
const JAVA := 25   ## od této verze jde spustit soubor s void main()
const PACKAGE_MANAGER := 3   ## návratový kód: v Linuxu patří zbytek správci balíčků
const TOO_LONG := 4          ## návratový kód: složka hry má moc dlouhou cestu
const FAILED := "language_tools.json"   ## jazyk → čas posledního neúspěchu
const RETRY_AUTO := 86400    ## sama to hra po neúspěchu zkusí nejdřív za den, jinak by stahovala při každém spuštění
const RETRY_ASKED := 600     ## na hráčovu žádost nejdřív za deset minut
## Terminály a přepínač, za kterým čekají příkaz.
const TERMINALS := {"xdg-terminal-exec": [], "x-terminal-emulator": ["-e"], "gnome-terminal": ["--"], "ptyxis": ["--"],
	"kgx": ["-e"], "konsole": ["-e"], "xfce4-terminal": ["-x"], "kitty": [], "alacritty": ["-e"], "foot": [], "xterm": ["-e"]}

signal changed   ## stahování skončilo, seznam překladačů se mohl změnit

var _queue: Array = []
var _asked := {}   ## jazyk → řekl si o něj hráč sám?
var _worker: Thread
var _installer := 0
var _messages: Array = []


func _ready() -> void:
	set_process(false)
	if not enabled():
		return
	add_to_path(root())
	# .NET jinak posílá statistiky a při prvním překladu vypíše uvítání
	OS.set_environment("DOTNET_CLI_TELEMETRY_OPTOUT", "1")
	OS.set_environment("DOTNET_NOLOGO", "1")


func _exit_tree() -> void:
	if _worker != null:
		_worker.wait_to_finish()


## Jen vydaná hra s oknem. Testy a editor nic nestahují.
static func enabled() -> bool:
	return OS.has_feature("template") and OS.get_name() in ["Windows", "Linux"] and DisplayServer.get_name() != "headless"


## Instalovaná hra má nástroje vedle složek s verzemi, přenosná u sebe. Stejně to dělá instalátor.
static func root(game := OS.get_executable_path().get_base_dir()) -> String:
	var parent := game.get_base_dir()
	return parent if game.get_file().begins_with("v") and FileAccess.file_exists(parent.path_join("active.txt")) else game


## Složky s programy: nástroj leží v kořeni archivu, nebo v něm má vlastní složku, případně bin.
static func folders(base: String) -> Array:
	var suffix := ".exe" if CompilerBackend.is_windows() else ""
	var found := []
	for tool: String in DirAccess.get_directories_at(base):
		var program: String = PROGRAMS.get(tool.get_slice("-", 0), "")
		if program == "" or not tool.contains("-"):
			continue
		var home := base.path_join(tool)
		var places := [home]
		for inner in DirAccess.get_directories_at(home):
			places.append_array([home.path_join(inner), home.path_join(inner).path_join("bin")])
		for place: String in places:
			if FileAccess.file_exists(place.path_join(program + suffix)):
				found.append(place)
				break
	return found


## Vlastní nástroje mají přednost, aby kontrola i terminál spouštěly tutéž verzi. Jen Git je až poslední:
## hráčův vlastní mívá nastavený editor i přihlášení.
static func add_to_path(base: String) -> void:
	var win := CompilerBackend.is_windows()
	var path := OS.get_environment("PATH")
	for folder: String in folders(base):
		var entry := folder.replace("/", "\\") if win else folder
		var separator := ";" if win else ":"
		if not entry in path.split(separator, false):
			path = path + separator + entry if folder.trim_prefix(base).begins_with("/git-") else entry + separator + path
	OS.set_environment("PATH", path)


## Co má instalátor dodat: jazyk, git, obojí, nebo nic. Hráčův vlastní Git stačí.
static func needed(lang: String, asked := false) -> Array:
	var runner := ProjectRunner.new(lang, {}, true)
	var wanted := [lang] if _lacks(runner, lang, asked) else []
	if runner._find("git") == "":
		wanted.append("git")
	return wanted


## Chybí příkaz, který hráč podle návodu píše do terminálu?
static func _lacks(runner: ProjectRunner, lang: String, asked: bool) -> bool:
	var win := CompilerBackend.is_windows()
	if lang == "csharp":
		return runner.detect().is_empty()
	if lang in ["cpp", "c"]:
		# Návod píše g++. Dokud si hráč o kontrolu neřekne sám, stačí i clang nebo Visual Studio.
		if runner._find(COMMANDS[lang]) != "" or (asked and win):
			return runner._find(COMMANDS[lang]) == ""
		return runner._find(ProjectRunner.TOOLS[lang][1]) == "" and not (win and lang == "cpp" and CompilerBackend._find_vcvars() != "")
	var path := runner._find("python3" if lang == "python" and not win else COMMANDS[lang])
	if path == "" or lang != "java":
		return path == ""
	var said := CompilerBackend._run_process(path, ["-version"], 8000, 4096)
	return java_version(str(said.stdout) + str(said.stderr)) < JAVA


static func java_version(said: String) -> int:
	return int(said.get_slice("javac ", 1).get_slice(".", 0)) if said.contains("javac ") else 0


## Po neúspěchu se stahování hned neopakuje: nástroj, který nejde přidat, by se stahoval pořád znovu.
static func may_try(failed_at: float, now: float, asked: bool) -> bool:
	return now < failed_at or now - failed_at >= (RETRY_ASKED if asked else RETRY_AUTO)


static func _failures() -> Dictionary:
	var file := Settings.data_root() + FAILED
	var json := JSON.new()
	if FileAccess.file_exists(file) and json.parse(FileAccess.get_file_as_string(file)) == OK and json.data is Dictionary:
		return json.data
	return {}


static func _remember(lang: String, failed: bool) -> void:
	var failures := _failures()
	if not failed and not failures.has(lang):
		return
	failures.erase(lang)
	if failed:
		failures[lang] = Time.get_unix_time_from_system()
	var file := FileAccess.open(Settings.data_root() + FAILED, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify(failures))


func downloading() -> bool:
	return _installer != 0


## Hra ještě zjišťuje, co chybí, nebo to už stahuje.
func pending() -> bool:
	return not _queue.is_empty() or _installer != 0


## Skript, který terminál spustí. Terminály GNOME běží pod vlastní službou a prostředí hry nedědí,
## složku i PATH s nástroji od instalátoru proto dostanou takhle.
static func terminal_script(folder: String, path: String) -> String:
	var quote := func(text: String) -> String: return "'" + text.replace("'", "'\\''") + "'"
	return "#!/bin/sh\ncd %s || exit\nPATH=%s\nexport PATH\nexec \"${SHELL:-/bin/sh}\"\n" % [quote.call(folder), quote.call(path)]


## Terminál ve složce projektu, který zná i nástroje z instalátoru.
static func open_terminal(folder: String) -> bool:
	if not DirAccess.dir_exists_absolute(folder):
		return false
	if CompilerBackend.is_windows():
		# PowerShell dědí PATH hry. Cesta jde přes proměnnou prostředí, aby v příkazu nevadily mezery ani &.
		OS.set_environment("CODEMAGE_PROJECT", folder.replace("/", "\\"))
		return OS.create_process("powershell.exe", ["-NoLogo", "-NoExit", "-Command", "Set-Location", "-LiteralPath", "$env:CODEMAGE_PROJECT"], true) > 0
	var script := ProjectSettings.globalize_path(Settings.data_root() + "terminal.sh")
	var file := FileAccess.open(script, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(terminal_script(folder, OS.get_environment("PATH")))
	file.close()
	FileAccess.set_unix_permissions(script, FileAccess.UNIX_READ_OWNER | FileAccess.UNIX_WRITE_OWNER | FileAccess.UNIX_EXECUTE_OWNER)
	for terminal: String in TERMINALS:
		for dir in OS.get_environment("PATH").split(":", false):
			if FileAccess.file_exists(dir.path_join(terminal)):
				return OS.create_process(dir.path_join(terminal), TERMINALS[terminal] + [script]) > 0
	return false


## Dotáhne nástroje jazyka, pokud chybí. Jednou za spuštění hry, again je hráčova výslovná žádost.
func ensure(lang: String, again := false) -> void:
	if not enabled() or lang in _queue or (_asked.has(lang) and not again):
		return
	_asked[lang] = again
	if not may_try(float(_failures().get(lang, 0)), Time.get_unix_time_from_system(), again):
		return
	_queue.append(lang)
	set_process(true)


func _process(_delta: float) -> void:
	if _worker != null:
		if _worker.is_alive():
			return
		var wanted: Array = _worker.wait_to_finish()
		_worker = null
		if wanted.is_empty():
			_remember(_queue.pop_front(), false)
		else:
			_download(wanted)
	elif _installer != 0:
		if OS.is_process_running(_installer):
			return
		_finish(OS.get_process_exit_code(_installer))
	elif not _queue.is_empty():
		_worker = Thread.new()
		if _worker.start(needed.bind(_queue[0], _asked[_queue[0]]), Thread.PRIORITY_LOW) != OK:
			_worker = null
			_queue.pop_front()
	elif not _say():
		set_process(false)


## Stahování pokračuje i po zavření hry. Rozbalený a vyzkoušený nástroj se objeví ve složce najednou.
func _download(wanted: Array) -> void:
	var folder := OS.get_executable_path().get_base_dir().path_join("launcher")
	var list := ",".join(PackedStringArray(wanted))
	if CompilerBackend.is_windows():
		_installer = maxi(0, OS.create_process(folder.path_join(LauncherUpdate.WINDOWS), ["--tools", list]))
	else:
		_installer = maxi(0, OS.create_process("/usr/bin/env", ["bash", folder.path_join(LauncherUpdate.LINUX), "--tools", list]))
	if _installer == 0:
		_finish(1)
		return
	_tell("Stahuji nástroje jazyka %s. Hrát můžeš dál.", "Downloading %s tools. You can keep playing.")


func _finish(code: int) -> void:
	_installer = 0
	# I po chybě mohla část nástrojů přibýt.
	var path := OS.get_environment("PATH")
	add_to_path(root())
	if OS.get_environment("PATH") != path:
		Quests.forget_compilers()
	if code == 0:
		_tell("Nástroje jazyka %s jsou připravené.", "%s tools are ready.")
	elif code == PACKAGE_MANAGER:
		_tell("Nástroje jazyka %s chybí. Přidáš je instalátorem hry.", "%s tools are missing. Add them with the game’s installer.")
	elif code == TOO_LONG:
		_tell("Složka hry má moc dlouhou cestu, nástroje jazyka %s se do ní nevejdou. Přesuň ji do kratší, třeba C:\\Hry\\CodeMage.",
			"The game folder path is too long for %s tools. Move it to a shorter one, such as C:\\Games\\CodeMage.")
	else:
		_tell("Nástroje jazyka %s se nepodařilo stáhnout. Sama to hra zkusí znovu zítra.",
			"Could not download %s tools. The game will try again tomorrow.")
	_remember(_queue.pop_front(), code != 0)
	changed.emit()


func _tell(cs: String, en: String) -> void:
	_messages.append((cs if Loc.language == "cs" else en) % CodeLanguage.of(_queue[0]).label)
	_say()


## Zpráva počká, až bude hráč ve hře. Vrací true, dokud nějaká čeká.
func _say() -> bool:
	var game := get_tree().get_first_node_in_group("game_root")
	if not _messages.is_empty() and game != null and is_instance_valid(game.hud):
		for message: String in _messages:
			game.hud.log_message(message)
		_messages.clear()
	return not _messages.is_empty()
