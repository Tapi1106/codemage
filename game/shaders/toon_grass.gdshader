shader_type spatial;
// Trsy trávy (D-264): stejné tóny a skvrny jako zem pod nimi (toon_core), ale bez průhledu a s výpočtem ve vrcholech.
// U konce dohledu se stébla zasunou do země, takže dávka nezmizí skokem.
render_mode specular_disabled, cull_disabled;

uniform sampler2D noise : filter_nearest, repeat_enable;
uniform float grass_range = 60.0;
uniform float ground_bounce = 0.12;

varying float shade;

void vertex() {
	vec3 root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float near = 1.0 - smoothstep(grass_range * 0.7, grass_range, distance(CAMERA_POSITION_WORLD, root));
	VERTEX = near > 0.0 ? vec3(VERTEX.x, VERTEX.y * near, VERTEX.z) : vec3(0.0);
	shade = 1.0 + (textureLod(noise, root.xz / 96.0, 0.0).r + textureLod(noise, root.xz / 41.0 + vec2(0.37, 0.11), 0.0).r - 1.0) * 0.16;
}

void fragment() {
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = COLOR.rgb * shade;
	ROUGHNESS = 1.0;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float lvl = smoothstep(0.0, 0.08, ndl) * 0.55 + smoothstep(0.45, 0.55, ndl) * 0.45;
	DIFFUSE_LIGHT += LIGHT_COLOR * lvl * ATTENUATION * 0.62;
}
