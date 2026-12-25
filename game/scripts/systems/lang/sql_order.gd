extends RefCounted
## Sloupce výsledku a řazení řádků.

const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")
const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")


## Sloupec výsledku dotazu.
class Output extends RefCounted:
	var name: String
	var key: String
	var affinity := Values.AFF_NONE
	var coll := ""
	var kinds := Values.ANY        ## jaké hodnoty v něm mohou být, viz Values.ANY


## Jedno pravidlo řazení: sloupec výsledku (index), nebo výraz.
class Order extends RefCounted:
	var index := -1
	var expr: Expr.Expr
	var coll := ""
	var desc := false
	var nulls_first := true

	func compare(a: Variant, b: Variant) -> int:
		if a == null or b == null:
			if a == null and b == null:
				return 0
			return -1 if (a == null) == nulls_first else 1
		var order := Values.compare(a, b, coll)
		return -order if desc else order

	func without_collation() -> Order:
		var out := Order.new()
		out.desc = desc
		out.nulls_first = nulls_first
		return out


## Pořadí řádků podle klíčů; stejné klíče nechá tak, jak byly. Prázdné pole = došly kroky.
static func indexes(rt: Runtime, keys: Array, order: Array) -> Array:
	var count := keys.size()
	var width := order.size()
	var out: Array = range(count)
	if count < 2 or width == 0:
		return out
	# Text s NOCASE a RTRIM se upraví předem, ne při každém porovnání.
	var folded: Array = order.map(func(term): return term.coll == "NOCASE" or term.coll == "RTRIM")
	var folds := folded.has(true)
	if not Errors.charge(rt, count * width * (5 if folds else 2)):
		return []
	if folds:
		keys = keys.map(func(key): return key.duplicate())
	var terms := order.duplicate()
	var longest := 0
	for i in width:
		for at in count:
			if keys[at][i] is String:
				longest = maxi(longest, keys[at][i].length())
				if folded[i]:
					keys[at][i] = Values.collate(Errors.weigh(rt, keys[at][i]), order[i].coll)
					if rt._failed:
						return []
		if folded[i]:
			terms[i] = order[i].without_collation()
	if not Errors.charge(rt, int(count * log(count) / log(2.0)) * compare_cost(width, longest)):
		return []
	out.sort_custom(func(a: int, b: int) -> bool:
		var left: Array = keys[a]
		var right: Array = keys[b]
		for i in width:
			var result: int = terms[i].compare(left[i], right[i])
			if result != 0:
				return result < 0
		return a < b)
	return out


## Cena jednoho porovnání řádků podle počtu klíčů a nejdelšího textu.
static func compare_cost(width: int, longest: int) -> int:
	@warning_ignore("integer_division")
	return 3 + width * 3 + longest / 32


static func row_key(row: Array, outputs: Array) -> Array:
	var out: Array = []
	for i in row.size():
		out.append(Values.key(row[i], outputs[i].coll))
	return out
