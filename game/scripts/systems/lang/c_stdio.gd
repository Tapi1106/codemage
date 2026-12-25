extends "res://scripts/systems/lang/c_memory.gd"
## Vstup a výstup: printf, scanf a čtení po znacích. Metoda c_jméno je funkce jazyka C.

const Format := preload("res://scripts/systems/lang/c_format.gd")
const SPACES := [32,9,10,11,12,13]
const HEX := [48,120]             ## "0x"


## Odkud se čte: standardní vstup nebo text pro sscanf.
class Reader extends RefCounted:
	var bytes: PackedByteArray
	var at := 0
	var pushed: Array = []        ## znaky vrácené přes ungetc
	var ended := false            ## čtení už narazilo na konec

	func take() -> int:
		if pushed:
			return pushed.pop_back()
		if at >= bytes.size():
			ended = true
			return -1
		at += 1
		return bytes[at-1]

	func give(c: int) -> void:
		if c < 0:
			return
		if pushed.is_empty() and at > 0 and bytes[at-1] == c:
			at -= 1
		else:
			pushed.append(c)


var input: Reader
var call_format := {}             ## rozebraný pevný formát právě volané funkce
var call_types: Array = []        ## typy hodnot navíc pro ...
var va_lists: Array = []
var _formats := {}
var _tail := PackedByteArray()    ## začátek znaku UTF-8, jehož zbytek program ještě nevypsal
var _errors := ""                 ## rozepsaný řádek chybového výstupu
var _errors_size := 0


func sync() -> void:
	halt = halt or rt._failed


# ---------------------------------------------------------------- výstup

func emit(bytes: PackedByteArray) -> void:
	if halt:
		return
	if _tail:
		bytes = _tail+bytes
		_tail = PackedByteArray()
	var n := bytes.size()
	for back in range(1,mini(4,n+1)):
		var c := bytes[n-back]
		if c < 128:
			break
		if c >= 192:
			if (2 if c < 224 else (3 if c < 240 else 4)) > back:
				_tail = bytes.slice(n-back)
				bytes = bytes.slice(0,n-back)
			break
	rt._line = line
	rt.write(decode(bytes))
	sync()


## Co zbylo na konci programu.
func flush_text() -> void:
	if _tail and not halt:
		rt.write(decode(_tail))
	_tail = PackedByteArray()
	if _errors and rt._host.is_valid():
		rt._host.call("print",[_errors])
	_errors = ""


## Výstup do souboru: 2 = stdout, 3 = stderr. Chybový výstup vidí jen hráč, do výsledku programu nepatří.
func put(bytes: PackedByteArray, file: int) -> bool:
	if file == 2:
		emit(bytes)
	elif file == 3:
		_errors += decode(bytes)
		_errors_size += bytes.size()
		if _errors_size > rt.MAX_OUTPUT:
			fail("Výstup je příliš dlouhý.","Output too long.")
		var end := _errors.rfind("\n")
		if end >= 0:
			if rt._host.is_valid():
				rt._host.call("print",[_errors.left(end)])
			_errors = _errors.substr(end+1)
	else:
		fail("Pro výstup použij stdout nebo stderr.","Use stdout or stderr for output.")
	return not halt


## Formát pevný z překladu, nebo rozebraný teď. Hodnoty se u něj ještě musí ověřit.
func _format(p: int, scanning: bool, values: Array, types: Array, checked: bool) -> Array:
	var format := call_format
	if format.is_empty():
		checked = false
		var bytes := c_bytes(p)
		if halt:
			return []
		var key := [bytes.hex_encode(),scanning]
		if not key in _formats:
			if not spend(bytes.size()*2):
				return []
			_formats[key] = Format.parse(bytes,scanning)
		format = _formats[key]
		if format.has("error"):
			fail("Formát %s hra nezná." % format.error,"Unknown format %s." % format.error)
			return []
	if not checked:
		for i in format.wants.size():
			var want: Dictionary = format.wants[i]
			if i >= values.size():
				fail("Počet hodnot neodpovídá formátu: chybí hodnota pro %s." % want.raw,"Argument count does not match the format: no value for %s." % want.raw)
				return []
			if i < types.size() and Format.fits(want.t,types[i],scanning) == 2:
				fail("%s potřebuje typ %s, dostává %s." % [want.raw,label(want.t),label(types[i])],"%s needs type %s, got %s." % [want.raw,label(want.t),label(types[i])])
				return []
	return format.parts


func formatted(p: int, values: Array, types: Array, checked: bool) -> PackedByteArray:
	var out := PackedByteArray()
	var at := 0
	for part: Dictionary in _format(p,false,values,types,checked):
		if part.has("bytes"):
			out.append_array(part.bytes)
			continue
		if not spend(8):
			return PackedByteArray()
		var width: int = part.width
		var prec: int = part.prec
		var flags: String = part.flags
		if width == -2:
			width = values[at]
			at += 1
			if width < 0:
				flags += "-"
				width = -width
		if prec == -2:
			prec = maxi(-1,values[at])
			at += 1
		if width > Format.MAX_WIDTH or prec > Format.MAX_WIDTH:
			fail("Výstup je příliš dlouhý.","Output too long.")
		var v: Variant = values[at]
		at += 1
		if part.spec == "s":
			if v == 0:
				fail("%s dostalo NULL místo textu." % part.raw,"%s got NULL instead of a string." % part.raw)
			v = c_bytes(v,prec if prec >= 0 else MAX_BYTES+1)
		elif part.spec == "n":
			write(v,type_code(sub(part.t)),out.size())
			continue
		elif v is float and is_finite(v):
			spend(Format.exact_work(((Format.bits(v) >> 52) & 2047)-1023))
		if halt:
			return PackedByteArray()
		if width <= 0 and prec < 0 and flags.is_empty() and part.spec == "d" and part.bits == 32 and v >= -2147483648 and v <= 2147483647:
			out.append_array(str(v).to_ascii_buffer())
		else:
			out.append_array(Format.render(part,v,width,prec,flags))
		if out.size() > MAX_BYTES:
			fail("Výstup je příliš dlouhý.","Output too long.")
			return PackedByteArray()
	return out if budget(out.size()) and not halt else PackedByteArray()


func _print(file: int, p: int, values: Array, types: Array, checked := true) -> int:
	var bytes := formatted(p,values,types,checked)
	return bytes.size() if not halt and put(bytes,file) else 0


## Zapíše výsledek sprintf nebo snprintf. limit -1 = bez omezení.
func _print_to(p: int, limit: int, fmt: int, values: Array, types: Array, checked := true) -> int:
	var bytes := formatted(fmt,values,types,checked)
	var n := bytes.size()
	if halt or limit == 0:
		return n
	if limit < -1 or limit > 0x7fffffff:
		fail("Neplatná délka textu.","Invalid buffer size.")
		return 0
	if limit > 0:
		bytes.resize(mini(n,limit-1))
	bytes.append(0)
	put_bytes(p,bytes)
	return n


func c_printf(fmt: int, ...values: Array) -> int:
	return _print(2,fmt,values,call_types)


func c_fprintf(file: int, fmt: int, ...values: Array) -> int:
	return _print(file,fmt,values,call_types)


func c_sprintf(p: int, fmt: int, ...values: Array) -> int:
	return _print_to(p,-1,fmt,values,call_types)


func c_snprintf(p: int, limit: int, fmt: int, ...values: Array) -> int:
	return _print_to(p,limit if limit != -1 else MIN_LONG,fmt,values,call_types)


func va_list(handle: int) -> Dictionary:
	if handle < 1 or handle > va_lists.size():
		fail("Nejdřív zavolej va_start.","Call va_start first.")
		return {"values":[],"types":[],"at":0}
	return va_lists[handle-1]


func next_argument(list: Dictionary, type: String) -> Variant:
	if halt:
		return 0
	if list.at >= list.values.size():
		fail("va_arg čte víc hodnot, než funkce dostala.","va_arg reads more values than the function got.")
		return 0
	var actual: String = list.types[list.at]
	var v: Variant = list.values[list.at]
	list.at += 1
	var same := plain(actual) == plain(type) or (pointer(actual) and pointer(type)) or (integer(actual) and integer(type) and size(actual) == size(type))
	if not same:
		fail("va_arg čeká %s, funkce dostala %s." % [label(type),label(actual)],"va_arg expects %s, the function got %s." % [label(type),label(actual)])
		return 0
	return convert_to(v,type_code(type)) if integer(type) else v


func c_vprintf(fmt: int, handle: int) -> int:
	return c_vfprintf(2,fmt,handle)


func c_vfprintf(file: int, fmt: int, handle: int) -> int:
	var list := va_list(handle)
	return _print(file,fmt,list.values.slice(list.at),list.types.slice(list.at),false)


func c_vsprintf(p: int, fmt: int, handle: int) -> int:
	return c_vsnprintf(p,-1,fmt,handle)


func c_vsnprintf(p: int, limit: int, fmt: int, handle: int) -> int:
	var list := va_list(handle)
	return _print_to(p,limit,fmt,list.values.slice(list.at),list.types.slice(list.at),false)


func c_puts(p: int) -> int:
	var bytes := c_bytes(p)
	bytes.append(10)
	emit(bytes)
	return bytes.size()


func c_fputs(p: int, file: int) -> int:
	put(c_bytes(p),file)
	return 1


func c_putchar(c: int) -> int:
	emit(PackedByteArray([c & 255]))
	return c & 255


func c_putc(c: int, file: int) -> int:
	put(PackedByteArray([c & 255]),file)
	return c & 255


func c_fputc(c: int, file: int) -> int:
	return c_putc(c,file)


func c_fflush(_file: int) -> int:
	return 0


# ---------------------------------------------------------------- vstup

func _is_input(file: int) -> bool:
	if file != 1:
		fail("Jako vstup použij stdin.","Use stdin for input.")
	return not halt


func c_getchar() -> int:
	return input.take()


func c_getc(file: int) -> int:
	return input.take() if _is_input(file) else -1


func c_fgetc(file: int) -> int:
	return c_getc(file)


func c_ungetc(c: int, file: int) -> int:
	if c == -1 or not _is_input(file):
		return -1
	input.give(c & 255)
	input.ended = false
	return c & 255


func c_feof(file: int) -> int:
	return int(_is_input(file) and input.ended)


func c_ferror(_file: int) -> int:
	return 0


func c_clearerr(_file: int) -> void:
	input.ended = false


func c_fgets(p: int, n: int, file: int) -> int:
	if not _is_input(file):
		return 0
	if n < 1:
		fail("Velikost pole pro fgets musí být kladná.","The fgets buffer size must be positive.")
		return 0
	var bytes := PackedByteArray()
	while bytes.size() < n-1:
		var c := input.take()
		if c < 0:
			break
		bytes.append(c)
		if c == 10:
			break
	if bytes.is_empty() and n > 1:
		return 0
	bytes.append(0)
	put_bytes(p,bytes)
	return p


func c_scanf(fmt: int, ...values: Array) -> int:
	return scan(input,_format(fmt,true,values,call_types,true),values)


func c_fscanf(file: int, fmt: int, ...values: Array) -> int:
	return scan(input,_format(fmt,true,values,call_types,true),values) if _is_input(file) else -1


func c_sscanf(p: int, fmt: int, ...values: Array) -> int:
	var parts := _format(fmt,true,values,call_types,true)
	var reader := Reader.new()
	reader.bytes = c_bytes(p)
	return scan(reader,parts,values)


## Další znak pro scanf. sscanf umí číst stejný text pořád dokola, proto čtení stojí kroky.
func _next(from: Reader) -> int:
	effort += 4
	return from.take() if effort < 1024 or spend(0) else -1


func scan(from: Reader, parts: Array, values: Array) -> int:
	var done := 0
	var at := 0
	for part: Dictionary in parts:
		if not spend(8):
			return 0
		if part.has("bytes"):
			for c in part.bytes:
				if c in SPACES:
					_skip_spaces(from)
					continue
				var got := _next(from)
				if got != c:
					from.give(got)
					return -1 if got < 0 and done == 0 else done
			continue
		if part.spec == "n":
			write(values[at],type_code(part.t),from.at-from.pushed.size())
			at += 1
			continue
		if not part.spec in "c[":
			_skip_spaces(from)
		var first := from.take()
		from.give(first)
		if first < 0:
			return -1 if done == 0 else done
		var skip: bool = part.get("skip",false)
		if not _scan_one(from,part,0 if skip else values[at],skip):
			return done
		if not skip:
			at += 1
			done += 1
	return done if not halt else 0


func _skip_spaces(from: Reader) -> void:
	var c := _next(from)
	while c in SPACES:
		c = _next(from)
	from.give(c)


## Přečte a uloží jednu hodnotu. false = vstup neodpovídá formátu.
func _scan_one(from: Reader, part: Dictionary, p: int, skip: bool) -> bool:
	var width: int = part.width if part.width > 0 else (1 if part.spec == "c" else MAX_BYTES)
	var bytes := PackedByteArray()
	if part.spec in "cs[":
		while bytes.size() < width:
			var c := _next(from)
			if c < 0 or (part.spec == "s" and c in SPACES) or (part.spec == "[" and not part.set[c]):
				from.give(c)
				break
			bytes.append(c)
		if bytes.is_empty() or (part.spec == "c" and bytes.size() < width):
			return false
		if part.spec != "c":
			bytes.append(0)
		if not skip:
			put_bytes(p,bytes)
		return true
	var real: bool = part.spec in "feEgGFaA"
	var base: int = 0 if part.spec == "i" else (16 if part.spec in "xX" else (8 if part.spec == "o" else 10))
	width = mini(width,4096)
	while bytes.size() < width:
		var c := _next(from)
		if c < 0 or not (_continues_real(bytes,c) if real else _continues_whole(bytes,c,base)):
			from.give(c)
			break
		bytes.append(c)
	var text := bytes.get_string_from_ascii()
	if real:
		var number := parse_real(text)
		if number.end == 0 or number.end < text.length():
			return false
		if not skip:
			var code := type_code(part.t)
			write(p,code,convert_to(number.value,code))
		return true
	var whole := parse_whole(text,base)
	if whole.end == 0:
		return false
	if not skip:
		_store_whole(p,part,whole)
	return true


func _store_whole(p: int, part: Dictionary, whole: Dictionary) -> void:
	var code := type_code(part.t)
	var v: int = whole.value
	if whole.over or (not part.t.begins_with("u") and convert_to(v,code) != v):
		overflow(code)
	else:
		write(p,code,convert_to(v,code))


func _continues_whole(bytes: PackedByteArray, c: int, base: int) -> bool:
	var n := bytes.size()
	var signed := n > 0 and bytes[0] in [43,45]
	if c in [43,45]:
		return n == 0
	var digits := n-int(signed)
	if (c | 32) == 120 and base in [0,16]:
		return digits == 1 and bytes[n-1] == 48
	var hexa := base == 16 or (base == 0 and digits >= 2 and (bytes[int(signed)+1] | 32) == 120)
	if hexa:
		return digit(c) < 16
	return digit(c) < (8 if base == 8 or (base == 0 and digits > 0 and bytes[int(signed)] == 48) else 10)


func _continues_real(bytes: PackedByteArray, c: int) -> bool:
	var n := bytes.size()
	var first := int(n > 0 and bytes[0] in [43,45])
	c = c | 32 if c >= 65 else c
	if n == first:
		return (c >= 48 and c <= 57) or c in [46,105,110] or (n == 0 and c in [43,45])
	var letter := bytes[first] | 32
	if letter in [105,110]:
		var word := (bytes.slice(first).get_string_from_ascii()+String.chr(c)).to_lower()
		return "infinity".begins_with(word) or "nan".begins_with(word)
	var hexa := bytes[first] == 48 and n > first+1 and (bytes[first+1] | 32) == 120
	var mark := 112 if hexa else 101
	var exponent := bytes.find(mark) >= 0 or bytes.find(mark-32) >= 0
	if c >= 48 and c <= 57:
		return true
	if c in [43,45]:
		return exponent and (bytes[n-1] | 32) == mark
	if c == 46:
		return bytes.find(46) < 0 and not exponent
	if c == mark:
		return not exponent and n > first+(2 if hexa else 0)
	if c == 120:
		return n == first+1 and bytes[first] == 48
	return hexa and not exponent and digit(c) < 16


# ---------------------------------------------------------------- čísla v textu

## Hodnota číslice nebo písmena, 99 = žádná.
static func digit(c: int) -> int:
	if c >= 48 and c <= 57:
		return c-48
	c |= 32
	return c-87 if c >= 97 and c <= 122 else 99


## Celé číslo na začátku textu. end 0 = žádné tam není, over = nevejde se do 64 bitů.
func parse_whole(s: String, base: int, unsigned := false) -> Dictionary:
	var i := 0
	while i < s.length() and s.unicode_at(i) in SPACES and (i & 1023 < 1023 or spend(4096)):
		i += 1
	var negative := s.substr(i,1) == "-"
	if s.substr(i,1) in ["+","-"]:
		i += 1
	if base in [0,16] and s.substr(i,2).to_lower() == "0x" and i+2 < s.length() and digit(s.unicode_at(i+2)) < 16:
		base = 16
		i += 2
	elif base == 0:
		base = 8 if s.substr(i,1) == "0" else 10
	if base < 2 or base > 36:
		fail("Základ musí být 0 nebo 2 až 36.","Use base 0 or 2 through 36.")
		return {"value":0,"end":0,"over":false}
	var start := i
	var v := 0
	var over := false
	while i < s.length() and (i & 1023 < 1023 or spend(4096)):
		var d := digit(s.unicode_at(i))
		if d >= base:
			break
		i += 1
		if over:
			continue
		if unsigned:
			over = v < 0 and base >= 2 or arithmetic(">",v,unsigned_div(-1-d,base),ULONG)
			if not over:
				v = v*base+d
		else:
			@warning_ignore("integer_division")
			over = v < (MIN_LONG+d+int(not negative))/base
			if not over:
				v = v*base-d
	spend(2*i)
	if unsigned:
		v = -1 if over else (-v if negative else v)
	elif over:
		v = MIN_LONG if negative else 0x7fffffffffffffff
	elif not negative:
		v = -v
	return {"value":v,"end":i if i > start else 0,"over":over}


func parse_real(s: String) -> Dictionary:
	var i := 0
	while i < s.length() and s.unicode_at(i) in SPACES and (i & 1023 < 1023 or spend(4096)):
		i += 1
	var start := i
	if s.substr(i,1) in ["+","-"]:
		i += 1
	var word := s.substr(i,3).to_lower()
	if word == "inf":
		return {"value":-INF if s.substr(start,1) == "-" else INF,"end":i+(8 if s.substr(i,8).to_lower() == "infinity" else 3)}
	if word == "nan":
		var note := s.substr(i+3,64)
		var close := note.find(")") if note.begins_with("(") else -1
		return {"value":NAN,"end":i+3+(close+1 if close > 0 and ("a"+note.substr(1,close-1)).is_valid_ascii_identifier() else 0)}
	if word.begins_with("0x"):
		var number := _hexa_real(s,i+2)
		if number:
			return {"value":-number.value if s[start] == "-" else number.value,"end":number.end}
	var digits := 0
	var dot := false
	while i < s.length() and (i & 1023 < 1023 or spend(4096)) and ((s[i] >= "0" and s[i] <= "9") or (s[i] == "." and not dot)):
		dot = dot or s[i] == "."
		digits += int(s[i] != ".")
		i += 1
	if digits == 0:
		return {"value":0.0,"end":0}
	if s.substr(i,1).to_lower() == "e":
		var j := i+1+int(s.substr(i+1,1) in ["+","-"])
		var end := _digits_end(s,j)
		if end > j:
			i = end
	var text := s.substr(start,i-start)
	return {"value":Format.real(text) if spend(Format.real_work(text.to_lower())) else 0.0,"end":i}


## Zbytek čísla 0x1.8p3 od místa i. Prázdný slovník = za 0x žádná číslice není.
func _hexa_real(s: String, i: int) -> Dictionary:
	var start := i
	while i < s.length() and (i & 1023 < 1023 or spend(4096)) and (digit(s.unicode_at(i)) < 16 or (s[i] == "." and not s.substr(start,i-start).contains("."))):
		i += 1
	var digits := s.substr(start,i-start)
	if digits.is_empty() or digits == ".":
		return {}
	var power := ""
	if s.substr(i,1).to_lower() == "p":
		var j := i+1+int(s.substr(i+1,1) in ["+","-"])
		var end := _digits_end(s,j)
		if end > j:
			power = s.substr(i+1,end-i-1)
			i = end
	spend(4*(i-start))
	return {"value":Format.hexa(digits,Format.power_of(power)),"end":i}


## Kde končí desítkové číslice od místa i. Dlouhé číslo stojí kroky.
func _digits_end(s: String, i: int) -> int:
	while i < s.length() and (i & 1023 < 1023 or spend(4096)) and s[i] >= "0" and s[i] <= "9":
		i += 1
	return i
