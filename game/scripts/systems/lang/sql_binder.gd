extends RefCounted
## Připraví strom příkazu k provedení: vyhledá tabulky a sloupce, určí typy a porovnávání a rozvrhne podmínky.
## Dělá se to až těsně před příkazem, protože tabulky dodává hra a mění je předchozí příkazy.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Functions = preload("res://scripts/systems/lang/sql_functions.gd")
const Database = preload("res://scripts/systems/lang/sql_database.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")
const Plans = preload("res://scripts/systems/lang/sql_select.gd")
const Sorting = preload("res://scripts/systems/lang/sql_order.gd")
const Windows = preload("res://scripts/systems/lang/sql_window.gd")

const ROWID := ["rowid", "_rowid_", "oid"]
const FAR := 1000000
const MAX_FRAMES := 300            ## součet hloubek vnořených pohledů a WITH; víc by přeteklo zásobník GDScriptu


## Zdroj, jehož sloupce jsou v dotazu vidět.
class Visible extends RefCounted:
	var key: String                ## přezdívka nebo jméno tabulky
	var name: String
	var table_key := ""            ## tabulka pod přezdívkou
	var columns: Array = []        ## Table.Column nebo Sorting.Output
	var has_rowid := false
	var rowid_column := -1
	var hidden := {}               ## sloupce spojené přes USING: samotné jméno patří levé tabulce
	var qualified_only := false    ## NEW, OLD a excluded jdou jen s tečkou

	func find(column: String) -> int:
		for i in columns.size():
			if columns[i].key == column:
				return i
		return -1


## Jména jednoho dotazu a cesta k okolním dotazům.
class Names extends RefCounted:
	var sources: Array[Visible] = []
	var values: Expr.Scope = Expr.Scope.new()
	var parent: Names
	var level := 0
	var constant := false          ## NEW a OLD se během příkazu nemění
	var aliases := {}              ## přezdívky sloupců za SELECT -> strom
	var aggregates: Variant = null ## pole, kam se sbírají agregace; null = tady nesmí být
	var windows: Array = []
	var named_windows := {}
	var touched := -1              ## nejvzdálenější zdroj, který poslední výraz použil
	var hits := 0
	var expanding: Array = []      ## přezdívky, které se právě rozepisují
	var with: Array = []           ## jména z WITH, která vidí i vnořené dotazy


var rt: Runtime
var db: Database
var game: RefCounted               ## sql_game.gd dodá tabulky hry až při prvním použití; null mimo hru
var _lowest := FAR
var _frames := 0
var _views: Array = []             ## pohledy a WITH, které se právě rozepisují
var _resolved := 0
var _unique := 0


func _init(runtime: Runtime, database: Database, provider: RefCounted) -> void:
	rt = runtime
	db = database
	game = provider


# ---------------------------------------------------------------- tabulky

## Tabulka podle jména, nebo null. Neznámé jméno ohlásí, jen když je place vyplněné.
func table(name: String, place: Dictionary) -> Table:
	var key := Values.lower_ascii(name)
	if not db.tables.has(key) and not db.views.has(key) and game != null:
		game.provide(key, place)
		if rt._failed:
			return null
	if db.tables.has(key):
		return db.tables[key]
	if not place.is_empty() and not db.views.has(key):
		_no_table(name, place)
	return null


func _no_table(name: String, place: Dictionary) -> void:
	var known: Array = db.tables.values().map(func(t): return t.name) + db.views.values().map(func(v): return v.table)
	if game != null:
		for extra in game.table_names():
			if not extra in known:
				known.append(extra)
	var near := Errors.nearest(name, known)
	var list := ", ".join(known)
	Errors.at(rt, place, "no such table", "Tabulka %s neexistuje." % name, "There is no table %s." % name,
		("Nemyslíš %s? " % near if not near.is_empty() else "") + ("Tabulky: %s." % list if not known.is_empty() else "Nejdřív ji vytvoř přes CREATE TABLE."),
		("Did you mean %s? " % near if not near.is_empty() else "") + ("Tables: %s." % list if not known.is_empty() else "Create it with CREATE TABLE first."))


## Jména pro příkaz nad jednou tabulkou (UPDATE, DELETE, CHECK, RETURNING).
func names_of(target: Table, alias := "", parent: Names = null) -> Names:
	var names := Names.new()
	names.parent = parent
	names.level = parent.level + 1 if parent != null else 0
	add_table(names, target, alias)
	return names


func add_table(names: Names, target: Table, alias := "") -> Visible:
	var visible := Visible.new()
	visible.name = alias if not alias.is_empty() else target.name
	visible.key = Values.lower_ascii(visible.name)
	visible.table_key = target.key
	visible.columns = target.columns
	visible.has_rowid = true
	visible.rowid_column = target.rowid_column
	names.sources.append(visible)
	names.values.rows.append([])
	return visible


# ---------------------------------------------------------------- výrazy

func expr(node: Dictionary, names: Names) -> Expr.Expr:
	if rt._failed:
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
			out.is_glob = node.glob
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
		"raise":
			var out := Expr.Raise.new()
			out.ignore = node.ignore
			out.message = node.message
			return _signed(out, "raise", [])
	return _literal(null)


func _literal(value: Variant) -> Expr.Literal:
	var out := Expr.Literal.new()
	out.value = value
	out.sig = var_to_str(value)
	return out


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
		var column := Expr.Expr.new()
		column.affinity = out.plan.columns[0].affinity
		column.coll = out.plan.columns[0].coll
		out.rule = Expr.Rule.new(a, column)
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
	out.plan = select(node, names, names.with)
	out.run = db.run
	out.correlated = out.plan.lowest <= names.level
	_unique += 1
	out.sig = "query%d" % _unique
	_lowest = mini(outer, out.plan.lowest)


func _scalar(node: Dictionary, names: Names) -> Expr.Expr:
	var out := Expr.Scalar.new()
	_attach(out, node.select, names)
	if not rt._failed and _one_column(out.plan, node.select):
		out.affinity = out.plan.columns[0].affinity
		out.coll = out.plan.columns[0].coll
	return out


func _one_column(plan: Plans.Select, place: Dictionary) -> bool:
	if plan.columns.size() == 1:
		return true
	Errors.at(rt, place, "sub-select returns %d columns" % plan.columns.size(), "Vnořený dotaz tu smí vrátit jen jeden sloupec.",
		"The subquery can return only one column here.", "Nech za SELECT jediný sloupec.", "Keep a single column after SELECT.")
	return false


# ---------------------------------------------------------------- sloupce

func _column(node: Dictionary, names: Names) -> Expr.Expr:
	var key := Values.lower_ascii(node.name)
	var wanted := Values.lower_ascii(node.table)
	var here := names
	while here != null:
		var found: Array = []
		for i in here.sources.size():
			var visible := here.sources[i]
			if (visible.key == wanted) if not wanted.is_empty() else not visible.qualified_only:
				var index := visible.find(key)
				if index >= 0 and (not wanted.is_empty() or not visible.hidden.has(key)):
					found.append([i, index])
		if found.is_empty() and key in ROWID:
			for i in here.sources.size():
				var visible := here.sources[i]
				if visible.has_rowid and ((visible.key == wanted) if not wanted.is_empty() else not visible.qualified_only):
					found.append([i, visible.columns.size()])
		if found.size() > 1:
			var tables := found.map(func(pair): return here.sources[pair[0]].name + "." + node.name)
			Errors.at(rt, node, "ambiguous column name", "Sloupec %s je ve víc tabulkách." % node.name, "The column %s is in several tables." % node.name,
				"Napiš, který chceš: %s." % " nebo ".join(tables), "Say which one you want: %s." % " or ".join(tables))
			return _literal(null)
		if found.size() == 1:
			return _read(here, found[0][0], found[0][1])
		if wanted.is_empty() and here.aliases.has(key) and not key in here.expanding:
			here.expanding.append(key)
			var out := expr(here.aliases[key], here)
			here.expanding.pop_back()
			return out
		here = here.parent
	_no_column(node, names, wanted)
	return _literal(null)


func _read(names: Names, source: int, index: int) -> Expr.Column:
	var visible := names.sources[source]
	var out := Expr.Column.new()
	out.scope = names.values
	out.source = source
	out.index = index
	if index < visible.columns.size():
		out.affinity = visible.columns[index].affinity
		out.coll = visible.columns[index].coll if not visible.columns[index].coll.is_empty() else "BINARY"
		# NEW, OLD a excluded se v SQLite porovnávají, jako by sloupec neměl typ.
		if visible.qualified_only and visible.key == "excluded":
			out.affinity = Values.AFF_NONE
			out.coll = "BINARY"
		elif visible.qualified_only and index != visible.rowid_column:
			out.affinity = Values.AFF_NONE
	else:
		out.affinity = Values.AFF_INTEGER
		out.coll = "BINARY"
	out.sig = "c%d.%d.%d" % [names.level, source, index]
	names.touched = maxi(names.touched, source)
	names.hits += 1
	_resolved += 1
	if not names.constant:
		_lowest = mini(_lowest, names.level)
	return out


func _no_column(node: Dictionary, names: Names, wanted: String) -> void:
	var known: Array = []
	var lines: Array = []
	var tables: Array = []
	var here := names
	while here != null:
		for visible in here.sources:
			tables.append(visible.name)
			if wanted.is_empty() == visible.qualified_only and visible.key != wanted:
				continue
			if wanted.is_empty() or visible.key == wanted:
				var columns := visible.columns.map(func(c): return c.name)
				known.append_array(columns)
				lines.append("%s: %s" % [visible.name, ", ".join(columns)])
		here = here.parent
	if not wanted.is_empty() and lines.is_empty():
		_no_source(node, tables)
		return
	var near := Errors.nearest(node.name, known)
	var hint := ["", ""]
	if node.quoted and near.is_empty():
		hint = ["Text patří do apostrofů: '%s'. " % node.name, "Text belongs in apostrophes: '%s'. " % node.name]
	elif not near.is_empty():
		hint = ["Nemyslíš %s? " % near, "Did you mean %s? " % near]
	elif known.is_empty():
		hint = ["Dopiš FROM a tabulku. Text patří do apostrofů.", "Add FROM and a table. Text belongs in apostrophes."]
	if not lines.is_empty():
		hint[0] += "Sloupce – %s." % "; ".join(lines)
		hint[1] += "Columns – %s." % "; ".join(lines)
	var shown: String = node.name if wanted.is_empty() else "%s.%s" % [node.table, node.name]
	var locked: Array = game.locked_column(Values.lower_ascii(node.name), names.sources) if game != null else []
	if not locked.is_empty():
		hint = locked
	Errors.at(rt, node, "no such column", "Sloupec %s tu není." % shown, "There is no column %s here." % shown, hint[0], hint[1])


## Před tečkou je jméno, které v dotazu nikdo nemá.
func _no_source(node: Dictionary, tables: Array) -> void:
	var near := Errors.nearest(node.table, tables)
	var list := ", ".join(tables)
	if Values.lower_ascii(node.table) in ["new", "old"]:
		Errors.at(rt, node, "no such column", "%s tu nejde použít." % node.table.to_upper(), "%s cannot be used here." % node.table.to_upper(),
			"NEW je v triggeru pro INSERT a UPDATE, OLD pro UPDATE a DELETE.", "NEW exists in INSERT and UPDATE triggers, OLD in UPDATE and DELETE triggers.")
		return
	Errors.at(rt, node, "no such column", "V dotazu není tabulka %s." % node.table, "The query has no table %s." % node.table,
		("Nemyslíš %s? " % near if not near.is_empty() else "") + ("Použít jde: %s. Má-li tabulka přezdívku, piš ji." % list if not tables.is_empty() else "Dopiš ji za FROM."),
		("Did you mean %s? " % near if not near.is_empty() else "") + ("Available: %s. If the table has an alias, use it." % list if not tables.is_empty() else "Add it after FROM."))


# ---------------------------------------------------------------- funkce

func _function(node: Dictionary, names: Names) -> Expr.Expr:
	if node.over != null:
		return _window(node, names)
	if node.aggregate:
		return _aggregate(node, names)
	var args: Array = node.args.map(func(arg): return expr(arg, names))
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
		out.coll = _collation_of(args)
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
		Errors.at(rt, node, "misuse of aggregate", "Agregace %s tu být nemůže." % node.name, "The aggregate %s cannot be used here." % node.name,
			"Podmínku na skupiny piš do HAVING za GROUP BY.", "Put conditions on groups in HAVING after GROUP BY.")
		return _literal(null)
	names.aggregates = null
	var hits := names.hits
	var resolved := _resolved
	var spec := Plans.AggregateSpec.new()
	spec.kind = node.name
	spec.args = node.args.map(func(arg): return expr(arg, names))
	spec.distinct = node.distinct
	spec.filter = expr(node.filter, names) if node.filter != null else null
	spec.coll = _collation_of(spec.args.slice(0, 1))
	spec.order = node.order.map(func(term): return _order_term(term, expr(term.e, names)))
	names.aggregates = target
	if _resolved > resolved and names.hits == hits:
		Errors.at(rt, node, "misuse of aggregate", "%s tu počítá jen se sloupci okolního dotazu, to nefunguje." % node.name,
			"%s only uses columns of the outer query here, which is not supported." % node.name, "Spočítej ji v okolním dotazu.", "Compute it in the outer query.")
	var parts := spec.args + spec.order.map(func(term): return term.expr)
	var out := Expr.Aggregate.new()
	out.scope = names.values
	_signed(out, "%s%s%s%s" % [spec.kind, spec.distinct, spec.filter.sig if spec.filter != null else "", spec.order.map(func(term): return term.desc)], parts)
	_inherit_collation(out, spec.args)
	for i in target.size():
		if target[i][0] == out.sig:
			out.index = i
			return out
	out.index = target.size()
	target.append([out.sig, spec])
	return out


func _window(node: Dictionary, names: Names) -> Expr.Expr:
	var over: Dictionary = node.over
	if over.has("window"):
		var key := Values.lower_ascii(over.window)
		if not names.named_windows.has(key):
			Errors.at(rt, over, "no such window", "Okno %s není nikde popsané." % over.window, "The window %s is not defined." % over.window,
				"Dopiš na konec dotazu WINDOW %s AS (…)." % over.window, "Add WINDOW %s AS (…) at the end of the query." % over.window)
			return _literal(null)
		over = names.named_windows[key]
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
	return out


func _order_term(term: Dictionary, value: Expr.Expr, index := -1) -> Sorting.Order:
	var out := Sorting.Order.new()
	out.expr = value
	out.index = index
	out.coll = value.coll if value != null else ""
	out.desc = term.desc
	out.nulls_first = term.nulls == "FIRST" if not term.nulls.is_empty() else not term.desc
	return out


# ---------------------------------------------------------------- dotazy

## with je zásobník slovníků jmen z WITH, od vnějších k vnitřním.
func select(node: Dictionary, parent: Names = null, with: Array = []) -> Plans.Select:
	var out := Plans.Select.new()
	_frames += node.depth
	if not rt.tick():
		return out
	if _frames > MAX_FRAMES:
		Errors.at(rt, node, "", "Dotaz je příliš složitý.", "The query is too complex.", "Rozděl ho, mezivýsledek ulož do tabulky.", "Split it and store the partial result in a table.")
		return out
	var outer := _lowest
	_lowest = FAR
	with = with + with_level(node.with)
	var bound: Array = []          ## [Core, Names]
	for arm in node.arms:
		bound.append(_core(arm, parent, with))
		if rt._failed:
			return out
		out.cores.append(bound.back()[0])
		out.ops.append(arm.op)
		if not _same_width(bound[0][0], bound.back()[0], arm):
			return out
	out.columns = _merge_columns(out.cores)
	if out.cores.size() > 1:
		out.order = _compound_order(node.order, bound, out.columns)
	else:
		out.order = _simple_order(node.order, bound[0][0], bound[0][1])
	out.limit = expr(node.limit, Names.new()) if node.limit != null else null
	out.offset = expr(node.offset, Names.new()) if node.offset != null else null
	for pair in bound:
		_finish_core(pair[0], pair[1])
	out.lowest = _lowest
	_lowest = mini(outer, _lowest)
	_frames -= node.depth
	return out


func _same_width(first: Plans.Core, next: Plans.Core, place: Dictionary) -> bool:
	if first.columns.size() == next.columns.size():
		return true
	Errors.at(rt, place, "SELECTs around %s have different widths" % place.op, "Dotazy kolem %s mají různý počet sloupců: %d a %d." % [place.op, first.columns.size(), next.columns.size()],
		"The queries around %s have different numbers of columns: %d and %d." % [place.op, first.columns.size(), next.columns.size()])
	return false


## Jména a porovnávání spojených dotazů určuje první z nich.
static func _merge_columns(cores: Array) -> Array:
	if cores.size() == 1:
		return cores[0].columns
	var out: Array = []
	for i in cores[0].columns.size():
		var column := Sorting.Output.new()
		column.name = cores[0].columns[i].name
		column.key = cores[0].columns[i].key
		column.affinity = cores[0].columns[i].affinity
		for core: Plans.Core in cores:
			if column.coll.is_empty():
				column.coll = core.columns[i].coll
			if core.columns[i].affinity != column.affinity:
				column.affinity = Values.AFF_BLOB
		out.append(column)
	return out


func _finish_core(core: Plans.Core, names: Names) -> void:
	core.windows = names.windows
	if names.aggregates == null:
		return
	core.aggregates = names.aggregates.map(func(pair): return pair[1])
	core.grouped = not core.group.is_empty() or not core.aggregates.is_empty()
	for i in core.aggregates.size():
		if core.aggregates[i].kind in ["MIN", "MAX"]:
			core.bare_from = i


func _core(node: Dictionary, parent: Names, with: Array) -> Array:
	var core := Plans.Core.new()
	var names := Names.new()
	names.parent = parent
	names.level = parent.level + 1 if parent != null else 0
	names.with = with
	core.scope = names.values
	if node.k == "values":
		for row in node.rows:
			core.value_rows.append(row.map(func(value): return expr(value, names)))
		for i in node.rows[0].size():
			core.columns.append(_output("column%d" % (i + 1), core.value_rows[0][i]))
		return [core, names]
	for item in node.from:
		_source(core, names, item, parent, with)
		if rt._failed:
			return [core, names]
	for column in node.columns:
		if column.has("e") and not column.alias.is_empty():
			var key := Values.lower_ascii(column.alias)
			if not names.aliases.has(key):
				names.aliases[key] = column.e
	core.filters.resize(core.sources.size())
	for i in core.filters.size():
		core.filters[i] = []
	for i in node.from.size():
		_join_condition(core, names, node.from[i], i)
	if node.where != null:
		_add_filters(core, names, node.where)
	names.named_windows = node.windows
	for item in node.group:
		core.group.append(_group_term(item, node, names))
	names.aggregates = []
	_outputs(core.outputs, core.columns, node.columns, names)
	if node.having != null:
		core.having = expr(node.having, names)
		if node.group.is_empty() and names.aggregates.is_empty():
			Errors.at(rt, node.having, "HAVING clause on a non-aggregate query", "HAVING vybírá skupiny, ale dotaz žádné nemá.",
				"HAVING picks groups but the query has none.", "Na řádky použij WHERE, nebo doplň GROUP BY.", "Use WHERE for rows, or add GROUP BY.")
	core.distinct = node.distinct
	return [core, names]


func _output(name: String, value: Expr.Expr) -> Sorting.Output:
	var out := Sorting.Output.new()
	out.name = name
	out.key = Values.lower_ascii(name)
	out.affinity = value.affinity
	out.coll = value.coll
	return out


## Sloupce za SELECT nebo RETURNING, hvězdičky rozepíše.
func _outputs(outputs: Array, columns: Array, nodes: Array, names: Names) -> void:
	for node in nodes:
		if rt._failed:
			return
		if not node.has("star"):
			var value := expr(node.e, names)
			outputs.append(value)
			var name: String = node.alias
			if name.is_empty():
				name = node.text
				if value is Expr.Column and node.e.k == "col":
					var visible := _visible_of(value, names)
					name = visible.columns[value.index].name if visible != null and value.index < visible.columns.size() else node.e.name
			columns.append(_output(name, value))
			continue
		var wanted := Values.lower_ascii(node.table)
		var any := false
		for i in names.sources.size():
			var visible := names.sources[i]
			if visible.qualified_only or (not wanted.is_empty() and visible.key != wanted):
				continue
			any = true
			for index in visible.columns.size():
				if wanted.is_empty() and visible.hidden.has(visible.columns[index].key):
					continue
				var value := _read(names, i, index)
				outputs.append(value)
				columns.append(_output(visible.columns[index].name, value))
		if not any:
			if wanted.is_empty():
				Errors.at(rt, node, "no tables specified", "Hvězdička potřebuje tabulku za FROM.", "The star needs a table after FROM.")
			else:
				_no_source({"table": node.table, "line": node.line, "col": node.col, "len": node.len}, names.sources.map(func(s): return s.name))


func _visible_of(column: Expr.Column, names: Names) -> Visible:
	var here := names
	while here != null:
		if here.values == column.scope:
			return here.sources[column.source]
		here = here.parent
	return null


# ---------------------------------------------------------------- FROM

func _source(core: Plans.Core, names: Names, node: Dictionary, parent: Names, with: Array) -> void:
	var source := Plans.Source.new()
	var visible := Visible.new()
	source.left = node.join == "LEFT"
	visible.name = node.alias if not node.alias.is_empty() else node.table
	visible.key = Values.lower_ascii(visible.name)
	var key := Values.lower_ascii(node.table)
	var level := _level_of(key, with) if node.select == null else -1
	if node.select != null:
		_query_source(source, visible, node.select, parent, with, [])
	elif level >= 0:
		_with_source(source, visible, with[level][key], with.slice(0, level + 1), node)
	else:
		var target := table(node.table, node)
		if target != null:
			source.table = target
			source.is_single = target.is_game and key in ["me", "world", "owl", "event", "tick", "player"]
			visible.table_key = target.key
			visible.columns = target.columns
			visible.has_rowid = true
		elif not rt._failed and db.views.has(key):
			var view: Dictionary = db.views[key]
			if key in _views:
				Errors.at(rt, node, "view %s is circularly defined" % view.table, "Pohled čte sám sebe.", "The view reads itself.")
				return
			_views.append(key)
			_query_source(source, visible, view.select, null, [], view.columns)
			_views.pop_back()
	if rt._failed:
		return
	source.width = visible.columns.size()
	core.sources.append(source)
	names.sources.append(visible)


## Nová úroveň jmen z WITH (nebo nic, když příkaz WITH nemá).
static func with_level(items: Array) -> Array:
	var level := {}
	for item in items:
		level[Values.lower_ascii(item.name)] = {"node": item, "recursive": null}
	return [level] if not level.is_empty() else []


static func _level_of(key: String, with: Array) -> int:
	for i in range(with.size() - 1, -1, -1):
		if with[i].has(key):
			return i
	return -1


func _query_source(source: Plans.Source, visible: Visible, node: Dictionary, parent: Names, with: Array, renamed: Array) -> void:
	var outer := _lowest
	_lowest = FAR
	var query := Expr.Query.new()
	query.plan = select(node, parent, with)
	query.run = db.run
	query.correlated = query.plan.lowest < FAR and parent != null and query.plan.lowest <= parent.level
	_lowest = mini(outer, query.plan.lowest)
	source.query = query
	if not rt._failed:
		visible.columns = _rename(query.plan.columns, renamed, node)


## Jména sloupců v závorce za WITH nebo CREATE VIEW.
func _rename(columns: Array, renamed: Array, place: Dictionary) -> Array:
	if renamed.is_empty():
		return columns
	if renamed.size() != columns.size():
		Errors.at(rt, renamed[0], "expected %d columns" % renamed.size(), "V závorce je %d jmen, ale dotaz vrací %d sloupců." % [renamed.size(), columns.size()],
			"There are %d names in the parentheses but the query returns %d columns." % [renamed.size(), columns.size()])
		return columns
	var out: Array = []
	for i in columns.size():
		var column := Sorting.Output.new()
		column.name = renamed[i].name
		column.key = Values.lower_ascii(column.name)
		column.affinity = columns[i].affinity
		column.coll = columns[i].coll
		out.append(column)
	return out


func _with_source(source: Plans.Source, visible: Visible, item: Dictionary, with: Array, place: Dictionary) -> void:
	if item.recursive != null:
		if not item.recursive is Plans.Recursive:
			Errors.at(rt, place, "circular reference: %s" % item.node.name, "%s čte samo sebe dřív, než má první řádky." % item.node.name,
				"%s reads itself before it has its first rows." % item.node.name, "Začni částí bez %s a rekurzi přidej za UNION ALL." % item.node.name,
				"Start with a part without %s and add the recursion after UNION ALL." % item.node.name)
			return
		source.turn = item.recursive.turn
		item.uses += 1
		visible.columns = item.columns
		return
	var node: Dictionary = item.node.select
	var first_step := _first_recursive_arm(node, Values.lower_ascii(item.node.name))
	if first_step < 0:
		item.recursive = true
		_query_source(source, visible, node, null, with, item.node.columns)
		item.recursive = null
		return
	var plan := Plans.Select.new()
	plan.recursive = _recursive(item, node, first_step, with)
	plan.lowest = FAR
	source.query = Expr.Query.new()
	source.query.plan = plan
	source.query.run = db.run
	visible.columns = item.get("columns", [])


## Kolikátá část dotazu jako první čte tabulku, kterou WITH právě popisuje.
static func _first_recursive_arm(node: Dictionary, key: String) -> int:
	for i in node.arms.size():
		if node.arms[i].k == "core" and node.arms[i].from.any(func(s): return s.select == null and Values.lower_ascii(s.table) == key):
			return i
	return -1


func _recursive(item: Dictionary, node: Dictionary, first_step: int, with: Array) -> Plans.Recursive:
	var out := Plans.Recursive.new()
	var name: String = item.node.name
	item.recursive = true
	_frames += node.depth
	if first_step == 0 or not node.arms[first_step].op in ["UNION", "UNION ALL"]:
		Errors.at(rt, node, "circular reference: %s" % name, "Rekurze %s nemá začátek." % name, "The recursion %s has no start." % name,
			"První SELECT vrátí začátek, za UNION ALL patří SELECT … FROM %s." % name, "The first SELECT gives the start, SELECT … FROM %s follows after UNION ALL." % name)
		return out
	if not node.with.is_empty():
		Errors.at(rt, node, "", "WITH uvnitř rekurze tu nefunguje.", "WITH inside a recursion is not supported here.")
		return out
	var bound: Array = []
	for i in node.arms.size():
		var arm: Dictionary = node.arms[i]
		if i == first_step:
			out.columns = _merge_columns(out.first)
			item.columns = _rename(out.columns, item.node.columns, node)
			item.recursive = out
		item.uses = 0
		var pair := _core(arm, null, with)
		if rt._failed:
			break
		if i > 0 and not _same_width(bound[0][0], pair[0], arm):
			break
		bound.append(pair)
		_finish_core(pair[0], pair[1])
		if i < first_step:
			out.first.append(pair[0])
			out.first_ops.append(arm.op)
			continue
		out.steps.append(pair[0])
		out.distinct = out.distinct or arm.op == "UNION"
		if item.uses != 1 or not arm.op in ["UNION", "UNION ALL"]:
			Errors.at(rt, arm, "", "Každá část za UNION ALL musí číst %s právě jednou." % name, "Every part after UNION ALL must read %s exactly once." % name)
		elif pair[0].grouped or not pair[0].windows.is_empty():
			Errors.at(rt, arm, "recursive aggregate queries not supported", "V rekurzivní části nesmí být agregace ani okna.",
				"The recursive part cannot contain aggregates or windows.", "Spočítej je až v dotazu, který %s čte." % name, "Compute them in the query that reads %s." % name)
	item.recursive = null
	if not rt._failed:
		out.order = _compound_order(node.order, bound, item.columns)
		out.limit = expr(node.limit, Names.new()) if node.limit != null else null
		out.offset = expr(node.offset, Names.new()) if node.offset != null else null
	_frames -= node.depth
	return out


# ---------------------------------------------------------------- podmínky

## ON, USING a NATURAL tabulky na pozici at.
func _join_condition(core: Plans.Core, names: Names, node: Dictionary, at: int) -> void:
	if at == 0:
		return
	var source: Plans.Source = core.sources[at]
	if node.on != null:
		if source.left:
			for part in _conjuncts(node.on):
				names.touched = -1
				source.on.append(expr(part, names))
				if names.touched > at:
					Errors.at(rt, part, "ON clause references tables to its right", "ON čte tabulku, která se připojí až později.",
						"ON reads a table that is joined later.", "Přehoď pořadí tabulek.", "Change the order of the tables.")
		else:
			_add_filters(core, names, node.on)
	var shared: Array = node.using
	var right := names.sources[at]
	if node.natural:
		for column in right.columns:
			if range(at).any(func(i): return names.sources[i].find(column.key) >= 0):
				shared.append({"name": column.name, "line": node.line, "col": node.col, "len": node.len})
	for item in shared:
		var key := Values.lower_ascii(item.name)
		var left := -1
		for i in at:
			if names.sources[i].find(key) >= 0:
				left = i
				break
		if left < 0 or right.find(key) < 0:
			Errors.at(rt, item, "cannot join using column %s" % item.name, "Sloupec %s není v obou tabulkách." % item.name,
				"The column %s is not in both tables." % item.name, "Jmenují-li se sloupce různě, piš ON a.x = b.y.", "If the columns have different names, write ON a.x = b.y.")
			return
		right.hidden[key] = true
		var same := Expr.Compare.new()
		same.op = "="
		same.a = _read(names, left, names.sources[left].find(key))
		same.b = _read(names, at, right.find(key))
		same.rule = Expr.Rule.new(same.a, same.b)
		if source.left:
			source.on.append(same)
		else:
			core.filters[at].append(same)


static func _conjuncts(node: Dictionary) -> Array:
	if node.k == "logic" and node["and"]:
		return _conjuncts(node.a) + _conjuncts(node.b)
	return [node]


## Podmínku ověří hned, jakmile jsou načtené všechny tabulky, které čte.
func _add_filters(core: Plans.Core, names: Names, node: Dictionary) -> void:
	for part in _conjuncts(node):
		names.touched = -1
		var condition := expr(part, names)
		if names.touched < 0:
			core.before.append(condition)
		else:
			core.filters[names.touched].append(condition)


# ---------------------------------------------------------------- GROUP BY a ORDER BY

func _position(node: Dictionary, count: int, clause: String) -> int:
	if node.k != "lit" or not node.v is int:
		return -1
	if node.v < 1 or node.v > count:
		Errors.at(rt, node, "%s term out of range" % clause, "Sloupec číslo %d dotaz nemá." % node.v, "The query has no column number %d." % node.v,
			"Čísla jsou od 1 do %d." % count, "Use numbers from 1 to %d." % count)
		return -1
	return node.v - 1


func _group_term(node: Dictionary, core: Dictionary, names: Names) -> Expr.Expr:
	if core.columns.any(func(c): return c.has("star")) and node.k == "lit":
		Errors.at(rt, node, "", "Číslo sloupce v GROUP BY nejde použít se SELECT *.", "A column number in GROUP BY cannot be used with SELECT *.",
			"Napiš jméno sloupce.", "Write the column name.")
		return _literal(null)
	var index := _position(node, core.columns.size(), "GROUP BY")
	return expr(core.columns[index].e if index >= 0 else node, names)


func _simple_order(terms: Array, core: Plans.Core, names: Names) -> Array:
	var out: Array = []
	for term in terms:
		if rt._failed:
			break
		var node: Dictionary = term.e
		var forced := ""
		while node.k == "collate":
			forced = node.name if forced.is_empty() else forced
			node = node.a
		var index := _position(node, core.columns.size(), "ORDER BY")
		var value: Expr.Expr = null
		if index < 0 and node.k == "col" and node.table.is_empty() and names.aliases.has(Values.lower_ascii(node.name)):
			index = _alias_index(core, names, Values.lower_ascii(node.name))
		if index < 0:
			value = expr(node, names)
			for i in core.outputs.size():
				if core.outputs[i].sig == value.sig:
					index = i
					break
		var order := _order_term(term, value, index)
		if index >= 0:
			order.coll = core.columns[index].coll
		if not forced.is_empty():
			order.coll = forced
		out.append(order)
	return out


func _alias_index(core: Plans.Core, names: Names, key: String) -> int:
	var wanted := expr(names.aliases[key], names)
	for i in core.columns.size():
		if core.columns[i].key == key and core.outputs[i].sig == wanted.sig:
			return i
	# Okna a vnořené dotazy mají pokaždé nový podpis, stačí tedy shodné jméno.
	for i in core.columns.size():
		if core.columns[i].key == key:
			return i
	return -1


## Spojené dotazy jde řadit jen podle sloupců výsledku.
func _compound_order(terms: Array, bound: Array, columns: Array) -> Array:
	var out: Array = []
	for term in terms:
		if rt._failed:
			break
		var node: Dictionary = term.e
		var forced := ""
		while node.k == "collate":
			forced = node.name
			node = node.a
		var index := _position(node, columns.size(), "ORDER BY")
		if rt._failed:
			break
		if index < 0 and node.k == "col" and node.table.is_empty():
			var key := Values.lower_ascii(node.name)
			var lists := [columns] + bound.map(func(pair): return pair[0].columns)
			for list: Array in lists:
				for i in list.size():
					if index < 0 and list[i].key == key:
						index = i
		if index < 0:
			Errors.at(rt, term, "ORDER BY term does not match any column in the result set", "Spojené dotazy jde řadit jen podle sloupce výsledku.",
				"Combined queries can only be sorted by a result column.", "Sloupce: %s." % ", ".join(columns.map(func(c): return c.name)),
				"Columns: %s." % ", ".join(columns.map(func(c): return c.name)))
			break
		var order := _order_term(term, null, index)
		order.coll = columns[index].coll if forced.is_empty() else forced
		out.append(order)
	return out


## RETURNING: výrazy nad změněným řádkem.
func returning(nodes: Array, names: Names) -> Array:
	var outputs: Array = []
	var columns: Array = []
	_outputs(outputs, columns, nodes, names)
	return [outputs, columns]
