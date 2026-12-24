extends "res://scripts/systems/lang/c_check.gd"
## Čtení typů: základ (int, struct, výčet, vlastní jméno) a deklarátor (hvězdičky, pole, parametry).

const TYPE_WORDS := ["int","long","short","char","double","float","void","signed","unsigned","struct","enum","union","const","volatile","_Bool","_Atomic","_Complex"]
const STORAGE := ["static","extern","typedef","register","auto","inline","_Noreturn","_Thread_local"]
const STORAGE_CLASSES := ["static","extern","typedef","register","auto"]   ## smí být nejvýš jedno
var tags := {}                    ## struct, union a enum: {"t", "level"}
var record_id := 0
var storage := {}                 ## static, extern a další slova z poslední deklarace
var lengths := []                 ## délky polí proměnné délky, které se mají spočítat před deklarací
var variadic := false             ## poslední seznam parametrů končil třemi tečkami
var _in_record := 0               ## čte se tělo struktury, tam smí být poslední pole nulové
var _constant_level := {}         ## v jakém bloku vznikla hodnota výčtu
var _undo := []                   ## [tabulka, jméno, původní hodnota] pro konec bloku


# Doplní potomci.
func expr(_minimum := 2) -> Dictionary:
	return {}


func const_int(_e: Dictionary, _token: Dictionary) -> int:
	return 0


func fold(_e: Dictionary) -> Variant:
	return null


# ---------------------------------------------------------------- platnost jmen

## Změna jména platí do konce bloku.
func remember(table: Dictionary, key: String, value: Variant) -> void:
	if scopes.size() > 1:
		_undo.append([table,key,table.get(key)])
	if value == null:
		table.erase(key)
	else:
		table[key] = value


func open_scope() -> int:
	scopes.append({})
	return _undo.size()


func close_scope(mark: int) -> void:
	scopes.pop_back()
	while _undo.size() > mark:
		var step: Array = _undo.pop_back()
		if step[2] == null:
			step[0].erase(step[1])
		else:
			step[0][step[1]] = step[2]


func bind(d: Dictionary, persistent: bool) -> void:
	if (d.name in scopes.back() or "typedef "+d.name in scopes.back() or _constant_level.get(d.name,0) == scopes.size()
			or (scopes.size() == 1 and not free_name(d.name))):
		error(d.token,"Jméno %s už používáš." % d.name,"Name %s is already in use." % d.name)
	if d.name in aliases:
		remember(aliases,d.name,null)
	if d.name in constants:
		remember(constants,d.name,null)
	d.persistent = persistent
	if persistent:
		d.slot = statics
		statics += 1
	else:
		d.slot = slot
		slot += 1
	scopes.back()[d.name] = d


# ---------------------------------------------------------------- základní typ

func type_start(s: String) -> bool:
	return s in TYPE_WORDS or s in aliases or s in STORAGE


func base_type(allow_storage := false) -> String:
	if not enter():
		return "int"
	var token := tok()
	var constant := false
	var words := []
	var t := ""
	var found := {}
	var stored := ""
	while not bad:
		var s := peek()
		if s in ["const","volatile","restrict","_Atomic"]:
			constant = constant or s == "const"
			at += 1
		elif s in STORAGE:
			if not allow_storage and s != "register":
				error(tok(),"%s sem nepatří." % s,"%s does not belong here." % s)
			if s in STORAGE_CLASSES:
				if stored:
					error(tok(),"Slova %s a %s vedle sebe nepatří." % [stored,s] if stored != s else "Slovo %s je tu dvakrát." % s,
						"%s and %s do not go together." % [stored,s] if stored != s else "Duplicate %s." % s)
				stored = s
			found[s] = tok()
			at += 1
		elif s in ["int","long","short","char","double","float","void","signed","unsigned","_Bool","_Complex"]:
			words.append(s)
			at += 1
		elif t or words:
			break
		elif s in ["struct","union","enum"]:
			t = tag_type(take().s)
		elif s in aliases:
			t = aliases[s]
			if s in Headers.TYPES and Headers.TYPES[s][0] == t:
				require_header(tok(),Headers.TYPES[s].slice(1))
			in_game = in_game or s in GAME_ALIASES or s in GAME_TYPES or s in OPAQUE
			at += 1
		else:
			break
	if words and t:
		error(token,"Zkontroluj typ deklarace.","Check the declaration type.")
	elif words:
		t = _word_type(words,token)
	elif not t:
		if "struct "+peek() in tags:
			error(tok(),"Typ se jmenuje struct %s." % peek(),"The type is called struct %s." % peek(),
				"Napiš struct %s, nebo přidej typedef." % peek(),"Write struct %s or add a typedef." % peek(),"name")
		if ident(peek()) and (ident(peek(1)) or peek(1) == "*"):
			unknown(tok(),aliases.keys())
		error(tok(),"Chybí typ.","Missing type.","Napiš třeba int.","Write int, for example.")
		t = "int"
	storage = found
	depth -= 1
	return qualify(t,token) if constant else t


func _word_type(words: Array, token: Dictionary) -> String:
	var count := func(w): return words.count(w)
	var unsigned: bool = count.call("unsigned") > 0
	for w in ["char","int","short","signed","unsigned","double","float","void","_Bool"]:
		if words.count(w) > 1:
			error(token,"Typ je zadaný dvakrát.","Repeated type.")
	var main := words.filter(func(w): return w not in ["signed","unsigned","long","short","int"])
	var sized: bool = "long" in words or "short" in words or "int" in words or "signed" in words or unsigned
	if (main.size() > 1 or words.count("long") > 2 or ("signed" in words and unsigned) or ("short" in words and "long" in words)
			or "_Complex" in words or (main and sized and main[0] not in ["char","double"])
			or (main == ["char"] and ("int" in words or "short" in words or "long" in words))
			or (main == ["double"] and words != ["long","double"] and words != ["double","long"] and words != ["double"])):
		error(token,"Zkontroluj typ deklarace.","Check the declaration type.")
		return "int"
	if main and main[0] != "char":
		return "bool" if main[0] == "_Bool" else main[0]
	var t := "int"
	if main:
		t = "char"
	elif "short" in words:
		t = "short"
	elif "long" in words:
		t = "ll" if words.count("long") == 2 else "long"
	return ("u" if unsigned else "")+t


func qualify(t: String, token: Dictionary) -> String:
	if t in arrays:
		var part := qualify(sub(t),token)
		if arrays[t].has("vla"):
			return vla_type(part,arrays[t].vla)
		return array_type(part,arrays[t].n,token)
	return t if t in signatures else plain(t)+"!"


func tag_type(kind: String) -> String:
	var name_token := tok()
	var name: String = take().s if ident(peek()) else ""
	var key := kind+" "+name
	if kind == "enum":
		if eat("{"):
			_enumerators()
			remember(tags,key,{"t":"int","level":scopes.size()})
		elif not name:
			error(name_token,"Pojmenuj výčet nebo vypiš jeho hodnoty.","Name the enum or list its values.")
		elif not key in tags:
			unknown(name_token,tags.keys())
		return "int"
	var defines := peek() == "{"
	var declares := defines or peek() == ";"
	if not name or not key in tags or (declares and tags[key].level != scopes.size()):
		record_id += 1
		var t := key if name and not _tag_used(key) else "%s #%d" % [kind,record_id]
		if name:
			nicknames[t] = key
		remember(tags,key,{"t":t,"level":scopes.size()})
	var own: String = tags[key].t
	if not name and not defines:
		error(name_token,"Za %s chybí jméno nebo tělo." % kind,"Missing name or body after %s." % kind)
	if eat("{"):
		if own in records:
			error(name_token,"%s už máš definovaný typ." % name,"%s is already defined." % name)
		_members(own,kind == "union")
	return own


func _tag_used(key: String) -> bool:
	return key in records or nicknames.has(key) or key in GAME_TYPES


func _enumerators() -> void:
	var value := 0
	if peek() == "}":
		error(tok(),"Vypiš hodnoty výčtu.","List the enum values.")
	while peek() and peek() != "}":
		var token := take()
		var name: String = token.s
		if not ident(name) or name in scopes.back() or _constant_level.get(name,0) == scopes.size() or (scopes.size() == 1 and not free_name(name)):
			error(token,"Zadej nové jméno hodnoty.","Give the value a new name.")
		if eat("="):
			value = const_int(expr(3),token)
		if value != fit(value,"int"):
			warn(token,"Hodnota výčtu %s se nevejde do typu int." % name,"The enum value %s does not fit in int." % name)
		remember(aliases,name,null)
		remember(constants,name,value)
		remember(_constant_level,name,scopes.size())
		value += 1
		if not eat(","):
			break
	expect("}")


func _members(own: String, overlay: bool) -> void:
	_in_record += 1
	var members := []
	var names := {}
	while peek() and peek() != "}":
		if eat(";"):
			continue
		var bare_record := peek() in ["struct","union"] and peek(1) == "{"
		var base := base_type()
		if bare_record and peek() == ";" and plain(base) in records:
			members.append({"name":"","t":base})
			for key in records[plain(base)].fields:
				if key in names:
					error(tok(),"Člen %s už struktura má." % key,"Duplicate member %s." % key)
				names[key] = true
			at += 1
			continue
		if eat(";"):
			warn(tok(-1),"Tahle deklarace nic nepojmenovala.","This declaration names nothing.")
			continue
		while not bad:
			var d: Dictionary = {"name":"","t":base,"token":tok()} if peek() == ":" else declarator(base)
			var f := {"name":d.name,"t":d.t}
			if d.name in names:
				error(d.token,"Člen %s už struktura má." % d.name,"Duplicate member %s." % d.name)
			if eat(":"):
				_bit_width(f,d.token)
			elif d.t in signatures or is_vla(d.t):
				error(d.token,"Funkce ani pole proměnné délky do struktury nepatří.","A struct cannot contain functions or variable length arrays.")
			elif not size(d.t) and not (d.t.ends_with("[0]") and size(sub(d.t)) and members and not overlay):
				error(d.token,"Člen %s nemá úplný typ. Pro odkaz na sebe použij ukazatel." % d.name,
					"Member %s has an incomplete type. Use a pointer for self-reference." % d.name)
			elif members and members.back().t.ends_with("[0]"):
				error(d.token,"Pole bez délky musí být poslední člen.","A flexible array must be the last member.")
			names[d.name] = true
			if not d.name:
				names.erase("")
			members.append(f)
			if not eat(","):
				break
		if peek() == "}" and not bad:
			warn(tok(-1),"Za posledním členem chybí „;“.","Missing ; after the last member.")
		else:
			expect(";")
	expect("}")
	_in_record -= 1
	if members.is_empty():
		error(tok(-1),"Struktura potřebuje aspoň jeden člen.","A struct needs at least one member.")
	if bad:
		return
	record(own,members,overlay)
	if size(own) > MAX_BYTES:
		error(tok(-1),"Struktura je příliš velká.","The struct is too large.")


func _bit_width(f: Dictionary, token: Dictionary) -> void:
	var bits := const_int(expr(3),token)
	if not integer(f.t):
		error(token,"Bitové pole musí být celé číslo.","A bit-field must have an integer type.")
	elif bits < 0 or bits > (1 if plain(f.t) == "bool" else size(f.t)*8) or (bits == 0 and f.name):
		error(token,"Bitové pole nemůže mít %d bitů." % bits,"A bit-field cannot have %d bits." % bits)
	f.bits = bits


# ---------------------------------------------------------------- deklarátor

func stars(t: String) -> String:
	while eat("*"):
		t += "*"
		while peek() in ["const","volatile","restrict","_Atomic"]:
			if take().s == "const" and not t.ends_with("!"):
				t += "!"
		if t.length() > 256:
			error(tok(),"Příliš složitý typ.","Type too complex.")
			break
	return t


## Jméno a typ jedné proměnné nebo funkce. U funkce jsou v args její parametry.
func declarator(base: String, optional := false) -> Dictionary:
	if not enter():
		return {"name":"","t":"int","token":tok()}
	var t := stars(base)
	var d := {"name":"","token":tok(),"t":t}
	if peek() == "(" and (peek(1) in ["*","("] or (ident(peek(1)) and not type_start(peek(1)))):
		# Uvnitř závorek je deklarátor, který obaluje to, co stojí za nimi: int (*f)(int).
		var inside := at+1
		var level := 0
		while peek():
			level += int(peek() == "(")-int(peek() == ")")
			at += 1
			if level == 0:
				break
		toil(at-inside,d.token)
		var outer := {}
		var wrapped := _suffix(t,outer,optional)
		var end := at
		at = inside
		d = declarator(wrapped,optional)
		expect(")")
		at = end
		if outer.has("args") and not d.has("args") and d.t == wrapped:
			# int (f)(int a) je totéž co int f(int a).
			d.args = outer.args
			d.variadic = outer.variadic
	else:
		if ident(peek()) and not (optional and peek() in aliases and peek(1) not in [",",")","["]):
			d.name = take().s
		elif not optional:
			error(d.token,"Chybí jméno proměnné nebo funkce.","Missing variable or function name.",
				"Tohle slovo má v C vlastní význam." if d.token.s in RESERVED else "","This word has its own meaning in C." if d.token.s in RESERVED else "")
		d.t = _suffix(t,d,optional)
	depth -= 1
	return d


func _suffix(t: String, d: Dictionary, parameter: bool) -> String:
	if eat("("):
		var open := peek() == ")"
		d.args = parameters()
		d.variadic = variadic
		if plain(t) in signatures or t in arrays:
			error(tok(-1),"Funkce nemůže vracet funkci ani pole.","A function cannot return a function or an array.")
			return "int"
		return signature(plain(t),d.args.map(func(p): return bare(p.t)),variadic,open)
	if peek() != "[" or not enter():
		return t
	var token := take()
	while peek() in ["static","const","volatile","restrict"]:
		at += 1
	var n := 0
	var place := -1
	if parameter and peek() == "*" and peek(1) == "]":
		at += 1
	elif peek() != "]":
		var e := expr()
		if not integer(e.t):
			error(token,"Velikost pole musí být celé číslo.","The array size must be an integer.")
		var v: Variant = fold(e)
		if v == null:
			if scopes.size() < 2:
				error(token,"Velikost pole mimo funkci musí být konstanta.","The size of an array outside functions must be a constant.",
					"Použij #define nebo enum.","Use #define or enum.")
			place = slot
			slot += 1
			lengths.append({"slot":place,"e":e,"line":token.line})
		else:
			n = v
			if n <= 0 and not (n == 0 and _in_record):
				error(token,"Velikost pole musí být kladná.","Array size must be positive.")
	expect("]")
	var elem := _suffix(t,{},parameter)
	depth -= 1
	if elem.ends_with("[0]") or (not size(elem) and not bad):
		error(token,"Prvky pole nemají úplný typ nebo velikost.","The array elements have an incomplete type or size.")
		return "int"
	return vla_type(elem,place,token) if place >= 0 else array_type(elem,n,token)


## Parametry se vážou hned, aby se na ně mohla odkázat délka dalšího parametru: int m[n][n].
func parameters() -> Array:
	var args := []
	variadic = false
	var before := lengths
	lengths = []
	var mark := open_scope()
	if peek() == "void" and peek(1) == ")":
		at += 1
	while peek() and peek() != ")":
		if eat("..."):
			variadic = true
			if args.is_empty():
				error(tok(-1),"Před ... patří aspoň jeden parametr.","At least one parameter must come before ... .")
			break
		var dots := variadic
		if ident(peek()) and not type_start(peek()) and peek(1) in [",",")"]:
			unknown(tok(),aliases.keys())
		var base := base_type()
		var d := declarator(base,true)
		variadic = dots
		if d.t in arrays:
			d.t = sub(d.t)+"*"
		elif d.t in signatures:
			d.t += "*"
		if not size(d.t):
			error(d.token,"Neplatný typ parametru.","Invalid parameter type.")
		if d.name:
			bind(d,false)
		else:
			d.slot = slot
			d.persistent = false
			slot += 1
		args.append(d)
		if not eat(","):
			break
		if peek() == ")":
			error(tok(),"Za čárkou chybí parametr.","Missing parameter after comma.")
	expect(")")
	_parameter_lengths = lengths
	lengths = before
	_parameter_scope = scopes.back()
	close_scope(mark)
	return args


var _parameter_lengths := []
var _parameter_scope := {}
