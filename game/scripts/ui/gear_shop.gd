class_name GearShop
extends GameWindow

const VENDORS := ["merchant", "trader"]
const CATALOG := [
	["wand", 32], ["armor", 25], ["helmet", 18], ["gloves", 16],
	["boots", 16], ["amulet", 22], ["ring", 18],
]

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const WIDE := 900.0            ## od této šířky okna stojí karta vpravo od nabídky

var _wallet: Label
var _status: Label
var _stock: VBoxContainer
var _split: BoxContainer
var _card: PanelContainer
var _icon: TextureRect
var _name: Label
var _kind: Label
var _compare: Label
var _stats: GridContainer
var _buy_btn: Button
var _missing: Label
var _vendor := ""
var _chosen := 0


func _init() -> void:
	super("Obchod s výstrojí" if Loc.language == "cs" else "Gear shop", "book", Vector2(1100, 760))
	_wallet = label("")
	_wallet.add_theme_color_override("font_color", UiTheme.ACCENT)
	body.add_child(_wallet)
	_split = BoxContainer.new()
	_split.add_theme_constant_override("separation", 12)
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_split)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	_split.add_child(scroll)
	_stock = VBoxContainer.new()
	_stock.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_stock)

	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", UiTheme.section_style())
	_split.add_child(_card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	_card.add_child(column)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	column.add_child(head)
	_icon = TextureRect.new()
	_icon.custom_minimum_size = Vector2(72, 72)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	head.add_child(_icon)
	var title := VBoxContainer.new()
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_child(title)
	_name = label("")
	title.add_child(_name)
	_kind = label("")
	_kind.add_theme_color_override("font_color", UiTheme.DIM)
	title.add_child(_kind)
	var facts_scroll := ScrollContainer.new()
	facts_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	facts_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(facts_scroll)
	var facts := VBoxContainer.new()
	facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	facts_scroll.add_child(facts)
	_compare = label("")
	_compare.add_theme_color_override("font_color", UiTheme.DIM)
	facts.add_child(_compare)
	_stats = InventoryUI.make_stat_grid()
	facts.add_child(_stats)
	_missing = label("")
	_missing.add_theme_color_override("font_color", UiTheme.ERROR)
	column.add_child(_missing)
	_buy_btn = Button.new()
	_buy_btn.name = "Buy"
	UiTheme.make_primary(_buy_btn)
	_buy_btn.pressed.connect(func(): buy(_chosen))
	column.add_child(_buy_btn)
	_status = label("")
	body.add_child(_status)


func _ready() -> void:
	super()


func _fit_window() -> void:
	fit_panel(Vector2(700, 640))
	var wide := panel.pivot_offset.x * 2.0 >= WIDE
	_split.vertical = not wide
	_card.custom_minimum_size = Vector2(430.0 if wide else 0.0, 0.0 if wide else 310.0)


func open_for(vendor: String) -> void:
	if vendor not in VENDORS:
		return
	_vendor = vendor
	open()


func _on_open() -> void:
	_status.text = ""
	_status.hide()
	for child in _stock.get_children():
		child.free()
	for i in CATALOG.size():
		var entry: Array = CATALOG[i]
		var row := Button.new()
		UiTheme.make_menu_item(row)
		row.toggle_mode = true
		row.icon = GearAppearance.icon(str(entry[0]), GameState.tiers.order.find(_tier()) + 1)
		row.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		row.add_theme_constant_override("icon_max_width", 48)
		row.text = Loc.pick(ItemData.templates().slots[entry[0]], "name")
		row.pressed.connect(_choose.bind(i))
		row.focus_entered.connect(_choose.bind(i))
		var price := Label.new()
		price.name = "Price"
		price.text = "%d %s" % [_price(i), "zl." if Loc.language == "cs" else "gold"]
		price.mouse_filter = Control.MOUSE_FILTER_IGNORE
		price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		price.offset_right = -14
		price.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		row.add_child(price)
		_stock.add_child(row)
	_refresh_wallet()
	_choose(0)
	_stock.get_child(0).grab_focus()


func _tier() -> String:
	return "uncommon" if _vendor == "merchant" else "rare"


func _price(index: int) -> int:
	return int(CATALOG[index][1]) * (1 if _vendor == "merchant" else 3)


## Řádek nabídky předmět jen vybere; kupuje se tlačítkem na kartě.
func _choose(index: int) -> void:
	_chosen = index
	for i in _stock.get_child_count():
		(_stock.get_child(i) as Button).set_pressed_no_signal(i == index)
	_show_card()


func _show_card() -> void:
	var cs := Loc.language == "cs"
	var item := ItemData.create(str(CATALOG[_chosen][0]), _tier(), false)
	_icon.texture = (_stock.get_child(_chosen) as Button).icon
	_name.text = item.display_name
	_name.add_theme_color_override("font_color", item.color())
	_kind.text = "%s · %s" % [(_stock.get_child(_chosen) as Button).text, Loc.pick(GameState.tier_info(_tier()), "name")]
	var old := InventoryUI.replaced_by(item)
	if old:
		_compare.text = ("Proti nasazenému: %s" if cs else "Compared with equipped: %s") % old.display_name
	else:
		_compare.text = "V tomhle slotu nic nemáš." if cs else "You have nothing in this slot."
	InventoryUI.fill_stats(_stats, item, old)
	var cost := _price(_chosen)
	_buy_btn.text = ("Koupit za %d zl." if cs else "Buy for %d gold") % cost
	_buy_btn.disabled = GameState.gold < cost
	_missing.visible = _buy_btn.disabled
	_missing.text = ("Chybí ti %d zl. Zlato padá z nepřátel." if cs else "You are %d gold short. Enemies drop gold.") % (cost - GameState.gold)


func _refresh_wallet() -> void:
	_wallet.text = ("Máš %d zl." if Loc.language == "cs" else "You have %d gold") % GameState.gold
	for i in _stock.get_child_count():
		var price := _stock.get_child(i).get_node("Price") as Label
		price.add_theme_color_override("font_color", UiTheme.ERROR if GameState.gold < _price(i) else UiTheme.ACCENT)


func buy(index: int) -> bool:
	if not visible or index < 0 or index >= CATALOG.size():
		return false
	var cost := _price(index)
	_status.show()
	if GameState.gold < cost:
		_status.add_theme_color_override("font_color", UiTheme.ERROR)
		_status.text = "Na tenhle předmět nemáš dost zlata." if Loc.language == "cs" else "You need more gold for this item."
		return false
	var slot: String = CATALOG[index][0]
	var item := ItemData.create(slot, _tier(), true, 0)
	GameState.gold -= cost
	GameState.inventory.append(item)
	GameState.autosave()
	_refresh_wallet()
	_show_card()
	_status.add_theme_color_override("font_color", UiTheme.OK)
	_status.text = ("V inventáři máš %s." if Loc.language == "cs" else "Added to inventory: %s.") % item.display_name
	return true
