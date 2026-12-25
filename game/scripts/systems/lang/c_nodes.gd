extends RefCounted
## Výrazy přeloženého programu. Uzel spočítá hodnotu metodou ev(m, f): m je běh (c_execution.gd), f místa proměnných
## funkce. Uzel adresy vrací ukazatel. Po chybě uzel vrací 0 a kdo něco mění, zeptá se předtím na m.halt.
## Kroky programu účtuje příkaz najednou, jen větve &&, || a ?: si své účtují samy.

const M := preload("res://scripts/systems/lang/c_memory.gd")


class Expr extends RefCounted:
	var line := 1
	var height := 1               ## kolik vnořených volání GDScriptu uzel nejvýš potřebuje

	func ev(_m, _f: Array) -> Variant:
		return 0


class Const extends Expr:
	var v: Variant

	func ev(_m, _f: Array) -> Variant:
		return v


class Text extends Expr:
	var bytes: PackedByteArray
	var id := 0

	func ev(m, _f: Array) -> Variant:
		if not id in m.strings:
			m.strings[id] = m.string_ptr(bytes,true)
		return m.strings[id]


# ---------------------------------------------------------------- proměnné mimo paměť

## Číslo nebo ukazatel, na který nikdo nebere adresu. null = ještě bez hodnoty.
class Local extends Expr:
	var slot := 0
	var name := ""

	func ev(m, f: Array) -> Variant:
		var v: Variant = f[slot]
		if v == null:
			m.line = line
			m.uninitialized(name)
			return 0
		return v


class Global extends Expr:
	var slot := 0

	func ev(m, _f: Array) -> Variant:
		return m.statics[slot]


class SetLocal extends Expr:
	var slot := 0
	var fixed := false            ## statická proměnná
	var value: Expr
	var code := 0
	var name := ""
	var type := ""

	func ev(m, f: Array) -> Variant:
		var v: Variant = value.ev(m,f)
		if m.halt:
			return 0
		(m.statics if fixed else f)[slot] = v
		if m.tracing:
			m.trace_assign(line,name,type,v)
		return v


## a += b, a++ a podobně.
class ChangeLocal extends Expr:
	var slot := 0
	var fixed := false
	var change: Change
	var name := ""
	var type := ""
	var post := false

	func ev(m, f: Array) -> Variant:
		var by: Variant = change.value.ev(m,f) if change.value else 0
		var old: Variant = (m.statics if fixed else f)[slot]
		if old == null:
			m.line = line
			m.uninitialized(name)
			return 0
		var v: Variant = change.apply(m,f,old,by)
		if m.halt:
			return 0
		(m.statics if fixed else f)[slot] = v
		if m.tracing:
			m.trace_assign(line,name,type,v)
		return old if post else v


## Nová hodnota ze staré.
class Change extends Expr:
	var op := "+"
	var value: Expr = null
	var calc := M.INT             ## typ výpočtu
	var from := M.INT             ## typ proměnné
	var other := M.INT            ## typ pravé strany
	var stride: Expr = null       ## u ukazatele velikost prvku

	## y je hodnota pravé strany, spočítaná dřív než old.
	func apply(m, f: Array, old: Variant, y: Variant) -> Variant:
		if m.halt:
			return 0
		m.line = line
		if stride:
			return m.offset(old,y if op == "+" else -y,stride.ev(m,f))
		if from != calc:
			old = m.convert_to(old,calc,from)
		if other != calc and op != "<<" and op != ">>":
			y = m.convert_to(y,calc,other)
		var v: Variant = m.arithmetic(op,old,y,calc)
		return v if from == calc else m.convert_to(v,from,calc)


## i++ a i += číslo u typu int.
class Step extends Change:
	var by := 1

	func apply(m, _f: Array, old: Variant, _y: Variant) -> Variant:
		var v: int = old+by
		if v > 2147483647 or v < -2147483648:
			m.line = line
			return m.overflow(M.INT)
		return v


# ---------------------------------------------------------------- adresy

class LocalAddress extends Expr:
	var slot := 0
	var offset := 0
	var fixed := false

	func ev(m, f: Array) -> Variant:
		var p: Variant = (m.statics if fixed else f)[slot]
		if p == null:
			m.line = line
			m.uninitialized()
			return 0
		return p+offset


class Index extends Expr:
	var base: Expr
	var index: Expr
	var stride := 0
	var wide: Expr = null         ## velikost prvku spočítaná za běhu
	var count := -1               ## známá délka pole

	func ev(m, f: Array) -> Variant:
		var p: int = base.ev(m,f)
		var i: int = index.ev(m,f)
		if m.halt:
			return 0
		m.line = line
		if count >= 0 and (i < 0 or i >= count):
			m.outside(i,count)
			return 0
		return m.offset(p,i,stride if wide == null else wide.ev(m,f))


class Member extends Expr:
	var base: Expr
	var offset := 0

	func ev(m, f: Array) -> Variant:
		var p: int = base.ev(m,f)
		if m.halt:
			return 0
		m.line = line
		if p == 0:
			m.valid(0,1)
			return 0
		return m.offset(p,offset,1)


## Hodnota, která ještě v paměti není (struktura z volání funkce).
class Temporary extends Expr:
	var value: Expr
	var size := 0

	func ev(m, f: Array) -> Variant:
		var v: Variant = value.ev(m,f)
		var p: int = m.alloc(size)
		if not m.halt:
			m.put_bytes(p,v.bytes,v.init)
		return p


## Složený literál.
class Compound extends Expr:
	var size := 0
	var items: Array
	var fixed := false

	func ev(m, f: Array) -> Variant:
		var p: int = m.alloc(size,"static" if fixed else "auto",true)
		m.set_items(p,items,f)
		return p


# ---------------------------------------------------------------- paměť

class Load extends Expr:
	var address: Expr
	var code := 0

	func ev(m, f: Array) -> Variant:
		var p: int = address.ev(m,f)
		if m.halt:
			return 0
		m.line = line
		return m.read(p,code)


class LoadRecord extends Expr:
	var address: Expr
	var size := 0

	func ev(m, f: Array) -> Variant:
		var p: int = address.ev(m,f)
		m.line = line
		return m.snapshot(p,size)


class LoadBits extends Expr:
	var address: Expr
	var shift := 0
	var bits := 0
	var signed := false

	func ev(m, f: Array) -> Variant:
		var p: int = address.ev(m,f)
		m.line = line
		return m.load_bits(p,shift,bits,signed)


## Zápis do paměti: prosté přiřazení, změna nebo bitové pole.
class Store extends Expr:
	var address: Expr
	var value: Expr = null
	var change: Change = null
	var code := 0
	var bits := 0
	var shift := 0
	var signed := false
	var name := "*"
	var type := ""
	var post := false

	func ev(m, f: Array) -> Variant:
		var p: int = address.ev(m,f)
		if m.halt:
			return 0
		var old: Variant = 0
		var v: Variant
		if change == null:
			v = value.ev(m,f)
		else:
			var by: Variant = change.value.ev(m,f) if change.value else 0
			m.line = line
			old = m.load_bits(p,shift,bits,signed) if bits else m.read(p,code)
			if m.halt:
				return 0
			v = change.apply(m,f,old,by)
		if m.halt:
			return 0
		m.line = line
		if bits:
			m.store_bits(p,shift,bits,int(v))
			v = m.load_bits(p,shift,bits,signed)
		elif code == M.RECORD:
			m.put_bytes(p,v.bytes,v.init)
		else:
			m.write(p,code,v)
		if m.tracing and not m.halt:
			m.trace_assign(line,name,type,v)
		return old if post else v


# ---------------------------------------------------------------- výpočty

class Convert extends Expr:
	var a: Expr
	var code := 0
	var from := 0

	func ev(m, f: Array) -> Variant:
		var v: Variant = a.ev(m,f)
		m.line = line
		return m.convert_to(v,code,from)


class ToFloat extends Expr:
	var a: Expr

	func ev(m, f: Array) -> Variant:
		return float(a.ev(m,f))


class Not extends Expr:
	var a: Expr

	func ev(m, f: Array) -> Variant:
		return 0 if a.ev(m,f) else 1


class Negative extends Expr:
	var a: Expr
	var code := 0

	func ev(m, f: Array) -> Variant:
		var v: Variant = a.ev(m,f)
		if v is float:
			return -v
		m.line = line
		return m.arithmetic("-",0,v,code)


class Inverse extends Expr:
	var a: Expr
	var code := 0

	func ev(m, f: Array) -> Variant:
		return m.convert_to(~int(a.ev(m,f)),code)


class Binary extends Expr:
	var a: Expr
	var b: Expr
	var op := ""
	var code := 0

	func ev(m, f: Array) -> Variant:
		var x: Variant = a.ev(m,f)
		var y: Variant = b.ev(m,f)
		m.line = line
		return m.arithmetic(op,x,y,code)


## Časté operace nad int mají vlastní uzel, ať krátká kouzla neplatí za obecnost.
class Add extends Binary:
	func ev(m, f: Array) -> Variant:
		var v: int = a.ev(m,f)+b.ev(m,f)
		if v > 2147483647 or v < -2147483648:
			m.line = line
			return m.overflow(M.INT)
		return v


class Subtract extends Binary:
	func ev(m, f: Array) -> Variant:
		var v: int = a.ev(m,f)-b.ev(m,f)
		if v > 2147483647 or v < -2147483648:
			m.line = line
			return m.overflow(M.INT)
		return v


class Multiply extends Binary:
	func ev(m, f: Array) -> Variant:
		var v: int = a.ev(m,f)*b.ev(m,f)
		if v > 2147483647 or v < -2147483648:
			m.line = line
			return m.overflow(M.INT)
		return v


class Less extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) < b.ev(m,f) else 0


class Greater extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) > b.ev(m,f) else 0


class LessEqual extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) <= b.ev(m,f) else 0


class GreaterEqual extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) >= b.ev(m,f) else 0


class Equal extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) == b.ev(m,f) else 0


class Different extends Binary:
	func ev(m, f: Array) -> Variant:
		return 1 if a.ev(m,f) != b.ev(m,f) else 0


## Sčítání, odčítání a násobení double. Nekonečno z konečných čísel ohlásí obecná cesta.
class Real extends Binary:
	func ev(m, f: Array) -> Variant:
		var x: float = a.ev(m,f)
		var y: float = b.ev(m,f)
		var v := x+y if op == "+" else (x-y if op == "-" else x*y)
		if is_finite(v):
			return v
		m.line = line
		return m.arithmetic(op,x,y,M.DOUBLE)


class And extends Binary:
	var cost := 0

	func ev(m, f: Array) -> Variant:
		if not a.ev(m,f) or m.halt:
			return 0
		m.steps += cost
		return 1 if b.ev(m,f) else 0


class Or extends Binary:
	var cost := 0

	func ev(m, f: Array) -> Variant:
		if a.ev(m,f) or m.halt:
			return 1
		m.steps += cost
		return 1 if b.ev(m,f) else 0


class Comma extends Binary:
	func ev(m, f: Array) -> Variant:
		a.ev(m,f)
		return 0 if m.halt else b.ev(m,f)


class Choice extends Expr:
	var a: Expr
	var yes: Expr
	var no: Expr
	var yes_cost := 0
	var no_cost := 0

	func ev(m, f: Array) -> Variant:
		var v: Variant = a.ev(m,f)
		if m.halt:
			return 0
		m.steps += yes_cost if v else no_cost
		return yes.ev(m,f) if v else no.ev(m,f)


## Velikost pole proměnné délky v bajtech.
class Sized extends Binary:
	func ev(m, f: Array) -> Variant:
		var x: int = a.ev(m,f)
		var y: int = b.ev(m,f)
		if x*y > 1 << 40 and not m.halt:
			m.line = line
			m.fail("Příliš velká alokace. Zmenši pole.","Allocation too large. Use a smaller array.")
			return 0
		return x*y


## Výraz s typem, jehož délky se počítají až za běhu: sizeof(int[n]).
class Measure extends Expr:
	var lengths: Array
	var a: Expr

	func ev(m, f: Array) -> Variant:
		for s in lengths:
			if s.run(m,f):
				return 0
		return a.ev(m,f)


class PointerAdd extends Expr:
	var a: Expr
	var b: Expr
	var stride: Expr
	var down := false

	func ev(m, f: Array) -> Variant:
		var p: int = a.ev(m,f)
		var n: int = b.ev(m,f)
		if m.halt:
			return 0
		m.line = line
		return m.offset(p,-n if down else n,stride.ev(m,f))


class Distance extends Expr:
	var a: Expr
	var b: Expr
	var stride: Expr

	func ev(m, f: Array) -> Variant:
		var x: int = a.ev(m,f)
		var y: int = b.ev(m,f)
		if m.halt:
			return 0
		m.line = line
		if x >> 32 != y >> 32:
			m.fail("Odečítej jen ukazatele do stejného pole.","Subtract pointers into the same array only.")
			return 0
		@warning_ignore("integer_division")
		return (x-y)/maxi(1,stride.ev(m,f))


# ---------------------------------------------------------------- volání

## Argumenty se počítají zprava doleva jako v GCC na PC, norma pořadí neurčuje.
class Call extends Expr:
	var id := 0                   ## číslo funkce, 0 = volá se přes ukazatel
	var callee: Expr
	var args: Array
	var types: Array              ## typy hodnot navíc pro ...
	var signature := ""
	var open := false             ## typ ukazatele neříká, jaké parametry funkce má

	func ev(m, f: Array) -> Variant:
		var target: int = id if id else callee.ev(m,f)
		var values := []
		values.resize(args.size())
		for i in range(args.size()-1,-1,-1):
			values[i] = args[i].ev(m,f)
			if m.halt:
				return 0
		m.line = line
		if not id:
			target = m.checked_target(target,signature)
			if m.halt:
				return 0
			if open:
				return m.open_call(target,values,types)
		return m.invoke(target,values,types)


## Funkce z knihovny nebo hry: metoda běhu se jménem method.
class LibraryCall extends Expr:
	var method: StringName
	var args: Array
	var types: Array
	var format := {}
	var name := ""

	func ev(m, f: Array) -> Variant:
		var values := []
		values.resize(args.size())
		for i in range(args.size()-1,-1,-1):
			values[i] = args[i].ev(m,f)
			if m.halt:
				return 0
		m.line = line
		if name:
			return m.game_call(name,values)
		m.call_format = format
		m.call_types = types
		return m.callv(method,values)


## Adresa proměnné errno.
class Errno extends Expr:
	func ev(m, _f: Array) -> Variant:
		return m.errno_address()


class VaStart extends Expr:
	var list: Expr
	var slot := 0

	func ev(m, f: Array) -> Variant:
		m.va_lists.append({"values":f[slot][0],"types":f[slot][1],"at":0})
		return list.ev(m,f)


class VaCount extends Expr:
	func ev(m, _f: Array) -> Variant:
		return m.va_lists.size()


class VaCopy extends Expr:
	var list: Expr
	var source: Expr

	func ev(m, f: Array) -> Variant:
		var from: Dictionary = m.va_list(source.ev(m,f))
		m.va_lists.append(from.duplicate())
		return list.ev(m,f)


class VaArg extends Expr:
	var list: Expr
	var type := ""

	func ev(m, f: Array) -> Variant:
		var from: Dictionary = m.va_list(list.ev(m,f))
		m.line = line
		return m.next_argument(from,type)
