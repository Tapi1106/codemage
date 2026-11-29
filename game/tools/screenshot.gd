extends SceneTree
## Vyrenderuje scénu a uloží snímek obrazovky (vizuální kontrola, ladění grafiky).
## Použití: godot --path game -s res://tools/screenshot.gd -- <scéna> <výstup.png> [snímků] [akce]

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene_path: String = args[0] if args.size() > 0 else "res://scenes/main/code_console.tscn"
	var output: String = args[1] if args.size() > 1 else "user://screenshot.png"
	var frames: int = int(args[2]) if args.size() > 2 else 30
	var action: String = args[3] if args.size() > 3 else ""
	var scene: Node = load(scene_path).instantiate()
	if "--perspective" in args and "camera" in scene: pass
	root.add_child(scene)
	for i in frames:
		await process_frame
		if action != "" and i == 5 and scene.has_method(action):
			scene.call(action)
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(output)
	print("saved ", output, " ", img.get_size())
	quit()
