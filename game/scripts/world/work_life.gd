extends Node3D
## Lidé při práci a veslice na vodě (D-277). Místa a trasy počítá tools/data/work_life.py nad hotovým světem.
## Ve hře stojí jen to, co je kolem hráče: každý pracující je jeden sprite s hotovou animací, bez kolize a bez
## vlastního _process. Poloha veslic se počítá z času, takže vzdálené plují dál, i když ve hře nejsou.

const DATA := "res://data/work_life.json"
const NEAR := 44.0
const GONE := 52.0
const LIMIT := [8, 14, 22]           ## nejvýš pracujících lidí podle kvality grafiky
const BOAT_NEAR := [75.0, 105.0, 120.0]
const BOAT_LIMIT := [2, 3, 4]
const EARSHOT := 13.0
const NAMES := {
	"woodcutter": ["Dřevorubec", "Woodcutter"], "smith": ["Kovářský tovaryš", "Journeyman smith"], "miner": ["Horník", "Miner"],
	"farmer": ["Sedlák", "Farmer"], "sweeper": ["Metařka", "Sweeper"], "cook": ["Kuchař", "Cook"], "bard": ["Potulný bard", "Wandering bard"],
	"carpenter": ["Truhlář", "Carpenter"], "fisher": ["Rybář", "Fisher"], "trainee": ["Učedník šermu", "Sword trainee"], "rower": ["Lodník", "Boatman"],
	"washer": ["Pradlena", "Washerwoman"], "baker": ["Pekař", "Baker"], "potter": ["Hrnčíř", "Potter"], "painter": ["Malíř", "Painter"],
	"weaver": ["Tkadlena", "Weaver"], "grinder": ["Brusič", "Knife grinder"], "shepherd": ["Pastýř", "Shepherd"], "milker": ["Dojička", "Milkmaid"],
	"gardener": ["Zahradník", "Gardener"], "mason": ["Kameník", "Stonemason"], "scribe": ["Písař", "Scribe"], "alchemist": ["Míchač lektvarů", "Potion mixer"],
	"archer": ["Lučištník", "Archer"], "juggler": ["Žonglér", "Juggler"], "wellman": ["Nosič vody", "Well keeper"], "beekeeper": ["Včelař", "Beekeeper"],
	"adept": ["Učeň magie", "Magic apprentice"], "loader": ["Skladník", "Loader"], "henwife": ["Slepičářka", "Hen keeper"],
}
## Zvuk úderu: [zvuk, hlasitost, výška]
const SOUNDS := {"woodcutter": ["hit", -13.0, 0.7], "smith": ["bell", -19.0, 1.9], "miner": ["impact_earth", -17.0, 1.5],
	"trainee": ["hit", -16.0, 1.1], "farmer": ["impact_earth", -22.0, 0.9],
	"mason": ["impact_earth", -18.0, 1.8], "archer": ["hit", -20.0, 1.5], "loader": ["hit", -22.0, 0.6]}

static var _data: Dictionary = {}
static var _frames: Dictionary = {}

var game: Node
var people: Dictionary = {}           ## {pořadí v datech: Worker}
var boats: Dictionary = {}            ## {pořadí v datech: RowedBoat}
var _check := 0.0
var _queue: Array = []


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


## [SpriteFrames, snímek úderu nebo −1]
static func frames_of(job: String) -> Array:
	if not _frames.has(job):
		var base := "res://assets/sprites/workers/" + job
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
		_frames[job] = [CharacterFrames.from_texture(load(base + ".png"), meta), int(meta.impact)]
	return _frames[job]


## Sprite pracující postavy: rámeček 104 × 80, střed těla je v bodě 46, země 4 body nad okrajem.
static func work_sprite(job: String) -> AnimatedSprite3D:
	var sprite := AnimatedSprite3D.new()
	sprite.sprite_frames = frames_of(job)[0]
	Visual.setup_sprite(sprite, 80, 4)
	return sprite


class Worker extends NpcFigure:
	var job := ""
	var look := Vector3.RIGHT
	var lines: Array = []
	var _line := 0
	var _impact := -1

	func _ready() -> void:
		var life := load("res://scripts/world/work_life.gd")
		add_child(Visual.blob_shadow(0.4))
		sprite = life.work_sprite(job)
		_impact = life.frames_of(job)[1]
		add_child(sprite)
		sprite.play("work_side")
		sprite.frame = randi() % sprite.sprite_frames.get_frame_count("work_side")
		sprite.speed_scale = randf_range(0.9, 1.1)
		sprite.frame_changed.connect(_on_frame)
		add_to_group("interactable")
		_add_name_label()
		face()
		set_process(false)

	## Na kterou stranu obrazovky pracuje; volá se dvakrát za sekundu, ne každý snímek.
	func face() -> void:
		var cam := get_viewport().get_camera_3d()
		if cam:
			sprite.flip_h = look.dot(cam.global_basis.x) < 0.0
			sprite.offset.x = -6.0 if sprite.flip_h else 6.0

	func _on_frame() -> void:
		if sprite.frame != _impact:
			return
		var player := get_tree().get_first_node_in_group("player") as Node3D
		if player == null or player.global_position.distance_to(global_position) > EARSHOT:
			return
		if SOUNDS.has(job):
			Audio.play_sfx_at(SOUNDS[job][0], global_position, SOUNDS[job][1], SOUNDS[job][2] * randf_range(0.94, 1.06))

	func prompt() -> String:
		return Loc.t("ui.interact_talk")

	func interact(in_game: Node) -> void:
		_line += 1
		in_game.hud.log_message("%s: %s" % [display_name, lines[_line % lines.size()][Loc.language]])
		Audio.play_sfx(DialogBox.voice_for("npc_smith"), -10.0, randf_range(0.92, 1.08))


func _process(delta: float) -> void:
	if not is_instance_valid(game) or not is_instance_valid(game.player):
		return
	_check -= delta
	if _check <= 0.0:
		_check = 0.5
		_update()
	elif not _queue.is_empty():           # nejvýš jeden člověk za snímek
		_add(_queue.pop_front())


func _update() -> void:
	var at: Vector3 = game.player.global_position - position      # souřadnice světa
	var here := Vector2(at.x, at.z)
	for index: int in people.keys():
		if Vector2(people[index].position.x, people[index].position.z).distance_to(here) > GONE:
			people[index].queue_free()
			people.erase(index)
		else:
			people[index].face()
	var quality := clampi(Settings.graphics_quality, 0, LIMIT.size() - 1)
	var wanted: Array = []
	var workers: Array = data().workers
	for index in workers.size():
		var spot: Array = workers[index].at
		if absf(spot[0] - here.x) < NEAR and absf(spot[1] - here.y) < NEAR and not people.has(index):
			var far := Vector2(spot[0], spot[1]).distance_to(here)
			if far < NEAR:
				wanted.append([far, index])
	wanted.sort()
	_queue = wanted.slice(0, maxi(0, LIMIT[quality] - people.size())).map(func(entry: Array) -> int: return entry[1])
	_update_boats(here, BOAT_NEAR[quality], BOAT_LIMIT[quality])


func _update_boats(here: Vector2, reach: float, most: int) -> void:
	var rows: Array = data().boats
	for index in rows.size():
		var pose := RowedBoat.pose_at(rows[index], index, Time.get_ticks_msec() / 1000.0)
		var far := Vector2(pose[0].x, pose[0].z).distance_to(here)
		if boats.has(index):
			if far > reach + 15.0:
				boats[index].queue_free()
				boats.erase(index)
		elif far < reach and boats.size() < most:
			var boat := RowedBoat.launch(rows[index], index)
			add_child(boat)
			boats[index] = boat


func _add(index: int) -> void:
	var record: Dictionary = data().workers[index]
	if people.has(index):
		return
	var who := Worker.new()
	who.job = record.job
	who.look = Vector3(record.look[0], 0.0, record.look[1])
	who.lines = data().talk[who.job]
	who.display_name = NAMES[who.job][0 if Loc.language == "cs" else 1]
	var local := Vector3(record.at[0] + 0.5, 0.0, record.at[1] + 0.5) + position
	who.position = game.world.grounded(local) - position
	add_child(who)
	people[index] = who
