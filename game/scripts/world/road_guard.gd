extends Node3D
## D-223/D-227: stráž ve vstupu do regionu (jeden velký svět). Dokud hráč nesplní podmínku (Strážce předchozího
## regionu, u vesnice první zkouška), průchod zahradí; pak ustoupí stranou. Průchod hranicí regionu je 3 pole
## široký a vede západ–východ (tools/maps/world.py).

const ROAD_HALF := 2.4

var mode := "enter"        ## "enter" = pustí dovnitř, "leave" = pustí ven (vesnice)
var outward := 1.0         ## směr ven z regionu (osa x)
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
		post.position = Vector3(0.0, 0, side * (ROAD_HALF + 0.2))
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
		_figure.position = _aside()


func _aside() -> Vector3:
	return Vector3(-outward * 1.5, 0, ROAD_HALF - 0.6)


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
		create_tween().tween_property(_figure, "position", _aside(), 1.2)
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player and not _open and not _warned and player.global_position.distance_to(global_position) < 4.0:
		_warned = true
		var game := get_tree().get_first_node_in_group("game_root")
		if game and game.get("hud"):
			game.hud.show_banner(_message(), Color("#f1cf8a"))


func _message() -> String:
	if mode == "leave":
		return "Stráž: Ven tě pustím, až složíš první zkoušku u Strážce." if Loc.language == "cs" \
			else "Guard: I'll let you out once you pass the Guardian's first trial."
	if Loc.language == "cs":
		return "Stráž: Do kraje %s tě pustím, až porazíš Strážce předchozího kraje." % destination
	return "Guard: I'll let you into %s once you defeat the previous land's Guardian." % destination


func prompt() -> String:
	if _open:
		return ""
	return "[%s] %s" % [Controls.key_caption("interact"), "Promluvit se strážcem" if Loc.language == "cs" else "Talk to the guard"]


func interact(game: Node) -> void:
	game.hud.show_banner(_message(), Color("#f1cf8a"))
