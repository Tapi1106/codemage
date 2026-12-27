extends Node
## Skutečné překladače a Git pro 2. dějství C++ a projekty mimo hru (D-295).
## Stahuje je instalátor. Hra je najde vedle sebe, přidá do PATH a chybějící si vyžádá od jeho přibalené kopie.

const PROGRAMS := {"gcc": "g++", "java": "javac", "dotnet": "dotnet", "node": "node", "python": "python", "sqlite": "sqlite3", "git": "git"}
const COMMANDS := {"cpp": "g++", "c": "gcc", "python": "python", "javascript": "node", "java": "javac", "sql": "sqlite3"}
const JAVA := 25   ## od této verze jde spustit soubor s void main()
const PACKAGE_MANAGER := 3   ## návratový kód: v Linuxu patří zbytek správci balíčků

var _queue: Array = []
var _asked := {}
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


## Chybí Git nebo příkaz, který hráč podle návodu píše do terminálu?
static func missing(lang: String) -> bool:
	var runner := ProjectRunner.new(lang, {}, true)
	if runner._find("git") == "":
		return true
	if lang == "csharp":
		return runner.detect().is_empty()
	var command: String = COMMANDS[lang]
	if lang == "python" and not CompilerBackend.is_windows():
		command = "python3"
	var path := runner._find(command)
	if path == "" or lang != "java":
		return path == ""
	var said := CompilerBackend._run_process(path, ["-version"], 8000, 4096)
	return java_version(str(said.stdout) + str(said.stderr)) < JAVA


static func java_version(said: String) -> int:
	return int(said.get_slice("javac ", 1).get_slice(".", 0)) if said.contains("javac ") else 0


func downloading() -> bool:
	return _installer != 0


## Terminál ve složce projektu. Zdědí PATH hry, takže zná i nástroje z instalátoru.
static func open_terminal(folder: String) -> bool:
	if not DirAccess.dir_exists_absolute(folder):
		return false
	if CompilerBackend.is_windows():
		# cesta jde přes proměnnou prostředí, aby v příkazu nevadily mezery ani &
		OS.set_environment("CODEMAGE_PROJECT", folder.replace("/", "\\"))
		return OS.create_process("powershell.exe", ["-NoLogo", "-NoExit", "-Command", "Set-Location", "-LiteralPath", "$env:CODEMAGE_PROJECT"], true) > 0
	var script := 'cd "$1" && for t in x-terminal-emulator gnome-terminal konsole xfce4-terminal kitty alacritty foot xterm; do command -v "$t" >/dev/null && exec "$t"; done; exit 1'
	return OS.create_process("/bin/sh", ["-c", script, "terminal", folder]) > 0


## Dotáhne nástroje jazyka, pokud chybí. Jednou za spuštění hry, again to zkusí znovu.
func ensure(lang: String, again := false) -> void:
	if not enabled() or lang in _queue or (_asked.has(lang) and not again):
		return
	_asked[lang] = true
	_queue.append(lang)
	set_process(true)


func _process(_delta: float) -> void:
	if _worker != null:
		if _worker.is_alive():
			return
		var absent: bool = _worker.wait_to_finish()
		_worker = null
		if absent:
			_download()
		else:
			_queue.pop_front()
	elif _installer != 0:
		if OS.is_process_running(_installer):
			return
		_finish(OS.get_process_exit_code(_installer))
	elif not _queue.is_empty():
		_worker = Thread.new()
		if _worker.start(missing.bind(_queue[0]), Thread.PRIORITY_LOW) != OK:
			_worker = null
			_queue.pop_front()
	elif not _say():
		set_process(false)


## Stahování pokračuje i po zavření hry. Rozbalený a vyzkoušený nástroj se objeví ve složce najednou.
func _download() -> void:
	var folder := OS.get_executable_path().get_base_dir().path_join("launcher")
	if CompilerBackend.is_windows():
		_installer = maxi(0, OS.create_process(folder.path_join(LauncherUpdate.WINDOWS), ["--tools", _queue[0]]))
	else:
		_installer = maxi(0, OS.create_process("/usr/bin/env", ["bash", folder.path_join(LauncherUpdate.LINUX), "--tools", _queue[0]]))
	if _installer == 0:
		_finish(1)
		return
	_tell("Stahuji nástroje jazyka %s. Hrát můžeš dál.", "Downloading %s tools. You can keep playing.")


func _finish(code: int) -> void:
	_installer = 0
	if code == 0:
		add_to_path(root())
		Quests.forget_compilers()
		_tell("Nástroje jazyka %s jsou připravené.", "%s tools are ready.")
	elif code == PACKAGE_MANAGER:
		_tell("Nástroje jazyka %s chybí. Přidáš je instalátorem hry.", "%s tools are missing. Add them with the game’s installer.")
	else:
		_tell("Nástroje jazyka %s se nepodařilo stáhnout. Zkusím to při dalším spuštění.",
			"Could not download %s tools. I’ll try again next time you start the game.")
	_queue.pop_front()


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
