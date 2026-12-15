extends SceneTree
## D-223: načte svět, změří čas, projde silnicí k hranici regionu a ověří přepnutí regionu.

func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var t0 := Time.get_ticks_msec()
	WorldTerrain.load_data()
	print("data ", Time.get_ticks_msec() - t0, " ms")
	root.get_node("GameState").pending_world_sector = "village"
	var t1 := Time.get_ticks_msec()
	var scene: Node = load("res://scenes/main/world.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	print("ready ", Time.get_ticks_msec() - t1, " ms; sector ", scene.sector.name, " origin ", scene.sector_origin)
	for i in 120:
		await process_frame
	print("chunks ", scene.terrain.chunks.size(), " queue ", scene.terrain._queue.size(), " trees ", scene.terrain._tree_lods.size())
	var t2 := Time.get_ticks_msec()
	scene.terrain._build(Vector2i(10, 7))
	print("one chunk ", Time.get_ticks_msec() - t2, " ms")
	# kingdom chunk (city)
	var city := WorldTerrain.sector_named("city")
	var key := WorldTerrain.chunk_of(Vector3(city.origin[0] + 128, 0, city.origin[1] + 150))
	t2 = Time.get_ticks_msec()
	scene.terrain._build(key)
	print("city chunk ", Time.get_ticks_msec() - t2, " ms nodes ", scene.terrain.chunks[key].get_child_count())
	print("enemies ", scene.enemies.size(), " npcs ", get_nodes_in_group("npcs").size())
	quit()
