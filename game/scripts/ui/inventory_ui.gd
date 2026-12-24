class_name InventoryUI
extends GameWindow
## Výstroj kolem postavy, mřížka brašny a samostatný pohled pro programování.

signal editing_changed

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const TILE_SIZE := 92
const SLOT_SIZE := 88
const GRID_GAP := 10
const GRID_PAD := 6            ## místo kolem mřížky, aby rámeček výběru neuřízl posuvník
const CARD_WIDTH := 350.0
const SIDE_BY_SIDE := 640.0    ## od této šířky stojí karta vpravo od mřížky, jinak pod ní

var _items: GridContainer
var _scroll: ScrollContainer
var _bag: VBoxContainer
var _editor_view: VBoxContainer
var _info: Label
var _wallet: Label
var _split: BoxContainer
var _empty_hint: Label
var _card: PanelContainer
var _card_hint: Label
var _card_content: VBoxContainer
var _card_icon: TextureRect
var _card_name: Label
var _card_kind: Label
var _card_scroll: ScrollContainer
var _card_compare: Label
var _card_stats: GridContainer
var _card_notes: Label
var _equip_btn: Button
var _edit_btn: Button
var _hovered: ItemData
var _slots := {}
var _item_tiles := {}
var code_panel: CodePanel
var selected: ItemData
var _drafts := {}               ## předmět → rozepsaný kód

static var _silhouettes := {}


func _init(as_page := false) -> void:
	super(Loc.t("ui.inventory"), "wood", Vector2(1570, 900), as_page)
	var cs := Loc.language == "cs"
	_bag = VBoxContainer.new()
	_bag.add_theme_constant_override("separation", 12)
	_bag.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_bag)
	_wallet = label("")
	_bag.add_child(_wallet)
	_split = BoxContainer.new()
	_split.add_theme_constant_override("separation", 12)
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_bag.add_child(_split)
	var tray := PanelContainer.new()
	tray.add_theme_stylebox_override("panel", UiTheme.section_style())
	tray.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tray.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_child(tray)
	var column := VBoxContainer.new()
	tray.add_child(column)
	_empty_hint = label("Batoh je prázdný. Výbava padá z truhel a strážců a prodávají ji kupci." if cs
		else "Your bag is empty. Gear drops from chests and guardians, and merchants sell it.")
	_empty_hint.add_theme_color_override("font_color", UiTheme.DIM)
	column.add_child(_empty_hint)
	_scroll = ScrollContainer.new()
	# NEVER_SHOW: šířka mřížky se nesmí propsat do nejmenší šířky, jinak by se po zúžení okna sloupce nesrovnaly
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll.follow_focus = true
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(_scroll)
	var pad := MarginContainer.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for side in ["left", "top", "right", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, GRID_PAD)
	_scroll.add_child(pad)
	_items = GridContainer.new()
	_items.add_theme_constant_override("h_separation", GRID_GAP)
	_items.add_theme_constant_override("v_separation", GRID_GAP)
	pad.add_child(_items)
	_scroll.resized.connect(_fit_grid)
	_build_card()
	_split.resized.connect(_arrange)

	_editor_view = VBoxContainer.new()
	_editor_view.hide()
	_editor_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_editor_view)
	var header := VBoxContainer.new()
	_editor_view.add_child(header)
	var back := Button.new()
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	back.text = "Zpět k výbavě (Esc)" if Loc.language == "cs" else "Back to gear (Esc)"
	back.pressed.connect(_back_to_bag)
	header.add_child(back)
	_info = label("")
	header.add_child(_info)
	code_panel = CodePanel.new()
	code_panel.check_elements = true
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_editor_view.add_child(code_panel)
	var buttons := HFlowContainer.new()
	_editor_view.add_child(buttons)
	var save := Button.new()
	save.text = Loc.t("ui.save")
	UiTheme.make_primary(save)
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


func _build_card() -> void:
	var cs := Loc.language == "cs"
	_card = PanelContainer.new()
	_card.name = "ItemCard"
	_card.add_theme_stylebox_override("panel", UiTheme.section_style())
	_split.add_child(_card)
	var frame := VBoxContainer.new()
	_card.add_child(frame)
	_card_hint = label("Vyber předmět v batohu nebo na postavě." if cs else "Select an item in the bag or on your character.")
	_card_hint.add_theme_color_override("font_color", UiTheme.DIM)
	frame.add_child(_card_hint)
	_card_content = VBoxContainer.new()
	_card_content.add_theme_constant_override("separation", 12)
	_card_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	frame.add_child(_card_content)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_card_content.add_child(head)
	_card_icon = TextureRect.new()
	_card_icon.custom_minimum_size = Vector2(72, 72)
	_card_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_card_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_card_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	head.add_child(_card_icon)
	var title := VBoxContainer.new()
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_child(title)
	_card_name = label("")
	title.add_child(_card_name)
	_card_kind = label("")
	_card_kind.add_theme_color_override("font_color", UiTheme.DIM)
	title.add_child(_card_kind)
	_card_scroll = ScrollContainer.new()
	_card_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_card_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_card_content.add_child(_card_scroll)
	var facts := VBoxContainer.new()
	facts.add_theme_constant_override("separation", 6)
	facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_card_scroll.add_child(facts)
	_card_compare = label("")
	_card_compare.add_theme_color_override("font_color", UiTheme.DIM)
	facts.add_child(_card_compare)
	_card_stats = make_stat_grid()
	facts.add_child(_card_stats)
	_card_notes = label("")
	_card_notes.add_theme_color_override("font_color", UiTheme.DIM)
	facts.add_child(_card_notes)
	var actions := HFlowContainer.new()
	actions.add_theme_constant_override("h_separation", 12)
	actions.add_theme_constant_override("v_separation", 6)
	_card_content.add_child(actions)
	_equip_btn = Button.new()
	UiTheme.make_primary(_equip_btn)
	_equip_btn.pressed.connect(_toggle_equip)
	actions.add_child(_equip_btn)
	_edit_btn = Button.new()
	_edit_btn.text = "Kódovat (F2)" if cs else "Edit code (F2)"
	_edit_btn.pressed.connect(func(): _open_code(selected))
	actions.add_child(_edit_btn)


static func make_stat_grid() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 6)
	return grid


## Vlastnosti předmětu jako [název, hodnota, přípona]. `bonus` je bonus soupravy k příkazům.
static func item_stats(item: ItemData, bonus := 0) -> Array:
	var cs := Loc.language == "cs"
	if item.slot == "wand":
		var info := item.info()
		return [["Příkazy" if cs else "Statements", int(info.wand_statements), ""],
			["Sloty kouzel" if cs else "Spell slots", int(info.wand_slots), ""],
			["Síla střely max." if cs else "Max shot power", int(info.wand_power), ""]]
	var rows := [["Příkazy" if cs else "Statements", item.max_statements() - Equipment.set_bonus(item) + bonus, ""],
		["Kroky" if cs else "Steps", item.max_steps(), ""]]
	if item.slot in ["armor", "helmet"]:
		rows.append(["Ochrana max." if cs else "Max damage cut", int(item.reduction_cap() * 100), " %"])
	return rows


## Řádky vlastností; s nasazeným předmětem `old` přidá rozdíl (zeleně lepší, červeně horší).
static func fill_stats(grid: GridContainer, item: ItemData, old: ItemData = null, bonus := 0) -> void:
	for child in grid.get_children():
		child.free()
	var before := item_stats(old, Equipment.set_bonus(old)) if old else []
	var rows := item_stats(item, bonus)
	for i in rows.size():
		var cells := [[rows[i][0], UiTheme.DIM], ["%d%s" % [rows[i][1], rows[i][2]], UiTheme.TEXT], ["", UiTheme.DIM]]
		if i < before.size():
			var diff: int = rows[i][1] - before[i][1]
			cells[2] = ["=" if diff == 0 else "%+d%s" % [diff, rows[i][2]],
				UiTheme.DIM if diff == 0 else (UiTheme.OK if diff > 0 else UiTheme.ERROR)]
		for c in cells.size():
			var text := Label.new()
			text.text = cells[c][0]
			text.add_theme_color_override("font_color", cells[c][1])
			if c == 0:
				text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			grid.add_child(text)


## Kus, který by při nasazení skončil v batohu (stejná volba prstenu jako Equipment.equip).
static func replaced_by(item: ItemData) -> ItemData:
	if item.slot == "ring":
		return null if Equipment.equipped.ring1 == null else Equipment.equipped.ring2
	return Equipment.equipped[item.slot]


static func _bonus_after_equip(item: ItemData, old: ItemData) -> int:
	if item.origin_region <= 0 or item.slot == "wand":
		return 0
	for other: ItemData in Equipment.equipped.values():
		if other != null and other != old and other != item and other.origin_region == item.origin_region:
			return 2
	return 0


func _arrange() -> void:
	var beside := _split.size.x >= SIDE_BY_SIDE
	_split.vertical = not beside
	_card.custom_minimum_size = Vector2(CARD_WIDTH if beside else 0.0, 0.0 if beside else 270.0)


func add_slots(column: Container, slots: Array) -> void:
	for slot: String in slots:
		var cell := VBoxContainer.new()
		cell.add_theme_constant_override("separation", 0)
		column.add_child(cell)
		var button := _tile(SLOT_SIZE)
		button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		cell.add_child(button)
		var caption := label(_slot_title(slot))
		caption.autowrap_mode = TextServer.AUTOWRAP_OFF
		caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caption.add_theme_color_override("font_color", UiTheme.DIM)
		cell.add_child(caption)
		_slots[slot] = button
		button.pressed.connect(func(): select(Equipment.equipped[slot]))
		button.mouse_entered.connect(func(): _hover(Equipment.equipped[slot]))
		button.mouse_exited.connect(func(): _hover(null))


func _on_open() -> void:
	_keep_draft()
	if is_editing() and _drafts.has(selected):
		refresh()
		select(selected)
		code_panel.editor.grab_focus()
		return
	_back_to_bag()
	refresh()
	var first: ItemData = Equipment.equipped.armor
	select(first if first else (GameState.inventory[0] if not GameState.inventory.is_empty() else null))


func is_editing() -> bool:
	return _editor_view.visible


func _fit_grid() -> void:
	var width := _scroll.size.x - _scroll.get_v_scroll_bar().get_combined_minimum_size().x - GRID_PAD * 2
	_items.columns = maxi(1, floori((width + GRID_GAP) / (TILE_SIZE + GRID_GAP)))


func _tile(side := TILE_SIZE) -> Button:
	var button := Button.new()
	button.custom_minimum_size = Vector2(side, side)
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.expand_icon = true
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	# výrazný rámeček vybraného předmětu kolem okraje vzácnosti
	var mark := Panel.new()
	mark.name = "Selected"
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var ring := UiTheme.panel_style(Color.TRANSPARENT, UiTheme.TEXT, 3)
	ring.draw_center = false
	ring.set_expand_margin_all(5)
	mark.add_theme_stylebox_override("panel", ring)
	mark.hide()
	button.add_child(mark)
	return button


## Jednobarevný obrys ikony pro prázdný slot.
static func _silhouette(slot: String) -> Texture2D:
	if not _silhouettes.has(slot):
		var icon := GearAppearance.icon(slot, 1) as AtlasTexture
		var image := icon.atlas.get_image().get_region(Rect2i(icon.region))
		image.convert(Image.FORMAT_RGBA8)
		for y in image.get_height():
			for x in image.get_width():
				if image.get_pixel(x, y).a > 0.0:
					image.set_pixel(x, y, Color(UiTheme.BORDER, 0.55))
		_silhouettes[slot] = ImageTexture.create_from_image(image)
	return _silhouettes[slot]


func _item_icon(item: ItemData) -> Texture2D:
	return GearAppearance.icon(item.slot, GameState.tiers.order.find(item.tier) + 1, item.style_index)


func _decorate(button: Button, item: ItemData, slot := "") -> void:
	button.icon = _item_icon(item) if item else (_silhouette(slot) if not slot.is_empty() else null)
	var edge := item.color() if item else UiTheme.BORDER.darkened(0.3)
	var background := UiTheme.FIELD.lerp(edge, 0.14) if item else UiTheme.FIELD
	button.disabled = item == null
	button.tooltip_text = _describe(item, true) if item else _slot_title(slot)
	if item:
		_item_tiles[item] = button
	button.add_theme_constant_override("icon_max_width", 68)
	button.add_theme_color_override("icon_disabled_color", Color.WHITE)
	for state in ["normal", "pressed", "hover_pressed"]:
		button.add_theme_stylebox_override(state, UiTheme.panel_style(background, edge, 3))
	button.add_theme_stylebox_override("hover", UiTheme.panel_style(background.lightened(0.12), edge.lightened(0.35), 3))
	button.add_theme_stylebox_override("disabled", UiTheme.panel_style(background, edge, 2))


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
		empty.modulate.a = 0.45   # D-193: prázdná místa jen naznačená, ať okno nepůsobí jako mrtvá mřížka
		empty.focus_mode = Control.FOCUS_NONE
		_items.add_child(empty)
	var count := GameState.inventory.size()
	if Loc.language == "cs":
		_wallet.text = "Ruda: %d ks   ·   Zlato: %d zl.   ·   V batohu: %d %s" % [GameState.materials, GameState.gold,
			count, "věc" if count == 1 else ("věci" if count in [2, 3, 4] else "věcí")]
	else:
		_wallet.text = "Ore: %d   ·   Gold: %d   ·   In bag: %d %s" % [GameState.materials, GameState.gold,
			count, "item" if count == 1 else "items"]
	_empty_hint.visible = count == 0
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
	for child in _items.get_children():
		child.get_node("Selected").hide()
	for slot: String in _slots:
		_slots[slot].get_node("Selected").hide()
	if selected and _item_tiles.has(selected):
		_item_tiles[selected].get_node("Selected").show()
	_card_hint.visible = selected == null
	_card_content.visible = selected != null
	if selected == null:
		return
	var cs := Loc.language == "cs"
	var worn := is_equipped(selected)
	_card_icon.texture = _item_icon(selected)
	_card_name.text = selected.display_name
	_card_name.add_theme_color_override("font_color", selected.color())
	var kind := _slot_title(selected.slot) if selected.slot != "ring" else ("Prsten" if cs else "Ring")
	_card_kind.text = "%s · %s" % [kind, Loc.pick(GameState.tier_info(selected.tier), "name")]
	var old: ItemData = null if worn else replaced_by(selected)
	if worn:
		_card_compare.text = "Právě nasazeno" if cs else "Currently equipped"
	elif old:
		_card_compare.text = ("Proti nasazenému: %s" if cs else "Compared with equipped: %s") % old.display_name
	else:
		_card_compare.text = "V tomhle slotu nic nemáš." if cs else "You have nothing in this slot."
	fill_stats(_card_stats, selected, old, Equipment.set_bonus(selected) if worn else _bonus_after_equip(selected, old))
	_card_notes.text = item_notes(selected)
	_card_notes.visible = not _card_notes.text.is_empty()
	_card_scroll.scroll_vertical = 0
	_equip_btn.text = Loc.t("ui.unequip") if worn else Loc.t("ui.equip")
	_edit_btn.visible = selected.slot != "wand"


## Zvláštnosti pod vlastnostmi: schopnost hůlky, relikvie, původ a souprava.
func item_notes(item: ItemData) -> String:
	var cs := Loc.language == "cs"
	var notes: Array[String] = []
	var special := item.relic_hint() if not item.relic.is_empty() else (item.wand_trait() if item.slot == "wand" else "")
	if not special.is_empty():
		notes.append(special)
	if item.origin_region > 0 and item.origin_region <= Knowledge.region_order.size():
		var origin: String = ("Původ: " if cs else "Origin: ") + Tutorial.txt(Knowledge.region_names[Knowledge.region_order[item.origin_region - 1]])
		if Equipment.set_bonus(item) > 0:
			origin += " · Souprava: +2 příkazy" if cs else " · Set: +2 statements"
		notes.append(origin)
	if item.slot == "wand":
		notes.append("Kouzla se upravují v grimoáru." if cs else "Edit spells in the grimoire.")
	return "\n".join(notes)


## Rozepsaný a neuložený kód předmětu přežije přepnutí na jiný předmět nebo oddíl (třeba do Příručky).
func _keep_draft() -> void:
	if selected == null or selected.slot == "wand" or not is_editing():
		return
	if code_panel.get_code() == _saved_code(selected):
		_drafts.erase(selected)
	else:
		_drafts[selected] = code_panel.get_code()


func _saved_code(item: ItemData) -> String:
	if item.code != "":
		return item.code
	return item.signature() + ("\n    pass\n" if GameState.coding_language == "python" else " {\n    \n}\n")


func select(item: ItemData) -> void:
	_keep_draft()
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
	code_panel.set_code(_drafts.get(item, _saved_code(item)))
	if _drafts.has(item):
		_info.text += "\n" + ("Rozepsaný kód, ještě není uložený." if Loc.language == "cs" else "Unsaved draft.")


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
	_keep_draft()
	_editor_view.hide()
	_bag.show()
	editing_changed.emit()
	_edit_btn.grab_focus()


func _input(event: InputEvent) -> void:
	if is_visible_in_tree() and event is InputEventKey and event.pressed and not event.echo and not GameWindow.covered(page_host if page_host else self):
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
		_info.text = ("Nelze uložit: %d příkazů, předmět unese %d." if Loc.language == "cs"
			else "Cannot save: %d statements, the item holds %d.") % [result.statements, selected.max_statements()]
		return false
	selected.code = code_panel.get_code()
	_drafts.erase(selected)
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
