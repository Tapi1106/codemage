class_name SettingsPanel
extends VBoxContainer
## Nastavení rozdělené do záložek. Změny platí ihned.

var _tabs: HFlowContainer
var _sections: VBoxContainer
var _section: VBoxContainer
var _first_person: CheckBox
var _scale_pick: OptionButton
var _hud_preview: HudPreview
var _hud_limit: Label
var _hud_sliders: Dictionary[String, HSlider] = {}
var _hud_hover := ""
var _hud_focus := ""
var _active_key := "ui.settings_display"


func _ready() -> void:
	add_theme_constant_override("separation", 20)
	visibility_changed.connect(_sync_visible_settings)
	get_window().size_changed.connect(_refresh_scale_options, CONNECT_DEFERRED)
	Settings.screen_changed.connect(_refresh_scale_options)
	Settings.hud_changed.connect(_sync_hud_sizes)
	Loc.language_changed.connect(func(_language: String): _build.call_deferred())
	_build()


func _build() -> void:
	if not is_inside_tree():
		return
	for child in get_children():
		remove_child(child)
		child.queue_free()
	_tabs = HFlowContainer.new()
	_tabs.add_theme_constant_override("h_separation", 6)
	_tabs.add_theme_constant_override("v_separation", 6)
	add_child(_tabs)
	_sections = VBoxContainer.new()
	add_child(_sections)

	var group := ButtonGroup.new()
	_add_section("ui.settings_display", group, _display_options)
	_add_section("ui.settings_size", group, _size_options)
	_add_section("ui.settings_audio", group, _audio_options)
	_add_section("ui.settings_camera", group, _camera_options)
	_add_section("ui.settings_game", group, _game_options)
	_add_section("ui.settings_readability", group, _readability_options)
	_add_section("ui.settings_developer", group, _compiler_row)
	_tabs.get_child(-1).visible = GameState.coding_language != "python"
	if group.get_pressed_button() == null:
		_tabs.get_child(0).set_pressed_no_signal(true)
		_show_section(_sections.get_child(0), "ui.settings_display")


func _add_section(key: String, group: ButtonGroup, build: Callable) -> void:
	var tab := Button.new()
	tab.name = key.trim_prefix("ui.")
	tab.text = Loc.t(key)
	tab.theme_type_variation = "SectionTab"
	tab.toggle_mode = true
	tab.button_group = group
	_tabs.add_child(tab)

	_section = VBoxContainer.new()
	_section.add_theme_constant_override("separation", 12)
	_section.hide()
	_sections.add_child(_section)
	tab.pressed.connect(_show_section.bind(_section, key))
	build.call()
	if key == _active_key and (key != "ui.settings_developer" or GameState.coding_language != "python"):
		tab.set_pressed_no_signal(true)
		_show_section(_section, key)


func _show_section(section: VBoxContainer, key: String) -> void:
	_active_key = key
	for child in _sections.get_children():
		child.visible = child == section
	var scroll := get_parent() as ScrollContainer
	if scroll:
		scroll.scroll_vertical = 0


func _display_options() -> void:
	var graphics := OptionButton.new()
	for choice in ["ui.graphics_performance", "ui.graphics_balanced", "ui.graphics_high"]:
		graphics.add_item(Loc.t(choice))
	graphics.select(Settings.graphics_quality)
	graphics.item_selected.connect(func(i): Settings.graphics_quality = i; _apply())
	graphics.name = "graphics_quality"
	_row("ui.graphics_quality", graphics, Loc.t("ui.graphics_quality_help"))
	_check("ui.fullscreen", Settings.fullscreen, func(v): Settings.fullscreen = v)
	_check("ui.vsync", Settings.vsync, func(v): Settings.vsync = v)
	var limit := OptionButton.new()
	limit.name = "fps_limit"
	for fps in Settings.FPS_LIMITS:
		limit.add_item(Loc.t("ui.fps_by_screen") if fps == 0 else "%d FPS" % fps, fps)
	limit.select(limit.get_item_index(Settings.fps_limit))
	limit.item_selected.connect(func(i): Settings.fps_limit = limit.get_item_id(i); _apply())
	_row("ui.fps_limit", limit, Loc.t("ui.fps_limit_help"))
	_check("ui.adaptive_resolution", Settings.adaptive_resolution, func(v): Settings.adaptive_resolution = v, "ui.adaptive_resolution_help")
	_check("ui.show_fps", Settings.show_fps, func(v): Settings.show_fps = v, "ui.show_fps_help")


func _size_options() -> void:
	_scale_pick = OptionButton.new()
	_scale_pick.name = "InterfaceScale"
	_scale_pick.allow_reselect = true
	_refresh_scale_options()
	_scale_pick.item_selected.connect(func(index: int):
		Settings.ui_scale = Settings.UI_SCALES[_scale_pick.get_item_id(index)]
		_apply())
	_row("ui.interface_size", _scale_pick, Loc.t("ui.interface_size_help"))
	_scale_pick.fit_to_longest_item = true
	_scale_pick.clip_text = false

	var heading := Label.new()
	heading.text = Loc.t("ui.hud_parts")
	heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	_section.add_child(heading)

	_hud_hover = ""
	_hud_focus = ""
	_hud_sliders.clear()
	var layout := BoxContainer.new()
	layout.vertical = true
	layout.add_theme_constant_override("separation", 12)
	_section.add_child(layout)
	_hud_preview = HudPreview.new()
	_hud_preview.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_hud_preview.size_flags_stretch_ratio = 0.36
	layout.add_child(_hud_preview)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rows.size_flags_stretch_ratio = 0.64
	rows.add_theme_constant_override("separation", 6)
	layout.add_child(rows)
	var preview := _hud_preview
	layout.resized.connect(func():
		var narrow := layout.size.x < 620.0
		if narrow != layout.vertical:
			layout.vertical = narrow
			layout.move_child(preview, 0 if narrow else 1))

	var low: float = Settings.HUD_SIZES.front()
	var high: float = Settings.HUD_SIZES.back()
	var step: float = Settings.HUD_SIZES[1] - low
	for part: String in Settings.HUD_PARTS:
		var slider := _add_slider("ui.hud_size_" + part, Settings.hud_size(part), low, high, step, "%", "", rows)
		slider.name = "HUDSize_" + part
		_hud_sliders[part] = slider
		slider.value_changed.connect(func(value: float):
			if not is_equal_approx(Settings.hud_size(part), value):
				Settings.set_hud_size(part, value)
				Settings.save_settings())
		slider.mouse_entered.connect(func(): _hud_hover = part; _highlight_hud())
		slider.mouse_exited.connect(func(): _hud_hover = ""; _highlight_hud())
		slider.focus_entered.connect(func(): _hud_focus = part; _highlight_hud())
		slider.focus_exited.connect(func(): _hud_focus = ""; _highlight_hud())

	_hud_limit = Label.new()
	_hud_limit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hud_limit.add_theme_color_override("font_color", UiTheme.DIM)
	_section.add_child(_hud_limit)
	_refresh_preview()

	var reset := Button.new()
	reset.name = "ResetSizes"
	reset.text = Loc.t("ui.hud_reset_sizes")
	reset.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	reset.pressed.connect(func():
		Settings.ui_scale = 0.0
		Settings.reset_hud_sizes()
		_apply()
		_refresh_scale_options())
	_section.add_child(reset)


func _refresh_scale_options() -> void:
	if not is_instance_valid(_scale_pick):
		return
	var window := get_window()
	var dpi := DisplayServer.screen_get_dpi(window.current_screen)
	var automatic := Settings.interface_factor(window.size, dpi)
	var effective := Settings.interface_factor(window.size, dpi, Settings.ui_scale)
	_scale_pick.clear()
	_scale_pick.add_item(Loc.t("ui.interface_automatic") % roundi(automatic * 100.0), 0)
	_scale_pick.select(0)
	for i in range(1, Settings.UI_SCALES.size()):
		var factor: float = Settings.UI_SCALES[i]
		if not is_equal_approx(factor, Settings.interface_factor(window.size, dpi, factor)):
			continue
		_scale_pick.add_item("%d %%" % roundi(factor * 100.0), i)
		if Settings.ui_scale > 0.0 and is_equal_approx(factor, effective):
			_scale_pick.select(_scale_pick.item_count - 1)
	# Mez okna může ležet mezi dvěma nabízenými velikostmi, například na 350 %.
	if Settings.ui_scale > 0.0 and _scale_pick.selected == 0:
		_scale_pick.select(-1)
		_scale_pick.text = "%d %%" % roundi(effective * 100.0)
	_refresh_preview()


func _sync_hud_sizes() -> void:
	for part in _hud_sliders:
		_hud_sliders[part].value = Settings.hud_size(part)
	_refresh_preview()


## Překreslí náhled a řekne, které části hra musela zmenšit, aby se na obrazovku vešly.
func _refresh_preview() -> void:
	if not is_instance_valid(_hud_preview) or not is_instance_valid(_hud_limit) or not _hud_preview.is_inside_tree():
		return
	_hud_preview.queue_redraw()
	var fit: Dictionary = _hud_preview.layout().fit
	var limited: Array = Settings.HUD_PARTS.filter(func(part: String): return fit[part] < Settings.hud_size(part))
	_hud_limit.visible = not limited.is_empty()
	_hud_limit.text = Loc.t("ui.hud_size_limit") % ", ".join(limited.map(func(part: String):
		return "%s %d %%" % [Loc.t("ui.hud_size_" + part), roundi(fit[part] * 100.0)]))


func _highlight_hud() -> void:
	_hud_preview.highlight(_hud_hover if not _hud_hover.is_empty() else _hud_focus)


func _sync_visible_settings() -> void:
	if is_visible_in_tree():
		_sync_first_person()
		_refresh_scale_options()


func _audio_options() -> void:
	_slider("ui.music", Settings.music, func(v): Settings.music = v)
	_slider("ui.sfx", Settings.sfx, func(v): Settings.sfx = v)


func _camera_options() -> void:
	_first_person = CheckBox.new()
	_sync_first_person()
	_first_person.toggled.connect(func(enabled): Settings.first_person = enabled; _apply())
	_row("ui.first_person", _first_person)
	_slider("ui.first_person_fov", Settings.first_person_fov, func(v): Settings.first_person_fov = v, 50.0, 95.0, 1.0, "°")
	_slider("ui.camera_distance", Settings.camera_distance, func(v): Settings.camera_distance = v, 6.0, 20.0, 0.5, " m")
	_slider("ui.camera_pitch", Settings.camera_pitch, func(v): Settings.camera_pitch = v, 22.0, 65.0, 1.0, "°")
	_slider("ui.camera_shake", Settings.camera_shake, func(v): Settings.camera_shake = v, 0.0, 1.0, 0.05, "%", "ui.camera_shake_help")
	_slider("ui.spell_flashes", Settings.spell_flashes, func(v): Settings.spell_flashes = v, 0.0, 1.0, 0.05, "%", "ui.spell_flashes_help")


func _sync_first_person() -> void:
	if is_instance_valid(_first_person):
		_first_person.set_pressed_no_signal(Settings.first_person)


func _game_options() -> void:
	var lang := OptionButton.new()
	lang.add_item("Čeština")
	lang.add_item("English")
	lang.selected = 0 if Settings.language == "cs" else 1
	lang.item_selected.connect(func(i): Settings.language = ["cs", "en"][i]; _apply())
	_row("ui.language", lang)
	_difficulty_row()
	var hack := OptionButton.new()
	for key in ["ui.hack_time_easy", "ui.hack_time_normal", "ui.hack_time_hard", "ui.hack_time_unlimited"]:
		hack.add_item(Loc.t(key))
	hack.selected = {2.0: 0, 1.0: 1, 0.5: 2, 0.0: 3}.get(Settings.hack_time, 1)
	hack.item_selected.connect(func(i): Settings.hack_time = [2.0, 1.0, 0.5, 0.0][i]; _apply())
	_row("ui.hack_time", hack, Loc.t("ui.hack_time_help"))


func _readability_options() -> void:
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


## Popis vybrané obtížnosti z dat Balance je vidět přímo v řádku.
func _difficulty_row() -> void:
	var pick := OptionButton.new()
	pick.name = "difficulty"
	var order: Array = Balance.difficulty.order
	for i in order.size():
		var m: Dictionary = Balance.difficulty.modes[order[i]]
		pick.add_item(Tutorial.txt(m.name))
		pick.set_item_tooltip(i, Tutorial.txt(m.desc))
	pick.select(maxi(0, order.find(Settings.difficulty)))
	var description := _row("ui.difficulty", pick, Tutorial.txt(Settings.mode().get("desc", "")))
	pick.tooltip_text = description.text
	pick.item_selected.connect(func(i: int):
		Settings.difficulty = order[i]
		description.text = Tutorial.txt(Settings.mode().get("desc", ""))
		pick.tooltip_text = description.text
		_apply())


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
	box.add_theme_constant_override("separation", 6)
	var pick := OptionButton.new()
	pick.name = "CompilerPick"
	_fit_option(pick)
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pick.add_item(Loc.t("ui.compiler_auto"))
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
	_row("ui.compiler", box)


## Najde kompilátory a nabídne je (název, cesta, verze). Bez kompilátoru ukáže příkaz k instalaci.
func fill_compilers(pick: OptionButton) -> void:
	var cs := Loc.language == "cs"
	var found := Quests.rescan_compilers()
	pick.clear()
	pick.add_item(Loc.t("ui.compiler_auto"))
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


func _fit_option(option: OptionButton) -> void:
	option.fit_to_longest_item = false
	option.clip_text = true
	option.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS


func _row(key: String, control: Control, description := "", parent: VBoxContainer = null) -> Label:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	(parent if parent else _section).add_child(row)

	var labels := VBoxContainer.new()
	labels.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	labels.size_flags_stretch_ratio = 0.45
	labels.add_theme_constant_override("separation", 2)
	row.add_child(labels)
	var title := Label.new()
	title.text = Loc.t(key)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	labels.add_child(title)
	var detail: Label
	if not description.is_empty():
		detail = Label.new()
		detail.text = description
		detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		detail.add_theme_color_override("font_color", UiTheme.DIM)
		labels.add_child(detail)

	if control is OptionButton:
		_fit_option(control)
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	control.size_flags_stretch_ratio = 0.55
	control.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(control)
	return detail


func _slider(key: String, value: float, setter: Callable, low := 0.0, high := 1.0, step := 0.05, suffix := "%", help_key := "") -> void:
	var slider := _add_slider(key, value, low, high, step, suffix, help_key)
	slider.value_changed.connect(func(v: float): setter.call(v); _apply())


func _add_slider(key: String, value: float, low: float, high: float, step: float, suffix: String, help_key: String, parent: VBoxContainer = null) -> HSlider:
	var slider := HSlider.new()
	slider.min_value = low
	slider.max_value = high
	slider.step = step
	slider.value = value
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	box.add_child(slider)
	var reading := Label.new()
	reading.custom_minimum_size.x = 68
	reading.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	box.add_child(reading)
	reading.text = _slider_text(slider.value, suffix)
	slider.value_changed.connect(func(v: float): reading.text = _slider_text(v, suffix))
	_row(key, box, Loc.t(help_key) if not help_key.is_empty() else "", parent)
	return slider


func _slider_text(value: float, suffix: String) -> String:
	if suffix == "%":
		return "%d%%" % roundi(value * 100.0)
	var number := String.num(value, 1)
	if Loc.language == "cs":
		number = number.replace(".", ",")
	return number + suffix


func _check(key: String, value: bool, setter: Callable, help_key := "") -> void:
	var check := CheckBox.new()
	check.button_pressed = value
	check.toggled.connect(func(v): setter.call(v); _apply())
	_row(key, check, Loc.t(help_key) if not help_key.is_empty() else "")
