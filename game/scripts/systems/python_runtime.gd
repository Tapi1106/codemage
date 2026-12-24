extends RefCounted
## Omezený interpret výukové podmnožiny Pythonu. Vstup nikdy nespouští proces ani kód Godotu.

const OPS := {"or": 1, "and": 2, "==": 3, "!=": 3, "<": 3, "<=": 3,
	">": 3, ">=": 3, "in": 3, "not in": 3, "is": 3, "is not": 3,
	"+": 4, "-": 4, "*": 5, "/": 5, "//": 5, "%": 5}
const METHODS := {
	"Mage": {"shoot": 3, "heal": 1, "shield": 2, "dash": 1, "hp": 0, "maxHp": 0,
		"mana": 0, "maxMana": 0, "pos": 0, "facing": 0, "recoverMana": 1},
	"World": {"nearestEnemy": 0, "enemies": 0, "time": 0, "distance": 2, "summon": 0},
	"Familiar": {"pos": 0, "shoot": 3},
	"Enemy": {"hp": 0, "maxHp": 0, "pos": 0, "weakness": 0, "isBoss": 0},
}
const METHODS_PY := {"max_hp": "maxHp", "max_mana": "maxMana", "nearest_enemy": "nearestEnemy", "is_boss": "isBoss", "recover_mana": "recoverMana"}
const GEAR_MAGE_ARGUMENT := {"onHit": 1, "onSpellIncoming": 1, "onCast": 1, "onDash": 0, "onTick": 0, "onEvent": 1}
const ELEMENTS := ["ARCANE", "FIRE", "ICE", "LIGHTNING", "EARTH", "POISON", "WIND", "LIGHT", "SHADOW"]
const ACTIONS := ["Mage.shoot", "Mage.heal", "Mage.shield", "Mage.dash", "World.summon", "Familiar.shoot"]
const NUMBER_LIMIT := 9007199254740991.0

class ApiHandle extends RefCounted:
	var kind: String
	var id: int

	func _init(api_kind: String, entity_id: int) -> void:
		kind = api_kind
		id = entity_id

var _functions := {}
var _rows: Array[Dictionary] = []
var _index := 0
var _lex := RegEx.create_from_string("^(?:[0-9]+(?:\\.[0-9]+)?|[^\\W\\d]\\w*|\"(?:\\\\.|[^\"\\\\])*\"|'(?:\\\\.|[^'\\\\])*'|//|==|!=|<=|>=|[()+*/%,.:<>{}\\[\\]-])")
var _def := RegEx.create_from_string("^def ([^\\W\\d]\\w*)\\(([^()]*)\\):$")
var _assign := RegEx.create_from_string("^([^\\W\\d]\\w*)\\s*(\\+=|-=|\\*=|=(?!=))\\s*(.+)$")
var _indexed_assign := RegEx.create_from_string("^([^\\W\\d]\\w*)\\[(.+)\\]\\s*(\\+=|-=|\\*=|=(?!=))\\s*(.+)$")
var _raise := RegEx.create_from_string("^raise (ValueError|ZeroDivisionError|EOFError|IndexError|KeyError|AssertionError)\\((.*)\\)$")
const EXCEPTIONS := ["ValueError", "ZeroDivisionError", "EOFError", "IndexError", "KeyError", "AssertionError"]
var _exception := ""
var _input_lines := PackedStringArray()
var _input_cursor := 0
var _summoned := false
var _familiar_state := {}
var _for := RegEx.create_from_string("^for ([^\\W\\d]\\w*) in (.+):$")
var _tokens: Array[String] = []
var _token := 0
var _line := 1
var _error := ""
var _error_line := 1
var _statements := 0
var _compiled := false
var _host: Callable
var _steps := 0
var _limit := 0
var _depth := 0
var _loops := 0
var _output := ""
var _stats := {}
var _trace: Array = []
var _trace_limit := 0
var _trace_statements := false
var _stack: Array[String] = []
var _allowed_api: Array = []
var _rng := RandomNumberGenerator.new()


func compile(code: String, flags := {}, _language := "cs") -> Dictionary:
	_functions.clear()
	_rows.clear()
	_index = 0
	_line = 1
	_error = ""
	_statements = 0
	_compiled = false
	_allowed_api = flags.get("api", [])
	if code.length() > 16000:
		_fail("Program je příliš dlouhý.")
	else:
		var lines := code.split("
")
		for i in lines.size():
			_line = i + 1
			var raw := lines[i].trim_suffix("
")
			var clean := raw.strip_edges()
			if clean.is_empty() or clean.begins_with("#"):
				continue
			var indent := raw.length() - raw.strip_edges(true, false).length()
			if indent > 48 or raw.left(indent).contains("	"):
				_fail("Pro odsazení používej mezery.")
				break
			var comment := _comment_index(clean)
			_rows.append({"line": _line, "indent": indent, "text": clean.left(comment).strip_edges()})
		if _error.is_empty():
			_parse_program()
	_compiled = _error.is_empty()
	return {"ok": _compiled, "diagnostics": [] if _compiled else [_diagnostic()], "statements": _statements}


func _comment_index(text: String) -> int:
	var quote := ""
	var escaped := false
	for i in text.length():
		var c := text[i]
		if escaped:
			escaped = false
		elif not quote.is_empty():
			if c == quote:
				quote = ""
			elif c == "\\":
				escaped = true
		elif c in ["\"", "'"]:
			quote = c
		elif c == "#":
			return i
	return text.length()


func _parse_program() -> void:
	while _index < _rows.size() and _error.is_empty():
		var row := _rows[_index]
		_line = row.line
		var m := _def.search(row.text)
		if row.indent != 0 or m == null:
			_fail("Na začátku řádku očekávám definici def název(...):")
			return
		var name := m.get_string(1)
		var args: Array[String] = []
		for raw in m.get_string(2).split(",", false):
			var arg := raw.strip_edges()
			if not arg.is_valid_identifier() or arg in args:
				_fail("Parametry musí být různé názvy bez hodnot.")
				return
			args.append(arg)
		if _functions.has(name):
			_fail("Funkce %s už existuje." % name)
			return
		_index += 1
		_functions[name] = {"args": args, "body": _child_block(0), "line": row.line}


func _child_block(parent_indent: int) -> Array:
	if _index >= _rows.size() or int(_rows[_index].indent) <= parent_indent:
		_fail("Po dvojtečce chybí odsazený blok.")
		return []
	return _block(int(_rows[_index].indent))


func _block(indent: int) -> Array:
	var result := []
	while _index < _rows.size() and _error.is_empty():
		var row := _rows[_index]
		if row.indent < indent:
			break
		_line = row.line
		if row.indent != indent:
			_fail("Neočekávané odsazení.")
			break
		var text: String = row.text
		if text == "else:" or text.begins_with("elif "):
			break
		_index += 1
		_statements += 1
		result.append(_statement(text, indent, row.line))
	return result


func _statement(text: String, indent: int, line: int) -> Dictionary:
	var node := {"kind": "expr", "line": line}
	if text.begins_with("if ") and text.ends_with(":"):
		node.kind = "if"
		node.branches = [{"condition": _expression(text.substr(3, text.length() - 4)), "body": _child_block(indent)}]
		while _index < _rows.size() and _rows[_index].indent == indent and _error.is_empty():
			var row := _rows[_index]
			var next: String = row.text
			if next != "else:" and not (next.begins_with("elif ") and next.ends_with(":")):
				break
			_index += 1
			_line = row.line
			var condition := ["literal", true] if next == "else:" else _expression(next.substr(5, next.length() - 6))
			node.branches.append({"condition": condition, "body": _child_block(indent)})
			if next == "else:":
				break
	elif text == "try:":
		node.kind = "try"
		node.body = _child_block(indent)
		var handlers := {}
		var cleanup: Array = []
		while _index < _rows.size() and _rows[_index].indent == indent and _error.is_empty():
			var row := _rows[_index]
			var next: String = row.text
			if next == "finally:":
				_index += 1
				cleanup = _child_block(indent)
				break
			if not next.begins_with("except ") or not next.ends_with(":"):
				break
			_index += 1
			var exception := next.trim_prefix("except ").trim_suffix(":")
			if not exception in EXCEPTIONS:
				_fail("Neznámý typ výjimky: " + exception)
				break
			handlers[exception] = _child_block(indent)
		if handlers.is_empty() and cleanup.is_empty():
			_fail("Po try musí následovat except nebo finally.")
		node.handlers = handlers
		node.cleanup = cleanup
	elif _raise.search(text) != null:
		var raised := _raise.search(text)
		node.kind = "raise"
		node.exception = raised.get_string(1)
		node.value = ["literal", ""] if raised.get_string(2).is_empty() else _expression(raised.get_string(2))
	elif text.begins_with("assert "):
		node.kind = "assert"
		node.value = _expression(text.trim_prefix("assert "))
	elif text.begins_with("while ") and text.ends_with(":"):
		node.kind = "while"
		node.value = _expression(text.substr(6, text.length() - 7))
		node.body = _child_block(indent)
	elif _for.search(text) != null:
		var m := _for.search(text)
		node.kind = "for"
		node.name = m.get_string(1)
		node.value = _expression(m.get_string(2))
		node.body = _child_block(indent)
	elif text == "pass" or text == "break" or text == "continue":
		node.kind = text
	elif text == "return" or text.begins_with("return "):
		node.kind = "return"
		node.value = ["literal", null] if text == "return" else _expression(text.substr(7))
	else:
		var indexed := _indexed_assign.search(text)
		var m := _assign.search(text) if indexed == null else null
		if indexed != null:
			node.kind = "assign_index"
			node.name = indexed.get_string(1)
			node.index = _expression(indexed.get_string(2))
			node.op = indexed.get_string(3)
			node.value = _expression(indexed.get_string(4))
		elif m:
			node.kind = "assign"
			node.name = m.get_string(1)
			node.op = m.get_string(2)
			node.value = _expression(m.get_string(3))
		else:
			node.value = _expression(text)
	return node


func _expression(source: String) -> Array:
	_tokens.clear()
	_token = 0
	var rest := source.strip_edges()
	while not rest.is_empty() and _error.is_empty():
		var m := _lex.search(rest)
		if not m:
			_fail("Nepodporovaný výraz u „%s“." % rest.left(18))
			break
		_tokens.append(m.get_string())
		rest = rest.substr(m.get_string().length()).strip_edges(true, false)
		if _tokens.size() > 128:
			_fail("Výraz je příliš dlouhý.")
	var tree := _expr(1)
	if _token != _tokens.size():
		_fail("Neočekávaný symbol „%s“." % _peek())
	return tree


func _peek(offset := 0) -> String:
	return _tokens[_token + offset] if _token + offset < _tokens.size() else ""


func _take() -> String:
	var t := _peek()
	_token += 1
	return t


func _accept(t: String) -> bool:
	if _peek() != t:
		return false
	_token += 1
	return true


func _expect(t: String) -> void:
	if not _accept(t):
		_fail("Očekávám „%s“." % t)


func _expr(minimum: int) -> Array:
	if not _error.is_empty():
		return ["literal", null]
	var token := _take()
	var left: Array
	if token in ["-", "+", "not"]:
		left = ["unary", token, _expr(3 if token == "not" else 6)]
	elif token == "(":
		left = _expr(1)
		_expect(")")
	elif token == "[":
		left = ["list", _arguments("]")]
	elif token == "{":
		var entries := []
		while _peek() != "}" and _error.is_empty():
			var key := _expr(1)
			_expect(":")
			entries.append([key, _expr(1)])
			if not _accept(","):
				break
		_expect("}")
		left = ["dict", entries]
	elif token in ["None", "True", "False"]:
		left = ["literal", {"None": null, "True": true, "False": false}[token]]
	elif token.is_valid_float():
		if absf(float(token)) > NUMBER_LIMIT:
			_fail("Číslo je mimo rozsah výukového interpretu.")
		left = ["literal", int(token) if token.is_valid_int() else float(token)]
	elif token.begins_with("\"") or token.begins_with("'"):
		left = ["literal", token.substr(1, token.length() - 2).c_unescape()]
	elif token.is_valid_identifier():
		left = ["name", token]
	else:
		_fail("Chybí hodnota nebo výraz.")
		return ["literal", null]
	var comparison_chain := false
	while _error.is_empty():
		if _accept("("):
			left = ["call", left, _arguments(")")]
		elif _accept("."):
			var member := _take()
			if not member.is_valid_identifier():
				_fail("Chybí název členu.")
			left = ["member", left, member]
		elif _accept("["):
			left = ["index", left, _expr(1)]
			_expect("]")
		else:
			var op := _peek()
			if (op == "not" and _peek(1) == "in") or (op == "is" and _peek(1) == "not"):
				op += " " + _peek(1)
			var precedence: int = OPS.get(op, 0)
			if precedence < minimum:
				break
			_token += 2 if op.contains(" ") else 1
			var right := _expr(precedence + 1)
			if precedence == 3:
				if not comparison_chain:
					left = ["compare", left, []]
				left[2].append([op, right])
				comparison_chain = true
			else:
				left = ["binary", op, left, right]
				comparison_chain = false
	return left


func _arguments(end: String) -> Array:
	var args := []
	while _peek() != end and not _peek().is_empty() and _error.is_empty():
		args.append(_expr(1))
		if not _accept(","):
			break
	_expect(end)
	return args


func _fail(message: String) -> void:
	if _error.is_empty():
		_error = message
		_error_line = _line


func _diagnostic() -> Dictionary:
	return {"line": _error_line, "col": 1, "length": 1, "severity": "error",
		"code": "python", "message": _error, "hint": "Zkontroluj označený řádek a uzavření závorek."}


func has_function(name: String) -> bool:
	return _functions.has(name)


func is_compiled() -> bool:
	return _compiled


func count_statements() -> int:
	return _statements


func explain_line(_number: int) -> String:
	return ""


func set_host(host: Callable) -> void:
	_host = host


func run(entry: String, args: Array, opts := {}) -> Dictionary:
	if not _compiled:
		return {"ok": false, "steps": 0, "errors": [_diagnostic()], "error_kind": "compile", "stats": {}, "output": ""}
	_error = ""
	_exception = ""
	var input := str(opts.get("input", "")).replace("\r\n", "\n")
	if input.ends_with("\n"):
		input = input.left(-1)
	_input_lines = PackedStringArray() if str(opts.get("input", "")).is_empty() else input.split("\n")
	_input_cursor = 0
	_summoned = false
	_steps = 0
	_depth = 0
	_loops = 0
	_stats = {"actions": 0, "loop_iterations": 0, "recursion_depth": 0, "recursive_actions": 0, "nested_loops": false}
	_output = ""
	_trace.clear()
	_trace_limit = int(opts.get("max_trace", 200)) if opts.get("trace", false) else 0
	_trace_statements = opts.get("trace_statements", false)
	_stack.clear()
	_rng.seed = int(opts.get("seed", 1))
	_limit = clampi(int(opts.get("max_steps", 10000)), 1, 20000)
	var arguments := args.duplicate()
	if entry == "cast" and args.size() == 2:
		arguments = [_handle("Mage", int(args[0])), _handle("World", int(args[1]))]
	elif opts.get("gear_hook", false) and GEAR_MAGE_ARGUMENT.has(entry):
		var mage_index: int = GEAR_MAGE_ARGUMENT[entry]
		if mage_index < arguments.size():
			arguments[mage_index] = _handle("Mage", int(arguments[mage_index]))
	var value: Variant = _invoke(entry, arguments)
	var result := {"ok": _error.is_empty(), "steps": _steps, "errors": [] if _error.is_empty() else [_diagnostic()],
		"error_kind": "" if _error.is_empty() else ("step_limit" if _steps >= _limit else "runtime"),
		"value": value, "return_value": value, "exception": _exception, "stats": _stats, "output": _output, "trace": _trace.duplicate()}
	if result.ok and _summoned and opts.get("keep_familiar", false):
		var session = get_script().new()
		session._functions = _functions.duplicate()
		session._allowed_api = _allowed_api.duplicate()
		session._compiled = true
		session._rng.seed = _rng.randi()
		result.familiar = session
	return result


func familiar_step(host: Callable, finish: bool) -> Dictionary:
	set_host(host)
	var luck := _rng.randi()   # náhoda pokračuje, jinak by každý krok házel stejně
	if finish:
		if has_function("on_finish"):
			return run("on_finish", [_familiar_state], {"max_steps": 4000, "seed": luck})
		return {"ok": true, "errors": []}
	return run("update", [_handle("Familiar", 0), _handle("World", Entities.WORLD_ID), _familiar_state],
		{"max_steps": 4000, "seed": luck})


func _tick() -> bool:
	_steps += 1
	if _steps >= _limit:
		_fail("Překročen limit kroků programu.")
	return _error.is_empty()


func _invoke(name: String, args: Array) -> Variant:
	if not _error.is_empty():
		return null
	if not _functions.has(name):
		return _builtin(name, args)
	var fn: Dictionary = _functions[name]
	if fn.args.size() != args.size() or _depth >= 32:
		_fail("Nesprávný počet argumentů nebo příliš hluboké volání funkce %s." % name)
		return null
	var env := {}
	for i in args.size():
		env[fn.args[i]] = args[i]
	_depth += 1
	_stack.append(name)
	_stats.recursion_depth = maxi(_stats.recursion_depth, _stack.count(name))
	var flow := _execute(fn.body, env)
	_stack.pop_back()
	_depth -= 1
	if flow.get("kind", "") in ["break", "continue"]:
		_fail("break a continue patří do cyklu.")
	return flow.get("value")


func _execute(body: Array, env: Dictionary) -> Dictionary:
	for node in body:
		_line = node.line
		if not _tick():
			break
		if _trace_statements and _trace.size() < _trace_limit:
			_trace.append({"line": _line, "statement": true})
		match node.kind:
			"try":
				var flow := _execute_try(node, env)
				if not flow.is_empty():
					return flow
			"raise":
				var message: Variant = _eval(node.value, env)
				if _error.is_empty():
					_throw(node.exception, str(message))
			"assert":
				if not _truthy(_eval(node.value, env)) and _error.is_empty():
					_throw("AssertionError", "Podmínka assert neplatí.")
			"assign_index":
				_assign_index(node, env)
			"return":
				return {"kind": "return", "value": _eval(node.value, env)}
			"break", "continue":
				return {"kind": node.kind}
			"assign":
				var declaration := not env.has(node.name)
				var value: Variant = _eval(node.value, env)
				if not _error.is_empty():
					return {}
				if node.op != "=":
					value = _binary(node.op.left(1), _lookup(node.name, env), value)
					if not _error.is_empty():
						return {}
				env[node.name] = value
				if _trace.size() < _trace_limit:
					_trace.append({"line": node.line, "name": node.name, "type": type_string(typeof(value)),
						"value": str(value), "declaration": declaration, "depth": _depth, "function": _stack.back()})
			"if":
				for branch in node.branches:
					if _truthy(_eval(branch.condition, env)):
						var flow := _execute(branch.body, env)
						if not flow.is_empty():
							return flow
						break
			"for", "while":
				var flow := _execute_loop(node, env)
				if flow.get("kind") == "return":
					return flow
			"expr":
				_eval(node.value, env)
	return {}


func _throw(exception: String, message: String) -> void:
	if _error.is_empty():
		_exception = exception
		_fail(exception + (": " + message if not message.is_empty() else ""))


func _execute_try(node: Dictionary, env: Dictionary) -> Dictionary:
	var flow := _execute(node.body, env)
	if not _error.is_empty() and node.handlers.has(_exception):
		var handler: Array = node.handlers[_exception]
		_error = ""
		_exception = ""
		flow = _execute(handler, env)
	if node.cleanup.is_empty() or (not _error.is_empty() and _exception.is_empty()):
		return flow
	var pending := _error
	var pending_exception := _exception
	var pending_line := _error_line
	_error = ""
	_exception = ""
	var cleanup_flow := _execute(node.cleanup, env)
	if not _error.is_empty():
		return {}
	if not cleanup_flow.is_empty():
		return cleanup_flow
	_error = pending
	_exception = pending_exception
	_error_line = pending_line
	return flow


func _assign_index(node: Dictionary, env: Dictionary) -> void:
	var collection: Variant = _lookup(node.name, env)
	var key: Variant = _eval(node.index, env)
	var value: Variant = _eval(node.value, env)
	if not _error.is_empty():
		return
	if value is Array or value is Dictionary or value is Object:
		_fail("Do položky lze přiřadit pouze jednoduchou hodnotu.")
		return
	if collection is Array and key is int and key >= -collection.size() and key < collection.size():
		if node.op != "=":
			value = _binary(node.op.left(1), collection[key], value)
		if _error.is_empty():
			collection[key] = value
	elif collection is Dictionary and (key is String or key is int):
		if node.op != "=":
			if not collection.has(key):
				_throw("KeyError", str(key))
				return
			value = _binary(node.op.left(1), collection[key], value)
		if _error.is_empty():
			collection[key] = value
	else:
		_throw("IndexError", str(key))


func _execute_loop(node: Dictionary, env: Dictionary) -> Dictionary:
	var items: Variant = _eval(node.value, env) if node.kind == "for" else null
	var index := 0
	if node.kind == "for" and not items is Array and not items is String:
		_fail("Cyklus for potřebuje seznam, řetězec nebo range().")
		return {}
	_loops += 1
	var flow := {}
	while _tick():
		if node.kind == "for":
			var count: int = items.size() if items is Array else items.length()
			if index >= count:
				break
			env[node.name] = items[index]
			index += 1
		elif not _truthy(_eval(node.value, env)):
			break
		var actions: int = _stats.actions
		flow = _execute(node.body, env)
		if _stats.actions > actions:
			_stats.loop_iterations += 1
			_stats.nested_loops = _stats.nested_loops or _loops > 1
		if flow.get("kind") in ["return", "break"]:
			break
	_loops -= 1
	return flow


func _eval(node: Array, env: Dictionary) -> Variant:
	if not _tick():
		return null
	match node[0]:
		"literal": return node[1]
		"name": return _lookup(node[1], env)
		"list":
			return node[1].map(func(item): return _eval(item, env))
		"dict":
			var result := {}
			for pair in node[1]:
				var key: Variant = _eval(pair[0], env)
				if not key is String and not key is int:
					_fail("Klíč slovníku musí být text nebo celé číslo.")
					return null
				result[key] = _eval(pair[1], env)
			return result
		"unary":
			var value: Variant = _eval(node[2], env)
			if node[1] == "not":
				return not _truthy(value)
			if _number(value):
				return -value if node[1] == "-" else value
		"binary":
			var a: Variant = _eval(node[2], env)
			if node[1] == "and":
				return _eval(node[3], env) if _truthy(a) else a
			if node[1] == "or":
				return a if _truthy(a) else _eval(node[3], env)
			return _binary(node[1], a, _eval(node[3], env))
		"compare":
			var a: Variant = _eval(node[1], env)
			for comparison in node[2]:
				var b: Variant = _eval(comparison[1], env)
				if not _truthy(_binary(comparison[0], a, b)):
					return false
				a = b
			return true
		"member":
			var obj: Variant = _eval(node[1], env)
			if obj is Vector2 and node[2] in ["x", "y"]:
				return obj[node[2]]
			if obj is String and obj == "Element" and node[2] in ELEMENTS:
				return ELEMENTS.find(node[2])
			if obj is String and obj == "Event" and Equipment.RingEvent.has(node[2]):
				return Equipment.RingEvent[node[2]]
		"call":
			var callee: Array = node[1]
			var args: Array = node[2].map(func(item): return _eval(item, env))
			if not _error.is_empty():
				return null
			if callee[0] == "name":
				return _invoke(callee[1], args)
			if callee[0] == "member":
				return _method(_eval(callee[1], env), callee[2], args)
		"index":
			var collection: Variant = _eval(node[1], env)
			var index: Variant = _eval(node[2], env)
			if index is int and (collection is Array or collection is String):
				var count: int = collection.size() if collection is Array else collection.length()
				if index >= -count and index < count:
					return collection[posmod(index, count)]
			if collection is Dictionary and (index is String or index is int):
				if collection.has(index):
					return collection[index]
				_throw("KeyError", str(index))
			elif collection is Array or collection is String:
				_throw("IndexError", str(index))
	_fail("Nepodporovaný výraz nebo neplatné hodnoty.")
	return null


func _lookup(name: String, env: Dictionary) -> Variant:
	if env.has(name):
		return env[name]
	if name in ["Element", "Event"]:
		return name
	_fail("Neznámé jméno: " + name)
	return null


func _number(value: Variant) -> bool:
	return value is int or value is float


func _truthy(value: Variant) -> bool:
	if value == null:
		return false
	if value is Array or value is Dictionary or value is String:
		return not value.is_empty()
	if _number(value):
		return value != 0
	return value if value is bool else true


func _binary(op: String, a: Variant, b: Variant) -> Variant:
	if op in ["==", "is", "!=", "is not"]:
		var equal: bool = a == b if typeof(a) == typeof(b) or (_number(a) and _number(b)) else false
		return equal if op in ["==", "is"] else not equal
	if op in ["in", "not in"] and (b is Array or b is Dictionary or (b is String and a is String)):
		return (a in b) == (op == "in")
	if a is Vector2 and b is Vector2:
		if op == "+": return a + b
		if op == "-": return a - b
	if op == "+" and a is String and b is String and a.length() + b.length() <= 4096:
		return a + b
	if a is String and b is String:
		match op:
			"<": return a < b
			"<=": return a <= b
			">": return a > b
			">=": return a >= b
	if _number(a) and _number(b):
		match op:
			"+": return _bounded_number(a + b)
			"-": return _bounded_number(a - b)
			"*":
				if not _fits_number(float(a) * float(b)):
					return null
				return a * b
			"<": return a < b
			"<=": return a <= b
			">": return a > b
			">=": return a >= b
			"/", "//", "%":
				if b == 0:
					_throw("ZeroDivisionError", "Dělení nulou.")
					return null
				var divided := float(a) / float(b)
				if op == "/": return _bounded_number(divided)
				if op == "//": return _bounded_number(floori(divided) if a is int and b is int else floorf(divided))
				return posmod(a, b) if a is int and b is int else fposmod(a, b)
	_fail("Operátor %s tyto hodnoty nepodporuje." % op)
	return null


func _fits_number(value: float) -> bool:
	if not is_finite(value) or absf(value) > NUMBER_LIMIT:
		_fail("Výsledek je mimo rozsah výukového interpretu.")
		return false
	return true


func _bounded_number(value: Variant) -> Variant:
	return value if _fits_number(float(value)) else null


func _builtin(name: String, args: Array) -> Variant:
	if name in ["wait", "level", "rand"] and not _api_available(name):
		return null
	match name:
		"str":
			if args.size() == 1:
				if args[0] == null: return "None"
				if args[0] is bool: return "True" if args[0] else "False"
				if args[0] is String or _number(args[0]): return str(args[0])
		"input":
			if args.is_empty():
				if _input_cursor >= _input_lines.size():
					_throw("EOFError", "Konec vstupu.")
					return null
				var line := _input_lines[_input_cursor]
				_input_cursor += 1
				return line
		"sorted":
			if args.size() == 1 and args[0] is Array:
				var ordered: Array = args[0].duplicate()
				if ordered.all(_number) or ordered.all(func(value): return value is String):
					ordered.sort()
					return ordered
		"level":
			if args.is_empty() and _host.is_valid():
				return _host.call("level", [])
		"print":
			var line := " ".join(args.map(func(value): return ("True" if value else "False") if value is bool else (str(value) if value != null else "None")))
			if _output.length() + line.length() > 8192:
				_fail("Výstup je příliš dlouhý.")
				return null
			_output += line + "
"
			if _host.is_valid():
				_host.call("print", [line])
			return null
		"range":
			if args.size() >= 1 and args.size() <= 3 and args.all(func(a): return a is int):
				var first: int = 0 if args.size() == 1 else args[0]
				var last: int = args[0] if args.size() == 1 else args[1]
				var step: int = args[2] if args.size() == 3 else 1
				if step != 0 and absf(float(last) - float(first)) <= absf(float(step)) * 10000.0 and first >= -1000000000 and first <= 1000000000 and last >= -1000000000 and last <= 1000000000 and step >= -1000000000 and step <= 1000000000:
					return range(first, last, step)
		"len":
			if args.size() == 1:
				if args[0] is Array: return args[0].size()
				if args[0] is String: return args[0].length()
				if args[0] is Dictionary: return args[0].size()
		"abs":
			if args.size() == 1 and _number(args[0]): return abs(args[0])
		"int":
			if args.size() == 1 and (_number(args[0]) or args[0] is bool):
				return _bounded_number(int(args[0]))
			if args.size() == 1 and args[0] is String:
				if args[0].strip_edges().is_valid_int():
					return _bounded_number(int(args[0].strip_edges()))
				_throw("ValueError", "Text nelze převést na celé číslo.")
				return null
		"rand":
			if args.size() == 2 and args[0] is int and args[1] is int and args[0] <= args[1] and absf(float(args[0])) <= 2147483647.0 and absf(float(args[1])) <= 2147483647.0:
				return _rng.randi_range(args[0], args[1])
		"min", "max":
			if args.size() == 2 and args.all(_number):
				return min(args[0], args[1]) if name == "min" else max(args[0], args[1])
		"wait":
			if args.size() == 1 and _number(args[0]) and _host.is_valid():
				return _host_result(_host.call("wait", args))
		"vec2":
			if args.size() == 2 and args.all(_number): return Vector2(args[0], args[1])
	_fail("Neznámá funkce nebo nesprávné argumenty: " + name)
	return null


func _handle(type: String, id: int) -> ApiHandle:
	return ApiHandle.new(type, id)


func _host_result(value: Variant) -> Variant:
	if value is Dictionary and value.has("_error"):
		_fail(str(value._error))
		return null
	return value


func _method(object: Variant, member: String, args: Array) -> Variant:
	if object is Array and member == "pop" and args.is_empty():
		if object.is_empty():
			_throw("IndexError", "Seznam je prázdný.")
			return null
		return object.pop_back()
	if object is Array and member == "append" and args.size() == 1 and not (args[0] is Array or args[0] is Dictionary or args[0] is ApiHandle) and object.size() < 1024:
		object.append(args[0])
		return null
	if object is Dictionary and member == "get" and args.size() in [1, 2]:
		return object.get(args[0], args[1] if args.size() == 2 else null)
	if object is Vector2:
		if member == "length" and args.is_empty(): return object.length()
		if member == "normalized" and args.is_empty(): return object.normalized()
		if member == "dot" and args.size() == 1 and args[0] is Vector2: return object.dot(args[0])
	if not object is ApiHandle or not _host.is_valid():
		_fail("Metoda %s není pro tuto hodnotu dostupná." % member)
		return null
	var type: String = object.kind
	var method: String = METHODS_PY.get(member, member)
	if METHODS.get(type, {}).get(method, -1) != args.size() and not (type == "Mage" and method == "shoot" and args.size() == 4):
		_fail("Neznámá metoda nebo nesprávné argumenty: " + member)
		return null
	var api := type + "." + method
	if not _api_available(api):
		return null
	match api:
		"World.summon":
			if _stack.front() != "cast" or _summoned or not has_function("update") or _functions.update.args.size() != 3:
				_fail("Vyvolej nejvýš jednoho pomocníka za cast a přidej def update(owl, world, state).")
				return null
			_summoned = true
		"World.distance":
			if args[0] is Vector2 and args[1] is Vector2:
				return args[0].distance_to(args[1])
			_fail("distance(a, b) potřebuje dva vektory.")
			return null
		"Mage.shoot", "Familiar.shoot":
			if not (_number(args[0]) and args[1] is Vector2 and _number(args[2])) or (args.size() == 4 and not _number(args[3])):
				_fail("shoot(element, direction, power[, range]) očekává element, vektor a číselné hodnoty.")
				return null
			if int(args[0]) < 0 or int(args[0]) >= ELEMENTS.size() or not Skills.knows_element(int(args[0])):
				_fail("Tento element ještě neumíš.")
				return null
		"Mage.heal", "Mage.shield", "Mage.recoverMana":
			if not args.all(_number):
				_fail("Síla a doba trvání musí být čísla.")
				return null
		"Mage.dash":
			if not args[0] is Vector2:
				_fail("dash(direction) potřebuje vektor.")
				return null
	if api in ACTIONS:
		_stats.actions += 1
		if _stack.count(_stack.back()) > 1:
			_stats.recursive_actions += 1
	var api_args := args if api == "Familiar.shoot" else [object.id] + args
	var value: Variant = _host_result(_host.call(api, api_args))
	if api == "World.nearestEnemy":
		return null if value == null or value == 0 else _handle("Enemy", int(value))
	if api == "World.enemies" and value is Array:
		return value.map(func(id): return _handle("Enemy", int(id)))
	return value


func _api_available(api: String) -> bool:
	if _allowed_api.is_empty() or api in _allowed_api or api.begins_with("Familiar."):
		return true
	_fail("Tuto funkci herního API ještě nemáš odemčenou: " + api)
	return false
