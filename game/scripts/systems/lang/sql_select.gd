extends RefCounted
## Připravené dotazy a jejich provedení: spojení tabulek, skupiny, okna, řazení a rekurzivní WITH.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Functions = preload("res://scripts/systems/lang/sql_functions.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")
const Windows = preload("res://scripts/systems/lang/sql_window.gd")
const Sorting = preload("res://scripts/systems/lang/sql_order.gd")
const Order = Sorting.Order


# ---------------------------------------------------------------- zdroje řádků

## Tabulka, vnořený dotaz nebo rekurzivní WITH ve FROM.
class Source extends RefCounted:
	var table: Table
	var query: Expr.Query
	var turn: Turn                 ## rekurzivní WITH: řádek, který je právě na řadě
	var width := 0
	var left := false
	var on: Array = []             ## podmínky LEFT JOIN
	var is_single := false         ## tabulka hry, která má vždy jeden řádek (me, world)
	var count := 0                 ## kolik řádků měla naposled

	func rows(rt: Runtime) -> Array:
		var out: Array
		if table != null:
			out = table.list()
		elif query != null:
			out = query.rows(rt)
		else:
			out = [turn.row]
		count = maxi(count, out.size())
		return out

	func empty_row() -> Array:
		var out: Array = []
		out.resize(width + 1)
		return out


## Řádek, který rekurzivní část právě čte. Je zvlášť, aby plán neobsahoval odkaz sám na sebe.
class Turn extends RefCounted:
	var row: Array = []


## Jedna agregace dotazu.
class AggregateSpec extends RefCounted:
	var kind: String
	var args: Array = []
	var distinct := false
	var filter: Expr.Expr
	var order: Array = []
	var coll := ""


class Group extends RefCounted:
	var key: Array = []
	var states: Array = []
	var seen: Array = []           ## už započtené hodnoty pro DISTINCT
	var waiting: Array = []        ## [klíče, argumenty] agregací s ORDER BY
	var rows: Array = []           ## řádek, ze kterého se čtou sloupce mimo agregace


# ---------------------------------------------------------------- jeden SELECT

class Core extends RefCounted:
	var scope: Expr.Scope
	var sources: Array = []
	var before: Array = []         ## podmínky, které na žádné tabulce nezávisí
	var filters: Array = []        ## podmínky podle toho, po kolikátém zdroji se dají ověřit
	var outputs: Array = []        ## výrazy
	var columns: Array = []        ## Sorting.Output
	var distinct := false
	var grouped := false
	var group: Array = []
	var aggregates: Array = []
	var bare_from := -1            ## MIN nebo MAX, podle kterého se vybere řádek pro sloupce mimo agregace
	var having: Expr.Expr
	var windows: Array = []
	var value_rows: Array = []     ## VALUES
	var joined := false            ## poslední běh spojil dva zdroje a něco vrátil
	var _order: Array = []
	var _limit := -1
	var _out: Array = []
	var _keys: Array = []
	var _seen := {}
	var _done := false
	var _groups := {}
	var _contexts: Array = []

	## order platí jen pro samostatný SELECT. limit >= 0 dovolí skončit dřív.
	func run(rt: Runtime, order: Array, limit: int) -> Array:
		_order = order
		_limit = limit if order.is_empty() else -1
		_out = []
		_keys = []
		_seen = {}
		_done = limit == 0
		_groups = {}
		_contexts = []
		joined = false
		for source: Source in sources:
			source.count = 0
		if not value_rows.is_empty():
			for row: Array in value_rows:
				outputs = row
				_emit(rt)
		elif not _done:
			_scan(rt)
		if order.is_empty() or rt._failed:
			return _out
		return Sorting.indexes(_keys, order).map(func(i): return _out[i])

	func _scan(rt: Runtime) -> void:
		scope.rows = []
		scope.rows.resize(sources.size())
		var open := true
		for filter: Expr.Expr in before:
			open = open and filter.truth(rt)
		if open:
			_join(rt, 0)
		if rt._failed:
			return
		if grouped:
			_finish_groups(rt)
		if not windows.is_empty() and not rt._failed:
			_contexts = Windows.compute(rt, scope, windows, _contexts)
			for context: Array in _contexts:
				if _done or rt._failed:
					break
				scope.rows = context[0]
				scope.aggregates = context[1]
				scope.windows = context[2]
				_emit(rt)

	func _join(rt: Runtime, level: int) -> void:
		if level == sources.size():
			_row(rt)
			return
		var source: Source = sources[level]
		var checks: Array = filters[level]
		var matched := false
		for row: Array in source.rows(rt):
			if _done or not rt.tick():
				return
			scope.rows[level] = row
			var fits := true
			for condition: Expr.Expr in source.on:
				if not condition.truth(rt):
					fits = false
					break
			if not fits:
				continue
			matched = true
			for condition: Expr.Expr in checks:
				if not condition.truth(rt):
					fits = false
					break
			if fits:
				_join(rt, level + 1)
		if source.left and not matched and not _done and not rt._failed:
			scope.rows[level] = source.empty_row()
			if checks.all(func(condition): return condition.truth(rt)):
				_join(rt, level + 1)

	func _row(rt: Runtime) -> void:
		if sources.size() > 1 and not joined:
			joined = sources.filter(func(source): return not source.is_single).size() > 1
		if grouped:
			_accumulate(rt)
		elif not windows.is_empty():
			_contexts.append([scope.rows.duplicate(), [], []])
		else:
			_emit(rt)

	func _emit(rt: Runtime) -> void:
		var row: Array = []
		for output: Expr.Expr in outputs:
			row.append(output.eval(rt))
		if rt._failed:
			return
		if distinct:
			var key := Sorting.row_key(row, columns)
			if _seen.has(key):
				return
			_seen[key] = true
		if not _order.is_empty():
			_keys.append(_order.map(func(term): return row[term.index] if term.index >= 0 else term.expr.eval(rt)))
		_out.append(row)
		if _limit >= 0 and _out.size() >= _limit:
			_done = true

	# ------------------------------------------------------------ skupiny

	func _accumulate(rt: Runtime) -> void:
		var values: Array = []
		var key: Array = []
		for expr: Expr.Expr in group:
			var value: Variant = expr.eval(rt)
			values.append(value)
			key.append(Values.key(value, expr.coll))
		var target: Group = _groups.get(key)
		if target == null:
			target = _new_group(values)
			target.rows = scope.rows.duplicate()
			_groups[key] = target
		for i in aggregates.size():
			var spec: AggregateSpec = aggregates[i]
			if spec.filter != null and not spec.filter.truth(rt):
				continue
			var args: Array = []
			for arg: Expr.Expr in spec.args:
				args.append(arg.eval(rt))
			if rt._failed:
				return
			if spec.distinct:
				var once: Variant = Values.key(args[0], spec.coll)
				if target.seen[i].has(once):
					continue
				target.seen[i][once] = true
			if not spec.order.is_empty():
				target.waiting[i].append([spec.order.map(func(term): return term.expr.eval(rt)), args])
			elif target.states[i].step(rt, args) and i == bare_from:
				target.rows = scope.rows.duplicate()

	func _new_group(key: Array) -> Group:
		var out := Group.new()
		out.key = key
		for spec: AggregateSpec in aggregates:
			out.states.append(Functions.Accumulator.new(spec.kind, spec.coll))
			out.seen.append({})
			out.waiting.append([])
		return out

	func _finish_groups(rt: Runtime) -> void:
		var found: Array = _groups.values()
		if group.is_empty() and found.is_empty():
			var empty := _new_group([])
			empty.rows = sources.map(func(source): return source.empty_row())
			found = [empty]
		var order: Array = group.map(func(expr):
			var term := Order.new()
			term.coll = expr.coll
			return term)
		for at: int in Sorting.indexes(found.map(func(item): return item.key), order):
			if _done or not rt.tick():
				return
			var item: Group = found[at]
			var results: Array = []
			for i in aggregates.size():
				var waiting: Array = item.waiting[i]
				for next: int in Sorting.indexes(waiting.map(func(entry): return entry[0]), aggregates[i].order):
					item.states[i].step(rt, waiting[next][1])
				results.append(item.states[i].result(rt))
			scope.rows = item.rows
			scope.aggregates = results
			if having != null and not having.truth(rt):
				continue
			if windows.is_empty():
				_emit(rt)
			else:
				_contexts.append([item.rows, results, []])


# ---------------------------------------------------------------- celý dotaz

class Select extends RefCounted:
	var cores: Array = []
	var ops: Array = []            ## "", "UNION", "UNION ALL", "INTERSECT", "EXCEPT"
	var columns: Array = []        ## Sorting.Output
	var order: Array = []
	var limit: Expr.Expr
	var offset: Expr.Expr
	var recursive: Recursive       ## tělo WITH RECURSIVE místo obyčejných částí
	var lowest := 0                ## nejvzdálenější okolní dotaz, ze kterého čte sloupce

	func execute(rt: Runtime, want := -1) -> Array:
		if not rt.tick():
			return []
		if recursive != null:
			return recursive.execute(rt)
		var count := _count(rt, limit, -1)
		var skip := maxi(_count(rt, offset, 0), 0)
		if want >= 0:
			count = mini(count, want) if count >= 0 else want
		if rt._failed:
			return []
		var out: Array
		if cores.size() == 1:
			out = cores[0].run(rt, order, count + skip if count >= 0 else -1)
		else:
			out = combine(rt, cores, ops, columns)
			if not order.is_empty() and not rt._failed:
				var keys := out.map(func(row): return order.map(func(term): return row[term.index]))
				out = Sorting.indexes(keys, order).map(func(i): return out[i])
		if rt._failed:
			return []
		return out.slice(skip, skip + count) if count >= 0 else (out.slice(skip) if skip > 0 else out)

	static func _count(rt: Runtime, expr: Expr.Expr, otherwise: int) -> int:
		if expr == null:
			return otherwise
		var value: Variant = Values.store(expr.eval(rt), Values.AFF_INTEGER)
		if not value is int:
			rt.throw_error("datatype mismatch", "LIMIT a OFFSET potřebují celé číslo.", "LIMIT and OFFSET need a whole number.")
			return 0
		return clampi(value, -1, 1000000)

	## UNION, INTERSECT a EXCEPT vrací řádky seřazené, UNION ALL v pořadí dotazů.
	static func combine(rt: Runtime, parts: Array, joins: Array, outputs: Array) -> Array:
		var out: Array = parts[0].run(rt, [], -1)
		for i in range(1, parts.size()):
			var next: Array = parts[i].run(rt, [], -1)
			if rt._failed:
				return []
			if joins[i] == "UNION ALL":
				out = out + next
				continue
			var kept := {}
			for row: Array in out:
				var key := Sorting.row_key(row, outputs)
				if joins[i] == "UNION" or not kept.has(key):
					kept[key] = row
			if joins[i] == "UNION":
				for row: Array in next:
					kept[Sorting.row_key(row, outputs)] = row
			else:
				var other := {}
				for row: Array in next:
					other[Sorting.row_key(row, outputs)] = true
				for key in kept.keys():
					if other.has(key) != (joins[i] == "INTERSECT"):
						kept.erase(key)
			out = _in_order(kept.values(), outputs)
		return out

	static func _in_order(rows: Array, outputs: Array) -> Array:
		var by_all := outputs.map(func(output):
			var term := Order.new()
			term.coll = output.coll
			return term)
		return Sorting.indexes(rows, by_all).map(func(i): return rows[i])

	## Údaje pro druh kouzla: víc řádků ve zdroji, spojení dvou zdrojů, rekurze.
	func describe(info: Dictionary) -> void:
		if recursive != null:
			info.recursive = true
			return
		for core: Core in cores:
			info.joined = info.joined or core.joined
			for source: Source in core.sources:
				info.many = info.many or source.count > 1
				if source.query != null:
					source.query.plan.describe(info)
				elif source.turn != null:
					info.recursive = true


## WITH RECURSIVE: řádky čekají ve frontě a každý se jednou použije jako tabulka v rekurzivní části.
class Recursive extends RefCounted:
	var first: Array = []          ## části před rekurzí
	var first_ops: Array = []
	var steps: Array = []          ## části, které čtou samy sebe
	var distinct := false
	var columns: Array = []
	var order: Array = []
	var limit: Expr.Expr
	var offset: Expr.Expr
	var turn := Turn.new()

	func execute(rt: Runtime) -> Array:
		var count := Select._count(rt, limit, -1)
		var skip := maxi(Select._count(rt, offset, 0), 0)
		var out: Array = []
		var queue: Array = []      ## [řádek, kolo]
		var seen := {}
		for row: Array in Select.combine(rt, first, first_ops, columns):
			_push(queue, seen, row, 1)
		var at := 0
		while at < queue.size() and out.size() != count and rt.tick():
			if not order.is_empty():
				_bring_first(rt, queue, at)
			var entry: Array = queue[at]
			at += 1
			rt._stats.recursion_depth = maxi(rt._stats.recursion_depth, entry[1])
			turn.row = entry[0]
			if skip > 0:
				skip -= 1
			else:
				out.append(entry[0])
				if out.size() == count:
					break
			for step: Core in steps:
				for row: Array in step.run(rt, [], -1):
					_push(queue, seen, row, entry[1] + 1)
		return out if not rt._failed else []

	func _push(queue: Array, seen: Dictionary, row: Array, turn: int) -> void:
		if distinct:
			var key := Sorting.row_key(row, columns)
			if seen.has(key):
				return
			seen[key] = true
		queue.append([row, turn])

	## S ORDER BY jde z fronty vždy první řádek podle řazení.
	func _bring_first(rt: Runtime, queue: Array, from: int) -> void:
		var best := from
		for i in range(from + 1, queue.size()):
			for term: Order in order:
				var result := term.compare(queue[i][0][term.index], queue[best][0][term.index])
				if result < 0:
					best = i
				if result != 0:
					break
		Errors.charge(rt, (queue.size() - from) * 8)
		var entry: Array = queue[best]
		queue.remove_at(best)
		queue.insert(from, entry)
