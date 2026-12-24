class_name PauseMenu
extends GameWindow
## Pauza (Esc): vlevo nabídka, vpravo otevřený oddíl – uložení a načtení (SaveBrowser), nastavení, ovládání.

signal guide_requested

const NAV_WIDTH := 360.0

var pages: MenuPages
var saves_browser: SaveBrowser
var settings_panel: SettingsPanel
var _keyboard: KeyboardSettings
var _side: StyleBoxFlat      ## linka mezi nabídkou a oddílem


func _init() -> void:
	super(Loc.t("ui.paused"), "wood", Vector2(1400, 820))
	add_to_group("pause_menu")
	var cs := Loc.language == "cs"
	_side = StyleBoxFlat.new()
	_side.bg_color = Color.TRANSPARENT
	_side.border_color = Color(UiTheme.ACCENT, 0.25)
	pages = MenuPages.new(NAV_WIDTH, _side)
	body.add_child(pages)
	pages.add_action("resume", Loc.t("ui.resume"), close, "resume")
	saves_browser = SaveBrowser.new(true)
	saves_browser.loaded.connect(close)
	pages.add_page("saves", "Uložit / načíst hru" if cs else "Save / load game", saves_browser, "save")
	settings_panel = SettingsPanel.new()
	pages.add_page("settings", Loc.t("ui.settings"), settings_panel, "settings", true)
	_keyboard = KeyboardSettings.new()
	_keyboard.close_requested.connect(func(): pages.open(_home()))
	pages.add_page("keys", Loc.t("ui.keyboard"), _keyboard, "keys")
	pages.add_action("guide", "Příručka" if cs else "Guidebook", func():
		close()
		guide_requested.emit(), "guide")
	pages.add_action("quit", "Uložit a odejít do menu" if cs else "Save and quit to menu", _save_and_quit, "quit")
	pages.page_changed.connect(func(id: String):
		if id == "saves":
			saves_browser.reset_view()
			saves_browser.focus_selected.call_deferred())


func _fit_window() -> void:
	var view := get_viewport_rect().size
	pages.compact = view.x < 1100.0 or view.aspect() < 1.25
	_side.border_width_left = 0 if pages.compact else 2
	_side.content_margin_left = 0.0 if pages.compact else 24.0
	fit_control(panel, view, Vector2(600 if pages.compact else 1200, 640), Vector2(720 if pages.compact else win_size.x, win_size.y))
	if visible and pages.current.is_empty():
		pages.open(_home())


## Oddíl po otevření pauzy: uložené hry, na úzké obrazovce nejdřív samotná nabídka.
func _home() -> String:
	return "" if pages.compact else "saves"


func _on_open() -> void:
	pages.open(_home())
	if pages.compact:
		(pages.nav.get_node("resume") as Button).grab_focus.call_deferred()


## Odchod do hlavního menu nejdřív uloží hru, takže se nic neztratí. Když uložení selže, zeptá se.
func _save_and_quit() -> void:
	if GameState.save_game(GameState.current_autosave_slot()):
		_quit()
		return
	pages.open("saves")
	var cs := Loc.language == "cs"
	saves_browser.confirm("QuitDialog", "Odejít bez uložení" if cs else "Quit without saving",
		"Hru se nepodařilo uložit. Postup od posledního uložení se ztratí." if cs
		else "The game could not be saved. Progress since the last save will be lost.",
		"Odejít" if cs else "Quit", _quit)


func _quit() -> void:
	close()
	get_tree().change_scene_to_file("res://scenes/main/main_menu.tscn")


func _input(event: InputEvent) -> void:
	if visible and pages.is_open("saves") and (event.is_action_pressed("pause") \
			or (event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE)) and saves_browser.handle_escape():
		get_viewport().set_input_as_handled()
		return
	super(event)
