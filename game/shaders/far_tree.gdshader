shader_type spatial;
// Stromy v dálce (D-259): síť nese jehličnan i listnáč, instance si alfou barvy vybere jeden a druhý složí do bodu.
// UV.x = tvar (0 jehličnan, 1 listnáč), UV.y = 1 pro kmen.

// D-264: tam, kde stojí podrobné stromy, jednoduchý strom vyroste až od vzdálenosti appear (0 = je vidět vždy).
// Podrobné stromy se zmenší hned za ní (toon_core.gdshaderinc, vanish), takže se nic nepřepne skokem.
uniform float appear = 0.0;
const float APPEAR_BAND = 12.0;
const vec3 BARK = vec3(0.075, 0.042, 0.024);

void vertex() {
	if (abs(UV.x - COLOR.a) > 0.5) {
		VERTEX = vec3(0.0);
	}
	if (appear > 0.0) {
		VERTEX *= smoothstep(appear - APPEAR_BAND, appear, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
	}
	COLOR.rgb = mix(COLOR.rgb, BARK, UV.y);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
