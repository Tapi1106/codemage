extends SceneTree
## Kontrolní snímky modelů: 6 pohledů na každý model (podklad pro docs/ModelAudit.md).
## Godot --path game --resolution 640x360 -s tools/model_sheets.gd -- <výstupní složka> [jména,oddělená,čárkou | all]
## Potřebuje okno (ne --headless). Materiál bere z Visual.model() stejně jako hra, jen bez průhledu kolem hráče.
## Ukládá <složka>/<model>_<pohled>.png a <složka>/_info.json (rozměry, trojúhelníky, druh spodního pohledu).

const MODEL_DIR := "res://assets/models"
const EYE := 1.6
const SIDE_FOV := 40.0
const FP_FOV := 72.0          # Settings.first_person_fov
const UNDER_FOV := 70.0
const FIGURE := Vector3(0.5, 1.75, 0.3)
const WATER_MODELS: Array[String] = ["bridge", "jetty", "boat_", "ford_stones"]

var _world: Node3D
var _cam: Camera3D
var _sun: DirectionalLight3D
var _fill: DirectionalLight3D
var _ground: MeshInstance3D
var _figure: MeshInstance3D
var _out := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		printerr("použití: -s tools/model_sheets.gd -- <výstupní složka> [jména|all]")
		quit(1)
		return
	_out = args[0]
	var wanted: String = args[1] if args.size() > 1 else "all"
	var names: Array[String] = []
	if wanted == "all":
		for f: String in DirAccess.get_files_at(MODEL_DIR):
			if f.ends_with(".glb"):
				names.append(f.get_basename())
		names.sort()
	else:
		for n: String in wanted.split(",", false):
			if not ResourceLoader.exists("%s/%s.glb" % [MODEL_DIR, n]):
				printerr("neznámý model: ", n)
				quit(1)
				return
			names.append(n)
	DirAccess.make_dir_recursive_absolute(_out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await process_frame
	_build_stage()

	var info: Dictionary = {}
	var info_path := _out.path_join("_info.json")
	if FileAccess.file_exists(info_path):
		var old: Variant = JSON.parse_string(FileAccess.get_file_as_string(info_path))
		if old is Dictionary:
			info = old
	var done := 0
	for n: String in names:
		info[n] = await _shoot(n)
		done += 1
		print("[%d/%d] %s %s" % [done, names.size(), n, JSON.stringify(info[n])])
	var file := FileAccess.open(info_path, FileAccess.WRITE)
	file.store_string(JSON.stringify(info, "\t"))
	file.close()
	quit()


## Neutrální zem s metrovou mřížkou, denní obloha a slunce (stejné tónování jako game.gd).
func _build_stage() -> void:
	_world = Node3D.new()
	root.add_child(_world)
	var grade := LightGrade.new(Color("#7a6e98"), Color("#ffd29a"), Color("#a8643c"))
	var env := Environment.new()
	var sky_material := ProceduralSkyMaterial.new()
	# obloha záměrně sytě modrá: díra v modelu je na ní hned vidět
	sky_material.sky_top_color = Color("#4d8fd6")
	sky_material.sky_horizon_color = Color("#a9d4f5")
	sky_material.ground_horizon_color = Color("#a9d4f5")
	sky_material.ground_bottom_color = Color("#6fa6d8")
	sky_material.sky_curve = 0.16
	var sky := Sky.new()
	sky.sky_material = sky_material
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = grade.ambient
	env.ambient_light_energy = 0.6   # víc než ve hře, ať je čitelná i stinná strana
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.92
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.05
	env.adjustment_contrast = 1.10
	var we := WorldEnvironment.new()
	we.environment = env
	_world.add_child(we)

	_sun = DirectionalLight3D.new()
	_sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	_sun.rotation_degrees = Vector3(-38, -35, 0)
	_sun.light_color = grade.sun
	_sun.light_energy = 1.1
	_sun.shadow_enabled = true
	_sun.shadow_opacity = 0.85
	_sun.shadow_blur = 1.5
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_world.add_child(_sun)

	# přisvícení zdola jen pro spodní pohled, jinak je podhled skoro černý
	_fill = DirectionalLight3D.new()
	_fill.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	_fill.rotation_degrees = Vector3(55, 30, 0)
	_fill.light_energy = 0.55
	_fill.visible = false
	_world.add_child(_fill)

	var image := Image.create(32, 32, false, Image.FORMAT_RGB8)
	image.fill(Color("#8f9690"))
	for i in 32:
		image.set_pixel(i, 0, Color("#6c736e"))
		image.set_pixel(0, i, Color("#6c736e"))
	image.generate_mipmaps()
	var ground_material := StandardMaterial3D.new()
	ground_material.albedo_texture = ImageTexture.create_from_image(image)
	ground_material.uv1_triplanar = true
	ground_material.uv1_world_triplanar = true
	ground_material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	var plane := PlaneMesh.new()
	plane.size = Vector2(1200, 1200)
	_ground = MeshInstance3D.new()
	_ground.mesh = plane
	_ground.material_override = ground_material
	_world.add_child(_ground)

	var box := BoxMesh.new()
	box.size = FIGURE
	var grey := StandardMaterial3D.new()
	grey.albedo_color = Color("#b4b4b4")
	_figure = MeshInstance3D.new()
	_figure.mesh = box
	_figure.material_override = grey
	_world.add_child(_figure)

	_cam = Camera3D.new()
	_cam.near = 0.03
	_cam.far = 2000.0
	_world.add_child(_cam)
	_cam.current = true


func _shoot(model_name: String) -> Dictionary:
	var node := Visual.model(model_name, false)
	_world.add_child(node)
	var box := AABB()
	var first := true
	var colliders: Array = []   # [TriangleMesh, Transform3D, faces]
	var triangles := 0
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var xf: Transform3D = mi.global_transform
		var faces: PackedVector3Array = mi.mesh.get_faces()
		triangles += faces.size() / 3
		for v: Vector3 in faces:
			var p: Vector3 = xf * v
			if first:
				box = AABB(p, Vector3.ZERO)
				first = false
			else:
				box = box.expand(p)
		colliders.append([mi.mesh.generate_triangle_mesh(), xf, faces])

	var full_size := box.size
	var min_y := box.position.y
	# mosty, mola a lodě dostanou zem pod sebe (pilíře a kýly celé vidět); ostatní stojí na Y=0,
	# jejich spodní základy jsou stejně jako ve hře pod zemí
	var ground_y := 0.0
	for prefix: String in WATER_MODELS:
		if model_name.begins_with(prefix) and box.position.y < -0.05:
			ground_y = box.position.y - 0.02
	# díly zavěšené pod počátkem (pavučina, opěrná zeď) by jinak zmizely pod zemí
	if box.end.y < 0.2 and box.position.y < -0.2:
		ground_y = box.position.y - 0.02
	if model_name == "ford_stones":
		ground_y = -0.45                 # dno brodu; hlubší pata balvanů je ve hře pod dnem
	if box.position.y < ground_y:
		box = AABB(Vector3(box.position.x, ground_y, box.position.z), Vector3(box.size.x, box.end.y - ground_y, box.size.z))
	_ground.position.y = ground_y - 0.002
	# rozměry v _info.json jsou z celého modelu, záběr jen z viditelné části
	var center := box.get_center()
	var height := box.end.y - ground_y
	var small := maxf(box.size.x, maxf(box.size.y, box.size.z)) < 1.5

	# 1–4: strany
	_figure.position = Vector3(box.position.x - 0.55, ground_y + FIGURE.y * 0.5, box.end.z - FIGURE.z * 0.5)
	var views := [["1_front", 0.0], ["2_right", 90.0], ["3_back", 180.0], ["4_left", 270.0]]
	for view: Array in views:
		var corners: Array[Vector3] = []
		for i in 8:
			corners.append(box.get_endpoint(i))
		_figure.visible = view[0] == "1_front"
		var target := center
		if _figure.visible:
			var fig := AABB(_figure.position - FIGURE * 0.5, FIGURE)
			for i in 8:
				corners.append(fig.get_endpoint(i))
			target = box.merge(fig).get_center()
		_frame_side(corners, target, view[1], small, ground_y)
		await _save(model_name, view[0])
	_figure.visible = false

	# 5: zespodu
	var under := _under_view(box, colliders, ground_y, min_y)
	_ground.visible = under.ground
	_cam.fov = UNDER_FOV
	_cam.look_at_from_position(under.from, under.to, under.up)
	_sun.directional_shadow_max_distance = maxf(30.0, box.size.length() * 2.0)
	_fill.visible = true
	await _save(model_name, "5_under")
	_fill.visible = false
	_ground.visible = true

	# 6: první osoba před průčelím
	var distance := 2.5
	var eye_y := ground_y + EYE
	var look_y := ground_y + clampf(height * 0.55, 0.15, 2.3)
	if small:
		distance = clampf(height * 2.0, 1.1, 2.0)
	var from := Vector3(center.x, eye_y, box.end.z + distance)
	_cam.fov = FP_FOV
	_cam.look_at_from_position(from, Vector3(center.x, look_y, box.end.z), Vector3.UP)
	_sun.directional_shadow_max_distance = maxf(30.0, box.size.length() * 2.0)
	await _save(model_name, "6_fp")

	node.free()
	return {
		"size": [snappedf(full_size.x, 0.01), snappedf(full_size.y, 0.01), snappedf(full_size.z, 0.01)],
		"min_y": snappedf(min_y, 0.01),
		"triangles": triangles,
		"surface": Visual.prop_surface(model_name),
		"under": under.mode,
		"see_through": _see_through(box, colliders, ground_y),
	}


## Kamera mírně nad výškou očí; vzdálenost tak, aby se všechny rohy obálky vešly do záběru.
func _frame_side(corners: Array[Vector3], target: Vector3, yaw: float, small: bool, ground_y: float) -> void:
	var pitch := deg_to_rad(24.0 if small else 12.0)
	var y := deg_to_rad(yaw)
	var back := Vector3(sin(y) * cos(pitch), sin(pitch), cos(y) * cos(pitch))
	var forward := -back
	var right := forward.cross(Vector3.UP).normalized()
	var up := right.cross(forward)
	var size := root.get_visible_rect().size
	var tan_v := tan(deg_to_rad(SIDE_FOV) * 0.5)
	var tan_h := tan_v * size.x / size.y
	var dist := 0.3
	for c: Vector3 in corners:
		var p := c - target
		var depth := p.dot(forward)
		dist = maxf(dist, absf(p.dot(right)) / (tan_h * 0.92) - depth)
		dist = maxf(dist, absf(p.dot(up)) / (tan_v * 0.92) - depth)
	# kamera aspoň ve výšce očí (u drobností níž, ať nejsou jen tečka)
	var min_y := ground_y + (0.0 if small else EYE + 0.2)
	var pos := target + back * dist
	pos.y = maxf(pos.y, min_y)
	_cam.fov = SIDE_FOV
	_cam.look_at_from_position(pos, target, Vector3.UP)
	_sun.directional_shadow_max_distance = maxf(30.0, dist * 1.6)


## Najde pohled zdola: pod převisem (střecha, plachta, mostovka, koruna), jinak u drobností přímo zespodu
## bez země a u vysokých plných modelů od paty vzhůru.
func _under_view(box: AABB, colliders: Array, ground_y: float, min_y: float) -> Dictionary:
	var center := box.get_center()
	var best_score := 0.0
	var best_from := Vector3.ZERO
	var best_hit := 0.0
	var eye_y := ground_y + EYE
	if box.end.y > eye_y + 0.15:
		var steps := 14
		for ix in steps + 1:
			for iz in steps + 1:
				var p := Vector3(
					lerpf(box.position.x, box.end.x, (ix + 0.13) / (steps + 0.26)), eye_y,
					lerpf(box.position.z, box.end.z, (iz + 0.13) / (steps + 0.26)))
				var hit := _ray(colliders, p, Vector3.UP)
				if hit.is_empty() or hit.distance < 0.15 or _inside(colliders, p, box.size.length() + 1.0):
					continue
				var score := 1.0   # kolik z 9 paprsků má něco nad sebou
				for k in 8:
					var a := TAU * k / 8.0
					var q := p + Vector3(cos(a), 0.0, sin(a)) * 0.35
					if not _ray(colliders, q, Vector3.UP).is_empty():
						score += 1.0
				if score < 3.0:
					continue   # jen tyč nebo řetěz, ne převis
				# přednost má místo blíž k okraji (podhled a stěna naráz) a k průčelí
				var edge := minf(minf(p.x - box.position.x, box.end.x - p.x), minf(p.z - box.position.z, box.end.z - p.z))
				score -= edge * 0.6
				score += (p.z - center.z) / maxf(box.size.z, 0.1)
				if hit.back:
					score += 3.0   # díra v podhledu má na snímku být
				if score > best_score:
					best_score = score
					best_from = p
					best_hit = hit.distance
	if best_score > 0.0:
		var to_center := Vector3(center.x - best_from.x, 0.0, center.z - best_from.z)
		if to_center.length() < 0.05:
			to_center = Vector3(0, 0, -1)
		# téměř kolmo na podhled nad hlavou: stěna zůstane dole, díra ve střeše ukáže oblohu
		var reach := maxf(best_hit, 1.0)
		var to := best_from + Vector3.UP * reach + to_center.normalized() * reach * 0.2
		return {"mode": "pod převisem", "from": best_from, "to": to, "up": Vector3.UP, "ground": true}
	if box.end.y - ground_y < 2.0 or ground_y < 0.0:
		# drobnost: pohled přímo zespodu (zem skrytá) – ukáže, jestli má dno
		var radius := maxf(box.size.x, box.size.z) * 0.5 + 0.1
		var dist := maxf(radius / tan(deg_to_rad(UNDER_FOV) * 0.5) * 1.25, 0.35)
		# mělce zapuštěná drobnost (kámen, keř): kamera musí být až pod její patou, ne uvnitř
		var low := min_y if min_y > -1.0 else box.position.y
		var from := Vector3(center.x, low - dist, center.z + dist * 0.45)
		return {"mode": "zdola bez země", "from": from, "to": center, "up": Vector3.BACK * -1.0, "ground": false}
	var foot := Vector3(center.x + box.size.x * 0.25, eye_y, box.end.z + 0.35)
	return {"mode": "od paty vzhůru", "from": foot, "to": Vector3(center.x, box.end.y * 0.8, box.end.z - 0.3),
		"up": Vector3.UP, "ground": true}


## Kolik bodů pod převisem vidí nad sebou nejdřív rub plochy (ve hře se nekreslí → průhledná střecha).
## Vrací [počet takových, počet všech bodů s něčím nad hlavou].
func _see_through(box: AABB, colliders: Array, ground_y: float) -> Array:
	var holes := 0
	var total := 0
	var y := ground_y + EYE
	for ix in 40:
		for iz in 40:
			var p := Vector3(lerpf(box.position.x, box.end.x, (ix + 0.37) / 40.0), y,
				lerpf(box.position.z, box.end.z, (iz + 0.37) / 40.0))
			var hit := _ray(colliders, p, Vector3.UP)
			if hit.is_empty() or _inside(colliders, p, box.size.length() + 1.0):
				continue
			total += 1
			if hit.back:
				holes += 1
	return [holes, total]


## Nejbližší zásah paprsku: vzdálenost a zda jde o rub trojúhelníku.
func _ray(colliders: Array, from: Vector3, dir: Vector3) -> Dictionary:
	var result: Dictionary = {}
	for c: Array in colliders:
		var mesh: TriangleMesh = c[0]
		var xf: Transform3D = c[1]
		var inverse := xf.affine_inverse()
		var local_dir: Vector3 = (inverse.basis * dir).normalized()
		var hit: Dictionary = mesh.intersect_ray(inverse * from, local_dir)
		if hit.is_empty():
			continue
		var distance := from.distance_to(xf * (hit.position as Vector3))
		if result.is_empty() or distance < result.distance:
			var faces: PackedVector3Array = c[2]
			var i: int = hit.face_index * 3
			var normal := (faces[i + 2] - faces[i]).cross(faces[i + 1] - faces[i])
			var back := normal.dot(local_dir) > 0.0
			# oboustranná plocha bez tloušťky (plachta): paprsek může vrátit rub, i když líc leží ve stejném místě
			if back and _front_at(faces, inverse * from, local_dir, hit.position):
				back = false
			result = {"distance": distance, "back": back}
	return result


func _front_at(faces: PackedVector3Array, from: Vector3, dir: Vector3, at: Vector3) -> bool:
	for i in range(0, faces.size(), 3):
		if (faces[i + 2] - faces[i]).cross(faces[i + 1] - faces[i]).dot(dir) >= 0.0:
			continue
		var hit: Variant = Geometry3D.ray_intersects_triangle(from, dir, faces[i], faces[i + 1], faces[i + 2])
		if hit != null and (hit as Vector3).distance_to(at) < 0.003:
			return true
	return false


## Bod uzavřený v tělese: zvenku k němu z žádného směru (nanejvýš z jednoho) nevede volná cesta.
## Test rubů nestačí – vnitřek domu má i lícové plochy (trámy, rámy).
func _inside(colliders: Array, p: Vector3, reach: float) -> bool:
	var free := 0
	for k in 16:
		var a := TAU * (k + 0.5) / 16.0
		var dir := Vector3(cos(a), 0.0, sin(a))
		var hit := _ray(colliders, p + dir * reach, -dir)
		if hit.is_empty() or hit.distance > reach:
			free += 1
	return free < 3


func _save(model_name: String, view: String) -> void:
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s_%s.png" % [_out, model_name, view])
