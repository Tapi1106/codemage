extends RefCounted
## Zkontrolovaný strom ze slovníků přestaví na uzly, které umějí běžet (c_nodes.gd, c_statements.gd). Tady se rozhoduje,
## co zůstane mimo paměť: číslo a ukazatel, na které program nikde nebere adresu.

const LangBase := preload("res://scripts/systems/lang/lang_runtime.gd")
const M := preload("res://scripts/systems/lang/c_memory.gd")
const N := preload("res://scripts/systems/lang/c_nodes.gd")
const S := preload("res://scripts/systems/lang/c_statements.gd")
const LEVELS := 60                ## po kolika úrovních výrazu pokračuje překlad v novém vlákně
const COMPARE := {"<":N.Less, ">":N.Greater, "<=":N.LessEqual, ">=":N.GreaterEqual, "==":N.Equal, "!=":N.Different}
const INT_OPS := {"+":N.Add, "-":N.Subtract, "*":N.Multiply}


class Function extends RefCounted:
	var name := ""
	var id := 0
	var signature := ""
	var params: Array = []        ## [místo, kód typu nebo -1 mimo paměť, velikost]
	var slots := 0
	var before: Array = []        ## délky polí v parametrech
	var body: S.Statement = null
	var height := 1
	var extra := -1               ## místo pro hodnoty za ...
	var is_void := false
	var library := ""             ## metoda knihovny
	var game := false
	var single := false           ## varianta pro float (sqrtf)


static var _shared := {}          ## funkce knihovny jsou pro všechny programy stejné

var p                             ## překladač s tabulkami typů
var functions: Array = [null]     ## podle čísla funkce
var setup: Array = []             ## příprava globálních a statických proměnných
var spent := 0                    ## kroky výrazu, který se právě překládá
var _level := 0
var _texts := 0
var _extra := -1                  ## místo pro hodnoty za ... právě překládané funkce
var _returns := "int"
var _preparing := false
var _allocates := false           ## blok si bere paměť, na konci ji uvolní


func program(parser: RefCounted) -> void:
	p = parser
	functions.resize(p.functions.size()+1)
	for name in p.functions:
		var fn: Dictionary = p.functions[name]
		functions[fn.id] = _library_function(fn) if fn.has("header") else _function(fn)
	var inside := setup
	setup = []
	for node in p.globals:
		for d in node.items:
			d.global = true
			setup.append(_declare(d,true))
	setup.append_array(inside)
	p = null


func _function(fn: Dictionary) -> Function:
	var out := Function.new()
	out.name = fn.name
	out.id = fn.id
	out.signature = fn.sig
	out.is_void = fn.t == "void"
	if not fn.has("body"):
		return out
	for d in fn.args:
		var code: int = p.type_code(d.t)
		out.params.append([d.slot,code if d.get("mem",false) or code == M.RECORD else -1,p.size(d.t)])
	out.slots = fn.slots
	out.extra = fn.get("extra",-1)
	for item in fn.pre:
		out.before.append(_length(item))
	_extra = out.extra
	_returns = fn.t
	out.body = statement(fn.body)
	out.height = out.body.height+3
	return out


func _library_function(fn: Dictionary) -> Function:
	var known: Function = _shared.get(fn.name)
	if known and known.id == fn.id and known.signature == fn.sig:
		return known
	var out := Function.new()
	out.name = fn.name
	out.id = fn.id
	out.signature = fn.sig
	out.is_void = fn.t == "void"
	out.library = _library(fn.name)
	out.single = out.library != "c_"+fn.name
	out.game = fn.header == "codemage.h"
	_shared[fn.name] = out
	return out


## Metoda běhu, která funkci knihovny provede.
func _library(name: String) -> String:
	return "c_"+(name.left(-1) if name.left(-1) in M.Headers.FLOAT_VARIANTS and name.ends_with("f") else name)


# ---------------------------------------------------------------- výrazy

func made(node: N.Expr, e: Dictionary, parts: Array, extra := 1) -> N.Expr:
	node.line = e.line
	var tallest := 0
	for part in parts:
		if part != null:
			tallest = maxi(tallest,part.height)
	node.height = tallest+extra
	return node


func expr(e: Dictionary) -> N.Expr:
	_level += 1
	var node: N.Expr = LangBase.on_fresh_stack(_expr.bind(e)) if _level%LEVELS == 0 else _expr(e)
	_level -= 1
	return node


func _constant(e: Dictionary, v: Variant) -> N.Const:
	var node := N.Const.new()
	node.v = v
	node.line = e.line
	return node


func _expr(e: Dictionary) -> N.Expr:
	spent += 1
	match e.k:
		"num","fn": return _constant(e,e.v)
		"str","init","deref","index","field","var": return _value(e)
		"length":
			var node := N.Local.new()
			node.slot = e.slot
			return made(node,e,[])
		"measure":
			var node := N.Measure.new()
			var before := spent
			node.lengths = e.lengths.map(_length)
			spent = before
			node.a = expr(e.a)
			return made(node,e,node.lengths+[node.a])
		"addr":
			var place := address(e.a)
			if place is N.Index and place.count >= 0:
				place.count += 1
			return place
		"cast":
			if e.t == "void":
				return expr(e.a)
			return converted(e.a,e.t)
		"cond":
			var node := N.Choice.new()
			node.a = expr(e.a)
			var before := spent
			node.yes = converted(e.yes,e.t)
			node.yes_cost = spent-before
			spent = before
			node.no = converted(e.no,e.t)
			node.no_cost = spent-before
			spent = before
			return made(node,e,[node.a,node.yes,node.no])
		"unary": return _unary(e)
		"assign","inc": return _assign(e)
		"binary","distance": return _binary(e)
		"call": return _call(e)
		"va": return _variadic(e)
		"va_count": return N.VaCount.new()
		"errno": return N.Errno.new()
	return N.Expr.new()


## Výraz převedený na jiný typ. Když se hodnota nezmění, uzel navíc nevznikne.
func converted(e: Dictionary, t: String) -> N.Expr:
	var node := expr(e)
	return convert_node(node,p.type_code(p.decay(e.t)),p.type_code(t),e)


func convert_node(node: N.Expr, from: int, to: int, e: Dictionary) -> N.Expr:
	if from >= M.RECORD or to >= M.RECORD or _fits(from,to):
		return node
	if from <= M.LONG and to == M.DOUBLE:
		if node is N.Const:
			return _constant(e,float(node.v))
		var real := N.ToFloat.new()
		real.a = node
		return made(real,e,[node])
	var out := N.Convert.new()
	out.a = node
	out.code = to
	out.from = from
	return made(out,e,[node])


static func _fits(from: int, to: int) -> bool:
	if from == to or (from == M.FLOAT and to == M.DOUBLE):
		return true
	if from in [M.FLOAT,M.DOUBLE] or to in [M.FLOAT,M.DOUBLE,M.BOOL]:
		return false
	if to in [M.LONG,M.ULONG,M.PTR]:
		return true
	match to:
		M.INT: return from < M.INT
		M.UINT: return from in [M.UCHAR,M.BOOL,M.USHORT]
		M.SHORT: return from < M.SHORT
		M.USHORT: return from in [M.UCHAR,M.BOOL]
	return from == M.BOOL


## Proměnná, která nemá místo v paměti.
func _outside_memory(e: Dictionary) -> bool:
	return e.k == "var" and not e.d.get("mem",false) and p.type_code(e.t) <= M.PTR


func _value(e: Dictionary) -> N.Expr:
	if _outside_memory(e):
		if e.d.persistent:
			var global := N.Global.new()
			global.slot = e.d.slot
			return made(global,e,[])
		var local := N.Local.new()
		local.slot = e.d.slot
		local.name = e.name
		return made(local,e,[])
	var place := address(e,false)
	var code: int = p.type_code(e.t)
	if code == M.ARRAY:
		return place
	if e.has("bits"):
		var part := N.LoadBits.new()
		part.address = place
		part.shift = e.shift
		part.bits = e.bits
		part.signed = e.signed
		return made(part,e,[place])
	if code == M.RECORD:
		var whole := N.LoadRecord.new()
		whole.address = place
		whole.size = p.size(e.t)
		return made(whole,e,[place])
	var node := N.Load.new()
	node.address = place
	node.code = code
	return made(node,e,[place])


## Adresa objektu. counted = započítat krok za uzel.
func address(e: Dictionary, counted := true) -> N.Expr:
	if counted:
		spent += 1
	match e.k:
		"var":
			var node := N.LocalAddress.new()
			node.slot = e.d.slot
			node.fixed = e.d.persistent
			return made(node,e,[])
		"str": return _text(e)
		"init":
			var node := N.Compound.new()
			node.size = p.size(e.t)
			node.items = _items(e)
			node.fixed = _preparing
			_allocates = true
			return made(node,e,node.items.map(func(i): return i[2]),3)
		"deref": return expr(e.a)
		"index":
			var node := N.Index.new()
			node.base = expr(e.a)
			node.index = expr(e.b)
			_stride(node,e.scale)
			var t: String = p.plain(e.a.t)
			if t in p.arrays and p.arrays[t].n > 0 and not (p.arrays[t].n == 1 and e.a.k == "field"):
				node.count = p.arrays[t].n
			return made(node,e,[node.base,node.index,node.wide])
		"field": return _field(e)
	var temporary := N.Temporary.new()
	_allocates = true
	temporary.value = expr(e)
	temporary.size = p.size(e.t)
	return made(temporary,e,[temporary.value])


func _stride(node: N.Expr, scale: Dictionary) -> void:
	if scale.k == "num":
		node.stride = scale.v
	else:
		node.wide = expr(scale)


func _field(e: Dictionary) -> N.Expr:
	var base: N.Expr = expr(e.a) if e.through else address(e.a)
	if base is N.LocalAddress and not e.through:
		base.offset += e.offset
		return base
	if e.offset == 0 and not e.through:
		return base
	var node := N.Member.new()
	node.base = base
	node.offset = e.offset
	return made(node,e,[base])


func _text(e: Dictionary) -> N.Expr:
	var node := N.Text.new()
	_texts += 1
	node.id = _texts
	node.bytes = e.bytes
	return made(node,e,[])


func _unary(e: Dictionary) -> N.Expr:
	if e.op == "+":
		return converted(e.a,e.t)
	if e.op == "!":
		var no := N.Not.new()
		no.a = expr(e.a)
		return made(no,e,[no.a])
	var node: N.Expr = N.Negative.new() if e.op == "-" else N.Inverse.new()
	node.a = converted(e.a,e.t)
	node.code = p.type_code(e.t)
	return made(node,e,[node.a])


func _binary(e: Dictionary) -> N.Expr:
	if e.k == "distance":
		var apart := N.Distance.new()
		apart.a = expr(e.a)
		apart.b = expr(e.b)
		apart.stride = expr(e.scale)
		return made(apart,e,[apart.a,apart.b,apart.stride])
	if e.has("scale"):
		var node := N.PointerAdd.new()
		node.a = expr(e.a)
		node.b = expr(e.b)
		node.stride = expr(e.scale)
		node.down = e.op == "-"
		return made(node,e,[node.a,node.b,node.stride])
	var op: String = e.op
	if e.has("sized"):
		var node := N.Sized.new()
		node.a = expr(e.a)
		node.b = expr(e.b)
		return made(node,e,[node.a,node.b])
	if op in ["&&","||",","]:
		var node: N.Binary = N.And.new() if op == "&&" else (N.Or.new() if op == "||" else N.Comma.new())
		node.a = expr(e.a)
		var before := spent
		node.b = expr(e.b)
		if op != ",":
			node.cost = spent-before
			spent = before
		return made(node,e,[node.a,node.b])
	var code: int = p.type_code(e.calc)
	var node: N.Binary
	if op in COMPARE and (code != M.ULONG or op in ["==","!="]):
		node = COMPARE[op].new()
	elif code == M.INT and op in INT_OPS:
		node = INT_OPS[op].new()
	elif code == M.DOUBLE and op in INT_OPS:
		node = N.Real.new()
	else:
		node = N.Binary.new()
	node.op = op
	node.code = code
	node.a = converted(e.a,e.calc)
	node.b = expr(e.b) if op in ["<<",">>"] else converted(e.b,e.calc)
	return made(node,e,[node.a,node.b])


# ---------------------------------------------------------------- změny proměnných

func _change(e: Dictionary) -> N.Change:
	var code: int = p.type_code(e.t)
	if e.k == "inc" or (e.b.k == "num" and e.op in ["+","-"] and e.b.v is int and absi(e.b.v) < 1 << 40):
		var amount: int = 1 if e.k == "inc" else e.b.v
		if code == M.INT and (e.k == "inc" or e.calc == "int"):
			var step := N.Step.new()
			step.by = -amount if (e.down if e.k == "inc" else e.op == "-") else amount
			if e.k == "assign":
				spent += 1
			return made(step,e,[])
	var change := N.Change.new()
	change.from = code
	if e.k == "inc":
		change.op = "-" if e.down else "+"
		change.calc = p.type_code(p.promote(e.t))
		change.other = change.calc
		change.value = _constant(e,1.0 if change.calc in [M.FLOAT,M.DOUBLE] else 1)
		if code == M.PTR:
			change.stride = expr(e.scale)
	else:
		change.op = e.op
		change.calc = p.type_code(e.calc)
		change.other = p.type_code(p.decay(e.b.t))
		change.value = expr(e.b)
		if e.has("scale"):
			change.stride = expr(e.scale)
	return made(change,e,[change.value,change.stride])


func _assign(e: Dictionary) -> N.Expr:
	var simple: bool = e.k == "assign" and e.op == "="
	var target: Dictionary = e.a
	if _outside_memory(target):
		spent += 1
		var node: N.Expr = N.SetLocal.new() if simple else N.ChangeLocal.new()
		node.slot = target.d.slot
		node.fixed = target.d.persistent
		node.name = target.name
		node.type = e.t
		if simple:
			node.value = converted(e.b,e.t)
			return made(node,e,[node.value])
		node.change = _change(e)
		node.post = e.get("post",false)
		return made(node,e,[node.change])
	var store := N.Store.new()
	store.address = address(target)
	store.code = p.type_code(e.t)
	store.name = target.get("name","*")
	store.type = e.t
	if target.has("bits"):
		store.bits = target.bits
		store.shift = target.shift
		store.signed = target.signed
	if simple:
		store.value = converted(e.b,e.t)
	else:
		store.change = _change(e)
		store.post = e.get("post",false)
	return made(store,e,[store.address,store.value,store.change])


# ---------------------------------------------------------------- volání

func _call(e: Dictionary) -> N.Expr:
	var args := []
	var types := []
	for i in e.args.size():
		var a: Dictionary = e.args[i]
		if i < e.params.size() and e.params[i] != "?":
			args.append(converted(a,e.params[i]))
		else:
			args.append(expr(a))
			types.append(p.promote(p.decay(a.t)) if p.decay(a.t) != "float" else "double")
	spent += 1
	var name: String = e.a.get("fn","")
	if name and p.functions[name].has("header"):
		var library := N.LibraryCall.new()
		library.method = StringName(_library(name))
		library.args = args
		if p.functions[name].header == "codemage.h":
			library.name = name
		else:
			library.types = types
			library.format = e.get("format",{})
		made(library,e,args)
		if library.method != StringName("c_"+name):
			return convert_node(library,M.DOUBLE,M.FLOAT,e)
		return library
	var node := N.Call.new()
	node.args = args
	node.types = types
	if name:
		node.id = e.a.v
		return made(node,e,args)
	node.callee = expr(e.a)
	node.signature = p.sub(p.decay(e.a.t))
	node.open = e.has("open")
	return made(node,e,args+[node.callee])


func _variadic(e: Dictionary) -> N.Expr:
	if e.op == "va_end":
		return expr(e.a)
	if e.op == "va_arg":
		var node := N.VaArg.new()
		node.list = expr(e.a)
		node.type = e.t
		return made(node,e,[node.list],2)
	var fresh := {"k":"assign","op":"=","t":"va_list","a":e.a,"b":{"k":"va_count","t":"va_list","line":e.line},"line":e.line}
	if e.op == "va_copy":
		var copy := N.VaCopy.new()
		copy.list = expr(fresh)
		copy.source = expr(e.b)
		return made(copy,e,[copy.list,copy.source])
	var start := N.VaStart.new()
	start.list = expr(fresh)
	start.slot = _extra
	return made(start,e,[start.list])


# ---------------------------------------------------------------- deklarace

## Zápisy složené hodnoty: [posun, kód typu, hodnota nebo bajty textu, bity, první bit].
func _items(e: Dictionary) -> Array:
	var out := []
	for item in e.items:
		var code: int = p.type_code(item.t)
		var bytes := PackedByteArray()
		var value: N.Expr = null
		if item.e.k == "text":
			bytes = item.e.bytes
			value = _constant(item.e,0)
			code = M.ARRAY
		else:
			value = converted(item.e,item.t)
		out.append([item.offset,code,value,bytes,item.get("bits",0),item.get("shift",0)])
	return out


func _length(item: Dictionary) -> S.Statement:
	spent = 1
	var node := S.Length.new()
	node.slot = item.slot
	node.e = expr(item.e)
	node.cost = spent
	node.line = item.line
	node.height = node.e.height+1
	return node


func _declare(d: Dictionary, prepare := false) -> S.Statement:
	var code: int = p.type_code(d.t)
	var inside: bool = d.get("mem",false) or code >= M.RECORD
	spent = 1
	_level = 0 if prepare else 1
	var node: S.Statement
	_preparing = prepare
	if d.persistent and not prepare:
		setup.append(_declare(d,true))
		spent = 1
		node = S.NoteStatic.new()
		node.code = code
		node.in_memory = inside
	elif inside:
		node = _in_memory(d,code)
	else:
		node = S.DeclareStatic.new() if prepare else S.DeclareLocal.new()
		if d.has("init"):
			node.value = converted(d.init,d.t)
		elif prepare:
			node.value = _constant({"line":d.token.line},0.0 if code in [M.FLOAT,M.DOUBLE] else 0)
		node.height = 2+(node.value.height if node.value else 0)
	_level = 0
	_preparing = false
	node.slot = d.slot
	node.line = d.token.line
	node.cost = spent
	node.type = d.t
	if not prepare or d.get("global",false):
		node.name = d.name
	return node


func _in_memory(d: Dictionary, code: int) -> S.Statement:
	var node := S.DeclareMemory.new()
	_allocates = true
	node.size = p.size(d.t)
	node.fixed = d.persistent
	node.readonly = p.is_const(d.t)
	node.code = code
	node.type = d.t
	if p.is_vla(d.t) and code == M.ARRAY:
		node.wide = expr(p.size_expr(d.t,d.token))
	var tallest := 1
	if d.has("init"):
		if d.init.k == "init" and p.bare(d.init.t) == p.bare(d.t):
			node.items = _items(d.init)
			node.filled = true
			for item in node.items:
				tallest = maxi(tallest,item[2].height+2)
		else:
			node.value = converted(d.init,d.t)
			tallest = node.value.height+1
	node.height = tallest+1
	return node


# ---------------------------------------------------------------- příkazy

func statement(n: Dictionary) -> S.Statement:
	var node: S.Statement
	spent = 1
	_level = 0
	match n.k:
		"block": return _block(n)
		"decl":
			var parts := []
			var lengths: Array = n.get("lengths",[])
			var next := 0
			for i in n.items.size()+1:
				while next < lengths.size() and lengths[next].before == i:
					parts.append(_length(lengths[next]))
					next += 1
				if i < n.items.size():
					parts.append(_declare(n.items[i]))
			if parts.size() == 1:
				return parts[0]
			node = S.Several.new()
			node.parts = parts
			for part in parts:
				node.height = maxi(node.height,part.height+1)
		"expr":
			node = S.Evaluate.new()
			_level = 1
			node.e = expr(n.e)
			node.height = node.e.height+1
		"return":
			node = S.Return.new()
			if n.has("e"):
				_level = 1
				node.e = converted(n.e,_returns)
				node.height = node.e.height+1
		"break","continue","goto":
			node = S.Jump.new()
			node.flow = {"break":S.BREAK,"continue":S.CONTINUE,"goto":S.GOTO}[n.k]
			node.label = n.get("name","")
		"if": return _if(n)
		"switch":
			node = S.Switch.new()
			_level = 1
			node.condition = expr(n.cond)
			node.cost = spent
			node.cases = n.cases
			node.body = _block(n.body,true)
			node.labels = node.body.labels
			node.height = maxi(node.condition.height,node.body.height+1)+1
			node.line = n.line
			return node
		"while","do","for": return _loop(n)
		_: node = S.Statement.new()
	_level = 0
	node.cost = spent
	node.line = n.line
	return node


func _block(n: Dictionary, jumps := false) -> S.Block:
	var node: S.Block = S.LabelBlock.new() if n.marks or jumps else S.Block.new()
	var outside := _allocates
	_allocates = false
	for child in n.body:
		var s := statement(child)
		node.height = maxi(node.height,s.height+1)
		if node is S.LabelBlock and child.k == "decl":
			node.declared.append(node.body.size())
		node.body.append(s)
	node.scoped = _allocates
	_allocates = outside
	if node is S.LabelBlock:
		node.labels = n.marks
		node.direct = n.direct
		node.height += 2
	node.line = n.line
	return node


func _if(n: Dictionary) -> S.Statement:
	var node := S.If.new()
	node.line = n.line
	while true:
		spent = 1
		_level = 1
		var condition := expr(n.cond)
		node.conditions.append(condition)
		node.costs.append(spent)
		node.lines.append(n.line)
		var body := statement(n.yes)
		node.bodies.append(body)
		node.height = maxi(node.height,maxi(condition.height,body.height)+1)
		node.adopt(body)
		if n.no.is_empty():
			return node
		n = n.no
		if n.k != "if":
			node.otherwise = statement(n)
			node.adopt(node.otherwise)
			node.height = maxi(node.height,node.otherwise.height+1)
			return node
	return node


func _loop(n: Dictionary) -> S.Statement:
	var loop := S.Loop.new()
	loop.line = n.line
	loop.body_first = n.k == "do"
	var tallest := 1
	if n.has("cond"):
		spent = 0
		_level = 1
		loop.condition = expr(n.cond)
		loop.check_cost = spent
		tallest = loop.condition.height
	if n.has("next"):
		spent = 0
		_level = 1
		loop.next = expr(n.next)
		loop.next_cost = spent
		tallest = maxi(tallest,loop.next.height)
	loop.body = statement(n.body)
	loop.labels = loop.body.labels
	loop.height = maxi(tallest,loop.body.height)+3
	if not n.has("init"):
		return loop
	var node := S.For.new()
	node.start = statement(n.init)
	node.loop = loop
	node.labels = loop.labels
	node.line = n.line
	node.height = maxi(node.start.height,loop.height)+1
	return node
