class_name SpellCaster
extends Node
## Sesílání kouzel z grimoáru (DESIGN 3): typ kouzla podle chování (Reflex/Rituál/Velký rituál/Prastaré),
## typované sloty, mana = akce + kroky, cooldown = typ + délka + kroky, čas sesílání, škálování magií.

var last_replay: Dictionary = {}

signal cast_result(slot: int, result: Dictionary)
signal cast_started(element: int, windup: float)
signal message(text: String, kind: String)

const FamiliarActor = preload("res://scripts/systems/familiar_actor.gd")

var player: Node3D
var queue: ActionQueue
var cooldowns: Array[float] = [0.0, 0.0, 0.0, 0.0]
var ancient_casts := 0            ## prastará kouzla v tomto souboji (resetuje se s načtením scény)
var cast_counter := 0             ## id seslání (bojové výzvy: kolik zabilo jedno kouzlo)
var _seed := 12345
var _pending: Dictionary = {}     ## kouzlo čekající na dokončení času sesílání
var _cast_timer := 0.0
var _familiar: Node3D
var _ember_heat := 0.0
var _crown_window := 0.0


func _ready() -> void:
	queue = ActionQueue.new()
	queue.name = "ActionQueue"
	queue.executor = player
	add_child(queue)


func _process(delta: float) -> void:
	_ember_heat = maxf(0.0, _ember_heat - delta)
	_crown_window = maxf(0.0, _crown_window - delta)
	for i in cooldowns.size():
		cooldowns[i] = maxf(0.0, cooldowns[i] - delta)
	if not _pending.is_empty():
		_cast_timer -= delta
		if _cast_timer <= 0.0:
			_release(_pending)
			_pending = {}


func _unhandled_input(event: InputEvent) -> void:
	if player.is_dead or get_tree().paused:
		return
	var game := get_tree().get_first_node_in_group("game_root")
	if game and game.any_window_open():
		return
	for i in GameState.SLOT_COUNT:
		if event.is_action_pressed("cast_%d" % (i + 1)):
			cast_slot(i)
			get_viewport().set_input_as_handled()
			return


func slot_types() -> Array:
	return SpellRules.slot_types(GameState.wand_tier)


## Sešle kouzlo ze slotu. Vrací slovník s výsledkem (pro HUD a testy).
func cast_slot(slot: int) -> Dictionary:
	var result := {"ok": false, "slot": slot, "reason": ""}
	var spell: SpellData = GameState.grimoire[slot]
	var types := slot_types()
	if player.paddling:
		return _fail(result, "swimming", "Při plavání kouzlit nejde, potřebuješ obě ruce." if Loc.language == "cs" else "You can't cast while swimming, you need both hands.")
	if slot >= types.size():
		return _fail(result, "slot_locked", "Tvoje hůlka má jen %d sloty." % types.size())
	if spell.is_empty():
		return _fail(result, "empty", "Slot %d je prázdný – otevři grimoár (Tab)." % (slot + 1))
	if not spell.ok:
		return _fail(result, "compile_error", "Kouzlo „%s“ obsahuje chyby." % spell.name)
	if spell.statements > GameState.wand_statement_limit():
		return _fail(result, "wand_limit", "Kouzlo má %d příkazů, hůlka unese %d." % [spell.statements, GameState.wand_statement_limit()])
	if cooldowns[slot] > 0.0:
		return _fail(result, "cooldown", "")
	if queue.is_running() or not _pending.is_empty():
		return _fail(result, "busy", "")

	var host := SpellHost.new(player)
	spell.runtime.set_host(host.call_api)
	_seed = (_seed * 1103515245 + 12345) % 2147483647
	var run: Dictionary = spell.runtime.run("cast", [Entities.id_of(player), Entities.WORLD_ID], {"max_steps": 100000, "seed": _seed, "keep_familiar": true, "trace": true, "trace_statements": true, "max_trace": 200})
	result.steps = run.steps
	result.output = host.output
	last_replay = {"slot": slot, "code": spell.code, "run": run,
		"summary": ("Akce v posledním běhu: %s" if Loc.language == "cs" else "Actions in the last run: %s") % str(host.actions.map(
			func(action): return "%s %s" % [action.type, str(action.args)]))}
	if not host.aimed_at.is_empty():
		last_replay.summary += (" · Cíle čtené kódem: " if Loc.language == "cs" else " · Targets queried by code: ") + ", ".join(host.aimed_at)
	for line in host.output:
		message.emit(line, "print")
	if not run.ok:
		_apply_runtime_penalty(run)
		result.reason = run.error_kind
		result.errors = run.errors
		cooldowns[slot] = 1.0
		cast_result.emit(slot, result)
		return result
	if host.power_was_limited:
		return _fail(result, "wand_power", host.power_limit_message())
	var type := SpellRules.classify(run.stats, GameState.language_phase, GameState.flags)
	result.type = type
	result.stats = run.stats
	var invalid := SpellRules.validate(type, run.stats)
	if invalid != "":
		return _fail(result, "too_many_actions", invalid)
	if not SpellRules.slot_allows(types[slot], type):
		return _fail(result, "slot_type", "%s nejde seslat ze slotu typu %s." % [SpellRules.type_name(type), SpellRules.type_name(types[slot])])
	var spec: Dictionary = Balance.spells.types[type]
	if int(spec.per_fight) >= 0 and type == "ancient" and ancient_casts >= int(spec.per_fight):
		return _fail(result, "per_fight", "Prastaré kouzlo jde v souboji seslat jen %dx." % int(spec.per_fight))
	for action in host.actions:
		if action.type in ["shoot", "familiar_shoot"] and not Skills.knows_element(int(action.args[0])):
			var e := int(action.args[0])
			return _fail(result, "element_locked", "Element %s ještě neovládáš – odemkni ho ve Stromu dovedností (N) nebo najdi Svitek elementu." % Skills.element_name(e))
	var cost := SpellRules.mana_cost(host.actions, run.steps)
	if Skills.has("arcane_focus"):
		cost = maxi(1, int(round(cost * (1.0 - float(Skills.param("arcane_focus", "mana", 0.0))))))
	result.cost = cost
	last_replay.summary += " · Mana %d" % cost
	if cost > player.mana:
		return _fail(result, "mana", "Nedostatek many: potřebuješ %d, máš %d." % [cost, int(player.mana)])
	player.mana -= cost
	var emptied: bool = cost > 0 and player.mana <= 0.0
	if type == "ancient":
		ancient_casts += 1
	cast_counter += 1
	var mult := SpellRules.multiplier(type) * Balance.magic_scale(GameState.magic())
	result.multiplier = mult
	result.cast_id = cast_counter
	last_replay.cast_id = cast_counter
	last_replay.outcomes = []
	result.statements = spell.statements
	cooldowns[slot] = SpellRules.cooldown(type, host.timeline_length(), run.steps) * (1.0 - float(Skills.param("arcane_haste", "cooldown", 0.0)))
	var queued := _apply_wand_trait(host.actions, cost, slot)
	result.cooldown = cooldowns[slot]
	player.play_action("cast")
	# D-176: magický kruh, sloup jisker a zvuk podle typu kouzla
	var main_element := 0
	for action in host.actions:
		if action.type in ["shoot", "familiar_shoot"]:
			main_element = int(action.args[0])
			break
	SpellLook.cast_flourish(player, main_element, type, float(spec.cast_time))
	Audio.play_sfx("cast" if type == "reflex" else ("cast_ancient" if type == "ancient" else "cast_ritual"), -2.0, randf_range(0.97, 1.03))
	if run.has("familiar"):
		queued = queued.map(func(action): return action.duplicate())
		for action in queued:
			if action.type == "summon":
				action.session = run.familiar
				action.multiplier = mult
				action.cast_id = cast_counter
	var pending := {"actions": queued, "mult": mult, "cast_id": cast_counter}
	var cast_time := float(spec.cast_time)
	cast_started.emit(main_element, cast_time)
	if cast_time > 0.0:
		player.stun(cast_time)          # rituál: hráč při sesílání stojí
		_pending = pending
		_cast_timer = cast_time
	else:
		_release(pending)
	result.ok = true
	result.actions = host.actions.size()
	result.action_list = host.actions
	Equipment.fire_event(Equipment.RingEvent.CAST, player)
	if emptied:
		Equipment.fire_event(Equipment.RingEvent.MANA_EMPTY, player)
	cast_result.emit(slot, result)
	if Quests.has_method("on_spell_cast"):
		Quests.on_spell_cast(cast_counter, spell.statements)
	return result


func record_projectile(cast_id: int, outcome: String) -> void:
	if last_replay.get("cast_id", -1) == cast_id and last_replay.outcomes.size() < 12:
		last_replay.outcomes.append(outcome)


func on_dodge() -> void:
	var wand: ItemData = Equipment.equipped.wand
	if wand and wand.style_index == ItemData.WandStyle.CROWN:
		_crown_window = 1.0


func _apply_wand_trait(actions: Array, cost: int, slot: int) -> Array:
	var wand: ItemData = Equipment.equipped.wand
	if wand == null or wand.style_index < ItemData.WandStyle.CROWN:
		return actions
	if not actions.any(func(a): return a.type == "shoot"):
		return actions
	var tuned := actions.duplicate(true)
	var tuned_shots := tuned.filter(func(a): return a.type == "shoot")
	match wand.style_index:
		ItemData.WandStyle.CROWN:
			if _crown_window > 0.0:
				tuned_shots[0].wand_damage = 1.15
				_crown_window = 0.0
		ItemData.WandStyle.ECLIPSE:
			var refund := {"mana": mini(cost, 4), "used": false}
			for shot in tuned_shots:
				shot.wand_refund = refund
		ItemData.WandStyle.EMBER:
			var threshold := wand.ember_threshold()
			for shot in tuned_shots:
				if int(shot.args[2]) >= threshold:
					shot.wand_damage = 1.15
			_ember_heat = minf(3.0, _ember_heat + 1.0)
			if _ember_heat > 1.5:
				cooldowns[slot] += 0.25
	return tuned


func _release(p: Dictionary) -> void:
	player.action_multiplier = p.mult
	player.current_cast_id = p.cast_id
	queue.start(p.actions)


func summon_familiar(action: Dictionary) -> void:
	var session: RefCounted = action.get("session")
	if session == null or player.is_dead:
		return
	if is_instance_valid(_familiar):
		_familiar.finish()
	_familiar = FamiliarActor.new()
	_familiar.session = session
	_familiar.player = player
	_familiar.multiplier = float(action.multiplier)
	_familiar.cast_id = int(action.cast_id)
	_familiar.position = player.global_position + Vector3(1.0, 0.6, 0.0)
	_familiar.message.connect(func(line: String, kind: String): message.emit(line, kind))
	add_child(_familiar)


func _fail(result: Dictionary, reason: String, text: String) -> Dictionary:
	result.reason = reason
	if text != "":
		message.emit(text, "warning")
	if reason != "cooldown" and reason != "busy":
		Audio.play_sfx("error", -6.0)
	cast_result.emit(result.slot, result)
	return result


## Chyba za běhu = herní postih (PLAN 4.2, 4.4, DESIGN 2.6).
func _apply_runtime_penalty(run: Dictionary) -> void:
	var msg: String = run.errors[0].message if not run.errors.is_empty() else run.error_kind
	match run.error_kind:
		"step_limit":
			player.mana = maxf(0.0, player.mana - 15.0)
			player.stun(0.6)
			message.emit(msg + " – ztrácíš 15 many.", "error")
		"segfault":
			player.take_damage(10, 0, null)
			message.emit(msg + " – kouzlo ti vybuchlo v ruce!", "error")
		"division_by_zero":
			message.emit("Magická trhlina: " + msg, "error")
		_:
			message.emit(msg, "error")
