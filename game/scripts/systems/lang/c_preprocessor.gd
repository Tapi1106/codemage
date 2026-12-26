extends "res://scripts/systems/lang/c_lexer.gd"
## Direktivy a makra. Z textu programu udělá řadu slov bez maker, na které už pracuje překladač.
## Slovo z makra nese řádek a sloupec místa, kde ho hráč použil, takže tam ukazují i chyby.

const Files := preload("res://scripts/systems/lang/source_files.gd")
const MAX_INCLUDES := 40
const MAX_MACROS := 2000
const MAX_TEXT := 65536           ## nejdelší slovo, které smí makro slepit
const PREDEFINED := {"__STDC__":{"text":"1"},"__STDC_VERSION__":{"text":"201710L"},"__STDC_HOSTED__":{"text":"1"},
	"__DATE__":{"text":'"Jan  1 2026"'},"__TIME__":{"text":'"12:00:00"'}}
var headers := {}                 ## vložená hlavička a její řádek
var macros := PREDEFINED.duplicate()
var _line_shift := 0              ## o kolik čísla řádků posunul #line
var _groups := []                 ## otevřené #if: {"on", "taken", "outer", "else", "token"}
var _expansions := 0
var _own_headers := {}            ## hlavičky projektu: jméno -> Files.Part
var _done_headers := {}           ## už vložené v kterémkoli souboru
var _seen_headers := {}           ## vložené v právě čteném souboru .c
var _local_macros := {}           ## makra souboru .c -> předchozí podoba nebo null
var _including := 0
var _unsigned := false            ## poslední hodnota v podmínce #if byla bez znaménka


func preprocess(source: String) -> void:
	# Hru má každý program připravenou, i bez #include "codemage.h".
	headers["codemage.h"] = 0
	if source.contains("// ===== soubor: "):
		_project(source)
	else:
		_read(scan_tokens(source))
	if tokens.size() > MAX_TOKENS:
		_too_long(tokens.back())
	var lines := source.trim_suffix("\n").count("\n")+1
	tokens.append({"s":"","k":MARK,"line":lines,"col":source.length()-source.rfind("\n")})


## Soubory .c se přeloží za sebou jako jeden program. Hlavička se vloží jen poprvé, v dalším souboru už její deklarace
## platí. Makra ze souboru .c končí s ním a stejně pojmenované static funkce ve dvou souborech se rozliší.
func _project(source: String) -> void:
	var files := Files.parts(source,"main.c")
	bad = not Files.sound(rt,files,"main.c")
	for part in files:
		if part.name.get_extension() == "h":
			_own_headers[part.name] = part
	var private := {}
	for part in files:
		if bad:
			return
		if part.name.get_extension() == "h":
			continue
		var from := tokens.size()
		_seen_headers = {}
		_local_macros = {}
		_read(scan_tokens(part.text))
		for name in _local_macros:
			if _local_macros[name] == null:
				macros.erase(name)
			else:
				macros[name] = _local_macros[name]
		_separate(from,part.name.get_basename(),private)


## Jména static z jiného souboru dostanou jeho příponu.
func _separate(from: int, file: String, private: Dictionary) -> void:
	var own := {}
	var level := 0
	for i in range(from,tokens.size()):
		var s: String = tokens[i].s
		if level == 0 and s == "static":
			var j := i+1
			while j+1 < tokens.size() and tokens[j+1].s not in ["(","=",";","["]:
				j += 1
			if tokens[j].k == WORD:
				own[tokens[j].s] = true
		level += int(s in ["{","("])-int(s in ["}",")"])
	for i in range(from,tokens.size()):
		var token: Dictionary = tokens[i]
		if token.k == WORD and own.has(token.s) and private.has(token.s) and tokens[i-1].s not in [".","->"]:
			tokens[i] = token.merged({"s":token.s+"__"+file},true)
	private.merge(own)


func _read(input: Array) -> void:
	var groups := _groups
	_groups = []
	var i := 0
	while i < input.size() and not bad:
		var j := i+1
		if input[i].start and input[i].s == "#":
			while j < input.size() and not input[j].start:
				j += 1
			_directive(input.slice(i,j))
		else:
			while j < input.size() and not (input[j].start and input[j].s == "#"):
				j += 1
			if _active():
				tokens.append_array(expand(input.slice(i,j)))
		i = j
	if _groups:
		error(_groups.back().token,"Chybí #endif.","Missing #endif.")
	_groups = groups


func _too_long(token: Dictionary) -> void:
	error(token,"Po rozvinutí maker je program moc dlouhý.","The expanded program is too long.")


func _active() -> bool:
	return _groups.is_empty() or _groups.back().on


# ---------------------------------------------------------------- direktivy

func _directive(d: Array) -> void:
	if d.size() == 1:
		return
	var name: String = d[1].s
	match name:
		"if","ifdef","ifndef":
			var on := false
			if _active():
				on = _condition(d.slice(2),d[1]) if name == "if" else (_macro_name(d) in macros) == (name == "ifdef")
			_groups.append({"on":on,"taken":on,"outer":_active(),"else":false,"token":d[0]})
			return
		"elif","else","endif":
			if _groups.is_empty():
				error(d[1],"#%s nemá žádné #if." % name,"#%s without #if." % name)
				return
			var group: Dictionary = _groups.back()
			if name == "endif":
				_groups.pop_back()
				return
			if group.else:
				error(d[1],"Po #else může být jen #endif.","Only #endif can follow #else.")
			group.else = name == "else"
			group.on = false
			if group.outer and not group.taken:
				# Podmínka #elif už patří mimo přeskočenou část.
				group.on = name == "else" or _condition(d.slice(2),d[1])
				group.taken = group.on
			return
	if not _active():
		return
	match name:
		"include": _include(d)
		"define": _define(d)
		"undef":
			_note_macro(_macro_name(d))
			macros.erase(_macro_name(d))
		"error": error(d[1],"#error: "+_join(d.slice(2)),"#error: "+_join(d.slice(2)))
		"warning": warn(d[1],"#warning: "+_join(d.slice(2)),"#warning: "+_join(d.slice(2)))
		"line":
			if d.size() < 3 or not d[2].s.is_valid_int():
				error(d[1],"Za #line napiš číslo řádku.","Write a line number after #line.")
			else:
				_line_shift = d[2].s.to_int()-d[1].line-1
		"pragma": pass
		_: error(d[1],"Neznámá direktiva #%s." % name,"Unknown directive #%s." % name,
			"Použij #include, #define nebo #if.","Use #include, #define or #if.")


func _macro_name(d: Array) -> String:
	if d.size() < 3 or d[2].k != WORD:
		error(d[1],"Za #%s napiš jméno makra." % d[1].s,"Write a macro name after #%s." % d[1].s)
		return ""
	return d[2].s


func _include(d: Array) -> void:
	if d.size() < 3:
		error(d[1],"Za #include napiš hlavičku.","Write a header after #include.")
		return
	var header := ""
	var end := 3
	if d[2].s == "<":
		while end < d.size() and d[end].s != ">":
			header += d[end].s
			end += 1
		end += 1
		if end > d.size():
			error(d[2],"Za jménem hlavičky chybí >.","Missing > after the header name.")
			return
	elif d[2].k == TEXT:
		header = d[2].s.trim_prefix('"').trim_suffix('"')
	else:
		error(d[2],"Hlavičku napiš jako <stdio.h>.","Write the header as <stdio.h>.")
		return
	if end < d.size():
		warn(d[end],"Text za #include překladač přeskočí.","Extra text after #include is ignored.","Smaž ho.","Delete it.")
	if _own_headers.has(header) and d[2].k == TEXT:
		_include_own(header,d[2])
		return
	if header not in Headers.FUNCTIONS and _own_headers:
		error(d[2],"Hlavička %s v projektu není." % header,"The project has no header %s." % header,
			"Vlastní hlavičky: %s. Piš je do uvozovek." % ", ".join(_own_headers.keys()),"Your headers: %s. Write them in quotes." % ", ".join(_own_headers.keys()),"header")
		return
	if header not in Headers.FUNCTIONS:
		error(d[2],"Neznámá hlavička %s." % header,"Unknown header %s." % header,"","","header")
		return
	for h in [header]+Headers.NESTED.get(header,[]):
		if not headers.get(h,0):
			headers[h] = d[2].line
			for key in Headers.MACROS.get(h,{}):
				if key not in macros:
					macros[key] = {"text":Headers.MACROS[h][key]}


func _include_own(header: String, token: Dictionary) -> void:
	var again := _seen_headers.has(header)
	if _done_headers.has(header) and not again:
		_seen_headers[header] = true
		return
	_seen_headers[header] = true
	_done_headers[header] = true
	if _including >= MAX_INCLUDES:
		error(token,"Hlavička %s vkládá sama sebe." % header,"The header %s includes itself." % header,
			"Dej na její začátek #ifndef a #define, na konec #endif.","Start it with #ifndef and #define, and end it with #endif.")
		return
	_including += 1
	_read(scan_tokens(_own_headers[header].text))
	_including -= 1


func _define(d: Array) -> void:
	var name := _macro_name(d)
	if bad:
		return
	if name == "defined":
		error(d[2],"Jméno defined nejde předefinovat.","The name defined cannot be a macro.")
		return
	var macro := {"body":d.slice(3)}
	if d.size() > 3 and d[3].s == "(" and not d[3].space:
		macro.params = []
		var i := 4
		while i < d.size() and d[i].s != ")":
			if d[i].s == "...":
				macro.variadic = true
				macro.params.append("__VA_ARGS__")
			elif d[i].k == WORD and d[i].s not in macro.params and not macro.has("variadic"):
				macro.params.append(d[i].s)
			else:
				error(d[i],"Zkontroluj parametry makra.","Check the macro parameters.")
				return
			i += 1
			if i < d.size() and d[i].s == ",":
				i += 1
				if i < d.size() and d[i].s != ")":
					continue
			if i >= d.size() or d[i].s != ")":
				error(d[mini(i,d.size()-1)],"V parametrech makra chybí čárka nebo závorka.","Missing comma or parenthesis in macro parameters.")
				return
		if i >= d.size():
			error(d[3],"Chybí „)“.","Missing ')'.")
			return
		macro.body = d.slice(i+1)
	var body: Array = macro.body
	if body and (body[0].s == "##" or body.back().s == "##"):
		error(d[2],"## musí stát mezi dvěma slovy.","## must stand between two tokens.")
		return
	if macro.has("params"):
		for i in body.size():
			if body[i].s == "#" and (i+1 >= body.size() or body[i+1].s not in macro.params):
				error(body[i],"Za # v makru patří jméno parametru.","# must be followed by a macro parameter.")
				return
	var old: Dictionary = macros.get(name,{})
	if old and not old.has("text") and (_join(old.body) != _join(body) or old.get("params") != macro.get("params")):
		warn(d[2],"Makro %s měníš. Nejdřív ho zruš pomocí #undef." % name,"Macro %s is redefined. Use #undef first." % name)
	_note_macro(name)
	macros[name] = macro


## Makro ze souboru .c přestane platit na jeho konci.
func _note_macro(name: String) -> void:
	if _own_headers and not _including and not _local_macros.has(name):
		_local_macros[name] = macros.get(name)


## Text slov tak, jak je hráč napsal: mezery se zachovají jako jedna.
func _join(words: Array) -> String:
	var s := ""
	for w in words:
		s += (" " if s and w.space else "")+w.s
	return s


# ---------------------------------------------------------------- podmínky #if

func _condition(words: Array, token: Dictionary) -> bool:
	if words.is_empty():
		error(token,"Doplň podmínku.","Add a condition.")
		return false
	var plain_words := []
	var i := 0
	while i < words.size():
		if words[i].s != "defined":
			plain_words.append(words[i])
			i += 1
			continue
		var open: bool = i+1 < words.size() and words[i+1].s == "("
		var at_name := i+1+int(open)
		if at_name >= words.size() or words[at_name].k != WORD or (open and (at_name+1 >= words.size() or words[at_name+1].s != ")")):
			error(words[i],"Napiš defined(JMENO).","Write defined(NAME).")
			return false
		var value := words[i].duplicate() as Dictionary
		value.merge({"s":str(int(words[at_name].s in macros)),"k":NUMBER},true)
		plain_words.append(value)
		i = at_name+1+int(open)
	var rest := expand(plain_words)
	if bad:
		return false
	rest.reverse()
	var value := _if_value(rest,0,token)
	if rest:
		error(rest.back(),"Podmínku #if nejde přečíst.","Cannot read the #if condition.")
	return value != 0


const IF_PRIORITY := {"?":1,"||":2,"&&":3,"|":4,"^":5,"&":6,"==":7,"!=":7,"<":8,">":8,"<=":8,">=":8,"<<":9,">>":9,"+":10,"-":10,"*":11,"/":11,"%":11}


## Hodnoty mají 64 bitů. live = false u části, na kterou podle && || ?: nedojde, v té se smí dělit i nulou.
func _if_value(rest: Array, minimum: int, token: Dictionary, live := true) -> int:
	depth += 1
	if depth > MAX_NESTING:
		error(token,"Podmínka #if je příliš složitá.","The #if condition is too complex.")
		return 0
	var a := _if_atom(rest,token,live)
	var unsigned := _unsigned
	while not bad and rest and IF_PRIORITY.get(rest.back().s,0) > minimum:
		var op: Dictionary = rest.pop_back()
		if op.s == "?":
			var yes := _if_value(rest,0,token,live and a != 0)
			unsigned = _unsigned
			if not rest or rest.pop_back().s != ":":
				error(op,"Chybí „:“.","Missing ':'.")
			var no := _if_value(rest,0,token,live and a == 0)
			unsigned = unsigned or _unsigned
			a = yes if a else no
			continue
		var on: bool = live and not (op.s == "&&" and a == 0) and not (op.s == "||" and a != 0)
		var b := _if_value(rest,IF_PRIORITY[op.s],token,on)
		if op.s in ["/","%"] and b == 0:
			if on:
				error(op,"V podmínce #if dělíš nulou.","Division by zero in #if.")
			b = 1
		var both := unsigned or _unsigned
		a = _if_apply(op.s,a,b,unsigned if op.s in ["<<",">>"] else both)
		unsigned = (unsigned if op.s in ["<<",">>"] else both) and IF_PRIORITY[op.s] not in [2,3,7,8]
	depth -= 1
	_unsigned = unsigned
	return a


static func _if_apply(op: String, a: int, b: int, unsigned: bool) -> int:
	match op:
		"||": return int(a or b)
		"&&": return int(a and b)
		"|": return a | b
		"^": return a ^ b
		"&": return a & b
		"==": return int(a == b)
		"!=": return int(a != b)
		"+": return a+b
		"-": return a-b
		"*": return a*b
		"/": return unsigned_div(a,b) if unsigned else signed_div(a,b)
		"%": return a-b*(unsigned_div(a,b) if unsigned else signed_div(a,b))
		"<<",">>":
			if b < 0:
				op = "<<" if op == ">>" else ">>"
				b = -b if b > -64 else 64
			if b > 63:
				return -1 if op == ">>" and a < 0 and not unsigned else 0
			if op == "<<":
				return a << b
			return (a >> b) & (0x7fffffffffffffff >> (b-1)) if unsigned and b else a >> b
	if unsigned:
		a ^= 1 << 63
		b ^= 1 << 63
	return int(a < b) if op == "<" else (int(a > b) if op == ">" else (int(a <= b) if op == "<=" else int(a >= b)))


func _if_atom(rest: Array, token: Dictionary, live: bool) -> int:
	_unsigned = false
	if rest.is_empty():
		error(token,"V podmínce #if chybí hodnota.","Missing value in the #if condition.")
		return 0
	var w: Dictionary = rest.pop_back()
	match w.k:
		WORD: return 0
		NUMBER:
			var v: int = whole_number(w).get("v",0)
			_unsigned = v < 0 or (w.s.to_lower().contains("u"))
			return v
		LETTER:
			var bytes := unescape(w)
			return fit(bytes[0],"char") if bytes else 0
	match w.s:
		"(":
			var v := _if_value(rest,0,token,live)
			if not rest or rest.pop_back().s != ")":
				error(w,"Chybí „)“.","Missing ')'.")
			return v
		"!","-","+","~":
			var v := _if_value(rest,11,token,live)
			_unsigned = _unsigned and w.s != "!"
			return {"!":int(not v),"-":-v,"+":v,"~":~v}[w.s]
	error(w,"Podmínku #if nejde přečíst.","Cannot read the #if condition.")
	return 0


# ---------------------------------------------------------------- makra

func _body(name: String) -> Array:
	var macro: Dictionary = macros[name]
	if not macro.has("body"):
		macro = {"body":scan_tokens(macro.text)}
		macros[name] = macro
		if name.ends_with("_C"):
			macro.params = ["c"]
	return macro.body


## Rozvine makra. Jméno, které vzniklo rozvinutím sebe sama, už se znovu nerozvíjí.
func expand(words: Array, use := {"s":"#","line":1,"col":1}) -> Array:
	var out := []
	var rest := words.duplicate()
	rest.reverse()
	depth += 1
	if depth > MAX_NESTING:
		error(words[0] if words else use,"Makra jsou příliš vnořená.","The macros are nested too deeply.")
	while rest and not bad:
		var w: Dictionary = rest.pop_back()
		if w.k != WORD or (not w.s in macros and w.s not in ["__LINE__","__FILE__"]) or (w.has("hide") and w.s in w.hide):
			out.append(w)
			if out.size() > MAX_TOKENS:
				_too_long(w)
			continue
		if w.s not in macros:
			out.append(_made('"program.c"' if w.s == "__FILE__" else str(w.line+_line_shift),TEXT if w.s == "__FILE__" else NUMBER,w,w.space))
			continue
		var name: String = w.s
		var body := _body(name)
		var macro: Dictionary = macros[name]
		@warning_ignore("integer_division")
		if not toil(2+w.get("hide",{}).size()/16,w):
			break
		var hide: Dictionary = w.get("hide",{}).duplicate()
		var values := {}
		if macro.has("params"):
			if rest.is_empty() or rest.back().s != "(":
				out.append(w)
				continue
			var args := _arguments(rest,macro,w)
			if bad:
				break
			values = args
		hide[name] = true
		_expansions += 1
		if _expansions > MAX_MACROS*10:
			_too_long(w)
			break
		var made := _substitute(body,values,w,hide)
		if made.size()+rest.size() > MAX_TOKENS*2:
			_too_long(w)
			break
		for i in range(made.size()-1,-1,-1):
			rest.append(made[i])
	depth -= 1
	return out


func _made(s: String, kind: int, use: Dictionary, space: bool, hide := {}) -> Dictionary:
	return {"s":s,"k":kind,"line":use.line,"col":use.col,"space":space,"start":false,"macro":use.get("macro",use.s),"hide":hide}


func _arguments(rest: Array, macro: Dictionary, use: Dictionary) -> Dictionary:
	rest.pop_back()
	var args := [[]]
	var level := 0
	var closed := false
	while rest:
		var w: Dictionary = rest.pop_back()
		if w.s == ")" and level == 0:
			closed = true
			break
		if w.s == "(":
			level += 1
		elif w.s == ")":
			level -= 1
		if w.s == "," and level == 0 and not (macro.has("variadic") and args.size() >= macro.params.size()):
			args.append([])
		else:
			args.back().append(w)
		if not toil(1,use):
			return {}
	var count: int = macro.params.size()
	if not closed:
		error(use,"Volání makra %s nemá „)“." % use.s,"The use of macro %s has no ')'." % use.s)
		return {}
	if count == 0 and args.size() == 1 and args[0].is_empty():
		return {}
	if macro.has("variadic") and args.size() == count-1:
		args.append([])
	if args.size() != count:
		error(use,"Makro %s čeká hodnot: %d." % [use.s,count],"Macro %s expects %d arguments." % [use.s,count])
		return {}
	var values := {}
	for i in count:
		values[macro.params[i]] = {"raw":args[i]}
	return values


func _substitute(body: Array, values: Dictionary, use: Dictionary, hide: Dictionary) -> Array:
	var out := []
	var i := 0
	while i < body.size() and toil(1,use):
		var w: Dictionary = body[i]
		var part := []
		var paste: bool = i > 0 and body[i-1].s == "##"
		if w.s == "##":
			i += 1
			continue
		if w.s == "#" and i+1 < body.size() and body[i+1].s in values:
			i += 1
			part = [_made('"'+_quote(values[body[i].s].raw,use)+'"',TEXT,use,w.space)]
		elif w.k == WORD and w.s in values:
			var value: Dictionary = values[w.s]
			if paste or (i+1 < body.size() and body[i+1].s == "##"):
				part = value.raw
			else:
				if not value.has("full"):
					value.full = expand(value.raw,use)
				part = value.full
			@warning_ignore("integer_division")
			if not toil(part.size()*(1+hide.size()/8),use):
				break
			part = part.map(func(p): return _moved(p,use,hide))
			if part:
				part[0].space = w.space
		else:
			part = [_made(w.s,w.k,use,w.space,hide)]
		if paste:
			# GNU: čárka před prázdnými __VA_ARGS__ zmizí.
			if out and out.back().s == "," and w.s == "__VA_ARGS__":
				if values[w.s].raw.is_empty():
					out.pop_back()
			elif out and part:
				var left: Dictionary = out.pop_back()
				if left.s.length()+part[0].s.length() > MAX_TEXT:
					_too_long(use)
					break
				@warning_ignore("integer_division")
				toil(1+left.s.length()/16,use)
				var words := scan_tokens(left.s+part[0].s)
				if words.size() != 1:
					error(use,"Spojení %s a %s nedá platné slovo." % [left.s,part[0].s],"Pasting %s and %s does not give a valid token." % [left.s,part[0].s])
					break
				out.append(_made(words[0].s,words[0].k,use,left.space,hide))
				part = part.slice(1)
		elif i+1 < body.size() and body[i+1].s == "##" and part.is_empty():
			part = [_made("",MARK,use,false,hide)]
		out.append_array(part)
		if out.size() > MAX_TOKENS:
			_too_long(use)
		i += 1
	return out.filter(func(p): return p.s != "")


func _moved(w: Dictionary, use: Dictionary, hide: Dictionary) -> Dictionary:
	var all: Dictionary = hide.duplicate()
	all.merge(w.get("hide",{}))
	var made := _made(w.s,w.k,use,w.space,all)
	# Hodnota, kterou napsal hráč, ukazuje na své vlastní místo.
	if not w.has("macro") and not use.has("macro"):
		made.merge({"line":w.line,"col":w.col},true)
		made.erase("macro")
	return made


func _quote(words: Array, use: Dictionary) -> String:
	var s := ""
	for w in words:
		var text: String = w.s
		if w.k in [TEXT,LETTER]:
			text = text.replace("\\","\\\\").replace('"','\\"')
		s += (" " if s and w.space else "")+text
		if s.length() > MAX_TEXT:
			_too_long(use)
			break
	@warning_ignore("integer_division")
	toil(words.size()+s.length()/16,use)
	return s


# ---------------------------------------------------------------- celá čísla

## Hodnota a typ celého čísla. Volá se i z podmínek #if.
func whole_number(token: Dictionary) -> Dictionary:
	var s: String = token.s.to_lower()
	var base := 10
	var digits := s
	if s.begins_with("0x"):
		base = 16
		digits = s.substr(2)
	elif s.begins_with("0b"):
		base = 2
		digits = s.substr(2)
	elif s.begins_with("0"):
		base = 8
	var end := digits.length()
	while end > 0 and digits[end-1] in "ul":
		end -= 1
	var suffix := digits.substr(end)
	digits = digits.left(end)
	if not suffix in ["","u","l","ll","ul","lu","ull","llu"] or digits.is_empty():
		error(token,"Číslo %s nejde přečíst." % token.s,"Cannot read the number %s." % token.s)
		return {}
	var n := 0
	for c in digits:
		var digit := "0123456789abcdef".find(c)
		if digit < 0 or digit >= base:
			if base == 8 and digit >= 0:
				error(token,"Číslo s nulou na začátku je osmičkové, číslice %s v něm není." % c,"A number starting with 0 is octal, it cannot contain %s." % c,
					"Smaž počáteční nulu.","Remove the leading zero.")
			else:
				error(token,"Číslo %s nejde přečíst." % token.s,"Cannot read the number %s." % token.s,
					"Jméno nesmí začínat číslicí.","A name cannot start with a digit.")
			return {}
		@warning_ignore("integer_division")
		if n < 0 or n > (0x7fffffffffffffff/base)*2+1 or (base == 10 and (n > 1844674407370955161 or (n == 1844674407370955161 and digit > 5))):
			if base == 10 or n < 0 or (n >> (64-(4 if base == 16 else (3 if base == 8 else 1)))) != 0:
				error(token,"Číslo je příliš velké.","The number is too large.")
				return {}
		n = n*base+digit
	var unsigned := suffix.contains("u")
	var t := "ll" if suffix.contains("ll") else ("long" if suffix.contains("l") else "int")
	if n < 0:
		if not unsigned and base == 10:
			error(token,"Číslo se nevejde do long long.","The number does not fit in long long.")
		unsigned = true
		if t == "int":
			t = "long"
	elif t == "int" and n > 2147483647:
		if (unsigned or base != 10) and n <= 4294967295:
			unsigned = true
		else:
			t = "long"
	return {"v":n,"t":("u" if unsigned else "")+t}
