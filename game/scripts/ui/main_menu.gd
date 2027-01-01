extends Control
## Hlavní menu (D-266): nabídka vlevo přes obrázek světa, nahoře pokračování v poslední hře,
## vpravo otevřený oddíl (nová hra, uložené hry, nastavení, ovládání, o hře).

const NAV_WIDTH := 440.0

var pages: MenuPages
var saves_browser: SaveBrowser
var _continue_button: Button
var _menu_panel: MarginContainer
var _choice: VBoxContainer          ## nová hra: výběr jazyka a začátku
var _skip: VBoxContainer            ## nová hra: test „Už znám základy“
var _skip_answers: Array = []
var _new_game_language := "cpp"


func _ready() -> void:
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color("#1a1420")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	# Statický snímek kryje start přehrávače a slouží jako záloha.
	var art := TextureRect.new()
	art.name = "MenuArt"
	art.texture = load("res://assets/ui/menu_bg.jpg")
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(art)
	_add_flythrough()
	var shade := TextureRect.new()
	var grad := Gradient.new()
	grad.set_color(0, Color(0.05, 0.03, 0.07, 0.94))
	grad.set_color(1, Color(0.05, 0.03, 0.07, 0.0))
	grad.add_point(0.32, Color(0.05, 0.03, 0.07, 0.78))
	grad.add_point(0.62, Color(0.05, 0.03, 0.07, 0.18))
	var gtex := GradientTexture2D.new()
	gtex.gradient = grad
	gtex.width = 256
	gtex.height = 4
	shade.texture = gtex
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.stretch_mode = TextureRect.STRETCH_SCALE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_menu_panel = MarginContainer.new()
	_menu_panel.name = "MenuPanel"
	add_child(_menu_panel)
	_build_menu()
	resized.connect(_fit_panel)
	Loc.language_changed.connect(_on_language_changed)
	_first_item().grab_focus()
	Audio.play_music("village")
	Cinematics.files.changed.connect(_refresh_films)
	if Cinematics.files.should_ask():
		_offer_films.call_deferred()


func _build_menu() -> void:
	var cs := Loc.language == "cs"
	pages = MenuPages.new(NAV_WIDTH, UiTheme.frame_style(), true, UiTheme.TITLE_SIZE)
	pages.nav.alignment = BoxContainer.ALIGNMENT_CENTER
	_menu_panel.add_child(pages)
	var title := Label.new()
	title.text = "CodeMage"
	title.add_theme_font_size_override("font_size", 66)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	title.add_theme_constant_override("outline_size", 8)
	pages.nav.add_child(title)
	_continue_button = Button.new()
	_continue_button.name = "Continue"
	_continue_button.theme_type_variation = "Card"
	_continue_button.custom_minimum_size.y = 104
	_continue_button.pressed.connect(_continue_latest)
	pages.nav.add_child(_continue_button)
	pages.add_page("new", "Nová hra" if cs else "New game", _new_game_page(), "", true)
	saves_browser = SaveBrowser.new()
	saves_browser.changed.connect(_refresh_continue)
	pages.add_page("saves", "Načíst hru" if cs else "Load game", saves_browser)
	var films := Cinematics.gallery()
	if not films.is_empty() or Cinematics.files.available():
		pages.add_page("cinematics", "Filmy" if cs else "Cinematics", _cinematics_page(films), "", true)
	pages.add_page("settings", Loc.t("ui.settings"), SettingsPanel.new(), "", true)
	var keyboard := KeyboardSettings.new()
	keyboard.close_requested.connect(pages.close)
	pages.add_page("keys", Loc.t("ui.keyboard"), keyboard)
	pages.add_page("credits", Loc.t("ui.credits"), _credits_page(), "", true)
	pages.add_action("quit", Loc.t("ui.quit"), func(): get_tree().quit())
	pages.page_changed.connect(_on_page_changed)
	_refresh_continue()
	_fit_panel()


## Nový jazyk hned přeloží celé menu; otevřený oddíl zůstane otevřený.
func _on_language_changed(_language: String) -> void:
	var rebuild := func():
		var opened := pages.current
		_menu_panel.remove_child(pages)
		pages.queue_free()
		_build_menu()
		pages.open(opened)
	rebuild.call_deferred()


func _first_item() -> Button:
	return pages.nav.get_node("new") if _continue_button.disabled else _continue_button


func _add_flythrough() -> void:
	const VIDEO := "res://assets/ui/menu_flythrough.ogv"
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(VIDEO, "VideoStream"):
		return
	var video := VideoStreamPlayer.new()
	video.name = "RegionFlythrough"
	video.stream = load(VIDEO)
	video.expand = true
	video.loop = true
	video.mouse_filter = Control.MOUSE_FILTER_IGNORE
	video.modulate.a = 0.0
	add_child(video)
	var fit := func() -> void:
		var width := maxf(size.x, size.y * 16.0 / 9.0)
		video.size = Vector2(width, width * 9.0 / 16.0)
		video.position = (size - video.size) * 0.5
	resized.connect(fit)
	fit.call()
	video.play()
	create_tween().tween_property(video, "modulate:a", 1.0, 0.38).set_delay(0.15)


func _fit_panel() -> void:
	var view := get_viewport_rect().size
	pages.compact = view.x < 1100.0 or view.aspect() < 1.25
	var smallest := Vector2(600, maxf(640.0, pages.nav.get_combined_minimum_size().y))
	var largest := Vector2(720, 860)
	if not pages.compact:
		smallest.x = 1200.0
		largest.x = 1480.0
	GameWindow.fit_control(_menu_panel, view - Vector2(32, 0), smallest, largest)
	# bez otevřeného oddílu zůstane nabídka na stejném místě a zbytek patří obrázku
	if not pages.compact and pages.current.is_empty():
		_menu_panel.offset_right = _menu_panel.offset_left + NAV_WIDTH


func _on_page_changed(id: String) -> void:
	_fit_panel()
	if id == "saves":
		saves_browser.reset_view()
		saves_browser.focus_selected.call_deferred()
	elif id == "new":
		_show_choice()


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("ui_cancel") or pages.current.is_empty():
		return
	get_viewport().set_input_as_handled()
	if not (pages.is_open("saves") and saves_browser.handle_escape()):
		pages.close()


# ---------------------------------------------------------------- pokračovat

## Karta s náhledem nejnovějšího platného uložení libovolného druhu (ruční, rychlé i automatické).
func _refresh_continue() -> void:
	for child in _continue_button.get_children():
		_continue_button.remove_child(child)
		child.queue_free()
	var slot := GameState.latest_save_slot()
	_continue_button.disabled = slot == GameState.NO_SAVE
	_continue_button.visible = not _continue_button.disabled
	if _continue_button.disabled:
		return
	var entry: Dictionary = GameState.saves().filter(func(e): return e.slot == slot)[0]
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	row.add_theme_constant_override("separation", 14)
	_continue_button.add_child(row)
	row.add_child(SaveBrowser.picture(entry, Vector2(156, 88)))
	var text := VBoxContainer.new()
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", 0)
	row.add_child(text)
	var caption := SaveBrowser.line("Pokračovat" if Loc.language == "cs" else "Continue", UiTheme.ACCENT)
	caption.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	text.add_child(caption)
	text.add_child(SaveBrowser.line(SaveBrowser.region_of(entry), UiTheme.TEXT))
	text.add_child(SaveBrowser.line("%s · %s" % [SaveBrowser.level_of(entry), SaveBrowser.format_when(entry)], UiTheme.DIM))
	SaveBrowser.ignore_mouse(row)


func _continue_latest() -> void:
	var slot := GameState.latest_save_slot()
	if slot != GameState.NO_SAVE and GameState.load_game(slot):
		return
	_refresh_continue()
	pages.open("saves")


# ---------------------------------------------------------------- nová hra

func _new_game_page() -> Control:
	var cs := Loc.language == "cs"
	var page := VBoxContainer.new()
	_skip = null
	_choice = VBoxContainer.new()
	_choice.name = "Choice"
	_choice.add_theme_constant_override("separation", 12)
	page.add_child(_choice)
	_note(_choice, "V jakém jazyce budeš psát kouzla?" if cs else "Which language will you write spells in?", UiTheme.TEXT)
	var languages := GridContainer.new()
	languages.name = "Languages"
	languages.columns = 4
	languages.add_theme_constant_override("h_separation", 12)
	languages.add_theme_constant_override("v_separation", 12)
	_choice.add_child(languages)
	languages.resized.connect(func(): languages.columns = clampi(int((page.size.x + 12.0) / 217.0), 2, 4))
	var about := _note(_choice, "", UiTheme.TEXT)
	about.name = "LanguageAbout"
	about.custom_minimum_size.y = 56   # dva řádky, aby tlačítka pod popisem neposkakovala
	var story := _note(_choice, "")
	story.name = "LanguageStory"
	story.custom_minimum_size.y = 56
	var group := ButtonGroup.new()
	for id: String in CodeLanguage.playable():
		languages.add_child(_language_card(id, about, story, group))
	_choice.add_child(_gap())
	var start := UiTheme.make_primary(_button(_choice, "Začít od prologu" if cs else "Start with the prologue",
		func(): Tutorial.start_new_game(_new_game_language)))
	start.name = "StartPrologue"
	_note(_choice, "Mistryně Ada ti ukáže pohyb, boj i první kouzla. Trvá to asi půl hodiny." if cs
		else "Master Ada shows you movement, combat and your first spells. It takes about half an hour.")
	_choice.add_child(_gap())
	_button(_choice, "Už znám základy" if cs else "I know the basics", _show_skip_test).name = "KnowBasics"
	_note(_choice, "Tři krátké otázky. Když je zvládneš, začneš rovnou ve vesnici." if cs
		else "Three short questions. Answer them and you start right in the village.")
	if GameState.latest_save_slot() != GameState.NO_SAVE:
		_choice.add_child(_gap())
		_note(_choice, "Rozehrané hry zůstanou uložené, najdeš je v Načíst hru." if cs
			else "Your current games stay saved under Load game.")
	return page


func _language_card(id: String, about: Label, story: Label, group: ButtonGroup) -> Button:
	var language := CodeLanguage.of(id)
	var card := Button.new()
	card.name = "Language_" + id
	card.theme_type_variation = "Card"
	card.text = language.label
	card.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	card.toggle_mode = true
	card.button_group = group
	card.custom_minimum_size.y = 64
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.toggled.connect(func(on: bool):
		if on:
			_new_game_language = id
			about.text = Loc.pick(language.profile, "about")
			story.text = language.story())
	card.button_pressed = id == _new_game_language
	return card


func _show_choice() -> void:
	_choice.show()
	if _skip:
		_skip.queue_free()
		_skip = null


## „Už znám základy“ (DESIGN_ONBOARDING §3): 3 otázky; kdo projde, začne rovnou ve vesnici.
func _show_skip_test() -> void:
	_show_choice()
	_choice.hide()
	var cs := Loc.language == "cs"
	_skip = VBoxContainer.new()
	_skip.name = "SkipTest"
	_skip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_skip.add_theme_constant_override("separation", 8)
	_choice.get_parent().add_child(_skip)
	pages.scroll_of("new").scroll_vertical = 0
	var qs := Tutorial.skip_questions(_new_game_language)
	_skip_answers = []
	_skip_answers.resize(qs.size())
	_skip_answers.fill(-1)
	var feedback := VBoxContainer.new()
	feedback.add_theme_constant_override("separation", 12)
	feedback.hide()
	for i in qs.size():
		_note(_skip, "%d. %s" % [i + 1, Tutorial.txt(qs[i].q)], UiTheme.ACCENT)
		var group := ButtonGroup.new()
		for j in qs[i].options.size():
			var b := CheckBox.new()
			b.button_group = group
			b.text = Tutorial.txt(qs[i].options[j])
			b.toggled.connect(func(on):
				if on:
					_skip_answers[i] = j
					feedback.hide())
			_skip.add_child(b)
	var go := UiTheme.make_primary(_button(_skip, "Vyhodnotit" if cs else "Check", _submit_skip_test.bind(feedback)))
	go.name = "Evaluate"
	_button(_skip, "Zpět na výběr" if cs else "Back to the choice", _show_choice)
	_skip.add_child(feedback)
	_note(feedback, "Něco nesedí – nevadí! Prolog s mistryní Adou ti základy ukáže za půl hodiny." if cs
		else "Not quite – the prologue will teach you.", UiTheme.WARN)
	_button(feedback, "Začít od prologu" if cs else "Start with the prologue",
		func(): Tutorial.start_new_game(_new_game_language))


func _submit_skip_test(feedback: VBoxContainer) -> void:
	if Tutorial.check_skip_test(_skip_answers, _new_game_language):
		Tutorial.skip_prologue(true, _new_game_language)
		return
	feedback.show()
	pages.scroll_of("new").ensure_control_visible.call_deferred(feedback)


# ---------------------------------------------------------------- filmy

## Galerie filmových předělů v pořadí příběhu: viděné jde pustit znovu, neviděné jsou zamčené.
func _cinematics_page(entries: Array) -> Control:
	var cs := Loc.language == "cs"
	var page := VBoxContainer.new()
	page.name = "CinematicsGallery"
	page.add_theme_constant_override("separation", 10)
	if Cinematics.files.available():
		_add_film_download(page)
	_note(page, "Filmy, které jsi už viděl, si tu můžeš pustit znovu." if cs else "Watch the films you have already seen again.")
	var number := 0
	for entry: Dictionary in entries:
		number += 1
		var film := Button.new()
		film.name = "Film_" + str(entry.id)
		film.alignment = HORIZONTAL_ALIGNMENT_LEFT
		film.disabled = not entry.seen
		if entry.seen:
			film.text = "%d · %s" % [number, entry.title]
			film.pressed.connect(Cinematics.play.bind(str(entry.id)))
		else:
			film.text = "%d · %s" % [number, "Zamčeno – film tě teprve čeká" if cs else "Locked – this film is still ahead of you"]
		page.add_child(film)
	return page


## Stav stahování a volba kvality. Kvalita, která je na disku, se jen přepne.
func _add_film_download(page: Control) -> void:
	var cs := Loc.language == "cs"
	var files: FilmFiles = Cinematics.files
	var status := _note(page, _film_status(), UiTheme.TEXT)
	status.name = "FilmStatus"
	if files.downloading():
		var timer := Timer.new()
		timer.wait_time = 2.0
		timer.autostart = true
		timer.timeout.connect(func(): status.text = _film_status())
		page.add_child(timer)
	for quality: String in [FilmFiles.FULL, FilmFiles.SMALL]:
		if files.complete(quality) and Settings.film_quality == quality:
			continue
		var button := Button.new()
		button.name = "GetFilms_" + quality
		button.text = _film_choice(quality)
		if files.complete(quality):
			button.text = ("Přepnout: " if cs else "Switch to: ") + button.text
		button.disabled = files.current() == quality and Settings.film_quality == quality
		button.pressed.connect(files.download.bind(quality))
		page.add_child(button)


func _film_choice(quality: String) -> String:
	var size := String.num(Cinematics.files.bytes(quality) / 1e9, 1)
	if Loc.language == "cs":
		return ("Plná kvalita · %s GB" if quality == FilmFiles.FULL else "Úsporná, pro slabší počítače · %s GB") % size.replace(".", ",")
	return ("Full quality · %s GB" if quality == FilmFiles.FULL else "Smaller, for slower computers · %s GB") % size


func _film_status() -> String:
	var cs := Loc.language == "cs"
	var files: FilmFiles = Cinematics.files
	if files.downloading():
		var state := files.progress(files.current())
		return ("Stahuji filmy: %d z %d hotovo. Hrát můžeš dál." if cs else "Downloading films: %d of %d ready. You can keep playing.") % [state.ready, state.films]
	if files.error == FilmFiles.NO_SPACE:
		return "Na disku není dost místa. Uvolni ho, nebo zvol úspornou kvalitu." if cs else "Not enough disk space. Free some up or pick the smaller quality."
	if files.error != 0:
		return "Některé filmy se nepodařilo stáhnout. Zkus to znovu, hotové se už stahovat nebudou." if cs else "Some films could not be downloaded. Try again; finished ones will be kept."
	if Settings.film_quality != "" and files.complete(Settings.film_quality):
		return "Filmy jsou stažené." if cs else "Films are downloaded."
	return "Filmy se stahují zvlášť. Bez nich hra běží jako dřív." if cs else "Films are a separate download. The game runs without them."


func _refresh_films() -> void:
	var page := find_child("CinematicsGallery", true, false)
	if page == null:
		return
	var fresh := _cinematics_page(Cinematics.gallery())
	for child in page.get_children():
		page.remove_child(child)
		child.queue_free()
	for child in fresh.get_children():
		fresh.remove_child(child)
		page.add_child(child)
	fresh.free()


## Hráč po aktualizaci o filmech neví a stahování je velké, proto se hra jednou zeptá.
func _offer_films() -> void:
	var cs := Loc.language == "cs"
	var dialog := ConfirmationDialog.new()
	dialog.name = "OfferFilms"
	dialog.theme = UiTheme.get_theme()
	dialog.title = "Filmy" if cs else "Cinematics"
	dialog.dialog_text = ("Příběh teď doprovázejí filmy. Stahují se zvlášť a hrát můžeš i během stahování.\nPozději je najdeš v hlavním menu pod Filmy."
		if cs else "The story now comes with films. They are a separate download and you can play while it runs.\nYou can also get them later in the main menu under Cinematics.")
	dialog.ok_button_text = _film_choice(FilmFiles.FULL)
	dialog.cancel_button_text = "Teď ne" if cs else "Not now"
	dialog.add_button(_film_choice(FilmFiles.SMALL), false, FilmFiles.SMALL)
	dialog.confirmed.connect(Cinematics.files.download.bind(FilmFiles.FULL))
	dialog.custom_action.connect(func(quality: StringName):
		Cinematics.files.download(quality)
		dialog.hide())
	dialog.canceled.connect(func():
		Settings.films_asked = true
		Settings.save_settings())
	dialog.visibility_changed.connect(func():
		if not dialog.visible:
			dialog.queue_free())
	add_child(dialog)
	dialog.popup_centered()


# ---------------------------------------------------------------- drobnosti

func _credits_page() -> Control:
	var page := VBoxContainer.new()
	_note(page, Loc.t("ui.credits_text").replace("\\n", "\n"), UiTheme.TEXT)
	return page


func _note(parent: Control, text: String, color := UiTheme.DIM) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l


func _gap() -> Control:
	var gap := Control.new()
	gap.custom_minimum_size.y = 8
	return gap


func _button(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(cb)
	parent.add_child(b)
	return b
