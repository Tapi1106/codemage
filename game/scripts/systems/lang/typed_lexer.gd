extends RefCounted
## Lexikální analýza. Interpolace uchová původní pozice i uvnitř výrazu.

const TOKEN := r"""(?s)\G(?:\s+|//[^\n]*|/\*.*?\*/|[\p{L}_][\p{L}\d_]*|0[xX][a-fA-F0-9_]+[lL]?|0[bB][01_]+[lL]?|(?:\d[\d_]*(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?[lLdDfFmM]?|\.{2,3}|\?\?=|"{3}.*?"{3}|@"(?:""|[^"])*"|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\+\+|--|=>|->|::|\?\?|\?\.|&&|\|\||[-+*/%!=<>&|^]=|.)"""
var lexer := RegEx.create_from_string(TOKEN)
var tokens: Array[Dictionary] = []
var index := 0
var bad := false
var java := false
var rt: RefCounted
var depth := 0


func fail(t: Dictionary, cs: String, en: String, hc := "Zkontroluj zápis na označeném místě.", he := "Check the syntax here.") -> void:
	if not bad:
		rt.report(t.l, t.c, t.s.length(), "syntax", cs, en, hc, he)
	bad = true


func lex(code: String, line := 1, col := 1, inner := false) -> void:
	var pos := 0
	while pos < code.length() and not bad:
		var found := lexer.search(code, pos)
		var t := {"s": "", "l": line, "c": col}
		if not found or found.get_end() <= pos:
			fail(t, "Neznámý znak.", "Unknown character.")
			break
		var s := found.get_string()
		var next := found.get_end()
		if s.begins_with('"') and not java and not tokens.is_empty() and tokens.back().s == "$":
			next = interpolation_end(code,pos)
			s = code.substr(pos,next-pos)
		t.s = s
		if s.begins_with('"""'):
			var lines := s.substr(3,s.length()-6).split("\n")
			if lines.size() > 1:
				var indent := lines[-1]
				lines.remove_at(0)
				for i in lines.size():
					lines[i] = lines[i].trim_prefix(indent)
				if not java:
					lines.resize(lines.size()-1)
			var body := "\n".join(lines)
			t.s = '"' + (body if java else body.c_escape()) + '"'
		elif not java and s.begins_with('@"'):
			t.raw = s.substr(2,s.length()-3).replace('""','"')
			t.s = '""'
		if s in ["\"", "'"] or (s == "/" and code.substr(pos, 2) == "/*"):
			fail(t, "Chybí konec textu nebo komentáře.", "Close the string or comment.")
		elif not s.strip_edges().is_empty() and not s.begins_with("//") and not s.begins_with("/*"):
			if s.begins_with("\"") and not tokens.is_empty() and tokens.back().s == "$" and not java and not inner:
				interpolate(s, line, col)
			else:
				tokens.append(t)
		pos = next
		line += s.count("\n")
		col = col + s.length() if not "\n" in s else s.length() - s.rfind("\n")
	if not inner:
		tokens.append({"s": "", "l": line, "c": col})


func interpolation_end(code: String,pos: int) -> int:
	var i := pos+1
	var braces := 0
	var quoted := false
	while i < code.length():
		if code[i] == "\\" or (braces == 0 and code.substr(i,2) in ["{{","}}"]):
			i += 2
			continue
		if code[i] == '"':
			if braces == 0:
				return i+1
			quoted = not quoted
		elif not quoted:
			if code[i] == "{":
				braces += 1
			elif code[i] == "}":
				braces -= 1
		i += 1
	fail(here(),"Chybí konec textu.","Unterminated string.")
	return code.length()


func interpolate(s: String, line: int, col: int) -> void:
	var start := 1
	var i := 1
	while i < s.length() - 1 and not bad:
		if s.substr(i, 2) in ["{{", "}}"]:
			i += 2
			continue
		if s[i] == "{":
			var end := s.find("}", i + 1)
			if end == -1:
				fail(tokens.back(), "Doplň }.", "Add }.")
				return
			tokens.append({"s": '"' + s.substr(start, i - start).replace("{{", "{").replace("}}", "}") + '"', "l": line, "c": col + start})
			tokens.append({"s": "{", "l": line, "c": col + i})
			lex(s.substr(i + 1, end - i - 1), line, col + i + 1, true)
			tokens.append({"s": "}", "l": line, "c": col + end})
			i = end
			start = i + 1
		i += 1
	tokens.append({"s": '"' + s.substr(start, s.length() - start - 1).replace("{{", "{").replace("}}", "}") + '"', "l": line, "c": col + start})
	tokens.append({"s": "$end", "l": line, "c": col + i})


func here(offset := 0) -> Dictionary:
	return tokens[clampi(index + offset, 0, tokens.size() - 1)]


func peek(offset := 0) -> String:
	return "" if bad else here(offset).s


func take() -> String:
	var s := peek()
	index += 1
	return s


func eat(s: String) -> bool:
	if bad or peek() != s:
		return false
	index += 1
	return true


func need(s: String) -> void:
	if not eat(s):
		var t := here()
		if s == ";" and index > 0 and here(-1).l < t.l:
			t = here(-1).duplicate()
			t.c += t.s.length()
			t.s = ""
		fail(t, "Chybí „%s“." % s, "Missing '%s'." % s, "Doplň %s." % s, "Add %s." % s)


func ident() -> String:
	var s := peek()
	if not s.is_valid_unicode_identifier() or s in ["if", "else", "return", "for", "while", "true", "false", "null", "new", "throw", "break", "continue", "switch", "case"]:
		fail(here(), "Chybí název.", "Expected a name.")
		return ""
	return take()


func descend() -> bool:
	depth += 1
	if depth > 64:
		fail(here(), "Příliš hluboké vnoření.", "Nesting is too deep.", "Rozděl kód do funkcí.", "Split the code into functions.")
	return not bad
