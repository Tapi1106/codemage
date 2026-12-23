extends StaticBody3D
## Dva dobrovolné průzkumné body, které reagují na zásah elementem.

var game: Node
var kind := "floodgate"
var opened := false
var _key := ""
var _marker: Label3D
var _model: Node3D
var _shape: CollisionShape3D
var _span_shape: CollisionShape3D
var _bridge: Node3D
var _cache: Node3D


func _ready() -> void:
	add_to_group("interactable")
	add_to_group("exploration_seals")
	_key = "seal:%s:%s" % [GameState.region_scene, kind]
	opened = GameState.flags.has(_key)
	_model = Visual.model("rune_stone_0")
	add_child(_model)
	var box := BoxShape3D.new()
	box.size = Vector3(0.65, 1.2, 0.65)
	_shape = CollisionShape3D.new()
	_shape.shape = box
	_shape.position.y = 0.6
	add_child(_shape)
	_marker = Label3D.new()
	_marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_marker.pixel_size = 0.008
	_marker.font_size = 34
	_marker.position.y = 1.35
	_marker.outline_size = 7
	_marker.visibility_range_end = 16.0
	_marker.modulate = Color("#84cef7")
	_marker.text = "◇   ◈   ◇"
	add_child(_marker)
	_build_crossing()
	if opened:
		_show_open()


func prompt() -> String:
	if opened:
		return ""
	return ("[%s] Prohlédnout runy" if Loc.language == "cs" else "[%s] Inspect runes") % Controls.key_caption("interact")


func interact(_game: Node) -> void:
	if opened:
		return
	var cs := Loc.language == "cs"
	var hint := "Led zastaví přepad. Zkus na kámen vystřelit ledové kouzlo." if cs else "Ice can stop the overflow. Try casting an ice spell at the stone."
	if kind == "moon_rune":
		hint = "Ve tmě vidíš vybledlé značky. Zkus na runu seslat Světlo (%s)." % Skills.element_code("Light") if cs else "Faint marks are visible in the dark. Try casting Light at the rune."
	game.hud.log_message(hint)


func receive_element(element: int) -> void:
	if opened or element != (2 if kind == "floodgate" else 7):
		return
	opened = true
	GameState.flags.append(_key)
	_show_open()
	Audio.play_sfx("item", -4.0)
	SpellEffects.shockwave(get_parent(), global_position, 2.8, _marker.modulate)
	game.hud.log_message("Runy otevřely přechod. Schránka je na druhé straně." if Loc.language == "cs" else "The runes opened a crossing. The cache is on the other side.", "print")
	GameState.autosave()


func _collect(body: Node3D) -> void:
	if not body is Player or body.is_dead or not opened or GameState.flags.has(_key + ":cache"):
		return
	GameState.flags.append(_key + ":cache")
	_cache.hide()
	game.hud.log_message("Našel jsi Runovou hůlku a dvě rudy." if Loc.language == "cs" else "You found a Runic wand and two ore.", "print")
	GameState.inventory.append(ItemData.create("wand", "uncommon", false, GameState.region, ItemData.WandStyle.RUNIC))
	GameState.materials += 2
	GameState.autosave()


func _show_open() -> void:
	_marker.text = "◇"
	_shape.set_deferred("disabled", true)
	_model.rotation.z = PI / 2.0
	_span_shape.set_deferred("disabled", true)
	_bridge.show()
	_cache.visible = not GameState.flags.has(_key + ":cache")


func _build_crossing() -> void:
	_span_shape = CollisionShape3D.new()
	var blocker := BoxShape3D.new()
	blocker.size = Vector3(1.0, 1.8, 1.0)
	_span_shape.shape = blocker
	_span_shape.position = Vector3(0, 0.9, -1)
	add_child(_span_shape)
	_bridge = Visual.model("event_rune_bridge")
	_bridge.position = Vector3(0, -0.035, -1)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.albedo_color = Color("#82dce9") if kind == "floodgate" else Color("#f0daff")
	for mesh: MeshInstance3D in _bridge.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = mat
	add_child(_bridge)
	_bridge.hide()
	_cache = Chest.make_model("wood")
	_cache.position = Vector3(0, 0, -2)
	add_child(_cache)
	_cache.hide()
	var area := Area3D.new()
	area.position = _cache.position + Vector3.UP * 0.4
	area.collision_layer = 0
	area.collision_mask = 2
	add_child(area)
	var shape := CollisionShape3D.new()
	var trigger := BoxShape3D.new()
	trigger.size = Vector3(0.75, 0.8, 0.75)
	shape.shape = trigger
	area.add_child(shape)
	area.body_entered.connect(_collect)
