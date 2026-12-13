extends Node3D
## Dvě malé zakázky se stavem uloženým spolu s kampaní.

const CampEscort = preload("res://scripts/world/camp_escort.gd")
const ESCORT_DONE := "merchant_road_safe"
const CARGO_CLUE := "warehouse_chain_clue"
const CARGO_DONE := "warehouse_chain_cargo"

var game: Node
var kind := ""
var _escort: Node3D
var _sound_left := 0.0


func _ready() -> void:
	add_to_group("interactable")
	match kind:
		"merchant":
			var figure := NpcFigure.new()
			figure.sprite_name = "npc_merchant"
			figure.display_name = "Kupec na cestě" if Loc.language == "cs" else "Travelling merchant"
			add_child(figure)
			figure.remove_from_group("npcs")
			figure.remove_from_group("interactable")
		"chain":
			add_child(Visual.model("cart", false))
		"cargo":
			add_child(Visual.model("chest_wood_open" if CARGO_DONE in GameState.flags else "chest_wood", false))
	set_process(kind == "chain")


func _process(delta: float) -> void:
	_sound_left -= delta
	if _sound_left <= 0.0 and CARGO_CLUE not in GameState.flags:
		_sound_left = 5.0
		if game.player.global_position.distance_to(global_position) < 14.0:
			Audio.play_sfx_at("bell", global_position, -7.0, 0.68)


func prompt() -> String:
	var cs := Loc.language == "cs"
	var action := ""
	match kind:
		"merchant":
			if ESCORT_DONE not in GameState.flags and not is_instance_valid(_escort):
				action = "Doprovod kupců" if cs else "Escort the merchants"
		"chain":
			if CARGO_CLUE not in GameState.flags:
				action = "Prozkoumat zvonící řetěz" if cs else "Inspect the ringing chain"
		"cargo":
			if CARGO_CLUE in GameState.flags and CARGO_DONE not in GameState.flags:
				action = "Vyzvednout zapomenutý náklad" if cs else "Recover the forgotten cargo"
	return "[%s] %s" % [Controls.key_caption("interact"), action] if not action.is_empty() else ""


func interact(_game: Node) -> void:
	if prompt().is_empty():
		return
	var cs := Loc.language == "cs"
	match kind:
		"merchant":
			_escort = CampEscort.new()
			_escort.game = game
			add_child(_escort)
			_escort.finished.connect(_escort_finished)
			game.hud.log_message("Kupci vyrážejí. Ochraň je štítem, zdrž útočníky zpomalením či odhozením, nebo je poraz." if cs else
				"The merchants are moving. Shield them, delay the attackers with slows or knockback, or defeat them.")
		"chain":
			GameState.flags.append(CARGO_CLUE)
			game.hud.log_message("Řetěz vede k bedně přímo na východ od vozíku. Podívej se tam." if cs else
				"The chain leads to a crate directly east of the cart. Look there.")
			GameState.autosave()
		"cargo":
			_reward(CARGO_DONE, 55, 75)
			get_child(0).queue_free()
			add_child(Visual.model("chest_wood_open", false))
			game.hud.log_message("Zapomenutý náklad nalezen. Získáváš 55 zlata a 75 zkušeností." if cs else
				"Forgotten cargo recovered. You earn 55 gold and 75 XP.")


func _escort_finished(success: bool) -> void:
	_escort.queue_free()
	_escort = null
	var cs := Loc.language == "cs"
	if success:
		_reward(ESCORT_DONE, 28, 42)
		game.hud.log_message("Oba kupci prošli. Získáváš 28 zlata a 42 zkušeností." if cs else
			"Both merchants made it through. You earn 28 gold and 42 XP.")
	else:
		game.hud.log_message("Doprovod nevyšel. U kupce můžeš začít znovu." if cs else
			"The escort failed. Return to the merchant to try again.", "warning")


func _reward(flag: String, gold: int, xp: int) -> void:
	GameState.flags.append(flag)
	GameState.gold += gold
	GameState.add_xp(xp)
	Audio.play_sfx("coin")
	GameState.autosave()
