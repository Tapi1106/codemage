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
	_row("ui.graphics_quality", graphics)
	_slider("ui.camera_distance", Settings.camera_distance, func(v): Settings.camera_distance = v, 6.0, 20.0, 0.5)
	_slider("ui.camera_pitch", Settings.camera_pitch, func(v): Settings.camera_pitch = v, 22.0, 65.0, 1.0)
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
	var font := OptionButton.new()
	for sz in [22, 33]:
		font.add_item("%d px" % sz)
	font.selected = 0 if Settings.editor_font_size <= 22 else 1
	font.item_selected.connect(func(i): Settings.editor_font_size = [22, 33][i]; _apply())
	_row("ui.font_size", font)
	var grimoire_font := OptionButton.new()
	for font_size in Settings.GRIMOIRE_FONT_SIZES:
		grimoire_font.add_item("%d px" % font_size, font_size)
	grimoire_font.select(grimoire_font.get_item_index(Settings.grimoire_font_size))
	grimoire_font.item_selected.connect(func(i): Settings.grimoire_font_size = grimoire_font.get_item_id(i); _apply())
	_row("ui.grimoire_font_size", grimoire_font)
	var dialogue_font := OptionButton.new()
	for sz in [22, 33]:
		dialogue_font.add_item("%d px" % sz, sz)
	dialogue_font.select(0 if Settings.dialogue_font_size <= 22 else 1)
	dialogue_font.item_selected.connect(func(i): Settings.dialogue_font_size = dialogue_font.get_item_id(i); _apply())
	_row("ui.dialogue_font_size", dialogue_font)
	var speed := OptionButton.new()
	for i in [0, 30, 60]:
		speed.add_item(Loc.t("ui.dialogue_instant") if i == 0 else Loc.t("ui.dialogue_rate") % i, i)
	speed.select(maxi(0, speed.get_item_index(Settings.dialogue_speed)))
	speed.item_selected.connect(func(i): Settings.dialogue_speed = speed.get_item_id(i); _apply())
	_row("ui.dialogue_speed", speed)
	_check("ui.readable_font", Settings.readable_font, func(v): Settings.readable_font = v)
	_check("ui.colorblind_syntax", Settings.colorblind_syntax, func(v): Settings.colorblind_syntax = v)
	_check("ui.contrast", Settings.high_contrast, func(v): Settings.high_contrast = v)
	_compiler_row()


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


func _slider(key: String, value: float, setter: Callable, low := 0.0, high := 1.0, step := 0.05) -> void:
	var s := HSlider.new()
	s.min_value = low
	s.max_value = high
	s.step = step
	s.value = value
	s.custom_minimum_size = Vector2(220, 24)
	s.value_changed.connect(func(v): setter.call(v); _apply())
	_row(key, s)


func _check(key: String, value: bool, setter: Callable) -> void:
	var c := CheckBox.new()
	c.button_pressed = value
	c.toggled.connect(func(v): setter.call(v); _apply())
	_row(key, c)
