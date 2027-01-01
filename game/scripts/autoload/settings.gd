extends Node
## Nastavení (user://settings.json): hlasitost, okno, jazyk, obtížnost hackování, přístupnost.

signal appearance_changed
signal graphics_changed
signal hud_changed
signal screen_changed      ## okno je na monitoru s jiným zvětšením

enum Graphics { PERFORMANCE, BALANCED, HIGH }

const FONT_SIZES := [12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 33, 36, 38, 44, 50, 55, 64, 72, 80]
const FPS_LIMITS := [0, 30, 60]
## Velikost celého rozhraní; 0 = podle obrazovky. Kroky po polovině, aby pixelové písmo zůstalo ostré.
const UI_SCALES := [0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
## Na menší ploše se okna nemusí vejít – rozhraní se proto nikdy nezvětší víc, než kolik sem zbude.
const UI_ROOM := Vector2(1280, 720)
const MIN_WINDOW := Vector2i(960, 600)
## Části herní obrazovky, kterým hráč nastaví vlastní velikost (D-267).
const HUD_PARTS := ["status", "spells", "map", "quest", "messages"]
const HUD_SIZES := [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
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
var fps_limit := 0             ## nejvíc snímků za sekundu, 0 = podle obrazovky (D-264)
var adaptive_resolution := true  ## snížit rozlišení 3D obrazu, když grafika nestíhá (SmoothFrames)
var show_fps := false
var graphics_detected := false ## první spuštění už zvolilo kvalitu podle grafické karty
var _smooth: SmoothFrames
var camera_distance := 11.0
var spell_flashes := 1.0
var camera_shake := 1.0
var camera_pitch := 45.0
var first_person := false
var first_person_fov := 72.0
var language := "cs"
var editor_font_size := 22
var grimoire_font_size := 33
var dialogue_font_size := 33
var dialogue_speed := 0       ## znaků za sekundu, 0 = okamžitě
var ui_scale := 0.0
var hud_sizes: Dictionary = {}  ## část obrazovky → násobek velikosti; chybějící = 1
var high_contrast := false
var readable_font := false
var colorblind_syntax := false
var keyboard_overrides: Dictionary = {}
var _last_appearance: Array = []
var _dpi := 0
var difficulty := "ucen"       ## režim obtížnosti (data/balance/difficulty.json): ucen / kouzelnik / arcimag
var playtest_log := false      ## lokální log pro playtest (DESIGN_ONBOARDING §12), nikam se neodesílá
var compiler_path := ""        ## 2. dějství: zvolený kompilátor C++ (cesta); prázdné = první nalezený
var cinematics := true         ## filmové předěly při hraní (Cinematics); galerie v menu funguje vždy
var film_quality := ""            ## stažená podoba filmů: "full", "small", nebo zatím nevybráno (FilmFiles)
var films_asked := false          ## hra už jednou nabídla stažení filmů
var seen_cinematics: Array = []  ## filmy, které hráč už viděl v kterékoli hře – odemykají je v galerii


func _ready() -> void:
	if running_tests():
		file_path = TEST_PATH
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_PATH))
	elif data_root() != "user://":      # nástroj: výchozí hodnoty a vlastní soubor
		DirAccess.make_dir_recursive_absolute(data_root())
		file_path = data_root() + "settings.json"
	load_settings()
	get_window().size_changed.connect(fit_interface)
	if DisplayServer.get_name() != "headless":
		# Windows přesun okna na jiný monitor hře neohlásí
		var watch := Timer.new()
		watch.wait_time = 1.0
		watch.autostart = true
		watch.timeout.connect(follow_screen)
		add_child(watch)
		get_window().min_size = MIN_WINDOW.min(DisplayServer.screen_get_usable_rect(get_window().current_screen).size)
		if file_path == PATH:
			_place_window()
		_smooth = SmoothFrames.new()
		add_child(_smooth)
		if not graphics_detected and file_path == PATH:
			graphics_quality = detected_quality(graphics_quality, RenderingServer.get_video_adapter_type()) as Graphics
			graphics_detected = true
			save_settings.call_deferred()
	apply()


## Grafika zabudovaná v procesoru (většina notebooků) začíná v režimu Výkon. Jinou volbu hráče to nemění a
## kvalitu jde kdykoli zvýšit v Nastavení.
static func detected_quality(current: int, adapter: RenderingDevice.DeviceType) -> int:
	if current == Graphics.BALANCED and adapter in [RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU, RenderingDevice.DEVICE_TYPE_CPU]:
		return Graphics.PERFORMANCE
	return current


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
		# jen při skutečné změně, jinak by se maximalizované okno po každé úpravě nastavení zmenšilo
		if fullscreen != (DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]):
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
	# „Podle obrazovky“ platí i s vypnutým VSync: snímky navíc by jen hřály notebook
	Engine.max_fps = fps_limit if fps_limit > 0 or vsync else roundi(maxf(0.0, DisplayServer.screen_get_refresh_rate()))
	if _smooth:
		_smooth.show_counter(show_fps)
		if _smooth.adapt != adaptive_resolution:
			_smooth.adapt = adaptive_resolution
			_last_graphics = -1
	if graphics_quality != _last_graphics:
		_last_graphics = graphics_quality
		var viewport := get_viewport()
		GraphicsDetail.level = graphics_quality
		viewport.msaa_3d = GraphicsDetail.value("msaa")
		viewport.scaling_3d_scale = GraphicsDetail.value("scale")
		viewport.mesh_lod_threshold = GraphicsDetail.value("lod")
		graphics_changed.emit()
	fit_interface()
	Controls.apply_keyboard_overrides(keyboard_overrides)
	if Loc.language != language:
		Loc.set_language(language)
	var appearance := [readable_font, colorblind_syntax, high_contrast, editor_font_size, grimoire_font_size]
	if appearance != _last_appearance:
		_last_appearance = appearance
		UiTheme.refresh_appearance()
		appearance_changed.emit()


## Hra v okně zabere tři čtvrtiny obrazovky; pevných 1280×720 by na 4K monitoru bylo jen malé okénko.
func _place_window() -> void:
	var window := get_window()
	var screen := DisplayServer.screen_get_usable_rect(window.current_screen)
	var size := window_size(screen.size)
	if size != window.size:
		window.size = size
		window.position = screen.position + (screen.size - size) / 2


static func window_size(screen: Vector2i) -> Vector2i:
	var width := minf(screen.x, maxf(UI_ROOM.x, minf(screen.x * 0.75, screen.y * 0.75 * 16.0 / 9.0)))
	return Vector2i(roundi(width), roundi(width * 9.0 / 16.0)).max(MIN_WINDOW).min(screen)


## Okno se přesunulo na monitor s jiným zvětšením.
func follow_screen(dpi := DisplayServer.screen_get_dpi(get_window().current_screen)) -> void:
	if dpi == _dpi:
		return
	_dpi = dpi
	fit_interface()
	screen_changed.emit()


## Zvětší celé rozhraní podle okna, ve kterém hra právě běží.
func fit_interface() -> void:
	var window := get_window()
	var factor := interface_factor(window.size, DisplayServer.screen_get_dpi(window.current_screen), ui_scale)
	if not is_equal_approx(window.content_scale_factor, factor):
		window.content_scale_factor = factor


## Kolikrát větší má být rozhraní proti návrhu pro 1920×1080. Samo se řídí výškou okna (4K = dvojnásobek)
## a zvětšením, které má hráč ve Windows (malý jemný displej notebooku), a zaokrouhlí na poloviny.
static func interface_factor(size: Vector2, dpi: int, chosen := 0.0) -> float:
	var room := floorf(minf(size.x / UI_ROOM.x, size.y / UI_ROOM.y) * 2.0) / 2.0
	var wanted := chosen
	if chosen <= 0.0:
		wanted = maxf(roundf(size.y / 1080.0 * 2.0), floorf(dpi / 96.0 * 2.0)) / 2.0
	return clampf(wanted, 1.0, maxf(1.0, room))


## Velikost části herní obrazovky (HUD_PARTS), 1 = původní.
func hud_size(part: String) -> float:
	return float(hud_sizes.get(part, 1.0))


func set_hud_size(part: String, value: float) -> void:
	hud_sizes[part] = value
	hud_changed.emit()


func reset_hud_sizes() -> void:
	hud_sizes.clear()
	hud_changed.emit()


## Aktuální režim obtížnosti (DESIGN_ONBOARDING §6).
func mode() -> Dictionary:
	var modes: Dictionary = Balance.difficulty.get("modes", {})
	return modes.get(difficulty, modes.get(str(Balance.difficulty.get("default", "kouzelnik")), {}))


## Hack Points kouzla bosse podle režimu (Arcimág −1, min. 1).
func hack_points(base: int) -> int:
	return maxi(1, base + int(mode().get("hack_points_bonus", 0)))


func to_dict() -> Dictionary:
	return {"music": music, "sfx": sfx, "fullscreen": fullscreen, "vsync": vsync, "language": language,
		"editor_font_size": editor_font_size, "high_contrast": high_contrast,
		"dialogue_font_size": dialogue_font_size, "dialogue_speed": dialogue_speed,
		"readable_font": readable_font, "colorblind_syntax": colorblind_syntax, "keyboard_overrides": keyboard_overrides,
		"difficulty": difficulty, "playtest_log": playtest_log, "compiler_path": compiler_path,
		"spell_flashes": spell_flashes, "camera_shake": camera_shake,
		"graphics_quality": graphics_quality, "fps_limit": fps_limit, "adaptive_resolution": adaptive_resolution,
		"show_fps": show_fps, "graphics_detected": graphics_detected, "grimoire_font_size": grimoire_font_size, "camera_distance": camera_distance, "camera_pitch": camera_pitch,
		"first_person": first_person, "first_person_fov": first_person_fov,
		"ui_scale": ui_scale, "hud_sizes": hud_sizes, "cinematics": cinematics, "film_quality": film_quality, "films_asked": films_asked,
		"seen_cinematics": seen_cinematics}


func save_settings() -> void:
	var f := FileAccess.open(file_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(to_dict(), "  "))


func load_settings() -> void:
	if not FileAccess.file_exists(file_path):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(file_path))
	if typeof(d) != TYPE_DICTIONARY:
		return
	var known := to_dict()
	for k in d:
		if k in known and _same_kind(known[k], d[k]):
			set(k, d[k])
	graphics_quality = clampi(graphics_quality, Graphics.PERFORMANCE, Graphics.HIGH) as Graphics
	fps_limit = fps_limit if fps_limit in FPS_LIMITS else 0
	film_quality = film_quality if film_quality in [FilmFiles.FULL, FilmFiles.SMALL] else ""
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
	ui_scale = ui_scale if ui_scale in UI_SCALES else 0.0
	for part in hud_sizes.keys():
		if part in HUD_PARTS and (hud_sizes[part] is float or hud_sizes[part] is int):
			hud_sizes[part] = clampf(hud_sizes[part], HUD_SIZES[0], HUD_SIZES[-1])
		else:
			hud_sizes.erase(part)


## Ručně upravený nebo poškozený soubor nesmí nastavení rozbít: bere se jen hodnota stejného druhu.
static func _same_kind(ours: Variant, theirs: Variant) -> bool:
	if ours is int or ours is float:
		return theirs is int or theirs is float
	return typeof(ours) == typeof(theirs)
