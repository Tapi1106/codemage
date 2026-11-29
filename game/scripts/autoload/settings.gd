extends Node
## Nastavení (user://settings.json): hlasitost, okno, jazyk, obtížnost hackování, přístupnost.

const PATH := "user://settings.json"

var music := 0.8
var sfx := 0.9
var fullscreen := false
var vsync := true
var language := "cs"
var hack_time := 1.0          ## násobitel časového limitu hackování (0 = bez limitu)
var editor_font_size := 22
var high_contrast := false


func _ready() -> void:
	load_settings()
	apply()


func apply() -> void:
	Audio.music_volume_db = linear_to_db(maxf(0.001, music)) - 8.0
	Audio.sfx_volume_db = linear_to_db(maxf(0.001, sfx)) - 4.0
	if Audio._music:
		Audio._music.volume_db = Audio.music_volume_db
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
	if Loc.language != language:
		Loc.set_language(language)


func to_dict() -> Dictionary:
	return {"music": music, "sfx": sfx, "fullscreen": fullscreen, "vsync": vsync, "language": language,
		"hack_time": hack_time, "editor_font_size": editor_font_size, "high_contrast": high_contrast}


func save_settings() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify(to_dict(), "  "))


func load_settings() -> void:
	if not FileAccess.file_exists(PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if typeof(d) != TYPE_DICTIONARY:
		return
	for k in d:
		if k in to_dict():
			set(k, d[k])
