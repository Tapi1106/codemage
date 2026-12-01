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
