class_name NpcFigure
extends Node3D
## NPC ve světě (zatím jen postava s animací nečinnosti; dialogy a questy přidá M6).

@export var sprite_name := "npc_villager"
@export var display_name := ""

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
