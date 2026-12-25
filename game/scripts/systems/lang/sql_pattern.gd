extends RefCounted
## Hledání podle vzoru: LIKE (% a _, bez ohledu na velikost písmen bez diakritiky) a GLOB (* ? [a-z]).
## Vzor se rozdělí na kusy mezi hvězdičkami a každý se hledá co nejvíc vlevo, takže práce neroste s jejich počtem.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")

const ANY := -1


## Kus vzoru bez hvězdiček.
class Piece extends RefCounted:
	var text := ""
	var parts: Array = []          ## znak po znaku: kód, ANY nebo Class; prázdné = stačí hledat text
	var size := 0


## Závorky GLOB.
class Class extends RefCounted:
	var inverted := false
	var codes := {}
	var ranges: Array = []

	func has(c: int) -> bool:
		return (codes.has(c) or ranges.any(func(r): return c >= r[0] and c <= r[1])) != inverted


var is_glob := false
var _pattern: Variant = null       ## naposled přeložený vzor; bývá pro všechny řádky stejný
var _escape := ""
var _pieces: Array = []
var _possible := true              ## false = vzor je useknutý a nesedí na nic
var _work := 0                     ## práce, která se ještě nezapočítala do kroků


func matches(rt: Runtime, text: String, pattern: String, escape := "") -> bool:
	if pattern != _pattern or escape != _escape:
		if not Errors.charge(rt, pattern.length() * 2):
			return false
		_pattern = pattern
		_escape = escape
		_compile(pattern)
	if not _possible:
		return false
	if not is_glob:
		text = Values.lower_ascii(text)
	_work = 0
	var out := _match(rt, text)
	return Errors.charge(rt, _work) and out


# ---------------------------------------------------------------- překlad vzoru

func _compile(pattern: String) -> void:
	_possible = true
	_pieces = []
	var star := "*" if is_glob else "%"
	if "[" in pattern if is_glob else (not _escape.is_empty() and _escape in pattern):
		_compile_slowly(pattern, star)
		return
	if not is_glob:
		pattern = Values.lower_ascii(pattern)
	var one := "?" if is_glob else "_"
	for part in pattern.split(star):
		var piece := Piece.new()
		piece.text = part
		piece.size = part.length()
		if one in part:
			for i in part.length():
				piece.parts.append(part.unicode_at(i) if part[i] != one else ANY)
		_pieces.append(piece)
	_drop_empty()


func _compile_slowly(pattern: String, star: String) -> void:
	var piece := Piece.new()
	var at := 0
	while at < pattern.length():
		var c := pattern[at]
		if not is_glob and c == _escape:
			at += 1
			if at >= pattern.length():
				_possible = false
				return
			piece.parts.append(Values.lower_ascii(pattern[at]).unicode_at(0))
		elif c == star:
			_pieces.append(piece)
			piece = Piece.new()
		elif c == ("?" if is_glob else "_"):
			piece.parts.append(ANY)
		elif is_glob and c == "[":
			at = _class(piece, pattern, at + 1)
			if at < 0:
				_possible = false
				return
		else:
			piece.parts.append((c if is_glob else Values.lower_ascii(c)).unicode_at(0))
		at += 1
	_pieces.append(piece)
	for item: Piece in _pieces:
		item.size = item.parts.size()
	_drop_empty()


## Přečte závorky GLOB od místa at a vrátí místo koncové ], nebo -1.
static func _class(piece: Piece, pattern: String, at: int) -> int:
	var out := Class.new()
	if pattern.substr(at, 1) == "^":
		out.inverted = true
		at += 1
	if pattern.substr(at, 1) == "]":
		out.codes[93] = true
		at += 1
	var last := -1
	while at < pattern.length() and pattern[at] != "]":
		var c := pattern.unicode_at(at)
		if c == 45 and last >= 0 and at + 1 < pattern.length() and pattern[at + 1] != "]":
			at += 1
			out.ranges.append([last, pattern.unicode_at(at)])
			last = -1
		else:
			out.codes[c] = true
			last = c
		at += 1
	piece.parts.append(out)
	return at if at < pattern.length() else -1


## Víc hvězdiček vedle sebe je totéž co jedna.
func _drop_empty() -> void:
	var last := _pieces.size() - 1
	_pieces = range(_pieces.size()).filter(func(i): return i == 0 or i == last or _pieces[i].size > 0).map(func(i): return _pieces[i])


# ---------------------------------------------------------------- porovnání

func _match(rt: Runtime, text: String) -> bool:
	var first: Piece = _pieces[0]
	var last: Piece = _pieces.back()
	if _pieces.size() == 1:
		return text.length() == first.size and _fits(first, text, 0)
	var at := first.size
	var end := text.length() - last.size
	if at > end or not _fits(first, text, 0) or not _fits(last, text, end):
		return false
	for i in range(1, _pieces.size() - 1):
		at = _find(rt, _pieces[i], text, at, end)
		if at < 0:
			return false
		at += _pieces[i].size
	return true


func _fits(piece: Piece, text: String, at: int) -> bool:
	if piece.parts.is_empty():
		_work += piece.size
		return piece.size == 0 or text.substr(at, piece.size) == piece.text
	for i in piece.parts.size():
		var part: Variant = piece.parts[i]
		_work += 2
		if part is int:
			if part != ANY and part != text.unicode_at(at + i):
				return false
		else:
			_work += 8 + part.ranges.size()
			if not part.has(text.unicode_at(at + i)):
				return false
	return true


## Nejlevější místo kusu mezi at a end, nebo -1.
func _find(rt: Runtime, piece: Piece, text: String, at: int, end: int) -> int:
	_work += 4
	var found := -1
	if piece.parts.is_empty():
		found = text.find(piece.text, at)
		var passed := (found if found >= 0 else text.length()) - at
		@warning_ignore("integer_division")
		_work += passed / 4 + passed * piece.size / 256
		if found + piece.size > end:
			found = -1
	else:
		for from in range(at, end - piece.size + 1):
			_work += 3
			if _fits(piece, text, from):
				found = from
				break
			if _work > 1024 and not _pay(rt):
				return -1
	return found if _work <= 1024 or _pay(rt) else -1


func _pay(rt: Runtime) -> bool:
	var work := _work
	_work = 0
	return Errors.charge(rt, work)
