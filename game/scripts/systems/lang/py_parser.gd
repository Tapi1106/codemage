extends RefCounted
## Z tokenů (py_lexer.gd) postaví strom programu. Uzel má druh t a části a až d, co v nich je, popisuje tabulka níže.
##
## Výrazy: const a=hodnota | name a | join a=[části] | field a=výraz b=převod c=join s formátem | tuple, list, set a=[…]
##   dict a=[[klíč nebo null u **, hodnota]] | comp a=druh b=výraz nebo [klíč, hodnota] c=[[cíl, zdroj, [podmínky]]]
##   attr a=objekt b=jméno | index a b | slice a b c | call a=funkce b=[["" "=" "*" "**", jméno, výraz]] | unary a=znak b
##   bin a=znak b c | bool a=and/or b=[…] | compare a b=[[znak, výraz]] | if a=podmínka b c | lambda a=parametry b
##   walrus a=jméno b | yield a | yield_from a | star a
## Příkazy: expr a | assign a=[cíle] b | aug a=cíl b=znak c | ann a=cíl b=anotace c=hodnota | del a=[…] | pass, break, continue
##   return a | raise a b=from | global, nonlocal a=[jména] | import a=[[modul, jméno]] | from a=modul b=[[jméno, jméno]]
##   assert a b | if a=[[podmínka, blok]] b=else | while a b c=else | for a=cíl b=zdroj c=blok d=else
##   try a=blok b=[[typ, jméno, blok, uzel]] c=else d=finally | with a=[[výraz, cíl]] b=blok | match a b=[[vzor, podmínka, blok]]
##   def a=jméno b=parametry c=blok d=[dekorátory, anotace výsledku] | class a=jméno b=argumenty c=blok d=[dekorátory, null] | type a b
## Vzory: p_value a | p_const a | p_name a (null = _) | p_seq a=[…] | p_star a | p_map a=[[klíč, vzor]] b=jméno zbytku
##   p_class a=třída b=[vzory] c=[[jméno, vzor]] | p_or a=[…] | p_as a=vzor b=jméno

const Lexer := preload("res://scripts/systems/lang/py_lexer.gd")
const O := preload("res://scripts/systems/lang/py_objects.gd")
const Advice := preload("res://scripts/systems/lang/py_syntax_advice.gd")

const BINARY := {"|": 1, "^": 2, "&": 3, "<<": 4, ">>": 4, "+": 5, "-": 5, "*": 6, "/": 6, "//": 6, "%": 6, "@": 6}
const COMPARE := ["==", "!=", "<", ">", "<=", ">=", "in", "is", "not"]
const AUGMENTED := ["+=", "-=", "*=", "/=", "//=", "%=", "**=", "&=", "|=", "^=", "<<=", ">>=", "@="]
const BLOCKS := ["def", "class", "if", "while", "for", "try", "with", "async"]
const MAX_TALL := 150               ## vnoření výrazu, déle by nestačil zásobník překladu
const MAX_BLOCKS := 40


class Ast extends RefCounted:
	var t := ""
	var line := 1
	var col := 1
	var length := 1
	var a: Variant = null
	var b: Variant = null
	var c: Variant = null
	var d: Variant = null
	var tall := 1                   ## hloubka stromu pod uzlem
	var count := 0                  ## příkazy uvnitř def a class


var rt: Object
var file: String
var failed := false
var count := 0                      ## příkazy programu
var explanations := {}              ## řádek -> druh příkazu
var tokens: Array = []
var _at := 0
var _type := ""                     ## druh právě čteného tokenu
var _blocks := 0
var _loops := 0
var _type_names := {}               ## parametry typů platné v právě čtené definici: jméno -> TypeVar
var _function := 0                  ## 0 mimo funkci, jinak hloubka def
var _class := ""                    ## jméno třídy pro soukromá jména __x


func _init(runtime: Object, filename: String) -> void:
	rt = runtime
	file = filename


func parse(source: String) -> Array:
	var lexer := Lexer.new()
	lexer.read(source.trim_prefix("\ufeff"))
	if not lexer.failure.is_empty():
		var f: Array = lexer.failure
		_report(f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7])
		return []
	tokens = lexer.tokens
	_type = tokens[0][0]
	var body := _block("END")
	_check_future(body)
	return [] if failed else body


## from __future__ import … patří na začátek, před ním smí být jen dokumentace.
func _check_future(body: Array) -> void:
	for i in body.size():
		var n: Ast = body[i]
		if n.t == "from" and n.a == "__future__":
			continue
		if i > 0 or n.t != "expr" or n.a.t != "const":
			for later: Ast in body.slice(i + 1):
				if later.t == "from" and later.a == "__future__":
					error_at(later, "Import z __future__ musí být úplně nahoře.", "from __future__ imports must occur at the beginning of the file", "Přesuň ho na první řádek.", "Move it to the first line.")
			return


# ---------------------------------------------------------------- tokeny a chyby

func _report(line: int, col: int, length: int, kind: String, cs: String, en: String, hint_cs: String, hint_en: String) -> void:
	if failed:
		return
	failed = true
	rt.report(line, col, length, kind, kind + ": " + cs, kind + ": " + en, hint_cs, hint_en)
	rt._diagnostics.back().file = file


func error(cs: String, en: String, hint_cs := "Zkontroluj zápis na tomto řádku.", hint_en := "Check the syntax on this line.", kind := "SyntaxError") -> void:
	var tok: Array = tokens[_at]
	_report(tok[2], tok[3], tok[4], kind, cs, en, hint_cs, hint_en)


func error_at(node: Ast, cs: String, en: String, hint_cs: String, hint_en: String) -> void:
	_report(node.line, node.col, node.length, "SyntaxError", cs, en, hint_cs, hint_en)


## Token, na kterém se čtení zastavilo, nic neznamená. Radu vybere py_syntax_advice.gd.
func unexpected() -> void:
	if failed:
		return
	var found: Array = Advice.unexpected(tokens, _at)
	error(found[0], found[1], found[2], found[3], found[4])


func _next() -> void:
	if _at < tokens.size() - 1:
		_at += 1
		_type = tokens[_at][0]
	if failed:
		_type = "END"


func _peek(offset := 1) -> String:
	return tokens[_at + offset][0] if _at + offset < tokens.size() else "END"


func _eat(type: String) -> bool:
	if _type != type or failed:
		return false
	_next()
	return true


func _need(type: String) -> void:
	if not _eat(type):
		unexpected()


func _need_colon(what: String) -> void:
	if _eat(":") or failed:
		return
	if _type == "=":
		error("Tady nejde přiřazovat.", "invalid syntax. Maybe you meant '==' or ':=' instead of '='?", "Pro porovnání použij ==.", "Use == to compare.")
	elif _type == "NEWLINE":
		error("Na konci řádku chybí dvojtečka.", "expected ':'", "Hlavička %s končí dvojtečkou." % what, "The header of %s ends with a colon." % what)
	else:
		unexpected()


func _name(what_cs := "Chybí jméno.") -> String:
	if _type != "NAME":
		if Lexer.KEYWORDS.has(_type):
			error("%s je slovo Pythonu, jako jméno ho nejde použít." % _type, "invalid syntax", "Zvol jiné jméno, třeba %s_." % _type, "Choose another name, for example %s_." % _type)
		else:
			error(what_cs, "invalid syntax", "Jméno začíná písmenem nebo podtržítkem.", "A name starts with a letter or an underscore.")
		return "_"
	var name: String = tokens[_at][1]
	_next()
	return _mangle(name)


## Soukromé jméno __x v třídě A je _A__x.
func _mangle(name: String) -> String:
	if _class.is_empty() or not name.begins_with("__") or name.ends_with("__"):
		return name
	var owner := _class.lstrip("_")
	return name if owner.is_empty() else "_" + owner + name


func _node(type: String, a: Variant = null, b: Variant = null, c: Variant = null, d: Variant = null, from: Ast = null) -> Ast:
	var out := Ast.new()
	out.t = type
	if from != null:
		out.line = from.line
		out.col = from.col
	else:
		var tok: Array = tokens[_at]
		out.line = tok[2]
		out.col = tok[3]
		out.length = tok[4]
	out.a = a
	out.b = b
	out.c = c
	out.d = d
	out.tall = 1 + maxi(maxi(_tall(a), _tall(b)), maxi(_tall(c), _tall(d)))
	if out.tall > MAX_TALL:
		error_at(out, "Výraz je příliš složitý.", "too many nested expressions", "Rozděl ho na víc příkazů.", "Split it into several statements.")
	return out


func _tall(part: Variant) -> int:
	if part is Ast:
		return part.tall
	var most := 0
	if part is Array:
		for item: Variant in part:
			most = maxi(most, _tall(item))
	return most


# ---------------------------------------------------------------- bloky

func _block(end: String) -> Array:
	_blocks += 1
	if _blocks > MAX_BLOCKS:
		error("Příliš mnoho bloků v sobě.", "too many statically nested blocks", "Přesuň část do funkce.", "Move a part into a function.", "SyntaxError")
	var body: Array = []
	while _type != end and _type != "END" and not failed:
		if _type == "INDENT":
			error("Řádek je odsazený, i když nepatří do bloku.", "unexpected indent", "Zarovnej ho s předchozím řádkem.", "Align it with the previous line.", "IndentationError")
		else:
			_statement(body)
	_blocks -= 1
	return body


## Blok za dvojtečkou: odsazené řádky, nebo příkazy na stejném řádku.
func _suite(what: String, line: int) -> Array:
	_need_colon(what)
	if failed:
		return []
	if not _eat("NEWLINE"):
		var body: Array = []
		_simple_line(body)
		return body
	if not _eat("INDENT"):
		error("Za řádkem %d chybí odsazený blok." % line, "expected an indented block after %s on line %d" % [what, line],
			"Uvnitř bloku přidej čtyři mezery. Prázdný blok je pass.", "Indent the block by four spaces. An empty block is pass.", "IndentationError")
		return []
	var out := _block("DEDENT")
	_eat("DEDENT")
	return out


func _statement(body: Array) -> void:
	if _type == "@":
		var decorators: Array = []
		while _eat("@"):
			decorators.append(_named())
			_need("NEWLINE")
		if _type != "def" and _type != "class":
			error("Za dekorátorem chybí def nebo class.", "invalid syntax", "Dekorátor patří těsně nad funkci nebo třídu.", "A decorator belongs right above a function or a class.")
			return
		body.append(_definition(decorators))
		return
	if _type == "def" or _type == "class":
		body.append(_definition([]))
		return
	if _type == "async":
		error("Souběžné funkce async hra neumí.", "async is not supported in the game", "Napiš obyčejnou funkci def.", "Write a normal function with def.")
		return
	if _type in BLOCKS:
		explanations[tokens[_at][2]] = _type
		body.append(_compound())
		return
	if _type == "NAME" and tokens[_at][1] == "match" and _is_match():
		explanations[tokens[_at][2]] = "match"
		body.append(_match())
		return
	_simple_line(body)


func _simple_line(body: Array) -> void:
	while not failed:
		explanations[tokens[_at][2]] = "expr"
		var n := _simple()
		count += 1
		explanations[n.line] = "assign" if n.t in ["assign", "aug", "ann"] else n.t
		body.append(n)
		if not _eat(";") or _type == "NEWLINE":
			break
	if not failed and not _eat("NEWLINE") and _type != "END":
		unexpected()


func _definition(decorators: Array) -> Ast:
	var n := _node(_type)
	_next()
	n.a = _name()
	n.length = maxi(n.length, tokens[maxi(_at - 1, 0)][3] + tokens[maxi(_at - 1, 0)][4] - n.col)
	var before := count
	var loops := _loops
	_loops = 0
	var known := _type_names
	var types: Array = _type_parameters() if _type == "[" else []
	if n.t == "def":
		var returns: Variant = null
		_need("(")
		n.b = _parameters(")")
		_need(")")
		if _eat("->"):
			returns = _expression()
		n.d = [decorators, returns]
		_function += 1
		n.c = _suite("function definition", n.line)
		_function -= 1
	else:
		n.b = []
		if _eat("("):
			n.b = _arguments()
		n.d = [decorators, null]
		var outer := _class
		var function := _function
		_class = n.a
		_function = 0
		n.c = _suite("class definition", n.line)
		if not types.is_empty():
			n.c.append(_node("assign", [_node("name", "__type_params__", null, null, null, n)], _node("tuple", types, null, null, null, n), null, null, n))
		_class = outer
		_function = function
	_type_names = known
	n.count = count - before
	_loops = loops
	return n


## Parametry typů [T, *Ts]. Uvnitř definice zastupuje jejich jména hotová hodnota TypeVar, na běh jinak vliv nemají.
func _type_parameters() -> Array:
	var out: Array = []
	_type_names = _type_names.duplicate()
	_need("[")
	while _type != "]" and not failed:
		if _type == "*" or _type == "**":
			_next()
		var name := _name()
		_type_names[name] = O.alias(null, [name], O.TYPE_VAR)
		out.append(_node("const", _type_names[name]))
		if _eat(":"):
			_expression()
		if not _eat(","):
			break
	_need("]")
	return out


func _parameters(end: String) -> Array:
	var out: Array = []
	var seen := {}
	var keyword_only := false
	var with_default := false
	while _type != end and not failed:
		if _type == "/":
			if not out.is_empty() and out[0].only:
				error("Lomítko smí být mezi parametry jen jednou.", "/ may appear only once", "Druhé lomítko smaž.", "Remove the second slash.")
			if out.is_empty() or keyword_only:
				unexpected()
			_next()
			for p: Dictionary in out:
				p.only = true
		else:
			var star := _type if _type == "*" or _type == "**" else ""
			if star == "*" and keyword_only:
				error("Hvězdička smí být mezi parametry jen jednou.", "* argument may appear only once", "Druhou hvězdičku smaž.", "Remove the second star.")
			if star != "":
				_next()
			if star == "*" and _type == ",":
				keyword_only = true
				_next()
				if _type == end or _type == "**":
					error("Za * chybí pojmenovaný parametr.", "named arguments must follow bare *", "Smaž hvězdičku, nebo za ni přidej parametr.", "Remove the star or add a parameter after it.")
				continue
			var tok: Array = tokens[_at]
			if not out.is_empty() and out.back().kind == "**":
				error("Za **%s už nesmí být další parametr." % out.back().name, "arguments cannot follow var-keyword argument", "Přesuň ** na konec.", "Move ** to the end.")
			var key := _name("Chybí jméno parametru.")
			if seen.has(key):
				_report(tok[2], tok[3], tok[4], "SyntaxError", "Parametr %s je tu dvakrát." % key, "duplicate argument '%s' in function definition" % key, "Přejmenuj jeden z nich.", "Rename one of them.")
			seen[key] = true
			var annotation: Variant = _expression() if end == ")" and _eat(":") else null
			var value: Variant = null
			if star == "" and _eat("="):
				value = _expression()
				with_default = with_default or not keyword_only
			elif star == "" and with_default and not keyword_only:
				_report(tok[2], tok[3], tok[4], "SyntaxError", "Parametr %s bez výchozí hodnoty je za parametrem, který ji má." % key,
					"parameter without a default follows parameter with a default", "Dej parametry bez výchozí hodnoty dopředu.", "Put parameters without a default first.")
			out.append({"name": key, "kind": star if star != "" else ("kw" if keyword_only else "pos"), "only": false,
				"default": value, "annotation": annotation, "line": tok[2], "col": tok[3]})
			if star == "*":
				keyword_only = true
		if not _eat(","):
			break
	return out


func _compound() -> Ast:
	var n := _node(_type)
	count += 1
	_next()
	match n.t:
		"if":
			n.a = [[_named(), _suite("'if' statement", n.line)]]
			while _type == "elif" and not failed:
				var line: int = tokens[_at][2]
				_next()
				n.a.append([_named(), _suite("'elif' statement", line)])
			n.b = _else()
		"while":
			n.a = _named()
			_loops += 1
			n.b = _suite("'while' statement", n.line)
			_loops -= 1
			n.c = _else()
		"for":
			n.a = _target_list()
			if not _eat("in"):
				if not failed:
					error("Ve for chybí in.", "expected 'in'", "Piš for x in seznam:", "Write for x in items:")
				return n
			n.b = _star_expressions()
			_loops += 1
			n.c = _suite("'for' statement", n.line)
			_loops -= 1
			n.d = _else()
		"with":
			_with_header(n)
			n.b = _suite("'with' statement", n.line)
		"try":
			_try(n)
	return n


func _else() -> Array:
	var line: int = tokens[_at][2]
	return _suite("'else' statement", line) if _eat("else") else []


func _with_header(n: Ast) -> void:
	n.a = []
	if _type == "(" and _with_in_brackets():
		_next()
		while _type != ")" and not failed:
			n.a.append(_with_item())
			if not _eat(","):
				break
		_need(")")
		return
	while not failed:
		n.a.append(_with_item())
		if not _eat(","):
			break


func _with_item() -> Array:
	var value := _expression()
	return [value, _single_target() if _eat("as") else null]


## Závorka za with obaluje celý seznam, když po ní následuje dvojtečka a uvnitř je as nebo čárka.
func _with_in_brackets() -> bool:
	var open := 0
	var listed := false
	for i in range(_at, tokens.size()):
		var type: String = tokens[i][0]
		if type == "(" or type == "[" or type == "{":
			open += 1
		elif type == ")" or type == "]" or type == "}":
			open -= 1
			if open == 0:
				return listed and tokens[i + 1][0] == ":"
		elif open == 1 and (type == "as" or type == ","):
			listed = true
	return false


func _try(n: Ast) -> void:
	n.a = _suite("'try' statement", n.line)
	n.b = []
	while _type == "except" and not failed:
		var at := _node("except")
		_next()
		if _type == "*":
			error("Skupiny výjimek except* hra neumí.", "except* is not supported in the game", "Napiš obyčejné except.", "Write a normal except.")
			return
		var type: Variant = null
		var name := ""
		if not n.b.is_empty() and n.b.back()[0] == null:
			error_at(at, "Prázdné except musí být poslední.", "default 'except:' must be last", "Přesuň ho na konec.", "Move it to the end.")
		if _type != ":":
			type = _expression()
			if _type == ",":
				error("Více výjimek patří do závorek.", "multiple exception types must be parenthesized", "Piš except (A, B):", "Write except (A, B):")
			if _eat("as"):
				name = _name()
		n.b.append([type, name, _suite("'except' statement", at.line), at])
	if not n.b.is_empty():
		n.c = _else()
	else:
		n.c = []
	n.d = []
	var line: int = tokens[_at][2]
	if _eat("finally"):
		n.d = _suite("'finally' statement", line)
	elif n.b.is_empty() and not failed:
		error("Za try chybí except nebo finally.", "expected 'except' or 'finally' block", "Přidej except s druhem výjimky.", "Add except with the kind of exception.")


# ---------------------------------------------------------------- jednoduché příkazy

func _simple() -> Ast:
	var n := _node(_type)
	match _type:
		"pass":
			_next()
		"break", "continue":
			if _loops == 0:
				if n.t == "break":
					error("break patří do cyklu.", "'break' outside loop", "Odsaď ho dovnitř for nebo while.", "Indent it inside for or while.")
				else:
					error("continue patří do cyklu.", "'continue' not properly in loop", "Odsaď ho dovnitř for nebo while.", "Indent it inside for or while.")
			_next()
		"return":
			if _function == 0:
				error("return patří do funkce.", "'return' outside function", "Odsaď ho pod def.", "Indent it under def.")
			_next()
			if not _at_end():
				n.a = _star_expressions()
				_no_star(n.a)
		"raise":
			_next()
			if not _at_end():
				n.a = _expression()
				if _eat("from"):
					n.b = _expression()
		"global", "nonlocal":
			if n.t == "nonlocal" and _function == 0:
				error("nonlocal patří do vnořené funkce.", "nonlocal declaration not allowed at module level", "Proměnnou modulu ve funkci zpřístupní global.", "Use global to reach a module variable from a function.")
			_next()
			n.a = [_name()]
			while _eat(","):
				n.a.append(_name())
		"del":
			_next()
			n.a = [_delete_target()]
			while _eat(","):
				if _at_end():
					break
				n.a.append(_delete_target())
		"assert":
			_next()
			n.a = _expression()
			if _eat(","):
				n.b = _expression()
			if n.a.t == "tuple" and not n.a.a.is_empty() and not failed:
				rt.report(n.line, n.col, n.length, "SyntaxWarning", "assert se závorkami platí vždycky.", "assertion is always true, perhaps remove parentheses?",
					"Smaž závorky: assert podmínka, zpráva.", "Remove the brackets: assert condition, message.", "warning")
		"import":
			_next()
			n.a = []
			while not failed:
				n.a.append([_dotted(), _name() if _eat("as") else ""])
				if not _eat(","):
					break
		"from":
			_import_from(n)
		"async":
			unexpected()
		_:
			if _type == "NAME" and tokens[_at][1] == "type" and _peek() == "NAME" and _peek(2) in ["=", "["]:
				_next()
				n.t = "type"
				n.a = _name()
				var known := _type_names
				if _type == "[":
					_type_parameters()
				_need("=")
				n.b = _expression()
				_type_names = known
				return n
			return _expression_statement()
	return n


func _at_end() -> bool:
	return _type == "NEWLINE" or _type == ";" or _type == "END"


func _expression_statement() -> Ast:
	var first := _star_expressions()
	var n := _node("expr", first, null, null, null, first)
	n.length = first.length
	if _type == ":" and first.t in ["name", "attr", "index"]:
		_next()
		n.t = "ann"
		n.a = _to_target(first)
		n.b = _expression()
		if _eat("="):
			n.c = _star_expressions()
		return n
	if _type in AUGMENTED:
		n.t = "aug"
		n.b = _type.left(-1)
		if not first.t in ["name", "attr", "index"]:
			error_at(first, "Sem nejde přičítat.", "'%s' is an illegal expression for augmented assignment" % _describe(first), "Vlevo patří proměnná, atribut nebo položka.", "The left side must be a variable, an attribute or an item.")
		_next()
		n.a = _to_target(first)
		n.c = _star_expressions()
		return n
	if _type != "=":
		_no_star(first)
		return n
	n.t = "assign"
	n.a = []
	var value := first
	while _eat("="):
		n.a.append(_to_target(value))
		value = _star_expressions()
	_no_star(value)
	n.b = value
	return n


func _no_star(value: Ast) -> void:
	if value.t == "star":
		error_at(value, "Hvězdička tady nemá co rozbalit.", "can't use starred expression here", "Napiš třeba [*x].", "Write for example [*x].")


func _dotted() -> String:
	var out := _name()
	while _eat("."):
		out += "." + _name()
	return out


func _import_from(n: Ast) -> void:
	_next()
	n.a = ""
	while _type == "." or _type == "...":
		_next()                      # soubory programu leží vedle sebe, tečka na začátku nic nemění
	if _type != "import":
		n.a = _dotted()
	if not _eat("import"):
		if not failed:
			error("Za from chybí import.", "expected 'import'", "Piš from modul import jmeno.", "Write from module import name.")
		return
	n.b = []
	if _eat("*"):
		if _function > 0:
			error_at(n, "import * smí být jen mimo funkce.", "import * only allowed at module level", "Vypiš jména, která potřebuješ.", "List the names you need.")
		n.b.append(["*", ""])
		return
	var bracket := _eat("(")
	while not failed:
		n.b.append([_name(), _name() if _eat("as") else ""])
		if not _eat(",") or (bracket and _type == ")"):
			break
	if bracket:
		_need(")")


# ---------------------------------------------------------------- cíle přiřazení

func _target_list() -> Ast:
	var first := _star_or(_bitwise.bind(1))
	if _type != ",":
		return _to_target(first)
	var items := [first]
	while _eat(","):
		if _type == "in" or _type == "=":
			break
		items.append(_star_or(_bitwise.bind(1)))
	return _to_target(_node("tuple", items, null, null, null, first))


func _single_target() -> Ast:
	return _to_target(_bitwise(1))


func _delete_target() -> Ast:
	var n := _bitwise(1)
	if n.t in ["tuple", "list"]:
		for part: Ast in n.a:
			if not part.t in ["name", "attr", "index"]:
				error_at(part, "Tohle nejde smazat.", "cannot delete %s" % _describe(part), "Smazat jde proměnná, atribut nebo položka.", "You can delete a variable, an attribute or an item.")
	elif not n.t in ["name", "attr", "index"]:
		error_at(n, "Tohle nejde smazat.", "cannot delete %s" % _describe(n), "Smazat jde proměnná, atribut nebo položka.", "You can delete a variable, an attribute or an item.")
	return n


func _to_target(n: Ast, inside := false) -> Ast:
	if failed:
		return n
	match n.t:
		"name", "attr", "index":
			return n
		"tuple", "list":
			var stars := 0
			for part: Ast in n.a:
				_to_target(part.a if part.t == "star" else part, true)
				stars += int(part.t == "star")
			if stars > 1:
				error_at(n, "V přiřazení smí být jen jedna hvězdička.", "multiple starred expressions in assignment", "Nech hvězdičku u jedné proměnné.", "Keep the star at one variable.")
			return n
		"star":
			error_at(n, "Hvězdička patří do seznamu proměnných.", "starred assignment target must be in a list or tuple", "Napiš třeba *zbytek, posledni = …", "Write for example *rest, last = …")
			return n
	var what := _describe(n)
	if not inside and _type == "=" and n.t in ["compare", "bin", "call", "const", "attr", "bool", "unary"]:
		error_at(n, "Do výrazu nejde přiřadit.", "cannot assign to %s here. Maybe you meant '==' instead of '='?" % what,
			"Vlevo od = patří proměnná. Pro porovnání použij ==.", "A variable belongs left of =. Use == to compare.")
	else:
		error_at(n, "Do výrazu nejde přiřadit.", "cannot assign to %s" % what, "Vlevo patří proměnná, atribut nebo položka.", "The left side must be a variable, an attribute or an item.")
	return n


static func _describe(n: Ast) -> String:
	match n.t:
		"const":
			if n.a == null:
				return "None"
			return ("True" if n.a else "False") if n.a is bool else ("ellipsis" if n.a is RefCounted else "literal")
		"call":
			return "function call"
		"compare":
			return "comparison"
		"join":
			return "f-string expression"
		"if":
			return "conditional expression"
		"comp":
			return "%s comprehension" % n.a if n.a != "gen" else "generator expression"
		"lambda":
			return "lambda"
		"dict":
			return "dict literal"
		"set":
			return "set display"
		"walrus":
			return "named expression"
		"yield", "yield_from":
			return "yield expression"
		"tuple", "list", "name", "star":
			return {"star": "starred"}.get(n.t, n.t)
	return "expression"


# ---------------------------------------------------------------- výrazy

## Výraz nebo n-tice bez závorek. Samotné := v něm smí být jen za match.
func _star_expressions(item := _expression_or_hint) -> Ast:
	if _type == "yield":
		return _yield()
	var first := _star_or(item)
	if _type != "," or failed:
		return first
	var items := [first]
	while _eat(","):
		if _at_end() or _type in ["=", ")", "]", "}", ":"] or _type in AUGMENTED:
			break
		items.append(_star_or(item))
	return _node("tuple", items, null, null, null, first)


func _expression_or_hint() -> Ast:
	if _type == "NAME" and _peek() == ":=":
		_next()
		error("Přiřazení := tady musí být v závorkách.", "invalid syntax", "Pro obyčejné přiřazení použij =.", "Use = for a plain assignment.")
	return _checked(_expression())


func _star_or(what: Callable) -> Ast:
	if _type != "*":
		return what.call()
	var n := _node("star")
	_next()
	n.a = _bitwise(1)
	n.tall = n.a.tall + 1
	return n


## Výraz, ve kterém smí být i :=
func _named() -> Ast:
	if _type == "NAME" and _peek() == ":=":
		var n := _node("walrus")
		n.a = _name()
		_next()
		n.b = _expression()
		n.tall = n.b.tall + 1
		return n
	return _checked(_expression())


func _checked(out: Ast) -> Ast:
	if _type == "=" and not failed and out.t == "compare":
		error("Tady nejde přiřazovat.", "invalid syntax. Maybe you meant '==' or ':=' instead of '='?", "Pro porovnání použij ==.", "Use == to compare.")
	return out


func _expression() -> Ast:
	if _type == "lambda":
		var n := _node("lambda")
		_next()
		n.a = _parameters(":")
		_need(":")
		_function += 1
		n.b = _expression()
		_function -= 1
		n.tall = n.b.tall + 1
		return n
	var first := _or()
	if _type != "if" or failed:
		return first
	_next()
	var condition := _or()
	if not _eat("else"):
		if not failed:
			error("Za podmínkou ve výrazu chybí else.", "expected 'else' after 'if' expression", "Piš hodnota if podmínka else jiná.", "Write value if condition else other.")
		return first
	var other := _expression()
	return _node("if", condition, first, other, null, first)


func _or() -> Ast:
	var first := _and()
	if _type != "or":
		return first
	var items := [first]
	while _eat("or"):
		items.append(_and())
	return _node("bool", "or", items, null, null, first)


func _and() -> Ast:
	var first := _not()
	if _type != "and":
		return first
	var items := [first]
	while _eat("and"):
		items.append(_not())
	return _node("bool", "and", items, null, null, first)


func _not() -> Ast:
	if _type != "not":
		return _comparison()
	var signs: Array[Ast] = []
	while _type == "not" and not failed:
		signs.append(_node("unary", "not"))
		_next()
	return _wrapped(signs, _comparison())


## Řada znaků před hodnotou. Bez rekurze, ať --------x nezaplní zásobník.
func _wrapped(signs: Array[Ast], value: Ast) -> Ast:
	while not signs.is_empty():
		var n: Ast = signs.pop_back()
		n.b = value
		n.tall = value.tall + 1
		if n.tall > MAX_TALL:
			error_at(n, "Výraz je příliš složitý.", "too many nested expressions", "Rozděl ho na víc příkazů.", "Split it into several statements.")
		value = n
	return value


func _comparison() -> Ast:
	var first := _bitwise(1)
	if not _type in COMPARE or failed:
		return first
	var items: Array = []
	while _type in COMPARE and not failed:
		var op := _type
		if op == "not":
			if _peek() != "in":
				break
			_next()
			op = "not in"
		_next()
		if op == "is" and _eat("not"):
			op = "is not"
		items.append([op, _bitwise(1)])
	return first if items.is_empty() else _node("compare", first, items, null, null, first)


func _bitwise(level: int) -> Ast:
	var left := _unary()
	while not failed:
		var priority: int = BINARY.get(_type, 0)
		if priority < level:
			break
		var tok: Array = tokens[_at]
		var op := _type
		_next()
		var right := _bitwise(priority + 1)
		# Levý řetěz a + b + c překládá překladač bez rekurze, proto nezvyšuje strom.
		var n := _node("bin", op, null, right, null, left)
		n.b = left
		n.tall = maxi(left.tall if left.t == "bin" else left.tall + 1, right.tall + 1)
		n.d = tok[2]
		left = n
	return left


func _unary() -> Ast:
	if not _type in ["-", "+", "~"]:
		return _power()
	var signs: Array[Ast] = []
	while _type in ["-", "+", "~"] and not failed:
		signs.append(_node("unary", _type))
		_next()
	var value := _power()
	if signs.size() == 1 and signs[0].a == "-" and value.t == "const" and (value.a is int or value.a is float) and not value.a is bool and not is_same(value.a, 0):
		if value.a is float or value.a != -9223372036854775807 - 1:
			signs[0].t = "const"
			signs[0].a = -value.a
			return signs[0]
	return _wrapped(signs, value)


func _power() -> Ast:
	var base := _primary()
	if _type != "**" or failed:
		return base
	_next()
	return _node("bin", "**", base, _unary(), null, base)


func _primary() -> Ast:
	var out := _atom()
	while not failed:
		match _type:
			".":
				_next()
				var n := _node("attr", out)
				n.b = _name("Za tečkou chybí jméno.")
				out = n
			"(":
				var n := _node("call", out, null, null, null, out)
				n.d = tokens[_at][2]
				_next()
				n.b = _arguments()
				n.tall = maxi(n.tall, 1 + _tall(n.b))
				out = n
			"[":
				var line: int = tokens[_at][2]
				_next()
				out = _node("index", out, _subscript(), null, line, out)
				_need("]")
			_:
				break
	return out


func _subscript() -> Ast:
	var first := _slice()
	if _type != ",":
		return first
	var items := [first]
	while _eat(","):
		if _type == "]":
			break
		items.append(_slice())
	return _node("tuple", items, null, null, null, first)


func _slice() -> Ast:
	var n := _node("slice")
	if _type != ":":
		var start := _star_or(_named)
		if _type != ":":
			return start
		n.a = start
	_need(":")
	if not _type in [":", "]", ","]:
		n.b = _expression()
	if _eat(":") and not _type in ["]", ","]:
		n.c = _expression()
	n.tall = 1 + maxi(_tall(n.a), maxi(_tall(n.b), _tall(n.c)))
	return n


## Argumenty volání po závorce (, i s koncovou závorkou.
func _arguments() -> Array:
	var out: Array = []
	var named := false
	var doubled := false
	var seen := {}
	while _type != ")" and not failed:
		var at := _at
		if _type == "*" or _type == "**":
			var star := _type
			_next()
			if star == "*" and doubled:
				error("Rozbalení * musí být před **.", "iterable argument unpacking follows keyword argument unpacking", "Přesuň * dopředu.", "Move * to the front.")
			out.append([star, "", _expression()])
			doubled = doubled or star == "**"
		elif _type == "NAME" and _peek() == "=":
			var key: String = tokens[_at][1]
			if seen.has(key):
				error("Argument %s je tu dvakrát." % key, "keyword argument repeated: %s" % key, "Jeden z nich smaž.", "Remove one of them.")
			seen[key] = true
			_next()
			_next()
			out.append(["=", key, _expression()])
			named = true
		else:
			if _peek() == "=" and Lexer.KEYWORDS.has(_type):
				error("Tohle jméno argument mít nemůže.", "expression cannot contain assignment, perhaps you meant \"==\"?", "Jméno argumentu nesmí být slovo Pythonu.", "An argument name must not be a Python keyword.")
			var value := _named()
			if _type == "for" or _type == "async":
				value = _comprehension("gen", value, value)
				if out.size() > 0 or _type == ",":
					if not (_type == "," and _peek() == ")" and out.is_empty()):
						error_at(value, "Generátor mezi dalšími argumenty potřebuje závorky.", "Generator expression must be parenthesized", "Obal ho: f((x for x in a), b).", "Wrap it: f((x for x in a), b).")
			elif _type == "=" and not failed:
				error_at(value, "Tady nejde přiřazovat.", "expression cannot contain assignment, perhaps you meant \"==\"?", "Pro porovnání použij ==.", "Use == to compare.")
			if (named or doubled) and not failed:
				var tok: Array = tokens[at]
				_report(tok[2], tok[3], tok[4], "SyntaxError", "Argument bez jména je za pojmenovaným.",
					"positional argument follows keyword argument" + (" unpacking" if doubled else ""), "Argumenty bez jména patří dopředu.", "Arguments without a name go first.")
			out.append(["", "", value])
		if not _eat(","):
			break
	if not failed and _type != ")":
		var found: Array = Advice.unexpected(tokens, _at)
		if found[1] == "invalid syntax":
			error("Mezi argumenty něco chybí.", "invalid syntax. Perhaps you forgot a comma?", "Argumenty odděl čárkou.", "Separate the arguments with a comma.")
	_need(")")
	return out


func _comprehension(kind: String, element: Variant, first: Ast) -> Ast:
	var parts: Array = []
	while _type == "for" and not failed:
		_next()
		var target := _target_list()
		if not _eat("in"):
			if not failed:
				error("Ve for chybí in.", "expected 'in'", "Piš [x for x in seznam].", "Write [x for x in items].")
			break
		var source := _or()
		if _type == "if" and _comprehension_has_else():
			error("else tady nepatří za podmínku.", "invalid syntax", "Volbu mezi hodnotami dej na začátek: [a if podmínka else b for …].", "Put the choice at the start: [a if condition else b for …].")
		var filters: Array = []
		while _eat("if"):
			filters.append(_condition_without_if())
		parts.append([target, source, filters])
	if _type == "async":
		unexpected()
	return _node("comp", kind, element, parts, null, first)


func _comprehension_has_else() -> bool:
	var open := 0
	for i in range(_at, tokens.size()):
		var type: String = tokens[i][0]
		if type in ["(", "[", "{"]:
			open += 1
		elif type in [")", "]", "}"]:
			open -= 1
			if open < 0:
				return false
		elif open == 0 and type in ["for", ",", "NEWLINE", "lambda"]:
			return false
		elif open == 0 and type == "else":
			return true
	return false


func _condition_without_if() -> Ast:
	if _type == "NAME" and _peek() == ":=":
		return _named()
	return _or()


func _yield() -> Ast:
	var n := _node("yield")
	if _function == 0:
		error("yield patří do funkce.", "'yield' outside function", "Odsaď ho pod def.", "Indent it under def.")
	_next()
	if _eat("from"):
		n.t = "yield_from"
		n.a = _expression()
	elif not (_at_end() or _type in [")", "]", "}", "="]):
		n.a = _star_expressions()
	n.tall = 1 + _tall(n.a)
	return n


func _atom() -> Ast:
	var tok: Array = tokens[_at]
	match _type:
		"NAME":
			var n := _node("name")
			n.a = _name()
			if _type_names.has(n.a):
				n.t = "const"
				n.a = _type_names[n.a]
			return n
		"NUMBER":
			var n := _node("const")
			n.a = tok[1]
			_next()
			return n
		"STRING", "FSTRING":
			return _strings()
		"True", "False", "None", "...":
			var n := _node("const")
			n.a = {"True": true, "False": false, "...": O.DOTS}.get(_type)
			_next()
			return n
		"(":
			return _brackets()
		"[":
			return _list()
		"{":
			return _braces()
		"await":
			error("Souběžné funkce await hra neumí.", "await is not supported in the game", "Zavolej funkci přímo.", "Call the function directly.")
			return _node("const")
	unexpected()
	return _node("const")


func _brackets() -> Ast:
	var at := _node("tuple", [])
	_next()
	if _eat(")"):
		return at
	if _type == "yield":
		var made := _yield()
		_need(")")
		return made
	var first := _star_or(_named)
	if _type == "for":
		var out := _comprehension("gen", first, at)
		_need(")")
		return out
	if _type != ",":
		_close(")")
		if first.t == "star":
			error_at(first, "Hvězdička tady nemá co rozbalit.", "cannot use starred expression here", "Napiš třeba (*x,).", "Write for example (*x,).")
		if first.t in ["tuple", "bin"]:   # (a, b) a (a + b) už nejsou součástí okolního řetězu
			first.tall += 1
		return first
	return _node("tuple", _items(first, ")"), null, null, null, at)


func _close(end: String) -> void:
	if _type == end or failed:
		_eat(end)
		return
	var found: Array = Advice.unexpected(tokens, _at)
	if found[1] == "invalid syntax" and not _type in ["=", ":", "NEWLINE", "END"]:
		error("Tady něco chybí.", "invalid syntax. Perhaps you forgot a comma?", "Položky odděl čárkou, hodnoty spoj operátorem.", "Separate items with a comma, join values with an operator.")
	unexpected()


func _items(first: Ast, end: String) -> Array:
	var out := [first]
	while _eat(","):
		if _type == end:
			break
		out.append(_star_or(_named))
	_close(end)
	return out


func _list() -> Ast:
	var at := _node("list", [])
	_next()
	if _eat("]"):
		return at
	var first := _star_or(_named)
	if _type == "for":
		var out := _comprehension("list", first, at)
		_need("]")
		return out
	return _node("list", _items(first, "]"), null, null, null, at)


func _braces() -> Ast:
	var at := _node("dict", [])
	_next()
	if _eat("}"):
		return at
	if _type != "**":
		var first := _star_or(_named)
		if _type != ":":
			if _type == "for":
				var out := _comprehension("set", first, at)
				_need("}")
				return out
			return _node("set", _items(first, "}"), null, null, null, at)
		_next()
		var value := _expression()
		if _type == "for":
			var out := _comprehension("dict", [first, value], at)
			_need("}")
			return out
		at.a.append([first, value])
		if not _eat(","):
			_close("}")
			return _node("dict", at.a, null, null, null, at)
	while _type != "}" and not failed:
		if _eat("**"):
			at.a.append([null, _bitwise(1)])
		else:
			var key := _expression()
			if not _eat(":"):
				if not failed:
					error("Za klíčem slovníku chybí dvojtečka.", "':' expected after dictionary key", "Piš klíč: hodnota.", "Write key: value.")
				break
			at.a.append([key, _expression()])
		if not _eat(","):
			break
	_close("}")
	return _node("dict", at.a, null, null, null, at)


## Texty za sebou se spojí do jednoho.
func _strings() -> Ast:
	var out := _node("const", "")
	var parts: Array = []
	var plain := true
	while (_type == "STRING" or _type == "FSTRING") and not failed:
		if _type == "STRING":
			parts.append(tokens[_at][1])
		else:
			plain = false
			for part: Variant in tokens[_at][1]:
				parts.append(part if part is String else _field(part))
		_next()
	if plain:
		out.a = "".join(PackedStringArray(parts))
		return out
	out.t = "join"
	out.a = parts
	out.tall = 1 + _tall(parts)
	return out


## Výraz ve složených závorkách f-stringu. Vrací uzel field, u {x=} dvojici [text, field] sloučí volající.
func _field(field: Dictionary) -> Ast:
	var outer := tokens
	var at := _at
	tokens = field.tokens
	_at = 0
	_type = tokens[0][0]
	var value := _star_expressions()
	if not failed and _type != "NEWLINE":
		unexpected()
	_no_star(value)
	tokens = outer
	_at = at
	_type = tokens[_at][0] if not failed else "END"
	var spec: Variant = null
	if not field.spec.is_empty():
		spec = _node("join", field.spec.map(func(part): return part if part is String else _field(part)))
	var out := _node("field", value, field.conversion, spec, field.debug)
	out.line = field.line
	out.col = field.col
	return out


# ---------------------------------------------------------------- match

## match je příkaz, jen když řádek končí dvojtečkou a pod ním je odsazené case.
func _is_match() -> bool:
	if _peek() in ["=", ".", ",", ")", ":", "NEWLINE", "END"] or _peek() in AUGMENTED:
		return false
	var open := 0
	for i in range(_at + 1, tokens.size() - 1):
		var type: String = tokens[i][0]
		if type in ["(", "[", "{"]:
			open += 1
		elif type in [")", "]", "}"]:
			open -= 1
		elif type == "NEWLINE":
			return tokens[i - 1][0] == ":"
		elif type == ":" and open == 0:
			return tokens[i + 1][0] == "NEWLINE"
	return false


func _match() -> Ast:
	var n := _node("match")
	count += 1
	_next()
	n.a = _star_expressions(_named)
	n.b = []
	_need_colon("match")
	_need("NEWLINE")
	if not _eat("INDENT"):
		if not failed:
			error("Pod match chybí odsazené case.", "expected an indented block after 'match' statement on line %d" % n.line, "Přidej řádek case hodnota:", "Add a line case value:", "IndentationError")
		return n
	while _type != "DEDENT" and _type != "END" and not failed:
		if _type != "NAME" or tokens[_at][1] != "case":
			error("V match smí být jen case.", "expected 'case'", "Začni řádek slovem case.", "Start the line with case.")
			return n
		var line: int = tokens[_at][2]
		_next()
		var pattern := _open_pattern()
		if not failed:
			_captures(pattern)
		var guard: Variant = _named() if _eat("if") else null
		if not n.b.is_empty() and n.b.back()[1] == null and _catches_all(n.b.back()[0]):
			_unreachable(n.b.back()[0])
		n.b.append([pattern, guard, _suite("'case' statement", line)])
	_eat("DEDENT")
	return n


static func _catches_all(pattern: Ast) -> bool:
	return pattern.t == "p_name" or pattern.t == "p_or" and pattern.a.back().t == "p_name"


func _unreachable(pattern: Ast) -> void:
	var last: Ast = pattern.a.back() if pattern.t == "p_or" else pattern
	error_at(last, "Tenhle vzor zachytí všechno, další se neprovedou.",
		"wildcard makes remaining patterns unreachable" if last.a == null else "name capture '%s' makes remaining patterns unreachable" % last.a,
		"Přesuň ho na konec. Konstantu piš s tečkou, třeba Barva.CERVENA.", "Move it to the end. Write a constant with a dot, such as Color.RED.")


## Jména, která vzor zachytí. Žádné se nesmí opakovat a možnosti oddělené | musí zachytit stejná.
func _captures(pattern: Ast) -> Dictionary:
	var out := {}
	match pattern.t:
		"p_name", "p_star":
			if pattern.a != null:
				out[pattern.a] = true
		"p_seq":
			for part: Ast in pattern.a:
				_merge_captures(out, _captures(part), part)
		"p_map":
			for pair: Array in pattern.a:
				_merge_captures(out, _captures(pair[1]), pair[1])
			if pattern.b != null:
				_merge_captures(out, {pattern.b: true}, pattern)
		"p_class":
			for part: Ast in pattern.b:
				_merge_captures(out, _captures(part), part)
			for pair: Array in pattern.c:
				_merge_captures(out, _captures(pair[1]), pair[1])
		"p_as":
			out = _captures(pattern.a)
			_merge_captures(out, {pattern.b: true}, pattern)
		"p_or":
			out = _captures(pattern.a[0])
			for i in pattern.a.size():
				var part: Ast = pattern.a[i]
				if part.t == "p_name" and i < pattern.a.size() - 1:
					_unreachable(part)
				var found := _captures(part)
				if found.size() != out.size() or not out.has_all(found.keys()):
					error_at(part, "Možnosti oddělené | musí zachytit stejná jména.", "alternative patterns bind different names", "Použij v každé možnosti stejné proměnné.", "Use the same variables in every alternative.")
	return out


func _merge_captures(all: Dictionary, found: Dictionary, at: Ast) -> void:
	for key: String in found:
		if all.has(key):
			error_at(at, "Jméno %s je ve vzoru dvakrát." % key, "multiple assignments to name '%s' in pattern" % key, "Přejmenuj jedno z nich.", "Rename one of them.")
		all[key] = true


func _open_pattern() -> Ast:
	var first := _pattern(true)
	if _type != ",":
		if first.t == "p_star":
			return _node("p_seq", [first], null, null, null, first)
		return first
	var items := [first]
	while _eat(","):
		if _type == ":" or _type == "if":
			break
		items.append(_pattern(true))
	return _node("p_seq", items, null, null, null, first)


func _pattern(star := false) -> Ast:
	if star and _type == "*":
		var n := _node("p_star")
		_next()
		var key := _name()
		n.a = null if key == "_" else key
		return n
	var first := _closed_pattern()
	if _type == "|":
		var items := [first]
		while _eat("|"):
			items.append(_closed_pattern())
		first = _node("p_or", items, null, null, null, first)
	if _eat("as"):
		var key := _name()
		if key == "_":
			error_at(first, "Za as patří jméno.", "cannot use '_' as a target", "Zvol jméno proměnné.", "Choose a variable name.")
		return _node("p_as", first, key, null, null, first)
	return first


func _closed_pattern() -> Ast:
	var at := _node("p_value")
	match _type:
		"None", "True", "False":
			at.t = "p_const"
			at.a = {"True": true, "False": false}.get(_type)
			_next()
			return at
		"NUMBER", "STRING", "FSTRING", "-":
			at.a = _bitwise(5)
			if not at.a.t in ["const", "join"] and not failed:
				error_at(at.a, "Ve vzoru nejde počítat.", "patterns may only match literals and attribute lookups", "Spočítej hodnotu předem, nebo použij case x if podmínka.", "Compute the value first, or use case x if condition.")
			return at
		"(", "[":
			var end := ")" if _type == "(" else "]"
			_next()
			var items: Array = []
			var comma := false
			while _type != end and not failed:
				items.append(_pattern(true))
				comma = _eat(",")
				if not comma:
					break
			_need(end)
			if end == ")" and items.size() == 1 and not comma and items[0].t != "p_star":
				return items[0]
			return _node("p_seq", items, null, null, null, at)
		"{":
			return _map_pattern(at)
		"NAME":
			var name: String = tokens[_at][1]
			if _peek() != "." and _peek() != "(":
				at.t = "p_name"
				at.a = null if name == "_" else _mangle(name)
				_next()
				return at
			var value := _node("name")
			value.a = _name()
			while _eat("."):
				value = _node("attr", value, _name(), null, null, at)
			at.a = value
			if _type != "(":
				return at
			return _class_pattern(at)
	unexpected()
	return at


func _map_pattern(at: Ast) -> Ast:
	_next()
	at.t = "p_map"
	at.a = []
	while _type != "}" and not failed:
		if _eat("**"):
			at.b = _name()
		else:
			var key := _closed_pattern()
			if not key.t in ["p_value", "p_const"]:
				error_at(key, "Klíč ve vzoru musí být konstanta.", "mapping pattern keys may only match literals and attribute lookups", "Piš třeba {\"jmeno\": x}.", "Write for example {\"name\": x}.")
			_need(":")
			at.a.append([key, _pattern()])
		if not _eat(","):
			break
	_need("}")
	at.tall = 1 + _tall(at.a)
	return at


func _class_pattern(at: Ast) -> Ast:
	_next()
	at.t = "p_class"
	at.b = []
	at.c = []
	while _type != ")" and not failed:
		if _type == "NAME" and _peek() == "=":
			var key := _name()
			_next()
			at.c.append([key, _pattern()])
		else:
			if not at.c.is_empty():
				error("Vzor bez jména je za pojmenovaným.", "positional patterns follow keyword patterns", "Vzory bez jména patří dopředu.", "Patterns without a name go first.")
			at.b.append(_pattern())
		if not _eat(","):
			break
	_need(")")
	at.tall = 1 + maxi(_tall(at.b), _tall(at.c))
	return at
