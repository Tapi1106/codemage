class_name GearShop
extends GameWindow

const VENDORS := ["merchant", "trader"]
const CATALOG := [
	["wand", 32], ["armor", 25], ["helmet", 18], ["gloves", 16],
	["boots", 16], ["amulet", 22], ["ring", 18],
]

var _wallet: Label
var _status: Label
var _stock: VBoxContainer
var _vendor := ""


func _init() -> void:
	super("Obchod s výstrojí" if Loc.language == "cs" else "Gear shop", "book", Vector2(940, 640))
	_wallet = label("")
	body.add_child(_wallet)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	body.add_child(scroll)
	_stock = VBoxContainer.new()
	_stock.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_stock)
	_status = label("")
	body.add_child(_status)


func _ready() -> void:
	super()
	resized.connect(_fit_window)
	_fit_window()


func _fit_window() -> void:
	var usable := (get_viewport_rect().size - Vector2(30, 30)).max(Vector2.ONE)
	var factor := clampf(minf(usable.x / 680.0, usable.y / 460.0), 0.4, 1.65)
	var target := (usable / factor).min(win_size)
	panel.scale = Vector2.ONE * factor
	panel.pivot_offset = target / 2.0
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func open_for(vendor: String) -> void:
	if vendor not in VENDORS:
		return
	_vendor = vendor
	open()


func _on_open() -> void:
	_status.text = ""
	for child in _stock.get_children():
		child.free()
	for i in CATALOG.size():
		var entry: Array = CATALOG[i]
		var item_info: Dictionary = ItemData.templates().slots[entry[0]]
		var btn := Button.new()
		btn.text = "%s (%s)  ·  %s %d %s" % [
			Loc.pick(item_info, "name"), Loc.pick(GameState.tier_info(_tier()), "name"),
			"Koupit za" if Loc.language == "cs" else "Buy for", _price(i),
			"zl." if Loc.language == "cs" else "gold"]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.pressed.connect(buy.bind(i))
		_stock.add_child(btn)
	_refresh_wallet()
	_stock.get_child(0).grab_focus()


func _tier() -> String:
	return "uncommon" if _vendor == "merchant" else "rare"


func _price(index: int) -> int:
	return int(CATALOG[index][1]) * (1 if _vendor == "merchant" else 3)


func _refresh_wallet() -> void:
	_wallet.text = ("Máš %d zl." if Loc.language == "cs" else "You have %d gold") % GameState.gold


func buy(index: int) -> bool:
	if not visible or index < 0 or index >= CATALOG.size():
		return false
	var cost := _price(index)
	if GameState.gold < cost:
		_status.text = "Na tenhle předmět nemáš dost zlata." if Loc.language == "cs" else "You need more gold for this item."
		return false
	var slot: String = CATALOG[index][0]
	var item := ItemData.create(slot, _tier(), true, 0)
	GameState.gold -= cost
	GameState.inventory.append(item)
	GameState.autosave()
	_refresh_wallet()
	_status.text = ("V inventáři máš %s." if Loc.language == "cs" else "Added to inventory: %s.") % item.display_name
	return true
