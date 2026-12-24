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
		rt.fail("NumberFormatException", "Cannot parse null string: null", "Text je null, číslo z něj přečíst nejde.", "The text is null, no number can be read from it.")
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
	return 4.94065645841246544e-324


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

static func jnum_parseBase(rt, _o, a: Array) -> Variant:
	return _parsed(rt, a[0], "int", a[1])


static func jnum_toBase(_rt, _o, a: Array) -> Variant:
	return ("-" if a[0] < 0 else "") + Format.based(absi(a[0]), a[1])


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
	return a[0] is Boxed and a[0].t.name == "long" and a[0].v == (o.v if o is Boxed else o)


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
	return Decimal.number(v, "", to, rt.java)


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


# ---------------------------------------------------------------- BigInteger a BigDecimal

static func _math_error(rt, message: String, cs: String, en: String) -> Variant:
	rt.fail("ArithmeticException", message, cs, en)
	return null


static func big_new(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	var s: String = a[0]
	if not _digits(s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+")):
		if s == "":
			rt.fail("NumberFormatException", "Zero length BigInteger", "Prázdný text není číslo.", "An empty text is not a number.")
		else:
			bad_number(rt, s)
		return null
	return Decimal.parse(s, 1)


static func _constant(rt, n: int) -> Big:
	return Decimal.of_int(n, 1 if rt._want.info.name == "BigInteger" else 2)


static func big_valueOf(rt, _o, a: Array) -> Variant:
	return _constant(rt, a[0])


static func big_zERO(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 0)


static func big_oNE(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 1)


static func big_tWO(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 2)


static func big_tEN(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 10)


static func _calculated(rt, op: String, x: Variant, y: Variant) -> Variant:
	if y == null:
		rt.null_error()
		return null
	if not rt.spend((x.m.size() * y.m.size()) >> 6):
		return null
	var out: Big = Decimal.calculate(op, x, y)
	if out == null:
		rt.abort("Číslo je příliš dlouhé.", "The number is too long.")
	return out


static func big_add(rt, o, a: Array) -> Variant:
	return _calculated(rt, "+", o, a[0])


static func big_subtract(rt, o, a: Array) -> Variant:
	return _calculated(rt, "-", o, a[0])


static func big_multiply(rt, o, a: Array) -> Variant:
	return _calculated(rt, "*", o, a[0])


static func big_divide(rt, o, a: Array) -> Variant:
	if a[0] != null and a[0].m.is_empty():
		return _math_error(rt, "BigInteger divide by zero", "Dělení nulou.", "Division by zero.")
	return _calculated(rt, "/", o, a[0])


static func big_remainder(rt, o, a: Array) -> Variant:
	if a[0] != null and a[0].m.is_empty():
		return _math_error(rt, "BigInteger divide by zero", "Dělení nulou.", "Division by zero.")
	return _calculated(rt, "%", o, a[0])


static func big_mod(rt, o, a: Array) -> Variant:
	if a[0] != null and (a[0].neg or a[0].m.is_empty()):
		return _math_error(rt, "BigInteger: modulus not positive", "Dělitel musí být kladný.", "The divisor must be positive.")
	var out: Variant = _calculated(rt, "%", o, a[0])
	return _calculated(rt, "+", out, a[0]) if out != null and out.neg else out


static func big_pow(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		return _math_error(rt, "Negative exponent", "Záporný exponent.", "A negative exponent.")
	var out: Big = Decimal.of_int(1, 1)
	var base: Variant = o
	var n: int = a[0]
	while n > 0 and out != null and base != null:
		if n & 1:
			out = _calculated(rt, "*", out, base)
		n >>= 1
		if n > 0:
			base = _calculated(rt, "*", base, base)
	return out


static func big_negate(_rt, o, _a: Array) -> Variant:
	return Decimal.negated(o)


static func big_abs(_rt, o, _a: Array) -> Variant:
	return Decimal.negated(o) if o.neg else o


static func big_signum(_rt, o, _a: Array) -> Variant:
	return 0 if o.m.is_empty() else (-1 if o.neg else 1)


static func big_max(_rt, o, a: Array) -> Variant:
	return o if Decimal.compare_big(o, a[0]) >= 0 else a[0]


static func big_min(_rt, o, a: Array) -> Variant:
	return o if Decimal.compare_big(o, a[0]) <= 0 else a[0]


static func big_gcd(rt, o, a: Array) -> Variant:
	var x: Variant = big_abs(rt, o, [])
	var y: Variant = big_abs(rt, a[0], [])
	while y != null and not y.m.is_empty() and rt.spend():
		var rest: Variant = _calculated(rt, "%", x, y)
		x = y
		y = rest
	return x


static func _exactly(rt, o: Big, kind: String) -> Variant:
	var v: Variant = Decimal.to_whole(o)
	if v == null or not Decimal.in_range(v, kind):
		return _math_error(rt, "BigInteger out of %s range" % kind, "Číslo se do typu %s nevejde." % kind, "The number does not fit in %s." % kind)
	return v


static func big_longValue(rt, o, _a: Array) -> Variant:
	return _exactly(rt, o, "long")


static func big_intValue(rt, o, _a: Array) -> Variant:
	return _exactly(rt, o, "int")


static func big_isProbablePrime(rt, o, _a: Array) -> Variant:
	var n: Variant = Decimal.to_whole(o)
	if n == null:
		rt.abort("Tak velké číslo hra na prvočíslo nezkouší.", "The game does not test such a big number for being prime.")
		return null
	n = absi(n)
	var d := 2
	while d * d <= n:
		if n % d == 0 or not rt.spend():
			return false
		d += 1
	return n > 1


static func big_newDecimal(rt, _o, a: Array) -> Variant:
	if a[0] is int:
		return Decimal.of_int(a[0], 2)
	if a[0] == null:
		rt.null_error()
		return null
	var out: Big = Decimal.parse(a[0], 2)
	if out == null:
		rt.fail("NumberFormatException", "Character array is missing \"exponent\" mark 'e' or 'E'." if a[0] != "" else "Index 0 out of bounds for length 0", "„%s“ není číslo." % a[0].left(60), "\"%s\" is not a number." % a[0].left(60))
	return out


static func big_ofDouble(rt, _o, a: Array) -> Variant:
	if not is_finite(a[0]):
		rt.fail("NumberFormatException", "Character %s is neither a decimal digit number, decimal point, nor \"e\" notation exponential mark." % ("N" if is_nan(a[0]) else "I"), "Tohle číslo do BigDecimal převést nejde.", "This number cannot be converted to BigDecimal.")
		return null
	return Decimal.parse(Format.java_text(a[0]), 2)


static func big_ofLong(_rt, _o, a: Array) -> Variant:
	return Decimal.of_int(a[0], 2)


## Pořadí konstant RoundingMode -> způsob zaokrouhlení v typed_decimal.gd.
const MODES := [5, 2, 4, 3, 1, 6, 0]


static func _to_scale(rt, v: Big, scale: int, mode: int) -> Variant:
	if mode == 7:
		var out: Big = Decimal.rounded(v, scale, 2)
		if Decimal.compare_big(out, v) != 0:
			return _math_error(rt, "Rounding necessary", "Bez zaokrouhlení to nejde, řekni jak: RoundingMode.HALF_UP.", "Rounding is needed, say how: RoundingMode.HALF_UP.")
		return out
	return Decimal.rounded(v, scale, MODES[mode])


static func big_setScale(rt, o, a: Array) -> Variant:
	return _to_scale(rt, o, a[0], a[1].v if a.size() > 1 else 7)


static func big_divideBy(rt, o, a: Array) -> Variant:
	var scale: int = a[1] if a.size() > 2 else o.scale
	if a[0].m.is_empty():
		return _math_error(rt, "/ by zero" if not o.m.is_empty() else "Division undefined", "Dělení nulou.", "Division by zero.")
	var shift: int = scale + 1 + a[0].scale - o.scale
	var top: PackedInt64Array = Decimal._times(o.m, Decimal._power10(maxi(shift, 0)))
	var bottom: PackedInt64Array = Decimal._times(a[0].m, Decimal._power10(maxi(-shift, 0)))
	var parts: Array = Decimal._divide(top, bottom)
	# Jedna číslice navíc rozhodne o zaokrouhlení, další nenulová za ní říká, že zbytek není nula.
	var m: PackedInt64Array = Decimal._times(parts[0], Decimal._small(10))
	if not parts[1].is_empty():
		m = Decimal._plus(m, Decimal._small(1))
	return _to_scale(rt, Decimal.big(m, scale + 2, o.neg != a[0].neg, 2), scale, a[-1].v)


static func big_divideExact(rt, o, a: Array) -> Variant:
	if a[0].m.is_empty():
		return _math_error(rt, "Division by zero" if not o.m.is_empty() else "Division undefined", "Dělení nulou.", "Division by zero.")
	var least: int = o.scale - a[0].scale
	var out: Big = Decimal.calculate("/", o, a[0])
	if out == null:
		return _math_error(rt, "Non-terminating decimal expansion; no exact representable decimal result.", "Podíl má nekonečně mnoho číslic, řekni, jak zaokrouhlit.", "The quotient has endless digits, say how to round.")
	return Decimal.stripped(out, maxi(least, 0))


static func big_equalsScale(_rt, o, a: Array) -> Variant:
	return a[0] is Big and a[0].kind == o.kind and a[0].scale == o.scale and Decimal.compare_big(o, a[0]) == 0


static func big_scale(_rt, o, _a: Array) -> Variant:
	return o.scale
