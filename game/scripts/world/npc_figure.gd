class_name NpcFigure
extends Node3D
## NPC ve světě (zatím jen postava s animací nečinnosti; dialogy a questy přidá M6).

@export var sprite_name := "npc_villager"
@export var display_name := ""
@export var npc_type := ""     ## klíč dialogu (elder, villager, merchant, smith, guard)
const TYPES := {"npc_elder": "elder", "npc_villager": "villager", "npc_merchant": "merchant", "npc_smith": "smith",
	"npc_guard": "guard", "npc_monk": "monk", "npc_knight": "knight", "npc_baker": "baker", "npc_teacher": "teacher", "npc_ada": "ada"}

var sprite: AnimatedSprite3D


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


## D-122: jmenovka nad hlavou (Kuchař, Kovář…), aby hráč věděl, kdo je kdo.
func _add_name_label() -> void:
	var title := display_name
	if title == "" and DialogBox.NPC_NAMES.has(npc_type):
		var names: Array = DialogBox.NPC_NAMES[npc_type]
		title = str(names[0] if Loc.language == "cs" else names[1])
	if title == "":
		return
	var l := Label3D.new()
	l.name = "NameLabel"
	l.text = title
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.fixed_size = false
	l.pixel_size = 0.006
	l.font_size = 40
	l.outline_size = 10
	l.modulate = Color("#ffe8a8")
	l.outline_modulate = Color(0.08, 0.05, 0.03, 0.9)
	l.position = Vector3(0, 2.35, 0)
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
