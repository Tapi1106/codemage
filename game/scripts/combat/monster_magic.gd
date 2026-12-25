class_name MonsterMagic
extends "res://scripts/combat/element_zone.gd"
## Stopa po středové střele salvy. S hráčovou oblastí sdílí pohyb páry, zasahuje jen hráče.

const GROUP := &"monster_zones"
const LIMIT := 6
const FROST := ["ice", "blizzard", "glacier", "superconduct", "frostbite"]
const FLAMES := ["fire", "magma", "toxic_flame", "firestorm", "nightfire"]
const ELECTRIC := ["lightning", "storm", "plasma", "superconduct", "radiance"]
const COLORS := {
	"steam": Color("#bbe4ff"), "plasma": Color("#ff8069"), "magma": Color("#ff5721"),
	"toxic_flame": Color("#a3e834"), "firestorm": Color("#ff9a32"), "superconduct": Color("#8afffa"),
	"glacier": Color("#53afff"), "blizzard": Color("#aff4ff"), "quake": Color("#edaa4b"),
	"storm": Color("#94acff"), "toxic_cloud": Color("#87dc42"), "bog": Color("#83982c"),
	"frostbite": Color("#5aedba"), "radiance": Color("#fff493"), "eclipse": Color("#4b2968"),
	"nightfire": Color("#9e55e3"),
}

var element := 0
var damage := 1
var _terrain: GridWorld
var _color: Color
var _simple := false
static var _textures := {}
static var _flame: SpriteFrames


## Druhý element krouží okolo střely i na nejnižší kvalitu.
static func decorate(shot: Node3D, mix: int) -> void:
	if mix < 0:
		return
	var orbit := SpellLook.Spin.new()
	orbit.name = "Mix"
	orbit.speed = Vector3(3.0, 7.0, 5.0)
	shot.add_child(orbit)
	for side in [-1, 1]:
		var orb := SpellLook._sphere(0.115, Skills.element_color(mix), false, 8)
		orb.position.x = 0.41 * side
		orbit.add_child(orb)
		if Settings.graphics_quality != Settings.Graphics.PERFORMANCE:
			orb.add_child(Fx.trail(Fx.vis(mix), Color.WHITE, 8))


static func _peaceful(grid: GridWorld, pos: Vector3) -> bool:
	if grid == null or not grid.has_meta(&"world_origin") or WorldTerrain.meta.is_empty():
		return false
	# Grid ukládá sector_origin jako dvojici x, z.
	var origin: Vector2i = grid.get_meta(&"world_origin")
	# Preload by sestavil biomy ještě před naplněním Enemy.KINDS.
	var spawner = load("res://scripts/world/wild_spawner.gd")
	return spawner.is_peaceful(origin.x + floori(pos.x), origin.y + floori(pos.z))


static func spawn(parent: Node, pos: Vector3, first: int, mix: int, power: int, caster: Node) -> MonsterMagic:
	var grid := GridWorld.terrain_of(parent)
	if _peaceful(grid, pos):
		return null
	var tree := parent.get_tree()
	if tree.get_node_count_in_group(GROUP) >= LIMIT:
		var oldest := tree.get_first_node_in_group(GROUP) as MonsterMagic
		oldest._expire()
	var reaction := Skills.reaction(first, mix)
	var zone := MonsterMagic.new()
	zone.kind = str(reaction.get("id", Skills.element_id(first)))
	zone.element = first
	zone.source = caster
	zone.damage = maxi(1, roundi(power * 0.18))
	zone.radius = 1.25 if reaction.is_empty() else 1.55
	zone.seconds = 3.0 if reaction.is_empty() else 3.5
	zone._terrain = grid
	zone._color = COLORS.get(zone.kind, Skills.element_color(first))
	parent.add_child(zone)
	zone.global_position = SpellEffects._ground_at(parent, pos, 0.055)
	zone._build()
	if reaction.is_empty():
		SpellLook.impact_sound(first, -7.0, pos)
	else:
		var title := SpellEffects.float_text(zone, zone.global_position + Vector3.UP * 0.35,
			Skills.txt(reaction.name), zone._color.lightened(0.5), 52)
		title.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		title.render_priority = 12
		title.outline_render_priority = 11
		SpellEffects.reaction_shape(zone, pos, reaction.shape, zone._color)
		Audio.play_sfx_at("rx_" + str(reaction.sound), pos, -5.0)
	return zone


func _ready() -> void:
	add_to_group(GROUP)
	if kind == "steam":
		add_to_group("steam_clouds")
	_tick = TICK    # po dopadu má hráč čas uskočit


func _expire() -> void:
	remove_from_group(GROUP)
	if kind == "steam":
		remove_from_group("steam_clouds")
	hide()
	set_physics_process(false)
	queue_free()


func _physics_process(delta: float) -> void:
	_life += delta
	if _life >= seconds:
		_expire()
		return
	_mat.albedo_color.a = minf(1.0, (seconds - _life) * 2.0)
	if kind == "steam":
		if _drift.length_squared() > 0.01:
			_move_cloud(delta)
			if _peaceful(_terrain, global_position):
				_expire()
		return
	_tick -= delta
	if _tick > 0.0:
		return
	_tick += TICK
	var player := get_tree().get_first_node_in_group("player") as Player
	if player == null or player.is_dead or player.is_jumping() or player.jump_height() >= Player.JUMP_CLEAR:
		return
	var offset := player.global_position - global_position
	offset.y = 0.0
	if offset.length_squared() > radius * radius or _peaceful(_terrain, player.global_position):
		return
	if kind in FROST or kind == "bog":
		player.slow_time = maxf(player.slow_time, TICK + 0.1)
	if kind in ["wind", "quake"]:
		player.gust = (offset.normalized() if not offset.is_zero_approx() else Vector3.FORWARD) * 3.0
	player.take_damage(damage, element, source if is_instance_valid(source) else null)


func _build() -> void:
	_simple = Settings.graphics_quality == Settings.Graphics.PERFORMANCE
	_floor_mark()
	if kind == "arcane":
		SpellEffects.ground_rune(self, global_position, radius * 0.84, 0.6, _color.lightened(0.35))
	if kind in FLAMES:
		_flames()
	if kind in FROST or kind in ["earth", "quake"]:
		_spikes()
	if kind in ELECTRIC:
		var arc := SpellLook.Crackle.new()
		arc.radius = radius * 0.94
		arc.scale.y = 0.9 if kind == "storm" else 0.35
		arc.position.y = 0.28
		arc.material_override = SpellLook._mat(_color.lightened(0.65))
		arc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(arc)
	if kind in ["wind", "firestorm", "blizzard", "storm"]:
		_vortex()
	if kind in ["steam", "toxic_cloud", "poison", "bog", "toxic_flame"]:
		_bubbles(kind in ["steam", "toxic_cloud"])
	if _simple or kind == "steam":
		return
	_sparks()
	if kind not in ["shadow", "eclipse", "earth"]:
		var light := Fx.glow(Fx.vis(element), 0.9, radius * 2.2)
		light.light_color = _color
		light.position.y = 0.5
		add_child(light)


## Pixelový okraj vyznačuje dosah. Textura se pro každý druh nakreslí jen jednou.
func _floor_texture() -> Texture2D:
	if _textures.has(kind):
		return _textures[kind]
	var img := Image.create(48, 48, false, Image.FORMAT_RGBA8)
	var rim := _color.lightened(0.42)
	var base := _color.darkened(0.38)
	if kind in ["shadow", "eclipse", "nightfire"]:
		base = Color("#160d2b")
	elif kind == "magma":
		base = Color("#331924")
	if kind == "eclipse":
		rim = Color("#ffed9d")
	for y in 48:
		for x in 48:
			var p := (Vector2(x, y) - Vector2(23.5, 23.5)) / 24.0
			var r := p.length()
			if r > 1.0:
				continue
			var a := p.angle()
			var n := sin(16.0 * p.x + 2.0 * cos(p.y * 10.0)) + cos(14.0 * p.y + sin(p.x * 17.0))
			var c := Color(base.lerp(_color, 0.22 if n < 0.3 else 0.55), 0.78)
			if r > 0.94:
				c = rim
			elif kind in FROST and (absf(sin(a * 3.0)) * r < 0.055 or absf(r - 0.5 - cos(a * 6.0) * 0.1) < 0.03):
				c = rim
			elif kind in ["light", "radiance"] and (absf(r - 0.73) < 0.045 or r < 0.26 + 0.41 * pow(cos(a * 4.0), 8)):
				c = Color.WHITE
			elif kind == "magma" and absf(n) < 0.4:
				c = Color("#ffb936")
			elif kind in FLAMES and absf(n) < 0.3:
				c = _color.lightened(0.5)
			elif kind in ["shadow", "eclipse"] and r < 0.65:
				c = base
			elif kind == "wind" and sin(3.0 * a + r * 9.0) > 0.8:
				c = rim
			img.set_pixel(x, y, c)
	_textures[kind] = ImageTexture.create_from_image(img)
	return _textures[kind]


func _ground_offset(p: Vector3) -> Vector3:
	if _terrain == null:
		return p
	return _terrain.grounded_below(global_position + p, 0.055) - global_position


func _floor_mark() -> void:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := 8 if _terrain != null and _terrain.has_relief() else 1
	for z in steps + 1:
		for x in steps + 1:
			var uv := Vector2(x, z) / steps
			mesh.set_uv(uv)
			mesh.add_vertex(_ground_offset(Vector3(uv.x - 0.5, 0, uv.y - 0.5) * radius * 2.0))
			if x < steps and z < steps:
				var i := x + z * (steps + 1)
				for index in [i, i + 1, i + steps + 2, i, i + steps + 2, i + steps + 1]:
					mesh.add_index(index)
	_disc = MeshInstance3D.new()
	_disc.mesh = mesh.commit()
	_mat = SpellLook._mat(Color.WHITE, false)
	_mat.albedo_texture = _floor_texture()
	_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_disc.material_override = _mat
	_disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_disc)


func _flames() -> void:
	for i in (6 if _simple else 13):
		var flame := AnimatedSprite3D.new()
		flame.sprite_frames = _flame_frames()
		flame.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		flame.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		flame.shaded = false
		flame.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
		flame.pixel_size = 0.052 + 0.019 * (i % 3)
		flame.offset.y = 5.0
		flame.position = _ground_offset(Vector3.RIGHT.rotated(Vector3.UP, 2.4 * i) * radius * sqrt(i / (8.0 if _simple else 16.0)))
		match kind:
			"nightfire": flame.modulate = Color(0.23, 0.13, 5.0)
			"toxic_flame": flame.modulate = Color(0.4, 2.2, 0.7)
			"magma": flame.pixel_size *= 0.52
		add_child(flame)
		flame.play("default", 1.0 + 0.1 * (i % 3))
		flame.frame = i % 4


static func _flame_frames() -> SpriteFrames:
	if _flame == null:
		_flame = SpriteFrames.new()
		_flame.set_animation_speed("default", 8.0)
		for i in 4:
			var frame := AtlasTexture.new()
			frame.atlas = preload("res://assets/sprites/effects/flame.png")
			frame.region = Rect2(i * 8, 0, 8, 12)
			_flame.add_frame("default", frame)
	return _flame


func _spikes() -> void:
	var count := 5 if _simple else 9
	var cone := CylinderMesh.new()
	cone.radial_segments = 5
	cone.top_radius = 0.0
	cone.bottom_radius = 0.16 if kind in FROST else 0.24
	cone.height = 1.0
	for i in count:
		var a := TAU * i / count
		var point := Vector3(cos(a), 0.0, sin(a))
		var spike := MeshInstance3D.new()
		spike.mesh = cone
		spike.material_override = SpellLook._mat(_color.lightened(0.13 * (i % 4)), false)
		spike.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		spike.scale.y = (0.32 + (i % 3) * 0.14) * (1.7 if kind == "glacier" else 1.0)
		spike.position = _ground_offset(point * radius * (0.52 + 0.2 * (i % 2))) + Vector3.UP * spike.scale.y * 0.4
		spike.rotation = Vector3(point.z, 0, -point.x) * 0.35
		add_child(spike)


func _vortex() -> void:
	var spin := SpellLook.Spin.new()
	spin.speed.y = 5.0
	add_child(spin)
	for i in (2 if _simple else 4):
		var band := TorusMesh.new()
		band.outer_radius = radius * (0.45 + 0.13 * i)
		band.inner_radius = band.outer_radius - 0.055
		band.rings = 20
		band.ring_segments = 4
		var swirl := MeshInstance3D.new()
		swirl.mesh = band
		swirl.material_override = SpellLook._mat(Color(_color, 0.78), false)
		swirl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		swirl.position.y = 0.26 + i * 0.26
		swirl.rotation = Vector3(0.22, i * 2.1, 0)
		spin.add_child(swirl)


func _bubbles(cloud: bool) -> void:
	var size := radius * 0.48 if cloud else 0.1
	var count := 6 if _simple else 11
	for i in count:
		var c := _color.lightened(0.15 * (i % 4))
		var puff := SpellLook._sphere(size * (0.8 + (i % 3) * 0.16), Color(c, 0.32 if cloud else 0.92), false, 8)
		puff.position = _ground_offset(Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * radius * (0.55 if cloud else 0.8) * sqrt(float(i) / count))
		puff.position.y += size
		add_child(puff)
		var rise := puff.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
		rise.tween_property(puff, "position:y", puff.position.y + (0.14 * (i % 5) if cloud else 0.34), 0.6 + (i % 5) * 0.13)
		rise.tween_property(puff, "position:y", puff.position.y, 0.6 if cloud else 0.05)


func _sparks() -> void:
	var motes := Fx.trail(Fx.vis(element), _color.lightened(0.4), 24)
	motes.lifetime = 0.8
	var pm := motes.process_material as ParticleProcessMaterial
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(0.68, 0.02, 0.68) * radius
	pm.spread = 12.0
	pm.initial_velocity_min = 0.6
	pm.initial_velocity_max = 1.8
	if kind in FROST or kind == "shadow":
		motes.position.y = 1.3
		pm.direction = Vector3.DOWN
	add_child(motes)
