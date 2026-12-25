extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: čtení a převody čísel, bool, decimal, BigInteger a BigDecimal.

const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Num = preload("res://scripts/systems/lang/js_number.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Big = Decimal.Big
const SHOWN := {"int": "an Int32", "long": "an Int64", "short": "an Int16", "ushort": "a UInt16", "uint": "a UInt32", "ulong": "a UInt64",
	"byte": "an unsigned byte", "sbyte": "a signed byte"}
const SPACES := " \t\n\r\v\f"
enum {FINE, MISSING, WRONG, OUTSIDE}


# ---------------------------------------------------------------- čtení celých čísel

## Přečte celé číslo a vrátí [jak to dopadlo, číslo].
static func _whole(rt, text: Variant, kind: String, base := 10) -> Array:
	if text == null:
		return [MISSING, 0]
	var s: String = text if rt.java else text.lstrip(SPACES).rstrip(SPACES)
	var neg := s.begins_with("-")
	if neg or s.begins_with("+"):
		s = s.substr(1)
	if s == "":
		return [WRONG, 0]
	var v := 0
	var big := false
	for c in s:
		var d := "0123456789abcdefghijklmnopqrstuvwxyz".find(c.to_lower())
		if d < 0 or d >= base:
			return [WRONG, 0]
		big = big or v > 922337203685477580 or v == 922337203685477580 and d > (8 if neg else 7) and kind != "ulong" or base != 10 and v > 9223372036854775807 / base
		if kind == "ulong" and v == 922337203685477580 * 2 and d > 5:
			return [OUTSIDE, 0]
		if big and (kind != "ulong" or neg or v > 922337203685477580 * 2 or v < 0):
			return [OUTSIDE, 0]
		v = v * base + d
	if neg:
		v = -v
	if kind == "ulong":
		return [OUTSIDE if neg and v != 0 else FINE, v]
	return [FINE if Decimal.in_range(v, kind) else OUTSIDE, v]


static func _parsed(rt, text: Variant, kind: String, base := 10) -> Variant:
	var r := _whole(rt, text, kind, base)
	match r[0]:
		FINE:
			return r[1]
		MISSING:
			_no_text(rt)
		WRONG:
			bad_number(rt, text, base)
		OUTSIDE:
			if not rt.java:
				too_large(rt, SHOWN[kind])
			elif kind in ["short", "sbyte"]:
				rt.fail("NumberFormatException", "Value out of range. Value:\"%s\" Radix:%d" % [text, base], "Číslo %s se do typu nevejde." % text, "The number %s does not fit in the type." % text)
			else:
				bad_number(rt, text, base)
	return null


static func _no_text(rt) -> void:
	if rt.java:
		rt.fail("NumberFormatException", "Cannot parse null string", "Text je null, číslo z něj přečíst nejde.", "The text is null, no number can be read from it.")
	else:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 's')", "Text je null, číslo z něj přečíst nejde.", "The text is null, no number can be read from it.")


static func bad_number(rt, text: String, base := 10) -> void:
	var cs := "„%s“ není číslo." % text.left(60)
	var en := "\"%s\" is not a number." % text.left(60)
	if rt.java:
		rt.fail("NumberFormatException", "For input string: \"%s\"" % text + (" under radix %d" % base if base != 10 else ""), cs, en, "Zachyť NumberFormatException, nebo text nejdřív ořízni metodou trim().", "Catch NumberFormatException or trim() the text first.")
	else:
		rt.fail("FormatException", "The input string '%s' was not in a correct format." % text, cs, en, "Pro nejistý vstup použij TryParse.", "Use TryParse for uncertain input.")


static func too_large(rt, name: String) -> Variant:
	rt.fail("OverflowException", "Value was either too large or too small for %s." % name, "Číslo se do typu nevejde.", "The number does not fit in the type.", "Použij větší typ, například long.", "Use a larger type, for example long.")
	return null


static func _tried(rt, a: Array, kind: String) -> bool:
	var r := _whole(rt, a[0], kind)
	a[1][0] = r[1] if r[0] == FINE else 0
	return r[0] == FINE


static func num_parseInt(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "int")


static func num_parseLong(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "long")


static func num_parseShort(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "short")


static func num_parseUshort(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "ushort")


static func num_parseByte(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "byte")


static func num_parseSbyte(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "sbyte")


static func num_parseUint(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "uint")


static func num_parseUlong(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "ulong")


static func num_tryInt(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "int")


static func num_tryLong(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "long")


static func num_tryShort(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "short")


static func num_tryUshort(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "ushort")


static func num_tryByte(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "byte")


static func num_trySbyte(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "sbyte")


static func num_tryUint(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "uint")


static func num_tryUlong(rt, _o, a: Array) -> Variant:
	return _tried(rt, a, "ulong")


static func num_parseIntNull(rt, o, a: Array) -> Variant:
	return 0 if a[0] == null else num_parseInt(rt, o, a)


static func num_parseLongNull(rt, o, a: Array) -> Variant:
	return 0 if a[0] == null else num_parseLong(rt, o, a)


# ---------------------------------------------------------------- čtení desetinných čísel a bool

## Desetinné číslo, nebo null, když je zapsané špatně.
static func _float(rt, text: String) -> Variant:
	if text.length() > 100 and not rt.spend(text.length() >> 2):
		return null
	var s := text.lstrip(SPACES).rstrip(SPACES)
	var body := s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+")
	if not rt.java:
		if body.to_lower() in ["∞", "infinity"]:
			return -INF if s.begins_with("-") else INF
		if body.to_lower() == "nan":
			return NAN
		var dot := body.find(".")
		var whole := body if dot < 0 else body.left(dot)
		if "," in whole and not whole.begins_with(","):
			body = whole.replace(",", "") + body.substr(whole.length())
	else:
		if body == "Infinity":
			return -INF if s.begins_with("-") else INF
		if body == "NaN":
			return NAN
		if body.length() > 1 and body[-1] in "dDfF":
			body = body.left(-1)
	if not _is_decimal(body):
		return null
	var v := Num.parse(body)
	rt.spend_exponent(v)
	return -v if s.begins_with("-") else v


static func _is_decimal(s: String) -> bool:
	var parts := s.to_lower().split("e")
	if parts.size() > 2 or parts.size() == 2 and not _digits(parts[1].substr(1) if parts[1].left(1) in ["+", "-"] else parts[1]):
		return false
	var sides := parts[0].split(".")
	if sides.size() > 2 or parts[0] == "." or parts[0] == "":
		return false
	return (sides[0] == "" or _digits(sides[0])) and (sides.size() == 1 or sides[1] == "" or _digits(sides[1]))


static func _digits(s: String) -> bool:
	for c in s:
		if c < "0" or c > "9":
			return false
	return s != ""


static func num_parseDouble(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		if rt.java:
			rt.null_error()
		else:
			_no_text(rt)
		return null
	var v: Variant = _float(rt, a[0])
	if v == null:
		if rt.java and a[0].strip_edges() == "":
			rt.fail("NumberFormatException", "empty String", "Prázdný text není číslo.", "An empty text is not a number.")
		else:
			bad_number(rt, a[0])
	return v


static func num_parseFloat(rt, o, a: Array) -> Variant:
	var v: Variant = num_parseDouble(rt, o, a)
	return Vector3(v, 0, 0) if v != null else null


static func num_parseDoubleNull(rt, o, a: Array) -> Variant:
	return 0.0 if a[0] == null else num_parseDouble(rt, o, a)


static func num_tryDouble(rt, _o, a: Array) -> Variant:
	var v: Variant = _float(rt, a[0]) if a[0] != null else null
	a[-1][0] = v if v != null else 0.0
	return v != null


static func num_tryDoubleBy(rt, o, a: Array) -> Variant:
	return num_tryDouble(rt, o, a)


static func num_tryFloat(rt, _o, a: Array) -> Variant:
	var v: Variant = _float(rt, a[0]) if a[0] != null else null
	a[1][0] = Vector3(v if v != null else 0.0, 0, 0)
	return v != null


static func _bool(text: String) -> Variant:
	var s := text.strip_edges().to_lower()
	return s == "true" if s in ["true", "false"] else null


static func num_parseBool(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 'value')", "Text je null.", "The text is null.")
		return null
	var v: Variant = _bool(a[0])
	if v == null:
		rt.fail("FormatException", "String '%s' was not recognized as a valid Boolean." % a[0], "„%s“ není True ani False." % a[0].left(60), "\"%s\" is neither True nor False." % a[0].left(60))
	return v


static func num_parseBoolNull(rt, o, a: Array) -> Variant:
	return false if a[0] == null else num_parseBool(rt, o, a)


static func num_tryBool(_rt, _o, a: Array) -> Variant:
	var v: Variant = _bool(a[0]) if a[0] != null else null
	a[1][0] = v == true
	return v != null


# ---------------------------------------------------------------- konstanty a otázky

static func num_epsilon(_rt, _o, _a: Array) -> Variant:
	return Num.parse("5e-324")


static func num_nan(_rt, _o, _a: Array) -> Variant:
	return NAN


static func num_nanFloat(_rt, _o, _a: Array) -> Variant:
	return Vector3(NAN, 0, 0)


static func num_infinity(_rt, _o, _a: Array) -> Variant:
	return INF


static func num_negativeInfinity(_rt, _o, _a: Array) -> Variant:
	return -INF


static func _real(o: Variant, a: Array) -> float:
	var v: Variant = o if o != null else a[0]
	return float(v.x) if v is Vector3 else float(v)


static func num_isNaN(_rt, o, a: Array) -> Variant:
	return is_nan(_real(o, a))


static func num_isInfinity(_rt, o, a: Array) -> Variant:
	return is_inf(_real(o, a))


static func num_isPositiveInfinity(_rt, o, a: Array) -> Variant:
	return _real(o, a) == INF


static func num_isNegativeInfinity(_rt, o, a: Array) -> Variant:
	return _real(o, a) == -INF


static func num_isFinite(_rt, o, a: Array) -> Variant:
	return is_finite(_real(o, a))


static func num_isEvenInteger(_rt, _o, a: Array) -> Variant:
	return a[0] & 1 == 0


static func num_isOddInteger(_rt, _o, a: Array) -> Variant:
	return a[0] & 1 == 1


static func num_isNegative(_rt, _o, a: Array) -> Variant:
	return a[0] < 0


static func num_isPositive(_rt, _o, a: Array) -> Variant:
	return a[0] >= 0


static func num_isPow2(_rt, _o, a: Array) -> Variant:
	return a[0] > 0 and a[0] & (a[0] - 1) == 0


# ---------------------------------------------------------------- Integer, Long a Boolean v Javě

static func jnum_parseBase(rt, _o, a: Array, kind := "int") -> Variant:
	if a[1] < 2 or a[1] > 36:
		rt.fail("NumberFormatException", "radix %d %s than Character.%s" % [a[1], "less" if a[1] < 2 else "greater", "MIN_RADIX" if a[1] < 2 else "MAX_RADIX"],
			"Číselná soustava musí mít základ 2 až 36.", "The base must be between 2 and 36.")
		return null
	return _parsed(rt, a[0], kind, a[1])


static func jnum_parseBaseLong(rt, _o, a: Array) -> Variant:
	return jnum_parseBase(rt, null, a, "long")


static func jnum_toBase(_rt, _o, a: Array) -> Variant:
	var base: int = a[1] if a[1] >= 2 and a[1] <= 36 else 10
	return ("-" if a[0] < 0 else "") + Format.based(absi(a[0]), base) if base in [2, 8, 16] else Format.based(a[0], base)


static func jnum_toBinaryString(_rt, _o, a: Array) -> Variant:
	return Format.based(a[0] & 4294967295, 2)


static func jnum_toHexString(_rt, _o, a: Array) -> Variant:
	return Format.based(a[0] & 4294967295, 16)


static func jnum_toOctalString(_rt, _o, a: Array) -> Variant:
	return Format.based(a[0] & 4294967295, 8)


static func jnum_toBinaryLong(_rt, _o, a: Array) -> Variant:
	return Format.based(a[0], 2)


static func jnum_toHexLong(_rt, _o, a: Array) -> Variant:
	return Format.based(a[0], 16)


static func jnum_sum(_rt, _o, a: Array) -> Variant:
	return wrap32(a[0] + a[1])


static func jnum_sumLong(_rt, _o, a: Array) -> Variant:
	return a[0] + a[1]


static func jnum_sumDouble(_rt, _o, a: Array) -> Variant:
	return a[0] + a[1]


static func jnum_sumFloat(_rt, _o, a: Array) -> Variant:
	return a[0] + a[1]


static func jnum_bitCount(rt, o, a: Array) -> Variant:
	return jnum_bitCountLong(rt, o, [a[0] & 4294967295])


static func jnum_bitCountLong(_rt, _o, a: Array) -> Variant:
	var out := 0
	for i in 64:
		out += (a[0] >> i) & 1
	return out


static func jnum_reverse(_rt, _o, a: Array) -> Variant:
	var out := 0
	for i in 32:
		out |= ((a[0] >> i) & 1) << (31 - i)
	return wrap32(out)


static func jnum_highestOneBit(_rt, _o, a: Array) -> Variant:
	for i in range(31, -1, -1):
		if (a[0] >> i) & 1:
			return wrap32(1 << i)
	return 0


static func jnum_numberOfTrailingZeros(_rt, _o, a: Array) -> Variant:
	for i in 32:
		if (a[0] >> i) & 1:
			return i
	return 32


static func jnum_numberOfLeadingZeros(_rt, _o, a: Array) -> Variant:
	for i in 32:
		if (a[0] >> (31 - i)) & 1:
			return i
	return 32


static func jnum_hashLong(rt, o, a: Array) -> Variant:
	return rt.long_hash(o if o != null else a[0])


static func jnum_equalsLong(_rt, o, a: Array) -> Variant:
	return a[0] is Boxed and a[0].t.key == "Long" and a[0].v == (o.v if o is Boxed else o)


static func jnum_difference(_rt, o, a: Array) -> Variant:
	return a[0] - a[1] if o == null else o - a[0]


static func jnum_yes(_rt, _o, _a: Array) -> Variant:
	return true


static func jnum_no(_rt, _o, _a: Array) -> Variant:
	return false


static func jnum_parseBoolean(_rt, _o, a: Array) -> Variant:
	return a[0] != null and a[0].to_lower() == "true"


static func jnum_logicalAnd(_rt, _o, a: Array) -> Variant:
	return a[0] and a[1]


static func jnum_logicalOr(_rt, _o, a: Array) -> Variant:
	return a[0] or a[1]


static func jnum_logicalXor(_rt, _o, a: Array) -> Variant:
	return a[0] != a[1]


static func jnum_toUnsignedInt(_rt, _o, a: Array) -> Variant:
	return a[0] & 255


static func _converted(rt, o: Variant, to: String) -> Variant:
	var v: Variant = o.v if o is Boxed else o
	if v is Big and to not in ["double", "float"] and Decimal.to_whole(v) == null:
		v = _low_bits(Decimal.rounded(v, 0, 2) if v.scale > 0 else v)
	return Decimal.number(v, "", to, rt.java)


## Spodních 64 bitů velkého čísla, jak je v Javě vrátí longValue.
static func _low_bits(v: Big) -> int:
	var half := Decimal.of_int(1 << 32, 1)
	var parts := Decimal._divide(v.m, half.m)
	var low: int = Decimal.to_whole(Decimal.big(parts[1], 0, false, 1))
	var high: int = Decimal.to_whole(Decimal.big(Decimal._divide(parts[0], half.m)[1], 0, false, 1))
	var out := high << 32 | low
	return -out if v.neg else out


static func jnum_intValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "int")


static func jnum_longValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "long")


static func jnum_doubleValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "double")


static func jnum_floatValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "float")


static func jnum_shortValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "short")


static func jnum_byteValue(rt, o, _a: Array) -> Variant:
	return _converted(rt, o, "byte_java")


# ---------------------------------------------------------------- decimal

static func dec_zero(_rt, _o, _a: Array) -> Variant:
	return Decimal.of_int(0)


static func dec_one(_rt, _o, _a: Array) -> Variant:
	return Decimal.of_int(1)


static func dec_maxValue(_rt, _o, _a: Array) -> Variant:
	return Decimal.big(PackedInt64Array(Decimal.MAX_DECIMAL), 0, false, 0)


static func dec_minValue(_rt, _o, _a: Array) -> Variant:
	return Decimal.big(PackedInt64Array(Decimal.MAX_DECIMAL), 0, true, 0)


static func _decimal(s: String) -> Array:
	s = s.strip_edges()
	var body := s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+")
	var dot := body.find(".")
	var whole := body if dot < 0 else body.left(dot)
	if "," in whole and not whole.begins_with(","):
		body = whole.replace(",", "") + body.substr(whole.length())
	if not _is_decimal(body) or "e" in body.to_lower():
		return [WRONG, null]
	var v := Decimal.parse(("-" if s.begins_with("-") else "") + body)
	return [FINE if v != null else OUTSIDE, v]


static func dec_parse(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		_no_text(rt)
		return null
	var r := _decimal(a[0])
	if r[0] == WRONG:
		bad_number(rt, a[0])
	elif r[0] == OUTSIDE:
		too_large(rt, "a Decimal")
	return r[1]


static func dec_tryParse(_rt, _o, a: Array) -> Variant:
	var r := _decimal(a[0]) if a[0] != null else [WRONG, null]
	a[1][0] = r[1] if r[0] == FINE else Decimal.of_int(0)
	return r[0] == FINE


# ---------------------------------------------------------------- Convert

static func _rounded(rt, v: float, kind: String) -> Variant:
	var r := half_even(v)
	if is_nan(v) or r < float(Decimal.LIMITS[kind][0]) or r > float(Decimal.LIMITS[kind][1]) or kind == "long" and r >= 9223372036854775807.0:
		return too_large(rt, SHOWN[kind])
	return int(r)


## Zaokrouhlí polovinu k sudému číslu.
static func half_even(x: float) -> float:
	if not is_finite(x) or absf(x) >= 4503599627370496.0:
		return x
	var r := floorf(x)
	var rest := x - r
	if rest > 0.5 or rest == 0.5 and fmod(r, 2.0) != 0.0:
		r += 1.0
	return -0.0 if r == 0.0 and (x < 0.0 or Format.is_negative(x)) else r


static func conv_toInt32(rt, _o, a: Array) -> Variant:
	return _rounded(rt, a[0], "int")


static func conv_toInt64(rt, _o, a: Array) -> Variant:
	return _rounded(rt, a[0], "long")


static func conv_code(_rt, _o, a: Array) -> Variant:
	return a[0].x


static func conv_flag(_rt, _o, a: Array) -> Variant:
	return int(a[0])


static func conv_same(_rt, _o, a: Array) -> Variant:
	return a[0]


static func conv_receiver(_rt, o, _a: Array) -> Variant:
	return o


static func conv_narrow(rt, _o, a: Array) -> Variant:
	return a[0] if Decimal.in_range(a[0], "int") else too_large(rt, "an Int32")


static func conv_decToInt(rt, _o, a: Array) -> Variant:
	var v: Variant = Decimal.to_whole(Decimal.rounded(a[0], 0))
	return v if v != null and Decimal.in_range(v, "int") else too_large(rt, "an Int32")


static func conv_any(rt, o, a: Array) -> Variant:
	var kind: String = rt._want.name if rt._want != null else "int"
	var v: Variant = a[0].v if a[0] is Boxed else a[0]
	if v == null:
		return 0
	if v is String:
		return _parsed(rt, v, kind)
	if v is bool:
		return int(v)
	if v is Vector2i:
		return v.x
	if v is EnumVal:
		return v.v
	if v is Vector3:
		v = float(v.x)
	if v is float:
		return _rounded(rt, v, kind)
	if v is Big:
		return conv_decToInt(rt, o, [v])
	if not v is int:
		_no_conversion(rt, v)
		return null
	return v if Decimal.in_range(v, kind) else too_large(rt, SHOWN[kind])


static func _no_conversion(rt, v: Variant) -> void:
	rt.fail("InvalidCastException", "Unable to cast object of type '%s' to type 'System.IConvertible'." % rt.type_name(rt.type_of_value(v)), "Tohle na číslo převést nejde.", "This cannot be converted to a number.")


static func conv_fromBase(rt, _o, a: Array) -> Variant:
	var kind: String = rt._want.name if rt._want != null else "int"
	if not a[1] in [2, 8, 10, 16]:
		rt.fail("ArgumentException", "Invalid Base.", "Základ soustavy může být jen 2, 8, 10 nebo 16.", "The base can only be 2, 8, 10 or 16.")
		return null
	if a[0] == null:
		return 0
	var s: String = a[0]
	if a[1] == 16 and s.to_lower().begins_with("0x"):
		s = s.substr(2)
	if s == "":
		rt.fail("ArgumentOutOfRangeException", "Index was out of range. Must be non-negative and less than the size of the collection. (Parameter 'startIndex')", "Text je prázdný.", "The text is empty.")
		return null
	var r := _whole(rt, s, "long" if a[1] == 10 else "ulong", a[1])
	if r[0] == WRONG:
		rt.fail("FormatException", "Could not find any recognizable digits." if not "0123456789abcdef".left(a[1]).contains(s[0].to_lower()) else "Additional non-parsable characters are at the end of the string.",
			"„%s“ není číslo v soustavě %d." % [s.left(60), a[1]], "\"%s\" is not a number in base %d." % [s.left(60), a[1]])
		return null
	if kind == "int" and r[0] == FINE:
		if a[1] == 10 and not Decimal.in_range(r[1], "int"):
			return too_large(rt, "an Int32")
		return wrap32(r[1]) if r[1] >= 0 and r[1] <= 4294967295 or a[1] == 10 else too_large(rt, "a UInt32")
	return r[1] if r[0] == FINE else too_large(rt, "a UInt64")


static func conv_toBase(_rt, _o, a: Array) -> Variant:
	return str(a[0]) if a[1] == 10 else Format.based(a[0] & 4294967295, a[1])


static func conv_toBaseLong(_rt, _o, a: Array) -> Variant:
	return str(a[0]) if a[1] == 10 else Format.based(a[0], a[1])


static func conv_float(_rt, _o, a: Array) -> Variant:
	return float(a[0])


static func conv_decToDouble(_rt, _o, a: Array) -> Variant:
	return Decimal.to_float(a[0])


static func conv_anyDouble(rt, o, a: Array) -> Variant:
	var v: Variant = a[0].v if a[0] is Boxed else a[0]
	if v == null:
		return 0.0
	if v is String:
		return num_parseDouble(rt, o, [v])
	if v is bool:
		return float(int(v))
	if v is int or v is float or v is Vector3 or v is Big:
		return Decimal.number(v, "", "double", false)
	_no_conversion(rt, v)
	return null


static func conv_decimal(rt, _o, a: Array) -> Variant:
	return rt.cast_number(a[0], "", "decimal", false)


static func conv_text(rt, _o, a: Array) -> Variant:
	return rt.text(a[0])


static func conv_toChar(rt, _o, a: Array) -> Variant:
	if a[0] < 0 or a[0] > 65535:
		return too_large(rt, "a character")
	return Vector2i(a[0], 1)


static func conv_truth(_rt, _o, a: Array) -> Variant:
	return a[0] != 0


static func conv_byte(rt, _o, a: Array) -> Variant:
	return a[0] if a[0] >= 0 and a[0] <= 255 else too_large(rt, SHOWN.byte)
