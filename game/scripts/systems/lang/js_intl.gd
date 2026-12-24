extends RefCounted
## Intl: formátovač čísel a dat, porovnávač textů a výběr tvaru podle počtu. Samotná pravidla jsou v js_locale.gd.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Locale := preload("res://scripts/systems/lang/js_locale.gd")
const Dates := preload("res://scripts/systems/lang/js_date.gd")

const TAGS := {"cs": "cs-CZ", "sk": "sk-SK", "en": "en-US", "de": "de-DE"}


static func build(rt, kind: String, args: Array, proto: V.JsObject) -> Variant:
	var language := Locale.choose(rt, args[0] if not args.is_empty() else null)
	if rt._failed:
		return null
	var out: V.JsObject = rt.new_object()
	out.proto = proto
	var data := [language, args[1] if args.size() > 1 else null]
	# Metoda jde předat i samotná, třeba do map nebo sort.
	match kind:
		"NumberFormat":
			out.hide("format", rt.new_native("", _format_number, data, 1))
		"DateTimeFormat":
			out.hide("format", rt.new_native("", _format_date, data, 1))
		"Collator":
			out.hide("compare", rt.new_native("", _compare, data, 2))
		"PluralRules":
			out.hide("select", rt.new_native("select", _select, data, 1))
	out.hide("resolvedOptions", rt.new_native("resolvedOptions", _resolved, data))
	return out


static func _format_number(rt, _this: Variant, args: Array, data: Array) -> Variant:
	var value: Variant = rt.to_numeric(args[0]) if not args.is_empty() else NAN
	return Locale.number(rt, value, data[0], data[1]) if not rt._failed else null


static func _format_date(rt, _this: Variant, args: Array, data: Array) -> Variant:
	var given: Variant = args[0] if not args.is_empty() else null
	var time: float = given.time if given is V.JsDate else (Dates.now(rt) if given == null else rt.to_number(given))
	if is_nan(time):
		rt.throw_js("RangeError", "Invalid time value", "Tohle datum neplatí.", "This date is not valid.")
	return Locale.date(rt, Dates.fields(time), data[0], data[1], "date") if not rt._failed else null


static func _compare(rt, _this: Variant, args: Array, data: Array) -> Variant:
	var a: String = rt.to_text(args[0] if not args.is_empty() else null)
	var b: String = rt.to_text(args[1] if args.size() > 1 else null)
	return Locale.compare(rt, a, b, data[0], data[1]) if not rt._failed else null


## Tvar slova podle počtu: 1 jablko (one), 2 jablka (few), 1,5 jablka (many), 5 jablek (other).
static func _select(rt, _this: Variant, args: Array, data: Array) -> Variant:
	var count: float = absf(rt.to_number(args[0] if not args.is_empty() else null))
	if count == 1.0:
		return "one"
	if data[0] in ["cs", "sk"] and is_finite(count):
		if count != floorf(count):
			return "many"
		return "few" if count >= 2.0 and count <= 4.0 else "other"
	return "other"


static func _resolved(rt, _this: Variant, _args: Array, data: Array) -> Variant:
	var out: V.JsObject = rt.new_object()
	out.props = {"locale": TAGS.get(data[0], data[0]), "timeZone": "UTC"}
	return out
