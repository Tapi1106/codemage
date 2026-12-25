extends "res://scripts/systems/lang/c_initializers.gd"
## Deklarace, funkce a příkazy. Jména vážeme už při překladu na místa v rámci funkce.

const NEVER_RETURN := ["exit","abort"]
var counts := {}
var code: RefCounted              ## program přeložený na uzly (c_lower.gd)
var _open_blocks := []            ## rozepsané bloky funkce, kvůli návěštím
var _breakable := []              ## cykly a switche kolem právě čteného příkazu
var _gotos := []
var _labels := {}
var _switches := 0
var _most_wide := 0
var _wide := []                   ## platná pole proměnné délky, skočit mezi ně zvenku nejde


func parse(source: String, runtime: RefCounted) -> void:
	rt = runtime
	setup()
	preprocess(source)
	depth = 0
	while peek():
		if not eat(";"):
			declaration(true)
	check_open_calls()
	for name in called:
		if not functions[name].has("body"):
			error(called[name],"Chybí tělo funkce %s." % name,"Missing definition of %s." % name)
	for name in scopes[0]:
		var d: Variant = scopes[0][name]
		if d is Dictionary and d.has("external"):
			error(d.token,"Proměnnou %s nikde nedefinuješ." % name,"The variable %s is not defined anywhere." % name,
				"Napiš ji jednou i bez extern.","Write it once without extern.")
		elif d is Dictionary and d.has("persistent") and d.t.ends_with("[0]"):
			warn(d.token,"Pole %s nemá velikost, dostane jeden prvek." % name,"The array %s has no size, it gets one element." % name,
				"Napiš počet prvků do závorek.","Write the number of elements in the brackets.")
			d.t = array_type(sub(d.t),1,d.token)
	if summons and not bad:
		_check_helper("update",["Familiar*","World*","int*"])
		_check_helper("on_finish",["int*"])
	rt = null


## Funkce, které volá hra: void update(Familiar *f, World *w, int state[]) a void on_finish(int state[]).
func _check_helper(name: String, params: Array) -> void:
	if not name in functions or not functions[name].has("body"):
		return
	var own: Array = functions[name].params.map(func(t): return plain(t))
	if own != params and own != params.map(func(t): return "int!*" if t == "int*" else t):
		var shape := ", ".join(params.map(func(t): return label(t)))
		error(functions[name].token,"Funkce %s pro pomocníka má mít parametry %s." % [name,shape],"The helper function %s needs the parameters %s." % [name,shape],"","","type")


# ---------------------------------------------------------------- deklarace

func declaration(global := false) -> Dictionary:
	var token := tok()
	if global:
		slot = 0
	if peek() == "_Static_assert":
		_static_assert()
		return {"k":"decl","line":token.line,"items":[]}
	var node := {"k":"decl","line":token.line,"items":[]}
	if global and ident(peek()) and not type_start(peek()):
		if peek(1) == "(":
			error(token,"Funkci %s chybí návratový typ." % peek(),"The function %s has no return type." % peek(),
				"Napiš třeba int %s(void)." % peek(),"Write int %s(void), for example." % peek())
		else:
			unknown(token,aliases.keys())
	var base := base_type(true)
	var words := storage
	if words.has("typedef") and words.size() > 1 or (global and (words.has("auto") or words.has("register"))):
		error(token,"Zkontroluj začátek deklarace.","Check the start of the declaration.")
	if eat(";"):
		if not plain(base).begins_with("struct") and not plain(base).begins_with("union") and token.s != "enum":
			warn(token,"Tahle deklarace nic nepojmenovala.","This declaration names nothing.")
		return node
	while not bad:
		var d := declarator(base)
		if words.has("typedef"):
			_type_name(d)
			_keep_lengths(node,node.items.size())
		elif d.t in signatures:
			if _function(d,words,global):
				return node
		else:
			_variable_declaration(d,words,global,node)
		if not eat(","):
			break
	expect(";")
	if global:
		globals.append(node)
	elif node.items:
		rt._statements += 1
	return node


func _static_assert() -> void:
	var token := take()
	expect("(")
	var ok := const_int(expr(3),token)
	var text := ""
	if eat(","):
		text = take().s
	expect(")")
	expect(";")
	if not ok:
		error(token,"static_assert neplatí. "+text,"static_assert failed. "+text)


func _type_name(d: Dictionary) -> void:
	if d.name in scopes.back() or _constant_level.get(d.name,0) == scopes.size() or (scopes.size() == 1 and not free_name(d.name)):
		error(d.token,"Jméno %s už používáš." % d.name,"Name %s is already in use." % d.name)
	var t: String = d.t
	if "#" in plain(t) and plain(t) not in nicknames:
		nicknames[plain(t)] = d.name
	var old: Variant = scopes.back().get("typedef "+d.name)
	if old != null and not same_type(old,t):
		error(d.token,"Typ %s už znamená něco jiného." % d.name,"The type %s already means something else." % d.name)
	scopes.back()["typedef "+d.name] = t
	remember(aliases,d.name,t)


## Délky polí se počítají v pořadí deklarací: int n=3,a[n]; before je pořadí proměnné, před kterou délka patří.
func _keep_lengths(node: Dictionary, before: int) -> void:
	if lengths.is_empty():
		return
	_wide.append(lengths[0].slot)
	_most_wide = maxi(_most_wide,_wide.size())
	for item in lengths:
		item.before = before
	node.lengths = node.get("lengths",[])+lengths
	lengths = []


func _variable_declaration(d: Dictionary, words: Dictionary, global: bool, node: Dictionary) -> void:
	var persistent := global or words.has("static") or words.has("extern")
	if is_vla(d.t) and persistent and (not words.has("static") or global or not pointer(d.t)):
		error(d.token,"Statické pole musí mít konstantní délku.","A static array must have a constant size.")
	if words.has("inline") or words.has("_Noreturn"):
		error(d.token,"inline patří jen k funkci.","inline belongs only to a function.")
	if words.has("extern") and peek() == "=":
		if global:
			warn(d.token,"extern s hodnotou je obyčejná definice.","extern with a value is an ordinary definition.","Slovo extern vynech.","Leave out extern.")
		else:
			error(d.token,"Proměnná extern nemůže mít uvnitř funkce hodnotu.","An extern variable cannot have a value inside a function.",
				"Hodnotu jí dej tam, kde ji definuješ.","Give it the value where you define it.")
	d.register = words.has("register")
	var old: Dictionary = scopes[0].get(d.name,{}) if global or words.has("extern") else {}
	if old and not old.has("persistent"):
		old = {}
	if words.has("extern") and peek() != "=":
		if old:
			if not same_type(bare(old.t),bare(d.t)):
				error(d.token,"Typ %s nesouhlasí s dřívější deklarací." % d.name,"The type of %s does not match its earlier declaration." % d.name)
			if not global:
				scopes.back()[d.name] = old
			return
		var here := scopes
		scopes = [scopes[0]]
		bind(d,true)
		scopes = here
		scopes.back()[d.name] = d
		d.external = true
		return
	if old:
		if not same_type(bare(old.t),bare(d.t)) or (old.has("init") and peek() == "="):
			error(d.token,"Jméno %s už používáš." % d.name,"Name %s is already in use." % d.name)
			return
		# Druhá deklarace téže globální proměnné jen doplní její hodnotu.
		if old.t.ends_with("[0]"):
			old.t = d.t
		if old.get("external",false):
			old.erase("external")
			node.items.append(old)
		d = old
	else:
		bind(d,persistent)
		node.items.append(d)
	_keep_lengths(node,maxi(0,node.items.size()-1))
	if eat("="):
		if is_vla(d.t) and not pointer(d.t):
			error(d.token,"Pole proměnné délky nejde inicializovat.","A variable length array cannot be initialized.",
				"Naplň ho cyklem.","Fill it with a loop.")
		d.init = initializer(d.t)
		if persistent and not bad and not static_initializer(d.init):
			error(d.token,"Statická nebo globální proměnná potřebuje konstantní inicializaci.",
				"Static and global variables need constant initializers.",
				"Výpočet přesuň do těla funkce.","Move the calculation into the function body.")
		if d.t.ends_with("[0]"):
			d.t = d.init.t
	elif d.t.ends_with("[0]") and global:
		return
	if d.t.ends_with("[0]") or not size(d.t):
		if plain(d.t) == "void":
			error(d.token,"Proměnná nemůže mít typ void.","A variable cannot have type void.")
		elif d.t.ends_with("[0]"):
			error(d.token,"Poli chybí velikost.","The array has no size.","Napiš počet prvků do závorek.","Write the number of elements in the brackets.")
		else:
			error(d.token,"Typ %s tu není celý." % label(d.t),"The type %s is incomplete here." % label(d.t))


# ---------------------------------------------------------------- funkce

## Vrací true, když deklarace skončila tělem funkce.
func _function(d: Dictionary, words: Dictionary, global: bool) -> bool:
	var shape: Dictionary = signatures[d.t]
	var fn: Dictionary = functions.get(d.name,{})
	if fn and fn.has("header") and free_name(d.name):
		fn = {"id":fn.id}
	if fn.has("header") or (fn.has("sig") and not same_type(fn.sig,d.t)) or (d.name in scopes[0]) or (shape.t != "void" and not size(shape.t)):
		error(d.token,"Deklarace funkce %s nesouhlasí s dřívější." % d.name,"Conflicting declaration of the function %s." % d.name)
		return true
	if not fn.has("sig"):
		fn = {"name":d.name,"sig":d.t,"id":fn.get("id",functions.size()+1),"t":shape.t,"params":shape.params,"variadic":shape.get("variadic",false)}
		functions[d.name] = fn
	if words.has("_Noreturn"):
		fn.noreturn = true
	# Prázdné závorky zatím o parametrech nic neříkají, doplní je pozdější úplná hlavička nebo definice.
	var open: bool = shape.get("open",false)
	if open and peek() == "{" and fn.params:
		error(d.token,"Deklarace funkce %s nesouhlasí s dřívější." % d.name,"Conflicting declaration of the function %s." % d.name)
	elif open and peek() == "{" and fn.sig == d.t:
		fn.sig = signature(shape.t,[])
		fn.erase("open")
	elif open and fn.sig == d.t:
		fn.open = true
	elif fn.get("open",false) and not open:
		fn.merge({"sig":d.t,"params":shape.params,"variadic":shape.get("variadic",false)},true)
		fn.erase("open")
	if peek() != "{":
		return false
	if not global:
		error(d.token,"Funkci definuj mimo tělo jiné funkce.","Define the function outside other functions.")
	elif fn.has("body"):
		error(d.token,"Funkci %s už máš definovanou." % d.name,"The function %s is already defined." % d.name)
	elif not d.has("args"):
		error(d.token,"Vypiš parametry funkce.","List the function parameters.")
	if bad:
		return true
	if d.name == "main" and shape.t != "int":
		warn(d.token,"main má vracet int.","main should return int.","Napiš int main(void).","Write int main(void).")
	_function_body(d,fn)
	return true


func _function_body(d: Dictionary, fn: Dictionary) -> void:
	current = fn
	fn.token = d.token
	fn.args = d.args
	fn.pre = _parameter_lengths
	_open_blocks = []
	_breakable = []
	_gotos = []
	_labels = {}
	_wide = []
	_most_wide = 0
	var mark := open_scope()
	scopes[-1] = _parameter_scope
	for arg in d.args:
		if not arg.name:
			error(arg.token,"Pojmenuj parametr funkce.","Name the parameter.")
		if arg.name in aliases:
			remember(aliases,arg.name,null)
		if arg.name in constants:
			remember(constants,arg.name,null)
	if fn.variadic:
		fn.extra = slot
		slot += 1
	fn.body = {}
	var before: int = rt._statements
	fn.body = block(false)
	counts[fn.name] = rt._statements-before
	fn.slots = slot
	toil(_gotos.size()*(1+_most_wide),d.token)
	for jump in _gotos:
		if not _labels.has(jump.name):
			error(jump.token,"Návěští %s ve funkci není." % jump.name,"There is no label %s in this function." % jump.name)
		elif _labels[jump.name].any(func(array): return array not in jump.wide):
			_jump_into_array(jump.token)
	if fn.t != "void" and fn.name != "main" and not bad and not returns(fn.body):
		error(tok(-1),"Funkce %s nevrací vždy hodnotu." % fn.name,"Function %s does not always return a value." % fn.name,
			"Doplň return s hodnotou.","Add return with a value.","return")
	close_scope(mark)
	current = {}


## Nejde se dostat za konec příkazu?
func returns(n: Dictionary) -> bool:
	match n.k:
		"return","goto": return true
		"block":
			var reached := true
			var marked := {}
			for i in n.marks.values():
				marked[i] = true
			for i in n.body.size():
				reached = reached or i in marked
				if reached and (returns(n.body[i]) or n.body[i].k in ["break","continue"]):
					reached = false
			return not reached and not n.body.size() in marked
		"if":
			while n.k == "if":
				if n.no.is_empty() or not returns(n.yes):
					return false
				n = n.no
			return returns(n)
		"switch": return n.cases.has("default") and not n.has("breaks") and returns(n.body)
		"while","for","do":
			if n.has("breaks"):
				return false
			return not n.has("cond") or not fold(n.cond) in [null,0,0.0] or (n.k == "do" and returns(n.body))
		"expr":
			if n.e.k != "call" or not n.e.a.has("fn"):
				return false
			return n.e.a.fn in NEVER_RETURN or functions[n.e.a.fn].get("noreturn",false)
	return false


# ---------------------------------------------------------------- příkazy

func block(scope := true) -> Dictionary:
	var n := {"k":"block","body":[],"marks":{},"direct":{},"line":tok().line}
	expect("{")
	var wide := _wide.size()
	var mark := open_scope() if scope else 0
	_open_blocks.append(n)
	var labeled := false
	while peek() and peek() != "}":
		var token := tok()
		if _label(n):
			labeled = true
			if peek() == "}":
				warn(token,"Za návěštím chybí příkaz.","A statement is missing after the label.","Stačí prázdný příkaz „;“.","An empty statement ; is enough.")
			continue
		if labeled and _declaration_ahead():
			warn(token,"Za návěštím má být příkaz, ne deklarace.","A label should be followed by a statement, not a declaration.",
				"Dej za dvojtečku středník, nebo deklaraci zavři do { }.","Put a semicolon after the colon or wrap the declaration in { }.")
		labeled = false
		if _declaration_ahead():
			var d := declaration()
			if d.items or d.has("lengths"):
				n.body.append(d)
		else:
			n.body.append(statement())
	expect("}")
	_open_blocks.pop_back()
	_wide.resize(wide)
	if scope:
		close_scope(mark)
	return n


func _declaration_ahead() -> bool:
	return peek() == "_Static_assert" or (type_start(peek()) and peek(1) != ":")


## Přečte jedno návěští, case nebo default a zapíše ho do všech rozepsaných bloků.
func _label(inside: Dictionary) -> bool:
	var token := tok()
	var names := []
	if token.s in ["case","default"]:
		at += 1
		var switches := _breakable.filter(func(b): return b.k == "switch")
		if switches.is_empty():
			error(token,"%s patří jen do switch." % token.s,"%s belongs only in a switch." % token.s)
			return true
		var choice: Dictionary = switches.back()
		var values := ["default"]
		if token.s == "case":
			var first := const_int(expr(3),token)
			var last := const_int(expr(3),token) if eat("...") else first
			var span := last-first
			if last > first and (span < 0 or span > 4096):
				error(token,"Rozsah case je příliš velký.","The case range is too large.")
				span = 0
			elif last < first:
				warn(token,"Prázdný rozsah case.","Empty case range.")
				span = -1
			values = range(span+1).map(func(i): return fit(first+i,promote(choice.cond.t)))
			toil(values.size()*_open_blocks.size(),token)
		for value in values:
			if choice.cases.has(value):
				error(token,"Hodnota %s se ve switch opakuje." % str(value),"The label %s appears twice in this switch." % str(value))
			choice.cases[value] = "%d %s" % [choice.id,value]
			names.append(choice.cases[value])
		if choice.wide != _wide:
			_jump_into_array(token)
	elif token.k == WORD and peek(1) == ":" and ident(token.s):
		at += 1
		if token.s in _labels:
			error(token,"Návěští %s už ve funkci je." % token.s,"The label %s is already in this function." % token.s)
		_labels[token.s] = _wide.duplicate()
		names.append(token.s)
	else:
		return false
	expect(":")
	for name in names:
		inside.direct[name] = true
		for b in _open_blocks:
			b.marks[name] = b.body.size()
	return true


func _jump_into_array(token: Dictionary) -> void:
	error(token,"Skok by přeskočil vznik pole proměnné délky.","The jump would skip the creation of a variable length array.",
		"Deklaruj pole před skokem, nebo mu dej pevnou délku.","Declare the array before the jump or give it a fixed length.")


func condition() -> Dictionary:
	var token := tok()
	var e := expr(1)
	scalar(e,token)
	if e.k == "assign" and e.op == "=" and not e.has("paren"):
		warn(token,"V podmínce přiřazuješ hodnotu.","You are assigning in a condition.",
			"Pro porovnání použij ==.","Use == to compare.","assignment")
	return e


func statement() -> Dictionary:
	if not enter():
		return {"k":"empty","line":tok().line}
	var n := _statement()
	depth -= 1
	return n


func _statement() -> Dictionary:
	var token := tok()
	if peek() == "{":
		return block()
	if token.s in ["case","default"] or (token.k == WORD and peek(1) == ":" and ident(token.s)):
		# Návěští mimo blok dostane vlastní blok, ať je kam skočit.
		var wrap := {"k":"block","body":[],"marks":{},"direct":{},"line":token.line}
		_open_blocks.append(wrap)
		while _label(wrap) and not bad:
			pass
		if peek() != "}":
			wrap.body.append(statement())
		_open_blocks.pop_back()
		return wrap
	var n := {"k":token.s,"line":token.line}
	rt._statements += 1
	match token.s:
		"if": _if(n)
		"while":
			at += 1
			expect("(")
			n.cond = condition()
			expect(")")
			_loop_body(n)
		"switch":
			at += 1
			expect("(")
			n.cond = condition()
			expect(")")
			if not integer(n.cond.t):
				error(token,"switch potřebuje celé číslo.","switch needs an integer.")
			n.cases = {}
			_switches += 1
			n.id = _switches
			n.wide = _wide.duplicate()
			_loop_body(n)
			if n.body.k != "block":
				n.body = {"k":"block","body":[n.body],"marks":{},"direct":{},"line":n.line}
		"do":
			at += 1
			_loop_body(n)
			expect("while")
			expect("(")
			n.cond = condition()
			expect(")")
			expect(";")
		"for": _for(n)
		"break","continue":
			at += 1
			var targets := _breakable.filter(func(b): return n.k == "break" or b.k != "switch")
			if targets.is_empty():
				error(token,"Tady %s nedává smysl." % n.k,"Misplaced %s." % n.k)
			elif n.k == "break":
				targets.back().breaks = true
			expect(";")
		"goto":
			at += 1
			var name := take()
			if name.k != WORD:
				error(name,"Za goto patří jméno návěští.","Write a label name after goto.")
			n.name = name.s
			_gotos.append({"name":name.s,"token":name,"wide":_wide.duplicate()})
			expect(";")
		"return": _return(n,token)
		";":
			at += 1
			n.k = "empty"
		"else":
			error(token,"else nemá žádné if.","else without if.","Nechybí před ním složené závorky?","Are braces missing before it?")
		_:
			n.k = "expr"
			n.e = expr(1)
			expect(";")
	return n


## Řetěz else if se čte v cyklu, ať může být libovolně dlouhý.
func _if(first: Dictionary) -> void:
	var n := first
	while true:
		at += 1
		expect("(")
		n.cond = condition()
		expect(")")
		n.yes = statement()
		n.no = {}
		if not eat("else"):
			return
		if peek() != "if":
			n.no = statement()
			return
		rt._statements += 1
		n.no = {"k":"if","line":tok().line}
		n = n.no


func _loop_body(n: Dictionary) -> void:
	_breakable.append(n)
	n.body = statement()
	_breakable.pop_back()


func _for(n: Dictionary) -> void:
	at += 1
	var mark := open_scope()
	expect("(")
	if _declaration_ahead():
		if peek() in ["static","extern","typedef"]:
			warn(tok(),"Do závorek for patří jen obyčejná proměnná.","Only an ordinary variable belongs in the for header.","Deklaraci %s přesuň před cyklus." % peek(),"Move the %s declaration before the loop." % peek())
		n.init = declaration()
	elif not eat(";"):
		n.init = {"k":"expr","e":expr(1),"line":n.line}
		expect(";")
	if peek() != ";":
		n.cond = condition()
	expect(";")
	if peek() != ")":
		n.next = expr(1)
	expect(")")
	_loop_body(n)
	close_scope(mark)


func _return(n: Dictionary, token: Dictionary) -> void:
	at += 1
	var t: String = current.t
	if peek() != ";":
		var start := tok()
		n.e = expr(1)
		if t == "void":
			if n.e.t != "void":
				error(token,"Funkce void nevrací hodnotu.","A void function cannot return a value.")
		else:
			compatible(t,n.e,start)
	elif t != "void":
		error(token,"Za return doplň hodnotu.","Add a value after return.")
	expect(";")
