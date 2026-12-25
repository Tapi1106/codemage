extends RefCounted
## Metody textů. JavaScript počítá znaky po 16 bitech, takže obrázek 😀 má délku 2; Godot ho bere jako jeden znak.
## Texty jen z běžných znaků (skoro všechny) proto jdou rychlou cestou a ostatní přes pole kódů.
## Půlku rozděleného znaku a znak 0 Godot v textu neudrží. Zastupují je znaky ze soukromé oblasti Unicode: půlka D800–DFFF
## je uložená jako E800–EFFF a znak 0 jako E7FF, takže mají délku 1 a dají se zase spojit. Kdo je chce napsat doopravdy, dostane chybu.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Locale := preload("res://scripts/systems/lang/js_locale.gd")
const BLANK := " \t\n\r\u000b\u000c\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
const HALF := 0x1000                ## o kolik je zástupný znak dál než půlka, kterou zastupuje
const ZERO := 0xE7FF

static var halves := false          ## už někde vznikla samotná půlka; do té doby se spojovat nemusí
static var _reserved := RegEx.create_from_string("[\\x{e0f0}\\x{e0f1}\\x{e7ff}-\\x{efff}]")
static var _stand_ins := RegEx.create_from_string("[\\x{e7ff}-\\x{efff}]")
static var _escaped := RegEx.create_from_string("[\\x01-\\x1f\\x{e7ff}-\\x{efff}]")
static var _escaped_all := RegEx.create_from_string("[\\x01-\\x1f\\x7f-\\x{9f}\\x{e7ff}-\\x{efff}]")
static var _pairs := RegEx.create_from_string("[\\x{e800}-\\x{ebff}][\\x{ec00}-\\x{efff}]")
static var _lone := RegEx.create_from_string("[\\x{e800}-\\x{efff}]")
static var _high := RegEx.create_from_string("[\\x{e000}-\\x{10ffff}]")
static var _last_sigma := RegEx.create_from_string("(?<=\\p{L})Σ(?!\\p{L})")

const METHODS := {"at": 1, "charAt": 1, "charCodeAt": 1, "codePointAt": 1, "concat": 1, "endsWith": 1, "includes": 1, "indexOf": 1,
	"lastIndexOf": 1, "padEnd": 2, "padStart": 2, "repeat": 1, "replace": 2, "replaceAll": 2, "slice": 2, "split": 2, "startsWith": 1, "substr": 2,
	"substring": 2, "toLowerCase": 0, "toString": 0, "toUpperCase": 0, "trim": 0, "trimEnd": 0, "trimStart": 0, "valueOf": 0,
	"localeCompare": 1, "match": 1, "matchAll": 1, "normalize": 0, "search": 1, "toLocaleLowerCase": 0, "toLocaleUpperCase": 0,
	"isWellFormed": 0, "toWellFormed": 0}
const UNSUPPORTED := ["anchor", "big", "bold", "link", "small", "strike", "sub", "sup"]


static func length(text: String) -> int:
	return text.to_utf16_buffer().size() / 2


## Úsek podle 16bitových pozic. Z rozděleného znaku zůstane půlka.
static func part(text: String, from: int, to: int) -> String:
	from = maxi(from, 0)
	if to <= from:
		return ""
	var units := text.to_utf16_buffer()
	var size := units.size() / 2
	if size == text.length():
		return text.substr(from, to - from)
	to = mini(to, size)
	if to <= from:
		return ""
	units = units.slice(from * 2, to * 2)
	var first := units.decode_u16(0)
	if first & 0xFC00 == 0xDC00:
		units.encode_u16(0, first + HALF)
		halves = true
	var last := units.decode_u16(units.size() - 2)
	if last & 0xFC00 == 0xD800:
		units.encode_u16(units.size() - 2, last + HALF)
		halves = true
	return units.get_string_from_utf16()


## Skutečný 16bitový kód na dané pozici.
static func unit(units: PackedByteArray, at: int) -> int:
	var code := units.decode_u16(at * 2)
	return code if code < ZERO or code >= 0xF000 else (code - HALF if code > ZERO else 0)


## Text z 16bitových kódů nebo čísel znaků; dvojice půlek spojí do jednoho znaku.
static func from_codes(codes: Array) -> String:
	var out := PackedStringArray()
	var i := 0
	while i < codes.size():
		var code: int = codes[i]
		var next: int = codes[i + 1] if i + 1 < codes.size() else 0
		if code >= 0xD800 and code < 0xDC00 and next >= 0xDC00 and next < 0xE000:
			code = 0x10000 + ((code - 0xD800) << 10) + next - 0xDC00
			i += 1
		out.append(from_code(code))
		i += 1
	return "".join(out)


static func from_code(code: int) -> String:
	halves = halves or code == 0 or (code >= 0xD800 and code < 0xE000)
	return String.chr(stored(code))


## Kód, pod kterým je znak uložený.
static func stored(code: int) -> int:
	return code + HALF if code >= 0xD800 and code < 0xE000 else (code if code > 0 else ZERO)


## Znak, který už zastupuje půlku nebo znak 0 nebo začíná symbol (viz V.SYMBOL), takže ho program použít nesmí.
static func is_reserved(code: int) -> bool:
	return (code >= ZERO and code < 0xF000) or code == 0xE0F0 or code == 0xE0F1


static func find_reserved(text: String) -> int:
	var found := _reserved.search(text)
	return found.get_start() if found != null else -1


static func refuse_reserved(rt) -> void:
	rt.abort("Zvláštní znaky od U+E0F0 do U+EFFF tady nejdou použít.", "The special characters U+E0F0 to U+EFFF cannot be used here.")


## Po spojení textů: půlky, které se dostaly k sobě, zase tvoří jeden znak.
static func mend(rt, text: String) -> String:
	if halves:
		rt.charge(text.length() >> 2)
	return mended(text)


static func mended(text: String) -> String:
	return join_halves(text) if halves and _pairs.search(text) != null else text


static func join_halves(text: String) -> String:
	var units := text.to_utf16_buffer()
	var i := 0
	while i < units.size():
		var code := units.decode_u16(i)
		i += 2
		if code < 0xE800 or code > 0xEFFF:
			continue
		var next := units.decode_u16(i) if i < units.size() else 0
		if code < 0xEC00 and next >= 0xEC00 and next <= 0xEFFF:
			units.encode_u16(i - 2, code - HALF)
			units.encode_u16(i, next - HALF)
			i += 2
		else:
			halves = true
	return units.get_string_from_utf16()


## Opak: každý znak nad U+FFFF jako dvě půlky. Pozice v takovém textu jsou pozice JavaScriptu.
static func split_halves(rt, text: String) -> String:
	var out := split_units(text)
	if out.length() != text.length():
		rt.charge(out.length() >> 1)
	return out


static func split_units(text: String) -> String:
	var units := text.to_utf16_buffer()
	if units.size() == text.length() * 2:
		return text
	for i in range(0, units.size(), 2):
		var code := units.decode_u16(i)
		if code & 0xF800 == 0xD800:
			units.encode_u16(i, code + HALF)
	return units.get_string_from_utf16()


## Nahradí řídicí znaky a samotné půlky jejich zápisem; shape je tvar řídicích znaků, upper k nim přidá i ty od 7F do 9F. Půlka je vždy \ud83d.
static func escape_controls(text: String, shape: String, upper: bool) -> String:
	var wanted := _escaped_all if upper else _escaped
	var found := wanted.search(text)
	if found == null:
		return text
	var out := PackedStringArray()
	var done := 0
	while found != null:
		var at_index := found.get_start()
		var code := text.unicode_at(at_index)
		out.append(text.substr(done, at_index - done) + ("\\u%x" % (code - HALF) if code > ZERO else shape % (code if code < ZERO else 0)))
		done = at_index + 1
		found = wanted.search(text, done)
	out.append(text.substr(done))
	return "".join(out)


## Texty, které se v Godotu porovnají stejně jako v JavaScriptu. Ten řadí podle 16bitových kódů, takže 😀 je před ～ (U+FF5E).
static func sortable(rt, texts: Array) -> Array:
	if texts.all(func(text: String) -> bool: return not rt.charge(text.length()) or _high.search(text) == null):
		return texts
	return texts.map(func(text: String) -> String:
		if not rt.charge(text.length() * 4):
			return ""
		var codes := split_units(text).to_utf32_buffer().to_int32_array()
		for i in codes.size():
			var code := codes[i]
			# Půlky zůstanou na svém místě mezi U+D7FF a U+E000, znak 0 jde před všechny.
			codes[i] = 1 if code == ZERO else (code + 0x10000 if code >= 0xF000 or (code >= 0xE000 and code < ZERO) else (code if code > ZERO else mini(code + 1, 0xD7FF)))
		return codes.to_byte_array().get_string_from_utf32())


## Text pro výpis a pro hru, která půlky nezná.
static func shown(text: String) -> String:
	return _stand_ins.sub(text, "\ufffd", true) if halves else text


static func char_at(text: String, at: int) -> Variant:
	if at < 0 or at >= text.length() * 2:
		return null
	var units := text.to_utf16_buffer()
	if units.size() == text.length() * 2:
		return text[at] if at < text.length() else null
	return part(text, at, at + 1) if at * 2 < units.size() else null


## Převod pozice mezi počítáním Godotu a JavaScriptu.
static func to_units(text: String, at: int) -> int:
	return length(text.left(at)) if at > 0 else at


static func from_units(text: String, at: int) -> int:
	return part(text, 0, at).length()


## Pozice jako u slice: záporná se počítá od konce.
static func bound(rt, value: Variant, size: int, default_value: int) -> int:
	var at: int = rt.to_whole(value, default_value)
	return maxi(size + at, 0) if at < 0 else mini(at, size)


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


## Hledaný text; undefined hledá slovo "undefined", jako JavaScript.
static func _wanted(rt, args: Array) -> String:
	if arg(args, 0) is V.JsRegExp:
		rt.throw_js("TypeError", "First argument to String.prototype.includes must not be a regular expression", "Tahle metoda hledá text, ne regulární výraz.",
			"This method looks for a text, not for a regular expression.", "Napiš vyraz.test(text).", "Write expression.test(text).")
		return ""
	return rt.to_text(arg(args, 0))


static func at(rt, text: String, args: Array) -> Variant:
	var position: int = rt.to_whole(arg(args, 0))
	return char_at(text, position + length(text) if position < 0 else position)


static func charAt(rt, text: String, args: Array) -> Variant:
	var found: Variant = char_at(text, rt.to_whole(arg(args, 0)))
	return found if found != null else ""


static func charCodeAt(rt, text: String, args: Array) -> Variant:
	var units := text.to_utf16_buffer()
	var position: int = rt.to_whole(arg(args, 0))
	return float(unit(units, position)) if position >= 0 and position * 2 < units.size() else NAN


static func codePointAt(rt, text: String, args: Array) -> Variant:
	var position: int = rt.to_whole(arg(args, 0))
	var units := text.to_utf16_buffer()
	if position < 0 or position * 2 >= units.size():
		return null
	var code := unit(units, position)
	var next := units.decode_u16(position * 2 + 2) if position * 2 + 2 < units.size() else 0
	if code & 0xFC00 == 0xD800 and next & 0xFC00 == 0xDC00:
		code = 0x10000 + ((code & 0x3FF) << 10) + (next & 0x3FF)
	return float(code)


static func concat(rt, text: String, args: Array) -> Variant:
	for value in args:
		text += rt.to_text(value)
		if not rt.charge_text(text.length()) or not rt.fits_text(text):
			return null
	return mend(rt, text)


## Text a hledaný text ve tvaru, ve kterém jde najít i polovina znaku.
static func _forms(rt, text: String, wanted: String) -> Array:
	return [split_halves(rt, text), split_halves(rt, wanted)] if halves and _stand_ins.search(wanted) != null else [text, wanted]


static func endsWith(rt, text: String, args: Array) -> Variant:
	var size := length(text)
	var forms := _forms(rt, part(text, 0, clampi(rt.to_whole(arg(args, 1), size), 0, size)), _wanted(rt, args))
	return forms[0].ends_with(forms[1])


static func includes(rt, text: String, args: Array) -> Variant:
	return _index(rt, text, _wanted(rt, args), arg(args, 1)) >= 0.0


static func indexOf(rt, text: String, args: Array) -> Variant:
	return _index(rt, text, rt.to_text(arg(args, 0)), arg(args, 1))


static func _index(rt, text: String, wanted: String, start: Variant) -> float:
	var from := clampi(rt.to_whole(start), 0, length(text))
	if wanted.is_empty():
		return float(from)
	rt.charge(text.length() >> 2)
	var forms := _forms(rt, text, wanted)
	return float(to_units(forms[0], forms[0].find(forms[1], from_units(forms[0], from))))


static func lastIndexOf(rt, text: String, args: Array) -> Variant:
	rt.charge(text.length() >> 2)
	var wanted: String = rt.to_text(arg(args, 0))
	var size := length(text)
	var limit: float = rt.to_number(arg(args, 1))
	var from := size if is_nan(limit) else int(clampf(limit, 0.0, size))
	if wanted.is_empty():
		return float(from)
	var forms := _forms(rt, text, wanted)
	return float(to_units(forms[0], forms[0].left(from_units(forms[0], from) + forms[1].length()).rfind(forms[1])))


static func padEnd(rt, text: String, args: Array) -> Variant:
	return mend(rt, text + _padding(rt, text, args))


static func padStart(rt, text: String, args: Array) -> Variant:
	return mend(rt, _padding(rt, text, args) + text)


static func _padding(rt, text: String, args: Array) -> String:
	var wanted: int = rt.to_whole(arg(args, 0))
	var missing := wanted - length(text)
	var filler: String = " " if arg(args, 1) == null else rt.to_text(args[1])
	if missing <= 0 or filler.is_empty() or rt._failed or not rt.fits_length(wanted) or not rt.charge_text(wanted):
		return ""
	return part(filler.repeat(missing / length(filler) + 1), 0, missing)


static func repeat(rt, text: String, args: Array) -> Variant:
	var count: float = rt.to_number(arg(args, 0))
	if count <= -1.0 or is_inf(count):
		rt.throw_js("RangeError", "Invalid count value: " + rt.to_text(arg(args, 0)), "Text nejde zopakovat %skrát." % rt.to_text(arg(args, 0)), "A text cannot be repeated %s times." % rt.to_text(arg(args, 0)))
		return null
	if is_nan(count) or text.is_empty():
		return ""
	if not rt.fits_length(count * text.length()) or not rt.charge_text(int(count) * text.length()):
		return null
	return mend(rt, text.repeat(int(count)))


static func replace(rt, text: String, args: Array) -> Variant:
	if arg(args, 0) is V.JsRegExp:
		return rt.Builtins.Regex.replace(rt, args[0], text, arg(args, 1))
	return _replace(rt, text, args, false)


static func replaceAll(rt, text: String, args: Array) -> Variant:
	if arg(args, 0) is V.JsRegExp:
		if args[0].flags.contains("g"):
			return rt.Builtins.Regex.replace(rt, args[0], text, arg(args, 1))
		rt.throw_js("TypeError", "String.prototype.replaceAll called with a non-global RegExp argument", "replaceAll potřebuje výraz s přepínačem g.", "replaceAll needs an expression with the flag g.", "Napiš /…/g.", "Write /…/g.")
		return null
	return _replace(rt, text, args, true)


static func _replace(rt, text: String, args: Array, all: bool) -> Variant:
	var by: Variant = arg(args, 1)
	var pattern: String = "" if by is V.JsFunction else rt.to_text(by)
	var given := text
	var forms := _forms(rt, text, rt.to_text(arg(args, 0)))
	var wanted: String = forms[1]
	text = forms[0] if not (all and wanted.is_empty()) else split_halves(rt, text)
	halves = halves or text != given
	if rt._failed or not rt.charge(text.length() >> 2):
		return null
	if all and not by is V.JsFunction and not pattern.contains("$") and not wanted.is_empty():
		if not rt.fits_length(text.length() + text.count(wanted) * (pattern.length() - wanted.length())):
			return null
		return mend(rt, text.replace(wanted, pattern))
	var out := ""
	var done := 0
	var found := text.find(wanted) if not wanted.is_empty() else 0
	while found >= 0:
		var piece := pattern
		if by is V.JsFunction:
			piece = rt.to_text(rt.call_function(by, null, [mend(rt, wanted), float(to_units(text, found)), given]))
		elif pattern.contains("$"):
			piece = expand(rt, pattern, func(mark: String) -> Variant: return _mark(text, wanted, found, mark))
		out += text.substr(done, found - done) + piece
		done = found + wanted.length()
		if rt._failed or not rt.fits_text(out):
			return null
		if not all or not rt.charge_text(text.length() + out.length()) or not rt.tick():
			break
		if wanted.is_empty():
			found = found + 1 if found < text.length() else -1
		else:
			found = text.find(wanted, done)
	out += text.substr(done)
	return mend(rt, out) if not rt._failed and rt.fits_text(out) else null


## Znak za $ v náhradě: $& je nalezený text, $` část před ním, $' část za ním a $$ samotný dolar.
static func _mark(text: String, wanted: String, found: int, mark: String) -> Variant:
	match mark[0]:
		"$": return ["$", 1]
		"&": return [wanted, 1]
		"`": return [text.left(found), 1]
		"'": return [text.substr(found + wanted.length()), 1]
	return null


## Náhrada s dosazenými značkami. mark dostane zbytek zápisu za $ (nejvýš tolik znaků, kolik značka může mít) a vrátí
## [text, kolik znaků přečetla], nebo null, když $ nic neznamená.
static func expand(rt, pattern: String, mark: Callable) -> String:
	var out := PackedStringArray()
	var size := 0
	var from := 0
	rt.charge(pattern.length())
	while true:
		var at_index := pattern.find("$", from)
		if at_index < 0 or at_index + 1 >= pattern.length():
			break
		var made: Variant = mark.call(pattern.substr(at_index + 1, 100))
		out.append(pattern.substr(from, at_index - from) + (made[0] if made != null else "$"))
		from = at_index + 1 + (made[1] if made != null else 0)
		size += out[-1].length()
		if not rt.charge(32) or not rt.fits_length(size):
			return ""
	out.append(pattern.substr(from))
	return "".join(out)


static func slice(rt, text: String, args: Array) -> Variant:
	var size := length(text)
	return part(text, bound(rt, arg(args, 0), size, 0), bound(rt, arg(args, 1), size, size))


static func substring(rt, text: String, args: Array) -> Variant:
	var size := length(text)
	var from := clampi(rt.to_whole(arg(args, 0)), 0, size)
	var to := clampi(rt.to_whole(arg(args, 1), size), 0, size)
	return part(text, mini(from, to), maxi(from, to))


static func substr(rt, text: String, args: Array) -> Variant:
	var size := length(text)
	var from := bound(rt, arg(args, 0), size, 0)
	return part(text, from, mini(from + rt.to_whole(arg(args, 1), size), size))


static func split(rt, text: String, args: Array) -> Variant:
	var limit: int = rt.to_whole(arg(args, 1), -1)
	limit = limit if limit >= 0 and limit <= rt.MAX_ITEMS else rt.MAX_ITEMS + 1
	var out := []
	if arg(args, 0) is V.JsRegExp:
		out = rt.Builtins.Regex.split(rt, args[0], text, limit)
	elif arg(args, 0) == null:
		out = [text]
	else:
		var by: String = rt.to_text(args[0])
		if by.is_empty():
			var units := split_halves(rt, text)
			halves = halves or units != text
			rt.charge(mini(units.length(), limit))
			for i in mini(units.length(), limit):
				out.append(units[i])
		elif rt.charge(text.length()):
			var forms := _forms(rt, text, by)
			var parts: PackedStringArray = forms[0].split(forms[1])
			for i in mini(parts.size(), limit):
				out.append(parts[i])
			if forms[0] != text:
				out = out.map(func(piece): return mend(rt, piece))
	if limit < out.size():
		out.resize(limit)
	return rt.new_array(out) if rt.fits_items(out.size()) else null


static func startsWith(rt, text: String, args: Array) -> Variant:
	var forms := _forms(rt, part(text, clampi(rt.to_whole(arg(args, 1)), 0, length(text)), length(text)), _wanted(rt, args))
	return forms[0].begins_with(forms[1])


static func toLowerCase(rt, text: String, _args: Array) -> Variant:
	rt.charge(text.length() >> 2)
	return (_last_sigma.sub(text, "ς", true) if text.contains("Σ") else text).replace("İ", "i\u0307").to_lower()


static func toUpperCase(rt, text: String, _args: Array) -> Variant:
	rt.charge(text.length() >> 2)
	return text.to_upper().replace("ß", "SS")


static func toString(_rt, text: String, _args: Array) -> Variant:
	return text


static func valueOf(_rt, text: String, _args: Array) -> Variant:
	return text


static func trim(rt, text: String, args: Array) -> Variant:
	return trimEnd(rt, trimStart(rt, text, args), args)


static func trimStart(rt, text: String, _args: Array) -> Variant:
	var out := text.lstrip(BLANK)
	rt.charge(text.length() - out.length())
	return out


static func trimEnd(rt, text: String, _args: Array) -> Variant:
	var out := text.rstrip(BLANK)
	rt.charge(text.length() - out.length())
	return out


# ---------------------------------------------------------------- regulární výrazy a zvyklosti jazyků

## Výraz z argumentu; text se na něj převede.
static func _expression(rt, args: Array, flags := "") -> V.JsRegExp:
	if arg(args, 0) is V.JsRegExp:
		return args[0]
	return rt.Builtins.Regex.build(rt, [arg(args, 0), flags], rt.Builtins.REGEXP)


## match a search berou z textu výraz, takže "." najde libovolný znak.
static func match_expression(rt, text: String, args: Array) -> Variant:
	var wanted := _expression(rt, args)
	return rt.Builtins.Regex.match_text(rt, wanted, text) if wanted != null else null


static func matchAll(rt, text: String, args: Array) -> Variant:
	var wanted := _expression(rt, args, "g")
	return rt.Builtins.Regex.match_all(rt, wanted, text) if wanted != null else null


static func search(rt, text: String, args: Array) -> Variant:
	var wanted := _expression(rt, args)
	return rt.Builtins.Regex.find_first(rt, wanted, text) if wanted != null else null


static func localeCompare(rt, text: String, args: Array) -> Variant:
	var other: String = rt.to_text(arg(args, 0))
	var language := Locale.choose(rt, arg(args, 1))
	return Locale.compare(rt, text, other, language, arg(args, 2)) if not rt._failed else null


static func normalize(rt, text: String, args: Array) -> Variant:
	var form: String = "NFC" if arg(args, 0) == null else rt.to_text(args[0])
	if not form in ["NFC", "NFD", "NFKC", "NFKD"]:
		rt.throw_js("RangeError", "The normalization form should be one of NFC, NFD, NFKC, NFKD.", "normalize zná jen NFC, NFD, NFKC a NFKD.", "normalize knows only NFC, NFD, NFKC and NFKD.")
		return null
	rt.charge(text.length() * 4)
	return Locale.normalize(text, form)


static func toLocaleLowerCase(rt, text: String, args: Array) -> Variant:
	return toLowerCase(rt, text, args)


static func toLocaleUpperCase(rt, text: String, args: Array) -> Variant:
	return toUpperCase(rt, text, args)


static func isWellFormed(rt, text: String, _args: Array) -> Variant:
	rt.charge(text.length() >> 2)
	return not halves or _lone.search(text) == null


static func toWellFormed(rt, text: String, _args: Array) -> Variant:
	rt.charge(text.length() >> 2)
	return _lone.sub(text, "\ufffd", true) if halves else text
