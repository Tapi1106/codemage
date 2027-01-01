## Vyveze skutečné herní místo pro filmy: 3D svět jako glTF a k němu popis (postavy, světla, denní doba).
## Filmy se tak odehrávají přesně tam, kde se děj odehrává ve hře (docs/CINEMATICS.md).
##
##   godot --path game -s <cesta k tomuto souboru> -- <scéna> <složka> <jméno výstupu> [x z [poloměr]]
## <scéna> je jméno z game/scenes/main (prologue, boss_r1, village…). x z = místo v mapě regionu, kolem
## kterého se má svět načíst (výchozí je místo, kde hráč do scény vstupuje). Pouští to build.py.
extends SceneTree

var _scene_name := ""
var _folder := ""
var _spot = null
var _out := ""
var _radius := 0.0      ## 0 = celá scéna; u jednoho světa poloměr kolem místa děje
var _game: Node
var _frames := 0
var _wait := 40
var _away := Vector3.INF      ## místo daleko od hráče, kolem kterého se svět staví


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_scene_name = args[0]
	_folder = args[1]
	_out = args[2] if args.size() >= 3 else _scene_name
	if args.size() >= 5:
		_spot = Vector3(float(args[3]), 0, float(args[4]))
	if args.size() >= 6:
		_radius = float(args[5])
	call_deferred("_start")


func _start() -> void:
	var state: Node = root.get_node("GameState")
	var scene := "res://scenes/main/%s.tscn" % _scene_name
	if _spot != null:
		state.pending_spawn = _spot
	var resolved: String = state.resolve_scene(scene)
	if resolved != scene:
		_wait = 150          # jeden svět se načítá po blocích kolem hráče
		if _radius <= 0.0:
			_radius = 120.0
	_game = (load(resolved) as PackedScene).instantiate()
	root.add_child(_game)
	if _spot != null and resolved != scene:
		_go_to(_spot)               # hned: v prvním snímku by hra hráče mimo sektor přepsala do sousedního regionu


func _process(_delta: float) -> bool:
	if _game == null:
		return false
	_frames += 1
	if _frames < _wait:
		return false
	_export()
	return true


## Hráč vstupuje jen na místa, kam se dá dojít v sektoru regionu. Krajina mezi městy (průlety) leží mimo něj, proto se
## kolem takového místa postaví svět sám, bez hráče.
func _go_to(spot: Vector3) -> void:
	var size: Vector2i = _game.world.map_size
	if Rect2(0, 0, size.x, size.y).has_point(Vector2(spot.x, spot.z)):
		return
	_away = spot
	_game.process_mode = Node.PROCESS_MODE_DISABLED
	_game.terrain.ensure_around(spot + _game.sector_origin, 4)


func _export() -> void:
	var world3d: Node3D = _game.get_node("World3D")
	var info := {"scene": _scene_name, "map": str(_game.map_path).get_file().get_basename(), "region": _game.region,
		"music": _game.music, "world_mode": _game.world_mode, "nodes": [], "lights": [], "npcs": [], "water": []}
	var player: Node3D = _game.player
	info["player"] = _vec(player.global_position)
	info["camera"] = {"at": _vec(_game.camera.global_position), "yaw": _game.camera.yaw_degrees}
	var grid = _game.world
	info["player_start"] = _vec(grid.player_start)
	info["boss_spawn"] = _vec(grid.boss_spawn) if grid.boss_spawn != Vector3.INF else null
	info["portals"] = []
	for p in grid.portals:
		info["portals"].append(_vec(p))
	for npc in grid.npcs:
		info["npcs"].append({"sprite": npc.sprite, "at": _vec(npc.pos)})
	for item in grid.interactables:
		info["nodes"].append({"kind": str(item.kind), "at": _vec(item.pos)})
	var sun: DirectionalLight3D = world3d.get_node_or_null("Sun")
	if sun:
		var towards := sun.global_transform.basis.z      # odkud světlo přichází
		info["sun"] = {"from": _vec(towards), "color": _color(sun.light_color), "energy": sun.light_energy}
	for child in world3d.get_children():
		if child is WorldEnvironment:
			var env: Environment = child.environment
			info["env"] = {"fog": _color(env.fog_light_color), "fog_density": env.fog_density,
				"ambient": _color(env.ambient_light_color), "ambient_energy": env.ambient_light_energy,
				"background": _color(env.background_color), "sky": env.background_mode == Environment.BG_SKY}
			if env.sky and env.sky.sky_material is ProceduralSkyMaterial:
				info["env"]["sky_top"] = _color(env.sky.sky_material.sky_top_color)
				info["env"]["sky_horizon"] = _color(env.sky.sky_material.sky_horizon_color)
	_walk(world3d, info)
	info["water"] = _info_water
	info["flora"] = _flora
	# Svět se spojí do několika velkých sítí (pevné kulisy, vodní hladiny). Tisíce samostatných objektů by Blender
	# načítal desítky minut. Stínování po ploškách si Blender dopočítá sám, proto se normály nevyvážejí.
	_center = player.global_position if _away == Vector3.INF else _away
	_gather(world3d)
	var out := Node3D.new()
	out.name = "Film"
	for key in _parts:
		var part: Dictionary = _parts[key]
		if part.verts.is_empty():
			continue
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = part.verts
		arrays[Mesh.ARRAY_COLOR] = part.colors
		arrays[Mesh.ARRAY_INDEX] = part.indices
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var holder := MeshInstance3D.new()
		holder.name = key
		holder.mesh = mesh
		out.add_child(holder)
	var doc := GLTFDocument.new()
	var gltf := GLTFState.new()
	var err := doc.append_from_scene(out, gltf)
	if err == OK:
		err = doc.write_to_filesystem(gltf, _folder.path_join(_out + ".glb"))
	var file := FileAccess.open(_folder.path_join(_out + ".json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(info, " "))
	file.close()
	var total := 0
	for key in _parts:
		total += _parts[key].verts.size()
	print("CINE-EXPORT ", _out, " err=", err, " vrcholu=", total, " svetel=", info.lights.size(), " postav=", info.npcs.size(),
		" stromu_keru_kamenu=", _flora.size())
	quit(0 if err == OK else 1)


var _center := Vector3.ZERO
var _parts := {}
var _info_water := []


func _part(key: String) -> Dictionary:
	if not _parts.has(key):
		_parts[key] = {"verts": PackedVector3Array(), "colors": PackedColorArray(), "indices": PackedInt32Array()}
	return _parts[key]


## Kam síť patří: pevné kulisy, vodní hladina (podle materiálu), nebo se vynechá (vzdálené náhražky stromů).
func _kind_of(node: GeometryInstance3D, mesh: Mesh, surface: int) -> String:
	var material: Material = node.material_override
	if material == null and node is MeshInstance3D:
		material = (node as MeshInstance3D).get_surface_override_material(surface)
	if material == null:
		material = mesh.surface_get_material(surface)
	if material is ShaderMaterial and (material as ShaderMaterial).shader:
		var shader: String = (material as ShaderMaterial).shader.resource_path.get_file()
		if shader.begins_with("far_tree"):
			return ""
		if shader.begins_with("toon_grass"):
			return "FILMGRASS"          # trsy trávy zvlášť: film je umí rozvlnit ve větru
		if shader.begins_with("river_surface"):
			var key := "FILMWATER_%d" % (material.get_instance_id() % 100000)
			if not _parts.has(key):
				var record := {"name": key}
				for uniform in ["shallows", "ripple_tint", "foam_color"]:
					var value = (material as ShaderMaterial).get_shader_parameter(uniform)
					if value is Color:
						record[uniform] = _color(value)
				_info_water.append(record)
			return key
	return "FILMWORLD"


func _append(mesh: Mesh, xf: Transform3D, node: GeometryInstance3D, tint: Color) -> void:
	for surface in mesh.get_surface_count():
		var key := _kind_of(node, mesh, surface)
		if key == "":
			continue
		var arrays := mesh.surface_get_arrays(surface)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if verts.is_empty():
			continue
		var part := _part(key)
		var all_verts: PackedVector3Array = part.verts
		var all_colors: PackedColorArray = part.colors
		var target: PackedInt32Array = part.indices
		var base: int = all_verts.size()
		all_verts.append_array(xf * verts)
		var colors = arrays[Mesh.ARRAY_COLOR]
		var count: int = verts.size()
		if colors == null or (colors as PackedColorArray).size() != count:
			var albedo := tint
			var material: Material = mesh.surface_get_material(surface)
			if material is BaseMaterial3D:
				albedo = (material as BaseMaterial3D).albedo_color * tint
			var filled := PackedColorArray()
			filled.resize(count)
			filled.fill(albedo)
			all_colors.append_array(filled)
		elif tint != Color.WHITE:
			var toned := PackedColorArray(colors)
			for i in count:
				toned[i] = toned[i] * tint
			all_colors.append_array(toned)
		else:
			all_colors.append_array(colors as PackedColorArray)
		var indices = arrays[Mesh.ARRAY_INDEX]
		var start: int = target.size()
		if indices == null or (indices as PackedInt32Array).is_empty():
			target.resize(start + count)
			for i in count:
				target[start + i] = base + i
		else:
			var source: PackedInt32Array = indices
			target.resize(start + source.size())
			for i in source.size():
				target[start + i] = base + source[i]
		part.verts = all_verts
		part.colors = all_colors
		part.indices = target


func _in_range(node: GeometryInstance3D, at: Vector3) -> bool:
	var distance := Vector2(at.x - _center.x, at.z - _center.z).length()
	if node.visibility_range_begin > 0.0 and distance < node.visibility_range_begin:
		return false
	if node.visibility_range_end > 0.0 and distance > node.visibility_range_end and _radius <= 0.0:
		return false
	return _radius <= 0.0 or distance <= _radius


func _gather(node: Node) -> void:
	if node is Node3D and not (node as Node3D).visible:
		return
	if node is MeshInstance3D and node.mesh:
		var box: AABB = node.global_transform * node.mesh.get_aabb()
		var size := maxf(box.size.x, box.size.z) * 0.5
		var middle := box.get_center()
		var near := Vector2(middle.x - _center.x, middle.z - _center.z).length() - size
		if (_radius <= 0.0 or near <= _radius) and (node.visibility_range_begin <= 0.0 or near + size >= node.visibility_range_begin):
			_append(node.mesh, node.global_transform, node, Color.WHITE)
	elif node is MultiMeshInstance3D and node.multimesh and node.multimesh.mesh:
		var mm: MultiMesh = node.multimesh
		var flora := _flora_model(node as MultiMeshInstance3D)
		var part := Transform3D.IDENTITY
		if flora != "":
			var parts: Array = GridWorld._model_parts(flora)
			if parts.is_empty() or parts[0][0] != mm.mesh:
				flora = "-"                  # další díl vícedílného modelu: strom už zapsal první díl
			else:
				part = (parts[0][1] as Transform3D).affine_inverse()
		var shown := mm.visible_instance_count if mm.visible_instance_count >= 0 else mm.instance_count
		var buffer := mm.buffer
		var stride := 12 + (4 if mm.use_colors else 0) + (4 if mm.use_custom_data else 0)
		for i in shown:
			var xf: Transform3D = node.global_transform * _instance(mm, buffer, stride, i)
			if not _in_range(node, xf.origin):
				continue
			if flora == "-":
				continue
			if flora != "":
				_flora.append({"model": flora, "m": _matrix(xf * part)})
				continue
			var tint := Color.WHITE
			if mm.use_colors:
				tint = Color(buffer[i * stride + 12], buffer[i * stride + 13], buffer[i * stride + 14], buffer[i * stride + 15]) \
					if buffer.size() >= (i + 1) * stride else mm.get_instance_color(i)
			_append(mm.mesh, xf, node, tint)
	for child in node.get_children():
		_gather(child)


## Poloha instance MultiMeshe. Bez okna (--headless) vrací get_instance_transform jen jednotkovou matici, data ale
## zůstávají v bufferu (řádky 3 × 4, za nimi případně barva a vlastní data). Dřív proto všechny stromy, keře,
## kameny, trsy trávy a dávkové domy skončily v jednom bodě na počátku mapy.
static func _instance(mm: MultiMesh, buffer: PackedFloat32Array, stride: int, i: int) -> Transform3D:
	var at := i * stride
	if buffer.size() < at + 12:
		return mm.get_instance_transform(i)
	return Transform3D(Basis(Vector3(buffer[at], buffer[at + 4], buffer[at + 8]),
		Vector3(buffer[at + 1], buffer[at + 5], buffer[at + 9]),
		Vector3(buffer[at + 2], buffer[at + 6], buffer[at + 10])),
		Vector3(buffer[at + 3], buffer[at + 7], buffer[at + 11]))


## Stromy, keře a kameny se nevaří do světa, ale zapíšou jako samostatné kusy (model + matice): film je postaví
## stejnými modely a může je rozkývat ve větru. Vrací jméno modelu, nebo "".
static func _flora_model(node: MultiMeshInstance3D) -> String:
	var name := str(node.name)
	if not name.begins_with("Batch_"):
		return ""
	var parts := name.substr(6).split("_")
	if parts.size() < 3:
		return ""
	var model := "_".join(parts.slice(0, parts.size() - 2))
	for kind in FLORA:
		if model == kind or (model.begins_with(kind + "_") and model.substr(kind.length() + 1).is_valid_int()):
			return model
	return ""


const FLORA := ["tree", "autumn_tree", "conifer", "bush", "rock", "rock_big", "orchard_tree"]
var _flora := []


## Matice z Godotu (Y nahoru) do Blenderu (Z nahoru) jako 12 čísel po řádcích (3 × 4): sloupce C(X), C(−Z), C(Y), C(o),
## kde C(x, y, z) = (x, −z, y) – stejný převod, jaký dělá dovoz glTF u modelů i světa.
static func _matrix(xf: Transform3D) -> Array:
	var cols := [xf.basis.x, -xf.basis.z, xf.basis.y, xf.origin]
	var out := []
	for row in 3:
		for c: Vector3 in cols:
			var v := [c.x, -c.z, c.y][row] as float
			out.append(snappedf(v, 0.0001))
	return out


## Zapíše světla, postavy a vodní hladiny. Vodu a svítící plochy barví shader, do glTF by se barva nedostala.
func _walk(node: Node, info: Dictionary) -> void:
	if node is OmniLight3D and node.visible:
		info.lights.append({"at": _vec(node.global_position), "color": _color(node.light_color),
			"energy": node.light_energy, "range": node.omni_range})
	var script: Script = node.get_script()
	if script and node is Node3D and node != _game.player:
		var kind := str(script.get_global_name())
		if kind in ["NpcFigure", "Enemy", "Boss", "Portal", "Chest", "InteractPoint", "TravelObelisk", "WorkshopGolem"]:
			var record := {"kind": kind, "name": str(node.name), "at": _vec(node.global_position)}
			for key in ["sprite_name", "display_name", "npc_type", "kind", "enemy_id"]:
				if key in node:
					record[key] = str(node.get(key))
			info.nodes.append(record)
	for child in node.get_children():
		_walk(child, info)


## Godot má Y nahoru a -Z dopředu, Blender Z nahoru: (x, y, z) → (x, -z, y), stejně jako dovoz glTF.
func _vec(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(-v.z, 0.001), snappedf(v.y, 0.001)]


func _color(c: Color) -> Array:
	return [snappedf(c.r, 0.001), snappedf(c.g, 0.001), snappedf(c.b, 0.001)]
