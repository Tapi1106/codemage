class_name Bridges
extends RefCounted
## D-256: most je jeden objekt (záznam v data/maps/<mapa>.bridges.json), ne dílky po polích. Tady se záznamy čtou,
## počítá se výška paluby a staví se model i kolize. Záznamy píše generátor map (tools/maps/crossings.py).

## druh → [díl pole, délka dílu, pilíř, opěra, výška zábradlí pro kolizi (0 = bez)]
const KINDS := {
	"ford": ["ford_stones", 2.0, "", "", 0.0],
	"log": ["bridge_log", 4.0, "", "", 0.0],
	"plank": ["bridge_plank", 3.0, "bridge_plank_pier", "", 0.85],
	"wood": ["bridge_wood", 4.0, "bridge_wood_pier", "bridge_wood_end", 0.9],
	"stone": ["bridge_stone", 6.0, "bridge_stone_pier", "bridge_stone_end", 0.75],
	"draw": ["bridge_draw", 4.0, "", "bridge_stone_end", 0.0],
	"jetty": ["jetty", 2.0, "jetty_pier", "", 0.0],      # molo: jen konec a stojí na břehu (D-261)
}
const DECK := 0.3        ## tloušťka paluby pro kolizi
const PIER := {"wood": Vector2(3.0, 0.4), "stone": Vector2(5.6, 1.2)}   ## kolize pilíře (napříč, podél)


## Záznamy mapy: Array slovníků s a, b jako Vector2 (souřadnice mapy v metrech).
static func read(map_name: String, file := "bridges") -> Array:
	var path := "res://data/maps/%s.%s.json" % [map_name, file]
	if map_name == "" or not FileAccess.file_exists(path):
		return []
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		push_warning("Mosty %s nejdou přečíst" % path)
		return []
	var list := []
	for r: Dictionary in data.get("bridges", []):
		if not KINDS.has(r.type):
			continue
		list.append({"id": str(r.id), "type": str(r.type), "a": Vector2(r.a[0], r.a[1]), "b": Vector2(r.b[0], r.b[1]),
			"width": float(r.width), "ha": float(r.ha), "hb": float(r.hb), "crown": float(r.crown), "spans": maxi(1, int(r.spans))})
	return list


## Pole mapy, nad kterými leží paluba: {Vector2i: záznam}. Zahrnuje i konce na břehu.
static func cells(list: Array) -> Dictionary:
	var out := {}
	for b: Dictionary in list:
		var r := bounds(b)
		for z in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				# úzké a šikmé mosty: stačí, když paluba zasahuje do pole
				if across(b, Vector2(x + 0.5, z + 0.5), 0.71) > -INF:
					out[Vector2i(x, z)] = b
	return out


static func bounds(b: Dictionary) -> Rect2i:
	var half: Vector2 = Vector2.ONE * (b.width * 0.5 + 1.0)
	var low: Vector2 = b.a.min(b.b) - half
	var high: Vector2 = b.a.max(b.b) + half
	var from := Vector2i(low.floor())
	return Rect2i(from, Vector2i(high.ceil()) - from)


## Poloha podél mostu 0–1, nebo −INF mimo palubu (margin = o kolik metrů smí bod přesahovat).
static func across(b: Dictionary, p: Vector2, margin := 0.0) -> float:
	var axis: Vector2 = b.b - b.a
	var length := axis.length()
	axis /= length
	var along: float = (p - b.a).dot(axis)
	if absf((p - b.a).cross(axis)) > b.width * 0.5 + margin or along < -margin or along > length + margin:
		return -INF
	return clampf(along / length, 0.0, 1.0)


## Výška paluby v místě t (lomená čára po polích mostu – stejná pro model i kolizi).
static func profile(b: Dictionary, t: float) -> float:
	var n: int = b.spans
	var k := minf(floorf(t * n), n - 1)
	return lerpf(_joint(b, k / n), _joint(b, (k + 1.0) / n), t * n - k)


static func _joint(b: Dictionary, t: float) -> float:
	# jediné pole: paluba je rovná a převýšení nese opěra, jinak by se střed nad vodou ztratil
	return lerpf(b.ha, b.hb, t) + b.crown * 4.0 * t * (1.0 - t)


## Výška paluby v bodě mapy, −INF mimo most.
static func deck(lookup: Dictionary, x: float, z: float) -> float:
	var b: Variant = lookup.get(Vector2i(floori(x), floori(z)))
	if b == null:
		return -INF
	var t := across(b, Vector2(x, z), 0.05)
	return -INF if t == -INF else profile(b, t)


## Nejbližší bod paluby mostu aspoň 0,4 m od jejího okraje (uložená pozice na hraně by jinak spadla do vody).
static func onto_deck(b: Dictionary, p: Vector2) -> Vector2:
	var axis: Vector2 = (b.b - b.a).normalized()
	var along := clampf((p - b.a).dot(axis), 0.4, b.a.distance_to(b.b) - 0.4)
	var off := clampf((p - b.a).dot(axis.orthogonal()), -b.width * 0.5 + 0.4, b.width * 0.5 - 0.4)
	return b.a + axis * along + axis.orthogonal() * off


## Celý most (model a kolize) v souřadnicích mapy.
static func build(b: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "Bridge_" + str(b.id)
	var kind: Array = KINDS[b.type]
	var body := StaticBody3D.new()
	body.name = "Collision"
	body.collision_layer = 1
	root.add_child(body)
	var axis: Vector2 = b.b - b.a
	var length := axis.length()
	axis /= length
	var side := Vector3(axis.y, 0.0, -axis.x)     # místní X (napravo od směru a → b)
	var n: int = b.spans
	var points: Array[Vector3] = []
	for i in n + 1:
		var p: Vector2 = b.a.lerp(b.b, float(i) / n)
		points.append(Vector3(p.x, _joint(b, float(i) / n), p.y))
	for i in n:
		var from := points[i]
		var to := points[i + 1]
		var span := Visual.model(kind[0], false)
		# zkosení místo rotace: zábradlí a pilíře zůstanou svislé
		span.transform = Transform3D(Basis(side, Vector3.UP, (to - from) / float(kind[1])), (from + to) * 0.5)
		root.add_child(span)
		_prism(body, from, to, side * b.width * 0.5, Vector3.ZERO, -DECK, 0.0)
		if kind[4] > 0.0:
			for s in ([-1.0] if b.type == "plank" else [-1.0, 1.0]):      # lávka má zábradlí jen na jedné straně
				var rail: float = b.width * 0.5 + (0.0 if b.type == "plank" else 0.1)
				_prism(body, from, to, side * (0.08 if b.type == "plank" else 0.12), side * s * rail, -DECK, kind[4])
		if b.type == "stone":
			_haunch(body, from, to, side)
			_haunch(body, to, from, side)
	if kind[2] != "":
		for i in range(1, n + (1 if b.type == "jetty" else 0)):
			var pier := Visual.model(kind[2], false)
			pier.transform = Transform3D(Basis(side, Vector3.UP, Vector3(axis.x, 0, axis.y)), points[i])
			root.add_child(pier)
			if PIER.has(b.type):
				var size: Vector2 = PIER[b.type]
				var shape := BoxShape3D.new()
				shape.size = Vector3(size.x, 5.0, size.y)
				_add_shape(body, shape, pier.transform.translated_local(Vector3(0, -3.0, 0)))
	if kind[3] != "":
		for s in [-1.0, 1.0]:
			var end := Visual.model(kind[3], false)
			var out: Vector3 = Vector3(axis.x, 0, axis.y) * s
			end.transform = Transform3D(Basis(side * s, Vector3.UP, out), points[0] if s < 0.0 else points[n])
			root.add_child(end)
			if b.type == "stone":      # parapet pokračuje na opěru
				var foot := points[0] if s < 0.0 else points[n]
				for r in [-1.0, 1.0]:
					_prism(body, foot, foot + out * 2.0, side * 0.12, side * r * (b.width * 0.5 + 0.1), -DECK, kind[4])
	return root


## Pata klenby u pilíře: spodek oblouku klesá od −0,75 do −2,2 m pod palubu, uprostřed zůstává volný průjezd.
static func _haunch(body: StaticBody3D, foot: Vector3, far: Vector3, side: Vector3) -> void:
	var shape := ConvexPolygonShape3D.new()
	var points := PackedVector3Array()
	var inner := foot.lerp(far, 0.22)
	for s in [-2.35, 2.35]:
		points.append(foot + side * s + Vector3.DOWN * DECK)
		points.append(foot + side * s + Vector3.DOWN * 2.2)
		points.append(inner + side * s + Vector3.DOWN * DECK)
		points.append(inner + side * s + Vector3.DOWN * 0.75)
	shape.points = points
	_add_shape(body, shape, Transform3D.IDENTITY)


## Zkosený kvádr mezi dvěma body osy: poloviční šířka half, posun offset, od výšky low do high.
static func _prism(body: StaticBody3D, from: Vector3, to: Vector3, half: Vector3, offset: Vector3, low: float, high: float) -> void:
	var shape := ConvexPolygonShape3D.new()
	var points := PackedVector3Array()
	for p in [from + offset, to + offset]:
		for s in [-1.0, 1.0]:
			points.append(p + half * s + Vector3.UP * low)
			points.append(p + half * s + Vector3.UP * high)
	shape.points = points
	_add_shape(body, shape, Transform3D.IDENTITY)


static func _add_shape(body: StaticBody3D, shape: Shape3D, xf: Transform3D) -> void:
	var owner := body.create_shape_owner(body)
	body.shape_owner_add_shape(owner, shape)
	body.shape_owner_set_transform(owner, xf)
