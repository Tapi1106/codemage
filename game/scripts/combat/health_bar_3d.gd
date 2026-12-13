class_name HealthBar3D
extends Node3D
## D-195: malý ukazatel životů nad nepřítelem. Ukáže se po zásahu a po chvíli klidu zmizí.
## Dva billboardové obdélníky (podklad a výplň); výplň je zarovnaná doleva posunem středu sítě.

const WIDTH := 0.9
const HEIGHT := 0.09
const SHOW_SECONDS := 4.0
var fraction := 1.0
var _fill_mesh: QuadMesh
var _fill: MeshInstance3D
var _timer := 0.0


func _init() -> void:
	name = "HealthBar"
	visible = false
	var back := MeshInstance3D.new()
	var back_mesh := QuadMesh.new()
	back_mesh.size = Vector2(WIDTH + 0.06, HEIGHT + 0.06)
	back.mesh = back_mesh
	back.material_override = _material(Color(0.05, 0.03, 0.06, 0.85), 0)
	back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(back)
	_fill = MeshInstance3D.new()
	_fill_mesh = QuadMesh.new()
	_fill.mesh = _fill_mesh
	_fill.material_override = _material(Color("#d8453b"), 1)
	_fill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_fill)
	set_fraction(1.0)


static func _material(color: Color, priority: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.no_depth_test = true
	m.render_priority = 10 + priority
	m.albedo_color = color
	return m


func set_fraction(f: float) -> void:
	fraction = clampf(f, 0.0, 1.0)
	_fill_mesh.size = Vector2(maxf(0.001, WIDTH * fraction), HEIGHT)
	_fill_mesh.center_offset = Vector3(-(1.0 - fraction) * WIDTH * 0.5, 0, 0)
	var mat := _fill.material_override as StandardMaterial3D
	mat.albedo_color = Color("#d8453b") if fraction > 0.35 else Color("#ff7a2e")


## Zásah: aktualizuje výplň a ukáže ukazatel.
func show_hit(hp: int, max_hp: int) -> void:
	set_fraction(float(hp) / float(maxi(1, max_hp)))
	visible = hp > 0
	_timer = SHOW_SECONDS


func _process(delta: float) -> void:
	if not visible:
		return
	_timer -= delta
	if _timer <= 0.0:
		visible = false
