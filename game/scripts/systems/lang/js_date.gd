extends RefCounted
## Date. Místní čas je vždy UTC, aby kouzlo dopadlo na každém počítači stejně. „Teď“ je pevný okamžik posunutý
## o čas časovačů a provedené kroky, takže měření doby dává smysl a výsledek se přitom dá zopakovat.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Locale := preload("res://scripts/systems/lang/js_locale.gd")

const DAY := 86400000.0
const LIMIT := 8.64e15
const START := 1767225600000.0      ## 1. 1. 2026
const STEPS_PER_MS := 200
const DAY_NAMES := ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
const MONTH_NAMES := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
## Část za get a set -> pořadí v poli z fields().
const PARTS := {"FullYear": 0, "Month": 1, "Date": 2, "Hours": 3, "Minutes": 4, "Seconds": 5, "Milliseconds": 6, "Day": 7}
const WRITERS := ["toString", "toDateString", "toTimeString", "toUTCString", "toISOString", "toJSON", "toLocaleString",
	"toLocaleDateString", "toLocaleTimeString"]

static var _iso := RegEx.create_from_string("^([+-]\\d{6}|\\d{4})(?:-(\\d\\d)(?:-(\\d\\d))?)?(?:T(\\d\\d):(\\d\\d)(?::(\\d\\d)(?:[.,](\\d{1,9}))?)?(Z|[+-]\\d\\d:\\d\\d)?)?$")
static var _loose := RegEx.create_from_string("[A-Za-z]+|\\d+|[:/.+-]")


static func now(rt) -> float:
	return START + rt._now + rt._steps / STEPS_PER_MS


static func _days(year: float, month: float, day: float) -> float:
	year += floorf(month / 12.0)
	month = fposmod(month, 12.0)
	# Rok se počítá od března, přestupný den je tak poslední.
	var y := year - (1.0 if month < 2.0 else 0.0)
	var era := floorf(y / 400.0)
	var in_era := y - era * 400.0
	var in_year := floorf((153.0 * fposmod(month - 2.0, 12.0) + 2.0) / 5.0)
	return era * 146097.0 + in_era * 365.0 + floorf(in_era / 4.0) - floorf(in_era / 100.0) + in_year - 719468.0 + day - 1.0


static func make(parts: Array) -> float:
	var p := []
	for part: float in parts:
		if not is_finite(part) or absf(part) > LIMIT:
			return NAN
		p.append(part - fmod(part, 1.0))
	return clip(_days(p[0], p[1], p[2]) * DAY + p[3] * 3600000.0 + p[4] * 60000.0 + p[5] * 1000.0 + p[6])


static func clip(time: float) -> float:
	return time - fmod(time, 1.0) + 0.0 if absf(time) <= LIMIT else NAN


## [rok, měsíc od 0, den, hodina, minuta, sekunda, ms, den v týdnu]
@warning_ignore_start("integer_division")
static func fields(time: float) -> Array:
	var days := int(floorf(time / DAY))
	var rest := int(time) - days * int(DAY)
	var z := days + 719468
	var era := floori(z / 146097.0)
	var in_era := z - era * 146097
	var year := (in_era - in_era / 1460 + in_era / 36524 - in_era / 146096) / 365
	var in_year := in_era - (365 * year + year / 4 - year / 100)
	var month := (5 * in_year + 2) / 153
	var day := in_year - (153 * month + 2) / 5 + 1
	month = month + 2 if month < 10 else month - 10
	return [year + era * 400 + (1 if month < 2 else 0), month, day, rest / 3600000, rest / 60000 % 60, rest / 1000 % 60, rest % 1000,
		posmod(days + 4, 7)]
@warning_ignore_restore("integer_division")


# ---------------------------------------------------------------- vytvoření

static func build(rt, args: Array, proto: V.JsObject) -> V.JsDate:
	var time := now(rt)
	if args.size() == 1:
		var given: Variant = args[0]
		if given is V.JsDate:
			time = given.time
		else:
			given = rt.to_primitive(given)
			time = parse(given) if given is String else clip(rt.to_number(given))
	elif args.size() > 1:
		time = make(_numbers(rt, args))
	return V.JsDate.new(proto, time)


## Sedm složek; roky 0 až 99 znamenají 1900 až 1999.
static func _numbers(rt, args: Array) -> Array:
	var out := [0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0]
	for i in mini(args.size(), 7):
		out[i] = rt.to_number(args[i])
	if out[0] >= 0.0 and out[0] <= 99.0:
		out[0] = 1900.0 + floorf(out[0])
	return out


static func parse(text: String) -> float:
	text = text.strip_edges()
	var found := _iso.search(text)
	if found == null:
		return _parse_loose(text)
	var parts := [float(found.get_string(1)), 0.0, 1.0, 0.0, 0.0, 0.0, 0.0]
	for i in range(2, 7):
		if found.get_start(i) >= 0:
			parts[i - 1] = float(found.get_string(i)) - (1.0 if i == 2 else 0.0)
	if found.get_start(7) >= 0:
		parts[6] = float(found.get_string(7).left(3).rpad(3, "0"))
	if parts[1] < 0.0 or parts[1] > 11.0 or parts[2] < 1.0 or parts[2] > 31.0 or parts[4] > 59.0 or parts[5] > 59.0:
		return NAN
	if parts[3] > 24.0 or (parts[3] == 24.0 and parts[4] + parts[5] + parts[6] > 0.0):
		return NAN
	# Neexistující den (30. února) Node v tomhle tvaru přetočí do dalšího měsíce.
	return make(parts) - _zone(found.get_string(8))


static func _zone(text: String) -> float:
	if text.length() < 5:
		return 0.0
	var minutes := int(text.substr(1, 2)) * 60 + int(text.right(2))
	return minutes * 60000.0 * (-1.0 if text[0] == "-" else 1.0)


## Volnější zápisy: March 7, 2024 10:30, 7 Mar 2024, 3/7/2024, 2024/03/07 i výsledek toString().
static func _parse_loose(text: String) -> float:
	var month := -1.0
	var numbers := PackedStringArray()
	var clock := []
	var zone := 0.0
	var half := ""
	var tokens := []
	if text.length() > 200:
		return NAN
	for found in _loose.search_all(text.get_slice("(", 0)):
		tokens.append(found.get_string())
	for i in tokens.size():
		var token: String = tokens[i]
		var before: String = tokens[i - 1] if i > 0 else ""
		if token[0] >= "0" and token[0] <= "9":
			if (i + 1 < tokens.size() and tokens[i + 1] == ":") or (before == ":" and not clock.is_empty()):
				clock.append(float(token))
			elif not clock.is_empty() and before in ["+", "-"]:
				zone = _zone(before + token.pad_zeros(4))
			elif clock.is_empty() or before != ".":
				numbers.append(token)
		elif token.length() >= 2:
			var low := token.to_lower()
			var place := MONTH_NAMES.find(token.left(3).capitalize())
			if low in ["am", "pm"]:
				half = low
			elif place >= 0:
				month = place
			elif DAY_NAMES.find(token.left(3).capitalize()) < 0 and not low in ["gmt", "utc"]:
				return NAN
	var parts := []
	if month >= 0.0 and numbers.size() == 2:
		var year_first := numbers[0].length() == 4
		parts = [float(numbers[0 if year_first else 1]), month, float(numbers[1 if year_first else 0])]
	elif month >= 0.0 and numbers.size() == 1:
		parts = [float(numbers[0]), month, 1.0] if numbers[0].length() == 4 else [2001.0, month, float(numbers[0])]
	elif month < 0.0 and numbers.size() == 3:
		var order := [0, 1, 2] if numbers[0].length() == 4 else [2, 0, 1]
		parts = [float(numbers[order[0]]), float(numbers[order[1]]) - 1.0, float(numbers[order[2]])]
	if parts.is_empty() or parts[1] < 0.0 or parts[1] > 11.0 or parts[2] < 1.0 or parts[2] > 31.0:
		return NAN
	while clock.size() < 3:
		clock.append(0.0)
	if clock.size() > 3 or clock[0] > 24.0 or clock[1] > 59.0 or clock[2] > 59.0:
		return NAN
	if not half.is_empty():
		clock[0] = fmod(clock[0], 12.0) + (12.0 if half == "pm" else 0.0)
	return make(parts + clock + [0.0]) - zone


# ---------------------------------------------------------------- zápis

static func iso(time: float) -> String:
	var f := fields(time)
	var year := str(f[0]).pad_zeros(4)
	if f[0] < 0 or f[0] > 9999:
		year = ("-" if f[0] < 0 else "+") + str(absi(f[0])).pad_zeros(6)
	return "%s-%02d-%02dT%02d:%02d:%02d.%03dZ" % [year, f[1] + 1, f[2], f[3], f[4], f[5], f[6]]


static func text(time: float, what := "toString") -> String:
	if is_nan(time):
		return "Invalid Date"
	var f := fields(time)
	var clock := "%02d:%02d:%02d GMT" % [f[3], f[4], f[5]]
	var year := ("-" if f[0] < 0 else "") + str(absi(f[0])).pad_zeros(6 if f[0] < 0 else 4)
	if what == "toUTCString":
		return "%s, %02d %s %s %s" % [DAY_NAMES[f[7]], f[2], MONTH_NAMES[f[1]], year, clock]
	var day := "%s %s %02d %s" % [DAY_NAMES[f[7]], MONTH_NAMES[f[1]], f[2], year]
	clock += "+0000 (Coordinated Universal Time)"
	match what:
		"toDateString": return day
		"toTimeString": return clock
	return day + " " + clock


# ---------------------------------------------------------------- metody

static func _arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


## getMonth, getUTCHours…
static func get_part(this: V.JsDate, part: String) -> float:
	return NAN if is_nan(this.time) else float(fields(this.time)[PARTS[part]])


## setMonth(měsíc, den)… nastaví i další složky, které dostane.
static func set_part(rt, this: V.JsDate, args: Array, part: String) -> float:
	var from: int = PARTS[part]
	if args.is_empty() or (is_nan(this.time) and from > 0):
		this.time = NAN
		return NAN
	var all := []
	for value: int in fields(this.time if not is_nan(this.time) else 0.0).slice(0, 7):
		all.append(float(value))
	for i in mini(args.size(), (3 if from < 3 else 7) - from):
		all[from + i] = rt.to_number(args[i])
	if not rt._failed:
		this.time = make(all)
	return this.time


static func write(rt, this: V.JsDate, args: Array, what: String) -> Variant:
	match what:
		"toISOString":
			if is_nan(this.time):
				rt.throw_js("RangeError", "Invalid time value", "Tohle datum neplatí, zapsat ho nejde.", "This date is not valid, so it cannot be written.",
					"Zkontroluj text, ze kterého vzniklo. Správně je třeba 2024-03-07.", "Check the text it was made from. 2024-03-07 is right.")
				return null
			return iso(this.time)
		"toJSON":
			return iso(this.time) if not is_nan(this.time) else V.NULL
		"toLocaleString", "toLocaleDateString", "toLocaleTimeString":
			var language := Locale.choose(rt, _arg(args, 0))
			if language.is_empty():
				return null
			if is_nan(this.time):
				return "Invalid Date"
			var kind := "any"
			if what != "toLocaleString":
				kind = "date" if what == "toLocaleDateString" else "time"
			return Locale.date(rt, fields(this.time), language, _arg(args, 1), kind)
	return text(this.time, what)


static func date_getTime(_rt, this: Variant, _args: Array) -> Variant:
	return this.time


static func date_setTime(rt, this: Variant, args: Array) -> Variant:
	this.time = clip(rt.to_number(_arg(args, 0)))
	return this.time


static func date_getTimezoneOffset(_rt, this: Variant, _args: Array) -> Variant:
	return NAN if is_nan(this.time) else 0.0


static func date_now(rt, _this: Variant, _args: Array) -> Variant:
	return now(rt)


static func date_parse(rt, _this: Variant, args: Array) -> Variant:
	return parse(rt.to_text(_arg(args, 0)))


static func date_utc(rt, _this: Variant, args: Array) -> Variant:
	return make(_numbers(rt, args)) if not args.is_empty() else NAN
