shader_type spatial;
// Stejný vzhled jako toon_world, ale bez průhledu kolem hráče (D-264) – mosty, hrady, zem samostatných map.
render_mode specular_disabled;

#define PROPS
#include "res://shaders/toon_core.gdshaderinc"
