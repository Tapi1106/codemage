extends SceneTree
## D-143–D-147: snímky zvonu, mostu, golema, stopy světlušky, ochozu a runy nabíjení (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _near(game: Node, group: String, kind := "", offset := Vector3(0, 0, 3.5)) -> Node3D:
	for n in game.get_tree().get_nodes_in_group(group):
		if kind == "" or n.get("kind") == kind:
			game.player.global_position = n.global_position + offset
			return n
	return null


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.5).timeout
	_near(v, "broken_things", "bell", Vector3(0, 0, 4.0))
	await create_timer(1.0).timeout
	await _shot(out_dir + "/bell.png")
	v.queue_free()
	await process_frame
	var f: Node = load("res://scenes/main/forest.tscn").instantiate()
	root.add_child(f)
	await create_timer(0.5).timeout
	_near(f, "broken_things", "bridge", Vector3(0, 0, -2.5))
	await create_timer(1.0).timeout
	await _shot(out_dir + "/bridge.png")
	_near(f, "broken_things", "guard_golem", Vector3(1.5, 0, 3.0))
	await create_timer(2.8).timeout
	await _shot(out_dir + "/golem.png")
	f.queue_free()
	await process_frame
	var s: Node = load("res://scenes/main/swamp.tscn").instantiate()
	root.add_child(s)
	await create_timer(0.5).timeout
	var trail = s.get_tree().get_first_node_in_group("wisp_trails")
	trail._t = 20.0
	await process_frame
	s.player.global_position = trail._wisp.position + Vector3(0, -0.55, 3.0)
	await create_timer(1.5).timeout
	await _shot(out_dir + "/wisp.png")
	for seal in s.get_tree().get_nodes_in_group("exploration_seals"):
		if seal.kind == "floodgate":
			seal.receive_element(2)
	var walk = _near(s, "sunken_walkways", "", Vector3(-1.5, 0, 2.5))
	await create_timer(2.0).timeout
	await _shot(out_dir + "/walkway.png")
	s.queue_free()
	await process_frame
	var gs = root.get_node("GameState")
	gs.flags.append("guardian_guide_seen")
	var b: Node = load("res://scenes/main/boss_r1.tscn").instantiate()
	root.add_child(b)
	await create_timer(0.4).timeout
	if b.get("guardian_guide") and b.guardian_guide:
		b.guardian_guide.close()
	b.player.global_position = b.boss.global_position + Vector3(0, 0, 6.0)
	b.boss.cast_spell("r1_naboj")
	b.boss.hold = true
	await create_timer(1.6).timeout
	await _shot(out_dir + "/rune.png")
	var fx = load("res://scripts/combat/spell_effects.gd")
	var at: Vector3 = b.player.global_position + Vector3(2, 0, -2)
	fx.reaction_shape(b.root3d, at, "spikes", Color("#7ad3f5"))
	fx.reaction_shape(b.root3d, at + Vector3(-3.5, 0, 0), "bolt", Color("#ffd15c"))
	fx.reaction_shape(b.root3d, at + Vector3(-1.5, 0, 1), "cloud", Color("#ffffff"))
	await create_timer(0.15).timeout
	await _shot(out_dir + "/reactions.png")
	quit()
