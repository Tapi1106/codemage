extends RefCounted
## Příkazy přeloženého programu. run(m, f) vrátí, jak program pokračuje. Skok goto nebo case dovnitř příkazu obstará
## seek(m, f, návěští): příkaz pokračuje od návěští, jako by do něj program došel běžnou cestou.

const Nodes := preload("res://scripts/systems/lang/c_nodes.gd")
const M := preload("res://scripts/systems/lang/c_memory.gd")
enum {NEXT, BREAK, CONTINUE, RETURN, GOTO, HALT}


class Statement extends RefCounted:
	var line := 1
	var cost := 1                 ## kroky, které příkaz stojí
	var height := 1

	func run(m, _f: Array) -> int:
		m.steps += cost
		return NEXT

	func has(_label: String) -> bool:
		return false

	func seek(m, f: Array, _label: String) -> int:
		return run(m,f)

	## Deklarace, kterou skok přeskočil: proměnná existuje, jen nemá hodnotu.
	func declare(_m, _f: Array) -> void:
		pass


class Evaluate extends Statement:
	var e: Nodes.Expr

	func run(m, f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		e.ev(m,f)
		return HALT if m.halt else NEXT


class Jump extends Statement:
	var flow := BREAK
	var label := ""

	func run(m, _f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		m.jump = label
		return flow


class Return extends Statement:
	var e: Nodes.Expr = null

	func run(m, f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		if e:
			var v: Variant = e.ev(m,f)
			if m.halt:
				return HALT
			m.returned = v
		return RETURN


# ---------------------------------------------------------------- deklarace

## Číslo nebo ukazatel mimo paměť.
class DeclareLocal extends Statement:
	var slot := 0
	var value: Nodes.Expr = null
	var name := ""
	var type := ""

	func run(m, f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		if value == null:
			f[slot] = null
			return NEXT
		var v: Variant = value.ev(m,f)
		if m.halt:
			return HALT
		f[slot] = v
		if m.tracing:
			m.trace_assign(line,name,type,v,true)
		return NEXT

	func declare(_m, f: Array) -> void:
		f[slot] = null


## Proměnná v paměti: struktura, pole nebo cokoli, na co míří ukazatel. Statická vznikne jen jednou.
class DeclareMemory extends Statement:
	var slot := 0
	var size := 0
	var wide: Nodes.Expr = null
	var fixed := false
	var readonly := false
	var value: Nodes.Expr = null  ## hodnota na jeden zápis
	var items: Array = []         ## složená hodnota
	var filled := false
	var code := 0
	var name := ""
	var type := ""

	func run(m, f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		m.line = line
		var p: int = place(m,f)
		if value:
			var v: Variant = value.ev(m,f)
			if m.halt:
				return HALT
			m.line = line
			if code == M.RECORD:
				m.put_bytes(p,v.bytes,v.init)
			else:
				m.write(p,code,v)
		elif filled:
			m.set_items(p,items,f)
		if m.halt:
			return HALT
		if readonly:
			m.blocks[p >> 32].readonly = true
		if m.tracing and (value or filled or fixed):
			m.trace_assign(line,name,type,0 if code >= M.RECORD else m.read(p,code),true)
		return NEXT

	func place(m, f: Array) -> int:
		if fixed and m.statics[slot] != null:
			return m.statics[slot]
		var bytes: int = size if wide == null else wide.ev(m,f)
		var p: int = m.alloc(bytes,"static" if fixed else "auto",fixed or filled)
		(m.statics if fixed else f)[slot] = p
		return p

	func declare(m, f: Array) -> void:
		if wide == null:
			place(m,f)


## Statická proměnná uvnitř funkce: připraví se před spuštěním, tady se už nic neděje.
class DeclareStatic extends Statement:
	var slot := 0
	var value: Nodes.Expr = null
	var name := ""                ## jen u globální
	var type := ""

	func run(m, f: Array) -> int:
		if m.watch:
			m.pause(line)
		var v: Variant = value.ev(m,f)
		m.statics[slot] = v
		if m.tracing:
			m.trace_assign(line,name,type,v,true)
		return HALT if m.halt else NEXT


## Místo ve funkci, kde statická proměnná stojí. Pro záznam běhu, hodnotu už má.
class NoteStatic extends Statement:
	var slot := 0
	var code := 0
	var in_memory := false
	var name := ""
	var type := ""

	func run(m, _f: Array) -> int:
		m.steps += cost
		if m.tracing and not slot in m.noted:
			m.noted[slot] = true
			var v: Variant = m.statics[slot]
			if in_memory:
				v = 0 if code >= M.RECORD else m.read(v,code)
			m.trace_assign(line,name,type,v,true)
		return NEXT


## Počet prvků pole proměnné délky.
class Length extends Statement:
	var slot := 0
	var e: Nodes.Expr

	func run(m, f: Array) -> int:
		m.steps += cost
		var n: int = e.ev(m,f)
		if n > M.MAX_BYTES:
			m.line = line
			m.budget(n)
		elif not m.halt and n <= 0:
			m.fail_at(line,"Pole nemůže mít %d prvků." % n,"An array cannot have %d elements." % n,"Velikost pole musí být kladná.","The array size must be positive.")
		f[slot] = n
		return HALT if m.halt else NEXT


# ---------------------------------------------------------------- bloky a větve

class Block extends Statement:
	var body: Array = []
	var scoped := false           ## na konci uvolňuje proměnné z paměti

	func run(m, f: Array) -> int:
		m.steps += 1
		var mark: int = m.locals.size() if scoped else 0
		var flow := NEXT
		for s: Statement in body:
			flow = s.run(m,f)
			if flow:
				break
		if scoped:
			m.unwind(mark)
		return flow


## Blok, do kterého se dá skočit.
class LabelBlock extends Block:
	var marks := {}               ## návěští a příkaz, u kterého stojí
	var direct := {}              ## návěští přímo v tomto bloku, ne ve vnořeném
	var declared: Array = []      ## pořadí deklarací

	func run(m, f: Array) -> int:
		m.steps += 1
		return from(m,f,0,"")

	func has(label: String) -> bool:
		return label in marks

	func seek(m, f: Array, label: String) -> int:
		return from(m,f,marks[label],label)

	func from(m, f: Array, start: int, label: String) -> int:
		var mark: int = m.locals.size()
		var flow := NEXT
		_declare(m,f,0,start)
		var i := start
		while i < body.size():
			flow = body[i].run(m,f) if label.is_empty() or label in direct else body[i].seek(m,f,label)
			label = ""
			if flow == GOTO and m.jump in marks:
				label = m.jump
				var target: int = marks[label]
				_declare(m,f,i+1,target)
				i = target
				flow = NEXT
				continue
			if flow:
				break
			i += 1
		m.unwind(mark)
		return flow

	func _declare(m, f: Array, first: int, last: int) -> void:
		for i in declared:
			if i >= first and i < last:
				body[i].declare(m,f)


class If extends Statement:
	var conditions: Array = []
	var bodies: Array = []
	var costs: Array = []
	var lines: Array = []
	var otherwise: Statement = null

	func run(m, f: Array) -> int:
		for i in conditions.size():
			m.steps += costs[i]
			if m.steps >= m.limit or m.watch:
				m.pause(lines[i])
				if m.halt:
					return HALT
			var v: Variant = conditions[i].ev(m,f)
			if m.halt:
				return HALT
			if v:
				return bodies[i].run(m,f)
		return otherwise.run(m,f) if otherwise else NEXT

	func has(label: String) -> bool:
		return bodies.any(func(b): return b.has(label)) or (otherwise != null and otherwise.has(label))

	func seek(m, f: Array, label: String) -> int:
		for b: Statement in bodies:
			if b.has(label):
				return b.seek(m,f,label)
		return otherwise.seek(m,f,label)


class Switch extends Statement:
	var condition: Nodes.Expr
	var body: LabelBlock
	var cases := {}

	func run(m, f: Array) -> int:
		m.steps += cost
		if m.steps >= m.limit or m.watch:
			m.pause(line)
			if m.halt:
				return HALT
		var label: String = cases.get(condition.ev(m,f),cases.get("default",""))
		if m.halt:
			return HALT
		if label.is_empty():
			return NEXT
		return seek(m,f,label)

	func has(label: String) -> bool:
		return body.has(label)

	func seek(m, f: Array, label: String) -> int:
		var flow := body.seek(m,f,label)
		return NEXT if flow == BREAK else flow


# ---------------------------------------------------------------- cykly

class Loop extends Statement:
	var condition: Nodes.Expr = null
	var next: Nodes.Expr = null
	var body: Statement
	var body_first := false       ## do … while
	var check_cost := 0
	var next_cost := 0

	func run(m, f: Array) -> int:
		return go(m,f,"")

	func has(label: String) -> bool:
		return body.has(label)

	func seek(m, f: Array, label: String) -> int:
		return go(m,f,label)

	func go(m, f: Array, label: String) -> int:
		m.steps += 1
		if m.watch:
			m.pause(line)
		m.rt._loops += 1
		var flow := NEXT
		while true:
			if condition and not body_first and label.is_empty():
				m.steps += check_cost
				if not condition.ev(m,f) or m.halt:
					break
			var actions: int = m.actions
			if label.is_empty():
				flow = body.run(m,f)
			else:
				flow = body.seek(m,f,label)
				label = ""
			if m.actions != actions:
				m.rt.loop_pass(actions)
			if flow == BREAK:
				flow = NEXT
				break
			if flow > CONTINUE:
				break
			flow = NEXT
			if next:
				m.steps += next_cost
				next.ev(m,f)
			if body_first:
				m.steps += check_cost
				if not condition.ev(m,f):
					break
			if m.steps >= m.limit:
				m.pause(line)
			if m.halt:
				break
		m.rt._loops -= 1
		return HALT if m.halt else flow


## for s vlastní proměnnou: uvolní ji, až cyklus skončí.
class For extends Statement:
	var start: Statement
	var loop: Loop

	func run(m, f: Array) -> int:
		var mark: int = m.locals.size()
		var flow := start.run(m,f)
		if flow == NEXT:
			flow = loop.run(m,f)
		m.unwind(mark)
		return flow

	func has(label: String) -> bool:
		return loop.has(label)

	func seek(m, f: Array, label: String) -> int:
		var mark: int = m.locals.size()
		start.declare(m,f)
		var flow := loop.seek(m,f,label)
		m.unwind(mark)
		return flow


## Více deklarací na jednom řádku.
class Several extends Statement:
	var parts: Array = []

	func run(m, f: Array) -> int:
		for s: Statement in parts:
			if s.run(m,f):
				return HALT
		return NEXT

	func declare(m, f: Array) -> void:
		for s: Statement in parts:
			s.declare(m,f)
