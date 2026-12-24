extends Node3D
## A field objective lives at a map site. Quest state and guard count are saved by Quests.

const FieldTrialEffect = preload("res://scripts/world/field_trial_effect.gd")

var _trial: Node3D
var quest: Dictionary
var game: Node
var _model: Node3D
var _blocker: StaticBody3D
var _mage: NpcFigure
var _guards_spawned := false
var _patrol: NpcFigure


static func center(cell: Array) -> Vector3:
	return Vector3(float(cell[0]) + 0.5, 0.0, float(cell[1]) + 0.5)


func _ready() -> void:
	add_to_group("field_sites")
	add_to_group("interactable")
	match quest.action:
		"repair":
			_add_person("Čarodějka", "Mage", Vector3.RIGHT * 1.3, "npc_ada")
			_add_model(quest.obstacle)
			_model.rotation_degrees.y = 90.0
			if Quests.state(quest.id) == "done":
				_model.position = _cleared_position()
				_model.rotation_degrees.y = 145.0
				_start_patrol()
			else:
				_build_blocker()
		"scout":
			_add_model(quest.get("object", "notice_board"))
		"delivery":
			_add_person("Hlídka", "Patrol", Vector3.ZERO, "npc_guard", quest.get("handoff_giver", "field_person"))
			if quest.has("handoff_giver"):
				_mage.add_to_group("interactable")
		"cache":
			_add_model("chest_wood_open" if Quests.state(quest.id) in ["ready", "done"] else "chest_wood")
		"hunt":
			_add_model(quest.get("object", "banner_1"))
		"trial":
			_trial = FieldTrialEffect.new()
			_trial.kind = quest.trial
			_trial.completed = Quests.state(quest.id) == "done"
			add_child(_trial)
			if quest.trial == "beacons" and not _trial.completed:
				_build_blocker()
	Quests.quest_changed.connect(_refresh)
	_refresh(quest.id, Quests.state(quest.id))


func _add_model(model_name: String) -> void:
	_model = Visual.model(model_name)
	add_child(_model)


## Postava u cíle. Úkoly jazyků mají vlastní (quest.person), ostatní výchozí.
func _add_person(cs: String, en: String, offset: Vector3, sprite: String, talk_as := "field_person") -> void:
	var person: Dictionary = quest.get("person", {"cs": cs, "en": en, "sprite": sprite})
	_mage = NpcFigure.new()
	_mage.sprite_name = person.sprite
	_mage.display_name = person[Loc.language]
	_mage.npc_type = talk_as
	_mage.position = offset
	add_child(_mage)
	_mage.remove_from_group("interactable")
	_mage.remove_from_group("npcs")


func _cell() -> Vector2i:
	return Vector2i(int(quest.site[0]), int(quest.site[1]))


func _build_blocker() -> void:
	_blocker = StaticBody3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(0.82, 0.65, 0.72)
	var collision := CollisionShape3D.new()
	collision.shape = shape
	collision.position.y = 0.32
	_blocker.add_child(collision)
	add_child(_blocker)
	game.world.field_blockers[_cell()] = true


func _refresh(id: String, state: String) -> void:
	if id != quest.id or state != "active" or not quest.action in ["cache", "hunt"] or _guards_spawned:
		return
	_guards_spawned = true
	var remaining := int(quest.guards) - _defeated_guards()
	if quest.action == "hunt" and remaining <= 0:
		Quests.field_report_ready(quest.id)
		return
	for i in remaining:
		var angle := TAU * float(i) / float(maxi(remaining, 2))
		var offset := Vector3.RIGHT * (1.0 if i == 0 else -1.0) if quest.action == "cache" else Vector3(cos(angle), 0, sin(angle)) * 1.3
		var guard: Enemy = game.spawn_enemy(quest.enemy, position + offset)
		if i == remaining - 1 and quest.has("champion"):
			_crown(guard)
		guard.killed.connect(func(_enemy: Enemy): _guard_down())


## D-269: vůdce lovu má jméno, víc života a je větší než ostatní.
func _crown(guard: Enemy) -> void:
	guard.config = guard.config.duplicate()
	guard.config.name = quest.champion[Loc.language]
	guard.max_hp = roundi(guard.max_hp * float(quest.champion.strength))
	guard.hp = guard.max_hp
	guard.sprite.scale *= 1.25
	var title := NameTag.new()
	title.text = guard.config.name
	guard.add_child(title)


## Text úkolu, když ho má vlastní, jinak společný.
func _own_text(key: String, cs: String, en: String) -> String:
	return quest[key][Loc.language] if quest.has(key) else (cs if Loc.language == "cs" else en)


## D-173: stráž bedny nebo nestvůra z lovu padla. Po posledním z lovu se hráč vrací pro odměnu.
func _guard_down() -> void:
	Quests.field_clear_guard(quest.id, int(quest.guards) if quest.action == "hunt" else 0)
	if quest.action != "hunt" or Quests.state(quest.id) not in ["active", "ready"]:
		return
	var cs := Loc.language == "cs"
	if Quests.state(quest.id) == "ready":
		game.hud.log_message("Lov je hotový. Vrať se pro odměnu." if cs else "The hunt is done. Return for your reward.")
	else:
		game.hud.log_message(("Zbývá porazit %d." if cs else "%d left to defeat.") % (int(quest.guards) - _defeated_guards()))


func _defeated_guards() -> int:
	return int(Quests.progress.get(quest.id, 0))


func prompt() -> String:
	var cs := Loc.language == "cs"
	if Quests.state(quest.id) == "done" and quest.action == "trial":
		return ("[%s] Zkusit ve střelnici" if cs else "[%s] Try on the range") % Controls.key_caption("interact")
	if Quests.state(quest.id) != "active":
		return ""
	var action := _caption()
	return "" if action.is_empty() else "[%s] %s" % [Controls.key_caption("interact"), action]


func _caption() -> String:
	match quest.action:
		"scout": return _own_text("prompt", "Prohlédnout rozcestník", "Inspect signpost")
		"delivery": return _own_text("prompt", "Předat obvazy", "Hand over bandages")
		"repair": return _own_text("prompt", "Opravit kouzlo", "Fix the spell")
		"cache": return _own_text("prompt", "Prolomit zámek", "Solve the lock")
		"trial": return _own_text("prompt", "Seřídit runu", "Tune the rune")
	return ""


func interact(_game: Node) -> void:
	if Quests.state(quest.id) == "done" and quest.action == "trial":
		game.spell_editor.open_field_practice(quest.trial)
		return
	if Quests.state(quest.id) != "active":
		return
	var cs := Loc.language == "cs"
	match quest.action:
		"scout":
			game.hud.log_message(_own_text("found", "Značky jsou poškozené. Vrať se s hlášením.", "The trail marks are damaged. Return with your report."))
			Quests.field_report_ready(quest.id)
		"delivery":
			if quest.has("found"):
				game.hud.log_message(_own_text("found", "", ""))
			Quests.complete(quest.id)
			if quest.has("handoff_giver"):
				game.dialog.start(quest.handoff_giver, "npc_guard", "Lesní hlídka" if cs else "Woodland patrol")
		"hunt":
			game.hud.log_message(("Poraz nestvůry u praporu (%d/%d)." if cs else "Defeat the monsters by the banner (%d/%d).") % [_defeated_guards(), int(quest.guards)])
		"repair", "cache", "trial":
			if quest.action == "cache" and _defeated_guards() < int(quest.guards):
				game.hud.log_message(("Nejdřív poraz stráže u bedny (%d/%d)." if cs else "Defeat the cache guards first (%d/%d).") % [_defeated_guards(), int(quest.guards)])
				return
			var lesson: Dictionary = quest.lesson
			game.quest_editor.open_function(Quests.title(quest.id), Loc.pick(lesson, "desc"), lesson, lesson.template, _solved, quest.id)


func _solved() -> void:
	if Quests.state(quest.id) != "active":
		return
	if quest.action == "cache":
		_model.queue_free()
		_add_model("chest_wood_open")
		SpellEffects.shockwave(self, global_position + Vector3.UP * 0.4, 0.9, Color("#ffd15c"))
		if not quest.get("reward_at_site", false):
			game.hud.log_message(_own_text("found", "Obsah bedny je u tebe. Vrať se pro odměnu.", "You recovered the contents. Return for your reward."))
		if quest.get("reward_at_site", false):
			Quests.complete(quest.id)
		else:
			Quests.field_report_ready(quest.id)
		return
	Quests.complete(quest.id)
	if quest.action == "trial":
		_demonstrate_trial.call_deferred()
		game.hud.log_message("U hotové runy můžeš stejný princip otevřít na střelnici." if Loc.language == "cs" else
			"Use the completed rune again to try the same principle on the range.")
	else:
		_cast_and_roll()


func _demonstrate_trial() -> void:
	await _trial.demonstrate()
	_remove_blocker()


func _remove_blocker() -> void:
	if not is_instance_valid(_blocker):
		return
	_blocker.queue_free()
	game.world.field_blockers.erase(_cell())
	game.field_path_changed(_cell())


func _cleared_position() -> Vector3:
	return Vector3(-1.45, 0.0, 0.3)


func _cast_and_roll() -> void:
	var start := _mage.position + Vector3(0, 1.0, 0)
	var pulse := MeshInstance3D.new()
	var orb := SphereMesh.new()
	orb.radius = 0.09
	orb.height = 0.18
	pulse.mesh = orb
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color("#84e0be")
	pulse.material_override = glow
	pulse.position = start
	add_child(pulse)
	Audio.play_sfx("tests_pass", -3.0)
	SpellEffects.shockwave(self, to_global(start), 0.8, Color("#84e0be"))
	var t := create_tween()
	t.tween_property(pulse, "position", Vector3(0, 0.32, 0), 0.34)
	t.tween_callback(func():
		pulse.queue_free()
		SpellEffects.shockwave(self, global_position + Vector3.UP * 0.32, 1.5, Color("#84e0be"))
		_remove_blocker()
	)
	t.tween_property(_model, "position", _cleared_position(), 0.58).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(_model, "rotation_degrees", Vector3(360, 145, 0), 0.58)
	t.tween_callback(_start_patrol)


func _start_patrol() -> void:
	var axis: Array = quest.get("patrol_crossing", [])
	if axis.size() != 2 or is_instance_valid(_patrol):
		return
	var direction := Vector3(axis[0], 0, axis[1])
	_patrol = NpcFigure.new()
	_patrol.name = "CrossingPatrol"
	_patrol.sprite_name = "npc_guard"
	_patrol.display_name = "Hlídka" if Loc.language == "cs" else "Patrol"
	_patrol.position = -direction
	add_child(_patrol)
	_patrol.remove_from_group("npcs")
	_patrol.remove_from_group("interactable")
	var step := func(offset: Vector3):
		_patrol.global_position = game.world.grounded(global_position + offset)
	step.call(-direction)
	var walk := create_tween().set_loops()
	walk.tween_method(step, -direction, direction, 2.0)
	walk.tween_interval(0.7)
	walk.tween_method(step, direction, -direction, 2.0)
	walk.tween_interval(0.7)
