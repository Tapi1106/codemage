class_name Boss
extends CharacterBody3D
## Boss: chráněný Typovým štítem. Když hráč hackem jeho kouzlo rozbije (poškození ≤ 0, chyba za běhu
## jako přetečení nebo dělení nulou, nebo minutí), boss je omráčený a zranitelný kouzly hráče.
## Fáze podle HP určují, která kouzla sesílá a jak rychle. Čísla: data/balance/boss.json.

signal defeated(boss: Boss)
signal health_changed(hp: int, max_hp: int)
signal announce(text: String, kind: String)
signal stunned(seconds: float, reason: String)
signal shield_restored
signal shield_absorbed(blocked: bool)

@export var boss_id := "type_guardian"
@export var display_name := "Strážce Typů"
@export var sprite_name := "type_guardian"
@export var max_hp := 240
@export var sprite_scale := 1.0    ## menší sprite (vlk) se zvětší
## fáze: [hranice HP v %, seznam kouzel, interval sesílání]
@export var phases: Array = [
	[1.00, ["r1_tlak", "r1_obr", "r1_naboj"], 4.6],
	[0.66, ["r1_tlak", "r1_naboj", "r1_obr"], 4.2],
	[0.33, ["r1_naboj", "r1_tlak", "r1_obr", "r1_presnost"], 3.8],
]

var hp := 240
var practice_next_cast := false
var hold := false   ## boss čeká (např. dokud hráč čte návod k souboji) – nesesílá
var is_boss := true
var weakness := -1
var target: Node3D
var sprite: AnimatedSprite3D
var _cast_timer := 2.5
var _stun := 0.0
var _stun_fx: Node3D
var _defs: Dictionary = {}
var _cast_index := 0
var _dead := false
var _charge_fx: Node3D
var _rune: Node3D
var _manual_announced := false
var _shield_crystal: Node3D
var _charge_total := 0.0
var _charge_left := 0.0
var spell_log: Array = []     ## [{spell, outcome}] – statistika pro testy a výsledky


func _ready() -> void:
	hp = max_hp
	collision_layer = 4
	collision_mask = 1
	add_to_group("enemies")
	add_to_group("bosses")
	Entities.register(self)
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.9
	capsule.height = 2.4
	shape.shape = capsule
	shape.position.y = 1.2
	add_child(shape)
	add_child(Visual.blob_shadow(1.0))
	sprite = AnimatedSprite3D.new()
	sprite.sprite_frames = Enemy._load_frames(sprite_name)
	Visual.setup_sprite(sprite, frame_height(sprite_name), 4, 1.0)
	sprite.scale *= sprite_scale
	sprite.animation_finished.connect(_on_anim_finished)
	add_child(sprite)
	sprite.play("idle_down")
	if boss_id == "type_guardian":
		_build_shield_crystal()
	for phase in phases:
		for id in phase[1]:
			if not _defs.has(id):
				_defs[id] = BossSpellDef.load_def(id)


func _build_shield_crystal() -> void:
	_shield_crystal = Node3D.new()
	_shield_crystal.name = "ShieldCrystal"
	_shield_crystal.position = Vector3(1.7, 0, 0.25)
	add_child(_shield_crystal)
	var stone := CylinderMesh.new()
	stone.bottom_radius = 0.41
	stone.top_radius = 0.32
	stone.radial_segments = 8
	stone.height = 0.17
	var socket := MeshInstance3D.new()
	socket.name = "StoneSocket"
	socket.mesh = stone
	socket.material_override = Visual.world_material(1, 0.14, Color("#6a6279"), false)
	socket.position.y = stone.height * 0.5
	_shield_crystal.add_child(socket)
	var crystal := Visual.model("crystal_1", false)
	crystal.position.y = stone.height * 0.65
	_shield_crystal.add_child(crystal)


## Výška rámečku spritu bosse z JSON (D-124: bossové mají 128 px).
static func frame_height(name: String) -> int:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/enemies/%s.json" % name))
	return int(meta.frame_size[1]) if meta is Dictionary else 96


func is_alive() -> bool:
	return not _dead


func is_stunned() -> bool:
	return _stun > 0.0


func current_phase() -> Array:
	var ratio := float(hp) / float(max_hp)
	var chosen: Array = phases[0]
	for p in phases:
		if ratio <= float(p[0]) + 0.0001:
			chosen = p
	return chosen


func _physics_process(delta: float) -> void:
	if _dead:
		return
	if target == null:
		target = get_tree().get_first_node_in_group("player")
	if _stun > 0.0:
		_stun -= delta
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 90.0)
		sprite.modulate = Color(0.75 + 0.25 * pulse, 0.75 + 0.25 * pulse, 1.3)
		if _stun_fx:
			_stun_fx.rotation.y += delta * 4.0
		if _stun <= 0.0:
			_end_stun()
		return
	sprite.modulate = Color.WHITE
	if _charge_left > 0.0:
		_charge_left -= delta
		var k := 1.0 - _charge_left / maxf(0.01, _charge_total)
		sprite.position.x = randf_range(-1.0, 1.0) * 0.04 * k
		sprite.modulate = Color(1.0 + 0.5 * k * absf(sin(k * 30.0)), 1.0, 1.0 - 0.2 * k)
		if Engine.get_physics_frames() % 6 == 0:
			SpellEffects.shake(self, 0.03 + 0.1 * k, 0.15)
		if _charge_left <= 0.0:
			_clear_rune()
		if _charge_left <= 0.0 and _charge_fx:
			_charge_fx.queue_free()
			_charge_fx = null
	else:
		sprite.position.x = 0.0
	if hold:
		return
	_cast_timer -= delta
	if _cast_timer <= 0.0 and target and not target.is_dead:
		var phase := current_phase()
		_cast_timer = float(phase[2])
		var list: Array = phase[1]
		cast_spell(list[_cast_index % list.size()])
		_cast_index += 1


func cast_spell(spell_id: String) -> BossProjectile:
	var p := BossProjectile.new()
	p.setup(_defs[spell_id], self, target)
	if practice_next_cast:
		practice_next_cast = false
		p.practice = true
		p.speed *= 0.65
	get_parent().add_child(p)
	p.global_position = global_position + Vector3(0, 1.6, 0)
	p.resolved.connect(_on_projectile_resolved)
	if p.is_charging():
		_start_charge(p)
		if boss_id == "type_guardian" and not GameState.flags.has("guardian_charge_seen"):
			GameState.flags.append("guardian_charge_seen")
			var key := Controls.key_caption("hack")
			announce.emit(("Dvojitý náboj: [%s] Zvětši jeden dělitel, aby síla byla nejvýš 40, a změň cíl na strazce. Jinak uhni." if Loc.language == "cs" else
				"Twin charge: [%s] Raise one divisor until power is 40 or less, then target strazce. Otherwise dodge.") % key, "warning")
		else:
			announce.emit("%s nabíjí „%s“! Hackni náboj nebo po výstřelu uhni." % [display_name, p.def.display_name()], "warning")
		return p
	sprite.play("attack_down")
	var verb := "odraž ho zpět" if stuns_only_on_reflect() else "rozbij ho"
	announce.emit("%s sesílá „%s“ – stiskni F a %s!" % [display_name, _defs[spell_id].display_name(), verb], "warning")
	return p


## D-124: nabíjení silného útoku – animace „charge“, hučení, varovný pruh na zemi ke hráči, energie
## proudí do bosse a kamera se chvěje čím dál víc. Výstřel (on_charge_released) = úder, záblesk, rázová vlna.
func _start_charge(p: BossProjectile) -> void:
	if sprite.sprite_frames.has_animation("charge_down"):
		sprite.play("charge_down")
	else:
		sprite.play("attack_down")
	Audio.play_sfx("charge", -2.0)
	var color := _charge_color(p)
	if target and is_inside_tree():
		var to := target.global_position - global_position
		to.y = 0.0
		var reach := maxf(6.0, to.length() + 3.0)
		var aim := to.normalized()
		SpellEffects.telegraph(get_parent(), global_position, global_position + aim * reach, 1.6, p._windup, color)
		for angle in [-0.62, 0.62]:
			var fork := global_position + aim * 1.25
			SpellEffects.telegraph(get_parent(), fork, fork + aim.rotated(Vector3.UP, angle) * 2.4,
				0.10, p._windup, color.darkened(0.2))
	_charge_total = p._windup
	_charge_left = p._windup
	# D-150: boss vyryje do země obří runu, která se během nabíjení dokresluje (i v režimu Výkon)
	if is_instance_valid(_rune):
		_rune.queue_free()
	_rune = SpellEffects.ground_rune(get_parent(), global_position, 3.2, p._windup, color)
	if Settings.graphics_quality == Settings.Graphics.PERFORMANCE:
		return
	_charge_fx = Node3D.new()
	add_child(_charge_fx)
	_charge_fx.position = Vector3(0, 1.6, 0)
	var light := Fx.glow(Fx.vis(int(p.def.meta.projectile.get("element", 0))), 0.5, 6.0)
	light.light_color = color
	_charge_fx.add_child(light)
	var suck := GPUParticles3D.new()
	suck.amount = 48 if Settings.graphics_quality == Settings.Graphics.HIGH else 24
	suck.lifetime = 0.6
	suck.draw_pass_1 = Fx.spark_mesh(Fx.vis(int(p.def.meta.projectile.get("element", 0))))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE_SURFACE
	pm.emission_sphere_radius = 3.2
	pm.radial_accel_min = -14.0
	pm.radial_accel_max = -10.0
	pm.gravity = Vector3.ZERO
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	pm.color = color.lerp(Color.WHITE, 0.3)
	suck.process_material = pm
	_charge_fx.add_child(suck)
	var tw := light.create_tween()
	tw.tween_property(light, "light_energy", 5.0, p._windup).set_ease(Tween.EASE_IN)


func _charge_color(p: BossProjectile) -> Color:
	return Skills.element_color(int(p.def.meta.projectile.get("element", 0))).lerp(Color("#ff8b38"), 0.35)


## Výstřel nabitého útoku (volá BossProjectile na konci nabíjení).
func on_charge_released(p: BossProjectile) -> void:
	_charge_left = 0.0
	_clear_rune()
	if _charge_fx:
		_charge_fx.queue_free()
		_charge_fx = null
	if _dead:
		return
	sprite.play("attack_down")
	Audio.play_sfx("boom")
	var color := _charge_color(p)
	SpellEffects.shockwave(get_parent(), global_position, 5.5, color)
	if Settings.graphics_quality != Settings.Graphics.PERFORMANCE:
		SpellEffects.impact(get_parent(), global_position + Vector3(0, 1.4, 0), int(p.def.meta.projectile.get("element", 0)), 2.4)
	SpellEffects.shake(self, 0.35, 0.45)


## Omráčí ho jen odražené kouzlo? (Strážce Typů: rozbité kouzlo se jen zruší, Typový štít drží.)
func stuns_only_on_reflect() -> bool:
	return bool(Balance.boss.get(boss_id, {}).get("stun_only_on_reflect", false))


## Hráč kouzlo rozbil → omráčení (efekt, zvuk, nápis), mezitím je boss zranitelný.
## U bossů se stun_only_on_reflect se kouzlo jen zruší – omráčí je až odraz.
func on_spell_broken(reason: String) -> void:
	if _dead:
		return
	if stuns_only_on_reflect():
		Audio.play_sfx("shatter")
		Fx.burst(get_parent(), global_position + Vector3(0, 1.6, 0), 6, 24)
		announce.emit("Kouzlo zrušeno (%s) – tebe nezraní, ale Typový štít drží. Omráčíš ho jen odrazem: s.target = strazce." % reason, "info")
		return
	var cfg: Dictionary = Balance.boss
	_stun = float(cfg.stun_seconds)
	hp = maxi(0, hp - int(cfg.get("broken_spell_damage", 0)))
	health_changed.emit(hp, max_hp)
	Audio.play_sfx("shatter")
	Fx.burst(get_parent(), global_position + Vector3(0, 1.6, 0), 6, 60)
	_start_stun_fx()
	sprite.play("hit_down")
	announce.emit("Kouzlo rozbito! (%s) Strážce je omráčený – teď ho zasáhni!" % reason, "print")
	stunned.emit(_stun, reason)
	if hp <= 0:
		_die()


func _clear_rune() -> void:
	if is_instance_valid(_rune):
		var r := _rune
		_rune = null
		var tw := r.create_tween()
		tw.tween_property(r, "scale", Vector3(1.4, 1.0, 1.4), 0.25)
		tw.tween_callback(r.queue_free)


func _start_stun_fx() -> void:
	_charge_left = 0.0
	_clear_rune()
	if _charge_fx:
		_charge_fx.queue_free()
		_charge_fx = null
	if _stun_fx:
		return
	_stun_fx = Node3D.new()
	_stun_fx.position = Vector3(0, 2.9, 0)
	add_child(_stun_fx)
	for i in 4:
		var star := Sprite3D.new()
		star.texture = load("res://assets/sprites/effects/spark_lightning.png")
		star.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		star.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		star.shaded = false
		star.pixel_size = Visual.SPRITE_PIXEL * 4.0
		var a := TAU * i / 4.0
		star.position = Vector3(cos(a) * 0.8, 0, sin(a) * 0.8)
		_stun_fx.add_child(star)
	_stun_fx.add_child(Fx.glow(3, 2.5, 4.0))


func reflected_charge_goal() -> Vector3:
	if is_instance_valid(_shield_crystal) and _shield_crystal.visible:
		return _shield_crystal.global_position + Vector3.UP * 0.55
	return global_position + Vector3.UP * 1.4


func on_charge_reflected(amount: int, element: int) -> void:
	if _dead:
		return
	if is_instance_valid(_shield_crystal) and _shield_crystal.visible:
		SpellEffects.shockwave(get_parent(), _shield_crystal.global_position, 2.4, Color("#85e5ee"))
		_shield_crystal.hide()
		announce.emit("Náboj rozbil krystal napájející štít." if Loc.language == "cs" else "The charge shattered the crystal powering the shield.", "print")
	on_spell_reflected(amount, element)


func _end_stun() -> void:
	if is_instance_valid(_shield_crystal):
		_shield_crystal.show()
	if _stun_fx:
		_stun_fx.queue_free()
		_stun_fx = null
	sprite.modulate = Color.WHITE
	shield_restored.emit()
	announce.emit("Strážce se vzpamatoval – Typový štít je zpět.", "info")


func _on_projectile_resolved(p: BossProjectile, outcome: String) -> void:
	spell_log.append({"spell": p.def.id, "outcome": outcome, "hacked": p.hacked})
	match outcome:
		"practice":
			announce.emit("Cvičná střela ti neublížila. Další střely už zraňují." if Loc.language == "cs" else
				"The practice bolt did not hurt you. The next bolts can deal damage.", "info")
		"miss": announce.emit("Kouzlo minulo!", "info")
		"dodged": announce.emit("Dokonalý úskok – nabitý útok tě minul!", "print")
		"jumped": announce.emit("Přeskočil jsi kouzlo!", "print")


func defeat_tip() -> String:
	var cs := Loc.language == "cs"
	var broken := 0
	var reflected := 0
	var charged_hit := false
	var hits := 0
	for entry in spell_log:
		match entry.outcome:
			"broken": broken += 1
			"reflected": reflected += 1
			"hit":
				hits += 1
				charged_hit = charged_hit or entry.spell == "r1_naboj"
	if stuns_only_on_reflect() and broken > 0 and reflected == 0:
		var reflection := "target = strazce" if GameState.coding_language == "python" else "s.target = strazce"
		return ("Zrušením ses ubránil. Štít sundáš odrazem. V hacku nastav %s." if cs else
			"Canceling protected you. To drop the shield, reflect a spell by setting %s.") % reflection
	if charged_hit:
		return "Zasáhl tě Dvojitý náboj. Při nabíjení ho oslab hackem nebo po výstřelu uhni stranou." if cs else "Twin Charge hit you. While it charges, weaken it with a hack or dodge sideways when it fires."
	if reflected > 0 and stuns_only_on_reflect():
		return "Odraz fungoval. Hned po něm sesílej vlastní kouzla, dokud je Strážce omráčený." if cs else "Your reflection worked. Cast your own spells immediately while the Guardian is stunned."
	if hits > 0 and broken == 0 and reflected == 0:
		var action := Controls.key_caption("hack")
		return ("Zasáhlo tě nepřátelské kouzlo. Až uvidíš další letící střelu, zkus [%s]." if cs else "An enemy spell hit you. Try [%s] when the next projectile is in flight.") % action
	return ""


## Hráč kouzlo hackem odrazil (s.target = sesílatel) a zasáhlo bosse: plné poškození mimo štít + omráčení.
func on_spell_reflected(amount: int, _element: int) -> void:
	if _dead:
		return
	_stun = float(Balance.boss.stun_seconds)
	hp = maxi(0, hp - amount)
	health_changed.emit(hp, max_hp)
	Audio.play_sfx("shatter")
	Fx.burst(get_parent(), global_position + Vector3(0, 1.6, 0), 6, 60)
	_start_stun_fx()
	sprite.play("hit_down")
	announce.emit("Odraz! Vlastní kouzlo Strážci ubralo %d HP a omráčilo ho – teď útoč naplno!" % amount, "print")
	stunned.emit(_stun, "odraz")
	if hp <= 0:
		_die()


## Typový štít Strážce tlumí zásahy. Rozbití kouzla ho dočasně vypne.
func take_hit(amount: int, _element: int, _source: Node) -> int:
	if _dead:
		return 0
	sprite.play("hit_down")
	var multiplier := float(Balance.boss.stunned_damage_multiplier)
	if _stun <= 0.0:
		multiplier = float(Balance.boss.type_guardian.shield_damage_multiplier) if boss_id == "type_guardian" else 0.0
		if multiplier == 0.0:
			shield_absorbed.emit(true)
			announce.emit("Štít pohltil kouzlo. Nejdřív rozbij kouzlo bosse!", "info")
			return 0
	if _stun > 0.0 and boss_id == "hydra" and GameState.flags.has("manual:hydra"):
		multiplier *= 1.25      # D-153: starý návod z ruin Bažiny
		if not _manual_announced:
			_manual_announced = true
			announce.emit("Starý návod: šupiny omráčené Hydry změkly – zásahy +25 %!", "print")
	var dmg := maxi(1, roundi(amount * multiplier)) if amount > 0 else 0
	if _stun <= 0.0:
		if dmg < amount:
			shield_absorbed.emit(false)
		announce.emit("Typový štít ztlumil zásah. Poškození %d. Odraž jeho kouzlo zpět (F) – omráčí ho a pak udeř naplno!" % dmg, "info")
	elif dmg > 0:
		announce.emit("Zásah! Poškození %d." % dmg, "print")
	hp = maxi(0, hp - dmg)
	health_changed.emit(hp, max_hp)
	if hp <= 0:
		_die()
	return dmg





func _die() -> void:
	_clear_rune()
	_dead = true
	if is_instance_valid(_shield_crystal):
		_shield_crystal.hide()
		_shield_crystal.queue_free()
	_charge_left = 0.0
	if _charge_fx:
		_charge_fx.queue_free()
		_charge_fx = null
	SpellEffects.shake(self, 0.4, 0.8)
	if _stun_fx:
		_stun_fx.queue_free()
		_stun_fx = null
	remove_from_group("enemies")
	collision_layer = 0
	for p in get_tree().get_nodes_in_group("hackable"):
		p.queue_free()
	sprite.play("death_down")
	announce.emit("%s poražen!" % display_name, "print")
	defeated.emit(self)


func _on_anim_finished() -> void:
	if not _dead:
		sprite.play("idle_down")
