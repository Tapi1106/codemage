class_name WorldTerrain
extends Node3D
## D-223: jeden velký svět. Všechny regiony leží v data/maps/world.txt (tools/maps/world.py) a kreslí se po
## blocích 32×32 kolem hráče (stejný GridWorld jako dřív, jen s pohledem do sousedních bloků). Dál je hrubý terén,
## les z jednoduchých kuželů a dominanty (hrady, katedrály, mlýny), aby byl vidět celý kraj až k horám.
## Region, ve kterém hráč stojí, dodává hře data (postavy, úkoly, nepřátele) jako dřív – viz Game.world_mode.
## Terén přežívá přechody mezi regiony (WorldTerrain.kept), takže se nemusí stavět znovu.

const MAP := "res://data/maps/world.txt"
const HEIGHTS := "res://data/maps/world.heights"
const META := "res://data/maps/world.json"
const HARBOUR := "res://data/maps/world.harbour.json"
const SCENE := "res://scenes/main/world.tscn"
const CHUNK := 32
const LOD_TILE := 128
const LOD_STEP := 4
const LOD_DROP := 0.8        ## hrubý terén leží pod podrobným, takže se nikde nepřekrývají
## Kolik bloků podrobně a kolik jen s jednoduchým lesem se kreslí, určuje kvalita grafiky (GraphicsDetail:
## chunks, tree_chunks, trees). Bloky staví jedno vlákno na pozadí, hlavní vlákno je jen připojí do scény (D-264).
const TREES_PER_JOB := 6
## D-240, D-264: podrobné stromy a vzdálené kužely se střídají podle vzdálenosti každého stromu od kamery (dřív se celý
## blok přepnul skokem, když hráč přešel hranici bloku). Kužel vyroste těsně před vzdáleností `trees`, podrobný strom se
## zmenší těsně za ní (far_tree.gdshader, toon_core.gdshaderinc). Střed nepostaveného bloku je nejblíž (chunks + 1) × 32 − 16 m
## (144 m, na Výkon 112 m), takže podrobné stromy vždy zmizí dřív, než chybí.
const TREE_APPEAR_BAND := 12.0

static var kept: WorldTerrain
static var _rows := PackedStringArray()
static var _heights := PackedFloat32Array()
static var size := Vector2i.ZERO
static var meta: Dictionary = {}
static var bridges: Array = []              ## záznamy mostů (D-256)
static var bridge_cells: Dictionary = {}    ## {pole světa: záznam}
static var _bridge_chunks: Dictionary = {}  ## {blok: [index mostu]} – most může ležet přes hranice bloků
static var boats: Array = []                ## záznamy lodí (D-261), mola jsou mezi mosty
static var _boat_chunks: Dictionary = {}    ## {blok: [index lodě]}

var target: Node3D
var torch_energy := 2.2
var chunks := {}
var _bridge_nodes := {}       ## {index: Node3D}; most stojí, dokud je postavený aspoň jeden jeho blok
var _queue: Array[Vector2i] = []
var _center := Vector2i(-999, -999)
var _tree_lods := {}
var _tree_queue: Array[Vector2i] = []
var _detail := GraphicsDetail.level      ## kvalita, pro kterou je terén postavený
var _job := -1               ## úloha ve WorkerThreadPool, −1 = žádná
var _job_result := {}        ## {"chunk": klíč, "grid": GridWorld} nebo {"trees": {klíč: uzel}}
var _landmarks: Array = []   ## [{node, chunk}]
var _cone: ArrayMesh


static func load_data() -> bool:
	if not _rows.is_empty():
		return true
	if not FileAccess.file_exists(MAP) or not FileAccess.file_exists(META):
		return false
	meta = JSON.parse_string(FileAccess.get_file_as_string(META))
	_rows = FileAccess.get_file_as_string(MAP).replace("\r", "").strip_edges(false, true).split("\n")
	size = Vector2i(int(meta.size[0]), int(meta.size[1]))
	bridges = Bridges.read("world") + Bridges.read("world", "harbour")
	bridge_cells = Bridges.cells(bridges)
	_bridge_chunks.clear()
	for i in bridges.size():
		var r := Bridges.bounds(bridges[i])
		for z in range(floori(float(r.position.y) / CHUNK), floori(float(r.end.y - 1) / CHUNK) + 1):
			for x in range(floori(float(r.position.x) / CHUNK), floori(float(r.end.x - 1) / CHUNK) + 1):
				_bridge_chunks.get_or_add(Vector2i(x, z), []).append(i)
	var harbour: Variant = JSON.parse_string(FileAccess.get_file_as_string(HARBOUR)) if FileAccess.file_exists(HARBOUR) else null
	boats = harbour.boats if harbour is Dictionary else []
	_boat_chunks.clear()
	for i in boats.size():
		_boat_chunks.get_or_add(chunk_of(Vector3(boats[i].x, 0.0, boats[i].z)), []).append(i)
	var data := FileAccess.get_file_as_bytes(HEIGHTS)
	var w := data.decode_u16(4)
	var h := data.decode_u16(6)
	_heights.resize(w * h)
	for i in w * h:
		_heights[i] = data.decode_s16(8 + i * 2) / 100.0
	# Obojí čte i stavba bloků ve vedlejším vlákně, proto se nesmí načítat až tam.
	GridWorld.Bestiary.entry(char(GridWorld.Bestiary.FIRST_MARKER))
	_forge_rows = FileAccess.get_file_as_string("res://data/maps/memory_forge.txt").replace("\r", "").split("\n")
	return true


static func available() -> bool:
	return FileAccess.file_exists(MAP) and FileAccess.file_exists(META) and FileAccess.file_exists(HEIGHTS)


static func sectors() -> Array:
	load_data()
	return meta.get("sectors", [])


static func sector_named(name: String) -> Dictionary:
	for s: Dictionary in sectors():
		if s.name == name:
			return s
	return {}


static func has_sector_scene(scene: String) -> bool:
	return available() and not sector_named(scene.get_file().get_basename()).is_empty()


static func origin_of(sector: Dictionary) -> Vector3:
	return Vector3(float(sector.origin[0]), 0.0, float(sector.origin[1]))


## Vzdálenost bodu od obdélníku regionu (0 uvnitř).
static func distance_to_sector(sector: Dictionary, world_x: float, world_z: float) -> float:
	var ox := float(sector.origin[0])
	var oz := float(sector.origin[1])
	var dx := maxf(maxf(ox - world_x, world_x - (ox + float(sector.size[0]))), 0.0)
	var dz := maxf(maxf(oz - world_z, world_z - (oz + float(sector.size[1]))), 0.0)
	return Vector2(dx, dz).length()


## Region, ke kterému patří místo ve světě (nejbližší obdélník; v přírodě mezi regiony rozhoduje vzdálenost).
## current drží dosavadní region o 8 m déle, aby se na hranici území nepřepínalo sem a tam.
static func sector_index_at(world_x: float, world_z: float, current := -1) -> int:
	var list := sectors()
	var best := -1
	var best_d := INF
	for i in list.size():
		var d := distance_to_sector(list[i], world_x, world_z) - (8.0 if i == current else 0.0)
		if d < best_d:
			best_d = d
			best = i
	return best


static func tile_at(x: int, z: int) -> String:
	if z < 0 or z >= _rows.size() or x < 0 or x >= _rows[z].length():
		return "Y"
	return _rows[z][x]


## Láva teče jen tam, kde ji má mapa Paměťové výhně. Řeky, které k výhni přitekly z krajiny, jsou voda.
static var _forge_rows := PackedStringArray()
static func lava_at(x: int, z: int) -> bool:
	var forge := sector_named("memory_forge")
	if forge.is_empty():
		return false
	x -= int(forge.origin[0])
	z -= int(forge.origin[1])
	if x < 0 or z < 0 or x >= int(forge.size[0]) or z >= int(forge.size[1]):
		return false
	return z < _forge_rows.size() and x < _forge_rows[z].length() and _forge_rows[z][x] in ["~", "B"]


static func vertex_height(x: int, z: int) -> float:
	x = clampi(x, 0, size.x)
	z = clampi(z, 0, size.y)
	return _heights[z * (size.x + 1) + x]


static func height(x: float, z: float) -> float:
	var ix := floori(x)
	var iz := floori(z)
	var u := x - ix
	var v := z - iz
	var a := vertex_height(ix, iz)
	var c := vertex_height(ix + 1, iz + 1)
	if u >= v:
		return a + (vertex_height(ix + 1, iz) - a) * (u - v) + (c - a) * v
	return a + (vertex_height(ix, iz + 1) - a) * (v - u) + (c - a) * u


## Styl staveb a vody bloku: region (i jeho blízké okolí), jinak venkov v přírodě ("wild").
static func sector_name_at(world_x: float, world_z: float) -> String:
	var list := sectors()
	var index := sector_index_at(world_x, world_z)
	if index < 0 or distance_to_sector(list[index], world_x, world_z) > 24.0:
		return "wild"
	return str(list[index].name)


func _init() -> void:
	name = "WorldTerrain"
	add_to_group("world_terrain")
	load_data()
	Visual.load_models()
	_cone = _make_cone()
	_build_lod_ground()
	_build_landmarks()


## Hráčova poloha ve světě (terén je posunutý o počátek aktuálního regionu).
func world_position(node: Node3D) -> Vector3:
	return node.global_position - global_position


func _process(_delta: float) -> void:
	if not is_instance_valid(target) or not target.is_inside_tree():
		return
	if target.has_meta("adventure_save_position"):
		return      # hráč je v síni pod krajinou, okolí místa návratu musí zůstat postavené
	_update_window(world_position(target))
	if _job >= 0:
		if not WorkerThreadPool.is_task_completed(_job):
			return
		_finish_job()
	_start_job()


## Další práce pro vlákno: nejbližší chybějící blok, a když žádný není, vzdálený les.
func _start_job() -> void:
	while not _queue.is_empty() and chunks.has(_queue[0]):
		_queue.pop_front()
	if not _queue.is_empty():
		var key: Vector2i = _queue.pop_front()
		_job_result = {"chunk": key}
		_run(func() -> void: _job_result.grid = _make_chunk(key), "blok světa")
	elif not _tree_queue.is_empty():
		var keys: Array = _tree_queue.slice(0, TREES_PER_JOB)
		_tree_queue = _tree_queue.slice(TREES_PER_JOB)
		_job_result = {"trees": {}}
		_run(func() -> void:
			for tree_key: Vector2i in keys:
				_job_result.trees[tree_key] = _make_tree_lod(tree_key), "vzdálený les")


## Skutečné vykreslování smí tvořit sítě z více vláken najednou (vykreslovací server je má ve vláknově bezpečném
## seznamu a zbytek příkazů řadí do fronty). Náhradní vykreslování bez okna (testy) to v Godotu 4.7 neumí.
static func _threads() -> bool:
	return DisplayServer.get_name() != "headless"


func _run(work: Callable, title: String) -> void:
	if _threads():
		_job = WorkerThreadPool.add_task(work, false, title)
		return
	work.call()
	_finish_job()


## Počká na rozdělanou úlohu a výsledek připojí (nebo zahodí, když už ho není potřeba).
func _finish_job(keep := true) -> void:
	if _job_result.is_empty():
		return
	if _job >= 0:
		_serve_until(WorkerThreadPool.is_task_completed.bind(_job))
		WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1
	var made := _job_result
	_job_result = {}
	if made.has("chunk"):
		if keep and _in_window(made.chunk, int(GraphicsDetail.value("chunks")) + 1) and not chunks.has(made.chunk):
			_attach_chunk(made.chunk, made.grid)
		elif made.grid:
			made.grid.free()
		return
	for key: Vector2i in made.trees:
		if keep and _in_window(key, int(GraphicsDetail.value("tree_chunks")) + 2) and not _tree_lods.has(key):
			_attach_tree_lod(key, made.trees[key])
		elif made.trees[key]:
			made.trees[key].free()


## Hlavní vlákno čeká a přitom vyřizuje dotazy vlákna na vykreslovač. Kopie materiálu (Visual.vanishing) se ptá na
## parametry shaderu a odpověď dostane jen odsud; obyčejné čekání proto hru navždy zastavilo.
static func _serve_until(done: Callable) -> void:
	while not done.call():
		RenderingServer.force_sync()
		OS.delay_usec(100)


func _in_window(key: Vector2i, radius: int) -> bool:
	var d := (key - _center).abs()
	return maxi(d.x, d.y) <= radius


## Kvalita se mohla změnit, zatímco byl terén odpojený (aréna).
func _enter_tree() -> void:
	if _detail != GraphicsDetail.level:
		apply_detail()
		Visual.refit.call_deferred(get_tree())


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		_finish_job(false)


## Okamžitě postaví bloky kolem bodu (příchod do světa / načtení hry), ať hráč nestojí v prázdnu.
func ensure_around(world_pos: Vector3, radius := 2) -> void:
	_update_window(world_pos)
	_finish_job()
	for z in range(_center.y - radius, _center.y + radius + 1):
		for x in range(_center.x - radius, _center.x + radius + 1):
			_build(Vector2i(x, z))


## Spočítá count výsledků najednou na všech jádrech a počká na ně. Make nesmí nic načítat z disku.
static func in_parallel(count: int, make: Callable) -> Array:
	var results := []
	results.resize(count)
	if not _threads():
		for i in count:
			results[i] = make.call(i)
		return results
	var group := WorkerThreadPool.add_group_task(func(i: int) -> void: results[i] = make.call(i), count, -1, true, "příchod do světa")
	_serve_until(WorkerThreadPool.is_group_task_completed.bind(group))
	WorkerThreadPool.wait_for_group_task_completion(group)
	return results


## Kvalita grafiky se změnila: jiný dosah bloků, lesa a trávy bez nového načtení světa.
func apply_detail() -> void:
	_finish_job()
	_detail = GraphicsDetail.level
	for key: Vector2i in _tree_lods:
		if _tree_lods[key]:
			_fade_tree_lod(_tree_lods[key], chunks.has(key))
	_center = Vector2i(-999, -999)


static func chunk_of(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CHUNK), floori(p.z / CHUNK))


func _valid(key: Vector2i) -> bool:
	return key.x >= 0 and key.y >= 0 and key.x * CHUNK < size.x and key.y * CHUNK < size.y


func _update_window(world_pos: Vector3) -> void:
	var center := chunk_of(world_pos)
	if center == _center:
		return
	_center = center
	var near: int = GraphicsDetail.value("chunks")
	var far: int = GraphicsDetail.value("tree_chunks")
	_queue.clear()
	for z in range(center.y - near, center.y + near + 1):
		for x in range(center.x - near, center.x + near + 1):
			var key := Vector2i(x, z)
			if _valid(key) and not chunks.has(key):
				_queue.append(key)
	_queue.sort_custom(func(a: Vector2i, b: Vector2i): return a.distance_squared_to(center) < b.distance_squared_to(center))
	for key in chunks.keys():
		var d: Vector2i = (key - center).abs()
		if d.x > near + 1 or d.y > near + 1:
			chunks[key].queue_free()
			chunks.erase(key)
			_drop_bridges(key)
			_set_lod_visible(key, true)
	_tree_queue.clear()
	for z in range(center.y - far, center.y + far + 1):
		for x in range(center.x - far, center.x + far + 1):
			var key := Vector2i(x, z)
			if _valid(key) and not _tree_lods.has(key):
				_tree_queue.append(key)
	_tree_queue.sort_custom(func(a: Vector2i, b: Vector2i): return a.distance_squared_to(center) < b.distance_squared_to(center))
	for key in _tree_lods.keys():
		var d: Vector2i = (key - center).abs()
		if d.x > far + 2 or d.y > far + 2:
			if _tree_lods[key]:
				_tree_lods[key].queue_free()
			_tree_lods.erase(key)


func _build(key: Vector2i) -> void:
	if not chunks.has(key) and _valid(key):
		_attach_chunk(key, _make_chunk(key))


## Postaví blok mimo strom scény. Běží i ve vlákně na pozadí: čte jen neměnná data světa a sdílené slovníky
## (materiály, díly modelů) hlídá Visual.lock.
func _make_chunk(key: Vector2i) -> GridWorld:
	var offset := key * CHUNK
	var rows := PackedStringArray()
	for z in CHUNK:
		var row := ""
		for x in CHUNK:
			row += tile_at(offset.x + x, offset.y + z)
		rows.append(row)
	var grid := GridWorld.new()
	grid.name = "Chunk_%d_%d" % [key.x, key.y]
	grid.position = Vector3(offset.x, 0.0, offset.y)
	grid.style_name = sector_name_at(offset.x + CHUNK * 0.5, offset.y + CHUNK * 0.5)
	grid.torch_energy = torch_energy
	if grid.style_name in ["compiler_gate", "memory_forge"]:
		grid.ground_tint = Color("#b5a69c")
	grid.streamed_height = func(x: int, z: int): return vertex_height(offset.x + x, offset.y + z)
	grid.streamed_tile = func(x: int, z: int): return tile_at(offset.x + x, offset.y + z)
	grid.outside_height = func(x: float, z: float): return height(offset.x + x, offset.y + z)
	grid.in_world = true
	grid.bridge_cells = bridge_cells
	grid.bridge_offset = offset
	grid.load_text("\n".join(rows))
	return grid


func _attach_chunk(key: Vector2i, grid: GridWorld) -> void:
	add_child(grid)
	chunks[key] = grid
	for i: int in _bridge_chunks.get(key, []):
		if not _bridge_nodes.has(i):
			_bridge_nodes[i] = Bridges.build(bridges[i])
			add_child(_bridge_nodes[i])
	for i: int in _boat_chunks.get(key, []):
		_add_boat(grid, boats[i])
	_set_lod_visible(key, false)


## Loď patří bloku, ve kterém má střed; kůl na břehu stojí s ní.
static func _add_boat(grid: GridWorld, record: Dictionary) -> void:
	var boat := Boat.build(record)
	boat.place(grid.position)
	grid.add_child(boat)
	if record.get("stake", false):
		var stake := Visual.model("mooring_post", false)
		stake.position = Vector3(record.post[0], height(record.post[0], record.post[2]), record.post[2]) - grid.position
		grid.add_child(stake)


## Blok zmizel: odstraň mosty, ze kterých už nestojí žádný blok.
func _drop_bridges(key: Vector2i) -> void:
	for i: int in _bridge_chunks.get(key, []):
		if _bridge_nodes.has(i) and not chunks.keys().any(func(k: Vector2i): return i in _bridge_chunks.get(k, [])):
			_bridge_nodes[i].queue_free()
			_bridge_nodes.erase(i)


func _set_lod_visible(key: Vector2i, visible_lod: bool) -> void:
	if _tree_lods.has(key) and _tree_lods[key]:
		_fade_tree_lod(_tree_lods[key], not visible_lod)
	for mark: Dictionary in _landmarks:
		if mark.chunk == key:
			mark.node.visible = visible_lod


# ---------------------------------------------------------------- vzdálená krajina

## Barva hrubého terénu podle políčka (stejné tóny jako podrobný terén, les tmavší).
static func _lod_color(ch: String) -> Color:
	match ch:
		"~", "B":
			return Color("#2c6c80")
		"=", "+", "$":
			return Color("#8f7352")
		"c", "s", "#", "Q", "E", "D", "", "", "", "", "", "", "":
			return Color("#7c7468")
		"", "", "H", "J", "V":
			return Color("#8a4f3c")
		"T", "Y", "d", "k":
			return Color("#3d4a22")
		"A":
			return Color("#6e5a26")
		"R", "r":
			return Color("#77706a")
		"_":
			return Color("#c9aa78")
		"", "", "":
			return Color("#795037")
		"", "":
			return Color("#a39a48")
	return Color("#6b7a34")


func _build_lod_ground() -> void:
	var holder := Node3D.new()
	holder.name = "FarTerrain"
	add_child(holder)
	var material := Visual.far_material()
	# barvy z generátoru (tools/maps/world.py): průměr 4×4 polí, ať dálka nešumí
	var tex := load("res://data/maps/world_lod.png") as Texture2D
	var palette: Image = tex.get_image() if tex else null
	if palette and palette.is_compressed():
		palette.decompress()
	var tiles: Array[Vector2i] = []
	for tz in ceili(float(size.y) / LOD_TILE):
		for tx in ceili(float(size.x) / LOD_TILE):
			tiles.append(Vector2i(tx, tz) * LOD_TILE)
	for mesh: ArrayMesh in in_parallel(tiles.size(), func(i: int) -> ArrayMesh: return _make_lod_tile(tiles[i], palette)):
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(mi)


static func _make_lod_tile(origin: Vector2i, palette: Image) -> ArrayMesh:
	var cols := mini(LOD_TILE, size.x - origin.x) / LOD_STEP + 1
	var rows := mini(LOD_TILE, size.y - origin.y) / LOD_STEP + 1
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var index := PackedInt32Array()
	for j in rows:
		for i in cols:
			var x := origin.x + i * LOD_STEP
			var z := origin.y + j * LOD_STEP
			var y := vertex_height(x, z)
			verts.append(Vector3(x, y - LOD_DROP, z))
			var dx := vertex_height(x + LOD_STEP, z) - vertex_height(x - LOD_STEP, z)
			var dz := vertex_height(x, z + LOD_STEP) - vertex_height(x, z - LOD_STEP)
			normals.append(Vector3(-dx, 2.0 * LOD_STEP, -dz).normalized())
			var col := palette.get_pixel(mini(x / LOD_STEP, palette.get_width() - 1), mini(z / LOD_STEP, palette.get_height() - 1)) \
				if palette else _lod_color(tile_at(x, z))
			colors.append(col.srgb_to_linear())
	for j in rows - 1:
		for i in cols - 1:
			var a := j * cols + i
			index.append_array(PackedInt32Array([a, a + 1, a + cols + 1, a, a + cols + 1, a + cols]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Jednoduchý strom pro dálku: uzavřená koruna a kmen, jehličnan i listnáč v jedné síti (tvar vybírá far_tree.gdshader).
func _make_cone() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_lod_crown(st, 0.0, 1.2, 1.3, 3.5, 1.3)
	_lod_crown(st, 0.0, 0.85, 2.5, 4.7, 2.5)
	_lod_crown(st, 1.0, 1.05, 2.1, 3.25, 1.35)
	for shape: float in [0.0, 1.0]:
		for i in 3:
			var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 3.0) * 0.17
			var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / 3.0) * 0.17
			var up := Vector3.UP * 1.6
			for corners: Array in [[a, b, b + up], [a, b + up, a + up]]:
				_lod_face(st, corners, Vector3.UP * 0.8, Vector2(shape, 1.0))
	return st.commit()


## Vypuklá koruna: pětiúhelník ve výšce y, špička nahoře a střed dna (spodek je vidět z údolí, nesmí chybět).
func _lod_crown(st: SurfaceTool, shape: float, radius: float, y: float, top: float, bottom: float) -> void:
	var center := Vector3(0.0, (y + top) * 0.5, 0.0)
	for i in 5:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 5.0) * radius + Vector3.UP * y
		var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / 5.0) * radius + Vector3.UP * y
		_lod_face(st, [a, b, Vector3.UP * top], center, Vector2(shape, 0.0))
		_lod_face(st, [a, b, Vector3.UP * bottom], center, Vector2(shape, 0.0))


## Trojúhelník lícem ven od středu tělesa (Godot: líc = po směru hodinových ručiček).
static func _lod_face(st: SurfaceTool, corners: Array, center: Vector3, uv: Vector2) -> void:
	var a: Vector3 = corners[0]
	var b: Vector3 = corners[1]
	var c: Vector3 = corners[2]
	var normal := (b - a).cross(c - a).normalized()
	if normal.dot((a + b + c) / 3.0 - center) < 0.0:
		normal = -normal
	else:
		var swap := b
		b = c
		c = swap
	for v: Vector3 in [a, b, c]:
		st.set_color(Color.WHITE)
		st.set_normal(normal)
		st.set_uv(uv)
		st.add_vertex(v)


## Vzdálený les jednoho bloku; null, když tam žádný strom není. Běží ve vlákně na pozadí.
func _make_tree_lod(key: Vector2i) -> MultiMeshInstance3D:
	var offset := key * CHUNK
	var xforms: Array[Transform3D] = []
	var tints: Array[Color] = []
	var tile_of := func(a: int, b: int) -> String: return tile_at(a, b)
	for z in range(0, CHUNK, 2):
		for x in range(0, CHUNK, 2):
			var wx := offset.x + x
			var wz := offset.y + z
			var ch := tile_at(wx, wz)
			if ch not in ["T", "Y", "A", ""]:
				continue
			if GridWorld.tree_crowds_road(tile_of, wx, wz):
				continue
			var seed_value := wx * 31 + wz * 17
			var s := 0.75 + float(seed_value % 5) * 0.08
			var basis := Basis(Vector3.UP, float(seed_value % 360)).scaled(Vector3(s, s * (1.15 if ch == "Y" else 0.95), s))
			xforms.append(Transform3D(basis, Vector3(wx + 0.5, height(wx + 0.5, wz + 0.5), wz + 0.5)))
			var tint := Color("#2f4a26") if ch == "Y" else (Color("#b06a2a") if ch == "A" else Color("#4c6b2c"))
			tint = tint.srgb_to_linear()
			tint.a = 0.0 if ch == "Y" else 1.0      # tvar koruny pro far_tree.gdshader
			tints.append(tint)
	if xforms.is_empty():
		return null
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _cone
	mm.instance_count = xforms.size()
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
		mm.set_instance_color(i, tints[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi


func _attach_tree_lod(key: Vector2i, mmi: MultiMeshInstance3D) -> void:
	_tree_lods[key] = mmi
	if mmi:
		_fade_tree_lod(mmi, chunks.has(key))
		add_child(mmi)


## Kužely bloku s podrobnými stromy se objeví až v dálce, bez podrobného bloku jsou vidět vždy.
static func _fade_tree_lod(mmi: GeometryInstance3D, detailed: bool) -> void:
	mmi.material_override = _tree_material(detailed)
	mmi.visibility_range_begin = maxf(0.0, float(GraphicsDetail.value("trees")) - TREE_APPEAR_BAND - Visual.BATCH_REACH) if detailed else 0.0


static var _tree_mats: Array[ShaderMaterial] = [_make_tree_material(), _make_tree_material()]
static func _make_tree_material() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/far_tree.gdshader")
	return m


static func _tree_material(detailed: bool) -> ShaderMaterial:
	if detailed:
		_tree_mats[1].set_shader_parameter("appear", GraphicsDetail.value("trees"))
	return _tree_mats[int(detailed)]


## Dominanty viditelné z dálky (hrady, katedrály, radnice, mlýny, brány hradeb): postaví se jako blok 1×1.
func _build_landmarks() -> void:
	for entry in meta.get("landmarks", []):
		var x := int(entry[0])
		var z := int(entry[1])
		var grid := GridWorld.new()
		grid.position = Vector3(x, 0, z)
		grid.style_name = sector_name_at(x, z)
		grid.streamed_height = func(lx: int, lz: int): return vertex_height(x + lx, z + lz)
		grid.streamed_tile = func(lx: int, lz: int): return tile_at(x + lx, z + lz)
		grid.outside_height = func(lx: float, lz: float): return height(x + lx, z + lz)
		grid.in_world = true
		grid.bridge_offset = Vector2i(x, z)
		grid.load_text(tile_at(x, z))
		add_child(grid)
		_landmarks.append({"node": grid, "chunk": chunk_of(Vector3(x, 0, z))})


## Odpojí terén před výměnou scény a nechá ho pro další region (stejný svět, jiné postavy).
func detach() -> void:
	_finish_job()      # odpojený terén už by si výsledek nepřevzal
	if get_parent():
		get_parent().remove_child(self)
	kept = self
