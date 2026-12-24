shader_type spatial;
// Zem bloku světa v jedné síti (D-264): druh povrchu je v UV vrcholů, blok se kreslí jedním voláním.
render_mode specular_disabled;

#define GROUND
#include "res://shaders/toon_core.gdshaderinc"
