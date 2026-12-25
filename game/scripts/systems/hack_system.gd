class_name HackSystem
extends Node
## Hackování kouzel bossů a střel monster (D-276): hra se zastaví a hráč přepíše kód kouzla. Měnit smí cokoliv,
## jen se musí vejít do Hack Points. Kód, který nejde spustit, kouzlo odpálí hráči v rukou.

signal session_started(projectile: BossProjectile)
signal session_ended(result: Dictionary)

const RANGE := 9.0

var player: Node3D
var editor: HackEditor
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
		if d < best_d and p.is_within_hack_range(player):
			best_d = d
			best = p
	return best


func try_start() -> bool:
	var p := nearest_hackable()
	if p == null:
		return false
	start(p)
	return true


func start(p: BossProjectile) -> void:
	active = p
	Engine.time_scale = 0.0
	editor.open_session(p.def, p.code)
	Audio.play_sfx("hack_open")
	session_started.emit(p)


## Volá editor po potvrzení nebo vzdání se.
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
		var used := def.hack_points_used(code)
		var most := Settings.hack_points(int(def.meta.hack_points))
		if used > most:
			result.outcome = "too_many_points"
			result.message = ("Moc úprav (%d/%d Hack Points)." if Loc.language == "cs" else "Too many edits (%d/%d Hack Points).") % [used, most]
		else:
			result.merge(p.apply_hack(code), true)
			Audio.play_sfx("hack_ok" if result.outcome in ["applied", "broken", "reflected"] else "error")
	else:
		result.message = "Hack zrušen." if Loc.language == "cs" else "Hack cancelled."
	if result.outcome == "too_many_points" or reason != "submit":
		p.hacked = true
		p.remove_from_group("hackable")
	session_ended.emit(result)
	return result
