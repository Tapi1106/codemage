extends RefCounted
## Kontrola spodků všech staveb světa proti povrchu terénu. Stavby a jejich transformace bere přímo ze hry:
## bloky staví WorldTerrain._build a dominanty WorldTerrain._build_landmarks. Sdílí ji test_foundations.gd
## a tools/foundation_check.gd.
##
## Spodek modelu se čte z .glb: hranoly pod zemí dají obrys a hloubku základu, zbylé vrcholy do 6 cm nad
## počátkem části bez základu. Terén je po částech rovinný, takže vzorky po 0,45 m a v bodech mřížky stačí.

const CHUNK := WorldTerrain.CHUNK
const STEP := 0.45                ## rozestup vzorků ve světě
const NEAR := 0.06                ## výška nad počátkem, do které patří obrys u země
const HANG_TOL := 0.05
const HANG_TOL_LOOSE := 0.08
const EXPOSED_MAX := 1.0
const PASSAGE := Vector2(0.65, 1.0)   ## polovina šířky a hloubky průchodu brány

const LARGE := ["grand_castle", "cathedral"]
const BUILDINGS := ["castle_wall", "tower", "gate", "gate_open", "gatehouse", "house_thatch", "house_shingle", "khouse",
	"town_house", "town_church", "town_hall", "tavern", "smithy", "barn", "windmill", "watermill", "keep",
	"royal_castle", "city_arcade"]
const DOORS := ["house_thatch", "house_shingle", "khouse", "town_house", "town_church", "town_hall", "tavern",
	"smithy", "barn", "windmill", "watermill", "keep", "royal_castle", "cathedral", "grand_castle"]
const HANGING := ["chains", "cobweb", "torch", "riverboat", "sailboat", "boat_", "bridge"]
const IN_WATER := ["bridge", "pier", "watermill", "sailboat", "riverboat", "boat_", "ford"]
const GATES := ["gate", "gate_open", "gatehouse"]

const TITLES := {
	"a": "(a) MEZERA – spodek nad terénem",
	"b": "(b) MALÁ REZERVA – základ končí mělko pod terénem (hodnota = rezerva)",
	"c": "(c) ODKRYTO – základ vystupuje přes 1 m",
	"c_info": "(c-info) ODKRYTO u hradeb a věží",
	"d": "(d) DVEŘE – terén před dveřmi proti patě domu (+ zasypané, − visící)",
	"e": "(e) MEZERA na hrubém terénu (dominanty z dálky)",
	"e_info": "(e-info) ODKRYTO na hrubém terénu",
	"f_water": "(f) VODA – obrys nad vodou (hodnota = m²)",
	"f_gate": "(f) BRÁNA – obrys v průchodu brány (hodnota = m²)",
	"f_road": "(f-info) CESTA – velká stavba zasahuje do cesty (hodnota = m²)",
}

var findings: Array[Dictionary] = []   ## {cat, kind, model, x, z, value, region}
var instances := 0
var build_ms := 0
var check_ms := 0
var _models := {}                      ## {model: popis spodku}
var _loose: PackedStringArray = []
var _terrain: WorldTerrain
var _probe: GridWorld                  ## jen ground_char() nad mapou světa
var _water := {}                       ## {pole: bool}
var _beds := {}                        ## {pole: PackedVector3Array trojúhelníků dna}
var _bedded := {}                      ## {blok: true}
var _gates: Array[Dictionary] = []
var _near_cells := {}                  ## {buňka 8 m: [[model, transformace]]}


func _init() -> void:
	_loose = loose_prefixes()
	WorldTerrain.load_data()
	_probe = GridWorld.new()
	_probe.streamed_tile = func(x: int, z: int) -> String: return WorldTerrain.tile_at(x, z)


## Výjimky bez základu přímo z generátoru modelů.
static func loose_prefixes() -> PackedStringArray:
	var path := ProjectSettings.globalize_path("res://").path_join("../tools/art/lowpoly.py")
	var text := FileAccess.get_file_as_string(path)
	var from := text.find("LOOSE = {")
	var block := text.substr(from, text.find("\n}", from) - from)
	var regex := RegEx.create_from_string("\"([a-z_]+)\"\\s*:")
	var out := PackedStringArray()
	for hit in regex.search_all(block):
		out.append(hit.get_string(1))
	return out


static func _starts(model: String, prefixes: Array) -> bool:
	return prefixes.any(func(p: String) -> bool: return model.begins_with(p))


static func kind_of(model: String) -> String:
	var regex := RegEx.create_from_string("(_(river|rural|slate|white))?(_\\d+)?$")
	return regex.sub(model, "")


func is_loose(model: String) -> bool:
	return _starts(model, Array(_loose))


## Kam až musí sahat vrcholy modelu (kladné číslo pod počátkem).
static func required_depth(model: String) -> float:
	var kind := kind_of(model)
	return 11.9 if kind in LARGE else (7.9 if kind in BUILDINGS else 2.9)


func run() -> void:
	findings.clear()
	instances = 0
	_terrain = WorldTerrain.new()
	for mark: Dictionary in _terrain._landmarks:
		_collect(mark.node, true)
	for cz in ceili(float(WorldTerrain.size.y) / CHUNK):
		for cx in ceili(float(WorldTerrain.size.x) / CHUNK):
			_chunk(Vector2i(cx, cz))
	_check_passages()
	_terrain.free()
	_probe.free()
	findings.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _severity(a) > _severity(b))


static func _severity(f: Dictionary) -> float:
	var value: float = f.value
	return -value if f.cat == "b" else absf(value)


func _chunk(key: Vector2i) -> void:
	var any := false
	for z in CHUNK:
		for x in CHUNK:
			if GridWorld.OBJECTS.has(WorldTerrain.tile_at(key.x * CHUNK + x, key.y * CHUNK + z)):
				any = true
				break
		if any:
			break
	if not any:
		return
	var started := Time.get_ticks_msec()
	_terrain._build(key)
	var grid: GridWorld = _terrain.chunks[key]
	var built := Time.get_ticks_msec()
	_take_bed(key, grid)
	_collect(grid, false)
	check_ms += Time.get_ticks_msec() - built
	_drop(key)
	build_ms += Time.get_ticks_msec() - started


func _drop(key: Vector2i) -> void:
	_terrain.chunks[key].free()
	_terrain.chunks.erase(key)
	for i in _terrain._bridge_nodes.keys():
		_terrain._bridge_nodes[i].free()
	_terrain._bridge_nodes.clear()


## Dávky i samostatné uzly s modelem jednoho bloku.
func _collect(grid: GridWorld, far: bool) -> void:
	var origin := Transform3D(Basis.IDENTITY, grid.position)
	for model: String in grid._batches:
		for list: Array in grid._batches[model].values():
			for xf: Transform3D in list:
				_instance(model, origin * xf, far)
	for child in grid.get_children():
		var path: String = child.scene_file_path
		if child is Node3D and path.begins_with("res://assets/models/"):
			_instance(path.get_file().get_basename(), origin * (child as Node3D).transform, far)


# ---------------------------------------------------------------- spodek modelu

func model_info(model: String) -> Dictionary:
	if _models.has(model):
		return _models[model]
	var root: Node3D = (load("res://assets/models/%s.glb" % model) as PackedScene).instantiate()
	var verts := PackedVector3Array()
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var xf := GridWorld._relative_transform(root, mi)
		for s in mi.mesh.get_surface_count():
			var arrays := mi.mesh.surface_get_arrays(s)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var index: Variant = arrays[Mesh.ARRAY_INDEX]
			if index == null or (index as PackedInt32Array).is_empty():
				for p in points:
					verts.append(xf * p)
			else:
				for i: int in index as PackedInt32Array:
					verts.append(xf * points[i])
	root.free()

	var low := 0.0
	var lowest := INF
	for p in verts:
		lowest = minf(lowest, p.y)
	low = minf(0.0, lowest)
	var parts: Array[Dictionary] = []
	var founded: Array[Dictionary] = []
	var groups := _components(verts)
	if model == "watermill":      # kolo visí na hřídeli, do vody jen sahá
		groups = groups.filter(func(group: PackedVector3Array) -> bool:
			return Array(group).any(func(p: Vector3) -> bool: return p.y < -2.0))
	# 1) hranoly základu: obrys jejich spodních vrcholů
	for group: PackedVector3Array in groups:
		var bottom := INF
		for p in group:
			bottom = minf(bottom, p.y)
		if bottom >= -0.2:
			continue
		var ring := PackedVector2Array()
		for p in group:
			if p.y < bottom + 0.01:
				ring.append(Vector2(p.x, p.z))
		founded.append({"ring": _hull(ring), "bottom": bottom, "founded": true})
	parts.append_array(founded)
	# 2) co sahá k zemi a žádný základ pod sebou nemá
	for group: PackedVector3Array in groups:
		var ring := PackedVector2Array()
		var bottom := INF
		for p in group:
			if p.y <= NEAR and p.y >= -0.2 and not founded.any(func(f: Dictionary) -> bool: return _covers(f.ring, Vector2(p.x, p.z), 0.03)):
				ring.append(Vector2(p.x, p.z))
				bottom = minf(bottom, p.y)
		if not ring.is_empty():
			parts.append({"ring": _hull(ring), "bottom": bottom, "founded": false})
	# 3) model celý nad zemí
	if parts.is_empty() and not verts.is_empty():
		var ring := PackedVector2Array()
		for p in verts:
			if p.y < lowest + 0.05:
				ring.append(Vector2(p.x, p.z))
		parts.append({"ring": _hull(ring), "bottom": lowest, "founded": false})
	var info := {"parts": parts, "lowest": low}
	if kind_of(model) in DOORS:
		info.door = _door(verts)
	_models[model] = info
	return info


## Souvislé části modelu, které sahají k zemi (spojené společnými vrcholy trojúhelníků).
func _components(verts: PackedVector3Array) -> Array:
	var ids := {}
	var parent := PackedInt32Array()
	var points := PackedVector3Array()
	var find := func(i: int) -> int:
		var at := i
		while parent[at] != at:
			at = parent[at]
		return at
	for t in range(0, verts.size(), 3):
		if minf(verts[t].y, minf(verts[t + 1].y, verts[t + 2].y)) > NEAR:
			continue
		var first := -1
		for k in 3:
			var key := Vector3i((verts[t + k] * 2000.0).round())
			if not ids.has(key):
				ids[key] = points.size()
				parent.append(points.size())
				points.append(verts[t + k])
			var root: int = find.call(int(ids[key]))
			if first < 0:
				first = root
			elif root != first:
				parent[root] = first
	var groups := {}
	for i in points.size():
		var root: int = find.call(i)
		if not groups.has(root):
			groups[root] = PackedVector3Array()
		groups[root].append(points[i])
	return groups.values()


static func _hull(points: PackedVector2Array) -> PackedVector2Array:
	var hull := Geometry2D.convex_hull(points)
	if hull.size() > 1:
		hull.remove_at(hull.size() - 1)
	return hull if hull.size() >= 3 else points


static func _covers(ring: PackedVector2Array, p: Vector2, margin: float) -> bool:
	if ring.size() < 3:
		return false
	if Geometry2D.is_point_in_polygon(p, ring):
		return true
	for i in ring.size():
		if p.distance_to(Geometry2D.get_closest_point_to_segment(p, ring[i], ring[(i + 1) % ring.size()])) <= margin:
			return true
	return false


## Nejpřednější dveře modelu (deska dveří z lowpoly: stěna k +Z, 0,73–0,96 × 1,87–2,01 m), jinak střed průčelí.
static func _door(verts: PackedVector3Array) -> Vector3:
	var best := Vector3(0, 0, -INF)
	var front := -INF
	for t in range(0, verts.size(), 3):
		var a := verts[t]
		var b := verts[t + 1]
		var c := verts[t + 2]
		for p: Vector3 in [a, b, c]:
			if p.y >= 0.0 and p.y <= 2.0:
				front = maxf(front, p.z)
		if absf(a.z - b.z) > 0.001 or absf(a.z - c.z) > 0.001:
			continue
		if (c - a).cross(b - a).z <= 0.0:      # Godot: líc = po směru hodinových ručiček
			continue
		var from := a.min(b).min(c)
		var span := a.max(b).max(c) - from
		if span.x > 0.73 and span.x < 0.96 and span.y > 1.87 and span.y < 2.01 and a.z > best.z:
			best = Vector3(from.x + span.x * 0.5, from.y, a.z)
	return best if best.z > -INF else Vector3(0, 0, front)


# ---------------------------------------------------------------- povrch terénu

func _is_water(cell: Vector2i) -> bool:
	var known: Variant = _water.get(cell)
	if known == null:
		known = _probe.ground_char(cell.x, cell.y) == "~"
		_water[cell] = known
	return known


## Viditelné dno řek: hra ho snižuje pod výškovou mapu, proto se čte z meshe postaveného bloku.
func _take_bed(key: Vector2i, grid: GridWorld) -> void:
	if _bedded.has(key):
		return
	_bedded[key] = true
	var verts := PackedVector3Array()
	for node in grid.get_children():      # osvětlený blok má zem ve více dílech
		if node is MeshInstance3D and node.material_override == Visual.ground_material():
			verts.append_array(node.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX])
	var offset := Vector3(grid.position.x, 0, grid.position.z)
	for t in range(0, verts.size(), 3):
		var mid := (verts[t] + verts[t + 1] + verts[t + 2]) / 3.0 + offset
		var cell := Vector2i(floori(mid.x), floori(mid.z))
		if _is_water(cell):
			if not _beds.has(cell):
				_beds[cell] = PackedVector3Array()
			_beds[cell].append_array(PackedVector3Array([verts[t] + offset, verts[t + 1] + offset, verts[t + 2] + offset]))


func ground(x: float, z: float) -> float:
	var height := WorldTerrain.height(x, z)
	var cell := Vector2i(floori(x), floori(z))
	if not _is_water(cell):
		return height
	var key := Vector2i(cell.x / CHUNK, cell.y / CHUNK)
	if not _bedded.has(key) and _terrain._valid(key):
		_terrain._build(key)
		_take_bed(key, _terrain.chunks[key])
		_drop(key)
	var tris: PackedVector3Array = _beds.get(cell, PackedVector3Array())
	var best := height
	for t in range(0, tris.size(), 3):
		var a := tris[t]
		var v0 := Vector2(tris[t + 1].x - a.x, tris[t + 1].z - a.z)
		var v1 := Vector2(tris[t + 2].x - a.x, tris[t + 2].z - a.z)
		var v := Vector2(x - a.x, z - a.z)
		var det := v0.cross(v1)
		if absf(det) < 0.000001:
			continue
		var s := v.cross(v1) / det
		var u := v0.cross(v) / det
		if s >= -0.001 and u >= -0.001 and s + u <= 1.001:
			best = minf(best, a.y + (tris[t + 1].y - a.y) * s + (tris[t + 2].y - a.y) * u)
	return best


## Hrubý terén dálky: mřížka po LOD_STEP, o LOD_DROP níž, stejná úhlopříčka jako podrobný.
static func coarse(x: float, z: float) -> float:
	const S := WorldTerrain.LOD_STEP
	var x0 := floori(x / S) * S
	var z0 := floori(z / S) * S
	var u := (x - x0) / S
	var v := (z - z0) / S
	var a := WorldTerrain.vertex_height(x0, z0)
	var c := WorldTerrain.vertex_height(x0 + S, z0 + S)
	var h := a + (WorldTerrain.vertex_height(x0 + S, z0) - a) * (u - v) + (c - a) * v if u >= v \
		else a + (WorldTerrain.vertex_height(x0, z0 + S) - a) * (v - u) + (c - a) * u
	return h - WorldTerrain.LOD_DROP


# ---------------------------------------------------------------- jedna stavba

func _instance(model: String, xf: Transform3D, far: bool) -> void:
	var info := model_info(model)
	var kind := kind_of(model)
	var loose := is_loose(model)
	var hanging := _starts(model, HANGING)
	var wet := _starts(model, IN_WATER)
	var scale := maxf(Vector2(xf.basis.x.x, xf.basis.x.z).length(), Vector2(xf.basis.z.x, xf.basis.z.z).length())
	var tol := HANG_TOL_LOOSE if loose else HANG_TOL
	var reserve := 2.0 if kind in BUILDINGS or kind in LARGE else 1.0
	if not far:
		instances += 1
		var bucket := Vector2i((Vector2(xf.origin.x, xf.origin.z) / 8.0).floor())
		if not _near_cells.has(bucket):
			_near_cells[bucket] = []
		_near_cells[bucket].append([model, xf])
		if kind in GATES:
			_gates.append({"model": model, "xf": xf})
	var worst := {}                    ## {kategorie: [hodnota, místo]}
	var water := {}
	var road := {}
	for part: Dictionary in info.parts:
		var ring: PackedVector2Array = part.ring
		var bottom: float = part.bottom
		var founded: bool = part.founded
		var box := Rect2()
		var bottom_high := -INF
		var foot_high := -INF
		for i in ring.size():
			var p := xf * Vector3(ring[i].x, bottom, ring[i].y)
			box = Rect2(p.x, p.z, 0, 0) if i == 0 else box.expand(Vector2(p.x, p.z))
			bottom_high = maxf(bottom_high, p.y)
			foot_high = maxf(foot_high, (xf * Vector3(ring[i].x, 0.0, ring[i].y)).y)
		var low := _lowest(box, far)
		var has_water := _box_has_water(box) and not far
		var building := kind in BUILDINGS or kind in LARGE
		var on_road := building and kind not in GATES and not far and _box_has_tile(box, "=")
		if not has_water and not on_road and low >= bottom_high - tol \
				and (not founded or (low - bottom_high >= reserve and foot_high - low <= EXPOSED_MAX)):
			continue
		for sample: Array in _samples(ring, xf, scale, bottom):
			var at: Vector2 = sample[0]
			var edge: bool = sample[1]
			var under := xf * Vector3(at.x, bottom, at.y)
			var surface := coarse(under.x, under.z) if far else ground(under.x, under.z)
			var place := Vector2(under.x, under.z)
			if not far:
				if has_water and _inside_tiles(place, _is_water):
					water[Vector2i((place / 0.5).floor())] = place
				if on_road and _inside_tiles(place, _is_road):
					road[Vector2i((place / 0.5).floor())] = place
			if not hanging and under.y - surface > tol + 0.001:
				_keep(worst, "e" if far else "a", under.y - surface, place)
			elif founded and not loose and not far and surface - under.y < reserve - 0.001:
				_keep(worst, "b", -(surface - under.y), place)
			if founded and edge and not wet and not _inner(info.parts, part, at):
				var exposed := (xf * Vector3(at.x, 0.0, at.y)).y - surface
				if exposed > EXPOSED_MAX:
					var wall := kind in ["castle_wall", "tower"]
					_keep(worst, "e_info" if far else ("c_info" if wall else "c"), exposed, place)
	if worst.has("a"):
		worst.erase("b")
	for cat: String in worst:
		var value: float = worst[cat][0]
		_report(cat, model, worst[cat][1], -value if cat == "b" else value)
	if not wet and not water.is_empty():
		_report("f_water", model, water.values()[0], water.size() * 0.25)
	if not road.is_empty():
		_report("f_road", model, road.values()[0], road.size() * 0.25)
	if info.has("door") and not far:
		var door: Vector3 = info.door
		var step := Vector3(door.x, 0, door.z + 1.0 / maxf(scale, 0.01))
		var front := xf * step
		var diff := ground(front.x, front.z) - (xf * Vector3(door.x, 0, door.z)).y
		if diff > 0.5 or diff < -0.6:
			_report("d", model, Vector2(front.x, front.z), diff)


static func _keep(worst: Dictionary, cat: String, value: float, place: Vector2) -> void:
	if not worst.has(cat) or value > worst[cat][0]:
		worst[cat] = [value, place]


static func _inner(parts: Array, own: Dictionary, p: Vector2) -> bool:
	for other: Dictionary in parts:
		if other != own and other.founded and Geometry2D.is_point_in_polygon(p, other.ring):
			var ring: PackedVector2Array = other.ring
			var on_edge := false
			for i in ring.size():
				if p.distance_to(Geometry2D.get_closest_point_to_segment(p, ring[i], ring[(i + 1) % ring.size()])) < 0.02:
					on_edge = true
			if not on_edge:
				return true
	return false


## Bod leží aspoň 10 cm uvnitř daného druhu polí (přesah o pár centimetrů se nepočítá).
static func _inside_tiles(p: Vector2, test: Callable) -> bool:
	for offset: Vector2 in [Vector2(-0.1, -0.1), Vector2(0.1, -0.1), Vector2(-0.1, 0.1), Vector2(0.1, 0.1)]:
		if not test.call(Vector2i((p + offset).floor())):
			return false
	return true


func _is_road(cell: Vector2i) -> bool:
	return WorldTerrain.tile_at(cell.x, cell.y) == "="


## Nejnižší terén pod obdélníkem – rychlé vyřazení staveb, u kterých nic být nemůže.
func _lowest(box: Rect2, far: bool) -> float:
	var step: int = WorldTerrain.LOD_STEP if far else 1
	var low := INF
	for z in range(floori(box.position.y / step) * step, ceili(box.end.y / step) * step + 1, step):
		for x in range(floori(box.position.x / step) * step, ceili(box.end.x / step) * step + 1, step):
			low = minf(low, WorldTerrain.vertex_height(x, z))
	return low - (WorldTerrain.LOD_DROP if far else 0.0)


func _box_has_water(box: Rect2) -> bool:
	for z in range(floori(box.position.y), floori(box.end.y) + 1):
		for x in range(floori(box.position.x), floori(box.end.x) + 1):
			if _is_water(Vector2i(x, z)):
				return true
	return false


func _box_has_tile(box: Rect2, tile: String) -> bool:
	for z in range(floori(box.position.y), floori(box.end.y) + 1):
		for x in range(floori(box.position.x), floori(box.end.x) + 1):
			if WorldTerrain.tile_at(x, z) == tile:
				return true
	return false


## [bod v souřadnicích modelu (x, z), je na obvodu]: hrany, vnitřek a body výškové mřížky světa.
func _samples(ring: PackedVector2Array, xf: Transform3D, scale: float, bottom: float) -> Array:
	var out := []
	var step := STEP / maxf(scale, 0.01)
	for i in ring.size():
		var a := ring[i]
		var b := ring[(i + 1) % ring.size()]
		var count := maxi(1, ceili(a.distance_to(b) / step))
		for k in count:
			out.append([a.lerp(b, float(k) / count), true])
	if ring.size() < 3:
		return out
	var from := ring[0]
	var to := ring[0]
	for p in ring:
		from = from.min(p)
		to = to.max(p)
	for j in range(1, ceili((to.y - from.y) / step)):
		for i in range(1, ceili((to.x - from.x) / step)):
			var p := from + Vector2(i, j) * step
			if Geometry2D.is_point_in_polygon(p, ring):
				out.append([p, false])
	var base := xf * Vector3(0, bottom, 0)
	var map := Transform2D(Vector2(xf.basis.x.x, xf.basis.x.z), Vector2(xf.basis.z.x, xf.basis.z.z), Vector2(base.x, base.z))
	var back := map.affine_inverse()
	var world: Rect2 = map * Rect2(from, to - from)
	for z in range(ceili(world.position.y), floori(world.end.y) + 1):
		for x in range(ceili(world.position.x), floori(world.end.x) + 1):
			var p := back * Vector2(x, z)
			if Geometry2D.is_point_in_polygon(p, ring):
				out.append([p, false])
	return out


## Cizí obrysy (a vlastní) v průchodu bran.
func _check_passages() -> void:
	for gate: Dictionary in _gates:
		var xf: Transform3D = gate.xf
		var into := xf.affine_inverse()
		var centre := Vector2i((Vector2(xf.origin.x, xf.origin.z) / 8.0).floor())
		var passage := PackedVector2Array([Vector2(-PASSAGE.x, -PASSAGE.y), Vector2(PASSAGE.x, -PASSAGE.y),
			PASSAGE, Vector2(-PASSAGE.x, PASSAGE.y)])
		for dz in range(-2, 3):
			for dx in range(-2, 3):
				for entry: Array in _near_cells.get(centre + Vector2i(dx, dz), []):
					var model: String = entry[0]
					if _starts(model, IN_WATER):
						continue
					var other: Transform3D = entry[1]
					var area := 0.0
					for part: Dictionary in model_info(model).parts:
						var ring := PackedVector2Array()
						for p: Vector2 in part.ring:
							var q := into * (other * Vector3(p.x, 0, p.y))
							ring.append(Vector2(q.x, q.z))
						for piece: PackedVector2Array in Geometry2D.intersect_polygons(ring, passage):
							area += _area(piece)
					if area > 0.02:
						_report("f_gate", model, Vector2(other.origin.x, other.origin.z), area)


static func _area(ring: PackedVector2Array) -> float:
	var sum := 0.0
	for i in ring.size():
		sum += ring[i].cross(ring[(i + 1) % ring.size()])
	return absf(sum) * 0.5


func _report(cat: String, model: String, place: Vector2, value: float) -> void:
	findings.append({"cat": cat, "kind": kind_of(model), "model": model, "x": place.x, "z": place.y,
		"value": value, "region": WorldTerrain.sector_name_at(place.x, place.y)})


func of(cat: String) -> Array[Dictionary]:
	return findings.filter(func(f: Dictionary) -> bool: return f.cat == cat)


static func line(f: Dictionary) -> String:
	return "%-14s %-22s x=%8.2f z=%8.2f  %-16s %+.2f" % [f.kind, f.model, f.x, f.z, f.region, f.value]


## Textová zpráva; limit = nejvýš tolik řádků na kategorii (0 = všechny).
func report(limit := 0) -> String:
	var out := PackedStringArray(["Kontrola základů: %d staveb, %d modelů, %d nálezů" % [instances, _models.size(), findings.size()], "", "SOUHRN"])
	for cat: String in TITLES:
		var list := of(cat)
		var kinds := {}
		for f in list:
			kinds[f.kind] = int(kinds.get(f.kind, 0)) + 1
		var names: Array = kinds.keys()
		names.sort_custom(func(a: String, b: String) -> bool: return kinds[a] > kinds[b])
		out.append("%s: %d" % [TITLES[cat], list.size()])
		if not names.is_empty():
			out.append("    " + ", ".join(names.map(func(n: String) -> String: return "%s %d" % [n, kinds[n]])))
	for cat: String in TITLES:
		var list := of(cat)
		if list.is_empty():
			continue
		out.append_array(["", TITLES[cat]])
		for i in list.size() if limit <= 0 else mini(limit, list.size()):
			out.append(line(list[i]))
	return "\n".join(out) + "\n"
