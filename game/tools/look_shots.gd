extends SceneTree
## D-181: přehledové snímky vzhledu regionů (po bossech, úroveň 8).
## godot --path game --resolution 1920x1080 -s res://tools/look_shots.gd -- <složka> [scéna ...]

const SCENES := ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower", "core",
	"compiler_gate", "headers_city", "memory_forge", "academy", "council_hall", "boss_r1", "boss_r5"]


func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("saved ", path)


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	var names: Array = SCENES if args.size() < 2 else args.slice(1)
	await process_frame
	var quests = root.get_node("Quests")
	var state = root.get_node("GameState")
	for r in range(1, 10):
		quests.states["r%d_boss" % r] = "done"
	state.level = 8
	for n in names:
		var s = load("res://scenes/main/%s.tscn" % n).instantiate()
		root.add_child(s)
		for i in 70:
			await process_frame
		await _shot("%s/%s.png" % [out, n])
		s.queue_free()
		await process_frame
	quit()
