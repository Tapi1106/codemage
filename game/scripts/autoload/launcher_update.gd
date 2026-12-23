extends Node
## Po aktualizaci hry vymění i starý spouštěč, který hru právě spustil.
## Kopírování a kontrolní součty běží mimo hlavní vlákno.

const WINDOWS: String = "CodeMage Launcher.exe"
const LINUX: String = "CodeMage.sh"

var _worker: Thread = Thread.new()


func _ready() -> void:
	if not OS.has_feature("template") or OS.has_feature("editor") or Engine.is_editor_hint():
		return
	if OS.get_name() not in ["Windows", "Linux"]:
		return
	var game: String = OS.get_executable_path().get_base_dir()
	var name_on_disk: String = WINDOWS if OS.get_name() == "Windows" else LINUX
	var deadline: int = Time.get_ticks_msec() + (60000 if name_on_disk == WINDOWS else 0)
	while true:
		var result: Error = _worker.start(refresh.bind(game, name_on_disk), Thread.PRIORITY_LOW)
		if result == OK:
			while _worker.is_alive():
				await get_tree().create_timer(0.1, true, false, true).timeout
			result = _worker.wait_to_finish()
		if result == OK:
			return
		if Time.get_ticks_msec() >= deadline:
			print("Spouštěč CodeMage se nepodařilo aktualizovat: ", error_string(result))
			return
		await get_tree().create_timer(1.0, true, false, true).timeout


func _exit_tree() -> void:
	if _worker.is_started():
		_worker.wait_to_finish()


static func _active(marker: String, game: String) -> bool:
	return FileAccess.file_exists(marker) and FileAccess.get_file_as_string(marker).strip_edges() == game.get_file()


static func refresh(game: String, filename: String) -> Error:
	var root: String = game.get_base_dir()
	var marker: String = root.path_join("active.txt")
	var source: String = game.path_join("launcher").path_join(filename)
	if not _active(marker, game) or not FileAccess.file_exists(source):
		return OK
	var target: String = root.path_join(filename)
	var backup: String = target + ".bak"
	if not FileAccess.file_exists(target):
		# Samostatně rozbalená hra spouštěč nezakládá. Výjimkou je přerušená výměna.
		if not FileAccess.file_exists(backup):
			return OK
		var restored: Error = DirAccess.rename_absolute(backup, target)
		if restored != OK:
			return restored
	var expected: String = FileAccess.get_sha256(source)
	var current: String = FileAccess.get_sha256(target)
	if expected.is_empty() or current.is_empty():
		return ERR_FILE_CANT_READ
	if expected == current:
		if FileAccess.file_exists(backup):
			return DirAccess.remove_absolute(backup)
		return OK
	var pid: String = str(OS.get_process_id())
	var temporary: String = target + ".tmp-" + pid
	var directory: DirAccess = DirAccess.open(root)
	if directory == null or directory.is_link(temporary) or DirAccess.dir_exists_absolute(temporary):
		return ERR_FILE_CANT_WRITE
	if FileAccess.file_exists(temporary) and DirAccess.remove_absolute(temporary) != OK:
		return ERR_FILE_CANT_WRITE
	var result: Error = DirAccess.copy_absolute(source, temporary)
	if result == OK and FileAccess.get_sha256(temporary) != expected:
		result = ERR_FILE_CORRUPT
	if result == OK and filename == LINUX and OS.get_name() == "Linux":
		result = FileAccess.set_unix_permissions(temporary, 0b111_101_101)  # 0755
	if result == OK and _active(marker, game) and FileAccess.file_exists(target):
		if filename == WINDOWS:
			# Přibalený instalátor zavolá ReplaceFile s obnovou zálohy i při chybě.
			if OS.execute(source, ["--replace-launcher", pid]) != 0:
				result = ERR_FILE_CANT_WRITE
		else:
			# POSIX rename na stejném svazku zachová starý soubor až do výměny.
			result = DirAccess.rename_absolute(temporary, target)
	if FileAccess.file_exists(temporary):
		DirAccess.remove_absolute(temporary)
	return result
