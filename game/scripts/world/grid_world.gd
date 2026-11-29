class_name GridWorld
extends Node3D
## Úroveň z textové mapy (1 znak = 1 políčko 1×1 m). Terén je low-poly mesh s barvami
## a jemnou zrnitostí, objekty jsou generované modely (tools/art/models.py) – D-021.
##
## Terén:   .  tráva   ,  tráva B   *  květiny   =  cesta   c  dlažba   s  kamenná podlaha
##          _  písek   p  prkna     ~  voda      (mezera) nic
## Objekty: #  zeď     w  nízká zeď I  sloup     T  strom   A  podzimní strom   k  keř
##          r  kámen   n  lavička   L  lampa     x  bedna   o  obelisk   t  pochodeň
##          H  domek (střed), h  půdorys domku (neprůchozí, bez modelu)
## Postavy: @  hráč    G  boss      S/U  slime   b  brouk

const GROUND := {
	".": ["grass", "#6b7a34"], ",": ["grass", "#76823a"], "*": ["grass", "#6b7a34"], "=": ["path", "#8f7352"],
	"c": ["plaza", "#7f7f92"], "s": ["plaza", "#8e8ea2"], "_": ["sand", "#d6b98a"], "p": ["planks", "#9c6a46"],
	"~": ["water", "#3a8fd6"],
}
const OBJECTS := {
	"#": "wall", "w": "low_wall", "I": "pillar", "T": "tree", "A": "autumn_tree", "k": "bush", "r": "rock",
	"n": "bench", "L": "lamp", "x": "crate", "o": "obelisk", "t": "torch", "H": "house",
}
## podklad pod objekty a postavami
const UNDER := {"#": "s", "w": "s", "I": "s", "o": "s", "n": "=", "L": "=", "H": "_", "h": "_", "G": "s", "t": "."}
const BLOCKING := ["#", "w", "I", "T", "A", "o", "H", "h", "~", "x", "r", "L"]
const SPAWNS := {"S": "slime", "b": "bug", "U": "slime_blue"}
const WATER_DEPTH := 0.35

var player_start := Vector3.ZERO
var spawns: Array = []          ## [{kind, pos}]
var boss_spawn := Vector3.INF
var torch_energy := 2.2
var map_size := Vector2i.ZERO
var _rows: PackedStringArray = []
var _body: StaticBody3D


func load_file(path: String) -> void:
	load_text(FileAccess.get_file_as_string(path))


func load_text(text: String) -> void:
	for c in get_children():
		c.queue_free()
	spawns.clear()
	boss_spawn = Vector3.INF
	_rows = text.replace("\r", "").strip_edges(false, true).split("\n")
	var width := 0
	for r in _rows:
		width = maxi(width, r.length())
	map_size = Vector2i(width, _rows.size())
	_body = StaticBody3D.new()
	_body.name = "Collision"
	_body.collision_layer = 1
	add_child(_body)
	_build_ground()
	for z in _rows.size():
		for x in _rows[z].length():
			_place(_rows[z][x], x, z)
	_add_box_collider(Vector3(width / 2.0, -0.5, _rows.size() / 2.0), Vector3(width + 2, 1.0, _rows.size() + 2))


func cell_char(x: int, z: int) -> String:
	if z < 0 or z >= _rows.size() or x < 0 or x >= _rows[z].length():
		return " "
	return _rows[z][x]


func ground_char(x: int, z: int) -> String:
	var ch := cell_char(x, z)
	if GROUND.has(ch):
		return ch
	if ch == " ":
		return " "
	return UNDER.get(ch, ".")


func is_walkable(cell: Vector2i) -> bool:
	var ch := cell_char(cell.x, cell.y)
	return ch != " " and not ch in BLOCKING


# ---------------------------------------------------------------- terén

func _build_ground() -> void:
	var tools := {}
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 1234
	for z in _rows.size():
		for x in _rows[z].length():
			var g := ground_char(x, z)
			if g == " ":
				continue
			var info: Array = GROUND[g]
			var kind: String = info[0]
			if not tools.has(kind):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				tools[kind] = st
			var col := Color(info[1])
			var jitter := rnd.randf_range(-0.012, 0.012)
			col = Color(col.r + jitter, col.g + jitter, col.b + jitter * 0.5)
			if g == "*":
				col = col.lerp(Color("#e8d25a"), 0.12)
			var y := -WATER_DEPTH if kind == "water" else 0.0
			_quad(tools[kind], Vector3(x, y, z), Vector3(x + 1, y, z), Vector3(x + 1, y, z + 1), Vector3(x, y, z + 1), Vector3.UP, col)
			if kind == "water":
				_water_banks(tools, x, z, rnd)
			if g == "*" and rnd.randf() < 0.7:
				_flowers(x, z, rnd)
	var patterns := {"grass": 0, "path": 0, "plaza": 1, "sand": 0, "planks": 2, "water": 3}
	var noise := {"grass": 0.32, "path": 0.14, "plaza": 0.06, "sand": 0.10, "planks": 0.06, "water": 0.05}
	_grass_tufts(rnd)
	for kind in tools:
		var st: SurfaceTool = tools[kind]
		var mi := MeshInstance3D.new()
		mi.name = "Ground_" + kind
		mi.mesh = st.commit()
		mi.material_override = Visual.world_material(patterns[kind], noise[kind], Color(0.25, 0.2, 0.35, 0.25))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)


## Trsy trávy (MultiMesh) – nízké trojúhelníkové stébla s tmavou patou a světlou špičkou.
func _grass_tufts(rnd: RandomNumberGenerator) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dark := Color("#3f4d1e").srgb_to_linear()
	var light := Color("#a7b04a").srgb_to_linear()
	for i in 5:
		var a := float(i) / 5.0 * TAU
		var base := Vector3(cos(a), 0, sin(a)) * 0.05
		var side := Vector3(-sin(a), 0, cos(a)) * 0.035
		var tip := base * 2.4 + Vector3(0, 0.22 + 0.06 * (i % 2), 0)
		for v in [[base - side, dark], [tip, light], [base + side, dark], [base + side, dark], [tip, light], [base - side, dark]]:
			st.set_color(v[1])
			st.set_normal(Vector3.UP)
			st.add_vertex(v[0])
	var mesh := st.commit()
	var positions: Array[Transform3D] = []
	for z in _rows.size():
		for x in _rows[z].length():
			var g := ground_char(x, z)
			if g == " " or GROUND[g][0] != "grass" or cell_char(x, z) != g:
				continue
			for j in rnd.randi_range(2, 5):
				var t := Transform3D(Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3.ONE * rnd.randf_range(0.7, 1.3)),
					Vector3(x + rnd.randf(), 0.0, z + rnd.randf()))
				positions.append(t)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = positions.size()
	for i in positions.size():
		mm.set_instance_transform(i, positions[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "GrassTufts"
	mmi.multimesh = mm
	mmi.material_override = Visual.world_material(0, 0.0)
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mmi)


func _water_banks(tools: Dictionary, x: int, z: int, _rnd: RandomNumberGenerator) -> void:
	# svislé břehy tam, kde voda sousedí se souší
	var bank := Color("#7d6a4e")
	if not tools.has("path"):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools["path"] = st
	var st2: SurfaceTool = tools["path"]
	var y0 := -WATER_DEPTH
	# pořadí vrcholů: vlevo nahoře → vpravo nahoře (při pohledu zvenku), Godot = po směru hodin
	for d in [[Vector2i(0, -1), Vector3(x, 0, z), Vector3(x + 1, 0, z), Vector3.BACK],
			[Vector2i(0, 1), Vector3(x + 1, 0, z + 1), Vector3(x, 0, z + 1), Vector3.FORWARD],
			[Vector2i(-1, 0), Vector3(x, 0, z + 1), Vector3(x, 0, z), Vector3.RIGHT],
			[Vector2i(1, 0), Vector3(x + 1, 0, z), Vector3(x + 1, 0, z + 1), Vector3.LEFT]]:
		var n: Vector2i = d[0]
		if ground_char(x + n.x, z + n.y) == "~":
			continue
		var a: Vector3 = d[1]
		var b: Vector3 = d[2]
		_quad(st2, a, b, b + Vector3(0, y0, 0), a + Vector3(0, y0, 0), d[3], bank)


func _flowers(x: int, z: int, rnd: RandomNumberGenerator) -> void:
	var colors := [Color("#ffd15c"), Color("#e590e6"), Color("#f4f1ea"), Color("#f28c6b")]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 4:
		var p := Vector3(x + rnd.randf_range(0.15, 0.85), 0.01, z + rnd.randf_range(0.15, 0.85))
		var c: Color = colors[rnd.randi() % colors.size()]
		var s := 0.06
		_quad(st, p + Vector3(-s, 0.06, -s), p + Vector3(s, 0.06, -s), p + Vector3(s, 0.06, s), p + Vector3(-s, 0.06, s), Vector3.UP, c)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = Visual.world_material(0, 0.0)
	add_child(mi)


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
	var lin := col.srgb_to_linear()   # barvy vrcholů jsou v lineárním prostoru
	for v in [a, b, c, a, c, d]:
		st.set_color(lin)
		st.set_normal(n)
		st.add_vertex(v)


# ---------------------------------------------------------------- objekty

func _place(ch: String, x: int, z: int) -> void:
	var center := Vector3(x + 0.5, 0.0, z + 0.5)
	if ch == "@":
		player_start = center
	elif ch == "G":
		boss_spawn = center
	elif SPAWNS.has(ch):
		spawns.append({"kind": SPAWNS[ch], "pos": center})
	if ch == "~":
		_add_box_collider(center + Vector3(0, 1.0, 0), Vector3(1, 2.0, 1))
	if not OBJECTS.has(ch):
		return
	var kind: String = OBJECTS[ch]
	var seed_value := x * 31 + z * 17
	var node: Node3D
	match kind:
		"tree":
			node = Visual.model("tree_%d" % (seed_value % 3))
			node.add_to_group("trees")
		"autumn_tree":
			node = Visual.model("autumn_tree_%d" % (seed_value % 3))
			node.add_to_group("trees")
		"house":
			node = Visual.model("house_%d" % (seed_value % 3))
		"torch":
			node = _torch()
		_:
			node = Visual.model(kind)
	node.position = center
	if kind in ["tree", "autumn_tree", "rock", "bush"]:
		node.rotation_degrees.y = float(seed_value % 360)
		var s := 0.9 + float(seed_value % 5) * 0.05
		node.scale = Vector3(s, s, s)
	add_child(node)
	if ch in BLOCKING:
		var size := Vector3(3, 3, 3) if kind == "house" else (Vector3(0.6, 2, 0.6) if kind in ["tree", "autumn_tree", "pillar", "lamp"] else Vector3(1, 2, 1))
		_add_box_collider(center + Vector3(0, 1.0, 0), size)


func _torch() -> Node3D:
	var t := Visual.model("torch")
	t.name = "Torch"
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", 8.0)
	var tex: Texture2D = load("res://assets/sprites/effects/flame.png")
	for i in 4:
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * 8, 0, 8, 12)
		frames.add_frame("default", at)
	var flame := AnimatedSprite3D.new()
	flame.sprite_frames = frames
	flame.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	flame.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	flame.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	flame.pixel_size = Visual.SPRITE_PIXEL * 1.5
	flame.shaded = false
	flame.position.y = 1.55
	flame.play()
	t.add_child(flame)
	var light := OmniLight3D.new()
	light.light_color = Color("#ffb14e")
	light.light_energy = torch_energy
	light.omni_range = 5.0
	light.omni_attenuation = 1.4
	light.position.y = 1.7
	light.shadow_enabled = false
	light.set_script(load("res://scripts/world/flicker.gd"))
	t.add_child(light)
	return t


func _add_box_collider(pos: Vector3, size: Vector3) -> void:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.position = pos
	_body.add_child(shape)
