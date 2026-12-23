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
const RADIUS := 4            ## bloky v plném detailu kolem hráče (±4 → 288 m čtverec)
const TREE_LOD_RADIUS := 14  ## vzdálené lesy (kužely) do ~450 m
const LOD_TILE := 128
const LOD_STEP := 4
const LOD_DROP := 0.8        ## hrubý terén leží pod podrobným, takže se nikde nepřekrývají
const BUILD_BUDGET_MS := 7.0
## D-240: podrobné stromy a vzdálené kužely se prolínají podle vzdálenosti od kamery (dřív se celý blok
## přepnul skokem, když hráč přešel hranici bloku). Podrobné stromy mizí mezi TREE_FADE_END a +MARGIN, kužely
## se objevují už o MARGIN dřív (krátké překrytí je lepší než díra). Nepostavený blok je nejblíž 5 × 32 − 16 =
## 144 m, takže podrobné stromy vždy zmizí dřív, než chybí.
const TREE_FADE_END := 110.0
const TREE_FADE_MARGIN := 20.0
const TREE_BATCHES := ["Batch_tree_", "Batch_autumn_tree_", "Batch_conifer_"]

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
	if _forge_rows.is_empty():
		_forge_rows = FileAccess.get_file_as_string("res://data/maps/memory_forge.txt").replace("\r", "").split("\n")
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
	_cone = _make_cone()
	_build_lod_ground()
	_build_landmarks()


## Hráčova poloha ve světě (terén je posunutý o počátek aktuálního regionu).
func world_position(node: Node3D) -> Vector3:
	return node.global_position - global_position


func _process(_delta: float) -> void:
	if not is_instance_valid(target) or not target.is_inside_tree():
		return
	_update_window(world_position(target))
	var start := Time.get_ticks_msec()
	while not _queue.is_empty() and Time.get_ticks_msec() - start < BUILD_BUDGET_MS:
		_build(_queue.pop_front())
	var trees := 0
	while not _tree_queue.is_empty() and trees < 3:
		_build_tree_lod(_tree_queue.pop_front())
		trees += 1


## Okamžitě postaví bloky kolem bodu (příchod do světa / načtení hry), ať hráč nestojí v prázdnu.
func ensure_around(world_pos: Vector3, radius := 2) -> void:
	var c := chunk_of(world_pos)
	for z in range(c.y - radius, c.y + radius + 1):
		for x in range(c.x - radius, c.x + radius + 1):
			_build(Vector2i(x, z))
	_update_window(world_pos)


static func chunk_of(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CHUNK), floori(p.z / CHUNK))


func _valid(key: Vector2i) -> bool:
	return key.x >= 0 and key.y >= 0 and key.x * CHUNK < size.x and key.y * CHUNK < size.y


func _update_window(world_pos: Vector3) -> void:
	var center := chunk_of(world_pos)
	if center == _center:
		return
	_center = center
	_queue.clear()
	for z in range(center.y - RADIUS, center.y + RADIUS + 1):
		for x in range(center.x - RADIUS, center.x + RADIUS + 1):
			var key := Vector2i(x, z)
			if _valid(key) and not chunks.has(key):
				_queue.append(key)
	_queue.sort_custom(func(a: Vector2i, b: Vector2i): return a.distance_squared_to(center) < b.distance_squared_to(center))
	for key in chunks.keys():
		var d: Vector2i = (key - center).abs()
		if d.x > RADIUS + 1 or d.y > RADIUS + 1:
			chunks[key].queue_free()
			chunks.erase(key)
			_drop_bridges(key)
			_set_lod_visible(key, true)
	_tree_queue.clear()
	for z in range(center.y - TREE_LOD_RADIUS, center.y + TREE_LOD_RADIUS + 1):
		for x in range(center.x - TREE_LOD_RADIUS, center.x + TREE_LOD_RADIUS + 1):
			var key := Vector2i(x, z)
			if _valid(key) and not _tree_lods.has(key):
				_tree_queue.append(key)
	_tree_queue.sort_custom(func(a: Vector2i, b: Vector2i): return a.distance_squared_to(center) < b.distance_squared_to(center))
	for key in _tree_lods.keys():
		var d: Vector2i = (key - center).abs()
		if d.x > TREE_LOD_RADIUS + 2 or d.y > TREE_LOD_RADIUS + 2:
			if _tree_lods[key]:
				_tree_lods[key].queue_free()
			_tree_lods.erase(key)


func _build(key: Vector2i) -> void:
	if chunks.has(key) or not _valid(key):
		return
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
	for child in grid.get_children():
		if child is MultiMeshInstance3D and TREE_BATCHES.any(func(prefix: String): return child.name.begins_with(prefix)):
			child.visibility_range_end = TREE_FADE_END
			child.visibility_range_end_margin = TREE_FADE_MARGIN
			child.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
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
	var material := Visual.world_material(0, 0.25, Color(0, 0, 0, 0), false).duplicate() as ShaderMaterial
	material.set_shader_parameter("near_cut", 60.0)
	# barvy z generátoru (tools/maps/world.py): průměr 4×4 polí, ať dálka nešumí
	var tex := load("res://data/maps/world_lod.png") as Texture2D
	var palette: Image = tex.get_image() if tex else null
	if palette and palette.is_compressed():
		palette.decompress()
	for tz in ceili(float(size.y) / LOD_TILE):
		for tx in ceili(float(size.x) / LOD_TILE):
			var x0 := tx * LOD_TILE
			var z0 := tz * LOD_TILE
			var cols := mini(LOD_TILE, size.x - x0) / LOD_STEP + 1
			var rows := mini(LOD_TILE, size.y - z0) / LOD_STEP + 1
			var verts := PackedVector3Array()
			var normals := PackedVector3Array()
			var colors := PackedColorArray()
			var index := PackedInt32Array()
			for j in rows:
				for i in cols:
					var x := x0 + i * LOD_STEP
					var z := z0 + j * LOD_STEP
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
			var mi := MeshInstance3D.new()
			mi.mesh = mesh
			mi.material_override = material
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(mi)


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


func _build_tree_lod(key: Vector2i) -> void:
	if _tree_lods.has(key) or not _valid(key):
		return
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
		_tree_lods[key] = null
		return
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
	mmi.material_override = _tree_material()
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fade_tree_lod(mmi, chunks.has(key))
	add_child(mmi)
	_tree_lods[key] = mmi


## Kužely bloku s podrobnými stromy se objeví až v dálce (prolnutí), bez podrobného bloku jsou vidět vždy.
static func _fade_tree_lod(mmi: GeometryInstance3D, detailed: bool) -> void:
	mmi.visibility_range_begin = TREE_FADE_END - TREE_FADE_MARGIN if detailed else 0.0
	mmi.visibility_range_begin_margin = TREE_FADE_MARGIN if detailed else 0.0
	mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF


static var _tree_mat: ShaderMaterial
static func _tree_material() -> ShaderMaterial:
	if _tree_mat == null:
		_tree_mat = ShaderMaterial.new()
		_tree_mat.shader = preload("res://shaders/far_tree.gdshader")
	return _tree_mat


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
	if get_parent():
		get_parent().remove_child(self)
	kept = self
