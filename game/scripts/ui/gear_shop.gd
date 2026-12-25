class_name GearShop
extends GameWindow
## Obchod: vlevo nabídka, vpravo karta vybrané věci. Co kdo prodává a za kolik, určuje Market (D-273).

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")
const WIDE := 900.0            ## od této šířky okna stojí karta vpravo od nabídky

var _wallet: Label
var _deal: Label
var _modes: HBoxContainer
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
var _region := 1
var _selling := false
var _confirm := ""             ## předmět s vlastním kódem se prodá až na druhé potvrzení
var _chosen := 0


func _init() -> void:
	super("Obchod s výstrojí" if Loc.language == "cs" else "Gear shop", "book", Vector2(1100, 760))
	_wallet = label("")
	_wallet.add_theme_color_override("font_color", UiTheme.ACCENT)
	body.add_child(_wallet)
	_deal = label("")
	body.add_child(_deal)
	_modes = HBoxContainer.new()
	_modes.add_theme_constant_override("separation", 8)
	body.add_child(_modes)
	for selling in [false, true]:
		var mode := Button.new()
		mode.toggle_mode = true
		mode.text = ("Prodat" if selling else "Koupit") if Loc.language == "cs" else ("Sell" if selling else "Buy")
		mode.pressed.connect(show_mode.bind(selling))
		_modes.add_child(mode)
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
	_buy_btn.pressed.connect(func():
		if _selling:
			sell(_chosen)
		else:
			buy(_chosen))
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
	if not Market.is_vendor(vendor):
		return
	_vendor = vendor
	_region = GameState.region
	_selling = false
	var cs := Loc.language == "cs"
	title_label.text = Market.title(vendor) if Market.title(vendor) != "" else ("Obchod s výstrojí" if cs else "Gear shop")
	_deal.text = Market.deal(vendor)
	_deal.visible = _deal.text != ""
	_modes.visible = Market.buys_gear(vendor)
	open()


func offers() -> Array:
	return Market.offers(_vendor, _region)


## Co z batohu tu jde prodat.
func sellable() -> Array:
	return GameState.inventory.filter(func(item: ItemData) -> bool: return Market.pays(_vendor, item) > 0)


func _on_open() -> void:
	_status.text = ""
	_status.hide()
	_fill()
	if _stock.get_child_count() > 0:
		_stock.get_child(0).grab_focus()


func show_mode(selling: bool) -> void:
	_selling = selling
	_status.hide()
	_fill()


func _fill(select := 0) -> void:
	_confirm = ""
	for i in _modes.get_child_count():
		(_modes.get_child(i) as Button).set_pressed_no_signal((i == 1) == _selling)
	for child in _stock.get_children():
		child.free()
	if _selling:
		for item: ItemData in sellable():
			_add_row(GearAppearance.icon(item.slot, GameState.tiers.order.find(item.tier) + 1, item.style_index), item.display_name, item.color(),
				_gold(Market.pays(_vendor, item)))
	else:
		for offer: Dictionary in offers():
			_add_row(_offer_icon(offer), _offer_name(offer), GameState.tier_info(offer.tier).color if offer.has("tier") else UiTheme.TEXT, _price_text(offer))
	_refresh_wallet()
	_choose(clampi(select, 0, maxi(0, _stock.get_child_count() - 1)))


func _add_row(icon: Texture2D, caption: String, color: Color, price_text: String) -> void:
	var row := Button.new()
	UiTheme.make_menu_item(row)
	row.toggle_mode = true
	row.icon = icon
	row.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	row.add_theme_constant_override("icon_max_width", 48)
	row.text = caption
	row.add_theme_color_override("font_color", color)
	row.pressed.connect(_choose.bind(_stock.get_child_count()))
	row.focus_entered.connect(_choose.bind(_stock.get_child_count()))
	var price := Label.new()
	price.name = "Price"
	price.text = price_text
	price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	price.offset_right = -14
	price.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(price)
	_stock.add_child(row)


static func _gold(amount: int) -> String:
	return "%d %s" % [amount, "zl." if Loc.language == "cs" else "gold"]


func _price_text(offer: Dictionary) -> String:
	if int(offer.price) < 0:
		return "+" + _gold(-int(offer.price))
	return ("%d → " % int(offer.was) if offer.has("was") else "") + _gold(int(offer.price))


func _offer_icon(offer: Dictionary) -> Texture2D:
	if offer.has("slot"):
		return GearAppearance.icon(str(offer.slot), GameState.tiers.order.find(offer.tier) + 1, int(offer.style))
	return Market.goods_icon(offer.type)


func _offer_name(offer: Dictionary) -> String:
	var cs := Loc.language == "cs"
	if offer.type == "pair":
		return "Boty a rukavice" if cs else "Boots and gloves"
	if offer.has("slot"):
		var style := str(ItemData.STYLES[offer.style][0 if cs else 1])
		return (style + " " if style != "" else "") + "%s · %s" % [Loc.pick(ItemData.templates().slots[offer.slot], "name"), Loc.pick(GameState.tier_info(offer.tier), "name")]
	var count := int(offer.get("count", 1))
	var caption := Market.goods_name(offer.type) + (" ×%d" % absi(count) if absi(count) > 1 else "")
	return (("Prodat: %s" if cs else "Sell: %s") % caption) if count < 0 else caption


## Řádek nabídky věc jen vybere; kupuje i prodává se tlačítkem na kartě.
func _choose(index: int) -> void:
	if index != _chosen:
		_confirm = ""
	_chosen = index
	for i in _stock.get_child_count():
		(_stock.get_child(i) as Button).set_pressed_no_signal(i == index)
	_show_card()


func _show_card() -> void:
	var cs := Loc.language == "cs"
	var empty := _stock.get_child_count() == 0
	_card.visible = not empty
	if empty:
		_say("Nic z tvého batohu ode mě peníze nedostane." if cs else "There's nothing in your bag I would pay for.", UiTheme.DIM)
		return
	_icon.texture = (_stock.get_child(_chosen) as Button).icon
	_missing.hide()
	_buy_btn.disabled = false
	if _selling:
		var item: ItemData = sellable()[_chosen]
		_show_item(item, null)
		_compare.text = "V batohu. Nasazené věci se tu neprodávají." if cs else "From your bag. Equipped items aren't for sale here."
		_buy_btn.text = ("Opravdu prodat i s tvým kódem?" if cs else "Really sell it with your code?") if _confirm == item.id \
			else ("Prodat za %d zl." if cs else "Sell for %d gold") % Market.pays(_vendor, item)
		return
	var offer: Dictionary = offers()[_chosen]
	if offer.has("slot"):
		var item := ItemData.create(offer.slot, offer.tier, false, 0, offer.style)
		var old := InventoryUI.replaced_by(item)
		_show_item(item, old)
		if old:
			_compare.text = ("Proti nasazenému: %s" if cs else "Compared with equipped: %s") % old.display_name
		else:
			_compare.text = "V tomhle slotu nic nemáš." if cs else "You have nothing in this slot."
		if item.wand_trait() != "" and offer.slot == "wand":
			_compare.text = item.wand_trait() + "\n" + _compare.text
		if offer.type == "pair":
			_name.text = _offer_name(offer)
	else:
		_name.text = _offer_name(offer)
		_name.add_theme_color_override("font_color", UiTheme.ACCENT)
		_kind.text = _have(offer.type)
		_compare.text = Market.goods_text(offer.type)
		for child in _stats.get_children():
			child.free()
	var cost := int(offer.price)
	_buy_btn.text = (("Prodat za %d zl." if cs else "Sell for %d gold") % -cost) if cost < 0 else ("Koupit za %d zl." if cs else "Buy for %d gold") % cost
	var why := Market.refusal(offer)
	_buy_btn.disabled = why != ""
	_missing.visible = why != ""
	_missing.text = why


func _show_item(item: ItemData, old: ItemData) -> void:
	_name.text = item.display_name
	_name.add_theme_color_override("font_color", item.color())
	_kind.text = "%s · %s" % [Loc.pick(ItemData.templates().slots[item.slot], "name"), Loc.pick(GameState.tier_info(item.tier), "name")]
	InventoryUI.fill_stats(_stats, item, old)


## Kolik toho hráč už má u sebe.
func _have(type: String) -> String:
	var amount := -1
	match type:
		"health", "mana": amount = int(GameState.potions[type])
		"rune": amount = GameState.hint_runes
		"ore": amount = GameState.materials
	return "" if amount < 0 else ("Máš: %d" if Loc.language == "cs" else "You have: %d") % amount


func _refresh_wallet() -> void:
	_wallet.text = ("Máš %d zl." if Loc.language == "cs" else "You have %d gold") % GameState.gold
	if _selling:
		return
	var list := offers()
	for i in _stock.get_child_count():
		var price := _stock.get_child(i).get_node("Price") as Label
		price.add_theme_color_override("font_color", UiTheme.ERROR if GameState.gold < int(list[i].price) else UiTheme.DIM if Market.refusal(list[i]) != "" else UiTheme.ACCENT)


func _say(text: String, color: Color) -> void:
	_status.show()
	_status.add_theme_color_override("font_color", color)
	_status.text = text


func buy(index: int) -> bool:
	var list := offers() if visible and not _selling else []
	if index < 0 or index >= list.size():
		return false
	var cs := Loc.language == "cs"
	var offer: Dictionary = list[index]
	var why := Market.refusal(offer)
	if why != "":
		_say(why, UiTheme.ERROR)
		return false
	var got := _offer_name(offer)
	GameState.gold -= int(offer.price)
	var count := int(offer.get("count", 1))
	match offer.type:
		"gear", "pair":
			for slot: String in [offer.slot, "gloves"] if offer.type == "pair" else [offer.slot]:
				got = _give(slot, offer.tier, offer.style)
			if offer.type == "pair":
				got = _offer_name(offer)
			if _vendor == Market.PREFIX + "armorer":
				Market.remember("armorer_%d" % _region)
		"sack":
			got = _give(Market.STORY_STOCK.pick_random(), Market.sack_tier(_region, randf()), 0)
		"health", "mana":
			GameState.potions[offer.type] += count
			var drinker := get_tree().get_first_node_in_group("player") as Player
			if drinker:
				drinker.stats_changed.emit()
		"rune":
			GameState.hint_runes += count
		"ore":
			GameState.materials += count
		"wisdom":
			Skills.grant_scroll("wisdom")
		"rest":
			var player := get_tree().get_first_node_in_group("player") as Player
			if player:
				player.rest()
	if offer.has("key"):
		Market.remember(offer.key, offer.get("forever", false))
	Audio.play_sfx("coin")
	GameState.autosave()
	_fill(index)
	if offer.type == "rest":
		_say("Cítíš se jako znovuzrozený mág." if cs else "You feel like a brand new mage.", UiTheme.OK)
	elif count < 0:
		_say(("Prodáno. Máš %d zl." if cs else "Sold. You have %d gold.") % GameState.gold, UiTheme.OK)
	else:
		_say((("V inventáři máš %s." if cs else "Added to inventory: %s.") if offer.has("slot") or offer.type == "sack" else ("Koupeno: %s." if cs else "Bought: %s.")) % got, UiTheme.OK)
	return true


func _give(slot: String, tier: String, item_style: int) -> String:
	var item := ItemData.create(slot, tier, true, 0, item_style)
	GameState.inventory.append(item)
	return item.display_name


func sell(index: int) -> bool:
	var list := sellable() if visible and _selling else []
	if index < 0 or index >= list.size():
		return false
	var item: ItemData = list[index]
	var own_code := item.code.strip_edges() not in ["", item.sample_code().strip_edges(), item.empty_code().strip_edges()]
	if own_code and _confirm != item.id:
		_confirm = item.id
		_show_card()
		return false
	var amount := Market.pays(_vendor, item)
	GameState.inventory.erase(item)
	GameState.gold += amount
	Audio.play_sfx("coin")
	GameState.autosave()
	_fill(index)
	_say(("%s: prodáno za %d zl." if Loc.language == "cs" else "%s: sold for %d gold.") % [item.display_name, amount], UiTheme.OK)
	return true
