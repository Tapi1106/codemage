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
	var left := false              ## LEFT a FULL JOIN: řádek vlevo bez protějšku zůstane
	var right := false             ## RIGHT a FULL JOIN: totéž pro řádek téhle tabulky
	var paired := {}               ## RIGHT a FULL JOIN: pořadí řádků, které už protějšek našly
	var on: Array = []             ## podmínky spojení, na kterých záleží, jestli má řádek protějšek
	var is_single := false         ## tabulka hry, která má vždy jeden řádek (me, world)
	var count := 0                 ## kolik řádků měla naposled

	func rows(rt: Runtime) -> Array:
		var out := open(rt, -1)
		while more(rt):
			pass
		return out

	## Řádky, nebo u rekurzivního WITH jejich začátek; další přidá more().
	func open(rt: Runtime, limit: int) -> Array:
		var out: Array
		if table != null:
			out = table.list(rt)
		elif query != null:
			out = query.open(rt, limit)
		else:
			out = [turn.row]
		count = maxi(count, out.size())
		return out

	func more(rt: Runtime) -> bool:
		if query == null or not query.more(rt):
			return false
		count += 1
		return true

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
	var _wanted := -1              ## kolik řádků stačí z jediného zdroje
	var _out: Array = []
	var _keys: Array = []
	var _seen := {}
	var _done := false
	var _groups := {}
	var _contexts: Array = []

	## order platí jen pro samostatný SELECT. limit >= 0 dovolí skončit dřív.
	func run(rt: Runtime, order: Array, limit: int) -> Array:
		if not rt.tick():
			return []
		_order = order
		_limit = limit if order.is_empty() else -1
		var plain: bool = sources.size() == 1 and not distinct and not grouped and windows.is_empty() and before.is_empty() and filters[0].is_empty()
		_wanted = _limit if plain else -1
		_out = []
		_keys = []
		_seen = {}
		_done = limit == 0
		_groups = {}
		_contexts = []
		joined = false
		for source: Source in sources:
			source.count = 0
			source.paired = {}
		if not value_rows.is_empty():
			for row: Array in value_rows:
				outputs = row
				_emit(rt)
		elif not _done:
			_scan(rt)
		if order.is_empty() or rt._failed:
			return _out
		return Sorting.indexes(rt, _keys, order).map(func(i): return _out[i])

	func _scan(rt: Runtime) -> void:
		scope.rows = []
		scope.rows.resize(sources.size())
		var open := true
		for filter: Expr.Expr in before:
			open = open and filter.truth(rt)
		if open:
			_join(rt, 0)
			for level in sources.size():
				if sources[level].right:
					_join_unpaired(rt, level)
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
		var rows := source.open(rt, _wanted) if level == 0 else source.rows(rt)
		var at := 0
		while at < rows.size() or (level == 0 and not _done and source.more(rt)):
			if _done or not rt.tick():
				return
			scope.rows[level] = rows[at]
			at += 1
			var fits := true
			for condition: Expr.Expr in source.on:
				if not condition.truth(rt):
					fits = false
					break
			if not fits:
				continue
			matched = true
			if source.right:
				source.paired[at - 1] = true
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

	## RIGHT a FULL JOIN: řádky, které vlevo protějšek nenašly, přijdou na konec s NULL ve sloupcích vlevo.
	func _join_unpaired(rt: Runtime, level: int) -> void:
		var source: Source = sources[level]
		var rows := source.rows(rt)
		for at in rows.size():
			if _done or not rt.tick():
				return
			if source.paired.has(at):
				continue
			for i in level:
				scope.rows[i] = sources[i].empty_row()
			scope.rows[level] = rows[at]
			if filters[level].all(func(condition): return condition.truth(rt)):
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
			if not Errors.charge(rt, _order.size() * 2):
				return
			_keys.append(_order.map(func(term): return row[term.index] if term.index >= 0 else term.expr.eval(rt)))
		_out.append(row)
		if _limit >= 0 and _out.size() >= _limit:
			_done = true

	# ------------------------------------------------------------ skupiny

	func _accumulate(rt: Runtime) -> void:
		Errors.charge(rt, aggregates.size() * 8)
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
		for at: int in Sorting.indexes(rt, found.map(func(item): return item.key), order):
			if _done or not rt.tick():
				return
			var item: Group = found[at]
			var results: Array = []
			for i in aggregates.size():
				var waiting: Array = item.waiting[i]
				for next: int in Sorting.indexes(rt, waiting.map(func(entry): return entry[0]), aggregates[i].order):
					item.states[i].step(rt, waiting[next][1])
				results.append(item.states[i].result(rt))
			if bare_from >= 0:
				results.append_array(item.key)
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
	var real_columns: Array = []   ## sloupce typu REAL, které se v dotazu za FROM ukládají desetinně
	var order: Array = []
	var limit: Expr.Expr
	var offset: Expr.Expr
	var recursive: Recursive       ## tělo WITH RECURSIVE místo obyčejných částí
	var lowest := 0                ## nejvzdálenější okolní dotaz, ze kterého čte sloupce

	func execute(rt: Runtime, want := -1) -> Array:
		if not rt.tick():
			return []
		if recursive != null:
			var found := recursive.start(rt)
			while (want < 0 or found.size() < want) and recursive.more(rt):
				pass
			return found if not rt._failed else []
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
			for index: int in real_columns:
				for row: Array in out:
					if row[index] is int:
						row[index] = float(row[index])
			if not order.is_empty() and Errors.charge(rt, out.size() * order.size() * 2):
				var keys := out.map(func(row): return order.map(func(term): return row[term.index]))
				out = Sorting.indexes(rt, keys, order).map(func(i): return out[i])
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
		var kept: Variant = null   ## různé řádky podle klíče; dokud následuje další UNION, nemusí se řadit
		for i in range(1, parts.size()):
			var next: Array = parts[i].run(rt, [], -1)
			var before: int = out.size() if kept == null else (kept.size() if joins[i] != "UNION" else 0)
			if not Errors.charge(rt, (next.size() + before) * (1 + outputs.size() * 3)):
				return []
			if joins[i] == "UNION ALL":
				if kept != null:
					out = _in_order(rt, kept.values(), outputs)
					kept = null
				out.append_array(next)
				continue
			if kept == null:
				kept = _different(out, outputs)
			if joins[i] == "UNION":
				kept.merge(_different(next, outputs), true)
			else:
				var other := {}
				for row: Array in next:
					other[Sorting.row_key(row, outputs)] = true
				for key in kept.keys():
					if other.has(key) != (joins[i] == "INTERSECT"):
						kept.erase(key)
		return out if kept == null else _in_order(rt, kept.values(), outputs)

	## První z řádků, které se podle porovnávání textů neliší. U UNION má pak přednost řádek pozdějšího dotazu.
	static func _different(rows: Array, outputs: Array) -> Dictionary:
		var out := {}
		for row: Array in rows:
			var key := Sorting.row_key(row, outputs)
			if not out.has(key):
				out[key] = row
		return out

	static func _in_order(rt: Runtime, rows: Array, outputs: Array) -> Array:
		var by_all := outputs.map(func(output):
			var term := Order.new()
			term.coll = output.coll
			return term)
		return Sorting.indexes(rt, rows, by_all).map(func(i): return rows[i])

	## Údaje pro druh kouzla: víc řádků ve zdroji, spojení dvou zdrojů, rekurze.
	func describe(rt: Runtime, info: Dictionary) -> void:
		if recursive != null:
			info.recursive = true
			return
		Errors.charge(rt, cores.size() * 16)
		for core: Core in cores:
			info.joined = info.joined or core.joined
			for source: Source in core.sources:
				info.many = info.many or source.count > 1
				if source.query != null:
					source.query.plan.describe(rt, info)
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

	var _count := -1
	var _skip := 0
	var _out: Array = []
	var _queue: Array = []         ## [řádek, kolo, klíče pro řazení]
	var _at := 0
	var _seen := {}
	var _last: Variant = null      ## vydaný řádek, za který se rekurzivní část ještě nespustila
	var _widest := 0               ## nejdelší text, podle kterého se fronta řadí
	var _terms: Array = []         ## pravidla řazení pro hodnoty upravené podle NOCASE a RTRIM

	## Spočítá začátek a vrátí pole, do kterého more() přidává řádky.
	func start(rt: Runtime) -> Array:
		_count = Select._count(rt, limit, -1)
		_skip = maxi(Select._count(rt, offset, 0), 0)
		_out = []
		_queue = []
		_at = 0
		_seen = {}
		_last = null
		_widest = 0
		_terms = order.map(func(term): return term.without_collation())
		for row: Array in Select.combine(rt, first, first_ops, columns):
			_push(rt, row, 1)
		return _out

	## Další řádek, až když je potřeba: nekonečnou rekurzi tak může ukončit i LIMIT v okolním dotazu. false = konec.
	func more(rt: Runtime) -> bool:
		while rt.tick():
			if _last != null:
				turn.row = _last[0]
				for step: Core in steps:
					for row: Array in step.run(rt, [], -1):
						_push(rt, row, _last[1] + 1)
				_last = null
			if _at >= _queue.size() or _out.size() == _count or rt._failed:
				return false
			if not order.is_empty():
				_bring_first(rt)
			_last = _queue[_at]
			_at += 1
			rt._stats.recursion_depth = maxi(rt._stats.recursion_depth, _last[1])
			if _skip <= 0:
				_out.append(_last[0])
				return true
			_skip -= 1
		return false

	func _push(rt: Runtime, row: Array, round_number: int) -> void:
		if not Errors.charge(rt, order.size() * 2):
			return
		if distinct:
			var key := Sorting.row_key(row, columns)
			if _seen.has(key):
				return
			_seen[key] = true
		var keys: Array = []
		for term: Order in order:
			keys.append(Values.key(row[term.index], term.coll))
			if keys.back() is String:
				_widest = maxi(_widest, keys.back().length())
		_queue.append([row, round_number, keys])

	## S ORDER BY jde z fronty vždy první řádek podle řazení.
	func _bring_first(rt: Runtime) -> void:
		if not Errors.charge(rt, (_queue.size() - _at) * Sorting.compare_cost(order.size(), _widest)):
			return
		var best := _at
		for i in range(_at + 1, _queue.size()):
			for at in _terms.size():
				var result: int = _terms[at].compare(_queue[i][2][at], _queue[best][2][at])
				if result < 0:
					best = i
				if result != 0:
					break
		var entry: Array = _queue[best]
		_queue.remove_at(best)
		_queue.insert(_at, entry)
