extends RefCounted
## Formát se kontroluje a rozebírá jen při překladu.

static func parse(fmt: String, scanning: bool) -> Array:
	var pattern := RegEx.new()
	if scanning:
		pattern.compile(r"^%()([0-9]*)()(ll|l|z)?([diuxocfs%])")
	else:
		pattern.compile(r"^%([-+ 0]*)([0-9]*)(\.[0-9]+)?(ll|l|z)?([diuxXocfegs%])")
	var parts := []
	var i := 0
	while i < fmt.length():
		if fmt[i] != "%":
			var end := fmt.find("%",i)
			if end == -1:
				end = fmt.length()
			parts.append({"text":fmt.substr(i,end-i)})
			i = end
			continue
		var m := pattern.search(fmt.substr(i))
		if not m:
			return []
		i += m.get_end()
		var flags := m.get_string(1)
		var width := m.get_string(2)
		var prec := m.get_string(3)
		var length := m.get_string(4)
		var spec := m.get_string(5)
		if width.length() > 4 or int(width) > 8192 or prec.length() > 3 or int(prec.substr(1)) > 18:
			return []
		if spec == "%":
			parts.append({"text":"%"})
			continue
		var t := "int"
		if spec in ["s","c"]:
			if length != "":
				return []
			if spec == "s" or scanning:
				t = "char"
		elif spec in ["f","e","g"]:
			if not length in ["","l"]:
				return []
			t = "float" if scanning and length == "" else "double"
		else:
			t = {"":"int","l":"long","ll":"ll","z":"long"}[length]
			if spec not in ["d","i"]:
				t = "u" + t
		if scanning or spec == "s":
			t += "*"
		parts.append({"t":t, "spec":spec, "width":int(width), "flags":flags,
			"prec":int(prec.substr(1)) if prec else -1, "raw":m.get_string()})
	return parts


static func digits(n: int, base: int) -> String:
	if n == 0:
		return "0"
	var s := ""
	while n != 0:
		# unsigned long může mít nastavený i znaménkový bit.
		@warning_ignore("integer_division")
		var q := ((n >> 1) & 0x7fffffffffffffff) / (base >> 1)
		s = "0123456789abcdef"[n - q*base] + s
		n = q
	return s


static func decimal(n: float, spec: String, precision: int) -> String:
	var p := 6 if precision < 0 else precision
	if spec == "f":
		return "%.*f" % [p,n]
	if spec == "g":
		p = maxi(p,1)
	var exponent := 0
	while n >= 10:
		n /= 10
		exponent += 1
	while n > 0 and n < 1:
		n *= 10
		exponent -= 1
	var decimals := p if spec == "e" else p-1
	var d := "%.*f" % [decimals,n]
	if d.begins_with("10"):
		exponent += 1
		d = "%.*f" % [decimals,1.0]
	var suffix := "e%s%02d" % ["+" if exponent >= 0 else "-",absi(exponent)]
	if spec == "e":
		return d + suffix
	if exponent >= -4 and exponent < p:
		suffix = ""
		d = d.replace(".","")
		var pos := exponent+1
		d = "0."+"0".repeat(-pos)+d if pos <= 0 else d.insert(pos,".")
	return d.rstrip("0").trim_suffix(".") + suffix if d.contains(".") else d + suffix


static func render(part: Dictionary, value: Variant) -> String:
	var flags: String = part.flags
	var spec: String = part.spec
	var sign := ""
	var s := ""
	var zero := flags.contains("0") and not flags.contains("-")
	if spec == "s" or spec == "c":
		s = value if spec == "s" else String.chr(int(value) & 255)
		if spec == "s" and part.prec >= 0:
			s = s.left(part.prec)
		zero = false
	else:
		if spec in ["f","g","e","d","i"]:
			sign = "-" if value < 0 else ("+" if "+" in flags else (" " if " " in flags else ""))
		if spec in ["f","g","e"]:
			s = decimal(absf(value),spec,part.prec)
		else:
			var base := 16 if spec in ["x","X"] else (8 if spec == "o" else 10)
			s = digits(-value if sign == "-" else value,base)
			if spec == "X":
				s = s.to_upper()
			if part.prec >= 0:
				zero = false
				if value == 0 and part.prec == 0:
					s = ""
				s = "0".repeat(maxi(0,part.prec-s.length())) + s
	var pad := ("0" if zero else " ").repeat(maxi(0,part.width-s.length()-sign.length()))
	if "-" in flags:
		return sign + s + pad
	return sign + pad + s if zero else pad + sign + s
