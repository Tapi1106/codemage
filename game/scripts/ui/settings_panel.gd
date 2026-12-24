class_name SettingsPanel
extends VBoxContainer
## Nastavení: hlasitost, celá obrazovka, VSync, jazyk, čas na hackování, písmo editoru, kontrast.


func _ready() -> void:
	add_theme_constant_override("separation", 8)
	_slider("ui.music", Settings.music, func(v): Settings.music = v)
	_slider("ui.sfx", Settings.sfx, func(v): Settings.sfx = v)
	_check("ui.fullscreen", Settings.fullscreen, func(v): Settings.fullscreen = v)
	_check("ui.vsync", Settings.vsync, func(v): Settings.vsync = v)
	var graphics := OptionButton.new()
	for choice in ["ui.graphics_performance", "ui.graphics_balanced", "ui.graphics_high"]:
		graphics.add_item(Loc.t(choice))
	graphics.select(Settings.graphics_quality)
	graphics.item_selected.connect(func(i): Settings.graphics_quality = i; _apply())
	graphics.name = "graphics_quality"
	_row("ui.graphics_quality", graphics)
	var limit := OptionButton.new()
	limit.name = "fps_limit"
	for fps in Settings.FPS_LIMITS:
		limit.add_item(Loc.t("ui.fps_by_screen") if fps == 0 else "%d FPS" % fps, fps)
	limit.select(limit.get_item_index(Settings.fps_limit))
	limit.item_selected.connect(func(i): Settings.fps_limit = limit.get_item_id(i); _apply())
	_row("ui.fps_limit", limit)
	_check("ui.adaptive_resolution", Settings.adaptive_resolution, func(v): Settings.adaptive_resolution = v)
	_check("ui.show_fps", Settings.show_fps, func(v): Settings.show_fps = v)
	_slider("ui.spell_flashes", Settings.spell_flashes, func(v): Settings.spell_flashes = v)
	_slider("ui.camera_shake", Settings.camera_shake, func(v): Settings.camera_shake = v)
	_slider("ui.camera_distance", Settings.camera_distance, func(v): Settings.camera_distance = v, 6.0, 20.0, 0.5)
	_slider("ui.camera_pitch", Settings.camera_pitch, func(v): Settings.camera_pitch = v, 22.0, 65.0, 1.0)
	var first_person := CheckBox.new()
	first_person.button_pressed = Settings.first_person
	first_person.toggled.connect(func(enabled): Settings.first_person = enabled; _apply())
	visibility_changed.connect(func(): first_person.set_pressed_no_signal(Settings.first_person))
	_row("ui.first_person", first_person)
	_slider("ui.first_person_fov", Settings.first_person_fov, func(v): Settings.first_person_fov = v, 50.0, 95.0, 1.0, "°")
	var lang := OptionButton.new()
	lang.add_item("Čeština")
	lang.add_item("English")
	lang.selected = 0 if Settings.language == "cs" else 1
	lang.item_selected.connect(func(i): Settings.language = ["cs", "en"][i]; _apply())
	_row("ui.language", lang)
	var hack := OptionButton.new()
	for t in ["×2 (snadné)", "×1", "×0,5 (těžké)", "bez limitu"]:
		hack.add_item(t)
	hack.selected = {2.0: 0, 1.0: 1, 0.5: 2, 0.0: 3}.get(Settings.hack_time, 1)
	hack.item_selected.connect(func(i): Settings.hack_time = [2.0, 1.0, 0.5, 0.0][i]; _apply())
	_row("ui.hack_time", hack)
	_difficulty_row()
	_font_size("ui.font_size", "editor_font_size")
	_font_size("ui.grimoire_font_size", "grimoire_font_size")
	_font_size("ui.dialogue_font_size", "dialogue_font_size")
	var speed := OptionButton.new()
	for i in [0, 30, 60]:
		speed.add_item(Loc.t("ui.dialogue_instant") if i == 0 else Loc.t("ui.dialogue_rate") % i, i)
	speed.select(maxi(0, speed.get_item_index(Settings.dialogue_speed)))
	speed.item_selected.connect(func(i): Settings.dialogue_speed = speed.get_item_id(i); _apply())
	_row("ui.dialogue_speed", speed)
	_check("ui.readable_font", Settings.readable_font, func(v): Settings.readable_font = v)
	_check("ui.colorblind_syntax", Settings.colorblind_syntax, func(v): Settings.colorblind_syntax = v)
	_check("ui.contrast", Settings.high_contrast, func(v): Settings.high_contrast = v)
	if GameState.coding_language != "python":
		_compiler_row()


## Obtížnost (data/balance/difficulty.json): Učeň / Kouzelník / Arcimág, s popisem v tooltipu.
func _difficulty_row() -> void:
	var pick := OptionButton.new()
	pick.name = "difficulty"
	var order: Array = Balance.difficulty.order
	for i in order.size():
		var m: Dictionary = Balance.difficulty.modes[order[i]]
		pick.add_item(Tutorial.txt(m.name))
		pick.set_item_tooltip(i, Tutorial.txt(m.desc))
	pick.select(maxi(0, order.find(Settings.difficulty)))
	pick.tooltip_text = Tutorial.txt(Settings.mode().get("desc", ""))
	pick.item_selected.connect(func(i: int):
		Settings.difficulty = order[i]
		pick.tooltip_text = Tutorial.txt(Settings.mode().get("desc", ""))
		_apply())
	var l := Label.new()
	l.text = "Obtížnost" if Loc.language == "cs" else "Difficulty"
	l.custom_minimum_size = Vector2(320, 0)
	var h := HBoxContainer.new()
	h.add_child(l)
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(pick)
	add_child(h)


func _font_size(label_key: String, setting: String) -> void:
	var choice := OptionButton.new()
	choice.name = setting
	for pixels in Settings.FONT_SIZES:
		choice.add_item("%d px" % pixels, pixels)
	choice.select(choice.get_item_index(Settings.get(setting)))
	choice.item_selected.connect(func(index: int):
		Settings.set(setting, choice.get_item_id(index))
		_apply())
	_row(label_key, choice)


## 2. dějství: výběr kompilátoru C++. Hledání trvá pár sekund (MSVC), proto až na tlačítko.
func _compiler_row() -> void:
	var cs := Loc.language == "cs"
	var box := HBoxContainer.new()
	box.name = "CompilerRow"
	var pick := OptionButton.new()
	pick.name = "CompilerPick"
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pick.add_item("Automaticky" if cs else "Automatic")
	if Settings.compiler_path != "":
		pick.add_item(Settings.compiler_path)
		pick.selected = 1
	pick.item_selected.connect(func(i):
		var meta: Variant = pick.get_item_metadata(i)
		Settings.compiler_path = str(meta) if meta != null else ("" if i == 0 else pick.get_item_text(i))
		Quests.select_compiler(Settings.compiler_path)
		_apply())
	box.add_child(pick)
	var scan := Button.new()
	scan.name = "CompilerScan"
	scan.text = "Hledat" if cs else "Scan"
	scan.pressed.connect(func(): fill_compilers(pick))
	box.add_child(scan)
	var l := Label.new()
	l.text = "Kompilátor C++" if cs else "C++ compiler"
	l.custom_minimum_size = Vector2(320, 0)
	var h := HBoxContainer.new()
	h.add_child(l)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(box)
	add_child(h)


## Najde kompilátory a nabídne je (název, cesta, verze). Bez kompilátoru ukáže příkaz k instalaci.
func fill_compilers(pick: OptionButton) -> void:
	var cs := Loc.language == "cs"
	var found := Quests.rescan_compilers()
	pick.clear()
	pick.add_item("Automaticky" if cs else "Automatic")
	pick.set_item_metadata(0, "")
	for c in found:
		pick.add_item("%s – %s" % [c.version, c.path])
		pick.set_item_metadata(pick.item_count - 1, str(c.path))
		if str(c.path) == Settings.compiler_path:
			pick.selected = pick.item_count - 1
	if found.is_empty():
		pick.add_item(("Nenalezen – nainstaluj: " if cs else "Not found – install: ") + CompilerBackend.local_install_command())
		pick.set_item_disabled(1, true)


func _apply() -> void:
	Settings.apply()
	Settings.save_settings()


func _row(key: String, control: Control) -> void:
	var h := HBoxContainer.new()
	var l := Label.new()
	l.text = Loc.t(key)
	l.custom_minimum_size = Vector2(320, 0)
	h.add_child(l)
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(control)
	add_child(h)


func _slider(key: String, value: float, setter: Callable, low := 0.0, high := 1.0, step := 0.05, suffix := "") -> void:
	var s := HSlider.new()
	s.min_value = low
	s.max_value = high
	s.step = step
	s.value = value
	s.custom_minimum_size = Vector2(220, 24)
	s.value_changed.connect(func(v): setter.call(v); _apply())
	if suffix.is_empty():
		_row(key, s)
		return
	var box := HBoxContainer.new()
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_child(s)
	var reading := Label.new()
	reading.text = str(int(value)) + suffix
	reading.custom_minimum_size.x = 48
	box.add_child(reading)
	s.value_changed.connect(func(v): reading.text = str(int(v)) + suffix)
	_row(key, box)


func _check(key: String, value: bool, setter: Callable) -> void:
	var c := CheckBox.new()
	c.button_pressed = value
	c.toggled.connect(func(v): setter.call(v); _apply())
	_row(key, c)
