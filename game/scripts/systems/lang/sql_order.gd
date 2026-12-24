extends RefCounted
## Sloupce výsledku a řazení řádků.

const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")


## Sloupec výsledku dotazu.
class Output extends RefCounted:
	var name: String
	var key: String
	var affinity := Values.AFF_NONE
	var coll := ""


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


## Pořadí řádků podle klíčů; stejné klíče nechá tak, jak byly.
static func indexes(keys: Array, order: Array) -> Array:
	var out: Array = range(keys.size())
	var width := order.size()
	out.sort_custom(func(a: int, b: int) -> bool:
		var left: Array = keys[a]
		var right: Array = keys[b]
		for i in width:
			var result: int = order[i].compare(left[i], right[i])
			if result != 0:
				return result < 0
		return a < b)
	return out


static func row_key(row: Array, outputs: Array) -> Array:
	var out: Array = []
	for i in row.size():
		out.append(Values.key(row[i], outputs[i].coll))
	return out
