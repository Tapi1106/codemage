class_name Portal
extends Node3D
## Přechod do jiného regionu (brána pevnosti, cesta z lesa…). Volitelně podmíněný stavem questu.

@export var target_scene := ""
@export var target_spawn := Vector3.ZERO
@export var requires := ""          ## podmínka z Quests.check, např. "quest_active:r1_boss"
@export var locked_text_cs := "Brána je zavřená. Stařešina ti řekne, kdy je čas."
var label := ""


func _ready() -> void:
	add_to_group("interactable")


func prompt() -> String:
	return Loc.t("ui.interact_enter") if label.is_empty() else "[%s] %s" % [Controls.key_caption("interact"), label]


func interact(game: Node) -> void:
	if requires != "" and not Quests.check(requires) and not Quests.check(requires.replace("active", "done")):
		if requires.begins_with("flag:prologue"):
			game.hud.log_message("Ada tě ještě potřebuje – dokonči výcvik.", "warning")
			return
		game.hud.log_message(locked_text_cs, "warning")
		return
	Tutorial.on_leave()
	GameState.change_region(target_scene, target_spawn, true)
