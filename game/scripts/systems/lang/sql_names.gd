extends RefCounted
## Jména v příkazu: vyhledá tabulky a sloupce a poradí, když tu nejsou. Nad tím stojí sql_expression_binder.gd a sql_binder.gd.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Database = preload("res://scripts/systems/lang/sql_database.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")

const ROWID := ["rowid", "_rowid_", "oid"]
const FAR := 1000000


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
	var _positions := {}           ## jméno sloupce -> první místo; doplní se při prvním hledání

	func find(column: String) -> int:
		if _positions.is_empty():
			for i in columns.size():
				if not _positions.has(columns[i].key):
					_positions[columns[i].key] = i
		return _positions.get(column, -1)


## Jména jednoho dotazu a cesta k okolním dotazům.
class Names extends RefCounted:
	var sources: Array[Visible] = []
	var values: Expr.Scope = Expr.Scope.new()
	var parent: Names
	var level := 0
	var constant := false          ## NEW a OLD se během příkazu nemění
	var aliases := {}              ## přezdívky sloupců za SELECT -> strom
	var aliases_open := false      ## přezdívky vidí WHERE, ON, GROUP BY, HAVING a ORDER BY, ne samotný seznam za SELECT
	var alias_use: Variant = null  ## místo přezdívky, která se právě rozepisuje
	var alias_columns := {}        ## přezdívka -> kolikátý sloupec výsledku
	var joined := {}               ## sloupec z USING u RIGHT a FULL JOIN -> {at: zdroj, který ho ukazuje, parts: [zdroj, sloupec], bere se první vyplněný}
	var aggregates: Variant = null ## slovník podpis -> [pořadí, agregace]; null = tady nesmí být
	var ungrouped := false         ## ORDER BY dotazu, který nemá skupiny ani agregace
	var in_aggregate := false
	var windows: Array = []
	var windows_open := false      ## okna smí být jen za SELECT a v ORDER BY, ne v sobě navzájem
	var named_windows := {}
	var touched := -1              ## nejvzdálenější zdroj, který poslední výraz použil
	var hits := 0
	var with: Array = []           ## jména z WITH, která vidí i vnořené dotazy


var rt: Runtime
var db: Database
var game: RefCounted               ## sql_game.gd dodá tabulky hry až při prvním použití; null mimo hru
var _lowest := FAR
var _frames := 0
var _views: Array = []             ## pohledy a WITH, které se právě rozepisují
var _resolved := 0
var _unique := 0
var _work := 0                     ## připravené uzly, které se ještě nezapočítaly do kroků


func _init(runtime: Runtime, database: Database, provider: RefCounted) -> void:
	rt = runtime
	db = database
	game = provider


## Výraz připraví sql_expression_binder.gd.
func expr(_node: Dictionary, _names: Names) -> Expr.Expr:
	return null


func _literal(value: Variant) -> Expr.Literal:
	var out := Expr.Literal.new()
	out.value = value
	out.sig = var_to_str(value)
	return out


## Příprava příkazu stojí jeden krok za každé tři uzly. Pohledy a WITH se rozepisují, takže uzlů může být víc než v textu.
func _count_node(amount := 1) -> bool:
	_work += amount
	while _work >= 3 and not rt._failed:
		_work -= 3
		rt.tick()
	return not rt._failed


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
			if wanted.is_empty() and here.joined.has(key) and here.joined[key].at == found[0][0]:
				return _read_first(here, here.joined[key].parts)
			return _read(here, found[0][0], found[0][1])
		if wanted.is_empty() and here.aliases_open and here.aliases.has(key):
			return _alias(here, key, node, here == names)
		here = here.parent
	_no_column(node, names, wanted)
	return _literal(null)


## Přezdívka znamená celý výraz za SELECT. Sám už jiné přezdívky nevidí, takže se rozepisuje jen jednou.
func _alias(names: Names, key: String, place: Dictionary, here: bool) -> Expr.Expr:
	var outer := [names.windows_open, names.alias_use]
	names.aliases_open = false
	names.windows_open = names.windows_open and here
	names.alias_use = place
	var out := expr(names.aliases[key], names)
	names.aliases_open = true
	names.windows_open = outer[0]
	names.alias_use = outer[1]
	return out


## První vyplněný sloupec z dvojic [zdroj, sloupec]: po RIGHT a FULL JOIN může levá tabulka řádek nemít.
func _read_first(names: Names, pairs: Array) -> Expr.Expr:
	var parts: Array = pairs.map(func(pair): return _read(names, pair[0], pair[1]))
	if parts.size() == 1:
		return parts[0]
	var out := Expr.Coalesce.new()
	out.args = parts
	out.sig = "joined(%s)" % ",".join(parts.map(func(part): return part.sig))
	return out


func _read(names: Names, source: int, index: int) -> Expr.Column:
	var visible := names.sources[source]
	var out := Expr.Column.new()
	out.scope = names.values
	out.source = source
	out.index = index
	if index < visible.columns.size():
		out.affinity = visible.columns[index].affinity
		if index != visible.rowid_column:
			out.coll = visible.columns[index].coll if not visible.columns[index].coll.is_empty() else "BINARY"
		# NEW, OLD a excluded se v SQLite porovnávají, jako by sloupec neměl typ.
		if visible.qualified_only and visible.key == "excluded":
			out.affinity = Values.AFF_NONE
			out.coll = "BINARY"
		elif visible.qualified_only and index != visible.rowid_column:
			out.affinity = Values.AFF_NONE
	else:
		out.affinity = Values.AFF_INTEGER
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
				lines.append(("%s: " % visible.name if not visible.name.is_empty() else "") + ", ".join(columns))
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
	if node.has("as_value") and not node.quoted and not known.is_empty():
		hint[0] += "Text patří do apostrofů: '%s'. " % node.name
		hint[1] += "Text belongs in apostrophes: '%s'. " % node.name
	if not lines.is_empty():
		hint[0] += "Sloupce – %s." % "; ".join(lines)
		hint[1] += "Columns – %s." % "; ".join(lines)
	if wanted.is_empty() and names.aliases.has(Values.lower_ascii(node.name)):
		hint = ["%s je přezdívka z téhož SELECT, tady ještě neplatí. Zopakuj celý výraz, nebo ho spočítej ve vnořeném dotazu za FROM." % node.name,
			"%s is an alias from the same SELECT, it is not valid here yet. Repeat the whole expression or compute it in a subquery after FROM." % node.name]
	var shown: String = node.name if wanted.is_empty() else "%s.%s" % [node.table, node.name]
	var locked: Array = game.locked_column(Values.lower_ascii(node.name), names.sources) if game != null else []
	if not locked.is_empty():
		hint = locked
	Errors.at(rt, node, "no such column", "Sloupec %s tu není." % shown, "There is no column %s here." % shown, hint[0], hint[1])


## Před tečkou je jméno, které v dotazu nikdo nemá.
func _no_source(node: Dictionary, tables: Array) -> void:
	var named := tables.filter(func(table): return not table.is_empty())
	if named.is_empty() and not tables.is_empty():
		Errors.at(rt, node, "no such column", "V dotazu není tabulka %s." % node.table, "The query has no table %s." % node.table,
			"Vnořený dotaz nemá jméno. Dej mu ho za závorku: FROM (SELECT …) AS %s." % node.table,
			"The subquery has no name. Give it one after the parenthesis: FROM (SELECT …) AS %s." % node.table)
		return
	tables = named
	var near := Errors.nearest(node.table, tables)
	var list := ", ".join(tables)
	if Values.lower_ascii(node.table) in ["new", "old"]:
		Errors.at(rt, node, "no such column", "%s tu nejde použít." % node.table.to_upper(), "%s cannot be used here." % node.table.to_upper(),
			"NEW je v triggeru pro INSERT a UPDATE, OLD pro UPDATE a DELETE.", "NEW exists in INSERT and UPDATE triggers, OLD in UPDATE and DELETE triggers.")
		return
	Errors.at(rt, node, "no such column", "V dotazu není tabulka %s." % node.table, "The query has no table %s." % node.table,
		("Nemyslíš %s? " % near if not near.is_empty() else "") + ("Použít jde: %s. Má-li tabulka přezdívku, piš ji." % list if not tables.is_empty() else "Dopiš ji za FROM."),
		("Did you mean %s? " % near if not near.is_empty() else "") + ("Available: %s. If the table has an alias, use it." % list if not tables.is_empty() else "Add it after FROM."))


func _visible_of(column: Expr.Column, names: Names) -> Visible:
	var here := names
	while here != null:
		if here.values == column.scope:
			return here.sources[column.source]
		here = here.parent
	return null
