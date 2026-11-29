class_name Chest
extends Node3D
## Bedna (PLAN 5.5.4b): dřevěná se otevře hned, železná/zlatá mají zámek s kódem (funkce unlock,
## ověřená testy), prokletá spustí vlnu nepřátel, bossova dá garantovaný lepší loot.

signal opened(chest: Chest, item: ItemData)

const LOCKS := {
	"iron": {"entry": "unlock", "phase": 1,
		"desc_cs": "Zámek: kombinace je a krát b plus 7. Napiš int unlock(int a, int b).",
		"desc_en": "Lock: the combination is a times b plus 7. Write int unlock(int a, int b).",
		"template": "int unlock(int a, int b) {\n    return 0;\n}\n",
		"tests": [{"args": [2, 3], "expect": 13}, {"args": [5, 1], "expect": 12}, {"args": [0, 9], "expect": 7}]},
	"gold": {"entry": "unlock", "phase": 1,
		"desc_cs": "Zlatý zámek: kombinace je celočíselný průměr tří čísel. Napiš int unlock(int a, int b, int c).",
		"desc_en": "Golden lock: the combination is the integer average of three numbers. Write int unlock(int a, int b, int c).",
		"template": "int unlock(int a, int b, int c) {\n    return 0;\n}\n",
		"tests": [{"args": [3, 6, 9], "expect": 6}, {"args": [1, 2, 4], "expect": 2}, {"args": [10, 10, 11], "expect": 10}]},
}
const SOURCES := {"wood": "chest_wood", "iron": "chest_iron", "gold": "chest_gold", "cursed": "chest_cursed", "boss": "boss_chest"}
const GLOW := {"common": Color("#8a86a3"), "uncommon": Color("#5aa346"), "rare": Color("#3a8fd6"),
	"epic": Color("#a95bd1"), "legendary": Color("#f7a33b"), "mythic": Color("#c2353f")}

@export var kind := "wood"
var is_open := false
var _model: Node3D


func _ready() -> void:
	add_to_group("interactable")
	add_to_group("chests")
	_model = Visual.model("chest_" + kind)
	add_child(_model)


func prompt() -> String:
	return "" if is_open else Loc.t("ui.interact_open")


func interact(game: Node) -> void:
	if is_open:
		return
	if LOCKS.has(kind):
		var lock: Dictionary = LOCKS[kind]
		game.quest_editor.on_solved = func(): open_now(game)
		game.quest_editor.open_function(Loc.t("ui.locked_chest"), Loc.pick(lock, "desc"), lock, lock.template)
	else:
		open_now(game)


## Otevře bednu a vylosuje loot (seedovaný RNG, pity). Vrací předmět.
func open_now(game: Node) -> ItemData:
	if is_open:
		return null
	is_open = true
	_model.queue_free()
	_model = Visual.model("chest_%s_open" % kind)
	add_child(_model)
	var item := LootSystem.roll(SOURCES[kind], GameState.region, GameState.loot_state)
	if item:
		GameState.inventory.append(item)
		var light := Fx.glow(0, 3.0 if item.tier in ["legendary", "mythic"] else 1.6, 3.5)
		light.light_color = GLOW[item.tier]
		light.position.y = 0.8
		add_child(light)
		Fx.burst(get_parent(), global_position + Vector3(0, 0.6, 0), 5 if item.tier in ["uncommon"] else 0, 40)
		Audio.play_sfx("hack_ok" if item.tier in ["epic", "legendary", "mythic"] else "cast")
		if game and game.hud:
			game.hud.log_message("%s: %s" % [Loc.t("ui.new_item"), item.display_name], "print")
	GameState.materials += 1
	if kind == "cursed" and game:
		for i in 3:
			game.spawn_enemy(["skeleton", "goblin", "bandit"][i], global_position + Vector3(cos(i * 2.1) * 2.5, 0, sin(i * 2.1) * 2.5))
	opened.emit(self, item)
	return item
