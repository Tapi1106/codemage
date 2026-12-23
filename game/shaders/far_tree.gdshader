shader_type spatial;
// Stromy v dálce (D-259): síť nese jehličnan i listnáč, instance si alfou barvy vybere jeden a druhý složí do bodu.
// UV.x = tvar (0 jehličnan, 1 listnáč), UV.y = 1 pro kmen.

const vec3 BARK = vec3(0.075, 0.042, 0.024);

void vertex() {
	if (abs(UV.x - COLOR.a) > 0.5) {
		VERTEX = vec3(0.0);
	}
	COLOR.rgb = mix(COLOR.rgb, BARK, UV.y);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
