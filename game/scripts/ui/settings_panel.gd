class_name SettingsPanel
extends VBoxContainer
## Nastavení: hlasitost, celá obrazovka, VSync, jazyk, čas na hackování, písmo editoru, kontrast.


func _ready() -> void:
	add_theme_constant_override("separation", 8)
	_slider("ui.music", Settings.music, func(v): Settings.music = v)
	_slider("ui.sfx", Settings.sfx, func(v): Settings.sfx = v)
	_check("ui.fullscreen", Settings.fullscreen, func(v): Settings.fullscreen = v)
	_check("ui.vsync", Settings.vsync, func(v): Settings.vsync = v)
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
	_check("ui.contrast", Settings.high_contrast, func(v): Settings.high_contrast = v)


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


func _slider(key: String, value: float, setter: Callable) -> void:
	var s := HSlider.new()
	s.min_value = 0.0
	s.max_value = 1.0
	s.step = 0.05
	s.value = value
	s.custom_minimum_size = Vector2(220, 24)
	s.value_changed.connect(func(v): setter.call(v); _apply())
	_row(key, s)


func _check(key: String, value: bool, setter: Callable) -> void:
	var c := CheckBox.new()
	c.button_pressed = value
	c.toggled.connect(func(v): setter.call(v); _apply())
	_row(key, c)
