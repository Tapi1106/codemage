class_name FollowCamera
extends Camera3D
## Kamera ve stylu D-021: perspektiva, střední FOV, šikmo shora (~45°), blízko hráče,
## Při hraní myš plynule otáčí pohledem kolem postavy.

@export var target: Node3D
@export var pitch_degrees := Visual.CAMERA_PITCH
@export var distance := 11.0
@export var follow_speed := 5.0
@export var perspective_fov := 40.0
@export var look_ahead := 0.35        ## posun ohniska nad zem (hruď postavy)
## Druhý cíl (boss): ohnisko se posune mezi hráče a něj, aby byl celý v záběru.
var secondary_target: Node3D
@export var secondary_weight := 0.4

var yaw_degrees := 0.0
var _target_yaw := 0.0
var _pitch_offset := 0.0
const MOUSE_DEGREES_PER_PIXEL := 0.18
var _focus := Vector3.ZERO
var occlusion_uv := Vector2(0.5, 0.5)
var occlusion_depth := 0.0


func _ready() -> void:
	projection = PROJECTION_PERSPECTIVE
	fov = perspective_fov
	near = 0.1
	far = 120.0
	if target:
		_focus = target.global_position
	_update_transform(1.0)


func rotate_step(direction: int) -> void:
	_target_yaw = wrapf(_target_yaw + 90.0 * direction, -180.0, 180.0)


func look_with_mouse(delta: Vector2) -> void:
	_target_yaw = wrapf(_target_yaw - delta.x * MOUSE_DEGREES_PER_PIXEL, -180.0, 180.0)
	var pitch := clampf(Settings.camera_pitch - _pitch_offset, 12.0, 70.0)
	pitch = clampf(pitch + delta.y * MOUSE_DEGREES_PER_PIXEL, 12.0, 70.0)
	_pitch_offset = Settings.camera_pitch - pitch
	# Pohled i směr kouzla použijí nový azimut už v tomto vstupu.
	yaw_degrees = _target_yaw
	_update_transform(0.0)


func billboard_y_scale() -> float:
	return 1.0 / cos(deg_to_rad(pitch_degrees))


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("camera_left"):
		rotate_step(-1)
	if Input.is_action_just_pressed("camera_right"):
		rotate_step(1)
	_update_transform(delta)


func snap_to_target() -> void:
	if target:
		_focus = target.global_position
	_update_transform(1.0)


func _update_transform(delta: float) -> void:
	yaw_degrees = rad_to_deg(lerp_angle(deg_to_rad(yaw_degrees), deg_to_rad(_target_yaw), clampf(delta * 8.0, 0.0, 1.0)))
	if target:
		var goal := target.global_position
		if secondary_target and is_instance_valid(secondary_target) and secondary_target.is_alive():
			if goal.distance_to(secondary_target.global_position) < 16.0:
				goal = goal.lerp(secondary_target.global_position, secondary_weight)
		_focus = _focus.lerp(goal, clampf(delta * follow_speed, 0.0, 1.0))
	var yaw := deg_to_rad(yaw_degrees)
	var pitch := deg_to_rad(clampf(Settings.camera_pitch - _pitch_offset, 12.0, 70.0))
	var focus := _focus + Vector3(0, look_ahead, 0)
	var zoom := distance * Settings.camera_distance / 11.0
	var offset := (Vector3(sin(yaw), 0.0, cos(yaw)) * cos(pitch) + Vector3.UP * sin(pitch)) * zoom
	global_transform = Transform3D(Basis.looking_at(-offset.normalized(), Vector3.UP), focus + offset)
	_publish_occlusion()


## Pošle shaderu polohu hráče na obrazovce a jeho hloubku (průhled přes překážky).
func _publish_occlusion() -> void:
	if target == null or not is_inside_tree():
		return
	var body := target.global_position + Vector3(0, 0.7, 0)
	var vp := get_viewport()
	var size := Vector2(vp.get_visible_rect().size) if vp else Vector2(1920, 1080)
	var uv := unproject_position(body) / size
	var depth := -(global_transform.affine_inverse() * body).z
	RenderingServer.global_shader_parameter_set("player_screen", uv)
	RenderingServer.global_shader_parameter_set("player_depth", depth)
	occlusion_uv = uv
	occlusion_depth = depth
