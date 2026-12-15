extends SceneTree
## D-232: průlet jedním světem pro pozadí hlavní nabídky (menu je vlevo, záběry míří doprava).
## Zachytí syrové snímky po záběrech: godot --path game --resolution 1920x1080 --fixed-fps 30 -s tools/world_flythrough.gd -- <složka>
## Video složí tools/art/build_menu_flythrough.py --world --frames-dir <složka>.

const FRAMES := 150
const SIZE := Vector2i(1920, 1080)   ## D-233: plné HD – menu běží přes celou obrazovku
const SUBJECT_RIGHT := 0.17   ## posun pohledu, aby hlavní motiv ležel v pravé části obrazu

var _terrain: WorldTerrain
var _camera: Camera3D
var _focus: Node3D
var _view: SubViewport


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	# vlastní plátno v plném HD (okno může být menší než obrazovka – na Windows ho zmenší hlavní panel)
	_view = SubViewport.new()
	_view.size = SIZE
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	WorldTerrain.load_data()
	var stage := Node3D.new()
	_view.add_child(stage)
	_build_light(stage)
	_terrain = WorldTerrain.new()
	_focus = Node3D.new()
	stage.add_child(_focus)
	_terrain.target = _focus
	stage.add_child(_terrain)
	_camera = Camera3D.new()
	_camera.fov = 52.0
	_camera.far = 1400.0
	stage.add_child(_camera)
	_camera.current = true
	var shots := _shots()
	var args := OS.get_cmdline_user_args()
	if args.size() > 1 and args[1].begins_with("shot="):   # jeden záběr na proces (méně paměti, snadné opakování)
		var only := int(args[1].substr(5))
		var ok: bool = await _capture(folder, only, shots[only])
		quit(0 if ok else 1)
		return
	if args.size() > 1:   # náhled: první a poslední snímek každého záběru jako PNG
		for i in shots.size():
			for t in [0.0, 1.0]:
				_place(shots[i], t)
				for k in 30:
					await process_frame
				await RenderingServer.frame_post_draw
				_view.get_texture().get_image().save_png(folder.path_join("preview_%02d_%d.png" % [i, int(t)]))
		quit()
		return
	for i in shots.size():
		if not await _capture(folder, i, shots[i]):
			quit(1)
			return
	quit()


func _sector(name: String) -> Dictionary:
	return WorldTerrain.sector_named(name)


func _at(name: String, x: float, z: float, lift := 0.0) -> Vector3:
	var s := _sector(name)
	var wx := float(s.origin[0]) + x
	var wz := float(s.origin[1]) + z
	return Vector3(wx, WorldTerrain.height(wx, wz) + lift, wz)


func _shots() -> Array:
	var center := Vector3(WorldTerrain.size.x * 0.5, 0, WorldTerrain.size.y * 0.5)
	center.y = WorldTerrain.height(center.x, center.z)
	return [
		# [kamera od, kamera do, cíl od, cíl do]
		[_at("village", -110, 190, 38), _at("village", -40, 140, 24), _at("village", 70, 50, 4), _at("village", 75, 45, 4)],
		[_at("city", 170, 420, 32), _at("city", 165, 330, 40), _at("city", 206, 192, 16), _at("city", 200, 190, 16)],
		[_at("citadel", -170, 330, 90), _at("citadel", -60, 380, 80), _at("citadel", 150, 206, 22), _at("citadel", 150, 206, 22)],
		[_at("mountains", 220, 170, 110), _at("mountains", 170, 220, 95), _at("mountains", 40, 40, 20), _at("mountains", 30, 30, 20)],
		[_at("headers_city", -160, 360, 55), _at("headers_city", -60, 330, 45), _at("headers_city", 215, 214, 10), _at("headers_city", 200, 214, 10)],
		[_at("court", -120, 160, 45), _at("court", -40, 140, 30), _at("court", 64, 48, 4), _at("court", 64, 48, 4)],
		[center + Vector3(-260, 90, 300), center + Vector3(-200, 190, 380), center + Vector3(0, 0, -40), center + Vector3(0, 0, -100)],
	]


func _capture(folder: String, index: int, shot: Array) -> bool:
	var frame_file := FileAccess.open(folder.path_join("shot_%02d.rgb" % index), FileAccess.WRITE)
	if frame_file == null:
		push_error("Cannot open capture %d" % index)
		return false
	# předehřátí: bloky terénu a vzdálené lesy kolem začátku záběru
	_place(shot, 0.0)
	for i in 40:
		await process_frame
	for frame in FRAMES:
		var t := float(frame) / float(FRAMES - 1)
		_place(shot, t * t * (3.0 - 2.0 * t) * 0.85 + t * 0.15)
		await RenderingServer.frame_post_draw
		var image := _view.get_texture().get_image()
		if image.get_size() != SIZE:
			push_error("Unexpected capture size: " + str(image.get_size()))
			return false
		image.convert(Image.FORMAT_RGB8)
		frame_file.store_buffer(image.get_data())
	frame_file.close()
	print("Captured shot ", index)
	return true


func _place(shot: Array, t: float) -> void:
	var from: Vector3 = (shot[0] as Vector3).lerp(shot[1], t)
	var aim: Vector3 = (shot[2] as Vector3).lerp(shot[3], t)
	_focus.global_position = Vector3(from.x, 0, from.z).lerp(Vector3(aim.x, 0, aim.z), 0.35)
	_terrain.ensure_around(_focus.global_position, 7)
	_camera.global_position = from
	_camera.look_at(aim)
	_camera.h_offset = -SUBJECT_RIGHT * from.distance_to(aim) * 0.55


func _build_light(parent: Node3D) -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("#5d8fc7")
	sky_material.sky_horizon_color = Color("#e9d3b2")
	sky_material.ground_horizon_color = Color("#e9d3b2")
	sky_material.ground_bottom_color = Color("#d8c7a8")
	sky_material.sun_angle_max = 25.0
	sky.sky_material = sky_material
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.95
	env.fog_enabled = true
	env.fog_light_color = Color("#c9d3dc")
	env.fog_density = 0.0011
	env.fog_aerial_perspective = 0.3
	env.fog_sky_affect = 0.1
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	env.adjustment_contrast = 1.06
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-34, -55, 0)
	sun.light_color = Color("#ffe1b0")
	sun.light_energy = 1.05
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 220.0
	parent.add_child(sun)
