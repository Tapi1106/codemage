extends RefCounted
## Okenní funkce: hodnota pro každý řádek spočítaná z ostatních řádků jeho oddílu (PARTITION BY).

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Functions = preload("res://scripts/systems/lang/sql_functions.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Sorting = preload("res://scripts/systems/lang/sql_order.gd")


class WindowSpec extends RefCounted:
	var kind: String
	var args: Array = []
	var filter: Expr.Expr
	var coll := ""
	var partition: Array = []      ## Order bez směru
	var order: Array = []          ## Order
	var rows_mode := false         ## ROWS; jinak RANGE, kde patří k sobě řádky se stejným řazením
	var from := "UNBOUNDED PRECEDING"
	var to := "CURRENT"
	var from_count: Expr.Expr
	var to_count: Expr.Expr


## contexts jsou řádky dotazu [řádky zdrojů, agregace, okna]. Vrátí je seřazené podle posledního okna a s vyplněnými okny.
static func compute(rt: Runtime, scope: Expr.Scope, specs: Array, contexts: Array) -> Array:
	for spec: WindowSpec in specs:
		var terms: Array = spec.partition + spec.order
		var keys: Array = []
		for context: Array in contexts:
			_enter(scope, context)
			keys.append(terms.map(func(term): return term.expr.eval(rt)))
			if rt._failed:
				return contexts
		var order := Sorting.indexes(rt, keys, terms)
		if rt._failed or not Errors.charge(rt, contexts.size() * (8 + terms.size() * 6)):
			return contexts
		contexts = order.map(func(i): return contexts[i])
		keys = order.map(func(i): return keys[i])
		var start := 0
		while start < contexts.size() and not rt._failed:
			var end := start + 1
			while end < contexts.size() and _compare(terms, keys[start], keys[end], 0, spec.partition.size()) == 0:
				end += 1
			_partition(rt, scope, spec, contexts.slice(start, end), keys.slice(start, end), terms)
			start = end
	return contexts


static func _enter(scope: Expr.Scope, context: Array) -> void:
	scope.rows = context[0]
	scope.aggregates = context[1]


static func _compare(terms: Array, a: Array, b: Array, from: int, to: int) -> int:
	for i in range(from, to):
		var result: int = terms[i].compare(a[i], b[i])
		if result != 0:
			return result
	return 0


static func _partition(rt: Runtime, scope: Expr.Scope, spec: WindowSpec, contexts: Array, keys: Array, terms: Array) -> void:
	var size := contexts.size()
	var peer_start: Array = []     ## první řádek se stejným řazením
	var peer_end: Array = []       ## první řádek za nimi
	var rank: Array = []
	var groups := 0
	peer_end.resize(size)
	for i in size:
		var same := i > 0 and _compare(terms, keys[i - 1], keys[i], spec.partition.size(), terms.size()) == 0
		peer_start.append(peer_start[i - 1] if same else i)
		groups += 0 if same else 1
		rank.append(groups)
	for i in range(size - 1, -1, -1):
		peer_end[i] = peer_end[i + 1] if i + 1 < size and peer_start[i + 1] == peer_start[i] else i + 1
	var args: Array = []
	for context: Array in contexts:
		if rt._failed:
			return
		_enter(scope, context)
		args.append(spec.args.map(func(arg): return arg.eval(rt)) if spec.filter == null or spec.filter.truth(rt) else null)
	if rt._failed:
		return
	var framed := not spec.kind in ["ROW_NUMBER", "RANK", "DENSE_RANK", "PERCENT_RANK", "CUME_DIST", "NTILE", "LAG", "LEAD"]
	var frame := _Frame.new()
	if framed:
		frame.from_count = _count(rt, spec.from_count)
		frame.to_count = _count(rt, spec.to_count)
	for i in size:
		if not rt.tick():
			return
		var value: Variant = null
		match spec.kind:
			"ROW_NUMBER": value = i + 1
			"RANK": value = peer_start[i] + 1
			"DENSE_RANK": value = rank[i]
			"PERCENT_RANK": value = float(peer_start[i]) / (size - 1) if size > 1 else 0.0
			"CUME_DIST": value = float(peer_end[i]) / size
			"NTILE": value = _ntile(rt, args[0][0], i, size)
			"LAG", "LEAD": value = _shifted(spec.kind, args, i)
			_: value = _framed(rt, spec, frame, args, i, peer_start[i], peer_end[i])
		if rt._failed:
			return
		contexts[i][2].append(value)


## Průběžný výsledek nad oknem; když okno jen roste, nepočítá se znovu od začátku.
class _Frame extends RefCounted:
	var from_count := 0
	var to_count := 0
	var start := -1
	var end := -1
	var state: Functions.Accumulator


static func _count(rt: Runtime, expr: Expr.Expr) -> int:
	if expr == null:
		return 0
	var value: Variant = Values.store(expr.eval(rt), Values.AFF_INTEGER)
	if value is int and value >= 0:
		return mini(value, 1000000)
	rt.abort("Počet řádků v ROWS musí být nezáporné celé číslo.", "The number of rows in ROWS must be a non-negative whole number.")
	return 0


static func _edge(kind: String, count: int, at: int, current: int, size: int) -> int:
	match kind:
		"UNBOUNDED PRECEDING": return 0
		"UNBOUNDED FOLLOWING": return size
		"PRECEDING": return at - count
		"FOLLOWING": return at + count
	return current


static func _framed(rt: Runtime, spec: WindowSpec, frame: _Frame, args: Array, i: int, peer_start: int, peer_end: int) -> Variant:
	var size := args.size()
	var start := clampi(_edge(spec.from, frame.from_count, i, i if spec.rows_mode else peer_start, size), 0, size)
	var end := clampi(_edge(spec.to, frame.to_count, i + 1, i + 1 if spec.rows_mode else peer_end, size), 0, size)
	match spec.kind:
		"FIRST_VALUE": return args[start][0] if start < end else null
		"LAST_VALUE": return args[end - 1][0] if start < end else null
		"NTH_VALUE":
			var nth: Variant = Values.store(args[i][1], Values.AFF_INTEGER)
			if not nth is int or nth <= 0:
				rt.abort("Druhá hodnota NTH_VALUE musí být kladné celé číslo.", "The second value of NTH_VALUE must be a positive whole number.")
				return null
			return args[start + nth - 1][0] if nth <= end - start else null
	if frame.state == null or start != frame.start or end < frame.end:
		# Desetinný součet zůstane v SQLite desetinný, i když desetinná hodnota z okna odejde.
		var inexact := frame.state != null and frame.state.inexact
		frame.state = Functions.Accumulator.new(spec.kind, spec.coll)
		frame.state.inexact = inexact
		frame.state.latest = spec.from != "UNBOUNDED PRECEDING"
		frame.start = start
		frame.end = start
	for at in range(frame.end, end):
		if not rt.tick():
			return null
		if args[at] != null:
			Errors.weigh(rt, args[at][0] if not args[at].is_empty() else null)
			frame.state.step(rt, args[at])
	frame.end = maxi(end, start)
	return frame.state.result(rt)


static func _ntile(rt: Runtime, value: Variant, at: int, size: int) -> Variant:
	var tiles: Variant = Values.store(value, Values.AFF_INTEGER)
	if not tiles is int or tiles <= 0:
		rt.abort("NTILE potřebuje kladné celé číslo.", "NTILE needs a positive whole number.")
		return null
	@warning_ignore("integer_division")
	var small: int = size / tiles
	var large: int = size % tiles
	if at < large * (small + 1):
		@warning_ignore("integer_division")
		return at / (small + 1) + 1
	@warning_ignore("integer_division")
	return large + (at - large * (small + 1)) / small + 1


static func _shifted(kind: String, args: Array, i: int) -> Variant:
	var mine: Array = args[i]
	var offset: Variant = Values.to_int(mine[1]) if mine.size() > 1 else 1
	if mine.size() > 1 and mine[1] == null:
		return null
	var at: int = i - offset if kind == "LAG" else i + offset
	if at >= 0 and at < args.size():
		return args[at][0]
	return mine[2] if mine.size() > 2 else null
