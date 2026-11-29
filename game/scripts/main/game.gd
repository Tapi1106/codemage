extends Node
## Hlavní herní scéna: svět v nízkém rozlišení + UI v nativním rozlišení.

@export var map_path := "res://data/maps/test_map.txt"
@export var ambient_energy := 0.25
@export var sun_energy := 1.15
@export var sun_color := Color("#f4f1ea")

var pixel_view: PixelViewport
var world: GridWorld
var player: Player
var camera: PixelCamera
var ui: CanvasLayer
var hud: Hud
var spell_editor: SpellEditor
var enemies: Array = []
var boss: Boss
var hack_system: HackSystem
var hack_editor: HackEditor
var boss_bar: ProgressBar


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
	world.torch_energy = 0.6 if ambient_energy >= 0.2 else 2.2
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
	if world.boss_spawn != Vector3.INF:
		boss = Boss.new()
		boss.name = "Boss"
		boss.position = world.boss_spawn + Vector3(0, 0.05, 0)
		root3d.add_child(boss)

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

	hack_system = HackSystem.new()
	hack_system.name = "HackSystem"
	hack_system.process_mode = Node.PROCESS_MODE_ALWAYS
	hack_system.player = player
	add_child(hack_system)
	hack_editor = HackEditor.new()
	hack_editor.name = "HackEditor"
	hack_editor.hack_system = hack_system
	ui.add_child(hack_editor)
	hack_system.editor = hack_editor
	hack_system.session_ended.connect(func(r): if r.has("message"): hud.log_message(str(r.message), "warning"))
	if boss:
		boss.announce.connect(hud.log_message)
		_build_boss_bar()


func _build_boss_bar() -> void:
	var box := VBoxContainer.new()
	Hud.place(box, Control.PRESET_CENTER_TOP, Vector2(-260, 70), Vector2(520, 40))
	var label := Label.new()
	label.text = boss.display_name
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", UiTheme.HACK)
	box.add_child(label)
	boss_bar = ProgressBar.new()
	boss_bar.show_percentage = false
	boss_bar.custom_minimum_size = Vector2(520, 14)
	boss_bar.max_value = boss.max_hp
	boss_bar.value = boss.hp
	boss_bar.add_theme_stylebox_override("fill", UiTheme.bar_fill(UiTheme.HACK))
	box.add_child(boss_bar)
	hud.add_child(box)
	boss.health_changed.connect(func(hp, mx): boss_bar.max_value = mx; boss_bar.value = hp)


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
	env.background_color = Color("#0d0b14")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#8a86a3")
	env.ambient_light_energy = ambient_energy
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	root3d.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-48, -40, 0)
	sun.light_color = sun_color
	sun.light_energy = sun_energy
	sun.shadow_enabled = not ("--no-shadows" in OS.get_cmdline_user_args())
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 30.0
	sun.shadow_blur = 0.0
	root3d.add_child(sun)
