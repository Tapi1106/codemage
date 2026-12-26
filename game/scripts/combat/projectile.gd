class_name Projectile
extends Area3D
## Střela kouzla. Element určuje barvu (sprite) a bonus proti slabině nepřítele.

const SPEED := 9.0
const LIFETIME := 1.6
const MIN_RANGE := 1.0
const MAX_PROGRAMMED_RANGE := 30.0
const ELEMENT_NAMES := ["neutral", "fire", "water", "lightning", "earth", "heal", "hack"]  ## řádky sprite sheetu (vizuál)

var direction := Vector3.FORWARD
var damage := 8
var element := 0
var shape := ""                 ## vlastní tvar střely monstra (MonsterShot), prázdný = podle elementu
var leaves_zone := false
var mix := -1
var team := "player"           ## player | enemy
var source: Node
var cast_id := 0
var wand_refund: Dictionary = {}
var _remaining := 0.0
var _range := -1.0
var _fading := false
var _pierce := 0                 ## Vítr: kolika nepřáteli ještě proletí (D-122)
var _hit: Array = []
var _pushed_clouds: Array[Node3D] = []
var _speed := SPEED

static var _frames: SpriteFrames


static func spawn(parent: Node, p_source: Node, pos: Vector3, dir: Vector3, p_damage: int, p_element: int, p_team: String, p_range := -1.0, p_shape := "") -> Projectile:
	var p := Projectile.new()
	p.source = p_source
	p.direction = dir.normalized() if dir.length() > 0.001 else Vector3.FORWARD
	p.damage = p_damage
	p.element = clampi(p_element, 0, 8)
	p.team = p_team
	p._range = p_range
	p.shape = p_shape
	parent.add_child(p)
	p.global_position = pos
	if p_team == "player":
		SpellLook.muzzle(parent, pos, p.element)   # D-176: záblesk u hůlky
	return p


static func frames() -> SpriteFrames:
	if _frames:
		return _frames
	_frames = SpriteFrames.new()
	_frames.remove_animation("default")
	var tex: Texture2D = load("res://assets/sprites/effects/projectiles.png")
	for row in ELEMENT_NAMES.size():
		var n: String = ELEMENT_NAMES[row]
		_frames.add_animation(n)
		_frames.set_animation_speed(n, 12.0)
		for i in 4:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(i * 8, row * 8, 8, 8)
			_frames.add_frame(n, at)
	return _frames


func _ready() -> void:
	collision_layer = 8
	collision_mask = 1 | (4 if team == "player" else 2)
	monitoring = true
	var body := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.22
	body.shape = sphere
	add_child(body)
	var sprite := AnimatedSprite3D.new()
	sprite.sprite_frames = frames()
	sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	var epic := team == "player" and Skills.has("arcane_epic")
	sprite.pixel_size = Visual.SPRITE_PIXEL * (3.0 if epic else 2.5)
	sprite.shaded = false
	var color: Color = Skills.element_color(element)
	sprite.modulate = Color.WHITE.lerp(color, 0.6)
	sprite.visible = shape == "" and element in [3, 6]   # D-176: tvar dělá SpellLook; pixelový sprite zůstává jen u blesku a větru
	sprite.play(ELEMENT_NAMES[Fx.vis(element)])
	add_child(sprite)
	if element != 8:   # stín nezáří
		add_child(_halo(color.darkened(0.25), 0.7 if epic else 0.55))
	if shape == "":
		SpellLook.dress(self, element, epic)   # D-176: tvar střely podle elementu
	else:
		MonsterShot.dress(self, shape, element)
	add_child(Fx.trail(Fx.vis(element), color.lerp(Color.WHITE, 0.5), 40 if epic else 32))
	if team == "player" or Settings.graphics_quality != Settings.Graphics.PERFORMANCE:
		var light := Fx.glow(Fx.vis(element), 1.1 if epic else 0.8, 3.0)
		light.light_color = color
		add_child(light)
	if element == 6:
		_pierce = int(Balance.elements.wind.pierce) + int(Skills.param("wind_gust", "pierce", 0))
		_speed = SPEED * float(Skills.param("wind_tornado", "speed_mult", 1.0))
	_range = _speed * LIFETIME if _range < 0.0 else programmed_range(_range)
	_remaining = _range
	body_entered.connect(_on_body_entered)
	SpellLook.shot_sound(element, -4.0 if team == "player" else -9.0)


## Zářící svatozář kolem střely (aditivní kruh s měkkým okrajem) – kouzla působí silněji, ale zůstávají pixelová.
static func _halo(color: Color, size: float) -> MeshInstance3D:
	var g := Gradient.new()
	g.set_color(0, Color(color.r, color.g, color.b, 0.55))
	g.set_color(1, Color(color.r, color.g, color.b, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 32
	tex.height = 32
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_texture = tex
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	var q := QuadMesh.new()
	q.size = Vector2(size, size) * 2.0
	var mi := MeshInstance3D.new()
	mi.name = "Halo"
	mi.mesh = q
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Blesk přeskočí na další nepřátele v dosahu (DESIGN 3.3 + Strom dovedností).
func chain_lightning(first: Node3D) -> void:
	var cfg: Dictionary = Balance.elements.lightning
	var hit: Array = [first]
	var from := first
	var dmg := float(damage)
	var falloff := float(Skills.param("lightning_conduct", "falloff", cfg.chain_falloff))
	var reach := float(cfg.chain_range) * float(Skills.param("lightning_storm", "range_mult", 1.0))
	var wet := first is Enemy and float(first.wet_time) > 0.0
	if wet:
		reach *= 1.3
		falloff = minf(1.0, falloff + 0.15)
	for i in int(cfg.chain_targets) + int(Skills.param("lightning_arc", "chain", 0)):
		dmg *= falloff
		var best: Node3D = null
		var best_d := reach
		for e in get_tree().get_nodes_in_group("enemies"):
			if e in hit or not e.is_alive():
				continue
			var d: float = e.global_position.distance_to(from.global_position)
			if d < best_d:
				best_d = d
				best = e
		if best == null:
			return
		_bolt(from.global_position + Vector3(0, 0.6, 0), best.global_position + Vector3(0, 0.6, 0))
		Fx.burst(get_parent(), best.global_position + Vector3(0, 0.5, 0), 3, 14)
		best.set("last_cast_id", cast_id)
		if best is Enemy:
			best.take_hit(maxi(1, int(round(dmg))), 3, source, true)
		else:
			best.take_hit(maxi(1, int(round(dmg))), 3, source)
		hit.append(best)
		from = best


## Klikatý blesk mezi dvěma body (krátce viditelný).
func _bolt(a: Vector3, b: Vector3) -> void:
	var im := ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("#fff4a8")
	mi.material_override = m
	im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP)
	for i in 9:
		var t := i / 8.0
		var jitter := Vector3(randf_range(-0.18, 0.18), randf_range(-0.18, 0.18), randf_range(-0.18, 0.18)) if i in range(1, 8) else Vector3.ZERO
		im.surface_add_vertex(a.lerp(b, t) + jitter)
	im.surface_end()
	get_parent().add_child(mi)
	var tw := mi.create_tween()
	tw.tween_interval(0.12)
	tw.tween_callback(mi.queue_free)


static func programmed_range(value: float) -> float:
	return clampf(value, MIN_RANGE, MAX_PROGRAMMED_RANGE) if is_finite(value) else SPEED * LIFETIME


func _physics_process(delta: float) -> void:
	if _remaining <= 0.0001:
		_fade_out()
		return
	var step := minf(_remaining, _speed * delta)
	var next_position := global_position + direction * step
	if team == "player" and step > 0.0:
		var excluded: Array[RID] = []
		if is_instance_valid(source) and source is CollisionObject3D:
			excluded.append(source.get_rid())
		for body in _hit:
			if is_instance_valid(body) and body is CollisionObject3D:
				excluded.append(body.get_rid())
		var query := PhysicsRayQueryParameters3D.create(global_position, next_position, collision_mask, excluded)
		var hit := get_world_3d().direct_space_state.intersect_ray(query)
		if not hit.is_empty():
			_remaining -= global_position.distance_to(hit.position)
			global_position = hit.position
			_on_body_entered(hit.collider)
			return
	global_position = next_position
	_remaining -= step
	if team == "player" and element == 6:
		for cloud in get_tree().get_nodes_in_group("steam_clouds"):
			if not cloud in _pushed_clouds and SpellHost.to_vec2(cloud.global_position - global_position).length_squared() <= cloud.radius * cloud.radius:
				cloud.push_cloud(direction)
				_pushed_clouds.append(cloud)


func _fade_out() -> void:
	_fading = true
	_leave_zone()
	set_physics_process(false)
	set_deferred("monitoring", false)
	if team == "player" and _hit.is_empty():
		_record_outcome("Střela minula a vyhasla na konci dosahu." if Loc.language == "cs" else "The shot missed and faded at its range limit.")
	var fade := create_tween().set_parallel()
	for child in get_children():
		if child is GPUParticles3D:
			child.emitting = false
		elif child is OmniLight3D:
			fade.tween_property(child, "light_energy", 0.0, 0.22)
		elif child is VisualInstance3D:
			fade.tween_property(child, "scale", Vector3.ZERO, 0.22).set_ease(Tween.EASE_IN)
	fade.chain().tween_callback(queue_free)


func _refund_at_range() -> void:
	if wand_refund.is_empty() or wand_refund.used or _remaining > _range * 0.25:
		return
	if is_instance_valid(source) and source is Player and not source.is_dead:
		source.mana = minf(source.max_mana, source.mana + int(wand_refund.mana))
		source.stats_changed.emit()
		wand_refund.used = true


func _record_outcome(outcome: String) -> void:
	if team == "player" and is_instance_valid(source) and source is Player:
		source.caster.record_projectile(cast_id, outcome)


func _leave_zone() -> void:
	if leaves_zone and team == "enemy":
		MonsterMagic.spawn(get_parent(), global_position, element, mix, damage, source if is_instance_valid(source) else null)


func _on_body_entered(body: Node) -> void:
	if _fading or is_queued_for_deletion() or body == source or body in _hit:
		return
	if team == "player" and body.has_method("receive_element"):
		body.receive_element(element)
		queue_free()
		return
	if team == "player":
		SpellEffects.impact(get_parent(), global_position, element, 0.9)
		SpellLook.impact_extra(get_parent(), global_position, element, 0.9)
		SpellLook.impact_sound(element, -3.0, global_position)
	else:
		Fx.burst(get_parent(), global_position, Fx.vis(element))
	if team == "player" and body.is_in_group("enemies"):
		if body.is_alive():
			body.set("last_cast_id", cast_id)
			var weak: bool = body.get("config") is Dictionary and int(body.config.get("weakness", -1)) == element
			var dealt: int = body.take_hit(damage, element, source)
			_record_outcome(("Zásah %s za %d" if Loc.language == "cs" else "Hit %s for %d") % [str(body.get("display_name")) if body is Boss else str(body.config.get("name", body.name)) if body is Enemy else str(body.name), dealt])
			if dealt > 0:
				_refund_at_range()
				# D-154: přesný zásah = trefa do slabiny nepřítele → událost pro prsteny
				if weak and source is Player:
					Equipment.on_precise_hit(source)
			_hit.append(body)
			if element == 3:
				chain_lightning(body)
			if _pierce > 0:
				_pierce -= 1      # vítr proletí a letí dál
				return
			queue_free()
	elif team == "enemy" and body.is_in_group("player"):
		_leave_zone()
		if not Enemy.protected_by_town(source, body):
			body.take_damage(damage, element, source)
		queue_free()
	elif body is GridMap or body is StaticBody3D:
		_leave_zone()
		_record_outcome("Střelu zastavila překážka." if Loc.language == "cs" else "An obstacle stopped the shot.")
		queue_free()
