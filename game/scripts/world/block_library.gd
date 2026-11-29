class_name BlockLibrary
extends RefCounted
## Kostky světa pro GridMap – generované z atlasu tools/art/tiles.py.
## Každý typ má texturu vršku a boku; MeshLibrary se staví za běhu (není co ukládat).

const ATLAS := "res://assets/textures/tiles_atlas.png"
const ATLAS_META := "res://assets/textures/tiles_atlas.json"

## id: [jméno, vršek, bok, výška kostky, průchozí?]
const BLOCKS := {
	0: ["grass", "grass_a", "grass_side", 1.0, true],
	1: ["grass_b", "grass_b", "grass_side", 1.0, true],
	2: ["flowers", "grass_flowers", "grass_side", 1.0, true],
	3: ["path", "dirt", "dirt", 1.0, true],
	4: ["cobble", "cobble", "wall_side", 1.0, true],
	5: ["stone_floor", "stone_floor", "wall_side", 1.0, true],
	6: ["wall", "stone_floor", "wall_side", 1.0, false],
	7: ["water", "water_0", "water_0", 0.8, false],
	8: ["planks", "planks", "planks", 1.0, true],
	9: ["sand", "sand", "sand", 1.0, true],
	10: ["code_stone", "code_stone", "code_stone", 1.0, false],
	11: ["roof", "roof", "roof", 1.0, false],
}

static var _library: MeshLibrary


static func id_of(block_name: String) -> int:
	for id in BLOCKS:
		if BLOCKS[id][0] == block_name:
			return id
	return -1


static func get_library() -> MeshLibrary:
	if _library:
		return _library
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ATLAS_META))
	var atlas: Texture2D = load(ATLAS)
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/toon_block.gdshader")
	material.set_shader_parameter("albedo_texture", atlas)
	var lib := MeshLibrary.new()
	var atlas_size := Vector2(atlas.get_width(), atlas.get_height())
	var tile: float = meta.tile_size
	for id in BLOCKS:
		var b: Array = BLOCKS[id]
		var top_uv := _tile_rect(meta, b[1], tile, atlas_size)
		var side_uv := _tile_rect(meta, b[2], tile, atlas_size)
		lib.create_item(id)
		lib.set_item_name(id, b[0])
		lib.set_item_mesh(id, build_block_mesh(top_uv, side_uv, b[3], material))
		var shape := BoxShape3D.new()
		var walkable: bool = b[4]
		# neprůchozí kostky (voda, zeď) mají vyšší kolizi, aby přes ně nešlo přejít
		shape.size = Vector3(1, 1.0 if walkable else 3.0, 1)
		var t := Transform3D(Basis(), Vector3(0, 0.0 if walkable else 1.0, 0))
		lib.set_item_shapes(id, [shape, t])
	_library = lib
	return lib


static func _tile_rect(meta: Dictionary, tile_name: String, tile: float, atlas_size: Vector2) -> Rect2:
	var cell: Array = meta.tiles[tile_name]
	return Rect2(Vector2(cell[0], cell[1]) * tile / atlas_size, Vector2(tile, tile) / atlas_size)


## Kostka 1×1 se středem v počátku; vršek v y = height - 0.5.
static func build_block_mesh(top: Rect2, side: Rect2, height: float, material: Material) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var y0 := -0.5
	var y1 := y0 + height
	# vršek
	_quad(st, Vector3(-0.5, y1, -0.5), Vector3(0.5, y1, -0.5), Vector3(0.5, y1, 0.5), Vector3(-0.5, y1, 0.5), Vector3.UP, top)
	# boky (u = podél stěny, v = shora dolů)
	_quad(st, Vector3(-0.5, y1, 0.5), Vector3(0.5, y1, 0.5), Vector3(0.5, y0, 0.5), Vector3(-0.5, y0, 0.5), Vector3.BACK, side)
	_quad(st, Vector3(0.5, y1, -0.5), Vector3(-0.5, y1, -0.5), Vector3(-0.5, y0, -0.5), Vector3(0.5, y0, -0.5), Vector3.FORWARD, side)
	_quad(st, Vector3(0.5, y1, 0.5), Vector3(0.5, y1, -0.5), Vector3(0.5, y0, -0.5), Vector3(0.5, y0, 0.5), Vector3.RIGHT, side)
	_quad(st, Vector3(-0.5, y1, -0.5), Vector3(-0.5, y1, 0.5), Vector3(-0.5, y0, 0.5), Vector3(-0.5, y0, -0.5), Vector3.LEFT, side)
	st.set_material(material)
	return st.commit()


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, uv: Rect2) -> void:
	var uv_a := uv.position
	var uv_b := uv.position + Vector2(uv.size.x, 0)
	var uv_c := uv.position + uv.size
	var uv_d := uv.position + Vector2(0, uv.size.y)
	for v in [[a, uv_a], [b, uv_b], [c, uv_c], [a, uv_a], [c, uv_c], [d, uv_d]]:
		st.set_normal(n)
		st.set_uv(v[1])
		st.add_vertex(v[0])
