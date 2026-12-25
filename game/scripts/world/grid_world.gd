class_name GridWorld
extends Node3D
## Úroveň z textové mapy (1 znak = 1 políčko 1×1 m). Terén je low-poly mesh s barvami
## a jemnou zrnitostí, objekty jsou generované středověké modely (tools/art/models.py) – D-021, D-022.
##
## Terén:   .  tráva    ,  louka     *  květiny   =  udusaná hlína   c  dlažba   s  kamenná podlaha
##          _  písek    p  prkna     ~  voda/potok   d  lesní půda   m  bahno
## Vesnice: H/J  hrázděný dům (došky/šindel, střed 3×3)   V  hostinec (3×3)   F  kovárna (3×3)
##          O  studna   M  stánek    |  plot    u  sud   x  bedna   C  vůz   n  lavička   l  lucerna
##          y  kupka sena   z  hranice dřeva   f  prapor
## Příroda: T  listnatý strom   Y  jehličnan   A  podzimní strom   k  keř   r  kámen   R  velký kámen
##          B  dřevěný most (přes vodu)   L  kláda
## Hrad:    #  hradba   Q  věž (3×3)   E  brána (střed, 3 široká)   K  hrad/citadela (5×5)   w  nízká zídka
## Kobky:   D  zeď kobky   I  sloup   t  pochodeň   q  řetězy   W  pavučina   Z  sarkofág
## Magie:   o  kompilační obelisk (fast travel)   N  runový kámen   X  krystal   !  Oltář Sebe (build())
## Ostatní: h  půdorys velké stavby (neprůchozí, bez modelu)
## Postavy: @  hráč   G  boss   S/U slime   b brouk   v vlk   e kostlivec   g skřet   a bandita   j golem
##          1–9  NPC: stařešina, kovář, vesničan, obchodník, mnich, rytíř, stráž, pekař, učitel
##          +  cvičný panák (tréninkový dvůr)
## Bedny:   $ dřevěná   % železná (zámek)   ^ zlatá (zámek)   &  prokletá      P  brána/portál do jiného regionu

const GROUND := {
	".": ["grass", "#6b7a34"], ",": ["grass", "#7d8a3c"], "*": ["grass", "#6b7a34"], "=": ["path", "#8f7352"],
	"c": ["cobble", "#7c7468"], "s": ["plaza", "#7f7a92"], "_": ["sand", "#c9aa78"], "p": ["planks", "#8a6f57"],
	"~": ["water", "#28677c"], "d": ["forest", "#4b5527"], "m": ["mud", "#5c4a32"],
	"\uE199": ["furrows", "#795037"], "\uE19A": ["crops", "#858543"],
}
const HIGH_RELIEF := ["mountains", "forest", "swamp"]
const LOW_RELIEF := ["village_core", "village", "city", "abyss", "citadel", "tower", "core",
	"compiler_gate", "headers_city", "warehouses", "memory_forge", "court", "tool_workshop",
	"academy", "council_hall"]
var ground_tint := Color.WHITE
var hide_gate_model := false
var streamed_height := Callable()
var streamed_tile := Callable()
var in_world := false            ## výřez nebo blok otevřeného světa (bridge_offset = jeho roh ve světě)
var streamed_castle_style := 0
## D-181: barva světla kompilačního obelisku podle regionu (každý region má „svůj“ obelisk)
var waystone_color := Color("#6fd0f0")
const WAYSTONE_COLORS := {"memory_forge": "#ffa055", "swamp": "#9ff08a", "abyss": "#b48cff", "core": "#ff7ad9",
	"mountains": "#e6f4ff", "forest": "#a8f0a0", "city": "#ffd98a", "citadel": "#ffe7b0", "tower": "#c9a8ff",
	"headers_city": "#ffd98a", "council_hall": "#d8b0ff", "academy": "#8fd8ff", "compiler_gate": "#9fe8ff"}
const OBJECTS := {
	"H": "house_thatch", "J": "house_shingle", "V": "tavern", "F": "smithy", "O": "well", "M": "market_stall",
	"|": "fence", "u": "barrel", "x": "crate", "C": "cart", "n": "bench", "l": "lantern_post", "y": "haystack",
	"z": "woodpile", "f": "banner", "T": "tree", "Y": "conifer", "A": "autumn_tree", "k": "bush", "r": "rock",
	"R": "rock_big", "B": "bridge", "L": "log", "#": "castle_wall", "Q": "tower", "E": "gate", "\uE16B": "gate_open", "\uE183": "waystone", "K": "keep",
	"w": "low_wall", "P": "gate", "D": "dungeon_wall", "I": "pillar", "t": "torch", "q": "chains", "W": "cobweb",
	"Z": "sarcophagus", "o": "waystone", "\uE196": "waystone", "N": "rune_stone", "X": "crystal", "!": "altar_self", "]": "notice_board", "¶": "notice_board",
	"\uE197": "city_arcade",
	"\uE198": "town_house",
	"\uE19B": "royal_castle", "\uE19C": "town_church",
	# D-223: království a venkov
	"\uE1A0": "gatehouse", "\uE1A1": "khouse", "\uE1A2": "grand_castle", "\uE1A3": "cathedral", "\uE1A4": "town_hall",
	"\uE1A5": "fountain", "\uE1A6": "statue", "\uE1A7": "windmill", "\uE1A8": "watermill", "\uE1A9": "barn",
	"\uE1AA": "crop_wheat", "\uE1AB": "crop_veg", "\uE1AC": "crop_vine", "\uE1AD": "orchard_tree", "\uE1AE": "hedge",
	"\uE1AF": "flowerbed",
}
## D-223: stavební styl map (domy, hradby, věže, brány, kašny…)
const MAP_STYLE := {"city": "river", "citadel": "slate", "headers_city": "white", "village": "rural", "village_core": "rural",
	"wild": "rural"}
## D-223: modely kreslené dávkově (MultiMesh) – statická architektura a pole; počítá se natočení
const ARCH_BATCHED := ["khouse", "castle_wall", "tower", "crop_wheat", "crop_veg", "crop_vine", "orchard_tree", "hedge",
	"flowerbed", "fence", "low_wall", "haystack", "woodpile", "barrel", "crate", "bench"]
## podklad pod objekty a postavami
const UNDER := {
	"\uE197": "c",
	"\uE198": "c",
	"\uE19B": "s", "\uE19C": "s",
	"#": "s", "Q": "s", "E": "c", "K": "s", "w": "s", "D": "s", "I": "s", "q": "s", "W": "s", "Z": "s",
	"\uE16A": "~", "\uE16B": "=", "\uE172": "c", "\uE173": "~", "\uE175": "~", "\uE178": "~", "\uE176": ".", "\uE177": ".", "\uE174": ".", "o": "c", "!": "c", "]": "c", "¶": "c", "+": "=", "P": "c", "$": "=", "%": "s", "^": "s", "&": "d", "¤": "=", "\uE160": "=", "\uE161": "=", "H": "=", "J": "=", "V": "=", "F": "c", "h": "=", "O": "c", "M": "c", "n": "c", "l": "c",
	"u": "c", "x": "c", "C": "=", "B": "~", "G": "s", "t": "s", "f": "c", "N": ".", "X": "d", "Y": "d", "L": "d",
	"\uE1A0": "c", "\uE1A1": "c", "\uE1A2": "s", "\uE1A3": "s", "\uE1A4": "s", "\uE1A5": "s", "\uE1A6": "s",
	"\uE1A7": ".", "\uE1A8": ".", "\uE1A9": ".", "\uE1AA": "\uE19A", "\uE1AB": "\uE199", "\uE1AC": "\uE199",
	"\uE1AD": ",", "\uE1AE": ",", "\uE1AF": "s", "\uE1B0": "~", "\uE1B1": "~",
}
const BLOCKING := ["]", "¶", "#", "Q", "K", "w", "D", "I", "H", "J", "V", "F", "h", "O", "M", "~", "x", "u", "C", "T", "Y",
	"A", "R", "o", "N", "Z", "y", "z", "q", "!", "\uE196", "\uE197", "\uE198", "\uE19B", "\uE19C",
	"\uE1A1", "\uE1A2", "\uE1A3", "\uE1A4", "\uE1A5", "\uE1A6", "\uE1A7", "\uE1A8", "\uE1A9", "\uE1AD", "\uE1AE"]
## rozměr kolize (x, z) pro velké / tenké objekty
const COLLIDER := {"house_thatch": Vector2(3, 3), "house_shingle": Vector2(3, 3), "tavern": Vector2(3.6, 3),
	"royal_castle": Vector2(10.2, 6.7), "town_church": Vector2(2.8, 4.3),
	"smithy": Vector2(3, 2.6), "town_house": Vector2(2.85, 2.9), "tower": Vector2(2.6, 2.6), "keep": Vector2(4.4, 4.4), "tree": Vector2(0.5, 0.5),
	"conifer": Vector2(0.5, 0.5), "autumn_tree": Vector2(0.5, 0.5), "market_stall": Vector2(1.6, 1.0),
	"cart": Vector2(1.8, 1.0), "well": Vector2(1.2, 1.2), "altar_self": Vector2(1.6, 1.2), "pillar": Vector2(0.7, 0.7), "waystone": Vector2(1.2, 1.2),
	"city_arcade": Vector2(2.94, 1.28),
	"khouse": Vector2(2.9, 2.9), "grand_castle": Vector2(20.5, 16.5), "cathedral": Vector2(9.0, 17.0), "town_hall": Vector2(7.0, 5.0),
	"fountain": Vector2(2.6, 2.6), "statue": Vector2(1.2, 1.2), "windmill": Vector2(2.4, 2.4), "watermill": Vector2(3.0, 4.0),
	"barn": Vector2(3.0, 4.6), "orchard_tree": Vector2(0.4, 0.4), "hedge": Vector2(1.0, 0.7)}
const CHESTS := {"$": "wood", "%": "iron", "^": "gold", "&": "cursed", "¤": "guarded", "\uE160": "guarded", "\uE161": "guarded", "\uE167": "guarded", "\uE168": "guarded"}
const HUNT_SIGNS := {"\uE164": 0, "\uE165": 1, "\uE166": 2}
const BROKEN_THINGS := {"\uE172": "bell", "\uE173": "bridge", "\uE174": "guard_golem"}   ## D-149
const EXPLORATION_SEALS := {"\uE162": "floodgate", "\uE163": "moon_rune"}
const CAMP_OBJECTIVES := {"\uE160": "ritual", "\uE161": "alarm", "\uE167": "rescue", "\uE168": "escort"}
const Bestiary = preload("res://scripts/systems/bestiary.gd")

const SPAWNS := {"S": "slime", "b": "bug", "U": "slime_blue", "v": "wolf", "e": "skeleton", "g": "goblin",
	"a": "bandit", "j": "golem", "+": "dummy"}
const NPCS := {"1": "npc_elder", "2": "npc_smith", "3": "npc_villager", "4": "npc_merchant", "5": "npc_monk",
	"\uE180": "npc_guard|meadow_patrol", "\uE181": "npc_smith|road_mender", "\uE182": "npc_monk|field_keeper",
	"6": "npc_knight", "7": "npc_guard", "8": "npc_baker", "9": "npc_teacher", "0": "npc_ada",
	# Region 2 (Les Podmínek): postava|klíč dialogu
	"i": "npc_knight|ranger", "(": "npc_monk|hermit", ")": "npc_smith|woodcutter", "{": "npc_villager|herbalist", "}": "npc_guard|scout",
	# Region 3 (Smyčkové hory)
	"?": "npc_monk|sage", "<": "npc_smith|miner", ">": "npc_villager|shepherd", ";": "npc_knight|builder", ":": "npc_guard|pass_guard",
	# Region 4 (Město Funkcí)
	"-": "npc_teacher|librarian", "/": "npc_monk|scribe", "[": "npc_baker|alchemist", "\\": "npc_messenger|messenger", "`": "npc_smith|architect",
	# Region 5 (Bažina Polí)
	"á": "npc_elder|witch", "é": "npc_villager|fisher", "í": "npc_merchant|trader", "ó": "npc_guard|ferryman", "ú": "npc_teacher|runesmith",
	# Region 6 (Propast Ukazatelů)
	"ě": "npc_knight|warden", "š": "npc_monk|cartographer", "č": "npc_smith|forger", "ř": "npc_merchant|collector", "ž": "npc_villager|lamplighter",
	# Region 7 (Citadela Tříd)
	"ů": "npc_ada|castellan", "ý": "npc_villager|squire", "ť": "npc_smith|armorer", "ď": "npc_guard|herald", "ň": "npc_monk|scholar",
	# Region 8 (Věž Šablon)
	"à": "npc_elder|archmage", "è": "npc_villager|apprentice", "ì": "npc_ada|enchanter", "ò": "npc_smith|golemsmith", "ù": "npc_monk|oracle",
	# Jádro (finále 1. dějství)
	"ô": "npc_elder|keeper", "â": "npc_villager|pilgrim", "ê": "npc_teacher|debugger", "î": "npc_monk|chronicler", "û": "npc_knight|sentinel",
	# 2. dějství – Brána Překladače
	"ä": "npc_knight|gatekeeper", "ö": "npc_smith|forgemaster", "ü": "npc_ada|translator", "ë": "npc_monk|linker", "ï": "npc_villager|courier",
	# 2. dějství – Město Hlaviček
	"ç": "npc_elder|mayor", "ñ": "npc_ada|notary", "ł": "npc_guard|watchman", "ő": "npc_smith|bridgekeeper", "ű": "npc_teacher|surveyor",
	# 2. dějství – Sklady STL
	"ğ": "npc_ada|quartermaster", "ş": "npc_villager|clerk", "ţ": "npc_guard|dispatcher", "ŕ": "npc_merchant|accountant",
	# 2. dějství – Kovárna Paměti
	"ŧ": "npc_smith|memsmith", "ŋ": "npc_villager|melter", "đ": "npc_ada|jeweler", "ħ": "npc_monk|assayer",
	# 2. dějství – Soud Výjimek
	"ĉ": "npc_elder|judge", "ĝ": "npc_teacher|recorder", "ĥ": "npc_merchant|advocate", "ĵ": "npc_guard|bailiff",
	# 2. dějství – Dílna Nástrojů
	"ŝ": "npc_ada|toolmaster", "ŵ": "npc_smith|mechanic", "ŷ": "npc_knight|inspector", "ź": "npc_teacher|tester",
	# 2. dějství – Akademie Moderního C++
	"ǎ": "npc_elder|dean", "ǐ": "npc_monk|lecturer", "ǒ": "npc_ada|student", "ǔ": "npc_knight|examiner",
	# 2. dějství – Finále 2: Síň Mistrů
	"ȁ": "npc_elder|grandmaster", "ȅ": "npc_ada|artisan"}
const WATER_DEPTH := 0.35       ## hladina leží o tolik níž než břeh
## D-255: skutečné dno. Hloubka pod úrovní břehu podle vzdálenosti vrcholu od souše (v polích). Kolize klesá
## nejvýš 0,55 m na metr, takže se z vody dá vyjít všude; viditelný břeh je o něco strmější, ať řeka není užší.
const BED_WALK := [0.0, 0.55, 1.1, 1.6, 2.0]
const BED_LOOK := [0.0, 0.8, 1.35, 1.8, 2.15]
const DIP_WALK := 0.42          ## střed potoka širokého jedno pole
const DIP_LOOK := 1.0
const SWIM_DEPTH := 0.72        ## ponoření plavce: hlouběji už postava nestojí na dně, ale plave
var _shore := PackedByteArray() ## vzdálenost vrcholu od souše v polích (0 = břeh); jen s vodou a výškami

var player_start := Vector3.ZERO
var spawns: Array = []          ## [{kind, pos}]
var npcs: Array = []            ## [{sprite, pos}]
var chests: Array = []          ## [{kind, pos}]
var portals: Array = []         ## [pos]
var waystone := Vector3.INF
var interactables: Array = []   ## [{kind: "altar"|"well", pos}]
var boss_spawn := Vector3.INF
var torch_energy := 2.2
var map_size := Vector2i.ZERO
var tree_count := 0             ## stromy na mapě (kreslené dávkově přes MultiMesh)
var _map_name := ""
## D-223: ve světě nese blok mapy jméno regionu, podle kterého se barví voda, cesty a styl staveb
var style_name := ""
## D-223 (jeden svět): region jen jako data – obrys, výšky, postavy a cíle; vzhled a kolize kreslí WorldTerrain
var data_only := false
## mimo obdélník regionu (příroda kolem) se výška ptá světa
var outside_height := Callable()
## D-256: paluby mostů {pole mapy: záznam}. Ve světě sdílené z WorldTerrain, bridge_offset = počátek výřezu.
var bridge_cells: Dictionary = {}
var bridge_offset := Vector2i.ZERO
## D-227: oblast pro navigaci a mapu – ve světě region i s okolní přírodou (může začínat v záporných souřadnicích)
var view_rect := Rect2i()


func view() -> Rect2i:
	return view_rect if view_rect.size != Vector2i.ZERO else Rect2i(Vector2i.ZERO, map_size)
var _heights := PackedFloat32Array()
var _rows: PackedStringArray = []
var _body: StaticBody3D
## Příroda se kreslí dávkově (D-121, velké mapy): {model: {chunk: [Transform3D]}} → MultiMesh po blocích 24×24
const BATCHED := ["tree", "autumn_tree", "conifer", "bush", "rock", "rock_big"]
const CHUNK := 24
## D-264: drobnosti, které v dálce nejsou poznat, a porosty, které krátí jen nejnižší kvalita
const SMALL_BATCHES := ["rock", "barrel", "crate", "bench", "flowerbed", "woodpile", "low_wall"]
const FIELD_BATCHES := ["bush", "fence", "haystack", "hedge", "crop_wheat", "crop_veg", "crop_vine"]
var _batches: Dictionary = {}
var _collider_shapes: Dictionary = {}


func load_file(path: String) -> void:
	_map_name = path.get_file().get_basename()
	waystone_color = Color(WAYSTONE_COLORS.get(_map_name, "#6fd0f0"))
	load_text(FileAccess.get_file_as_string(path))


## D-228: region v jednom světě – obrys a krajina podle world.txt (nepravidelný tvar, příroda místo okrajů),
## výšky ze světa; cestovní značky z mapy regionu zůstávají (navigace k dalšímu regionu).
func load_world_crop(path: String, ox: int, oz: int) -> void:
	_map_name = path.get_file().get_basename()
	waystone_color = Color(WAYSTONE_COLORS.get(_map_name, "#6fd0f0"))
	var region := FileAccess.get_file_as_string(path).replace("\r", "").strip_edges(false, true).split("\n")
	var rows := PackedStringArray()
	for z in region.size():
		var row := ""
		for x in region[z].length():
			var ch := region[z][x]
			row += ch if ch >= "\uE190" and ch <= "\uE192" else WorldTerrain.tile_at(ox + x, oz + z)
		rows.append(row)
	streamed_height = func(x: int, z: int): return WorldTerrain.vertex_height(ox + x, oz + z)
	bridge_cells = WorldTerrain.bridge_cells
	bridge_offset = Vector2i(ox, oz)
	in_world = true
	load_text("\n".join(rows))
	streamed_height = Callable()


func prepare_terrain(path: String) -> void:
	_map_name = path.get_file().get_basename()
	_read_rows(FileAccess.get_file_as_string(path))
	_build_heights()


func _read_rows(text: String) -> void:
	_rows = text.replace("\r", "").strip_edges(false, true).split("\n")
	var width := 0
	for row in _rows:
		width = maxi(width, row.length())
	map_size = Vector2i(width, _rows.size())


func load_text(text: String) -> void:
	if has_meta(&"local_map_terrain"):
		remove_meta(&"local_map_terrain")
	for c in get_children():
		c.queue_free()
	spawns.clear()
	npcs.clear()
	chests.clear()
	portals.clear()
	waystone = Vector3.INF
	interactables.clear()
	boss_spawn = Vector3.INF
	tree_count = 0
	_batches.clear()
	_collider_shapes.clear()
	_read_rows(text)
	var own_bridges := [] if streamed_height.is_valid() else Bridges.read(_map_name)
	if not streamed_height.is_valid():
		bridge_cells = Bridges.cells(own_bridges)
		bridge_offset = Vector2i.ZERO
	if streamed_height.is_valid():
		_heights.resize((map_size.x + 1) * (map_size.y + 1))
		for z in map_size.y + 1:
			for x in map_size.x + 1:
				_heights[z * (map_size.x + 1) + x] = streamed_height.call(x, z)
	else:
		_build_heights()
	if data_only:
		for z in _rows.size():
			for x in _rows[z].length():
				_place(_rows[z][x], x, z)
		for i in range(portals.size() - 1, -1, -1):
			if portals[i] != null:
				break
			portals.pop_back()
		return
	_body = StaticBody3D.new()
	_body.name = "Collision"
	_body.collision_layer = 1
	add_child(_body)
	_build_ground()
	for z in _rows.size():
		for x in _rows[z].length():
			_place(_rows[z][x], x, z)
	_build_batches()
	for b: Dictionary in own_bridges:
		add_child(Bridges.build(b))
	for i in range(portals.size() - 1, -1, -1):
		if portals[i] != null:
			break
		portals.pop_back()
	if not has_relief():
		_add_box_collider(Vector3(map_size.x / 2.0, -0.5, _rows.size() / 2.0), Vector3(map_size.x + 2, 1.0, _rows.size() + 2))
	if not streamed_height.is_valid():
		_build_boundaries()


## Souvislé kolize podél hran mezi mapou a prázdným prostorem.
func _build_boundaries() -> void:
	var cliff := SurfaceTool.new()
	cliff.begin(Mesh.PRIMITIVE_TRIANGLES)
	var has_edge := false
	for side in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
		var horizontal: bool = side.x == 0
		var lines := map_size.y if horizontal else map_size.x
		var length := map_size.x if horizontal else map_size.y
		for line in lines:
			var start := -1
			for i in length + 1:
				var cell := Vector2i(i, line) if horizontal else Vector2i(line, i)
				var neighbor: Vector2i = cell + side
				var edge := i < length and cell_char(cell.x, cell.y) != " " and cell_char(neighbor.x, neighbor.y) == " "
				if edge and start < 0:
					start = i
				elif not edge and start >= 0:
					var border := float(line) + (1.0 if side.x + side.y > 0 else 0.0)
					var midpoint := (start + i) * 0.5
					var span := float(i - start) + 0.1
					var pos := Vector3(midpoint, 1.2, border) if horizontal else Vector3(border, 1.2, midpoint)
					var size := Vector3(span, 3.0, 0.1) if horizontal else Vector3(0.1, 3.0, span)
					if has_high_relief():
						pos.y = 11.0
						size.y = 28.0
					_add_box_collider(pos, size)
					if has_high_relief():
						_relief_cliff(cliff, start, i, border, horizontal, Vector3(side.x, 0, side.y))
						has_edge = true
						start = -1
						continue
					var a := Vector3(start, -0.02, border) if horizontal else Vector3(border, -0.02, start)
					var b := Vector3(i, -0.02, border) if horizontal else Vector3(border, -0.02, i)
					var normal := Vector3(side.x, 0, side.y)
					if (b - a).cross(Vector3.DOWN).dot(normal) < 0:
						var swap := a
						a = b
						b = swap
					_quad(cliff, a, b, b + Vector3.DOWN * 3.2, a + Vector3.DOWN * 3.2, normal, Color("#625448"))
					has_edge = true
					start = -1
	if has_edge:
		var edge_mesh := MeshInstance3D.new()
		edge_mesh.name = "CliffFaces"
		edge_mesh.mesh = cliff.commit()
		var material := StandardMaterial3D.new()
		Visual.prop_detail(material, preload("res://assets/textures/tiles/dirt.png"))
		material.vertex_color_use_as_albedo = true
		material.cull_mode = BaseMaterial3D.CULL_DISABLED
		edge_mesh.material_override = material
		add_child(edge_mesh)


func _relief_cliff(mesh: SurfaceTool, start: int, end: int, border: float, horizontal: bool, normal: Vector3) -> void:
	for i in range(start, end):
		var a := grounded(Vector3(i, 0, border) if horizontal else Vector3(border, 0, i), -0.02)
		var b := grounded(Vector3(i + 1, 0, border) if horizontal else Vector3(border, 0, i + 1), -0.02)
		if (b - a).cross(Vector3.DOWN).dot(normal) < 0:
			var swap := a
			a = b
			b = swap
		var ledge := Color("#807369") if _style() == "mountains" else Color("#675744")
		var shift := normal * (0.25 if i % 3 == 0 else 0.1)
		var foot_a := a + Vector3.DOWN * 3.2 + shift
		var foot_b := b + Vector3.DOWN * 3.2 + shift
		_quad(mesh, a, b, foot_b, foot_a, normal, ledge.darkened(float(i % 4) * 0.04))


func safe_spawn(requested: Vector3) -> Vector3:
	var cell := Vector2i(floori(requested.x), floori(requested.z))
	return grounded(requested) if is_walkable(cell) else player_start


## Nejbližší místo, odkud se dá odejít. Uložená pozice může po změně mapy ležet ve zdi, v řece nebo v uzavřeném dvorku.
func nearest_walkable(requested: Vector3, radius := 48) -> Vector3:
	var start := Vector2i(floori(requested.x), floori(requested.z))
	if _has_room(start):
		var under: Variant = bridge_cells.get(start + bridge_offset)
		if under == null:
			if _is_steady(start):
				return grounded(requested)
		else:
			if requested.y != 0.0 and is_under_bridge(requested):
				return requested      # plavec pod mostem při přechodu mezi regiony
			var spot := Bridges.onto_deck(under, Vector2(requested.x, requested.z) + Vector2(bridge_offset)) - Vector2(bridge_offset)
			return grounded(Vector3(spot.x, 0.0, spot.y))
	var cells: Array[Vector2i] = []
	for dz in range(-radius, radius + 1):
		for dx in range(-radius, radius + 1):
			if is_walkable(start + Vector2i(dx, dz)) and _is_steady(start + Vector2i(dx, dz)):
				cells.append(Vector2i(dx, dz))
	cells.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.length_squared() < b.length_squared())
	var closed := {}
	for offset in cells:
		if not closed.has(start + offset) and _has_room(start + offset, closed):
			return grounded(Vector3(start.x + offset.x + 0.5, 0.0, start.y + offset.y + 0.5))
	return player_start


## Dá se na poli stát, aniž by hráč sjel dolů?
func _is_steady(cell: Vector2i) -> bool:
	var corners := [Vector2i.ZERO, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.ONE].map(
		func(d: Vector2i) -> float: return terrain_height(cell.x + d.x, cell.y + d.y))
	return corners.max() - corners.min() < 1.0


## Navazuje na pole aspoň 300 průchozích polí? Projitá pole malého kouta zapíše do `closed`.
func _has_room(cell: Vector2i, closed := {}) -> bool:
	if not is_walkable(cell):
		return false
	var seen := {cell: true}
	var queue: Array[Vector2i] = [cell]
	while not queue.is_empty():
		var at: Vector2i = queue.pop_back()
		for side in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next: Vector2i = at + side
			if not seen.has(next) and is_walkable(next):
				seen[next] = true
				queue.append(next)
		if seen.size() >= 300:
			return true
	closed.merge(seen)
	return false


func cell_char(x: int, z: int) -> String:
	if in_hall(x + 0.5, z + 0.5):
		return " "
	if z < 0 or z >= _rows.size() or x < 0 or x >= _rows[z].length():
		return streamed_tile.call(x, z) if streamed_tile.is_valid() else " "
	return _rows[z][x]


func ground_char(x: int, z: int, depth := 0) -> String:
	var ch := cell_char(x, z)
	if GROUND.has(ch):
		return ch
	if ch == " ":
		return " "
	if UNDER.has(ch):
		return UNDER[ch]
	# postavy, NPC a drobné objekty bez vlastního podkladu: převezmi nejčastější terén sousedů
	if depth < 1:
		var counts := {}
		for n in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var g := ground_char(x + n.x, z + n.y, depth + 1)
			if g != " " and g != "~":
				counts[g] = counts.get(g, 0) + 1
		var best := "."
		var best_n := 0
		for g in counts:
			if counts[g] > best_n:
				best_n = counts[g]
				best = g
		return best
	return "."


var field_blockers: Dictionary = {}


## Města a vesnice (D-272): okolí obytných domů a dlážděné náměstí mezi nimi. Monstra tam nežijí ani nevejdou.
const DWELLINGS := {"H": true, "J": true, "V": true, "F": true, "h": true, "\uE197": true, "\uE198": true, "\uE19B": true, "\uE19C": true,
	"\uE1A1": true, "\uE1A2": true, "\uE1A3": true, "\uE1A4": true}
const SETTLED_BLOCK := 3
const SETTLED_RADIUS := 9
const PAVED_RADIUS := 22
var _settled: Dictionary = {}


func is_settled(x: float, z: float) -> bool:
	var block := Vector2i(floori(x / SETTLED_BLOCK), floori(z / SETTLED_BLOCK))
	if not _settled.has(block):
		if _settled.size() > 20000:
			_settled.clear()
		var middle := block * SETTLED_BLOCK + Vector2i(1, 1)
		_settled[block] = _dwelling_near(middle, SETTLED_RADIUS, 1) \
			or (cell_char(middle.x, middle.y) in ["c", "s"] and _dwelling_near(middle, PAVED_RADIUS, 2))
	return _settled[block]


func _dwelling_near(middle: Vector2i, radius: int, step: int) -> bool:
	for dz in range(-radius, radius + 1, step):
		for dx in range(-radius, radius + 1, step):
			if DWELLINGS.has(cell_char(middle.x + dx, middle.y + dz)):
				return true
	return false


## Nejbližší volné místo mimo město; když žádné blízko není, vrátí INF.
func outside_town(pos: Vector3) -> Vector3:
	if not is_settled(pos.x, pos.z):
		return pos
	for radius in range(2, 80, 2):
		for i in 24:
			var at := Vector2(pos.x, pos.z) + Vector2.from_angle(TAU * i / 24.0) * radius
			if is_walkable(Vector2i(floori(at.x), floori(at.y))) and not is_settled(at.x, at.y):
				return Vector3(floorf(at.x) + 0.5, pos.y, floorf(at.y) + 0.5)
	return Vector3.INF


func is_walkable(cell: Vector2i) -> bool:
	var ch := cell_char(cell.x, cell.y)
	return ch != " " and not _blocks.has(ch) and not field_blockers.has(cell)


static var _blocks: Dictionary = _blocking_set()
static func _blocking_set() -> Dictionary:
	var set := {}
	for ch: String in BLOCKING:
		set[ch] = true
	return set


# ---------------------------------------------------------------- terén

func _style() -> String:
	return style_name if style_name != "" else _map_name


func _is_region_exit(cell: Vector2i) -> bool:
	var tile := cell_char(cell.x, cell.y)
	return tile in ["\uE190", "\uE191", "\uE192"]


func has_relief() -> bool:
	return not _heights.is_empty()


func has_high_relief() -> bool:
	return _map_name in HIGH_RELIEF


func _height_vertex(x: int, z: int) -> float:
	return _heights[z * (map_size.x + 1) + x] if has_relief() else 0.0


## Síň pod krajinou, ve které je hráč právě uzavřený (souboj u soudu a ve výhni): rovná podlaha ve výšce 0 a nad ní
## nic ze světa. Bez toho by hráče vrátila pojistka proti propadnutí terénem.
var hall := Rect2()


func in_hall(x: float, z: float) -> bool:
	return hall.has_area() and hall.has_point(Vector2(x, z))


## Kam se v místě postaví postava: na mostě paluba, jinak terén.
func height_at(x: float, z: float) -> float:
	if in_hall(x, z):
		return 0.0
	return maxf(terrain_height(x, z), Bridges.deck(bridge_cells, x + bridge_offset.x, z + bridge_offset.y))


## Pole mostu, který má vlastní záznam (D-256); ostatní „B“ v malých mapách kreslí _bridge po polích.
func has_bridge(x: int, z: int) -> bool:
	return bridge_cells.has(Vector2i(x, z) + bridge_offset)


## Stojí bod pod palubou mostu (plavec v řece pod mostem)?
func is_under_bridge(pos: Vector3) -> bool:
	return pos.y < Bridges.deck(bridge_cells, pos.x + bridge_offset.x, pos.z + bridge_offset.y) - 0.6


## Stejná úhlopříčka dlaždice jako v síti a kolizi.
func terrain_height(x: float, z: float) -> float:
	if in_hall(x, z):
		return 0.0
	if outside_height.is_valid() and (x < 0.0 or z < 0.0 or x > map_size.x or z > map_size.y):
		return outside_height.call(x, z)
	if not has_relief() or x < 0.0 or z < 0.0 or x > map_size.x or z > map_size.y:
		return 0.0
	var ix := mini(floori(x), map_size.x - 1)
	var iz := mini(floori(z), map_size.y - 1)
	var u := x - ix
	var v := z - iz
	var a := _height_vertex(ix, iz)
	var c := _height_vertex(ix + 1, iz + 1)
	if u >= v:
		return a + (_height_vertex(ix + 1, iz) - a) * (u - v) + (c - a) * v
	return a + (_height_vertex(ix, iz + 1) - a) * (v - u) + (c - a) * u


func grounded(point: Vector3, offset := 0.0) -> Vector3:
	return Vector3(point.x, height_at(point.x, point.z) + offset, point.z)


## Zem pro kořist a efekty: co vzniklo pod mostem, zůstane pod ním a nevyskočí na palubu.
func grounded_below(point: Vector3, offset := 0.0) -> Vector3:
	if is_under_bridge(point):
		return Vector3(point.x, terrain_height(point.x, point.z) + offset, point.z)
	return grounded(point, offset)


static func terrain_of(node: Node) -> GridWorld:
	var branch := node
	while branch != null:
		if branch is GridWorld:
			return branch
		var grid := branch.get_node_or_null("Grid") as GridWorld
		if grid:
			return grid
		branch = branch.get_parent()
	return null


func _build_heights() -> void:
	_heights.clear()
	if _load_height_file():
		return
	var low_relief := _map_name in LOW_RELIEF
	if (not low_relief and not has_high_relief()) or map_size.x < 1 or map_size.y < 1:
		return
	var stride := map_size.x + 1
	var count := stride * (map_size.y + 1)
	var flat_distance := PackedInt32Array()
	flat_distance.resize(count)
	flat_distance.fill(count)
	var frontier := PackedInt32Array()
	for z in map_size.y:
		for x in map_size.x:
			var flat := cell_char(x, z) in ["~", "B"]
			if low_relief:
				flat = flat or ground_char(x, z) in [" ", "=", "c", "s", "p", "~"] or _is_region_exit(Vector2i(x, z))
				flat = flat or x == 0 or z == 0 or x == map_size.x - 1 or z == map_size.y - 1
			if not flat:
				continue
			for i in [z * stride + x, z * stride + x + 1, (z + 1) * stride + x, (z + 1) * stride + x + 1]:
				if flat_distance[i] > 0:
					flat_distance[i] = 0
					frontier.append(i)
	var head := 0
	while head < frontier.size():
		var i := frontier[head]
		head += 1
		var x := i % stride
		for neighbor in [i - 1 if x > 0 else -1, i + 1 if x < map_size.x else -1, i - stride, i + stride]:
			if neighbor >= 0 and neighbor < count and flat_distance[neighbor] == count:
				flat_distance[neighbor] = flat_distance[i] + 1
				frontier.append(neighbor)
	_heights.resize(count)
	if low_relief:
		var summit := Vector2.INF
		for z in map_size.y:
			var x: int = _rows[z].find("\uE19B")
			if x >= 0:
				summit = Vector2(x + 0.5, z + 0.5)
				break
		var noise := FastNoiseLite.new()
		noise.seed = int(_map_name.hash())
		noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		noise.fractal_type = FastNoiseLite.FRACTAL_NONE
		noise.frequency = 0.075
		var raised := false
		for z in range(map_size.y + 1):
			for x in range(stride):
				var i := z * stride + x
				var clearing := smoothstep(0.0, 5.0, float(flat_distance[i]))
				var hill := smoothstep(-0.2, 0.7, noise.get_noise_2d(x, z))
				var castle_hill := 0.0 if summit == Vector2.INF else 9.0 * (1.0 - smoothstep(13.0, 37.0, Vector2(x, z).distance_to(summit)))
				_heights[i] = 1.15 * hill * clearing + castle_hill
				raised = raised or _heights[i] > 0.001
		if not raised:
			_heights.clear()
		return
	for z in range(map_size.y + 1):
		for x in range(stride):
			var p := Vector2(float(x) / map_size.x, float(z) / map_size.y)
			var relief := _profile_height(p)
			var i := z * stride + x
			if _map_name == "mountains":
				# Úzký zaoblený přechod zachová výšku hřebene i tam, kde je pod ním voda.
				var shore_limit := flat_distance[i] * 0.38
				var blend := maxf(0.6 - absf(relief - shore_limit), 0.0) / 0.6
				_heights[i] = maxf(0.0, minf(relief, shore_limit) - 0.15 * blend * blend)
			else:
				var shore_width := maxf(5.0, relief * 5.0)
				_heights[i] = relief * smoothstep(0.0, shore_width, float(flat_distance[i]))


func _profile_height(p: Vector2) -> float:
	match _map_name:
		"mountains":
			# Hřeben nad severní hranou, vysoké východní sedlo a nižší jižní svah.
			return 14.0 * _hill(p, Vector2(0.39, 0.06), Vector2(0.27, 0.23)) + \
				17.0 * _hill(p, Vector2(0.88, 0.29), Vector2(0.21, 0.30)) + \
				8.0 * _hill(p, Vector2(0.57, 0.87), Vector2(0.32, 0.27))
		"forest":
			return 3.8 * _hill(p, Vector2(0.30, 0.16), Vector2(0.26, 0.31)) + \
				3.5 * _hill(p, Vector2(0.72, 0.78), Vector2(0.36, 0.35)) + 0.32 * pow(sin(p.x * 12.0 + p.y * 8.0), 2)
		"swamp":
			return 0.45 + 0.95 * pow(sin(p.x * 12.0 - p.y * 9.0), 2) * pow(cos(p.y * 9.0), 2)
	return 0.0


static func _hill(p: Vector2, center: Vector2, width: Vector2) -> float:
	return exp(-((p - center) / width).length_squared())


## Výška hladiny v místě (−INF, když tu voda není nebo mapa nemá dno). Na mostě a molu počítá s vodou pod nimi.
func water_surface(x: float, z: float) -> float:
	if ground_char(floori(x), floori(z)) != "~":
		return -INF
	if is_lava(floori(x), floori(z)):
		return -INF
	if not has_relief() and not outside_height.is_valid():
		return -INF
	return terrain_height(x, z) - WATER_DEPTH


## Je pole vody ve skutečnosti láva?
func is_lava(x: int, z: int) -> bool:
	return WorldTerrain.lava_at(x + bridge_offset.x, z + bridge_offset.y) if in_world else _style() == "memory_forge"


## Vztlak: v hluboké vodě drží tělo ponořené o SWIM_DEPTH pod hladinou. Vrací svislou rychlost.
func buoyancy(pos: Vector3, vertical: float) -> float:
	var under := water_surface(pos.x, pos.z) - pos.y
	if under < SWIM_DEPTH - 0.12 or vertical > 3.0:
		return vertical
	return clampf((under - SWIM_DEPTH) * 8.0, -3.0, 3.0)


func _measure_shore() -> void:
	_shore.clear()
	if not has_relief() or not _rows_have_water():
		return
	var w := map_size.x + 1
	var h := map_size.y + 1
	var reach := BED_WALK.size() - 1
	var pw := w + reach * 2       # okraj navíc: břeh může ležet v sousedním bloku světa
	var ph := h + reach * 2
	var ring := PackedByteArray()
	ring.resize(pw * ph)
	ring.fill(reach)
	for z in ph - 1:
		for x in pw - 1:
			var g := ground_char(x - reach, z - reach)
			if g != "~" and not (g == " " and not streamed_tile.is_valid()):
				var i := z * pw + x
				ring[i] = 0
				ring[i + 1] = 0
				ring[i + pw] = 0
				ring[i + pw + 1] = 0
	for step in range(1, reach):
		for z in range(1, ph - 1):
			for x in range(1, pw - 1):
				var i := z * pw + x
				if ring[i] > step:
					for n in [-pw - 1, -pw, -pw + 1, -1, 1, pw - 1, pw, pw + 1]:
						if ring[i + n] == step - 1:
							ring[i] = step
							break
	_shore.resize(w * h)
	for z in h:
		for x in w:
			_shore[z * w + x] = ring[(z + reach) * pw + x + reach]


func _rows_have_water() -> bool:
	for z in _rows.size():
		for x in _rows[z].length():
			if ground_char(x, z) == "~":
				return true
	return false


## Obvod pole vody: rohy a u úzkých potoků i středy hran k další vodě. [[bod na úrovni břehu, hloubka vidět, hloubka kolize]]
func _bed_outline(x: int, z: int) -> Array:
	var w := map_size.x + 1
	var lava := is_lava(x, z)
	var look := 0.3 if lava else 1.0
	var out := []
	for i in 4:
		var p: Vector2i = Vector2i(x, z) + [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)][i]
		var q: Vector2i = Vector2i(x, z) + [Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(0, 0)][i]
		var n: Vector2i = Vector2i(x, z) + [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)][i]
		var rp := _shore[p.y * w + p.x]
		out.append([Vector3(p.x, _height_vertex(p.x, p.y), p.y), BED_LOOK[rp] * look, BED_WALK[rp] * look])
		if rp == 0 and _shore[q.y * w + q.x] == 0 and ground_char(n.x, n.y) == "~":
			var mid := Vector3((p.x + q.x) * 0.5, (_height_vertex(p.x, p.y) + _height_vertex(q.x, q.y)) * 0.5, (p.y + q.y) * 0.5)
			out.append([mid, DIP_LOOK * look, DIP_WALK * look])
	return out


## Dno, hladina a kolize jednoho pole vody.
func _water_with_bed(tools: Dictionary, faces: PackedVector3Array, x: int, z: int, color: Color) -> void:
	var lava := is_lava(x, z)
	var outline := _bed_outline(x, z)
	var center := Vector3.ZERO
	var look := 0.0
	var walk := 0.0
	for p in outline:
		center += p[0]
		look += p[1]
		walk += p[2]
	center /= outline.size()
	center = Vector3(x + 0.5, center.y, z + 0.5)
	var shallow := _shore[z * (map_size.x + 1) + x] + _shore[z * (map_size.x + 1) + x + 1] \
		+ _shore[(z + 1) * (map_size.x + 1) + x] + _shore[(z + 1) * (map_size.x + 1) + x + 1] == 0
	look = DIP_LOOK if shallow else look / outline.size()
	walk = DIP_WALK if shallow else walk / outline.size()
	if shallow and lava:
		look *= 0.3
		walk *= 0.3
	var bed := Color("#8b7a55")
	if _style() in ["swamp", "boss_r5"]:
		bed = Color("#5d5b3c")
	elif lava:
		bed = Color("#514038")
	var layer := LAND if in_world else "sand"
	if not tools.has(layer):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[layer] = st
	var ground: SurfaceTool = tools[layer]
	if in_world:
		ground.set_uv(Vector2(0.0, GROUND_NOISE.sand))
	var water: SurfaceTool = tools["lava" if lava else "water"]
	for i in outline.size():
		var a: Array = outline[i]
		var b: Array = outline[(i + 1) % outline.size()]
		var c: Array = [center, look, walk]
		var tri := []
		for p in [a, b, c]:
			tri.append(p[0] + Vector3.DOWN * p[1])
			faces.append(p[0] + Vector3.DOWN * p[2])
			water.set_normal(Vector3.UP)
			water.set_color(color.srgb_to_linear())
			water.set_uv(Vector2(1.0 - (p[1] - WATER_DEPTH) / 0.9, 1.0))   # 1 = čára, kde se hladina dotýká břehu
			water.add_vertex(p[0] + Vector3.DOWN * WATER_DEPTH)
		var normal: Vector3 = (tri[2] - tri[0]).cross(tri[1] - tri[0]).normalized().lerp(Vector3.UP, 0.7).normalized()   # odvrácený břeh by jinak byl černý
		for k in 3:
			var depth: float = [a, b, c][k][1]
			ground.set_normal(normal)
			ground.set_color(bed.lerp(bed.darkened(0.45), clampf(depth / 2.0, 0.0, 1.0)).srgb_to_linear())
			ground.add_vertex(tri[k])


func _build_ground() -> void:
	var style := _style()
	_measure_shore()
	_prepare_normals()
	var cell := _ground_cell()
	var parts := {}
	var tools := {}
	var faces := PackedVector3Array()
	var flowers: SurfaceTool
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 1234
	for z in _rows.size():
		for x in _rows[z].length():
			var g := ground_char(x, z)
			if g == " ":
				continue
			tools = parts.get_or_add(Vector2i(floori(float(x) / cell), floori(float(z) / cell)), {})
			var info: Array = GROUND[g]
			var kind: String = info[0]
			var layer: String = "lava" if kind == "water" and is_lava(x, z) else kind
			if in_world and kind != "water":
				layer = LAND
			if not tools.has(layer):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				tools[layer] = st
			if in_world and layer == LAND:
				tools[layer].set_uv(Vector2(GROUND_PATTERN.get(kind, 0), GROUND_NOISE.get(kind, 0.1)))
			var col := Color(info[1]) * ground_tint
			if style == "forest" and kind == "path":
				col = col.lerp(Color("#c5a27b"), 0.62)
			if kind == "path" and style not in ["", "village_core"] and not style.begins_with("boss_"):
				var here := Vector2i(x, z)
				if [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN].any(
						func(side): return _is_region_exit(here + side)):
					col = col.lerp(Color("#bba486"), 0.5)
			var jitter := rnd.randf_range(-0.012, 0.012)
			col = Color(col.r + jitter, col.g + jitter, col.b + jitter * 0.5)
			if g == "*":
				col = col.lerp(Color("#e8d25a"), 0.12)
			if style == "swamp" and (kind in ["path", "planks"] or cell_char(x, z) == "B"):
				if kind != "water":
					col = col.lerp(Color("#c8a47a"), 0.38)
			if style == "court" and kind in ["plaza", "cobble"]:
				col = col.lerp(Color("#b5a48b"), 0.34)
			var y := -WATER_DEPTH if kind == "water" else 0.0
			var a := Vector3(x, _height_vertex(x, z) + y, z)
			var b := Vector3(x + 1, _height_vertex(x + 1, z) + y, z)
			if streamed_height.is_valid() and kind in ["grass", "forest", "mud"]:
				col = _land_tint(col, position.x + x, position.z + z, a.y,
					absf(_height_vertex(x + 1, z + 1) - a.y) + absf(b.y - _height_vertex(x, z + 1)))
			var c := Vector3(x + 1, _height_vertex(x + 1, z + 1) + y, z + 1)
			var d := Vector3(x, _height_vertex(x, z + 1) + y, z + 1)
			if kind == "water":
				var water_color := Color("#315d58") if style in ["swamp", "boss_r5"] else Color(info[1])
				if layer == "lava":
					water_color = Color("#d43a17")
				if _shore.is_empty():
					_water_surface(tools[layer], a, b, c, d, x, z, water_color)
				else:
					_water_with_bed(tools, faces, x, z, water_color)
			elif has_relief():
				if style == "mountains" and kind in ["grass", "forest"]:
					var grade := maxf(absf(a.y - c.y), absf(b.y - d.y))
					var margin := mini(mini(x, map_size.x - x - 1), mini(z, map_size.y - z - 1))
					var rim := 5.0 + 1.8 * sin(float(x + z) * 0.31)
					var stone := smoothstep(0.24, 0.88, grade) * 0.65 + smoothstep(8.0, 15.0, a.y) * 0.25
					stone = maxf(stone, (1.0 - smoothstep(0.0, rim, float(margin))) * 0.78)
					col = col.lerp(Color("#938576"), stone)
				_triangle(tools[layer], a, b, c, col)
				_triangle(tools[layer], a, c, d, col)
				faces.append_array(PackedVector3Array([a, b, c, a, c, d]))
			else:
				_quad(tools[layer], a, b, c, d, Vector3.UP, col)
			if kind == "water":
				if has_relief() and cell_char(x, z) == "B" and not has_bridge(x, z):
					var deck := Vector3.UP * WATER_DEPTH
					faces.append_array(PackedVector3Array([a + deck, b + deck, c + deck, a + deck, c + deck, d + deck]))
				if _shore.is_empty():
					_water_banks(tools, x, z)
			if g == "*" and rnd.randf() < 0.7:
				if flowers == null:
					flowers = SurfaceTool.new()
					flowers.begin(Mesh.PRIMITIVE_TRIANGLES)
				_flowers(flowers, x, z, rnd)
	if not faces.is_empty():
		var terrain := ConcavePolygonShape3D.new()
		terrain.set_faces(faces)
		var owner := _body.create_shape_owner(_body)
		_body.shape_owner_add_shape(owner, terrain)
	if flowers:
		var bloom := MeshInstance3D.new()
		bloom.name = "Flowers"
		bloom.mesh = flowers.commit()
		bloom.material_override = Visual.world_material(0, 0.0)
		bloom.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_fade_out(bloom, FLOWER_RANGE)
		add_child(bloom)
	_grass_tufts(rnd)
	for part: Dictionary in parts.values():
		for kind: String in part:
			var st: SurfaceTool = part[kind]
			var mi := MeshInstance3D.new()
			mi.name = "Ground_" + kind
			mi.mesh = st.commit()
			if kind == LAND:
				mi.material_override = Visual.ground_material()
			elif kind in ["water", "lava"]:
				mi.material_override = _water_material("lava" if kind == "lava" else ("swamp" if style in ["swamp", "boss_r5"] else "river"),
					_shore.is_empty() or kind == "lava")
			else:
				mi.material_override = Visual.world_material(GROUND_PATTERN.get(kind, 0), GROUND_NOISE[kind], Visual.GROUND_LINE, false)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)


## Předměty, které svítí (_torch, _add_lights).
const LIGHT_REACH := 5
const LIT_KINDS := ["torch", "smithy", "lantern_post", "waystone", "crystal", "rune_stone", "tavern"]


## Mobilní vykreslování osvětlí jednu síť nejvýš osmi světly (D-264). Zem s více lampami se proto dělí na menší díly,
## jinak by kolem některých pochodní zůstala tma.
func _ground_cell() -> int:
	var lit := ""
	for ch: String in OBJECTS:
		if OBJECTS[ch] in LIT_KINDS:
			lit += ch
	var lamps := 0
	var text := ""
	for z in range(-LIGHT_REACH, map_size.y + LIGHT_REACH):      # světla sousedních bloků svítí i sem
		for x in range(-LIGHT_REACH, map_size.x + LIGHT_REACH):
			var ch := cell_char(x, z)
			text += ch
			lamps += int(ch in lit)
	if _style() == "swamp" and ("B" in text or ("=" in text and "~" in text)):
		lamps += 3      # lucerny u přechodů přes vodu (Game._light_swamp_crossings)
	return 8 if lamps > 3 else maxi(map_size.x, map_size.y)


## Vzor a zrnitost povrchu země (toon_core.gdshaderinc). Blok světa má celou zem v jedné síti LAND a hodnoty
## nese v UV vrcholů – jedno volání kreslení místo jednoho za každý druh povrchu (D-264).
const LAND := "land"
const GROUND_PATTERN := {"plaza": 1, "planks": 2, "cobble": 4, "furrows": 5, "crops": 6}
const GROUND_NOISE := {"grass": 0.32, "path": 0.18, "plaza": 0.06, "cobble": 0.08, "sand": 0.10, "planks": 0.06,
	"forest": 0.38, "mud": 0.25, "furrows": 0.23, "crops": 0.22}

static var _water_materials: Dictionary = {}


static func _water_material(kind: String, opaque: bool) -> ShaderMaterial:
	var key := "%s_%s" % [kind, opaque]
	Visual.lock.lock()
	var water: ShaderMaterial = _water_materials.get(key)
	if water == null:
		water = ShaderMaterial.new()
		water.shader = preload("res://shaders/river_surface.gdshader")
		water.set_shader_parameter("clear", 0.0 if opaque else 1.0)
		if kind == "lava":
			water.set_shader_parameter("shallows", Color("#ff7820"))
			water.set_shader_parameter("ripple_tint", Color("#ffbd4b"))
			water.set_shader_parameter("glow_strength", 1.1)
		elif kind == "swamp":
			water.set_shader_parameter("shallows", Color("#648972"))
		_water_materials[key] = water
	Visual.lock.unlock()
	return water


## D-231: krajina ve světě nesmí působit „plastově“ – skvrny tmavší a sušší trávy (šum ve světových souřadnicích),
## strmé svahy do kamene.
static var _tint_noise := _make_tint_noise()
static func _make_tint_noise() -> FastNoiseLite:
	var made := FastNoiseLite.new()
	made.seed = 2231
	made.frequency = 0.035
	made.fractal_octaves = 3
	return made


static func _land_tint(col: Color, wx: float, wz: float, _height: float, grade: float) -> Color:
	var n := _tint_noise.get_noise_2d(wx, wz)
	var m := _tint_noise.get_noise_2d(wx * 3.1 + 500.0, wz * 3.1)
	col = col.lerp(Color("#9aa34a"), clampf(n, 0.0, 1.0) * 0.45)
	col = col.lerp(Color("#3f5126"), clampf(-n, 0.0, 1.0) * 0.4)
	col = col.lerp(Color("#7d7a3c"), clampf(m - 0.35, 0.0, 1.0) * 0.5)
	col = col.lerp(Color("#857a6c"), smoothstep(0.9, 2.2, grade) * 0.85)
	return col


## Trsy trávy (MultiMesh) – nízké trojúhelníkové stébla s tmavou patou a světlou špičkou.
## D-264: trs je vysoký 0,25 m a v dálce není na obrazovce poznat; za dohledem trávy (GraphicsDetail) se stébla
## v shaderu zasunou do země a celá dávka se přestane kreslit. Dřív se kreslilo 200 tisíc trsů až do 144 m – víc než
## polovina všech trojúhelníků.
const FLOWER_RANGE := 80.0
static var _tuft: ArrayMesh = _make_tuft()


static func _make_tuft() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dark := Color("#3f4d1e").srgb_to_linear()
	var light := Color("#a7b04a").srgb_to_linear()
	for i in 5:
		var a := float(i) / 5.0 * TAU
		var base := Vector3(cos(a), 0, sin(a)) * 0.05
		var side := Vector3(-sin(a), 0, cos(a)) * 0.035
		var tip := base * 2.4 + Vector3(0, 0.22 + 0.06 * (i % 2), 0)
		for v in [[base - side, dark], [tip, light], [base + side, dark]]:
			st.set_color(v[1])
			st.set_normal(Vector3.UP)
			st.add_vertex(v[0])
	return st.commit()


func _grass_tufts(rnd: RandomNumberGenerator) -> void:
	var chunks := {}
	for z in _rows.size():
		for x in _rows[z].length():
			var g := cell_char(x, z)
			if not GROUND.has(g) or GROUND[g][0] not in ["grass", "forest"]:
				continue
			var key := _batch_cell(x, z)
			if not chunks.has(key):
				chunks[key] = [[], [], [], [], []]
			# výška přímo z rohů pole (stejné dva trojúhelníky jako terrain_height), trsů je v bloku přes dva tisíce
			var a := _height_vertex(x, z)
			var b := _height_vertex(x + 1, z)
			var c := _height_vertex(x + 1, z + 1)
			var d := _height_vertex(x, z + 1)
			for j in rnd.randi_range(2, 5):
				var turn := rnd.randf() * TAU
				var tall := rnd.randf_range(0.7, 1.3)
				var u := rnd.randf()
				var v := rnd.randf()
				var y := a + (b - a) * (u - v) + (c - a) * v if u >= v else a + (d - a) * (v - u) + (c - a) * u
				chunks[key][j].append(Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * tall), Vector3(x + u, y, z + v)))
	var grass := Node3D.new()
	grass.name = "GrassTufts"
	add_child(grass)
	for key in chunks:
		# nejdřív první trs z každého pole, pak druhý…: nižší kvalita kreslí jen začátek seznamu a tráva zůstane všude
		var positions: Array = []
		for layer: Array in chunks[key]:
			positions.append_array(layer)
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = _multimesh(_tuft, positions)
		mmi.material_override = Visual.grass_material()
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.add_to_group("grass_tufts")
		grass.add_child(mmi)
		Visual.fit_grass(mmi)


static func _multimesh(mesh: Mesh, list: Array, part := Transform3D.IDENTITY) -> MultiMesh:
	var buffer := PackedFloat32Array()
	buffer.resize(list.size() * 12)
	var at := 0
	for item: Transform3D in list:
		var xf := item * part
		var b := xf.basis
		var o := xf.origin
		buffer[at] = b.x.x
		buffer[at + 1] = b.y.x
		buffer[at + 2] = b.z.x
		buffer[at + 3] = o.x
		buffer[at + 4] = b.x.y
		buffer[at + 5] = b.y.y
		buffer[at + 6] = b.z.y
		buffer[at + 7] = o.y
		buffer[at + 8] = b.x.z
		buffer[at + 9] = b.y.z
		buffer[at + 10] = b.z.z
		buffer[at + 11] = o.z
		at += 12
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = list.size()
	mm.buffer = buffer
	return mm


static func _fade_out(node: GeometryInstance3D, end: float, margin := 12.0) -> void:
	node.visibility_range_end = end
	node.visibility_range_end_margin = margin
	node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF


## Dávka, do které pole patří: blok světa je jedna dávka, velká samostatná mapa se dělí po 24 × 24.
func _batch_cell(x: int, z: int) -> Vector2i:
	return Vector2i.ZERO if in_world else Vector2i(floori(float(x) / CHUNK), floori(float(z) / CHUNK))


func _water_surface(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, x: int, z: int, color: Color) -> void:
	var corners := [a, b, c, d]
	var shallow := PackedFloat32Array()
	for corner: Vector3 in corners:
		var cx := int(corner.x)
		var cz := int(corner.z)
		var land := 0
		for offset in [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(-1, 0), Vector2i.ZERO]:
			if ground_char(cx + offset.x, cz + offset.y) != "~":
				land += 1
		shallow.append(0.0 if land == 0 else minf(1.0, 0.4 + land * 0.3))
	# D-247: střed ve výšce rohů (dřív pevně -WATER_DEPTH → v krajině s výškami každé pole tvořilo jámu a vzor mřížky)
	corners.append(Vector3(x + 0.5, (a.y + b.y + c.y + d.y) * 0.25, z + 0.5))
	shallow.append(minf(0.65, (shallow[0] + shallow[1] + shallow[2] + shallow[3]) * 0.25))
	for i in 4:
		for index in [i, (i + 1) % 4, 4]:
			st.set_normal(Vector3.UP)
			st.set_color(color.srgb_to_linear())
			st.set_uv(Vector2(shallow[index], 0.0))
			st.add_vertex(corners[index])


func _water_banks(tools: Dictionary, x: int, z: int) -> void:
	var bank := Color("#53694d") if _style() in ["swamp", "boss_r5"] else Color("#746349")
	if is_lava(x, z):
		bank = Color("#514038")
	if not tools.has("path"):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools["path"] = st
	var st2: SurfaceTool = tools["path"]
	# pořadí vrcholů: vlevo nahoře → vpravo nahoře (při pohledu zvenku), Godot = po směru hodin
	for d in [[Vector2i(0, -1), Vector3(x, 0, z), Vector3(x + 1, 0, z), Vector3.BACK],
			[Vector2i(0, 1), Vector3(x + 1, 0, z + 1), Vector3(x, 0, z + 1), Vector3.FORWARD],
			[Vector2i(-1, 0), Vector3(x, 0, z + 1), Vector3(x, 0, z), Vector3.RIGHT],
			[Vector2i(1, 0), Vector3(x + 1, 0, z), Vector3(x + 1, 0, z + 1), Vector3.LEFT]]:
		var n: Vector2i = d[0]
		if ground_char(x + n.x, z + n.y) == "~":
			continue
		var a: Vector3 = d[1]
		var b: Vector3 = d[2]
		var inward: Vector3 = d[3]
		var toe := Vector3.DOWN * (WATER_DEPTH + 0.02) + inward * 0.2
		_quad(st2, a, b, b + toe, a + toe, (a - b).cross(toe).normalized(), bank)


func _flowers(st: SurfaceTool, x: int, z: int, rnd: RandomNumberGenerator) -> void:
	var colors := [Color("#ffd15c"), Color("#e590e6"), Color("#f4f1ea"), Color("#f28c6b")]
	for i in 4:
		var p := grounded(Vector3(x + rnd.randf_range(0.15, 0.85), 0.0, z + rnd.randf_range(0.15, 0.85)), 0.01)
		var c: Color = colors[rnd.randi() % colors.size()]
		var s := 0.06
		_quad(st, p + Vector3(-s, 0.06, -s), p + Vector3(s, 0.06, -s), p + Vector3(s, 0.06, s), p + Vector3(-s, 0.06, s), Vector3.UP, c)


func _triangle(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	var color := col.srgb_to_linear()
	var stride := map_size.x + 1
	for vertex in [a, b, c]:
		var x := int(vertex.x)
		var z := int(vertex.z)
		if _normals.size() == stride * (map_size.y + 1):
			st.set_normal(_normals[z * stride + x])
		else:
			st.set_normal(_vertex_normal(x, z))
		st.set_color(color)
		st.add_vertex(vertex)


## Normály vrcholů terénu spočtené jednou (D-223: bloky světa se staví za běhu, každá milisekunda se počítá).
var _normals := PackedVector3Array()
func _vertex_normal(x: int, z: int) -> Vector3:
	if streamed_height.is_valid():
		# blok světa: sousední výšky i za okrajem bloku, ať na švech bloků nejsou světlé hrany
		var sx: float = streamed_height.call(x + 1, z) - streamed_height.call(x - 1, z)
		var sz: float = streamed_height.call(x, z + 1) - streamed_height.call(x, z - 1)
		return Vector3(-sx * 0.5, 1, -sz * 0.5).normalized()
	var west := maxi(x - 1, 0)
	var east := mini(x + 1, map_size.x)
	var north := maxi(z - 1, 0)
	var south := mini(z + 1, map_size.y)
	var dx := (_height_vertex(east, z) - _height_vertex(west, z)) / (east - west)
	var dz := (_height_vertex(x, south) - _height_vertex(x, north)) / (south - north)
	return Vector3(-dx, 1, -dz).normalized()


func _prepare_normals() -> void:
	_normals.resize(0)
	if not has_relief():
		return
	var normals := PackedVector3Array()
	normals.resize((map_size.x + 1) * (map_size.y + 1))
	for z in map_size.y + 1:
		for x in map_size.x + 1:
			normals[z * (map_size.x + 1) + x] = _vertex_normal(x, z)
	_normals = normals


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
	var lin := col.srgb_to_linear()   # barvy vrcholů jsou v lineárním prostoru
	for v in [a, b, c, a, c, d]:
		st.set_color(lin)
		st.set_normal(n)
		st.add_vertex(v)


# ---------------------------------------------------------------- objekty

## D-248: domy nemají podlahu ani základy, takže na svahu visela spodní strana ve vzduchu a hráč (v první osobě)
## viděl zespodu do nitra. Dům stojí na nejnižším bodu svého půdorysu, vyšší terén se zarývá do stěn.
const HOUSE_KINDS := ["house_thatch", "house_shingle", "tavern", "smithy", "town_house", "khouse", "windmill", "watermill", "barn", "keep"]
const HOUSE_FOOTPRINT := 1.7   ## polovina půdorysu modelu (největší model má ~3,5 m)

const HOUSE_RISE := 0.9        ## nejvýš o tolik se dům kvůli dveřím zvedne nad nejnižší roh (odkrytý kus je kamenný základ)

const BANK_RISE := 2.0         ## vodní mlýn: jeho nejnižší roh je až v korytě, základ tvoří břehovou zeď

## Dům stojí ve výšce terénu před dveřmi (průčelí míří k místnímu +Z), nejvýš HOUSE_RISE nad nejnižším rohem.
## Dveře tak nejsou zasypané a na svahu je vidět základ, který sahá hluboko pod zem (D-259).
func house_base(center: Vector3, yaw := 0.0, rise := HOUSE_RISE) -> Vector3:
	var base := footprint_base(center, HOUSE_FOOTPRINT)
	var front := center + Vector3(sin(yaw), 0.0, cos(yaw)) * (HOUSE_FOOTPRINT + 0.6)
	base.y = clampf(height_at(front.x, front.z), base.y, base.y + rise)
	return base


## D-254: svislé drobné předměty (sud, bedna, lavička, vozík, studna, stánek …) stojí na nejnižším bodu půdorysu,
## jinak jim na svahu visí strana z kopce. Polovina půdorysu podle tools/art/models.py.
const PROP_FOOTPRINT := {"barrel": 0.28, "crate": 0.36, "haystack": 0.55, "woodpile": 0.5, "bench": 0.5,
	"cart": 0.8, "well": 0.6, "market_stall": 0.8}


func footprint_base(center: Vector3, half: float) -> Vector3:
	var low := center.y
	for dx in [-half, 0.0, half]:
		for dz in [-half, 0.0, half]:
			low = minf(low, height_at(center.x + dx, center.z + dz))
	return Vector3(center.x, low, center.z)


func _place(ch: String, x: int, z: int) -> void:
	var center := grounded(Vector3(x + 0.5, 0.0, z + 0.5))
	if ch == "@":
		player_start = center
	elif ch == "G":
		boss_spawn = center
	elif Bestiary.is_marker(ch):
		var entry := Bestiary.entry(ch)
		if not entry.is_empty():
			spawns.append({"kind": entry.family, "pos": center, "variant": ch})
	elif SPAWNS.has(ch):
		spawns.append({"kind": SPAWNS[ch], "pos": center})
	elif NPCS.has(ch):
		var parts: PackedStringArray = str(NPCS[ch]).split("|")
		npcs.append({"sprite": parts[0], "type": parts[1] if parts.size() > 1 else "", "pos": center})
	elif CHESTS.has(ch):
		chests.append({"kind": CHESTS[ch], "pos": center, "objective": CAMP_OBJECTIVES.get(ch, "")})
	elif ch == "\uE169":
		interactables.append({"kind": "workshop_golem", "pos": center})
	elif ch == "\uE178":
		interactables.append({"kind": "sunken_walkway", "pos": center})
	elif ch == "\uE176":
		interactables.append({"kind": "wisp_den", "pos": center})
	elif ch == "\uE177":
		interactables.append({"kind": "wisp_nest", "pos": center})
	elif BROKEN_THINGS.has(ch):
		interactables.append({"kind": "broken", "what": BROKEN_THINGS[ch], "pos": center})
	elif HUNT_SIGNS.has(ch):
		interactables.append({"kind": "hunt_sign", "sign": HUNT_SIGNS[ch], "pos": center})
	elif EXPLORATION_SEALS.has(ch):
		interactables.append({"kind": EXPLORATION_SEALS[ch], "pos": center})
	elif ch >= "\uE190" and ch <= "\uE195":
		var index := (ch.unicode_at(0) - 0xE190) % 3
		if portals.size() <= index:
			portals.resize(index + 1)
		portals[index] = center
	elif ch in ["P", "\uE183"]:
		portals.append(center)
	elif ch == "\uE196":
		waystone = center
	elif ch == "!":
		interactables.append({"kind": "altar", "pos": center})
	elif ch == "O":
		interactables.append({"kind": "well", "pos": center})
	elif ch == "]":
		interactables.append({"kind": "board", "pos": center})
	elif ch == "¶":
		interactables.append({"kind": "master", "pos": center})   # Tabule Mistrů (Režim Mistra)
	if data_only:
		return
	var is_travel := ch >= "\uE190" and ch <= "\uE195"
	if ch in ["P", "\uE16B", "\uE183"] or is_travel:
		var stop := StaticBody3D.new()
		stop.collision_layer = 16
		stop.collision_mask = 0
		stop.position = center + Vector3.UP
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1, 2, 1)
		shape.shape = box
		stop.add_child(shape)
		add_child(stop)
	if is_travel and ch >= "\uE193":
		var arch := Visual.model("trial_portal")
		arch.position = center
		add_child(arch)
	if ch == "h" or not OBJECTS.has(ch):
		return
	if ch == "P" and hide_gate_model:
		return
	var kind: String = OBJECTS[ch]
	var seed_value := x * 31 + z * 17
	if _place_kingdom(ch, kind, x, z, center, seed_value):
		return
	if kind in BATCHED:
		if kind in TREE_KINDS and tree_crowds_road(cell_char, x, z):
			return
		_batch(kind, x, z, seed_value)
		if ch in BLOCKING:
			var bsize: Vector2 = COLLIDER.get(kind, Vector2(1, 1))
			_add_rooted_collider(center, Vector3(bsize.x, 2.0, bsize.y))
		return
	if kind == "bridge":
		if not has_bridge(x, z):
			_bridge(x, z, center)
		return
	if kind in HOUSE_KINDS:
		center = house_base(center, PI if kind == "town_house" and _opens_to_street(x, z, -1) and not _opens_to_street(x, z, 1) else 0.0)
	var node: Node3D
	match kind:
		"tree": node = Visual.model("tree_%d" % (seed_value % 3))
		"autumn_tree": node = Visual.model("autumn_tree_%d" % (seed_value % 3))
		"conifer": node = Visual.model("conifer_%d" % (seed_value % 3))
		"house_thatch": node = Visual.model("house_thatch_%d" % (seed_value % 2))
		"house_shingle": node = Visual.model("house_shingle_%d" % (seed_value % 2))
		"town_house": node = Visual.model("town_house_%d" % ((floori(x / 3.0) + floori(z / 4.0)) % 4))
		"royal_castle":
			var style: int = {"citadel": 1, "headers_city": 2}.get(_style(), 0)
			if streamed_height.is_valid():
				style = int(streamed_castle_style)
			node = Visual.model("royal_castle_%d" % style, false)
		"market_stall": node = Visual.model("market_stall_%d" % (seed_value % 3))
		"rune_stone": node = Visual.model("rune_stone_%d" % (seed_value % 3))
		"crystal": node = Visual.model("crystal_%d" % (seed_value % 3))
		"banner": node = Visual.model("banner_%d" % (seed_value % 3))
		"torch": node = _torch()
		_: node = Visual.model(kind)   # D-194: i hradby a brány průhledné kolem hráče (ve Městě Funkcí ho brána schovala)
	if kind in ["tree", "autumn_tree", "conifer"]:
		node.add_to_group("trees")
	node.position = center
	if kind == "town_house" and _opens_to_street(x, z, -1) and not _opens_to_street(x, z, 1):
		node.rotation.y = PI
	if kind in ["tree", "autumn_tree", "conifer", "rock", "rock_big", "bush", "crystal", "haystack", "barrel"]:
		node.rotation_degrees.y = float(seed_value % 360)
		var sc := 0.72 + float(seed_value % 5) * 0.05
		node.scale = Vector3(sc, sc, sc)
	if kind == "fence" and (cell_char(x, z - 1) == "|" or cell_char(x, z + 1) == "|"):
		node.rotation_degrees.y = 90.0
	if ch == "#" and (cell_char(x, z - 1) == "#" or cell_char(x, z + 1) == "#") and cell_char(x - 1, z) != "#" and cell_char(x + 1, z) != "#":
		node.rotation_degrees.y = 90.0
	# D-196: brána musí stát v ose zdi – průchod napříč zdí (dřív se otáčela jen otevřená brána a jen mezi „#“,
	# zavřená brána v Citadele stála podél zdi)
	if ch in ["E", "P", "\uE16B"]:
		node.rotation_degrees.y = gate_rotation(x, z)
	if kind in SLOPE_FOLLOWERS:
		node.basis = slope_basis(node.position, node.basis)
	if kind in PROP_FOOTPRINT:
		node.position = footprint_base(node.position, PROP_FOOTPRINT[kind])
	add_child(node)
	_add_lights(kind, node)
	if ch in BLOCKING:
		if kind == "crate" or kind == "barrel":
			var width := 0.7 if kind == "crate" else 0.52
			var bounds := Vector3(width, 0.7, width) * node.scale
			_add_box_collider(center + Vector3.UP * bounds.y * 0.5, bounds)
			return
		var size: Vector2 = COLLIDER.get(kind, Vector2(1, 1))
		_add_rooted_collider(center, Vector3(size.x, 2.0, size.y))


## D-246: pole mostu = paluba + zábradlí jen na stranách k otevřené vodě. Dřív měl každý díl zábradlí na obou
## bocích, takže široké mosty a lávky v mokřadech měly mřížku sloupků přes celou plochu.
const BRIDGE_SIDES := [[Vector2i(1, 0), 0.0], [Vector2i(0, -1), 90.0], [Vector2i(-1, 0), 180.0], [Vector2i(0, 1), 270.0]]

func bridge_rail_sides(x: int, z: int) -> Array:
	var sides := _water_sides(x, z)
	var kept := []
	for n: Vector2i in sides:
		# osamělý kus zábradlí (jeden sloupek na zubu šikmého mostu) vynech; jednopolový most přes potok ho nechá
		var along := Vector2i(n.y, n.x)
		var linked := false
		for s in [along, -along]:
			if cell_char(x + s.x, z + s.y) == "B" and n in _water_sides(x + s.x, z + s.y):
				linked = true
		if linked or -n in sides:
			kept.append(n)
	return kept


func _water_sides(x: int, z: int) -> Array:
	var sides := []
	for side in BRIDGE_SIDES:
		var n: Vector2i = side[0]
		var ch := cell_char(x + n.x, z + n.y)
		if ch != "B" and not BROKEN_THINGS.has(ch) and ground_char(x + n.x, z + n.y) == "~" and _bridge_cells_around(x + n.x, z + n.y) <= 1:
			sides.append(n)
	return sides


## Voda, která sousedí s více poli mostu (díra v lávce, zub šikmého mostu), zábradlí nedostane – jinak cik-cak sloupků.
func _bridge_cells_around(x: int, z: int) -> int:
	var count := 0
	for side in BRIDGE_SIDES:
		var n: Vector2i = side[0]
		if cell_char(x + n.x, z + n.y) == "B":
			count += 1
	return count


func _bridge(x: int, z: int, center: Vector3) -> void:
	var deck := Visual.model("bridge_deck")
	deck.position = center
	var open := bridge_rail_sides(x, z)
	var water_ns := Vector2i(0, -1) in open or Vector2i(0, 1) in open
	var water_we := Vector2i(-1, 0) in open or Vector2i(1, 0) in open
	if water_ns and not water_we:
		deck.rotation_degrees.y = 90.0   # voda na severu/jihu → most vede západ–východ, prkna napříč
	add_child(deck)
	for side in BRIDGE_SIDES:
		if side[0] in open:
			var rail := Visual.model("bridge_rail")
			rail.position = center
			rail.rotation_degrees.y = side[1]
			add_child(rail)


const WALLISH :="#QDYRkwEP\uE16B\uE1A0"

## D-196: natočení brány podle zdi kolem: zeď vede sever–jih → 90°, jinak 0° (model brány leží podél osy X).
func gate_rotation(x: int, z: int) -> float:
	var ns := int(WALLISH.contains(cell_char(x, z - 1))) + int(WALLISH.contains(cell_char(x, z + 1)))
	var we := int(WALLISH.contains(cell_char(x - 1, z))) + int(WALLISH.contains(cell_char(x + 1, z)))
	return 90.0 if ns > we else 0.0


## D-196: cestovní oblouk napříč cestou – cesta vede sever–jih → 0°, jinak 90° (východ–západ, okraje map).
func arch_rotation(x: int, z: int) -> float:
	var ns := int(cell_char(x, z - 1) == "=") + int(cell_char(x, z + 1) == "=")
	var we := int(cell_char(x - 1, z) == "=") + int(cell_char(x + 1, z) == "=")
	return 0.0 if ns > we else 90.0


func _add_lights(kind: String, node: Node3D) -> void:
	var spec := {
		"smithy": [Color("#ff7a2e"), 2.5, 4.0, Vector3(-0.7, 1.3, -0.6)],
		"lantern_post": [Color("#ffd15c"), 1.4, 4.0, Vector3(0.45, 1.85, 0)],
		"waystone": [Color("#6fd0f0"), 1.6, 4.0, Vector3(0, 3.2, 0)],
		"crystal": [Color("#c48bf0"), 1.3, 3.5, Vector3(0, 0.8, 0)],
		"rune_stone": [Color("#6fd0f0"), 0.6, 2.5, Vector3(0, 1.0, 0.4)],
		"tavern": [Color("#f7c66a"), 1.0, 3.0, Vector3(0, 1.2, 1.6)],
	}
	if not spec.has(kind):
		return
	var sp: Array = spec[kind]
	var l := OmniLight3D.new()
	l.light_color = waystone_color if kind == "waystone" else sp[0]
	l.light_energy = sp[1] * (torch_energy / 2.2 if kind != "smithy" else 1.0)
	l.omni_range = sp[2]
	l.position = sp[3]
	l.shadow_enabled = false
	node.add_child(l)


func _torch() -> Node3D:
	var t := Visual.model("torch")
	t.name = "Torch"
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", 8.0)
	var tex: Texture2D = preload("res://assets/sprites/effects/flame.png")
	for i in 4:
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * 8, 0, 8, 12)
		frames.add_frame("default", at)
	var flame := AnimatedSprite3D.new()
	flame.sprite_frames = frames
	flame.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	flame.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	flame.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	flame.pixel_size = Visual.SPRITE_PIXEL * 1.5
	flame.shaded = false
	flame.modulate = Color(1.9, 1.5, 1.1)   # D-181: HDR jas – plamen jemně září (glow)
	flame.position.y = 1.55
	flame.play()
	t.add_child(flame)
	var light := OmniLight3D.new()
	light.light_color = Color("#ffc170")   # D-181: méně syté (dřív rudé pásy prken v bažině)
	light.light_energy = torch_energy
	light.omni_range = 5.0
	light.omni_attenuation = 1.4
	light.position.y = 1.7
	light.shadow_enabled = false
	light.set_script(preload("res://scripts/world/flicker.gd"))
	t.add_child(light)
	return t


## D-259: kolize stavby pokračuje pod zem stejně jako její základ – na svahu nejde projít jeho odkrytou částí.
const COLLIDER_ROOT := 4.0


func _add_rooted_collider(base: Vector3, size: Vector3) -> void:
	_add_box_collider(base + Vector3(0, (size.y - COLLIDER_ROOT) * 0.5, 0), size + Vector3(0, COLLIDER_ROOT, 0))


func _add_box_collider(pos: Vector3, size: Vector3) -> void:
	var box: BoxShape3D = _collider_shapes.get(size)
	if box == null:
		box = BoxShape3D.new()
		box.size = size
		_collider_shapes[size] = box
	var owner := _body.create_shape_owner(_body)
	_body.shape_owner_set_transform(owner, Transform3D(Basis.IDENTITY, pos))
	_body.shape_owner_add_shape(owner, box)


const WALKWAY_TREE_STRETCH := 1.4
const WALKWAY := ["=", "c", "s", "p"]
const TREE_KINDS := ["tree", "autumn_tree", "conifer"]
const ROADSIDE := ["=", "c", "s", "p", "P", "B"]


## D-252: koruna stromu (poloměr ~1,2 m) z pole hned vedle cesty sahá do cesty a strom vypadá, že roste na ní.
## Na polích sousedících s cestou, mostem či stezkou (i úhlopříčně) se strom nevysází – podrobný ani vzdálený kužel.
static func tree_crowds_road(char_at: Callable, x: int, z: int) -> bool:
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			var c: String = char_at.call(x + dx, z + dz)
			if c in ROADSIDE or (c.length() == 1 and c.unicode_at(0) >= 0xE190 and c.unicode_at(0) < 0xE197):
				return true
	return false


## Leží pole do dvou polí od cesty, dlažby, náměstí nebo lávky?
func _near_walkway(x: int, z: int) -> bool:
	for dz in range(-2, 3):
		for dx in range(-2, 3):
			if (dx != 0 or dz != 0) and ground_char(x + dx, z + dz) in WALKWAY:
				return true
	return false


## Strom / keř / kámen do dávky: stejná varianta modelu, poloha, natočení a měřítko jako dřív u samostatných uzlů.
func _batch(kind: String, x: int, z: int, seed_value: int) -> void:
	var model_name := kind
	if kind in ["tree", "autumn_tree", "conifer"]:
		model_name = "%s_%d" % [kind, seed_value % 3]
		tree_count += 1
	var sc := 0.72 + float(seed_value % 5) * 0.05
	var scale := Vector3.ONE * sc
	var offset := Vector3.ZERO
	var outer := x == 0 or z == 0 or x == map_size.x - 1 or z == map_size.y - 1
	if outer and not _style().begins_with("boss_"):
		var variation := posmod(x * 29 + z * 17, 13) / 12.0
		if kind == "rock_big":
			scale.y *= lerpf(0.65, 1.65, variation)
			scale.x *= lerpf(0.90, 1.16, variation)
		elif kind in ["tree", "autumn_tree", "conifer"]:
			scale *= lerpf(0.84, 1.32, variation)
		offset = Vector3(variation - 0.5, 0, 0.5 - variation) * 0.26
	if kind in ["tree", "autumn_tree"] and _near_walkway(x, z):
		# D-239: spodek koruny listnáče je zhruba ve výšce očí (1,15 m) – u cest v první osobě zakrýval výhled.
		# Stromy u cesty mají vyšší kmen (protažení na výšku), koruna začne nad hlavou hráče.
		scale.y *= WALKWAY_TREE_STRETCH
	var basis := Basis(Vector3.UP, deg_to_rad(float(seed_value % 360))).scaled(scale)
	var xf := Transform3D(basis, grounded(Vector3(x + 0.5, 0.0, z + 0.5) + offset))
	if kind in ROUND_RADIUS:
		xf = settle_round(xf, ROUND_RADIUS[kind] * sc)
	var chunk := _batch_cell(x, z)
	if not _batches.has(model_name):
		_batches[model_name] = {}
	if not _batches[model_name].has(chunk):
		_batches[model_name][chunk] = []
	_batches[model_name][chunk].append(xf)


## Z dávek udělá MultiMeshInstance3D – jeden na (model, část modelu, blok mapy), aby se mimo kameru nekreslily.
func _build_batches() -> void:
	for model_name in _batches:
		var parts: Array = _model_parts(model_name)
		for chunk in _batches[model_name]:
			var list: Array = _batches[model_name][chunk]
			for part in parts:
				var mmi := MultiMeshInstance3D.new()
				mmi.name = "Batch_%s_%d_%d" % [model_name, chunk.x, chunk.y]
				mmi.multimesh = _multimesh(part[0], list, part[1])
				var key := _detail_key(model_name)
				mmi.material_override = Visual.vanishing(part[2], key) if key != "" else part[2]
				mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				if key != "":
					mmi.add_to_group("batch_" + key)
					Visual.fit_batch(mmi, key)
				add_child(mmi)


## Dohled dávky (klíč z GraphicsDetail): drobnosti, porosty a ve světě stromy, které v dálce nahradí jednoduchý les.
func _detail_key(model_name: String) -> String:
	if model_name in SMALL_BATCHES:
		return "small"
	if model_name in FIELD_BATCHES:
		return "fields"
	return "trees" if in_world and TREE_KINDS.any(func(kind: String) -> bool: return model_name.begins_with(kind + "_")) else ""


## Části modelu pro dávky (mesh, poloha, materiál) – jednou na model, ne v každém bloku světa (D-223).
static var _parts_cache: Dictionary = {}
static func _model_parts(model_name: String) -> Array:
	Visual.lock.lock()
	var known: Variant = _parts_cache.get(model_name)
	Visual.lock.unlock()
	if known != null:
		return known
	var proto := Visual.model(model_name)
	var parts: Array = []
	for mi in proto.find_children("*", "MeshInstance3D", true, false):
		parts.append([mi.mesh, _relative_transform(proto, mi), mi.material_override])
	proto.free()
	Visual.lock.lock()
	_parts_cache[model_name] = parts
	Visual.lock.unlock()
	return parts


static func _relative_transform(root: Node3D, node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var n: Node = node
	while n != null and n != root:
		if n is Node3D:
			xf = (n as Node3D).transform * xf
		n = n.get_parent()
	return xf


# ------------------------------------------------------------------ D-223: království

## Stavební styl mapy ("" = původní modely).
func map_style() -> String:
	return str(MAP_STYLE.get(_style(), ""))


## Model ve stylu mapy, pokud existuje (castle_wall → castle_wall_river…).
func styled(model_name: String) -> String:
	var style := map_style()
	if style != "" and ResourceLoader.exists("res://assets/models/%s_%s.glb" % [model_name, style]):
		return "%s_%s" % [model_name, style]
	return model_name


## Vede před severní (−1) nebo jižní (1) průčelí městského domu ulice? Dvorek souseda ani zeď ulice nejsou.
func _opens_to_street(x: int, z: int, side: int) -> bool:
	return is_walkable(Vector2i(x, z + side * 2)) and ground_char(x, z + side * 2) in ["c", "s", "="]


## Mlýn stojí kolem (místní +X) k nejbližší vodě.
func _mill_rotation(x: int, z: int) -> float:
	for reach in range(1, 7):
		for side in BRIDGE_SIDES:
			if ground_char(x + side[0].x * reach, z + side[0].y * reach) == "~":
				return side[1]
	return street_rotation(x, z)


## Natočení domu průčelím do ulice: hledá cestu těsně za půdorysem 3×3 (jih, východ, západ, sever).
func street_rotation(x: int, z: int) -> float:
	var best := 0.0
	var best_score := -1
	for side in [[Vector2i(0, 1), 0.0], [Vector2i(1, 0), 90.0], [Vector2i(-1, 0), -90.0], [Vector2i(0, -1), 180.0]]:
		var dir: Vector2i = side[0]
		var score := 0
		for k in [2, 3]:
			if cell_char(x + dir.x * k, z + dir.y * k) in ["h", "#", "Q", "T", "Y", "A", "R"]:
				break      # dvorek souseda, hradba ani strom nejsou ulice
			var g := ground_char(x + dir.x * k, z + dir.y * k)
			score += 3 if g in ["c", "=", "s"] else (1 if g in ["p", "."] else 0)
		if score > best_score:
			best_score = score
			best = side[1]
	return best


## Statický model do dávky s libovolnou transformací (dům, hradba, pole…).
func batch_model(model_name: String, xf: Transform3D) -> void:
	var cell := _batch_cell(floori(xf.origin.x), floori(xf.origin.z))
	if not _batches.has(model_name):
		_batches[model_name] = {}
	if not _batches[model_name].has(cell):
		_batches[model_name][cell] = []
	_batches[model_name][cell].append(xf)


## Objekty království; true = umístěno (volající už nic dalšího nedělá).
func _place_kingdom(ch: String, kind: String, x: int, z: int, center: Vector3, seed_value: int) -> bool:
	var style := map_style()
	var model_name := ""
	var yaw := 0.0
	var scale := 1.0
	match kind:
		"khouse":
			model_name = "khouse_%s_%d" % [style if style != "" else "river", posmod(seed_value * 7 + x, 6)]
			yaw = street_rotation(x, z)
		"castle_wall", "tower":
			if style == "":
				return false
			model_name = styled(kind)
			if kind == "castle_wall" and (cell_char(x, z - 1) == "#" or cell_char(x, z + 1) == "#") \
					and cell_char(x - 1, z) != "#" and cell_char(x + 1, z) != "#":
				yaw = 90.0
		"gatehouse":
			model_name = "gatehouse_" + (style if style != "" else "river")
			yaw = gate_rotation(x, z)
		"grand_castle", "cathedral", "town_hall", "fountain", "statue":
			model_name = "%s_%s" % [kind, style if style in ["river", "slate", "white"] else "river"]
			if kind in ["fountain", "statue"] and style == "rural":
				model_name = kind + "_rural"
			yaw = _landmark_rotation(x, z, kind)
		"orchard_tree":
			model_name = "orchard_tree_%d" % (seed_value % 2)
			yaw = float(seed_value % 360)
			scale = 0.85 + float(seed_value % 4) * 0.08
		"crop_wheat", "crop_veg", "crop_vine", "hedge", "flowerbed", "windmill", "watermill", "barn":
			model_name = kind
			if kind == "crop_vine" and (ground_char(x - 1, z) == "\uE199" or ground_char(x + 1, z) == "\uE199") \
					and not (ground_char(x, z - 1) == "\uE199" or ground_char(x, z + 1) == "\uE199"):
				yaw = 90.0
			elif kind == "watermill":
				yaw = _mill_rotation(x, z)
			elif kind in ["windmill", "barn"]:
				yaw = street_rotation(x, z)
			elif kind == "hedge" and (cell_char(x, z - 1) == ch or cell_char(x, z + 1) == ch):
				yaw = 90.0
		_:
			if kind in ["fence", "low_wall", "haystack", "woodpile", "barrel", "crate", "bench"] and style != "":
				return _batch_simple(ch, kind, x, z, center, seed_value)
			return false
	var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)).scaled(Vector3.ONE * scale), grounded(center))
	if kind in SLOPE_FOLLOWERS:
		xf.basis = slope_basis(xf.origin, xf.basis)
	if kind in HOUSE_KINDS:
		xf.origin = house_base(xf.origin, deg_to_rad(yaw), BANK_RISE if kind == "watermill" else HOUSE_RISE)
	if kind in ARCH_BATCHED:
		batch_model(model_name, xf)
	else:
		var node := Visual.model(model_name)
		node.transform = xf
		add_child(node)
	if kind == "town_hall":
		_add_town_hall_colliders(xf, absf(posmod(int(yaw), 180) - 90.0) < 1.0)
	elif ch in BLOCKING:
		var size: Vector2 = COLLIDER.get(kind, Vector2(1, 1))
		if kind == "castle_wall" or kind == "tower":
			size = COLLIDER.get(kind, Vector2(1, 1))
		if absf(posmod(int(yaw), 180) - 90.0) < 1.0:
			size = Vector2(size.y, size.x)
		var height := 3.0 if kind not in ["grand_castle", "cathedral"] else 10.0
		_add_rooted_collider(xf.origin, Vector3(size.x, height, size.y))
	if kind == "grand_castle":
		for sx in [-10.0, 10.0]:   # nárožní věže přesahují půdorys (D-255)
			for sz in [-8.0, 8.0]:
				_add_rooted_collider(xf * Vector3(sx, 0.0, sz), Vector3(3.8, 10.0, 3.8))
	if kind == "gatehouse":
		# boční věže brány blokují, průchod uprostřed zůstává volný
		var across := Vector3(1, 0, 0) if absf(yaw) < 1.0 else Vector3(0, 0, 1)
		for side in [-1.0, 1.0]:
			_add_rooted_collider(xf.origin + across * 1.25 * side, Vector3(1.0, 4.0, 1.0))
	return true


## Radnice blokuje dům za podloubím, pilíře a zvýšenou podlahu. Pod oblouky se dá vejít (na sokl se vyskočí).
func _add_town_hall_colliders(xf: Transform3D, turned: bool) -> void:
	var parts: Array = [[Vector3(0, 0, -0.9), Vector3(7.0, 3.0, 3.2)], [Vector3(0, 0, 1.6), Vector3(7.0, 0.4, 1.8)]]
	for k in 6:
		parts.append([Vector3(-3.1 + k * 1.24, 0, 2.0), Vector3(0.42, 3.0, 0.42)])
	for part: Array in parts:
		var size: Vector3 = part[1]
		_add_rooted_collider(xf * (part[0] as Vector3), Vector3(size.z, size.y, size.x) if turned else size)


## Původní drobné objekty (plot, sud…) v mapách se stylem kreslené dávkově, se stejným natočením a kolizí.
## D-253: plot, nízká zídka, živý plot a záhon plodin jsou rovný pruh přes celé pole. Na svahu stály ve výšce středu, takže jeden konec
## visel ve vzduchu a druhý byl zapuštěný. Zkosení (svislé sloupky zůstanou svislé) je skloní s terénem:
## výška se mění s x a z přesně podle rozdílu terénu na okrajích pole.
const SLOPE_FOLLOWERS := ["fence", "low_wall", "hedge", "log", "flowerbed", "crop_wheat", "crop_veg", "crop_vine"]
## Kámen a keř: zkosení nejvýš ROUND_MAX_SHEAR (víc by z kamene udělalo placku), zbytek sklonu se dorovná
## zapuštěním podle nejnižšího místa pod obvodem – dolní okraj nikde nevisí. Poloměry podle tools/art/models.py.
const ROUND_RADIUS := {"rock": 0.35, "rock_big": 0.75, "bush": 0.45}
const ROUND_MAX_SHEAR := 0.5


func slope_basis(center: Vector3, basis: Basis) -> Basis:
	var sx := height_at(center.x + 0.5, center.z) - height_at(center.x - 0.5, center.z)
	var sz := height_at(center.x, center.z + 0.5) - height_at(center.x, center.z - 0.5)
	return Basis(Vector3(1, sx, 0), Vector3.UP, Vector3(0, sz, 1)) * basis


func settle_round(xf: Transform3D, radius: float) -> Transform3D:
	var c := xf.origin
	var cx := clampf(height_at(c.x + 0.5, c.z) - height_at(c.x - 0.5, c.z), -ROUND_MAX_SHEAR, ROUND_MAX_SHEAR)
	var cz := clampf(height_at(c.x, c.z + 0.5) - height_at(c.x, c.z - 0.5), -ROUND_MAX_SHEAR, ROUND_MAX_SHEAR)
	xf.basis = Basis(Vector3(1, cx, 0), Vector3.UP, Vector3(0, cz, 1)) * xf.basis
	var gap := 0.0
	for i in 8:
		var d := Vector2.RIGHT.rotated(i * TAU / 8.0) * radius
		gap = maxf(gap, c.y + d.x * cx + d.y * cz - height_at(c.x + d.x, c.z + d.y))
	xf.origin.y -= gap
	return xf


func _batch_simple(ch: String, kind: String, x: int, z: int, center: Vector3, seed_value: int) -> bool:
	var yaw := 0.0
	if kind == "fence" and (cell_char(x, z - 1) == "|" or cell_char(x, z + 1) == "|"):
		yaw = 90.0
	elif kind in ["haystack", "barrel"]:
		yaw = float(seed_value % 360)
	var basis := Basis(Vector3.UP, deg_to_rad(yaw))
	if kind in SLOPE_FOLLOWERS:
		basis = slope_basis(center, basis)
	var origin := grounded(center)
	if kind in PROP_FOOTPRINT:
		origin = footprint_base(origin, PROP_FOOTPRINT[kind])
	batch_model(kind, Transform3D(basis, origin))
	if ch in BLOCKING:
		if kind == "crate" or kind == "barrel":
			var width := 0.7 if kind == "crate" else 0.52
			_add_box_collider(grounded(center) + Vector3.UP * 0.35, Vector3(width, 0.7, width))
		else:
			var size: Vector2 = COLLIDER.get(kind, Vector2(1, 1))
			_add_rooted_collider(center, Vector3(size.x, 2.0, size.y))
	return true


## Velké stavby: průčelí k nejbližší dlážděné ploše (náměstí / ulice) ve vzdálenosti poloviny půdorysu.
func _landmark_rotation(x: int, z: int, kind: String) -> float:
	var reach: int = {"grand_castle": 10, "cathedral": 9, "town_hall": 3}.get(kind, 2)
	var best := 0.0
	var best_score := -1
	for side in [[Vector2i(0, 1), 0.0], [Vector2i(1, 0), 90.0], [Vector2i(-1, 0), -90.0], [Vector2i(0, -1), 180.0]]:
		var dir: Vector2i = side[0]
		var score := 0
		for k in range(reach, reach + 3):
			score += 1 if ground_char(x + dir.x * k, z + dir.y * k) in ["c", "s", "="] else 0
		if score > best_score:
			best_score = score
			best = side[1]
	return best


## D-223: výšky terénu z generátoru map (data/maps/<mapa>.heights): "CMH1", šířka+1, výška+1 (u16), pak int16 v cm.
## Hrady na kopcích, terasy a údolí řek navrhuje generátor; bez souboru zůstává dosavadní výpočet.
func _load_height_file() -> bool:
	var path := "res://data/maps/%s.heights" % _map_name
	if _map_name == "" or not FileAccess.file_exists(path):
		return false
	var data := FileAccess.get_file_as_bytes(path)
	if data.size() < 8 or data.slice(0, 4).get_string_from_ascii() != "CMH1":
		return false
	var w := data.decode_u16(4)
	var h := data.decode_u16(6)
	if w != map_size.x + 1 or h != map_size.y + 1 or data.size() < 8 + w * h * 2:
		push_warning("Výšky %s neodpovídají mapě (%dx%d)" % [path, w, h])
		return false
	_heights.resize(w * h)
	var raised := false
	for i in w * h:
		_heights[i] = data.decode_s16(8 + i * 2) / 100.0
		raised = raised or absf(_heights[i]) > 0.001
	if not raised:
		_heights.clear()
	return true
