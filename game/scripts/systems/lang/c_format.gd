extends RefCounted
## Formáty printf a scanf. Pevný formát se rozebere už při překladu, ostatní za běhu (c_stdio.gd).

const MAX_WIDTH := 8192
const MAX_PRECISION := 300
const DIGITS := "0123456789abcdef"
const LENGTHS := {"":"int","hh":"char","h":"short","l":"long","ll":"ll","z":"long","j":"long","t":"long"}


## Vrátí {"parts": části, "wants": [{"t": typ, "raw": zápis}]}, nebo {"error": zápis, kterému nerozumíme}.
## Část je {"bytes"} s textem, jinak {"spec","flags","width","prec","t"}; width a prec -2 znamenají hvězdičku.
static func parse(bytes: PackedByteArray, scanning: bool) -> Dictionary:
	var fmt := bytes.get_string_from_utf8()
	var out := {"parts":[],"wants":[]}
	var text := ""
	var i := 0
	while i < fmt.length():
		var start := fmt.find("%",i)
		if start < 0:
			text += fmt.substr(i)
			break
		text += fmt.substr(i,start-i)
		if fmt.substr(start+1,1) == "%":
			text += "%"
			i = start+2
			continue
		var part := _conversion(fmt,start,scanning)
		if part.t.is_empty():
			return {"error":part.raw}
		if text:
			out.parts.append({"bytes":text.to_utf8_buffer()})
			text = ""
		out.parts.append(part)
		if part.width == -2:
			out.wants.append({"t":"int","raw":part.raw})
		if part.prec == -2:
			out.wants.append({"t":"int","raw":part.raw})
		if not part.get("skip",false):
			out.wants.append({"t":part.t+"*" if scanning else part.t,"raw":part.raw})
		i = start+part.raw.length()
	if text:
		out.parts.append({"bytes":text.to_utf8_buffer()})
	return out


## Jedno místo pro hodnotu od znaku %. Prázdné t = chybný zápis.
static func _conversion(fmt: String, start: int, scanning: bool) -> Dictionary:
	var i := start+1
	var part := {"spec":"","flags":"","width":-1,"prec":-1,"t":"","raw":""}
	if scanning:
		if fmt.substr(i,1) == "*":
			part.skip = true
			i += 1
	else:
		while i < fmt.length() and fmt[i] in "-+ #0":
			part.flags += fmt[i]
			i += 1
	var found := _amount(fmt,i,scanning)
	part.width = found[0]
	i = found[1]
	if not scanning and fmt.substr(i,1) == ".":
		found = _amount(fmt,i+1,false)
		part.prec = 0 if found[0] == -1 else found[0]
		i = found[1]
	var length := ""
	while i < fmt.length() and fmt[i] in "hljztL" and length.length() < 2:
		length += fmt[i]
		i += 1
	var spec := fmt.substr(i,1)
	i += 1
	if spec == "[" and scanning:
		var end := fmt.find("]",i+(2 if fmt.substr(i,1) == "^" else 1))
		if end > 0:
			part.set = _scanset(fmt.substr(i,end-i))
			i = end+1
	part.raw = fmt.substr(start,i-start)
	part.spec = spec
	if part.width <= MAX_WIDTH and part.prec <= MAX_PRECISION and spec:
		part.t = _wanted(spec,length,scanning,part.has("set"))
	if part.t:
		part.bits = {"char":8,"uchar":8,"short":16,"ushort":16,"int":32,"uint":32}.get(part.t,64)
		if not scanning and part.bits < 32 and spec != "n":
			part.t = "int"
	return part


static func _amount(fmt: String, i: int, scanning: bool) -> Array:
	if fmt.substr(i,1) == "*" and not scanning:
		return [-2,i+1]
	var start := i
	while i < fmt.length() and fmt[i] >= "0" and fmt[i] <= "9":
		i += 1
	return [mini(fmt.substr(start,mini(i-start,9)).to_int(),MAX_WIDTH+1) if i > start else -1,i]


static func _wanted(spec: String, length: String, scanning: bool, scanset: bool) -> String:
	if spec in "diuxXo":
		var t: String = LENGTHS.get(length,"")
		return "u"+t if t and not spec in "di" else t
	if spec in "feEgGFaA":
		if scanning:
			return {"":"float","l":"double","L":"double"}.get(length,"")
		return "double" if length in ["","l","L"] else ""
	if spec == "n":
		var t: String = LENGTHS.get(length,"")
		return t if scanning or not t else t+"*"
	if length:
		return ""
	match spec:
		"c": return "char" if scanning else "int"
		"s": return "char" if scanning else "char*"
		"[": return "char" if scanset else ""
		"p": return "" if scanning else "void*"
	return ""


## Množina znaků %[a-z] jako 256 příznaků.
static func _scanset(text: String) -> PackedByteArray:
	var bytes := text.trim_prefix("^").to_utf8_buffer()
	var out := PackedByteArray()
	out.resize(256)
	var i := 0
	while i < bytes.size():
		if i+2 < bytes.size() and bytes[i+1] == 45 and bytes[i+2] >= bytes[i]:
			for c in range(bytes[i],bytes[i+2]+1):
				out[c] = 1
			i += 3
		else:
			out[bytes[i]] = 1
			i += 1
	if text.begins_with("^"):
		for c in 256:
			out[c] = 1-out[c]
	return out


## Hodí se hodnota typu actual k místu, které čeká want? 0 = ano, 1 = GCC jen upozorní, 2 = ne.
static func fits(want: String, actual: String, scanning: bool) -> int:
	var number := _width(actual)
	if want.ends_with("*"):
		if not actual.ends_with("*"):
			return 1 if want == "void*" and number else 2
		if want == "void*":
			return 0
		var target := actual.left(-1)
		if target.ends_with("!"):
			if scanning:
				return 2
			target = target.left(-1)
		if want == "char*" and not scanning:
			return 0 if target in ["char","uchar"] else (1 if target == "void" else 2)
		if want == "char*" and target.begins_with("char["):
			return 1
		var a := want.left(-1)
		if a == target:
			return 0
		return 0 if _width(a) and _width(a) == _width(target) and target != "bool" else 2
	if want == "double":
		return 0 if actual in ["double","float"] else 2
	if actual.ends_with("*"):
		return 1
	if not number:
		return 2
	return 0 if maxi(number,4) == _width(want) else 1


static func _width(t: String) -> int:
	return {"char":1,"uchar":1,"bool":1,"short":2,"ushort":2,"int":4,"uint":4,"long":8,"ulong":8,"ll":8,"ull":8}.get(t,0)


static func digits(n: int, base: int) -> String:
	if base == 10 and n >= 0:
		return str(n)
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


## Mocnina za písmenem e nebo p. Může mít libovolně mnoho číslic i nul na začátku.
static func power_of(text: String) -> int:
	var size := text.trim_prefix("-").trim_prefix("+").lstrip("0").left(8).to_int()
	return -size if text.begins_with("-") else size


## Číslo z platného desetinného zápisu. String.to_float je u dlouhých zápisů a velkých mocnin o kousek vedle.
static func real(text: String) -> float:
	var sign := -1.0 if text.begins_with("-") else 1.0
	var number := text.to_lower().trim_prefix("-").trim_prefix("+")
	var mantissa := number.get_slice("e",0)
	var power := power_of(number.get_slice("e",1)) if number.contains("e") else 0
	var digits := mantissa.replace(".","").lstrip("0").rstrip("0")
	if digits.is_empty():
		return sign*0.0
	if digits.length() <= 15 and absi(power) <= 15 and mantissa.length() < 22:
		return text.to_float()
	power += _first_place(mantissa)
	digits = digits.left(34)
	# Nad polovinou mezi největším číslem a dalším krokem už je nekonečno.
	if power > 308 or power < -324 or (power == 308 and digits > "1797693134862315807937289714053034"):
		return sign*(INF if power > 0 else 0.0)
	var head := digits.left(17)
	var scale := power-head.length()+1
	var half := clampi(scale,-290,290)
	var guess := head.to_int()*pow(10.0,half)*pow(10.0,scale-half)
	if not is_finite(guess):
		guess = _from_bits(0x7fefffffffffffff)
	# Z několika sousedních čísel vybere to nejbližší zápisu.
	var best := guess
	var least := INF
	for step in range(-4,5):
		var raw := bits(guess)+step
		var near := _from_bits(raw)
		if raw < 0 or not is_finite(near):
			continue
		var expansion := exact(near)
		var away := _distance(expansion[0],expansion[1],digits,power)
		if away < least:
			least = away
			best = near
	return -best if text.begins_with("-") else best


## Mocnina deseti u první nenulové číslice zápisu bez exponentu.
static func _first_place(mantissa: String) -> int:
	var whole := mantissa.get_slice(".",0).lstrip("0")
	if whole:
		return whole.length()-1
	var part := mantissa.get_slice(".",1)
	return part.lstrip("0").length()-part.length()-1


## Odhad práce s přesným rozvojem čísla, které má mocninu dvou exponent: počet průchodů vnitřního cyklu v exact().
@warning_ignore("integer_division")
static func exact_work(exponent: int) -> int:
	var rounds := (52-exponent)/12 if exponent < 52 else (exponent-52)/29
	return 8+rounds*rounds/2


## Totéž pro čtení čísla z textu. Krátká čísla převede Godot sám.
@warning_ignore("integer_division")
static func real_work(text: String) -> int:
	if text.length() < 16 and not text.contains("e"):
		return 1
	var power := power_of(text.get_slice("e",1)) if text.contains("e") else 0
	if text.length() < 16 and absi(power) <= 15:
		return text.length()
	power += _first_place(text.get_slice("e",0).trim_prefix("-").trim_prefix("+"))
	return text.length()+(9*exact_work(power*10/3) if power >= -324 and power <= 308 else 0)


## Číslo zapsané šestnáctkově, digits může obsahovat tečku, power je mocnina dvou.
static func hexa(digits: String, power: int) -> float:
	var part := digits.get_slice(".",1) if digits.contains(".") else ""
	var all := (digits.get_slice(".",0)+part).lstrip("0")
	power = clampi(power,-9999999,9999999)-4*part.length()
	var rest := all.substr(15)
	power += 4*rest.length()
	# Nenulový zbytek stačí připsat jako poslední bit, aby se číslo zaokrouhlilo správným směrem.
	var mantissa := all.left(15).hex_to_int() | int(not rest.lstrip("0").is_empty()) if all else 0
	var half := clampi(power,-1000,1000)
	return mantissa*pow(2.0,half)*pow(2.0,power-half) if mantissa else 0.0


## Rozdíl dvou čísel zapsaných číslicemi a mocninou první z nich, v jednotkách podle b.
static func _distance(a: String, a_power: int, b: String, b_power: int) -> float:
	var top := b_power+1
	if a == "0":
		a_power = b_power
	if a_power > top or a_power < b_power-2:
		return INF
	a = ("0".repeat(top-a_power)+a).left(36).rpad(36,"0")
	b = ("0".repeat(top-b_power)+b).left(36).rpad(36,"0")
	return absf((a.left(18).to_int()-b.left(18).to_int())*1e18+(a.substr(18).to_int()-b.substr(18).to_int()))


static func _from_bits(n: int) -> float:
	var bytes := PackedByteArray()
	bytes.resize(8)
	bytes.encode_s64(0,n)
	return bytes.decode_double(0)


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


## alternate = příznak #: %g si nechá koncové nuly.
static func decimal(n: float, spec: String, precision: int, alternate := false) -> String:
	var p := 6 if precision < 0 else precision
	var expansion := exact(n)
	var exponent: int = expansion[1]
	var keep := p + exponent + 1 if spec == "f" else (p+1 if spec == "e" else maxi(p,1))
	var d := rounded(expansion[0],keep)
	if spec == "f":
		d = "0".repeat(maxi(0,p+1-d.length()))+d
		return d.insert(d.length()-p,".") if p else (d+"." if alternate else d)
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
	if spec == "g" and d.contains(".") and not alternate:
		d = d.rstrip("0").trim_suffix(".")
	elif alternate and not d.contains("."):
		d += "."
	return d+suffix


## Šestnáctkový zápis %a bez znaménka a 0x: 1.8p+1.
static func sixteen(n: float, precision: int, alternate: bool) -> String:
	var whole := bits(n) & 0x7fffffffffffffff
	var exponent := whole >> 52
	whole &= (1 << 52)-1
	if exponent:
		whole |= 1 << 52
	elif whole:
		exponent = 1
	else:
		exponent = 1023
	if precision >= 0 and precision < 13:
		var cut := 4*(13-precision)
		var rest := whole & ((1 << cut)-1)
		whole >>= cut
		if rest > 1 << (cut-1) or (rest == 1 << (cut-1) and whole & 1):
			whole += 1
		whole <<= cut
	var tail := "%013x" % (whole & ((1 << 52)-1))
	tail = tail.rstrip("0") if precision < 0 else tail.left(precision).rpad(precision,"0")
	return "%d%s%sp%+d" % [whole >> 52,"." if tail or alternate else "",tail,exponent-1023]


## Bajty jedné hodnoty. value je číslo, u %s už bajty textu.
static func render(part: Dictionary, value: Variant, width: int, prec: int, flags: String) -> PackedByteArray:
	var spec: String = part.spec
	if spec == "s" or spec == "c":
		var bytes: PackedByteArray = value if spec == "s" else PackedByteArray([int(value) & 255])
		var gap := " ".repeat(maxi(0,width-bytes.size())).to_ascii_buffer()
		return bytes+gap if "-" in flags else gap+bytes
	var sign := ""
	var s := ""
	var zero := "0" in flags and not "-" in flags
	if spec in "feEgGFaA":
		var v: float = value
		sign = "-" if v < 0 or (v == 0 and bits(v) < 0) else ("+" if "+" in flags else (" " if " " in flags else ""))
		if is_finite(v) and spec in "aA":
			s = sixteen(v,prec,"#" in flags)
			sign += "0x"
		elif is_finite(v):
			s = decimal(absf(v),spec.to_lower(),prec,"#" in flags)
		else:
			s = "nan" if is_nan(v) else "inf"
			zero = false
		if spec in "EGFA":
			s = s.to_upper()
			sign = sign.to_upper()
	elif spec == "p":
		s = "0x"+digits(value,16) if value else "(nil)"
		zero = false
	else:
		var n: int = value
		var size: int = part.bits
		if size < 64:
			n &= (1 << size)-1
		if spec in "di":
			if size < 64 and n >> (size-1):
				n -= 1 << size
			sign = "-" if n < 0 else ("+" if "+" in flags else (" " if " " in flags else ""))
			s = str(n).trim_prefix("-")
		else:
			s = digits(n,16 if spec in "xX" else (8 if spec == "o" else 10)) if n < 0 or spec != "u" else str(n)
			if "#" in flags and n == 0 and spec == "o":
				prec = 1 if prec == 0 else prec
			elif "#" in flags and n:
				if spec == "o":
					prec = maxi(prec,s.length()+1)
				elif spec != "u":
					sign = "0x"
			if spec == "X":
				s = s.to_upper()
				sign = sign.to_upper()
		if prec >= 0:
			zero = false
			s = "" if n == 0 and prec == 0 else "0".repeat(maxi(0,prec-s.length()))+s
	var pad := maxi(0,width-s.length()-sign.length())
	if "-" in flags:
		s = sign+s+" ".repeat(pad)
	else:
		s = sign+"0".repeat(pad)+s if zero else " ".repeat(pad)+sign+s
	return s.to_ascii_buffer()
