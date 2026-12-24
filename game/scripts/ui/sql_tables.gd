class_name SqlTables
extends RefCounted
## Tabulky úkolů v SQL jako BBCode: podoba dat v zadání a řádky výsledku testu.

const MAX_ROWS := 8
const HEADER := "#d9c39a"
const BORDER := "#b79b6c"


## Tabulky, se kterými úkol začíná (první viditelný test nebo tabulky ukázky). Prázdný text = úkol je nemá.
static func of_quest(q: Dictionary) -> String:
	var tables: Dictionary = q.get("tables", {})
	if tables.is_empty():
		for test in q.get("tests", []):
			if test.get("visible", true) and test.has("tables"):
				tables = test.tables
				break
	return view(tables)


static func view(tables: Dictionary) -> String:
	var out: PackedStringArray = []
	for name in tables:
		out.append("[b]%s[/b]\n%s" % [_text(name), rows(tables[name].columns, tables[name].rows)])
	return "\n".join(out)


static func rows(columns: Array, values: Array) -> String:
	var cs := Loc.language == "cs"
	if values.is_empty() and columns.is_empty():
		return "[i]%s[/i]" % ("žádný řádek" if cs else "no rows")
	var width := maxi(columns.size(), values[0].size() if not values.is_empty() else 0)
	var out := "[table=%d]" % width
	for i in columns.size():
		out += _cell("[b]%s[/b]" % _text(columns[i]), HEADER)
	for row in values.slice(0, MAX_ROWS):
		for i in width:
			out += _cell(value(row[i]) if i < row.size() else "")
	out += "[/table]"
	if values.is_empty():
		out += "\n[i]%s[/i]" % ("žádný řádek" if cs else "no rows")
	elif values.size() > MAX_ROWS:
		out += "\n[i]%s[/i]" % (("a dalších %d řádků" if cs else "and %d more rows") % (values.size() - MAX_ROWS))
	return out


static func value(v: Variant) -> String:
	if v == null:
		return "[i]NULL[/i]"
	if v is float and is_equal_approx(v, roundf(v)) and absf(v) < 1e9:
		return str(int(v))
	return _text(v)


static func _cell(content: String, background := "") -> String:
	var fill := " bg=%s" % background if background != "" else ""
	return "[cell border=%s%s padding=8,2,8,2]%s[/cell]" % [BORDER, fill, content]


static func _text(v: Variant) -> String:
	return str(v).replace("[", "[lb]")
