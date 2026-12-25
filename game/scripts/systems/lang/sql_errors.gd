extends RefCounted
## Chyby běhu na přesném místě skriptu a návrhy nejbližších jmen.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")

const MAX_CANDIDATES := 200        ## kolik jmen se porovnává, když se hledá překlep


## Chyba běhu u uzlu nebo tokenu s položkami line, col a len. exception je hláška skutečného SQLite.
static func at(rt: Runtime, place: Dictionary, exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if rt._failed:
		return
	rt._line = place.get("line", rt._line)
	rt.throw_error(exception, cs, en, hint_cs, hint_en)
	rt._error.col = place.get("col", 1)
	rt._error.length = place.get("len", 1)


## Práce úměrná délce textu nebo počtu řádků stojí krok za každých 64 jednotek (jednotka je asi 0,2 µs). Volá se před prací;
## false = kroky došly a práce se nesmí začít.
static func charge(rt: Runtime, amount: int) -> bool:
	if amount >= 64:
		@warning_ignore("integer_division")
		rt._steps += amount / 64
		if rt._steps >= rt._limit:
			rt._steps = rt._limit - 1
			rt.tick()
	return not rt._failed


## Dlouhý text platí za každé přečtení, protože ho hned nato někdo prochází.
static func weigh(rt: Runtime, value: Variant) -> Variant:
	if value is String and value.length() >= 64:
		charge(rt, value.length())
	return value


## Hledání textu v textu a ořezávání: Godot v nejhorším případě porovná každý znak s každým.
static func charge_search(rt: Runtime, text: String, what: String) -> bool:
	@warning_ignore("integer_division")
	return charge(rt, text.length() + text.length() * what.length() / 256)


static func too_long(rt: Runtime) -> Variant:
	rt.abort("Text je příliš dlouhý (nejvýš %d znaků)." % Values.MAX_TEXT, "The text is too long (at most %d characters)." % Values.MAX_TEXT)
	return null


## Nejpodobnější jméno, nebo prázdný text.
static func nearest(name: String, candidates: Array) -> String:
	var wanted := name.to_lower().left(40)
	var best := ""
	var best_distance := 1 if wanted.length() <= 3 else (2 if wanted.length() <= 7 else 3)
	for candidate: String in candidates.slice(0, MAX_CANDIDATES):
		var distance := _distance(wanted, candidate.to_lower().left(40))
		if distance < best_distance or (distance == best_distance and best.is_empty()):
			best = candidate
			best_distance = distance
	return best if wanted.length() > 1 else ""


## Počet oprav (záměna, vložení, smazání nebo prohození sousedních písmen).
static func _distance(a: String, b: String) -> int:
	if absi(a.length() - b.length()) > 3:
		return 99
	var before: Array = []
	var row: Array = range(b.length() + 1)
	for i in a.length():
		var next: Array = [i + 1]
		for j in b.length():
			var cost := mini(mini(row[j + 1], next[j]) + 1, row[j] + int(a[i] != b[j]))
			if i > 0 and j > 0 and a[i] == b[j - 1] and a[i - 1] == b[j]:
				cost = mini(cost, before[j - 1] + 1)
			next.append(cost)
		before = row
		row = next
	return row.back()


static func maybe(name: String, candidates: Array, cs := "Nemyslíš %s?", en := "Did you mean %s?") -> Array:
	var best := nearest(name, candidates)
	return ["", ""] if best.is_empty() else [cs % best, en % best]
