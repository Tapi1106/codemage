extends Node3D
## Obyvatelé měst (D-273). V datech (data/towns.json, dělá je tools/data/town_life.py) má každý domov a povolání;
## ve hře jsou jen lidé kolem hráče. Chodí po ulicích, zastavují se a na oslovení odpoví krátkou větou.

const NEAR := 40.0
const GONE := 48.0
const LIMIT := [12, 24, 36]           ## nejvýš lidí najednou podle kvality grafiky
const ROAM := 12                      ## jak daleko od domova chodí (polí)
const SPEED := 1.15
const STREET := ["=", "c", "s"]
const SPRITES := {
	"folk": ["town_man", "town_woman", "town_maid", "town_old", "town_porter", "town_scholar", "npc_villager", "npc_baker", "npc_messenger"],
	"guard": ["npc_guard", "npc_guard", "npc_knight"], "monk": ["npc_monk"], "seller": ["town_woman", "town_farmer", "npc_merchant", "town_maid"],
	"farmer": ["town_farmer", "town_farmer", "npc_villager"], "noble": ["town_noble", "town_lady"],
}
const NAMES := {
	"folk": ["Měšťan", "Townsperson"], "guard": ["Městská stráž", "Town guard"], "monk": ["Mnich", "Monk"], "seller": ["Trhovec", "Stallkeeper"],
	"farmer": ["Sedlák", "Farmer"], "noble": ["Pán z hradu", "Castle noble"],
	"town_woman": ["Měšťanka", "Townswoman"], "town_maid": ["Služebná", "Maid"], "town_old": ["Stařec", "Old man"], "town_porter": ["Nosič", "Porter"],
	"town_scholar": ["Písař", "Scribe"], "npc_baker": ["Pekař", "Baker"], "npc_messenger": ["Posel", "Messenger"], "town_lady": ["Dáma z hradu", "Castle lady"],
	"npc_villager": ["Měšťanka", "Townswoman"],
}
const STANDING := ["guard", "seller"]

static var _data: Dictionary = {}

var game: Node
var homes: Array = []
var people: Dictionary = {}           ## {číslo domova: Townsperson}
var _check := 0.0
var _queue: Array = []


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string("res://data/towns.json"))
	return _data


## Jeden obyvatel. Vypadá a mluví vždy stejně, podle svého domova.
class Townsperson extends NpcFigure:
	const REPLY := 4.0

	var world: GridWorld
	var job := "folk"
	var home := Vector2i.ZERO
	var lines: Array = []
	var _cell := Vector2i.ZERO
	var _next := Vector2i.ZERO
	var _heading := Vector2i.ZERO
	var _rest := 0.0
	var _rnd := RandomNumberGenerator.new()
	var _line := 0
	var _anim := ""
	var _look := 0.0

	func _ready() -> void:
		_rnd.seed = hash([home, "chůze"])
		_rest = _rnd.randf_range(0.0, 4.0)
		_line = _rnd.randi_range(0, 99)
		_cell = home
		_next = home
		super()
		npc_type = ""
		remove_from_group("npcs")     # nejsou to postavy z příběhu, na mapě značku nemají

	func prompt() -> String:
		return Loc.t("ui.interact_talk")

	func interact(in_game: Node) -> void:
		_rest = REPLY
		_line += 1
		in_game.hud.log_message("%s: %s" % [display_name, lines[_line % lines.size()][Loc.language]])
		Audio.play_sfx(DialogBox.voice_for(sprite_name), -10.0, _rnd.randf_range(0.92, 1.08))

	func _process(delta: float) -> void:
		var player := get_tree().get_first_node_in_group("player") as Node3D
		var cam := get_viewport().get_camera_3d()
		if player == null or cam == null:
			return
		var to_player := player.global_position - global_position
		if to_player.length() < 2.0:      # nechodí hráči skrz a otočí se k němu
			_show("idle", to_player, cam)
			return
		if _rest > 0.0:
			_rest -= delta
			_show("idle", Vector3.ZERO, cam)
			return
		if _cell == _next:
			_choose_way()
			return
		var goal := Vector3(_next.x + 0.5, 0.0, _next.y + 0.5)
		var way := Vector3(goal.x - position.x, 0.0, goal.z - position.z)
		var step := SPEED * delta
		if way.length() <= step:
			position = world.grounded(goal)
			_cell = _next
			if _rnd.randf() < 0.06:
				_rest = _rnd.randf_range(2.0, 7.0)
			return
		position = world.grounded(position + way.normalized() * step)
		_show("walk", way, cam)

	## Další pole ulice: nejčastěji rovně, zpátky jen ze slepé uličky.
	func _choose_way() -> void:
		var ways: Array[Vector2i] = []
		for side: Vector2i in [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]:
			var to := _cell + side
			if side != -_heading and world.cell_char(to.x, to.y) in STREET and world.is_walkable(to) and absi(to.x - home.x) <= ROAM and absi(to.y - home.y) <= ROAM:
				ways.append(side)
		if job in STANDING or (ways.is_empty() and _heading == Vector2i.ZERO):
			_rest = _rnd.randf_range(3.0, 9.0)
			return
		if ways.is_empty():
			_heading = -_heading
		elif not _heading in ways or _rnd.randf() < 0.2:
			_heading = ways[_rnd.randi_range(0, ways.size() - 1)]
		var target := _cell + _heading
		if world.is_walkable(target):
			_next = target
		else:
			_heading = Vector2i.ZERO
			_rest = 2.0

	func _show(what: String, toward: Vector3, cam: Camera3D) -> void:
		_look -= get_process_delta_time()
		if _look > 0.0 and _anim.begins_with(what):
			return
		_look = 0.15
		var side := ["down", false] if toward == Vector3.ZERO else facing_from(toward, cam.global_basis)
		sprite.flip_h = side[1]
		var anim := "%s_%s" % [what, side[0]]
		if anim != _anim:
			_anim = anim
			sprite.play(anim)


static func lines_for(job: String, town: String) -> Array:
	var talk: Dictionary = data().talk
	return talk.get(job, []) + talk.get(town, []) + (talk.any if job in ["folk", "seller", "farmer"] else [])


func _process(delta: float) -> void:
	if not is_instance_valid(game) or not is_instance_valid(game.player):
		return
	_check -= delta
	if _check <= 0.0:
		_check = 0.5
		_update()
	if not _queue.is_empty():             # nejvýš jeden člověk za snímek
		_add(_queue.pop_front())


func _update() -> void:
	var here := Vector2(game.player.global_position.x, game.player.global_position.z)
	for index: int in people.keys():
		var at: Vector3 = people[index].global_position
		if Vector2(at.x, at.z).distance_to(here) > GONE:
			people[index].queue_free()
			people.erase(index)
	var wanted: Array = []
	for index in homes.size():
		if not people.has(index):
			var far := Vector2(homes[index].cell[0], homes[index].cell[1]).distance_to(here)
			if far < NEAR:
				wanted.append([far, index])
	wanted.sort()
	var room: int = LIMIT[clampi(Settings.graphics_quality, 0, LIMIT.size() - 1)] - people.size()
	_queue = wanted.slice(0, maxi(0, room)).map(func(entry: Array) -> int: return entry[1])


func _add(index: int) -> void:
	var home: Dictionary = homes[index]
	var who := Townsperson.new()
	who.home = Vector2i(int(home.cell[0]), int(home.cell[1]))
	who.job = home.job
	who.world = game.world
	who.lines = lines_for(who.job, home.get("town", game.map_path.get_file().get_basename()))
	var looks: Array = SPRITES[who.job]
	who.sprite_name = looks[hash([who.home, "podoba"]) % looks.size()]
	var title: Array = NAMES[who.sprite_name] if who.job in ["folk", "noble"] and NAMES.has(who.sprite_name) else NAMES[who.job]
	who.display_name = title[0 if Loc.language == "cs" else 1]
	who.position = game.world.grounded(Vector3(who.home.x + 0.5, 0.0, who.home.y + 0.5))
	add_child(who)
	people[index] = who
