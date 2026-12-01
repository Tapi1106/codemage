extends SceneTree
## D-124: snímky nových bossů v arénách a nabíjeného útoku Strážce (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var gs = root.get_node("GameState")
	gs.flags.append("guardian_guide_seen")
	for n in ["boss_r1", "boss_r2", "boss_r3", "boss_r4", "boss_r5", "boss_r6", "boss_r7", "boss_r8", "boss_r9"]:
		var game: Node = load("res://scenes/main/%s.tscn" % n).instantiate()
		root.add_child(game)
		await create_timer(0.4).timeout
		if game.get("guardian_guide") and game.guardian_guide:
			game.guardian_guide.close()
		game.boss.hold = true
		game.player.global_position = game.boss.global_position + Vector3(0, 0, 5.5)
		await create_timer(0.8).timeout
		await _shot(out_dir + "/%s.png" % n)
		if n == "boss_r1":
			game.boss.hold = false
			game.boss.cast_spell("r1_naboj")
			game.boss.hold = true
			await create_timer(1.4).timeout
			await _shot(out_dir + "/r1_charge.png")
			await create_timer(1.05).timeout
			await _shot(out_dir + "/r1_release.png")
		game.queue_free()
		await process_frame
		await process_frame
	quit()
	return
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.5).timeout
	var e = null
	for x in v.enemies:
		if x.kind == "slime":
			e = x
			break
	if e:
		v.player.global_position = e.global_position + Vector3(0.7, 0, 0.3)
		for i in 40:
			await physics_frame
			if e._windup > 0.0:
				break
		await create_timer(0.12).timeout
		await _shot(out_dir + "/slime_windup.png")
	quit()
