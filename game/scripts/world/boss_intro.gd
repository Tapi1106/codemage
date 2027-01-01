class_name BossIntro
extends Node
## D-190: cinematic příchodu bosse. Kamera nejdřív proletí arénou (široký záběr kolem bosse),
## pak se z nízkého úhlu zblízka dívá, jak se boss objeví – vyleze ze země, skočí z výšky, zhmotní se
## nebo se „vyrenderuje“ z chyb – zařve a objeví se titulek. Nakonec kamera plynule dojede do pohledu,
## který má hráč zvolený (3. osoba nad postavou, nebo oči postavy v 1. osobě), a hra pokračuje.
## Při dalším příchodu do stejné arény (nebo po filmovém předělu bosse, Cinematics) se hraje zkrácená verze.
## Jakákoli klávesa / klik úvod přeskočí.

signal finished

## styl příchodu, zvuk řevu, prvek pro částice
const STYLE := {
	"type_guardian": ["rise", "roar_stone", 4],
	"two_headed_wolf": ["leap", "roar_beast", 4],
	"avalanche_golem": ["rise", "roar_stone", 4],
	"archivist": ["materialize", "roar_magic", 0],
	"hydra": ["rise_water", "roar_hydra", 2],
	"dangling_shadow": ["shadow", "roar_shadow", 8],
	"inheritance_knight": ["leap", "roar_knight", 1],
	"generic_mage": ["materialize", "roar_magic", 0],
	"undefined_behavior": ["glitch", "roar_glitch", 3],
}
const EPITHET := {             ## v pořadí arén boss_r1 až boss_r9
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

## časová osa (s) – plná verze (D-191: pomalejší, plynulý průlet bez střihu)
const FLY_END := 4.8          ## konec průletu – kamera plynule doletí do blízkého záběru
const ENTRANCE := 5.2         ## boss se začne objevovat
const ROAR := 7.3             ## řev + titulek
const BLEND := 9.0            ## začátek přechodu do pohledu hráče
const BLEND_TIME := 1.8
## zkrácená verze (aréna už navštívená)
const SHORT_OFFSET := 4.4     ## o kolik se zkrácená verze posune vpřed (začne těsně před příchodem)
const RISE_TIME := 1.9        ## jak dlouho boss leze ze země

var game: Node
var boss: Boss
var player: Node3D
var cam: Camera3D
var short := false
var shake_scale := 1.0        ## síla otřesů kamery (test plynulosti je vypíná)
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


## after_film: před úvodem běžel filmový předěl bosse, takže se hraje zkrácená verze.
func setup(game_node: Node, after_film := false) -> void:
	game = game_node
	boss = game.boss
	player = game.player
	var spec: Array = STYLE.get(boss.boss_id, ["rise", "roar_stone", 4])
	style = spec[0]
	_roar = spec[1]
	_element = spec[2]
	short = after_film or GameState.flags.has(flag_for(boss.boss_id))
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
	_prewarm()
	_build_overlay()
	_place_camera()


## Efekty se poprvé vytvoří hluboko pod mapou, aby se jejich shadery zkompilovaly hned na začátku
## (pod najíždějícími pruhy), a ne uprostřed průletu, kde by obraz „kousl“.
func _prewarm() -> void:
	var hidden := boss.global_position + Vector3.DOWN * 60.0
	_disc(hidden, Color(0, 0, 0, 0.5), 0.1, 0.1, 0.1, 0.0)
	_ring(hidden, Color(1, 1, 1, 0.5), 0.2, 0.2)
	Fx.burst(game.root3d, hidden, _element, 2)
	DustPuff.spawn(game.root3d, hidden, "dirt", true)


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
	# zásek snímku (např. první kompilace shaderu) cinematic jen zpomalí – kamera nepřeskočí dál
	advance(minf(delta, 1.0 / 30.0))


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


func _events() -> void:
	_omens()
	if not _fired.has("whoosh"):
		_fired["whoosh"] = true
		Audio.play_sfx("cine_whoosh", -8.0, 0.8)
	if style in ["rise", "rise_water"] and t >= ENTRANCE - 1.2 and not _fired.has("rumble"):
		_fired["rumble"] = true
		Audio.play_sfx("cine_rumble", -1.0)
	if t >= ENTRANCE - 0.6 and not _fired.has("mark"):
		_fired["mark"] = true
		_ground_mark()
	if t >= ENTRANCE and not _fired.has("entrance"):
		_fired["entrance"] = true
		_entrance_fx()
	if t >= ROAR and not _fired.has("roar"):
		_fired["roar"] = true
		Audio.play_sfx(_roar, 0.0)
		if boss.sprite.sprite_frames.has_animation("attack_down"):
			boss.sprite.play("attack_down")
		_ring(boss.global_position + Vector3.UP * 0.05, Color(1.0, 0.85, 0.6, 0.8), 7.0, 0.9)
		Fx.burst(game.root3d, boss.global_position + Vector3(0, _height * 0.5, 0), _element, 30)


func _omens() -> void:
	if t >= ENTRANCE + (RISE_TIME if style in ["rise", "rise_water"] else 0.0) or t < _next_omen:
		return
	var at := boss.global_position
	match style:
		"rise", "rise_water":   # země se chvěje, praská a práší – během vynořování i úlomky
			_next_omen = t + (0.22 if t >= ENTRANCE else 0.5)
			var r := 0.5 + randf() * (1.6 if t >= ENTRANCE else 1.1)
			var a := randf() * TAU
			DustPuff.spawn(game.root3d, at + Vector3(cos(a) * r, 0.0, sin(a) * r), "water" if style == "rise_water" else "dirt", true)
			if t >= ENTRANCE:
				Fx.burst(game.root3d, at + Vector3(cos(a) * r * 0.6, 0.3, sin(a) * r * 0.6), _element, 8)
		"materialize", "glitch":   # magie se stahuje do jednoho místa po spirále
			_next_omen = t + 0.18
			var a := t * 4.0
			var r := clampf((ENTRANCE + 1.4 - t) * 0.9, 0.3, 3.0)
			Fx.burst(game.root3d, at + Vector3(cos(a) * r, 0.4 + r * 0.3, sin(a) * r), _element, 6,
				Color("#7cffc4") if style == "glitch" else Color.WHITE)
		"shadow":   # temný kouř
			_next_omen = t + 0.3
			Fx.burst(game.root3d, at + Vector3(randf_range(-0.6, 0.6), 0.3 + randf() * _height, randf_range(-0.6, 0.6)), 8, 8, Color(0.25, 0.15, 0.35))
		_:
			_next_omen = t + 1.0


## Znamení na zemi: prasklina pod vylézajícím bossem, rostoucí stín pod skokanem, magický kruh u kouzelníků.
func _ground_mark() -> void:
	var at := boss.global_position + Vector3.UP * 0.04
	match style:
		"rise", "rise_water":
			_disc(at, Color(0.05, 0.03, 0.02, 0.85) if style == "rise" else Color(0.1, 0.25, 0.3, 0.7), 0.4, 3.2, RISE_TIME + 1.0, 2.5)
		"leap":
			_disc(at, Color(0, 0, 0, 0.7), 0.2, 2.2, 1.0, 0.0)
		"materialize", "glitch":
			_ring(at, Color(0.7, 0.9, 1.0, 0.7) if style != "glitch" else Color(0.5, 1.0, 0.8, 0.7), 3.0, 2.2, true)
		"shadow":
			_disc(at, Color(0.08, 0.0, 0.12, 0.8), 0.5, 3.0, 2.5, 2.0)


func _entrance_fx() -> void:
	var at := boss.global_position
	match style:
		"rise", "rise_water":
			for i in 4:
				Fx.burst(game.root3d, at + Vector3(randf_range(-0.9, 0.9), 0.2, randf_range(-0.9, 0.9)), _element, 26)
			DustPuff.spawn(game.root3d, at, "water" if style == "rise_water" else "dirt", true)
		"materialize", "shadow":
			Audio.play_sfx("cine_whoosh", -3.0, 0.7)
		"glitch":
			Audio.play_sfx("cine_whoosh", -3.0, 1.4)


## Plochý kruh na zemi (radiální přechod), který naroste z r0 na r1 za grow s, drží a za fade s zmizí.
func _disc(at: Vector3, color: Color, r0: float, r1: float, grow: float, hold: float) -> void:
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(2, 2)
	mesh.mesh = plane
	mesh.material_override = _radial_material(color, false)
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.position = at
	mesh.scale = Vector3.ONE * r0
	game.root3d.add_child(mesh)
	var tw := mesh.create_tween()
	tw.tween_property(mesh, "scale", Vector3.ONE * r1, grow).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(hold)
	tw.tween_property(mesh.material_override, "albedo_color:a", 0.0, 1.2)
	tw.tween_callback(mesh.queue_free)


## Rázová vlna: světlý prstenec, který se rozběhne do stran a zmizí (dopad, řev). slow = pomalý kruh kouzla.
func _ring(at: Vector3, color: Color, radius: float, seconds: float, slow := false) -> void:
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(2, 2)
	mesh.mesh = plane
	mesh.material_override = _radial_material(color, true)
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.position = at
	mesh.scale = Vector3.ONE * (radius if slow else 0.3)
	game.root3d.add_child(mesh)
	var tw := mesh.create_tween().set_parallel()
	if slow:
		tw.tween_property(mesh, "rotation:y", TAU, seconds)
		mesh.material_override.albedo_color.a = 0.0
		tw.tween_property(mesh.material_override, "albedo_color:a", color.a, seconds * 0.4)
		tw.tween_property(mesh.material_override, "albedo_color:a", 0.0, 0.5).set_delay(seconds)
	else:
		tw.tween_property(mesh, "scale", Vector3.ONE * radius, seconds).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		tw.tween_property(mesh.material_override, "albedo_color:a", 0.0, seconds).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(mesh.queue_free)


static var _textures: Dictionary = {}


func _radial_material(color: Color, ring: bool) -> StandardMaterial3D:
	if not _textures.has(ring):
		var g := Gradient.new()
		if ring:
			g.offsets = PackedFloat32Array([0.0, 0.72, 0.86, 0.93, 1.0])
			g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.05), Color(1, 1, 1, 1), Color(1, 1, 1, 0.4), Color(1, 1, 1, 0)])
		else:
			g.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
			g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.75), Color(1, 1, 1, 0)])
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		tex.width = 128
		tex.height = 128
		_textures[ring] = tex
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = _textures[ring]
	m.albedo_color = color
	if ring:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if color.v > 0.5 else BaseMaterial3D.BLEND_MODE_MIX
	return m


static func smoother(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


## Stav příchodu bosse v čase e (sekundy od začátku příchodu; záporné = ještě není vidět).
func _apply_entrance(e: float) -> void:
	var s := boss.sprite
	s.position = _sprite_base
	s.scale = _sprite_scale
	s.modulate = Color.WHITE
	s.visible = true
	match style:
		"rise", "rise_water":
			# vylézá ze země v trhavých záběrech (přitahuje se), zem ho zakrývá, pak se narovná
			var k := clampf(e / RISE_TIME, 0.0, 1.0)
			var heave := smoother(k) + 0.05 * sin(k * PI * 5.0) * (1.0 - k)
			s.position.y = _sprite_base.y - (_height + 0.3) * (1.0 - clampf(heave, 0.0, 1.0))
			if e > 0.0 and k < 1.0:
				s.position.x = _sprite_base.x + sin(e * 31.0) * 0.035 * (1.0 - k)
			if k >= 1.0 and e < RISE_TIME + 0.5:   # nádech – narovná se
				var b := (e - RISE_TIME) / 0.5
				s.scale = _sprite_scale * Vector3(1.0, 1.0 + 0.05 * sin(b * PI), 1.0)
			s.visible = e > -0.05
		"leap":
			# stín roste, pak boss přiletí z výšky natažený rychlostí, dopadne do podřepu a narovná se
			var fall := clampf(e / 0.45, 0.0, 1.0)
			s.position.y = _sprite_base.y + 18.0 * (1.0 - fall * fall)
			s.visible = e > 0.0
			if e > 0.0 and fall < 1.0:
				s.scale = _sprite_scale * Vector3(0.88, 1.22, 1.0)
			if fall >= 1.0 and not _fired.has("land") and e < 50.0:
				_fired["land"] = true
				Audio.play_sfx("cine_impact", 0.0)
				_ring(boss.global_position + Vector3.UP * 0.05, Color(1.0, 0.95, 0.85, 0.9), 6.5, 0.7)
				for i in 3:
					Fx.burst(game.root3d, boss.global_position + Vector3(randf_range(-1, 1), 0.2, randf_range(-1, 1)), _element, 24)
				DustPuff.spawn(game.root3d, boss.global_position, "dirt", true)
			if fall >= 1.0 and e < 1.4:
				var r := clampf((e - 0.45) / 0.9, 0.0, 1.0)
				var squash := (1.0 - smoother(r))
				s.scale = _sprite_scale * Vector3(1.0 + 0.2 * squash, 1.0 - 0.26 * squash, 1.0)
		"materialize":
			# zářivá silueta, která se zhutní do bosse; krátký přešvih velikosti
			var k := smoother(e / 1.6)
			var glow := 1.0 + 3.0 * (1.0 - k)
			s.modulate = Color(glow, glow, glow * 1.1, clampf(e / 0.6, 0.0, 1.0))
			s.scale = _sprite_scale * (lerpf(0.6, 1.0, k) + 0.06 * sin(k * PI))
			s.visible = e > 0.0
		"shadow":
			# černá silueta pomalu sestoupí, pak se z ní vybarví
			var k := smoother(e / 2.0)
			var c := smoother((e - 1.0) / 1.0)
			s.modulate = Color(c, c * 0.9, c, clampf(e / 0.8, 0.0, 1.0))
			s.position.y = _sprite_base.y + 3.5 * (1.0 - k)
			s.visible = e > 0.0
		"glitch":
			# „vyrenderuje se z chyb“: posuny a barevné záblesky, které postupně ustanou
			var k := clampf(e / 1.8, 0.0, 1.0)
			var tick := floorf(e * 14.0)
			var noise := fmod(sin(tick * 12.9898) * 43758.5453, 1.0)
			s.visible = e > 0.0 and (k >= 0.85 or absf(noise) > 0.3 * (1.0 - k))
			if e > 0.0 and k < 1.0:
				s.position.x = _sprite_base.x + noise * 0.7 * (1.0 - k)
				s.position.y = _sprite_base.y + absf(fmod(noise * 7.0, 1.0)) * 0.4 * (1.0 - k)
				var flash: Color = [Color(1.6, 0.4, 0.6), Color(0.4, 1.6, 1.4), Color(1, 1, 1)][int(absf(tick)) % 3]
				s.modulate = Color(flash.r, flash.g, flash.b, 0.5 + 0.5 * k).lerp(Color.WHITE, k)


## Kamera cinematicu v čase t (mimo přechod): jeden plynulý pohyb – průlet obloukem kolem bosse,
## který bez střihu přejde v nízký záběr zblízka a pomalé najetí.
## D-192: dráha se předpočítá (vzorky po 1/30 s) a vyhladí, takže omezení arénou ani změna zorného
## úhlu nedělají skoky; mezi vzorky se interpoluje Catmull-Romem.
const PATH_STEP := 1.0 / 30.0
const PATH_SMOOTH := 0.35        ## poloměr vyhlazení (s)
var _path_pos: PackedVector3Array = []
var _path_look: PackedVector3Array = []
var _path_fov: PackedFloat32Array = []


func _raw_camera(time: float) -> Array:
	var center := boss.global_position
	var side := _arena_dir.cross(Vector3.UP).normalized()
	var far := 1.35 * _height + 2.4
	var angle: float
	var dist: float
	var height: float
	var look_y: float
	if time < FLY_END:
		var u := smoother(time / FLY_END)
		angle = lerpf(_close_angle - 1.9, _close_angle, u)
		dist = lerpf(17.0, far, pow(u, 0.85))
		height = lerpf(11.5, 1.7, pow(u, 1.25))
		look_y = lerpf(0.5, 0.35, u)
	else:
		# kamera se dívá na zem (prasklinu, stín), pak sleduje, jak se boss zvedá, a pomalu najíždí
		var k := smoother((time - FLY_END) / (BLEND - FLY_END))
		var reveal := smoother((time - ENTRANCE) / (RISE_TIME if style in ["rise", "rise_water"] else 1.2))
		angle = _close_angle + 0.12 * k
		dist = lerpf(far, far * 0.82, k)
		height = lerpf(1.7, 1.1, reveal)
		look_y = lerpf(0.35, _height * 0.56, reveal)
	var dir := (_arena_dir * cos(angle) + side * sin(angle)).normalized()
	# spojité omezení arénou: vysoko nad zdmi smí kamera dál, s klesající výškou se plynule přitahuje
	var allowed := _fit(center, dir, dist) + maxf(0.0, height - 3.0) * 2.5
	dist = minf(dist, allowed)
	var need := rad_to_deg(2.0 * atan(1.3 * _height * 0.5 / maxf(dist, 0.5)))
	var base_fov := lerpf(58.0, 50.0, smoother(time / FLY_END)) if time < FLY_END \
		else lerpf(50.0, 46.0, smoother((time - FLY_END) / (BLEND - FLY_END)))
	var w := smoother((time - (FLY_END - 1.5)) / 1.5)
	var fov := clampf(maxf(base_fov, lerpf(base_fov, need, w)), 40.0, 78.0)
	return [center + dir * dist + Vector3.UP * height, center + Vector3.UP * look_y, fov]


func _build_path() -> void:
	var center := boss.global_position
	var side := _arena_dir.cross(Vector3.UP).normalized()
	_close_angle = _pick_close_angle(center, side, 1.35 * _height + 2.4)
	var n := int(ceil(BLEND / PATH_STEP)) + 1
	var pos := PackedVector3Array()
	var look := PackedVector3Array()
	var fov := PackedFloat32Array()
	for i in n:
		var r := _raw_camera(i * PATH_STEP)
		pos.append(r[0])
		look.append(r[1])
		fov.append(r[2])
	# Gaussovo vyhlazení (konce drží na místě)
	var radius := int(PATH_SMOOTH / PATH_STEP)
	var weights: Array[float] = []
	for k in range(-radius, radius + 1):
		weights.append(exp(-pow(float(k) / (radius * 0.5), 2.0)))
	_path_pos.resize(n)
	_path_look.resize(n)
	_path_fov.resize(n)
	for i in n:
		var sp := Vector3.ZERO
		var sl := Vector3.ZERO
		var sf := 0.0
		var sw := 0.0
		for k in range(-radius, radius + 1):
			var j := clampi(i + k, 0, n - 1)
			var wk: float = weights[k + radius]
			sp += pos[j] * wk
			sl += look[j] * wk
			sf += fov[j] * wk
			sw += wk
		_path_pos[i] = sp / sw
		_path_look[i] = sl / sw
		_path_fov[i] = sf / sw


func _sample(arr, time: float):
	var f := clampf(time / PATH_STEP, 0.0, float(arr.size() - 1))
	var i := int(f)
	var x := f - i
	var p0 = arr[maxi(i - 1, 0)]
	var p1 = arr[i]
	var p2 = arr[mini(i + 1, arr.size() - 1)]
	var p3 = arr[mini(i + 2, arr.size() - 1)]
	# Catmull-Rom
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * x + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * x * x
		+ (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * x * x * x)


func _place_camera() -> void:
	if _path_pos.is_empty():
		_build_path()
	var at: Vector3 = _sample(_path_pos, t)
	var look: Vector3 = _sample(_path_look, t)
	cam.fov = _sample(_path_fov, t)
	# otřesy plynulým šumem (ne náhodným škubáním), s měkkým náběhem i doběhem
	var quake := 0.0
	if style in ["rise", "rise_water"]:
		quake = 0.045 * smoother((t - (ENTRANCE - 1.2)) / 0.4) * (1.0 - smoother((t - (ENTRANCE + RISE_TIME - 0.4)) / 0.4))
	if style == "leap":
		quake = 0.14 * smoother((t - ENTRANCE - 0.45) / 0.05) * (1.0 - smoother((t - ENTRANCE - 0.45) / 0.55))
	quake = maxf(quake, 0.08 * smoother((t - ROAR) / 0.05) * (1.0 - smoother((t - ROAR) / 0.9)))
	var shake := Vector3(sin(t * 23.0) + sin(t * 37.0) * 0.5, sin(t * 29.0) * 0.7, sin(t * 19.0)) * quake * shake_scale
	cam.look_at_from_position(at + shake, look + shake * 0.5, Vector3.UP)
	# hráče skryjeme jen tehdy, když by stál kameře přímo před objektivem
	_hide_player(t >= FLY_END - 1.0 and at.distance_to(player.global_position + Vector3.UP) < 4.0)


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
