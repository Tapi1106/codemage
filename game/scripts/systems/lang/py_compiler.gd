extends RefCounted
## Překládá strom z py_parser.gd na instrukce z py_ops.gd. Každá funkce, třída, comprehension a modul má vlastní Code.
##
## Registry funkce jsou v pořadí: parametry, místní proměnné, buňky z okolních funkcí, pomocné hodnoty, konstanty.
## Konstanta je při překladu záporné číslo a skutečný registr dostane až nakonec, kdy je jasné, kolik je pomocných.
## finally se překládá jednou: registr kind říká, co po něm následuje (0 další příkaz, 1 výjimka, jinak break, continue
## nebo return, které bloky ještě dokončí).

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Op := preload("res://scripts/systems/lang/py_ops.gd")
const Parser := preload("res://scripts/systems/lang/py_parser.gd")
const Symbols := preload("res://scripts/systems/lang/py_symbols.gd")
const Ast := Parser.Ast
const Scope := Symbols.Scope

## Druhy překladu, jdou sčítat.
const TRACE := 1                    ## zapisuje přiřazení a příkazy do záznamu běhu
const GAME := 2                     ## počítá průchody cyklů, ve kterých mág něco udělal


## Rozdělaný blok, ze kterého může ven vést break, continue nebo return.
class Block extends RefCounted:
	var t := ""                     ## loop, try, arm, with, finally
	var stop := 0                   ## loop: návěští za cyklem a dalšího průchodu
	var again := 0
	var mark := -1                  ## loop: registr s počtem akcí
	var made := -1                  ## loop: registr s iterátorem, který vznikl jen pro tento cyklus, a s jeho zdrojem
	var source := -1
	var guard: Array = []           ## [od, návěští, výjimka, předchozí výjimka], prázdné = nic nehlídá
	var from := -1
	var name := ""                  ## arm: proměnná za as
	var previous := -1
	var exit := -1                  ## with: registr s __exit__
	var kind := -1
	var start := 0
	var exits: Array = []


## Překládaná funkce.
class Unit extends RefCounted:
	var code := O.Code.new()
	var scope: Scope
	var parent: Unit
	var registers := {}             ## jméno -> registr místní proměnné nebo buňky
	var consts := {}
	var values: Array = []
	var refs: PackedInt32Array = []   ## místa v ops, kde stojí konstanta
	var jumps: Array = []           ## [místo, návěští]
	var labels: PackedInt32Array = []
	var next := 0                   ## první volný registr
	var most := 0
	var fixed := 0                  ## kolik registrů patří proměnným
	var known: Variant = {}         ## proměnné, které tu určitě mají hodnotu; null = sem se program nedostane
	var blocks: Array[Block] = []
	var loops := 0
	var result := -1


var symbols: Symbols
var file := ""
var library := false
var flags := 0
var _u: Unit
var _line := 1
var _mark := false
var _future := false                ## from __future__ import annotations
var _expressions := {}
var _statements := {}


func _init(names: Symbols, filename: String, variant := 0, is_library := false) -> void:
	symbols = names
	file = filename
	flags = variant
	library = is_library
	_expressions = {"const": _const_node, "name": _name, "join": _join, "tuple": _display, "list": _display, "set": _display,
		"dict": _dict, "comp": _comp, "attr": _attr, "index": _index, "slice": _slice, "call": _call, "unary": _unary, "bin": _bin,
		"bool": _bool, "compare": _compare, "if": _choice, "lambda": _lambda, "walrus": _walrus, "yield": _yield,
		"yield_from": _yield_from}
	_statements = {"expr": _expr_statement, "assign": _assign, "aug": _aug, "ann": _ann, "del": _del, "break": _break,
		"continue": _continue, "return": _return, "raise": _raise, "import": _import, "from": _import_from, "assert": _assert,
		"if": _if, "while": _while, "for": _for, "try": _try, "with": _with, "match": _match, "def": _def, "class": _class,
		"type": _type_alias}


func module(body: Array, scope: Scope, name: String) -> O.Code:
	_enter("module", scope, name)
	_u.code.doc = _doc(body)
	_block(body)
	_emit([Op.RETURN, _const(null)])
	return _leave()


# ---------------------------------------------------------------- instrukce

func _enter(kind: String, scope: Scope, name: String) -> void:
	var unit := Unit.new()
	unit.parent = _u
	unit.scope = scope
	var code := unit.code
	code.kind = kind
	code.name = name
	code.qualname = name
	if _u != null and _u.code.kind != "module":
		code.qualname = _u.code.qualname + ("." if _u.code.kind == "class" else ".<locals>.") + name
	code.file = file
	code.library = library
	code.line = _line
	code.generator = scope.generator
	_u = unit


## Dokončí funkci: doplní skoky a konstanty.
func _leave() -> O.Code:
	var unit := _u
	var code := unit.code
	for jump: Array in unit.jumps:
		code.ops[jump[0]] = unit.labels[jump[1]]
	for at in unit.refs:
		code.ops[at] = unit.most - code.ops[at]
	code.scratch = unit.most
	unit.most += 1
	code.registers.resize(unit.most)
	for name: String in unit.registers:
		code.registers[unit.registers[name]] = O.UNSET
	code.registers.append_array(unit.values)
	code.names = unit.registers
	for guard: Array in code.guards:
		guard[2] = unit.labels[guard[2]]
	_u = unit.parent
	return code


func _emit(words: Array[int]) -> void:
	var code := _u.code
	if _mark:
		_mark = false
		words[0] += Op.MARK
	var at := code.ops.size()
	for i in words.size():
		if words[i] < 0:
			_u.refs.append(at + i)
	code.ops.append_array(PackedInt32Array(words))
	for i in words.size():
		code.lines.append(_line)


func _label() -> int:
	_u.labels.append(-1)
	return _u.labels.size() - 1


func _place(label: int) -> void:
	_u.labels[label] = _u.code.ops.size()


## Instrukce, jejíž poslední operand je místo skoku.
func _jump(words: Array[int], label: int) -> void:
	words.append(0)
	_emit(words)
	_u.jumps.append([_u.code.ops.size() - 1, label])


func _temp(count := 1) -> int:
	var out := _u.next
	_u.next += count
	_u.most = maxi(_u.most, _u.next)
	return out


func _const(value: Variant) -> int:
	var key: Variant = [typeof(value), value]
	if value is float:
		key = PackedFloat64Array([value]).to_byte_array()
	elif value is Object:
		key = value
	if not _u.consts.has(key):
		_u.values.append(value)
		_u.consts[key] = -_u.values.size()
	return _u.consts[key]


func _constant(register: int) -> Variant:
	return _u.values[-register - 1]


func _dead() -> void:
	_u.known = null


func _snapshot() -> Variant:
	return _u.known.duplicate() if _u.known is Dictionary else null


## Co je známé, ať program přišel kteroukoli z obou cest.
static func _merge(a: Variant, b: Variant) -> Variant:
	if a == null:
		return b
	if b == null:
		return a
	var out := {}
	for name: String in a:
		if b.has(name):
			out[name] = true
	return out


# ---------------------------------------------------------------- jména

func _load(name: String, d := -1) -> int:
	var scope := _u.scope
	if _u.registers.has(name):
		var at: int = _u.registers[name]
		if scope.kind == "class":
			if d < 0:
				d = _temp()
			_emit([Op.NCELL, d, _const(name), at] as Array[int])
			return d
		if scope.cells.has(name) or scope.free.has(name):
			if d < 0:
				d = _temp()
			_emit([Op.CLOAD, d, at, _const(name)] as Array[int])
			return d
		if _u.known is Dictionary and not _u.known.has(name):
			_emit([Op.CHECK, at, _const(name)] as Array[int])
			if not scope.deleted.has(name):
				_u.known[name] = true
		if not scope.walrus:
			return at
		if d < 0:
			d = _temp()
		if d != at:
			_emit([Op.MOVE, d, at] as Array[int])
		return d
	if d < 0:
		d = _temp()
	_emit([Op.NLOAD if scope.kind == "class" and not scope.globals.has(name) else Op.GLOAD, d, _const(name)] as Array[int])
	return d


## Registr místní proměnné, do kterého jde výsledek zapsat rovnou, jinak -1.
func _direct(name: String) -> int:
	if _u.registers.has(name) and _u.scope.kind != "class" and not _u.scope.cells.has(name) and not _u.scope.free.has(name):
		return _u.registers[name]
	return -1


func _store(name: String, value: int) -> void:
	_put(name, value)
	if flags & TRACE and _u.scope.kind != "comp":
		_emit([Op.TRACE, _temp(), _const(name), value] as Array[int])


func _put(name: String, value: int) -> void:
	var scope := _u.scope
	var at := _direct(name)
	if at >= 0:
		if at != value:
			_emit([Op.MOVE, at, value] as Array[int])
		if _u.known is Dictionary and not scope.deleted.has(name):
			_u.known[name] = true
	elif scope.kind == "class" and not scope.globals.has(name) and not scope.nonlocals.has(name):
		_emit([Op.NSTORE, _temp(), _const(name), value] as Array[int])
	elif _u.registers.has(name):
		_emit([Op.CSTORE, _u.registers[name], value] as Array[int])
	else:
		_emit([Op.GSTORE, _const(name), value] as Array[int])


## Proměnná za as po konci bloku except zmizí, i když ji mezitím smazal hráč.
func _forget(name: String) -> void:
	if _direct(name) < 0:
		_put(name, _const(null))
	_delete_name(name)


func _delete_name(name: String) -> void:
	var scope := _u.scope
	var at := _direct(name)
	if at >= 0:
		_emit([Op.UNSET, at] as Array[int])
	elif scope.kind == "class" and not scope.globals.has(name):
		_emit([Op.NDELETE, _temp(), _const(name)] as Array[int])
	elif _u.registers.has(name):
		_emit([Op.CLEAR, _temp(), _u.registers[name]] as Array[int])
	else:
		_emit([Op.GDELETE, _temp(), _const(name)] as Array[int])


# ---------------------------------------------------------------- výrazy

## Přeloží výraz a vrátí registr s hodnotou. d je registr, kam se má výsledek uložit, když to jde bez kopie navíc.
func _expr(n: Ast, d := -1) -> int:
	var line := _line
	_line = n.line
	var out: int = _expressions[n.t].call(n, d)
	_line = line
	return out


func _into(n: Ast, d: int) -> void:
	var at := _expr(n, d)
	if at != d:
		_emit([Op.MOVE, d, at] as Array[int])


func _new(d: int) -> int:
	return d if d >= 0 else _temp()


## Pomocný registr: výraz se počítá na víc kroků a proměnnou přitom ještě smí číst.
func _own(d: int) -> int:
	return d if d >= _u.fixed else _temp()


## Vyhodnotí výrazy do po sobě jdoucích registrů.
func _row(items: Array) -> int:
	var start := _temp(items.size())
	for i in items.size():
		var mark := _u.next
		_into(items[i], start + i)
		_u.next = mark
	return start


func _const_node(n: Ast, _d: int) -> int:
	return _const(n.a)


func _name(n: Ast, d: int) -> int:
	return _load(n.a, d)


func _join(n: Ast, d: int) -> int:
	var parts: Array[int] = []
	for part: Variant in n.a:
		if part is String:
			parts.append(_const(part))
			continue
		if part.d != "":
			parts.append(_const(part.d))
		var mark := _u.next
		var at := _temp()
		var value := _expr(part.a)
		var spec := _const("")
		if part.c != null:
			spec = _join(part.c, -1) if part.c.a.size() != 1 or not part.c.a[0] is String else _const(part.c.a[0])
		_emit([Op.FORMAT, at, value, _const(part.b), spec] as Array[int])
		_u.next = mark + 1
		parts.append(at)
	d = _new(d)
	_emit(([Op.JOIN, d, parts.size()] as Array[int]) + parts)
	return d


func _display(n: Ast, d: int) -> int:
	var items: Array = n.a
	var starred := items.any(func(item): return item.t == "star")
	if n.t == "tuple" and not starred and items.all(func(item): return item.t == "const"):
		return _const(O.tuple(items.map(func(item): return item.a)))
	if not starred:
		d = _new(d)
		var mark := _u.next
		var start := _row(items)
		_emit([{"tuple": Op.TUPLE, "list": Op.LIST, "set": Op.SET}[n.t], d, start, items.size()] as Array[int])
		_u.next = mark
		return d
	d = _own(d)
	var mark := _u.next
	_emit([Op.SET if n.t == "set" else Op.LIST, d, 0, 0] as Array[int])
	for item: Ast in items:
		var value := _expr(item.a if item.t == "star" else item)
		if item.t == "star":
			_emit([Op.SETEXTEND if n.t == "set" else Op.EXTEND, d, value] as Array[int])
		else:
			_emit([Op.SETADD if n.t == "set" else Op.APPEND, d, value] as Array[int])
		_u.next = mark
	if n.t == "tuple":
		_emit([Op.TO_TUPLE, d, d] as Array[int])
	return d


func _dict(n: Ast, d: int) -> int:
	var pairs: Array = n.a
	d = _own(d)
	var mark := _u.next
	if pairs.all(func(pair): return pair[0] != null):
		var row: Array = []
		for pair: Array in pairs:
			row.append_array(pair)
		var start := _row(row)
		_emit([Op.DICT, d, start, pairs.size()] as Array[int])
		_u.next = mark
		return d
	_emit([Op.DICT, d, 0, 0] as Array[int])
	for pair: Array in pairs:
		if pair[0] == null:
			_emit([Op.UPDATE, d, _expr(pair[1]), _const(null)] as Array[int])
		else:
			var key := _expr(pair[0])
			_emit([Op.SETINDEX, d, key, _expr(pair[1])] as Array[int])
		_u.next = mark
	return d


func _attr(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	_emit([Op.ATTR, d, _expr(n.a), _const(n.b)] as Array[int])
	_u.next = mark
	return d


func _index(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	var object := _expr(n.a)
	_emit([Op.INDEX, d, object, _expr(n.b)] as Array[int])
	_u.next = mark
	return d


func _slice(n: Ast, d: int) -> int:
	var parts: Array = [n.a, n.b, n.c]
	if parts.all(func(part): return part == null or part.t == "const"):
		var out := O.Slice.new()
		out.cls = O.SLICE
		out.start = parts[0].a if parts[0] != null else null
		out.stop = parts[1].a if parts[1] != null else null
		out.step = parts[2].a if parts[2] != null else null
		return _const(out)
	d = _new(d)
	var mark := _u.next
	var start := _temp(3)
	for i in 3:
		if parts[i] == null:
			_emit([Op.MOVE, start + i, _const(null)] as Array[int])
		else:
			var inside := _u.next
			_into(parts[i], start + i)
			_u.next = inside
	_emit([Op.SLICE, d, start] as Array[int])
	_u.next = mark
	return d


func _unary(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	var value := _expr(n.b)
	if n.a == "not":
		_emit([Op.NOT, d, value] as Array[int])
	else:
		_emit([Op.UNARY, d, value, "-+~".find(n.a)] as Array[int])
	_u.next = mark
	return d


## Řetěz a + b + c se překládá zleva v cyklu, i když je dlouhý.
func _bin(n: Ast, d: int) -> int:
	var chain: Array[Ast] = []
	var left := n
	while left.t == "bin":
		chain.append(left)
		left = left.b
	d = _new(d)
	var mark := _u.next
	var value := _expr(left)
	var between := _temp() if chain.size() > 1 else d
	for i in range(chain.size() - 1, -1, -1):
		var part := chain[i]
		var inside := _u.next
		var right := _expr(part.c)
		var line := _line
		_line = part.d if part.d != null else part.line
		var to := d if i == 0 else between
		if Op.BINARIES.has(part.a):
			_emit([Op.BINARIES[part.a], to, value, right] as Array[int])
		else:
			_emit([Op.BINARY, to, value, right, Op.NAMES.find(part.a)] as Array[int])
		_line = line
		_u.next = inside
		value = to
	_u.next = mark
	return d


func _bool(n: Ast, d: int) -> int:
	d = _own(d)
	var end := _label()
	var items: Array = n.b
	for i in items.size():
		var mark := _u.next
		var before: Variant = _snapshot()
		_into(items[i], d)
		_u.next = mark
		if i > 0:
			_u.known = before        # další části se vyhodnotit nemusely
		if i < items.size() - 1:
			_jump([Op.JF if n.a == "and" else Op.JT, d] as Array[int], end)
	_place(end)
	return d


func _compare(n: Ast, d: int) -> int:
	var pairs: Array = n.b
	d = _new(d) if pairs.size() == 1 else _own(d)
	var mark := _u.next
	var left := _expr(n.a)
	var end := _label()
	for i in pairs.size():
		var right := _expr(pairs[i][1])
		_emit([Op.COMPARES[pairs[i][0]], d, left, right] as Array[int])
		if i < pairs.size() - 1:
			_jump([Op.JF, d] as Array[int], end)
		left = right
	_place(end)
	_u.next = mark
	return d


func _choice(n: Ast, d: int) -> int:
	d = _own(d)
	var other := _label()
	var end := _label()
	_branch(n.a, other, false)
	var before: Variant = _snapshot()
	var mark := _u.next
	_into(n.b, d)
	_u.next = mark
	_jump([Op.JUMP] as Array[int], end)
	_place(other)
	_u.known = before
	_into(n.c, d)
	_u.known = before
	_u.next = mark
	_place(end)
	return d


## Skočí na návěští, když se pravdivost výrazu rovná when, jinak pokračuje dál.
func _branch(n: Ast, label: int, when: bool) -> void:
	var mark := _u.next
	if n.t == "unary" and n.a == "not":
		_branch(n.b, label, not when)
	elif n.t == "bool":
		var stops: bool = (n.a == "or") == when     # stačí první, který rozhodne
		var skip := label if stops else _label()
		var items: Array = n.b
		var known: Variant = null
		for i in items.size():
			var last := i == items.size() - 1
			_branch(items[i], label if last else skip, when if last or stops else not when)
			if i == 0:
				known = _snapshot()
		_u.known = known
		if not stops:
			_place(skip)
	elif n.t == "compare" and n.b.size() == 1 and not when and Op.JUMPS.has(n.b[0][0]):
		var line := _line
		_line = n.line
		var left := _expr(n.a)
		var right := _expr(n.b[0][1])
		_jump([Op.JUMPS[n.b[0][0]], left, right] as Array[int], label)
		_line = line
	elif n.t == "const" and n.a is bool:
		if n.a == when:
			_jump([Op.JUMP] as Array[int], label)
	else:
		_jump([Op.JT if when else Op.JF, _expr(n)] as Array[int], label)
	_u.next = mark


func _walrus(n: Ast, d: int) -> int:
	d = _own(d)
	_into(n.b, d)
	_store(n.a, d)
	return d


func _yield(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	var value := _expr(n.a) if n.a != null else _const(null)
	_emit([Op.YIELD, d, value] as Array[int])
	_u.next = mark
	return d


func _yield_from(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	var iterator := _temp()
	_emit([Op.DEFAULT, iterator, _expr(n.a)] as Array[int])
	var item := _temp(2)
	_emit([Op.MOVE, item + 1, _const(null)] as Array[int])
	var again := _label()
	var end := _label()
	_place(again)
	_emit([Op.SEND, item, iterator, item + 1] as Array[int])
	_jump([Op.FORDONE, item] as Array[int], end)
	_emit([Op.YIELD, item + 1, item] as Array[int])
	_jump([Op.JUMP] as Array[int], again)
	_place(end)
	_emit([Op.RESULT, d, iterator] as Array[int])
	_u.next = mark
	return d


# ---------------------------------------------------------------- volání

func _call(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	_arguments(n, d)
	_u.next = mark
	return d


func _arguments(n: Ast, d: int) -> void:
	var arguments: Array = n.b
	var line: int = n.d if n.d != null else n.line
	if n.a.t == "name" and n.a.a == "super" and arguments.is_empty() and _super(d):
		return
	var plain := arguments.all(func(a): return a[0] == "")
	if plain and n.a.t == "attr":
		var object := _expr(n.a.a)
		var start := _row(arguments.map(func(a): return a[2]))
		_line = line
		var appends: bool = n.a.b == "append" and arguments.size() == 1
		_emit([Op.APPENDM if appends else Op.CALLM, d, object, _const(n.a.b), start, arguments.size()] as Array[int])
		return
	var function := _expr(n.a)
	if plain:
		var start := _row(arguments.map(func(a): return a[2]))
		_line = line
		_emit([Op.CALL, d, function, start, arguments.size()] as Array[int])
		return
	if arguments.all(func(a): return a[0] == "" or a[0] == "="):
		var start := _row(arguments.map(func(a): return a[2]))
		var keys: Array = []
		for a: Array in arguments:
			if a[0] == "=":
				keys.append(a[1])
		_line = line
		_emit([Op.CALLK, d, function, start, arguments.size(), _const(keys)] as Array[int])
		return
	var list := _temp()
	var dict := _temp()
	_emit([Op.LIST, list, 0, 0] as Array[int])
	_emit([Op.DICT, dict, 0, 0] as Array[int])
	for a: Array in arguments:
		var inside := _u.next
		var value := _expr(a[2])
		match a[0]:
			"":
				_emit([Op.APPEND, list, value] as Array[int])
			"*":
				_emit([Op.EXTEND, list, value] as Array[int])
			"=":
				var pair := _temp()
				_emit([Op.MOVE, pair, _const(a[1])] as Array[int])
				var value_at := _temp()
				_emit([Op.MOVE, value_at, value] as Array[int])
				var one := _temp()
				_emit([Op.DICT, one, pair, 1] as Array[int])
				_emit([Op.UPDATE, dict, one, function] as Array[int])
			"**":
				_emit([Op.UPDATE, dict, value, function] as Array[int])
		_u.next = inside
	_line = line
	_emit([Op.CALLX, d, function, list, dict] as Array[int])


## super() bez argumentů; vrací false, když ho musí vyřešit běh (chyba mimo metodu).
func _super(d: int) -> bool:
	var owner := _u.scope
	while owner.kind == "comp":
		owner = owner.parent
	if not owner.is_function() or owner.params.is_empty() or not _u.registers.has("__class__"):
		return false
	var type := _load("__class__")
	_emit([Op.SUPER, d, type, _load(owner.params[0])] as Array[int])
	return true


# ---------------------------------------------------------------- funkce, třídy, comprehension

## Rozdělí registry nově založené funkce: parametry, místní proměnné, buňky zvenku.
func _registers() -> void:
	var scope := _u.scope
	var code := _u.code
	var at := 0
	for name in scope.params:
		_u.registers[name] = at
		at += 1
	if scope.is_function():
		for name: String in scope.bound:
			if scope.owns(name) and not _u.registers.has(name):
				_u.registers[name] = at
				at += 1
	elif scope.kind == "class" and scope.cells.has("__class__"):
		_u.registers["__class__"] = at
		at += 1
	for name: String in scope.free:
		if not _u.registers.has(name):
			_u.registers[name] = at
			code.free.append(at)
			code.free_names.append(name)
			at += 1
	_u.result = at
	_u.next = at + 1
	_u.most = at + 1
	_u.fixed = at + 1
	for name: String in scope.cells:
		if _u.registers.has(name):
			(code.cell_params if name in scope.params else code.cell_locals).append(_u.registers[name])
	for name in scope.params:
		_u.known[name] = true


func _parameters(params: Array) -> void:
	var code := _u.code
	for p: Dictionary in params:
		var at: int = _u.registers[p.name]
		code.params.append(p.name)
		match p.kind:
			"pos":
				code.positional += 1
				if p.only:
					code.positional_only += 1
			"kw":
				code.keyword_only += 1
			"*":
				code.star = at
			"**":
				code.star_star = at
	code.plain = code.star < 0 and code.star_star < 0 and code.keyword_only == 0 and code.cell_params.is_empty() \
		and code.cell_locals.is_empty() and code.free.is_empty() and not code.generator


## Vytvoří funkci s daným kódem v registru d.
func _function(d: int, code: O.Code, params: Array, annotations: int) -> void:
	# Registry, ze kterých si vnitřní funkce vezme buňky.
	for name: String in code.free_names:
		code.outer.append(_u.registers[name])
	var mark := _u.next
	var defaults := _const(null)
	var positional := params.filter(func(p): return p.kind == "pos" and p.default != null).map(func(p): return p.default)
	if not positional.is_empty():
		defaults = _temp()
		var start := _row(positional)
		_emit([Op.TUPLE, defaults, start, positional.size()] as Array[int])
	var named := _const(null)
	var keyed := params.filter(func(p): return p.kind == "kw" and p.default != null)
	if not keyed.is_empty():
		named = _temp()
		var row: Array = []
		for p: Dictionary in keyed:
			var key := Ast.new()
			key.t = "const"
			key.a = p.name
			row.append_array([key, p.default])
		var start := _row(row)
		_emit([Op.DICT, named, start, keyed.size()] as Array[int])
	_emit([Op.FUNC, d, _const(code), defaults, named, annotations] as Array[int])
	_u.next = mark


static func _doc(body: Array) -> Variant:
	if not body.is_empty() and body[0].t == "expr" and body[0].a.t == "const" and body[0].a.a is String:
		return body[0].a.a
	return null


func _body(kind: String, n: Ast, name: String, params: Array, body: Array) -> O.Code:
	var mark := _mark
	var line := _line
	_mark = false
	_line = n.line
	_enter(kind, symbols.scopes[n], name)
	_registers()
	_parameters(params)
	_u.code.doc = _doc(body)
	_block(body)
	_emit([Op.RETURN, _const(null)] as Array[int])
	_mark = mark
	_line = line
	return _leave()


func _lambda(n: Ast, d: int) -> int:
	d = _new(d)
	var value := Ast.new()
	value.t = "return"
	value.a = n.b
	value.line = n.b.line
	_function(d, _body("lambda", n, "<lambda>", n.a, [value]), n.a, _const(null))
	return d


func _def(n: Ast) -> void:
	var decorators := _row(n.d[0])
	var d := _temp()
	var annotations := _const(null)
	var annotated: Array = n.b.filter(func(p): return p.annotation != null)
	if not annotated.is_empty() or n.d[1] != null:
		annotations = _temp()
		var row: Array = []
		for p: Dictionary in annotated:
			row.append_array([_text_node(p.name), _annotation(p.annotation)])
		if n.d[1] != null:
			row.append_array([_text_node("return"), _annotation(n.d[1])])
		var mark := _u.next
		var start := _row(row)
		@warning_ignore("integer_division")
		_emit([Op.DICT, annotations, start, row.size() / 2] as Array[int])
		_u.next = mark
	_function(d, _body("def", n, n.a, n.b, n.c), n.b, annotations)
	_decorate(n, d, decorators)


func _decorate(n: Ast, d: int, decorators: int) -> void:
	for i in range(n.d[0].size() - 1, -1, -1):
		_line = n.d[0][i].line
		_emit([Op.CALL, d, decorators + i, d, 1] as Array[int])
	_line = n.line
	_store(n.a, d)


static func _text_node(text: String) -> Ast:
	var out := Ast.new()
	out.t = "const"
	out.a = text
	return out


## S from __future__ import annotations se popisy typů nevyhodnocují a zůstanou textem.
func _annotation(n: Ast) -> Ast:
	if not _future:
		return n
	var out := _text_node(_source(n))
	out.line = n.line
	return out


static func _source(n: Ast) -> String:
	match n.t:
		"name":
			return n.a
		"const":
			return "None" if n.a == null else ("'%s'" % n.a if n.a is String else str(n.a))
		"attr":
			return "%s.%s" % [_source(n.a), n.b]
		"index":
			return "%s[%s]" % [_source(n.a), _source(n.b).trim_prefix("(").trim_suffix(")")]
		"bin":
			return "%s %s %s" % [_source(n.b), n.a, _source(n.c)]
		"tuple", "list":
			var parts := ", ".join(PackedStringArray(n.a.map(func(part): return _source(part))))
			return ("(%s)" if n.t == "tuple" else "[%s]") % parts
	return "..."


func _class(n: Ast) -> void:
	var decorators := _row(n.d[0])
	var d := _temp()
	var bases := _temp()
	var named := _temp()
	_emit([Op.LIST, bases, 0, 0] as Array[int])
	_emit([Op.DICT, named, 0, 0] as Array[int])
	for a: Array in n.b:
		var mark := _u.next
		var value := _expr(a[2])
		match a[0]:
			"":
				_emit([Op.APPEND, bases, value] as Array[int])
			"*":
				_emit([Op.EXTEND, bases, value] as Array[int])
			"=":
				_emit([Op.SETINDEX, named, _const(a[1]), value] as Array[int])
			"**":
				_emit([Op.UPDATE, named, value, _const(null)] as Array[int])
		_u.next = mark
	_function(d, _body("class", n, n.a, [], n.c), [], _const(null))
	_emit([Op.CLASS, d, d, bases, named] as Array[int])
	_decorate(n, d, decorators)


func _comp(n: Ast, d: int) -> int:
	d = _new(d)
	var mark := _u.next
	var source := _temp()
	_into(n.c[0][1], source)
	if n.a == "gen":
		_emit([Op.GETITER, source, source] as Array[int])
	var line := _line
	var marked := _mark
	_mark = false
	var scope: Scope = symbols.scopes[n]
	scope.params.assign([".0"])
	scope.bound[".0"] = true
	scope.generator = n.a == "gen"
	_enter("comp", scope, "<genexpr>" if n.a == "gen" else "<%scomp>" % n.a)
	_registers()
	_parameters([{"name": ".0", "kind": "pos", "only": false}])
	var out := -1
	if n.a != "gen":
		out = _temp()
		_emit([{"list": Op.LIST, "set": Op.SET, "dict": Op.DICT}[n.a], out, 0, 0] as Array[int])
	_comp_part(n, 0, out)
	_emit([Op.RETURN, out if out >= 0 else _const(null)] as Array[int])
	var code := _leave()
	_line = line
	_mark = marked
	var function := _temp()
	_function(function, code, [], _const(null))
	_emit([Op.CALL, d, function, source, 1] as Array[int])
	_u.next = mark
	return d


func _comp_part(n: Ast, i: int, out: int) -> void:
	if i == n.c.size():
		var mark := _u.next
		if n.a == "dict":
			var key := _expr(n.b[0])
			_emit([Op.SETINDEX, out, key, _expr(n.b[1])] as Array[int])
		elif n.a == "gen":
			_emit([Op.YIELD, _temp(), _expr(n.b)] as Array[int])
		else:
			_emit([Op.APPEND if n.a == "list" else Op.SETADD, out, _expr(n.b)] as Array[int])
		_u.next = mark
		return
	var part: Array = n.c[i]
	_line = part[1].line
	var again := _label()
	var end := _label()
	_loop_head(part[0], 0 if i == 0 else _expr(part[1]), again, end)
	for condition: Ast in part[2]:
		_branch(condition, again, false)
	_comp_part(n, i + 1, out)
	_jump([Op.JUMP] as Array[int], again)
	_place(end)


## Začátek cyklu for: připraví iterátor a na začátku každého průchodu uloží další prvek.
func _loop_head(target: Ast, source: int, again: int, end: int) -> int:
	var iterator := _temp(3)
	_emit([Op.ITER, iterator, source] as Array[int])
	_place(again)
	_mark = true
	var line := _line
	var at := _direct(target.a) if target.t == "name" else -1
	var item := at if at >= 0 else _temp()
	_jump([Op.FOR, item, iterator] as Array[int], end)
	_jump([Op.FORDONE, item] as Array[int], end)
	_to(target, item)
	_line = line
	return iterator


# ---------------------------------------------------------------- příkazy

func _block(body: Array) -> void:
	for n: Ast in body:
		_line = n.line
		_mark = true
		var mark := _u.next
		if flags & TRACE:
			_emit([Op.TRACE_LINE, _temp()] as Array[int])
		if _statements.has(n.t):
			_statements[n.t].call(n)
		_u.next = mark
	_mark = false


func _expr_statement(n: Ast) -> void:
	if n.a.t != "const":
		_expr(n.a)


## Uloží hodnotu z registru do cíle přiřazení.
func _to(target: Ast, value: int) -> void:
	var mark := _u.next
	_line = target.line
	match target.t:
		"name":
			_store(target.a, value)
		"attr":
			_emit([Op.SETATTR, _expr(target.a), _const(target.b), value] as Array[int])
		"index":
			var object := _expr(target.a)
			_emit([Op.SETINDEX, object, _expr(target.b), value] as Array[int])
		"tuple", "list":
			var parts: Array = target.a
			var star := parts.size()
			for i in parts.size():
				if parts[i].t == "star":
					star = i
			var start := _temp(parts.size())
			_emit([Op.UNPACK, _temp(), value, start, parts.size(), star] as Array[int])
			for i in parts.size():
				_to(parts[i].a if parts[i].t == "star" else parts[i], start + i)
	_u.next = mark


func _assign(n: Ast) -> void:
	var first: Ast = n.a[0]
	if n.a.size() == 1 and first.t == "name":
		var at := _direct(first.a)
		if at >= 0:
			_into(n.b, at)
			_store(first.a, at)
			return
	var value := _expr(n.b)
	for target: Ast in n.a:
		_to(target, value)


func _aug(n: Ast) -> void:
	var target: Ast = n.a
	var object := -1
	var key := -1
	var old := -1
	match target.t:
		"name":
			old = _load(target.a)
		"attr":
			object = _expr(target.a)
			old = _temp()
			_emit([Op.ATTR, old, object, _const(target.b)] as Array[int])
		"index":
			object = _expr(target.a)
			key = _expr(target.b)
			old = _temp()
			_emit([Op.INDEX, old, object, key] as Array[int])
	var value := _expr(n.c)
	var d := _direct(target.a) if target.t == "name" else -1
	if d < 0:
		d = _temp()
	if Op.INPLACES.has(n.b):
		_emit([Op.INPLACES[n.b], d, old, value] as Array[int])
	else:
		_emit([Op.INPLACE, d, old, value, Op.NAMES.find(n.b)] as Array[int])
	match target.t:
		"name":
			_store(target.a, d)
		"attr":
			_emit([Op.SETATTR, object, _const(target.b), d] as Array[int])
		"index":
			_emit([Op.SETINDEX, object, key, d] as Array[int])


func _ann(n: Ast) -> void:
	if n.c != null:
		_to(n.a, _expr(n.c))
	if n.a.t == "name" and not _u.scope.is_function():
		_emit([Op.ANNOTATE, _temp(), _const(n.a.a), _expr(_annotation(n.b))] as Array[int])


func _type_alias(n: Ast) -> void:
	_store(n.a, _expr(n.b))


func _del(n: Ast) -> void:
	for target: Ast in n.a:
		_delete(target)


func _delete(n: Ast) -> void:
	var mark := _u.next
	match n.t:
		"name":
			var at := _direct(n.a)
			if at >= 0:
				_emit([Op.CHECK, at, _const(n.a)] as Array[int])
			elif _u.registers.has(n.a) and _u.scope.kind != "class":
				_load(n.a)
			_delete_name(n.a)
		"attr":
			_emit([Op.DELETE_ATTR, _temp(), _expr(n.a), _const(n.b)] as Array[int])
		"index":
			var object := _expr(n.a)
			var key := _expr(n.b)
			_emit([Op.DELETE_ITEM, _temp(), object, key] as Array[int])
		_:
			for part: Ast in n.a:
				_delete(part)
	_u.next = mark


func _raise(n: Ast) -> void:
	var error := _expr(n.a) if n.a != null else _const(null)
	var cause := _expr(n.b) if n.b != null else _const(null)
	_emit([Op.RAISE, _temp(), error, cause, 0 if n.a == null else (1 if n.b == null else 2)] as Array[int])
	_dead()


func _assert(n: Ast) -> void:
	var fine := _label()
	_branch(n.a, fine, true)
	var known: Variant = _snapshot()
	var message := _expr(n.b) if n.b != null else _const(null)
	_emit([Op.ASSERT, _temp(), message, 0 if n.b == null else 1] as Array[int])
	_place(fine)
	_u.known = known


func _import(n: Ast) -> void:
	for pair: Array in n.a:
		var d := _temp()
		_emit([Op.IMPORT, d, _const(pair[0]), 1 if pair[1] == "" else 0] as Array[int])
		_store(pair[1] if pair[1] != "" else pair[0].get_slice(".", 0), d)


func _import_from(n: Ast) -> void:
	if n.a == "__future__":
		_future = _future or n.b.any(func(pair): return pair[0] == "annotations")
	var module_at := _temp()
	if n.a == "":                    # from . import soubor
		for pair: Array in n.b:
			_emit([Op.IMPORT, module_at, _const(pair[0]), 0] as Array[int])
			_store(pair[1] if pair[1] != "" else pair[0], module_at)
		return
	_emit([Op.IMPORT, module_at, _const(n.a), 0] as Array[int])
	for pair: Array in n.b:
		if pair[0] == "*":
			_emit([Op.IMPORT_ALL, _temp(), module_at] as Array[int])
			continue
		var d := _temp()
		_emit([Op.IMPORT_FROM, d, module_at, _const(pair[0])] as Array[int])
		_store(pair[1] if pair[1] != "" else pair[0], d)


func _if(n: Ast) -> void:
	var end := _label()
	var known: Variant = null
	for i in n.a.size():
		var pair: Array = n.a[i]
		var next := _label()
		_line = pair[0].line
		_branch(pair[0], next, false)
		var before: Variant = _snapshot()
		_block(pair[1])
		known = _u.known if i == 0 else _merge(known, _u.known)
		if (i < n.a.size() - 1 or not n.b.is_empty()) and _u.known != null:
			_jump([Op.JUMP] as Array[int], end)
		_place(next)
		_u.known = before
	_block(n.b)
	_u.known = _merge(known, _u.known)
	_place(end)


# ---------------------------------------------------------------- cykly a odchod z bloků

func _enter_loop() -> Block:
	var out := Block.new()
	out.t = "loop"
	out.stop = _label()
	out.again = _label()
	_u.blocks.append(out)
	_u.loops += 1
	return out


## Tělo cyklu od návěští again; vrací se na něj.
func _loop_body(loop: Block, body: Array) -> void:
	if flags & GAME:
		loop.mark = _temp()
		_emit([Op.LOOP_MARK, loop.mark] as Array[int])
	var from := _u.code.ops.size()
	_block(body)
	_loop_pass(loop)
	_u.code.loops.append([from, _u.code.ops.size()])
	_jump([Op.JUMP] as Array[int], loop.again)
	_u.blocks.pop_back()
	_u.loops -= 1


func _loop_pass(loop: Block) -> void:
	if loop.mark >= 0:
		_emit([Op.LOOP_PASS, _temp(), loop.mark, _u.loops] as Array[int])


func _while(n: Ast) -> void:
	var loop := _enter_loop()
	var end := _label()
	_place(loop.again)
	_mark = true
	_line = n.a.line
	if n.a.t == "const":
		_emit([Op.JUMP, _u.code.ops.size() + 2] as Array[int])   # průchod stojí krok, i když není co testovat
	_branch(n.a, end, false)
	var before: Variant = _snapshot()
	_loop_body(loop, n.b)
	_place(end)
	_u.known = before
	_block(n.c)
	_u.known = before
	_place(loop.stop)


func _for(n: Ast) -> void:
	var source := _expr(n.b)
	var before: Variant = _snapshot()
	var loop := _enter_loop()
	var end := _label()
	var iterator := _loop_head(n.a, source, loop.again, end)
	if n.b.t in ["call", "comp"]:
		loop.made = iterator
		loop.source = source
	_loop_body(loop, n.c)
	_place(end)
	_u.known = before
	_block(n.d)
	_u.known = before.duplicate() if before is Dictionary else null
	_place(loop.stop)


func _break(_n: Ast) -> void:
	_leave_loop(true)


func _continue(_n: Ast) -> void:
	_leave_loop(false)


func _leave_loop(stop: bool) -> void:
	var at := _loop_index()
	var loop := _u.blocks[at]
	_leave_blocks(at + 1, func():
		_loop_pass(loop)
		if stop:
			_abandon(loop)
		_jump([Op.JUMP] as Array[int], loop.stop if stop else loop.again))
	_dead()


## Cyklus končí předčasně: generátor, který už nikdo nemá, se hned zavře a provede své finally.
func _abandon(loop: Block) -> void:
	if loop.made >= 0:
		_emit([Op.ABANDON, _temp(), loop.made, loop.source] as Array[int])


func _loop_index() -> int:
	for i in range(_u.blocks.size() - 1, -1, -1):
		if _u.blocks[i].t == "loop":
			return i
	return 0


func _return(n: Ast) -> void:
	if _u.blocks.all(func(b): return b.t == "loop" and b.mark < 0 and b.made < 0):
		_emit([Op.RETURN, _expr(n.a) if n.a != null else _const(null)] as Array[int])
		_dead()
		return
	# Hodnota se spočítá dřív, než se provedou bloky finally, a ty ji nesmí změnit.
	var value := _u.result
	if n.a != null:
		_into(n.a, value)
	else:
		_emit([Op.MOVE, value, _const(null)] as Array[int])
	_leave_blocks(0, func(): _emit([Op.RETURN, value] as Array[int]))
	_dead()


## Dokončí bloky nad úrovní keep a provede final (skok nebo návrat). Blok finally zbytek převezme sám.
func _leave_blocks(keep: int, final: Callable) -> void:
	var saved := _u.blocks.duplicate()
	var paused: Array[Block] = []
	var loops := _u.loops
	var handed := false
	while _u.blocks.size() > keep:
		var b: Block = _u.blocks.back()
		if b.from >= 0:
			_pause(b)
			paused.append(b)
		_u.blocks.pop_back()
		match b.t:
			"loop":
				_loop_pass(b)
				_abandon(b)
				_u.loops -= 1
			"arm":
				if b.name != "":
					_forget(b.name)
				_emit([Op.HANDLING, b.previous, b.previous, 1] as Array[int])
			"with":
				_call_exit(b.exit)
			"finally":
				var number := b.exits.size() + 2
				b.exits.append([number, keep, final])
				_emit([Op.HANDLING, b.previous, b.previous, 0] as Array[int])
				_emit([Op.MOVE, b.kind, _const(number)] as Array[int])
				_jump([Op.JUMP] as Array[int], b.start)
				handed = true
		if handed:
			break
	if not handed:
		final.call()
	_u.blocks.assign(saved)
	_u.loops = loops
	for b in paused:
		b.from = _u.code.ops.size()


func _call_exit(exit: int) -> void:
	var mark := _u.next
	var start := _temp(3)
	for i in 3:
		_emit([Op.MOVE, start + i, _const(null)] as Array[int])
	_emit([Op.CALL, _temp(), exit, start, 3] as Array[int])
	_u.next = mark


# ---------------------------------------------------------------- výjimky

## Od tohoto místa výjimky míří na návěští handler; exception a previous jsou registry.
func _guard(b: Block, handler: int, exception: int, previous: int) -> void:
	b.guard = [handler, exception, previous]
	b.from = _u.code.ops.size()


func _pause(b: Block) -> void:
	var here := _u.code.ops.size()
	if here > b.from:
		_u.code.guards.append([b.from, here, b.guard[0], b.guard[1], b.guard[2]])
	b.from = -1


func _push(t: String) -> Block:
	var out := Block.new()
	out.t = t
	_u.blocks.append(out)
	return out


func _pop(b: Block) -> void:
	if b.from >= 0:
		_pause(b)
	_u.blocks.pop_back()


func _try(n: Ast) -> void:
	if n.d.is_empty():
		_try_except(n)
		return
	var before: Variant = _snapshot()
	var final := _push("finally")
	final.kind = _temp()
	final.start = _label()
	var exception := _temp()
	var previous := _temp()
	var handler := _label()
	final.previous = previous
	_guard(final, handler, exception, previous)
	if n.b.is_empty():
		_block(n.a)
	else:
		_try_except(n)
	var after: Variant = _snapshot()
	_pop(final)
	_mark = false
	_emit([Op.MOVE, final.kind, _const(0)] as Array[int])
	_emit([Op.HANDLING, previous, previous, 0] as Array[int])
	_jump([Op.JUMP] as Array[int], final.start)
	_place(handler)
	_emit([Op.MOVE, final.kind, _const(1)] as Array[int])
	_place(final.start)
	# Vlastní tělo finally. Výjimka v něm musí vrátit předchozí obsluhovanou.
	var inside := _push("arm")
	inside.previous = previous
	var again := _label()
	var other := _temp(2)
	_guard(inside, again, other, other + 1)
	_u.known = before if before != null else {}
	var known: Dictionary = _u.known.duplicate()
	_block(n.d)
	var ended: bool = _u.known == null
	var gained: Dictionary = {} if ended else _u.known
	_pop(inside)
	_mark = false
	var next := _label()
	_jump([Op.JNEQ, final.kind, _const(1)] as Array[int], next)
	_emit([Op.RERAISE, _temp(), exception, previous] as Array[int])
	_place(again)
	_emit([Op.RERAISE, _temp(), other, previous] as Array[int])
	_place(next)
	for exit: Array in final.exits:
		var skip := _label()
		_jump([Op.JNEQ, final.kind, _const(exit[0])] as Array[int], skip)
		_leave_blocks(exit[1], exit[2])
		_place(skip)
	if ended or after == null:
		_u.known = null
	else:
		for name: String in gained:
			if not known.has(name):
				after[name] = true
		_u.known = after


func _try_except(n: Ast) -> void:
	var before: Variant = _snapshot()
	var exception := _temp()
	var previous := _temp()
	var handler := _label()
	var end := _label()
	var body := _push("try")
	_guard(body, handler, exception, previous)
	_block(n.a)
	_pop(body)
	_block(n.c)
	var known: Variant = _snapshot()
	_mark = false
	_jump([Op.JUMP] as Array[int], end)
	_place(handler)
	var caught_all := false
	for arm: Array in n.b:
		_u.known = before.duplicate() if before is Dictionary else {}
		var next := _label()
		_line = arm[3].line
		var mark := _u.next
		# Chyba při hledání správného except nesmí nechat výjimku obsluhovanou.
		var block := _push("arm")
		block.previous = previous
		var failed := _label()
		var other := _temp(2)
		_guard(block, failed, other, other + 1)
		if arm[0] != null:
			var matched := _temp()
			_emit([Op.MATCHES, matched, exception, _expr(arm[0])] as Array[int])
			_jump([Op.JF, matched] as Array[int], next)
		else:
			caught_all = true
		if arm[1] != "":
			_store(arm[1], exception)
			block.name = arm[1]
		_block(arm[2])
		known = _merge(known, _u.known)
		_pop(block)
		_mark = false
		if arm[1] != "":
			_forget(arm[1])
		_emit([Op.HANDLING, previous, previous, 1] as Array[int])
		_jump([Op.JUMP] as Array[int], end)
		_place(failed)
		if arm[1] != "":
			_forget(arm[1])
		_emit([Op.RERAISE, _temp(), other, previous] as Array[int])
		_place(next)
		_u.next = mark
	if not caught_all:
		_emit([Op.RERAISE, _temp(), exception, previous] as Array[int])
	_place(end)
	_u.known = known


func _with(n: Ast) -> void:
	_with_item(n, 0)


func _with_item(n: Ast, i: int) -> void:
	if i == n.a.size():
		_block(n.b)
		return
	var before: Variant = _snapshot()
	var value := _temp()
	var exit := _temp()
	_line = n.a[i][0].line
	_emit([Op.WITH, value, _expr(n.a[i][0]), exit] as Array[int])
	var block := _push("with")
	block.exit = exit
	var handler := _label()
	var exception := _temp()
	var previous := _temp()
	_guard(block, handler, exception, previous)
	if n.a[i][1] != null:
		_to(n.a[i][1], value)
	_with_item(n, i + 1)
	_pop(block)
	_mark = false
	_line = n.line
	var end := _label()
	_call_exit(exit)
	_jump([Op.JUMP] as Array[int], end)
	_place(handler)
	var inside := _push("arm")
	inside.previous = previous
	var failed := _label()
	var other := _temp(2)
	_guard(inside, failed, other, other + 1)
	var swallowed := _temp()
	var again := _label()
	_emit([Op.EXIT, swallowed, exit, exception] as Array[int])
	_jump([Op.JF, swallowed] as Array[int], again)
	_pop(inside)
	_emit([Op.HANDLING, previous, previous, 1] as Array[int])
	_jump([Op.JUMP] as Array[int], end)
	_place(again)
	_emit([Op.RERAISE, _temp(), exception, previous] as Array[int])
	_place(failed)
	_emit([Op.RERAISE, _temp(), other, previous] as Array[int])
	_place(end)
	_u.known = before


# ---------------------------------------------------------------- match

func _match(n: Ast) -> void:
	var subject := _temp()
	_into(n.a, subject)
	var end := _label()
	var before: Variant = _snapshot()
	var known: Variant = null
	var complete := false
	for arm: Array in n.b:
		var mark := _u.next
		var next := _label()
		_line = arm[0].line
		_u.known = before.duplicate() if before is Dictionary else {}
		var captures := {}
		_pattern(arm[0], subject, next, captures)
		for name: String in captures:
			_store(name, captures[name])
		if arm[1] != null:
			_branch(arm[1], next, false)
		_block(arm[2])
		known = _merge(known, _u.known)
		if _u.known != null:
			_jump([Op.JUMP] as Array[int], end)
		_place(next)
		_u.next = mark
		complete = arm[1] == null and arm[0].t == "p_name"
	_u.known = known if complete else _merge(known, before)
	_place(end)


## Porovná hodnotu se vzorem, při neshodě skočí na návěští next. Zachycené hodnoty nechá v registrech captures.
func _pattern(p: Ast, value: int, next: int, captures: Dictionary) -> void:
	match p.t:
		"p_value":
			var mark := _u.next
			_jump([Op.JNEQ, value, _expr(p.a)] as Array[int], next)
			_u.next = mark
		"p_const":
			var same := _temp()
			_emit([Op.IS, same, value, _const(p.a)] as Array[int])
			_jump([Op.JF, same] as Array[int], next)
		"p_name":
			_capture(p.a, value, captures)
		"p_as":
			_pattern(p.a, value, next, captures)
			_capture(p.b, value, captures)
		"p_or":
			var done := _label()
			var mark := _u.next
			var names := {}          # všechny možnosti ukládají do stejných registrů
			for i in p.a.size():
				var other := _label() if i < p.a.size() - 1 else next
				var own := captures.duplicate()
				_pattern(p.a[i], value, other, own)
				for name: String in own:
					if captures.has(name):
						continue
					if not names.has(name):
						names[name] = _temp()
					_emit([Op.MOVE, names[name], own[name]] as Array[int])
				if i < p.a.size() - 1:
					_jump([Op.JUMP] as Array[int], done)
					_place(other)
			_place(done)
			captures.merge(names)
			if names.is_empty():
				_u.next = mark
		"p_seq":
			var items: Array = p.a
			var star := -1
			for i in items.size():
				if items[i].t == "p_star":
					star = i
			var parts := _temp()
			_emit([Op.SEQUENCE, parts, value, items.size() - (1 if star >= 0 else 0), 1 if star >= 0 else 0] as Array[int])
			_jump([Op.JF, parts] as Array[int], next)
			for i in items.size():
				if items[i].t == "p_name" and items[i].a == null or items[i].t == "p_star" and items[i].a == null:
					continue
				var part := _temp()
				if i == star:
					_emit([Op.PARTS, part, parts, _const(i), _const(items.size() - 1 - i)] as Array[int])
					_capture(items[i].a, part, captures)
				else:
					_emit([Op.PART, part, parts, _const(i if star < 0 or i < star else i - items.size())] as Array[int])
					_pattern(items[i], part, next, captures)
		"p_map":
			var keys: Array = p.a.map(func(pair): return pair[0].a)
			var start := _temp(keys.size())
			for i in keys.size():
				if keys[i] is Ast:
					_into(keys[i], start + i)
				else:
					_emit([Op.MOVE, start + i, _const(keys[i])] as Array[int])
			var parts := _temp()
			_emit([Op.TUPLE, parts, start, keys.size()] as Array[int])
			_emit([Op.MAPPING, parts, value, parts, 1 if p.b != null else 0] as Array[int])
			_jump([Op.JF, parts] as Array[int], next)
			for i in keys.size():
				var part := _temp()
				_emit([Op.PART, part, parts, _const(i)] as Array[int])
				_pattern(p.a[i][1], part, next, captures)
			if p.b != null:
				var rest := _temp()
				_emit([Op.PART, rest, parts, _const(keys.size())] as Array[int])
				_capture(p.b, rest, captures)
		"p_class":
			var parts := _temp()
			var names: Array = p.c.map(func(pair): return pair[0])
			_emit([Op.INSTANCE, parts, value, _expr(p.a), p.b.size(), _const(names)] as Array[int])
			_jump([Op.JF, parts] as Array[int], next)
			var inner: Array = p.b + p.c.map(func(pair): return pair[1])
			for i in inner.size():
				var part := _temp()
				_emit([Op.PART, part, parts, _const(i)] as Array[int])
				_pattern(inner[i], part, next, captures)


func _capture(name: Variant, value: int, captures: Dictionary) -> void:
	if name == null:
		return
	var at := _temp()
	_emit([Op.MOVE, at, value] as Array[int])
	captures[name] = at
