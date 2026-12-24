extends "res://scripts/systems/lang/c_types.gd"
## Horních 32 bitů adresy je ID bloku, dolních 32 posun v bajtech.
## ID znovu nepoužíváme, aby i po návratu z funkce šel poznat zaniklý objekt.

const MASK := 0xffffffff
const MIN_LONG := -9223372036854775807-1
var blocks := [{}]
var heap := {}
var locals := []
var static_vars := {}
var strings := {}
var entities := {}
var consumed := 0
var work := 0
var exited := false
var status := 0


func stopped() -> bool:
	return rt._failed or exited


func budget(n: int) -> bool:
	if n < 0 or n > MAX_BYTES or work + n > MAX_BYTES*16:
		rt.abort("Pracuješ s příliš velkým množstvím dat.","Too much data. Use smaller arrays.")
		return false
	work += n
	return true


func alloc(n: int, kind := "auto", zero := false) -> int:
	if stopped():
		return 0
	if n < 0 or n > MAX_BYTES or consumed+n > 8*MAX_BYTES or blocks.size() > 40000:
		rt.abort("Příliš velká alokace. Zmenši pole.","Allocation too large. Use a smaller array.")
		return 0
	consumed += n
	var p := blocks.size() << 32
	var bytes := PackedByteArray()
	bytes.resize(n)
	var init := PackedByteArray()
	init.resize(n)
	if zero:
		init.fill(1)
	blocks.append({"bytes":bytes,"init":init,"kind":kind,"n":n,"readonly":false})
	if kind == "heap":
		heap[p] = rt._line
	elif kind == "auto":
		locals.append(p)
	return p


func unwind(mark: int) -> void:
	while locals.size() > mark:
		var p: int = locals.pop_back()
		blocks[p >> 32] = {"kind":"expired"}


func valid(p: int, n: int, writing := false) -> bool:
	if stopped():
		return false
	var id := p >> 32
	if p == 0:
		rt.abort("Přístup přes NULL.","Access through NULL.","Nejdřív ověř, kam ukazatel míří.","Check the pointer first.")
	elif id <= 0 or id >= blocks.size():
		rt.abort("Neplatný ukazatel.","Invalid pointer.")
	elif blocks[id].kind == "expired":
		rt.abort("Proměnná už zanikla.","The local variable has expired.","Nevracej adresu místní proměnné.","Do not return the address of a local variable.")
	elif blocks[id].kind == "freed":
		rt.abort("Paměť už byla uvolněna.","This memory was freed.","Po free ukazatel nepoužívej.","Do not use the pointer after free.")
	elif n < 0 or n > blocks[id].n or (p & MASK) > blocks[id].n-n:
		rt.abort("Přístup mimo blok paměti.","Access outside the memory block.","Zkontroluj index a délku pole.","Check the index and array length.")
	elif writing and blocks[id].readonly:
		rt.abort("Tato paměť je jen pro čtení.","This memory is read-only.")
	else:
		return true
	return false


func offset(p: int, count: int, stride: int) -> int:
	if not valid(p,0):
		return 0
	if count < -MAX_BYTES or count > MAX_BYTES or (p & MASK)+count*stride < 0 or (p & MASK)+count*stride > blocks[p >> 32].n:
		rt.abort("Ukazatel míří mimo pole.","Pointer outside array.")
		return 0
	return p + count*stride


func release(p: int) -> void:
	if not p or stopped():
		return
	if p in heap:
		heap.erase(p)
		blocks[p >> 32] = {"kind":"freed"}
	elif (p >> 32) > 0 and (p >> 32) < blocks.size() and blocks[p >> 32].kind == "freed":
		rt.abort("Dvojí free stejného bloku.","Double free of the same block.")
	else:
		rt.abort("free potřebuje začátek bloku z malloc, calloc nebo realloc.","Pass the start of a malloc, calloc or realloc block to free.")


func snapshot(p: int, n: int) -> Dictionary:
	if not valid(p,n) or not budget(n):
		return {}
	var b: Dictionary = blocks[p >> 32]
	var i := p & MASK
	return {"bytes":b.bytes.slice(i,i+n),"init":b.init.slice(i,i+n)}


func put_bytes(p: int, bytes: PackedByteArray, init := PackedByteArray()) -> void:
	var n := bytes.size()
	if not valid(p,n,true) or not budget(n):
		return
	var b: Dictionary = blocks[p >> 32]
	var i := p & MASK
	if i == 0 and n == b.n:
		b.bytes = bytes
		if init.is_empty():
			b.init.fill(1)
		else:
			b.init = init
		return
	for j in n:
		b.bytes[i+j] = bytes[j]
		b.init[i+j] = 1 if init.is_empty() else init[j]


func copy(p: int, src: int, n: int) -> void:
	var data := snapshot(src,n)
	if data:
		put_bytes(p,data.bytes,data.init)


func fill(p: int, value: int, n: int) -> void:
	if not valid(p,n,true) or not budget(n):
		return
	var data := PackedByteArray()
	data.resize(n)
	data.fill(value & 255)
	put_bytes(p,data)


func load_at(p: int, t: String) -> Variant:
	t = plain(t)
	var n := size(t)
	if t in arrays:
		return p
	if t in records:
		return snapshot(p,n)
	if not valid(p,n):
		return 0
	var b: Dictionary = blocks[p >> 32]
	var i := p & MASK
	if i % maxi(1,n):
		rt.abort("Nezarovnaný ukazatel.","Misaligned pointer.")
		return 0
	for j in n:
		if not b.init[i+j]:
			rt.abort("Čteš neinicializovanou hodnotu.","Reading an uninitialized value.","Nejdřív hodnotu přiřaď.","Assign a value first.")
			return 0
	match t:
		"float": return coerce(b.bytes.decode_float(i),"double")
		"double": return coerce(b.bytes.decode_double(i),"double")
		"char": return b.bytes.decode_s8(i)
		"bool","uchar": return b.bytes.decode_u8(i)
		"short": return b.bytes.decode_s16(i)
		"ushort": return b.bytes.decode_u16(i)
		"int": return b.bytes.decode_s32(i)
		"uint": return b.bytes.decode_u32(i)
	return b.bytes.decode_s64(i)


func store_at(p: int, t: String, v: Variant) -> void:
	t = plain(t)
	var n := size(t)
	if not valid(p,n,true):
		return
	if t in records:
		if v is Dictionary and v.has("bytes") and v.bytes.size() == n:
			put_bytes(p,v.bytes,v.init)
		else:
			rt.abort("Čekám strukturu.","Expected a struct.")
		return
	var b: Dictionary = blocks[p >> 32]
	var i := p & MASK
	if n == 0 or i % n or not (v is float or v is int):
		rt.abort("Neplatný zápis do paměti.","Invalid memory write.")
		return
	match t:
		"float": b.bytes.encode_float(i,v)
		"double": b.bytes.encode_double(i,v)
		"char","uchar","bool": b.bytes.encode_u8(i,v & 255)
		"short","ushort": b.bytes.encode_u16(i,v & 65535)
		"int","uint": b.bytes.encode_u32(i,v & MASK)
		_: b.bytes.encode_s64(i,v)
	for j in n:
		b.init[i+j] = 1


func c_bytes(p: int, limit := MAX_BYTES+1) -> PackedByteArray:
	var empty := PackedByteArray()
	if limit == 0 or not valid(p,1):
		return empty
	var b: Dictionary = blocks[p >> 32]
	var start := p & MASK
	var n := mini(limit,b.n-start)
	if not budget(n):
		return empty
	for i in range(start,start+n):
		if not b.init[i]:
			rt.abort("Text obsahuje neinicializovaný znak.","String contains an uninitialized character.")
			return empty
		if b.bytes[i] == 0:
			return b.bytes.slice(start,i)
	if n == limit:
		return b.bytes.slice(start,start+n)
	rt.abort("V poli chybí ukončovací nula.","Missing string terminator.")
	return empty


func c_string(p: int) -> String:
	return decode(c_bytes(p))


func string_ptr(bytes: PackedByteArray, readonly := false) -> int:
	var p := alloc(bytes.size(),"data")
	put_bytes(p,bytes)
	if p:
		blocks[p >> 32].readonly = readonly
	return p


func coerce(v: Variant, t: String, source := "") -> Variant:
	t = plain(t)
	if stopped() or t == "void":
		return 0
	if t in records or pointer(t):
		return v
	if not (v is int or v is float or v is bool):
		rt.abort("Čekám číslo.","Expected a number.")
		return 0
	if t == "bool":
		return int(bool(v))
	if t in ["float","double"]:
		var x := float(v)
		if source in ["ulong","ull"] and v < 0:
			x += 18446744073709551616.0
		if t == "float":
			x = PackedFloat32Array([x])[0]
		if not is_finite(x):
			rt.abort("Číslo je mimo rozsah.","Number out of range.")
			return 0
		return x
	if v is float:
		var bits: int = SIZES.get(t,8)*8
		var m := pow(2,bits if t.begins_with("u") else bits-1)
		if not is_finite(v) or (ceil(v) if v < 0 else floor(v)) < (0 if t.begins_with("u") else -m) or v >= m:
			overflow(t)
			return 0
		if v >= 9223372036854775808.0:
			return int(v-18446744073709551616.0)
	return fit(int(v),t)


func overflow(t: String) -> void:
	rt.abort("Přetečení typu %s." % label(t),"Overflow of %s." % label(t),
		"Zkontroluj rozsah hodnot před operací.","Check the range before the operation.")


func checked(n: int, t: String) -> int:
	if t == "int" and (n < -2147483648 or n > 2147483647):
		overflow(t)
	return fit(n,t)


@warning_ignore("integer_division")
func unsigned_div(x: int, y: int) -> int:
	if y < 0:
		return int(x < 0 and x >= y)
	if x >= 0:
		return x/y
	var q := (((x >> 1) & 0x7fffffffffffffff)/y) << 1
	var remainder := x-q*y
	return q+int(remainder < 0 or remainder >= y)


@warning_ignore("integer_division")
func arithmetic(op: String, x: Variant, y: Variant, t: String) -> Variant:
	if stopped():
		return 0
	if op in ["/","%"] and y == 0:
		rt.abort("Dělíš nulou.","Division by zero.","Zkontroluj dělitele.","Check the divisor.")
		return 0
	var wide := t in ["long","ll"]
	var unsigned := t in ["ulong","ull"]
	if op in ["<",">","<=",">="] and unsigned:
		x ^= MIN_LONG
		y ^= MIN_LONG
	match op:
		"==": return int(x == y)
		"!=": return int(x != y)
		"<": return int(x < y)
		">": return int(x > y)
		"<=": return int(x <= y)
		">=": return int(x >= y)
	var v: Variant = 0
	match op:
		"+":
			v = x+y
			if wide and ((y > 0 and v < x) or (y < 0 and v > x)):
				overflow(t)
		"-":
			v = x-y
			if wide and ((y > 0 and v > x) or (y < 0 and v < x)):
				overflow(t)
		"*":
			v = x*y
			if wide and x != 0 and ((x == -1 and v == MIN_LONG) or v/x != y):
				overflow(t)
		"/","%":
			if (wide and x == MIN_LONG or t == "int" and x == -2147483648) and y == -1:
				overflow(t)
				return 0
			if unsigned:
				var q := unsigned_div(x,y)
				return q if op == "/" else x-q*y
			v = x/y if op == "/" else x%y
		"&": v = x & y
		"|": v = x | y
		"^": v = x ^ y
		"<<",">>":
			var bits: int = SIZES[t]*8
			if y < 0 or y >= bits or (op == "<<" and not t.begins_with("u") and (x < 0 or x > ((0x7fffffffffffffff if wide else 2147483647) >> y))):
				rt.abort("Neplatný bitový posun.","Invalid bit shift.")
				return 0
			v = x << y if op == "<<" else x >> y
			if op == ">>" and unsigned and y:
				v &= 0x7fffffffffffffff >> (y-1)
	return coerce(v,t) if v is float else checked(v,t)
