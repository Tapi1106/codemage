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
static func zone(parent: Node, pos: Vector3, kind: String, radius: float, seconds: float, source: Node) -> Node3D:
	var z = load("res://scripts/combat/element_zone.gd").new()
	z.kind = kind
	z.radius = radius
	z.seconds = seconds
	z.source = source
	parent.add_child(z)
	z.global_position = Vector3(pos.x, 0.03, pos.z)
	return z


## Plovoucí text nad cílem (reakce, kritický zásah, svitek).
static func float_text(parent: Node, pos: Vector3, text: String, color: Color, size := 64) -> void:
	if parent == null:
		return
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
	tw.tween_property(l, "global_position", l.global_position + Vector3(0, 1.1, 0), 1.1).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 1.1).set_delay(0.45)
	tw.tween_callback(l.queue_free)


## Epický zásah: jiskry v barvě elementu, rozpínající se prstenec rázové vlny a krátký záblesk světla.
static func impact(parent: Node, pos: Vector3, element: int, radius := 0.8) -> void:
	if parent == null:
		return
	var color: Color = Skills.element_color(element)
	Fx.burst(parent, pos, Fx.vis(element), int(clampf(18 + radius * 14, 18, 70)), color.lerp(Color.WHITE, 0.45))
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
	m.albedo_color = Color(color.r, color.g, color.b, 0.9)
	ring.material_override = m
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(ring)
	ring.global_position = Vector3(pos.x, 0.12, pos.z)
	ring.scale = Vector3.ONE * 0.2
	var tw := ring.create_tween()
	tw.tween_property(ring, "scale", Vector3(radius, 0.4, radius), 0.32).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.parallel().tween_property(m, "albedo_color:a", 0.0, 0.32)
	tw.tween_callback(ring.queue_free)
	var flash := Fx.glow(Fx.vis(element), 2.6 + radius, 2.5 + radius * 1.5)
	flash.light_color = color
	parent.add_child(flash)
	flash.global_position = pos + Vector3(0, 0.6, 0)
	var tl := flash.create_tween()
	tl.tween_property(flash, "light_energy", 0.0, 0.35)
	tl.tween_callback(flash.queue_free)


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
	var flat_from := Vector3(from.x, 0.06, from.z)
	var flat_to := Vector3(to.x, 0.06, to.z)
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
	tw.tween_callback(root.queue_free)
	return root


## Prstenec rázové vlny po zemi (dopad nabitého útoku).
static func shockwave(parent: Node, pos: Vector3, radius: float, color: Color, seconds := 0.45) -> void:
	if parent == null:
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
