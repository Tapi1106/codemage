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


static func bits(n: float) -> int:
	var bytes := PackedByteArray()
	bytes.resize(8)
	bytes.encode_double(0,n)
	return bytes.decode_s64(0)


## Godot zaokrouhluje 1.125 na 1.13, printf ve výchozím režimu na sudou 1.12.
## Přesný desetinný rozvoj sestavíme z mantisy a mocniny dvou po devíti číslicích.
@warning_ignore("integer_division")
static func exact(n: float) -> Array:
	if n == 0:
		return ["0",0]
	var raw := bits(n)
	var mantissa := raw & 0xfffffffffffff
	var exponent := (raw >> 52) & 2047
	if exponent:
		mantissa |= 1 << 52
	exponent = maxi(1,exponent)-1075
	while exponent < 0 and not (mantissa & 1):
		mantissa >>= 1
		exponent += 1
	var parts := [mantissa%1000000000]
	if mantissa >= 1000000000:
		parts.append(mantissa/1000000000)
	var left := absi(exponent)
	while left:
		var step := mini(left,12 if exponent < 0 else 29)
		var factor := int(pow(5,step)) if exponent < 0 else 1 << step
		var carry := 0
		for i in parts.size():
			var v: int = parts[i]*factor+carry
			parts[i] = v%1000000000
			carry = v/1000000000
		if carry:
			parts.append(carry)
		left -= step
	var d := str(parts.pop_back())
	while parts:
		d += "%09d" % parts.pop_back()
	return [d,d.length()-1+mini(0,exponent)]


static func rounded(d: String, keep: int) -> String:
	if keep < 0:
		return ""
	if keep >= d.length():
		return d+"0".repeat(keep-d.length())
	var s := d.left(keep)
	var odd := keep > 0 and int(s[-1])%2 != 0
	if d[keep] > "5" or (d[keep] == "5" and (odd or d.substr(keep+1).rstrip("0"))):
		var head := s.rstrip("9")
		if not head:
			return "1"+"0".repeat(keep)
		return head.left(-1)+str(int(head[-1])+1)+"0".repeat(keep-head.length())
	return s


static func decimal(n: float, spec: String, precision: int) -> String:
	var p := 6 if precision < 0 else precision
	var expansion := exact(n)
	var exponent: int = expansion[1]
	var keep := p + exponent + 1 if spec == "f" else (p+1 if spec == "e" else maxi(p,1))
	var d := rounded(expansion[0],keep)
	if spec == "f":
		d = "0".repeat(maxi(0,p+1-d.length()))+d
		return d.insert(d.length()-p,".") if p else d
	if d.length() > keep:
		exponent += 1
		d = d.left(keep)
	var suffix := ""
	var pos := exponent+1
	if spec == "e" or exponent < -4 or exponent >= keep:
		suffix = "e%s%02d" % ["+" if exponent >= 0 else "-",absi(exponent)]
		pos = 1
	if pos <= 0:
		d = "0."+"0".repeat(-pos)+d
	elif pos < d.length():
		d = d.insert(pos,".")
	if spec == "g" and d.contains("."):
		d = d.rstrip("0").trim_suffix(".")
	return d+suffix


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
			sign = "-" if value < 0 or (value is float and value == 0 and bits(value)<0) else ("+" if "+" in flags else (" " if " " in flags else ""))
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
	var length := s.to_utf8_buffer().size() if spec == "s" else s.length()
	var pad := ("0" if zero else " ").repeat(maxi(0,part.width-length-sign.length()))
	if "-" in flags:
		return sign + s + pad
	return sign + pad + s if zero else pad + sign + s
