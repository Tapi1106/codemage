class_name Visual
extends RefCounted
## Společné nastavení vzhledu (D-021): měřítko pixel-art spritů ve 3D, blob stín, materiály světa.

## Velikost jednoho pixelu spritu ve světových jednotkách (64px mág ≈ 1,75 m – postavy jsou vůči prostředí velké jako ve vzoru).
const SPRITE_PIXEL := 0.028
const CAMERA_PITCH := 48.0
## Poloměr průhledu kolem hráče (podíl výšky obrazovky).
const OCCLUSION_RADIUS := 0.14

static var _world_materials: Dictionary = {}


## Svislá kompenzace billboardu FIXED_Y při šikmém pohledu (postava nevypadá zmáčknutá).
static func billboard_y_scale() -> float:
	return 1.0 / cos(deg_to_rad(CAMERA_PITCH))


## Billboard sprite: vzpřímený (FIXED_Y), ostré hrany (alpha DISCARD), filtr Nearest.
## frame_height = výška snímku v px, bottom_padding = průhledné pixely pod nohama.
static func setup_sprite(s: SpriteBase3D, frame_height: int, bottom_padding := 3, scale_mul := 1.0) -> void:
	s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.pixel_size = SPRITE_PIXEL * scale_mul
	s.shaded = false
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var sy := billboard_y_scale()
	s.scale = Vector3(1, sy, 1)
	s.position.y = (frame_height / 2.0 - bottom_padding) * SPRITE_PIXEL * scale_mul * sy


## Měkký tmavý elipsový stín pod postavou.
static func blob_shadow(radius := 0.45) -> Sprite3D:
	var shadow := Sprite3D.new()
	shadow.name = "Shadow"
	shadow.texture = load("res://assets/textures/shadow.png")
	shadow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	shadow.pixel_size = radius * 2.0 / 16.0
	shadow.axis = Vector3.AXIS_Y
	shadow.position.y = 0.02
	shadow.shaded = false
	shadow.modulate = Color(1, 1, 1, 0.92)   # D-181: výraznější i na světlé zemi
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return shadow


static func world_material(pattern := 0, noise_strength := 0.10, line := Color(0, 0, 0, 0.18), occlusion_fade := true) -> ShaderMaterial:
	var key := "%d_%.2f_%s_%s" % [pattern, noise_strength, line.to_html(), occlusion_fade]
	if _world_materials.has(key):
		return _world_materials[key]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/toon_world.gdshader")
	m.set_shader_parameter("noise", load("res://assets/textures/noise.png"))
	m.set_shader_parameter("pattern", pattern)
	m.set_shader_parameter("noise_strength", noise_strength)
	m.set_shader_parameter("line_color", line)
	m.set_shader_parameter("occlusion_fade", occlusion_fade)
	_world_materials[key] = m
	return m


## Logika průhledu (stejná jako see_through() v toon_world.gdshader) – pro testy a ladění.
## Vrací 0 = kreslit, 1 = vyříznout, mezi tím plynulý (ditherovaný) okraj – D-181.
static func occlusion_cut(frag_uv: Vector2, frag_depth: float, frag_height: float, player_uv: Vector2,
		player_depth: float, aspect: float, radius := OCCLUSION_RADIUS) -> float:
	if frag_height <= 0.15 or frag_depth >= player_depth - 0.6:
		return 0.0
	var d := frag_uv - player_uv
	d.x *= aspect
	return 1.0 - smoothstep(radius * 0.55, radius, d.length())


## Povrch se sdílí mezi všemi instancemi stejného druhu, včetně MultiMesh.
static func prop_surface(model_name: String) -> int:
	if model_name.begins_with("chest_iron") or model_name.begins_with("chest_gold"):
		return 6
	for prefix in ["rune_stone", "chest", "house_thatch", "house_shingle", "town_house", "royal_castle", "tree", "conifer", "autumn_tree", "banner", "market_stall", "crystal", "bridge"]:
		if model_name.begins_with(prefix + "_"):
			model_name = prefix
			break
	# D-223: modely království a krajiny
	for pair in [["khouse_", 3], ["castle_wall_", 7], ["tower_", 1], ["gatehouse_", 1], ["grand_castle_", 1],
			["cathedral_", 1], ["ford_stones", 7], ["retaining_wall", 1], ["town_hall_", 3], ["fountain_", 1], ["statue_", 1], ["crop_", 4], ["orchard_tree", 4],
			["boat_", 2], ["jetty", 2], ["mooring_post", 2], ["far_mountain", 7], ["far_castle", 1], ["far_hills", 4]]:
		if model_name.begins_with(pair[0]):
			return pair[1]
	match model_name:
		"event_bell":
			return 6
		"event_book":
			return 5
		"event_rune_bridge":
			return 1
		"event_belfry", "event_bridge", "event_plank", "event_lectern", "event_crane", "event_cargo", "event_lantern":
			return 2
		"event_walkway_platform", "event_crystal_socket", "event_forge_blocks", "event_court_steps", "event_hall":
			return 1
		"event_stump", "event_nest":
			return 4
		"windmill", "watermill", "barn":
			return 3
		"hedge", "flowerbed":
			return 4
		"gate", "gate_open", "travel_arch", "trial_portal", "tower", "keep", "royal_castle", "town_church", "well", "pillar", "low_wall", "dungeon_wall", "dungeon_pillar", "waystone", "altar_self", "sarcophagus", "city_arcade", "forge_chimney":
			return 1  # zděný kámen
		"bench", "bridge", "cart", "crate", "fence", "barrel", "lantern_post", "notice_board", "chest", "torch":
			return 2  # dřevo a kování
		"house_thatch":
			return 8  # došky
		"house_shingle", "town_house", "tavern", "smithy":
			return 3  # omítka, trámy a krytina
		"tree", "conifer", "autumn_tree", "bush", "log", "woodpile", "haystack":
			return 4  # kůra, listí a sláma
		"banner", "market_stall", "cobweb":
			return 5  # tkanina, vlákna a dřevěné podpěry
		"chains", "crystal":
			return 6  # kov a krystal
		"castle_wall", "rock", "rock_big", "mountain_cairn", "rune_stone":
			return 7  # nepravidelný kámen, u hradeb spáry již modeluje geometrie
	return 0


static func prop_detail(material: StandardMaterial3D, tile: Texture2D) -> void:
	material.albedo_texture = tile
	material.uv1_triplanar = true
	material.uv1_scale = Vector3.ONE * 1.5
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST


## Načte low-poly model (.glb), zachová jeho paletu a přidá povrchovou texturu.
static func model(model_name: String, cutout := true) -> Node3D:
	var scene: PackedScene = load("res://assets/models/%s.glb" % model_name)
	var node: Node3D = scene.instantiate()
	var surface := prop_surface(model_name)
	var key := "prop_%d_%s" % [surface, cutout]
	if not _world_materials.has(key):
		var material := world_material().duplicate() as ShaderMaterial
		material.set_shader_parameter("prop_surface", surface)
		material.set_shader_parameter("detail_atlas", preload("res://assets/textures/tiles_atlas.png"))
		material.set_shader_parameter("occlusion_fade", cutout)
		_world_materials[key] = material
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = _world_materials[key]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return node
