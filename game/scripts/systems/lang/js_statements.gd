extends RefCounted
## Příkazy JavaScriptu. exec(běh, proměnné) vrací, jak příkaz skončil: NORMAL jde dál, BREAK, CONTINUE a RETURN hledají svůj
## cyklus nebo funkci, FAIL znamená chybu (rt._failed).

const V := preload("res://scripts/systems/lang/js_values.gd")
const Nodes := preload("res://scripts/systems/lang/js_nodes.gd")
const Defs := preload("res://scripts/systems/lang/js_definitions.gd")

enum { NORMAL, BREAK, CONTINUE, RETURN, FAIL }


class Statement extends RefCounted:
	var line := 1
	var height := 1

	func exec(_rt, _scope: V.Scope) -> int:
		return NORMAL

	func over(parts: Array) -> void:
		for part in parts:
			if part != null:
				height = maxi(height, part.height + 1)

	static func run_list(rt, list: Array, scope: V.Scope) -> int:
		for statement in list:
			var code: int = statement.exec(rt, scope)
			if code != NORMAL:
				return code
		return NORMAL


class ExpressionStatement extends Statement:
	var value: Nodes.Expr

	func _init(what: Nodes.Expr) -> void:
		value = what
		over([value])

	func exec(rt, scope: V.Scope) -> int:
		if rt.step(line):
			value.eval(rt, scope)
		return FAIL if rt._failed else NORMAL


class Declaration extends Statement:
	var parts: Array                ## [cíl, hodnota nebo null]
	var is_var := false             ## var bez hodnoty nechá proměnné tu dosavadní

	func _init(targets: Array) -> void:
		parts = targets
		for part in parts:
			over(part)
			if part[1] != null and (part[0] is Defs.ArrayPattern or part[0] is Defs.ObjectPattern):
				part[0].source = part[1].describe()

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		for part in parts:
			var value: Variant = part[1].eval(rt, scope) if part[1] != null else null
			if rt._failed:
				return FAIL
			if part[1] != null or not is_var:
				part[0].assign_to(rt, scope, value, true)
		return FAIL if rt._failed else NORMAL


class ClassDeclaration extends Statement:
	var target: Nodes.Name
	var node: Defs.ClassNode

	func _init(name: Nodes.Name, what: Defs.ClassNode) -> void:
		target = name
		node = what
		over([node])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		var cls: Variant = node.eval(rt, scope)
		if rt._failed:
			return FAIL
		target.assign_to(rt, scope, cls, true)
		return NORMAL


class Block extends Statement:
	var body: Array
	var data: RefCounted            ## ScopeData

	func _init(statements: Array, names: RefCounted) -> void:
		body = statements
		data = names
		over(body)
		height += 1

	func exec(rt, scope: V.Scope) -> int:
		return FAIL if rt._failed else run_list(rt, body, data.enter(rt, scope))


## Tělo funkce, jejíž parametry mají výchozí hodnoty. var se jménem parametru začíná s jeho hodnotou.
class FunctionBody extends Block:
	var copies: Array               ## [jméno v těle, parametr]

	func _init(statements: Array, names: RefCounted, same: Array) -> void:
		super(statements, names)
		copies = same

	func exec(rt, scope: V.Scope) -> int:
		if rt._failed:
			return FAIL
		var values := copies.map(func(pair: Array) -> Variant: return pair[1].peek(rt, scope))
		var inner: V.Scope = data.enter(rt, scope)
		for i in copies.size():
			copies[i][0].assign_to(rt, inner, values[i], true)
		return run_list(rt, body, inner)


class If extends Statement:
	var branches: Array             ## [podmínka, příkaz]
	var other: Statement

	func _init(options: Array, otherwise: Statement) -> void:
		branches = options
		other = otherwise
		for branch in branches:
			over(branch)
		over([other])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		for branch in branches:
			var value: Variant = branch[0].eval(rt, scope)
			var yes: bool = rt.truthy(value)
			if rt._failed:
				return FAIL
			if yes:
				return branch[1].exec(rt, scope)
		return other.exec(rt, scope) if other != null else NORMAL


## Cyklus, který může mít jméno pro break a continue.
class Loop extends Statement:
	var labels: Array = []

	## Patří break nebo continue tomuhle cyklu, ne některému okolo?
	func owns(rt) -> bool:
		if rt._label.is_empty():
			return true
		if not rt._label in labels:
			return false
		rt._label = ""
		return true


## Blok nebo jiný příkaz se jménem, ze kterého jde odejít přes break.
class Labeled extends Loop:
	var body: Statement

	func _init(what: Statement, names: Array) -> void:
		body = what
		labels = names
		over([body])

	func exec(rt, scope: V.Scope) -> int:
		var code := body.exec(rt, scope)
		return NORMAL if code == BREAK and not rt._label.is_empty() and owns(rt) else code


class While extends Loop:
	var condition: Nodes.Expr
	var body: Statement
	var body_first := false         ## do … while

	func _init(test: Nodes.Expr, what: Statement, after: bool) -> void:
		condition = test
		body = what
		body_first = after
		over([condition, body])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		rt.enter_loop()
		var code := NORMAL
		var check := not body_first
		while true:
			if check:
				var value: Variant = condition.eval(rt, scope)
				if not rt.truthy(value) or rt._failed:
					break
			check = true
			var before: int = rt._stats.actions
			code = body.exec(rt, scope)
			rt.loop_pass(before)
			if code != NORMAL:
				if code >= RETURN or not owns(rt):
					break
				var ends := code == BREAK
				code = NORMAL
				if ends:
					break
			if not rt.tick():
				break
		rt.leave_loop()
		return FAIL if rt._failed else code


class For extends Loop:
	var start: Statement
	var condition: Nodes.Expr
	var update: Nodes.Expr
	var body: Statement
	var data: RefCounted

	func _init(first: Statement, test: Nodes.Expr, after: Nodes.Expr, what: Statement, names: RefCounted) -> void:
		start = first
		condition = test
		update = after
		body = what
		data = names
		over([start, condition, update, body])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		scope = data.enter(rt, scope)
		if start != null and start.exec(rt, scope) != NORMAL:
			return FAIL
		if data.fresh:
			scope = V.Scope.new(scope.vars.duplicate(), scope.parent)
		rt.enter_loop()
		var code := NORMAL
		while true:
			if condition != null:
				var value: Variant = condition.eval(rt, scope)
				if not rt.truthy(value) or rt._failed:
					break
			var before: int = rt._stats.actions
			code = body.exec(rt, scope)
			rt.loop_pass(before)
			if code != NORMAL:
				if code >= RETURN or not owns(rt):
					break
				var ends := code == BREAK
				code = NORMAL
				if ends:
					break
			# Každý průchod má vlastní kopii proměnných, aby si uzávěra pamatovala svou hodnotu.
			if data.fresh:
				scope = V.Scope.new(scope.vars.duplicate(), scope.parent)
			rt._line = line
			if update != null:
				update.eval(rt, scope)
			if not rt.tick():
				break
		rt.leave_loop()
		return FAIL if rt._failed else code


## for (… of …) a for (… in …)
class ForEach extends Loop:
	var target: RefCounted
	var declares: bool
	var by_key: bool
	var awaits := false             ## for await
	var source: Nodes.Expr
	var body: Statement
	var data: RefCounted

	func _init(to: RefCounted, declaration: bool, keys: bool, what: Nodes.Expr, each: Statement, names: RefCounted) -> void:
		target = to
		declares = declaration
		by_key = keys
		source = what
		body = each
		data = names
		over([target, source, body])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		var value: Variant = source.eval(rt, data.enter(rt, scope))
		if rt._failed:
			return FAIL
		var cursor: V.Cursor
		if by_key:
			cursor = V.Cursor.new(rt.new_array(rt.enumerable_keys(value)), "values")
		else:
			cursor = rt.iterate_async(value, source.describe()) if awaits else rt.iterate(value, source.describe())
		if rt._failed:
			rt.locate(source)
			return FAIL
		rt.enter_loop()
		var code := NORMAL
		while rt.tick() and cursor.next(rt):
			if by_key and value is V.JsObject and not rt.has_member(value, cursor.current):
				continue
			var inside: V.Scope = data.enter(rt, scope)
			target.assign_to(rt, inside, cursor.current, declares)
			if rt._failed:
				rt.close_quietly(cursor)
				break
			var before: int = rt._stats.actions
			code = body.exec(rt, inside)
			rt.loop_pass(before)
			if code != NORMAL:
				var ends := code != CONTINUE
				if code < RETURN and owns(rt):
					code = NORMAL
				else:
					ends = true
				if ends:
					_leave(rt, cursor)
					break
		rt.leave_loop()
		return FAIL if rt._failed else code

	## Odchod před koncem: iterátor dostane return(), generátor dokončí finally.
	func _leave(rt, cursor: V.Cursor) -> void:
		if rt._failed:
			rt.close_quietly(cursor)
			return
		var returned: Variant = rt._return_value
		cursor.close(rt)
		rt._return_value = returned


class Jump extends Statement:
	var code: int
	var label := ""

	func _init(how: int) -> void:
		code = how

	func exec(rt, _scope: V.Scope) -> int:
		rt._label = label
		return code if rt.step(line) else FAIL


class Return extends Statement:
	var value: Nodes.Expr
	var awaits := false             ## async generátor na vrácenou hodnotu nejdřív počká

	func _init(what: Nodes.Expr) -> void:
		value = what
		over([value])
		height += 3

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		var out: Variant = value.eval(rt, scope) if value != null else null
		if awaits and not rt._failed:
			out = rt.wait_for(out)
		if rt._failed:
			return FAIL
		rt._return_value = out
		return RETURN


class Throw extends Statement:
	var value: Nodes.Expr

	func _init(what: Nodes.Expr) -> void:
		value = what
		over([value])

	func exec(rt, scope: V.Scope) -> int:
		if rt.step(line):
			var thrown: Variant = value.eval(rt, scope)
			if not rt._failed:
				rt.throw_value(thrown)
		return FAIL


class Try extends Statement:
	var body: Block
	var target: RefCounted          ## proměnná v catch (…), může chybět
	var handler: Block
	var handler_data: RefCounted
	var cleanup: Block

	func _init(what: Block, to: RefCounted, on_error: Block, names: RefCounted, at_end: Block) -> void:
		body = what
		target = to
		handler = on_error
		handler_data = names
		cleanup = at_end
		over([body, target, handler, cleanup])

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		var code := body.exec(rt, scope)
		if handler != null and rt._failed and rt.catch_error():
			var thrown: Variant = rt._thrown
			var inside: V.Scope = handler_data.enter(rt, scope)
			if target != null:
				target.assign_to(rt, inside, thrown, true)
			code = handler.exec(rt, inside)
		if cleanup == null or (rt._failed and rt._exception.is_empty()):
			return code
		# finally proběhne i po chybě nebo návratu a obojí pak pokračuje, pokud samo neskončí jinak.
		var pending := [rt._failed, rt._error, rt._exception, rt._thrown, rt._return_value, rt._label]
		rt._label = ""
		rt.clear_failure()
		var end := cleanup.exec(rt, scope)
		if end != NORMAL:
			return end
		rt._failed = pending[0]
		rt._error = pending[1]
		rt._exception = pending[2]
		rt._thrown = pending[3]
		rt._return_value = pending[4]
		rt._label = pending[5]
		return code


class Switch extends Statement:
	var value: Nodes.Expr
	var cases: Array                ## [hodnota nebo null u default, příkazy]
	var data: RefCounted

	func _init(what: Nodes.Expr, options: Array, names: RefCounted) -> void:
		value = what
		cases = options
		data = names
		over([value])
		for option in cases:
			over([option[0]])
			over(option[1])
		height += 1

	func exec(rt, scope: V.Scope) -> int:
		if not rt.step(line):
			return FAIL
		var wanted: Variant = value.eval(rt, scope)
		if rt._failed:
			return FAIL
		scope = data.enter(rt, scope)
		var first := -1
		for i in cases.size():
			if cases[i][0] == null:
				continue
			var option: Variant = cases[i][0].eval(rt, scope)
			if rt._failed:
				return FAIL
			if rt.same(wanted, option):
				first = i
				break
		if first < 0:
			for i in cases.size():
				if cases[i][0] == null:
					first = i
		if first < 0:
			return NORMAL
		for i in range(first, cases.size()):
			var code := run_list(rt, cases[i][1], scope)
			if code == BREAK and rt._label.is_empty():
				return NORMAL
			if code != NORMAL:
				return code
		return NORMAL
