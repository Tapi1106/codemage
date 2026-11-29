class_name SpellCaster
extends Node
## Sesílání kouzel z grimoáru: spuštění interpretu, výpočet many, chyby jako herní postihy.

signal cast_result(slot: int, result: Dictionary)
signal message(text: String, kind: String)

const BASE_COOLDOWN := 0.35
const STEPS_PER_MANA := 250

var player: Node3D
var queue: ActionQueue
var cooldowns: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _seed := 12345


func _ready() -> void:
	queue = ActionQueue.new()
	queue.name = "ActionQueue"
	queue.executor = player
	add_child(queue)


func _process(delta: float) -> void:
	for i in cooldowns.size():
		cooldowns[i] = maxf(0.0, cooldowns[i] - delta)
	if player.is_dead or get_tree().paused:
		return
	for i in GameState.SLOT_COUNT:
		if Input.is_action_just_pressed("cast_%d" % (i + 1)):
			cast_slot(i)


## Sešle kouzlo ze slotu. Vrací slovník s výsledkem (pro HUD a testy).
func cast_slot(slot: int) -> Dictionary:
	var result := {"ok": false, "slot": slot, "reason": ""}
	var spell: SpellData = GameState.grimoire[slot]
	if slot >= GameState.wand_slot_count():
		return _fail(result, "slot_locked", "Tvoje hůlka má jen %d sloty." % GameState.wand_slot_count())
	if spell.is_empty():
		return _fail(result, "empty", "Slot %d je prázdný – otevři grimoár (Tab)." % (slot + 1))
	if not spell.ok:
		return _fail(result, "compile_error", "Kouzlo „%s“ obsahuje chyby." % spell.name)
	if spell.statements > GameState.wand_statement_limit():
		return _fail(result, "wand_limit", "Kouzlo má %d příkazů, hůlka unese %d." % [spell.statements, GameState.wand_statement_limit()])
	if cooldowns[slot] > 0.0:
		return _fail(result, "cooldown", "")
	if queue.is_running():
		return _fail(result, "busy", "")

	var host := SpellHost.new(player)
	spell.runtime.set_host(host.call_api)
	_seed = (_seed * 1103515245 + 12345) % 2147483647
	var run: Dictionary = spell.runtime.run("cast", [Entities.id_of(player), Entities.WORLD_ID],
		{"max_steps": 100000, "seed": _seed})
	result.steps = run.steps
	result.output = host.output
	for line in host.output:
		message.emit(line, "print")
	if not run.ok:
		_apply_runtime_penalty(run)
		result.reason = run.error_kind
		result.errors = run.errors
		cooldowns[slot] = 1.0
		cast_result.emit(slot, result)
		return result
	var cost: int = host.action_cost() + int(ceil(float(run.steps) / STEPS_PER_MANA))
	result.cost = cost
	if cost > player.mana:
		return _fail(result, "mana", "Nedostatek many: potřebuješ %d, máš %d." % [cost, int(player.mana)])
	player.mana -= cost
	player.play_action("cast")
	Audio.play_sfx("cast")
	queue.start(host.actions)
	cooldowns[slot] = BASE_COOLDOWN + host.timeline_length()
	result.ok = true
	result.actions = host.actions.size()
	cast_result.emit(slot, result)
	return result


func _fail(result: Dictionary, reason: String, text: String) -> Dictionary:
	result.reason = reason
	if reason != "cooldown" and reason != "busy":
		Audio.play_sfx("error", -6.0)
	if text != "":
		message.emit(text, "warning")
	cast_result.emit(result.slot, result)
	return result


## Chyba za běhu = herní postih (PLAN 4.2, 4.4).
func _apply_runtime_penalty(run: Dictionary) -> void:
	var msg: String = run.errors[0].message if not run.errors.is_empty() else run.error_kind
	match run.error_kind:
		"step_limit":
			player.mana = maxf(0.0, player.mana - 15.0)
			player.stun(0.6)
			message.emit(msg + " – ztrácíš 15 many.", "error")
		"segfault":
			player.take_damage(10, 6, null)
			message.emit(msg + " – kouzlo ti vybuchlo v ruce!", "error")
		_:
			message.emit(msg, "error")
