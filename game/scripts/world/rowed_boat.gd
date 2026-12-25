class_name RowedBoat
extends Boat
## Veslice s lodníkem (D-277): pluje tam a zpátky po trase z data/work_life.json, na koncích si odpočine a otočí se.
## Poloha závisí jen na čase. Hráč se na ní může svézt, paluba ho veze s sebou jako plachetnice.

const SPEED := 1.1               ## m/s
const TURN := 6.0                ## s na otočení na konci trasy
const STROKE := 2.0              ## s na jeden záběr
const LOCK := Vector3(0.7, 0.56, -0.46)      ## vidlice vesla na okrajníku

static var _lengths: Dictionary = {}

var _route: Dictionary = {}
var _index := 0
var _oars: Array[Node3D] = []
var _rower: AnimatedSprite3D
var _look := 0.0


static func launch(route: Dictionary, index: int) -> RowedBoat:
	var boat := RowedBoat.new()
	boat._route = route
	boat._index = index
	var pose := pose_at(route, index, Time.get_ticks_msec() / 1000.0)
	Boat.build({"kind": "boat_row", "variant": int(route.variant) + 3, "x": pose[0].x, "y": pose[0].y, "z": pose[0].z, "yaw": pose[1],
		"size": [4.6, 1.5, 0.28, 0.12], "course": 1.0}, boat)
	return boat


## Ujeté vzdálenosti v bodech trasy.
static func _marks(route: Dictionary, index: int) -> PackedFloat32Array:
	if not _lengths.has(index):
		var marks := PackedFloat32Array([0.0])
		for i in range(1, route.path.size()):
			var a: Array = route.path[i - 1]
			var b: Array = route.path[i]
			marks.append(marks[-1] + Vector2(b[0] - a[0], b[2] - a[2]).length())
		_lengths[index] = marks
	return _lengths[index]


static func _point(route: Dictionary, marks: PackedFloat32Array, along: float) -> Vector3:
	var i := clampi(marks.bsearch(along), 1, marks.size() - 1)
	var a: Array = route.path[i - 1]
	var b: Array = route.path[i]
	var t := clampf((along - marks[i - 1]) / maxf(0.01, marks[i] - marks[i - 1]), 0.0, 1.0)
	return Vector3(a[0], a[1], a[2]).lerp(Vector3(b[0], b[1], b[2]), t)


## [poloha ve světě, natočení, vesluje?] v daném čase.
static func pose_at(route: Dictionary, index: int, seconds: float) -> Array:
	var marks := _marks(route, index)
	var total := marks[-1]
	var trip := total / SPEED
	var t := fposmod(seconds + index * 37.0, 2.0 * (trip + TURN))
	var back := t >= trip + TURN
	if back:
		t -= trip + TURN
	var gone := minf(t / trip, 1.0)
	var along := lerpf(gone, smoothstep(0.0, 1.0, gone), 0.25) * total      # rozjezd a dojezd
	if back:
		along = total - along
	var ahead := _point(route, marks, minf(total, along + 1.5)) - _point(route, marks, maxf(0.0, along - 1.5))
	var yaw := atan2(ahead.x, ahead.z) + (PI if back else 0.0)
	if t > trip:
		yaw += PI * smoothstep(0.0, 1.0, (t - trip) / TURN)
	return [_point(route, marks, along), yaw, t <= trip]


func _add_crew(_kind: String, _size: Array) -> void:
	_rower = load("res://scripts/world/work_life.gd").work_sprite("rower")
	_rower.position += Vector3(0.0, 0.0, -0.05)
	_hull.add_child(_rower)
	_rower.speed_scale = _rower.sprite_frames.get_frame_count("work_down") / (_rower.sprite_frames.get_animation_speed("work_down") * STROKE)
	_rower.play("work_down")
	for side: float in [-1.0, 1.0]:
		var lock := Node3D.new()
		lock.position = Vector3(LOCK.x * side, LOCK.y, LOCK.z)
		lock.scale.x = side
		lock.add_child(Visual.model("boat_oar", false))
		_hull.add_child(lock)
		_oars.append(lock)


func _physics_process(_delta: float) -> void:
	_sail(0.0)


func _sail(_angle: float) -> void:
	var pose := pose_at(_route, _index, Time.get_ticks_msec() / 1000.0)
	position = pose[0]
	rotation.y = pose[1]


func _process(delta: float) -> void:
	super(delta)
	var turn := TAU * Time.get_ticks_msec() / 1000.0 / STROKE
	for lock in _oars:       # list vepředu do vody, dozadu tahem, zpátky vzduchem
		var side := signf(lock.position.x)
		lock.rotation = Vector3(0.0, sin(turn) * 0.42 * side, (-0.27 + maxf(0.0, -cos(turn)) * 0.22) * side)
	_look -= delta
	if _look > 0.0:
		return
	_look = 0.25
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var face := NpcFigure.facing_from(-global_basis.z, cam.global_basis)      # veslař sedí zády ke směru plavby
	if _rower.animation != "work_" + face[0]:
		var frame := _rower.frame
		_rower.play("work_" + face[0])
		_rower.frame = frame
	_rower.flip_h = face[0] == "side" and face[1]
	_rower.offset.x = -6.0 if _rower.flip_h else 6.0
