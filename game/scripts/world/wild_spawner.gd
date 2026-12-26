extends Node
## Monstra v divočině (D-270). Světa je 2 × 2 km a ručně rozmístěné smečky stojí jen kolem silnic, proto se
## krajina zalidňuje sama: je rozdělená na políčka CELL × CELL m a každé má podle svých souřadnic pevně dáno,
## jestli v něm smečka žije, kde stojí a z koho je. Ve hře jsou jen políčka kolem hráče, ostatní nic nestojí.
## Zabití členové smečky se pamatují i přes přechod mezi regiony a vrátí se až po RESPAWN_MINUTES.

const Bestiary = preload("res://scripts/systems/bestiary.gd")
const CELL := 24
const NEAR := 26.0               ## blíž k hráči se nikdo neobjeví
const FAR := 74.0
const GONE := 82.0
const PACK_CHANCE := 0.68
const NEW_CELLS := 5              ## kolik neznámých políček se nejvýš prohlédne najednou
const RESPAWN_MINUTES := 8.0
const LIMIT := [26, 36, 40]      ## nejvýš živých monster z divočiny podle kvality grafiky
const TOWN_MARGIN := 10.0
const HAMLET_RADIUS := 34.0
const PLACE_RADIUS := 13.0       ## poklady, úkoly a smečky, které už v krajině stojí
const HOUSES := ["", "H", "J", "V", "h", "", "", "", "O", "M"]
const ROAD := ["=", "c", "s", "B", "p"]

## Koho kde potkáš: [druh, síla 1–6, největší smečka]. Síla roste s pořadím nejbližšího regionu v příběhu.
const BASE_BIOMES := {
	"meadow": [["slime", 1, 4], ["bug", 1, 3], ["boar", 1, 2], ["snake", 1, 2], ["goblin", 1, 3], ["mantis", 2, 2],
		["bandit", 2, 3], ["harpy", 2, 2], ["wolf", 2, 3], ["armor", 3, 1], ["ogre", 4, 1]],
	"forest": [["spider", 1, 3], ["mushroom", 1, 3], ["boar", 1, 3], ["goblin", 1, 3], ["bat", 1, 3], ["bug", 1, 3], ["wolf", 2, 4],
		["treant", 2, 2], ["mantis", 2, 2], ["bandit", 2, 3], ["wisp", 2, 2], ["bear", 3, 1], ["ogre", 4, 1]],
	"mountain": [["bat", 1, 3], ["spider", 1, 2], ["slime_blue", 1, 3], ["goblin", 1, 2], ["harpy", 2, 3], ["wolf", 2, 4], ["skeleton", 2, 3],
		["gargoyle", 3, 2], ["bear", 3, 2], ["golem", 4, 1], ["yeti", 4, 2], ["ogre", 4, 1]],
	"shore": [["crab", 1, 3], ["toad", 1, 3], ["slime_blue", 1, 4], ["snake", 1, 2], ["bat", 1, 2], ["wisp", 2, 2], ["harpy", 2, 2]],
	"sand": [["crab", 1, 3], ["snake", 1, 3], ["bug", 1, 3], ["scorpion", 2, 3], ["salamander", 3, 1], ["mimic", 4, 1]],
	"swamp": [["toad", 1, 4], ["mushroom", 1, 3], ["snake", 1, 3], ["slime", 1, 4], ["wisp", 2, 3], ["treant", 2, 2], ["ghost", 3, 2]],
	"dark": [["bat", 1, 4], ["spider", 1, 3], ["skeleton", 2, 4], ["wisp", 2, 2], ["ghost", 3, 3], ["armor", 3, 2], ["gargoyle", 3, 2],
		["eyeball", 3, 2], ["mimic", 4, 1]],
	"fire": [["bug", 1, 3], ["imp", 2, 3], ["scorpion", 2, 2], ["salamander", 3, 3], ["armor", 3, 1], ["golem", 4, 1]],
}
## Totéž i s druhy z data/monsters/species.json (D-279), ty mají svou krajinu a sílu zapsanou u sebe.
static var BIOMES: Dictionary = _biomes()
## Kraje s vlastní náladou: v jejich okolí se k obyvatelům krajiny přidají i tihle.
const MOOD := {"swamp": "swamp", "abyss": "dark", "citadel": "dark", "tower": "dark", "core": "fire", "compiler_gate": "sand", "headers_city": "sand",
	"warehouses": "fire", "memory_forge": "fire", "court": "dark", "tool_workshop": "fire", "academy": "sand", "council_hall": "dark"}

## Domácí monstrum každé oblasti (D-274): [druh, největší smečka]. Jinde ho nepotkáš a s příběhem jsou silnější.
const NATIVES := {"village": ["mole", 3], "forest": ["stag", 3], "mountains": ["ram", 3], "city": ["rat_king", 3], "swamp": ["croc", 2],
	"abyss": ["angler", 3], "citadel": ["dark_rider", 2], "tower": ["tome", 3], "core": ["prism", 2], "compiler_gate": ["gear_strider", 2],
	"headers_city": ["gryphon", 2], "warehouses": ["crate_golem", 2], "memory_forge": ["forge_brute", 2], "court": ["headsman", 2],
	"tool_workshop": ["saw_hound", 3], "academy": ["jar_brain", 2], "council_hall": ["triwyrm", 1]}
const NATIVE_CHANCE := 0.3

static var _killed: Dictionary = {}       ## {[políčko, člen]: čas návratu v ms}

var game: Node
var packs: Dictionary = {}                ## {políčko: [Enemy]}
var _queue: Array = []
var _check := 0.0
var _limit := 36


static func _biomes() -> Dictionary:
	var all: Dictionary = BASE_BIOMES.duplicate(true)
	var species := Enemy.species()        # ne Enemy.KINDS: ty nemusí být při načítání skriptu ještě složené
	for kind: String in species:
		for biome: String in species[kind].homes:
			all[biome].append([kind, species[kind].tier, species[kind].pack])
	return all


static func forget() -> void:
	_killed.clear()


static func cell_of(at: Vector2) -> Vector2i:
	return Vector2i(floori(at.x / CELL), floori(at.y / CELL))


## Nejvyšší síla monster u regionu podle jeho pořadí v příběhu (Vesnice jen slabá, nejsilnější až u Soudu a dál).
static func strength(sector_index: int) -> int:
	return 1 if sector_index <= 0 else 2 if sector_index == 1 else 3 if sector_index <= 5 else 4 if sector_index <= 9 else 5 if sector_index <= 12 else 6


static func biome_at(x: int, z: int) -> String:
	var water := 0
	var rock := 0
	var trees := 0
	var sand := 0
	var mud := 0
	for dz in range(-8, 9, 4):
		for dx in range(-8, 9, 4):
			match WorldTerrain.tile_at(x + dx, z + dz):
				"~": water += 1
				"R", "r": rock += 1
				"T", "Y", "A", "d", "k", "L": trees += 1
				"_": sand += 1
				"m": mud += 1
	if mud >= 5:
		return "swamp"
	if sand >= 8:
		return "sand"
	if water >= 4:
		return "shore"
	if rock >= 5 or WorldTerrain.height(x, z) > 108.0:
		return "mountain"
	return "forest" if trees >= 11 else "meadow"


## Smí tu stát monstrum? Souřadnice světa.
static func is_free(x: int, z: int) -> bool:
	var tile := WorldTerrain.tile_at(x, z)
	return tile != " " and not GridWorld._blocks.has(tile) and not tile in ROAD and tile != "X" and tile != "$"


## Klidné místo: město, osada, dům, silnice nebo místo, kde už něco stojí.
static func is_peaceful(x: int, z: int) -> bool:
	for sector: Dictionary in WorldTerrain.sectors():
		if WorldTerrain.distance_to_sector(sector, x, z) < TOWN_MARGIN:
			return true
	for hamlet: Array in WorldTerrain.meta.get("hamlets", []):
		if Vector2(x - float(hamlet[0]), z - float(hamlet[1])).length() < HAMLET_RADIUS:
			return true
	for place: Dictionary in WorldTerrain.meta.get("wild", []):
		if Vector2(x - float(place.pos[0]), z - float(place.pos[1])).length() < PLACE_RADIUS:
			return true
	for dz in range(-12, 13, 3):
		for dx in range(-12, 13, 3):
			if WorldTerrain.tile_at(x + dx, z + dz) in HOUSES:
				return true
	for dz in range(-3, 4):
		for dx in range(-3, 4):
			if WorldTerrain.tile_at(x + dx, z + dz) in ROAD:
				return true
	return false


## Smečka políčka: [{kind, variant, pos: Vector2 světa, id}], prázdné pole = nikdo tu nežije. Vždy stejná.
static func pack_of(cell: Vector2i) -> Array:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = hash([cell.x, cell.y, "divočina"])
	if rnd.randf() > PACK_CHANCE:
		return []
	var center := Vector2i.MIN
	for attempt in 6:
		var spot := cell * CELL + Vector2i(rnd.randi_range(3, CELL - 4), rnd.randi_range(3, CELL - 4))
		if is_free(spot.x, spot.y) and not is_peaceful(spot.x, spot.y):
			center = spot
			break
	if center == Vector2i.MIN:
		return []
	var index := WorldTerrain.sector_index_at(center.x, center.y)
	var sector: Dictionary = WorldTerrain.sectors()[index]
	var biome := biome_at(center.x, center.y)
	if MOOD.has(sector.name) and rnd.randf() < 0.5 and WorldTerrain.distance_to_sector(sector, center.x, center.y) < 260.0:
		biome = MOOD[sector.name]
	var top := strength(index)
	var pool: Array = []
	for entry: Array in BIOMES[biome]:        # druhy, které hráč v dřívějších oblastech nemohl potkat, jsou častější
		for ticket in clampi(int(entry[1]) - top + 4, 1, 4) if int(entry[1]) <= top else 0:
			pool.append(entry)
	var pick: Array = pool[rnd.randi() % pool.size()]
	var native := rnd.randf() < NATIVE_CHANCE
	if native:
		pick = [NATIVES[sector.name][0], 0, NATIVES[sector.name][1]]
	var pack: Array = []
	for i in rnd.randi_range(1 if int(pick[2]) < 3 else 2, int(pick[2])):
		for attempt in 5:
			var at := Vector2(center) + Vector2(0.5, 0.5)
			if i > 0:
				at += Vector2.from_angle(rnd.randf() * TAU) * rnd.randf_range(1.6, 4.0)
			if not is_free(floori(at.x), floori(at.y)):
				continue
			pack.append({"kind": pick[0], "variant": "" if native else _variant(str(pick[0]), index, rnd), "grade": 0 if native else index, "story": index, "pos": at, "id": [cell, i]})
			break
	return pack


## Čím dál v příběhu, tím častěji a silnější podoba (Kanec Trní, Vlk Obsidiánu…).
static func _variant(kind: String, sector_index: int, rnd: RandomNumberGenerator) -> String:
	if rnd.randf() > clampf(float(sector_index) * 0.05, 0.0, 0.45):
		return ""
	var looks: Array = Bestiary.of_family(kind).filter(func(look: Dictionary) -> bool: return int(look.rank) <= sector_index / 5)
	return "" if looks.is_empty() else str(looks[rnd.randi() % looks.size()].marker)


func _process(delta: float) -> void:
	if not is_instance_valid(game) or not is_instance_valid(game.player) or not is_instance_valid(game.terrain):
		return
	_check -= delta
	if _check <= 0.0:
		_check = 0.5
		_update()
	if not _queue.is_empty():        # nejvýš jedno monstrum za snímek, aby se hra nezadrhla
		_spawn(_queue.pop_front())


func alive() -> int:
	var count := 0
	for pack: Array in packs.values():
		count += pack.size()
	return count


func player_spot() -> Vector2:
	var at: Vector3 = game.player.global_position + game.sector_origin
	return Vector2(at.x, at.z)


func _update() -> void:
	_limit = LIMIT[clampi(Settings.graphics_quality, 0, LIMIT.size() - 1)]
	var here := player_spot()
	for cell: Vector2i in packs.keys():
		var pack: Array = packs[cell].filter(func(e: Variant) -> bool: return is_instance_valid(e) and e.is_alive())
		if (Vector2(cell) + Vector2(0.5, 0.5)).distance_to(here / CELL) * CELL > GONE:
			for e: Enemy in pack.duplicate():
				if e.state != Enemy.State.CHASE and e.state != Enemy.State.ATTACK:
					pack.erase(e)
					e.queue_free()
			if pack.is_empty():
				packs.erase(cell)
				continue
		packs[cell] = pack
	if not _queue.is_empty():
		return
	var middle := cell_of(here)
	var reach := ceili(FAR / CELL)
	var room := _limit - alive()
	var wanted: Array = []
	for dz in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			var cell := middle + Vector2i(dx, dz)
			if not packs.has(cell):
				wanted.append(cell)
	wanted.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return (a - middle).length_squared() < (b - middle).length_squared())
	var fresh := NEW_CELLS
	for cell: Vector2i in wanted:
		if room <= 0:
			return
		if not _packs_seen.has(cell):
			if fresh == 0:
				_check = 0.05
				return
			fresh -= 1
		var pack := _cached_pack(cell)
		if pack.is_empty():
			continue
		var distance := here.distance_to(pack[0].pos)
		if distance < NEAR or distance > FAR or not game.terrain.chunks.has(WorldTerrain.chunk_of(Vector3(pack[0].pos.x, 0, pack[0].pos.y))):
			continue
		for member: Dictionary in pack:
			if int(_killed.get(member.id, 0)) <= Time.get_ticks_msec():
				_queue.append(member)
				room -= 1


var _packs_seen: Dictionary = {}
func _cached_pack(cell: Vector2i) -> Array:
	if not _packs_seen.has(cell):
		if _packs_seen.size() > 400:
			_packs_seen.clear()
		_packs_seen[cell] = pack_of(cell)
	return _packs_seen[cell]


func _spawn(member: Dictionary) -> void:
	var e := Enemy.new()
	e.kind = member.kind
	e.variant = member.variant
	e.grade = member.grade
	e.story = member.story
	e.name = "wild_%d_%d_%d" % [member.id[0].x, member.id[0].y, member.id[1]]
	e.target = game.player           # ví o hráči hned, takže v dálce rovnou odpočívá
	var at: Vector3 = Vector3(member.pos.x, 0.0, member.pos.y) - game.sector_origin
	e.position = game.world.grounded(at, 0.05)
	e.killed.connect(_on_killed.bind(member.id))
	game.world.get_parent().add_child(e)
	packs.get_or_add(member.id[0], []).append(e)


func _on_killed(_enemy: Enemy, id: Array) -> void:
	_killed[id] = Time.get_ticks_msec() + int(RESPAWN_MINUTES * 60000.0)
