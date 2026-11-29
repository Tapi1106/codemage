extends OmniLight3D
## Mihotání plamene (deterministické, bez náhody – aby testy byly stabilní).

var _base := 0.0
var _t := 0.0


func _ready() -> void:
	_base = light_energy
	_t = position.x * 1.7 + position.z


func _process(delta: float) -> void:
	_t += delta
	light_energy = _base * (0.85 + 0.1 * sin(_t * 9.0) + 0.05 * sin(_t * 23.0))
