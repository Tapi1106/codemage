extends "res://scripts/systems/lang/py_values.gd"
## Formátovací řetězec od hráče se nikdy nepředává přímo operátoru % Godotu.

@warning_ignore("integer_division")
func radix(x, base, prefix):
	var s = ""
	var v = x if x < 0 else -x
	while true:
		s = DIGITS[-(v % base)] + s
		v = v / base
		if not v:
			break
	return ("-" if x < 0 else "") + prefix + s


func format_value(x, spec):
	if not charge(spec.length()):
		return ""
	if spec.begins_with("!"):
		x = show(x, spec.begins_with("!r"))
		spec = spec.substr(2)
	spec = spec.trim_prefix(":")
	if not spec:
		return show(x)
	var m = RegEx.create_from_string("^(.?[<^>])?([+ -]?)(0?)([0-9]*)(,?)(?:\\.([0-9]+))?([dfsxXob%]?)$").search(spec)
	if m == null:
		fail("ValueError", "Neznámý formát.", "Unknown format.")
		return ""
	var width = m.get_string(4).to_int()
	var precision = m.get_string(6).to_int() if m.get_string(6) else 6
	if width < 0 or width > _limit or precision < 0 or precision > 30 or not charge(width):
		fail("ValueError")
		return ""
	var align = m.get_string(1)
	var fill = align[0] if align.length() == 2 else ("0" if m.get_string(3) else " ")
	var mode = align.right(1) if align else (">" if number(x) else "<")
	var fmt = m.get_string(7)
	var s = show(x)
	if number(x):
		if fmt in ["f", "%"] or m.get_string(6):
			s = fixed(float(x) * (100 if fmt == "%" else 1), precision)
			if fmt == "%":
				s += "%"
		elif fmt in ["x", "X", "o", "b"] and x is int:
			s = radix(x, {"x": 16, "X": 16, "o": 8, "b": 2}[fmt], "")
			if fmt == "X":
				s = s.to_upper()
		elif fmt == "d":
			s = str(int(x))
		var sign = "-" if s.begins_with("-") else m.get_string(2).trim_prefix("-")
		s = s.trim_prefix("-")
		if m.get_string(5):
			var i = s.get_slice(".", 0).length() - 3
			while i > 0:
				s = s.insert(i, ",")
				i -= 3
		if fill == "0" and not align:
			s = "0".repeat(max(0, width - sign.length() - s.length())) + s
		s = sign + s
	elif m.get_string(6):
		s = s.left(precision)
	return pad(s, width, mode, fill)


func pad(s, width, mode, fill):
	var n = max(0, width - s.length())
	if n > _limit or not charge(n):
		return ""
	var left = n if mode == ">" else (n >> 1 if mode == "^" else 0)
	return fill.repeat(left) + s + fill.repeat(n - left)


func percent(s, b):
	var args = b.v if tagged(b, "tuple") else [b]
	var i = 0
	var out = []
	if not charge(s.length()):
		return ""
	var re = RegEx.create_from_string("%(?:\\(([^)]*)\\))?([-+ 0-9.]*)([srdifxXo%])")
	var pos = 0
	for m in re.search_all(s):
		out.append(s.substr(pos, m.get_start() - pos))
		pos = m.get_end()
		var fmt = m.get_string(3)
		if fmt == "%":
			out.append("%")
			continue
		var value
		if m.get_string(1) and mapping(b):
			value = vm.item_at(b, m.get_string(1))
		elif i < args.size():
			value = args[i]
			i += 1
		else:
			return fail("TypeError")
		var spec = m.get_string(2)
		if fmt in ["s", "r"]:
			value = show(value, fmt == "r")
		out.append(format_value(value, ":" + spec + fmt.replace("r", "s").replace("i", "d")))
		if _failed:
			return null
	out.append(s.substr(pos))
	return "".join(out)


func interpolate(s, args, kw):
	var out = []
	var pos = 0
	var auto = 0
	var re = RegEx.create_from_string("\\{\\{|\\}\\}|\\{([^!:}]*)([^}]*)\\}")
	for m in re.search_all(s):
		out.append(s.substr(pos, m.get_start() - pos))
		pos = m.get_end()
		if m.get_string() in ["{{", "}}"]:
			out.append(m.get_string()[0])
			continue
		var key = m.get_string(1)
		if key == "":
			key = str(auto)
			auto += 1
		var x = vm.item_at(args, key.to_int()) if key.is_valid_int() else vm.item_at(kw, key)
		out.append(format_value(x, m.get_string(2)))
		if _failed:
			return null
	out.append(s.substr(pos))
	return "".join(out)


func string_method(s, key, args, kw):
	var n = args.size()
	var a = args[0] if n else null
	var b = args[1] if n > 1 else null
	var c = args[2] if n > 2 else null
	if not charge(s.length()):
		return null
	for arg in args:
		if arg is String and not charge(arg.length()):
			return null
	match key:
		"format", "format_map":
			return interpolate(s, args, a if key == "format_map" else kw)
		"upper":
			return s.to_upper()
		"lower", "casefold":
			return s.to_lower().replace("ß", "ss") if key == "casefold" else s.to_lower()
		"capitalize":
			return s.left(1).to_upper() + s.substr(1).to_lower()
		"swapcase", "title", "istitle":
			var out = ""
			var prev = false
			for ch in s:
				out += ch.to_upper() if (not prev if key != "swapcase" else ch != ch.to_upper()) else ch.to_lower()
				prev = ch.to_upper() != ch.to_lower()
			return out == s and s.to_lower() != s.to_upper() if key == "istitle" else out
		"isupper":
			return s == s.to_upper() and s != s.to_lower()
		"islower":
			return s == s.to_lower() and s != s.to_upper()
		"isidentifier":
			return s.is_valid_identifier()
		"isascii":
			return s.to_utf8_buffer().size() == s.length()
		"isalpha", "isalnum", "isdigit", "isnumeric", "isdecimal", "isspace", "isprintable":
			if key == "isprintable":
				return RegEx.create_from_string("[\\p{C}]").search(s) == null
			var pattern = {"isalpha": "\\p{L}", "isalnum": "[\\p{L}\\p{N}]", "isspace": "\\s"}.get(key, "\\p{N}")
			return RegEx.create_from_string("^" + pattern + "+\\z").search(s) != null
		"join":
			var parts = vm.collect(a)
			if not charge(parts.size() * s.length()):
				return null
			for item in parts:
				if not item is String or not charge(item.length()):
					return fail("TypeError")
			return s.join(parts)
		"strip", "rstrip", "lstrip":
			if a == null:
				return s.strip_edges(key != "rstrip", key != "lstrip")
			if a is String:
				if not charge(a.length() * s.length()):
					return null
				var left = 0
				var right = s.length()
				while key != "rstrip" and left < right and s[left] in a:
					left += 1
				while key != "lstrip" and left < right and s[right - 1] in a:
					right -= 1
				return s.substr(left, right - left)
		"splitlines":
			var out = []
			for m in RegEx.create_from_string("[^\r\n]*(?:\r\n|[\n\r]|$)").search_all(s):
				var t = m.get_string()
				if t != "":
					out.append(t if truth(a) or truth(kw.get("keepends")) else t.trim_suffix("\n").trim_suffix("\r"))
			return out
		"split", "rsplit":
			a = kw.get("sep", a)
			b = kw.get("maxsplit", b if n > 1 else -1)
			if not b is int or (a != null and not a is String):
				return fail("TypeError")
			if a == null:
				var parts = []
				var matches = RegEx.create_from_string("\\S+").search_all(s)
				for i in matches.size():
					if b == i:
						parts.append(s.substr(matches[i].get_start()))
						break
					parts.append(matches[i].get_string())
				return parts
			if not a:
				return fail("ValueError")
			if not b:
				return [s]
			var limit = clampi(b, 0, s.length())
			return Array(s.split(a, true, limit) if key == "split" else s.rsplit(a, true, limit))
		"center", "ljust", "rjust", "zfill":
			if a is int and (b == null or b is String and b.length() == 1):
				if a < 0:
					return s
				if key == "zfill" and s and s[0] in "+-":
					return s[0] + pad(s.substr(1), a - 1, ">", "0")
				return pad(s, a, {"center": "^", "ljust": "<"}.get(key, ">"), "0" if key == "zfill" else (b if b != null else " "))
		"expandtabs":
			var width = a if a is int else 8
			if width < 1:
				return s.replace("\t", "")
			if width > _limit or not charge(width * s.count("\t")):
				return fail("ValueError")
			var out = ""
			for ch in s:
				out += " ".repeat(width - out.length() % width) if ch == "\t" else ch
			return out
		"replace":
			if a is String and b is String:
				if c != null and not c is int:
					return fail("TypeError")
				if is_same(c, 0):
					return s
				var count = s.count(a) if a else s.length() + 1
				if not charge(count * b.length()):
					return null
				if not a:
					return b + b.join(Array(s.split(""))) + b if s else b
				return b.join(s.split(a, true, min(c, s.length()))) if c != null and c > 0 else s.replace(a, b)
		"startswith", "endswith", "index", "rindex", "find", "rfind", "count":
			if not (b == null or b is int) or not (c == null or c is int):
				return fail("TypeError")
			var start = clampi(b if b >= 0 else s.length() + b, 0, s.length()) if b != null else 0
			var end = clampi(c if c >= 0 else s.length() + c, 0, s.length()) if c != null else s.length()
			var text = s.substr(start, max(0, end - start))
			if key in ["startswith", "endswith"]:
				for part in a.v if tagged(a, "tuple") else [a]:
					if not part is String or not charge(part.length()):
						return fail("TypeError")
					if text.begins_with(part) if key == "startswith" else text.ends_with(part):
						return true
				return false
			if not a is String:
				return fail("TypeError")
			if key == "count":
				return text.count(a) if a else text.length() + 1
			var i = text.rfind(a) if key.begins_with("r") else text.find(a)
			if i < 0:
				return fail("ValueError") if key.ends_with("index") else -1
			return start + i
		"removeprefix", "removesuffix":
			if a is String:
				return s.trim_prefix(a) if key == "removeprefix" else s.trim_suffix(a)
		"partition", "rpartition":
			if a is String and a:
				var i = s.rfind(a) if key == "rpartition" else s.find(a)
				if i < 0:
					return box("tuple", [s, "", ""] if key == "partition" else ["", "", s])
				return box("tuple", [s.left(i), a, s.substr(i + a.length())])
	return fail("TypeError")
