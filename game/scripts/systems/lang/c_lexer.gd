extends "res://scripts/systems/lang/c_types.gd"

const RESERVED := ["if","else","while","do","for","switch","case","default","break","continue",
	"return","sizeof","struct","enum","union","static","typedef","const","int","char","short","long",
	"double","float","void","unsigned","signed","goto","extern","auto","volatile","register","restrict","inline"]
var tokens := []
var at := 0
var bad := false
var depth := 0
var headers := {"codemage.h":0}
var macros := {}


func error(tok: Dictionary, cs: String, en: String, hint := "", tip := "", code := "syntax") -> void:
	if not bad:
		bad = true
		# Upozornění nesmějí vytlačit chybu ze seznamu.
		if rt._diagnostics.size() >= rt.MAX_DIAGNOSTICS:
			rt._diagnostics.pop_back()
		rt.report(tok.line, tok.col, tok.s.length(), code, cs, en, hint, tip)


func lex(source: String) -> void:
	var pattern := RegEx.new()
	pattern.compile(r"""(?s)/\*.*?(?:\*/|\z)|//[^\n]*|\n|[ \t\r]+|[a-zA-Z_]\w*|0[xX][a-fA-F0-9]+[uUlL]*|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?[uUlLfF]*|"(?:\\.|[^"\\\n])*(?:"|(?=\n|\z))|'(?:\\.|[^'\\\n])*(?:'|(?=\n|\z))|>>=|<<=|&&|\|\||->|\+\+|--|<<|>>|[=<>!+*/%&|^-]=|.""")
	var line := 1
	var col := 1
	var directive := []
	var start := true
	for m in pattern.search_all(source + "\n"):
		var s: String = m.get_string()
		var tok := {"s":s,"line":line,"col":col}
		col += s.length()
		if s.begins_with("/*") and not s.ends_with("*/"):
			error(tok,"Ukonči komentář pomocí */.","End the comment with */.")
		if s.contains("\n"):
			if directive:
				_directive(directive)
				directive = []
			line += s.count("\n")
			col = s.length() - s.rfind("\n")
			start = true
			continue
		if s.strip_edges().is_empty() or s.begins_with("//") or s.begins_with("/*"):
			continue
		if directive or (start and s == "#"):
			directive.append(tok)
		elif macros.has(s):
			for item in macros[s]:
				tokens.append({"s":item,"line":line,"col":tok.col})
		else:
			tokens.append(tok)
		start = false
		if tokens.size() > 20000:
			error(tok, "Po rozvinutí maker je program moc dlouhý.", "The expanded program is too long.")
		if bad:
			break
	tokens.append({"s":"","line":maxi(1,line-1),"col":col})


func _directive(d: Array) -> void:
	if d.size() >= 3 and d[1].s == "include":
		var header: String = d[2].s
		if header == "<" and d.back().s == ">":
			header = ""
			for i in range(3,d.size()-1):
				header += d[i].s
		elif d.size() == 3 and header.begins_with('"') and header.ends_with('"'):
			header = header.substr(1,header.length()-2)
		if header not in LIB:
			error(d[2],"Neznámá hlavička %s." % header,"Unknown header %s." % header)
		elif not headers.has(header):
			headers[header] = d[2].line
	elif d.size() >= 4 and d[1].s == "define" and ident(d[2].s):
		if d[3].s == "(" and d[3].col == d[2].col + d[2].s.length():
			error(d[2],"Použij místo makra s parametry funkci.","Use a function instead of a macro with parameters.")
			return
		var parts := []
		for i in range(3,d.size()):
			var s: String = d[i].s
			if ident(s) and not macros.has(s) and s not in ["true","false","NULL"]:
				error(d[i],"V #define použij jen konstanty.","Use only constants in #define.")
				return
			parts.append_array(macros.get(s,[s]))
			if parts.size() > 128:
				error(d[i],"Zkrať makro.","Shorten the macro.")
				return
		macros[d[2].s] = parts
	else:
		error(d[0],"Použij #include nebo #define pro konstantu.","Use #include or #define for a constant.")


static func ident(s: String) -> bool:
	if s.is_empty() or s in RESERVED:
		return false
	var c := s.unicode_at(0)
	return c == 95 or (c >= 65 and c <= 90) or (c >= 97 and c <= 122)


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
		pos.col += pos.s.length()
		pos.s = s
		error(pos, "Chybí „%s“." % s, "Missing '%s'." % s,
			"Doplň „%s“ za předchozí část." % s, "Add '%s' after the previous part." % s)


func enter() -> bool:
	depth += 1
	if depth > 64:
		error(tok(),"Příliš hluboké vnoření. Rozděl kód do funkcí.","Too deeply nested. Split the code into functions.")
	return not bad


func unescape(token: Dictionary) -> PackedByteArray:
	var s: String = token.s
	var bytes := PackedByteArray()
	if s.length() < 2 or not s.ends_with(s[0]):
		error(token,"Ukonči text uvozovkou.","Close the quoted literal.")
		return bytes
	var i := 1
	const ESC := {"n":10,"r":13,"t":9,"a":7,"b":8,"f":12,"v":11,"'":39,'"':34,"\\":92,"?":63}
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
		else:
			var hex := s[i] == "x"
			i += int(hex)
			var begin := i
			var digits := "0123456789abcdef" if hex else "01234567"
			var n := 0
			while i < s.length()-1 and digits.contains(s[i].to_lower()) and (hex or i-begin < 3):
				n = n * digits.length() + digits.find(s[i].to_lower())
				i += 1
			if begin == i or n < 0 or n > 255:
				error(token,"Neznámá úniková sekvence.","Unknown escape sequence.")
				break
			bytes.append(n)
	return bytes
