extends Node
## Nastavení (user://settings.json): hlasitost, okno, jazyk, obtížnost hackování, přístupnost.

signal appearance_changed
signal graphics_changed

enum Graphics { PERFORMANCE, BALANCED, HIGH }

const FONT_SIZES := [12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 33, 36, 38, 44, 50, 55, 64, 72, 80]
const PATH := "user://settings.json"
## Při běhu testů (GUT) se nastavení hráče nečte ani nepřepisuje – testy začínají z výchozích hodnot
## a ukládají do vlastního souboru (dřív zadavatelovo FOV / pohled z první osoby rozbíjely testy kamery).
const TEST_PATH := "user://settings_gut.json"
var file_path := PATH

var music := 0.8
var sfx := 0.9
var fullscreen := false
var vsync := true
var graphics_quality := Graphics.BALANCED
var _last_graphics := -1
var camera_distance := 11.0
var spell_flashes := 1.0
var camera_shake := 1.0
var camera_pitch := 45.0
var first_person := false
var first_person_fov := 72.0
var language := "cs"
var hack_time := 1.0          ## násobitel časového limitu hackování (0 = bez limitu)
var editor_font_size := 22
var grimoire_font_size := 33
var dialogue_font_size := 33
var dialogue_speed := 0       ## znaků za sekundu, 0 = okamžitě
var high_contrast := false
var readable_font := false
var colorblind_syntax := false
var keyboard_overrides: Dictionary = {}
var _last_appearance: Array = []
var difficulty := "ucen"       ## režim obtížnosti (data/balance/difficulty.json): ucen / kouzelnik / arcimag
var playtest_log := false      ## lokální log pro playtest (DESIGN_ONBOARDING §12), nikam se neodesílá
var compiler_path := ""        ## 2. dějství: zvolený kompilátor C++ (cesta); prázdné = první nalezený


func _ready() -> void:
	if running_tests():
		file_path = TEST_PATH
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	load_settings()
	apply()


static func running_tests() -> bool:
	for arg in OS.get_cmdline_args():
		if "gut_cmdln" in arg:
			return true
	return false


## Kořen hráčových dat. Testy a nástroje (spuštění se skriptem -s) mají vlastní složku, aby nikdy nepřepsaly
## uložené hry a projekty hráče na počítači, kde se hra vyvíjí (D-263).
static func data_root() -> String:
	for arg: String in OS.get_cmdline_args():
		if arg == "-s" or arg == "--script":
			return "user://nastroje/"
	return "user://"


func apply() -> void:
	Audio.music_volume_db = linear_to_db(maxf(0.001, music)) - 8.0
	Audio.sfx_volume_db = linear_to_db(maxf(0.001, sfx)) - 4.0
	if Audio._music:
		Audio._music.volume_db = Audio.music_level_db()
	if Audio._ambient and Audio._ambient.playing:
		Audio._ambient.volume_db = Audio.sfx_volume_db + Audio.AMBIENT_DB
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
	if graphics_quality != _last_graphics:
		_last_graphics = graphics_quality
		var viewport := get_viewport()
		viewport.msaa_3d = Viewport.MSAA_4X if graphics_quality == Graphics.HIGH else Viewport.MSAA_DISABLED
		viewport.scaling_3d_scale = [0.65, 0.85, 1.0][graphics_quality]
		graphics_changed.emit()
	Controls.apply_keyboard_overrides(keyboard_overrides)
	if Loc.language != language:
		Loc.set_language(language)
	var appearance := [readable_font, colorblind_syntax, high_contrast, editor_font_size, grimoire_font_size]
	if appearance != _last_appearance:
		_last_appearance = appearance
		UiTheme.refresh_appearance()
		appearance_changed.emit()


## Aktuální režim obtížnosti (DESIGN_ONBOARDING §6).
func mode() -> Dictionary:
	var modes: Dictionary = Balance.difficulty.get("modes", {})
	return modes.get(difficulty, modes.get(str(Balance.difficulty.get("default", "kouzelnik")), {}))


## Hack Points kouzla bosse podle režimu (Arcimág −1, min. 1).
func hack_points(base: int) -> int:
	return maxi(1, base + int(mode().get("hack_points_bonus", 0)))


func to_dict() -> Dictionary:
	return {"music": music, "sfx": sfx, "fullscreen": fullscreen, "vsync": vsync, "language": language,
		"hack_time": hack_time, "editor_font_size": editor_font_size, "high_contrast": high_contrast,
		"dialogue_font_size": dialogue_font_size, "dialogue_speed": dialogue_speed,
		"readable_font": readable_font, "colorblind_syntax": colorblind_syntax, "keyboard_overrides": keyboard_overrides,
		"difficulty": difficulty, "playtest_log": playtest_log, "compiler_path": compiler_path,
		"spell_flashes": spell_flashes, "camera_shake": camera_shake,
		"graphics_quality": graphics_quality, "grimoire_font_size": grimoire_font_size, "camera_distance": camera_distance, "camera_pitch": camera_pitch,
		"first_person": first_person, "first_person_fov": first_person_fov}


func save_settings() -> void:
	var f := FileAccess.open(file_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(to_dict(), "  "))


func load_settings() -> void:
	if not FileAccess.file_exists(file_path):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(file_path))
	if typeof(d) != TYPE_DICTIONARY:
		return
	for k in d:
		if k == "first_person" and typeof(d[k]) != TYPE_BOOL:
			continue
		if k in ["graphics_quality", "camera_distance", "camera_pitch", "first_person_fov", "editor_font_size", "spell_flashes", "camera_shake",
				"grimoire_font_size", "dialogue_font_size"] and typeof(d[k]) not in [TYPE_INT, TYPE_FLOAT]:
			continue
		if k in to_dict() and (k != "keyboard_overrides" or d[k] is Dictionary):
			set(k, d[k])
	graphics_quality = clampi(graphics_quality, Graphics.PERFORMANCE, Graphics.HIGH) as Graphics
	spell_flashes = clampf(spell_flashes, 0.0, 1.0)
	camera_shake = clampf(camera_shake, 0.0, 1.0)
	camera_distance = clampf(camera_distance, 6.0, 20.0)
	if not FONT_SIZES.has(editor_font_size):
		editor_font_size = 22
	if not FONT_SIZES.has(grimoire_font_size):
		grimoire_font_size = 33
	if not FONT_SIZES.has(dialogue_font_size):
		dialogue_font_size = 33
	camera_pitch = clampf(camera_pitch, 22.0, 65.0)
	first_person_fov = clampf(first_person_fov, 50.0, 95.0)
