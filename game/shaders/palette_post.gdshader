shader_type canvas_item;
// Post-process: kvantizace obrazu na 32barevnou paletu (assets/palette.png). Lze vypnout.

uniform sampler2D palette : filter_nearest;
uniform bool enabled = true;
uniform int palette_size = 32;

void fragment() {
	vec4 col = texture(TEXTURE, UV);
	if (enabled) {
		vec3 best = col.rgb;
		float best_d = 1e9;
		for (int i = 0; i < palette_size; i++) {
			vec3 p = texelFetch(palette, ivec2(i, 0), 0).rgb;
			vec3 d = col.rgb - p;
			// vážená vzdálenost (lidské oko je citlivější na zelenou)
			float dist = dot(d * d, vec3(0.30, 0.59, 0.11));
			if (dist < best_d) {
				best_d = dist;
				best = p;
			}
		}
		col.rgb = best;
	}
	COLOR = col;
}
