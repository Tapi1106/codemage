extends SceneTree
## Demo M4: uloží kouzlo s cyklem (5 střel), sešle ho na slime a nafotí výsledek.

const SPELL := """void cast(Mage& me, World& world) {
    for (int i = 0; i < 5; i++) {
        Enemy* e = world.nearestEnemy();
        if (e == nullptr) return;
        me.shoot(e->weakness(), e->pos() - me.pos(), 8);
        wait(0.2);
    }
}
"""

func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var gs = root.get_node("GameState")
	gs.language_phase = 3
	gs.wand_tier = "rare"
	var game: Node = load("res://scenes/main/game.tscn").instantiate()
	root.add_child(game)
	await process_frame
	gs.set_spell(0, "Pětiránová salva", SPELL)
	game.spell_editor.open(0)
	for i in 10: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/editor.png")
	game.spell_editor.close()
	var target: Node3D = game.enemies[0]
	game.player.global_position = target.global_position + Vector3(-3, 0, 0)
	for i in 5: await physics_frame
	var r: Dictionary = game.player.caster.cast_slot(0)
	print("cast: ", r)
	for i in 16: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/cast.png")
	await create_timer(2.0).timeout
	print("enemy alive: ", is_instance_valid(target) and target.is_alive())
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/after.png")
	game.queue_free()
	await process_frame
	quit()
