class_name GridWorld
extends GridMap
## Svět z textové mapy. Každý znak = sloupec kostek; zdi/obelisky jsou vyšší.
##
##   .  tráva      ,  tráva B     *  květiny     =  cesta      c  dlažba
##   s  kamenná podlaha          #  zeď (2)      ~  voda       p  prkna
##   w  nízká zeď (u kamery – nezakrývá scénu)
##   T  strom   I  sloup   t  pochodeň   G  boss   S/b/U nepřátelé
##   _  písek      o  kódový obelisk (3)         R  střecha (3)
##   @  start hráče (tráva)      (mezera = nic)

const LEGEND := {
	".": ["grass", 0], ",": ["grass_b", 0], "*": ["flowers", 0], "=": ["path", 0],
	"c": ["cobble", 0], "s": ["stone_floor", 0], "#": ["wall", 3], "w": ["wall", 0], "~": ["water", 0],
	"p": ["planks", 0], "_": ["sand", 0], "o": ["code_stone", 3], "R": ["roof", 3],
	"@": ["grass", 0], "S": ["grass", 0], "b": ["grass", 0], "U": ["grass", 0],
	"G": ["stone_floor", 0], "T": ["grass", 0], "I": ["stone_floor", 0], "t": ["grass", 0],
}
const PROPS := {"T": "tree", "I": "pillar", "t": "torch"}
const SPAWNS := {"S": "slime", "b": "bug", "U": "slime_blue"}

var player_start := Vector3.ZERO
var spawns: Array = []      ## [{kind, pos}]
var boss_spawn := Vector3.INF
var torch_energy := 2.2   ## ve dne slabší, v noci/dungeonu silnější
var map_size := Vector2i.ZERO


func _init() -> void:
	cell_size = Vector3.ONE
	cell_center_y = true
	mesh_library = BlockLibrary.get_library()


## Načte mapu z textu. Řádky = osa Z (dolů = +Z), sloupce = osa X.
func load_text(text: String) -> void:
	clear()
	spawns.clear()
	for c in get_children():
		c.queue_free()
	boss_spawn = Vector3.INF
	var rows := text.replace("\r", "").strip_edges(false, true).split("\n")
	var width := 0
	for z in rows.size():
		var row: String = rows[z]
		width = maxi(width, row.length())
		for x in row.length():
			var ch := row[x]
			if not LEGEND.has(ch):
				continue
			var entry: Array = LEGEND[ch]
			var id := BlockLibrary.id_of(entry[0])
			# podlaha: kostka v y = -1 (vršek v y = 0)
			set_cell_item(Vector3i(x, -1, z), id)
			for h in int(entry[1]):
				set_cell_item(Vector3i(x, h, z), id)
			if PROPS.has(ch):
				_add_prop(PROPS[ch], Vector3(x + 0.5, 0.0, z + 0.5), x * 31 + z)
			if SPAWNS.has(ch):
				spawns.append({"kind": SPAWNS[ch], "pos": Vector3(x + 0.5, 0.0, z + 0.5)})
			if ch == "G":
				boss_spawn = Vector3(x + 0.5, 0.0, z + 0.5)
			if ch == "@":
				player_start = Vector3(x + 0.5, 0.0, z + 0.5)
	map_size = Vector2i(width, rows.size())


func _add_prop(kind: String, pos: Vector3, seed_value: int) -> void:
	var node: Node3D
	match kind:
		"tree": node = Props.make_tree(seed_value)
		"pillar": node = Props.make_pillar()
		"torch": node = Props.make_torch(torch_energy)
	node.position = pos
	add_child(node)


func load_file(path: String) -> void:
	load_text(FileAccess.get_file_as_string(path))


func is_walkable(cell: Vector2i) -> bool:
	var id := get_cell_item(Vector3i(cell.x, -1, cell.y))
	if id == INVALID_CELL_ITEM:
		return false
	return BlockLibrary.BLOCKS[id][4] and get_cell_item(Vector3i(cell.x, 0, cell.y)) == INVALID_CELL_ITEM
