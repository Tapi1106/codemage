extends "res://scripts/systems/lang/c_types.gd"
## Simulovaná paměť. Horních 32 bitů adresy je číslo bloku, dolních 32 posun v bajtech.
## Číslo bloku znovu nepoužíváme, aby i po návratu z funkce šel poznat zaniklý objekt.

const MASK := 0xffffffff
const MIN_LONG := -9223372036854775807-1
const READY4 := 0x01010101        ## čtyři a osm zapsaných bajtů v Block.init
const READY8 := 0x0101010101010101


class Block extends RefCounted:
	var bytes: PackedByteArray
	var init: PackedByteArray     ## 1 = do bajtu už někdo zapsal
	var n := -1
	var kind := ""                ## auto, static, heap, data, expired, freed
	var readonly := false
	var entity: Variant = null    ## objekt hry, na který adresa ukazuje


static var _expired := _dead("expired")
static var _freed := _dead("freed")
var blocks: Array = [_dead("null")]
var heap := {}                    ## živé bloky z malloc a řádek, kde vznikly
var locals: Array = []
var consumed := 0
var work := 0
var effort := 0                   ## práce knihovny, která ještě nevydala na krok
var steps := 0
var limit := 0
var line := 1                     ## řádek pro hlášení chyby
var halt := false                 ## běh končí: chyba, vyčerpané kroky nebo exit
var exited := false
var status := 0


static func _dead(kind: String) -> Block:
	var b := Block.new()
	b.kind = kind
	return b


func fail(cs: String, en: String, hint := "", tip := "") -> void:
	if not halt:
		rt._line = line
		rt.abort(cs,en,hint,tip)
		halt = true


func fail_at(where: int, cs: String, en: String, hint := "", tip := "") -> void:
	line = where
	fail(cs,en,hint,tip)


func stopped() -> bool:
	return halt


## Došly kroky, doplní c_execution.gd.
func pause(_where: int) -> void:
	halt = true


## Práce uvnitř knihovny, n průchodů cyklem. Šestnáct průchodů trvá zhruba jako krok programu.
func spend(n: int) -> bool:
	effort += n
	if effort >= 16:
		steps += effort >> 4
		effort &= 15
		if steps >= limit:
			pause(line)
	return not halt


func budget(n: int) -> bool:
	if n < 0 or n > MAX_BYTES or work+n > MAX_BYTES*16:
		fail("Pracuješ s příliš velkým množstvím dat.","Too much data. Use smaller arrays.")
		return false
	work += n
	return true


func alloc(n: int, kind := "auto", zero := false) -> int:
	if halt:
		return 0
	if n < 0 or n > MAX_BYTES or consumed+n > 8*MAX_BYTES or blocks.size() > 40000:
		fail("Příliš velká alokace. Zmenši pole.","Allocation too large. Use a smaller array.")
		return 0
	consumed += n
	var p := blocks.size() << 32
	var b := Block.new()
	b.bytes.resize(n)
	b.init.resize(n)
	if zero:
		b.init.fill(1)
	b.kind = kind
	b.n = n
	blocks.append(b)
	if kind == "auto":
		locals.append(p)
	elif kind == "heap":
		heap[p] = line
	return p


func unwind(mark: int) -> void:
	while locals.size() > mark:
		blocks[locals.pop_back() >> 32] = _expired


## Vysvětlí, proč z adresy nejde číst nebo do ní psát. Vrací true, když je všechno v pořádku.
func valid(p: int, n: int, writing := false) -> bool:
	if halt:
		return false
	var id := p >> 32
	if p == 0:
		fail("Přístup přes NULL.","Access through NULL.","Nejdřív ověř, kam ukazatel míří.","Check the pointer first.")
	elif id <= 0 or id >= blocks.size():
		fail("Neplatný ukazatel.","Invalid pointer.")
	elif blocks[id].kind == "expired":
		fail("Proměnná už zanikla.","The local variable has expired.","Nevracej adresu místní proměnné.","Do not return the address of a local variable.")
	elif blocks[id].kind == "freed":
		fail("Paměť už byla uvolněna.","This memory was freed.","Po free ukazatel nepoužívej.","Do not use the pointer after free.")
	elif n < 0 or (p & MASK)+n > blocks[id].n:
		fail("Přístup mimo blok paměti.","Access outside the memory block.","Zkontroluj index a délku pole.","Check the index and array length.")
	elif writing and blocks[id].readonly:
		fail("Tato paměť je jen pro čtení.","This memory is read-only.","Text v uvozovkách změnit nejde, zkopíruj ho do pole.","A quoted string cannot be changed, copy it into an array.")
	else:
		return true
	return false


func offset(p: int, count: int, stride: int) -> int:
	var id := p >> 32
	var there := (p & MASK)+count*stride
	if id > 0 and id < blocks.size() and there >= 0 and there <= blocks[id].n and count < MAX_BYTES and count > -MAX_BYTES:
		return (id << 32)+there
	if count == 0 and p == 0:
		return 0
	if valid(p,0):
		fail("Ukazatel míří mimo pole.","Pointer outside array.","Zkontroluj index a délku pole.","Check the index and array length.")
	return 0


func release(p: int) -> void:
	if not p or halt:
		return
	if p in heap:
		heap.erase(p)
		blocks[p >> 32] = _freed
	elif (p >> 32) > 0 and (p >> 32) < blocks.size() and blocks[p >> 32].kind == "freed":
		fail("Dvojí free stejného bloku.","Double free of the same block.")
	else:
		fail("free potřebuje začátek bloku z malloc, calloc nebo realloc.","Pass the start of a malloc, calloc or realloc block to free.")


# ---------------------------------------------------------------- bloky bajtů

## Kopie kusu paměti i s tím, co v ní ještě není nastavené.
func snapshot(p: int, n: int) -> Dictionary:
	if not valid(p,n) or not budget(n):
		return {}
	var b: Block = blocks[p >> 32]
	var i := p & MASK
	return {"bytes":b.bytes.slice(i,i+n),"init":b.init.slice(i,i+n)}


func put_bytes(p: int, bytes: PackedByteArray, init := PackedByteArray()) -> void:
	var n := bytes.size()
	if not valid(p,n,true) or not budget(n):
		return
	if init.is_empty():
		init.resize(n)
		init.fill(1)
	var b: Block = blocks[p >> 32]
	var i := p & MASK
	if i == 0 and n == b.n:
		b.bytes = bytes.duplicate()
		b.init = init.duplicate()
		return
	if n <= 64 or n < b.n >> 10:
		if n > 64 and not spend(n >> 2):
			return
		var whole := n & ~7
		for j in range(0,whole,8):
			b.bytes.encode_s64(i+j,bytes.decode_s64(j))
			b.init.encode_s64(i+j,init.decode_s64(j))
		for j in range(whole,n):
			b.bytes[i+j] = bytes[j]
			b.init[i+j] = init[j]
		return
	# Výměna kusu kopíruje celý blok, u velkého bloku se proto počítá víc.
	if not budget(b.n >> 4):
		return
	b.bytes = b.bytes.slice(0,i)+bytes+b.bytes.slice(i+n)
	b.init = b.init.slice(0,i)+init+b.init.slice(i+n)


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


# ---------------------------------------------------------------- hodnoty

func read(p: int, code: int) -> Variant:
	var id := p >> 32
	if id > 0 and id < blocks.size():
		var b: Block = blocks[id]
		var i := p & MASK
		if code == INT:
			if i+4 <= b.n and i & 3 == 0 and b.init.decode_u32(i) == READY4:
				return b.bytes.decode_s32(i)
		elif code == CHAR:
			if i < b.n and b.init[i]:
				return b.bytes.decode_s8(i)
		elif code >= LONG and code != FLOAT:
			if i+8 <= b.n and i & 7 == 0 and b.init.decode_s64(i) == READY8:
				return b.bytes.decode_double(i) if code == DOUBLE else b.bytes.decode_s64(i)
		elif code >= UINT:
			if i+4 <= b.n and i & 3 == 0 and b.init.decode_u32(i) == READY4:
				return b.bytes.decode_float(i) if code == FLOAT else b.bytes.decode_u32(i)
		elif code >= SHORT:
			if i+2 <= b.n and i & 1 == 0 and b.init[i] and b.init[i+1]:
				return b.bytes.decode_s16(i) if code == SHORT else b.bytes.decode_u16(i)
		elif i < b.n and b.init[i]:
			return b.bytes[i]
	_explain(p,WIDTHS[code],false)
	return 0


const WIDTHS := [1,1,1,2,2,4,4,8,8,4,8,8]


func _explain(p: int, n: int, writing: bool) -> void:
	if not valid(p,n,writing):
		return
	if (p & MASK)%n:
		fail("Nezarovnaný ukazatel.","Misaligned pointer.")
	else:
		uninitialized()


func uninitialized(name := "") -> void:
	if name:
		fail("Proměnná %s ještě nemá hodnotu, čteš neinicializovanou paměť." % name,"Reading an uninitialized value of %s." % name,
			"Nejdřív hodnotu přiřaď.","Assign a value first.")
	else:
		fail("Čteš neinicializovanou hodnotu.","Reading an uninitialized value.","Nejdřív hodnotu přiřaď.","Assign a value first.")


func write(p: int, code: int, v: Variant) -> void:
	var id := p >> 32
	if id > 0 and id < blocks.size():
		var b: Block = blocks[id]
		var i := p & MASK
		if not b.readonly:
			if code == INT or code == UINT:
				if i+4 <= b.n and i & 3 == 0:
					b.bytes.encode_u32(i,v)
					b.init.encode_u32(i,READY4)
					return
			elif code == CHAR or code == UCHAR or code == BOOL:
				if i < b.n:
					b.bytes[i] = v & 255
					b.init[i] = 1
					return
			elif code == SHORT or code == USHORT:
				if i+2 <= b.n and i & 1 == 0:
					b.bytes.encode_u16(i,v & 65535)
					b.init.encode_u16(i,0x0101)
					return
			elif code == FLOAT:
				if i+4 <= b.n and i & 3 == 0:
					b.bytes.encode_float(i,v)
					b.init.encode_u32(i,READY4)
					return
			elif i+8 <= b.n and i & 7 == 0:
				if code == DOUBLE:
					b.bytes.encode_double(i,v)
				else:
					b.bytes.encode_s64(i,v)
				b.init.encode_s64(i,READY8)
				return
	_explain(p,WIDTHS[code],true)


func load_at(p: int, t: String) -> Variant:
	var code := type_code(t)
	if code == ARRAY:
		return p
	return snapshot(p,size(t)) if code == RECORD else read(p,code)


func store_at(p: int, t: String, v: Variant) -> void:
	var code := type_code(t)
	if code == RECORD:
		if v is Dictionary and v.has("bytes") and v.bytes.size() == size(t):
			put_bytes(p,v.bytes,v.init)
		else:
			fail("Čekám strukturu.","Expected a struct.")
	elif code <= PTR and (v is int or v is float):
		write(p,code,v)
	else:
		fail("Neplatný zápis do paměti.","Invalid memory write.")


## Bitové pole: bits bitů od bitu shift, čte a mění jen bajty, ve kterých leží.
func load_bits(p: int, shift: int, bits: int, signed: bool) -> int:
	@warning_ignore("integer_division")
	var n := (shift+bits+7)/8
	if not valid(p,n):
		return 0
	var b: Block = blocks[p >> 32]
	var i := p & MASK
	var v := 0
	for j in n:
		if not b.init[i+j]:
			uninitialized()
			return 0
		v |= b.bytes[i+j] << (8*j)
	v >>= shift
	if bits < 64:
		v &= (1 << bits)-1
		if signed and v >> (bits-1):
			v -= 1 << bits
	return v


func store_bits(p: int, shift: int, bits: int, v: int) -> void:
	@warning_ignore("integer_division")
	var n := (shift+bits+7)/8
	if not valid(p,n,true):
		return
	var b: Block = blocks[p >> 32]
	var i := p & MASK
	for j in n:
		var from := maxi(0,shift-8*j)
		var to := mini(8,shift+bits-8*j)
		var mask := ((1 << to)-1) & ~((1 << from)-1)
		var part := (v << from) if j == 0 else (v >> (8*j-shift))
		b.bytes[i+j] = (b.bytes[i+j] & ~mask) | (part & mask)
		b.init[i+j] = 1


# ---------------------------------------------------------------- texty

## Bajty textu bez koncové nuly.
func c_bytes(p: int, longest := MAX_BYTES+1) -> PackedByteArray:
	var empty := PackedByteArray()
	if longest == 0 or not valid(p,0):
		return empty
	var b: Block = blocks[p >> 32]
	var start := p & MASK
	var stop := mini(b.n,start+longest)
	var end := -1
	if start < b.n:
		end = b.bytes.find(0,start) if stop == b.n else b.bytes.slice(start,stop).find(0)
		if end >= 0 and stop != b.n:
			end += start
	if end >= 0 and end < stop:
		stop = end
	if not budget(stop-start+1):
		return empty
	if b.init.slice(start,mini(stop+int(end == stop),b.n)).has(0):
		fail("Text obsahuje neinicializovaný znak.","String contains an uninitialized character.","Nastav všechny znaky i koncovou nulu.","Set every character and the final zero.")
		return empty
	if stop != end and stop-start < longest:
		fail("V poli chybí ukončovací nula.","Missing string terminator.","Za poslední znak patří '\\0'.","Put '\\0' after the last character.")
		return empty
	return b.bytes.slice(start,stop)


func c_string(p: int) -> String:
	return decode(c_bytes(p))


func string_ptr(bytes: PackedByteArray, readonly := false) -> int:
	var p := alloc(bytes.size(),"data")
	put_bytes(p,bytes)
	if p:
		blocks[p >> 32].readonly = readonly
	return p


# ---------------------------------------------------------------- čísla

const RANGES := {INT:[-2147483648,2147483647], UINT:[0,4294967295], SHORT:[-32768,32767], USHORT:[0,65535], CHAR:[-128,127], UCHAR:[0,255]}
const NAMES := ["char","uchar","bool","short","ushort","int","uint","long","ulong","float","double"]


## Převod hodnoty na typ code. from je typ, ze kterého se převádí.
func convert_to(v: Variant, code: int, from := INT) -> Variant:
	if halt:
		return 0
	if v is float:
		match code:
			DOUBLE: return v
			FLOAT:
				var x: float = PackedFloat32Array([v])[0]
				if is_inf(x) and is_finite(v):
					fail("Číslo je mimo rozsah typu float.","Number out of the range of float.")
				return x
			BOOL: return int(v != 0.0)
		return _whole(v,code)
	if not v is int:
		return v
	match code:
		INT: return v if v >= -2147483648 and v <= 2147483647 else ((v & MASK) ^ 0x80000000)-0x80000000
		UINT: return v & MASK
		CHAR: return ((v & 255) ^ 128)-128
		UCHAR: return v & 255
		SHORT: return ((v & 65535) ^ 32768)-32768
		USHORT: return v & 65535
		BOOL: return int(v != 0)
		DOUBLE,FLOAT:
			var x := float(v)
			if from == ULONG and v < 0:
				x = float((v >> 1) & 0x7fffffffffffffff | (v & 1))*2.0
			return x if code == DOUBLE else PackedFloat32Array([x])[0]
	return v


func _whole(v: float, code: int) -> int:
	var top := 9223372036854775808.0 if code == LONG else (18446744073709551616.0 if code == ULONG else 0.0)
	var low := -top if code == LONG else 0.0
	if RANGES.has(code):
		top = RANGES[code][1]+1.0
		low = RANGES[code][0]
	if not is_finite(v) or v >= top or (v < low if code == LONG else v <= low-1.0):
		fail("Číslo %s se nevejde do typu %s." % [str(v),label(NAMES[code])],"Overflow of %s: %s does not fit." % [label(NAMES[code]),str(v)],
			"Zkontroluj rozsah hodnot před převodem.","Check the range before the conversion.")
		return 0
	return int(v) if v < 9223372036854775808.0 else int(v-18446744073709551616.0)


func coerce(v: Variant, t: String, source := "") -> Variant:
	var code := type_code(t)
	if halt or code == VOID:
		return 0
	if code >= PTR:
		return v
	if v is bool:
		v = int(v)
	if not (v is int or v is float):
		fail("Čekám číslo.","Expected a number.")
		return 0
	return convert_to(v,code,type_code(source) if source else INT)


func overflow(code: int) -> int:
	fail("Přetečení typu %s." % label(NAMES[code]),"Overflow of %s." % label(NAMES[code]),
		"Zkontroluj rozsah hodnot před operací.","Check the range before the operation.")
	return 0


## Operace nad hodnotami už převedenými na společný typ code.
@warning_ignore("integer_division")
func arithmetic(op: String, x: Variant, y: Variant, code: int) -> Variant:
	if halt:
		return 0
	if code == ULONG and op in ["<",">","<=",">="]:
		x ^= MIN_LONG
		y ^= MIN_LONG
	var v: Variant = 0
	match op:
		"==": return int(x == y)
		"!=": return int(x != y)
		"<": return int(x < y)
		">": return int(x > y)
		"<=": return int(x <= y)
		">=": return int(x >= y)
		"+":
			v = x+y
			if code == LONG and ((y > 0 and v < x) or (y < 0 and v > x)):
				return overflow(code)
		"-":
			v = x-y
			if code == LONG and ((y > 0 and v > x) or (y < 0 and v < x)):
				return overflow(code)
		"*":
			v = x*y
			if code == LONG and x != 0 and ((x == -1 and y == MIN_LONG) or (y == -1 and x == MIN_LONG) or v/x != y):
				return overflow(code)
		"/","%":
			if y == 0:
				fail("Dělíš nulou.","Division by zero.","Zkontroluj dělitele.","Check the divisor.")
				return 0
			if y is int and y == -1 and ((code == LONG and x == MIN_LONG) or (code == INT and x == -2147483648)):
				return overflow(code)
			if code == ULONG:
				var q := unsigned_div(x,y)
				return q if op == "/" else x-q*y
			v = x/y if op == "/" else x%y
		"&": v = x & y
		"|": v = x | y
		"^": v = x ^ y
		"<<",">>":
			var bits := 64 if code >= LONG else 32
			if y < 0 or y >= bits or (op == "<<" and code in [INT,LONG] and (x < 0 or x > ((0x7fffffffffffffff if code == LONG else 2147483647) >> y))):
				fail("Neplatný bitový posun.","Invalid bit shift.","Posun musí být od 0 do %d a výsledek se musí vejít." % (bits-1),"Shift by 0 to %d and keep the result in range." % (bits-1))
				return 0
			v = x << y if op == "<<" else x >> y
			if op == ">>" and code == ULONG and y:
				v &= 0x7fffffffffffffff >> (y-1)
	if v is float:
		if code == FLOAT:
			v = PackedFloat32Array([v])[0]
		if not is_finite(v) and is_finite(x) and is_finite(y):
			fail("Číslo je mimo rozsah.","Number out of range.")
			return 0
		return v
	if code == INT and (v < -2147483648 or v > 2147483647):
		return overflow(code)
	return v & MASK if code == UINT else v
