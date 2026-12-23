shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx, depth_draw_always;

// D-247: hladina bez pravidelného vzoru – vlny ze šumu, odlesk oblohy podle úhlu pohledu (Fresnel),
// pěna u břehu a drobné sluneční jiskry. UV.x = blízkost břehu (0 = hluboko, 1 = u břehu).
uniform vec4 shallows : source_color = vec4(0.20, 0.53, 0.51, 1.0);
uniform vec4 ripple_tint : source_color = vec4(0.60, 0.80, 0.78, 1.0);
uniform vec4 sky_tint : source_color = vec4(0.62, 0.74, 0.86, 1.0);
uniform vec4 foam_color : source_color = vec4(0.88, 0.93, 0.92, 1.0);
uniform float glow_strength = 0.13;
uniform float clear = 1.0;   // D-255: 1 = průhledná voda nad dnem, 0 = neprůhledná (mapy bez dna, láva)

varying vec2 world_xz;

// celočíselný hash: verze se sin() dávala na hranici buněk pokaždé trochu jinou hodnotu (rovné čáry na vodě)
float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p) + 100000) * uvec2(1597334677u, 3812015801u);
	uint n = (q.x ^ q.y) * 1597334677u;
	n ^= n >> 15u;
	return float((n * 2246822519u) >> 8u) / 16777215.0;
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);   // spojitá i křivost – v odlesku nejsou vidět čtverce mřížky
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// dvě vrstvy šumu, které se posouvají různým směrem
float waves(vec2 p, float t) {
	// každá vrstva je jinak pootočená, ať vlny nejdou podél os mapy
	vec2 q = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * p;
	vec2 r = mat2(vec2(0.33, 0.94), vec2(-0.94, 0.33)) * p;
	float a = noise(q * 0.55 + vec2(t * 0.22, t * 0.09));
	float b = noise(r * 1.3 + vec2(-t * 0.15, t * 0.27) + 17.0);
	float c = noise(p.yx * 1.9 + q * 1.7 + vec2(t * 0.4, -t * 0.31) + 41.0);
	return a * 0.55 + b * 0.32 + c * 0.13;
}

void vertex() {
	world_xz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec2 p = world_xz;
	float t = TIME;
	float h = waves(p, t);
	float e = 0.12;
	float hx = waves(p + vec2(e, 0.0), t) - h;
	float hz = waves(p + vec2(0.0, e), t) - h;
	vec3 wave_normal = normalize(vec3(-hx * 2.2, 1.0, -hz * 2.2) );
	NORMAL = (VIEW_MATRIX * vec4(wave_normal, 0.0)).xyz;

	float shore = smoothstep(0.12, 0.96, UV.x);
	vec3 deep = COLOR.rgb * 0.82;
	vec3 base = mix(deep, shallows.rgb, shore * 0.75);
	base *= 0.92 + h * 0.16;

	float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	base = mix(base, sky_tint.rgb, fresnel * 0.55);

	// pěna: tenký, nepravidelný lem u břehu
	float foam_noise = noise(p * 2.4 + vec2(t * 0.3, -t * 0.2));
	float foam = smoothstep(0.80, 0.97, UV.x + (foam_noise - 0.5) * 0.18);
	// jiskry na hřebenech vln
	float glint = smoothstep(0.80, 0.92, h) * 0.5;

	ALBEDO = mix(base, ripple_tint.rgb, glint * 0.3);
	ALBEDO = mix(ALBEDO, foam_color.rgb, foam * 0.55);
	ROUGHNESS = 0.12;
	SPECULAR = 0.55;
	EMISSION = ALBEDO * glow_strength;
	float cover = mix(0.95, 0.6, smoothstep(0.3, 1.0, UV.x));
	ALPHA = mix(1.0, clamp(max(cover, foam * 0.8) + fresnel * 0.3, 0.0, 1.0), clear);
}
