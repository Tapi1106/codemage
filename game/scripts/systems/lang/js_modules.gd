extends RefCounted
## Projekt JavaScriptu z více souborů. Podporuje oba zápisy modulů: import a export i require a module.exports.
## Každý soubor kromě main.js se obalí funkcí, takže jeho jména jinde nejsou vidět, a jeho exporty drží skrytá konstanta.
## Zjednodušení: import je kopie hodnoty (změnu export let importující soubor nevidí) a soubory se nesmějí volat v kruhu.

const Lexer := preload("res://scripts/systems/lang/js_lexer.gd")
const Files := preload("res://scripts/systems/lang/source_files.gd")
const MAIN := "main.js"
const STARTERS := ["const", "let", "var", "function", "class", "export", "import", "if", "for", "while", "do", "switch", "return", "throw", "try"]


class Module extends RefCounted:
	var name: String
	var line: int
	var head: Array = []           ## importy, platí od začátku souboru
	var body: Array = []
	var modern := false            ## import a export
	var common := false            ## require a module.exports
	var exports := {}              ## venkovní jméno -> místní
	var needs: Array = []          ## jména souborů
	var wants: Array = []          ## [soubor, jméno, token]
	var state := 0


var modules := {}                  ## jméno souboru -> Module
var order: Array = []              ## nejdřív ty, na kterých ostatní závisí; main.js poslední
var _rt
var _failed := false
var _closing := {}                 ## otevírací token -> uzavírací
var _open: Array = []              ## otevřené závorky přidaných tokenů


func read(code: String, rt) -> bool:
	_rt = rt
	var files := Files.parts(code, MAIN)
	if not Files.sound(rt, files, MAIN):
		return false
	for part in files:
		var module := Module.new()
		module.name = part.name
		module.line = part.line
		modules[part.name] = module
	for part in files:
		var tokens := Lexer.new().scan(part.text, rt)
		if rt.has_errors():
			return false
		for token in tokens:
			if token.match >= 0:
				_closing[token] = tokens[token.match]
		_split(modules[part.name], tokens)
		if _failed:
			return false
	_check_exports()
	if not _failed:
		_visit(modules[MAIN])
	return not _failed


## Samotný soubor bez obalu. Odhalí jména, která zapomněl importovat a zná je jen jiný soubor.
func alone(module: Module) -> Array[Lexer.Token]:
	var out := []
	var like := _token("", null, module)
	for name in module.needs:
		out.append_array(_made("let %s = { } ;" % _hidden(name), like))
	out.append_array(_content(module))
	return _finish(out, like)


func whole() -> Array[Lexer.Token]:
	var out := []
	var like: Lexer.Token
	for module: Module in order:
		like = _token("", null, module)
		if module.name == MAIN:
			out.append_array(_content(module))
			break
		out.append_array(_made("const %s = ( ( ) => {" % _hidden(module.name), like))
		out.append_array(_content(module))
		if module.modern:
			out.append_array(_made("return {", like))
			for name in module.exports:
				out.append_array(_made("%s : %s ," % [name, module.exports[name]], like))
			out.append_array(_made("} ; } ) ( ) ;", like))
		else:
			out.append_array(_made("return module . exports ; } ) ( ) ;", like))
	return _finish(out, like)


func _content(module: Module) -> Array:
	var out := []
	var body := module.body
	if body.size() > 1 and body[0].type == Lexer.TEXT and body[1].text == ";":    # "use strict"
		out = body.slice(0, 2)
		body = body.slice(2)
	if module.common:
		out.append_array(_made("let module = { exports : { } } ; let exports = module . exports ;", _token("", null, module)))
	return out + module.head + body


func _finish(list: Array, like: Lexer.Token) -> Array[Lexer.Token]:
	var out: Array[Lexer.Token] = []
	out.assign(list)
	var end := _token("", out.back() if not out.is_empty() else like, null)
	end.type = Lexer.END
	end.newline = true
	out.append(end)
	var places := {}
	for i in out.size():
		places[out[i]] = i
	for token in out:
		token.match = places.get(_closing.get(token), -1)
	return out


# ---------------------------------------------------------------- čtení souboru

func _split(module: Module, t: Array[Lexer.Token]) -> void:
	var i := 0
	var depth := 0
	while t[i].type != Lexer.END and not _failed:
		var token := t[i]
		var member := i > 0 and t[i - 1].text in [".", "?."] and t[i - 1].type == Lexer.MARK
		if token.type == Lexer.KEYWORD and depth == 0 and not member:
			if token.text == "import" and t[i + 1].text not in ["(", "."]:
				i = _import(module, t, i)
				continue
			if token.text == "export":
				i = _export(module, t, i)
				continue
		if token.type == Lexer.WORD and not member:
			if token.text == "require" and t[i + 1].text == "(" and t[i + 2].type == Lexer.TEXT and t[i + 3].text == ")":
				var name := _source(module, t[i + 2], false)
				module.body.append(_token(_hidden(name), token, null))
				module.common = true
				i += 4
				continue
			if token.text == "require" and t[i + 1].text == "." and t[i + 2].text == "main" and t[i + 3].text == "===" and t[i + 4].text == "module":
				module.body.append(_token("true" if module.name == MAIN else "false", token, null))
				i += 5
				continue
			if token.text in ["module", "exports"] and t[i + 1].text != ":":
				module.common = true
		if token.type == Lexer.MARK:
			if token.text in ["(", "[", "{"]:
				depth += 1
			elif token.text in [")", "]", "}"]:
				depth -= 1
		module.body.append(token)
		i += 1
	if module.modern and module.common and not _failed:
		_fail(module.body[0] if module.body else t[0], "Soubor %s míchá import a export s require a module.exports." % module.name, "The file %s mixes import and export with require and module.exports." % module.name,
			"Vyber si jeden zápis pro celý soubor.", "Choose one style for the whole file.")
	if not module.modern:
		module.common = true


## Vrátí číslo tokenu za importem.
func _import(module: Module, t: Array[Lexer.Token], i: int) -> int:
	var start := t[i]
	module.modern = true
	i += 1
	if t[i].type == Lexer.TEXT:                        # import "./priprava.js"
		_source(module, t[i], true)
		return _after(t, i + 1)
	var main: Lexer.Token = null
	var all: Lexer.Token = null
	var picked := []
	if t[i].type == Lexer.WORD:
		main = t[i]
		i += 1
		if t[i].text == ",":
			i += 1
	if t[i].text == "*" and t[i + 1].text == "as" and t[i + 2].type == Lexer.WORD:
		all = t[i + 2]
		i += 3
	elif t[i].text == "{":
		i = _names(t, i + 1, picked)
	if t[i].text != "from" or t[i + 1].type != Lexer.TEXT:
		_fail(t[i], "Import nejde přečíst.", "Cannot read the import.", "Napiš import { Sklad } from \"./sklad.js\";", "Write import { Stock } from \"./stock.js\";")
		return i
	var name := _source(module, t[i + 1], true)
	if _failed:
		return i
	var source := _hidden(name)
	if main != null:
		picked.push_front([_token("default", main, null), main])
	if all != null:
		_give(module, start, "const %s = %s ;" % [all.text, source], [all])
	for pair in picked:
		module.wants.append([name, pair[0].text, pair[0]])
		_give(module, start, "const { %s : %s } = %s ;" % [pair[0].text, pair[1].text, source], [pair[1]])
	return _after(t, i + 2)


## Přidá import; jméno v něm ukazuje na místo, kde ho hráč napsal.
func _give(module: Module, start: Lexer.Token, text: String, own: Array) -> void:
	var made := _made(text, start)
	for token in made:
		for source: Lexer.Token in own:
			if token.text == source.text and token.type == Lexer.WORD:
				token.line = source.line
				token.col = source.col
				token.to = source.to
	module.head.append_array(made)


func _export(module: Module, t: Array[Lexer.Token], i: int) -> int:
	module.modern = true
	var next := t[i + 1]
	match next.text:
		"default":
			var named := _declared(t, i + 2)
			if named != null:
				module.exports["default"] = named.text
			else:
				module.exports["default"] = "%default"
				module.body.append_array(_made("const %default =", t[i]))
			return i + 2
		"function", "class", "async":
			var named := _declared(t, i + 1)
			if named != null:
				module.exports[named.text] = named.text
				return i + 1
		"const", "let", "var":
			var names := _variables(t, i + 2)
			if not names.is_empty():
				for name in names:
					module.exports[name] = name
				return i + 1
		"{":
			var picked := []
			var end := _names(t, i + 2, picked)
			if not _failed and t[end].text != "from":
				for pair in picked:
					module.exports[pair[1].text] = pair[0].text
				return _after(t, end)
	if not _failed:
		_fail(next, "Tenhle zápis exportu tady neumím.", "This form of export is not supported here.", "Napiš export před function, class nebo const, nebo export { jmeno };", "Write export before function, class or const, or export { name };")
	return i + 1


## Token se jménem funkce nebo třídy, která začíná na i. Bez jména null.
func _declared(t: Array[Lexer.Token], i: int) -> Lexer.Token:
	if t[i].text == "async" and t[i + 1].text == "function":
		i += 1
	if t[i].type != Lexer.KEYWORD or t[i].text not in ["function", "class"]:
		return null
	i += 2 if t[i + 1].text == "*" else 1
	return t[i] if t[i].type == Lexer.WORD else null


func _variables(t: Array[Lexer.Token], i: int) -> Array:
	var out := []
	var depth := 0
	var expected := true
	while t[i].type != Lexer.END:
		var token := t[i]
		if expected:
			if token.type != Lexer.WORD:
				return []
			out.append(token.text)
			expected = false
		elif token.type == Lexer.MARK and token.text in ["(", "[", "{"]:
			depth += 1
		elif token.type == Lexer.MARK and token.text in [")", "]", "}"]:
			depth -= 1
		elif depth == 0 and (token.text == ";" and token.type == Lexer.MARK or token.newline and token.type == Lexer.KEYWORD and token.text in STARTERS):
			break
		elif depth == 0 and token.text == "," and token.type == Lexer.MARK:
			expected = true
		i += 1
	return out


## Seznam { a, b as c }. Dvojice [první jméno, jméno za as], vrátí místo za závorkou.
func _names(t: Array[Lexer.Token], i: int, out: Array) -> int:
	while t[i].text != "}":
		if t[i].type not in [Lexer.WORD, Lexer.KEYWORD]:
			_fail(t[i], "Tady čekám jméno.", "Expected a name here.", "Jména odděl čárkou: { prvni, druhe }.", "Separate names with commas: { first, second }.")
			return i
		var pair := [t[i], t[i]]
		i += 1
		if t[i].text == "as":
			pair[1] = t[i + 1]
			i += 2
		out.append(pair)
		if t[i].text == ",":
			i += 1
	return i + 1


func _after(t: Array[Lexer.Token], i: int) -> int:
	return i + 1 if t[i].text == ";" and t[i].type == Lexer.MARK else i


## Jméno souboru z cesty v importu.
func _source(module: Module, token: Lexer.Token, modern: bool) -> String:
	var path := token.text
	if not path.begins_with("./"):
		if modules.has(path) or modules.has(path + ".js"):
			_fail(token, "Vlastní soubor potřebuje na začátku ./", "Your own file needs ./ at the beginning.", "Napiš \"./%s\"." % path, "Write \"./%s\"." % path)
		else:
			_fail(token, "Modul %s ve hře není." % path, "The module %s is not available in the game." % path, "Použij vlastní soubory, třeba \"./sklad.js\".", "Use your own files, such as \"./stock.js\".")
		return ""
	var name := path.substr(2)
	if not modules.has(name) and modules.has(name + ".js"):
		if modern:
			_fail(token, "V importu musí být i přípona .js.", "An import needs the .js extension.", "Napiš \"%s.js\"." % path, "Write \"%s.js\"." % path)
		name += ".js"
	if not modules.has(name):
		_fail(token, "Soubor %s v projektu není." % name, "The project has no file %s." % name, "Projekt má soubory: %s." % ", ".join(modules.keys()), "The project has the files: %s." % ", ".join(modules.keys()))
	elif name not in module.needs:
		module.needs.append(name)
	return name


func _check_exports() -> void:
	for module: Module in modules.values():
		for want in module.wants:
			var from: Module = modules[want[0]]
			if from.modern and not from.exports.has(want[1]):
				if want[1] == "default":
					_fail(want[2], "Soubor %s nemá export default." % from.name, "The file %s has no default export." % from.name, "Napiš import { jmeno } se složenými závorkami.", "Write import { name } with curly braces.")
				else:
					_fail(want[2], "Soubor %s neexportuje %s." % [from.name, want[1]], "The file %s does not export %s." % [from.name, want[1]], "Přidej v něm před %s slovo export." % want[1], "Add export before %s there." % want[1])


func _visit(module: Module) -> void:
	module.state = 1
	for name in module.needs:
		var next: Module = modules[name]
		if next.state == 1:
			_fail(_token("", null, module), "Soubory %s a %s se navzájem potřebují." % [module.name, name], "The files %s and %s need each other." % [module.name, name],
				"Společnou část přesuň do třetího souboru.", "Move the shared part into a third file.")
		elif next.state == 0:
			_visit(next)
		if _failed:
			return
	module.state = 2
	order.append(module)


# ---------------------------------------------------------------- tokeny

func _hidden(name: String) -> String:
	return "%" + name


## Nový token na místě tokenu like, nebo na řádku se značkou souboru.
func _token(text: String, like: Lexer.Token, module: Module) -> Lexer.Token:
	var token := Lexer.Token.new()
	token.text = text
	token.type = Lexer.KEYWORD if text in Lexer.KEYWORDS else (Lexer.MARK if text in Lexer.MARKS else Lexer.WORD)
	token.line = like.line if like != null else module.line
	token.col = like.col if like != null else 1
	token.from = like.from if like != null else 0
	token.to = like.to if like != null else 0
	return token


## Tokeny z textu odděleného mezerami. Závorky smějí skončit až v dalším kusu.
func _made(text: String, like: Lexer.Token) -> Array:
	var out := []
	for word in text.split(" "):
		var token := _token(word, like, null)
		token.newline = out.is_empty()
		out.append(token)
		if word in ["(", "[", "{"]:
			_open.append(token)
		elif word in [")", "]", "}"]:
			_closing[_open.pop_back()] = token
	return out


func _fail(token: Lexer.Token, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		_failed = true
		_rt.report(token.line, token.col, maxi(token.to - token.from, 1), "module", cs, en, hint_cs, hint_en)
