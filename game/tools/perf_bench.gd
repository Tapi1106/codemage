extends SceneTree
## Měření výkonu ve světě (D-263): stejná místa, stejné otočky, jiná kvalita grafiky.
## godot --path game --resolution 1366x768 [--rendering-method mobile] -s tools/perf_bench.gd -- <kvalita 0–n> [chuze] [rozpis] [misto=mesto]
## Vypíše medián a 95. percentil snímku, čas CPU a GPU, kreslení, trojúhelníky a paměť. S „chuze“ i zásek při stavbě světa.
const SPOTS: Array = [["vesnice", 300.0, 1350.0], ["mesto", 344.0, 584.0], ["hradby", 1376.0, 420.0], ["les", 215.0, 1110.0], ["krajina", 700.0, 900.0]]
var game: Node


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	var settings: Node = root.get_node("Settings")
	settings.vsync = false
	settings.fullscreen = false
	settings.adaptive_resolution = false      # jinak by si varianty měřily každá jiné rozlišení
	settings.first_person = true
	if args.size() > 0:
		settings.graphics_quality = int(args[0])
	settings.apply()
	Engine.max_fps = 0
	var vp: RID = root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	root.get_node("GameState").new_game()
	WorldTerrain.load_data()
	var only: String = ""
	for arg: String in args:
		if arg.begins_with("misto="):
			only = arg.trim_prefix("misto=")
	print("BENCH kvalita %s renderer %s okno %s 3D %.2f" % [settings.graphics_quality, RenderingServer.get_current_rendering_method(), DisplayServer.window_get_size(), root.scaling_3d_scale])
	for spot: Array in SPOTS:
		if only != "" and only != spot[0]:
			continue
		var started: int = Time.get_ticks_msec()
		await _enter(spot[1], spot[2])
		var arrival: int = Time.get_ticks_msec() - started
		await _settle()
		var complete: int = Time.get_ticks_msec() - started
		await _measure(str(spot[0]), vp, 240, Callable())
		if args.has("rozpis"):
			await _breakdown(vp)
		print("          prichod %d ms, cely kraj %d ms, ram %d MB, vram %d MB, uzlu %d" % [arrival, complete, OS.get_static_memory_usage() >> 20,
			int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) >> 20, get_node_count()])
	if args.has("chuze"):
		# 160 m ulicí a za hradbu rychlostí běhu: ukáže záseky při stavbě bloků
		await _enter(344.0, 500.0)
		await _settle()
		await _measure("chuze", vp, 0, func(t: float) -> bool:
			_move(344.0 + t * 8.0, 500.0 + t * 4.0)
			return t < 20.0)
	quit()


## Nový příchod do regionu, ve kterém místo leží (s jeho postavami a nepřáteli jako ve hře).
func _enter(x: float, z: float) -> void:
	if is_instance_valid(game):
		game.free()
		await process_frame
	root.get_node("GameState").pending_world_sector = str(WorldTerrain.sectors()[WorldTerrain.sector_index_at(x, z)].name)
	game = load("res://scenes/main/world.tscn").instantiate()
	root.add_child(game)
	game._switching_sector = true      # chůze přes hranici nesmí vyměnit scénu pod měřením
	game.player.set_physics_process(false)
	for window: Node in game.windows:
		window.hide()
	_move(x, z)
	await process_frame


func _settle() -> void:
	var until: int = Time.get_ticks_msec() + 30000
	while (not game.terrain._queue.is_empty() or not game.terrain._tree_queue.is_empty() or game.terrain._job >= 0) and Time.get_ticks_msec() < until:
		await process_frame
	for i: int in 60:
		await process_frame


## Co stojí hlavní vlákno: postupně vypíná části a měří snímek znovu.
func _breakdown(vp: RID) -> void:
	game.get_node("World3D").visible = false
	await _measure("-svet", vp, 120, Callable())
	game.get_node("World3D").visible = true
	game.hud.visible = false
	await _measure("-hud", vp, 120, Callable())
	game.hud.visible = true
	game.process_mode = Node.PROCESS_MODE_DISABLED
	await _measure("-skripty", vp, 120, Callable())
	game.process_mode = Node.PROCESS_MODE_INHERIT


func _move(x: float, z: float) -> void:
	game.player.global_position = Vector3(x, WorldTerrain.height(x, z) + 0.05, z) + game.terrain.global_position


func _measure(label: String, vp: RID, frames: int, walk: Callable) -> void:
	var frame: Array[float] = []
	var cpu: Array[float] = []
	var gpu: Array[float] = []
	var logic: Array[float] = []
	var draws: int = 0
	var tris: int = 0
	var begin: int = Time.get_ticks_usec()
	while true:
		if walk.is_valid():
			if not walk.call((Time.get_ticks_usec() - begin) / 1000000.0):
				break
		elif frame.size() >= frames:
			break
		else:
			game.camera.yaw_degrees = frame.size() * 360.0 / frames
			game.camera._target_yaw = game.camera.yaw_degrees
		var t0: int = Time.get_ticks_usec()
		await process_frame
		frame.append((Time.get_ticks_usec() - t0) / 1000.0)
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu())
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		logic.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0 + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		draws = maxi(draws, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		tris = maxi(tris, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	var worst: Array[float] = frame.duplicate()
	for list: Array[float] in [frame, cpu, gpu, logic]:
		list.sort()
	worst.sort()
	print("%-9s snimek %6.2f / %6.2f / max %6.1f  kresleni CPU %5.2f  GPU %5.2f / %5.2f  logika %5.2f  volani %5d  troj. %7d  nad 33 ms: %d z %d" % [label,
		_at(frame, 0.5), _at(frame, 0.95), worst[-1], _at(cpu, 0.5), _at(gpu, 0.5), _at(gpu, 0.95), _at(logic, 0.5), draws, tris,
		worst.filter(func(v: float) -> bool: return v > 33.0).size(), worst.size()])


static func _at(list: Array[float], part: float) -> float:
	return list[mini(int(list.size() * part), list.size() - 1)]
