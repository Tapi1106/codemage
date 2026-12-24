class_name SaveBrowser
extends VBoxContainer
## Seznam uložených her pro hlavní menu (jen načítání) i pauzu (ukládání a načítání):
## řádky s náhledem od nejnovějšího, pod nimi podrobnosti a akce pro vybrané uložení.

signal loaded    ## hra se začala načítat
signal changed   ## uložení přibylo, zmizelo nebo se přejmenovalo

const ROW_HEIGHT := 62
const VISIBLE_ROWS := 6
const FILTER_FROM := 6   ## přepínač druhů se ukáže až u delšího seznamu

var selected_slot := GameState.NO_SAVE
var in_game := false
var _entries: Array = []   ## uložení odpovídající filtru, v pořadí řádků
var _filter := "all"
var _filters: HBoxContainer
var _new_button: Button
var _editor: HBoxContainer
var _name_field: LineEdit
var _scroll: ScrollContainer
var _list: VBoxContainer
var _empty: VBoxContainer
var _detail: PanelContainer
var _status: Label
static var _pictures: Dictionary = {}   ## cesta → [čas souboru, textura]


func _init(p_in_game := false) -> void:
	in_game = p_in_game
	add_theme_constant_override("separation", 8)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	add_child(head)
	var title := _label(_tr("Uložit / načíst hru", "Save / load game") if in_game
		else _tr("Uložené hry", "Saved games"), 33, UiTheme.ACCENT)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.clip_text = true
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	head.add_child(title)
	if in_game:
		_new_button = _button(head, _tr("+ Nové uložení", "+ New save"), open_new_save)
		_new_button.name = "NewSave"
		_build_name_editor()
	_filters = HBoxContainer.new()
	_filters.name = "Filters"
	add_child(_filters)
	var group := ButtonGroup.new()
	for option in [["all", "Vše", "All"], ["manual", "Ruční", "Manual"], ["auto", "Automatická", "Auto"]]:
		var b := _button(_filters, _tr(option[1], option[2]), _set_filter.bind(option[0]))
		b.name = "Filter_" + option[0]
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = option[0] == _filter
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll = ScrollContainer.new()
	_scroll.name = "List"
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.custom_minimum_size.y = VISIBLE_ROWS * (ROW_HEIGHT + 4) - 4
	add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 4)
	_scroll.add_child(_list)
	_empty = VBoxContainer.new()
	_empty.name = "Empty"
	_empty.alignment = BoxContainer.ALIGNMENT_CENTER
	_empty.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_empty.custom_minimum_size.y = _scroll.custom_minimum_size.y
	add_child(_empty)
	var art := _picture({}, Vector2(192, 108))
	art.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_empty.add_child(art)
	for line in [[_tr("Zatím žádná uložená hra", "No saved games yet"), 33, UiTheme.TEXT],
			[_tr("Uložit můžeš tlačítkem „+ Nové uložení“ nebo klávesou rychlého uložení.",
				"Use “+ New save” or the quick save key.") if in_game
			else _tr("Hra se ukládá sama cestou a ručně z pauzy (Esc).",
				"The game saves itself as you play, or manually from the pause menu (Esc)."), 22, UiTheme.DIM]]:
		var l := _label(line[0], line[1], line[2])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_empty.add_child(l)
	_detail = PanelContainer.new()
	_detail.name = "Detail"
	_detail.add_theme_stylebox_override("panel", UiTheme.section_style())
	add_child(_detail)
	_status = _label("", 22, UiTheme.ACCENT)
	_status.name = "Status"
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.hide()
	add_child(_status)


func _ready() -> void:
	resized.connect(_fit_rows)
	refresh()


## Znovu načte uložení z disku; výběr zůstane, pokud uložení pořád existuje.
func refresh(select_slot := selected_slot) -> void:
	var all := GameState.saves()
	var automatic := all.filter(func(e): return e.kind in ["auto", "old"]).size()
	_filters.visible = all.size() >= FILTER_FROM and automatic > 0 and automatic < all.size()
	if not _filters.visible:
		_filter = "all"
		(_filters.get_node("Filter_all") as Button).set_pressed_no_signal(true)
	_entries = all.filter(func(e): return _filter == "all" or (e.kind in ["auto", "old"]) == (_filter == "auto"))
	for row in _list.get_children():
		_list.remove_child(row)
		row.queue_free()
	for entry in _entries:
		_list.add_child(_row(entry))
	for i in _list.get_child_count():
		var row: Control = _list.get_child(i)
		if row.is_inside_tree():
			row.focus_neighbor_top = row.get_path_to(_list.get_child(maxi(i - 1, 0)))
			row.focus_neighbor_bottom = row.get_path_to(_list.get_child(mini(i + 1, _list.get_child_count() - 1)))
	_scroll.visible = not _entries.is_empty()
	_empty.visible = _entries.is_empty()
	var found := _entries.any(func(e): return e.slot == select_slot)
	select(select_slot if found else (_entries[0].slot if not _entries.is_empty() else GameState.NO_SAVE))
	_fit_rows()


## V úzkém okně řádek odehraný čas neukáže (je v podrobnostech), ať zbude místo na region a jazyk.
func _fit_rows() -> void:
	for row in _list.get_children():
		(row.find_child("Played", true, false) as Label).visible = size.x >= 640.0


## Při otevření okna: zavře rozdělané dialogy a vybere nejnovější uložení.
func reset_view() -> void:
	for child in get_children():
		if child is AcceptDialog:
			remove_child(child)
			child.queue_free()
	_close_name_editor(false)
	_show_status("")
	selected_slot = GameState.NO_SAVE
	refresh()
	_scroll.scroll_vertical = 0


func select(slot: int) -> void:
	selected_slot = slot
	for row in _list.get_children():
		(row as Button).set_pressed_no_signal(row.name == "Save%d" % slot)
	_build_detail()


func focus_selected() -> void:
	var row := _list.get_node_or_null("Save%d" % selected_slot) as Control
	if row and row.is_visible_in_tree():
		row.grab_focus()


## Escape zavře nejdřív dialog nebo zadávání názvu; false = není co zavírat.
func handle_escape() -> bool:
	for child in get_children():
		if child is AcceptDialog and child.visible:
			child.canceled.emit()
			return true
	if _editor and _editor.visible:
		_close_name_editor()
		return true
	return false


# ---------------------------------------------------------------- akce

func open_new_save() -> void:
	_new_button.hide()
	_editor.show()
	_show_status("")
	var name_hint := LearningProgress.region_name(GameState.region)
	_name_field.text = name_hint.left(GameState.SAVE_NAME_LENGTH)
	_name_field.grab_focus()
	_name_field.select_all()


func save_new() -> void:
	if not _editor.visible:
		return
	var slot := GameState.next_slot()
	if not GameState.save_game(slot, _name_field.text):
		_show_status(_tr("Hru se nepodařilo uložit.", "Could not save the game."))
		return
	_close_name_editor(false)
	_filter = "all"
	(_filters.get_node("Filter_all") as Button).set_pressed_no_signal(true)
	refresh(slot)
	_scroll.scroll_vertical = 0
	focus_selected()
	_show_status(Loc.t("ui.saved"))
	changed.emit()


func request_load() -> void:
	var entry := _selected()
	if entry.is_empty() or entry.damaged:
		return
	if not in_game:
		_load(entry.slot)
		return
	_confirm("LoadSaveDialog", _tr("Načíst hru", "Load game"),
		_tr("Načíst „%s“? Neuložený postup bude ztracen.", "Load “%s”? Unsaved progress will be lost.") % title_of(entry),
		Loc.t("ui.load"), _load.bind(entry.slot))


func request_overwrite() -> void:
	var entry := _selected()
	if not in_game or entry.is_empty() or entry.kind != "manual" or entry.damaged:
		return
	_confirm("OverwriteSaveDialog", _tr("Přepsat uložení", "Overwrite save"),
		_tr("Přepsat „%s“ současnou hrou?", "Overwrite “%s” with the current game?") % title_of(entry),
		_tr("Přepsat", "Overwrite"), func():
			if GameState.save_game(entry.slot, entry.save_name):
				refresh(entry.slot)
				_show_status(Loc.t("ui.saved"))
				changed.emit()
			else:
				_show_status(_tr("Hru se nepodařilo uložit.", "Could not save the game.")))


func request_rename() -> void:
	var entry := _selected()
	if entry.is_empty() or entry.damaged:
		return
	var field := LineEdit.new()
	field.name = "SaveName"
	field.max_length = GameState.SAVE_NAME_LENGTH
	field.placeholder_text = Loc.t("ui.save_name")
	field.text = entry.save_name
	var dialog := _confirm("RenameSaveDialog", _tr("Přejmenovat uložení", "Rename save"), "", Loc.t("ui.save"), func():
		if GameState.rename_save(entry.slot, field.text):
			refresh(entry.slot)
			changed.emit()
		else:
			_show_status(_tr("Uložení se nepodařilo přejmenovat.", "Could not rename the save.")), field)
	field.text_submitted.connect(func(_value: String): dialog.get_ok_button().pressed.emit())
	field.grab_focus()
	field.select_all()


func request_delete() -> void:
	var entry := _selected()
	if entry.is_empty():
		return
	_confirm("DeleteSaveDialog", _tr("Smazat uložení", "Delete save"),
		_tr("Opravdu smazat „%s“? Tuto akci nelze vrátit.", "Delete “%s”? This cannot be undone.") % title_of(entry),
		_tr("Smazat", "Delete"), func():
			var index := _entries.find(entry)
			if not GameState.delete_save(entry.slot):
				_show_status(_tr("Uložení se nepodařilo smazat.", "Could not delete the save."))
				return
			var next := GameState.NO_SAVE
			if _entries.size() > 1:
				next = _entries[index + 1 if index + 1 < _entries.size() else index - 1].slot
			refresh(next)
			changed.emit())


func _load(slot: int) -> void:
	if GameState.load_game(slot):
		loaded.emit()
		return
	refresh(slot)
	_show_status(_tr("Uložení se nepodařilo načíst.", "Could not load the game."))


func _set_filter(id: String) -> void:
	_filter = id
	refresh()


func _selected() -> Dictionary:
	for entry in _entries:
		if entry.slot == selected_slot:
			return entry
	return {}


func _confirm(dialog_name: String, caption: String, text: String, ok: String, action: Callable,
		content: Control = null) -> ConfirmationDialog:
	var dialog := ConfirmationDialog.new()
	dialog.name = dialog_name
	dialog.theme = UiTheme.get_theme()
	dialog.title = caption
	dialog.ok_button_text = ok
	dialog.cancel_button_text = _tr("Zrušit", "Cancel")
	_style_dialog(dialog)
	if content:
		content.custom_minimum_size.x = 460
		dialog.add_child(content)
	else:
		dialog.dialog_text = text
		dialog.dialog_autowrap = true
		dialog.get_label().custom_minimum_size.x = 460
	var close := func():
		remove_child(dialog)
		dialog.queue_free()
		focus_selected.call_deferred()
	dialog.confirmed.connect(func():
		close.call()
		action.call())
	dialog.canceled.connect(close)
	add_child(dialog)
	dialog.popup_centered(Vector2i(500, 0))
	dialog.get_cancel_button().grab_focus()
	return dialog


## Rám dialogu v barvách hry místo šedého okna enginu.
static func _style_dialog(dialog: AcceptDialog) -> void:
	var frame := UiTheme.panel_style(Color("#3b2a22"), UiTheme.ACCENT, 2)
	frame.expand_margin_left = 4
	frame.expand_margin_right = 4
	frame.expand_margin_bottom = 4
	frame.expand_margin_top = 40
	dialog.add_theme_stylebox_override("embedded_border", frame)
	dialog.add_theme_stylebox_override("embedded_unfocused_border", frame)
	dialog.add_theme_color_override("title_color", UiTheme.ACCENT)
	dialog.add_theme_font_size_override("title_font_size", 22)
	dialog.add_theme_constant_override("title_height", 36)
	var page := UiTheme.panel_style(Color("#1a1420"), Color("#57412f"), 2)
	page.set_content_margin_all(14)
	dialog.add_theme_stylebox_override("panel", page)


func _show_status(text: String) -> void:
	_status.text = text
	_status.visible = not text.is_empty()


# ---------------------------------------------------------------- vzhled

func _build_name_editor() -> void:
	_editor = HBoxContainer.new()
	_editor.name = "NameEditor"
	_editor.hide()
	add_child(_editor)
	_name_field = LineEdit.new()
	_name_field.name = "NewName"
	_name_field.placeholder_text = Loc.t("ui.save_name")
	_name_field.max_length = GameState.SAVE_NAME_LENGTH
	_name_field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_field.text_submitted.connect(func(_text): save_new())
	_editor.add_child(_name_field)
	_button(_editor, Loc.t("ui.save"), save_new).name = "Confirm"
	_button(_editor, Loc.t("ui.save_cancel"), _close_name_editor)


func _close_name_editor(restore_focus := true) -> void:
	if _editor == null or not _editor.visible:
		return
	_editor.hide()
	_new_button.show()
	if restore_focus:
		_new_button.grab_focus()


func _row(entry: Dictionary) -> Button:
	var row := Button.new()
	row.name = "Save%d" % entry.slot
	row.toggle_mode = true
	row.custom_minimum_size.y = ROW_HEIGHT
	row.tooltip_text = title_of(entry)
	for state in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		var box := StyleBoxFlat.new()
		box.anti_aliasing = false
		box.bg_color = Color(0.04, 0.03, 0.06, 0.45)
		box.border_color = Color("#3b2e3a")
		box.set_border_width_all(2)
		if state == "hover":
			box.bg_color = Color(UiTheme.ACCENT, 0.12)
		elif state in ["pressed", "hover_pressed"]:
			box.bg_color = Color(UiTheme.ACCENT, 0.24)
			box.border_color = UiTheme.ACCENT
		elif state == "focus":
			box.bg_color = Color.TRANSPARENT
			box.border_color = UiTheme.TEXT
		row.add_theme_stylebox_override(state, box)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 4
	h.offset_right = -10
	h.offset_top = 4
	h.offset_bottom = -4
	row.add_child(h)
	h.add_child(_picture(entry, Vector2(96, 54)))
	var text := VBoxContainer.new()
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	text.add_theme_constant_override("separation", 2)
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(text)
	var first := HBoxContainer.new()
	text.add_child(first)
	if entry.kind != "manual":
		first.add_child(_badge(_tr("Rychlé", "Quick") if entry.kind == "quick" else "Auto"))
	var caption := _line(title_of(entry), UiTheme.TEXT)
	caption.name = "Title"
	first.add_child(caption)
	var when := _label(format_when(entry), 22, UiTheme.ACCENT)
	when.name = "When"
	first.add_child(when)
	var second := HBoxContainer.new()
	text.add_child(second)
	var sub := _line(summary_of(entry), UiTheme.ERROR if entry.damaged else UiTheme.DIM)
	sub.name = "Summary"
	second.add_child(sub)
	var played := _label(format_played(entry.play_time), 22, UiTheme.DIM)
	played.name = "Played"
	second.add_child(played)
	_ignore_mouse(h)
	row.pressed.connect(func():
		select(entry.slot)
		row.grab_focus())
	row.focus_entered.connect(func():
		if selected_slot != entry.slot:
			select(entry.slot))
	row.gui_input.connect(_row_input.bind(row, entry.slot))
	return row


func _row_input(event: InputEvent, row: Button, slot: int) -> void:
	var enter: bool = event is InputEventKey and event.pressed and not event.echo \
		and event.keycode in [KEY_ENTER, KEY_KP_ENTER]
	var double: bool = event is InputEventMouseButton and event.pressed and event.double_click \
		and event.button_index == MOUSE_BUTTON_LEFT
	var erase: bool = event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_DELETE
	if not (enter or double or erase):
		return
	row.accept_event()
	select(slot)
	if erase:
		request_delete()
	else:
		request_load()


func _build_detail() -> void:
	for child in _detail.get_children():
		_detail.remove_child(child)
		child.queue_free()
	var entry := _selected()
	_detail.visible = not entry.is_empty()
	if entry.is_empty():
		return
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	_detail.add_child(h)
	var preview := _picture(entry, Vector2(208, 117))
	preview.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(preview)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 3)
	h.add_child(info)
	var caption := _line(title_of(entry), UiTheme.ACCENT)
	caption.name = "Title"
	info.add_child(caption)
	var summary := _line(summary_of(entry), UiTheme.ERROR if entry.damaged else UiTheme.TEXT)
	summary.name = "Summary"
	info.add_child(summary)
	var played := format_played(entry.play_time)
	var when := format_when(entry)
	if not played.is_empty():
		when += _tr(" · hráno ", " · played ") + played
	var date := _line(when, UiTheme.DIM)
	date.name = "When"
	info.add_child(date)
	var actions := HFlowContainer.new()
	actions.name = "Actions"
	info.add_child(actions)
	var load_button := _button(actions, Loc.t("ui.load"), request_load)
	load_button.name = "Load"
	load_button.disabled = entry.damaged
	if in_game and entry.kind == "manual" and not entry.damaged:
		_button(actions, _tr("Přepsat", "Overwrite"), request_overwrite).name = "Overwrite"
	var rename := _button(actions, _tr("Přejmenovat", "Rename"), request_rename)
	rename.name = "Rename"
	rename.disabled = entry.damaged
	_button(actions, _tr("Smazat", "Delete"), request_delete).name = "Delete"


## Náhled uložení; bez obrázku nakreslená krajinka v barvě regionu.
func _picture(entry: Dictionary, size_px: Vector2) -> Control:
	var texture := _load_picture(str(entry.get("thumbnail", "")))
	var box: Control
	if texture:
		var rect := TextureRect.new()
		rect.texture = texture
		rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		box = rect
	else:
		var damaged: bool = entry.get("damaged", false)
		var hue := fposmod(0.58 + 0.13 * int(entry.get("region", 0)), 1.0)
		box = Control.new()
		box.draw.connect(func():
			var s := box.size
			var sky := Color("#3a1c1c") if damaged else Color.from_hsv(hue, 0.45, 0.3)
			box.draw_rect(Rect2(Vector2.ZERO, s), sky)
			box.draw_circle(Vector2(s.x * 0.76, s.y * 0.28), s.y * 0.13, Color(UiTheme.TEXT, 0.55))
			box.draw_colored_polygon(PackedVector2Array([Vector2(0, s.y), Vector2(s.x * 0.34, s.y * 0.34),
				Vector2(s.x * 0.68, s.y)]), sky.darkened(0.35))
			box.draw_colored_polygon(PackedVector2Array([Vector2(s.x * 0.3, s.y), Vector2(s.x * 0.68, s.y * 0.54),
				Vector2(s.x, s.y)]), sky.darkened(0.55))
			if damaged:
				box.draw_line(Vector2(s.x * 0.36, s.y * 0.22), Vector2(s.x * 0.64, s.y * 0.78), UiTheme.ERROR, 4.0)
				box.draw_line(Vector2(s.x * 0.64, s.y * 0.22), Vector2(s.x * 0.36, s.y * 0.78), UiTheme.ERROR, 4.0))
	box.name = "Picture"
	box.custom_minimum_size = size_px
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box


static func _load_picture(path: String) -> Texture2D:
	if path.is_empty():
		return null
	var stamp := FileAccess.get_modified_time(path)
	var cached: Array = _pictures.get(path, [])
	if cached.size() == 2 and cached[0] == stamp:
		return cached[1]
	var bytes := FileAccess.get_file_as_bytes(path)
	var image := Image.new()
	if bytes.is_empty() or image.load_jpg_from_buffer(bytes) != OK:
		return null
	var texture := ImageTexture.create_from_image(image)
	_pictures[path] = [stamp, texture]
	return texture


static func title_of(entry: Dictionary) -> String:
	if not str(entry.save_name).is_empty():
		return entry.save_name
	var cs := Loc.language == "cs"
	match entry.kind:
		"auto": return "Automatické uložení" if cs else "Autosave"
		"old": return "Starší automatické uložení" if cs else "Older autosave"
		"quick": return "Rychlé uložení" if cs else "Quick save"
	return ("Uložení %d" if cs else "Save %d") % entry.slot


static func summary_of(entry: Dictionary) -> String:
	var cs := Loc.language == "cs"
	if entry.damaged:
		return "Poškozené uložení – nejde načíst" if cs else "Damaged save – cannot be loaded"
	var parts: Array = []
	if int(entry.region) > 0:
		parts.append(LearningProgress.region_name(int(entry.region)))
	parts.append(("úroveň %d" if cs else "level %d") % int(entry.level))
	parts.append(GameState.coding_language_label(entry.coding_language))
	return " · ".join(parts)


## „dnes 14:32“, „včera 9:05“, jinak celé datum.
static func format_when(entry: Dictionary) -> String:
	var cs := Loc.language == "cs"
	if str(entry.date).is_empty():
		return "datum neznámé" if cs else "unknown date"
	var time := str(entry.time).trim_prefix("0")
	var today := Time.get_date_string_from_system()
	if entry.day == today:
		return ("dnes " if cs else "today ") + time
	var yesterday := Time.get_date_string_from_unix_time(Time.get_unix_time_from_datetime_string(today) - 86400)
	if entry.day == yesterday:
		return ("včera " if cs else "yesterday ") + time
	return "%s %s" % [entry.date, time]


static func format_played(seconds: int) -> String:
	if seconds <= 0:
		return ""
	var minutes := seconds / 60
	if minutes < 1:
		return "< 1 min"
	return "%d h %02d min" % [minutes / 60, minutes % 60] if minutes >= 60 else "%d min" % minutes


static func _tr(cs: String, en: String) -> String:
	return cs if Loc.language == "cs" else en


static func _label(text: String, size_px: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size_px)
	l.add_theme_color_override("font_color", color)
	return l


## Jednořádkový text, který se při nedostatku místa zkrátí třemi tečkami.
static func _line(text: String, color: Color) -> Label:
	var l := _label(text, 22, color)
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func _badge(text: String) -> Label:
	var badge := _label(text, 22, UiTheme.INK)
	badge.name = "Badge"
	badge.add_theme_constant_override("outline_size", 0)
	var box := StyleBoxFlat.new()
	box.bg_color = UiTheme.ACCENT
	box.content_margin_left = 6
	box.content_margin_right = 6
	box.anti_aliasing = false
	badge.add_theme_stylebox_override("normal", box)
	return badge


static func _ignore_mouse(control: Control) -> void:
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in control.get_children():
		_ignore_mouse(child)


static func _button(parent: Control, text: String, callback: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(callback)
	parent.add_child(b)
	return b
