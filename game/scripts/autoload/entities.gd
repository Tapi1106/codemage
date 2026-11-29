extends Node
## Registr herních objektů: přiděluje celočíselná ID, přes která kouzla v C++ odkazují
## na Mage / Enemy / Target (Enemy* = ID, 0 = nullptr).

const WORLD_ID := 1

var _next_id := 100
var _by_id: Dictionary = {}


func register(node: Node) -> int:
	if node.has_meta("entity_id"):
		return node.get_meta("entity_id")
	var id := _next_id
	_next_id += 1
	_by_id[id] = node
	node.set_meta("entity_id", id)
	node.tree_exiting.connect(func(): _by_id.erase(id), CONNECT_ONE_SHOT)
	return id


func get_entity(id: int) -> Node:
	var n = _by_id.get(id)
	return n if is_instance_valid(n) else null


func id_of(node: Node) -> int:
	return node.get_meta("entity_id", 0) if node else 0


func clear() -> void:
	_by_id.clear()
