class_name SmithyUI
extends QuestEditor
## Kovárna: vylepšení předmětu o úroveň za rudu + splnění programátorské výzvy (ověřeno testy).

const CHALLENGE := {
	"entry": "onHit", "phase": 1,
	"template": "Damage onHit(Damage incoming, Mage& me) {\n    // sniž poškození o 25 %\n    return incoming;\n}\n",
	"tests": [
		{"args": [{"_type": "Damage", "amount": 100}, 1], "expect": {"amount": 75}},
		{"args": [{"_type": "Damage", "amount": 40}, 1], "expect": {"amount": 30}},
		{"args": [{"_type": "Damage", "amount": 8}, 1], "expect": {"amount": 6}},
	],
}

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")

var target_item: ItemData
var _upgrade_card: PanelContainer
var _upgrade_icon: TextureRect
var _upgrade_name: Label
var _upgrade_stats: Label
var _upgrade_cost: Label


func open_smithy() -> void:
	target_item = Equipment.equipped.armor if Equipment.equipped.armor else Equipment.equipped.wand
	if target_item == null:
		return
	var order: Array = GameState.tiers.order
	var idx := order.find(target_item.tier)
	var cost := (idx + 1) * 2
	var desc := ("Výzva: napiš onHit, který sníží poškození o 25 %." if Loc.language == "cs"
		else "Challenge: write an onHit that reduces damage by 25 %.")
	var solved := func():
		if GameState.materials >= cost and idx + 1 < order.size():
			GameState.materials -= cost
			target_item.tier = order[idx + 1]
			var base: String = target_item.display_name.get_slice(" (", 0)
			target_item.display_name = "%s (%s)" % [base, Loc.pick(GameState.tier_info(target_item.tier), "name")]
			target_item.compile()
			if target_item.slot == "wand":
				GameState.wand_tier = target_item.tier
			Equipment.changed.emit()
	var challenge := CHALLENGE
	var language := CodeLanguage.current()
	if not language.is_cpp():
		challenge = CHALLENGE.duplicate(true)
		challenge.code_language = language.id
		challenge.template = language.profile.smithy
		for test in challenge.tests:
			test.partial = true   # typové jazyky vrátí celou strukturu, úkol sleduje jen amount
	_show_upgrade(idx, cost)
	open_function(Loc.t("ui.upgrade"), desc, challenge, challenge.template, solved)
	_turn_in.text = "Vylepšit" if Loc.language == "cs" else "Upgrade"
	UiTheme.make_primary(_turn_in)


## Karta nad výzvou: co se vylepší, čím se zlepší a kolik to stojí.
func _show_upgrade(idx: int, cost: int) -> void:
	if _upgrade_card == null:
		_build_upgrade_card()
	var cs := Loc.language == "cs"
	var order: Array = GameState.tiers.order
	var last := idx + 1 >= order.size()
	var next_tier: String = order[mini(idx + 1, order.size() - 1)]
	_upgrade_icon.texture = GearAppearance.icon(target_item.slot, idx + 1, target_item.style_index)
	_upgrade_name.text = "%s → %s" % [target_item.display_name, Loc.pick(GameState.tier_info(next_tier), "name")]
	_upgrade_name.add_theme_color_override("font_color", Color(str(GameState.tier_info(next_tier).color)))
	var upgraded := ItemData.create(target_item.slot, next_tier, false)
	var now := InventoryUI.item_stats(target_item, Equipment.set_bonus(target_item))
	var after := InventoryUI.item_stats(upgraded, Equipment.set_bonus(target_item))
	var parts: Array[String] = []
	for i in mini(now.size(), after.size()):
		parts.append("%s %d → %d%s" % [now[i][0], now[i][1], after[i][1], now[i][2]])
	_upgrade_stats.text = "   ·   ".join(parts)
	var missing := cost - GameState.materials
	if last:
		_upgrade_cost.text = "Předmět už má nejvyšší úroveň." if cs else "The item is already at the highest tier."
	elif missing > 0:
		_upgrade_cost.text = ("Cena: %d ks rudy, máš %d. Chybí %d: výzvu si můžeš zkusit, vylepšit zatím nejde." if cs
			else "Cost: %d ore, you have %d. %d short: you can try the challenge but cannot upgrade yet.") % [cost, GameState.materials, missing]
	else:
		_upgrade_cost.text = ("Cena: %d ks rudy (máš %d). Vyřeš výzvu a vylepši." if cs
			else "Cost: %d ore (you have %d). Solve the challenge to upgrade.") % [cost, GameState.materials]
	_upgrade_cost.add_theme_color_override("font_color", UiTheme.ERROR if last or missing > 0 else UiTheme.ACCENT)


func _build_upgrade_card() -> void:
	_upgrade_card = PanelContainer.new()
	_upgrade_card.name = "UpgradeCard"
	_upgrade_card.add_theme_stylebox_override("panel", UiTheme.section_style())
	_main.add_child(_upgrade_card)
	_main.move_child(_upgrade_card, 1)   # hned pod titulek
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_upgrade_card.add_child(row)
	_upgrade_icon = TextureRect.new()
	_upgrade_icon.custom_minimum_size = Vector2(72, 72)
	_upgrade_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_upgrade_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_upgrade_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	row.add_child(_upgrade_icon)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 0)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(column)
	_upgrade_name = label("")
	column.add_child(_upgrade_name)
	_upgrade_stats = label("")
	column.add_child(_upgrade_stats)
	_upgrade_cost = label("")
	column.add_child(_upgrade_cost)
