extends RefCounted
## Low-poly scenery beyond the collision boundary. No navigation, actors or collision.

const FOREST := ["prologue", "village_core", "village", "forest"]
const ROCK := ["mountains", "citadel", "tower", "compiler_gate", "memory_forge"]
const WET := ["swamp"]
const CIVIC := ["city", "headers_city", "warehouses", "court", "tool_workshop", "academy"]
## D-181: temné regiony – kraj mapy se propadá do tmy s krystaly.
const DARK := ["abyss", "core", "council_hall"]
const ARENA_SURROUNDINGS := {
	"boss_r1": "village", "boss_r2": "forest", "boss_r3": "mountains",
	"boss_r4": "city", "boss_r5": "swamp", "boss_r6": "abyss",
	"boss_r7": "citadel", "boss_r8": "tower", "boss_r9": "core",
}
## D-181: blízký pás (0–7 m) – drobné objekty hned za hranicí, aby za okrajem nebyla prázdná plocha.
const NEAR_PROPS := {"forest": "bush", "rock": "rock", "wet": "bush", "civic": "bush", "dark": "crystal_1"}


static func add(parent: Node3D, size: Vector2i, map: String, fog: Color, world: GridWorld = null) -> void:
	var surroundings: String = ARENA_SURROUNDINGS.get(map, map)
	if surroundings not in FOREST + ROCK + WET + CIVIC + DARK:
		return
	var root := Node3D.new()
	root.name = "DistantLandscape"
	parent.add_child(root)
	# D-181: zem za okrajem má barvu terénu (ne mlhy) – mlha ji ztlumí do dálky sama.
	var meadow := Color("#5d7a36").lerp(fog, 0.15)
	var land := meadow
	var model := "tree_1"
	var distant_scale := 1.8
	var family := "civic"
	if surroundings in FOREST:
		model = "conifer_0"
		distant_scale = 2.65
		family = "forest"
	elif surroundings in ROCK:
		land = Color("#a39ca2").lerp(fog, 0.08)   # D-194: světlejší kámen – v tmavé mlze působil jako díra
		model = "rock_big"
		distant_scale = 5.2
		family = "rock"
	elif surroundings in WET:
		land = Color("#3f5f45").lerp(fog, 0.2)
		model = "autumn_tree_0"
		distant_scale = 1.65
		family = "wet"
	elif surroundings in DARK:
		land = Color("#1c1a2c").lerp(fog, 0.3)
		model = "crystal_0"
		distant_scale = 3.2
		family = "dark"
	var extent := Vector2(size)
	var ground := SurfaceTool.new()
	ground.begin(Mesh.PRIMITIVE_TRIANGLES)
	var transforms: Array[Transform3D] = []
	var near: Array[Transform3D] = []
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 702 + map.hash()
	var corners := [Vector2.ZERO, Vector2(extent.x, 0), extent, Vector2(0, extent.y)]
	for edge in 4:
		var a: Vector2 = corners[edge]
		var b: Vector2 = corners[(edge + 1) % 4]
		var out := (b - a).normalized().orthogonal()
		var relief := world != null and world.has_high_relief()
		var count := ceili((b - a).length() / (1.0 if relief else 4.0))
		var prev := PackedVector3Array()
		for i in range(count + 1):
			var p := a.lerp(b, float(i) / count)
			var band := PackedVector3Array()
			for ring in 4:
				# D-194: v kamenných regionech stoupá útes blíž k okraji, aby za hranou nebyla tmavá prázdná plocha
				var cliff := map == "mountains"
				var spread: float = [0.0, (4.5 if cliff else 6.0) if family == "rock" else 7.0, 24.0, 138.0][ring]
				var q := p + out * spread
				# Extend the strips at corners as well, so they meet behind the foreground.
				q += (b - a).normalized() * (float(i) / count * 2.0 - 1.0) * spread
				# Výška je funkcí polohy, takže sousední pásy mají v rozích stejné vrcholy.
				var wave := sin(q.x * 0.22 + q.y * 0.16) * 0.65 + cos(q.x * 0.11 - q.y * 0.18) * 0.8
				var y := -0.035
				if ring == 3:
					y = (-5.0 if family == "dark" else -1.6) + wave * 0.35
				elif relief:
					var height := world.height_at(p.x, p.y)
					if ring == 0:
						y = height - 0.035
					elif cliff:
						y = height * (0.76 if ring == 1 else 0.32) + wave - (2.6 if ring == 1 else 5.2)
					else:
						y = height * (0.72 if ring == 1 else 0.42) + wave * 0.42 - 0.4
				elif ring > 0:
					match family:
						"dark": y = (-3.7 if ring == 1 else -5.0) + wave * 0.55
						"rock": y = -0.6 + (wave + 1.45) * 1.35
						_: y = -0.3 + wave * (0.45 if ring == 1 else 0.75)
				band.append(Vector3(q.x, y, q.y))
			if i > 0:
				for ring in 3:
					var vertices := [prev[ring], band[ring + 1], band[ring], prev[ring], prev[ring + 1], band[ring + 1]]
					for vertex_index in vertices.size():
						var vertex: Vector3 = vertices[vertex_index]
						var outer := vertex_index in [1, 4, 5]
						var band_index := ring + int(outer)
						var variation := (sin(vertex.x * 0.26 + vertex.z * 0.15) + 1.0) * 0.035
						var hue := land.darkened(variation + 0.08 * band_index)
						ground.set_color(hue.srgb_to_linear())
						ground.add_vertex(vertex)
				if i < count and (not relief or i % 4 == 0) and (Settings.graphics_quality != Settings.Graphics.PERFORMANCE or i % (8 if relief else 2) == 0):
					var scale := distant_scale * rnd.randf_range(0.72, 1.35)
					var origin := band[1].lerp(band[2], rnd.randf_range(0.05, 0.78))
					transforms.append(Transform3D(Basis(Vector3.UP, rnd.randf_range(0.0, TAU)).scaled(Vector3.ONE * scale), origin))
					for k in ((5 if map != "mountains" else 3) if family == "rock" else (3 if family == "dark" else 2)):
						# D-253: bod přímo na jednom ze dvou trojúhelníků pásu (dřív bilineárně uprostřed čtyřúhelníku – nad zemí)
						var tri: Array = [prev[0], band[1], band[0]] if rnd.randf() < 0.5 else [prev[0], prev[1], band[1]]
						var u := rnd.randf_range(0.1, 0.9)
						var v := rnd.randf_range(0.05, 0.9) * (1.0 - u)
						var spot: Vector3 = tri[0] * (1.0 - u - v) + tri[1] * u + tri[2] * v
						var prop_size := rnd.randf_range(0.65, 1.9) * (1.6 if family == "dark" else 1.0)
						spot.y -= sink_into_slope(tri[0], tri[1], tri[2], 0.45 * prop_size)
						near.append(Transform3D(Basis(Vector3.UP, rnd.randf_range(0.0, TAU)).scaled(Vector3.ONE * prop_size), spot))
			prev = band
	var land_mesh := MeshInstance3D.new()
	ground.generate_normals()
	land_mesh.mesh = ground.commit()
	land_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# D-181: stínovaný toon materiál se zrnitostí jako hratelná zem (dřív plochá neosvětlená barva)
	var terrain_material := Visual.world_material(0, 0.34, Color(0, 0, 0, 0.18), false)
	if family == "dark":
		terrain_material = terrain_material.duplicate() as ShaderMaterial
		terrain_material.set_shader_parameter("terrain_glow", 0.24)
	land_mesh.material_override = terrain_material
	root.add_child(land_mesh)
	# Záložní terén pod nepravidelnými okraji i mezi oddělenými částmi mapy.
	var underlay := MeshInstance3D.new()
	underlay.name = "LandscapeUnderlay"
	var plane := PlaneMesh.new()
	plane.size = extent + Vector2(280, 280)
	underlay.mesh = plane
	underlay.position = Vector3(extent.x * 0.5, -8.0, extent.y * 0.5)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = land.lerp(fog, 0.28).darkened(0.18)
	if family == "dark":
		mat.emission_enabled = true
		mat.emission = mat.albedo_color
		mat.emission_energy_multiplier = 0.2
	underlay.material_override = mat
	underlay.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(underlay)
	_scatter(root, model, transforms)
	_scatter(root, NEAR_PROPS[family], near)


## Keř / kámen na svahu: zapuštění o sklon × poloměr, aby dolní okraj na straně z kopce nevisel.
static func sink_into_slope(a: Vector3, b: Vector3, c: Vector3, radius: float) -> float:
	var n := (b - a).cross(c - a).normalized()
	if absf(n.y) < 0.05:
		return 0.0
	return minf(Vector2(n.x, n.z).length() / absf(n.y), 2.0) * radius


static func _scatter(root: Node3D, model: String, transforms: Array[Transform3D]) -> void:
	if transforms.is_empty():
		return
	var prototype := Visual.model(model, false)
	for part in prototype.find_children("*", "MeshInstance3D", true, false):
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = part.mesh
		batch.instance_count = transforms.size()
		for i in transforms.size():
			batch.set_instance_transform(i, transforms[i] * part.transform)
		var silhouettes := MultiMeshInstance3D.new()
		silhouettes.multimesh = batch
		silhouettes.material_override = part.material_override
		silhouettes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(silhouettes)
	prototype.free()
