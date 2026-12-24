extends GutTest
## Ověřuje rámy a čitelnost textových ovládacích prvků v hlavních oknech na běžných monitorech i v malém okně.

## Šířka, výška a DPI skutečné obrazovky. Okna se kreslí na plátno zmenšené o Settings.interface_factor.
const MONITORS := [
	[1280, 720, 96], [1366, 768, 96], [1920, 1080, 96], [1920, 1280, 96],
	[1920, 1280, 144],     # Latitude 7320 Detachable se zvětšením 150 %
	[2560, 1080, 96], [2560, 1440, 96], [3440, 1440, 96], [5120, 1440, 96], [3840, 2160, 96], [2560, 1600, 144],
	[1080, 1920, 96], [800, 900, 96], [960, 600, 96]]
const NARROW := 1000         ## na užším plátně smí být písmo menší
const WINDOW_NAMES := ["journal", "character_menu", "skill_tree_ui", "knowledge_tree", "region_map", "guide_book", "pause_menu", "gear_shop", "notice_board", "master_mode_ui", "spell_editor"]


func _rect(control: Control) -> Rect2:
	return control.get_global_rect()


func _inside_scroll_or_canvas(control: Control) -> bool:
	var node: Node = control
	while node:
		if node is ScrollContainer:
			return true
		if node is Control:
			var script: Script = node.get_script()
			if script:
				for method: Dictionary in script.get_script_method_list():
					if method.name == "_draw":
						return true
		node = node.get_parent()
	return false


func _open_window(game: Node, name: String) -> Control:
	var window: Control = game.get(name)
	if name == "gear_shop":
		window.open_for("merchant")
	elif name == "spell_editor":
		window.open(0)
	else:
		window.open()
	return window


func _check_window(window: Control, name: String, size: Vector2i, findings: Array) -> void:
	var frame: Control = window.get("_panel") if name == "spell_editor" else window.get("panel")
	var frame_rect := _rect(frame)
	var screen := Rect2(Vector2.ZERO, Vector2(size))
	if not screen.grow(1.0).encloses(frame_rect):
		findings.append("%s %s rám mimo obraz: %s" % [size, name, frame_rect])
	for node in window.find_children("*", "Control", true, false):
		var control := node as Control
		if not control.is_visible_in_tree() or _inside_scroll_or_canvas(control):
			continue
		if not (control is Label or control is Button or control is LineEdit or control is OptionButton):
			continue
		var control_rect := _rect(control)
		if not frame_rect.grow(2.0).encloses(control_rect):
			findings.append("%s %s %s text mimo rám: %s" % [size, name, control.get_path(), control_rect])
		if control is Button:
			var button := control as Button
			if not button.clip_text and button.text_overrun_behavior == TextServer.OVERRUN_NO_TRIMMING:
				var minimum := button.get_combined_minimum_size()
				if minimum.x > button.size.x + 0.1:
					findings.append("%s %s %s tlačítko užší než minimum (%.1f < %.1f)" % [size, name, button.get_path(), button.size.x, minimum.x])
		if size.x >= NARROW and control.get_theme_font_size("font_size") < 22:
			findings.append("%s %s %s písmo pod 22 px (%d)" % [size, name, control.get_path(), control.get_theme_font_size("font_size")])


func _readable(on: bool) -> void:
	Settings.readable_font = on
	UiTheme.refresh_appearance()
	Settings.appearance_changed.emit()


func _canvases() -> Array:
	var canvases: Array = []
	for monitor: Array in MONITORS:
		var size := Vector2(monitor[0], monitor[1])
		var canvas := Vector2i(size / Settings.interface_factor(size, monitor[2]))
		if canvas not in canvases:
			canvases.append(canvas)
	return canvases


## [jazyk, čitelné písmo]. Čitelné písmo je širší, zkouší se na menších obrazovkách, kde rozhoduje místo.
func test_all_windows_fit_and_keep_text_readable(setup: Array = use_parameters([["cs", false], ["en", false], ["cs", true], ["en", true]])) -> void:
	var before := Loc.language
	var language: String = setup[0]
	Loc.set_language(language)
	_readable(setup[1])
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 720)
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child_autofree(viewport)
	var game := preload("res://scenes/main/village.tscn").instantiate()
	viewport.add_child(game)
	await wait_process_frames(3)
	var findings_by_window: Dictionary = {}
	for name in WINDOW_NAMES:
		findings_by_window[name] = []
	var original_paused := get_tree().paused
	for size: Vector2i in _canvases() + [Vector2i(1024, 768)]:
		if setup[1] and size.x > 1400:
			continue
		viewport.size = size
		await wait_process_frames(2)
		for name in WINDOW_NAMES:
			var window := _open_window(game, name)
			await wait_process_frames(2)
			_check_window(window, name, size, findings_by_window[name])
			window.close()
			get_tree().paused = original_paused
			await wait_process_frames(1)
	get_tree().paused = original_paused
	Loc.set_language(before)
	_readable(false)
	for name in WINDOW_NAMES:
		var findings: Array = findings_by_window[name]
		assert_eq(findings.size(), 0, "%s %s — nálezy:\n%s" % [language, name, "\n".join(findings.slice(0, 10))])
