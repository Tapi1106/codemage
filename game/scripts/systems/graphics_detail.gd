class_name GraphicsDetail
extends RefCounted
## Co která kvalita grafiky kreslí (D-264). Úroveň nastavuje Settings.apply(); svět čte hodnoty odtud, aby nezávisel
## na autoloadech (nástroje spouštěné s -s staví svět dřív, než jsou autoloady k dispozici).
## Dohledy jsou v metrech, bloky světa mají 32 m.
##
## scale = rozlišení 3D obrazu, chunks = podrobné bloky kolem hráče, tree_chunks = vzdálený les, trees = kde se
## podrobný strom mění na jednoduchý, grass = podíl trsů trávy, grass_range = dohled trávy, small / fields / people = dohled
## drobných předmětů, porostů a postav (0 = bez omezení), lod = o kolik pixelů se smí lišit zjednodušený model.

const LEVELS := [
	{"scale": 0.65, "msaa": Viewport.MSAA_DISABLED, "chunks": 3, "tree_chunks": 9, "trees": 60.0,
		"grass": 0.4, "grass_range": 28.0, "small": 50.0, "fields": 80.0, "people": 60.0, "lod": 3.0},
	{"scale": 0.85, "msaa": Viewport.MSAA_DISABLED, "chunks": 4, "tree_chunks": 14, "trees": 110.0,
		"grass": 1.0, "grass_range": 60.0, "small": 110.0, "fields": 0.0, "people": 110.0, "lod": 1.0},
	{"scale": 1.0, "msaa": Viewport.MSAA_4X, "chunks": 4, "tree_chunks": 14, "trees": 110.0,
		"grass": 1.0, "grass_range": 90.0, "small": 150.0, "fields": 0.0, "people": 150.0, "lod": 1.0},
]

static var level := 1


static func value(key: String) -> Variant:
	return LEVELS[level][key]
