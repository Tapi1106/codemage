class_name FilmFiles
extends Node
## Videa filmových předělů (D-297). Jsou velká, proto nejsou v balíčku hry: stáhne je instalátor, nebo přibalená kopie
## spouštěče na žádost hry (--get-films). Seznam souborů dostává hra s sebou v launcher/films.tsv
## (tools/install/build_films.py): kvalita, film, soubor, velikost, SHA-256, vydání na GitHubu.

const FULL := "full"     ## 1920×816, 144 snímků za sekundu
const SMALL := "small"   ## 1280×544, 72 snímků – menší stahování a slabší počítače
const LIST := "films.tsv"
const FOLDER := "films"
const NO_SPACE := 5      ## návratový kód spouštěče: na disku není místo

signal changed   ## stahování skončilo, filmy mohly přibýt

var files: Dictionary = {}   ## kvalita → {film → {file, size}}
var folder := ""             ## kam je spouštěč ukládá
var error := 0               ## kód posledního neúspěšného stahování, 0 = v pořádku
var _running := 0
var _quality := ""


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	if OS.has_feature("template"):
		var game := OS.get_executable_path().get_base_dir()
		folder = LanguageTools.root(game).path_join(FOLDER)
		files = parse(FileAccess.get_file_as_string(game.path_join("launcher").path_join(LIST)))
		_resume()
	elif DisplayServer.get_name() != "headless":
		_use_workshop(ProjectSettings.globalize_path("res://").path_join("../build/films").simplify_path())


## Neplatný řádek se vynechá. Jméno souboru nesmí vést mimo složku filmů.
static func parse(text: String) -> Dictionary:
	var out := {}
	for line in text.split("\n", false):
		var f := line.strip_edges().split("\t")
		if f.size() != 6 or not f[0] in [FULL, SMALL] or f[2].get_file() != f[2] or f[2].get_extension() != "ogv" or not f[3].is_valid_int():
			continue
		out.get_or_add(f[0], {})[f[1]] = {"file": f[2], "size": int(f[3])}
	return out


## Vývojový checkout: filmy rovnou z dílny (tools/cinematics/build.py).
func _use_workshop(base: String) -> void:
	folder = base
	for quality: String in [FULL, SMALL]:
		for file in DirAccess.get_files_at(base.path_join(quality)) if DirAccess.dir_exists_absolute(base.path_join(quality)) else PackedStringArray():
			if file.get_extension() == "ogv":
				files.get_or_add(quality, {})[file.get_basename()] = {"file": quality.path_join(file), "size": 0}


## Cesta ke staženému videu, nebo prázdný text. Přednost má zvolená kvalita, druhá ji zastoupí.
func path_of(id: String) -> String:
	for quality: String in ([SMALL, FULL] if Settings.film_quality == SMALL else [FULL, SMALL]):
		var path := _path(quality, id)
		if path != "" and FileAccess.file_exists(path):
			return path
	return ""


func _path(quality: String, id: String) -> String:
	var entry: Dictionary = files.get(quality, {}).get(id, {})
	return "" if entry.is_empty() else folder.path_join(entry.file)


## Hra ví, odkud filmy stáhnout (ve vývojové verzi a testech ne).
func available() -> bool:
	return LanguageTools.enabled() and not files.is_empty()


func bytes(quality: String) -> int:
	return files.get(quality, {}).values().reduce(func(sum, e): return sum + e.size, 0)


## {films, ready, size, done}: kolik filmů kvalita má a kolik už je na disku, totéž v bajtech.
func progress(quality: String) -> Dictionary:
	var out := {"films": 0, "ready": 0, "size": 0, "done": 0}
	for id: String in files.get(quality, {}):
		var size: int = files[quality][id].size
		out.films += 1
		out.size += size
		if FileAccess.file_exists(_path(quality, id)):
			out.ready += 1
			out.done += size
	return out


func complete(quality: String) -> bool:
	var state := progress(quality)
	return state.films > 0 and state.ready == state.films


## Nabídnout stažení? Jen jednou, a jen když tu ještě žádný film není.
func should_ask() -> bool:
	return available() and not Settings.films_asked and Settings.film_quality == "" and not downloading()


func downloading() -> bool:
	return _running != 0


## Stahovaná kvalita, nebo prázdný text.
func current() -> String:
	return _quality if downloading() else ""


## Co už hráč jednou zvolil (ve hře nebo v instalátoru), se po startu samo dokončí.
func _resume() -> void:
	if not available():
		return
	if Settings.film_quality == "":
		for quality: String in [FULL, SMALL]:
			if progress(quality).ready > 0:
				Settings.film_quality = quality
				Settings.save_settings()
				break
	if Settings.film_quality in files and not complete(Settings.film_quality):
		download(Settings.film_quality)


## Stahuje spouštěč v samostatném procesu, takže hrát jde dál a stahování přežije i zavření hry.
func download(quality: String) -> void:
	if not available() or not quality in files:
		return
	Settings.film_quality = quality
	Settings.films_asked = true
	Settings.save_settings()
	if downloading() and _quality != quality:   # hotové filmy zůstanou, rozdělaný se zahodí
		if not CompilerBackend.is_windows():   # v Linuxu stahuje curl spuštěný skriptem, jinak by běžel dál
			OS.execute("/usr/bin/env", ["bash", "-c", "kill -9 -- -%d" % _running])
		OS.kill(_running)
		_running = 0
		set_process(false)
	if downloading() or complete(quality):
		error = 0 if complete(quality) else error
		changed.emit()
		return
	var launcher := OS.get_executable_path().get_base_dir().path_join("launcher")
	if CompilerBackend.is_windows():
		_running = maxi(0, OS.create_process(launcher.path_join(LauncherUpdate.WINDOWS), ["--get-films", quality]))
	else:
		_running = maxi(0, OS.create_process("/usr/bin/env", ["bash", launcher.path_join(LauncherUpdate.LINUX), "--get-films", quality]))
	_quality = quality
	error = 0 if downloading() else 1
	set_process(downloading())
	changed.emit()


func _process(_delta: float) -> void:
	if OS.is_process_running(_running):
		return
	error = maxi(0, OS.get_process_exit_code(_running))
	_running = 0
	set_process(false)
	changed.emit()
