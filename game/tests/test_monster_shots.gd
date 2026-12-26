extends GutTest

const ATLAS: Texture2D = preload("res://assets/sprites/effects/monster_shots.png")
const ATLAS_INFO := "res://assets/sprites/effects/monster_shots.json"
const CELL := Vector2i(24, 24)


func test_every_ranged_species_has_an_atlas_shape() -> void:
	var atlas_info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ATLAS_INFO))
	var shooters := 0
	for kind: String in Enemy.KINDS:
		if not Enemy.KINDS[kind].has("ranged"):
			continue
		shooters += 1
		var shape := MonsterShot.shape_of(kind)
		assert_true(atlas_info.has(shape), "%s: chybí tvar %s" % [kind, shape])
	assert_gte(shooters, 71)


func test_atlas_frames_are_drawn_and_match_the_resource() -> void:
	var atlas_info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ATLAS_INFO))
	var atlas := ATLAS.get_image()
	var frames := MonsterShot.FRAMES
	assert_eq(frames.get_animation_names().size(), atlas_info.size())
	for shape: String in atlas_info:
		var info: Dictionary = atlas_info[shape]
		assert_eq(int(info.frames), 4, shape)
		assert_true(frames.has_animation(shape), shape)
		if not frames.has_animation(shape):
			continue
		assert_eq(frames.get_frame_count(shape), 4, shape)
		assert_eq(frames.get_animation_speed(shape), float(info.fps), shape)
		assert_eq(shape in frames.get_meta("spinning"), bool(info.spin), shape)
		for frame in frames.get_frame_count(shape):
			var region := Rect2i(Vector2i(frame, int(info.row)) * CELL, CELL)
			assert_false(atlas.get_region(region).is_invisible(), "%s: prázdný snímek %d" % [shape, frame])
			var frame_texture := frames.get_frame_texture(shape, frame) as AtlasTexture
			assert_eq(Rect2i(frame_texture.region), region, shape)


func test_dress_attaches_an_animated_sprite() -> void:
	var projectile := Node3D.new()
	add_child_autofree(projectile)
	var sprite := MonsterShot.dress(projectile, "arrow", 5) as AnimatedSprite3D
	assert_not_null(sprite)
	if sprite == null:
		return
	assert_eq(sprite.get_parent(), projectile)
	assert_eq(sprite.animation, &"arrow")
	assert_true(sprite.is_playing())
	assert_eq(sprite.texture_filter, BaseMaterial3D.TEXTURE_FILTER_NEAREST)
	assert_false(sprite.shaded)


func test_sprite_faces_screen_motion_and_spinning_shapes_roll() -> void:
	var camera := Camera3D.new()
	camera.position.z = 5.0
	camera.current = true
	add_child_autofree(camera)
	var projectile := Node3D.new()
	add_child_autofree(projectile)
	var arrow := MonsterShot.dress(projectile, "arrow", 5) as AnimatedSprite3D
	var stone := MonsterShot.dress(projectile, "stone", 4) as AnimatedSprite3D
	arrow._process(0.0)
	stone._process(0.0)
	var initial_right := stone.global_basis.x
	projectile.position = Vector3(1, 1, 0)
	arrow._process(0.1)
	stone._process(0.1)
	assert_false(arrow.flip_h)
	assert_gt(arrow.global_basis.x.y, 0.5)
	assert_false(stone.global_basis.x.is_equal_approx(initial_right))
	projectile.position = Vector3(0, 2, 0)
	arrow._process(0.1)
	assert_true(arrow.flip_h)
	assert_lt(arrow.global_basis.x.y, -0.5)


func test_unknown_species_has_no_shape() -> void:
	assert_eq(MonsterShot.shape_of("neznamy_druh"), "")
