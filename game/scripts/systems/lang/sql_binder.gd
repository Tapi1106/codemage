extends "res://scripts/systems/lang/sql_expression_binder.gd"
## Připraví strom příkazu k provedení: vyhledá tabulky a sloupce, určí typy a porovnávání a rozvrhne podmínky.
## Dělá se to až těsně před příkazem, protože tabulky dodává hra a mění je předchozí příkazy.

const MAX_FRAMES := 300            ## součet hloubek vnořených pohledů a WITH; víc by přeteklo zásobník GDScriptu
const SELECT_COST := 15             ## příprava dotazu a jednoho zdroje ve FROM, přepočtená na uzly
const SOURCE_COST := 9


# ---------------------------------------------------------------- dotazy

## with je zásobník slovníků jmen z WITH, od vnějších k vnitřním.
func select(node: Dictionary, parent: Names = null, with: Array = []) -> Plans.Select:
	var out := Plans.Select.new()
	_frames += node.depth
	if not _count_node(SELECT_COST):
		return out
	if _frames > MAX_FRAMES:
		Errors.at(rt, node, "", "Dotaz je příliš složitý.", "The query is too complex.", "Rozděl ho, mezivýsledek ulož do tabulky.", "Split it and store the partial result in a table.")
		return out
	var outer := _lowest
	_lowest = FAR
	with = with + with_level(node.with, parent)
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


## Jména spojených dotazů určuje první z nich, porovnávání textů první, který ho má.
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
		out.append(column)
	return out


## Sloupce spojených dotazů, jak je vidí okolní dotaz za FROM. Typ určuje první dotaz, který nějaký má,
## a platí, jen když mu neodporují hodnoty z dalších.
static func _source_columns(cores: Array) -> Array:
	if cores.size() == 1:
		return cores[0].columns
	var out: Array = []
	for i in cores[0].columns.size():
		var column := Sorting.Output.new()
		column.name = cores[0].columns[i].name
		column.key = cores[0].columns[i].key
		column.coll = cores[0].columns[i].coll
		var kinds := 0
		for core: Plans.Core in cores:
			if column.affinity == Values.AFF_NONE:
				column.affinity = core.columns[i].affinity
			else:
				kinds |= core.columns[i].kinds
		if (column.affinity == Values.AFF_TEXT and kinds & 1) or (column.affinity >= Values.AFF_NUMERIC and kinds & 2):
			column.affinity = Values.AFF_BLOB
		out.append(column)
	return out


static func _kinds(value: Expr.Expr) -> int:
	if value is Expr.Wrap:
		return _kinds(value.inner)
	if value is Expr.Literal:
		return 0 if value.value == null else 2 if value.value is String else 1
	if value is Expr.Case:
		var all: Array = value.results + ([value.otherwise] if value.otherwise != null else [])
		return all.reduce(func(sum, item): return sum | _kinds(item), 0)
	if value is Expr.Concat:
		return 6
	if value.affinity == Values.AFF_TEXT:
		return 6
	if value.affinity >= Values.AFF_NUMERIC:
		return 5
	var open := value is Expr.Column or value is Expr.Query or value is Expr.Call or value is Expr.Coalesce or value is Expr.Aggregate
	return Values.ANY if open else 1


func _finish_core(core: Plans.Core, names: Names) -> void:
	core.windows = names.windows
	if names.aggregates == null:
		return
	core.aggregates = names.aggregates.values().map(func(pair): return pair[1])
	core.grouped = not core.group.is_empty() or not core.aggregates.is_empty()
	for i in core.aggregates.size():
		if core.aggregates[i].kind in ["MIN", "MAX"]:
			core.bare_from = i
	if core.bare_from >= 0:
		_keep_keys(core)


## Sloupce mimo agregaci bere MIN a MAX z vybraného řádku, výraz za GROUP BY ale zůstává z prvního řádku skupiny.
static func _keep_keys(core: Plans.Core) -> void:
	var by_sig := {}               ## podpis výrazu -> kolikátý je za GROUP BY
	for at in core.group.size():
		var term: Expr.Expr = core.group[at]
		if not by_sig.has(term.sig) and not (term is Expr.Column or (term is Expr.Wrap and term.inner is Expr.Column)):
			by_sig[term.sig] = at
	for i in core.outputs.size():
		var sig: String = core.outputs[i].sig
		if by_sig.has(sig):
			var kept := Expr.Aggregate.new()
			kept.scope = core.scope
			kept.index = core.aggregates.size() + int(by_sig[sig])
			kept.sig = sig
			core.outputs[i] = kept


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
	names.aliases_open = true
	_bind_joins(core, names, node.from, node.where)
	names.named_windows = node.windows
	var items := _expanded(node.columns, names)
	for item in node.group:
		core.group.append(_group_term(item, items, names))
	names.aliases_open = false
	names.aggregates = {}
	names.windows_open = true
	_outputs(core.outputs, core.columns, items, names)
	names.aliases_open = true
	names.windows_open = false
	if node.having != null:
		if node.group.is_empty() and names.aggregates.is_empty():
			Errors.at(rt, node.having, "HAVING clause on a non-aggregate query", "HAVING vybírá skupiny, ale dotaz žádné nemá.",
				"HAVING picks groups but the query has none.", "Na řádky použij WHERE, nebo doplň GROUP BY.", "Use WHERE for rows, or add GROUP BY.")
		core.having = expr(node.having, names)
	core.distinct = node.distinct
	return [core, names]


func _output(name: String, value: Expr.Expr) -> Sorting.Output:
	var out := Sorting.Output.new()
	out.name = name
	out.key = Values.lower_ascii(name)
	out.affinity = value.affinity
	out.coll = value.coll
	out.kinds = _kinds(value)
	return out


## Sloupce za SELECT nebo RETURNING. Místo hvězdiček jsou v nich místa sloupců {at: zdroj, index, name}.
func _expanded(nodes: Array, names: Names) -> Array:
	var out: Array = []
	for node in nodes:
		if not node.has("star"):
			out.append(node)
			continue
		var wanted := Values.lower_ascii(node.table)
		var any := false
		for i in names.sources.size():
			var visible := names.sources[i]
			if visible.qualified_only or (not wanted.is_empty() and visible.key != wanted):
				continue
			any = true
			for index in visible.columns.size():
				if not _count_node():
					return out
				var key: String = visible.columns[index].key
				if not wanted.is_empty() or not visible.hidden.has(key):
					var name: String = visible.columns[index].name
					var item := {"at": i, "index": index, "name": name}
					if wanted.is_empty() and names.joined.has(key) and names.joined[key].at == i:
						item = {"e": {"k": "col", "table": "", "name": name, "quoted": false, "line": node.line, "col": node.col, "len": node.len}, "alias": "", "text": name}
					out.append(item)
		if not any:
			if wanted.is_empty():
				Errors.at(rt, node, "no tables specified", "Hvězdička potřebuje tabulku za FROM.", "The star needs a table after FROM.")
			else:
				_no_source({"table": node.table, "line": node.line, "col": node.col, "len": node.len}, names.sources.map(func(s): return s.name))
	return out


func _item_value(item: Dictionary, names: Names) -> Expr.Expr:
	return expr(item.e, names) if item.has("e") else _read(names, item.at, item.index)


func _outputs(outputs: Array, columns: Array, items: Array, names: Names) -> void:
	for item in items:
		if not _count_node(3):
			return
		var value := _item_value(item, names)
		var name: String = item.alias if item.has("e") else item.name
		if item.has("e") and name.is_empty():
			name = item.text
			if value is Expr.Column and item.e.k == "col":
				var visible := _visible_of(value, names)
				name = visible.columns[value.index].name if visible != null and value.index < visible.columns.size() else item.e.name
		elif item.has("e") and not names.alias_columns.has(Values.lower_ascii(name)):
			names.alias_columns[Values.lower_ascii(name)] = outputs.size()
		outputs.append(value)
		columns.append(_output(name, value))


# ---------------------------------------------------------------- FROM

func _source(core: Plans.Core, names: Names, node: Dictionary, parent: Names, with: Array) -> void:
	if not _count_node(SOURCE_COST):
		return
	var source := Plans.Source.new()
	var visible := Visible.new()
	source.left = node.join in ["LEFT", "FULL"]
	source.right = node.join in ["RIGHT", "FULL"]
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
			visible.rowid_column = target.rowid_column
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


## Nová úroveň jmen z WITH (nebo nic, když příkaz WITH nemá). parent jsou jména okolního dotazu, která tyto dotazy vidí.
static func with_level(items: Array, parent: Names = null) -> Array:
	var level := {}
	for item in items:
		level[Values.lower_ascii(item.name)] = {"node": item, "recursive": null, "parent": parent}
	return [level] if not level.is_empty() else []


static func _level_of(key: String, with: Array) -> int:
	for i in range(with.size() - 1, -1, -1):
		if with[i].has(key):
			return i
	return -1


func _query_source(source: Plans.Source, visible: Visible, node: Dictionary, parent: Names, with: Array, renamed: Array) -> void:
	var outer := _lowest
	_lowest = FAR
	_attach_source(source, select(node, parent, with), parent)
	_lowest = mini(outer, source.query.plan.lowest)
	if rt._failed:
		return
	var plan: Plans.Select = source.query.plan
	if not _count_node(plan.columns.size() * (plan.cores.size() + 1)):
		return
	var columns := _source_columns(plan.recursive.first if plan.recursive != null else plan.cores)
	if plan.cores.size() > 1:
		plan.real_columns = range(columns.size()).filter(func(i): return columns[i].affinity == Values.AFF_REAL)
	visible.columns = _rename(columns, renamed, node)


func _attach_source(source: Plans.Source, plan: Plans.Select, parent: Names) -> void:
	source.query = Expr.Query.new()
	source.query.plan = plan
	source.query.run = db.run
	source.query.correlated = parent != null and plan.lowest <= parent.level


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
		_query_source(source, visible, node, item.parent, with, item.node.columns)
		item.recursive = null
		return
	var outer := _lowest
	_lowest = FAR
	var plan := Plans.Select.new()
	plan.recursive = _recursive(item, node, first_step, with)
	plan.lowest = _lowest
	_lowest = mini(outer, _lowest)
	_attach_source(source, plan, item.parent)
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
			item.columns = _rename(_source_columns(out.first), item.node.columns, node)
			item.recursive = out
		item.uses = 0
		var pair := _core(arm, item.parent, with)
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

## Podmínky ON, USING, NATURAL a WHERE. from jsou uzly zdrojů, které už core má.
func _bind_joins(core: Plans.Core, names: Names, from: Array, where: Variant) -> void:
	for i in core.sources.size():
		core.filters.append([])
	var last_right := -1           ## WHERE smí vyřadit řádek, až když je jasné, že RIGHT JOIN našel protějšky
	for i in from.size():
		if core.sources[i].right:
			last_right = i
	for i in range(1, from.size()):
		_join_condition(core, names, from[i], i, last_right >= 0)
	if where != null:
		_add_filters(core, names, where, last_right)


## ON, USING a NATURAL tabulky na pozici at. with_right = v dotazu je RIGHT nebo FULL JOIN.
func _join_condition(core: Plans.Core, names: Names, node: Dictionary, at: int, with_right: bool) -> void:
	var source: Plans.Source = core.sources[at]
	var pairs_rows := source.left or with_right
	if node.on != null:
		if pairs_rows:
			for part in _conjuncts(node.on):
				names.touched = -1
				source.on.append(expr(part, names))
				if names.touched > at:
					Errors.at(rt, part, "ON clause references tables to its right", "ON čte tabulku, která se připojí až později.",
						"ON reads a table that is joined later.", "Přehoď pořadí tabulek.", "Change the order of the tables.")
		else:
			_add_filters(core, names, node.on)
	var shared: Array = node.using.duplicate()
	var right := names.sources[at]
	if node.natural:
		for column in right.columns:
			if range(at).any(func(i): return names.sources[i].find(column.key) >= 0):
				shared.append({"name": column.name, "line": node.line, "col": node.col, "len": node.len})
	for item in shared:
		var key := Values.lower_ascii(item.name)
		var left: Array = []       ## [zdroj, sloupec]
		for i in at:
			if names.sources[i].find(key) >= 0 and (with_right or left.is_empty()):
				if not left.is_empty() and not names.sources[i].hidden.has(key):
					Errors.at(rt, item, "ambiguous reference to %s in USING()" % item.name, "Sloupec %s je vlevo ve víc tabulkách." % item.name,
						"The column %s is in several tables on the left." % item.name, "Místo USING napiš ON s oběma tabulkami.", "Write ON with both tables instead of USING.")
					return
				left.append([i, names.sources[i].find(key)])
		if left.is_empty() or right.find(key) < 0:
			Errors.at(rt, item, "cannot join using column %s" % item.name, "Sloupec %s není v obou tabulkách." % item.name,
				"The column %s is not in both tables." % item.name, "Jmenují-li se sloupce různě, piš ON a.x = b.y.", "If the columns have different names, write ON a.x = b.y.")
			return
		right.hidden[key] = true
		var same := Expr.Compare.new()
		same.op = "="
		same.a = _read_first(names, left)
		if left.size() > 1:
			var first := _read(names, left[0][0], left[0][1])
			same.a.affinity = first.affinity
			same.a.coll = first.coll
		same.b = _read(names, at, right.find(key))
		same.rule = Expr.Rule.new(same.a, same.b)
		if source.right:
			var kept: Array = names.joined[key].parts if names.joined.has(key) else [left[0]]
			names.joined[key] = {"at": left[0][0], "parts": (kept if source.left else []) + [[at, right.find(key)]]}
		if pairs_rows:
			source.on.append(same)
		else:
			core.filters[at].append(same)


static func _conjuncts(node: Dictionary) -> Array:
	if node.k == "logic" and node["and"]:
		return _conjuncts(node.a) + _conjuncts(node.b)
	return [node]


## Podmínku ověří hned, jakmile jsou načtené všechny tabulky, které čte, nejdřív ale u zdroje earliest.
func _add_filters(core: Plans.Core, names: Names, node: Dictionary, earliest := -1) -> void:
	for part in _conjuncts(node):
		names.touched = -1
		var condition := expr(part, names)
		if names.touched < 0:
			core.before.append(condition)
		else:
			core.filters[maxi(names.touched, earliest)].append(condition)


# ---------------------------------------------------------------- GROUP BY a ORDER BY

## Číslo sloupce od nuly, nebo -1. Číslem je i zápis +2 a -1; TRUE, výpočet a příliš velké číslo jsou obyčejná hodnota.
func _position(node: Dictionary, count: int, clause: String) -> int:
	var number := node
	var sign_of_number := 1
	while number.k == "un" and number.op in ["+", "-"]:
		sign_of_number *= -1 if number.op == "-" else 1
		number = number.a
	if number.k != "lit" or not number.v is int or number.has("word") or number.v > 0x7fffffff or number.v < 0:
		return -1
	var at: int = number.v * sign_of_number
	if at < 1 or at > count:
		Errors.at(rt, node, "%s term out of range" % clause, "Sloupec číslo %d dotaz nemá." % at, "The query has no column number %d." % at,
			"Čísla jsou od 1 do %d." % count, "Use numbers from 1 to %d." % count)
		return -1
	return at - 1


func _group_term(node: Dictionary, items: Array, names: Names) -> Expr.Expr:
	var index := _position(node, items.size(), "GROUP BY")
	if index < 0:
		return expr(node, names)
	names.aliases_open = false
	var out := _item_value(items[index], names)
	names.aliases_open = true
	return out


func _simple_order(terms: Array, core: Plans.Core, names: Names) -> Array:
	var out: Array = []
	var seen := {}
	var by_sig := {}               ## podpis výrazu -> první sloupec výsledku se stejným
	for i in core.outputs.size() if not terms.is_empty() else 0:
		if not by_sig.has(core.outputs[i].sig):
			by_sig[core.outputs[i].sig] = i
	names.windows_open = true
	if names.aggregates != null and names.aggregates.is_empty() and core.group.is_empty():
		names.aggregates = null
		names.ungrouped = true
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
		if index < 0 and node.k == "col" and node.table.is_empty():
			index = names.alias_columns.get(Values.lower_ascii(node.name), -1)
		if index < 0:
			value = expr(node, names)
			index = by_sig.get(value.sig, -1)
		var order := _order_term(term, value, index)
		if index >= 0:
			order.coll = core.columns[index].coll
		if not forced.is_empty():
			order.coll = forced
		_add_order(out, seen, order)
	return out


## Druhé řazení podle téhož už pořadí nezmění, tak ho dotaz nepočítá.
static func _add_order(out: Array, seen: Dictionary, order: Sorting.Order) -> void:
	var key := [order.index, order.coll, order.expr.sig if order.index < 0 else ""]
	if not seen.has(key):
		seen[key] = true
		out.append(order)


## Spojené dotazy jde řadit jen podle sloupců výsledku.
func _compound_order(terms: Array, bound: Array, columns: Array) -> Array:
	var out: Array = []
	var seen := {}
	var by_key := {}               ## jméno -> sloupec; přednost mají jména z prvního dotazu
	for list: Array in [columns] + bound.map(func(pair): return pair[0].columns):
		for i in list.size() if not terms.is_empty() else 0:
			if not by_key.has(list[i].key):
				by_key[list[i].key] = i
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
			index = by_key.get(Values.lower_ascii(node.name), -1)
		if index < 0:
			Errors.at(rt, term, "ORDER BY term does not match any column in the result set", "Spojené dotazy jde řadit jen podle sloupce výsledku.",
				"Combined queries can only be sorted by a result column.", "Sloupce: %s." % ", ".join(columns.map(func(c): return c.name)),
				"Columns: %s." % ", ".join(columns.map(func(c): return c.name)))
			break
		var order := _order_term(term, null, index)
		order.coll = columns[index].coll if forced.is_empty() else forced
		_add_order(out, seen, order)
	return out


## UPDATE … FROM: dotaz, jehož první sloupec je rowid měněné tabulky, a jména pro SET.
func update_from(node: Dictionary, target: Table, parent: Names, with: Array) -> Array:
	var out := Plans.Select.new()
	var core := Plans.Core.new()
	var names := Names.new()
	names.parent = parent
	names.level = parent.level + 1 if parent != null else 0
	names.with = with
	core.scope = names.values
	out.cores.append(core)
	out.ops.append("")
	for item in node.from:
		_source(core, names, item, parent, with)
		if rt._failed:
			return [out, names]
		if core.sources.back().table == target and Values.lower_ascii(item.alias) == Values.lower_ascii(node.alias):
			Errors.at(rt, item, "target object/alias may not appear in FROM clause: %s" % target.name, "Měněná tabulka %s je i za FROM." % target.name,
				"The updated table %s is also after FROM." % target.name, "Za FROM ji vynech, nebo jí dej přezdívku: FROM %s AS b." % target.name,
				"Leave it out of FROM, or give it an alias: FROM %s AS b." % target.name)
			return [out, names]
	# Podmínky ON měněnou tabulku nevidí, stejně jako v SQLite.
	_bind_joins(core, names, node.from, null)
	var source := Plans.Source.new()
	source.table = target
	source.width = target.columns.size()
	core.sources.append(source)
	core.filters.append([])
	var visible := add_table(names, target, node.alias)
	if node.where != null:
		_add_filters(core, names, node.where, core.sources.size() - 2 if core.sources.any(func(item): return item.right) else -1)
	core.outputs.append(_read(names, core.sources.size() - 1, visible.columns.size()))
	return [out, names]


## RETURNING: výrazy nad změněným řádkem.
func returning(nodes: Array, names: Names) -> Array:
	var outputs: Array = []
	var columns: Array = []
	_outputs(outputs, columns, _expanded(nodes, names), names)
	return [outputs, columns]
