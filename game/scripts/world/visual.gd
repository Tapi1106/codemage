class_name Visual
extends RefCounted
## Společné nastavení vzhledu (D-021): měřítko pixel-art spritů ve 3D, blob stín, materiály světa.

## Velikost jednoho pixelu spritu ve světových jednotkách (64px mág ≈ 1,75 m – postavy jsou vůči prostředí velké jako ve vzoru).
const SPRITE_PIXEL := 0.028
const CAMERA_PITCH := 48.0
## Poloměr průhledu kolem hráče (podíl výšky obrazovky).
const OCCLUSION_RADIUS := 0.14

static var _world_materials: Dictionary = {}
## Bloky světa se staví ve vlákně na pozadí (D-264), sdílené slovníky materiálů a dílů modelů proto hlídá zámek.
static var lock := Mutex.new()
## Shadery a textury světa načte hlavní vlákno předem: načtení shaderu s #include z vlákna na pozadí čeká na hlavní.
const TOON := {"toon_world": preload("res://shaders/toon_world.gdshader"), "toon_solid": preload("res://shaders/toon_solid.gdshader"),
	"toon_ground": preload("res://shaders/toon_ground.gdshader"), "toon_far": preload("res://shaders/toon_far.gdshader"),
	"toon_grass": preload("res://shaders/toon_grass.gdshader")}
const NOISE := preload("res://assets/textures/noise.png")
const MODELS := "res://assets/models/"
static var _scenes: Dictionary = {}      ## {jméno modelu: PackedScene}, viz load_models()
const GROUND_LINE := Color(0.25, 0.2, 0.35, 0.25)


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
	limit(s, "people")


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
	shadow.visibility_range_end = 45.0
	return shadow


static func world_material(pattern := 0, noise_strength := 0.10, line := Color(0, 0, 0, 0.18), occlusion_fade := true) -> ShaderMaterial:
	return _shared("%d_%.2f_%s_%s" % [pattern, noise_strength, line.to_html(), occlusion_fade], func() -> ShaderMaterial:
		var m := _toon_material("toon_world" if occlusion_fade else "toon_solid")
		m.set_shader_parameter("pattern", pattern)
		m.set_shader_parameter("noise_strength", noise_strength)
		m.set_shader_parameter("line_color", line)
		m.set_shader_parameter("occlusion_fade", occlusion_fade)
		return m)


## Zem bloku světa: vzor a zrnitost jsou v UV vrcholů (GridWorld.LAND).
static func ground_material() -> ShaderMaterial:
	return _shared("ground", func() -> ShaderMaterial:
		var m := _toon_material("toon_ground")
		m.set_shader_parameter("line_color", GROUND_LINE)
		return m)


## Hrubý terén dálky; do 60 m od kamery se nekreslí.
static func far_material() -> ShaderMaterial:
	return _shared("far", func() -> ShaderMaterial:
		var m := _toon_material("toon_far")
		m.set_shader_parameter("noise_strength", 0.25)
		m.set_shader_parameter("line_color", Color(0, 0, 0, 0))
		m.set_shader_parameter("near_cut", 60.0)
		return m)


static func grass_material() -> ShaderMaterial:
	return _shared("grass", func() -> ShaderMaterial:
		var m := _toon_material("toon_grass")
		m.set_shader_parameter("grass_range", GraphicsDetail.value("grass_range"))
		return m)


## Předměty dávky, které se v dálce zmenší a zmizí (D-264): kopie materiálu s dohledem podle klíče z GraphicsDetail
## (trees, small, fields; 0 = bez omezení). Plynulé je to i v úsporném vykreslovači, který neumí prolínání podle vzdálenosti,
## a nic se kvůli tomu nekreslí jako průhledné.
static func vanishing(base: ShaderMaterial, key: String) -> ShaderMaterial:
	return _shared("%s_%d" % [key, base.get_instance_id()], func() -> ShaderMaterial:
		var m := base.duplicate() as ShaderMaterial
		m.set_shader_parameter("vanish", GraphicsDetail.value(key))
		return m)


const BATCH_REACH := 24.0        ## střed dávky 32 × 32 polí je od jejího nejbližšího rohu nejvýš 23 m
const VANISH_BAND := 15.0        ## stejné jako v toon_core.gdshaderinc


## Dávku, která je celá za dohledem, vůbec nekreslit.
static func fit_batch(batch: MultiMeshInstance3D, key: String) -> void:
	var reach: float = GraphicsDetail.value(key)
	batch.visibility_range_end = reach + VANISH_BAND + BATCH_REACH if reach > 0.0 else 0.0


## Hustota a dohled trávy podle kvality grafiky.
static func fit_grass(batch: MultiMeshInstance3D) -> void:
	var share: float = GraphicsDetail.value("grass")
	var reach: float = GraphicsDetail.value("grass_range")
	batch.visible = share > 0.0
	batch.multimesh.visible_instance_count = ceili(batch.multimesh.instance_count * share)
	batch.visibility_range_end = reach + BATCH_REACH


## Dohled postav podle kvality grafiky (klíč z GraphicsDetail). Uzel zůstane ve skupině, aby se dohled dal změnit i za běhu.
static func limit(node: GeometryInstance3D, key: String) -> void:
	node.add_to_group("detail_" + key)
	node.visibility_range_end = GraphicsDetail.value(key)


## Změna kvality za běhu: tráva, drobné předměty a postavy, které už ve scéně stojí. Sdílené materiály mění jen hlavní
## vlákno tady, a to všechny – i ty, které zrovna nikdo nepoužívá.
static func refit(tree: SceneTree) -> void:
	grass_material().set_shader_parameter("grass_range", GraphicsDetail.value("grass_range"))
	lock.lock()
	for shared: String in _world_materials:
		var key := shared.get_slice("_", 0)
		if key in ["trees", "small", "fields"]:
			(_world_materials[shared] as ShaderMaterial).set_shader_parameter("vanish", GraphicsDetail.value(key))
	lock.unlock()
	for batch: MultiMeshInstance3D in tree.get_nodes_in_group("grass_tufts"):
		fit_grass(batch)
	for node: GeometryInstance3D in tree.get_nodes_in_group("detail_people"):
		limit(node, "people")
	for key: String in ["trees", "small", "fields"]:
		for batch: MultiMeshInstance3D in tree.get_nodes_in_group("batch_" + key):
			fit_batch(batch, key)


static func _toon_material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = TOON[shader]
	m.set_shader_parameter("noise", NOISE)
	return m


static func _shared(key: String, make: Callable) -> ShaderMaterial:
	lock.lock()
	var known: ShaderMaterial = _world_materials.get(key)
	lock.unlock()
	if known:
		return known
	# Mimo zámek: make načítá soubory a načítání si bere další vlákna. Kdyby na zámek čekala všechna, hra by zamrzla.
	var made: ShaderMaterial = make.call()
	lock.lock()
	if _world_materials.has(key):
		made = _world_materials[key]
	else:
		_world_materials[key] = made
	lock.unlock()
	return made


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
		"find_blade", "find_gear", "find_helmet", "find_key", "find_coins", "find_cup", "find_bottle", "find_shards":
			return 6  # drobnosti ke sbírání: kov a sklo
		"find_arrows", "find_tools", "find_puppet", "find_mask":
			return 2  # dřevo
		"find_herbs", "find_mushroom", "find_food", "find_feather", "find_quill":
			return 4  # rostliny, jídlo a peří
		"find_book", "find_papers", "find_letter", "find_scroll", "find_cloth", "find_pouch", "find_rope":
			return 5  # papír, látka a provaz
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


## Všechny modely do paměti (asi 130 ms). Volá hlavní vlákno, než začne vlákno na pozadí stavět bloky světa –
## to pak nic nenačítá z disku a slovník _scenes se už nemění.
static func load_models() -> void:
	if not _scenes.is_empty():
		return
	var loaded := {}
	for file: String in ResourceLoader.list_directory(MODELS):
		if file.ends_with(".glb"):
			loaded[file.get_basename()] = load(MODELS + file)
	_scenes = loaded


## Načte low-poly model (.glb), zachová jeho paletu a přidá povrchovou texturu.
static func model(model_name: String, cutout := true) -> Node3D:
	var scene: PackedScene = _scenes[model_name] if _scenes.has(model_name) else load(MODELS + model_name + ".glb")
	var node: Node3D = scene.instantiate()
	var surface := prop_surface(model_name)
	var material := _shared("prop_%d_%s" % [surface, cutout], func() -> ShaderMaterial:
		var made := _toon_material("toon_world" if cutout else "toon_solid")
		made.set_shader_parameter("pattern", 0)
		made.set_shader_parameter("noise_strength", 0.10)
		made.set_shader_parameter("line_color", Color(0, 0, 0, 0.18))
		made.set_shader_parameter("prop_surface", surface)
		made.set_shader_parameter("detail_atlas", preload("res://assets/textures/tiles_atlas.png"))
		made.set_shader_parameter("occlusion_fade", cutout)
		return made)
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return node
