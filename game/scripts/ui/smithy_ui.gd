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

var target_item: ItemData


func open_smithy() -> void:
	target_item = Equipment.equipped.armor if Equipment.equipped.armor else Equipment.equipped.wand
	if target_item == null:
		return
	var order: Array = GameState.tiers.order
	var idx := order.find(target_item.tier)
	var cost := (idx + 1) * 2
	var desc := "Vylepšení: %s → %s. Cena: %d rudy (máš %d). Výzva: napiš onHit, který sníží poškození o 25 %%." % [
		target_item.display_name, order[mini(idx + 1, order.size() - 1)], cost, GameState.materials]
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
	if GameState.coding_language == "python":
		challenge = CHALLENGE.duplicate()
		challenge.merge({"python": true, "template": "def onHit(incoming, me):\n    return {'amount': incoming['amount']}\n"}, true)
	open_function(Loc.t("ui.upgrade"), desc, challenge, challenge.template, solved)
