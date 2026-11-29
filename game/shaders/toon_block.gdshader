shader_type spatial;
// Stupňovité (toon) osvětlení – 3 úrovně světla, pixelová textura bez filtrování.
render_mode specular_disabled, ambient_light_disabled;

uniform sampler2D albedo_texture : source_color, filter_nearest, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float ambient = 0.45;
uniform float mid = 0.72;

void fragment() {
	vec4 tex = texture(albedo_texture, UV);
	ALBEDO = tex.rgb * tint.rgb;
	EMISSION = ALBEDO * ambient;   // stálé „ambientní“ světlo, ať stíny nejsou černé
}

void light() {
	float ndl = dot(NORMAL, LIGHT) * ATTENUATION;
	float level = ndl > 0.55 ? 1.0 - ambient : (ndl > 0.15 ? mid - ambient : 0.0);
	DIFFUSE_LIGHT += level * LIGHT_COLOR / PI;
}
