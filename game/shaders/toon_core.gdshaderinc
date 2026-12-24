// Společné jádro stínování světa (D-264). Varianty (toon_world, toon_solid, toon_ground, toon_far) si definicemi vypnou,
// co nepotřebují: každé discard bere grafické kartě předčasný test hloubky, proto ho mají jen modely s průhledem.
// CUTOUT = průhled kolem hráče, PROPS = povrch modelů, NEAR_CUT = nekreslit blízko kamery, GROUND = vzor a zrnitost v UV vrcholů.

uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D noise : filter_nearest, repeat_enable;
uniform sampler2D detail_atlas : filter_nearest, repeat_disable;
uniform int prop_surface = 0;
#ifndef GROUND
uniform float noise_strength = 0.10;
#endif
uniform float noise_scale = 7.0;        // kolik „zrn“ na jednotku
#ifndef GROUND
uniform int pattern = 0;                // 0 nic, 1 dlaždice, 2 prkna, 3 voda, 4 dlažební kostky
#endif
uniform vec4 line_color : source_color = vec4(0.0, 0.0, 0.0, 0.18);
uniform vec3 shadow_tint : source_color = vec3(0.55, 0.45, 0.75);

// Průhled (D-023): kruhový výřez kolem hráče na obrazovce. Řeže jen fragmenty, které jsou
// BLÍŽ ke kameře než hráč a nad terénem; postav (sprity) se netýká – mají vlastní materiál.
global uniform vec2 player_screen;      // střed hráče v UV obrazovky (0..1)
global uniform float player_depth;      // vzdálenost hráče od kamery podél osy pohledu
global uniform vec2 focus_screen;       // D-181: druhý průhled – NPC / cíl, ke kterému hráč míří
global uniform float focus_depth;
global uniform float focus_strength;    // 0 = vypnuto, 1 = plně
uniform bool occlusion_fade = true;
uniform float occlusion_radius = 0.14;  // podíl výšky obrazovky
uniform float terrain_glow = 0.0;
uniform float ground_bounce = 0.12;
uniform float vanish = 0.0;             // D-264: od této vzdálenosti se předmět zmenší do země, za vanish + VANISH_BAND není vidět (0 = nikdy)
const float VANISH_BAND = 15.0;
uniform float near_cut = 0.0;           // D-255: hrubý terén dálky se blízko kamery nekreslí (byl by vidět pod vodou)

varying vec3 world_pos;
varying vec3 prop_pos;
varying vec3 prop_normal;
varying float facing_up;                // složka y normály ve světě
#ifdef GROUND
varying flat vec2 ground_kind;          // x = pattern, y = noise_strength
#endif

void vertex() {
#ifdef GROUND
	ground_kind = UV;
#endif
	prop_pos = VERTEX;
	prop_normal = NORMAL;
#ifdef PROPS
	// směrové světlo (stíny) má ortogonální projekci a jinou kameru – tam se nezmenšuje
	if (vanish > 0.0 && PROJECTION_MATRIX[3][3] < 0.5) {
		VERTEX *= 1.0 - smoothstep(vanish, vanish + VANISH_BAND, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
	}
#endif
	facing_up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

#ifdef CUTOUT
float bayer4(ivec2 p) {
	int m[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	return (float(m[p.y * 4 + p.x]) + 0.5) / 16.0;
}

// 0 = kreslit, 1 = úplně vyříznout; mezi tím plynulý okraj (ditherovaný).
float see_through(vec2 uv, float depth, vec2 center, float center_depth, float radius, vec2 vp, float margin) {
	if (depth >= center_depth - margin) {
		return 0.0;
	}
	vec2 d = uv - center;
	d.x *= vp.x / vp.y;
	return 1.0 - smoothstep(radius * 0.55, radius, length(d));
}

#endif

#ifdef PROPS
// The atlas contributes luminance only, preserving the model's vertex colors.
float atlas_detail(vec2 uv, vec2 tile) {
	vec2 pixel = floor(fract(uv) * 16.0);
	vec2 size = vec2(textureSize(detail_atlas, 0));
	vec3 sample_color = texture(detail_atlas, (tile * 16.0 + pixel + 0.5) / size).rgb;
	return dot(sample_color, vec3(0.299, 0.587, 0.114));
}

float prop_detail(vec3 color) {
	vec3 facing = normalize(prop_normal);
	vec3 axis = abs(facing);
	vec2 uv = prop_pos.xy;
	if (axis.y > max(axis.x, axis.z)) {
		uv = prop_pos.xz;
	} else if (axis.x > axis.z) {
		uv = prop_pos.zy;
	}
	vec2 tile = vec2(0, 2); // wall_side
	float scale = 1.2;
	float strength = 0.55;
	bool timber = color.r > color.b * 1.65 && color.g < color.r * 0.78;
	float peak = max(max(color.r, color.g), color.b);
	bool vivid = peak - min(min(color.r, color.g), color.b) > peak * 0.6 && (!timber || (peak > 0.25 && color.g < color.r * 0.25));
	bool building = prop_surface == 1 || prop_surface == 3 || prop_surface == 8;
	if (prop_pos.y < 0.0 && axis.y < 0.5 && !timber && prop_surface != 4 && prop_surface != 5) {
		tile = vec2(0, 2); // D-259: foundation courses under every building
		strength = 0.55;
	} else if (building && prop_pos.y > 1.2 && facing.y > 0.28 && facing.y < 0.97) {
		// D-259: krytina běží po spádu střechy – řady vodorovně, délka měřená po sklonu
		uv = vec2(dot(prop_pos.xz, normalize(vec2(-facing.z, facing.x))), prop_pos.y / sqrt(1.0 - facing.y * facing.y));
		tile = prop_surface == 8 ? vec2(0, 4) : vec2(0, 2); // straw or staggered tiles
		scale = prop_surface == 8 ? 1.6 : 2.2;
		strength = prop_surface == 8 ? 0.55 : 0.42;
	} else if (building && prop_pos.y > 1.2 && facing.y < -0.28 && (timber || prop_surface != 1)) {
		tile = vec2(3, 2); // boards under the roof and the jetty
		strength = 0.30;
	} else if (prop_surface == 1) {
		if (peak < 0.16) {
			tile = vec2(2, 1); // smooth iron
			scale = 4.0;
			strength = 0.23;
		} else if (vivid) {
			return 1.0; // stained glass, banners and gilding have no masonry on them
		} else if (timber) {
			tile = vec2(0, 4);
			strength = 0.24;
		} else if (axis.y > 0.85) {
			tile = vec2(2, 3); // coping stone
		}
	} else if (prop_surface == 2) {
		tile = vec2(3, 2); // planks
		strength = 0.34;
	} else if (prop_surface == 3 || prop_surface == 8) {
		tile = timber ? vec2(0, 4) : vec2(1, 1); // beams or plaster
		strength = timber ? 0.24 : 0.16;
	} else if (prop_surface == 4) {
		tile = timber ? vec2(0, 4) : vec2(1, 4); // bark or foliage
		scale = 1.8;
		strength = 0.5;   // D-181: výraznější listí a kůra (ladí s pixelovými postavami)
	} else if (prop_surface == 5) {
		if (!timber) {
			vec2 thread = uv * 24.0;
			vec2 cell = floor(thread);
			float weave = step(0.55, fract(thread.x + mod(cell.y, 2.0) * 0.5));
			float sharpness = 1.0 - smoothstep(0.3, 0.85, max(fwidth(thread.x), fwidth(thread.y)));
			return 1.0 - weave * 0.15 * sharpness;
		}
		tile = vec2(3, 2);
		scale = 3.0;
		strength = 0.25;
	} else {
		tile = prop_surface == 6 ? vec2(1, 3) : vec2(2, 1);
		scale = 1.7;
		strength = prop_surface == 6 ? 0.22 : 0.32;
	}
	vec2 footprint = fwidth(uv * scale);
	float visible_detail = 1.0 - smoothstep(0.07, 0.3, max(footprint.x, footprint.y));   // D-181: detail vydrží i zdálky
	return 1.0 + (atlas_detail(uv * scale, tile) - 0.43) * strength * visible_detail;
}

#endif

void fragment() {
#ifdef GROUND
	int pattern = int(ground_kind.x + 0.5);
	float noise_strength = ground_kind.y;
#endif
#ifdef NEAR_CUT
	if (near_cut > 0.0 && distance(CAMERA_POSITION_WORLD, world_pos) < near_cut) {
		discard;
	}
#endif
#ifdef CUTOUT
	// stínový průchod směrového světla má ortogonální projekci – tam neřezat (jinak „děravé“ stíny)
	bool shadow_pass = PROJECTION_MATRIX[3][3] > 0.5;
	if (occlusion_fade && !shadow_pass && world_pos.y > 0.15) {
		float cut = see_through(SCREEN_UV, -VERTEX.z, player_screen, player_depth, occlusion_radius, VIEWPORT_SIZE, 0.6);
		if (focus_strength > 0.0) {
			cut = max(cut, focus_strength * see_through(SCREEN_UV, -VERTEX.z, focus_screen, focus_depth,
				occlusion_radius * 0.8, VIEWPORT_SIZE, 1.4));
		}
		// D-181: plynulý přechod Bayerovým ditherem 4×4 místo tvrdé šachovnice
		ivec2 fc = ivec2(FRAGCOORD.xy) % 4;
		if (cut > bayer4(fc)) {
			discard;
		}
	}
#endif
	vec3 base = COLOR.rgb * tint.rgb;
#ifdef PROPS
	if (prop_surface > 0) {
		base *= prop_detail(COLOR.rgb);
	}
#endif
	vec2 wp = world_pos.xz;
	if (abs(NORMAL.y) < 0.5) {
		wp = vec2(world_pos.x + world_pos.z, world_pos.y);
	}
	float n = texture(noise, wp * noise_scale / 32.0).r - 0.5;
	base *= 1.0 + n * noise_strength * 2.0;
	if (prop_surface == 0 && abs(NORMAL.y) > 0.5) {
		// D-181: velké skvrny světlejší/tmavší země, aby plocha dlaždic nebyla jednolitá
		float macro = texture(noise, world_pos.xz / 96.0).r + texture(noise, world_pos.xz / 41.0 + vec2(0.37, 0.11)).r - 1.0;
		base *= 1.0 + macro * 0.16;
	}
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
	} else if (pattern == 5 || pattern == 6) {
		float row = smoothstep(0.23, 0.44, abs(fract(world_pos.x * 2.0) - 0.5));
		float seedlings = step(0.25, fract(world_pos.z * 2.4 + floor(world_pos.x * 2.0) * 0.17));
		base *= mix(1.16, 0.65, row);
		if (pattern == 6) {
			base = mix(base, vec3(0.22, 0.32, 0.058), (1.0 - row) * seedlings * 0.47);
		}
	} else if (pattern == 3) {
		float w = sin(world_pos.x * 3.0 + TIME * 1.5) * sin(world_pos.z * 2.3 - TIME * 1.1);
		base = mix(base, vec3(0.75, 0.95, 1.0), smoothstep(0.82, 0.9, w) * 0.6);
	}
	ALBEDO = base;
	EMISSION = base * terrain_glow;
	ROUGHNESS = 1.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	// měkké tóny: plné světlo / polostín / stín (s krátkými přechody)
	float lvl = smoothstep(0.0, 0.08, ndl) * 0.55 + smoothstep(0.45, 0.55, ndl) * 0.45;
	float shadow = ATTENUATION;
	vec3 lit = LIGHT_COLOR * lvl * shadow;
	DIFFUSE_LIGHT += lit * 0.62;
	if (LIGHT_IS_DIRECTIONAL) {
		// D-259: slunce odražené od země, aby podhledy a spodky nebyly černé jako díra
		DIFFUSE_LIGHT += LIGHT_COLOR * ground_bounce * (0.5 - 0.5 * facing_up);
	}
}
