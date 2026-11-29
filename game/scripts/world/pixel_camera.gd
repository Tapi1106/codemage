class_name PixelCamera
extends Camera3D
## Kamera pro pixel-art 3D: pevný úhel shora šikmo, plynulé sledování cíle,
## otáčení po 90°, přichycení k mřížce pixelů (aby se pixely při pohybu nevlnily).
##
## Snapping: pozice kamery se zaokrouhlí na násobky velikosti jednoho pixelu renderu
## v rovině kamery. Zbytek (subpixel) se vrací v `subpixel_offset` – zobrazení ho
## kompenzuje posunem výsledného obrazu, takže pohyb kamery zůstane plynulý.

@export var target: Node3D
const DEFAULT_PITCH := 55.0

@export var pitch_degrees := DEFAULT_PITCH
@export var distance := 0.0             ## 0 = dopočítat z FOV, aby 1 texel = 1 px v rovině ostrosti
@export var follow_speed := 6.0
@export var pixels_per_unit := 16.0       ## 1 kostka = 16 px textury = 16 px renderu
@export var render_height := 270
@export var use_orthogonal := false
@export var perspective_fov := 30.0
@export var snap_enabled := true

var yaw_degrees := 0.0
var _target_yaw := 0.0
var _focus := Vector3.ZERO
var subpixel_offset := Vector2.ZERO   ## v pixelech renderu


func _ready() -> void:
	apply_projection()
	if target:
		_focus = target.global_position
	_update_transform(1.0)


func apply_projection() -> void:
	if use_orthogonal:
		projection = PROJECTION_ORTHOGONAL
		size = render_height / pixels_per_unit
		if distance <= 0.0:
			distance = 30.0
	else:
		projection = PROJECTION_PERSPECTIVE
		fov = perspective_fov
		distance = focus_distance()
	near = 0.1
	far = 200.0


## Vzdálenost, ve které perspektivní kamera zobrazí 1 kostku = pixels_per_unit pixelů.
func focus_distance() -> float:
	return (render_height / pixels_per_unit) / (2.0 * tan(deg_to_rad(perspective_fov) / 2.0))


## Svislé měřítko billboardů pro výchozí sklon kamery (pro objekty bez odkazu na kameru).
static func default_billboard_scale() -> float:
	return 1.0 / cos(deg_to_rad(DEFAULT_PITCH))


## Velikost jednoho pixelu renderu ve světových jednotkách (v rovině kamery).
func texel_size() -> float:
	return 1.0 / pixels_per_unit


func rotate_step(direction: int) -> void:
	_target_yaw = wrapf(_target_yaw + 90.0 * direction, -180.0, 180.0)


## Svislé měřítko billboardů, aby 1 pixel spritu = 1 pixel renderu i při šikmém pohledu.
func billboard_y_scale() -> float:
	return 1.0 / cos(deg_to_rad(pitch_degrees))


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("camera_left"):
		rotate_step(-1)
	if Input.is_action_just_pressed("camera_right"):
		rotate_step(1)
	_update_transform(delta)


func _update_transform(delta: float) -> void:
	yaw_degrees = rad_to_deg(lerp_angle(deg_to_rad(yaw_degrees), deg_to_rad(_target_yaw), clampf(delta * 10.0, 0.0, 1.0)))
	if absf(angle_difference(deg_to_rad(yaw_degrees), deg_to_rad(_target_yaw))) < 0.001:
		yaw_degrees = _target_yaw
	if target:
		_focus = _focus.lerp(target.global_position, clampf(delta * follow_speed, 0.0, 1.0))
	var yaw := deg_to_rad(yaw_degrees)
	var pitch := deg_to_rad(pitch_degrees)
	var back := Vector3(sin(yaw), 0.0, cos(yaw)) * cos(pitch)
	var offset := (back + Vector3.UP * sin(pitch)) * distance
	var basis_look := Basis.looking_at(-offset.normalized(), Vector3.UP)
	var pos := _focus + offset
	subpixel_offset = Vector2.ZERO
	if snap_enabled and yaw_degrees == _target_yaw:
		var snapped := snap_to_texels(pos, basis_look)
		var right := basis_look.x
		var up := basis_look.y
		var diff := pos - snapped
		# zbytek v pixelech: +x doprava, +y dolů (souřadnice obrazovky)
		subpixel_offset = Vector2(diff.dot(right), -diff.dot(up)) / texel_size()
		pos = snapped
	global_transform = Transform3D(basis_look, pos)


## Zaokrouhlí pozici na mřížku pixelů v rovině kamery (osy right/up), hloubku nechá.
func snap_to_texels(pos: Vector3, cam_basis: Basis) -> Vector3:
	var t := texel_size()
	var right := cam_basis.x
	var up := cam_basis.y
	var fwd := cam_basis.z
	# o půl texelu posunutá mřížka: středy pixelů padnou doprostřed texelů, ne na jejich hrany
	var r := snappedf(pos.dot(right) - t * 0.5, t) + t * 0.5
	var u := snappedf(pos.dot(up) - t * 0.5, t) + t * 0.5
	var f := pos.dot(fwd)
	return right * r + up * u + fwd * f
