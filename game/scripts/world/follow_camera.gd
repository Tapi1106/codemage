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
const MOUSE_DEGREES_PER_PIXEL := 0.18
const EYE_HEIGHT := 1.15
const KEY_TURN_SLOW := 50.0       ## stupňů za sekundu: krátký stisk jen doladí míření…
const KEY_TURN_FAST := 190.0      ## …a podržení pohled rychle otočí
const KEY_TURN_RAMP := 0.45
var _key_turn := 0.0
var first_person := false
var _eye_pitch := 0.0
var _focus := Vector3.ZERO
var occlusion_uv := Vector2(0.5, 0.5)
var occlusion_depth := 0.0
var _occlusion_published := false
## D-181: druhý průhled – nejbližší NPC nebo cíl interakce (golem, truhla…) v okolí hráče, aby ho nezakryl strom ani hradba.
const FOCUS_RANGE := 7.0
var focus_node: Node3D
var focus_strength := 0.0
var _focus_published := -1.0
var _shake := 0.0          ## síla otřesu (D-124: nabitý útok bosse, dopad)
var _shake_time := 0.0


## Otřes kamery: strength ≈ posun v metrech, doznívá během seconds.
func shake(strength: float, seconds: float) -> void:
	strength *= Settings.camera_shake
	if strength <= 0.0:
		return
	_shake = maxf(_shake, strength)
	_shake_time = maxf(_shake_time, seconds)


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


func look_with_mouse(horizontal: float, vertical := 0.0) -> void:
	_target_yaw = wrapf(_target_yaw - horizontal * MOUSE_DEGREES_PER_PIXEL, -180.0, 180.0)
	if first_person:
		_eye_pitch = clampf(_eye_pitch - vertical * MOUSE_DEGREES_PER_PIXEL, -75.0, 75.0)
	# Pohyb a kouzla použijí nový směr hned, transformace se změní jednou za snímek.
	yaw_degrees = _target_yaw


## Otáčení z klávesnice. Notebook při držení kláves vypíná touchpad, takže by se za chůze nedalo mířit (D-298).
func turn_with_keys(delta: float) -> bool:
	var side := Input.get_axis("turn_left", "turn_right")
	if is_zero_approx(side):
		_key_turn = 0.0
		return false
	_key_turn = minf(1.0, _key_turn + delta / KEY_TURN_RAMP)
	look_with_mouse(side * lerpf(KEY_TURN_SLOW, KEY_TURN_FAST, _key_turn) * delta / MOUSE_DEGREES_PER_PIXEL)
	return true


func set_first_person(enabled: bool) -> void:
	if first_person == enabled:
		return
	first_person = enabled
	near = 0.045 if enabled else 0.1
	fov = Settings.first_person_fov if enabled else perspective_fov
	_occlusion_published = false
	_focus_published = -1.0
	focus_node = null
	focus_strength = 0.0
	snap_to_target()


func aim_screen_position() -> Vector2:
	return get_viewport().get_visible_rect().get_center()


func billboard_y_scale() -> float:
	return 1.0 / cos(deg_to_rad(pitch_degrees))


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("camera_left"):
		rotate_step(-1)
	if Input.is_action_just_pressed("camera_right"):
		rotate_step(1)
	_update_transform(delta)


func face_inward(direction: Vector3) -> void:
	if direction.length_squared() < 0.01:
		return
	yaw_degrees = rad_to_deg(atan2(-direction.x, -direction.z))
	_target_yaw = yaw_degrees


func snap_to_target(lead := Vector3.ZERO) -> void:
	if target:
		_focus = target.global_position + lead
	_update_transform(1.0 if lead.is_zero_approx() else 0.0)


func _update_transform(delta: float) -> void:
	yaw_degrees = rad_to_deg(lerp_angle(deg_to_rad(yaw_degrees), deg_to_rad(_target_yaw), clampf(delta * 8.0, 0.0, 1.0)))
	if target:
		var goal := target.global_position
		if secondary_target and is_instance_valid(secondary_target) and secondary_target.is_alive():
			if goal.distance_to(secondary_target.global_position) < 16.0:
				goal = goal.lerp(secondary_target.global_position, secondary_weight) + Vector3(0, 0.6, 0)   # velký boss celý v záběru
		_focus = _focus.lerp(goal, clampf(delta * follow_speed, 0.0, 1.0))
	var yaw := deg_to_rad(yaw_degrees)
	var pitch := deg_to_rad(Settings.camera_pitch)
	var focus := _focus + Vector3(0, look_ahead, 0)
	var zoom := distance * Settings.camera_distance / 11.0
	var offset := (Vector3(sin(yaw), 0.0, cos(yaw)) * cos(pitch) + Vector3.UP * sin(pitch)) * zoom
	var jitter := Vector3.ZERO
	if _shake_time > 0.0:
		_shake_time = maxf(0.0, _shake_time - delta)
		var k := _shake * clampf(_shake_time * 3.0, 0.0, 1.0)
		jitter = Vector3(randf_range(-k, k), randf_range(-k, k) * 0.6, randf_range(-k, k))
		if _shake_time <= 0.0:
			_shake = 0.0
	if first_person and is_instance_valid(target):
		fov = Settings.first_person_fov
		global_transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(_eye_pitch), yaw, 0.0)),
			target.global_position + Vector3.UP * EYE_HEIGHT + jitter.limit_length(0.06))
		if not _occlusion_published:
			RenderingServer.global_shader_parameter_set("player_depth", 0.0)
			RenderingServer.global_shader_parameter_set("focus_strength", 0.0)
			_occlusion_published = true
		return
	var camera_position := focus + offset + jitter
	var grid: GridWorld = target.world if target is Player else null
	if grid != null and grid.has_relief():
		camera_position.y = maxf(camera_position.y, grid.height_at(camera_position.x, camera_position.z) + 1.0)
	var next_transform := Transform3D(Basis.from_euler(Vector3(-pitch, yaw, 0.0)), camera_position)
	if grid != null and grid.has_relief() and camera_position.y > (focus + offset + jitter).y:
		next_transform = next_transform.looking_at(focus)
	if not global_transform.is_equal_approx(next_transform):
		global_transform = next_transform
	_publish_occlusion()
	_publish_focus(delta)


func _nearest_npc() -> Node3D:
	# přednost má cíl, u kterého hráč právě vidí „[E] …“
	var game := get_tree().get_first_node_in_group("game_root")
	if game and game.has_method("nearest_interactable") and is_instance_valid(game.get("player")):
		var current: Node3D = game.nearest_interactable()
		if current != null:
			return current
	var best: Node3D = null
	var best_d := FOCUS_RANGE
	for n in get_tree().get_nodes_in_group("npcs") + get_tree().get_nodes_in_group("interactable"):
		var node := n as Node3D
		if node == null or not node.is_visible_in_tree():
			continue
		var d := node.global_position.distance_to(target.global_position)
		if d < best_d:
			best_d = d
			best = node
	return best


func _publish_focus(delta: float) -> void:
	if target == null or not is_inside_tree():
		return
	var nearest := _nearest_npc()
	if nearest != null:
		focus_node = nearest
	var goal := 1.0 if nearest != null else 0.0
	focus_strength = move_toward(focus_strength, goal, clampf(delta, 0.0, 1.0) * 3.0)
	if focus_strength <= 0.0:
		focus_node = null
	var uv := Vector2(0.5, 0.5)
	var depth := 0.0
	if is_instance_valid(focus_node):
		var body := focus_node.global_position + Vector3(0, 0.7, 0)
		if is_position_behind(body):
			focus_strength = 0.0
		else:
			var vp := get_viewport()
			var size := Vector2(vp.get_visible_rect().size) if vp else Vector2(1920, 1080)
			uv = unproject_position(body) / size
			depth = (global_position - body).dot(global_basis.z)
	if focus_strength <= 0.0 and _focus_published == 0.0:
		return
	_focus_published = focus_strength
	RenderingServer.global_shader_parameter_set("focus_screen", uv)
	RenderingServer.global_shader_parameter_set("focus_depth", depth)
	RenderingServer.global_shader_parameter_set("focus_strength", focus_strength)


## Pošle shaderu polohu hráče na obrazovce a jeho hloubku (průhled přes překážky).
func _publish_occlusion() -> void:
	if target == null or not is_inside_tree():
		return
	var body := target.global_position + Vector3(0, 0.7, 0)
	var vp := get_viewport()
	var size := Vector2(vp.get_visible_rect().size) if vp else Vector2(1920, 1080)
	var uv := unproject_position(body) / size
	var depth := (global_position - body).dot(global_basis.z)
	if _occlusion_published and occlusion_uv.is_equal_approx(uv) and is_equal_approx(occlusion_depth, depth):
		return
	_occlusion_published = true
	RenderingServer.global_shader_parameter_set("player_screen", uv)
	RenderingServer.global_shader_parameter_set("player_depth", depth)
	occlusion_uv = uv
	occlusion_depth = depth
