extends Node3D
## Při použití se obelisk zapíše do sítě rychlého cestování.

const Travel = preload("res://scripts/world/region_travel.gd")


func _ready() -> void:
	add_to_group("interactable")


func prompt() -> String:
	return "[%s] %s" % [Controls.key_caption("interact"), "Cestovní obelisk" if Loc.language == "cs" else "Travel obelisk"]


func interact(game: Node) -> void:
	var current := str(game.get("scene_path") if game.get("scene_path") else game.scene_file_path).get_file().get_basename()
	var flag := "obelisk:" + current
	if flag not in GameState.flags:
		GameState.flags.append(flag)
		GameState.autosave()
	var cs := Loc.language == "cs"
	var window := GameWindow.new("Cestovní obelisk" if cs else "Travel obelisk", "book", Vector2(510, 355))
	window.closed.connect(window.queue_free)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	window.body.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for id in Travel.MAPS:
		if "obelisk:" + id not in GameState.flags:
			continue
		var point := Travel.stone_destination(id)
		var scene: String = Travel.PATH + id + ".tscn"
		if point == Vector3.INF:
			continue
		var button := Button.new()
		button.text = Travel.label_for(scene)
		button.disabled = id == current
		button.pressed.connect(func():
			window.close()
			GameState.change_region(scene, point, true))
		list.add_child(button)
	window.body.add_child(window.label("Další cíle zpřístupníš u obelisků v ostatních regionech." if cs else
		"Use obelisks in the other regions to add destinations."))
	game.add_child(window)
	game.windows.append(window)
	window.closed.connect(func(): game.windows.erase(window))
	window.open()
