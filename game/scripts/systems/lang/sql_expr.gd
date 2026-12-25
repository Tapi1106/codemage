extends RefCounted
## Výrazy připravené k výpočtu. Jména už jsou vyhledaná: sloupec ví, ze kterého zdroje a z kolikátého místa čte.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Pattern = preload("res://scripts/systems/lang/sql_pattern.gd")


## Místo, odkud sloupce čtou: právě zpracovávaný řádek každého zdroje a výsledky agregací a oken pro něj.
class Scope extends RefCounted:
	var rows: Array = []
	var aggregates: Array = []
	var windows: Array = []


## Pořadové číslo právě běžícího příkazu. Nezávislý vnořený dotaz se v jednom příkazu počítá jen jednou.
class Run extends RefCounted:
	var serial := 0
	var changes := 0               ## kolik řádků změnil poslední INSERT, UPDATE nebo DELETE
	var last_rowid := 0
	var _last := 0

	## Začne další příkaz a vrátí číslo okolního, které se po něm zase nastaví (příkaz uvnitř triggeru).
	func begin() -> int:
		var outer := serial
		_last += 1
		serial = _last
		return outer


class Expr extends RefCounted:
	var affinity := Values.AFF_NONE
	var coll := ""                 ## porovnávání textu; prázdné = výraz žádné neurčuje
	var coll_explicit := false     ## určené přímo zápisem COLLATE
	var sig := ""                  ## stejný výraz má stejný podpis

	func eval(_rt: Runtime) -> Variant:
		return null

	func truth(rt: Runtime) -> bool:
		var value: Variant = eval(rt)
		return value != null and (Values.truth(value) == 1 if value is String else value != 0)


class Literal extends Expr:
	var value: Variant

	func eval(rt: Runtime) -> Variant:
		rt.tick()
		return Errors.weigh(rt, value) if value is String else value


class Column extends Expr:
	var scope: Scope
	var source: int
	var index: int

	func eval(rt: Runtime) -> Variant:
		rt.tick()
		var value: Variant = scope.rows[source][index]
		return Errors.weigh(rt, value) if value is String else value


class Aggregate extends Expr:
	var scope: Scope
	var index: int

	func eval(rt: Runtime) -> Variant:
		rt.tick()
		return Errors.weigh(rt, scope.aggregates[index])


class WindowValue extends Expr:
	var scope: Scope
	var index: int

	func eval(rt: Runtime) -> Variant:
		rt.tick()
		return Errors.weigh(rt, scope.windows[index])


## Obal, který jen mění affinity nebo porovnávání (COLLATE a jednočlenné plus).
class Wrap extends Expr:
	var inner: Expr

	func eval(rt: Runtime) -> Variant:
		return inner.eval(rt)


class Unary extends Expr:
	var op: String
	var a: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var value: Variant = a.eval(rt)
		if value == null:
			return null
		match op:
			"-": return Values.arithmetic("-", 0, value) if not value is float else -value
			"~": return ~Values.to_int(value)
		return 1 - Values.truth(value)


class Arithmetic extends Expr:
	var op: String
	var a: Expr
	var b: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		return Values.arithmetic(op, x, b.eval(rt))


class Bits extends Expr:
	var op: String
	var a: Expr
	var b: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		return Values.bits(op, x, b.eval(rt))


class Concat extends Expr:
	var a: Expr
	var b: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		var y: Variant = b.eval(rt)
		if x == null or y == null:
			return null
		var text := Values.to_text(x) + Values.to_text(y)
		if text.length() > Values.MAX_TEXT:
			return Errors.too_long(rt)
		return Errors.weigh(rt, text)


class Logic extends Expr:
	var is_and: bool
	var a: Expr
	var b: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var decided := 0 if is_and else 1
		var x: Variant = Values.truth(a.eval(rt))
		if x != null and x == decided:
			return decided
		var y: Variant = Values.truth(b.eval(rt))
		if y != null and y == decided:
			return decided
		return null if x == null or y == null else 1 - decided


## Pravidla porovnání dvou výrazů: převod typů a porovnávání textu.
class Rule extends RefCounted:
	var affinity := Values.AFF_NONE
	var coll := ""

	func _init(left: Expr, right: Expr, for_in := false) -> void:
		affinity = left.affinity if for_in else Values.compare_affinity(left.affinity, right.affinity)
		if left.coll_explicit or (not right.coll_explicit and not left.coll.is_empty()):
			coll = left.coll
		else:
			coll = right.coll

	func adapt(value: Variant, other: Variant) -> Variant:
		if affinity >= Values.AFF_NUMERIC:
			return Values.numeric_if_possible(value) if value is String else value
		if affinity == Values.AFF_TEXT and other is String and value != null:
			return Values.to_text(value)
		return value

	## -1, 0, 1; hodnoty nesmí být null.
	func order(x: Variant, y: Variant) -> int:
		if affinity > Values.AFF_BLOB:
			var kept: Variant = x
			x = adapt(x, y)
			y = adapt(y, kept)
		return Values.compare(x, y, coll)


class Compare extends Expr:
	var op: String
	var a: Expr
	var b: Expr
	var rule: Rule

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		var y: Variant = b.eval(rt)
		if x == null or y == null:
			match op:
				"is": return int(x == null and y == null)
				"isnot": return int(x != null or y != null)
			return null
		var order := rule.order(x, y)
		match op:
			"=", "is": return int(order == 0)
			"<": return int(order < 0)
			">": return int(order > 0)
			"<=": return int(order <= 0)
			">=": return int(order >= 0)
		return int(order != 0)


class IsNull extends Expr:
	var a: Expr
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		return int((a.eval(rt) == null) != negated)


## x IS TRUE, x IS NOT FALSE
class IsTruth extends Expr:
	var a: Expr
	var wanted: int
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var value: Variant = Values.truth(a.eval(rt))
		return int((value != null and value == wanted) != negated)


class Between extends Expr:
	var a: Expr
	var low: Expr
	var high: Expr
	var low_rule: Rule
	var high_rule: Rule
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		var from: Variant = low.eval(rt)
		var to: Variant = high.eval(rt)
		var above: Variant = null if x == null or from == null else int(low_rule.order(x, from) >= 0)
		var below: Variant = null if x == null or to == null else int(high_rule.order(x, to) <= 0)
		if (above != null and above == 0) or (below != null and below == 0):
			return int(negated)
		return null if above == null or below == null else int(not negated)


class InList extends Expr:
	var a: Expr
	var items: Array
	var rules: Array
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		if items.is_empty():
			return int(negated)
		var x: Variant = a.eval(rt)
		if x == null:
			return null
		var unknown := false
		for i in items.size():
			if rt._failed:
				return null
			if x is String:
				Errors.weigh(rt, x)
			var y: Variant = items[i].eval(rt)
			if y == null:
				unknown = true
			elif rules[i].order(x, y) == 0:
				return int(not negated)
		return null if unknown else int(negated)


## Vnořený dotaz. Nezávislý na okolí se v jednom příkazu spočítá jednou.
class Query extends Expr:
	var plan: RefCounted           ## sql_select.gd Select
	var run: Run
	var correlated := false
	var _serial := -1
	var _limit := -1               ## kolik řádků si vyžádal ten, pro koho se počítaly
	var _rows: Array = []
	var _keys := {}                ## hodnoty pro IN
	var _keyed := false            ## _keys už jsou spočítané
	var _has_null := false

	func rows(rt: Runtime, limit := -1) -> Array:
		if correlated or _serial != run.serial or (_limit >= 0 and (limit < 0 or limit > _limit)):
			_rows = plan.execute(rt, limit)
			_serial = run.serial if not rt._failed else -1
			_limit = limit
			_keyed = false
		return _rows

	## Jako rows(), ale rekurzivní WITH vrátí jen začátek a další řádky do stejného pole přidává more().
	func open(rt: Runtime, limit := -1) -> Array:
		if plan.recursive == null:
			return rows(rt, limit)
		if correlated or _serial != run.serial:
			_rows = plan.recursive.start(rt)
			_serial = run.serial if not rt._failed else -1
		return _rows

	func more(rt: Runtime) -> bool:
		return plan.recursive != null and plan.recursive.more(rt)


class Scalar extends Query:
	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var found := rows(rt, 1)
		return Errors.weigh(rt, found[0][0]) if not found.is_empty() else null


class Exists extends Query:
	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		return int(not rows(rt, 1).is_empty())


class InQuery extends Query:
	var a: Expr
	var rule: Rule
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		var found := rows(rt)
		if found.is_empty():
			return int(negated)
		if x == null:
			return null
		if not _keyed:
			_keyed = true
			_keys = {}
			_has_null = false
			for row in found:
				if row[0] == null:
					_has_null = true
				else:
					_keys[_key(row[0])] = true
		if _keys.has(_key(x)):
			return int(not negated)
		return null if _has_null else int(negated)

	func _key(value: Variant) -> Variant:
		if rule.affinity >= Values.AFF_NUMERIC:
			value = Values.numeric_if_possible(value)
		elif rule.affinity == Values.AFF_TEXT:
			value = Values.to_text(value)
		return Values.key(value, rule.coll)


class Case extends Expr:
	var base: Expr
	var conditions: Array
	var rules: Array
	var results: Array
	var otherwise: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = base.eval(rt) if base != null else null
		for i in conditions.size():
			var hit := false
			if base == null:
				hit = conditions[i].truth(rt)
			elif x != null:
				if x is String:
					Errors.weigh(rt, x)
				var y: Variant = conditions[i].eval(rt)
				hit = y != null and rules[i].order(x, y) == 0
			if hit:
				return results[i].eval(rt)
			if rt._failed:
				return null
		return otherwise.eval(rt) if otherwise != null else null


class Cast extends Expr:
	var a: Expr

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		return Values.cast(a.eval(rt), affinity)


class Like extends Expr:
	var a: Expr
	var pattern: Expr
	var escape: Expr
	var negated: bool
	var matcher := Pattern.new()

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x: Variant = a.eval(rt)
		var y: Variant = pattern.eval(rt)
		var mark := ""
		if escape != null:
			var z: Variant = escape.eval(rt)
			if z == null:
				return null
			mark = Values.to_text(z)
			if mark.length() != 1:
				rt.abort("Za ESCAPE patří jeden znak.", "ESCAPE needs a single character.")
				return null
		if x == null or y == null:
			return null
		return int(matcher.matches(rt, Values.to_text(x), Values.to_text(y), mark) != negated)


class Call extends Expr:
	var function: Callable
	var args: Array
	var compared := ""             ## porovnávání textu pro MIN, MAX a NULLIF; výsledek ho nedědí

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var values: Array = []
		for arg: Expr in args:
			values.append(arg.eval(rt))
		return Errors.weigh(rt, function.call(rt, values, compared)) if not rt._failed else null


class Coalesce extends Expr:
	var args: Array

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		for arg: Expr in args:
			var value: Variant = arg.eval(rt)
			if value != null:
				return value
		return null


## Dvojice hodnot (a, b), nebo řádek vnořeného dotazu. items u dotazu určují jen typy.
class Row extends RefCounted:
	var items: Array = []
	var query: Query

	func values(rt: Runtime) -> Array:
		if query == null:
			return items.map(func(item): return item.eval(rt))
		var found := query.rows(rt, 1)
		if not found.is_empty():
			return found[0].map(func(value): return Errors.weigh(rt, value))
		var out: Array = []
		out.resize(items.size())
		return out

	## Porovná řádky po hodnotách; rozhodne první rozdíl, NULL znamená, že se rozhodnout nedá.
	static func compare(rt: Runtime, op: String, x: Array, y: Array, rules: Array) -> Variant:
		if not Errors.charge(rt, x.size() * 8):
			return null
		if op in ["is", "isnot", "=", "<>"]:
			var unknown := false
			for i in x.size():
				if x[i] == null or y[i] == null:
					if op in ["is", "isnot"] and (x[i] == null) != (y[i] == null):
						return int(op == "isnot")
					unknown = unknown or op in ["=", "<>"]
				elif rules[i].order(x[i], y[i]) != 0:
					return int(op in ["isnot", "<>"])
			return null if unknown else int(op in ["is", "="])
		for i in x.size():
			if x[i] == null or y[i] == null:
				return null
			var order: int = rules[i].order(x[i], y[i])
			if order != 0:
				return int((order < 0) == op.begins_with("<"))
		return int(op.ends_with("="))


class RowItem extends Expr:
	var row: Row
	var index: int

	func eval(rt: Runtime) -> Variant:
		return row.values(rt)[index] if rt.tick() else null


class RowCompare extends Expr:
	var op: String
	var a: Row
	var b: Row
	var rules: Array

	func eval(rt: Runtime) -> Variant:
		return Row.compare(rt, op, a.values(rt), b.values(rt), rules) if rt.tick() else null


class RowIn extends Expr:
	var a: Row
	var items: Array = []          ## Row
	var query: Query               ## místo items
	var rules: Array = []
	var negated: bool

	func eval(rt: Runtime) -> Variant:
		if not rt.tick():
			return null
		var x := a.values(rt)
		var rows: Array = query.rows(rt) if query != null else items
		var unknown := false
		for i in rows.size():
			if not rt.tick():
				return null
			var same: Variant = Row.compare(rt, "=", x, rows[i] if query != null else rows[i].values(rt), rules)
			if same == null:
				unknown = true
			elif same == 1:
				return int(not negated)
		return null if unknown else int(negated)


## CHANGES() a LAST_INSERT_ROWID().
class State extends Expr:
	var run: Run                   ## databáze by tu tvořila kruh: drží triggery a ty svůj plán
	var property: String

	func eval(rt: Runtime) -> Variant:
		rt.tick()
		return run.get(property)


## RAISE uvnitř triggeru. IGNORE se zachytí tam, kde se trigger spouští.
class Raise extends Expr:
	const IGNORE := "RAISE(IGNORE)"
	var ignore: bool
	var message: String

	func eval(rt: Runtime) -> Variant:
		if ignore:
			rt.throw_error(IGNORE, "", "")
		else:
			rt.abort(message, message)
		return null
