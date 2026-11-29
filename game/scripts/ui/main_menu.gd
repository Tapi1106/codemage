extends Control
## Hlavní menu: nová hra, pokračovat (autosave), načíst slot, nastavení, konec.

var _settings: SettingsPanel


func _ready() -> void:
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color("#1a1420")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiTheme.book_style())
	Hud.place(panel, Control.PRESET_CENTER, Vector2(-560, -420), Vector2(1120, 840))
	add_child(panel)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 30)
	panel.add_child(row)
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(420, 0)
	col.add_theme_constant_override("separation", 12)
	row.add_child(col)
	var title := Label.new()
	title.text = "CodeMage"
	title.add_theme_font_size_override("font_size", 66)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	col.add_child(title)
	var sub := Label.new()
	sub.text = "Kouzla jsou funkce v C++" if Loc.language == "cs" else "Spells are C++ functions"
	sub.add_theme_color_override("font_color", UiTheme.DIM)
	col.add_child(sub)
	_button(col, "Nová hra" if Loc.language == "cs" else "New game", func():
		GameState.new_game()
		GameState.change_region("res://scenes/main/village.tscn"))
	var cont := _button(col, "Pokračovat" if Loc.language == "cs" else "Continue", func(): GameState.load_game(0))
	cont.disabled = not GameState.has_save(0)
	for slot in [1, 2, 3]:
		var b := _button(col, "%s %d" % [Loc.t("ui.load"), slot], func(): GameState.load_game(slot))
		b.disabled = not GameState.has_save(slot)
	_button(col, Loc.t("ui.settings"), func(): _settings.visible = not _settings.visible)
	_button(col, Loc.t("ui.quit"), func(): get_tree().quit())
	_settings = SettingsPanel.new()
	_settings.visible = false
	_settings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_settings)
	Audio.play_music("village")


func _button(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(cb)
	parent.add_child(b)
	return b
