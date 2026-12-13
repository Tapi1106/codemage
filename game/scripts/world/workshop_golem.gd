extends Node3D
## Tři volitelné lekce. Adina výuková postava ukáže opravu barvou a animací.

const KEY := "ada_golem_stage_"
var _lessons: Array
var _model: AnimatedSprite3D
var _caption: Label3D
var _stage := 0


func _ready() -> void:
	_lessons = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/forest_golem.json"))
	while _stage < _lessons.size() and GameState.flags.has(KEY + str(_stage)):
		_stage += 1
	add_to_group("interactable")
	add_to_group("ada_workshop")
	_model = AnimatedSprite3D.new()
	_model.sprite_frames = Enemy._load_frames("golem")
	Visual.setup_sprite(_model, 96, 4)
	_model.play("idle_down")
	add_child(_model)
	_caption = Label3D.new()
	_caption.position.y = 2.2
	_caption.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_caption.font_size = 34
	_caption.outline_size = 8
	_caption.pixel_size = 0.008
	add_child(_caption)
	_update_appearance()


func prompt() -> String:
	if _stage >= _lessons.size():
		return ""
	return ("[%s] Opravit Adina golema" if Loc.language == "cs" else "[%s] Repair Ada's golem") % Controls.key_caption("interact")


func interact(game: Node) -> void:
	if _stage >= _lessons.size():
		return
	var lesson := Tutorial.repair_lesson(_lessons[_stage])
	game.quest_editor.open_function(Tutorial.txt(lesson.title), Tutorial.txt(lesson.story), lesson, lesson.template, _advance.bind(game))


func _advance(game: Node) -> void:
	_demonstrate(game.quest_editor.last_result.results)
	GameState.flags.append(KEY + str(_stage))
	_stage += 1
	_update_appearance()
	Audio.play_sfx("tests_pass", -3.0)
	SpellEffects.shockwave(get_parent(), global_position, 2.0, _caption.modulate)
	if _stage >= _lessons.size():
		GameState.add_xp(25)
		GameState.inventory.append(ItemData.create("armor", "uncommon"))
		game.hud.log_message("Adin golem funguje. Získáváš róbu a 25 XP." if Loc.language == "cs" else "Ada's golem works again. You earn a robe and 25 XP.", "print")
	else:
		game.hud.log_message("Oprava funguje. Ještě jeden test najdeš u golema." if Loc.language == "cs" else "The repair worked. The golem has another test.", "print")
	GameState.autosave()


func _update_appearance() -> void:
	var cs := Loc.language == "cs"
	_caption.text = ("Adin golem · %d/%d" if cs else "Ada's golem · %d/%d") % [_stage, _lessons.size()]
	_caption.modulate = Color("#84e0be") if _stage == _lessons.size() else Color("#ffb76a")
	_model.modulate = Color("#8af5db") if _stage == _lessons.size() else Color.WHITE


func _demonstrate(results: Array) -> void:
	match _stage:
		0:
			_model.play("move_down")
			var steps := float(results[0].actual)
			var tween := create_tween().set_trans(Tween.TRANS_SINE)
			tween.tween_property(_model, "position:z", steps * 0.065, 0.5)
			tween.tween_property(_model, "position:z", 0.0, 0.5)
			tween.tween_callback(func(): _model.play("idle_down"))
		1:
			if results[0].actual:
				SpellEffects.shockwave(get_parent(), global_position, 2.8, Color("#84cef7"))
		2:
			if int(results[1].actual) == 2:
				_model.play("attack_down")
				Fx.burst(get_parent(), global_position + Vector3(0, 1.1, 0.6), 1, 15)
