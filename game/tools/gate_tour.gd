extends SceneTree
## D-196: snímky všech bran a cestovních oblouků (kontrola natočení). -- <složka>
const OFFSETS := [Vector3(5.5, 7.0, 6.5), Vector3(-6.5, 6.0, -3.0)]
const SPOTS := {
	"citadel": [Vector2i(5, 15), Vector2i(38, 22), Vector2i(4, 41)],
	"city": [Vector2i(39, 20), Vector2i(20, 29)],
	"village": [Vector2i(31, 16), Vector2i(20, 31)],
	"compiler_gate": [Vector2i(20, 3)],
	"prologue": [Vector2i(13, 20)],
	"boss_r1": [Vector2i(10, 1)],
	"forest": [Vector2i(4, 41)],
}


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	root.get_node("GameState").new_game()
	for scene in SPOTS:
		var g = load("res://scenes/main/%s.tscn" % scene).instantiate()
		root.add_child(g)
		for i in 20:
			await process_frame
		g.hud.visible = false
		g.player.visible = false
		RenderingServer.global_shader_parameter_set("focus_strength", 0.0)
		var cam: Camera3D = g.camera
		cam.set_process(false)
		for cell: Vector2i in SPOTS[scene]:
			var p := Vector3(cell.x + 0.5, 0, cell.y + 0.5)
			for k in OFFSETS.size():
				cam.global_position = p + OFFSETS[k]
				cam.look_at(p + Vector3(0, 0.8, 0))
				for i in 6:
					await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("%s/%s_%d_%d_%d.png" % [d, scene, cell.x, cell.y, k])
		g.queue_free()
		await process_frame
	quit()
