extends "res://scripts/systems/lang/typed_iterators.gd"
## Mezikroky LINQ a proudů Javy. Každý si o další prvek řekne předchozímu, až když ho někdo chce.

const LAYER := 16              ## po kolika mezikrocích se hlídá zásobník GDScriptu
const MAX_LAYERS := 480


class Chain extends Iter:
	var src: Iter
	var f: Variant = null
	var i := 0

	func close(rt) -> void:
		if src != null:
			src.close(rt)

	func drop() -> void:
		src = null
		f = null
		cur = null


## Hlídá, aby se dlouhý řetěz mezikroků vešel na zásobník. První krok teprve otevře zdroj.
class Deep extends Chain:
	var from: Seq
	var cost := 0

	func move(rt) -> bool:
		if rt._frames + cost > rt.FRAMES and rt._frames > 0:
			return rt.on_empty_stack(func() -> Variant: return pull(rt)) == true
		rt._frames += cost
		var out := pull(rt)
		rt._frames -= cost
		return out

	func pull(rt) -> bool:
		if src == null:
			src = from.start.call(rt)
			if src == null:
				return false
		if not src.move(rt) or rt._failed:
			return false
		cur = src.cur
		return true

	func drop() -> void:
		super.drop()
		from = null


class Where extends Chain:
	var numbered := false

	func move(rt) -> bool:
		while src.move(rt):
			var ok: Variant = rt.call_fn(f, [src.cur, i] if numbered else [src.cur])
			i += 1
			if rt._failed:
				return false
			if ok == true:
				cur = src.cur
				return true
		return false


class Select extends Chain:
	var numbered := false

	func move(rt) -> bool:
		if not src.move(rt):
			return false
		cur = rt.call_fn(f, [src.cur, i] if numbered else [src.cur])
		i += 1
		return not rt._failed


class SelectMany extends Chain:
	var with: Variant = null
	var inner: Iter = null

	func move(rt) -> bool:
		while true:
			if inner != null:
				if inner.move(rt):
					cur = inner.cur if with == null else rt.call_fn(with, [src.cur, inner.cur])
					return not rt._failed
				if rt._failed:
					return false
				inner.close(rt)
				inner = null
			if not src.move(rt):
				return false
			var made: Variant = rt.call_fn(f, [src.cur])
			if rt._failed:
				return false
			if made != null or not rt.java:
				inner = rt.iterate(made)
				if inner == null:
					return false
		return false

	func close(rt) -> void:
		if inner != null:
			inner.close(rt)
		super.close(rt)

	func drop() -> void:
		super.drop()
		inner = null
		with = null


class Take extends Chain:
	func move(rt) -> bool:
		if i <= 0:
			return false
		i -= 1
		if not src.move(rt):
			return false
		cur = src.cur
		return true


class Skip extends Chain:
	func move(rt) -> bool:
		while i > 0:
			i -= 1
			if not src.move(rt):
				i = 0
				return false
		if not src.move(rt):
			return false
		cur = src.cur
		return true


class While extends Chain:
	var skip := false

	func move(rt) -> bool:
		while not done and src.move(rt):
			cur = src.cur
			if skip and i > 0:
				return true
			var ok: Variant = rt.call_fn(f, [cur])
			if rt._failed:
				return false
			if not skip:
				done = ok != true
				return not done
			if ok != true:
				i = 1
				return true
		return false


class Peek extends Chain:
	func move(rt) -> bool:
		if not src.move(rt):
			return false
		cur = src.cur
		rt.call_fn(f, [cur])
		return not rt._failed


## Pustí jen prvky, které v tabulce ještě nejsou. f je klíč, null = prvek sám.
class Fresh extends Chain:
	var seen: Table

	func move(rt) -> bool:
		while src.move(rt):
			var key: Variant = src.cur if f == null else rt.call_fn(f, [src.cur])
			if rt._failed:
				return false
			if seen.find(rt, key) == null and not rt._failed:
				seen.put(rt, key, null)
				cur = src.cur
				return true
		return false


## Pustí jen prvky, které v tabulce jsou, každý jednou.
class Common extends Chain:
	var other: Table

	func move(rt) -> bool:
		while src.move(rt):
			var key: Variant = src.cur if f == null else rt.call_fn(f, [src.cur])
			if not rt._failed and other.erase(rt, key) != null:
				cur = src.cur
				return true
		return false


## Několik zdrojů za sebou; každý se otevře, až na něj dojde řada.
class Joined extends Chain:
	var from: Array = []

	func move(rt) -> bool:
		while true:
			if src == null:
				if i >= from.size():
					return false
				src = rt.opened(from[i])
				i += 1
				if src == null:
					return false
			if src.move(rt):
				cur = src.cur
				return true
			if rt._failed:
				return false
			src.close(rt)
			src = null
		return false

	func drop() -> void:
		super.drop()
		from = []


class Zipped extends Chain:
	var other: Iter
	var pair: V.Type = null

	func move(rt) -> bool:
		if not src.move(rt) or not other.move(rt):
			return false
		if f != null:
			cur = rt.call_fn(f, [src.cur, other.cur])
			return not rt._failed
		var out := V.Tup.new()
		out.t = pair
		out.a = [src.cur, other.cur]
		cur = out
		return true

	func drop() -> void:
		super.drop()
		other = null


class Numbered extends Chain:
	var pair: V.Type = null

	func move(rt) -> bool:
		if not src.move(rt):
			return false
		var out := V.Tup.new()
		out.t = pair
		out.a = [i, src.cur]
		i += 1
		cur = out
		return true


class Chunks extends Chain:
	var pair: V.Type = null

	func move(rt) -> bool:
		var part := []
		while part.size() < i and src.move(rt):
			part.append(src.cur)
		if part.is_empty() or rt._failed or not rt.reserve(part.size()):
			return false
		cur = rt.new_array(pair, part)
		return true


## Výchozí hodnota za prázdnou posloupnost.
class OrDefault extends Chain:
	func move(rt) -> bool:
		if i < 2 and src.move(rt):
			cur = src.cur
			i = 1
			return true
		if i > 0 or rt._failed:
			return false
		i = 2
		cur = f
		return true


## Výsledek, který se musí spočítat celý najednou (řazení, seskupení). f(rt) vrátí pole.
class Later extends Iter:
	var make: Callable
	var a: Variant = null
	var i := 0

	func move(rt) -> bool:
		if a == null:
			a = make.call(rt)
		if rt._failed or a == null or i >= a.size() or not rt.spend():
			return false
		cur = a[i]
		i += 1
		return true

	func drop() -> void:
		make = Callable()
		a = null
		cur = null


class Counting extends Iter:
	var i := 0
	var left := 0

	func move(rt) -> bool:
		if left <= 0 or not rt.spend():
			return false
		cur = i
		i += 1
		left -= 1
		return true


class Repeat extends Iter:
	var x: Variant
	var left := 0

	func move(rt) -> bool:
		if left <= 0 or not rt.spend():
			return false
		cur = x
		left -= 1
		return true

	func drop() -> void:
		x = null
		cur = null


## Stream.iterate a Stream.generate.
class Endless extends Iter:
	var f: Variant
	var x: Variant
	var going := false
	var limit: Variant = null
	var made := false               ## generate: hodnoty na sobě nezávisí

	func move(rt) -> bool:
		if done or not rt.spend():
			return false
		if made:
			cur = rt.call_fn(f, [])
			return not rt._failed
		if going:
			x = rt.call_fn(f, [x])
		going = true
		cur = x
		if limit != null and not rt._failed:
			done = rt.call_fn(limit, [x]) != true
		return not done and not rt._failed

	func drop() -> void:
		f = null
		x = null
		limit = null
		cur = null


# ---------------------------------------------------------------- otevření

## VIRTUAL (typed_collections.gd)
func iterate(_source: Variant) -> Iter:
	return null


## Otevře zdroj mezikroku. Každou vrstvu dlouhého řetězu hlídá Deep.
func opened(source: Variant) -> Iter:
	if not source is Seq:
		return iterate(source)
	var out: Iter
	if source.depth % LAYER == LAYER - 1:
		out = guarded(source)
	else:
		out = source.start.call(self)
	if out != null:
		_heap.append(out)
	return out


func guarded(source: Seq) -> Iter:
	var out := Deep.new()
	out.from = source
	out.cost = 2 * mini(source.depth, LAYER) + 6
	return out


## Líná posloupnost nad zdrojem: make(rt, otevřený zdroj) připraví mezikrok.
func lazy(source: Variant, make: Callable) -> Seq:
	var start := func(rt) -> Variant:
		var from: Iter = rt.opened(source)
		if from == null:
			return null
		var out: Iter = make.call(from)
		rt._heap.append(out)
		return out
	return layered(source, new_seq(start))


func layered(source: Variant, out: Seq) -> Seq:
	out.depth = source.depth + 1 if source is Seq else 1
	if out.depth > MAX_LAYERS:
		abort("Příliš dlouhý řetězec metod.", "Too many chained operations.")
	return out


## Posloupnost z pole, které se spočítá až při průchodu: work(rt) -> Array.
func later(source: Variant, work: Callable) -> Seq:
	var start := func(rt) -> Variant:
		var out := Later.new()
		out.make = work
		rt._heap.append(out)
		return out
	return layered(source, new_seq(start))
