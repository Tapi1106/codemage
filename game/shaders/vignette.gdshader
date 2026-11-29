shader_type canvas_item;
// Jemné ztmavení okrajů obrazu (kinematografický dojem jako ve vzoru, D-021).
uniform float strength = 0.45;
uniform vec4 color : source_color = vec4(0.08, 0.04, 0.12, 1.0);

void fragment() {
	vec2 d = UV - vec2(0.5);
	float v = smoothstep(0.35, 0.85, length(d * vec2(1.0, 1.25)));
	COLOR = vec4(color.rgb, v * strength);
}
