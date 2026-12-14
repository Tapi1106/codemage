class_name ScrollPickup
extends Node3D
## Svitek, který upustil nepřítel (D-122): zářící svitek se vznáší, hráč ho sebere, když k němu dojde.
## kind = "element" (další neznámý element) | "wisdom" (+1 bod dovedností).

const PICKUP_RADIUS := 1.1
const LootAppearance = preload("res://scripts/world/loot_appearance.gd")

var player: Player
var kind := "element"
var sparkle_enabled := true
var _pending_flag := ""


static func spawn(parent: Node, pos: Vector3, target: Player, p_kind: String, with_sparkle := true, pending_flag := "") -> ScrollPickup:
	var s := ScrollPickup.new()
	s.name = "ScrollPickup"
	s.player = target
	s.kind = p_kind
	s.sparkle_enabled = with_sparkle
	s._pending_flag = pending_flag
	parent.add_child(s)
	s.global_position = pos
	return s


func _ready() -> void:
	add_to_group("scroll_pickups")
	var color := Color("#e8d27a") if kind == "wisdom" else Color("#c9a0ff")
	var appearance := LootAppearance.new()
	appearance.setup("scroll", null, color)
	add_child(appearance)
	if sparkle_enabled:
		add_child(Fx.trail(6, color, 16))


func _physics_process(delta: float) -> void:
	if not is_instance_valid(player) or player.is_dead:
		return
	var d := Vector2(player.global_position.x - global_position.x, player.global_position.z - global_position.z).length()
	if d <= PICKUP_RADIUS:
		var text := Skills.grant_scroll(kind)
		if not _pending_flag.is_empty():
			GameState.flags.erase(_pending_flag)
			GameState.autosave()
		SpellEffects.float_text(get_parent(), global_position, "Svitek!" if Loc.language == "cs" else "Scroll!", Color("#e8d27a"), 64)
		Audio.play_sfx("item", -4.0)
		var game := get_tree().get_first_node_in_group("game_root")
		if game == null:
			game = get_tree().current_scene
		if game and "hud" in game and game.hud:
			game.hud.log_message(text, "print")
		queue_free()
