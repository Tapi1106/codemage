extends "res://scripts/systems/lang/typed_printer.gd"
## Knihovní kolekce C# a Javy a jejich iterátory.

enum {HASH, SLOTS, INSERTED, SORTED}        ## pořadí slovníku: Java HashMap, C# Dictionary, LinkedHashMap, TreeMap


class Entry extends V.Thing:
	var key: Variant
	var value: Variant
	var id: Variant                 ## klíč, podle kterého se hledá
	var gone := false
	var at := 0
	var ahead := 0                  ## Java: záporné pořadí položky vložené na začátek přihrádky

	func drop() -> void:
		key = null
		value = null
		id = null


## Vnitřek slovníku a množiny. Sdílejí ho i pohledy (keySet, values, unmodifiableMap).
class Table extends RefCounted:
	var rows := {}                  ## id -> Entry
	var order: Array = []           ## seřazené položky, u C# i s dírami po smazaných
	var free: Array = []
	var mode := HASH
	var cmp: Variant = null         ## porovnávač TreeMap a SortedDictionary
	var same: Variant = null        ## IEqualityComparer
	var twins := {}
	var version := 0
	var cap := 16
	var heads := 0
	var loose := false              ## klíče nemají pevný hash, zůstává pořadí vložení
	var owner: WeakRef = null
	var by_use := false             ## LinkedHashMap podle posledního použití
	var known: Variant = null       ## položky v pořadí průchodu

	func size() -> int:
		return order.size() if mode == SORTED else rows.size()

	func id_of(rt, k: Variant) -> Variant:
		return rt.key_of(k) if same == null else rt.key_by(self, k)

	func find(rt, k: Variant) -> Entry:
		if mode == SORTED:
			var at := search(rt, k)
			return order[at] if at >= 0 else null
		var e: Entry = rows.get(id_of(rt, k))
		if by_use and e != null:
			rows.erase(e.id)
			rows[e.id] = e
			changed()
		return e

	## Místo klíče v seřazených položkách, nebo -(kam patří) - 1.
	func search(rt, k: Variant) -> int:
		var low := 0
		var high := order.size() - 1
		if high < 0:
			rt.compare_by(cmp, k, k)
		while low <= high and not rt._failed:
			var middle := (low + high) >> 1
			var c: int = rt.compare_by(cmp, order[middle].key, k)
			if c < 0:
				low = middle + 1
			elif c > 0:
				high = middle - 1
			else:
				return middle
		return -low - 1

	func changed() -> void:
		version += 1
		known = null

	## Uloží hodnotu a vrátí původní položku, nebo null, když klíč ve slovníku nebyl.
	func put(rt, k: Variant, v: Variant, grow := true) -> Entry:
		if not rt.reserve(1):
			return null
		var e := Entry.new()
		e.key = k
		e.value = v
		rt._heap.append(e)
		if mode == SORTED:
			var at := search(rt, k)
			if rt._failed:
				return null
			if at >= 0:
				return replace(rt, order[at], e)
			order.insert(-at - 1, e)
			changed()
			return null
		var id: Variant = id_of(rt, k)
		if rt._failed:
			return null
		var old: Entry = rows.get(id)
		if old != null:
			return replace(rt, old, e)
		e.id = id
		rows[id] = e
		if mode == SLOTS:
			if free.is_empty():
				e.at = order.size()
				order.append(e)
			else:
				e.at = free.pop_back()
				order[e.at] = e
		elif mode == HASH:
			while grow and rows.size() * 4 > cap * 3:
				cap *= 2
			if not grow:
				heads += 1
				e.ahead = -heads
			loose = loose or rt.has_loose_hash(k)
		changed()
		return null

	## compute, computeIfAbsent a merge v Javě zvětšují tabulku až před dalším vložením a novou položku dávají v přihrádce první.
	func widen(size := -1) -> void:
		while mode == HASH and maxi(rows.size(), size) * 4 > cap * 3:
			cap *= 2
			known = null

	## Java hodnotu přepíše, C# položku vymění, protože KeyValuePair je kopie.
	func replace(rt, old: Entry, e: Entry) -> Entry:
		if rt.java:
			e.key = old.key
			var v: Variant = old.value
			old.value = e.value
			e.value = v
			if by_use:
				find(rt, old.key)
			return e
		e.key = old.key
		e.id = old.id
		e.at = old.at
		if mode == SORTED:
			order[order.find(old)] = e
		else:
			rows[old.id] = e
			order[old.at] = e
		known = null
		return old

	func erase(rt, k: Variant) -> Entry:
		if mode == SORTED:
			var at := search(rt, k) if not order.is_empty() else -1
			if at < 0:
				return null
			var hit: Entry = order[at]
			hit.gone = true
			order.remove_at(at)
			changed()
			return hit
		var e: Entry = rows.get(id_of(rt, k))
		if e == null:
			return null
		e.gone = true
		rows.erase(e.id)
		if mode == SLOTS:
			order[e.at] = null
			free.append(e.at)
			known = null
			return e
		changed()
		return e

	func clear() -> void:
		for e: Entry in rows.values() if mode != SORTED else order:
			e.gone = true
		rows = {}
		order = []
		free = []
		twins = {}
		if mode == SLOTS:
			known = null
		else:
			changed()

	## Položky v pořadí, v jakém je prochází skutečný jazyk. Pole se nesmí měnit.
	func list(rt) -> Array:
		if known != null:
			return known
		match mode:
			SORTED:
				known = order.duplicate()
			SLOTS:
				known = order.filter(func(e): return e != null) if not free.is_empty() else order.duplicate()
			INSERTED:
				known = rows.values()
			_:
				known = rows.values() if loose else by_buckets(rt)
		return known

	func by_buckets(rt) -> Array:
		var all := rows.values()
		var places := []
		for i in all.size():
			var h: int = rt.hash_of(all[i].key) & 4294967295
			places.append(((h ^ (h >> 16)) & (cap - 1)) << 43 | (all[i].ahead + 524288) << 23 | i)
		places.sort()
		return places.map(func(p): return all[p & 8388607])


class MapOf extends V.Thing:
	var m: Table
	var ro := false

	## Vlastní třída hráče nad mapou: přepsané metody se volají na ní.
	func belong(to: WeakRef) -> void:
		m.owner = to

	func drop() -> void:
		if m != null:
			m.rows = {}
			m.order = []
			m.known = null
			m.twins = {}
			m.cmp = null
			m.same = null


## Množina, i pohled na klíče slovníku.
class Bag extends V.Thing:
	var m: Table
	var ro := false
	var keys := false               ## pohled na klíče: přidávat nejde

	func drop() -> void:
		if m != null:
			m.rows = {}
			m.order = []
			m.known = null
			m.twins = {}
			m.cmp = null
			m.same = null


## Pohled na hodnoty nebo dvojice slovníku.
class View extends V.Thing:
	var m: Table
	var entries := false
	var ro := false


class Heap extends V.Lst:
	var cmp: Variant = null
	var ranks: Array = []           ## priority prvků u C#

	func drop() -> void:
		a = []
		ranks = []
		cmp = null


## Skupina z GroupBy.
class Group extends V.Lst:
	var key: Variant = null


## Zásobník C# se prochází od vrcholu.
class Pile extends V.Lst:
	pass


## Část seznamu Javy (subList): změny se propíšou do původního.
class Part extends V.Lst:
	var home: V.Lst
	var from := 0
	var count := 0

	func sync() -> void:
		home.a.assign(home.a.slice(0, from) + a + home.a.slice(from + count))
		count = a.size()
		home.version += 1
		if home.has_method("sync"):          # „home is Part“ by drželo skript v paměti
			home.sync()


## Spojový seznam C#.
class Links extends V.Thing:
	var first: Link = null
	var last: Link = null
	var count := 0
	var version := 0

	func drop() -> void:
		var n := first
		while n != null:
			var next := n.next
			n.next = null
			n.prev = null
			n.home = null
			n = next
		first = null
		last = null


class Link extends V.Thing:
	var value: Variant
	var next: Link = null
	var prev: Link = null
	var home: Links = null


class Comparer extends V.Thing:
	var kind := ""                  ## "", ordinal, ignore, culture
	var f: Variant = null

	func drop() -> void:
		f = null


# ---------------------------------------------------------------- iterátory

class ArrayIter extends Iter:
	var a: Array
	var i := 0

	func move(rt) -> bool:
		if i >= a.size() or not rt.spend():
			return false
		cur = a[i]
		i += 1
		return true

	func drop() -> void:
		a = []
		cur = null


class ListIter extends Iter:
	var list: V.Lst
	var i := 0
	var last := -1
	var version := 0

	func move(rt) -> bool:
		if rt.java and i == list.a.size() or not rt.spend():
			return false
		if version != list.version:
			rt.changed_inside()
			return false
		if i >= list.a.size():
			return false
		last = i if not list is Pile else list.a.size() - 1 - i
		cur = list.a[last]
		i += 1
		return true

	func has(_rt) -> bool:
		return i != list.a.size()

	func next(rt) -> Variant:
		if not has(rt):
			rt.no_element()
		return cur if move(rt) else null

	func remove(rt) -> void:
		if list.ro > 0:
			rt.read_only_error()
			return
		if last < 0:
			rt.fail("IllegalStateException", null, "remove patří až za next.", "remove belongs after next.")
			return
		if version != list.version:
			rt.changed_inside()
			return
		if list.ro > 0:
			rt.read_only_error()
			return
		list.a.remove_at(last)
		if list is Part:
			list.sync()
		if last < i:
			i -= 1
		last = -1
		list.version += 1
		version = list.version

	func drop() -> void:
		cur = null


## Průchod slovníkem: what 0 klíče, 1 hodnoty, 2 dvojice.
class TableIter extends Iter:
	var m: Table
	var a: Array
	var i := 0
	var what := 0
	var version := 0
	var last: Entry = null

	func move(rt) -> bool:
		if rt.java and i >= a.size() or not rt.spend():
			return false
		if version != m.version:
			rt.changed_inside()
			return false
		while i < a.size() and a[i].gone:
			i += 1
		if i >= a.size():
			return false
		last = a[i]
		cur = last.key if what == 0 else (last.value if what == 1 else last)
		i += 1
		return true

	func remove(rt) -> void:
		if last == null:
			rt.fail("IllegalStateException", null, "remove patří až za next.", "remove belongs after next.")
			return
		if version != m.version:
			rt.changed_inside()
			return
		m.erase(rt, last.key)
		last = null
		version = m.version

	func drop() -> void:
		a = []
		last = null
		cur = null


class LinkIter extends Iter:
	var list: Links
	var at: Link = null
	var version := 0

	func move(rt) -> bool:
		if not rt.spend():
			return false
		if version != list.version:
			rt.changed_inside()
			return false
		if at == null:
			return false
		cur = at.value
		at = at.next
		return true

	func drop() -> void:
		at = null
		cur = null


## Iterátor, který si napsal hráč.
class ObjIter extends Iter:
	var o: Variant

	func move(rt) -> bool:
		if not rt.spend():
			return false
		if rt.java:
			if rt.call_library_named("Iterator", "hasNext", o) != true or rt._failed:
				return false
			cur = rt.call_library_named("Iterator", "next", o)
		else:
			if rt.call_library_named("IEnumerator", "MoveNext", o) != true or rt._failed:
				return false
			cur = rt.current_of(o)
		return not rt._failed

	func close(rt) -> void:
		if not rt.java and o is V.Obj and rt.L.as_super(o.t, rt.L.info("IDisposable")) != null:
			rt.dispose(o)

	func drop() -> void:
		o = null
