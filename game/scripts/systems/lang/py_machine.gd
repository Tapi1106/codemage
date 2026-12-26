extends "res://scripts/systems/lang/py_actions.gd"
## Hlavní smyčka: provádí instrukce z py_ops.gd nad rámci. Volání funkcí Pythonu jen vymění rámec, takže hloubka volání
## nezabírá zásobník GDScriptu. Časté případy (celá čísla, seznamy, atributy instancí) jsou rozepsané přímo tady,
## ostatní řeší vrstvy pod ní. Instrukce, která uspěla, skončí na continue; jinak se na konci smyčky zpracuje value:
## obyčejná hodnota se uloží do registru target, CALL spustí rámec _top a FAIL hledá except.

var _result: Variant = null         ## výsledek vnořeného běhu, který právě skončil


func _run(f: O.Frame, failing := false) -> Variant:
	if failing:
		f = _unwind(f)
		if f == null:
			return _result
	var plain_list := O.LIST
	var plain_dict := O.DICT
	var ops := f.code.ops
	var r := f.r
	var g := f.globals
	var pc := f.pc
	var target := 0
	var value: Variant = null
	_frame = f
	while true:
		var op := ops[pc]
		if op >= 256:
			op -= 256
			_steps += 1
			if _steps >= _limit:
				stop()
				f.pc = pc + 1
				f = _unwind(f)
				return _result
		if op < 16:
			if op < 8:
				if op < 4:
					if op == 0:      # MOVE
						r[ops[pc + 1]] = r[ops[pc + 2]]
						pc += 3
						continue
					elif op == 1:    # FOR
						target = ops[pc + 1]
						var at := ops[pc + 2]
						var source: Variant = r[at]
						if source is Array:
							var i: int = r[at + 1]
							if i < source.size():
								r[at + 1] = i + 1
								r[target] = source[i]
								pc += 7
							else:
								pc = ops[pc + 3]
							continue
						if source is int:
							var left: int = r[at + 1]
							if left > 0:
								r[target] = source
								r[at] = source + r[at + 2]
								r[at + 1] = left - 1
								pc += 7
							else:
								pc = ops[pc + 3]
							continue
						f.pc = pc + 4
						value = advance(source)
						if not value is Vector2i:
							r[target] = value
							pc += 7
							continue
						if value == DONE:
							pc = ops[pc + 3]
							continue
						pc += 4
					else:            # JF, JT
						value = r[ops[pc + 1]]
						if not value is bool:
							value = truth(value)
						if value is Vector2i:
							pc += 3
						else:
							if value == (op == 3):
								pc = ops[pc + 2]
							else:
								pc += 3
							continue
				elif op == 5:        # GLOAD
					var name: String = r[ops[pc + 2]]
					target = ops[pc + 1]
					pc += 3
					value = g.get(name, UNSET)
					if not value is Vector2i:
						r[target] = value
						continue
					value = builtin_name(name)
				elif op == 4:        # JUMP
					pc = ops[pc + 1]
					continue
				elif op == 6:        # GSTORE
					g[r[ops[pc + 1]]] = r[ops[pc + 2]]
					pc += 3
					continue
				else:                # CHECK
					if not r[ops[pc + 1]] is Vector2i:
						pc += 3
						continue
					target = ops[pc + 1]
					value = unset_name(f, r[ops[pc + 2]])
					pc += 3
			elif op >= 10:           # JNLT až JNNE: porovnání v podmínce
				var a: Variant = r[ops[pc + 1]]
				var b: Variant = r[ops[pc + 2]]
				var holds: Variant
				if a is int and b is int or a is float and b is float or a is String and b is String:
					match op:
						10:
							holds = a < b
						11:
							holds = a <= b
						12:
							holds = a > b
						13:
							holds = a >= b
						14:
							holds = a == b
						_:
							holds = a != b
				else:
					f.pc = pc + 4
					holds = settle(compare(op - 10, a, b))
					if not holds is bool and not holds is Vector2i:
						holds = truth(holds)
				if holds is Vector2i:
					value = holds
					pc += 4
				else:
					pc = pc + 4 if holds else ops[pc + 3]
					continue
			elif op == 8:            # CLOAD
				target = ops[pc + 1]
				value = r[ops[pc + 2]].v
				pc += 4
				if not value is Vector2i:
					r[target] = value
					continue
				value = unset_name(f, r[ops[pc - 1]])
			else:                    # CSTORE
				r[ops[pc + 1]].v = r[ops[pc + 2]]
				pc += 3
				continue
		elif op < 33:
			var a: Variant = r[ops[pc + 2]]
			var b: Variant = r[ops[pc + 3]]
			target = ops[pc + 1]
			pc += 4
			if op < 25:
				if op == 16 or op == 19:         # ADD, IADD
					if a is int and b is int:
						var sum: int = a + b
						if ((a ^ sum) & (b ^ sum)) >= 0:
							r[target] = sum
							continue
						value = N.add(self, a, b)
					elif a is float and b is float:
						r[target] = a + b
						continue
					else:
						f.pc = pc
						value = binary(0, a, b) if op == 16 else inplace(0, a, b)
				elif op == 17 or op == 20:       # SUB, ISUB
					if a is int and b is int:
						var rest: int = a - b
						if ((a ^ b) & (a ^ rest)) >= 0:
							r[target] = rest
							continue
						value = N.sub(self, a, b)
					elif a is float and b is float:
						r[target] = a - b
						continue
					else:
						f.pc = pc
						value = binary(1, a, b) if op == 17 else inplace(1, a, b)
				elif op == 18 or op == 21:       # MUL, IMUL
					if a is int and b is int:
						if a < 2147483648 and a > -2147483648 and b < 2147483648 and b > -2147483648:
							r[target] = a * b
							continue
						value = N.mul(self, a, b)
					elif a is float and b is float:
						r[target] = a * b
						continue
					else:
						f.pc = pc
						value = binary(2, a, b) if op == 18 else inplace(2, a, b)
				elif a is int and b is int and b > 0 and (op != 24 or a < 9007199254740992 and a > -9007199254740992 and b < 9007199254740992):
					if op == 22:                 # MOD
						r[target] = a % b if a >= 0 else posmod(a, b)
					elif op == 23:               # FDIV
						@warning_ignore("integer_division")
						r[target] = a / b if a >= 0 else (a + 1) / b - 1
					else:                        # DIV
						r[target] = float(a) / float(b)
					continue
				else:
					f.pc = pc
					value = binary(op - 19, a, b)
			elif op < 31:                        # LT až NE
				if a is int and b is int or a is float and b is float or a is String and b is String:
					match op:
						25:
							r[target] = a < b
						26:
							r[target] = a <= b
						27:
							r[target] = a > b
						28:
							r[target] = a >= b
						29:
							r[target] = a == b
						_:
							r[target] = a != b
					continue
				f.pc = pc
				value = compare(op - 25, a, b)
			else:                                # BINARY, INPLACE
				pc += 1
				f.pc = pc
				value = binary(ops[pc - 1], a, b) if op == 31 else inplace(ops[pc - 1], a, b)
		elif op < 39:
			if op == 33:             # INDEX
				var a: Variant = r[ops[pc + 2]]
				var b: Variant = r[ops[pc + 3]]
				target = ops[pc + 1]
				pc += 4
				if a is O.Obj:
					if b is int and a.cls == plain_list:
						var items: Array = a.a
						if b >= 0 and b < items.size():
							r[target] = items[b]
							continue
					elif a.cls == plain_dict and (b is String or b is int):
						value = a.m.get(b, UNSET)
						if not value is Vector2i:
							r[target] = value
							continue
				f.pc = pc
				value = get_item(a, b)
			elif op == 34:           # SETINDEX
				var a: Variant = r[ops[pc + 1]]
				var b: Variant = r[ops[pc + 2]]
				var c: Variant = r[ops[pc + 3]]
				pc += 4
				if a is O.Obj:
					if b is int and a.cls == plain_list:
						var items: Array = a.a
						if b >= 0 and b < items.size():
							items[b] = c
							if c is O.Obj and not a.kept:
								hold(a, c)
							continue
					elif a.cls == plain_dict and (b is String or b is int):
						a.m[b] = c
						if c is O.Obj and not a.kept:
							hold(a, c)
						continue
				f.pc = pc
				value = set_item(a, b, c)
				if not value is Vector2i:
					continue
				if value == CALL:
					target = f.code.scratch
			elif op == 35:           # ATTR
				var a: Variant = r[ops[pc + 2]]
				var name: String = r[ops[pc + 3]]
				target = ops[pc + 1]
				pc += 4
				if a is O.Obj and a.d is Dictionary:
					var type: O.Type = a.cls
					if not type.guarded and not type.data.has(name):
						value = a.d.get(name, UNSET)
						if not value is Vector2i:
							r[target] = value
							continue
				f.pc = pc
				value = attribute(a, name)
			elif op == 36:           # SETATTR
				var a: Variant = r[ops[pc + 1]]
				var name: String = r[ops[pc + 2]]
				var c: Variant = r[ops[pc + 3]]
				pc += 4
				if a is O.Obj and a.d is Dictionary:
					var type: O.Type = a.cls
					if not type.guarded and type.slots == null and not type.data.has(name):
						a.d[name] = c
						continue
				f.pc = pc
				value = set_attribute(a, name, c)
				if not value is Vector2i:
					continue
				if value == CALL:
					target = f.code.scratch
			elif op == 37:           # CALL
				var fn: Variant = r[ops[pc + 2]]
				var from := ops[pc + 3]
				var count := ops[pc + 4]
				target = ops[pc + 1]
				pc += 5
				f.pc = pc
				if fn is O.Func:
					var called: O.Code = fn.code
					if called.plain and count == called.positional and _depth < MAX_FRAMES:
						var fresh: Array = called.registers.duplicate()
						for i in count:
							fresh[i] = r[from + i]
						_depth += 1
						_steps += 1
						var active: int = fn.active + 1
						fn.active = active
						if active > _deepest:
							_deepest = active
						var next := O.Frame.new()
						next.code = called
						next.r = fresh
						next.fn = fn
						next.globals = fn.globals
						next.back = f
						next.target = target
						f = next
						ops = called.ops
						r = fresh
						g = next.globals
						pc = 0
						_frame = f
						continue
				value = enter(fn, r.slice(from, from + count))
			else:                    # CALLM
				var a: Variant = r[ops[pc + 2]]
				var name: String = r[ops[pc + 3]]
				var from := ops[pc + 4]
				var count := ops[pc + 5]
				target = ops[pc + 1]
				pc += 6
				f.pc = pc
				var found: Variant = null
				if a is O.Obj and a.d is Dictionary and not a is O.Type:
					var type: O.Type = a.cls
					found = type.cache.get(name)
					if found is O.Func and not type.guarded and not a.d.has(name):
						var called: O.Code = found.code
						if called.plain and count + 1 == called.positional and _depth < MAX_FRAMES:
							var fresh: Array = called.registers.duplicate()
							fresh[0] = a
							for i in count:
								fresh[i + 1] = r[from + i]
							_depth += 1
							_steps += 1
							var active: int = found.active + 1
							found.active = active
							if active > _deepest:
								_deepest = active
							var next := O.Frame.new()
							next.code = called
							next.r = fresh
							next.fn = found
							next.globals = found.globals
							next.back = f
							next.target = target
							f = next
							ops = called.ops
							r = fresh
							g = next.globals
							pc = 0
							_frame = f
							continue
				value = call_method(a, name, r.slice(from, from + count))
		elif op < 45:
			if op == 39:             # RETURN
				value = r[ops[pc + 1]]
				if f.plain:
					_depth -= 1
					f.fn.active -= 1
					target = f.target
					f = f.back
					ops = f.code.ops
					r = f.r
					g = f.globals
					pc = f.pc
					r[target] = value
					_frame = f
					continue
				f = _leave(f, value)
				if f == null:
					return _result
				ops = f.code.ops
				r = f.r
				g = f.globals
				pc = f.pc
				_frame = f
				continue
			elif op == 40:           # APPEND
				var list: O.List = r[ops[pc + 1]]
				var item: Variant = r[ops[pc + 2]]
				list.a.append(item)
				pc += 3
				if item is O.Obj and not list.kept:
					hold(list, item)
				continue
			elif op == 41:           # APPENDM
				var a: Variant = r[ops[pc + 2]]
				var item: Variant = r[ops[pc + 4]]
				target = ops[pc + 1]
				pc += 6
				if a is O.Obj and a.cls == plain_list:
					a.a.append(item)
					r[target] = null
					if item is O.Obj and not a.kept:
						hold(a, item)
					continue
				f.pc = pc
				value = call_method(a, "append", [item])
			elif op == 42:           # LIST
				var from := ops[pc + 2]
				r[ops[pc + 1]] = new_list(r.slice(from, from + ops[pc + 3]))
				pc += 4
				continue
			elif op == 43:           # TUPLE
				var from := ops[pc + 2]
				r[ops[pc + 1]] = new_tuple(r.slice(from, from + ops[pc + 3]))
				pc += 4
				continue
			else:                    # IS
				r[ops[pc + 1]] = same_object(r[ops[pc + 2]], r[ops[pc + 3]])
				pc += 4
				continue
		elif op < 52:
			if op == 45:             # ISNOT
				r[ops[pc + 1]] = not same_object(r[ops[pc + 2]], r[ops[pc + 3]])
				pc += 4
				continue
			elif op < 48:            # IN, NOTIN
				target = ops[pc + 1]
				f.pc = pc + 4
				value = contains(r[ops[pc + 3]], r[ops[pc + 2]])
				pc += 4
				if not value is Vector2i:
					r[target] = value == (op == 46)
					continue
			elif op == 48:           # NOT
				target = ops[pc + 1]
				value = truth(r[ops[pc + 2]])
				pc += 3
				if not value is Vector2i:
					r[target] = not value
					continue
			elif op == 49:           # YIELD
				value = r[ops[pc + 2]]
				f.pc = pc + 3
				var generator := f.generator
				generator.wanted = ops[pc + 1]
				generator.state = 1
				_depth -= 1
				if f.then.is_empty() and not f.base:
					target = f.target
					var back := f.back
					f.back = null
					f = back
					f.r[target] = value
				else:
					f = _deliver(f, value)
					if f == null:
						return _result
				ops = f.code.ops
				r = f.r
				g = f.globals
				pc = f.pc
				_frame = f
				continue
			elif op == 50:           # FORDONE
				pc += 3
				continue
			else:                    # JOIN
				var count := ops[pc + 2]
				var parts := PackedStringArray()
				for i in count:
					parts.append(r[ops[pc + 3 + i]])
				var text := "".join(parts)
				target = ops[pc + 1]
				pc += 3 + count
				if roomy_text(text.length()):
					r[target] = text
					continue
				value = FAIL
		else:
			target = ops[pc + 1]
			var length_of: int = Op.LENGTHS[op - 52]
			f.pc = pc + length_of
			value = _actions[op - 52].call(f, pc)
			pc += length_of
			if not value is Vector2i or op == 71:
				r[target] = value
				continue

		# Instrukce neskončila obyčejně.
		if value is Vector2i:
			if value == CALL:
				f.pc = pc
				_top.back = f
				_top.target = target
				f = _top
			elif value == FAIL:
				f.pc = pc
				f = _unwind(f)
				if f == null:
					return _result
			else:                    # DONE z yield from
				if ops[pc] == Op.FORDONE:
					pc = ops[pc + 2]
				continue
			ops = f.code.ops
			r = f.r
			g = f.globals
			pc = f.pc
			_frame = f
			continue
		r[target] = value
	return null


## a is b
func same_object(a: Variant, b: Variant) -> bool:
	if a is Object or b is Object or typeof(a) != typeof(b):
		return is_same(a, b)
	return a == b


## objekt.jméno(args) bez vázané metody mezi tím.
func call_method(object: Variant, name: String, args: Array) -> Variant:
	if not object is O.Type and not object is Handle and not object is O.Super and not (object is O.Obj and (object.cls.guarded or object.d is Dictionary and object.d.has(name))):
		var found: Variant = type_of(object).find(name)
		if found is O.Func:
			return _enter_function(found, [object] + args, null)
		if found is O.Native and found.owner != null:
			return call_native(found, [object] + args, null)
	var fn: Variant = attribute(object, name)
	if fn is Vector2i:
		return after(fn, func(ready: Variant) -> Variant: return enter(ready, args))
	return enter(fn, args)


# ---------------------------------------------------------------- odchod z rámce

## Funkce skončila s hodnotou. Vrátí rámec, kterým se pokračuje, nebo null, když skončil vnořený běh (_result).
func _leave(f: O.Frame, value: Variant) -> O.Frame:
	_finish(f)
	if f.code.generator:
		f.generator.result = value
		_retire(f)
		value = DONE
	elif f.made != null:
		if value != null:
			value = fail("TypeError", "__init__() should return None, not '%s'" % type_name(value))
		else:
			value = f.made
	return _deliver(f, value)


func _finish(f: O.Frame) -> void:
	_depth -= 1
	if not f.code.generator:
		f.fn.active -= 1


func _retire(f: O.Frame) -> void:
	f.generator.state = 3
	f.generator.frame = null
	f.generator.inner = null
	f.generator = null


## Dá výsledek volajícímu, předtím ho upraví funkce z defer().
func _deliver(f: O.Frame, value: Variant) -> O.Frame:
	if not f.then.is_empty():
		value = _run_stages(f, value)
		if value is Vector2i and value == CALL:
			return _top
	var back := f.back
	f.back = null
	if f.base:
		_result = value
		return null
	if value is Vector2i:
		if value == FAIL:
			return _unwind(back)
		if value == DONE and back.code.ops[back.pc] == Op.FORDONE:
			back.pc = back.code.ops[back.pc + 2]
			return back
	back.r[f.target] = value
	return back


## Provede funkce z defer(). Když některá začne další volání, vrátí CALL a rámec _top převezme místo rámce f.
func _run_stages(f: O.Frame, value: Variant) -> Variant:
	while not f.then.is_empty():
		var stage: Array = f.then.pop_front()
		if value is Vector2i and value == FAIL:
			if stage[1].is_valid() and exc != null and not _failed:
				exc.live = false
				_frame = f.back
				value = stage[1].call()
		elif stage[0].is_valid():
			_frame = f.back
			value = stage[0].call(value)
		if value is Vector2i and value == CALL:
			var next := _top
			next.then.append_array(f.then)
			next.plain = false
			next.base = f.base
			next.back = f.back
			next.target = f.target
			f.then = []
			f.back = null
			return CALL
	return value


## Najde except pro výjimku, která vznikla v instrukci před f.pc. Vrací rámec, nebo null jako _leave().
func _unwind(f: O.Frame) -> O.Frame:
	while true:
		var at := f.pc - 1
		var code := f.code
		if _failed:
			if not _place and not code.library:
				_place = true
				_error.line = code.lines[at]
				_error.file = code.file
		else:
			if not exc.live:
				exc.live = true
				_link(exc, handled(f))
			if exc.line == 0 and not code.library:
				exc.line = code.lines[at]
				exc.file = code.file
				exc.place = code
			for guard: Array in code.guards:
				if at >= guard[0] and at < guard[1]:
					exc.live = false
					_steps += 2             # chycená výjimka stojí víc než obyčejný příkaz
					f.r[guard[3]] = exc
					f.r[guard[4]] = f.handling
					f.handling = exc
					exc = null
					f.pc = guard[2]
					return f
		_finish(f)
		if f.generator != null:
			_retire(f)
			if not _failed and exc.cls.all.has(O.types.StopIteration):
				var stopped := exc
				fail("RuntimeError", "generator raised StopIteration")
				exc.cause = stopped
				exc.context = stopped
				exc.live = true
				exc.line = stopped.line
				exc.file = stopped.file
		if not f.then.is_empty() and not _failed:
			var saved: Variant = _run_stages(f, FAIL)
			if saved is Vector2i and saved == CALL:
				return _top
			if not (saved is Vector2i and saved == FAIL):
				return _deliver(f, saved)
		var back := f.back
		f.back = null
		if f.base:
			_result = FAIL
			return null
		f = back
	return null


## Nová výjimka si pamatuje tu, která se zrovna obsluhovala (__context__).
func _link(error: O.Exc, old: Variant) -> void:
	keep(error)
	if old == null or is_same(old, error):
		return
	var cursor: Variant = old if error.chained else null
	while cursor is O.Exc and cursor.context != null:
		if is_same(cursor.context, error):
			cursor.context = null
			break
		cursor = cursor.context
	old.chained = true
	error.context = old


func _count_loops() -> void:
	var count := 0
	var frame := _frame
	while frame != null:
		for loop: Array in frame.code.loops:
			count += int(frame.pc > loop[0] and frame.pc <= loop[1])
		frame = frame.back
	_stats.nested_loops = _stats.nested_loops or count > 1
