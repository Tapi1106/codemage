extends SceneTree
## Development-only terrain walkthrough. WASD to move, Shift to scout faster.

var stream: Node3D
var walker: CharacterBody3D
var view: Camera3D


func _initialize() -> void:
	await process_frame
	var terrain = load("res://scripts/world/overworld_terrain.gd").new()
	stream = load("res://scripts/world/overworld_stream.gd").new()
	root.add_child(stream)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#89928e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#d3dfdc")
	env.ambient_light_energy = 0.62
	env.fog_enabled = true
	env.fog_density = 0.009
	env.fog_light_color = Color("#89928e")
	var atmosphere := WorldEnvironment.new()
	atmosphere.environment = env
	stream.add_child(atmosphere)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46, -33, 0)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	stream.add_child(sun)
	var village: Dictionary = terrain.sectors[0]
	var cell := Vector2(village.rect.position) + Vector2(18.5, 16.5)
	walker = CharacterBody3D.new()
	walker.position = Vector3(cell.x, terrain.height_at(int(cell.x), int(cell.y)) + 0.2, cell.y)
	var collider := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.25
	capsule.height = 1.5
	collider.shape = capsule
	collider.position.y = 0.75
	walker.add_child(collider)
	var avatar := AnimatedSprite3D.new()
	avatar.sprite_frames = CharacterFrames.load_frames("player")
	Visual.setup_sprite(avatar, 64, 3)
	walker.add_child(avatar)
	avatar.play("idle_up")
	stream.add_child(walker)
	stream.activate(terrain, walker)
	view = Camera3D.new()
	view.far = 90.0
	view.fov = 49.0
	walker.add_child(view)
	view.position = Vector3(0, 7.2, 9.0)
	view.rotation_degrees.x = -36.0
	view.current = true
	physics_frame.connect(_move)
	print("Overworld preview: ", terrain.bounds, ", original area: ", terrain.source_area)


func _move() -> void:
	var direction := Vector3(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), 0.0,
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	var speed := 13.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 5.0
	var step := direction.normalized() * speed
	walker.velocity.x = step.x
	walker.velocity.z = step.z
	walker.velocity.y = maxf(walker.velocity.y - 0.32, -12.0)
	walker.move_and_slide()
	var border: Vector2i = stream.terrain.bounds
	walker.position.x = clampf(walker.position.x, 0.4, border.x - 0.4)
	walker.position.z = clampf(walker.position.z, 0.4, border.y - 0.4)
