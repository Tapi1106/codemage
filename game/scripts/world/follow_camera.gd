class_name FollowCamera
extends Camera3D
## Kamera ve stylu D-021: perspektiva, střední FOV, šikmo shora (~45°), blízko hráče,
## plynulé sledování a otáčení po 90° (Q/R). Svět se renderuje v nativním rozlišení.

@export var target: Node3D
@export var pitch_degrees := Visual.CAMERA_PITCH
@export var distance := 8.2
@export var follow_speed := 5.0
@export var perspective_fov := 40.0
@export var look_ahead := 0.35        ## posun ohniska nad zem (hruď postavy)

var yaw_degrees := 0.0
var _target_yaw := 0.0
var _focus := Vector3.ZERO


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
		_focus = _focus.lerp(target.global_position, clampf(delta * follow_speed, 0.0, 1.0))
	var yaw := deg_to_rad(yaw_degrees)
	var pitch := deg_to_rad(pitch_degrees)
	var focus := _focus + Vector3(0, look_ahead, 0)
	var offset := (Vector3(sin(yaw), 0.0, cos(yaw)) * cos(pitch) + Vector3.UP * sin(pitch)) * distance
	global_transform = Transform3D(Basis.looking_at(-offset.normalized(), Vector3.UP), focus + offset)
	RenderingServer.global_shader_parameter_set("camera_pos", global_position)
	if target:
		RenderingServer.global_shader_parameter_set("player_pos", target.global_position)
