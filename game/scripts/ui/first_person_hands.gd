extends Control
## Kresba z pohledu mága. Výbava určuje barvy rukou a tvar hlavice hole.

const Appearance = preload("res://scripts/systems/gear_appearance.gd")
const INK := Color("#241921")
const STAFF_HEAD := Vector2(0, -68)

var player: Player
var _wand: Texture2D
var _wand_style := 0
var _wand_rank := 0
var _gem := Color("#63dafa")
var _sleeve := Color("#425d93")
var _trim := Color("#e6bc53")
var _armor_style := 0
var _armor_accent := Color.WHITE
var _glove := Color("#cb896a")
var _rings: Array[Color] = [Color.TRANSPARENT, Color.TRANSPARENT]
var _cast_color := Color.WHITE
var _windup := 0.0
var _cast_age := 10.0
var _step := 0.0
var _stride := 0.0
var _hud_node: Control
var _dive := 0.0            ## 0 = drží hůl, 1 = plave (D-277)
var _paddle := 0.0          ## fáze záběru, celé číslo = jeden cyklus


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Equipment.changed.connect(_refresh_gear)
	player.caster.cast_started.connect(_begin_cast)
	_refresh_gear()


func _hud() -> Control:
	if not is_instance_valid(_hud_node) and get_parent():
		_hud_node = get_parent().get_node_or_null("Hud") as Control
	return _hud_node if is_instance_valid(_hud_node) and _hud_node.has_method("slots_left") else null


func _notification(what: int) -> void:
	# ve třetí osobě (ruce skryté) má log zase plnou šířku
	if what == NOTIFICATION_VISIBILITY_CHANGED and not visible and _hud():
		_hud().set_log_limit(INF)


func _refresh_gear() -> void:
	_wand = _icon("wand")
	var wand: ItemData = Equipment.equipped.get("wand")
	_wand_style = wand.style_index if wand else 0
	_wand_rank = GameState.tiers.order.find(wand.tier) if wand else 0
	_gem = Color(GameState.tier_info(wand.tier).get("color", "#63dafa")) if _wand_rank > 0 else Color("#63dafa")
	var armor: ItemData = Equipment.equipped.get("armor")
	_armor_style = armor.style_index if armor else 0
	_sleeve = _gear_color("armor", Vector2i(23, 20), Color("#425d93"))
	_trim = _gear_color("armor", Vector2i(19, 39), Color("#e6bc53"))
	_armor_accent = _gear_color("armor", Vector2i(23, 32), _trim)
	_glove = _gear_color("gloves", Vector2i(15, 20), Color("#cb896a"))
	_rings[0] = _gear_color("ring1", Vector2i(23, 18), Color.TRANSPARENT)
	_rings[1] = _gear_color("ring2", Vector2i(23, 18), Color.TRANSPARENT)
	queue_redraw()


func _icon(slot: String) -> AtlasTexture:
	var item: ItemData = Equipment.equipped.get(slot)
	if item == null:
		return null
	var rank: int = GameState.tiers.order.find(item.tier) + 1
	if rank <= 0:
		return null
	return Appearance.icon(slot, rank, item.style_index) as AtlasTexture


func _gear_color(slot: String, sample: Vector2i, fallback: Color) -> Color:
	var icon := _icon(slot)
	if icon == null:
		return fallback
	var point := Vector2i(icon.region.position) + sample
	var color := icon.atlas.get_image().get_pixelv(point)
	return color if color.a > 0.0 else fallback


func _begin_cast(element: int, windup: float) -> void:
	_cast_color = SpellLook.color_of(element)
	_windup = windup
	_cast_age = 0.0


func _process(delta: float) -> void:
	_cast_age += delta
	if not visible:
		return
	var pace := clampf(Vector2(player.velocity.x, player.velocity.z).length() / 4.0, 0.0, 1.0)
	_stride = move_toward(_stride, pace, 5.0 * delta)
	_step += delta * 9.0
	_dive = move_toward(_dive, 1.0 if player.paddling else 0.0, 2.2 * delta)
	_paddle += delta * lerpf(0.45, 1.1, _stride)
	# klidné ruce se nepřekreslují: změní je chůze, kouzlo, velikost okna nebo místo, kam hráč míří (D-264)
	var pose := [_stride > 0.0, _cast_age - _windup < 0.4, size, player.camera.aim_screen_position().round(), _hud_width()]
	if pose[0] or pose[1] or _dive > 0.0 or pose != _last_pose:
		_last_pose = pose
		queue_redraw()


var _last_pose := []


func _hud_width() -> float:
	var hud := _hud()
	return hud.slots_left() if hud else 0.0


func _draw() -> void:
	var unit := maxf(1.0, floorf(size.y / 155.0))
	var charge := clampf(_cast_age / _windup, 0.0, 1.0) if _windup > 0.0 else 0.0
	var release := _cast_age - _windup
	var lift := charge if release < 0.0 else maxf(0.0, 1.0 - release / 0.34)
	var bob := sin(_step) * _stride * 2.0
	var center := Vector2(size.x * 0.5, size.y)
	if _dive > 0.0:
		_draw_swimming(center + Vector2(0, (1.0 - smoothstep(0.5, 1.0, _dive)) * 110.0 * unit), unit)
	_draw_arm(center + Vector2(-75 + lift * 21, -35 - lift * 13 + bob + _dive * 110.0) * unit, unit, -1.0, false)
	var grip := center + Vector2(71 - lift * 18, -36 - lift * 9 - bob) * unit
	var hud := _hud()
	if hud:
		# Rukáv pravé ruky sahá od úchopu až 44 jednotek doprava dolů: ruka zůstane vlevo od lišty kouzel,
		# ale nepřekročí střed obrazu (dřív lišta přeřízla rukáv i hůl).
		var limit: float = hud.slots_left() - 8.0 - 44.0 * unit
		grip.x = maxf(minf(grip.x, limit), center.x + 24.0 * unit)
		# Levá ruka: rukáv v řádcích logu sahá nejvýš 17 jednotek vlevo od úchopu (v klidu).
		hud.set_log_limit(center.x - (75.0 + 17.0) * unit)
	var angle := 0.26 - lift * 0.14
	if _dive > 0.0:                           # hůl jde nad ramenem na záda
		grip += Vector2(_dive * 95.0, 150.0 * _dive * _dive * _dive - sin(_dive * PI) * 34.0) * unit
		angle += _dive * 1.5
	_draw_arm(grip, unit, 1.0, true, angle)
	if _wand and release < 0.22 and Settings.spell_flashes > 0.0:
		var intensity := (charge * 0.65 if release < 0.0 else 1.0 - release / 0.22) * Settings.spell_flashes
		_draw_sparks(grip, unit, angle, intensity)
	draw_set_transform(Vector2.ZERO)
	if _dive >= 1.0:
		return                                # při plavání se nekouzlí, není čím mířit
	# Střed obrazu odpovídá paprsku, kterým hráč míří i nahoru a dolů.
	var point := player.camera.aim_screen_position().round()
	draw_rect(Rect2(point - Vector2.ONE * 3, Vector2.ONE * 6), INK)
	draw_rect(Rect2(point - Vector2.ONE * 2, Vector2.ONE * 4), Color("#fff1c5"))


## Kraul z vlastních očí: ruka se vynoří u boku, natáhne se před tebe, zabere vodu a jde zpátky pod hladinu.
func _draw_swimming(center: Vector2, unit: float) -> void:
	for side: float in [-1.0, 1.0]:
		var t := fposmod(_paddle + (0.5 if side > 0.0 else 0.0), 1.0)
		var at: Vector2
		if t < 0.45:                          # vzduchem dopředu
			var u := smoothstep(0.0, 1.0, t / 0.45)
			at = Vector2(lerpf(92.0, 30.0, u), lerpf(24.0, -58.0, u) - sin(u * PI) * 22.0)
		else:                                 # záběr do strany a dolů
			var u := (t - 0.45) / 0.55
			at = Vector2(lerpf(30.0, 92.0, u * u), lerpf(-58.0, 24.0, u) + sin(u * PI) * 14.0)
		var scull := _paddle * TAU            # na místě jen rozhrnuje vodu u hladiny
		at = Vector2(52.0 + 16.0 * cos(scull), -36.0 + 6.0 * sin(scull)).lerp(at, smoothstep(0.1, 0.6, _stride))
		var grip := center + Vector2(at.x * side, at.y) * unit
		_draw_arm(grip, unit, side, false, 0.0, true)
		if t > 0.4 and t < 0.75 and _stride > 0.5:              # pěna, kde ruka vstoupila do vody
			draw_set_transform(grip.round(), 0.0, Vector2.ONE * unit)
			var spread := (t - 0.4) / 0.35
			for i in 9:
				var spot := Vector2((i - 4) * (2.5 + spread * 4.0), 2.0 - absf(sin(i * 2.3)) * 12.0 * sin(spread * PI)).round()
				draw_rect(Rect2(spot, Vector2.ONE * (3.0 if i % 3 == 0 else 2.0)), Color(0.86, 0.96, 1.0, 0.85 * (1.0 - spread)))
	draw_set_transform(Vector2.ZERO)


func _draw_arm(grip: Vector2, unit: float, side: float, holds_wand: bool, angle := 0.0, outstretched := false) -> void:
	if holds_wand and _wand:
		draw_set_transform(grip.round(), angle, Vector2.ONE * unit)
		_draw_staff()
	draw_set_transform(grip.round(), 0.0, Vector2(side, 1.0) * unit)
	if outstretched:                          # rukáv pokračuje až za okraj obrazu
		_poly([9, 46, 44, 46, 88, 128, 40, 128], INK)
		_poly([11, 45, 41, 45, 84, 128, 42, 128], _sleeve)
		_poly([26, 45, 41, 45, 84, 128, 64, 128], _sleeve.darkened(0.46))
	_poly([-7, 3, 10, 0, 17, 7, 38, 35, 44, 49, 9, 49, -1, 21], INK)
	_poly([-5, 5, 10, 2, 15, 8, 36, 36, 41, 47, 11, 47, 1, 20], _sleeve)
	_poly([10, 6, 16, 9, 37, 37, 41, 47, 26, 47, 15, 25], _sleeve.darkened(0.46))
	_poly([-2, 12, 6, 16, 16, 41, 10, 34], _sleeve.lightened(0.18))
	_poly([-6, 5, 10, 1, 15, 7, 0, 11], _trim.darkened(0.36))
	_poly([-5, 5, 10, 2, 12, 4, -3, 7], _trim)
	if _armor_style > 0:
		_poly([7, 12, 13, 16, 12, 21, 6, 17], _armor_accent)
	if holds_wand and _wand:
		draw_set_transform(grip.round(), -0.17, Vector2.ONE * unit)
		_poly([-10, -5, -5, -11, 2, -11, 4, -8, 9, -6, 10, 0, 7, 5, -2, 7, -7, 3], INK)
		_poly([-8, -4, -4, -9, 1, -9, 3, -6, 7, -5, 8, -1, 5, 4, -2, 5, -6, 1], _glove.darkened(0.28))
		_poly([-7, -5, -4, -9, 1, -9, 3, -5, 6, -4, 5, 0, -1, -1, -5, 2], _glove)
		for i in 3:
			draw_rect(Rect2(-2 + i * 3, -6 + i, 2, 3), _glove.lightened(0.23))
	else:
		_poly([-9, 5, -9, -1, -14, -5, -13, -9, -10, -9, -7, -5, -7, -13,
			-4, -15, 0, -15, 1, -13, 5, -12, 7, -9, 10, -8, 10, -2, 5, 5], INK)
		_poly([-7, 3, -7, -2, -12, -6, -12, -7, -10, -7, -5, -3, -5, -12,
			-3, -13, -1, -13, 0, -11, 4, -10, 5, -8, 8, -7, 8, -3, 4, 3], _glove.darkened(0.24))
		_poly([-5, -11, -3, -13, -1, -13, 0, -10, 4, -9, 5, -6, 7, -6,
			7, -3, 3, 0, -3, -1], _glove)
		for i in 3:
			draw_rect(Rect2(-4 + i * 4, -12 + i * 2, 2, 4), _glove.lightened(0.22))
	var ring := _rings[1 if holds_wand else 0]
	if ring.a > 0.0:
		draw_rect(Rect2(1, -3, 3, 2), _trim)
		draw_rect(Rect2(2, -4, 2, 2), ring)


var _outlines := {}      ## {souřadnice: body}, tvary se nemění, jen se jinak umístí


func _poly(coordinates: PackedFloat32Array, color: Color) -> void:
	var points: Variant = _outlines.get(coordinates)
	if points == null:
		points = PackedVector2Array()
		for i in range(0, coordinates.size(), 2):
			points.append(Vector2(coordinates[i], coordinates[i + 1]))
		_outlines[coordinates] = points
	draw_colored_polygon(points, color)


func _draw_staff() -> void:
	var metal := Color("#aeb6c5") if _wand_rank < 3 else Color("#dcaa56")
	if _wand_style == ItemData.WandStyle.CROWN:
		metal = Color("#ebb65b")
	elif _wand_style == ItemData.WandStyle.ECLIPSE:
		metal = Color("#9c70c7")
	_poly([-4, 39, -5, 16, -4, -48, -7, -57, -6, -63, 5, -63, 7, -57, 4, -48, 5, 35, 2, 40], INK)
	_poly([-2, 37, -3, 15, -2, -49, -5, -57, 4, -58, 2, -49, 3, 35, 1, 38], Color("#694332"))
	_poly([-2, 33, -2, -45, 0, -50, 0, 35], Color("#a47350"))
	for y in [-45, -16, 11, 26, 35]:
		draw_rect(Rect2(-4, y, 8, 3), metal.darkened(0.32))
		draw_rect(Rect2(-3, y, 5, 1), metal.lightened(0.27))
	for y in range(-12, 10, 3):
		draw_rect(Rect2(-3, y, 6, 1), Color("#352530"))
	_draw_head(metal)


func _draw_head(metal: Color) -> void:
	match _wand_style:
		ItemData.WandStyle.WOODLAND:
			_poly([-3, -54, -13, -65, -15, -77, -9, -83, -7, -71, 0, -66, 7, -77,
				14, -79, 10, -66, 4, -55], Color("#39594a"))
			_poly([-11, -75, -9, -79, -8, -72, -3, -65, -9, -68], Color("#8abf75"))
		ItemData.WandStyle.RUNIC:
			_poly([0, -87, 16, -74, 16, -66, 0, -51, -16, -66, -16, -74], INK)
			_poly([0, -83, 13, -73, 13, -67, 0, -55, -13, -67, -13, -73], metal)
			_poly([0, -79, 9, -71, 0, -59, -9, -71], Color("#292f4e"))
		ItemData.WandStyle.CROWN:
			_poly([-5, -53, -15, -61, -18, -76, -11, -72, -8, -76, 0, -72, 8, -76,
				11, -72, 18, -76, 15, -61, 5, -53], INK)
			_poly([-4, -56, -12, -63, -15, -72, -10, -68, -7, -72, 0, -69, 7, -72,
				10, -68, 15, -72, 12, -63, 4, -56], metal)
			_poly([-12, -63, -6, -65, 6, -65, 12, -63, 8, -60, -8, -60], metal.lightened(0.35))
		ItemData.WandStyle.ECLIPSE:
			_poly([-5, -54, -14, -60, -18, -71, -15, -82, -5, -88, -7, -79, -4, -69,
				4, -64, 12, -65, 18, -72, 17, -61, 8, -54], INK)
			_poly([-4, -57, -12, -62, -15, -71, -12, -80, -8, -84, -10, -76, -6, -67,
				3, -61, 12, -62, 15, -66, 14, -61, 8, -57], metal)
		ItemData.WandStyle.EMBER:
			_poly([-4, -54, -13, -62, -12, -79, -7, -74, 0, -89, 7, -74,
				13, -80, 14, -65, 6, -54], Color("#542531"))
			_poly([-3, -56, -10, -64, -10, -73, -6, -69, 0, -83, 5, -69,
				10, -74, 11, -66, 4, -56], Color("#cb6648"))
		_:
			_poly([0, -86, 10, -81, 15, -71, 12, -62, 5, -55, -5, -55, -12, -62,
				-15, -71, -10, -81], INK)
			_poly([0, -83, 8, -79, 12, -71, 9, -64, 4, -58, -4, -58, -9, -64,
				-12, -71, -8, -79], metal.darkened(0.24))
			_poly([0, -83, 8, -79, 10, -75, 5, -77, 0, -80, -6, -76, -10, -71, -8, -79], metal.lightened(0.34))
			draw_rect(Rect2(-13, -72, 4, 3), metal.lightened(0.28))
			draw_rect(Rect2(9, -72, 4, 3), metal)
	_poly([0, -82, 8, -71, 5, -62, 0, -58, -6, -63, -8, -72], INK)
	_poly([0, -79, 6, -71, 4, -64, 0, -61, -5, -65, -6, -71], _gem)
	_poly([0, -78, 2, -70, -5, -67, -6, -71], _gem.lightened(0.55))
	_poly([2, -70, 5, -72, 4, -64, 0, -61], _gem.darkened(0.38))


func _draw_sparks(grip: Vector2, unit: float, staff_angle: float, intensity: float) -> void:
	draw_set_transform(grip.round(), staff_angle, Vector2.ONE * unit)
	var tip := STAFF_HEAD
	var tint := Color(_cast_color, intensity)
	for i in 6:
		var angle := i * TAU / 6.0 + _cast_age * 4.0
		var point := (tip + Vector2.from_angle(angle) * (6.0 + maxf(0.0, _cast_age - _windup) * 55.0)).round()
		draw_rect(Rect2(point, Vector2.ONE * 2.0), tint)
	draw_rect(Rect2(tip - Vector2.ONE * 2, Vector2.ONE * 5), tint.lightened(0.35))
