extends RefCounted
## Průchody hodnotami, které vznikají za běhu: hráčovy iterátory s next(), generátory a řetězy jako it.map(…).take(3).

const V := preload("res://scripts/systems/lang/js_values.gd")


## Objekt s metodou next() podle protokolu Symbol.iterator.
class Walker extends V.Cursor:
	var step: Variant
	var last: Variant = null        ## hodnota u done: true
	var finished := false

	func clear() -> void:
		super()
		step = null
		last = null

	func _init(rt, iterator: V.JsObject) -> void:
		super(iterator, "values")
		step = rt.get_member(iterator, "next")

	func next(rt) -> bool:
		return not finished and send(rt, "next", [])

	## Zavolá next, return nebo throw a rozebere { value, done }.
	func send(rt, method: String, args: Array) -> bool:
		var function: Variant = step if method == "next" else rt.get_member(source, method)
		if not function is V.JsFunction:
			rt.throw_js("TypeError", "%s is not a function" % rt.inspect(function), "Iterátor nemá metodu %s." % method, "The iterator has no method %s." % method,
				"[Symbol.iterator]() má vrátit objekt s metodou next().", "[Symbol.iterator]() should return an object with a method next().")
			return false
		var out: Variant = rt.call_function(function, source, args)
		finished = true
		if rt._failed:
			return false
		if not out is V.JsObject:
			rt.throw_js("TypeError", "Iterator result %s is not an object" % rt.to_text(out), "Metoda next() má vrátit objekt { value, done }, vrátila %s." % rt.inspect(out),
				"next() should return an object { value, done }, it returned %s." % rt.inspect(out))
			return false
		finished = rt.truthy(rt.get_member(out, "done"))
		var value: Variant = rt.get_member(out, "value") if not rt._failed else null
		if finished:
			last = value
		else:
			current = value
		return not finished and not rt._failed

	func close(rt) -> void:
		if finished:
			return
		finished = true
		var method: Variant = rt.get_member(source, "return")
		if rt._failed or method == null or method is Vector2i:
			return
		if method is V.JsFunction:
			var out: Variant = rt.call_function(method, source, [])
			if not rt._failed and not out is V.JsObject:
				rt.throw_js("TypeError", "%s is not an object" % rt.to_text(out), "Metoda return() iterátoru má vrátit objekt.", "The method return() of an iterator should return an object.")


class Generator extends V.Cursor:
	var flow: V.Flow
	var last: Variant = null        ## hodnota z return

	func clear() -> void:
		super()
		last = null
		flow = null

	func _init(body: V.Flow) -> void:
		super(null, "values")
		flow = body

	func next(rt) -> bool:
		return send(rt, V.Resume.NEXT, null)

	func send(rt, how: int, value: Variant) -> bool:
		var out: Variant = rt.resume_flow(flow, how, value)
		last = out if flow.done else null
		current = null if flow.done else out
		return not flow.done and not rt._failed

	func close(rt) -> void:
		if not flow.done:
			send(rt, V.Resume.RETURN, null)


## Líné metody iterátorů: map, filter, take, drop a flatMap.
class Pipe extends V.Cursor:
	var function: V.JsFunction
	var left := 0                   ## kolik hodnot ještě projde (take) nebo vypadne (drop)
	var at := 0
	var inner: V.Cursor
	var over := false

	func clear() -> void:
		super()
		function = null
		inner = null

	func _init(from: V.Cursor, how: String, change: Variant, count := 0) -> void:
		super(from, how)
		function = change
		left = count

	func next(rt) -> bool:
		while not over and rt.tick():
			if inner != null:
				if inner.next(rt):
					current = inner.current
					return true
				inner = null
				continue
			if mode == "take":
				if left <= 0:
					close(rt)
					break
				left -= 1
			if not source.next(rt):
				break
			var value: Variant = source.current
			if mode == "drop" and left > 0:
				left -= 1
				continue
			if function != null:
				var out: Variant = rt.call_function(function, null, [value, float(at)])
				at += 1
				if rt._failed:
					rt.close_quietly(source)
					break
				if mode == "filter":
					if not rt.truthy(out):
						continue
				elif mode == "flatMap":
					inner = rt.iterate(out) if not out is String else null
					if out is String:
						rt.throw_js("TypeError", "%s is not an object" % out, "flatMap iterátoru čeká pole nebo jiný iterátor.", "flatMap of an iterator expects an array or another iterator.")
					if rt._failed:
						break
					continue
				else:
					value = out
			current = value
			return true
		over = true
		return false

	func close(rt) -> void:
		if not over:
			over = true
			source.close(rt)
