extends GutTest
## D-176: epický vzhled kouzel – tvar střely podle elementu, záblesk, magický kruh a zvuky elementů.

const SHAPES := {0: "RuneRing", 1: "Flames", 2: "Crystal", 3: "Crackle", 4: "Boulder", 5: "Bubbles", 6: "Gust", 7: "Star", 8: "Smoke"}


func test_every_element_has_its_own_projectile_shape() -> void:
	for element in SHAPES:
		var holder := Node3D.new()
		add_child_autofree(holder)
		var look := SpellLook.dress(holder, element)
		assert_eq(look.name, "Look")
		assert_not_null(look.get_node_or_null("Core"), "jádro %d" % element)
		assert_not_null(look.get_node_or_null(SHAPES[element]), "tvar elementu %d" % element)


func test_player_projectile_gets_look_and_muzzle_flash() -> void:
	var parent := Node3D.new()
	add_child_autofree(parent)
	var p := Projectile.spawn(parent, null, Vector3(2, 0.5, 3), Vector3.FORWARD, 5, 2, "player")
	assert_not_null(p.get_node_or_null("Look/Crystal"))
	var muzzle: Node3D = parent.get_node_or_null("Muzzle")
	assert_not_null(muzzle, "záblesk u hůlky")
	assert_almost_eq(muzzle.global_position.x, 2.0, 0.01)


func test_cast_flourish_draws_circle_column_and_scales_with_type() -> void:
	var parent := Node3D.new()
	add_child_autofree(parent)
	var caster := Node3D.new()
	parent.add_child(caster)
	var small := SpellLook.cast_flourish(caster, 1, "reflex")
	var big := SpellLook.cast_flourish(caster, 1, "ancient", 0.4)
	assert_eq(small.name, "CastCircle")
	assert_not_null(parent.find_child("CastColumn*", false, false))
	var radius := func(circle: Node3D) -> float:
		var disc: CylinderMesh = circle.get_child(1).mesh
		return disc.top_radius
	assert_gt(radius.call(big), radius.call(small), "prastaré kouzlo má větší kruh")


func test_every_element_and_cast_type_has_sound() -> void:
	for name in SpellLook.SOUND_NAMES:
		assert_true(ResourceLoader.exists("res://assets/audio/sfx_shot_%s.wav" % name), name)
		assert_true(ResourceLoader.exists("res://assets/audio/sfx_impact_%s.wav" % name), name)
	for name in ["cast", "cast_ritual", "cast_ancient"]:
		assert_true(ResourceLoader.exists("res://assets/audio/sfx_%s.wav" % name), name)


func test_same_sound_is_rate_limited() -> void:
	assert_true(SpellLook.allowed("test_x", 1000))
	assert_false(SpellLook.allowed("test_x", 1030))
	assert_true(SpellLook.allowed("test_x", 1080))
	assert_true(SpellLook.allowed("test_y", 1081))


func test_zero_flashes_and_shake_keep_readable_projectiles() -> void:
	var flashes: float = Settings.spell_flashes
	var shake: float = Settings.camera_shake
	Settings.spell_flashes = 0.0
	Settings.camera_shake = 0.0
	var parent := Node3D.new()
	add_child_autofree(parent)
	var p := Projectile.spawn(parent, null, Vector3.ZERO, Vector3.FORWARD, 5, 2, "player")
	assert_not_null(p.get_node_or_null("Look/Crystal"))
	assert_null(parent.get_node_or_null("Muzzle"))
	var camera := FollowCamera.new()
	add_child_autofree(camera)
	camera.shake(0.25, 1.0)
	assert_eq(camera._shake, 0.0)
	Settings.spell_flashes = flashes
	Settings.camera_shake = shake
