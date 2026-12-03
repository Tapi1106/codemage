extends Node3D
## D-153: zatopený ochoz v ruinách Bažiny. Když hráč ledem zamrazí přepad (runa „floodgate“), voda se
## vylije jinudy, ze zatopené jámy vystoupá kamenný ochoz a zpřístupní pultík se starým návodem. Návod
## poradí, jak porazit Hydru, a v jejím souboji dá bonus k poškození, když je omráčená.

const MANUAL_FLAG := "manual:hydra"
var game: Node
var risen := false
var _platform: Node3D
var _water: MeshInstance3D
var _blocker: StaticBody3D
var _lectern: Node3D
var _caption: Label3D
var _poll := 0.0


func _ready() -> void:
	add_to_group("interactable")
	add_to_group("sunken_walkways")
	_water = MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(1.0, 1.0)
	_water.mesh = plane
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.18, 0.42, 0.55, 0.75)
	Visual.prop_detail(wm, preload("res://assets/textures/tiles/water_0.png"))
	wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_water.material_override = wm
	_water.position.y = -0.05
	add_child(_water)
	_platform = Node3D.new()
	_platform.position.y = -0.9
	add_child(_platform)
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color("#6d7272")
	Visual.prop_detail(stone, preload("res://assets/textures/tiles/wall_side.png"))
	var slab := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.96, 0.2, 0.96)
	slab.mesh = box
	slab.material_override = stone
	_platform.add_child(slab)
	for x in [-0.44, 0.44]:   # zábradlí ochozu
		var rail := MeshInstance3D.new()
		var rb := BoxMesh.new()
		rb.size = Vector3(0.08, 0.55, 0.9)
		rail.mesh = rb
		rail.material_override = stone
		rail.position = Vector3(x, 0.35, 0)
		_platform.add_child(rail)
	_lectern = Node3D.new()
	_lectern.position = Vector3(0, 0.1, -0.25)
	_platform.add_child(_lectern)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#6b4a2b")
	Visual.prop_detail(wood, preload("res://assets/textures/tiles/bark.png"))
	var stand := MeshInstance3D.new()
	var sb := BoxMesh.new()
	sb.size = Vector3(0.14, 0.7, 0.14)
	stand.mesh = sb
	stand.material_override = wood
	stand.position.y = 0.35
	_lectern.add_child(stand)
	var book := MeshInstance3D.new()
	var bb := BoxMesh.new()
	bb.size = Vector3(0.42, 0.06, 0.3)
	book.mesh = bb
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color("#d9c08a")
	Visual.prop_detail(bm, preload("res://assets/textures/tiles/code_stone.png"))
	bm.emission_enabled = true
	bm.emission = Color("#ffd98a")
	bm.emission_energy_multiplier = 0.6
	book.material_override = bm
	book.position.y = 0.74
	book.rotation.x = -0.4
	_lectern.add_child(book)
	_blocker = StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.0, 2.0, 1.0)
	cs.shape = shape
	cs.position.y = 1.0
	_blocker.add_child(cs)
	add_child(_blocker)
	_caption = Label3D.new()
	_caption.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_caption.font_size = 30
	_caption.outline_size = 8
	_caption.pixel_size = 0.008
	_caption.position.y = 1.7
	_caption.visibility_range_end = 14.0
	add_child(_caption)
	if _floodgate_open():
		_rise(false)
	_update_caption()


func _floodgate_open() -> bool:
	return GameState.flags.has("seal:%s:floodgate" % GameState.region_scene)


func _process(delta: float) -> void:
	if risen:
		return
	_poll -= delta
	if _poll > 0.0:
		return
	_poll = 0.4
	if _floodgate_open():
		_rise(true)


func _rise(animate: bool) -> void:
	risen = true
	for c in _blocker.get_children():
		c.set_deferred("disabled", true)
	if animate:
		var tw := create_tween().set_trans(Tween.TRANS_SINE)
		tw.tween_property(_water, "position:y", 0.12, 1.2)
		tw.parallel().tween_property(_platform, "position:y", 0.0, 1.6)
		Audio.play_sfx("rx_steam", -6.0, 0.6)
		if game and game.get("hud"):
			game.hud.log_message("Zamrzlý přepad poslal vodu jinudy – v ruinách vystoupal starý ochoz." if Loc.language == "cs"
				else "The frozen overflow sent the water elsewhere – an old walkway rose in the ruins.", "print")
	else:
		_water.position.y = 0.12
		_platform.position.y = 0.0
	_update_caption()


func _update_caption() -> void:
	var cs := Loc.language == "cs"
	if not risen:
		_caption.text = "≈ ≈ ≈"
		_caption.modulate = Color("#84cef7")
	elif GameState.flags.has(MANUAL_FLAG):
		_caption.text = ""
	else:
		_caption.text = "📖 " + ("Starý návod" if cs else "Old manual")
		_caption.modulate = Color("#ffd98a")


func prompt() -> String:
	if not risen:
		return ""
	if GameState.flags.has(MANUAL_FLAG):
		return ("[%s] Znovu přečíst návod" if Loc.language == "cs" else "[%s] Read the manual again") % Controls.key_caption("interact")
	return ("[%s] Přečíst starý návod" if Loc.language == "cs" else "[%s] Read the old manual") % Controls.key_caption("interact")


func interact(g: Node) -> void:
	if not risen:
		g.hud.log_message("Jámu zalévá voda. Někde v ruinách je přepad, který by šel zastavit." if Loc.language == "cs"
			else "Water floods the pit. Somewhere in the ruins is an overflow that could be stopped.")
		return
	var first := not GameState.flags.has(MANUAL_FLAG)
	if first:
		GameState.flags.append(MANUAL_FLAG)
		GameState.add_xp(15)
		GameState.autosave()
	g.hud.log_message(manual_text(), "print")
	_update_caption()


static func manual_text() -> String:
	if Loc.language == "cs":
		return "Starý návod lovců Hydry: „Každá hlava sesílá vlastní kouzlo. Rozbij jedno a Hydra na chvíli strne – tehdy " \
			+ "jsou její šupiny měkké.“ V souboji s Hydrou dáváš omráčené Hydře o 25 % větší poškození."
	return "Old Hydra hunters' manual: “Each head casts its own spell. Break one and the Hydra freezes for a moment – then " \
		+ "its scales are soft.” In the Hydra fight you deal 25 % more damage while it is stunned."
