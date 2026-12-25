class_name Boat
extends Node3D
## D-261: loď na vodě. Místo, natočení a kůl určuje generátor (tools/maps/harbours.py), model je z tools/art/boat_models.py.
## Houpe se jen model. Kolize uvázané lodi stojí, takže hráče na palubě nic neodhodí ani nezasekne. Loď s napnutou
## plachtou pomalu krouží po jezeře (course = poloměr) a hráče na palubě veze s sebou.

## druh → [okraj boku nad hladinou, plnost půdorysu, zbylá šířka přídě, zádě] – stejné hodnoty jako Hull v boat_models.py
const HULLS := {"boat_row": [0.44, 2.1, 0.0, 0.0], "boat_barge": [0.48, 4.5, 0.64, 0.7], "boat_fish": [0.52, 2.45, 0.05, 0.11],
	"boat_cog": [1.5, 2.55, 0.03, 0.03]}
const SAIL_SPEED := 0.45      ## m/s
const WALL := 0.08
const STATIONS := [-1.0, -0.86, -0.62, -0.3, 0.0, 0.3, 0.62, 0.86, 1.0]
const BOB := 0.022
const ROPE_COLOR := Color("#a88c5c")

static var _rope_material: StandardMaterial3D
static var _bows := {}        ## {model: bod na vazu přídě, ke kterému se váže lano}

var _hull: Node3D
var _phase := 0.0
var _sway := 1.0
var _course := 0.0
var _center := Vector3.ZERO


## record: záznam z world.harbour.json (souřadnice mapy v metrech, y = hladina).
static func build(record: Dictionary, boat: Boat = null) -> Boat:
	if boat == null:
		boat = Boat.new()
	var size: Array = record.size
	boat.name = "Boat_%d_%d" % [int(record.x), int(record.z)]
	boat.position = Vector3(record.x, record.y, record.z)
	boat.rotation.y = record.yaw
	boat._phase = fmod(float(record.x) * 1.7 + float(record.z) * 2.3, TAU)
	boat._sway = clampf(4.6 / float(size[0]), 0.35, 1.0)
	boat._hull = Visual.model("%s_%d" % [record.kind, int(record.variant)], false)
	boat.add_child(boat._hull)
	boat._course = float(record.get("course", 0.0))
	boat._center = boat.position
	boat._add_collision(str(record.kind), size)
	if boat._course > 0.0:
		boat._sail(0.0)
		boat._add_crew(str(record.kind), size)
		return boat
	var bow := bow_of(boat._hull, "%s_%d" % [record.kind, int(record.variant)])
	if record.has("post"):
		var post: Array = record.post
		var foot := Vector3(post[0], post[1], post[2])
		foot = (foot - boat.position).rotated(Vector3.UP, -boat.rotation.y)
		bow.x *= signf(foot.x)
		boat._add_rope(bow, foot, 0.12)
	else:
		boat._add_rope(bow, Vector3(0.0, -1.6, float(size[0]) * 0.5 + 2.2), 0.05)      # kotevní lano mizí pod hladinou
	return boat


## Terén posouvá počátek regionů, proto je střed okruhu v souřadnicích rodiče.
func place(origin: Vector3) -> void:
	position -= origin
	_center -= origin


## Lodníci na palubě plující lodi (D-277): kormidelník na zádi, na koze ještě hlídka na přídi.
func _add_crew(kind: String, size: Array) -> void:
	for along: float in ([-0.36, 0.3] if kind == "boat_cog" else [-0.34]):
		var sailor := AnimatedSprite3D.new()
		sailor.name = "Sailor"
		sailor.sprite_frames = CharacterFrames.load_frames("town_sailor")
		Visual.setup_sprite(sailor, 64, 2)
		sailor.position += Vector3(0.0, float(size[3]), float(size[0]) * along)
		_hull.add_child(sailor)
		sailor.play("idle_down")


func _physics_process(_delta: float) -> void:
	if _course > 0.0:
		_sail(Time.get_ticks_msec() / 1000.0 * SAIL_SPEED / _course)
	else:
		set_physics_process(false)


func _sail(angle: float) -> void:
	angle += _phase
	position = _center + Vector3(sin(angle), 0.0, cos(angle)) * _course
	rotation.y = angle + PI * 0.5


## Nejpřednější bod skutečného modelu nad hladinou (u prámu roh přídě), aby lano nikdy nekončilo ve vzduchu.
static func bow_of(hull: Node3D, model_name: String) -> Vector3:
	if not _bows.has(model_name):
		var best := Vector3(0.0, 0.0, -INF)
		for node: MeshInstance3D in hull.find_children("*", "MeshInstance3D", true, false):
			for i in node.mesh.get_surface_count():
				for v: Vector3 in node.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
					if v.y > 0.25 and v.z > best.z + 0.001:
						best = v
		_bows[model_name] = Vector3(absf(best.x), best.y - 0.04, best.z - 0.03)
	return _bows[model_name]


func _process(_delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0 + _phase * 3.0
	_hull.position.y = sin(t * 0.9 + _phase) * BOB
	_hull.rotation = Vector3(sin(t * 0.61 + _phase) * 0.010, 0.0, sin(t * 0.78) * 0.022) * _sway


## Dno a boky podle skutečného obrysu trupu: do veslice i prámu jde vlézt a stát uvnitř.
func _add_collision(kind: String, size: Array) -> void:
	var body: StaticBody3D = AnimatableBody3D.new() if _course > 0.0 else StaticBody3D.new()
	if body is AnimatableBody3D:
		body.sync_to_physics = false
	body.name = "Collision"
	body.collision_layer = 1
	add_child(body)
	var floor_points := PackedVector3Array()
	for s: float in STATIONS:
		for side: float in [-1.0, 1.0]:
			var p := side_point(kind, size, s, side)
			floor_points.append(Vector3(p.x, -float(size[2]) * (1.0 - 0.5 * s * s), p.z))
			floor_points.append(Vector3(p.x, float(size[3]), p.z))
	_add_convex(body, floor_points)
	var rail: float = HULLS[kind][0]
	if rail <= float(size[3]) + 0.05:
		return
	for i in STATIONS.size() - 1:
		for side: float in [-1.0, 1.0]:
			var points := PackedVector3Array()
			for s: float in [STATIONS[i], STATIONS[i + 1]]:
				var p := side_point(kind, size, s, side)
				for x: float in [p.x, p.x - side * WALL]:
					points.append(Vector3(x, float(size[3]) - 0.02, p.z))
					points.append(Vector3(x, rail, p.z))
			_add_convex(body, points)


## Bod okraje trupu: s = −1 záď … +1 příď.
static func side_point(kind: String, size: Array, s: float, side: float) -> Vector3:
	var hull: Array = HULLS[kind]
	var full := 1.0 - pow(absf(s), hull[1])
	var half: float = float(size[1]) * 0.5 * lerpf(full, 1.0, hull[2] if s > 0.0 else hull[3])
	return Vector3(side * maxf(0.05, half), 0.0, s * float(size[0]) * 0.5)


static func _add_convex(body: StaticBody3D, points: PackedVector3Array) -> void:
	var shape := ConvexPolygonShape3D.new()
	shape.points = points
	var node := CollisionShape3D.new()
	node.shape = shape
	body.add_child(node)


## Prověšené lano jako uzavřená trubka.
func _add_rope(from: Vector3, to: Vector3, sag: float) -> void:
	const PARTS := 8
	const SIDES := 5
	const RADIUS := 0.018
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings: Array[PackedVector3Array] = []
	var normals: Array[PackedVector3Array] = []
	var along := (to - from).normalized()
	var u := along.cross(Vector3.UP if absf(along.y) < 0.95 else Vector3.RIGHT).normalized()
	var v := u.cross(along)
	for i in PARTS + 1:
		var t := float(i) / PARTS
		var center := from.lerp(to, t) + Vector3.DOWN * sag * from.distance_to(to) * 4.0 * t * (1.0 - t)
		var ring := PackedVector3Array()
		var out := PackedVector3Array()
		for k in SIDES:
			var a := TAU * k / SIDES
			out.append(u * cos(a) + v * sin(a))
			ring.append(center + out[k] * RADIUS)
		rings.append(ring)
		normals.append(out)
	for i in PARTS:
		for k in SIDES:
			var n := (k + 1) % SIDES
			for corner: Vector2i in [Vector2i(i, k), Vector2i(i + 1, k), Vector2i(i + 1, n), Vector2i(i, k), Vector2i(i + 1, n), Vector2i(i, n)]:
				st.set_normal(normals[corner.x][corner.y])
				st.add_vertex(rings[corner.x][corner.y])
	var rope := MeshInstance3D.new()
	rope.name = "Rope"
	rope.mesh = st.commit()
	if _rope_material == null:
		_rope_material = StandardMaterial3D.new()
		_rope_material.albedo_color = ROPE_COLOR
		_rope_material.roughness = 1.0
	rope.material_override = _rope_material
	rope.visibility_range_end = 70.0
	add_child(rope)
