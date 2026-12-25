extends "res://scripts/systems/lang/c_types.gd"
## Rozklad textu na slova a posun po nich.

const RESERVED := ["if","else","while","do","for","switch","case","default","break","continue",
	"return","sizeof","struct","enum","union","static","typedef","const","int","char","short","long",
	"double","float","void","unsigned","signed","goto","extern","auto","volatile","register","restrict","inline",
	"_Bool","_Noreturn","_Static_assert","_Alignof","_Alignas","_Generic","_Atomic","_Complex","_Thread_local"]
enum {MARK, WORD, NUMBER, TEXT, LETTER}
const MAX_TOKENS := 20000
const MAX_EFFORT := 100000        ## makra, rozsahy, návěští a dlouhá čísla: práce, která neroste s délkou programu
const MAX_NESTING := 100          ## vnořené bloky, závorky a inicializátory

static var _pattern := RegEx.create_from_string(
	r"""(?s)/\*.*?(?:\*/|\z)|//[^\n]*|\n|[ \t\r\f\v]+|[\p{L}_$][\p{L}\p{N}_$]*|\.?\d(?:[eEpP][+-]|[\w.])*|"(?:\\.|[^"\\\n])*(?:"|(?=\n|\z))|'(?:\\.|[^'\\\n])*(?:'|(?=\n|\z))|\.\.\.|>>=|<<=|##|&&|\|\||->|\+\+|--|<<|>>|[=<>!+*/%&|^-]=|.""")
static var _splice := RegEx.create_from_string(r"\\[ \t\r]*\n")
var effort := 0
var tokens := []
var at := 0
var bad := false
var depth := 0


## Započítá práci, která neroste s délkou programu. false = je jí moc a překlad končí.
func toil(n: int, token: Dictionary) -> bool:
	effort += n
	if effort > MAX_EFFORT:
		error(token,"Překlad programu je příliš náročný. Zjednoduš ho.","The program is too demanding to compile. Simplify it.")
	return not bad


## Hlásí se jen první chyba překladu, další bývají její následek.
func error(token: Dictionary, cs: String, en: String, hint := "", tip := "", code := "syntax") -> void:
	if bad:
		return
	bad = true
	if token.has("macro"):
		cs += " (v makru %s)" % token.macro
		en += " (in macro %s)" % token.macro
	rt.report(token.line,token.col,_length(token),code,cs,en,hint,tip)


## Upozornění nechávají v seznamu vždy místo pro chybu.
func warn(token: Dictionary, cs: String, en: String, hint := "", tip := "", code := "warning") -> void:
	if not bad and rt._diagnostics.size() < rt.MAX_DIAGNOSTICS-1:
		rt.report(token.line,token.col,_length(token),code,cs,en,hint,tip,"warning")


static func _length(token: Dictionary) -> int:
	return token.macro.length() if token.has("macro") else token.s.length()


func scan_tokens(source: String) -> Array:
	var out := []
	var line := 1
	var row := 0                  # kde v textu začíná řádek
	var space := false
	var start := true
	# Zpětné lomítko na konci řádku spojí řádky, i uprostřed slova.
	var joints := []
	if source.contains("\\"):
		var removed := 0
		for m in _splice.search_all(source):
			joints.append(m.get_start()-removed)
			removed += m.get_string().length()
		if joints:
			source = _splice.sub(source,"",true)
	var next := 0
	for m in _pattern.search_all(source):
		var s: String = m.get_string()
		var c := s.unicode_at(0)
		var here := m.get_start()
		while next < joints.size() and joints[next] <= here:
			line += 1
			row = maxi(row,joints[next])
			next += 1
		if c <= 32 or (c == 47 and s.length() > 1 and s[1] in "/*"):
			if s.begins_with("/*") and (s.length() < 4 or not s.ends_with("*/")):
				error({"s":"/*","line":line,"col":here-row+1},"Ukonči komentář pomocí */.","End the comment with */.")
			if s.contains("\n"):
				line += s.count("\n")
				row = here+s.rfind("\n")+1
				start = start or c == 10
			space = true
			continue
		var kind := MARK
		if c == 34:
			kind = TEXT
		elif c == 39:
			kind = LETTER
		elif (c >= 48 and c <= 57) or (c == 46 and s.length() > 1 and s[1] != "."):
			kind = NUMBER
		elif c == 95 or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c > 127 or c == 36:
			kind = WORD
		out.append({"s":s,"k":kind,"line":line,"col":here-row+1,"space":space,"start":start})
		space = false
		start = false
		if out.size() > MAX_TOKENS:
			error(out.back(),"Program je příliš dlouhý.","The program is too long.")
			break
	return out


static func ident(s: String) -> bool:
	if s.is_empty() or s in RESERVED:
		return false
	var c := s.unicode_at(0)
	return c == 95 or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c > 127


func tok(i := 0) -> Dictionary:
	return tokens[clampi(at+i,0,tokens.size()-1)]


func peek(i := 0) -> String:
	return "" if bad else tok(i).s


func take() -> Dictionary:
	var token := tok()
	at += 1
	return token


func eat(s: String) -> bool:
	if peek() != s:
		return false
	at += 1
	return true


func expect(s: String) -> void:
	if not eat(s):
		var pos := tok(-1).duplicate()
		pos.col += _length(pos)
		pos.s = s
		pos.erase("macro")
		error(pos, "Chybí „%s“." % s, "Missing '%s'." % s,
			"Doplň „%s“ za předchozí část." % s, "Add '%s' after the previous part." % s)


func enter() -> bool:
	depth += 1
	if depth > MAX_NESTING:
		error(tok(),"Příliš hluboké vnoření. Rozděl kód do funkcí.","Too deeply nested. Split the code into functions.")
	return not bad


func unescape(token: Dictionary) -> PackedByteArray:
	var s: String = token.s
	var bytes := PackedByteArray()
	if s.length() < 2 or not s.ends_with(s[0]):
		error(token,"Ukonči text uvozovkou.","Close the quoted literal.")
		return bytes
	@warning_ignore("integer_division")
	if not toil(s.length() if s.contains("\\") else s.length()/16,token):
		return bytes
	if not s.contains("\\"):
		return s.substr(1,s.length()-2).to_utf8_buffer()
	var i := 1
	const ESC := {"n":10,"r":13,"t":9,"a":7,"b":8,"f":12,"v":11,"e":27,"'":39,'"':34,"\\":92,"?":63}
	while i < s.length()-1:
		var c := s[i]
		i += 1
		if c != "\\":
			bytes.append_array(c.to_utf8_buffer())
		elif i >= s.length()-1:
			error(token,"Chybí konec textu.","Missing closing quote.")
		elif s[i] in ESC:
			bytes.append(ESC[s[i]])
			i += 1
		elif s[i] == "x" or s[i] in "01234567":
			var hex := s[i] == "x"
			i += int(hex)
			var begin := i
			var digits := "0123456789abcdef" if hex else "01234567"
			var n := 0
			while i < s.length()-1 and digits.contains(s[i].to_lower()) and (hex or i-begin < 3):
				n = mini(n*digits.length()+digits.find(s[i].to_lower()),65536)
				i += 1
			if begin == i:
				error(token,"Za \\x patří šestnáctkové číslice.","Write hexadecimal digits after \\x.")
				break
			if n > 255:
				warn(token,"Číslo znaku se nevejde do jednoho bajtu.","The character code does not fit in one byte.")
			bytes.append(n & 255)
		elif s[i] in "uU":
			var length := 4 if s[i] == "u" else 8
			var code := s.substr(i+1,mini(length,s.length()-i-2))
			i += 1+length
			var n := code.hex_to_int() if code.length() == length and code.is_valid_hex_number() else -1
			if n < 0 or n > 0x10ffff or (n >= 0xd800 and n < 0xe000):
				error(token,"Za \\u patří čtyři šestnáctkové číslice znaku, za \\U osm.","Write four hexadecimal digits of a character after \\u, eight after \\U.")
				break
			bytes.append_array(String.chr(n).to_utf8_buffer() if n else PackedByteArray([0]))
		else:
			warn(token,"Neznámá úniková sekvence \\%s." % s[i],"Unknown escape sequence \\%s." % s[i],
				"Zpětné lomítko napiš jako \\\\.","Write a backslash as \\\\.")
	return bytes
