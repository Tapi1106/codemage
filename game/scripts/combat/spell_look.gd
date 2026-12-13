class_name SpellLook
extends RefCounted
## D-176: epický vzhled kouzel – tvar střely podle elementu, záblesk výstřelu, magický kruh při sesílání
## a zásahy s vlastním efektem a zvukem každého elementu.
## Elementy: 0 Arkána, 1 Oheň, 2 Led, 3 Blesk, 4 Země, 5 Jed, 6 Vítr, 7 Světlo, 8 Stín.

const SOUND_NAMES := ["arcane", "fire", "ice", "lightning", "earth", "poison", "wind", "light", "shadow"]


## Otáčí uzlem (rotující krystal, kámen, runový prstenec, spirála větru).
class Spin extends Node3D:
	var speed := Vector3.ZERO
	func _process(delta: float) -> void:
		rotation += speed * delta


## Pulzující velikost (jádro střely dýchá).
class Pulse extends MeshInstance3D:
	var base := 1.0
	var amount := 0.18
	var rate := 14.0
	var _t := 0.0
	func _process(delta: float) -> void:
		_t += delta
		scale = Vector3.ONE * base * (1.0 + amount * sin(_t * rate))


## Praskající výboje kolem bleskové střely – každých pár setin se klikatice překreslí.
class Crackle extends MeshInstance3D:
	var radius := 0.35
	var _t := 0.0
	func _ready() -> void:
		mesh = ImmediateMesh.new()
		_redraw()
	func _process(delta: float) -> void:
		_t += delta
		if _t >= 0.05:
			_t = 0.0
			_redraw()
	func _redraw() -> void:
		var im := mesh as ImmediateMesh
		im.clear_surfaces()
		im.surface_begin(Mesh.PRIMITIVE_LINES)
		for arc in 3:
			var dir := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
			var p := Vector3.ZERO
			for i in 4:
				var q := dir * radius * (i + 1) / 4.0 + Vector3(randf_range(-0.08, 0.08), randf_range(-0.08, 0.08), randf_range(-0.08, 0.08))
				im.surface_add_vertex(p)
				im.surface_add_vertex(q)
				p = q
		im.surface_end()


static func color_of(element: int) -> Color:
	return Skills.element_color(element)


static func _mat(color: Color, additive := true) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if additive:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = color
	return m


static func _sphere(radius: float, color: Color, additive := true, segments := 10) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = radius
	s.height = radius * 2.0
	s.radial_segments = segments
	s.rings = maxi(2, segments / 2)
	mi.mesh = s
	mi.material_override = _mat(color, additive)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func _particles(amount: int, lifetime: float, spread: float, speed: Vector2, gravity: float, color: Color, size := 0.25, additive := false) -> GPUParticles3D:
	var g := GPUParticles3D.new()
	g.amount = amount
	g.lifetime = lifetime
	g.local_coords = false
	var p := ParticleProcessMaterial.new()
	p.direction = Vector3(0, 1, 0)
	p.spread = spread
	p.initial_velocity_min = speed.x
	p.initial_velocity_max = speed.y
	p.gravity = Vector3(0, gravity, 0)
	p.scale_min = 0.5
	p.scale_max = 1.3
	var ramp := Gradient.new()
	ramp.set_color(0, Color(color.r, color.g, color.b, 1.0))
	ramp.set_color(1, Color(color.r, color.g, color.b, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = ramp
	p.color_ramp = gt
	g.process_material = p
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var m := _mat(Color.WHITE, additive)
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	q.material = m
	g.draw_pass_1 = q
	return g


## Obleče střelu do podoby jejího elementu. Vrací kořenový uzel ozdob (jméno "Look").
static func dress(parent: Node3D, element: int, epic := false) -> Node3D:
	var root := Node3D.new()
	root.name = "Look"
	parent.add_child(root)
	var color := color_of(element)
	var scale := 1.75 if epic else 1.4
	# zářivé jádro + barevný plášť, který dýchá
	var core := Pulse.new()
	var cs := SphereMesh.new()
	cs.radius = 0.1 * scale
	cs.height = 0.2 * scale
	cs.radial_segments = 8
	cs.rings = 4
	core.mesh = cs
	var hot := color.lerp(Color.WHITE, 0.35)
	core.material_override = _mat(Color(hot.r, hot.g, hot.b, 0.75))
	core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	core.name = "Core"
	root.add_child(core)
	var shell := _sphere(0.2 * scale, Color(color.r, color.g, color.b, 0.3))
	shell.name = "Shell"
	root.add_child(shell)
	match element:
		1:  # Oheň: plameny stoupají a odletují jiskry
			var flames := _particles(34, 0.45, 25.0, Vector2(0.6, 1.4), 2.5, Color("#ff8a2a"), 0.32)
			flames.name = "Flames"
			root.add_child(flames)
			var embers := _particles(16, 0.8, 180.0, Vector2(0.4, 1.2), -2.0, Color("#ffd15c"), 0.12)
			embers.name = "Embers"
			root.add_child(embers)
		2:  # Led: rotující krystal a padající mráz
			var spin := Spin.new()
			spin.name = "Crystal"
			spin.speed = Vector3(4.0, 7.0, 0.0)
			root.add_child(spin)
			var shard := MeshInstance3D.new()
			var prism := PrismMesh.new()
			prism.size = Vector3(0.22, 0.42, 0.22) * scale
			shard.mesh = prism
			shard.material_override = _mat(Color(0.55, 0.85, 1.0, 0.9), false)
			spin.add_child(shard)
			var tip := MeshInstance3D.new()
			tip.mesh = prism
			tip.rotation_degrees.x = 180.0
			tip.position.y = -0.2 * scale
			tip.material_override = _mat(Color(0.35, 0.7, 0.95, 0.9), false)
			spin.add_child(tip)
			var frost := _particles(22, 0.6, 180.0, Vector2(0.1, 0.4), -1.5, Color("#7fd8ff"), 0.14)
			frost.name = "Frost"
			root.add_child(frost)
		3:  # Blesk: praskající výboje
			var crackle := Crackle.new()
			crackle.name = "Crackle"
			crackle.radius = 0.42 * scale
			crackle.material_override = _mat(Color("#fff7c2"))
			crackle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(crackle)
			var sparks := _particles(20, 0.25, 180.0, Vector2(1.5, 3.0), 0.0, Color("#fff1a0"), 0.1, true)
			sparks.name = "Sparks"
			root.add_child(sparks)
		4:  # Země: rotující balvan a prach
			var spin := Spin.new()
			spin.name = "Boulder"
			spin.speed = Vector3(9.0, 3.0, 5.0)
			root.add_child(spin)
			var rock := Visual.model("rock")
			if rock:
				rock.scale = Vector3.ONE * 0.3 * scale
				spin.add_child(rock)
			var dust := _particles(20, 0.7, 60.0, Vector2(0.2, 0.6), -0.5, Color("#c9a27a"), 0.3)
			dust.name = "Dust"
			root.add_child(dust)
		5:  # Jed: bubliny a kapky
			var bubbles := _particles(24, 0.9, 40.0, Vector2(0.3, 0.8), 0.8, Color("#9be35a"), 0.18)
			bubbles.name = "Bubbles"
			root.add_child(bubbles)
			var drips := _particles(12, 0.6, 10.0, Vector2(0.0, 0.2), -6.0, Color("#5fbf2a"), 0.12)
			drips.name = "Drips"
			root.add_child(drips)
		6:  # Vítr: dvě jiskry krouží ve spirále
			var spin := Spin.new()
			spin.name = "Gust"
			spin.speed = Vector3(0.0, 0.0, 18.0)
			root.add_child(spin)
			for side in [-1.0, 1.0]:
				var orb := _sphere(0.07 * scale, Color(0.6, 0.95, 0.85, 0.9), false)
				orb.position = Vector3(0.28 * side, 0.0, 0.0) * scale
				spin.add_child(orb)
				var wisp := _particles(14, 0.35, 10.0, Vector2(0.0, 0.1), 0.0, Color("#9ff0d8"), 0.1)
				orb.add_child(wisp)
		7:  # Světlo: hvězdná záře se čtyřmi paprsky
			var spin := Spin.new()
			spin.name = "Star"
			spin.speed = Vector3(0.0, 0.0, 3.0)
			root.add_child(spin)
			for angle in [0.0, 90.0]:
				var ray := MeshInstance3D.new()
				var q := QuadMesh.new()
				q.size = Vector2(0.9, 0.08) * scale
				ray.mesh = q
				var m := _mat(Color(1.0, 0.97, 0.75, 0.9))
				m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
				ray.material_override = m
				ray.rotation_degrees.z = angle
				spin.add_child(ray)
			var motes := _particles(18, 0.6, 180.0, Vector2(0.2, 0.6), 0.5, Color("#fff6c8"), 0.12, true)
			motes.name = "Motes"
			root.add_child(motes)
		8:  # Stín: temné jádro, fialový plášť a kouř
			core.material_override = _mat(Color(0.08, 0.02, 0.14, 0.95), false)
			shell.material_override = _mat(Color(0.25, 0.08, 0.4, 0.75), false)
			var smoke := _particles(26, 0.8, 50.0, Vector2(0.1, 0.4), 0.6, Color("#6b3fa0"), 0.36)
			smoke.name = "Smoke"
			root.add_child(smoke)
		_:  # Arkána: rotující runový prstenec
			var spin := Spin.new()
			spin.name = "RuneRing"
			spin.speed = Vector3(2.0, 6.0, 0.0)
			root.add_child(spin)
			var ring := MeshInstance3D.new()
			var torus := TorusMesh.new()
			torus.inner_radius = 0.26 * scale
			torus.outer_radius = 0.31 * scale
			torus.rings = 20
			torus.ring_segments = 4
			ring.mesh = torus
			ring.material_override = _mat(Color(color.r, color.g, color.b, 0.9))
			spin.add_child(ring)
			var glyphs := _particles(14, 0.5, 180.0, Vector2(0.3, 0.8), 0.0, Color("#d7a8ff"), 0.12)
			glyphs.name = "Glyphs"
			root.add_child(glyphs)
	return root


## Záblesk u hůlky při výstřelu: rozpínající se koule, jiskry a krátké světlo.
static func muzzle(parent: Node, pos: Vector3, element: int) -> void:
	if parent == null or not parent.is_inside_tree():
		return
	var color := color_of(element)
	if Settings.spell_flashes <= 0.0:
		return
	var flash := _sphere(0.18, Color(color.r, color.g, color.b, 0.9 * Settings.spell_flashes))
	flash.name = "Muzzle"
	parent.add_child(flash)
	flash.global_position = pos
	var tw := flash.create_tween()
	tw.tween_property(flash, "scale", Vector3.ONE * 2.6, 0.16).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(flash.material_override, "albedo_color:a", 0.0, 0.16)
	tw.tween_callback(flash.queue_free)
	Fx.burst(parent, pos, Fx.vis(element), 10, color.lerp(Color.WHITE, 0.4))


## Animace sesílání: magický kruh pod mágem, sloup jisker, rázová vlna a záblesk hůlky.
## Typ kouzla určuje velikost (reflex < rituál < velký rituál < prastaré).
static func cast_flourish(caster: Node3D, element: int, spell_type := "reflex", seconds := 0.0) -> Node3D:
	if caster == null or not caster.is_inside_tree():
		return null
	var parent := caster.get_parent()
	var color := color_of(element)
	var size: float = {"reflex": 0.85, "ritual": 1.35, "grand_ritual": 1.7, "ancient": 2.2}.get(spell_type, 0.85)
	var hold := maxf(seconds, 0.35 if spell_type == "reflex" else 0.6)
	var pos := caster.global_position
	var circle := SpellEffects.ground_rune(parent, pos, size, hold * 0.6, color)
	if circle:
		circle.name = "CastCircle"
		var spin := circle.create_tween()
		spin.tween_property(circle, "rotation:y", circle.rotation.y + TAU * (0.5 if spell_type == "reflex" else 1.2), hold + 0.35)
		var fade := circle.create_tween()
		fade.tween_interval(hold)
		fade.tween_property(circle, "scale", Vector3(1.2, 1.0, 1.2), 0.12)
		fade.tween_property(circle, "scale", Vector3(0.01, 1.0, 0.01), 0.22).set_ease(Tween.EASE_IN)
		fade.tween_callback(circle.queue_free)
	var column := _particles(maxi(1, int(30 * size * Settings.spell_flashes)), 0.6, 12.0, Vector2(2.0, 4.0), 0.0, color.lerp(Color.WHITE, 0.3), 0.18)
	column.name = "CastColumn"
	column.one_shot = true
	column.explosiveness = 0.6
	var pm := column.process_material as ParticleProcessMaterial
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP
	pm.emission_ring_radius = size * 0.8
	pm.emission_ring_inner_radius = size * 0.6
	pm.emission_ring_height = 0.05
	parent.add_child(column)
	column.global_position = pos + Vector3(0, 0.1, 0)
	column.emitting = Settings.spell_flashes > 0.0
	parent.get_tree().create_timer(1.6, true, false, true).timeout.connect(column.queue_free)
	SpellEffects.shockwave(parent, pos + Vector3(0, 0.15, 0), size * 1.3, color, 0.4)
	var light := Fx.glow(Fx.vis(element), (2.2 + size) * Settings.spell_flashes, 2.5 + size * 2.0)
	light.light_color = color
	parent.add_child(light)
	light.global_position = pos + Vector3(0, 1.1, 0)
	var lt := light.create_tween()
	lt.tween_property(light, "light_energy", 0.0, hold + 0.2)
	lt.tween_callback(light.queue_free)
	if spell_type == "ancient":
		SpellEffects.shake(caster, 0.25, 0.35)
	elif spell_type == "grand_ritual":
		SpellEffects.shake(caster, 0.12, 0.25)
	return circle


## Zásah navíc k SpellEffects.impact: tvar podle elementu.
static func impact_extra(parent: Node, pos: Vector3, element: int, radius := 0.8) -> void:
	if parent == null or not parent.is_inside_tree() or Settings.spell_flashes <= 0.0:
		return
	radius *= lerpf(0.45, 1.0, Settings.spell_flashes)
	var color := color_of(element)
	match element:
		1:  # ohnivý sloup a kouř
			var fire := _particles(36, 0.55, 20.0, Vector2(2.5, 4.5), 1.0, Color("#ff7a20"), 0.35)
			_one_shot(parent, fire, pos)
		2:  # ledové střepy
			var shards := _particles(24, 0.5, 180.0, Vector2(2.5, 4.0), -9.0, Color("#e6fbff"), 0.16)
			_one_shot(parent, shards, pos)
		3:  # blesk z nebe
			var bolt := Crackle.new()
			bolt.radius = 2.2
			bolt.material_override = _mat(Color("#fff7c2"))
			parent.add_child(bolt)
			bolt.global_position = pos + Vector3(0, 0.2, 0)
			parent.get_tree().create_timer(0.14, true, false, true).timeout.connect(bolt.queue_free)
		4:  # prachový prstenec a otřes
			var dust := _particles(30, 0.7, 80.0, Vector2(1.5, 2.5), -3.0, Color("#b98d64"), 0.4)
			_one_shot(parent, dust, pos)
			SpellEffects.shake(parent, 0.08, 0.15)
		5:  # jedová cákanec
			var splash := _particles(26, 0.6, 70.0, Vector2(1.5, 3.0), -7.0, Color("#8fdc4c"), 0.2)
			_one_shot(parent, splash, pos)
		6:  # vír
			SpellEffects.shockwave(parent, pos + Vector3(0, 0.3, 0), radius * 1.6, Color("#e8fff8"), 0.3)
		7:  # světelný sloup
			var pillar := MeshInstance3D.new()
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.25
			cyl.bottom_radius = 0.35
			cyl.height = 3.0
			pillar.mesh = cyl
			pillar.material_override = _mat(Color(1.0, 0.97, 0.7, 0.6))
			parent.add_child(pillar)
			pillar.global_position = pos + Vector3(0, 1.4, 0)
			var tw := pillar.create_tween()
			tw.tween_property(pillar, "scale", Vector3(0.1, 1.2, 0.1), 0.35)
			tw.tween_callback(pillar.queue_free)
		8:  # implozní temnota
			var void_ball := _sphere(0.7 * radius + 0.3, Color(0.12, 0.03, 0.2, 0.85), false)
			parent.add_child(void_ball)
			void_ball.global_position = pos
			var tw := void_ball.create_tween()
			tw.tween_property(void_ball, "scale", Vector3.ONE * 0.05, 0.28).set_ease(Tween.EASE_IN)
			tw.tween_callback(void_ball.queue_free)
		_:  # arkánový runový kruh
			SpellEffects.shockwave(parent, pos + Vector3(0, 0.15, 0), radius * 1.3, color, 0.35)


static func _one_shot(parent: Node, g: GPUParticles3D, pos: Vector3) -> void:
	g.amount = maxi(1, int(g.amount * Settings.spell_flashes))
	g.one_shot = true
	g.explosiveness = 0.9
	parent.add_child(g)
	g.global_position = pos
	g.emitting = true
	parent.get_tree().create_timer(1.5, true, false, true).timeout.connect(g.queue_free)


static var _last_played: Dictionary = {}


## Stejný zvuk se nepřehraje častěji než jednou za 70 ms (kouzlo v cyklu jinak vrství desítky stejných zvuků).
static func allowed(sfx: String, now_ms: int = -1) -> bool:
	var now := Time.get_ticks_msec() if now_ms < 0 else now_ms
	if now - int(_last_played.get(sfx, -100000)) < 70:
		return false
	_last_played[sfx] = now
	return true


## Zvuk výstřelu a zásahu podle elementu (sfx_shot_<element>, sfx_impact_<element>).
static func shot_sound(element: int, volume_db := -4.0) -> void:
	var sfx: String = "shot_" + SOUND_NAMES[clampi(element, 0, 8)]
	if allowed(sfx):
		Audio.play_sfx(sfx, volume_db, randf_range(0.94, 1.06))


static func impact_sound(element: int, volume_db := -3.0, at = null) -> void:
	var sfx: String = "impact_" + SOUND_NAMES[clampi(element, 0, 8)]
	if allowed(sfx):
		if at is Vector3:   # D-195: zásah slyšet z místa dopadu
			Audio.play_sfx_at(sfx, at, volume_db, randf_range(0.92, 1.05))
		else:
			Audio.play_sfx(sfx, volume_db, randf_range(0.92, 1.05))
