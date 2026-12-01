class_name HackSystem
extends Node
## Hackování kouzel bossů: zpomalení času, editor s Hack Points a časovým limitem (reálný čas).

signal session_started(projectile: BossProjectile)
signal session_ended(result: Dictionary)

const SLOW_TIME := 0.05
const RANGE := 9.0

var player: Node3D
var editor: HackEditor
var difficulty_time_scale := 1.0     ## nastavení obtížnosti: násobí časový limit (0 = bez limitu)
var active: BossProjectile


func _process(_delta: float) -> void:
	if active == null and Input.is_action_just_pressed("hack") and not get_tree().paused:
		try_start()


func nearest_hackable() -> BossProjectile:
	var best: BossProjectile = null
	var best_d := INF
	for p in get_tree().get_nodes_in_group("hackable"):
		if not p.is_hackable():
			continue
		var d: float = p.global_position.distance_to(player.global_position)
		if d < best_d and d < float(p.def.meta.projectile.get("hack_range", RANGE)):
			best_d = d
			best = p
	return best


func try_start() -> bool:
	var p := nearest_hackable()
	if p == null:
		return false
	start(p)
	return true


## freeze = čas se zastaví úplně a limit zmizí (prolog, režim Učeň – DESIGN_ONBOARDING §3, §6).
func start(p: BossProjectile, freeze := false) -> void:
	active = p
	var mode := Settings.mode()
	freeze = freeze or bool(p.def.meta.get("freeze", false)) or bool(mode.get("hack_freeze", false))
	Engine.time_scale = 0.0 if freeze else SLOW_TIME
	var limit := 0.0 if freeze else float(p.def.meta.get("time_limit", 20)) * difficulty_time_scale * float(mode.get("hack_time_scale", 1.0))
	editor.open_session(p.def, p.code, limit)
	Audio.play_sfx("hack_open")
	session_started.emit(p)


## Volá editor po potvrzení / vypršení času / vzdání se.
func finish(code: String, reason: String) -> Dictionary:
	var result := {"reason": reason, "outcome": "original"}
	var p := active
	active = null
	Engine.time_scale = 1.0
	if p == null or not is_instance_valid(p):
		session_ended.emit(result)
		return result
	if reason == "submit":
		var def := p.def
		if not def.respects_locks(code):
			result.outcome = "locked_violation"
			result.message = "Změnil jsi zamčený řádek – hack se nepovedl."
		elif def.hack_points_used(code) > Settings.hack_points(int(def.meta.hack_points)):
			result.outcome = "too_many_points"
			result.message = "Moc úprav (%d/%d Hack Points)." % [def.hack_points_used(code), Settings.hack_points(int(def.meta.hack_points))]
		else:
			result.merge(p.apply_hack(code), true)
			Audio.play_sfx("hack_ok" if result.outcome in ["applied", "broken", "reflected"] else "error")
	else:
		result.message = "Čas vypršel – kouzlo letí v původní podobě." if reason == "timeout" else "Hack zrušen."
	if result.outcome in ["locked_violation", "too_many_points", "compile_error"] or reason != "submit":
		p.hacked = true
		p.remove_from_group("hackable")
	session_ended.emit(result)
	return result
