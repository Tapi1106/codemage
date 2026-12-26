extends "res://scripts/systems/lang/typed_syntax.gd"
## Příkazy a deklarace C# a Javy.

const Files := preload("res://scripts/systems/lang/source_files.gd")
const JAVA_MODIFIERS := ["public", "private", "protected", "static", "final", "abstract", "native", "synchronized", "transient",
	"volatile", "strictfp", "default", "sealed", "non-sealed"]
const CSHARP_MODIFIERS := ["public", "private", "protected", "internal", "static", "readonly", "sealed", "abstract", "virtual", "override",
	"new", "partial", "async", "extern", "unsafe", "volatile", "required", "const", "file"]
const EXPRESSION_STATEMENTS := ["set", "call", "pre", "post", "new", "bad", "cond", "throw_e"]

var types: Array = []           ## deklarace tříd na nejvyšší úrovni
var members: Array = []         ## metody a pole mimo třídu (Java)
var top: Array = []             ## příkazy mimo funkce (C#), i s místními funkcemi
var packages: Array = []        ## using a import
var spaces := {}                ## jmenné prostory programu
var statements := 0
var _side_file := ""            ## jméno souboru projektu, když to není ten hlavní
var _space := ""                ## jmenný prostor, ve kterém se právě čte
var _mixed := false           ## za třídou už stála funkce


func parse(runtime: RefCounted, code: String) -> void:
	rt = runtime
	java = rt.dialect == "java"
	if not code.contains("// ===== soubor: "):
		_read_file(code)
		return
	var main := "Main.java" if java else "Program.cs"
	var files := Files.parts(code, main)
	bad = not Files.sound(rt, files, main)
	for part in files:
		if bad:
			return
		var known := types.size()
		tokens.clear()
		index = 0
		_space = ""
		_side_file = part.name if part.name != main else ""
		_read_file(part.text)
		if not bad and part.name != main:
			_check_side_file(part, types.slice(known))


## Mimo hlavní soubor smějí být jen třídy. V Javě se veřejná třída jmenuje jako soubor.
func _check_side_file(part: Files.Part, own: Array) -> void:
	for d in own:
		d.own_file = true
		if java and "public" in d.mods and d.name + ".java" != part.name:
			var at := Token.new()
			at.l = d.l
			at.c = d.c
			fail(at, "Veřejná třída %s musí být v souboru %s.java." % [d.name, d.name], "The public class %s must be in the file %s.java." % [d.name, d.name],
				"Přejmenuj soubor, nebo smaž slovo public.", "Rename the file or remove the word public.")


func _outside_class() -> bool:
	if _side_file != "":
		fail(here(), "V souboru %s je kód mimo třídu." % _side_file, "The file %s has code outside a class." % _side_file,
			"Příkazy a samotné funkce patří jen do hlavního souboru. Tady je dej do třídy.", "Statements and loose functions belong only in the main file. Put them into a class here.")
	return _side_file != ""


func _read_file(code: String) -> void:
	lex(code)
	if bad:
		return
	_headers()
	while not bad and here().kind != END:
		if eat(";"):
			continue
		if peek() == "}":
			fail(here(), "Tahle závorka } nemá začátek.", "This closing bracket } has no opening bracket.", "Smaž ji, nebo zkontroluj závorky nad ní.", "Delete it or check the brackets above.")
		elif java:
			_java_top()
		else:
			_csharp_top()


# ---------------------------------------------------------------- nejvyšší úroveň

func _headers() -> void:
	while not bad:
		if peek() == ("package" if java else "namespace"):
			take()
			var around := _space
			_space += _path()
			for i in _space.get_slice_count("."):
				spaces[".".join(_space.split(".").slice(0, i + 1))] = true
			_space += "."
			if java or peek() == ";":
				need(";")
			else:
				need("{")
				_headers()
				while not bad and peek() != "}":
					if here().kind == END:
						missing("}")
						return
					types.append(declaration(annotations() + modifiers()))
					_headers()
				need("}")
				_space = around
		elif java and peek() == "import":
			var t := take()
			eat("static")
			if is_word() and peek() == "module" and is_word(1):
				take()
			packages.append([t, _path(true)])
			need(";")
		elif not java and peek() == "global" and here(1).s == "using":
			take()
		elif not java and peek() == "using" and here(1).s != "(" and (here(1).s == "static" or is_word(1)) and here(2).s in [";", ".", "="] or not java and peek() == "using" and here(1).s == "static":
			var t := take()
			var start := "static " if eat("static") else ""
			if here(1).s == "=":
				var name := ident()
				take()
				packages.append([t, "=", name, type()])
			else:
				packages.append([t, start + _path()])
			need(";")
		else:
			return


func _path(star := false) -> String:
	var out := ident()
	while not bad and eat("."):
		if star and eat("*"):
			return out + ".*"
		out += "." + ident()
	return out


func _is_type_start(i := 0) -> bool:
	var s := here(i).s
	if here(i).kind == KEYWORD and s in ["class", "interface", "enum", "struct", "delegate"]:
		return true
	if java and s == "@" and here(i + 1).s == "interface":
		return true
	return here(i).kind == WORD and s == "record" and (is_word(i + 1) and here(i + 2).s in ["(", "<", ":", "{", ";"] or here(i + 1).s in ["class", "struct"])


func _java_top() -> void:
	var start := index
	var mods := modifiers()
	if _is_type_start():
		types.append(declaration(mods))
		return
	if _outside_class():
		return
	if peek() == "{" or here().kind == KEYWORD and not PRIMITIVES[java].has(peek()) and peek() != "void":
		index = start
		fail(here(), "Příkaz musí být uvnitř metody.", "A statement must be inside a method.", "Obal ho do void main() { … }.", "Wrap it in void main() { … }.")
		return
	if is_word() and here(1).s in [".", "(", "=", "++", "--", "+="] and skip_type(0) <= 3 and not is_word(maxi(skip_type(0), 0)):
		fail(here(), "Příkaz musí být uvnitř metody.", "A statement must be inside a method.", "Obal ho do void main() { … }.", "Wrap it in void main() { … }.")
		return
	member(mods, members, {"kind": "class", "name": ""})


func _csharp_top() -> void:
	var start := index
	var mods := annotations() + modifiers()
	if _is_type_start():
		types.append(declaration(mods))
		return
	if _outside_class():
		return
	if not mods.is_empty() and mods.any(func(m): return m in ["public", "private", "protected", "internal"]):
		var end := skip_type(0)
		if peek() == "void":
			end = 1
		if end > 0 and is_word(end) and here(end + 1).s in ["(", "<"]:
			top.append(_local_function(mods))
			return
		var name := here(maxi(end, 0))
		fail(here(-1), "Modifikátor %s patří jen dovnitř třídy." % here(-1).s, "The modifier %s belongs only inside a class." % here(-1).s,
			"Smaž ho, nebo dej %s do třídy." % name.s, "Remove it or move %s into a class." % name.s)
		return
	index = start
	if not types.is_empty() and not _loose_order():
		var t := here()
		top.append_array(statement_list())
		if not bad:
			fail(t, "Příkazy mimo třídy musí být před deklaracemi tříd.", "Top-level statements must come before type declarations.", "Přesuň třídy na konec programu.", "Move the classes to the end of the program.")
		return
	var from := top.size()
	top.append_array(statement_list())
	if _mixed:
		for i in range(from, top.size()):
			top[i].after = true


## Úkoly na jednotlivé funkce nejsou celý program: funkce v nich smí stát i za třídou a za ně hra přidává přípravu testu.
func _loose_order() -> bool:
	if top.any(func(s): return s.k != "func" and not s.has("after")):
		return false
	if _is_function():
		_mixed = true
	return _mixed


## Začíná tu místní funkce C#?
func _is_function() -> bool:
	var i := 0
	while here(i).s in ["static", "async", "unsafe", "extern"]:
		i += 1
	var end := i + 1 if here(i).s == "void" else skip_type(i)
	if end < 0 or not is_word(end):
		return false
	if here(end + 1).s == "<":
		end = _skip_arguments(end + 1) - 1
		if end < 0:
			return false
	return here(end + 1).s == "("


# ---------------------------------------------------------------- deklarace tříd

func modifiers() -> Array:
	var out := []
	var known: Array = JAVA_MODIFIERS if java else CSHARP_MODIFIERS
	while not bad:
		out.append_array(annotations())
		var s := peek()
		if java and s == "non" and here(1).s == "-":
			take()
			take()
			take()
			out.append("non-sealed")
			continue
		if not s in known or here().kind == WORD and not (is_word(1) or here(1).kind == KEYWORD or here(1).s == "("):
			break
		if s == "default" and here(1).s in [":", "->"] or s == "new" and is_word(1) and here(2).s in ["(", "{", "<"] or s == "synchronized" and here(1).s == "(":
			break
		if s in ["sealed", "required", "file", "partial", "async"] and here().kind == WORD and here(1).s in ["=", ";", ".", "("]:
			break
		if s in out:
			fail(here(), "Modifikátor %s je tu dvakrát." % s, "The modifier %s is repeated." % s, "Jeden smaž.", "Remove one of them.")
		out.append(s)
		take()
	var access := out.filter(func(m): return m in ["public", "private", "protected", "internal"])
	if not java and access.size() > 1 and not bad and not (access.size() == 2 and "protected" in access and not "public" in access):
		fail(here(-1), "Viditelnost smí být jen jedna.", "Only one access modifier is allowed.", "Nech jen %s." % access[0], "Keep only %s." % access[0])
	if access.size() > 1 and java and not bad:
		fail(here(-1), "Viditelnost smí být jen jedna.", "Only one access modifier is allowed.", "Nech jen %s." % access[0], "Keep only %s." % access[0])
	return out


func type_parameters() -> Array:
	var out := []
	if not eat("<"):
		return out
	while not bad:
		annotations()
		var variance := ""
		if not java and peek() in ["out", "in"]:
			variance = "+" if take().s == "out" else "-"
		var p := node("tparam", here())
		p.name = ident()
		p.variance = variance
		p.bounds = []
		p.rules = []
		if java and eat("extends"):
			p.bounds.append(type())
			while eat("&"):
				p.bounds.append(type())
		out.append(p)
		if not eat(","):
			break
	need(">")
	return out


## where T : class, IComparable<T>, new()
func _constraints(params: Array) -> void:
	while not bad and not java and peek() == "where" and is_word(1):
		take()
		var t := here()
		var name := ident()
		var found := params.filter(func(p): return p.name == name)
		if found.is_empty():
			fail(t, "Typový parametr %s tu není." % name, "There is no type parameter %s here." % name, "Zkontroluj jméno za where.", "Check the name after where.")
			return
		need(":")
		while not bad:
			if peek() in ["class", "struct"]:
				found[0].rules.append(take().s)
				eat("?")
			elif peek() == "new":
				take()
				need("(")
				need(")")
				found[0].rules.append("new")
			elif peek() in ["notnull", "unmanaged"]:
				take()
			else:
				found[0].bounds.append(type())
			if not eat(","):
				break


func declaration(mods: Array) -> Dictionary:
	var kind := take().s if peek() != "@" else "interface"
	if java and here(-1).s == "@":
		take()
	if kind == "record" and peek() in ["class", "struct"]:
		kind = "record struct" if take().s == "struct" else "record"
	if kind == "delegate":
		return _delegate(mods)
	if not kind in ["class", "interface", "enum", "struct", "record", "record struct"]:
		fail(here(-1), "Tady má začínat třída.", "A class should start here.")
		return {}
	var d := node("class", here())
	d.space = _space
	d.kind = kind
	d.mods = mods
	d.name = ident()
	d.tparams = type_parameters()
	d.bases = []
	d.interfaces = []
	d.permits = []
	d.members = []
	if peek() == "(" and (kind in ["record", "record struct"] or not java):
		d.params = parameters()
	elif kind == "record" and java:
		fail(here(), "Za jménem záznamu chybí závorka s jeho hodnotami.", "The record name must be followed by its components.", "Napiš například record %s(int x)." % d.name, "Write for example record %s(int x)." % d.name)
	if java:
		if peek() == ":":
			fail(here(), "V Javě se dědí slovem extends, ne dvojtečkou.", "Java uses extends for inheritance, not a colon.", "Napiš class %s extends Predek." % d.name, "Write class %s extends Parent." % d.name)
		if eat("extends"):
			d.bases.append(type())
			while eat(","):
				if kind != "interface":
					fail(here(), "Třída smí mít jen jednoho předka.", "A class can have only one superclass.", "Další typy přidej jako rozhraní přes implements.", "Add the others as interfaces with implements.")
				d.bases.append(type())
		if eat("implements"):
			while not bad:
				d.interfaces.append(type())
				if not eat(","):
					break
		if peek() == "permits":
			take()
			while not bad:
				d.permits.append(type())
				if not eat(","):
					break
	else:
		if peek() == "extends" or peek() == "implements":
			fail(here(), "V C# se dědí dvojtečkou.", "C# uses a colon for inheritance.", "Napiš class %s : Predek." % d.name, "Write class %s : Parent." % d.name)
		if eat(":"):
			while not bad:
				d.bases.append(type())
				if peek() == "(" and d.bases.size() == 1 and d.has("params"):
					d.base_args = arguments()
				if not eat(","):
					break
		_constraints(d.tparams)
		if kind in ["record", "record struct", "class", "struct", "interface"] and peek() == ";" and (d.has("params") or kind in ["record", "record struct", "class"]):
			take()
			return d
	if kind == "enum":
		_enum_body(d)
	else:
		class_body(d)
	return d


func _delegate(mods: Array) -> Dictionary:
	var d := node("class", here())
	d.kind = "delegate"
	d.mods = mods
	d.ty = _return_type()
	d.l = here().l
	d.c = here().c
	d.n = here().s.length()
	d.name = ident()
	d.tparams = type_parameters()
	d.params = parameters()
	d.bases = []
	d.interfaces = []
	d.permits = []
	d.members = []
	_constraints(d.tparams)
	need(";")
	return d


func _enum_body(d: Dictionary) -> void:
	d.constants = []
	need("{")
	while not bad and peek() != "}" and peek() != ";":
		annotations()
		var e := node("constant", here())
		e.name = ident()
		if java:
			e.args = arguments() if peek() == "(" else []
			if peek() == "{":
				e.body = class_body({"kind": "class", "name": ""})
		elif eat("="):
			e.value = expression()
		d.constants.append(e)
		if not eat(","):
			break
	if java and eat(";"):
		while not bad and peek() != "}":
			_class_member(d)
	elif peek() not in ["}"] and not bad:
		if is_word():
			fail(here(), "Mezi hodnotami výčtu chybí čárka.", "A comma is missing between the enum values.", "Hodnoty odděl čárkou.", "Separate the values with commas.")
		elif java:
			fail(here(), "Za hodnotami výčtu chybí středník.", "A semicolon is missing after the enum values.", "Před metodami výčtu napiš ;.", "Write ; before the enum's methods.")
	_close_body()


func class_body(d: Dictionary) -> Dictionary:
	if not d.has("members"):
		d.members = []
	need("{")
	while not bad and peek() != "}":
		_class_member(d)
	_close_body()
	return d


func _close_body() -> void:
	if here().kind == END:
		missing("}")
	need("}")


func _class_member(d: Dictionary) -> void:
	if here().kind == END:
		missing("}")
		return
	if peek() == ";" and java:
		take()
		return
	var start := index
	var mods := modifiers()
	if _is_type_start():
		var inner := declaration(mods)
		if not inner.is_empty():
			d.members.append(inner)
		return
	if java and peek() == "{":
		var b := node("init_block", here())
		b.static = "static" in mods
		b.body = block()
		d.members.append(b)
		return
	if here().kind == KEYWORD and peek() in ["if", "for", "while", "return", "foreach", "switch", "do", "try", "throw"] or is_word() and here(1).s in [".", "="] and skip_type(0) == 1:
		index = start
		fail(here(), "Příkaz musí být uvnitř metody.", "A statement must be inside a method.", "Přesuň ho do metody.", "Move it into a method.")
		return
	member(mods, d.members, d)


func _return_type() -> Dictionary:
	if peek() == "void":
		return _void_type()
	return type()


## Metoda, konstruktor, pole nebo vlastnost.
func member(mods: Array, out: Array, d: Dictionary) -> void:
	var tparams := type_parameters() if java and peek() == "<" else []
	var t := here()
	if peek() == "~" and not java:
		take()
		take()
		parameters()
		_method_body(node("method", t))
		return
	if is_word() and here(1).s == "(":
		var n := node("ctor", take())
		n.name = t.s
		n.mods = mods
		if t.s != d.name:
			fail(t, "Metodě %s chybí návratový typ." % t.s, "The method %s has no return type." % t.s, "Napiš před ni typ výsledku, nebo void.", "Write the result type before it, or void.")
			return
		n.params = parameters()
		_throws(n)
		if not java and eat(":"):
			n.chain = node("chain", here())
			n.chain.to = peek()
			if not peek() in ["base", "this"]:
				missing("base")
			take()
			n.chain.args = arguments()
		_method_body(n)
		out.append(n)
		return
	if java and d.kind == "record" and is_word() and t.s == d.name and here(1).s == "{":
		var n := node("ctor", take())
		n.name = t.s
		n.mods = mods
		n.compact = true
		n.params = []
		_method_body(n)
		out.append(n)
		return
	if not java and peek() == "event":
		take()
		mods = mods + ["event"]
	if not java and peek() in ["implicit", "explicit"]:
		var n := node("operator", t)
		n.s = take().s
		need("operator")
		n.ty = type()
		n.mods = mods
		n.params = parameters()
		_method_body(n)
		out.append(n)
		return
	var ty := _return_type()
	if bad:
		return
	if not java and peek() == "operator":
		take()
		var n := node("operator", here())
		n.s = take().s
		if n.s == ">" and peek() == ">":
			n.s += take().s
		n.ty = ty
		n.mods = mods
		n.params = parameters()
		_method_body(n)
		out.append(n)
		return
	t = here()
	var explicit := {}
	if not java and is_word() and here(1).s in [".", "<"]:
		var end := _explicit_end()
		if end > 0:
			explicit = _explicit_type(end)
			t = here()
	if not java and peek() == "this":
		var n := node("prop", take())
		n.name = "this"
		n.ty = ty
		n.mods = mods
		n.explicit = explicit
		n.params = parameters("[", "]")
		_accessors(n)
		out.append(n)
		return
	var name := ident()
	if bad:
		return
	if peek() == "(" or peek() == "<":
		var n := node("method", t)
		n.name = name
		n.ty = ty
		n.mods = mods
		n.explicit = explicit
		n.tparams = tparams if java else type_parameters()
		n.params = parameters()
		while java and eat("["):
			need("]")
		_throws(n)
		_constraints(n.tparams)
		_method_body(n, d.get("kind", "") == "interface" or "abstract" in mods or "extern" in mods or "native" in mods or not java and "partial" in mods)
		out.append(n)
		return
	if ty.k == "ty" and ty.s == "void":
		if peek() == "{" or peek() == ";" and java:
			fail(here(), "Metodě %s chybí závorky na parametry." % name, "The method %s has no parameter list." % name, "Napiš %s()." % name, "Write %s()." % name)
		else:
			fail_node(ty, "Pole nemůže mít typ void.", "A field cannot be void.", "Napiš skutečný typ, například int.", "Write an actual type, for example int.")
		return
	if not java and (peek() == "{" or peek() == "=>"):
		var n := node("prop", t)
		n.name = name
		n.ty = ty
		n.mods = mods
		n.explicit = explicit
		_accessors(n)
		out.append(n)
		return
	var f := node("field", t)
	f.ty = ty
	f.mods = mods
	index -= 1
	f.vars = _variables()
	need(";")
	out.append(f)


## Explicitní implementace rozhraní: IEnumerator IEnumerable.GetEnumerator(). Vrací index poslední tečky.
func _explicit_end() -> int:
	var i := 0
	var last := -1
	while true:
		if not is_word(i):
			return last if here(i).s == "this" else -1
		if here(i + 1).s == "<":
			var end := _skip_arguments(i + 1)
			if end < 0 or here(end).s != ".":
				return last
			last = end
			i = end + 1
		elif here(i + 1).s == ".":
			last = i + 1
			i += 2
		else:
			return last
	return last


func _explicit_type(end: int) -> Dictionary:
	var dot := here(end)
	dot.s = "\u0001."
	var out := type()
	take()
	return out


func _throws(n: Dictionary) -> void:
	n.throws = []
	if java and eat("throws"):
		while not bad:
			n.throws.append(type())
			if not eat(","):
				break


func _method_body(n: Dictionary, may_miss := false) -> void:
	var before := statements
	_method_content(n, may_miss)
	n.count = statements - before


func _method_content(n: Dictionary, may_miss: bool) -> void:
	if peek() == "{":
		n.body = block()
		n.end = node("end", here(-1))
	elif not java and peek() == "=>":
		n.arrow = node("arrow", take())
		n.e = expression()
		need(";")
	elif peek() == ";" and not bad:
		if may_miss:
			take()
		elif here(1).s == "{":
			fail(here(), "Středník před tělem metody je navíc.", "The semicolon before the method body is extra.", "Smaž středník.", "Remove the semicolon.")
		else:
			fail(here(), "Metodě chybí tělo.", "The method has no body.", "Místo středníku napiš { … }.", "Write { … } instead of the semicolon.")
	elif may_miss:
		need(";")
	else:
		missing("{")


func parameters(open := "(", close := ")") -> Array:
	need(open)
	var out := []
	while not bad and peek() != close:
		annotations()
		var p := node("param", here())
		p.mods = []
		while peek() in ["final", "this", "params", "ref", "out", "in", "scoped", "readonly"] and (here().kind == KEYWORD or is_word(1)):
			var s := take().s
			if s == "params":
				p.variadic = true
			elif s in ["ref", "out", "in"]:
				p.mode = s
			else:
				p.mods.append(s)
		if is_word() and here(1).s in [",", close] and here().kind == WORD:
			fail(here(), "Parametru %s chybí typ." % peek(), "The parameter %s has no type." % peek(), "Napiš například int %s." % peek(), "Write for example int %s." % peek())
			break
		p.ty = type()
		if java and eat("..."):
			p.variadic = true
			var a := node("arr_ty", here(-1))
			a.a = p.ty
			a.rank = 1
			p.ty = a
		p.l = here().l
		p.c = here().c
		p.n = maxi(here().s.length(), 1)
		p.name = ident()
		while java and peek() == "[":
			take()
			need("]")
			var a := node("arr_ty", here(-1))
			a.a = p.ty
			a.rank = 1
			p.ty = a
		if eat("="):
			if java:
				fail(here(-1), "Java výchozí hodnoty parametrů nemá.", "Java has no default parameter values.", "Napiš druhou metodu s méně parametry.", "Write an overload with fewer parameters.")
			p.default = expression()
		out.append(p)
		if not eat(","):
			if peek() != close and not bad and (is_word() or here().kind == KEYWORD):
				fail(here(), "Mezi parametry chybí čárka.", "A comma is missing between the parameters.", "Parametry odděl čárkou.", "Separate the parameters with commas.")
			break
		if peek() == close:
			_after_comma()
	need(close)
	return out


## Vlastnost C#: { get; private set; } = hodnota, nebo => výraz.
func _accessors(n: Dictionary) -> void:
	if peek() == "=>":
		var arrow := node("arrow", take())
		n.get = {"k": "accessor", "l": n.l, "c": n.c, "n": n.n, "mods": [], "e": expression(), "arrow": arrow}
		need(";")
		return
	need("{")
	while not bad and peek() != "}":
		var mods := modifiers()
		var a := node("accessor", here())
		a.mods = mods
		var name := peek()
		if not name in ["get", "set", "init", "add", "remove"]:
			fail(here(), "Ve vlastnosti smí být jen get, set a init.", "Only get, set and init belong in a property.", "Napiš například { get; set; }.", "Write for example { get; set; }.")
			return
		take()
		if peek() == "{":
			a.body = block()
			a.end = node("end", here(-1))
		elif peek() == "=>":
			a.arrow = node("arrow", take())
			a.e = expression()
			need(";")
		else:
			need(";")
			a.auto = true
		if name == "init":
			a.init = true
			name = "set"
		if n.has(name):
			fail_node(a, "Vlastnost má %s dvakrát." % name, "The property has two %s accessors." % name)
		n[name] = a
	need("}")
	if eat("="):
		n.init = expression()
		need(";")


# ---------------------------------------------------------------- příkazy

func block() -> Array:
	_deeper()
	need("{")
	var out := []
	while not bad and peek() != "}":
		if here().kind == END:
			missing("}")
			break
		out.append_array(statement_list())
	if not bad:
		need("}")
	_depth -= 1
	return out


## Příkaz, u deklarace s víc proměnnými pořád jeden uzel.
func statement_list() -> Array:
	var s := statement()
	return [s] if not s.is_empty() else []


func _body() -> Array:
	if peek() == "{":
		return block()
	var t := here()
	if peek() == ";":
		take()
		return []
	var s := statement()
	if s.get("k", "") in ["decl", "func", "class"] and not bad:
		fail(t, "Deklarace tu musí být ve složených závorkách.", "A declaration must be inside curly brackets here.", "Přidej { a }.", "Add { and }.")
	return [s] if not s.is_empty() else []


func _condition() -> Dictionary:
	need("(")
	if peek() == ")":
		fail(here(), "Podmínka je prázdná.", "The condition is empty.", "Doplň, co má platit.", "Add what should be true.")
	var out := expression()
	if not bad and peek() != ")":
		_missing_separator()
	need(")")
	return out


func statement() -> Dictionary:
	if bad:
		return {}
	_deeper()
	var out := _statement()
	_depth -= 1
	return out


func _statement() -> Dictionary:
	if not java and peek() == "await" and is_word(1) and here(2).s in [".", "("]:
		take()
	var t := here()
	var s := peek()
	if t.kind == MARK:
		if s == "{":
			var n := node("block", t)
			n.body = block()
			return n
		if s == ";":
			take()
			return node("empty", t) if java else {}      # v Javě je i prázdný příkaz za return nedosažitelný
	if java and s == "@":
		annotations()
		return _statement()
	if t.kind == WORD:
		if here(1).s == ":" and here(1).kind == MARK and here(2).s != ":":
			take()
			take()
			var n := node("label", t)
			n.name = t.s
			n.body = statement()
			return n
		if s == "yield" and (here(1).s in ["return", "break"] if not java else here(1).s not in ["=", ".", "++", "--", "(", "["] or here(1).s == "(" and not java):
			return _yield(t)
		if java and s == "yield" and here(1).s == "(":
			return _yield(t)
		if java and s == "foreach" and here(1).s == "(" and is_word(skip_type(2)):
			fail(t, "Java slovo foreach nemá.", "Java has no foreach.", "Napiš for (int x : pole).", "Write for (int x : array).")
			return {}
	elif t.kind == KEYWORD:
		var made := _keyword_statement(t, s)
		if not made.is_empty() or bad:
			return made
	if _is_type_start() or java and s in ["abstract", "final", "static", "sealed", "strictfp"] and _type_after_modifiers():
		var d := declaration(modifiers())
		if not java and not bad:
			fail(t, "Třída nesmí být uvnitř metody.", "A class cannot be inside a method.", "Přesuň ji ven.", "Move it outside.")
		var n := node("class_s", t)
		n.d = d
		return n
	if not java and _is_function():
		return _local_function([])
	statements += 1
	if _is_declaration():
		return _declaration(t)
	var e := expression()
	if bad:
		return {}
	if not e.k in EXPRESSION_STATEMENTS or e.has("paren"):
		_not_a_statement(t, e)
		return {}
	need(";")
	var n := node("expr", t)
	n.e = e
	return n


func _not_a_statement(t: Token, e: Dictionary) -> void:
	if e.k == "name" and is_word() and here().l == t.l:
		fail(t, "Tomuhle příkazu nerozumím.", "This statement is not understood.", "Zkontroluj, jestli je slovo %s napsané správně." % e.s, "Check whether the word %s is spelled correctly." % e.s)
	elif e.k == "bin" and e.s == "==":
		fail_node(e, "Tohle porovnání nic nedělá.", "This comparison does nothing.", "Přiřazení se píše jedním =.", "Assignment uses a single =.")
	elif e.k in ["name", "member"] and peek() == ";":
		fail_node(e, "Samotné jméno není příkaz.", "A name alone is not a statement.", "Metodu zavolej se závorkami: %s()." % e.s, "Call a method with brackets: %s()." % e.s)
	else:
		fail(t, "Tenhle výraz sám nic neudělá.", "This expression does nothing by itself.", "Ulož výsledek do proměnné, nebo ho vypiš.", "Store the result in a variable or print it.")


func _type_after_modifiers() -> bool:
	var i := 0
	while here(i).s in JAVA_MODIFIERS:
		i += 1
	return _is_type_start(i)


func _is_declaration() -> bool:
	if peek() in ["final", "const"]:
		return true
	var end := skip_type(0)
	if end <= 0:
		return false
	var next := here(end)
	if next.kind == WORD:
		return not (next.s in ["is", "as", "in"])
	# int class = 5: jméno je vyhrazené slovo, chybu ohlásí ident()
	return next.kind == KEYWORD and here().kind == KEYWORD and here(end + 1).s in ["=", ";", ","] or \
		here().kind == KEYWORD and next.kind in [NUMBER, END] or here().kind == KEYWORD and next.s in ["=", ";"]


func _declaration(t: Token) -> Dictionary:
	var n := node("decl", t)
	n.mods = []
	while peek() in ["final", "const"]:
		n.mods.append(take().s)
	n.ty = type()
	n.vars = _variables()
	need(";")
	return n


func _variables() -> Array:
	var out := []
	while not bad:
		var v := node("var", here())
		v.name = ident()
		if bad:
			break
		v.dims = 0
		while peek() == "[" and here(1).s == "]":
			if not java:
				fail(here(), "Závorky pole patří k typu.", "The array brackets belong to the type.", "Napiš int[] %s." % v.name, "Write int[] %s." % v.name)
			take()
			take()
			v.dims += 1
		if peek() == "[" and not bad:
			fail(here(), "Pole se takhle nezakládá.", "An array is not created like this.", "Napiš int[] %s = new int[5];" % v.name, "Write int[] %s = new int[5];" % v.name)
		if eat("="):
			if peek() == "{":
				v.init = node("values", here())
				v.init.items = _array_values()
			else:
				v.init = expression()
		elif peek() == "==":
			fail(here(), "Přiřazení se píše jedním =.", "Assignment uses a single =.", "Nahraď == za =.", "Replace == with =.")
		out.append(v)
		if not eat(","):
			break
	return out


func _local_function(mods: Array) -> Dictionary:
	var t := here()
	mods = mods + modifiers()
	var n := node("method", t)
	n.mods = mods
	n.ty = _return_type()
	n.l = here().l
	n.c = here().c
	n.n = here().s.length()
	n.name = ident()
	n.tparams = type_parameters()
	n.params = parameters()
	n.throws = []
	n.explicit = {}
	_constraints(n.tparams)
	_method_body(n)
	return {"k": "func", "l": n.l, "c": n.c, "n": n.n, "m": n}


func _yield(t: Token) -> Dictionary:
	take()
	statements += 1
	var n := node("yield", t)
	if java:
		n.k = "yield_value"
		n.e = expression()
	elif take().s == "break":
		n.k = "yield_break"
	else:
		n.e = expression()
	need(";")
	return n


func _keyword_statement(t: Token, s: String) -> Dictionary:
	match s:
		"if":
			return _if(take())
		"while":
			statements += 1
			var n := node("while", take())
			n.a = _condition()
			n.body = _body()
			return n
		"do":
			statements += 1
			var n := node("do", take())
			n.body = _body()
			need("while")
			n.a = _condition()
			need(";")
			return n
		"for", "foreach":
			statements += 1
			return _for(take())
		"switch":
			statements += 1
			var n := node("switch", take())
			need("(")
			n.a = expression()
			if not java and peek() == ",":
				var items := [n.a]
				while eat(","):
					items.append(expression())
				n.a = node("tuple", t)
				n.a.items = items
				n.a.names = items.map(func(_x): return "")
			need(")")
			return switch_body(n)
		"return":
			statements += 1
			var n := node("return", take())
			if peek() != ";":
				if peek() == "}":
					missing(";")
				n.e = expression()
			need(";")
			return n
		"break", "continue":
			statements += 1
			var n := node(s, take())
			if java and is_word():
				n.label = take().s
			need(";")
			return n
		"throw":
			statements += 1
			var n := node("throw", take())
			if peek() != ";" or java:
				n.e = expression()
			need(";")
			return n
		"try":
			return _try(take())
		"assert":
			statements += 1
			var n := node("assert", take())
			n.a = expression()
			if eat(":"):
				n.b = expression()
			need(";")
			return n
		"using":
			if not java:
				return _using(take())
		"lock", "synchronized":
			var n := node("lock", take())
			n.a = _condition()
			n.body = block()
			return n
		"checked", "unchecked":
			if here(1).s == "{":
				var n := node("checked_s", take())
				n.on = s == "checked"
				n.body = block()
				return n
		"goto":
			statements += 1
			var n := node("goto", take())
			if peek() == "case":
				take()
				n.e = _binary(1)
			elif is_word():
				n.to = take().s
			elif not eat("default"):
				fail(t, "Za goto patří návěstí, case nebo default.", "goto needs a label, case or default.", "Napiš goto konec; a na cílový řádek konec:", "Write goto end; and put end: on the target line.")
			need(";")
			return n
		"else":
			fail(t, "Slovo else nemá svůj if.", "This else has no matching if.", "Zkontroluj závorky a středník před else.", "Check the brackets and the semicolon before else.")
		"catch", "finally":
			fail(t, "Slovo %s nemá svůj try." % s, "This %s has no matching try." % s, "Zkontroluj závorky nad ním.", "Check the brackets above it.")
		"public", "private", "protected":
			fail(t, "Modifikátor %s uvnitř metody být nemůže." % s, "The modifier %s cannot be inside a method." % s, "Smaž ho, nebo zkontroluj, jestli předchozí metoda končí závorkou }.", "Remove it, or check that the previous method ends with }.")
		"void":
			if java:
				fail(t, "Metoda nesmí být uvnitř jiné metody.", "A method cannot be inside another method.", "Zkontroluj, jestli předchozí metoda končí závorkou }.", "Check that the previous method ends with }.")
	return {}


func _if(t: Token) -> Dictionary:
	# Řetěz else if je jeden uzel s víc větvemi, ať se nevnořuje.
	var n := node("if", t)
	n.tests = []
	n.bodies = []
	while not bad:
		statements += 1
		var test := _condition()
		if peek() == ";" and here(1).s == "{" and not bad:
			n.early = node("empty", here())
		n.tests.append(test)
		n.bodies.append(_body())
		if not eat("else"):
			break
		if peek() == "if":
			take()
			continue
		n.other = _body()
		break
	return n


func _for(t: Token) -> Dictionary:
	need("(")
	var saved := index
	var each := {}
	if java:
		eat("final")
	var end := skip_type(0)
	if not java and (peek() == "var" and here(1).s == "(" or peek() == "(") and t.s == "foreach":
		each = node("each", t)
		var target := here()
		if peek() == "var":
			each.target = _declared_tuple(take())
		else:
			each.target = _parenthesized()
		each.name = "$" + str(target.l)
	elif end > 0 and is_word(end) and here(end + 1).s == (":" if java else "in"):
		each = node("each", t)
		each.ty = type()
		each.name_l = here().l
		each.name_c = here().c
		each.name = ident()
	if not each.is_empty():
		if t.s == "for" and not java:
			fail(t, "Průchod kolekcí se v C# píše foreach.", "C# uses foreach to walk a collection.", "Nahraď for slovem foreach.", "Replace for with foreach.")
		need(":" if java else "in")
		each.a = expression()
		need(")")
		each.body = _body()
		return each
	index = saved
	if t.s == "foreach":
		if java:
			fail(t, "Java slovo foreach nemá.", "Java has no foreach.", "Napiš for (int x : pole).", "Write for (int x : array).")
		elif end > 0 and is_word(end) and here(end + 1).s == ":":
			fail(here(end + 1), "V C# patří mezi proměnnou a kolekci slovo in.", "C# uses the word in between the variable and the collection.", "Nahraď dvojtečku slovem in.", "Replace the colon with in.")
		else:
			fail(here(), "Cyklus foreach chce proměnnou a kolekci.", "A foreach loop needs a variable and a collection.", "Napiš foreach (var x in pole).", "Write foreach (var x in array).")
		return each
	var n := node("for", t)
	n.init = []
	if peek() != ";":
		if _is_declaration():
			var d := node("decl", here())
			d.mods = [take().s] if peek() == "final" else []
			d.ty = type()
			d.vars = _variables()
			n.init = [d]
		else:
			n.init = _expressions(";")
	_need_in_for()
	if peek() != ";":
		n.a = expression()
	_need_in_for()
	n.step = _expressions(")") if peek() != ")" else []
	need(")")
	if peek() == ";" and here(1).s == "{":
		fail(here(), "Středník za for ukončí cyklus dřív, než začne.", "The semicolon after for ends the loop too early.", "Smaž středník.", "Remove the semicolon.")
	n.body = _body()
	return n


func _need_in_for() -> void:
	if peek() == "," and not bad or peek() == ")" and not bad:
		fail(here(), "Části cyklu for odděluje středník.", "The parts of a for loop are separated by semicolons.", "Napiš for (int i = 0; i < 5; i++).", "Write for (int i = 0; i < 5; i++).")
	need(";")


func _expressions(_stop: String) -> Array:
	var out := []
	while not bad:
		var t := here()
		var e := expression()
		if bad:
			break
		if not e.k in EXPRESSION_STATEMENTS:
			_not_a_statement(t, e)
			break
		var n := node("expr", t)
		n.e = e
		out.append(n)
		if not eat(","):
			break
	return out


func _try(t: Token) -> Dictionary:
	var n := node("try", t)
	n.resources = []
	if java and eat("("):
		while not bad and peek() != ")":
			if _is_declaration():
				var d := node("decl", here())
				d.mods = [take().s] if peek() == "final" else []
				d.ty = type()
				var v := node("var", here())
				v.name = "_" if eat("_") else ident()
				v.dims = 0
				need("=")
				v.init = expression()
				d.vars = [v]
				n.resources.append(d)
			else:
				var e := node("expr", here())
				e.e = expression()
				n.resources.append(e)
			if not eat(";"):
				break
		need(")")
	if peek() != "{":
		missing("{")
	n.body = block()
	n.catches = []
	while not bad and peek() == "catch":
		var c := node("catch", take())
		if eat("("):
			if java:
				eat("final")
			c.types = [type()]
			while java and eat("|"):
				c.types.append(type())
			if is_word() or java:
				c.name_l = here().l
				c.name_c = here().c
				c.name = "_" if eat("_") else ident()
			need(")")
		elif java:
			missing("(")
		if not java and eat("when"):
			need("(")
			c.guard = expression()
			need(")")
		c.body = block()
		n.catches.append(c)
	if eat("finally"):
		n.cleanup = block()
	if n.catches.is_empty() and not n.has("cleanup") and n.resources.is_empty() and not bad:
		fail(t, "Bloku try chybí catch nebo finally.", "The try block has no catch or finally.", "Doplň catch, který chybu zachytí.", "Add a catch that handles the error.")
	return n


func _using(t: Token) -> Dictionary:
	var n := node("using", t)
	if eat("("):
		if _is_declaration():
			var d := node("decl", here())
			d.mods = []
			d.ty = type()
			d.vars = _variables()
			n.d = d
		else:
			n.e = expression()
		need(")")
		n.body = _body()
		return n
	if peek() == "var" or skip_type(0) > 0 and is_word(skip_type(0)):
		n.d = _declaration(here())
		n.rest = true
		return n
	fail(t, "Za using patří zdroj.", "A resource belongs after using.", "Napiš using var x = new Soubor();", "Write using var x = new Resource();")
	return n
