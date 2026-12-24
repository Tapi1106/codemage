shader_type spatial;
// Hrubý terén dálky (D-255): blízko kamery se nekreslí.
render_mode specular_disabled;

#define NEAR_CUT
#include "res://shaders/toon_core.gdshaderinc"
