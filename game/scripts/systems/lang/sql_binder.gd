extends "res://scripts/systems/lang/sql_expression_binder.gd"
## Připraví strom příkazu k provedení: vyhledá tabulky a sloupce, určí typy a porovnávání a rozvrhne podmínky.
## Dělá se to až těsně před příkazem, protože tabulky dodává hra a mění je předchozí příkazy.

const MAX_FRAMES := 300            ## součet hloubek vnořených pohledů a WITH; víc by přeteklo zásobník GDScriptu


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
