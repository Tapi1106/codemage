extends RefCounted
## Low-poly scenery beyond the collision boundary. No navigation, actors or collision.

const FOREST := ["village", "forest"]
const ROCK := ["mountains", "citadel", "tower", "compiler_gate", "memory_forge"]
const WET := ["swamp"]
const CIVIC := ["city", "headers_city", "warehouses", "court", "tool_workshop", "academy"]


static func add(parent: Node3D, size: Vector2i, map: String, fog: Color) -> void:
	if map not in FOREST + ROCK + WET + CIVIC:
		return
	var root := Node3D.new()
	root.name = "DistantLandscape"
	parent.add_child(root)
	var meadow := fog.lerp(Color("#59634d"), 0.50)
	var land := meadow
	var model := "tree_1"
	var distant_scale := 1.8
	var terrain_height := 2.4
	if map in FOREST:
		model = "conifer_0"
		distant_scale = 2.65
	elif map in ROCK:
		land = fog.lerp(Color("#716b73"), 0.55)
		model = "rock_big"
		distant_scale = 5.2
		terrain_height = 5.0
	elif map in WET:
		land = fog.lerp(Color("#436d72"), 0.65)
		model = "autumn_tree_0"
		distant_scale = 1.65
		terrain_height = 0.55
	var extent := Vector2(size)
	var ground := SurfaceTool.new()
	ground.begin(Mesh.PRIMITIVE_TRIANGLES)
	var transforms: Array[Transform3D] = []
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 702 + map.hash()
	var corners := [Vector2.ZERO, Vector2(extent.x, 0), extent, Vector2(0, extent.y)]
	for edge in 4:
		var a: Vector2 = corners[edge]
		var b: Vector2 = corners[(edge + 1) % 4]
		var out := (b - a).normalized().orthogonal()
		var count := ceili((b - a).length() / 4.0)
		var prev := PackedVector3Array()
		for i in range(count + 1):
			var p := a.lerp(b, float(i) / count)
			var band := PackedVector3Array()
			for ring in 3:
				var spread: float = [0.0, 7.0, 24.0][ring]
				var q := p + out * spread
				# Extend the strips at corners as well, so they meet behind the foreground.
				q += (b - a).normalized() * (float(i) / count * 2.0 - 1.0) * spread
				var y := -1.6 if ring == 0 else -2.0 + rnd.randf_range(-0.55, terrain_height) * (1.0 if ring == 1 else 1.4)
				band.append(Vector3(q.x, y, q.y))
			if i > 0:
				for ring in 2:
					var hue := land.darkened(rnd.randf_range(0.0, 0.16)).srgb_to_linear()
					ground.set_color(hue)
					for vertex in [prev[ring], band[ring], band[ring + 1], prev[ring], band[ring + 1], prev[ring + 1]]:
						ground.add_vertex(vertex)
				if i < count and (Settings.graphics_quality != Settings.Graphics.PERFORMANCE or i % 2 == 0):
					var scale := distant_scale * rnd.randf_range(0.72, 1.35)
					var origin := band[1].lerp(band[2], rnd.randf_range(0.05, 0.78))
					transforms.append(Transform3D(Basis(Vector3.UP, rnd.randf_range(0.0, TAU)).scaled(Vector3.ONE * scale), origin))
			prev = band
	var land_mesh := MeshInstance3D.new()
	land_mesh.mesh = ground.commit()
	land_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := StandardMaterial3D.new()
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	land_mesh.material_override = material
	root.add_child(land_mesh)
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
