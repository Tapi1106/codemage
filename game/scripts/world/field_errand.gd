extends "res://scripts/world/field_site.gd"
## D-269: druhy polních úkolů, které mají jen příběhy dalších jazyků.
## gather: najít věci kolem místa (každá může mít vlastní zprávu), defend: ubránit místo proti vlnám, riddle: hádanka z kódu.

const REACH := 6            ## kam až od cíle leží věci a chodí nepřátelé
const WAVE_PAUSE := 1.8


## Jedna hledaná věc.
class Piece extends Node3D:
	var errand: Node

	func _ready() -> void:
		add_to_group("interactable")

	func prompt() -> String:
		return errand.piece_prompt()

	func interact(_game: Node) -> void:
		errand.take(self)


var _pieces: Array[Piece] = []
var _foes: Array[Enemy] = []
var _spots: Array[Vector3] = []


func _ready() -> void:
	match quest.action:
		"defend":
			_add_model(quest.object)
		"riddle":
			_add_person("Pocestný", "Traveller", Vector3.ZERO, "npc_villager", Quests.RIDDLE + quest.id)
			_mage.add_to_group("interactable")
	super()


static func handles(action: String) -> bool:
	return action in ["gather", "defend", "riddle"]


func _refresh(id: String, state: String) -> void:
	if quest.action == "gather" and id == quest.id and state == "active" and _pieces.is_empty():
		_lay_pieces()


func _caption() -> String:
	if quest.action != "defend" or not _living().is_empty():
		return ""
	return "%s (%d/%d)" % [quest.prompt[Loc.language], _done(), quest.waves.size()]


func interact(_game: Node) -> void:
	if quest.action == "defend" and Quests.state(quest.id) == "active" and _living().is_empty():
		_next_wave()


func _done() -> int:
	return int(Quests.progress.get(quest.id, 0))


## Volná místa kolem cíle, ke kterým se od něj dá dojít, od nejbližších a s rozestupem.
func _around(count: int, nearest: int) -> Array[Vector3]:
	var start := _cell()
	var seen := {start: 0}
	var queue: Array[Vector2i] = [start]
	var free: Array[Vector2i] = []
	while not queue.is_empty():
		var at: Vector2i = queue.pop_front()
		if seen[at] >= nearest:
			free.append(at)
		for side in [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]:
			var next: Vector2i = at + side
			if not seen.has(next) and seen[at] < REACH and game.world.is_walkable(next):
				seen[next] = seen[at] + 1
				queue.append(next)
	var random := RandomNumberGenerator.new()
	random.seed = hash(quest.id)
	var chosen: Array[Vector2i] = []
	for apart in [3.0, 2.0, 1.0, 0.0]:
		var pool := free.duplicate()
		while chosen.size() < count and not pool.is_empty():
			var cell: Vector2i = pool.pop_at(random.randi_range(0, pool.size() - 1))
			if chosen.all(func(other): return Vector2(other - cell).length() >= apart) and not cell in chosen:
				chosen.append(cell)
	var places: Array[Vector3] = []
	for i in count:
		places.append(game.world.grounded(center([chosen[i].x, chosen[i].y]) if i < chosen.size() else position))
	return places


# ---------------------------------------------------------------- hledání

func _lay_pieces() -> void:
	var count := int(quest.count)
	var places := _around(count, 2)
	for i in range(_done(), count):
		var piece := Piece.new()
		piece.errand = self
		piece.position = places[i] - position
		piece.rotation.y = i * 1.9
		add_child(piece)
		piece.add_child(Visual.model(quest.object))
		_pieces.append(piece)


func piece_prompt() -> String:
	if Quests.state(quest.id) != "active":
		return ""
	return "[%s] %s (%d/%d)" % [Controls.key_caption("interact"), quest.prompt[Loc.language], _done(), int(quest.count)]


func take(piece: Piece) -> void:
	if Quests.state(quest.id) != "active" or piece.is_queued_for_deletion():
		return
	var notes: Array = quest.get("notes", [])
	if _done() < notes.size():
		game.hud.log_message(notes[_done()][Loc.language])
	_pieces.erase(piece)
	piece.queue_free()
	Audio.play_sfx("coin")
	Quests.field_clear_guard(quest.id, int(quest.count))
	if Quests.state(quest.id) == "ready":
		game.hud.log_message(_own_text("found", "To je všechno. Vrať se pro odměnu.", "That is everything. Return for your reward."))


# ---------------------------------------------------------------- obrana

func _living() -> Array:
	_foes = _foes.filter(func(foe): return is_instance_valid(foe) and foe.is_alive())
	return _foes


func _next_wave() -> void:
	var wave: Dictionary = quest.waves[_done()]
	if _spots.is_empty():
		_spots = _around(8, 3)
	game.hud.log_message(("Vlna %d z %d!" if Loc.language == "cs" else "Wave %d of %d!") % [_done() + 1, quest.waves.size()], "warning")
	for i in int(wave.count):
		var foe: Enemy = game.spawn_enemy(wave.enemy, _spots[i % _spots.size()])
		foe.target = game.player
		foe.killed.connect(_foe_down)
		_foes.append(foe)


func _foe_down(foe: Enemy) -> void:
	_foes.erase(foe)
	if Quests.state(quest.id) != "active" or not _living().is_empty():
		return
	Quests.field_clear_guard(quest.id, quest.waves.size())
	if Quests.state(quest.id) == "ready":
		game.hud.log_message(_own_text("found", "Místo je ubráněné. Vrať se pro odměnu.", "The place is safe. Return for your reward."))
		return
	await get_tree().create_timer(WAVE_PAUSE).timeout
	if is_inside_tree() and Quests.state(quest.id) == "active" and _living().is_empty():
		_next_wave()
