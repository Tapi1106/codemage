shader_type spatial;
// Low-poly svět (D-021): barva z vrcholů × jemná pixelová zrnitost ve světových souřadnicích,
// měkké toon stínování (3 tóny) s teplým nádechem ve stínu.
render_mode specular_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D noise : filter_nearest, repeat_enable;
uniform float noise_strength = 0.10;
uniform float noise_scale = 7.0;        // kolik „zrn“ na jednotku
uniform int pattern = 0;                // 0 nic, 1 dlaždice, 2 prkna, 3 voda, 4 dlažební kostky
uniform vec4 line_color : source_color = vec4(0.0, 0.0, 0.0, 0.18);
uniform vec3 shadow_tint : source_color = vec3(0.55, 0.45, 0.75);

// Průhled (D-023): kruhový výřez kolem hráče na obrazovce. Řeže jen fragmenty, které jsou
// BLÍŽ ke kameře než hráč a nad terénem; postav (sprity) se netýká – mají vlastní materiál.
global uniform vec2 player_screen;      // střed hráče v UV obrazovky (0..1)
global uniform float player_depth;      // vzdálenost hráče od kamery podél osy pohledu
uniform bool occlusion_fade = true;
uniform float occlusion_radius = 0.14;  // podíl výšky obrazovky

varying vec3 world_pos;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// stínový průchod směrového světla má ortogonální projekci – tam neřezat (jinak „děravé“ stíny)
	bool shadow_pass = PROJECTION_MATRIX[3][3] > 0.5;
	if (occlusion_fade && !shadow_pass && world_pos.y > 0.15 && -VERTEX.z < player_depth - 0.6) {
		vec2 d = SCREEN_UV - player_screen;
		d.x *= VIEWPORT_SIZE.x / VIEWPORT_SIZE.y;
		float r = length(d);
		if (r < occlusion_radius * 0.75) {
			discard;
		} else if (r < occlusion_radius) {
			ivec2 fc = ivec2(FRAGCOORD.xy) / 2;
			if ((fc.x + fc.y) % 2 == 0) {
				discard;
			}
		}
	}
	vec3 base = COLOR.rgb * tint.rgb;
	vec2 wp = world_pos.xz;
	if (abs(NORMAL.y) < 0.5) {
		wp = vec2(world_pos.x + world_pos.z, world_pos.y);
	}
	float n = texture(noise, wp * noise_scale / 32.0).r - 0.5;
	base *= 1.0 + n * noise_strength * 2.0;
	if (pattern == 1) {
		vec2 f = fract(world_pos.xz * 1.0);
		float l = step(f.x, 0.04) + step(f.y, 0.04);
		base = mix(base, line_color.rgb, clamp(l, 0.0, 1.0) * line_color.a);
	} else if (pattern == 2) {
		float f = fract(world_pos.z * 4.0);
		base = mix(base, line_color.rgb, step(f, 0.08) * line_color.a);
	} else if (pattern == 4) {
		vec2 q = world_pos.xz * 3.0;
		q.x += step(1.0, mod(floor(q.y), 2.0)) * 0.5;
		vec2 f = fract(q);
		float l = step(f.x, 0.09) + step(f.y, 0.12);
		float var_ = texture(noise, floor(q) / 32.0).r - 0.5;
		base *= 1.0 + var_ * 0.25;
		base = mix(base, line_color.rgb, clamp(l, 0.0, 1.0) * line_color.a * 1.6);
	} else if (pattern == 3) {
		float w = sin(world_pos.x * 3.0 + TIME * 1.5) * sin(world_pos.z * 2.3 - TIME * 1.1);
		base = mix(base, vec3(0.75, 0.95, 1.0), smoothstep(0.82, 0.9, w) * 0.6);
	}
	ALBEDO = base;
	ROUGHNESS = 1.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	// měkké tóny: plné světlo / polostín / stín (s krátkými přechody)
	float lvl = smoothstep(0.0, 0.08, ndl) * 0.55 + smoothstep(0.45, 0.55, ndl) * 0.45;
	float shadow = ATTENUATION;
	vec3 lit = LIGHT_COLOR * lvl * shadow;
	DIFFUSE_LIGHT += lit * 0.62;
}
