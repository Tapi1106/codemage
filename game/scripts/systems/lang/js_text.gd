extends RefCounted
## Metody textů. JavaScript počítá znaky po 16 bitech, takže obrázek 😀 má délku 2; Godot ho bere jako jeden znak.
## Texty jen z běžných znaků (skoro všechny) proto jdou rychlou cestou a ostatní přes pole kódů.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Locale := preload("res://scripts/systems/lang/js_locale.gd")
const BLANK := " \t\n\r\u000b\u000c ﻿"

const METHODS := {"at": 1, "charAt": 1, "charCodeAt": 1, "codePointAt": 1, "concat": 1, "endsWith": 1, "includes": 1, "indexOf": 1,
	"lastIndexOf": 1, "padEnd": 2, "padStart": 2, "repeat": 1, "replace": 2, "replaceAll": 2, "slice": 2, "split": 2, "startsWith": 1, "substr": 2,
	"substring": 2, "toLowerCase": 0, "toString": 0, "toUpperCase": 0, "trim": 0, "trimEnd": 0, "trimStart": 0, "valueOf": 0,
	"localeCompare": 1, "match": 1, "matchAll": 1, "normalize": 0, "search": 1, "toLocaleLowerCase": 0, "toLocaleUpperCase": 0,
	"isWellFormed": 0, "toWellFormed": 0}
const UNSUPPORTED := ["anchor", "big", "bold", "link", "small", "strike", "sub", "sup"]


static func length(text: String) -> int:
	return text.to_utf16_buffer().size() / 2


## Úsek podle 16bitových pozic. Půlka rozděleného znaku se ukáže jako �, stejně jako při výpisu v Node.
static func part(text: String, from: int, to: int) -> String:
	var size := text.length()
	from = maxi(from, 0)
	if to <= from:
		return ""
	var units := text.to_utf16_buffer()
	if units.size() == size * 2:
		return text.substr(from, to - from)
	var out := ""
	to = mini(to, units.size() / 2)
	var i := from
	while i < to:
		var code := units.decode_u16(i * 2)
		if code >= 0xD800 and code < 0xDC00 and i + 1 < to:
			code = 0x10000 + ((code - 0xD800) << 10) + units.decode_u16(i * 2 + 2) - 0xDC00
			i += 1
		elif code >= 0xD800 and code < 0xE000:
			code = 0xFFFD
		out += String.chr(code)
		i += 1
	return out


## Text z 16bitových kódů nebo čísel znaků; dvojice půlek spojí do jednoho znaku.
static func from_codes(codes: Array) -> String:
	var out := ""
	var i := 0
	while i < codes.size():
		var code: int = codes[i]
		var next: int = codes[i + 1] if i + 1 < codes.size() else 0
		if code >= 0xD800 and code < 0xDC00 and next >= 0xDC00 and next < 0xE000:
			code = 0x10000 + ((code - 0xD800) << 10) + next - 0xDC00
			i += 1
		# Znak 0 a samotnou půlku Godot v textu neudrží.
		out += String.chr(code if code > 0 and (code < 0xD800 or code >= 0xE000) else 0xFFFD)
		i += 1
	return out


static func char_at(text: String, at: int) -> Variant:
	return part(text, at, at + 1) if at >= 0 and at < length(text) else null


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
	return float(units.decode_u16(position * 2)) if position >= 0 and position * 2 < units.size() else NAN


static func codePointAt(rt, text: String, args: Array) -> Variant:
	var position: int = rt.to_whole(arg(args, 0))
	var units := text.to_utf16_buffer()
	if position < 0 or position * 2 >= units.size():
		return null
	var unit := units.decode_u16(position * 2)
	var next := units.decode_u16(position * 2 + 2) if position * 2 + 2 < units.size() else 0
	if unit & 0xFC00 == 0xD800 and next & 0xFC00 == 0xDC00:
		unit = 0x10000 + ((unit & 0x3FF) << 10) + (next & 0x3FF)
	return float(unit)


static func concat(rt, text: String, args: Array) -> Variant:
	for value in args:
		text += rt.to_text(value)
		if rt._failed or not rt.fits_text(text):
			return null
	return text


static func endsWith(rt, text: String, args: Array) -> Variant:
	return part(text, 0, bound(rt, arg(args, 1), length(text), length(text))).ends_with(_wanted(rt, args))


static func includes(rt, text: String, args: Array) -> Variant:
	return indexOf(rt, text, args) >= 0.0


static func indexOf(rt, text: String, args: Array) -> Variant:
	rt.charge(text.length())
	var from := from_units(text, clampi(rt.to_whole(arg(args, 1)), 0, length(text)))
	var wanted := _wanted(rt, args)
	return float(to_units(text, text.find(wanted, from) if not wanted.is_empty() else from))


static func lastIndexOf(rt, text: String, args: Array) -> Variant:
	rt.charge(text.length())
	var wanted := _wanted(rt, args)
	var from := from_units(text, clampi(rt.to_whole(arg(args, 1), length(text)), 0, length(text)))
	return float(to_units(text, text.left(from + wanted.length()).rfind(wanted) if not wanted.is_empty() else from))


static func padEnd(rt, text: String, args: Array) -> Variant:
	return text + _padding(rt, text, args)


static func padStart(rt, text: String, args: Array) -> Variant:
	return _padding(rt, text, args) + text


static func _padding(rt, text: String, args: Array) -> String:
	var missing: int = rt.to_whole(arg(args, 0)) - length(text)
	var filler: String = " " if arg(args, 1) == null else rt.to_text(args[1])
	if missing <= 0 or filler.is_empty() or rt._failed:
		return ""
	if missing > rt.MAX_TEXT:
		rt.fits_text(" ".repeat(rt.MAX_TEXT + 1))
		return ""
	return part(filler.repeat(missing / length(filler) + 1), 0, missing)


static func repeat(rt, text: String, args: Array) -> Variant:
	var count: float = rt.to_number(arg(args, 0))
	if count <= -1.0 or is_inf(count):
		rt.throw_js("RangeError", "Invalid count value: " + rt.to_text(arg(args, 0)), "Text nejde zopakovat %skrát." % rt.to_text(arg(args, 0)), "A text cannot be repeated %s times." % rt.to_text(arg(args, 0)))
		return null
	if is_nan(count) or text.is_empty():
		return ""
	if count * text.length() > rt.MAX_TEXT:
		rt.fits_text(" ".repeat(rt.MAX_TEXT + 1))
		return null
	return text.repeat(int(count))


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
	var wanted := _wanted(rt, args)
	var by: Variant = arg(args, 1)
	var pattern: String = "" if by is V.JsFunction else rt.to_text(by)
	rt.charge(text.length())
	if all and not by is V.JsFunction and not pattern.contains("$") and not wanted.is_empty() and not rt._failed:
		var quick := text.replace(wanted, pattern) if text.length() * (pattern.length() + 1) < 4000000 else " ".repeat(rt.MAX_TEXT + 1)
		return quick if rt.fits_text(quick) else null
	var out := ""
	var done := 0
	var found := text.find(wanted) if not wanted.is_empty() else 0
	while found >= 0 and not rt._failed:
		var piece := pattern
		if by is V.JsFunction:
			piece = rt.to_text(rt.call_function(by, null, [wanted, float(to_units(text, found)), text]))
		elif pattern.contains("$"):
			piece = _expand(pattern, wanted, text.left(found), text.substr(found + wanted.length()))
		out += text.substr(done, found - done) + piece
		done = found + wanted.length()
		if not all or not rt.tick() or not rt.fits_text(out):
			break
		if wanted.is_empty():
			found = found + 1 if found < text.length() else -1
		else:
			found = text.find(wanted, done)
	return out + text.substr(done) if not rt._failed else null


## $& je nalezený text, $` část před ním, $' část za ním a $$ samotný dolar.
static func _expand(pattern: String, found: String, before: String, after: String) -> String:
	var out := ""
	var i := 0
	while i < pattern.length():
		var pair := pattern.substr(i, 2)
		var values := {"$$": "$", "$&": found, "$`": before, "$'": after}
		out += values.get(pair, pattern[i])
		i += 2 if values.has(pair) else 1
	return out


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
	var limit: int = rt.to_whole(arg(args, 1), rt.MAX_ITEMS + 1)
	var out := []
	if arg(args, 0) == null:
		out = [text]
	elif args[0] is V.JsRegExp:
		out = rt.Builtins.Regex.split(rt, args[0], text, limit)
	else:
		var by := _wanted(rt, args)
		if by.is_empty():
			var size := length(text)
			for i in mini(size, rt.MAX_ITEMS + 1):
				out.append(text[i] if size == text.length() else part(text, i, i + 1))
		else:
			out = Array(text.split(by))
	rt.charge(out.size() + text.length())
	if limit >= 0:
		out = out.slice(0, limit)
	return rt.new_array(out) if rt.fits_items(out.size()) else null


static func startsWith(rt, text: String, args: Array) -> Variant:
	return part(text, clampi(rt.to_whole(arg(args, 1)), 0, length(text)), length(text)).begins_with(_wanted(rt, args))


static func toLowerCase(_rt, text: String, _args: Array) -> Variant:
	return text.to_lower()


static func toUpperCase(_rt, text: String, _args: Array) -> Variant:
	return text.to_upper().replace("ß", "SS")


static func toString(_rt, text: String, _args: Array) -> Variant:
	return text


static func valueOf(_rt, text: String, _args: Array) -> Variant:
	return text


static func trim(_rt, text: String, _args: Array) -> Variant:
	return text.lstrip(BLANK).rstrip(BLANK)


static func trimStart(_rt, text: String, _args: Array) -> Variant:
	return text.lstrip(BLANK)


static func trimEnd(_rt, text: String, _args: Array) -> Variant:
	return text.rstrip(BLANK)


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


static func toLocaleLowerCase(_rt, text: String, _args: Array) -> Variant:
	return text.to_lower()


static func toLocaleUpperCase(rt, text: String, args: Array) -> Variant:
	return toUpperCase(rt, text, args)


static func isWellFormed(_rt, _text: String, _args: Array) -> Variant:
	return true


static func toWellFormed(_rt, text: String, _args: Array) -> Variant:
	return text
