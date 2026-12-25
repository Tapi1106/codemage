extends "res://scripts/systems/lang/sql_names.gd"
## Připraví výrazy k výpočtu: určí typy, porovnávání textu, agregace a okna.

const Functions = preload("res://scripts/systems/lang/sql_functions.gd")
const Plans = preload("res://scripts/systems/lang/sql_select.gd")
const Sorting = preload("res://scripts/systems/lang/sql_order.gd")
const Windows = preload("res://scripts/systems/lang/sql_window.gd")

const WINDOW_HINT := ["Spočítej ji ve vnořeném dotazu za FROM nebo ve WITH a podmínku napiš do dotazu nad ním.",
	"Compute it in a subquery after FROM or in WITH and write the condition in the query above it."]


## Vnořený dotaz připraví sql_binder.gd.
func select(_node: Dictionary, _parent: Names = null, _with: Array = []) -> Plans.Select:
	return null


# ---------------------------------------------------------------- výrazy

func expr(node: Dictionary, names: Names) -> Expr.Expr:
	if not _count_node():
		return _literal(null)
	match node.k:
		"lit":
			return _literal(node.v)
		"col":
			return _column(node, names)
		"un":
			return _unary(node, names)
		"bin":
			return _binary(node, names)
		"logic":
			var out := Expr.Logic.new()
			out.is_and = node["and"]
			out.a = expr(node.a, names)
			out.b = expr(node.b, names)
			return _signed(out, "and" if out.is_and else "or", [out.a, out.b])
		"collate":
			var inner := expr(node.a, names)
			var out := Expr.Wrap.new()
			out.inner = inner
			out.affinity = inner.affinity
			out.coll = node.name
			out.coll_explicit = true
			return _signed(out, "collate " + node.name, [inner])
		"isnull":
			var out := Expr.IsNull.new()
			out.a = expr(node.a, names)
			out.negated = node.neg
			return _signed(out, "isnull%s" % node.neg, [out.a])
		"istruth":
			var out := Expr.IsTruth.new()
			out.a = expr(node.a, names)
			out.wanted = node.wanted
			out.negated = node.neg
			return _signed(out, "istruth%d%s" % [node.wanted, node.neg], [out.a])
		"between":
			var out := Expr.Between.new()
			out.a = expr(node.a, names)
			out.low = expr(node.low, names)
			out.high = expr(node.high, names)
			out.low_rule = Expr.Rule.new(out.a, out.low)
			out.high_rule = Expr.Rule.new(out.a, out.high)
			out.negated = node.neg
			return _signed(out, "between%s" % node.neg, [out.a, out.low, out.high])
		"in":
			return _in(node, names)
		"like":
			var out := Expr.Like.new()
			out.a = expr(node.a, names)
			out.pattern = expr(node.b, names)
			out.escape = expr(node.esc, names) if node.esc != null else null
			out.matcher.is_glob = node.glob
			out.negated = node.neg
			return _signed(out, "like%s%s" % [node.glob, node.neg], [out.a, out.pattern] + ([out.escape] if out.escape != null else []))
		"case":
			return _case(node, names)
		"cast":
			var out := Expr.Cast.new()
			out.a = expr(node.a, names)
			out.affinity = Values.affinity_of(node.type)
			out.coll = out.a.coll
			out.coll_explicit = out.a.coll_explicit
			return _signed(out, "cast%d" % out.affinity, [out.a])
		"sub":
			return _scalar(node, names)
		"exists":
			var out := Expr.Exists.new()
			_attach(out, node.select, names)
			return out
		"fn":
			return _function(node, names)
		"rowcompare":
			return _row_compare(node, names)
		"rowin":
			return _row_in(node, names)
		"raise":
			var out := Expr.Raise.new()
			out.ignore = node.ignore
			out.message = node.message
			return _signed(out, "raise", [])
	return _literal(null)


## Doplní podpis a výslovné COLLATE zděděné z částí výrazu.
func _signed(out: Expr.Expr, kind: String, parts: Array) -> Expr.Expr:
	out.sig = "%s(%s)" % [kind, ",".join(parts.map(func(part): return part.sig))]
	if not out.coll_explicit:
		_inherit_collation(out, parts)
	return out


static func _inherit_collation(out: Expr.Expr, parts: Array) -> void:
	for part: Expr.Expr in parts:
		if part.coll_explicit:
			out.coll = part.coll
			out.coll_explicit = true
			return


func _unary(node: Dictionary, names: Names) -> Expr.Expr:
	var inner := expr(node.a, names)
	if node.op == "+":
		var wrap := Expr.Wrap.new()
		wrap.inner = inner
		wrap.coll = inner.coll
		return _signed(wrap, "+", [inner])
	var out := Expr.Unary.new()
	out.op = node.op
	out.a = inner
	return _signed(out, "un" + node.op, [inner])


func _binary(node: Dictionary, names: Names) -> Expr.Expr:
	var a := expr(node.a, names)
	var b := expr(node.b, names)
	var out: Expr.Expr
	match node.op:
		"+", "-", "*", "/", "%":
			out = Expr.Arithmetic.new()
			out.op = node.op
		"&", "|", "<<", ">>":
			out = Expr.Bits.new()
			out.op = node.op
		"||":
			out = Expr.Concat.new()
		_:
			out = Expr.Compare.new()
			out.op = node.op
			out.rule = Expr.Rule.new(a, b)
	out.a = a
	out.b = b
	return _signed(out, node.op, [a, b])


func _in(node: Dictionary, names: Names) -> Expr.Expr:
	var a := expr(node.a, names)
	if node.has("select"):
		var out := Expr.InQuery.new()
		out.a = a
		out.negated = node.neg
		_attach(out, node.select, names)
		if rt._failed or not _one_column(out.plan, node.select):
			return out
		out.rule = Expr.Rule.new(a, _shapes(out.plan)[0])
		return out
	var out := Expr.InList.new()
	out.a = a
	out.negated = node.neg
	for item in node.list:
		var before := _resolved + _unique
		var value := expr(item, names)
		var rule := Expr.Rule.new(a, value, true)
		# Text porovnává IN podle levé strany. Jen jediná pevná hodnota je pro SQLite totéž co rovnost.
		if node.list.size() > 1 or _resolved + _unique > before:
			rule.coll = a.coll
		out.items.append(value)
		out.rules.append(rule)
	return _signed(out, "in%s" % node.neg, [a] + out.items)


func _case(node: Dictionary, names: Names) -> Expr.Expr:
	var out := Expr.Case.new()
	var parts: Array = []
	if node.base != null:
		out.base = expr(node.base, names)
		parts.append(out.base)
	for pair in node.whens:
		out.conditions.append(expr(pair[0], names))
		out.results.append(expr(pair[1], names))
		if out.base != null:
			out.rules.append(Expr.Rule.new(out.base, out.conditions.back()))
		parts.append_array([out.conditions.back(), out.results.back()])
	if node["else"] != null:
		out.otherwise = expr(node["else"], names)
		parts.append(out.otherwise)
	return _signed(out, "case%s%s" % [node.base != null, node["else"] != null], parts)


func _attach(out: Expr.Query, node: Dictionary, names: Names) -> void:
	var outer := _lowest
	var windows_open := names.windows_open
	names.windows_open = false
	out.plan = select(node, names, names.with)
	names.windows_open = windows_open
	out.run = db.run
	out.correlated = out.plan.lowest <= names.level
	_unique += 1
	out.sig = "query%d" % _unique
	_lowest = mini(outer, out.plan.lowest)


func _scalar(node: Dictionary, names: Names) -> Expr.Expr:
	var out := Expr.Scalar.new()
	_attach(out, node.select, names)
	if not rt._failed and _one_column(out.plan, node.select):
		out.affinity = _shapes(out.plan)[0].affinity
	return out


func _one_column(plan: Plans.Select, place: Dictionary) -> bool:
	if plan.columns.size() == 1:
		return true
	Errors.at(rt, place, "sub-select returns %d columns" % plan.columns.size(), "Vnořený dotaz tu smí vrátit jen jeden sloupec.",
		"The subquery can return only one column here.", "Nech za SELECT jediný sloupec.", "Keep a single column after SELECT.")
	return false


# ---------------------------------------------------------------- dvojice hodnot

## Dvojice (a, b) nebo dotaz, který vrací řádek se stejným počtem hodnot. width -1 = počet se neověřuje.
func _row(node: Dictionary, width: int, names: Names) -> Expr.Row:
	var out := Expr.Row.new()
	if node.k == "row":
		out.items = node.items.map(func(item): return expr(item, names))
		return out
	out.query = Expr.Query.new()
	_attach(out.query, node.select, names)
	if rt._failed:
		return out
	if out.query.plan.columns.size() != width:
		Errors.at(rt, node, "%d columns assigned %d values" % [width, out.query.plan.columns.size()], "Vnořený dotaz tu musí vrátit sloupců: %d, vrací jich %d." % [width, out.query.plan.columns.size()],
			"The subquery must return %d columns here, it returns %d." % [width, out.query.plan.columns.size()])
		return out
	out.items = _shapes(out.query.plan)
	return out


## Sloupce dotazu jako výrazy bez hodnoty: určují jen typ a porovnávání textu, u spojených dotazů podle posledního.
static func _shapes(plan: Plans.Select) -> Array:
	return (plan.columns if plan.cores.is_empty() else plan.cores.back().columns).map(func(column):
		var out := Expr.Expr.new()
		out.affinity = column.affinity
		out.coll = column.coll
		return out)


## Výrazy pro SET (a, b) = …
func row_values(node: Dictionary, width: int, names: Names) -> Array:
	if node.k != "row" and width == 1:
		return [expr(node, names)]
	var row := _row(node, width, names)
	if row.query == null or rt._failed:
		return row.items
	return range(width).map(func(i):
		var out := Expr.RowItem.new()
		out.row = row
		out.index = i
		return out)


func _row_rules(a: Expr.Row, b: Expr.Row) -> Array:
	return range(a.items.size()).map(func(i): return Expr.Rule.new(a.items[i], b.items[i])) if not rt._failed else []


func _row_compare(node: Dictionary, names: Names) -> Expr.Expr:
	var out := Expr.RowCompare.new()
	var width: int = node.a.items.size() if node.a.k == "row" else node.b.items.size()
	out.op = node.op
	out.a = _row(node.a, width, names)
	out.b = _row(node.b, width, names)
	out.rules = _row_rules(out.a, out.b)
	return _signed_row(out, "row" + node.op)


func _row_in(node: Dictionary, names: Names) -> Expr.Expr:
	var out := Expr.RowIn.new()
	var width: int = node.a.items.size()
	out.negated = node.neg
	out.a = _row(node.a, width, names)
	if node.has("select"):
		out.query = _row(node, width, names).query
		if not rt._failed:
			var shape := Expr.Row.new()
			shape.items = _shapes(out.query.plan)
			out.rules = _row_rules(out.a, shape)
	else:
		for item in node.list:
			out.items.append(_row(item, width, names))
		out.rules = _row_rules(out.a, out.items.back())  # typy určuje poslední řádek
	return _signed_row(out, "rowin")


func _signed_row(out: Expr.Expr, kind: String) -> Expr.Expr:
	_unique += 1
	out.sig = "%s%d" % [kind, _unique]
	return out


# ---------------------------------------------------------------- funkce

func _function(node: Dictionary, names: Names) -> Expr.Expr:
	if node.over != null:
		return _window(node, names)
	if node.aggregate:
		return _aggregate(node, names)
	var args: Array = node.args.map(func(arg): return expr(arg, names))
	if Functions.STATE.has(node.name):
		var state := Expr.State.new()
		state.run = db.run
		state.property = Functions.STATE[node.name]
		return _signed(state, node.name, [])
	if node.name in ["COALESCE", "IFNULL"]:
		var out := Expr.Coalesce.new()
		out.args = args
		return _signed(out, "coalesce", args)
	if node.name in ["IIF", "IF"]:
		var out := Expr.Case.new()
		for i in range(0, args.size() - 1, 2):
			out.conditions.append(args[i])
			out.results.append(args[i + 1])
		out.otherwise = args.back() if args.size() % 2 == 1 else null
		return _signed(out, "iif", args)
	var out := Expr.Call.new()
	out.function = Functions.find(node.name)
	out.args = args
	if node.name in ["MIN", "MAX", "NULLIF"]:
		out.compared = _collation_of(args)
	var text: String = node.name
	if text == "RANDOM_BETWEEN":
		_unique += 1
		text += str(_unique)
	return _signed(out, text, args)


static func _collation_of(args: Array) -> String:
	for arg: Expr.Expr in args:
		if not arg.coll.is_empty():
			return arg.coll
	return ""


func _aggregate(node: Dictionary, names: Names) -> Expr.Expr:
	var target: Variant = names.aggregates
	if target == null:
		_misused_aggregate(node, names)
		return _literal(null)
	var outer_window := names.windows_open
	names.aggregates = null
	names.in_aggregate = true
	names.windows_open = false
	var hits := _hits(names)
	var spec := Plans.AggregateSpec.new()
	spec.kind = node.name
	spec.args = node.args.map(func(arg): return expr(arg, names))
	spec.distinct = node.distinct
	spec.filter = expr(node.filter, names) if node.filter != null else null
	spec.coll = _collation_of(spec.args.slice(0, 1))
	spec.order = node.order.map(func(term): return _order_term(term, expr(term.e, names)))
	names.aggregates = target
	names.in_aggregate = false
	names.windows_open = outer_window
	var hits_after := _hits(names)
	if hits_after[0] == hits[0] and hits_after != hits:
		Errors.at(rt, node, "misuse of aggregate", "%s tu počítá jen se sloupci okolního dotazu, to nefunguje." % node.name,
			"%s only uses columns of the outer query here, which is not supported." % node.name, "Spočítej ji v okolním dotazu.", "Compute it in the outer query.")
	var parts := spec.args + spec.order.map(func(term): return term.expr)
	var out := Expr.Aggregate.new()
	out.scope = names.values
	_signed(out, "%s%s%s%s" % [spec.kind, spec.distinct, spec.filter.sig if spec.filter != null else "", spec.order.map(func(term): return term.desc)], parts)
	_inherit_collation(out, spec.args)
	if not target.has(out.sig):
		target[out.sig] = [target.size(), spec]
	out.index = target[out.sig][0]
	return out


## Kolik sloupců už výrazy přečetly z tohoto dotazu a z okolních. NEW a OLD se nepočítají, ty jsou pro celý příkaz stejné.
static func _hits(names: Names) -> Array:
	var out: Array = []
	var here := names
	while here != null:
		out.append(here.hits if not here.constant else 0)
		here = here.parent
	return out


func _misused_aggregate(node: Dictionary, names: Names) -> void:
	var place: Dictionary = names.alias_use if names.alias_use != null else node
	if names.in_aggregate:
		Errors.at(rt, place, "misuse of aggregate", "Agregace nemůže mít uvnitř jinou agregaci.", "An aggregate cannot contain another aggregate.",
			"Vnitřní spočítej ve vnořeném dotazu za FROM.", "Compute the inner one in a subquery after FROM.")
	elif names.ungrouped:
		Errors.at(rt, place, "misuse of aggregate", "Řadíš podle agregace %s, ale dotaz nemá skupiny." % node.name, "You sort by the aggregate %s but the query has no groups." % node.name,
			"Dopiš GROUP BY, nebo řaď podle sloupce.", "Add GROUP BY, or sort by a column.")
	else:
		Errors.at(rt, place, "misuse of aggregate", "Agregace %s tu být nemůže." % node.name, "The aggregate %s cannot be used here." % node.name,
			"Podmínku na skupiny piš do HAVING za GROUP BY.", "Put conditions on groups in HAVING after GROUP BY.")


## Okno smí být jen za SELECT a v ORDER BY, a to ani schované za přezdívkou.
func _misused_window(node: Dictionary, names: Names) -> void:
	if names.alias_use != null:
		var alias: String = names.alias_use.name
		Errors.at(rt, names.alias_use, "misuse of aliased window function %s" % alias, "%s je okenní funkce, ta se počítá až po vybrání řádků a tady použít nejde." % alias,
			"%s is a window function, it is computed after the rows are picked and cannot be used here." % alias, WINDOW_HINT[0], WINDOW_HINT[1])
	else:
		Errors.at(rt, node, "misuse of window function %s()" % node.name, "Okenní funkce %s tu být nemůže." % node.name, "The window function %s cannot be used here." % node.name,
			WINDOW_HINT[0], WINDOW_HINT[1])


func _window(node: Dictionary, names: Names) -> Expr.Expr:
	var over: Dictionary = node.over
	if not names.windows_open:
		_misused_window(node, names)
		return _literal(null)
	if over.has("window"):
		var key := Values.lower_ascii(over.window)
		if not names.named_windows.has(key):
			Errors.at(rt, over, "no such window", "Okno %s není nikde popsané." % over.window, "The window %s is not defined." % over.window,
				"Dopiš na konec dotazu WINDOW %s AS (…)." % over.window, "Add WINDOW %s AS (…) at the end of the query." % over.window)
			return _literal(null)
		over = names.named_windows[key]
	names.windows_open = false
	var spec := Windows.WindowSpec.new()
	spec.kind = node.name
	spec.args = node.args.map(func(arg): return expr(arg, names))
	spec.filter = expr(node.filter, names) if node.filter != null else null
	spec.coll = _collation_of(spec.args.slice(0, 1))
	spec.partition = over.partition.map(func(item): return _order_term({"desc": false, "nulls": ""}, expr(item, names)))
	spec.order = over.order.map(func(term): return _order_term(term, expr(term.e, names)))
	if over.frame != null:
		spec.rows_mode = over.frame.rows
		spec.from = over.frame.from[0]
		spec.to = over.frame.to[0]
		var empty := Names.new()
		spec.from_count = expr(over.frame.from[1], empty) if over.frame.from[1] != null else null
		spec.to_count = expr(over.frame.to[1], empty) if over.frame.to[1] != null else null
	var out := Expr.WindowValue.new()
	out.scope = names.values
	out.index = names.windows.size()
	_unique += 1
	out.sig = "window%d" % _unique
	_inherit_collation(out, spec.args)
	names.windows.append(spec)
	names.windows_open = true
	return out


func _order_term(term: Dictionary, value: Expr.Expr, index := -1) -> Sorting.Order:
	var out := Sorting.Order.new()
	out.expr = value
	out.index = index
	out.coll = value.coll if value != null else ""
	out.desc = term.desc
	out.nulls_first = term.nulls == "FIRST" if not term.nulls.is_empty() else not term.desc
	return out
