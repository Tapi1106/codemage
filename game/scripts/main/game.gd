extends Node
## Hlavní herní scéna: svět v nízkém rozlišení + UI v nativním rozlišení.

@export var map_path := "res://data/maps/test_map.txt"

var pixel_view: PixelViewport
var world: GridWorld
var player: Player
var camera: PixelCamera
var ui: CanvasLayer
var hud: Hud
var spell_editor: SpellEditor
var enemies: Array = []


func _ready() -> void:
	pixel_view = PixelViewport.new()
	pixel_view.name = "PixelView"
	add_child(pixel_view)

	var root3d := Node3D.new()
	root3d.name = "World3D"
	pixel_view.viewport.add_child(root3d)
	_build_environment(root3d)

	world = GridWorld.new()
	world.name = "Grid"
	world.load_file(map_path)
	root3d.add_child(world)

	player = Player.new()
	player.name = "Player"
	player.position = world.player_start + Vector3(0, 0.05, 0)
	root3d.add_child(player)

	camera = PixelCamera.new()
	camera.name = "Camera"
	camera.target = player
	camera.render_height = pixel_view.base_size.y
	if "--perspective" in OS.get_cmdline_user_args():
		camera.use_orthogonal = false
	if "--no-snap" in OS.get_cmdline_user_args():
		camera.snap_enabled = false
	root3d.add_child(camera)
	camera.current = true
	player.set_camera(camera)
	pixel_view.camera = camera

	for sp in world.spawns:
		spawn_enemy(sp.kind, sp.pos)

	ui = CanvasLayer.new()
	ui.name = "UI"
	ui.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(ui)
	hud = Hud.new()
	hud.name = "Hud"
	ui.add_child(hud)
	hud.bind_player(player)
	spell_editor = SpellEditor.new()
	spell_editor.name = "SpellEditor"
	ui.add_child(spell_editor)


func spawn_enemy(kind: String, pos: Vector3) -> Enemy:
	var e := Enemy.new()
	e.kind = kind
	e.name = "%s_%d" % [kind, enemies.size()]
	e.position = pos + Vector3(0, 0.05, 0)
	world.get_parent().add_child(e)
	enemies.append(e)
	return e


func _build_environment(root3d: Node3D) -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#1f1a2e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#c2c0d6")
	env.ambient_light_energy = 0.3
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	root3d.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_color = Color("#f4f1ea")
	sun.light_energy = 1.0
	sun.shadow_enabled = not ("--no-shadows" in OS.get_cmdline_user_args())
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 30.0
	sun.shadow_blur = 0.0
	root3d.add_child(sun)
