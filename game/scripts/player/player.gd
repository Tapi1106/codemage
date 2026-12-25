class_name Player
extends CharacterBody3D
## Hráč: 8směrný pohyb relativně ke kameře, dash, billboard sprite se 4 směry.

signal died
signal damaged(amount: int, source: Node)
signal stats_changed
signal appearance_changed

const GearAppearance = preload("res://scripts/systems/gear_appearance.gd")

@export var max_hp := 100
@export var max_mana := 100
@export var mana_regen := 6.0   ## many za sekundu

var hp := 100
var mana := 100.0
var magic := 0.0
var action_multiplier := 1.0     ## násobek síly akcí aktuálního kouzla (typ × magie)
var current_cast_id := 0
var shield_points := 0
var _guard_recovery_cd := 0.0
var _shield_time := 0.0
var _stun_time := 0.0
var slow_time := 0.0
var gust := Vector3.ZERO
var _invuln := 0.0
var caster: SpellCaster
var world: GridWorld
var _step_timer := 0.0
const STEP_INTERVAL := 0.34
const SURFACES := {"grass": "grass", "forest": "grass", "cobble": "stone", "plaza": "stone", "planks": "wood",
	"path": "dirt", "sand": "dirt", "mud": "dirt", "furrows": "dirt", "crops": "dirt", "water": "wood"}
var _shield_sprite: Sprite3D

@export var speed := 4.0
@export var dash_speed := 13.0
@export var dash_time := 0.14
@export var dash_cooldown := 0.6
@export var character := "player"

var camera: FollowCamera
var sprite: AnimatedSprite3D
var facing := "down"          ## down | up | side
var facing_left := false
var mouse_look := false
var move_input := Vector2.ZERO
var is_dead := false
var _action_anim := ""        ## cast / hit / death – přebíjí chůzi, dokud nedohraje
var _dash_left := 0.0
var _dash_cd := 0.0
var _dash_dir := Vector3.ZERO
var _visual_root: Node3D


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.0
	shape.shape = capsule
	shape.position.y = 0.5
	floor_snap_length = 0.38
	add_child(shape)

	_visual_root = Node3D.new()
	_visual_root.name = "Visual"
	add_child(_visual_root)

	_visual_root.add_child(Visual.blob_shadow(0.42))

	sprite = AnimatedSprite3D.new()
	sprite.name = "Sprite"
	sprite.sprite_frames = GearAppearance.frames() if character == "player" else CharacterFrames.load_frames(character)
	if character == "player":
		Equipment.changed.connect(_refresh_equipment_sprite)
	Visual.setup_sprite(sprite, 64, 2)
	sprite.animation_finished.connect(_on_animation_finished)
	_visual_root.add_child(sprite)
	_apply_billboard_scale()
	play_anim("idle")

	_shield_sprite = Sprite3D.new()
	_shield_sprite.texture = load("res://assets/sprites/effects/shield.png")
	_shield_sprite.hframes = 4
	_shield_sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_shield_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_shield_sprite.pixel_size = Visual.SPRITE_PIXEL * 2.6
	_shield_sprite.shaded = false
	_shield_sprite.position.y = 0.75
	_shield_sprite.visible = false
	_visual_root.add_child(_shield_sprite)

	add_to_group("player")
	Entities.register(self)
	if GameState.player_stats.is_empty():
		BuildSystem.apply_saved()
	apply_stats(GameState.player_stats)
	hp = max_hp
	mana = max_mana
	caster = SpellCaster.new()
	caster.name = "SpellCaster"
	caster.player = self
	add_child(caster)


func _refresh_equipment_sprite() -> void:
	var frames := GearAppearance.frames()
	if frames == sprite.sprite_frames:
		return
	var current_animation := sprite.animation
	var current_frame := sprite.frame
	var progress := sprite.frame_progress
	var playing := sprite.is_playing()
	sprite.sprite_frames = frames
	sprite.animation = current_animation
	sprite.set_frame_and_progress(current_frame, progress)
	if playing:
		sprite.play(current_animation)
	appearance_changed.emit()


func _apply_billboard_scale() -> void:
	Visual.setup_sprite(sprite, 64, 2)


func set_camera(cam: FollowCamera) -> void:
	camera = cam
	if sprite:
		_apply_billboard_scale()


func set_first_person(enabled: bool) -> void:
	sprite.visible = not enabled


## Vstup jako vektor obrazovky (x doprava, y dolů) – lze nastavit i z testů.
func read_input() -> Vector2:
	return Input.get_vector("move_left", "move_right", "move_up", "move_down")


func _physics_process(delta: float) -> void:
	if is_dead:
		velocity = Vector3.ZERO
		return
	_tick_stats(delta)
	move_input = read_input() if _stun_time <= 0.0 else Vector2.ZERO
	var world_dir := screen_to_world(move_input)
	_dash_cd = maxf(0.0, _dash_cd - delta)
	if Input.is_action_just_pressed("dash") and _dash_cd <= 0.0 and world_dir.length() > 0.1:
		start_dash(world_dir)
	if _dash_left > 0.0:
		_dash_left -= delta
		velocity = _dash_dir * dash_speed
	else:
		var pace := speed * (SWIM_SPEED if is_swimming() else (WADE_SPEED if is_wading() else 1.0))
		if slow_time > 0.0:
			pace *= 0.65
		velocity.x = world_dir.x * pace + gust.x
		velocity.z = world_dir.z * pace + gust.z
	gust = gust.move_toward(Vector3.ZERO, delta * 12.0)
	var grounded := is_on_floor()
	if grounded and velocity.y <= 0.0:
		velocity.y = 0.0
		if _airborne:
			_land()
	else:
		velocity.y -= GRAVITY * delta
	if world != null:
		velocity.y = world.buoyancy(global_position, velocity.y)
		if _airborne and velocity.y <= 0.0 and is_swimming():
			_airborne = false      # dopad do vody
			DustPuff.spawn(get_parent(), global_position + Vector3.UP * GridWorld.SWIM_DEPTH, "water", true)
	if Input.is_action_just_pressed("jump") and _stun_time <= 0.0:
		jump()
	move_and_slide()
	if world != null and global_position.y < world.height_at(global_position.x, global_position.z) - 5.0:
		global_position = world.player_start + Vector3.UP * 0.05
		for terrain: WorldTerrain in get_tree().get_nodes_in_group("world_terrain"):
			terrain.ensure_around(terrain.world_position(self), 1)      # ať nepropadne znovu nepostavenou zemí
		velocity = Vector3.ZERO
		_dash_left = 0.0
		if camera:
			camera.snap_to_target()
	_sink(delta)
	_footsteps(delta)
	_update_facing(Vector2.UP if mouse_look else move_input)
	_update_animation()


func _footsteps(delta: float) -> void:
	if move_input.length() < 0.1 or world == null:
		_step_timer = 0.0
		return
	_step_timer -= delta
	if _step_timer <= 0.0:
		_step_timer = STEP_INTERVAL
		var surface := surface_under()
		Audio.footstep(surface)
		if not _airborne:
			var level := world.water_surface(global_position.x, global_position.z) if is_wading() else -INF
			DustPuff.spawn(get_parent(), Vector3(global_position.x, maxf(global_position.y, level), global_position.z), surface)   # D-181


## Povrch pod hráčem (pro zvuk kroků).
func surface_under() -> String:
	if world == null:
		return "grass"
	var cx := int(floor(global_position.x))
	var cz := int(floor(global_position.z))
	if world.cell_char(cx, cz) == "B" and not world.is_under_bridge(global_position):
		return "wood"
	var g := world.ground_char(cx, cz)
	if not GridWorld.GROUND.has(g):
		return "grass"
	return SURFACES.get(GridWorld.GROUND[g][0], "grass")


# ---------------------------------------------------------------- skok (D-164)
const GRAVITY := 20.0
const JUMP_VELOCITY := 7.2       ## výška skoku ≈ 1,3 m, ve vzduchu ≈ 0,7 s
const JUMP_CLEAR := 0.45         ## od této výšky nad zemí přeletí kouzlo bosse pod hráčem
var _airborne := false
var _sprite_base := Vector3.ZERO


## Skok (mezerník): jen ze země. Ve vzduchu přeskočíš kouzla bosse a nízké střely nestvůr.
func jump() -> bool:
	if is_dead or _airborne or not (is_on_floor() or is_swimming() or jump_height() <= 0.08):
		return false
	velocity.y = JUMP_VELOCITY
	_airborne = true
	Audio.play_sfx("swing", -10.0, 1.4)
	_squash(Vector3(0.85, 1.18, 1.0), 0.08, 0.2)
	return true


func _squash(k: Vector3, t_in: float, t_out: float) -> void:
	if sprite == null:
		return
	if _sprite_base == Vector3.ZERO:
		_sprite_base = sprite.scale
	var tw := create_tween()
	tw.tween_property(sprite, "scale", _sprite_base * k, t_in)
	tw.tween_property(sprite, "scale", _sprite_base, t_out)


func is_jumping() -> bool:
	return _airborne


## Výška nad zemí, ve vodě nad polohou plavce (pro kouzla, která mají přeletět pod hráčem).
func jump_height() -> float:
	if world == null:
		return maxf(0.0, global_position.y)
	var surface := world.water_surface(global_position.x, global_position.z)
	var base := surface - GridWorld.SWIM_DEPTH if surface > -INF and (world.cell_char(floori(global_position.x), floori(global_position.z)) != "B" or world.is_under_bridge(global_position)) \
		else world.height_at(global_position.x, global_position.z)
	return maxf(0.0, global_position.y - base)


func _land() -> void:
	_airborne = false
	Fx.burst(get_parent(), global_position + Vector3(0, 0.05, 0), 0, 10)
	DustPuff.spawn(get_parent(), global_position, surface_under(), true)   # D-181: kroužek prachu po dopadu
	_squash(Vector3(1.15, 0.85, 1.0), 0.06, 0.14)


func start_dash(world_dir: Vector3) -> void:
	caster.on_dodge()
	Equipment.on_dash(self)
	_dash_dir = world_dir.normalized()
	_dash_left = dash_time
	_dash_cd = dash_cooldown


var glow_time := 0.0   ## D-152: jak dlouho ještě svítí po seslání světelného kouzla (oheň, blesk, světlo)


func is_glowing() -> bool:
	return glow_time > 0.0


## Seslané kouzlo s elementem, který svítí, tě v noci prozradí.
func note_cast_element(element: int) -> void:
	if element in [1, 3, 7]:
		if GameState.is_night() and glow_time <= 0.0 and not GameState.flags.has("night_light_hint"):
			GameState.flags.append("night_light_hint")
			var g := get_tree().current_scene
			if g and g.get("hud"):
				g.hud.log_message("Ve tmě tě světlo kouzla prozradí – nestvůry tě teď uvidí z dálky. Led, jed nebo stín svítí méně." if Loc.language == "cs"
					else "In the dark, a glowing spell gives you away – monsters can now see you from afar. Ice, poison or shadow glow less.", "warning")
		glow_time = 3.0


## D-150: okno dokonalého úskoku – během úskoku a 0,12 s po něm nabitý útok bosse mine.
func is_dodging() -> bool:
	return _dash_left > 0.0 or (_dash_cd > 0.0 and dash_cooldown - _dash_cd < dash_time + 0.12)


func recent_dodge_direction() -> Vector3:
	return _dash_dir if _dash_cd > 0.0 else Vector3.ZERO


func is_dashing() -> bool:
	return _dash_left > 0.0


## Směr ze vstupu obrazovky do světa podle natočení kamery.
## D-247: vodou se dá brodit, jen pomaleji – most je pořád rychlejší cesta.
const WADE_SPEED := 0.65
const SWIM_SPEED := 0.6


## D-255: v hluboké vodě hráč plave – drží se u hladiny, dá se přeplavat i vylézt kterýmkoli břehem.
func is_swimming() -> bool:
	return world != null and world.water_surface(global_position.x, global_position.z) - global_position.y > GridWorld.SWIM_DEPTH - 0.12


## D-277: ve vodě je postava po pás, i když tělo ve hře drží mělčeji (dno u břehu, vztlak). Klesá jen obrázek.
const WAIST := 0.72
var _staff_on_back := false
var paddling := false      ## je po pás ve vodě: plave a nemá volné ruce na kouzla

func _sink(delta: float) -> void:
	var goal := 0.0
	paddling = false
	if is_wading():
		var depth := world.water_surface(global_position.x, global_position.z) - global_position.y
		goal = minf(0.0, depth - WAIST * smoothstep(-0.05, 0.35, depth)) if depth > -0.05 else 0.0
		paddling = depth > (0.15 if _staff_on_back else 0.25)
	_visual_root.position.y = move_toward(_visual_root.position.y, goal, 3.0 * delta)


func is_wading() -> bool:
	if world == null:
		return false
	var x := floori(global_position.x)
	var z := floori(global_position.z)
	return (world.cell_char(x, z) != "B" or world.is_under_bridge(global_position)) and world.ground_char(x, z) == "~"


func screen_to_world(input: Vector2) -> Vector3:
	if input.length() < 0.01:
		return Vector3.ZERO
	var yaw := deg_to_rad(camera.yaw_degrees) if camera else 0.0
	var v := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, yaw)
	return v.limit_length(1.0)


func _update_facing(input: Vector2) -> void:
	if input.length() < 0.2:
		return
	if absf(input.x) > absf(input.y) * 0.9:
		facing = "side"
		facing_left = input.x < 0.0
	else:
		facing = "up" if input.y < 0.0 else "down"


func _update_animation() -> void:
	if _action_anim != "":
		return
	if paddling != _staff_on_back and sprite.sprite_frames.has_animation("stow_down"):
		_staff_on_back = paddling             # hůl na záda, na břehu stejnou cestou zpátky do ruky
		play_action("stow", not paddling)
		return
	if _staff_on_back:
		play_anim("swim" if move_input.length() > 0.1 else "tread")
		return
	play_anim("walk" if move_input.length() > 0.1 else "idle")


func play_anim(anim: String) -> void:
	var anim_name := "%s_%s" % [anim, facing]
	sprite.flip_h = facing == "side" and facing_left
	if sprite.animation != anim_name or not sprite.is_playing():
		sprite.play(anim_name)


## Jednorázová animace (cast, hit, death).
func play_action(anim: String, backwards := false) -> void:
	_action_anim = anim
	sprite.flip_h = facing == "side" and facing_left
	sprite.play("%s_%s" % [anim, facing], -1.0 if backwards else 1.0, backwards)


func die() -> void:
	if is_dead:
		return
	is_dead = true
	play_action("death")
	died.emit()


func _on_animation_finished() -> void:
	if _action_anim == "death":
		return
	_action_anim = ""
	_update_animation()




# ---------------------------------------------------------------- staty a akce kouzel

## Vlastnosti z buildu (DESIGN 3.8).
func apply_stats(s: Dictionary) -> void:
	if s.is_empty():
		return
	var hp_ratio := float(hp) / float(max(1, max_hp))
	max_hp = int(s.max_hp)
	max_mana = int(s.max_mana)
	mana_regen = BuildSystem.mana_regen_per_second(float(s.regen))
	speed = float(s.speed) * (1.0 + float(Skills.param("wind_haste", "speed", 0.0)))
	magic = float(s.magic)
	hp = clampi(int(round(hp_ratio * max_hp)), 1, max_hp)
	mana = minf(mana, max_mana)
	stats_changed.emit()


func _tick_stats(delta: float) -> void:
	_stun_time = maxf(0.0, _stun_time - delta)
	slow_time = maxf(0.0, slow_time - delta)
	_invuln = maxf(0.0, _invuln - delta)
	glow_time = maxf(0.0, glow_time - delta)
	_guard_recovery_cd = maxf(0.0, _guard_recovery_cd - delta)
	var before := int(mana)
	mana = minf(float(max_mana), mana + mana_regen * delta)
	if _shield_time > 0.0:
		_shield_time -= delta
		_shield_sprite.frame = int(Time.get_ticks_msec() / 120) % 4
		if _shield_time <= 0.0:
			shield_points = 0
			_shield_sprite.visible = false
	if int(mana) != before:
		stats_changed.emit()


## Jednotkový vektor směru pohledu ve světě (x, z).
func facing_vector() -> Vector3:
	if mouse_look or (camera and camera.first_person):
		return screen_to_world(Vector2.UP)
	var v := Vector2.ZERO
	match facing:
		"down": v = Vector2(0, 1)
		"up": v = Vector2(0, -1)
		"side": v = Vector2(-1 if facing_left else 1, 0)
	return screen_to_world(v)


func spell_aim_direction(reach: float) -> Vector3:
	if not is_instance_valid(camera):
		return facing_vector()
	if camera.first_person:
		return camera.project_ray_normal(camera.aim_screen_position())
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or not Input.is_physical_key_pressed(KEY_CTRL):
		return terrain_spell_direction(facing_vector())
	var point := get_viewport().get_mouse_position()
	var start := camera.project_ray_origin(point)
	var ray := camera.project_ray_normal(point)
	var query := PhysicsRayQueryParameters3D.create(start, start + ray * (reach + start.distance_to(global_position)), 1 | 4, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return terrain_spell_direction(facing_vector())
	var direction: Vector3 = hit.position - global_position
	direction.y = 0.0
	return terrain_spell_direction(direction if direction.length_squared() > 0.001 else facing_vector())


## Sklon se změří u nohou při seslání. Střela pak drží stejný směr po celý let.
func terrain_spell_direction(horizontal: Vector3) -> Vector3:
	var direction := Vector3(horizontal.x, 0.0, horizontal.z).normalized()
	if not is_instance_valid(world) or not world.has_relief():
		return direction
	var sample_distance := 0.05
	var start := global_position
	var ahead := start + direction * sample_distance
	direction.y = (world.height_at(ahead.x, ahead.z) - world.height_at(start.x, start.z)) / sample_distance
	return direction.normalized()


func is_stunned() -> bool:
	return _stun_time > 0.0


func stun(seconds: float) -> void:
	_stun_time = maxf(_stun_time, seconds)


func heal(amount: int) -> void:
	hp = mini(max_hp, hp + amount)
	stats_changed.emit()


const POTION_COOLDOWN := 8.0
var _potion_ready_at := 0

## Vypije lektvar (D-273). Vrací text pro hráče.
func drink(what: String) -> String:
	var cs := Loc.language == "cs"
	if int(GameState.potions[what]) <= 0:
		return "Tenhle lektvar nemáš. Prodávají ho alchymisté ve městech." if cs else "You don't have that potion. Alchemists in the cities sell it."
	if (hp >= max_hp) if what == "health" else (mana >= max_mana):
		return "Teď ho nepotřebuješ." if cs else "You don't need it right now."
	var wait := _potion_ready_at - Time.get_ticks_msec()
	if wait > 0:
		return ("Další lektvar za %d s." if cs else "Next potion in %d s.") % ceili(wait / 1000.0)
	GameState.potions[what] -= 1
	_potion_ready_at = Time.get_ticks_msec() + int(POTION_COOLDOWN * 1000.0)
	if what == "health":
		heal(roundi(max_hp * 0.45))
	else:
		mana = minf(float(max_mana), mana + max_mana * 0.5)
		stats_changed.emit()
	Audio.play_sfx("coin", -4.0, 0.7)
	SpellEffects.float_text(get_parent(), global_position, "+HP" if what == "health" else "+Mana", Color("#ff9a8a") if what == "health" else Color("#8fd8ff"), 48)
	return ("Lektvar vypitý. Zbývá: %d." if cs else "You drink the potion. Left: %d.") % int(GameState.potions[what])


## Nocleh v hostinci.
func rest() -> void:
	hp = max_hp
	mana = float(max_mana)
	stats_changed.emit()


## Léčení ze zásahu Světlem (D-122). Se Svatozáří se léčení při plném HP změní ve štít.
func heal_from_light(amount: int) -> void:
	if hp >= max_hp and Skills.has("light_halo"):
		add_shield(mini(shield_points + amount, max_hp / 4), 4.0)
	else:
		heal(amount)


func add_shield(strength: int, seconds: float) -> void:
	shield_points = maxi(shield_points, strength)
	_shield_time = maxf(_shield_time, seconds)
	_shield_sprite.visible = shield_points > 0
	stats_changed.emit()


func recover_guard_mana(amount: int) -> void:
	if _guard_recovery_cd > 0.0 or mana >= float(max_mana):
		return
	mana = minf(float(max_mana), mana + mini(amount, 4))
	_guard_recovery_cd = 2.0
	stats_changed.emit()


func can_take_damage() -> bool:
	return not is_dead and _invuln <= 0.0


## Zásah hráče. element = pořadí enumu Element. Vrací skutečně utržené poškození.
func take_damage(amount: int, element: int, source: Node) -> int:
	if not can_take_damage():
		return 0
	var dmg := amount
	if Skills.has("earth_skin") and dmg > 0:
		dmg = maxi(1, int(round(dmg * (1.0 - float(Skills.param("earth_skin", "reduce", 0.0))))))
	if has_node("/root/Equipment"):
		dmg = get_node("/root/Equipment").filter_incoming_damage(self, dmg, element, source)
	var absorbed := 0
	if shield_points > 0:
		absorbed = mini(shield_points, dmg)
		shield_points -= absorbed
		dmg -= absorbed
		if shield_points <= 0:
			_shield_sprite.visible = false
	var lost := mini(hp, dmg)
	hp = maxi(0, hp - dmg)
	if lost > 0:
		damaged.emit(lost, source)
	_invuln = 0.25
	stats_changed.emit()
	if hp <= 0:
		die()
	else:
		if lost > 0 or absorbed > 0:
			Equipment.fire_event(Equipment.RingEvent.HIT, self)
		if absorbed > 0:
			Equipment.fire_event(Equipment.RingEvent.SHIELD_BLOCK, self)
		if dmg > 0:
			play_action("hit")
	return dmg


## Provede akci z časové osy kouzla (volá ActionQueue).
func perform_action(a: Dictionary) -> void:
	if is_dead:
		return
	match a.type:
		"summon":
			caster.summon_familiar(a)
		"shoot":
			var dir2: Vector2 = a.args[1]
			var power := int(round(float(a.args[2]) * action_multiplier * float(a.get("wand_damage", 1.0))))
			var dmg := Equipment.modify_cast(self, power, int(a.args[0]))
			note_cast_element(int(a.args[0]))
			var origin := global_position + Vector3.UP * 0.5
			if a.args.size() > 5 and a.args[5]:
				origin = global_position + Vector3.UP * FollowCamera.EYE_HEIGHT
				if is_instance_valid(camera) and camera.first_person:
					origin = camera.project_ray_origin(camera.aim_screen_position())
			var proj := Projectile.spawn(get_parent(), self, origin,
				a.args[4] if a.args.size() > 4 else Vector3(dir2.x, 0, dir2.y), dmg, int(a.args[0]), "player",
				float(a.args[3]) if a.args.size() > 3 else -1.0)
			proj.cast_id = current_cast_id
			proj.wand_refund = a.get("wand_refund", {})
		"heal":
			heal(int(round(float(a.args[0]) * action_multiplier)))
		"shield":
			var strength := roundi(float(a.args[0]) * action_multiplier)
			var seconds := float(a.args[1])
			add_shield(strength, seconds)
			for member in get_tree().get_nodes_in_group("escort_crew"):
				if global_position.distance_squared_to(member.global_position) <= 9.0:
					member.guard(strength, seconds)
		"dash":
			var d: Vector2 = a.args[0]
			if d.length() > 0.01:
				start_dash(Vector3(d.x, 0, d.y))
