class_name SpellEffects
extends RefCounted
## Efekty kouzel (D-122): výbuchy, oblasti (hořící zem, jedový mrak, močál), plovoucí texty reakcí a epické zásahy.
## Poškození v oblasti jde přes Enemy.take_hit(…, secondary = true) – vedlejší zásah nespouští další reakce ani výbuchy.


## Zasáhne nepřátele v okruhu (kromě exclude). Vrací počet zasažených.
static func explode(parent: Node, pos: Vector3, radius: float, dmg: int, element: int, source: Node, exclude: Node = null) -> int:
	impact(parent, pos, element, radius)
	var n := 0
	if parent == null or not parent.is_inside_tree():
		return 0
	for e in parent.get_tree().get_nodes_in_group("enemies"):
		if e == exclude or not e.is_alive():
			continue
		var d: float = Vector2(e.global_position.x - pos.x, e.global_position.z - pos.z).length()
		if d <= radius:
			if e is Enemy:
				e.take_hit(maxi(1, dmg), element, source, true)
			else:
				e.take_hit(maxi(1, dmg), element, source)   # boss: štít platí
			n += 1
	return n


## Nepřátelé v okruhu (pro zpomalení / odhození / šíření).
static func enemies_near(tree: SceneTree, pos: Vector3, radius: float, exclude: Node = null) -> Array:
	var out: Array = []
	for e in tree.get_nodes_in_group("enemies"):
		if e is Enemy and e != exclude and e.is_alive() and Vector2(e.global_position.x - pos.x, e.global_position.z - pos.z).length() <= radius:
			out.append(e)
	return out


## Oblast na zemi: "fire" (hořící zem), "poison" (jedový mrak), "bog" (močál – jed + zpomalení).
static func zone(parent: Node, pos: Vector3, kind: String, radius: float, seconds: float, source: Node, look := "") -> Node3D:
	var z = load("res://scripts/combat/element_zone.gd").new()
	z.kind = kind
	z.radius = radius
	z.seconds = seconds
	z.source = source
	parent.add_child(z)
	z.global_position = _ground_at(parent, pos, 0.03)
	MonsterMagic.show_look(z, pos, look if look != "" else kind, radius, seconds)
	return z


## Plovoucí text nad cílem (reakce, kritický zásah, svitek).
static func float_text(parent: Node, pos: Vector3, text: String, color: Color, size := 64, seconds := 1.1) -> Label3D:
	if parent == null:
		return null
	var l := Label3D.new()
	l.text = text
	l.modulate = color
	l.outline_modulate = Color(0.05, 0.03, 0.08)
	l.outline_size = 14
	l.font_size = size
	l.pixel_size = 0.006
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.font = UiTheme.font()
	parent.add_child(l)
	l.global_position = pos + Vector3(0, 1.6, 0)
	var tw := l.create_tween()
	tw.tween_property(l, "global_position", l.global_position + Vector3(0, 1.1, 0), seconds).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, minf(1.1, seconds)).set_delay(maxf(0.45, seconds - 0.8))
	tw.tween_callback(l.queue_free)
	return l


## Epický zásah: jiskry v barvě elementu, rozpínající se prstenec rázové vlny a krátký záblesk světla.
static func impact(parent: Node, pos: Vector3, element: int, radius := 0.8) -> void:
	if parent == null:
		return
	var color: Color = Skills.element_color(element)
	Fx.burst(parent, pos, Fx.vis(element), int(clampf((18 + radius * 14) * lerpf(0.35, 1.0, Settings.spell_flashes), 6, 70)), color.lerp(Color.WHITE, 0.45 * Settings.spell_flashes))
	var ring := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 0.82
	torus.outer_radius = 1.0
	torus.rings = 28
	torus.ring_segments = 6
	ring.mesh = torus
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = Color(color.r, color.g, color.b, lerpf(0.22, 0.9, Settings.spell_flashes))
	ring.material_override = m
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(ring)
	ring.global_position = _ground_at(parent, pos, 0.12)
	ring.scale = Vector3.ONE * 0.2
	var tw := ring.create_tween()
	tw.tween_property(ring, "scale", Vector3(radius, 0.4, radius), 0.32).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.parallel().tween_property(m, "albedo_color:a", 0.0, 0.32)
	tw.tween_callback(ring.queue_free)
	var flash := Fx.glow(Fx.vis(element), (2.6 + radius) * Settings.spell_flashes, 2.5 + radius * 1.5)
	flash.light_color = color
	parent.add_child(flash)
	flash.global_position = pos + Vector3(0, 0.6, 0)
	var tl := flash.create_tween()
	tl.tween_property(flash, "light_energy", 0.0, 0.35)
	tl.tween_callback(flash.queue_free)


## Výbuch kouzla (D-276): každý element má vlastní animaci (tools/art/explosions.py). Jeden sprite, žádné částice.
static func explosion(parent: Node, pos: Vector3, element: int, size := 1.0) -> AnimatedSprite3D:
	if parent == null:
		return null
	var sprite := AnimatedSprite3D.new()
	sprite.name = "Explosion"
	sprite.sprite_frames = _boom_frames(clampi(element, 0, 8))
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = false
	sprite.no_depth_test = true
	sprite.render_priority = 5
	sprite.pixel_size = 0.032 * size
	sprite.modulate.a = lerpf(0.55, 1.0, Settings.spell_flashes)
	parent.add_child(sprite)
	sprite.global_position = pos
	sprite.animation_finished.connect(sprite.queue_free)
	sprite.play("default")
	Audio.play_sfx("boom", linear_to_db(clampf(0.35 * size, 0.1, 1.0)), BOOM_PITCH[clampi(element, 0, 8)])
	if Settings.graphics_quality != Settings.Graphics.PERFORMANCE:
		impact(parent, pos, element, 1.2 * size)
	return sprite


const BOOMS := "res://assets/sprites/effects/booms.json"
const BOOM_PITCH := [1.3, 0.9, 1.7, 1.9, 0.7, 1.1, 1.5, 1.6, 0.6]
static var _booms: Dictionary = {}

static func _boom_frames(element: int) -> SpriteFrames:
	if _booms.has(element):
		return _booms[element]
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BOOMS))
	var sheet: Texture2D = load("res://assets/sprites/effects/boom_%s.png" % info.elements[element])
	var made := SpriteFrames.new()
	made.set_animation_loop("default", false)
	made.set_animation_speed("default", float(info.fps))
	var cell := Vector2(info.frame_size[0], info.frame_size[1])
	for i in int(info.frames):
		var frame := AtlasTexture.new()
		frame.atlas = sheet
		frame.region = Rect2(Vector2(cell.x * i, 0), cell)
		made.add_frame("default", frame)
	_booms[element] = made
	return made


## Otřes kamery (pokud je aktivní FollowCamera).
static func shake(node: Node, strength: float, seconds: float) -> void:
	if node == null or not node.is_inside_tree():
		return
	var cam := node.get_viewport().get_camera_3d()
	if cam and cam.has_method("shake"):
		cam.shake(strength, seconds)


static func _additive(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.no_depth_test = false
	m.albedo_color = color
	return m


## Sek útoku (D-124): svítící srpek před útočníkem ve směru dir, rychle se protáhne a zmizí.
static func slash(parent: Node, pos: Vector3, dir: Vector3, color: Color, size := 0.9) -> MeshInstance3D:
	if parent == null:
		return null
	dir.y = 0.0
	if dir.length() < 0.01:
		dir = Vector3.FORWARD
	dir = dir.normalized()
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var steps := 14
	for i in steps + 1:
		var t := float(i) / steps
		var a := lerpf(-1.1, 1.1, t)
		var w := sin(t * PI) * 0.28 * size
		var r := size
		mesh.surface_set_color(Color(color.r, color.g, color.b, sin(t * PI)))
		mesh.surface_add_vertex(Vector3(sin(a) * (r + w), 0.0, -cos(a) * (r + w)))
		mesh.surface_add_vertex(Vector3(sin(a) * (r - w), 0.0, -cos(a) * (r - w)))
	mesh.surface_end()
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := _additive(Color(color.r, color.g, color.b, 1.0))
	m.vertex_color_use_as_albedo = true
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	mi.global_position = pos
	mi.look_at(pos + dir, Vector3.UP)
	mi.rotate_object_local(Vector3.RIGHT, deg_to_rad(-25))
	mi.scale = Vector3.ONE * 0.6
	var tw := mi.create_tween()
	tw.tween_property(mi, "scale", Vector3.ONE * 1.15, 0.14).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(m, "albedo_color:a", 0.0, 0.22).set_delay(0.06)
	tw.tween_callback(mi.queue_free)
	return mi


## Varování na zemi (D-124): průhledný pruh/klín od `from` k `to`, během `seconds` se plní barvou.
static func telegraph(parent: Node, from: Vector3, to: Vector3, width: float, seconds: float, color: Color) -> Node3D:
	if parent == null:
		return null
	var root := Node3D.new()
	root.name = "Telegraph"
	parent.add_child(root)
	var world := GridWorld.terrain_of(parent)
	var lift := 0.16 if world != null and world.has_relief() else 0.06
	var flat_from := _ground_at(parent, from, lift)      # ve svahu leží varování na zemi, ne ve výšce nula
	var flat_to := _ground_at(parent, to, lift)
	var length := maxf(0.5, flat_from.distance_to(flat_to))
	root.global_position = flat_from
	if flat_to.distance_to(flat_from) > 0.01:
		root.look_at(flat_to, Vector3.UP)
	var back := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(width, length)
	back.mesh = plane
	back.position = Vector3(0, 0, -length / 2.0)
	var mb := _additive(Color(color.r, color.g, color.b, 0.22))
	back.material_override = mb
	back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(back)
	var edge_material := StandardMaterial3D.new()
	edge_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	edge_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	edge_material.albedo_color = Color("#ffcf82")
	if width >= 0.5:
		for side in [-1, 1]:
			var edge := MeshInstance3D.new()
			var strip := PlaneMesh.new()
			strip.size = Vector2(0.092, length)
			edge.mesh = strip
			edge.position = Vector3(float(side) * width * 0.5, 0.023, -length * 0.5)
			edge.material_override = edge_material
			edge.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(edge)
		for end in [0.0, -length]:
			var cap := MeshInstance3D.new()
			var crossbar := PlaneMesh.new()
			crossbar.size = Vector2(width, 0.092)
			cap.mesh = crossbar
			cap.position = Vector3(0, 0.023, end)
			cap.material_override = edge_material
			cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(cap)
	var fill := MeshInstance3D.new()
	var plane2 := PlaneMesh.new()
	plane2.size = Vector2(width * 0.9, length)
	fill.mesh = plane2
	fill.position = Vector3(0, 0.01, -length / 2.0)
	var mf := _additive(Color(color.r, color.g, color.b, 0.55))
	fill.material_override = mf
	fill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(fill)
	fill.scale = Vector3(1, 1, 0.02)
	var tw := root.create_tween()
	fill.position.z = 0.0
	tw.tween_property(fill, "scale", Vector3.ONE, seconds)
	tw.parallel().tween_property(fill, "position:z", -length / 2.0, seconds)
	tw.parallel().tween_property(mb, "albedo_color:a", 0.42, seconds).set_trans(Tween.TRANS_SINE)
	tw.tween_property(mf, "albedo_color:a", 0.0, 0.18)
	tw.parallel().tween_property(mb, "albedo_color:a", 0.0, 0.18)
	tw.parallel().tween_property(edge_material, "albedo_color:a", 0.0, 0.18)
	tw.tween_callback(root.queue_free)
	return root


static func _ground_at(parent: Node, pos: Vector3, offset: float) -> Vector3:
	var world := GridWorld.terrain_of(parent)
	return world.grounded_below(pos, offset) if world != null else Vector3(pos.x, offset, pos.z)


static func _slope_ring(parent: Node, world: GridWorld, pos: Vector3, radius: float, color: Color, seconds: float) -> void:
	var shape := ImmediateMesh.new()
	var instance := MeshInstance3D.new()
	instance.mesh = shape
	instance.material_override = _additive(color)
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	instance.global_position = pos
	var fill := func(progress: float):
		shape.clear_surfaces()
		shape.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		var reach := lerpf(0.25, radius, progress)
		for index in 40:
			var a := Vector3(cos(TAU * index / 40.0), 0, sin(TAU * index / 40.0))
			var b := Vector3(cos(TAU * (index + 1) / 40.0), 0, sin(TAU * (index + 1) / 40.0))
			var inner := maxf(0.1, reach - 0.12)
			for offset: Vector3 in [a * inner, a * reach, b * reach, a * inner, b * reach, b * inner]:
				shape.surface_add_vertex(world.grounded_below(pos + offset, 0.12) - pos)
		shape.surface_end()
	var surface := instance.material_override as StandardMaterial3D
	surface.cull_mode = BaseMaterial3D.CULL_DISABLED
	var anim := instance.create_tween()
	anim.tween_method(fill, 0.0, 1.0, seconds).set_ease(Tween.EASE_OUT)
	anim.parallel().tween_property(surface, "albedo_color:a", 0.0, seconds).set_ease(Tween.EASE_IN)
	anim.tween_callback(instance.queue_free)


## Prstenec rázové vlny po zemi (dopad nabitého útoku).
static func shockwave(parent: Node, pos: Vector3, radius: float, color: Color, seconds := 0.45) -> void:
	if parent == null:
		return
	var world := GridWorld.terrain_of(parent)
	if world != null and world.has_relief():
		_slope_ring(parent, world, pos, radius, color, seconds)
		return
	for k in 2:
		var ring := MeshInstance3D.new()
		var torus := TorusMesh.new()
		torus.inner_radius = 0.9
		torus.outer_radius = 1.0
		torus.rings = 40
		torus.ring_segments = 6
		ring.mesh = torus
		var m := _additive(Color(color.r, color.g, color.b, 0.95))
		ring.material_override = m
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(ring)
		ring.global_position = Vector3(pos.x, 0.1, pos.z)
		ring.scale = Vector3(0.3, 0.3, 0.3)
		var tw := ring.create_tween()
		tw.tween_interval(k * 0.09)
		tw.tween_property(ring, "scale", Vector3(radius, 0.5, radius) * (1.0 - k * 0.3), seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tw.parallel().tween_property(m, "albedo_color:a", 0.0, seconds)
		tw.tween_callback(ring.queue_free)


## D-151: tvar efektu reakce – každá rodina reakcí má vlastní siluetu, aby šla poznat i v chumlu.
## cloud (pára, mrak), bolt (výboj z nebe), pillar (sloup ohně/temnoty), spikes (ledové hroty), ring (otřes),
## bubbles (jed), star (paprsky světla/zatmění), vortex (vír).
static func reaction_shape(parent: Node, pos: Vector3, shape: String, color: Color) -> void:
	if parent == null or not parent.is_inside_tree():
		return
	var root := Node3D.new()
	root.name = "Reaction_" + shape
	parent.add_child(root)
	root.global_position = _ground_at(parent, pos, 0.05)
	var life := 0.55
	match shape:
		"cloud":
			for i in 7:
				var a := TAU * i / 7.0
				var puff := _ball(root, color.lerp(Color.WHITE, 0.5), 0.35 + 0.1 * (i % 3))
				puff.position = Vector3(cos(a) * 0.5, 0.5 + 0.2 * (i % 2), sin(a) * 0.5)
				_grow(puff, 2.2, life * 1.4)
			life = 0.8
		"bolt":
			var mesh := ImmediateMesh.new()
			mesh.surface_begin(Mesh.PRIMITIVE_LINE_STRIP)
			var x := 0.0
			var z := 0.0
			for k in 9:
				mesh.surface_add_vertex(Vector3(x, 6.0 - k * 0.75, z))
				x = randf_range(-0.35, 0.35)
				z = randf_range(-0.35, 0.35)
			mesh.surface_end()
			var mi := MeshInstance3D.new()
			mi.mesh = mesh
			mi.material_override = _additive(color.lerp(Color.WHITE, 0.4))
			root.add_child(mi)
			if Settings.graphics_quality != Settings.Graphics.PERFORMANCE and Settings.spell_flashes > 0.0:
				var flash := OmniLight3D.new()
				flash.light_color = color
				flash.light_energy = 4.0 * Settings.spell_flashes
				flash.omni_range = 5.0
				flash.position.y = 1.5
				root.add_child(flash)
				root.create_tween().tween_property(flash, "light_energy", 0.0, life)
		"pillar":
			var col := MeshInstance3D.new()
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.25
			cyl.bottom_radius = 0.6
			cyl.height = 3.2
			col.mesh = cyl
			col.position.y = 1.6
			col.material_override = _additive(Color(color.r, color.g, color.b, 0.75))
			root.add_child(col)
			col.scale = Vector3(0.3, 0.05, 0.3)
			var tw := col.create_tween()
			tw.tween_property(col, "scale", Vector3(1.0, 1.0, 1.0), 0.16).set_ease(Tween.EASE_OUT)
			tw.tween_property(col, "scale", Vector3(0.1, 1.2, 0.1), life)
		"spikes":
			for i in 8:
				var a := TAU * i / 8.0
				var sp := MeshInstance3D.new()
				var cone := CylinderMesh.new()
				cone.top_radius = 0.0
				cone.bottom_radius = 0.16
				cone.height = 1.0 + 0.3 * (i % 2)
				sp.mesh = cone
				sp.material_override = _additive(color.lerp(Color.WHITE, 0.3))
				root.add_child(sp)
				sp.position = Vector3(cos(a) * 0.7, 0.0, sin(a) * 0.7)
				sp.rotation = Vector3(sin(a) * 0.5, 0, -cos(a) * 0.5)
				sp.scale = Vector3(1, 0.05, 1)
				sp.create_tween().tween_property(sp, "scale", Vector3.ONE, 0.12).set_ease(Tween.EASE_OUT)
		"ring":
			shockwave(parent, pos, 3.6, color, 0.5)
		"bubbles":
			for i in 10:
				var b := _ball(root, color, 0.12 + 0.05 * (i % 3))
				b.position = Vector3(randf_range(-0.7, 0.7), 0.1, randf_range(-0.7, 0.7))
				var tw := b.create_tween()
				tw.tween_property(b, "position:y", 0.6 + randf() * 1.2, life * 1.3).set_delay(i * 0.03)
				tw.parallel().tween_property(b, "scale", Vector3.ONE * 1.6, life * 1.3)
			life = 0.75
		"star":
			for i in 10:
				var a := TAU * i / 10.0
				var ray := MeshInstance3D.new()
				var box := BoxMesh.new()
				box.size = Vector3(0.08, 0.08, 1.6)
				ray.mesh = box
				ray.material_override = _additive(color.lerp(Color.WHITE, 0.5))
				root.add_child(ray)
				ray.position = Vector3(0, 1.0, 0)
				ray.rotation = Vector3(0.35 * sin(a * 3.0), a, 0)
				ray.translate_object_local(Vector3(0, 0, -0.9))
				ray.scale = Vector3(1, 1, 0.1)
				ray.create_tween().tween_property(ray, "scale", Vector3(1, 1, 1.3), 0.15)
		"vortex":
			for i in 3:
				var ring := MeshInstance3D.new()
				var torus := TorusMesh.new()
				torus.inner_radius = 0.75 - i * 0.18
				torus.outer_radius = 0.85 - i * 0.18
				ring.mesh = torus
				ring.material_override = _additive(Color(color.r, color.g, color.b, 0.8))
				root.add_child(ring)
				ring.position.y = 0.3 + i * 0.55
				var tw := ring.create_tween()
				tw.tween_property(ring, "rotation:y", TAU * (2 - i), life)
				tw.parallel().tween_property(ring, "position:y", ring.position.y + 0.8, life)
	var fade := root.create_tween()
	fade.tween_interval(life)
	fade.tween_callback(root.queue_free)


static func _ball(parent: Node3D, color: Color, radius: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = radius
	sphere.height = radius * 2.0
	sphere.radial_segments = 8
	sphere.rings = 4
	mi.mesh = sphere
	mi.material_override = _additive(Color(color.r, color.g, color.b, 0.55))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


static func _grow(node: Node3D, factor: float, seconds: float) -> void:
	var tw := node.create_tween()
	tw.tween_property(node, "scale", Vector3.ONE * factor, seconds).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(node, "position:y", node.position.y + 0.6, seconds)


## D-150: obří runa vyrytá do země pod bossem – kruh, hvězda a znaky se dokreslují během `seconds`.
static func ground_rune(parent: Node, pos: Vector3, radius: float, seconds: float, color: Color) -> Node3D:
	if parent == null:
		return null
	var root := Node3D.new()
	root.name = "ChargeRune"
	parent.add_child(root)
	root.global_position = _ground_at(parent, pos, 0.07)
	var strokes: Array = []
	var seg := 48
	for i in seg:   # vnější a vnitřní kruh
		var a0 := TAU * i / seg
		var a1 := TAU * (i + 1) / seg
		strokes.append([Vector3(cos(a0), 0, sin(a0)) * radius, Vector3(cos(a1), 0, sin(a1)) * radius])
		strokes.append([Vector3(cos(a0), 0, sin(a0)) * radius * 0.82, Vector3(cos(a1), 0, sin(a1)) * radius * 0.82])
	for i in 5:     # pentagram
		var a0 := TAU * i / 5.0 - PI / 2.0
		var a1 := TAU * (i + 2) / 5.0 - PI / 2.0
		strokes.append([Vector3(cos(a0), 0, sin(a0)) * radius * 0.82, Vector3(cos(a1), 0, sin(a1)) * radius * 0.82])
	for i in 8:     # znaky mezi kruhy
		var a := TAU * i / 8.0
		var c := Vector3(cos(a), 0, sin(a)) * radius * 0.91
		var t := Vector3(-sin(a), 0, cos(a)) * 0.16
		strokes.append([c - t, c + t])
		strokes.append([c - t * 0.2 + Vector3(cos(a), 0, sin(a)) * 0.12, c + t * 0.2 - Vector3(cos(a), 0, sin(a)) * 0.12])
	var mesh := ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := _additive(Color(color.r, color.g, color.b, 0.95))
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	var glow := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = 0.01
	glow.mesh = disc
	var mg := _additive(Color(color.r, color.g, color.b, 0.0))
	glow.material_override = mg
	glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(glow)
	var draw := func(k: float) -> void:
		mesh.clear_surfaces()
		var n := int(ceil(strokes.size() * clampf(k, 0.0, 1.0)))
		if n <= 0:
			return
		mesh.surface_begin(Mesh.PRIMITIVE_LINES)
		for j in n:
			mesh.surface_add_vertex(strokes[j][0])
			mesh.surface_add_vertex(strokes[j][1])
		mesh.surface_end()
	var tw := root.create_tween()
	tw.tween_method(draw, 0.0, 1.0, maxf(0.1, seconds * 0.8))
	tw.parallel().tween_property(mg, "albedo_color:a", 0.28, seconds)
	tw.parallel().tween_property(root, "rotation:y", 0.6, seconds)
	return root
