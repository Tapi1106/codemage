extends Node3D
## D-223: stráž na silnici mezi regiony (jeden velký svět). Dokud hráč neporazí Strážce regionu, cestu zahradí
## kopím; pak ustoupí ke krajnici a pustí ho dál. Silnice v místě stráže vede západ–východ (tools/maps/world.py).

const ROAD_HALF := 6.5   ## silnice + krajnice (průsek je až ±5,5 pole od osy)

var requires := ""
var region := 1
var destination := ""
var _open := false
var _body: StaticBody3D
var _figure: Node3D
var _check := 0.0
var _warned := false


func _ready() -> void:
	add_to_group("interactable")
	_figure = Node3D.new()
	add_child(_figure)
	_figure.add_child(Visual.blob_shadow(0.4))
	var sprite := AnimatedSprite3D.new()
	sprite.sprite_frames = CharacterFrames.load_frames("npc_guard")
	Visual.setup_sprite(sprite, 64, 2)
	_figure.add_child(sprite)
	sprite.play("idle_down")
	for side in [-1.0, 1.0]:
		var post := Visual.model("banner_%d" % ((region + int(side > 0)) % 3))
		post.position = Vector3(0.6, 0, side * (ROAD_HALF - 0.6))
		add_child(post)
	_open = is_open()
	if not _open:
		_body = StaticBody3D.new()
		_body.collision_layer = 1
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.8, 4.0, ROAD_HALF * 2.0)
		shape.shape = box
		shape.position.y = 2.0
		_body.add_child(shape)
		add_child(_body)
	else:
		_figure.position = Vector3(0.4, 0, ROAD_HALF - 1.2)


func is_open() -> bool:
	return requires.is_empty() or Quests.check(requires)


func _process(delta: float) -> void:
	_check -= delta
	if _check > 0.0:
		return
	_check = 0.4
	if not _open and is_open():
		_open = true
		if is_instance_valid(_body):
			_body.queue_free()
		create_tween().tween_property(_figure, "position", Vector3(0.4, 0, ROAD_HALF - 1.2), 1.2)
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player and not _open and not _warned and player.global_position.distance_to(global_position) < 4.0:
		_warned = true
		var game := get_tree().get_first_node_in_group("game_root")
		if game and game.get("hud"):
			game.hud.show_banner(_message(), Color("#f1cf8a"))


func _message() -> String:
	if Loc.language == "cs":
		return "Stráž: Cesta do %s je zavřená. Nejdřív poraz Strážce tohoto kraje." % destination
	return "Guard: The road to %s is closed. Defeat this land's Guardian first." % destination


func prompt() -> String:
	if _open:
		return ""
	return "[%s] %s" % [Controls.key_caption("interact"), "Promluvit se strážcem" if Loc.language == "cs" else "Talk to the guard"]


func interact(game: Node) -> void:
	game.hud.show_banner(_message(), Color("#f1cf8a"))
