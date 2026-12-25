extends RefCounted
## Metody console. Výpisy chyb a varování jdou do stejného výstupu jako console.log.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Json := preload("res://scripts/systems/lang/js_json.gd")
const Library := preload("res://scripts/systems/lang/js_library.gd")


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


# ---------------------------------------------------------------- výpis

static func console_log(rt, _this: Variant, args: Array) -> Variant:
	var parts := PackedStringArray()
	var at := 0
	if args.size() > 1 and args[0] is String and args[0].contains("%"):
		var used := [1]
		parts.append(_format(rt, args, used))
		at = used[0]
	for value in args.slice(at):
		parts.append(value if value is String else rt.inspect(value))
		if rt._failed:
			return null
	_write(rt, " ".join(parts))
	return null


## Uvnitř console.group je každý řádek odsazený.
static func _write(rt, text: String) -> void:
	var gap := "  ".repeat(rt._group)
	text = rt.Builtins.Texts.shown(text)
	rt.write((gap + text.replace("\n", "\n" + gap) if not gap.is_empty() else text) + "\n")


static func console_dir(rt, _this: Variant, args: Array) -> Variant:
	var levels: Variant = rt.get_member(args[1], "depth") if arg(args, 1) is V.JsObject else null
	_write(rt, rt.inspect(arg(args, 0), mini(rt.to_whole(levels, 2), 100) if not levels is Vector2i else 100))
	return null


static func console_group(rt, _this: Variant, args: Array) -> Variant:
	if not args.is_empty():
		console_log(rt, null, args)
	rt._group = mini(rt._group + 1, 100)
	return null


static func console_groupEnd(rt, _this: Variant, _args: Array) -> Variant:
	rt._group = maxi(rt._group - 1, 0)
	return null


static func console_clear(_rt, _this: Variant, _args: Array) -> Variant:
	return null


static func console_assert(rt, _this: Variant, args: Array) -> Variant:
	if rt.truthy(arg(args, 0)):
		return null
	var rest := args.slice(1)
	if rest.is_empty():
		rest = ["Assertion failed"]
	elif rest[0] is String:
		rest[0] = "Assertion failed: " + rest[0]
	else:
		rest.push_front("Assertion failed:")
	return console_log(rt, null, rest)


static func console_trace(rt, _this: Variant, args: Array) -> Variant:
	return console_log(rt, null, ["Trace:"] + args if not args.is_empty() else ["Trace"])


static func _label(rt, args: Array) -> String:
	return rt.to_text(args[0]) if arg(args, 0) != null else "default"


static func console_count(rt, _this: Variant, args: Array) -> Variant:
	var label := _label(rt, args)
	rt._counts[label] = rt._counts.get(label, 0) + 1
	_write(rt, "%s: %d" % [label, rt._counts[label]])
	return null


static func console_countReset(rt, _this: Variant, args: Array) -> Variant:
	rt._counts.erase(_label(rt, args))
	return null


static func console_time(rt, _this: Variant, args: Array) -> Variant:
	rt._clocks[_label(rt, args)] = rt.Builtins.Library.global_performance_now(rt, null, [])
	return null


static func console_timeLog(rt, _this: Variant, args: Array) -> Variant:
	var label := _label(rt, args)
	if rt._clocks.has(label):
		var passed: float = rt.Builtins.Library.global_performance_now(rt, null, []) - rt._clocks[label]
		console_log(rt, null, ["%s: %sms" % [label, V.Num.to_text(snappedf(passed, 0.001))]] + args.slice(1))
	return null


static func console_timeEnd(rt, _this: Variant, args: Array) -> Variant:
	console_timeLog(rt, null, args.slice(0, 1))
	rt._clocks.erase(_label(rt, args))
	return null


# ---------------------------------------------------------------- console.table

static func console_table(rt, _this: Variant, args: Array) -> Variant:
	var data: Variant = arg(args, 0)
	if not data is V.JsObject or data is V.JsFunction:
		return console_log(rt, null, [data])
	if arg(args, 1) != null and not args[1] is V.JsArray:
		rt.throw_js("TypeError", "The \"properties\" argument must be an instance of Array.", "Druhá hodnota u console.table je pole se jmény sloupců.",
			"The second value of console.table is an array of column names.")
		return null
	var head := []
	var rows := []
	if data is V.JsMap:
		var pairs: bool = data.kind == "Map"
		head = ["(iteration index)", "Key", "Values"] if pairs else ["(iteration index)", "Values"]
		for key in data.entries:
			if not rt.tick():
				return null
			rows.append([str(rows.size()), rt.Inspect.cell(rt, key)] + ([rt.Inspect.cell(rt, data.entries[key])] if pairs else []))
	else:
		_read_table(rt, data, arg(args, 1), head, rows)
	if rt.charge(head.size() * rows.size() * 16):
		_write(rt, _draw_table(rt, head, rows))
	return null


static func _read_table(rt, data: V.JsObject, only: Variant, head: Array, rows: Array) -> void:
	var columns: V.JsObject = rt.new_object()      # klíče se tak seřadí jako v objektu
	var chosen: Array = rt.iterate_all(only).map(func(key): return rt.to_key(key)) if only is V.JsArray else []
	for key in chosen:
		columns.props[key] = true
	var plain := false
	var names: Array = rt.own_keys(data)
	for name in names:
		var item: Variant = rt.get_member(data, name)
		if item is V.JsObject and only == null:
			for key in rt.own_keys(item):
				columns.props[key] = true
		plain = plain or not item is V.JsObject
	var keys: Array = rt.own_keys(columns)
	head.append_array(["(index)"] + keys + (["Values"] if plain else []))
	if not rt.fits_items(head.size() * names.size()):
		return
	for name in names:
		var item: Variant = rt.get_member(data, name)
		var row := [name]
		for key in keys:
			row.append(rt.Inspect.cell(rt, rt.get_member(item, key)) if item is V.JsObject and rt.has_own(item, key) else "")
		if plain:
			row.append(rt.Inspect.cell(rt, item) if not item is V.JsObject else "")
		rows.append(row)
		if rt._failed or not rt.tick():
			return


static func _draw_table(rt, head: Array, rows: Array) -> String:
	var widths := head.map(func(text): return rt.Inspect.width(text))
	for row in rows:
		for i in row.size():
			widths[i] = maxi(widths[i], rt.Inspect.width(row[i]))
	var bars := widths.map(func(width): return "─".repeat(width + 2))
	var lines := ["┌" + "┬".join(bars) + "┐", _draw_row(rt, head, widths), "├" + "┼".join(bars) + "┤"]
	for row in rows:
		lines.append(_draw_row(rt, row, widths))
	lines.append("└" + "┴".join(bars) + "┘")
	return "\n".join(lines)


static func _draw_row(rt, row: Array, widths: Array) -> String:
	var cells := range(row.size()).map(func(i): return row[i] + " ".repeat(widths[i] - rt.Inspect.width(row[i])))
	return "│ " + " │ ".join(cells) + " │"


# ---------------------------------------------------------------- zástupné znaky


## Zástupné znaky v prvním textu console.log: %s, %d, %i, %f, %j, %O, %c a %%. used[0] je počet použitých argumentů.
static func _format(rt, args: Array, used: Array) -> String:
	var text: String = args[0]
	var out := PackedStringArray()
	var done := 0
	var at := text.find("%")
	while at >= 0 and rt.charge(32):
		var mark := text.substr(at + 1, 1)
		if not mark in ["s", "d", "i", "f", "j", "o", "O", "c", "%"] or (mark != "%" and used[0] >= args.size()):
			at = text.find("%", at + 1)
			continue
		out.append(text.substr(done, at - done))
		if mark == "%":
			out.append("%")
		else:
			out.append(_format_value(rt, mark, args[used[0]]))
			used[0] += 1
		done = at + 2
		at = text.find("%", done)
	out.append(text.substr(done))
	return "".join(out)


static func _format_value(rt, mark: String, value: Variant) -> String:
	match mark:
		"c":
			return ""
		"j":
			var text: Variant = Json.stringify(rt, [value])
			return text if text != null else "undefined"
		"O":
			return rt.inspect(value)
		"o":
			if not value is Object:
				return rt.inspect(value)
			rt.abort("%o v console.log neumím.", "%o in console.log is not supported.", "Napiš %O.", "Write %O.")
			return ""
		"d":
			if value is StringName or value is PackedInt32Array:
				return rt.inspect(value) if value is PackedInt32Array else "NaN"
			return rt.inspect(NAN if value is Object else rt.to_number(value))
		"i":
			if value is StringName or value is PackedInt32Array:
				return rt.inspect(value) if value is PackedInt32Array else "NaN"
			return rt.inspect(NAN if value is Object else Library.global_parseInt(rt, null, [value]))
		"f":
			return rt.inspect(Library.global_parseFloat(rt, null, [value]))
	if value is float or value is PackedInt32Array:
		return rt.inspect(value)
	if value is V.JsObject and not value is V.JsFunction and not rt.is_error(value):
		# Objekt bez vlastní metody toString se vypíše jako jindy, jen mělčeji.
		var own: Variant = rt.get_member(value, "toString")
		if not own is V.JsFunction or own.node == null:
			return rt.inspect(value, 0)
	return rt.to_text(value) if not value is StringName else rt.symbol_text(value)
