extends Node3D
## D-149: porouchané věci jako dobrovolné lekce. Rozbitou logiku hráč nejdřív uvidí ve světě (zvon bije
## pořád dokola, mostu chybí prkno, golem jiskří po přátelích), oprava kódu ji spraví a otevře zkratku
## nebo dá odměnu. Lekce jsou v data/tutorial/broken_things.json.

var kind := "bell"
var game: Node
var fixed := false
var _lesson: Dictionary
var _key := ""
var _caption: Label3D
var _timer := 0.0
var _bell: Node3D
var _gap: MeshInstance3D
var _blocker: StaticBody3D
var _bridge_patrol: AnimatedSprite3D
var _golem: AnimatedSprite3D
var _player3d: AudioStreamPlayer3D
var _rings_left := 0


func _ready() -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/broken_things.json"))
	_lesson = Tutorial.repair_lesson(all[kind])
	_key = "broken:%s:%s" % [GameState.region_scene, kind]
	fixed = GameState.flags.has(_key)
	add_to_group("interactable")
	add_to_group("broken_things")
	_caption = Label3D.new()
	_caption.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_caption.font_size = 32
	_caption.outline_size = 8
	_caption.pixel_size = 0.008
	_caption.visibility_range_end = 18.0
	add_child(_caption)
	match kind:
		"bell": _build_bell()
		"bridge": _build_bridge()
		"guard_golem": _build_golem()
	_update_caption()


func txt(d: Variant) -> String:
	return Tutorial.txt(d) if d is Dictionary else str(d)


func prompt() -> String:
	if fixed:
		return ""
	return "[%s] %s" % [Controls.key_caption("interact"), txt(_lesson.prompt)]


func interact(g: Node) -> void:
	if fixed:
		return
	game = g
	if GameState.language_phase < int(_lesson.phase):
		g.hud.log_message(txt(_lesson.locked))
		return
	g.quest_editor.open_function(txt(_lesson.title), txt(_lesson.story), _lesson, _lesson.template, _on_fixed.bind(g))


func _on_fixed(g: Node) -> void:
	fixed = true
	GameState.flags.append(_key)
	var rw: Dictionary = _lesson.get("reward", {})
	GameState.gold += int(rw.get("gold", 0))
	GameState.materials += int(rw.get("materials", 0))
	if rw.has("item"):
		GameState.inventory.append(ItemData.create(str(rw.item), "uncommon", false, GameState.region))
	if int(rw.get("xp", 0)) > 0:
		GameState.add_xp(int(rw.xp))
	Audio.play_sfx("tests_pass", -3.0)
	SpellEffects.shockwave(get_parent(), global_position, 2.4, Color("#84e0be"))
	if g and g.get("hud"):
		g.hud.log_message(txt(_lesson.done), "print")
	_show_fixed(true)
	GameState.autosave()


func _update_caption() -> void:
	var cs := Loc.language == "cs"
	var names := {"bell": ["Porouchaný zvon", "Broken bell"], "bridge": ["Porouchaný most", "Broken bridge"],
		"guard_golem": ["Zmatený golem", "Confused golem"]}
	var n: Array = names[kind]
	_caption.text = ("✔ " if fixed else "⚠ ") + (n[0] if cs else n[1])
	_caption.modulate = Color("#84e0be") if fixed else Color("#ffb76a")


func _process(delta: float) -> void:
	if kind == "bell":
		_tick_bell(delta)
	elif kind == "guard_golem" and not fixed:
		_tick_golem(delta)


# ------------------------------------------------------------------ zvon
func _build_bell() -> void:
	_caption.position.y = 3.3
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#6b4a2b")
	Visual.prop_detail(wood, preload("res://assets/textures/tiles/bark.png"))
	for x in [-0.7, 0.7]:
		var post := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.18, 2.6, 0.18)
		post.mesh = b
		post.material_override = wood
		post.position = Vector3(x, 1.3, 0)
		add_child(post)
	var beam := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(1.7, 0.2, 0.24)
	beam.mesh = bm
	beam.material_override = wood
	beam.position.y = 2.6
	add_child(beam)
	_bell = Node3D.new()
	_bell.position.y = 2.5
	add_child(_bell)
	var bell := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 0.22
	cone.bottom_radius = 0.48
	cone.height = 0.7
	bell.mesh = cone
	var bronze := StandardMaterial3D.new()
	bronze.albedo_color = Color("#c9902f")
	Visual.prop_detail(bronze, preload("res://assets/textures/tiles/stone_floor.png"))
	bronze.metallic = 0.8
	bronze.roughness = 0.35
	bell.material_override = bronze
	bell.position.y = -0.4
	_bell.add_child(bell)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.7, 2.6, 0.5)
	cs.shape = shape
	cs.position.y = 1.3
	body.add_child(cs)
	add_child(body)
	_player3d = AudioStreamPlayer3D.new()
	_player3d.stream = load("res://assets/audio/sfx_bell.wav")
	_player3d.unit_size = 4.0
	_player3d.max_distance = 26.0
	_player3d.volume_db = -6.0
	_player3d.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	add_child(_player3d)


func _tick_bell(delta: float) -> void:
	if fixed and _rings_left <= 0:
		_bell.rotation.z = lerpf(_bell.rotation.z, 0.0, delta * 3.0)
		return
	_timer -= delta
	_bell.rotation.z = sin(Time.get_ticks_msec() / 1000.0 * 4.2) * (0.35 if not fixed else 0.25)
	if _timer <= 0.0:
		_timer = 1.6
		if is_inside_tree() and _player3d.stream:
			_player3d.play()
		if fixed:
			_rings_left -= 1


# ------------------------------------------------------------------ most
func _build_bridge() -> void:
	_caption.position = Vector3(0, 1.6, 0.5)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#8a5f36")
	Visual.prop_detail(wood, preload("res://assets/textures/tiles/bark.png"))
	# most leží přes dvě políčka vody (tohle a jižní), prkna napříč
	for i in 6:
		var plank := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(1.1, 0.1, 0.28)
		plank.mesh = b
		plank.material_override = wood
		plank.position = Vector3(0, 0.02, -0.4 + i * 0.33)
		if i == 3:
			_gap = plank          # chybějící prkno
		add_child(plank)
	for x in [-0.55, 0.55]:
		var rail := MeshInstance3D.new()
		var rb := BoxMesh.new()
		rb.size = Vector3(0.08, 0.5, 2.1)
		rail.mesh = rb
		rail.material_override = wood
		rail.position = Vector3(x, 0.3, 0.5)
		add_child(rail)
	_blocker = StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.0, 2.0, 2.0)
	cs.shape = shape
	cs.position = Vector3(0, 1.0, 0.5)
	_blocker.add_child(cs)
	add_child(_blocker)
	_show_fixed(false)


# ------------------------------------------------------------------ golem
func _build_golem() -> void:
	_caption.position.y = 2.6
	_golem = AnimatedSprite3D.new()
	_golem.sprite_frames = Enemy._load_frames("golem")
	Visual.setup_sprite(_golem, 96, 4)
	_golem.play("idle_down")
	add_child(_golem)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.6
	shape.height = 2.0
	cs.shape = shape
	cs.position.y = 1.0
	body.add_child(cs)
	add_child(body)
	_show_fixed(false)


func _tick_golem(delta: float) -> void:
	_timer -= delta
	if _timer > 0.0:
		return
	_timer = 2.4
	var players := get_tree().get_nodes_in_group("player")
	if players.is_empty():
		return
	var p: Node3D = players[0]
	if p.global_position.distance_to(global_position) > 6.0:
		return
	# zmatený golem jiskří po příteli – neškodně, ale je to vidět i slyšet
	_golem.play("attack_down")
	Audio.play_sfx("rx_zap", -8.0)
	var dir := (p.global_position - global_position)
	dir.y = 0
	SpellEffects.slash(get_parent(), global_position + Vector3(0, 0.8, 0) + dir.normalized() * 0.8, dir, Color("#ffb76a"), 1.0)
	SpellEffects.float_text(get_parent(), global_position + Vector3(0, 2.2, 0), "Nepřítel?!" if Loc.language == "cs" else "Foe?!", Color("#ffb76a"), 48)
	get_tree().create_timer(0.6).timeout.connect(func():
		if is_instance_valid(_golem):
			_golem.play("idle_down"))


func _show_fixed(animate: bool) -> void:
	_update_caption()
	match kind:
		"bell":
			if animate:
				_rings_left = 3
				_timer = 0.0
		"bridge":
			_gap.visible = fixed
			if _blocker:
				_blocker.process_mode = Node.PROCESS_MODE_DISABLED if fixed else Node.PROCESS_MODE_INHERIT
				for c in _blocker.get_children():
					c.set_deferred("disabled", fixed)
			if fixed:
				_start_bridge_patrol(0.65 if animate else 0.0)
			if animate:
				_gap.position.y = 1.2
				create_tween().tween_property(_gap, "position:y", 0.02, 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		"guard_golem":
			if _golem:
				_golem.modulate = Color("#8af5db") if fixed else Color(1.0, 0.85, 0.75)
				if animate:
					_golem.play("move_down")
					create_tween().tween_property(_golem, "position:x", 1.2, 0.8)
					get_tree().create_timer(0.9).timeout.connect(func():
						if is_instance_valid(_golem):
							_golem.play("idle_down"))
				elif fixed:
					_golem.position.x = 1.2


func _start_bridge_patrol(delay: float) -> void:
	if is_instance_valid(_bridge_patrol):
		return
	_bridge_patrol = AnimatedSprite3D.new()
	_bridge_patrol.sprite_frames = CharacterFrames.load_frames("npc_guard")
	Visual.setup_sprite(_bridge_patrol, 64, 2)
	_bridge_patrol.position.z = -0.75
	add_child(_bridge_patrol)
	_bridge_patrol.play("idle_down")
	var patrol := create_tween().set_loops()
	patrol.tween_interval(delay + 1.0)
	patrol.tween_callback(func(): _bridge_patrol.play("walk_down"))
	patrol.tween_property(_bridge_patrol, "position:z", 1.82, 2.2)
	patrol.tween_callback(func(): _bridge_patrol.play("idle_up"))
	patrol.tween_interval(2.5)
	patrol.tween_callback(func(): _bridge_patrol.play("walk_up"))
	patrol.tween_property(_bridge_patrol, "position:z", -0.75, 2.2)
	patrol.tween_callback(func(): _bridge_patrol.play("idle_down"))
