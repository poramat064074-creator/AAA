shader_type spatial;
render_mode cull_back;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 g = abs(fract(wp.xz * 0.5 - 0.5) - 0.5) / fwidth(wp.xz * 0.5);
	float line = 1.0 - clamp(min(g.x, g.y), 0.0, 1.0);
	vec3 base = vec3(0.06, 0.07, 0.06);
	ALBEDO = mix(base, vec3(0.16, 0.18, 0.16), line);
	ROUGHNESS = 1.0;
}
