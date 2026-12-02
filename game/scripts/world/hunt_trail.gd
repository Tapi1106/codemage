extends Node3D

const ACTIVE := "hunt_silver_wolf_active"
const COMPLETE := "hunt_silver_wolf_complete"
const CLUES := [
	["V trávě se leskne stříbrný chlup.", "A silver hair shines in the grass."],
	["Tráva v otisku tlapy je zmrzlá.", "The grass in the pawprint is frozen."],
	["Vlk je blízko. Připrav si kouzlo a uhni jeho výpadu.", "The wolf is close. Ready a spell and dodge its pounce."],
]

var game: Node
var _signs: Dictionary = {}
var _target: Enemy


class Sign extends Node3D:
	var trail: Node3D
	var index: int

	func prompt() -> String:
		var text := "Prozkoumat stopu" if Loc.language == "cs" else "Investigate the trail"
		return "[%s] %s" % [Controls.key_caption("interact"), text]

	func interact(_game: Node) -> void:
		trail.inspect(index)


func add_sign(index: int, pos: Vector3) -> void:
	var sign := Sign.new()
	sign.index = index
	sign.trail = self
	sign.position = pos
	add_child(sign)
	_signs[index] = sign
	var marker := Label3D.new()
	marker.text = "✦"
	marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	marker.font_size = 82
	marker.modulate = Color("#99dcf6")
	marker.outline_size = 12
	marker.pixel_size = 0.008
	marker.position.y = 0.65
	marker.visibility_range_end = 12.0
	sign.add_child(marker)
	_sync.call_deferred()


func _index() -> int:
	if not GameState.flags.has(ACTIVE) or GameState.flags.has(COMPLETE):
		return -1
	for i in CLUES.size():
		if not GameState.flags.has(_flag(i)):
			return i
	return CLUES.size()


func _flag(index: int) -> String:
	return "hunt_silver_wolf_clue_%d" % index


func _sync() -> void:
	var index := _index()
	for i in _signs:
		var sign: Node3D = _signs[i]
		sign.visible = i == index
		if sign.visible and not sign.is_in_group("interactable"):
			sign.add_to_group("interactable")
		elif not sign.visible and sign.is_in_group("interactable"):
			sign.remove_from_group("interactable")
	if index == CLUES.size() and _signs.has(2) and not is_instance_valid(_target):
		var pos: Vector3 = _signs[2].global_position
		var cell := Vector2i(floori(pos.x), floori(pos.z))
		var spawn_at := pos
		if game.world.is_walkable(cell + Vector2i.DOWN):
			spawn_at += Vector3.BACK
		_target = game.spawn_enemy("wolf", spawn_at, String.chr(0xE103))
		_target.config.name = "Stříbrný vlk" if Loc.language == "cs" else "Silver Wolf"
		_target._variant_label.text = _target.config.name
		_target.killed.connect(_complete)
	game._refresh_quest_map()


func inspect(index: int) -> void:
	if index != _index() or index < 0 or index >= CLUES.size():
		return
	GameState.flags.append(_flag(index))
	game.hud.log_message(CLUES[index][0 if Loc.language == "cs" else 1], "print")
	_sync()
	GameState.autosave()


func _complete(_enemy: Enemy) -> void:
	GameState.flags.append(COMPLETE)
	GameState.gold += 35
	game.hud.log_message("Stříbrný vlk poražen · +35 zl." if Loc.language == "cs" else "Silver Wolf defeated · +35 gold.", "print")
	_sync()
	GameState.autosave()


func route() -> Dictionary:
	var index := _index()
	if index < 0 or not _signs.has(mini(2, index)):
		return {}
	var cs := Loc.language == "cs"
	var detail := ("Zbývá porazit vlka u poslední stopy." if cs else "Defeat the wolf near the last clue.") if index == CLUES.size() else (
		"Prozkoumej stopu %d ze 3." if cs else "Investigate clue %d of 3.") % (index + 1)
	return {"position": _signs[mini(2, index)].position, "detail": detail, "title": "Lov: Stříbrný vlk" if cs else "Hunt: Silver Wolf"}
