shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;

uniform vec4 shallows : source_color = vec4(0.20, 0.53, 0.51, 1.0);
uniform vec4 ripple_tint : source_color = vec4(0.60, 0.80, 0.78, 1.0);
uniform float glow_strength = 0.13;

varying vec2 world_xz;

void vertex() {
	world_xz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec2 p = world_xz;
	float t = TIME;
	float drift = sin(dot(p, vec2(0.7, 1.5)) + t * 0.48);
	float low_wave = sin(dot(p, vec2(1.0, 5.1)) + drift * 0.8 - t * 1.55);
	float cross_wave = sin(dot(p, vec2(-1.7, 2.2)) + t * 1.06);
	float swell = low_wave * 0.55 + cross_wave * 0.45;
	float glint = smoothstep(0.86, 0.99, low_wave) * (0.5 + cross_wave * 0.25);
	float shore = smoothstep(0.12, 0.96, UV.x);
	float edge_ripple = smoothstep(0.76, 0.98, UV.x + low_wave * 0.065);
	vec3 base = mix(COLOR.rgb, shallows.rgb, shore * 0.8);
	ALBEDO = mix(base * (0.90 + swell * 0.10), ripple_tint.rgb, glint * 0.35 + edge_ripple * 0.17);
	vec3 wave_normal = normalize(vec3(low_wave * 0.075, 1.0, cross_wave * 0.065));
	NORMAL = (VIEW_MATRIX * vec4(wave_normal, 0.0)).xyz;
	ROUGHNESS = 0.35;
	SPECULAR = 0.42;
	EMISSION = ALBEDO * glow_strength;
}
