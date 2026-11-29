extends Node
## Hlavní herní scéna: svět v nízkém rozlišení + UI v nativním rozlišení.

@export var map_path := "res://data/maps/test_map.txt"
@export var music := "village"
## Nálada scény (D-021): „zlatá hodina“ ve dne, noc v aréně bosse.
@export var ambient_energy := 0.26
@export var ambient_color := Color("#7a6e98")
@export var sun_energy := 0.95
@export var sun_color := Color("#ffd29a")
@export var fog_color := Color("#a8643c")
@export var fog_density := 0.035
@export var sun_angle := Vector3(-32, -48, 0)
@export var torch_energy := 0.0    ## 0 = podle denní doby

var root3d: Node3D
var world: GridWorld
var player: Player
var camera: FollowCamera
var ui: CanvasLayer
var hud: Hud
var spell_editor: SpellEditor
var enemies: Array = []
var boss: Boss
var hack_system: HackSystem
var hack_editor: HackEditor
var boss_bar: ProgressBar


func _ready() -> void:
	get_viewport().msaa_3d = Viewport.MSAA_4X
	root3d = Node3D.new()
	root3d.name = "World3D"
	add_child(root3d)
	_build_environment(root3d)

	world = GridWorld.new()
	world.name = "Grid"
	world.torch_energy = torch_energy if torch_energy > 0.0 else (0.9 if sun_energy >= 0.8 else 2.6)
	world.load_file(map_path)
	root3d.add_child(world)

	player = Player.new()
	player.name = "Player"
	player.position = world.player_start + Vector3(0, 0.05, 0)
	root3d.add_child(player)

	camera = FollowCamera.new()
	camera.name = "Camera"
	camera.target = player
	root3d.add_child(camera)
	camera.current = true
	camera.snap_to_target()
	player.set_camera(camera)
	player.world = world
	Audio.play_music(music)

	for sp in world.spawns:
		spawn_enemy(sp.kind, sp.pos)
	for n in world.npcs:
		var npc := NpcFigure.new()
		npc.sprite_name = n.sprite
		npc.position = n.pos
		root3d.add_child(npc)
	if world.boss_spawn != Vector3.INF:
		boss = Boss.new()
		boss.name = "Boss"
		boss.position = world.boss_spawn + Vector3(0, 0.05, 0)
		root3d.add_child(boss)

	var vignette_layer := CanvasLayer.new()
	vignette_layer.layer = 0
	add_child(vignette_layer)
	var vignette := ColorRect.new()
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var vm := ShaderMaterial.new()
	vm.shader = load("res://shaders/vignette.gdshader")
	vignette.material = vm
	vignette_layer.add_child(vignette)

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
		camera.secondary_target = boss
		camera.secondary_weight = 0.68
		camera.distance = 15.0
		_build_boss_bar()


func _build_boss_bar() -> void:
	# lišta bosse nahoře v HUDu (železný rám), jméno zlatě se stínem – nepřekrývá jeho tělo
	var panel := PanelContainer.new()
	panel.name = "BossBar"
	panel.add_theme_stylebox_override("panel", UiTheme.iron_style())
	Hud.place(panel, Control.PRESET_CENTER_TOP, Vector2(-330, 12), Vector2(660, 86))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	panel.add_child(box)
	var label := Label.new()
	label.name = "BossName"
	label.text = boss.display_name
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", UiTheme.ACCENT)
	label.add_theme_color_override("font_shadow_color", Color.BLACK)
	label.add_theme_constant_override("shadow_offset_x", 2)
	label.add_theme_constant_override("shadow_offset_y", 2)
	box.add_child(label)
	boss_bar = ProgressBar.new()
	boss_bar.show_percentage = false
	boss_bar.custom_minimum_size = Vector2(620, 26)
	boss_bar.max_value = boss.max_hp
	boss_bar.value = boss.hp
	boss_bar.add_theme_stylebox_override("fill", UiTheme.bar_fill(UiTheme.HP))
	box.add_child(boss_bar)
	hud.add_child(panel)
	boss.health_changed.connect(func(hp, mx): boss_bar.max_value = mx; boss_bar.value = hp)

func spawn_enemy(kind: String, pos: Vector3) -> Enemy:
	var e := Enemy.new()
	e.kind = kind
	e.name = "%s_%d" % [kind, enemies.size()]
	e.position = pos + Vector3(0, 0.05, 0)
	world.get_parent().add_child(e)
	enemies.append(e)
	return e


func _build_environment(parent: Node3D) -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = fog_color
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = ambient_color
	env.ambient_light_energy = ambient_energy
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.92
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = fog_color
	env.fog_density = fog_density
	env.fog_sky_affect = 1.0
	env.glow_enabled = true
	env.glow_intensity = 0.2
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.6
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.15
	env.adjustment_contrast = 1.12
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = sun_angle
	sun.light_color = sun_color
	sun.light_energy = sun_energy
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.85
	sun.shadow_blur = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 30.0
	parent.add_child(sun)
