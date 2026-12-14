extends Node3D
## Dva kupci se musí dostat na cestu živí; porážka i zpomalení útočníků jsou platné postupy.

signal finished(success: bool)

var game: Node
var crew: Array[Member] = []
var _attackers: Array[Enemy] = []
var _elapsed := 0.0
var _finished := false


class Member extends Node3D:
	var is_dead := false
	var hp := 23
	var shield := 0
	var shield_left := 0.0

	func _ready() -> void:
		var picture := AnimatedSprite3D.new()
		picture.sprite_frames = CharacterFrames.load_frames("npc_merchant")
		Visual.setup_sprite(picture, 64, 2)
		add_child(picture)
		picture.play("walk_down")
		add_child(Visual.blob_shadow(0.35))

	func guard(amount: int, seconds: float) -> void:
		if seconds > 0.0:
			shield = maxi(shield, mini(16, floori(amount * 0.5)))
			shield_left = maxf(shield_left, seconds)

	func take_damage(amount: int, _element: int, _source: Node) -> void:
		var absorbed := mini(shield, amount)
		shield -= absorbed
		hp = maxi(0, hp - (amount - absorbed))
		is_dead = hp <= 0
		if is_dead:
			hide()


func _ready() -> void:
	for offset in [-0.38, 0.38]:
		var member := Member.new()
		member.position = Vector3(offset, 0.0, 0.35)
		add_child(member)
		member.add_to_group("escort_crew")
		crew.append(member)
	var cs := Loc.language == "cs"
	game.hud.log_message("Oba kupci se musí dostat na cestu. Štít, který sešleš poblíž, chrání i je." if cs else "Get both merchants to the road. Shields you cast nearby protect them too.", "warning")


func _physics_process(delta: float) -> void:
	if _finished:
		return
	if crew.any(func(member): return member.is_dead):
		_finish(false)
		return
	_elapsed += delta
	if _attackers.is_empty() and _elapsed >= 0.45:
		for i in 2:
			var side := -1.0 if i == 0 else 1.0
			var enemy: Enemy = game.spawn_enemy("bandit", global_position + Vector3(side * 2.0, 0.0, 2.2))
			enemy.target = crew[i]
			enemy.state = Enemy.State.CHASE
			_attackers.append(enemy)
	for member in crew:
		member.shield_left -= delta
		if member.shield_left <= 0.0:
			member.shield = 0
		member.position.z = move_toward(member.position.z, 3.2, delta * 0.65)
		if game.world.has_relief():
			member.global_position = game.world.grounded(member.global_position)
	if crew.all(func(member): return is_equal_approx(member.position.z, 3.2)):
		_finish(true)


func _finish(success: bool) -> void:
	_finished = true
	for enemy in _attackers:
		if is_instance_valid(enemy):
			game.enemies.erase(enemy)
			if enemy.is_alive():
				enemy.queue_free()
	finished.emit(success)
