class_name InventoryUI
extends GameWindow
## Inventář a vybavení (I): seznam předmětů v barvách úrovní, sloty vybavení, editor kódu předmětu
## s limitem příkazů podle úrovně (přes limit nejde uložit), šablony kódu.

var _items: VBoxContainer
var _slots: VBoxContainer
var _info: Label
var code_panel: CodePanel
var selected: ItemData
var _equip_btn: Button


func _init(as_page := false) -> void:
	super(Loc.t("ui.inventory"), "wood", Vector2(1700, 940), as_page)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 14)
	body.add_child(split)
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(350, 0)
	split.add_child(left)
	left.add_child(label(Loc.t("ui.equipment")))
	_slots = VBoxContainer.new()
	left.add_child(_slots)
	left.add_child(label(Loc.t("ui.inventory")))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(scroll)
	_items = VBoxContainer.new()
	_items.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_items)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(right)
	_info = label("")
	right.add_child(_info)
	code_panel = CodePanel.new()
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(code_panel)
	var buttons := HFlowContainer.new()
	right.add_child(buttons)
	_equip_btn = Button.new()
	_equip_btn.text = Loc.t("ui.equip")
	_equip_btn.pressed.connect(_toggle_equip)
	buttons.add_child(_equip_btn)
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


func _on_open() -> void:
	refresh()
	var first = Equipment.equipped.armor
	select(first if first else (GameState.inventory[0] if not GameState.inventory.is_empty() else null))


func _item_button(it: ItemData, prefix := "") -> Button:
	var b := Button.new()
	b.text = prefix + it.display_name + ("  ✓" if it.compiled_ok else ("" if it.slot == "wand" else "  ×"))
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_color_override("font_color", it.color().lightened(0.35))
	b.pressed.connect(select.bind(it))
	return b


func refresh() -> void:
	for c in _slots.get_children():
		c.queue_free()
	for c in _items.get_children():
		c.queue_free()
	for s in Equipment.EQUIP_SLOTS:
		var it: ItemData = Equipment.equipped[s]
		if it:
			_slots.add_child(_item_button(it, "[%s] " % _slot_title(s)))
		else:
			var l := label("[%s] %s" % [_slot_title(s), Loc.t("ui.empty")], 20)
			l.add_theme_color_override("font_color", UiTheme.DIM)
			_slots.add_child(l)
	for it in GameState.inventory:
		_items.add_child(_item_button(it))
	_items.add_child(label("%s: %d" % [Loc.t("ui.materials"), GameState.materials], 20))


func _slot_title(slot: String) -> String:
	if Loc.language != "cs":
		return slot.capitalize()
	return {"armor": "Brnění", "helmet": "Přilba", "gloves": "Rukavice", "boots": "Boty",
		"amulet": "Amulet", "ring1": "Prsten 1", "ring2": "Prsten 2", "wand": "Hůlka"}.get(slot, slot)


func is_equipped(it: ItemData) -> bool:
	return it in Equipment.equipped.values()


func select(it: ItemData) -> void:
	selected = it
	if it == null:
		_info.text = ""
		code_panel.set_code("")
		return
	_equip_btn.text = Loc.t("ui.unequip") if is_equipped(it) else Loc.t("ui.equip")
	var origin := ""
	if it.origin_region > 0 and it.origin_region <= Knowledge.region_order.size():
		var key: String = Knowledge.region_order[it.origin_region - 1]
		origin = "\n" + Tutorial.txt(Knowledge.region_names[key])
		if Equipment.set_bonus(it) > 0:
			origin += " · Souprava: +2 příkazy" if Loc.language == "cs" else " · Set: +2 statements"
	if it.slot == "wand":
		_info.text = "%s – hůlka: max. %d příkazů, %d sloty, síla střely nejvýše %d" % [it.display_name, int(it.info().wand_statements), int(it.info().wand_slots), int(it.info().wand_power)] + origin
		code_panel.set_code("// Hůlka nemá vlastní kód – určuje limity kouzel v grimoáru.")
		return
	_info.text = "%s\n%s · max. %d příkazů · %d kroků · strop snížení %d %%" % [it.display_name, it.signature(),
		it.max_statements(), it.max_steps(), int(it.reduction_cap() * 100)] + origin
	code_panel.flags = GameState.feature_flags()
	code_panel.entry_function = it.entry()
	code_panel.statement_limit = it.max_statements()
	code_panel.set_code(it.code if it.code != "" else it.signature() + " {\n    \n}\n")


## Uloží kód předmětu. Přes limit příkazů se uložit nedá (počítá se z AST – víc příkazů na řádek nepomůže).
func save_code() -> bool:
	if selected == null or selected.slot == "wand":
		return false
	var r := code_panel.compile_now()
	if r.get("over_limit", false):
		_info.text = "Nelze uložit: %d příkazů, předmět unese %d." % [r.statements, selected.max_statements()]
		return false
	selected.code = code_panel.get_code()
	selected.compile()
	refresh()
	return true


func _toggle_equip() -> void:
	if selected == null:
		return
	if is_equipped(selected):
		for s in Equipment.equipped:
			if Equipment.equipped[s] == selected:
				Equipment.unequip(s)
	else:
		Equipment.equip(selected)
	select(selected)
	refresh()
	GameState.autosave()
