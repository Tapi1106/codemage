class_name LightGrade
extends RefCounted
## D-181: zjemnění barevného tónu regionů. Barvu nálady ponechá, ale stáhne ji k neutrální,
## aby celá scéna nebyla jednobarevná (oranžová vesnice, červená kovárna, modrá propast).

const AMBIENT_NEUTRAL := 0.55
const FOG_NEUTRAL := 0.35
const SUN_NEUTRAL := 0.60
const SUN_WHITE := Color(1.0, 0.97, 0.92)

var ambient: Color
var sun: Color
var fog: Color


func _init(ambient_color: Color, sun_color: Color, fog_color: Color) -> void:
	ambient = toward_grey(ambient_color, AMBIENT_NEUTRAL)
	fog = toward_grey(fog_color, FOG_NEUTRAL)
	sun = sun_color.lerp(SUN_WHITE * maxf(sun_color.get_luminance(), 0.6), SUN_NEUTRAL)


## Smíchá barvu s šedou stejného jasu (sníží sytost, jas zůstane).
static func toward_grey(c: Color, amount: float) -> Color:
	var l := c.get_luminance()
	return c.lerp(Color(l, l, l, c.a), amount)
