extends Node3D
## D-152: noční světluška. Z nory putuje přes noční oblast do svého hnízda a nechává za sebou světelnou
## stopu (stopy se rozsvítí, když jimi proletí, a pomalu hasnou). Hráč ji může stopovat; v hnízdě najde
## Svitek vědění a zlato. Stopa je vidět jen z blízka (do ~12 m), takže ji opravdu musíš sledovat.

const SPEED := 2.6
var game: Node
var world: GridWorld
var den := Vector3.ZERO
var nest := Vector3.ZERO
var path: PackedVector3Array = PackedVector3Array()
var _steps: Array[MeshInstance3D] = []
var _glow: Array[float] = []
var _wisp: Node3D
var _t := 0.0
var _key := ""
var _nest_node: Node3D
var _hint_shown := false


func _ready() -> void:
	add_to_group("wisp_trails")
	_key = "wisp_nest:%s" % GameState.region_scene
	path = find_path(world, den, nest)
	_build_den()
	_build_nest()
	if path.size() < 2:
		return
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = Color("#e6fdff")
	var quad := PlaneMesh.new()
	quad.size = Vector2(0.38, 0.52)
	for i in range(1, path.size() - 1, 2):
		var step := MeshInstance3D.new()
		step.mesh = quad
		var m := mat.duplicate() as StandardMaterial3D
		m.albedo_color.a = 0.0
		step.material_override = m
		step.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		step.visibility_range_end = 12.0
		var side := 0.12 if (i / 2) % 2 == 0 else -0.12
		var dir := (path[i + 1] - path[i - 1]).normalized()
		step.position = world.grounded(path[i] + Vector3(-dir.z, 0, dir.x) * side, 0.04)
		if dir.length() > 0.01:
			step.rotation.y = atan2(dir.x, dir.z)
		add_child(step)
		_steps.append(step)
		_glow.append(0.0)
	_wisp = Node3D.new()
	add_child(_wisp)
	var orb := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.13
	sphere.height = 0.26
	orb.mesh = sphere
	var om := StandardMaterial3D.new()
	om.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	om.albedo_color = Color("#e8fcff")
	orb.material_override = om
	_wisp.add_child(orb)
	var light := OmniLight3D.new()
	light.light_color = Color("#9ef0ff")
	light.light_energy = 1.6
	light.omni_range = 3.0
	light.visible = Settings.graphics_quality != Settings.Graphics.PERFORMANCE
	_wisp.add_child(light)
	_wisp.position = path[0] + Vector3(0, 0.6, 0)


## BFS po průchozích buňkách (4-okolí) od nory k hnízdu; vrací středy buněk.
static func find_path(w: GridWorld, from: Vector3, to: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	if w == null:
		return out
	var start := Vector2i(floori(from.x), floori(from.z))
	var goal := Vector2i(floori(to.x), floori(to.z))
	var prev := {start: start}
	var queue: Array[Vector2i] = [start]
	var head := 0
	while head < queue.size():
		var c := queue[head]
		head += 1
		if c == goal:
			break
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + d
			if prev.has(n):
				continue
			if n != goal and not w.is_walkable(n):
				continue
			prev[n] = c
			queue.append(n)
	if not prev.has(goal):
		return out
	var cur := goal
	var cells: Array[Vector2i] = []
	while cur != start:
		cells.append(cur)
		cur = prev[cur]
	cells.append(start)
	cells.reverse()
	for c in cells:
		out.append(w.grounded(Vector3(c.x + 0.5, 0.0, c.y + 0.5)))
	return out


func _process(delta: float) -> void:
	if path.size() < 2:
		return
	var length := float(path.size() - 1)
	_t = fmod(_t + delta * SPEED, length + 6.0)   # na konci chvíli posedí v hnízdě
	var k := minf(_t, length)
	var i := int(k)
	var f := k - i
	var p := path[mini(i, path.size() - 1)].lerp(path[mini(i + 1, path.size() - 1)], f)
	_wisp.position = p + Vector3(0, 0.55 + sin(Time.get_ticks_msec() / 260.0) * 0.12, 0)
	for s in _steps.size():
		var idx := s * 2 + 1
		if absf(float(idx) - k) < 0.8:
			_glow[s] = 1.0
		else:
			_glow[s] = maxf(0.0, _glow[s] - delta / 20.0)   # stopa hasne za ~20 s
		(_steps[s].material_override as StandardMaterial3D).albedo_color.a = 0.45 + 0.55 * _glow[s]
	if not _hint_shown and game and game.get("player") and is_instance_valid(game.player):
		if game.player.global_position.distance_to(_wisp.position) < 7.0:
			_hint_shown = true
			game.hud.log_message("Světluška! Za sebou nechává světelnou stopu – sleduj ji až do hnízda." if Loc.language == "cs"
				else "A wisp! It leaves a trail of light – follow it to its nest.", "print")


func _build_den() -> void:
	var stump := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.35
	cyl.bottom_radius = 0.45
	cyl.height = 0.5
	stump.mesh = cyl
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#4a3a2a")
	stump.material_override = m
	stump.position = den + Vector3(0, 0.25, 0)
	add_child(stump)


func _build_nest() -> void:
	_nest_node = Node3D.new()
	_nest_node.position = nest
	add_child(_nest_node)
	for i in 6:
		var a := TAU * i / 6.0
		var twig := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.08, 0.08, 0.6)
		twig.mesh = b
		var m := StandardMaterial3D.new()
		m.albedo_color = Color("#6b5a3a")
		twig.material_override = m
		twig.position = Vector3(cos(a) * 0.3, 0.1, sin(a) * 0.3)
		twig.rotation.y = a + PI / 2.0
		_nest_node.add_child(twig)
	var glow := MeshInstance3D.new()
	var sp := SphereMesh.new()
	sp.radius = 0.18
	sp.height = 0.36
	glow.mesh = sp
	var gm := StandardMaterial3D.new()
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.albedo_color = Color("#d8fbff")
	glow.material_override = gm
	glow.position.y = 0.22
	glow.name = "Egg"
	_nest_node.add_child(glow)
	glow.visible = not GameState.flags.has(_key)
	var area := Area3D.new()
	area.collision_layer = 0
	area.collision_mask = 2
	var cs := CollisionShape3D.new()
	var shape := SphereShape3D.new()
	shape.radius = 0.9
	cs.shape = shape
	area.add_child(cs)
	_nest_node.add_child(area)
	area.body_entered.connect(_on_nest)


func _on_nest(body: Node3D) -> void:
	if not body is Player or GameState.flags.has(_key):
		return
	collect()


## Odměna z hnízda (Svitek vědění + zlato), jen jednou za oblast.
func collect() -> void:
	if GameState.flags.has(_key):
		return
	GameState.flags.append(_key)
	GameState.gold += 20
	var text := Skills.grant_scroll("wisdom")
	_nest_node.get_node("Egg").visible = false
	Audio.play_sfx("level_up")
	if game and game.get("hud"):
		game.hud.log_message(("Hnízdo světlušky: 20 zlatých. " if Loc.language == "cs" else "Wisp nest: 20 gold. ") + text, "print")
	GameState.autosave()
