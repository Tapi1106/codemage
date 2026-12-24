extends RefCounted
## Zvyklosti jazyků: řazení textů s diakritikou, zápis čísel, měn a dat. Umí češtinu, slovenštinu, angličtinu
## a němčinu, výsledky odpovídají Node 24.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Big := preload("res://scripts/systems/lang/js_bigint.gd")

const NBSP := " "
## Pořadí znaků, které nejsou písmena.
const MARKS := "_-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$0123456789"
## Písmena s diakritikou a jejich základ po dvojicích. Pořadí druhů je zároveň pořadí při řazení.
const ACCENTS := {
	0x301: "áaćcéeíiĺlńnóoŕrśsúuýyźzÁAĆCÉEÍIĹLŃNÓOŔRŚSÚUÝYŹZ",
	0x300: "àaèeìiòoùuÀAÈEÌIÒOÙU",
	0x306: "ăağgŭuĂAĞGŬU",
	0x302: "âaĉcêeĝgĥhîiĵjôoŝsûuŵwŷyÂAĈCÊEĜGĤHÎIĴJÔOŜSÛUŴWŶY",
	0x30C: "čcďděeǧgľlňnřršsťtžzČCĎDĚEǦGĽLŇNŘRŠSŤTŽZ",
	0x30A: "åaůuÅAŮU",
	0x308: "äaëeïiöoüuÿyÄAËEÏIÖOÜUŸY",
	0x30B: "őoűuŐOŰU",
	0x303: "ãañnõoĩiũuÃAÑNÕOĨIŨU",
	0x307: "żzėeġgŻZĖEĠG",
	0x327: "çcşsţtģgķkļlņnÇCŞSŢTĢGĶKĻLŅN",
	0x328: "ąaęeįiųuĄAĘEĮIŲU",
	0x304: "āaēeīiōoūuĀAĒEĪIŌOŪU",
}
const STROKES := "łløođdŁLØOĐD"      ## řadí se jako diakritika, ale rozložit nejdou
## Znaky, které jazyk řadí jako samostatná písmena, a za které písmeno.
const OWN_LETTERS := {
	"cs": {"č": "c", "ch": "h", "ř": "r", "š": "s", "ž": "z"},
	"sk": {"ä": "a", "č": "c", "ch": "h", "ô": "o", "š": "s", "ž": "z"},
}
const NUMBERS := {"cs": [NBSP, ","], "sk": [NBSP, ","], "en": [",", "."], "de": [".", ","]}
const CURRENCIES := {
	"cs": {"CZK": "Kč", "EUR": "€", "USD": "US$", "GBP": "£"},
	"sk": {"EUR": "€", "USD": "USD", "GBP": "GBP", "CZK": "CZK"},
	"en": {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"},
	"de": {"EUR": "€", "USD": "$", "GBP": "£", "JPY": "¥"},
}
const MONTHS := {
	"cs": ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září", "říjen", "listopad", "prosinec"],
	"sk": ["január", "február", "marec", "apríl", "máj", "jún", "júl", "august", "september", "október", "november", "december"],
	"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
	"de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
}
## Tvar po čísle dne: 7. března.
const MONTHS_OF := {
	"cs": ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince"],
	"sk": ["januára", "februára", "marca", "apríla", "mája", "júna", "júla", "augusta", "septembra", "októbra", "novembra", "decembra"],
}
const MONTHS_SHORT := {
	"cs": ["led", "úno", "bře", "dub", "kvě", "čvn", "čvc", "srp", "zář", "říj", "lis", "pro"],
	"sk": ["jan", "feb", "mar", "apr", "máj", "jún", "júl", "aug", "sep", "okt", "nov", "dec"],
	"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
	"de": ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"],
}
const GERMAN_MONTHS := ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]
const DAYS := {
	"cs": ["neděle", "pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota"],
	"sk": ["nedeľa", "pondelok", "utorok", "streda", "štvrtok", "piatok", "sobota"],
	"en": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
	"de": ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"],
}
const DATE_PARTS := ["weekday", "year", "month", "day"]
const TIME_PARTS := ["hour", "minute", "second"]
const PART_STYLES := {"weekday": ["long", "short"], "month": ["numeric", "2-digit", "long", "short"],
	"dateStyle": ["full", "long", "medium", "short"], "timeStyle": ["full", "long", "medium", "short"]}
## Volby, které by se jinak potichu přešly.
const FOREIGN_NUMBER_OPTIONS := ["currencyDisplay", "currencySign", "minimumSignificantDigits", "roundingMode", "roundingIncrement", "trailingZeroDisplay", "unit"]
const FOREIGN_DATE_OPTIONS := ["era", "dayPeriod", "timeZoneName", "hourCycle", "fractionalSecondDigits"]

static var _parts := _read_accents()   ## znak -> [základ, pořadí diakritiky, kód diakritiky]
static var _joined := _read_joined()   ## základ a znaménko -> znak


static func _read_accents() -> Dictionary:
	var out := {}
	var order := 1
	for mark: int in ACCENTS:
		var pairs: String = ACCENTS[mark]
		for i in range(0, pairs.length(), 2):
			out[pairs[i]] = [pairs[i + 1], order, mark]
		order += 1
	for i in range(0, STROKES.length(), 2):
		out[STROKES[i]] = [STROKES[i + 1], order, 0]
	return out


static func _read_joined() -> Dictionary:
	var out := {}
	for mark: int in ACCENTS:
		var pairs: String = ACCENTS[mark]
		for i in range(0, pairs.length(), 2):
			out[pairs[i + 1] + String.chr(mark)] = pairs[i]
	return out


## Zkratka jazyka z argumentu locales (text, pole nebo nic). Po chybě prázdný text.
static func choose(rt, locales: Variant) -> String:
	if locales is V.JsArray:
		locales = locales.items[0] if not locales.items.is_empty() else null
	if locales == null:
		return "cs" if rt._language == "cs" else "en"
	var name: String = rt.to_text(locales)
	if name == "en-GB":
		return name
	var short := name.get_slice("-", 0).to_lower()
	if not NUMBERS.has(short):
		rt.abort("Zvyklosti jazyka %s tady neumím." % name, "The conventions of %s are not supported here." % name,
			"Použij cs-CZ, sk-SK, en-US, en-GB nebo de-DE.", "Use cs-CZ, sk-SK, en-US, en-GB or de-DE.")
		return ""
	return short


static func option(rt, options: Variant, name: String) -> Variant:
	return rt.get_member(options, name) if options is V.JsObject else null


## Volbu, kterou převod nezná, radši ohlásí.
static func _refuse(rt, options: Variant, names: Array) -> bool:
	for name: String in names:
		if option(rt, options, name) != null:
			rt.abort("Volbu %s tady neumím." % name, "The option %s is not supported here." % name)
			return true
	return false


static func _is_option(rt, options: Variant, name: String, wanted: String) -> bool:
	var value: Variant = option(rt, options, name)
	return value is String and value == wanted


# ---------------------------------------------------------------- texty

## normalize("NFD") rozloží písmena na základ a znaménko, NFC je zase složí.
static func normalize(text: String, form: String) -> String:
	var out := PackedStringArray()
	if form.ends_with("D"):
		for c in text:
			out.append(_parts[c][0] + String.chr(_parts[c][2]) if _parts.has(c) and _parts[c][2] > 0 else c)
		return "".join(out)
	var i := 0
	while i < text.length():
		var pair := text.substr(i, 2)
		out.append(_joined.get(pair, text[i]))
		i += 2 if _joined.has(pair) else 1
	return "".join(out)


## Klíče textu pro řazení: písmena, diakritika a velikost. Porovnávají se postupně.
static func _sort_keys(text: String, language: String, numeric: bool) -> Array:
	var letters := []
	var accents := []
	var cases := []
	var own: Dictionary = OWN_LETTERS.get(language, {})
	var i := 0
	while i < text.length():
		var c := text[i]
		var low := c.to_lower()
		var size := 1
		var letter := 0.0
		var accent := 0
		var two := text.substr(i, 2).to_lower()
		if two.length() == 2 and own.has(two):
			size = 2
			letter = 1000.5 + own[two].unicode_at(0)
		elif own.has(low):
			letter = 1000.5 + own[low].unicode_at(0)
		elif numeric and c >= "0" and c <= "9":
			var end := i
			while end < text.length() and text[end] >= "0" and text[end] <= "9":
				end += 1
			size = end - i
			letter = 100.0 + minf(text.substr(i, size).to_float() / 1e12, 800.0)
		elif low == "ß":
			letters.append(1115.0)
			accents.append(0)
			cases.append(0)
			letter = 1115.0
			accent = 90
		else:
			if _parts.has(low):
				accent = _parts[low][1]
				low = _parts[low][0]
			var code := low.unicode_at(0)
			if code == 32 or (code >= 9 and code <= 13) or code == 0xA0:
				letter = 1.0
			elif MARKS.contains(low):
				letter = 2.0 + MARKS.find(low)
			else:
				letter = 1000.0 + code
		letters.append(letter)
		accents.append(accent)
		cases.append(1 if c != c.to_lower() else 0)
		i += size
	return [letters, accents, cases]


static func compare(rt, a: String, b: String, language: String, options: Variant = null) -> float:
	rt.charge((a.length() + b.length()) * 8)
	if a == b:
		return 0.0
	var numeric: bool = rt.truthy(option(rt, options, "numeric"))
	var base := _is_option(rt, options, "sensitivity", "base")
	var skipped := [false, base or _is_option(rt, options, "sensitivity", "case"), base or _is_option(rt, options, "sensitivity", "accent")]
	var upper_first := _is_option(rt, options, "caseFirst", "upper")
	var first := _sort_keys(a, language, numeric)
	var second := _sort_keys(b, language, numeric)
	for level in 3:
		if skipped[level]:
			continue
		var x: Array = first[level]
		var y: Array = second[level]
		for i in mini(x.size(), y.size()):
			if x[i] != y[i]:
				return -1.0 if (x[i] < y[i]) != (level == 2 and upper_first) else 1.0
		if x.size() != y.size():
			return -1.0 if x.size() < y.size() else 1.0
	return 0.0


# ---------------------------------------------------------------- čísla

static func _places(rt, options: Variant, name: String, default_value: int) -> int:
	var given: Variant = option(rt, options, name)
	if given == null:
		return default_value
	var count: float = rt.to_number(given)
	if not (count >= 0.0 and count <= 100.0):
		rt.throw_js("RangeError", "%s value is out of range." % name, "%s musí být od 0 do 100." % name, "%s must be from 0 to 100." % name)
		return default_value
	return int(count)


static func number(rt, value: Variant, language: String, options: Variant = null) -> String:
	rt.charge(48)
	var short := language.get_slice("-", 0)
	var style := "decimal"
	var given: Variant = option(rt, options, "style")
	if given != null:
		style = rt.to_text(given)
	var notation: Variant = option(rt, options, "notation")
	if not style in ["decimal", "percent", "currency"] or (notation != null and not _is_option(rt, options, "notation", "standard")):
		rt.abort("Tenhle zápis čísla tady neumím.", "This number format is not supported here.",
			"Umím style decimal, percent a currency.", "The styles decimal, percent and currency are supported.")
		return ""
	if _refuse(rt, options, FOREIGN_NUMBER_OPTIONS):
		return ""
	var currency := ""
	given = option(rt, options, "currency")
	if style == "currency" or given != null:
		if given == null:
			rt.throw_js("TypeError", "Currency code is required with currency style.", "Ke stylu currency patří měna.",
				"The style currency needs a currency.", "Doplň currency: \"CZK\".", "Add currency: \"USD\".")
			return ""
		currency = rt.to_text(given).to_upper()
		if currency.length() != 3 or not currency.is_valid_ascii_identifier() or currency.contains("_"):
			rt.throw_js("RangeError", "Invalid currency code : " + rt.to_text(given), "Měna se píše třemi písmeny, třeba CZK.", "A currency has three letters, for example USD.")
			return ""
	var normal := [0, 3]
	if style == "percent" or (style == "currency" and currency == "JPY"):
		normal = [0, 0]
	elif style == "currency":
		normal = [2, 2]
	var least := _places(rt, options, "minimumFractionDigits", -1)
	var most := _places(rt, options, "maximumFractionDigits", -1)
	if most >= 0 and least > most:
		rt.throw_js("RangeError", "maximumFractionDigits value is out of range.", "maximumFractionDigits je menší než minimumFractionDigits.",
			"maximumFractionDigits is smaller than minimumFractionDigits.")
	if least < 0:
		least = normal[0] if most < 0 else mini(normal[0], most)
	if most < 0:
		most = maxi(normal[1], least)
	var significant := _places(rt, options, "maximumSignificantDigits", 0)
	var least_whole := maxi(_places(rt, options, "minimumIntegerDigits", 1), 1)
	if rt._failed:
		return ""
	var decimal := ["", 0]          # číslice a pozice desetinné tečky
	var minus := false
	var endless := false
	if value is PackedInt32Array:
		minus = value[0] < 0
		decimal[0] = Big.to_text(value).trim_prefix("-")
		decimal[1] = decimal[0].length()
	else:
		if is_nan(value):
			return "NaN"
		minus = value < 0.0 or (value == 0.0 and 1.0 / value < 0.0)
		endless = is_inf(value)
		if not endless and value != 0.0:
			rt.charge(Num.effort(value) << 5)
			decimal = Num.shortest(absf(value))
	var out := "∞"
	if not endless:
		if style == "percent":
			decimal[1] += 2
		var digits: String = decimal[0]
		var point: int = decimal[1]
		var keep := significant if significant > 0 else point + most
		if keep < digits.length():
			var rounded := Num.round_digits(decimal, keep) if keep >= 0 else ["", 0]
			digits = rounded[0]
			point = rounded[1]
		if digits.lstrip("0").is_empty():
			digits = ""
			point = 0
		var whole := digits.left(maxi(point, 0)).rpad(maxi(point, 0), "0").lpad(least_whole, "0")
		var fraction := ("0".repeat(maxi(-point, 0)) + digits.substr(maxi(point, 0))).rstrip("0").rpad(least, "0")
		var grouping: Variant = option(rt, options, "useGrouping")
		if grouping == null or rt.truthy(grouping):
			var groups := PackedStringArray([whole.left((whole.length() + 2) % 3 + 1)])
			rt.charge(whole.length())
			for i in range(groups[0].length(), whole.length(), 3):
				groups.append(whole.substr(i, 3))
			whole = NUMBERS[short][0].join(groups)
		out = whole + (NUMBERS[short][1] + fraction if not fraction.is_empty() else "")
	if style == "percent":
		out += "%" if short == "en" else NBSP + "%"
	var signs: Variant = option(rt, options, "signDisplay")
	if signs != null and not (signs is String and signs in ["auto", "always", "never"]):
		rt.abort("U signDisplay umím jen auto, always a never.", "Only auto, always and never are supported for signDisplay.")
		return ""
	var sign_text := "" if signs == "never" else ("-" if minus else ("+" if signs == "always" else ""))
	if style != "currency":
		return sign_text + out
	var mark: String = CURRENCIES[short].get(currency, currency)
	if language == "en-GB" and currency == "USD":
		mark = "US$"
	if short != "en":
		return sign_text + out + NBSP + mark
	return sign_text + mark + (NBSP if mark == currency else "") + out


# ---------------------------------------------------------------- data

static func _two(value: int) -> String:
	return str(value).pad_zeros(2)


static func _filled(parts: Array) -> Array:
	return parts.filter(func(part: String) -> bool: return not part.is_empty())


## fields je [rok, měsíc od 0, den, hodina, minuta, sekunda, ms, den v týdnu], what je date, time nebo any.
static func date(rt, fields: Array, language: String, options: Variant, what: String) -> String:
	rt.charge(64)
	var zone: Variant = option(rt, options, "timeZone")
	if zone != null and not rt.to_text(zone) in ["UTC", "GMT"]:
		rt.abort("Časové pásmo %s tady neumím, čas je vždy UTC." % rt.to_text(zone), "The time zone %s is not supported here, the time is always UTC." % rt.to_text(zone))
		return ""
	if _refuse(rt, options, FOREIGN_DATE_OPTIONS):
		return ""
	var wanted := {}
	for part: String in DATE_PARTS + TIME_PARTS + ["dateStyle", "timeStyle"]:
		var value: Variant = option(rt, options, part)
		if value != null:
			wanted[part] = rt.to_text(value)
			if wanted[part] == "narrow":
				rt.abort("Zápis narrow tady neumím.", "The style narrow is not supported here.", "Použij short nebo long.", "Use short or long.")
				return ""
			if not wanted[part] in PART_STYLES.get(part, ["numeric", "2-digit"]):
				var method: String = {"date": "toLocaleDateString", "time": "toLocaleTimeString"}.get(what, "toLocaleString")
				rt.throw_js("RangeError", "Value %s out of range for Date.prototype.%s options property %s" % [wanted[part], method, part],
					"%s nemůže být %s." % [part, wanted[part]], "%s cannot be %s." % [part, wanted[part]])
				return ""
	var clock: Variant = option(rt, options, "hour12")
	if wanted.has("dateStyle") or wanted.has("timeStyle"):
		var day := _styled_date(fields, language, wanted.get("dateStyle", ""))
		if not wanted.has("timeStyle"):
			return day
		var parts := {"hour": "numeric", "minute": "2-digit"}
		if wanted.timeStyle != "short":
			parts.second = "2-digit"
		var time := _time(fields, language, parts, clock)
		var in_words: bool = wanted.get("dateStyle", "") in ["long", "full"]
		return time if day.is_empty() else day + (", " if language == "sk" and not in_words else _between(language, in_words)) + time
	var with_date := DATE_PARTS.any(func(part: String) -> bool: return wanted.has(part))
	var with_time := TIME_PARTS.any(func(part: String) -> bool: return wanted.has(part))
	if (what == "date" and not with_date) or (what == "any" and not with_date and not with_time):
		wanted.merge({"year": "numeric", "month": "numeric", "day": "numeric"})
		with_date = true
		if what == "any":
			wanted.merge({"hour": "numeric", "minute": "2-digit", "second": "2-digit"})
			with_time = true
	elif what == "time" and not with_time:
		wanted.merge({"hour": "numeric", "minute": "2-digit", "second": "2-digit"})
		with_time = true
	# Kombinace s mezerou, třeba den a rok bez měsíce, píše každý jazyk po svém.
	if not wanted.has("month") and wanted.has("day") and (wanted.has("weekday") or wanted.has("year")) \
			or not wanted.has("day") and wanted.has("weekday") and (wanted.has("month") or wanted.has("year")):
		rt.abort("Datum složené jen z těchhle částí tady neumím.", "A date made of just these parts is not supported here.", "Přidej i den a měsíc.", "Add the day and the month too.")
		return ""
	if not with_time:
		return _date(fields, language, wanted)
	if not with_date:
		return _time(fields, language, wanted, clock)
	return _date(fields, language, wanted) + _between(language, wanted.get("month", "") == "long") + _time(fields, language, wanted, clock)


## Spojka mezi datem a časem.
static func _between(language: String, in_words: bool) -> String:
	match language:
		"cs": return " v " if in_words else " "
		"sk": return " o " if in_words else " "
		"de": return " um " if in_words else ", "
	return " at " if in_words else ", "


static func _styled_date(fields: Array, language: String, style: String) -> String:
	match style:
		"full":
			return _date(fields, language, {"weekday": "long", "day": "numeric", "month": "long", "year": "numeric"})
		"long":
			return _date(fields, language, {"day": "numeric", "month": "long", "year": "numeric"})
		"medium":
			if language == "de":
				return _date(fields, language, {"day": "2-digit", "month": "2-digit", "year": "numeric"})
			return _date(fields, language, {"day": "numeric", "month": "short", "year": "numeric"})
		"short":
			match language:
				"cs", "de":
					return "%s.%s.%s" % [_two(fields[2]), _two(fields[1] + 1), _two(fields[0] % 100)]
				"en":
					return "%d/%d/%s" % [fields[1] + 1, fields[2], _two(fields[0] % 100)]
			return _date(fields, language, {"day": "numeric", "month": "numeric", "year": "numeric"})
	return ""


static func _date(fields: Array, language: String, wanted: Dictionary) -> String:
	var short := language.get_slice("-", 0)
	var slavic := MONTHS_OF.has(short)
	var has_day := wanted.has("day")
	var month_style: String = wanted.get("month", "")
	var in_words := month_style == "long" or month_style == "short"
	# Čeština a slovenština krátký název vedle čísla dne nepíšou, leda s celým názvem dne a rokem.
	var short_name: bool = has_day and wanted.has("year") and wanted.get("weekday", "") == "long"
	if month_style == "short" and slavic and not short_name and (has_day or short == "sk" and wanted.has("year")):
		in_words = false
	var british := language == "en-GB"
	# Britové doplňují nuly jen tehdy, když si o jinou podobu dne nebo měsíce nikdo neřekl.
	var filled: bool = british and not in_words and (wanted.has("weekday") or month_style == "numeric" and wanted.get("day", "numeric") == "numeric")
	var padded := month_style == "2-digit" or (filled and (has_day or wanted.has("year")))
	var day := ""
	if has_day:
		day = _two(fields[2]) if wanted.day == "2-digit" or filled or (short == "de" and month_style == "2-digit" and not wanted.has("year") and not wanted.has("weekday")) else str(fields[2])
	var year := ""
	if wanted.has("year"):
		year = _two(fields[0] % 100) if wanted.year == "2-digit" else str(fields[0])
	var month := ""
	if in_words:
		var full := month_style == "long" or (slavic and not year.is_empty() and not has_day)
		if full:
			month = MONTHS_OF[short][fields[1]] if slavic and has_day else MONTHS[short][fields[1]]
		elif british and fields[1] == 8:
			month = "Sept"
		elif short == "de" and (has_day or not year.is_empty()):
			month = GERMAN_MONTHS[fields[1]]
		else:
			month = MONTHS_SHORT[short][fields[1]]
	elif not month_style.is_empty():
		month = _two(fields[1] + 1) if padded else str(fields[1] + 1)
	var out := ""
	if short == "en" and in_words:
		if british:
			out = " ".join(_filled([day, month, year]))
		else:
			out = " ".join(_filled([month, day]))
			if not year.is_empty():
				out += (", " if has_day else " ") + year
	elif short == "en":
		out = "/".join(_filled([day, month, year] if british else [month, day, year]))
	elif in_words:
		out = " ".join(_filled([day + "." if has_day else "", month, year]))
	elif has_day or (short == "sk" and year.is_empty() and not month.is_empty()):
		if short == "de" and month.is_empty():
			return day
		var tight := short == "de"
		out = ("." if tight else ". ").join(_filled([day, month])) + "."
		if not year.is_empty():
			out += ("" if tight else " ") + year
	else:
		out = "/".join(_filled([month, year]))
	if not wanted.has("weekday"):
		return out
	var name: String = DAYS[short][fields[7]]
	if wanted.weekday != "long":
		name = name.left(3 if short == "en" else 2)
	if out.is_empty():
		return name
	if short == "de":
		return name + (".," if wanted.weekday != "long" else ",") + " " + out
	return name + (", " if language == "en" or (british and not year.is_empty()) else " ") + out


static func _time(fields: Array, language: String, wanted: Dictionary, clock: Variant) -> String:
	var short := language.get_slice("-", 0)
	var twelve: bool = clock if clock is bool else language == "en"
	var hour: int = fields[3]
	var parts := PackedStringArray()
	if wanted.has("hour"):
		if twelve:
			hour = 12 if hour % 12 == 0 else hour % 12
		var long: bool = wanted.hour == "2-digit" or (not twelve and not MONTHS_OF.has(short))
		parts.append(_two(hour) if long else str(hour))
	if wanted.has("minute"):
		parts.append(_two(fields[4]) if parts.size() > 0 or wanted.has("second") else str(fields[4]))
	if wanted.has("second"):
		parts.append(_two(fields[5]) if parts.size() > 0 else str(fields[5]))
	var out := ":".join(parts)
	if wanted.has("hour") and twelve:
		var morning: bool = fields[3] < 12
		out += " " + (("dop." if morning else "odp.") if short == "cs" else ("AM" if morning else "PM"))
	elif short == "de" and wanted.has("hour") and parts.size() == 1:
		out += " Uhr"
	return out
