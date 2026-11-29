extends Node
## Čísla vyvážení z res://data/balance/*.json (DESIGN 3.10.5 – nic natvrdo v kódu).

var spells: Dictionary
var build: Dictionary
var magic: Dictionary
var levels: Dictionary
var boss: Dictionary
var elements: Dictionary
var scrolls: Dictionary
var difficulty: Dictionary


func _ready() -> void:
	reload()


func reload() -> void:
	for n in ["spells", "build", "magic", "levels", "boss", "elements", "scrolls", "difficulty"]:
		set(n, JSON.parse_string(FileAccess.get_file_as_string("res://data/balance/%s.json" % n)))


## Odemčené funkce API pro danou fázi jazyka (kumulativně).
func scrolls_for_phase(phase: int) -> Array:
	var out: Array = []
	for p in range(1, phase + 1):
		out.append_array(scrolls.by_phase.get(str(p), []))
	return out


## Násobek síly efektů z magie: 1 + 0,04 × magie.
func magic_scale(magic_points: float) -> float:
	return 1.0 + float(magic.effect_per_magic) * magic_points


## Řádky navíc ve vybavení: +1 za každých 6 magie, max. +5.
func extra_item_lines(magic_points: float) -> int:
	return mini(int(magic.max_extra_lines), int(magic_points) / int(magic.magic_per_extra_line))
