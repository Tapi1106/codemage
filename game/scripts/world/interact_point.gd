class_name InteractPoint
extends Node3D
## Interaktivní místo ve světě: Oltář Sebe (editor build()) nebo studna (puzzle r1_q06).

@export var kind := "altar"
var _light: OmniLight3D


func _ready() -> void:
	add_to_group("interactable")
	if kind == "altar":
		_light = OmniLight3D.new()
		_light.light_color = Color("#a95bd1")
		_light.light_energy = 1.4
		_light.omni_range = 3.5
		_light.position = Vector3(0, 1.8, 0)
		add_child(_light)


func _process(_delta: float) -> void:
	if _light:
		_light.light_energy = 1.2 + 0.3 * sin(Time.get_ticks_msec() / 400.0)


func prompt() -> String:
	match kind:
		"altar": return "[E] Oltář Sebe – build()"
		"board": return "[E] Nástěnka – výzvy (%d)" % Knowledge.board.size()
		"master": return "[E] Tabule Mistrů – Režim Mistra" if MasterMode.unlocked() else "Tabule Mistrů (po Mistrovském díle)"
		"well":
			if "well_open" in GameState.flags:
				return ""
			var st := Quests.state("r1_q06")
			if st == "active" or Quests.available("r1_q06"):
				return "[E] Prozkoumat zámek studny"
	return ""


func interact(game: Node) -> void:
	match kind:
		"altar": game.build_editor.open_altar()
		"board": game.notice_board.open()
		"master": game.master_mode_ui.open()
		"well":
			Quests.start("r1_q06")
			game.quest_editor.open_quest("r1_q06")
