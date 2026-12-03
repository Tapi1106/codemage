class_name NpcFigure
extends Node3D
## NPC ve světě (zatím jen postava s animací nečinnosti; dialogy a questy přidá M6).

@export var sprite_name := "npc_villager"
@export var display_name := ""
@export var npc_type := ""     ## klíč dialogu (elder, villager, merchant, smith, guard)
const TYPES := {"npc_elder": "elder", "npc_villager": "villager", "npc_merchant": "merchant", "npc_smith": "smith",
	"npc_guard": "guard", "npc_monk": "monk", "npc_knight": "knight", "npc_baker": "baker", "npc_teacher": "teacher", "npc_ada": "ada"}

var sprite: AnimatedSprite3D
var facing := "down"
var _turn_check := 0.0
const TURN_RANGE := 3.5   ## D-181: blízko hráče se NPC otočí k němu


func _ready() -> void:
	add_child(Visual.blob_shadow(0.4))
	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = CharacterFrames.load_frames(sprite_name)
	Visual.setup_sprite(sprite, 64, 2)
	add_child(sprite)
	sprite.play("idle_down")
	sprite.frame = randi() % 2
	add_to_group("npcs")
	if npc_type == "":
		npc_type = TYPES.get(sprite_name, "")
	add_to_group("interactable")
	_add_name_label()


func _process(delta: float) -> void:
	_turn_check -= delta
	if _turn_check > 0.0:
		return
	_turn_check = 0.2
	var player := get_tree().get_first_node_in_group("player") as Node3D
	var cam := get_viewport().get_camera_3d()
	if player == null or cam == null:
		return
	var to_player := player.global_position - global_position
	var dir := "down"
	var left := false
	if to_player.length() < TURN_RANGE:
		var side := facing_from(to_player, cam.global_basis)
		dir = side[0]
		left = side[1]
	if dir != facing or sprite.flip_h != (dir == "side" and left):
		facing = dir
		sprite.flip_h = dir == "side" and left
		var anim := "idle_" + dir
		if sprite.sprite_frames.has_animation(anim):
			sprite.play(anim)


## Směr pohledu NPC k hráči v rovině obrazovky: ["down"|"up"|"side", doleva?].
static func facing_from(to_player: Vector3, cam_basis: Basis) -> Array:
	var right := cam_basis.x
	var toward_cam := Vector3(cam_basis.z.x, 0.0, cam_basis.z.z).normalized()
	var x := to_player.dot(right)
	var z := to_player.dot(toward_cam)
	if absf(x) > absf(z) * 0.9:
		return ["side", x < 0.0]
	return ["down" if z >= 0.0 else "up", false]


## D-122: jmenovka nad hlavou (Kuchař, Kovář…), aby hráč věděl, kdo je kdo.
func _add_name_label() -> void:
	var title := display_name
	if title == "" and DialogBox.NPC_NAMES.has(npc_type):
		var names: Array = DialogBox.NPC_NAMES[npc_type]
		title = str(names[0] if Loc.language == "cs" else names[1])
	if title == "":
		return
	var l := NameTag.new()   # D-181: menší, jen zblízka, se značkou úkolu
	l.text = title
	l.npc_type = npc_type
	add_child(l)


func prompt() -> String:
	if npc_type == "ada":
		return Loc.t("ui.interact_talk") if Tutorial.active else ""
	return Loc.t("ui.interact_talk") if npc_type in GearShop.VENDORS or not Quests.pick_node(npc_type).is_empty() else ""


func interact(game: Node) -> void:
	if npc_type == "ada":
		Tutorial.request_help()   # Ada zopakuje, co dělat (a při dalším oslovení přidá nápovědu)
		return
	game.dialog.start(npc_type, sprite_name, display_name)
