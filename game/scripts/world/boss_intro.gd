class_name BossIntro
extends Node
## D-190: cinematic příchodu bosse. Kamera nejdřív proletí arénou (široký záběr kolem bosse),
## pak se z nízkého úhlu zblízka dívá, jak se boss objeví – vyleze ze země, skočí z výšky, zhmotní se
## nebo se „vyrenderuje“ z chyb – zařve a objeví se titulek. Nakonec kamera plynule dojede do pohledu,
## který má hráč zvolený (3. osoba nad postavou, nebo oči postavy v 1. osobě), a hra pokračuje.
## Při dalším příchodu do stejné arény se hraje zkrácená verze. Jakákoli klávesa / klik úvod přeskočí.

signal finished

## styl příchodu, zvuk řevu, prvek pro částice
const STYLE := {
	"type_guardian": ["rise", "roar_stone", 4],
	"two_headed_wolf": ["leap", "roar_beast", 4],
	"avalanche_golem": ["rise", "roar_stone", 4],
	"archivist": ["materialize", "roar_magic", 0],
	"hydra": ["rise_water", "roar_beast", 2],
	"dangling_shadow": ["shadow", "roar_shadow", 8],
	"inheritance_knight": ["leap", "roar_knight", 1],
	"generic_mage": ["materialize", "roar_magic", 0],
	"undefined_behavior": ["glitch", "roar_glitch", 3],
}
const EPITHET := {
	"type_guardian": ["Hlídač prvního svitku", "Keeper of the First Scroll"],
	"two_headed_wolf": ["Postrach Lesa Podmínek", "Terror of the Forest of Conditions"],
	"avalanche_golem": ["Pán Smyčkových hor", "Lord of the Loop Mountains"],
	"archivist": ["Správce Města Funkcí", "Keeper of the City of Functions"],
	"hydra": ["Královna Bažiny Polí", "Queen of the Array Swamp"],
	"dangling_shadow": ["Visící ukazatel z Propasti", "The Dangling Pointer of the Abyss"],
	"inheritance_knight": ["Strážce Citadely", "Warden of the Citadel"],
	"generic_mage": ["Mistr šablon z Věže", "Master of Templates"],
	"undefined_behavior": ["Chaos v srdci Jádra", "Chaos at the Heart of the Core"],
}

## časová osa (s) – plná verze
const FLY_END := 3.0          ## konec průletu arénou
const ENTRANCE := 3.25        ## boss se začne objevovat
const ROAR := 4.55            ## řev + titulek
const BLEND := 6.0            ## začátek přechodu do pohledu hráče
const BLEND_TIME := 1.35
## zkrácená verze (aréna už navštívená)
const SHORT_OFFSET := 2.9     ## o kolik se zkrácená verze posune vpřed (začne rovnou zblízka)

var game: Node
var boss: Boss
var player: Node3D
var cam: Camera3D
var short := false
var t := 0.0
var done := false
var style := "rise"
var _roar := "roar_stone"
var _element := 4
var _skip_from := -1.0        ## čas, kdy hráč úvod přeskočil (rychlejší přechod)
var _layer: CanvasLayer
var _bar_top: ColorRect
var _bar_bottom: ColorRect
var _title: Label
var _subtitle: Label
var _skip_hint: Label
var _fired: Dictionary = {}
var _sprite_base := Vector3.ZERO
var _sprite_scale := Vector3.ONE
var _arena_dir := Vector3.FORWARD   ## vodorovný směr od bosse k hráči
var _from_xf := Transform3D.IDENTITY
var _height := 3.0                 ## výška bosse ve světě (podle spritu) – určuje vzdálenost záběru
var _next_omen := 0.0              ## předzvěsti příchodu během průletu (prach, jiskry)
var _title_back: ColorRect
var _close_angle := INF            ## úhel blízkého záběru (vybere se tak, aby bosse nic nezakrývalo)
var _from_fov := 50.0


static func flag_for(boss_id: String) -> String:
	return "boss_intro:" + boss_id


## Má se úvod hrát? (živý boss v aréně; v testech se scéna nepřidává jako current_scene)
static func wanted(game_node: Node) -> bool:
	if game_node.boss == null or not game_node.boss.is_alive():
		return false
	var arena: String = game_node.scene_file_path.get_file().get_basename()
	if "arena_reward:" + arena in GameState.flags:
		return false
	# v testech (GUT) se úvod sám nespouští – testy ho vytvářejí ručně
	if Settings.running_tests():
		return false
	var current: Node = game_node.get_tree().current_scene
	return current == game_node or current == null


func setup(game_node: Node) -> void:
	game = game_node
	boss = game.boss
	player = game.player
	var spec: Array = STYLE.get(boss.boss_id, ["rise", "roar_stone", 4])
	style = spec[0]
	_roar = spec[1]
	_element = spec[2]
	short = GameState.flags.has(flag_for(boss.boss_id))
	if short:
		t = SHORT_OFFSET
	var away: Vector3 = player.global_position - boss.global_position
	away.y = 0.0
	_arena_dir = away.normalized() if away.length() > 0.5 else Vector3.BACK
	process_mode = Node.PROCESS_MODE_ALWAYS
	name = "BossIntro"


func _ready() -> void:
	# kamera cinematicu
	cam = Camera3D.new()
	cam.name = "CinematicCamera"
	cam.fov = 50.0
	cam.far = 400.0
	game.root3d.add_child(cam)
	cam.current = true
	# hra stojí: hráč, boss, HUD
	player.set_physics_process(false)
	boss.set_physics_process(false)
	game.hud.visible = false
	if game.get("_first_person_hands"):
		game._first_person_hands.visible = false
	if not GameState.flags.has(flag_for(boss.boss_id)):
		GameState.flags.append(flag_for(boss.boss_id))
	# boss se teprve objeví
	_sprite_base = boss.sprite.position
	_sprite_scale = boss.sprite.scale
	var box := boss.sprite.get_aabb()
	_height = clampf(box.size.y * absf(_sprite_scale.y), 1.6, 8.0)
	_apply_entrance(0.0)
	_build_overlay()
	_place_camera()


func _build_overlay() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 40
	add_child(_layer)
	_bar_top = ColorRect.new()
	_bar_bottom = ColorRect.new()
	for bar in [_bar_top, _bar_bottom]:
		bar.color = Color.BLACK
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_layer.add_child(bar)
	_title_back = ColorRect.new()
	_title_back.color = Color(0.02, 0.01, 0.04, 0.0)
	_title_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_title_back)
	_title = _label(72, Color("#ffe3a3"))
	_subtitle = _label(30, Color("#d9c9ee"))
	var lang := 0 if Loc.language == "cs" else 1
	_title.text = boss.display_name.to_upper()
	_subtitle.text = EPITHET.get(boss.boss_id, ["", ""])[lang]
	_skip_hint = _label(18, Color(1, 1, 1, 0.55))
	_skip_hint.text = "Libovolná klávesa – přeskočit" if lang == 0 else "Any key – skip"
	_skip_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT


func _label(size: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0.04, 0.02, 0.06, 0.95))
	l.add_theme_constant_override("outline_size", maxi(6, size / 6))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.modulate.a = 0.0
	_layer.add_child(l)
	return l


func _input(event: InputEvent) -> void:
	if done or t < 0.35 + (SHORT_OFFSET if short else 0.0):
		return
	var pressed: bool = (event is InputEventKey and event.pressed and not event.echo) \
		or (event is InputEventMouseButton and event.pressed) or (event is InputEventJoypadButton and event.pressed)
	if pressed:
		skip()
		get_viewport().set_input_as_handled()


## Přeskočení: boss je hned na místě, kamera rychle dojede do pohledu hráče.
func skip() -> void:
	if t >= BLEND or done:
		return
	_skip_from = t
	_apply_entrance(99.0)
	t = BLEND
	_from_xf = cam.global_transform
	_from_fov = cam.fov


func _process(delta: float) -> void:
	advance(delta)


## Posun časové osy (volá i test).
func advance(delta: float) -> void:
	if done:
		return
	t += delta
	if game.get("_first_person_hands"):
		game._first_person_hands.visible = false
	var blend_time := BLEND_TIME if _skip_from < 0.0 else 0.5
	if t < BLEND:
		_place_camera()
		_apply_entrance(t - ENTRANCE)
		_events()
	else:
		if not _fired.has("blend"):
			_fired["blend"] = true
			_hide_player(false)
			_apply_entrance(99.0)
			_from_xf = cam.global_transform
			_from_fov = cam.fov
		var k := smoothstep(0.0, 1.0, clampf((t - BLEND) / blend_time, 0.0, 1.0))
		var goal: Transform3D = game.camera.global_transform
		cam.global_transform = Transform3D(_from_xf.basis.slerp(goal.basis.orthonormalized(), k).orthonormalized(),
			_from_xf.origin.lerp(goal.origin, k))
		cam.fov = lerpf(_from_fov, game.camera.fov, k)
		if k >= 1.0:
			finish()
	_overlay()


func _omens() -> void:
	if t >= ENTRANCE or t < _next_omen:
		return
	_next_omen = t + 0.45
	var at := boss.global_position
	match style:
		"rise", "rise_water":   # země se chvěje, praská a práší
			DustPuff.spawn(game.root3d, at + Vector3(randf_range(-1.2, 1.2), 0.0, randf_range(-1.2, 1.2)),
				"water" if style == "rise_water" else "dirt", true)
		"materialize", "shadow", "glitch":   # magie se stahuje do jednoho místa
			Fx.burst(game.root3d, at + Vector3(0, 0.6, 0), _element, 10)
		"leap":   # stín dopadu roste
			pass


func _events() -> void:
	_omens()
	if t >= 0.0 and not _fired.has("music"):
		_fired["music"] = true
		Audio.play_sfx("cine_whoosh", -6.0)
	if style in ["rise", "rise_water"] and t >= ENTRANCE - 0.9 and not _fired.has("rumble"):
		_fired["rumble"] = true
		Audio.play_sfx("cine_rumble", -2.0)
	if t >= ENTRANCE and not _fired.has("entrance"):
		_fired["entrance"] = true
		_entrance_fx()
	if t >= ROAR and not _fired.has("roar"):
		_fired["roar"] = true
		Audio.play_sfx(_roar, 0.0)
		if boss.sprite.sprite_frames.has_animation("attack_down"):
			boss.sprite.play("attack_down")
		Fx.burst(game.root3d, boss.global_position + Vector3(0, 1.4, 0), _element, 30)


func _entrance_fx() -> void:
	var at := boss.global_position
	match style:
		"rise", "rise_water":
			for i in 3:
				Fx.burst(game.root3d, at + Vector3(randf_range(-0.8, 0.8), 0.2, randf_range(-0.8, 0.8)), _element, 24)
			DustPuff.spawn(game.root3d, at, "water" if style == "rise_water" else "dirt", true)
		"leap":
			pass   # dopad řeší _apply_entrance (náraz)
		"materialize", "shadow":
			Audio.play_sfx("cine_whoosh", -2.0, 0.8)
			Fx.burst(game.root3d, at + Vector3(0, 1.2, 0), _element, 40)
		"glitch":
			Fx.burst(game.root3d, at + Vector3(0, 1.2, 0), _element, 40, Color("#7cffc4"))


## Stav příchodu bosse v čase e (sekundy od začátku příchodu; záporné = ještě není vidět).
func _apply_entrance(e: float) -> void:
	var s := boss.sprite
	var height := _height + 0.3
	var k := clampf(e / 1.15, 0.0, 1.0)
	s.position = _sprite_base
	s.scale = _sprite_scale
	s.modulate = Color.WHITE
	s.visible = true
	match style:
		"rise", "rise_water":
			# vyleze ze země: pod úrovní terénu ho zakrývá zem, s otřesy
			var ease := 1.0 - pow(1.0 - k, 3.0)
			s.position.y = _sprite_base.y - height * (1.0 - ease)
			s.position.x = _sprite_base.x + (sin(e * 55.0) * 0.06 if k < 1.0 and e > 0.0 else 0.0)
			s.visible = e > -0.05
		"leap":
			# seskok z výšky s tvrdým dopadem
			var fall := clampf(e / 0.55, 0.0, 1.0)
			s.position.y = _sprite_base.y + 14.0 * (1.0 - fall * fall)
			s.visible = e > 0.0
			if fall >= 1.0 and not _fired.has("land") and e < 50.0:
				_fired["land"] = true
				Audio.play_sfx("cine_impact", 0.0)
				Fx.burst(game.root3d, boss.global_position + Vector3(0, 0.2, 0), _element, 36)
				DustPuff.spawn(game.root3d, boss.global_position, "dirt", true)
			if fall >= 1.0 and e < 1.0:   # dosednutí do podřepu
				var squash := 1.0 - clampf((e - 0.55) / 0.35, 0.0, 1.0)
				s.scale = _sprite_scale * Vector3(1.0 + 0.18 * squash, 1.0 - 0.22 * squash, 1.0)
		"materialize":
			s.modulate.a = k
			s.scale = _sprite_scale * lerpf(0.2, 1.0, 1.0 - pow(1.0 - k, 2.0))
			s.visible = e > 0.0
		"shadow":
			# sestoupí z temnoty: zprůhledněný, shora a s chvěním
			s.modulate = Color(0.4 + 0.6 * k, 0.4 + 0.6 * k, 0.5 + 0.5 * k, k)
			s.position.y = _sprite_base.y + 3.0 * (1.0 - k)
			s.visible = e > 0.0
		"glitch":
			# „vyrenderuje se z chyb“: bliká, poskakuje, pak drží
			s.visible = e > 0.0 and (k >= 1.0 or fmod(e * 23.0, 1.0) > 0.35)
			if k < 1.0 and e > 0.0:
				s.position.x = _sprite_base.x + (fmod(e * 37.0, 1.0) - 0.5) * 0.8 * (1.0 - k)
				s.modulate = Color(0.6, 1.6, 1.2, 0.5 + 0.5 * k)


## Kamera cinematicu v čase t (mimo přechod).
func _place_camera() -> void:
	var center := boss.global_position
	var side := _arena_dir.cross(Vector3.UP).normalized()
	var look := center + Vector3.UP * 1.6
	var shake := Vector3.ZERO
	if t < FLY_END:
		# průlet: oblouk kolem bosse, z výšky dolů, od hráče na stranu
		var k := smoothstep(0.0, 1.0, t / FLY_END)
		var angle := lerpf(-0.35, 1.05, k)
		var radius := lerpf(15.0, 9.0, k)
		var dir := (_arena_dir * cos(angle) + side * sin(angle)).normalized()
		var height := lerpf(10.5, 4.2, k)
		cam.global_position = center + dir * (_fit(center, dir, radius) if height < 7.0 else radius) + Vector3.UP * height
		cam.fov = lerpf(58.0, 50.0, k)
		look = center + Vector3.UP * lerpf(0.4, 1.4, k)
	else:
		# nízký dramatický záběr zblízka, pomalé najetí
		# nízký úhel zespodu – boss působí mohutně; vzdálenost podle jeho výšky, aby byl celý v záběru
		var k := clampf((t - FLY_END) / (BLEND - FLY_END), 0.0, 1.0)
		var far := 1.55 * _height + 2.2
		if _close_angle == INF:
			_close_angle = _pick_close_angle(center, side, far)
		var dir := (_arena_dir * cos(_close_angle) + side * sin(_close_angle)).normalized()
		var dist := _fit(center, dir, lerpf(far, far * 0.82, k))
		cam.global_position = center + dir * dist + Vector3.UP * lerpf(0.7, 0.9, k)
		# když se kamera do arény nevejde, rozšíří záběr, aby byl boss celý
		var need := rad_to_deg(2.0 * atan(1.3 * _height * 0.5 / dist))
		cam.fov = clampf(maxf(lerpf(52.0, 47.0, k), need), 40.0, 78.0)
		look = center + Vector3.UP * (_height * lerpf(0.5, 0.58, k))
		var quake := 0.0
		if style in ["rise", "rise_water"] and t > ENTRANCE - 0.6 and t < ENTRANCE + 1.3:
			quake = 0.07
		if t > ROAR and t < ROAR + 0.7:
			quake = 0.12 * (1.0 - (t - ROAR) / 0.7)
		if style == "leap" and t > ENTRANCE + 0.5 and t < ENTRANCE + 0.9:
			quake = 0.16
		shake = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * quake
	cam.look_at_from_position(cam.global_position + shake, look, Vector3.UP)


## Vybere úhel blízkého záběru: bez překážky mezi kamerou a bossem a s co největším odstupem.
func _pick_close_angle(center: Vector3, side: Vector3, far: float) -> float:
	var best := 0.45
	var best_score := -INF
	var space := boss.get_world_3d().direct_space_state if boss.is_inside_tree() else null
	for angle in [0.45, -0.45, 0.0, 0.9, -0.9, 1.35, -1.35]:
		var dir := (_arena_dir * cos(angle) + side * sin(angle)).normalized()
		var dist := _fit(center, dir, far)
		var score := dist - absf(angle) * 0.4
		if space:
			var from := center + dir * dist + Vector3.UP * 0.9
			var query := PhysicsRayQueryParameters3D.create(from, center + Vector3.UP * _height * 0.5)
			query.exclude = [boss.get_rid()] if boss is CollisionObject3D else []
			var hit := space.intersect_ray(query)
			if not hit.is_empty() and hit.collider != boss and hit.collider != player:
				score -= 100.0
		if score > best_score:
			best_score = score
			best = angle
	return best


## Zkrátí vzdálenost kamery tak, aby zůstala uvnitř arény (za okrajem jsou skály a stromy).
func _fit(center: Vector3, dir: Vector3, distance: float) -> float:
	var size: Vector2i = game.world.map_size
	if size == Vector2i.ZERO:
		return distance
	var margin := 2.2
	var best := distance
	for axis in [0, 2]:
		var d: float = dir[axis]
		if absf(d) < 0.001:
			continue
		var limit: float = (float(size.x if axis == 0 else size.y) - margin if d > 0.0 else margin)
		var reach: float = (limit - center[axis]) / d
		if reach > 0.0:
			best = minf(best, reach)
	return maxf(best, 3.0)


func _overlay() -> void:
	var view := _layer.get_viewport().get_visible_rect().size if _layer.get_viewport() else Vector2(1280, 720)
	# filmové pruhy: najedou, při přechodu odjedou
	var bars := clampf(t / 0.6, 0.0, 1.0)
	if t >= BLEND:
		bars = 1.0 - clampf((t - BLEND) / 0.6, 0.0, 1.0)
	var h := view.y * 0.11 * bars
	_bar_top.size = Vector2(view.x, h)
	_bar_top.position = Vector2.ZERO
	_bar_bottom.size = Vector2(view.x, h)
	_bar_bottom.position = Vector2(0, view.y - h)
	# titulek po řevu
	var title_a := clampf((t - ROAR) / 0.35, 0.0, 1.0) * (1.0 - clampf((t - BLEND - 0.1) / 0.4, 0.0, 1.0))
	_title.modulate.a = title_a
	_subtitle.modulate.a = clampf((t - ROAR - 0.35) / 0.4, 0.0, 1.0) * (1.0 - clampf((t - BLEND - 0.1) / 0.4, 0.0, 1.0))
	_title_back.color.a = 0.5 * title_a
	_title_back.size = Vector2(view.x, 150)
	_title_back.position = Vector2(0, view.y * 0.70 - 18.0)
	_title.size = Vector2(view.x, 90)
	_title.position = Vector2(0, view.y * 0.70 + (1.0 - title_a) * 12.0)
	_subtitle.size = Vector2(view.x, 40)
	_subtitle.position = Vector2(0, view.y * 0.70 + 86.0)
	_skip_hint.modulate.a = 0.55 * bars if t > 0.6 else 0.0
	_skip_hint.size = Vector2(view.x - 30.0, 24)
	_skip_hint.position = Vector2(0, view.y - h + (h - 24.0) * 0.5 if h > 30.0 else view.y - 30.0)


func _hide_player(hidden: bool) -> void:
	var body = player.get("_visual_root")
	if body:
		body.visible = not hidden


func finish() -> void:
	if done:
		return
	done = true
	_hide_player(false)
	_apply_entrance(99.0)
	game.camera.current = true
	if is_instance_valid(cam):
		cam.queue_free()
	player.set_physics_process(true)
	if is_instance_valid(boss):
		boss.set_physics_process(true)
	game.hud.visible = true
	if game.get("_first_person_hands"):
		game._first_person_hands.visible = game.camera.first_person and not player.is_dead
	finished.emit()
	queue_free()
