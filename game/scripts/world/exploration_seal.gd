extends StaticBody3D
## Dva dobrovolné průzkumné body, které reagují na zásah elementem.

var game: Node
var kind := "floodgate"
var opened := false
var _key := ""
var _marker: Label3D
var _model: Node3D
var _shape: CollisionShape3D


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
	_marker.text = "ᚺ   ᛊ   ᛗ"
	add_child(_marker)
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
		hint = "Ve tmě vidíš vybledlé značky. Zkus na runu seslat Světlo (Element::Light)." if cs else "Faint marks are visible in the dark. Try casting Light at the rune."
	game.hud.log_message(hint)


func receive_element(element: int) -> void:
	if opened or element != (2 if kind == "floodgate" else 7):
		return
	opened = true
	GameState.flags.append(_key)
	_show_open()
	Audio.play_sfx("hack_ok")
	SpellEffects.shockwave(get_parent(), global_position, 2.8, _marker.modulate)
	game.hud.log_message("Runy odhalily ztracenou schránku." if Loc.language == "cs" else "The runes revealed a lost cache.", "print")
	GameState.inventory.append(ItemData.create("wand", "uncommon", false, GameState.region, ItemData.WandStyle.RUNIC))
	GameState.materials += 2
	GameState.autosave()


func _show_open() -> void:
	_marker.text = "◇"
	_shape.set_deferred("disabled", true)
	_model.rotation.z = PI / 2.0
