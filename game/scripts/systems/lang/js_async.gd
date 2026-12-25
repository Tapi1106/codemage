extends RefCounted
## Promise, časovače a metody async generátorů. Samotná fronta událostí je v js_promises.gd.

const V := preload("res://scripts/systems/lang/js_values.gd")


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


static func _need_callback(rt, function: Variant) -> bool:
	if function is V.JsFunction:
		return true
	var shown := "undefined"
	if function is Vector2i:
		shown = "null"
	elif function is Object:
		shown = "an instance of " + (rt.Inspect.class_name_of(rt, function) if function is V.JsObject else "Object")
	elif function != null:
		shown = "type %s (%s)" % [rt.type_name(function), rt.inspect(function)]
	rt.throw_js("TypeError", "The \"callback\" argument must be of type function. Received " + shown, "Tady měla být funkce, která se má zavolat později.", "A function to call later was expected here.",
		"Předej jméno funkce bez závorek, nebo napiš () => ….", "Pass the function name without brackets, or write () => ….")
	return false


static func global_setTimeout(rt, _this: Variant, args: Array) -> Variant:
	if not _need_callback(rt, arg(args, 0)):
		return null
	return rt.add_timer(args[0], _delay(rt, args), args.slice(2))


static func _delay(rt, args: Array) -> int:
	var delay: float = rt.to_number(arg(args, 1))
	return int(delay) if delay >= 1.0 and delay <= 2147483647.0 else 1


## Opakuje se, dokud ho program nezruší; jinak ho zastaví limit kroků.
static func global_setInterval(rt, _this: Variant, args: Array) -> Variant:
	if not _need_callback(rt, arg(args, 0)):
		return null
	var delay := _delay(rt, args)
	return rt.add_timer(args[0], delay, args.slice(2), delay)


static func global_setImmediate(rt, _this: Variant, args: Array) -> Variant:
	return rt.add_timer(args[0], 0, args.slice(1)) if _need_callback(rt, arg(args, 0)) else null


static func global_clearInterval(rt, this: Variant, args: Array) -> Variant:
	return global_clearTimeout(rt, this, args)


static func global_clearImmediate(rt, this: Variant, args: Array) -> Variant:
	return global_clearTimeout(rt, this, args)


static func timeout_self(_rt, this: Variant, _args: Array) -> Variant:
	return this


static func global_clearTimeout(rt, _this: Variant, args: Array) -> Variant:
	rt.drop_timer(arg(args, 0))
	return null


static func global_queueMicrotask(rt, _this: Variant, args: Array) -> Variant:
	if _need_callback(rt, arg(args, 0)):
		rt.add_microtask([rt.CALL, args[0], []])
	return null


# ---------------------------------------------------------------- Promise

static func build(rt, args: Array, proto: V.JsObject) -> Variant:
	if not arg(args, 0) is V.JsFunction:
		rt.throw_js("TypeError", "Promise resolver %s is not a function" % (rt.to_text(arg(args, 0)) if not arg(args, 0) is Object else "#<Object>"), "new Promise čeká funkci (resolve, reject) => { … }.",
			"new Promise expects a function (resolve, reject) => { … }.")
		return null
	var out: V.JsPromise = rt.new_promise()
	out.proto = proto
	var settle: Array = rt._resolvers(out)
	rt.call_function(args[0], null, settle)
	if rt._failed:
		var line: int = rt._error.get("line", rt._line)
		if not rt.catch_error():
			return null
		var reason: Variant = rt._thrown
		rt.call_function(settle[1], null, [reason])
		out.line = line
	return out


static func promise_then(rt, this: V.JsPromise, args: Array) -> Variant:
	return rt.then(this, _handler(arg(args, 0)), _handler(arg(args, 1)))


static func _handler(value: Variant) -> Variant:
	return value if value is V.JsFunction else null


static func promise_catch(rt, this: V.JsPromise, args: Array) -> Variant:
	return rt.then(this, null, _handler(arg(args, 0)))


static func promise_finally(rt, this: V.JsPromise, args: Array) -> Variant:
	if not arg(args, 0) is V.JsFunction:
		return rt.then(this, null, null)
	return rt.then(this, rt.new_native("", _after_finally, [args[0], true], 1), rt.new_native("", _after_finally, [args[0], false], 1))


## Po bloku finally se vrací původní výsledek, pokud v něm nevznikla chyba.
static func _after_finally(rt, _this: Variant, args: Array, data: Array) -> Variant:
	var out: Variant = rt.call_function(data[0], null, [])
	var waited: V.JsPromise = rt.promise_of(out) if not rt._failed else null
	return rt.then(waited, rt.new_native("", _pass_on, [arg(args, 0), data[1]]), null) if not rt._failed else null


static func _pass_on(rt, _this: Variant, _args: Array, data: Array) -> Variant:
	if not data[1]:
		rt.throw_value(data[0])
	return data[0]


static func promise_resolve(rt, _this: Variant, args: Array) -> Variant:
	return rt.promise_of(arg(args, 0))


static func promise_reject(rt, _this: Variant, args: Array) -> Variant:
	var out: V.JsPromise = rt.new_promise()
	rt.reject_promise(out, arg(args, 0))
	return out


static func promise_withResolvers(rt, _this: Variant, _args: Array) -> Variant:
	var made: V.JsPromise = rt.new_promise()
	var settle: Array = rt._resolvers(made)
	var out: V.JsObject = rt.new_object()
	out.props = {"promise": made, "resolve": settle[0], "reject": settle[1]}
	return out


static func promise_try(rt, _this: Variant, args: Array) -> Variant:
	var made: V.JsPromise = rt.new_promise()
	if rt.need_function(arg(args, 0)):
		rt._finish_async(made, rt.call_function(args[0], null, args.slice(1)))
	return made


## all, allSettled, any a race se liší jen tím, co udělá splněný a odmítnutý slib. state je [výsledky, kolik chybí].
static func promise_combine(rt, _this: Variant, args: Array, how: String) -> Variant:
	var out: V.JsPromise = rt.new_promise()
	var cursor: V.Cursor = rt.iterate(arg(args, 0))
	var state := [[], 1]
	while cursor != null and rt.tick() and cursor.next(rt):
		var item: V.JsPromise = rt.promise_of(cursor.current)
		if rt._failed or not rt.fits_items(state[0].size() + 1):
			break
		var go := _settled.bind(rt, how, state, state[0].size(), out)
		state[0].append(null)
		state[1] += 1
		rt.react_to(item, [go, go, null])
	if rt._failed:
		rt._finish_async(out, null)
		return out if not rt._failed else null
	state[1] -= 1
	if state[1] == 0 and how != "race":
		_finish(rt, how, state[0], out)
	return out


static func _settled(how: int, value: Variant, rt, kind: String, state: Array, at: int, out: V.JsPromise) -> void:
	var good := how == V.Resume.NEXT
	if out.state != V.JsPromise.WAITING:
		return
	if kind == "race" or (kind == "all" and not good) or (kind == "any" and good):
		if good:
			rt.resolve_promise(out, value)
		else:
			rt.reject_promise(out, value)
		return
	if kind == "allSettled":
		var about: V.JsObject = rt.new_object()
		about.props = {"status": "fulfilled", "value": value} if good else {"status": "rejected", "reason": value}
		value = about
	state[0][at] = value
	state[1] -= 1
	if state[1] == 0:
		_finish(rt, kind, state[0], out)


static func _finish(rt, kind: String, results: Array, out: V.JsPromise) -> void:
	if kind != "any":
		rt.resolve_promise(out, rt.new_array(results))
		return
	var error: V.JsObject = rt.new_error("AggregateError", "All promises were rejected")
	error.hide("errors", rt.new_array(results))
	rt.reject_promise(out, error)


# ---------------------------------------------------------------- async generátory

static func generator_ask(rt, this: V.JsAsyncGenerator, args: Array, how: int) -> Variant:
	return rt.ask_generator(this, how, arg(args, 0))
