extends RefCounted
## Pořadí textů. Vlastní soubor: skript, od kterého se dědí a který má statickou mezipaměť, by se při konci hry neuvolnil.

const PUNCTUATION := "_-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$"
const ACCENTS := {"a": "áàăâåäãąā", "c": "ćĉčċç", "d": "ď", "e": "éèĕêěëėęē", "g": "ğĝġģ", "i": "íìĭîïĩįī", "l": "ĺľļł", "n": "ńňñņ",
	"o": "óòŏôöőõøō", "r": "ŕřŗ", "s": "śŝšş", "t": "ťţ", "u": "úùŭûůüűũųū", "y": "ýŷÿ", "z": "źžż", "h": "ĥ", "j": "ĵ", "k": "ķ", "w": "ŵ"}

static var _weights := {}


## Rozdíl prvních odlišných znaků, jinak rozdíl délek.
static func compare_code(a: String, b: String) -> int:
	if a == b:
		return 0
	for i in mini(a.length(), b.length()):
		var c := a.unicode_at(i) - b.unicode_at(i)
		if c != 0:
			return c
	return a.length() - b.length()


## Pořadí textů v C# (kultura Invariant): nejdřív písmena bez ohledu na velikost a háčky, potom háčky, nakonec malá před velkými.
static func collate(a: String, b: String) -> int:
	if a == b:
		return 0
	if _weights.is_empty():
		_fill()
	var second := 0
	var third := 0
	for i in mini(a.length(), b.length()):
		var c := a.unicode_at(i)
		var d := b.unicode_at(i)
		if c == d:
			continue
		var x: Array = _weights.get(c, [1000 + c, 1, 1])
		var y: Array = _weights.get(d, [1000 + d, 1, 1])
		if x[0] != y[0]:
			return -1 if x[0] < y[0] else 1
		if second == 0:
			second = signi(x[1] - y[1])
		if third == 0:
			third = signi(x[2] - y[2])
	if a.length() != b.length():
		return -1 if a.length() < b.length() else 1
	return second if second != 0 else (third if third != 0 else (-1 if a < b else 1))


static func _fill() -> void:
	for i in PUNCTUATION.length():
		_weights[PUNCTUATION.unicode_at(i)] = [40 + i, 1, 1]
	for i in 10:
		_weights[48 + i] = [100 + i, 1, 1]
	for i in 26:
		var c := String.chr(97 + i)
		for k in range(0, ACCENTS.get(c, "").length() + 1):
			var shown: String = c if k == 0 else ACCENTS[c][k - 1]
			_weights[shown.unicode_at(0)] = [200 + i, 1 + k, 1]
			_weights[shown.to_upper().unicode_at(0)] = [200 + i, 1 + k, 2]
	for c in " \t\n\r":
		_weights[c.unicode_at(0)] = [30 if c == " " else 20 + c.unicode_at(0) - 9, 1, 1]
