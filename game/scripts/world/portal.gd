class_name Portal
extends Node3D
## Přechod do jiného regionu (brána pevnosti, cesta z lesa…). Volitelně podmíněný stavem questu.

@export var target_scene := ""
@export var target_spawn := Vector3.ZERO
@export var requires := ""          ## podmínka z Quests.check, např. "quest_active:r1_boss"
@export var locked_text_cs := "Brána je zavřená. Stařešina ti řekne, kdy je čas."
var label := ""
var trial_portal := false
var region_gate := false
var road_player: Player
var road_direction := 0.0
var _road_armed := true


func _ready() -> void:
	add_to_group("interactable")
	if not label.is_empty():
		var sign := Label3D.new()
		sign.text = "»  " + label if region_gate else label   # ◆ výchozí font nemá
		sign.position.y = 2.8
		sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		sign.pixel_size = 0.009
		sign.font_size = 35
		sign.modulate = Color("#d2afff") if trial_portal else Color("#ffda8b")
		sign.visibility_range_end = 15.0 if region_gate else 20.0
		if region_gate:
			sign.outline_size = 12
		add_child(sign)


func prompt() -> String:
	if road_player:
		return ("Cesta · " if Loc.language == "cs" else "Road · ") + label
	return Loc.t("ui.interact_enter") if label.is_empty() else "[%s] %s" % [Controls.key_caption("interact"), label]


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(road_player) or road_player.is_dead:
		return
	var offset := road_player.global_position - global_position
	if absf(offset.z) > 1.15 or absf(offset.x) > 1.4:
		_road_armed = true
		return
	if _road_armed and offset.x * road_direction >= -0.3 and road_player.velocity.x * road_direction > 0.05:
		_road_armed = false
		interact(get_tree().current_scene)


func interact(game: Node) -> void:
	if not is_instance_valid(game):
		return
	if requires != "" and not Quests.check(requires) and (trial_portal or not Quests.check(requires.replace("active", "done"))):
		if requires.begins_with("flag:prologue"):
			game.hud.log_message("Ada tě ještě potřebuje – dokonči výcvik." if Loc.language == "cs" else "Ada still needs you – finish your training.", "warning")
			return
		var cs := Loc.language == "cs"
		var message := ("Portál se otevře, až přijmeš zkoušku tohoto regionu." if cs else "Accept this region's trial to open the arena portal.") if trial_portal else (
			"Cesta se otevře po hlavní zkoušce tohoto regionu." if cs else "The road opens after this region's main trial.")
		game.hud.log_message(message if not label.is_empty() else locked_text_cs, "warning")
		return
	Tutorial.on_leave()
	var carried := {"hp": road_player.hp, "mana": road_player.mana} if is_instance_valid(road_player) else {}
	GameState.change_region(target_scene, target_spawn, true, region_gate, carried)
