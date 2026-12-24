shader_type spatial;
// Low-poly svět (D-021): barva z vrcholů × jemná pixelová zrnitost ve světových souřadnicích,
// měkké toon stínování (3 tóny) s teplým nádechem ve stínu. Modely s průhledem kolem hráče (D-023).
render_mode specular_disabled;

#define CUTOUT
#define PROPS
#include "res://shaders/toon_core.gdshaderinc"
