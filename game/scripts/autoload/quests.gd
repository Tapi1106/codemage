extends Node
## Questy a dialogové podmínky/akce. Stav: inactive → active → ready (připraveno odevzdat) → done.
## Questy typu „napiš funkci“ se ověřují testovacími případy v interpretu (jako unit testy).

signal quest_changed(id: String, state: String)
signal request_ui(kind: String, arg: String)     ## open_quest / open_smithy / toast
signal reward_message(text: String)

var defs: Dictionary = {}          ## id → definice
var states: Dictionary = {}        ## id → stav
var progress: Dictionary = {}      ## id → číslo (kill quest)
var solutions: Dictionary = {}     ## id → kód hráče
var _dialogs: Dictionary = {}


func _ready() -> void:
	for f in ["res://data/quests/region1.json"]:
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		for q in data.quests:
			defs[q.id] = q
	_dialogs = JSON.parse_string(FileAccess.get_file_as_string("res://data/dialogs/region1.json"))
	reset()


func reset() -> void:
	states.clear()
	progress.clear()
	solutions.clear()
	for id in defs:
		states[id] = "inactive"


func state(id: String) -> String:
	return states.get(id, "inactive")


func start(id: String) -> void:
	if state(id) != "inactive":
		return
	states[id] = "active"
	if defs[id].type == "function":
		solutions[id] = defs[id].function.template
	_check_ready(id)
	quest_changed.emit(id, states[id])


func _check_ready(id: String) -> void:
	var q: Dictionary = defs[id]
	if state(id) != "active":
		return
	if q.has("requires"):
		for r in q.requires:
			if state(r) != "done":
				return
		if q.type == "talk":
			states[id] = "ready"


## Hráč zabil nepřítele – postup kill questů.
func on_enemy_killed(kind: String) -> void:
	for id in defs:
		var q: Dictionary = defs[id]
		if q.type == "kill" and state(id) == "active" and q.kill.kind == kind:
			progress[id] = int(progress.get(id, 0)) + 1
			if progress[id] >= int(q.kill.count):
				states[id] = "ready"
			quest_changed.emit(id, states[id])


## Otestuje řešení function questu. Vrací {ok, results: [{args, expect, got, pass}], compile_errors}.
func run_tests(id: String, code: String) -> Dictionary:
	var q: Dictionary = defs[id]
	solutions[id] = code
	return test_function(q.function, code)


static func test_function(fdef: Dictionary, code: String) -> Dictionary:
	var rt := CppLiteRuntime.new()
	var c: Dictionary = rt.compile(code, {"phase": int(fdef.get("phase", GameState.language_phase))}, GameState.language)
	var out := {"ok": false, "results": [], "compile_errors": c.diagnostics.filter(func(d): return d.severity == "error")}
	if not c.ok or not rt.has_function(fdef.entry):
		return out
	rt.set_host(func(_fn, _args): return null)
	var all_ok := true
	for t in fdef.tests:
		var r: Dictionary = rt.run(fdef.entry, t.args, {"max_steps": 10000})
		var got = r.return_value if r.ok else r.error_kind
		var expect = t.expect
		if typeof(expect) == TYPE_DICTIONARY:
			var ok_fields: bool = r.ok and typeof(got) == TYPE_DICTIONARY
			if ok_fields:
				for k in expect:
					ok_fields = ok_fields and str(got.get(k)) == str(expect[k])
			all_ok = all_ok and ok_fields
			out.results.append({"args": t.args.map(func(a): return a.get("amount", a) if typeof(a) == TYPE_DICTIONARY else a),
				"expect": expect, "got": {"amount": got.get("amount")} if typeof(got) == TYPE_DICTIONARY else got, "pass": ok_fields})
			continue
		var passed: bool = r.ok and (absf(float(got) - float(expect)) < 0.0001 if typeof(expect) in [TYPE_FLOAT, TYPE_INT] and typeof(got) in [TYPE_FLOAT, TYPE_INT] else got == expect)
		if typeof(expect) == TYPE_FLOAT and typeof(got) == TYPE_INT and r.ok:
			passed = absf(float(got) - float(expect)) < 0.0001
		all_ok = all_ok and passed
		out.results.append({"args": t.args, "expect": expect, "got": got, "pass": passed})
	out.ok = all_ok
	return out


## Splnění function questu (testy prošly) → hotovo + odměny.
func submit_solution(id: String, code: String) -> bool:
	var r := run_tests(id, code)
	if not r.ok:
		return false
	complete(id)
	return true


func complete(id: String) -> void:
	if state(id) == "done":
		return
	states[id] = "done"
	_give_rewards(defs[id])
	quest_changed.emit(id, "done")
	reward_message.emit("%s: %s" % [Loc.t("ui.quest_done"), Loc.pick(defs[id], "title")])
	for other in defs:
		_check_ready(other)
		if state(other) == "ready":
			quest_changed.emit(other, "ready")
	GameState.autosave()


func _give_rewards(q: Dictionary) -> void:
	var r: Dictionary = q.get("rewards", {})
	GameState.xp += int(r.get("xp", 0))
	GameState.materials += int(r.get("materials", 0))
	for c in r.get("codex", []):
		GameState.unlock_codex(c)
	if r.has("item"):
		var it := ItemData.create(r.item.slot, r.item.tier)
		GameState.inventory.append(it)
		reward_message.emit("%s: %s" % [Loc.t("ui.new_item"), it.display_name])
	if r.has("phase") and int(r.phase) > GameState.language_phase:
		GameState.set_phase(int(r.phase))
		reward_message.emit(Loc.t("ui.phase_unlocked"))


# ---------------------------------------------------------------- dialogy

func dialog_for(npc: String) -> Array:
	return _dialogs.get(npc, [])


## Vybere první uzel dialogu, jehož podmínky platí.
func pick_node(npc: String) -> Dictionary:
	for n in dialog_for(npc):
		if n.get("only_next", false):
			continue   # uzel dosažitelný jen přes „next“ z jiného uzlu
		if n.has("if") and not check(n["if"]):
			continue
		if n.has("if_not") and check(n["if_not"]):
			continue
		return n
	return {}


func node_by_id(npc: String, id: String) -> Dictionary:
	for n in dialog_for(npc):
		if n.id == id:
			return n
	return {}


func check(cond: String) -> bool:
	var parts := cond.split(":")
	var id := parts[1] if parts.size() > 1 else ""
	match parts[0]:
		"quest_started": return state(id) != "inactive"
		"quest_active": return state(id) == "active"
		"quest_ready": return state(id) == "ready"
		"quest_done": return state(id) == "done"
	return false


func run_actions(actions: String) -> void:
	for a in actions.split(";", false):
		var p := a.split(":")
		match p[0]:
			"start_quest": start(p[1])
			"complete_quest": complete(p[1])
			"open_quest": request_ui.emit("open_quest", p[1])
			"open_smithy": request_ui.emit("open_smithy", "")


func to_dict() -> Dictionary:
	return {"states": states, "progress": progress, "solutions": solutions}


func from_dict(d: Dictionary) -> void:
	reset()
	states.merge(d.get("states", {}), true)
	progress = d.get("progress", {})
	solutions = d.get("solutions", {})
