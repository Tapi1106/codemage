class_name InventoryUI
extends GameWindow
## Výstroj kolem postavy, mřížka brašny a samostatný pohled pro programování.

signal editing_changed

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const TILE_SIZE := 104
const GRID_GAP := 10

var _items: GridContainer
var _scroll: ScrollContainer
var _bag: VBoxContainer
var _editor_view: VBoxContainer
var _info: Label
var _wallet: Label
var _details: Label
var _equip_btn: Button
var _edit_btn: Button
var _hovered: ItemData
var _slots := {}
var _item_tiles := {}
var code_panel: CodePanel
var selected: ItemData


func _init(as_page := false) -> void:
	super(Loc.t("ui.inventory"), "wood", Vector2(1570, 900), as_page)
	_bag = VBoxContainer.new()
	_bag.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_bag)
	_wallet = label("", 21)
	_bag.add_child(_wallet)
	var tray := PanelContainer.new()
	tray.add_theme_stylebox_override("panel", UiTheme.panel_style(UiTheme.PANEL.darkened(0.23)))
	tray.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_bag.add_child(tray)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	tray.add_child(_scroll)
	_items = GridContainer.new()
	_items.add_theme_constant_override("h_separation", GRID_GAP)
	_items.add_theme_constant_override("v_separation", GRID_GAP)
	_scroll.add_child(_items)
	_scroll.resized.connect(_fit_grid)
	_details = label("", 22)
	_bag.add_child(_details)
	var actions := HFlowContainer.new()
	_bag.add_child(actions)
	_equip_btn = Button.new()
	_equip_btn.pressed.connect(_toggle_equip)
	actions.add_child(_equip_btn)
	_edit_btn = Button.new()
	_edit_btn.text = "Kódovat (F2)" if Loc.language == "cs" else "Edit code (F2)"
	_edit_btn.pressed.connect(func(): _open_code(selected))
	actions.add_child(_edit_btn)

	_editor_view = VBoxContainer.new()
	_editor_view.hide()
	_editor_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_editor_view)
	var header := HFlowContainer.new()
	_editor_view.add_child(header)
	var back := Button.new()
	back.text = "Zpět k výbavě (Esc)" if Loc.language == "cs" else "Back to gear (Esc)"
	back.pressed.connect(_back_to_bag)
	header.add_child(back)
	_info = label("")
	_editor_view.add_child(_info)
	code_panel = CodePanel.new()
	code_panel.check_elements = true
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_editor_view.add_child(code_panel)
	var buttons := HFlowContainer.new()
	_editor_view.add_child(buttons)
	var save := Button.new()
	save.text = Loc.t("ui.save")
	save.pressed.connect(save_code)
	buttons.add_child(save)
	var tsave := Button.new()
	tsave.text = Loc.t("ui.template_save")
	tsave.pressed.connect(func(): if selected: GameState.templates[selected.slot] = code_panel.get_code())
	buttons.add_child(tsave)
	var tload := Button.new()
	tload.text = Loc.t("ui.template_load")
	tload.pressed.connect(func(): if selected and GameState.templates.has(selected.slot): code_panel.set_code(GameState.templates[selected.slot]))
	buttons.add_child(tload)


func _ready() -> void:
	super()
	code_panel.editor.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY


func add_slots(column: VBoxContainer, slots: Array) -> void:
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	for slot: String in slots:
		var caption := label(_slot_title(slot), 19)
		caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		column.add_child(caption)
		var button := _tile()
		column.add_child(button)
		_slots[slot] = button
		button.pressed.connect(func(): select(Equipment.equipped[slot]))
		button.mouse_entered.connect(func(): _hover(Equipment.equipped[slot]))
		button.mouse_exited.connect(func(): _hover(null))


func _on_open() -> void:
	_back_to_bag()
	refresh()
	var first: ItemData = Equipment.equipped.armor
	select(first if first else (GameState.inventory[0] if not GameState.inventory.is_empty() else null))


func is_editing() -> bool:
	return _editor_view.visible


func _fit_grid() -> void:
	_items.columns = maxi(1, floori((_scroll.size.x - _scroll.get_v_scroll_bar().get_combined_minimum_size().x + GRID_GAP) / (TILE_SIZE + GRID_GAP)))


func _tile() -> Button:
	var button := Button.new()
	button.custom_minimum_size = Vector2(TILE_SIZE, TILE_SIZE)
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.expand_icon = true
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return button


func _decorate(button: Button, item: ItemData, slot := "") -> void:
	var rank: int = GameState.tiers.order.find(item.tier) + 1 if item else 1
	var sprite_slot := slot if not slot.is_empty() else (item.slot if item else "")
	button.icon = GearAppearance.icon(sprite_slot, rank, item.style_index if item else 0) if not sprite_slot.is_empty() else null
	var edge := item.color() if item else UiTheme.BORDER.darkened(0.3)
	button.modulate = Color.WHITE if item else Color(0.72, 0.72, 0.78)
	button.disabled = item == null
	button.tooltip_text = _describe(item, true) if item else _slot_title(slot)
	if item:
		_item_tiles[item] = button
	button.add_theme_constant_override("icon_max_width", 68)
	button.add_theme_stylebox_override("normal", UiTheme.panel_style(UiTheme.PANEL.darkened(0.12), edge, 3))
	button.add_theme_stylebox_override("hover", UiTheme.panel_style(UiTheme.PANEL.lightened(0.12), UiTheme.ACCENT, 3))
	button.add_theme_stylebox_override("disabled", UiTheme.panel_style(UiTheme.PANEL.darkened(0.26), edge, 2))


func refresh() -> void:
	_hovered = null
	_item_tiles.clear()
	for slot: String in _slots:
		_decorate(_slots[slot], Equipment.equipped[slot], slot)
	for child in _items.get_children():
		child.free()
	for item: ItemData in GameState.inventory:
		var button := _tile()
		_decorate(button, item)
		button.pressed.connect(select.bind(item))
		button.mouse_entered.connect(_hover.bind(item))
		button.mouse_exited.connect(_hover.bind(null))
		_items.add_child(button)
	for i in maxi(0, 16 - GameState.inventory.size()):
		var empty := _tile()
		_decorate(empty, null)
		empty.modulate.a = 0.35   # D-193: prázdná místa jen naznačená, ať okno nepůsobí jako mrtvá mřížka
		empty.focus_mode = Control.FOCUS_NONE
		_items.add_child(empty)
	_wallet.text = ("%s %d   ·   %d zl.   ·   v batohu %d" if Loc.language == "cs" else "%s %d   ·   %d gold   ·   %d in bag") % [
		Loc.t("ui.materials"), GameState.materials, GameState.gold, GameState.inventory.size()]
	if GameState.inventory.is_empty():
		_wallet.text += ("   ·   batoh je prázdný – výbava padá z truhel a strážců" if Loc.language == "cs" else "   ·   the bag is empty – gear drops from chests and guardians")
	_refresh_selection()


func _slot_title(slot: String) -> String:
	if Loc.language != "cs":
		return {"ring1": "Ring 1", "ring2": "Ring 2"}.get(slot, slot.capitalize())
	return {"armor": "Róba", "helmet": "Přilba", "gloves": "Rukavice", "boots": "Boty",
		"amulet": "Amulet", "ring1": "Prsten 1", "ring2": "Prsten 2", "wand": "Hůlka"}.get(slot, slot)


func is_equipped(item: ItemData) -> bool:
	return item in Equipment.equipped.values()


func _describe(item: ItemData, shortcut := false) -> String:
	var cs := Loc.language == "cs"
	var origin := ""
	if item.origin_region > 0 and item.origin_region <= Knowledge.region_order.size():
		var key: String = Knowledge.region_order[item.origin_region - 1]
		origin = "\n" + Tutorial.txt(Knowledge.region_names[key])
		if Equipment.set_bonus(item) > 0:
			origin += " · Souprava: +2 příkazy" if cs else " · Set: +2 statements"
	if item.slot == "wand":
		var info := item.info()
		var format := "%s\nPříkazy %d · Sloty %d · Síla střely nejvýše %d" if cs else "%s\nStatements %d · Slots %d · Maximum shot power %d"
		var description := format % [item.display_name, int(info.wand_statements), int(info.wand_slots), int(info.wand_power)]
		var trait_text := item.relic_hint() if not item.relic.is_empty() else item.wand_trait()
		if not trait_text.is_empty():
			description += "\n" + trait_text
		if shortcut:
			description += "\nKouzla se upravují v grimoáru." if cs else "\nEdit spells in the grimoire."
		return description + origin
	var limits := "Příkazy %d · Kroky %d" if cs else "Statements %d · Steps %d"
	var text := item.display_name + "\n" + limits % [item.max_statements(), item.max_steps()]
	if item.slot in ["armor", "helmet"]:
		text += (" · Snížení poškození nejvýše %d %%" if cs else " · Maximum damage reduction %d %%") % int(item.reduction_cap() * 100)
	if shortcut:
		text += "\nF2 · Kódovat výstroj" if cs else "\nF2 · Edit gear code"
	return text + ("\n" + item.relic_hint() if not item.relic.is_empty() else "") + origin


func _hover(item: ItemData) -> void:
	_hovered = item


func _refresh_selection() -> void:
	for item: ItemData in _item_tiles:
		var tile: Button = _item_tiles[item]
		var background := UiTheme.PANEL.lightened(0.14) if item == selected else UiTheme.PANEL.darkened(0.12)
		var edge := UiTheme.ACCENT if item == selected else item.color()
		tile.add_theme_stylebox_override("normal", UiTheme.panel_style(background, edge, 3))
	_details.text = _describe(selected, true) if selected else ("Vyber předmět." if Loc.language == "cs" else "Select an item.")
	_equip_btn.disabled = selected == null
	_equip_btn.text = Loc.t("ui.unequip") if selected and is_equipped(selected) else Loc.t("ui.equip")
	_edit_btn.disabled = selected == null or selected.slot == "wand"


func select(item: ItemData) -> void:
	selected = item
	_refresh_selection()
	_info.text = ""
	if item == null or item.slot == "wand":
		return
	_info.text = _describe(item) + "\n" + item.signature()
	code_panel.python_mode = GameState.coding_language == "python"
	code_panel.flags = item.code_flags()
	code_panel.entry_function = item.entry()
	code_panel.statement_limit = item.max_statements()
	var empty := item.signature() + ("\n    pass\n" if code_panel.python_mode else " {\n    \n}\n")
	code_panel.set_code(item.code if item.code != "" else empty)


func _open_code(item: ItemData) -> void:
	if item == null or item.slot == "wand":
		return
	if selected != item:
		select(item)
	_bag.hide()
	_editor_view.show()
	editing_changed.emit()
	code_panel.editor.grab_focus()


func _back_to_bag() -> void:
	if not is_editing():
		return
	_editor_view.hide()
	_bag.show()
	editing_changed.emit()
	_edit_btn.grab_focus()


func _input(event: InputEvent) -> void:
	if is_visible_in_tree() and event is InputEventKey and event.pressed and not event.echo:
		if is_editing() and event.keycode == KEY_ESCAPE:
			_back_to_bag()
			get_viewport().set_input_as_handled()
			return
		if not is_editing() and event.keycode == KEY_F2:
			_open_code(_hovered if _hovered else selected)
			get_viewport().set_input_as_handled()
			return
	super(event)


func save_code() -> bool:
	if selected == null or selected.slot == "wand":
		return false
	var result := code_panel.compile_now()
	if result.get("over_limit", false):
		_info.text = "Nelze uložit: %d příkazů, předmět unese %d." % [result.statements, selected.max_statements()]
		return false
	selected.code = code_panel.get_code()
	selected.compile()
	_info.text = _describe(selected) + "\n" + selected.signature()
	GameState.autosave()
	refresh()
	return true


func _toggle_equip() -> void:
	if selected == null:
		return
	if is_equipped(selected):
		for slot in Equipment.equipped:
			if Equipment.equipped[slot] == selected:
				Equipment.unequip(slot)
				break
	else:
		Equipment.equip(selected)
	select(selected)
	refresh()
	GameState.autosave()
