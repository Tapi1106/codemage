class_name MonsterMagic
extends "res://scripts/combat/element_zone.gd"
## Stopa po středové střele salvy. S hráčovou oblastí sdílí pohyb páry, zasahuje jen hráče.
## show_look() dá stejný vzhled i kouzlům a reakcím hráče; sám nikoho nezasahuje.

const GROUP := &"monster_zones"
const LOOKS := &"reaction_looks"
const LIMIT := 6
const LOOK_LIMIT := 10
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
var _disc: MeshInstance3D
var _mat: StandardMaterial3D
var _terrain: GridWorld
var _color: Color
var _simple := false
var _look_only := false
static var _textures := {}
static var _flame: SpriteFrames
static var _parts: SpriteFrames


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
	# Nová stopa nahradí tu, na kterou dopadla: hráč pod nimi zůstane vidět a zranění se nesčítá.
	for old: MonsterMagic in tree.get_nodes_in_group(GROUP):
		if old.get_parent() == parent and Vector2(old.global_position.x - pos.x, old.global_position.z - pos.z).length() < 0.9:
			old._expire()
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
		if not reaction.shape in ["cloud", "vortex"]:      # mrak a vír má oblast vlastní
			SpellEffects.reaction_shape(zone, pos, reaction.shape, zone._color)
		Audio.play_sfx_at("rx_" + str(reaction.sound), pos, -5.0)
	return zone


## Jen vzhled: zásahy řeší ElementZone a Enemy._apply_reaction. look_kind je element nebo id reakce.
static func show_look(parent: Node, pos: Vector3, look_kind: String, size: float, time: float) -> MonsterMagic:
	if parent == null or not parent.is_inside_tree():
		return null
	var tree := parent.get_tree()
	for old: MonsterMagic in tree.get_nodes_in_group(LOOKS):      # stejné místo nekreslit dvakrát
		if old.kind == look_kind and old.global_position.distance_to(pos) < 0.5:
			old._expire()
	if tree.get_node_count_in_group(LOOKS) >= LOOK_LIMIT:
		(tree.get_first_node_in_group(LOOKS) as MonsterMagic)._expire()
	var reaction := {}
	for known: Dictionary in Skills.reaction_list():
		if known.id == look_kind:
			reaction = known
	var look := MonsterMagic.new()
	look._look_only = true
	look.kind = look_kind
	look.element = Skills.element_index(look_kind if reaction.is_empty() else str(reaction.pair[1]))
	look.radius = size
	look.seconds = time
	look._terrain = GridWorld.terrain_of(parent)
	look._color = COLORS.get(look_kind, Skills.element_color(look.element))
	parent.add_child(look)
	look.global_position = SpellEffects._ground_at(parent, pos, 0.055)
	look._build()
	if not reaction.is_empty() and not reaction.shape in ["cloud", "vortex"]:
		SpellEffects.reaction_shape(look, pos, reaction.shape, look._color)
	return look


func _ready() -> void:
	if _look_only:
		add_to_group(LOOKS)
		return
	add_to_group(GROUP)
	if kind == "steam":
		add_to_group("steam_clouds")
	_tick = TICK    # po dopadu má hráč čas uskočit


func _expire() -> void:
	remove_from_group(LOOKS if _look_only else GROUP)
	if kind == "steam" and not _look_only:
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
	if _look_only:
		return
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
	# Víc stop kolem hráče zraňuje stejně často jako jedna. Dva snímky rezervy drží rytmus jediné stopy.
	var now := Engine.get_physics_frames()
	if now < int(player.get_meta(&"trace_hurts_at", 0)):
		return
	player.set_meta(&"trace_hurts_at", now + int(TICK * Engine.physics_ticks_per_second) - 2)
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
		_bolts()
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


## Snímky z listu zone_parts (tools/art/zones.py): 0 obláček, 1 led, 2 skála, 3 vír, 4 výboj, 5 hvězdička.
static func part_frames() -> SpriteFrames:
	if _parts == null:
		_parts = SpriteFrames.new()
		for r in 6:
			_parts.add_animation(str(r))
			_parts.set_animation_speed(str(r), [4.0, 3.0, 0.0, 11.0, 12.0, 6.0][r])
			for i in 4:
				var frame := AtlasTexture.new()
				frame.atlas = preload("res://assets/sprites/effects/zone_parts.png")
				frame.region = Rect2(i * 32, r * 32, 32, 32)
				_parts.add_frame(str(r), frame)
	return _parts


## Díl stojí na zemi a otáčí se ke kameře.
func _part(row: int, at: Vector3, height: float, tint: Color, delay := 0.0) -> AnimatedSprite3D:
	var part := AnimatedSprite3D.new()
	part.sprite_frames = part_frames()
	part.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	part.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	part.shaded = false
	part.pixel_size = height / 32.0
	part.offset.y = 14.0
	if row in [0, 3]:        # mrak a smršť: kreslené do šeda, průhledné kvůli postavě uvnitř
		part.modulate = Color(tint.r * 1.35, tint.g * 1.35, tint.b * 1.35, 0.42)
	else:
		part.modulate = tint
		part.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	part.position = _ground_offset(at)
	add_child(part)
	part.play(str(row))
	if row > 0:        # vyroste ze země
		part.scale = Vector3(1.0, 0.05, 1.0)
		part.create_tween().tween_property(part, "scale:y", 1.0, 0.16).set_delay(delay).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return part


func _spikes() -> void:
	var count := 5 if _simple else 9
	var frost := kind in FROST
	for i in count:
		var a := TAU * i / count
		var tall := (0.55 + (i % 3) * 0.2) * (1.6 if kind == "glacier" else 1.0)
		var part := _part(1 if frost else 2, Vector3(cos(a), 0.0, sin(a)) * radius * (0.45 + 0.28 * (i % 2)), tall,
			Color.WHITE.lerp(_color.lightened(0.3), 0.3), i * 0.02)
		part.flip_h = i % 2 == 0
		part.frame = i % 4


## Výboje přeskakují po oblasti: každý chvíli stojí a pak se objeví jinde.
func _bolts() -> void:
	for i in (3 if _simple else 6):
		var bolt := _part(4, Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * radius * (0.3 + 0.11 * i), 0.8 + 0.2 * (i % 3), _color.lightened(0.55), i * 0.03)
		bolt.frame = i % 4
		var jump := bolt.create_tween().set_loops()
		jump.tween_interval(0.2 + 0.06 * (i % 3))
		jump.tween_callback(func(): bolt.position = _ground_offset(Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU) * radius * randf_range(0.2, 0.9)))


func _vortex() -> void:
	var tint := _color.lightened(0.3)
	_part(3, Vector3.ZERO, 2.3, tint)
	for i in (0 if _simple else 3):
		var side := _part(3, Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 3.0) * radius * 0.68, 1.1, tint)
		side.frame = i


func _bubbles(cloud: bool) -> void:
	if cloud:
		var puffs := 7 if _simple else 12
		for i in puffs:
			var puff := _part(0, Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * radius * 0.85 * sqrt(float(i) / puffs), 1.0 + 0.22 * (i % 3), _color.lightened(0.12 * (i % 4)))
			puff.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			puff.position.y += 0.35 * (i % 3)
			puff.flip_h = i % 2 == 0
			puff.frame = i % 4
			var drift := puff.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
			drift.tween_property(puff, "position:y", puff.position.y + 0.2, 0.7 + (i % 5) * 0.13)
			drift.tween_property(puff, "position:y", puff.position.y, 0.7)
		return
	var size := 0.1
	var count := 6 if _simple else 11
	for i in count:
		var bubble := SpellLook._sphere(size * (0.8 + (i % 3) * 0.16), Color(_color.lightened(0.15 * (i % 4)), 0.92), false, 8)
		bubble.position = _ground_offset(Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * radius * 0.8 * sqrt(float(i) / count))
		bubble.position.y += size
		add_child(bubble)
		var rise := bubble.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
		rise.tween_property(bubble, "position:y", bubble.position.y + 0.34, 0.6 + (i % 5) * 0.13)
		rise.tween_property(bubble, "position:y", bubble.position.y, 0.05)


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
