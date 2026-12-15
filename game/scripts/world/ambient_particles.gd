class_name AmbientParticles
extends GPUParticles3D
## D-181: atmosféra regionu – drobné částice kolem hráče (světlušky v lese, popel v kovárně,
## prach ve městě, padající „bity“ v Jádru…). Emitor se drží hráče, částice zůstávají ve světě.

## styl → [barva, jas (HDR, >1 = září), počet, velikost, rychlost (min, max), gravitace, životnost]
const STYLES := {
	"fireflies": [Color("#d8f08a"), 2.6, 70, 0.07, Vector2(0.05, 0.3), Vector3(0, 0.05, 0), 6.0],
	"embers": [Color("#ff9a4a"), 2.4, 90, 0.06, Vector2(0.4, 1.1), Vector3(0, 0.6, 0), 4.0],
	"dust": [Color("#fff0c8"), 1.0, 60, 0.05, Vector2(0.05, 0.2), Vector3(0.05, -0.02, 0), 7.0],
	"motes": [Color("#8fb8ff"), 2.0, 70, 0.06, Vector2(0.05, 0.3), Vector3(0, 0.12, 0), 6.0],
	"bits": [Color("#7cffc4"), 2.2, 90, 0.07, Vector2(0.3, 0.7), Vector3(0, -0.9, 0), 4.0],
	"snow": [Color("#ffffff"), 1.0, 110, 0.06, Vector2(0.1, 0.3), Vector3(0.1, -0.5, 0), 7.0],
	"pollen": [Color("#f5d490"), 0.8, 45, 0.045, Vector2(0.05, 0.2), Vector3(0.06, 0.0, 0), 7.0],
}
const REGION_STYLE := {
	"village": "pollen", "forest": "fireflies", "mountains": "snow", "city": "dust", "swamp": "fireflies",
	"abyss": "motes", "citadel": "dust", "tower": "motes", "core": "bits", "compiler_gate": "dust",
	"headers_city": "dust", "memory_forge": "embers", "academy": "pollen", "council_hall": "motes",
	"boss_r1": "embers", "boss_r4": "embers", "boss_r5": "fireflies", "boss_r6": "motes", "boss_r9": "bits",
}
const BOX := Vector3(13.0, 3.0, 13.0)

var follow: Node3D
var style := ""


static func style_for(map_name: String) -> String:
	return REGION_STYLE.get(map_name, "")


## Vytvoří emitor pro mapu (nebo null, když mapa atmosféru nemá / grafika je na výkon).
static func create(map_name: String, target: Node3D) -> AmbientParticles:
	var key := style_for(map_name)
	if key == "" or Settings.graphics_quality == Settings.Graphics.PERFORMANCE:
		return null
	var p := AmbientParticles.new()
	p.name = "Ambient"
	p.style = key
	p.follow = target
	p._configure(STYLES[key])
	return p


func _configure(spec: Array) -> void:
	var color: Color = spec[0]
	var energy: float = spec[1]
	amount = int(spec[2])
	lifetime = float(spec[6])
	preprocess = lifetime
	local_coords = false
	visibility_aabb = AABB(-BOX * 1.5, BOX * 3.0)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = BOX
	pm.direction = Vector3.UP
	pm.spread = 180.0
	var speed: Vector2 = spec[4]
	pm.initial_velocity_min = speed.x
	pm.initial_velocity_max = speed.y
	pm.gravity = spec[5]
	pm.turbulence_enabled = style in ["fireflies", "motes", "pollen", "dust"]
	pm.turbulence_noise_strength = 0.6
	pm.turbulence_noise_scale = 3.0
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.add_point(0.2, Color(1, 1, 1, 1))
	fade.add_point(0.8, Color(1, 1, 1, 1))
	fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	pm.color_ramp = ramp
	process_material = pm
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.vertex_color_use_as_albedo = true
	mat.albedo_color = Color(color.r * energy, color.g * energy, color.b * energy, 1.0)
	if style == "pollen":
		var falloff := Gradient.new()
		falloff.set_color(0, Color(1.0, 1.0, 1.0, 0.55))
		falloff.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
		var spot := GradientTexture2D.new()
		spot.gradient = falloff
		spot.width = 16
		spot.height = 16
		spot.fill = GradientTexture2D.FILL_RADIAL
		spot.fill_from = Vector2(0.5, 0.5)
		spot.fill_to = Vector2(1.0, 0.5)
		mat.albedo_texture = spot
		mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
		mat.distance_fade_min_distance = 1.5
		mat.distance_fade_max_distance = 3.5
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * float(spec[3])
	quad.material = mat
	draw_pass_1 = quad


func _process(_delta: float) -> void:
	if is_instance_valid(follow):
		global_position = follow.global_position + Vector3(0, 1.2, 0)
