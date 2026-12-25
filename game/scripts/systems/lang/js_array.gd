extends RefCounted
## Metody polí. Metody s funkcí (map, filter, forEach…) počítají jako cyklus, aby hra poznala kouzlo, které míří na víc
## nepřátel.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")

const METHODS := {"at": 1, "copyWithin": 2, "toLocaleString": 0, "concat": 1, "entries": 0, "every": 1, "fill": 1, "filter": 1, "find": 1, "findIndex": 1, "findLast": 1,
	"findLastIndex": 1, "flat": 0, "flatMap": 1, "forEach": 1, "includes": 1, "indexOf": 1, "join": 1, "keys": 0, "lastIndexOf": 1,
	"map": 1, "pop": 0, "push": 1, "reduce": 1, "reduceRight": 1, "reverse": 0, "shift": 0, "slice": 2, "some": 1, "sort": 1, "splice": 2,
	"toReversed": 0, "toSorted": 1, "toSpliced": 2, "toString": 0, "unshift": 1, "values": 0, "with": 2}


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


static func is_hole(value: Variant) -> bool:
	return value is Vector2i and value == V.HOLE


## Nové pole pro výsledek. U potomka třídy Array je to zase potomek; vytvoří ho jeho konstruktor s délkou size.
static func _same_class(rt, list: V.JsArray, items: Array, size: int) -> Variant:
	if is_same(list.proto, rt.Builtins.ARRAY) or rt._failed:
		return rt.new_array(items)
	var cls: Variant = rt.get_member(list, "constructor")
	return fill_new(rt, cls, items, [float(size)]) if cls is V.JsFunction and cls.class_node != null else rt.new_array(items)


## Potomek třídy Array s danými prvky.
static func fill_new(rt, cls: V.JsFunction, items: Array, args: Array) -> Variant:
	var out: Variant = rt.construct(cls, args, cls)
	if out is V.JsArray and not rt._failed:
		out.items = items + out.items.slice(items.size())
	return out if not rt._failed else null


## Zavolá funkci pro každý prvek od začátku nebo od konce. step dostane (výsledek, prvek, pozice) a vrátí true, když má skončit.
## with_holes projde i vynechaná místa.
static func _each(rt, list: V.JsArray, args: Array, with_holes: bool, step: Callable, backwards := false) -> void:
	var function: Variant = arg(args, 0)
	if not rt.need_function(function) or rt._failed:
		return
	var receiver: Variant = arg(args, 1)
	var count := list.items.size()
	rt.enter_loop()
	for n in count:
		var i := count - 1 - n if backwards else n
		# Funkce smí pole měnit, proto se velikost hlídá v každém průchodu.
		var missing := i >= list.items.size() or is_hole(list.items[i])
		if missing and not with_holes:
			if not rt.tick():
				break
			continue
		var item: Variant = null if missing else list.items[i]
		var before: int = rt._stats.actions
		var out: Variant = rt.call_function(function, receiver, [item, float(i), list])
		rt.loop_pass(before)
		if rt._failed or not rt.tick() or step.call(out, item, i):
			break
	rt.leave_loop()


static func at(rt, list: V.JsArray, args: Array) -> Variant:
	var position: int = rt.to_whole(arg(args, 0))
	if position < 0:
		position += list.items.size()
	return rt.item_at(list.items, position) if position >= 0 else null


static func concat(rt, list: V.JsArray, args: Array) -> Variant:
	var out := list.items.duplicate()
	rt.charge(args.size() * 2)
	for value in args:
		if value is V.JsArray and value.kind == "Array":
			out.append_array(value.items)
		else:
			out.append(value)
		if not rt.fits_items(out.size()):
			return null
	rt.charge(out.size())
	return _same_class(rt, list, out, 0)


static func _iterator(rt, list: V.JsArray, mode: String) -> V.JsIterator:
	return rt.Builtins.new_iterator(rt, "Array Iterator", list, mode)


static func entries(rt, list: V.JsArray, _args: Array) -> Variant:
	return _iterator(rt, list, "entries")


static func keys(rt, list: V.JsArray, _args: Array) -> Variant:
	return _iterator(rt, list, "keys")


static func values(rt, list: V.JsArray, _args: Array) -> Variant:
	return _iterator(rt, list, "values")


static func every(rt, list: V.JsArray, args: Array) -> Variant:
	var state := [true]
	_each(rt, list, args, false, func(out, _item, _i):
		state[0] = rt.truthy(out)
		return not state[0])
	return state[0]


static func some(rt, list: V.JsArray, args: Array) -> Variant:
	var state := [false]
	_each(rt, list, args, false, func(out, _item, _i):
		state[0] = rt.truthy(out)
		return state[0])
	return state[0]


static func _search(rt, list: V.JsArray, args: Array, backwards: bool) -> Array:
	var state := [null, -1.0]
	_each(rt, list, args, true, func(out, item, i):
		if not rt.truthy(out):
			return false
		state[0] = item
		state[1] = float(i)
		return true, backwards)
	return state


static func find(rt, list: V.JsArray, args: Array) -> Variant:
	return _search(rt, list, args, false)[0]


static func findIndex(rt, list: V.JsArray, args: Array) -> Variant:
	return _search(rt, list, args, false)[1]


static func findLast(rt, list: V.JsArray, args: Array) -> Variant:
	return _search(rt, list, args, true)[0]


static func findLastIndex(rt, list: V.JsArray, args: Array) -> Variant:
	return _search(rt, list, args, true)[1]


static func filter(rt, list: V.JsArray, args: Array) -> Variant:
	var found := []
	_each(rt, list, args, false, func(out, item, _i):
		if rt.truthy(out):
			found.append(item)
		return false)
	return _same_class(rt, list, found, 0)


static func forEach(rt, list: V.JsArray, args: Array) -> Variant:
	_each(rt, list, args, false, func(_out, _item, _i): return false)
	return null


static func map(rt, list: V.JsArray, args: Array) -> Variant:
	var made := []
	rt.charge(list.items.size())
	made.resize(list.items.size())
	made.fill(V.HOLE)
	_each(rt, list, args, false, func(out, _item, i):
		made[i] = out
		return false)
	return _same_class(rt, list, made, made.size())


static func flatMap(rt, list: V.JsArray, args: Array) -> Variant:
	var made := []
	_each(rt, list, args, false, func(out, _item, _i):
		if out is V.JsArray:
			if rt.charge(out.items.size() * 2):
				made.append_array(out.items.filter(func(item): return not is_hole(item)))
		else:
			made.append(out)
		return not rt.fits_items(made.size()))
	return _same_class(rt, list, made, 0)


static func flat(rt, list: V.JsArray, args: Array) -> Variant:
	var out := []
	_flatten(rt, list.items, rt.to_whole(arg(args, 0), 1), out)
	return _same_class(rt, list, out, 0)


static func _flatten(rt, items: Array, depth: int, out: Array) -> void:
	if not rt.enter_structure():
		rt.leave_structure()
		return
	for item in items:
		if item is V.JsArray and depth > 0:
			rt.nested(4, _flatten.bind(rt, item.items, depth - 1, out))
		elif not is_hole(item):
			out.append(item)
		if not rt.tick() or not rt.fits_items(out.size()):
			break
	rt.leave_structure()


static func _reduce(rt, list: V.JsArray, args: Array, backwards: bool) -> Variant:
	if not rt.need_function(arg(args, 0)):
		return null
	var count := list.items.size()
	var total: Variant = arg(args, 1)
	var started := args.size() > 1
	rt.enter_loop()
	for n in count:
		var i := count - 1 - n if backwards else n
		# Funkce smí pole měnit; smazané a vynechané prvky se přeskočí.
		if i < list.items.size() and not is_hole(list.items[i]):
			if started:
				var before: int = rt._stats.actions
				total = rt.call_function(args[0], null, [total, list.items[i], float(i), list])
				rt.loop_pass(before)
			else:
				total = list.items[i]
				started = true
		if rt._failed or not rt.tick():
			break
	rt.leave_loop()
	if not started:
		rt.throw_js("TypeError", "Reduce of empty array with no initial value", "reduce na prázdném poli nemá čím začít.", "reduce has nothing to start with on an empty array.",
			"Přidej počáteční hodnotu, třeba reduce((a, b) => a + b, 0).", "Add a starting value, for example reduce((a, b) => a + b, 0).")
	return total


static func reduce(rt, list: V.JsArray, args: Array) -> Variant:
	return _reduce(rt, list, args, false)


static func reduceRight(rt, list: V.JsArray, args: Array) -> Variant:
	return _reduce(rt, list, args, true)


## Hledání prochází prvky po jednom a dlouhé texty stejné délky porovnává celé.
static func _charge_search(rt, list: V.JsArray, wanted: Variant) -> bool:
	return rt.charge(list.items.size() * 2) and (not wanted is String or rt.charge_text(list.items.size() * wanted.length()))


static func includes(rt, list: V.JsArray, args: Array) -> Variant:
	var wanted: Variant = arg(args, 0)
	if not _charge_search(rt, list, wanted):
		return null
	for i in range(Texts.bound(rt, arg(args, 1), list.items.size(), 0), list.items.size()):
		var item: Variant = rt.item_at(list.items, i)
		if rt.same(item, wanted) or (item is float and wanted is float and is_nan(item) and is_nan(wanted)):
			return true
	return false


static func indexOf(rt, list: V.JsArray, args: Array) -> Variant:
	var wanted: Variant = arg(args, 0)
	if not _charge_search(rt, list, wanted):
		return null
	for i in range(Texts.bound(rt, arg(args, 1), list.items.size(), 0), list.items.size()):
		if not is_hole(list.items[i]) and rt.same(list.items[i], wanted):
			return float(i)
	return -1.0


static func lastIndexOf(rt, list: V.JsArray, args: Array) -> Variant:
	var wanted: Variant = arg(args, 0)
	if not _charge_search(rt, list, wanted):
		return null
	var size := list.items.size()
	var from: int = rt.to_whole(args[1]) if args.size() > 1 else size - 1
	for i in range(mini(from + size if from < 0 else from, size - 1), -1, -1):
		if not is_hole(list.items[i]) and rt.same(list.items[i], wanted):
			return float(i)
	return -1.0


static func join(rt, list: V.JsArray, args: Array) -> Variant:
	var gap: String = "," if arg(args, 0) == null else rt.to_text(args[0])
	return _join(rt, list, gap, func(item: Variant) -> String:
		return rt.to_text(item) if not item is Object else (rt.nested(8, rt.to_text.bind(item)) if rt.tick() else ""))


## Pole, které obsahuje samo sebe, se podruhé vypíše jako prázdný text.
static func _join(rt, list: V.JsArray, gap: String, change: Callable) -> Variant:
	if rt._joining.has(list) or not rt.charge(list.items.size() * 2):
		return ""
	rt._joining[list] = true
	var parts := PackedStringArray()
	var total := 0
	if rt.enter_structure():
		for item in list.items:
			parts.append("" if item == null or item is Vector2i else change.call(item))
			total += parts[-1].length() + gap.length()
			if rt._failed or total > rt.MAX_TEXT + gap.length():
				break
	rt.leave_structure()
	rt._joining.erase(list)
	rt.charge(total >> 2)
	var out := gap.join(parts) if not rt._failed else ""
	return Texts.mend(rt, out) if rt.fits_text(out) else null


static func toString(rt, list: V.JsArray, _args: Array) -> Variant:
	return join(rt, list, [])


static func toLocaleString(rt, list: V.JsArray, args: Array) -> Variant:
	return _join(rt, list, ",", func(item: Variant) -> String:
		var shown: Variant = rt.get_member(item, "toLocaleString") if rt.tick() else null
		return rt.to_text(rt.call_function(shown, item, args)) if shown is V.JsFunction else "")


static func copyWithin(rt, list: V.JsArray, args: Array) -> Variant:
	if not _open(rt, list, "copyWithin", "Cannot assign to read only property '0' of object '[object Array]'"):
		return null
	var size := list.items.size()
	var to := Texts.bound(rt, arg(args, 0), size, 0)
	var part := list.items.slice(Texts.bound(rt, arg(args, 1), size, 0), Texts.bound(rt, arg(args, 2), size, size))
	rt.charge(part.size() * 2)
	for i in mini(part.size(), size - to):
		list.items[to + i] = part[i]
	return list


## Zmrazené pole nejde měnit. Vrací true, když se smí pokračovat.
static func _open(rt, list: V.JsArray, what: String, message: String) -> bool:
	if not list.frozen and (not list.closed or what in ["sort", "reverse", "fill", "copyWithin"] or (not list.sealed and what in ["pop", "shift"])):
		return true
	rt.throw_js("TypeError", message, "Pole je zmrazené, %s ho nemůže změnit." % what, "The array is frozen, %s cannot change it." % what,
		"Vytvoř změněnou kopii: [...pole].", "Make a changed copy: [...list].")
	return false


static func push(rt, list: V.JsArray, args: Array) -> Variant:
	if _open(rt, list, "push", "Cannot add property %d, object is not extensible" % list.items.size()) and rt.fits_items(list.items.size() + args.size()):
		list.items.append_array(args)
	return float(list.items.size())


static func unshift(rt, list: V.JsArray, args: Array) -> Variant:
	if _open(rt, list, "unshift", "Cannot add property %d, object is not extensible" % list.items.size()) and rt.fits_items(list.items.size() + args.size()):
		rt.charge(list.items.size())
		list.items = args.duplicate() + list.items
	return float(list.items.size())


static func pop(rt, list: V.JsArray, _args: Array) -> Variant:
	if not _open(rt, list, "pop", "Cannot delete property '%d' of [object Array]" % (list.items.size() - 1)) or list.items.is_empty():
		return null
	var out: Variant = list.items.pop_back()
	return null if is_hole(out) else out


static func shift(rt, list: V.JsArray, _args: Array) -> Variant:
	if not _open(rt, list, "shift", "Cannot remove array elements from a frozen array") or list.items.is_empty():
		return null
	rt.charge(list.items.size())
	var out: Variant = list.items.pop_front()
	return null if is_hole(out) else out


static func slice(rt, list: V.JsArray, args: Array) -> Variant:
	var size := list.items.size()
	var from := Texts.bound(rt, arg(args, 0), size, 0)
	var to := Texts.bound(rt, arg(args, 1), size, size)
	rt.charge(maxi(to - from, 0))
	return _same_class(rt, list, list.items.slice(from, to) if to > from else [], maxi(to - from, 0))


static func splice(rt, list: V.JsArray, args: Array) -> Variant:
	if not _open(rt, list, "splice", "Cannot add/remove sealed array elements"):
		return null
	var size := list.items.size()
	var from := Texts.bound(rt, arg(args, 0), size, 0)
	var count := clampi(rt.to_whole(args[1]), 0, size - from) if args.size() > 1 else (size - from if args.size() == 1 else 0)
	if not rt.fits_items(size - count + maxi(args.size() - 2, 0)):
		return null
	rt.charge(size)
	var removed := list.items.slice(from, from + count)
	list.items = list.items.slice(0, from) + args.slice(2) + list.items.slice(from + count)
	return _same_class(rt, list, removed, count)


static func reverse(rt, list: V.JsArray, _args: Array) -> Variant:
	if _open(rt, list, "reverse", "Cannot assign to read only property '0' of object '[object Array]'"):
		rt.charge(list.items.size())
		list.items.reverse()
	return list


static func fill(rt, list: V.JsArray, args: Array) -> Variant:
	if not _open(rt, list, "fill", "Cannot modify frozen array elements"):
		return null
	var size := list.items.size()
	var value: Variant = arg(args, 0)
	rt.charge(size)
	for i in range(Texts.bound(rt, arg(args, 1), size, 0), Texts.bound(rt, arg(args, 2), size, size)):
		list.items[i] = value
	return list


static func _plain_copy(rt, list: V.JsArray) -> V.JsArray:
	return rt.new_array(rt.iterate_all(list))


static func toReversed(rt, list: V.JsArray, args: Array) -> Variant:
	return reverse(rt, _plain_copy(rt, list), args)


static func toSpliced(rt, list: V.JsArray, args: Array) -> Variant:
	var copy := _plain_copy(rt, list)
	splice(rt, copy, args)
	return copy


static func toSorted(rt, list: V.JsArray, args: Array) -> Variant:
	return sort(rt, _plain_copy(rt, list), args)


## pole.with(pozice, hodnota)
static func with_item(rt, list: V.JsArray, args: Array) -> Variant:
	var position: int = rt.to_whole(arg(args, 0))
	var at_index := position + list.items.size() if position < 0 else position
	if at_index < 0 or at_index >= list.items.size():
		rt.throw_js("RangeError", "Invalid index : %s" % rt.to_text(arg(args, 0)), "Pole nemá pozici %d." % position, "The array has no position %d." % position)
		return null
	var copy := _plain_copy(rt, list)
	copy.items[at_index] = arg(args, 1)
	return copy


## Změna array.length zkrátí pole, nebo ho doplní vynechanými místy.
static func set_length(rt, list: V.JsArray, value: Variant) -> void:
	var size: float = rt.to_number(value)
	if not _open(rt, list, "length", "Cannot assign to read only property 'length' of object '[object Array]'") or not valid_length(rt, size):
		return
	var before := list.items.size()
	# Zkrácení musí všechny prvky uvolnit, prodloužení je vyplnit.
	rt.charge(absi(int(size) - before) * 2)
	list.items.resize(int(size))
	for i in range(before, int(size)):
		list.items[i] = V.HOLE


static func valid_length(rt, size: float) -> bool:
	if size < 0 or size != floorf(size) or size > 4294967295.0:
		rt.throw_js("RangeError", "Invalid array length", "Délka pole musí být celé nezáporné číslo.", "The array length must be a whole number, zero or more.")
		return false
	return rt.fits_items(int(minf(size, 1e9)))


# ---------------------------------------------------------------- řazení

static func sort(rt, list: V.JsArray, args: Array) -> Variant:
	var compare: Variant = arg(args, 0)
	if compare != null and not compare is V.JsFunction:
		rt.throw_js("TypeError", "The comparison function must be either a function or undefined: " + rt.inspect(compare), "sort čeká funkci (a, b) => a - b, nebo nic.", "sort expects a function (a, b) => a - b, or nothing.")
		return null
	if not _open(rt, list, "sort", "Cannot assign to read only property '0' of object '[object Array]'"):
		return null
	var items := []
	var empty := 0
	var holes := 0
	for item in list.items:
		if is_hole(item):
			holes += 1
		elif item == null:
			empty += 1
		else:
			items.append(item)
	rt.charge(list.items.size() * 2)
	var size := list.items.size()
	if compare == null:
		items = _sort_as_text(rt, items)
	else:
		_sort_runs(rt, items, func(a, b):
			var order: float = rt.to_number(rt.call_function(compare, null, [a, b]))
			rt.tick()
			return 0.0 if is_nan(order) else order)
	if rt._failed:
		return null
	for i in empty:
		items.append(null)
	for i in holes:
		items.append(V.HOLE)
	# Co porovnávací funkce mezitím přidala na konec pole, tam zůstane.
	list.items = items + list.items.slice(size)
	return list


## Výchozí sort řadí podle textu, takže 10 je před 9. Každý text se porovná asi tolikrát, kolik bitů má počet prvků.
static func _sort_as_text(rt, items: Array) -> Array:
	var pairs := []
	var letters := 0
	var bits := 1
	while items.size() >> bits > 0:
		bits += 1
	for item in items:
		if not item is String:
			letters = -1
			break
		letters += item.length()
	if letters >= 0:
		if not rt.charge(items.size() * bits) or not rt.charge_text(letters * bits):
			return []
		if is_same(Texts.sortable(rt, items), items):
			items.sort()
			return items
	letters = 0
	rt.charge(items.size() * 16)
	for i in items.size():
		pairs.append([rt.to_text(items[i]), i])
		letters += pairs[-1][0].length()
		if rt._failed or not rt.tick():
			return []
	if not rt.charge_text(letters * bits):
		return []
	var texts := Texts.sortable(rt, pairs.map(func(pair): return pair[0]))
	for i in pairs.size():
		pairs[i][0] = texts[i]
	pairs.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	return pairs.map(func(pair): return items[pair[1]])


## Stejný postup jako V8 (TimSort): i špatná porovnávací funkce, třeba a > b, tak dá stejné pořadí jako v Node.
static func _sort_runs(rt, items: Array, compare: Callable) -> void:
	var size := items.size()
	var shortest := size
	var odd := 0
	while shortest >= 64:
		odd |= shortest & 1
		shortest >>= 1
	shortest += odd
	var runs := []
	var from := 0
	while from < size and not rt._failed:
		var count := _run_length(items, from, compare)
		if count < shortest:
			var wanted := mini(shortest, size - from)
			_insert_sorted(rt, items, from, from + count, from + wanted, compare)
			count = wanted
		runs.append([from, count])
		from += count
		_merge_waiting(rt, items, runs, compare, false)
	_merge_waiting(rt, items, runs, compare, true)


## Délka už seřazeného úseku; klesající úsek rovnou otočí.
static func _run_length(items: Array, from: int, compare: Callable) -> int:
	var at_index := from + 1
	if at_index >= items.size():
		return 1
	var falling: bool = compare.call(items[at_index], items[from]) < 0.0
	at_index += 1
	while at_index < items.size() and (compare.call(items[at_index], items[at_index - 1]) < 0.0) == falling:
		at_index += 1
	if falling:
		var run := items.slice(from, at_index)
		run.reverse()
		for i in run.size():
			items[from + i] = run[i]
	return at_index - from


static func _insert_sorted(rt, items: Array, from: int, start: int, to: int, compare: Callable) -> void:
	for i in range(start, to):
		var item: Variant = items[i]
		var low := from
		var high := i
		while low < high:
			var middle := low + (high - low) / 2
			if compare.call(item, items[middle]) < 0.0:
				high = middle
			else:
				low = middle + 1
		if rt._failed:
			return
		items.remove_at(i)
		items.insert(low, item)


static func _merge_waiting(rt, items: Array, runs: Array, compare: Callable, all: bool) -> void:
	while runs.size() > 1 and not rt._failed:
		var n := runs.size() - 2
		if all:
			if n > 0 and runs[n - 1][1] < runs[n + 1][1]:
				n -= 1
		elif (n > 0 and runs[n - 1][1] <= runs[n][1] + runs[n + 1][1]) or (n > 1 and runs[n - 2][1] <= runs[n - 1][1] + runs[n][1]):
			if runs[n - 1][1] < runs[n + 1][1]:
				n -= 1
		elif runs[n][1] > runs[n + 1][1]:
			return
		var left := items.slice(runs[n][0], runs[n][0] + runs[n][1])
		var right := items.slice(runs[n + 1][0], runs[n + 1][0] + runs[n + 1][1])
		var to: int = runs[n][0]
		var i := 0
		var j := 0
		while i < left.size() or j < right.size():
			if j < right.size() and (i >= left.size() or compare.call(right[j], left[i]) < 0.0):
				items[to] = right[j]
				j += 1
			else:
				items[to] = left[i]
				i += 1
			to += 1
			if rt._failed:
				return
		runs[n][1] += runs[n + 1][1]
		runs.remove_at(n + 1)
