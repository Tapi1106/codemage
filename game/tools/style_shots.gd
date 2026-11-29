extends SceneTree
## Screenshoty pro porovnání stylu: souboj, vesnice, aréna bosse.
## godot --path game --resolution 1920x1080 -s res://tools/style_shots.gd -- <výstupní složka>

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("saved ", path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var gs = root.get_node("GameState")
	gs.language_phase = 3
	gs.wand_tier = "rare"
	var game = load("res://scenes/main/game.tscn").instantiate()
	root.add_child(game)
	await process_frame
	gs.set_spell(0, "Salva", "void cast(Mage& me, World& world) {\n for (int i = 0; i < 3; i++) {\n  Enemy* e = world.nearestEnemy();\n  if (e == nullptr) return;\n  me.shoot(Element::Fire, e->pos() - me.pos(), 4);\n  wait(0.12);\n }\n}")
	# 1) souboj: hráč u slizu, letící ohnivé střely
	var slime = game.enemies[0]
	slime.set_physics_process(false)
	game.player.global_position = slime.global_position + Vector3(-2.6, 0, 1.2)
	game.camera.snap_to_target()
	for i in 20: await process_frame
	game.player.caster.cast_slot(0)
	for i in 14: await process_frame
	await _shot(out_dir + "/ours_combat.png")
	# 2) vesnice mezi domy
	game.player.global_position = Vector3(12.5, 0, 6.5)
	game.camera.snap_to_target()
	for i in 30: await process_frame
	await _shot(out_dir + "/ours_village.png")
	game.queue_free()
	await process_frame
	# 3) aréna bosse (noc)
	var arena = load("res://scenes/main/boss_r1.tscn").instantiate()
	root.add_child(arena)
	for i in 40: await process_frame
	arena.player.global_position = Vector3(6.5, 0, 7.5)
	arena.camera.snap_to_target()
	for i in 20: await process_frame
	await _shot(out_dir + "/ours_boss.png")
	arena.queue_free()
	await process_frame
	quit()
