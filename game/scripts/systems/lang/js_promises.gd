extends "res://scripts/systems/lang/js_members.gd"
## Sliby, async funkce, generátory a fronta událostí. Pořadí mikroúloh odpovídá specifikaci, takže se výpisy prolínají
## stejně jako v Node. Čas se nečeká, časovače jen určují pořadí.

enum { CALL, REACTION, ADOPT, PROCEED }

var _microtasks: Array = []         ## [druh, …], viz _run_microtask
var _next_microtask := 0
var _timers: Array = []             ## [čas v ms, pořadí, funkce, argumenty, objekt pro clearTimeout, perioda nebo 0]
var _now := 0
var _queued := 0
var _rejected: Array = []           ## odmítnuté sliby, na které zatím nikdo nečeká


# ---------------------------------------------------------------- fronta událostí

func add_microtask(job: Array) -> void:
	_microtasks.append(job)
	if _microtasks.size() - _next_microtask > MAX_ITEMS:
		fits_items(MAX_ITEMS + 1)


func add_timer(function: V.JsFunction, delay: int, args: Array, period := 0) -> V.JsObject:
	var out := new_object()
	out.kind = "Timeout"
	out.proto = Builtins.TIMEOUT
	if fits_items(_timers.size() + 1):
		_timers.append([_now + delay, _queued, function, args, out, period])
		_queued += 1
	return out


func drop_timer(which: Variant) -> void:
	if which is V.JsObject and charge(_timers.size()):
		_timers = _timers.filter(func(timer): return not is_same(timer[4], which))


## Nejdřív mikroúlohy v pořadí zařazení, pak časovač s nejbližším časem.
func _drain() -> void:
	while tick():
		if _next_microtask < _microtasks.size():
			var job: Array = _microtasks[_next_microtask]
			_microtasks[_next_microtask] = null
			_next_microtask += 1
			_run_microtask(job)
			continue
		_microtasks.clear()
		_next_microtask = 0
		if not _rejected.is_empty():
			_report_rejection()
			continue
		if _timers.is_empty():
			_steps -= 1
			break
		charge(_timers.size())
		var next: Array = _timers[0]
		for timer in _timers:
			if timer[0] < next[0] or (timer[0] == next[0] and timer[1] < next[1]):
				next = timer
		_now = maxi(next[0], _now)
		if next[5] > 0:
			next[0] = _now + next[5]
		else:
			_timers.erase(next)
		call_function(next[2], next[4], next[3])
		next[1] = _queued   # interval se zařadí znovu až po svém běhu, za časovače, které v něm vznikly
		_queued += 1


func _run_microtask(job: Array) -> void:
	match job[0]:
		CALL:
			call_function(job[1], null, job[2])
		PROCEED:
			job[1].call(job[2], job[3])
		ADOPT:
			var settle := _resolvers(job[1])
			call_function(job[3], job[2], settle)
			if _failed and catch_error():
				call_function(settle[1], null, [_thrown])
		REACTION:
			_react(job[1], job[2], job[3])


## Odmítnutý slib bez catch ukončí program, stejně jako v Node.
func _report_rejection() -> void:
	var promise: V.JsPromise = _rejected.pop_front()
	if promise.handled:
		return
	_line = promise.line
	throw_value(promise.result)
	_unplaced = false
	if _failed:
		_error.hint = say("Slib skončil chybou a nikdo ji nezachytil. Přidej .catch(…), nebo await uvnitř try.",
			"A promise failed and nobody handled the error. Add .catch(…), or use await inside try.")


# ---------------------------------------------------------------- sliby

func new_promise() -> V.JsPromise:
	var out := V.JsPromise.new(Builtins.PROMISE)
	_heap.append(out)
	return out


## Funkce vytvořená knihovnou za běhu. data dostane za argumenty.
func new_native(name: String, function: Callable, data: Array, arity := 0) -> V.JsFunction:
	var out := V.JsFunction.new(null)
	out.kind = "Function"
	out.name = name
	out.arity = arity
	out.data = data
	out.native = function.bind(data)
	_heap.append(out)
	return out


## Dvojice [resolve, reject]; platí jen první zavolání jedné z nich.
func _resolvers(promise: V.JsPromise) -> Array:
	var used := [false]
	return [new_native("", _settle_once, [promise, used, true], 1), new_native("", _settle_once, [promise, used, false], 1)]


static func _settle_once(rt, _this: Variant, args: Array, data: Array) -> Variant:
	if data.is_empty() or data[1][0]:
		return null
	data[1][0] = true
	var value: Variant = args[0] if not args.is_empty() else null
	if data[2]:
		rt.resolve_promise(data[0], value)
	else:
		rt.reject_promise(data[0], value)
	return null


func resolve_promise(promise: V.JsPromise, value: Variant) -> void:
	if value is V.JsObject:
		if is_same(value, promise):
			reject_promise(promise, new_error("TypeError", "Chaining cycle detected for promise #<Promise>"))
			return
		var then: Variant = get_member(value, "then")
		if _failed:
			if catch_error():
				reject_promise(promise, _thrown)
			return
		if then is V.JsFunction:
			add_microtask([ADOPT, promise, value, then])
			return
	_settle(promise, V.JsPromise.DONE, value)


func reject_promise(promise: V.JsPromise, reason: Variant, line := 0) -> void:
	promise.line = line if line > 0 else _line
	if not promise.handled:
		_rejected.append(promise)
	_settle(promise, V.JsPromise.REJECTED, reason)


func _settle(promise: V.JsPromise, state: int, value: Variant) -> void:
	promise.state = state
	promise.result = value
	for reaction in promise.reactions:
		add_microtask([REACTION, reaction, state, value])
	promise.reactions = []


## reaction je [při splnění, při odmítnutí, slib s výsledkem]. Místo funkce smí být Callable(jak pokračovat, hodnota).
func react_to(promise: V.JsPromise, reaction: Array) -> void:
	promise.handled = true
	if promise.state == V.JsPromise.WAITING:
		promise.reactions.append(reaction)
	else:
		add_microtask([REACTION, reaction, promise.state, promise.result])


func _react(reaction: Array, state: int, value: Variant) -> void:
	var handler: Variant = reaction[0 if state == V.JsPromise.DONE else 1]
	var target: V.JsPromise = reaction[2]
	if handler is Callable:
		handler.call(V.Resume.NEXT if state == V.JsPromise.DONE else V.Resume.THROW, value)
		return
	var out: Variant = value
	var line := 0
	if handler is V.JsFunction:
		out = call_function(handler, null, [value])
		state = V.JsPromise.DONE
		if _failed:
			line = _error.get("line", _line)
			if not catch_error():
				return
			state = V.JsPromise.REJECTED
			out = _thrown
	if target == null:
		return
	if state == V.JsPromise.DONE:
		resolve_promise(target, out)
	else:
		reject_promise(target, out, line)


func then(promise: V.JsPromise, on_done: Variant, on_fail: Variant) -> V.JsPromise:
	var out := new_promise()
	react_to(promise, [on_done, on_fail, out])
	return out


## Slib z libovolné hodnoty; hotový slib vrátí beze změny.
func promise_of(value: Variant) -> V.JsPromise:
	if value is V.JsPromise:
		return value
	var out := new_promise()
	resolve_promise(out, value)
	return out


## Po dokončení hodnoty zavolá go(jak pokračovat, hodnota).
func when_settled(value: Variant, go: Callable) -> void:
	var promise := promise_of(value)
	if not _failed:
		react_to(promise, [go, go, null])


# ---------------------------------------------------------------- async funkce a generátory

func _start_special(function: V.JsFunction, scope: V.Scope) -> Variant:
	var node: Defs.FunctionNode = function.node
	if node.is_async and not node.is_generator:
		return _start_async(node, scope)
	if _failed:
		return null
	if not scope.kept:
		scope.kept = true
		_heap.append(scope)
	var flow := new_flow(node.label, node.body_height + 7, _run_body.bind(node, scope))
	var proto := prototype_of(function)
	if node.is_async:
		var out := V.JsAsyncGenerator.new(proto)
		out.flow = flow
		_heap.append(out)
		return out
	var made := V.JsIterator.new(proto)
	made.kind = "Generator"
	made.cursor = Iterators.Generator.new(flow)
	_heap.append(made)
	return made


func _run_body(node: Defs.FunctionNode, scope: V.Scope) -> Variant:
	if _failed:
		return null
	if node.expression != null:
		return node.expression.eval(self, scope)
	if St.Statement.run_list(self, node.body, scope) != St.RETURN:
		return null
	var out: Variant = _return_value
	_return_value = null
	return out


func _start_async(node: Defs.FunctionNode, scope: V.Scope) -> Variant:
	var promise := new_promise()
	if _failed:
		_finish_async(promise, null)
	elif not node.pauses:
		_finish_async(promise, _run_body(node, scope))
	else:
		if not scope.kept:
			scope.kept = true
			_heap.append(scope)
		_proceed(V.Resume.NEXT, null, new_flow(node.label, node.body_height + 7, _run_body.bind(node, scope)), promise)
	return promise


func _finish_async(promise: V.JsPromise, value: Variant) -> void:
	var line: int = _error.get("line", _line)
	if not _failed:
		resolve_promise(promise, value)
	elif catch_error():
		reject_promise(promise, _thrown, line)


func _proceed(how: int, value: Variant, flow: V.Flow, promise: V.JsPromise) -> void:
	var out: Variant = resume_flow(flow, how, value)
	while not flow.done and not _failed:
		when_settled(out, _proceed.bind(flow, promise))
		if not _failed or not catch_error():
			return
		out = resume_flow(flow, V.Resume.THROW, _thrown)
	_finish_async(promise, out)


## await: pozastaví funkci, dokud slib neskončí.
func wait_for(value: Variant) -> Variant:
	return pause(value, true)


# ---------------------------------------------------------------- async generátory

func ask_generator(generator: V.JsAsyncGenerator, how: int, value: Variant) -> V.JsPromise:
	var out := new_promise()
	generator.requests.append([how, value, out])
	if not generator.busy:
		_serve(generator)
	return out


func _result(value: Variant, done: bool) -> V.JsObject:
	var out := new_object()
	out.props = {"value": value, "done": done}
	return out


func _serve(generator: V.JsAsyncGenerator) -> void:
	while not generator.requests.is_empty() and not _failed:
		var request: Array = generator.requests[0]
		var flow := generator.flow
		if not flow.started and request[0] != V.Resume.NEXT:
			flow.done = true
		if flow.done:
			if request[0] == V.Resume.RETURN:
				generator.busy = true
				when_settled(request[1], _answer_return.bind(generator))
				if _failed and catch_error():
					_answer_return(V.Resume.THROW, _thrown, generator)
				return
			generator.requests.pop_front()
			if request[0] == V.Resume.THROW:
				reject_promise(request[2], request[1])
			else:
				resolve_promise(request[2], _result(null, true))
			continue
		generator.busy = true
		if not _advance(request[0], request[1], generator):
			return
		generator.busy = false


func _answer_return(how: int, value: Variant, generator: V.JsAsyncGenerator) -> void:
	var request: Array = generator.requests.pop_front()
	if how == V.Resume.THROW:
		reject_promise(request[2], value)
	else:
		resolve_promise(request[2], _result(value, true))
	generator.busy = false
	_serve(generator)


## Pustí tělo dál. Vrací true, když vyřídilo první žádost, false, když čeká na slib.
func _advance(how: int, value: Variant, generator: V.JsAsyncGenerator) -> bool:
	var flow := generator.flow
	var out: Variant = resume_flow(flow, how, value)
	while flow.awaiting and not flow.done and not _failed:
		when_settled(out, _advance_later.bind(generator))
		if not _failed or not catch_error():
			return false
		out = resume_flow(flow, V.Resume.THROW, _thrown)
	var broken := _failed
	var line: int = _error.get("line", _line)
	if _failed and not catch_error():
		return false
	var request: Array = generator.requests.pop_front()
	if broken:
		reject_promise(request[2], _thrown, line)
	else:
		resolve_promise(request[2], _result(out, flow.done))
	return true


func _advance_later(how: int, value: Variant, generator: V.JsAsyncGenerator) -> void:
	if _advance(how, value, generator):
		generator.busy = false
		_serve(generator)


## Hodnota za yield v async generátoru: před předáním i po return() se na ni čeká.
func yield_async(value: Variant) -> Variant:
	var ready: Variant = wait_for(value)
	if _failed:
		return null
	var sent: Variant = pause(ready, false)
	if _failed and _exception == V.RETURNING:
		clear_failure()
		var flow := _flow
		var final: Variant = wait_for(flow.returning)
		if not _failed:
			flow.returning = final
			_failed = true
			_exception = V.RETURNING
	return sent


# ---------------------------------------------------------------- for await a yield*

## Průchod pro for await. Obyčejný iterátor se obalí tak, že se na každou hodnotu čeká.
func iterate_async(value: Variant, text: String) -> AsyncWalker:
	var make: Variant = get_member(value, V.ASYNC_ITERATOR) if value is V.JsObject else null
	var out := AsyncWalker.new()
	if make is V.JsFunction:
		var iterator: Variant = call_function(make, value, [])
		if _failed:
			return null
		if not iterator is V.JsObject:
			throw_js("TypeError", "Result of the Symbol.asyncIterator method is not an object", "Metoda [Symbol.asyncIterator]() má vrátit objekt s metodou next().",
				"[Symbol.asyncIterator]() should return an object with a method next().")
			return null
		out.iterator = iterator
	else:
		out.inner = iterate(value, text)
		if out.inner == null and _thrown is V.JsObject and _thrown.hidden != null and str(_thrown.hidden.get("message", "")).ends_with("is not iterable"):
			_thrown.hidden["message"] = str(_thrown.hidden["message"]).replace("is not iterable", "is not async iterable")
	return out if not _failed else null


class AsyncWalker extends V.Cursor:
	var iterator: V.JsObject        ## hráčův async iterátor nebo async generátor
	var inner: V.Cursor             ## jinak obyčejný průchod
	var last: Variant = null
	var finished := false

	func clear() -> void:
		super()
		iterator = null
		inner = null
		last = null

	func _init() -> void:
		super(null, "values")

	func next(rt) -> bool:
		return send(rt, V.Resume.NEXT, null)

	func send(rt, how: int, value: Variant) -> bool:
		if inner != null:
			return _send_plain(rt, how, value)
		var name: String = ["next", "throw", "return"][how]
		var method: Variant = rt.get_member(iterator, name)
		if rt._failed:
			return false
		if not method is V.JsFunction:
			if how == V.Resume.RETURN:
				finished = true
				last = value
				return false
			rt.throw_js("TypeError", "%s is not a function" % rt.inspect(method), "Iterátor nemá metodu %s." % name, "The iterator has no method %s." % name)
			return false
		var out: Variant = rt.call_function(method, iterator, [value] if how != V.Resume.NEXT or value != null else [])
		if not rt._failed:
			out = rt.wait_for(out)
		if rt._failed:
			finished = true
			return false
		if not out is V.JsObject:
			rt.throw_js("TypeError", "Iterator result %s is not an object" % rt.to_text(out), "Metoda next() má vrátit objekt { value, done }.", "next() should return an object { value, done }.")
			return false
		return _take(rt, rt.truthy(rt.get_member(out, "done")), rt.get_member(out, "value"))

	func _take(rt, done: bool, value: Variant) -> bool:
		finished = done
		if done:
			last = value
		else:
			current = value
		return not done and not rt._failed

	func _send_plain(rt, how: int, value: Variant) -> bool:
		var more := false
		if how == V.Resume.NEXT and not (value != null and inner.has_method("send")):
			more = inner.next(rt)
		else:
			more = _forward(rt, inner, how, value)
		if rt._failed:
			finished = true
			return false
		var out: Variant = inner.current if more else inner.get("last")
		# Obal obyčejného iterátoru čeká na hodnotu, a teprve pak na celý výsledek.
		var wrapped: V.JsPromise = rt.new_promise()
		var source: V.JsPromise = rt.promise_of(out)
		if rt._failed:
			return false
		rt.react_to(source, [null, null, wrapped])
		out = rt.wait_for(wrapped)
		if rt._failed:
			finished = true
			return false
		return _take(rt, not more, out)

	static func _forward(rt, cursor: V.Cursor, how: int, value: Variant) -> bool:
		if cursor is Iterators.Generator:
			return cursor.send(rt, how, value)
		if cursor is Iterators.Walker:
			return cursor.send(rt, ["next", "throw", "return"][how], [value])
		cursor.set("last", value)
		return false

	func close(rt) -> void:
		if finished:
			return
		finished = true
		if inner != null:
			inner.close(rt)
			if not rt._failed:
				rt.wait_for(null)
			return
		var method: Variant = rt.get_member(iterator, "return")
		if method is V.JsFunction and not rt._failed:
			var out: Variant = rt.call_function(method, iterator, [])
			if not rt._failed:
				rt.wait_for(out)


## yield* předává hodnoty i next(x), throw a return vnitřnímu průchodu. Vrací jeho návratovou hodnotu.
func delegate(value: Variant, text: String, asynchronous: bool) -> Variant:
	var cursor: V.Cursor = iterate_async(value, text) if asynchronous else iterate(value, text)
	if cursor == null:
		return null
	var how := V.Resume.NEXT
	var sent: Variant = null
	while tick():
		var more := false
		if cursor is Iterators.Generator or cursor is AsyncWalker:
			more = cursor.send(self, how, sent)
		elif cursor is Iterators.Walker:
			if how == V.Resume.NEXT or get_member(cursor.source, "throw" if how == V.Resume.THROW else "return") is V.JsFunction:
				more = cursor.send(self, ["next", "throw", "return"][how], [sent])
			elif how == V.Resume.THROW:
				cursor.close(self)
				throw_js("TypeError", "The iterator does not provide a 'throw' method", "Iterátor nemá metodu throw.", "The iterator has no method throw.")
		elif how == V.Resume.NEXT:
			more = cursor.next(self)
		elif how == V.Resume.THROW:
			throw_js("TypeError", "The iterator does not provide a 'throw' method", "Iterátor nemá metodu throw.", "The iterator has no method throw.")
		if _failed:
			return null
		if not more:
			var last: Variant = cursor.get("last")
			if how == V.Resume.RETURN:
				_flow.returning = last if last != null or cursor is Iterators.Generator else sent
				_failed = true
				_exception = V.RETURNING
				return null
			return last
		sent = pause(cursor.current, false)
		how = V.Resume.NEXT
		if _failed:
			if _exception == V.RETURNING:
				how = V.Resume.RETURN
				sent = _flow.returning
				clear_failure()
			elif catch_error():
				how = V.Resume.THROW
				sent = _thrown
			else:
				return null
	return null
