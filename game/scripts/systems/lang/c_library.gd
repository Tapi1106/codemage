extends "res://scripts/systems/lang/c_math.gd"
## Texty, paměť, řazení a obecné funkce ze stdlib.h a time.h. Metoda c_jméno je funkce jazyka C.

const LONGEST := MAX_BYTES+1
const LIBRARY_DEPTH := 10         ## vnořená volání GDScriptu od qsort k porovnávací funkci
var hooks: Array = []             ## funkce z atexit
var errno_place := 0
var _token_at := 0                ## kde pokračuje strtok
var _seed := 1
var _error_texts := {}


## Zavolá funkci programu, doplní c_execution.gd.
func invoke(_id: int, _args: Array, _types := []) -> Variant:
	return 0


## Ověří ukazatel na funkci před voláním, doplní c_execution.gd.
func checked_target(id: int, _signature_id: String) -> int:
	return id


# ---------------------------------------------------------------- texty

func c_strlen(p: int) -> int:
	return c_bytes(p).size()


func _compare(a: int, b: int, limit: int) -> int:
	var x := c_bytes(a,limit)
	var y := c_bytes(b,limit)
	return _order(x,y)


func _order(x: PackedByteArray, y: PackedByteArray) -> int:
	if x == y:
		return 0
	var n := mini(x.size(),y.size())
	var i := 0
	while i+256 <= n and x.slice(i,i+256) == y.slice(i,i+256):
		i += 256
	spend(i >> 8)
	while i < n and x[i] == y[i]:
		i += 1
	if i < n:
		return 1 if x[i] > y[i] else -1
	return 1 if x.size() > y.size() else -1


func c_strcmp(a: int, b: int) -> int:
	return _compare(a,b,LONGEST)


func c_strcoll(a: int, b: int) -> int:
	return _compare(a,b,LONGEST)


## Délka jako size_t: záporné číslo je ve skutečnosti obrovské.
func _count(n: int) -> int:
	return n if n >= 0 and n <= LONGEST else LONGEST


func c_strncmp(a: int, b: int, n: int) -> int:
	return _compare(a,b,_count(n))


func _overlap(a: int, b: int, n: int, name: String) -> bool:
	if n > 0 and absi(a-b) < n and not halt:
		fail("Oblasti pro %s se překrývají." % name,"Overlapping ranges for %s." % name,"Použij memmove.","Use memmove.")
	return halt


func _put_text(p: int, bytes: PackedByteArray, from: int, name: String) -> void:
	bytes.append(0)
	if not halt and valid(p,bytes.size(),true) and not _overlap(p,from,bytes.size(),name):
		put_bytes(p,bytes)


func c_strcpy(a: int, b: int) -> int:
	_put_text(a,c_bytes(b),b,"strcpy")
	return a


func c_strncpy(a: int, b: int, n: int) -> int:
	n = _count(n)
	var bytes := c_bytes(b,n)
	if not halt and valid(a,n,true) and not _overlap(a,b,mini(n,bytes.size()+1),"strncpy"):
		bytes.resize(n)
		put_bytes(a,bytes)
	return a


func c_strcat(a: int, b: int) -> int:
	_put_text(a+c_bytes(a).size(),c_bytes(b),b,"strcat")
	return a


func c_strncat(a: int, b: int, n: int) -> int:
	_put_text(a+c_bytes(a).size(),c_bytes(b,_count(n)),b,"strncat")
	return a


func _at(p: int, position: int) -> int:
	return p+position if position >= 0 and not halt else 0


func c_strchr(p: int, c: int) -> int:
	var bytes := c_bytes(p)
	bytes.append(0)
	return _at(p,bytes.find(c & 255))


func c_strrchr(p: int, c: int) -> int:
	var bytes := c_bytes(p)
	bytes.append(0)
	return _at(p,bytes.rfind(c & 255))


func c_strstr(a: int, b: int) -> int:
	var bytes := c_bytes(a)
	var part := c_bytes(b)
	if part.is_empty():
		return _at(a,0)
	var i := bytes.find(part[0])
	while i >= 0 and i+part.size() <= bytes.size() and spend(2+(part.size() >> 9)):
		if bytes.slice(i,i+part.size()) == part:
			return _at(a,i)
		i = bytes.find(part[0],i+1)
	return 0


## První místo od start, kde znak je (among) nebo není v set. Jinak konec textu.
func _span(bytes: PackedByteArray, letters: PackedByteArray, start: int, among: bool) -> int:
	var first := start
	if letters.size() > 16:
		var table := PackedByteArray()
		table.resize(256)
		for c in letters:
			table[c] = 1
		spend(letters.size())
		while start < bytes.size() and (table[bytes[start]] == 1) != among:
			start += 1
	else:
		while start < bytes.size() and letters.has(bytes[start]) != among:
			start += 1
	spend(start-first)
	return start


func c_strspn(a: int, b: int) -> int:
	return _span(c_bytes(a),c_bytes(b),0,false)


func c_strcspn(a: int, b: int) -> int:
	return _span(c_bytes(a),c_bytes(b),0,true)


func c_strpbrk(a: int, b: int) -> int:
	var bytes := c_bytes(a)
	var i := _span(bytes,c_bytes(b),0,true)
	return _at(a,i if i < bytes.size() else -1)


func c_strtok(p: int, b: int) -> int:
	if p == 0:
		p = _token_at
		if p == 0:
			return 0
	var bytes := c_bytes(p)
	var letters := c_bytes(b)
	var start := _span(bytes,letters,0,false)
	if halt or start >= bytes.size():
		_token_at = 0
		return 0
	var end := _span(bytes,letters,start,true)
	_token_at = 0
	if end < bytes.size():
		write(p+end,CHAR,0)
		_token_at = p+end+1
	return p+start if not halt else 0


func c_strerror(n: int) -> int:
	if not n in _error_texts:
		var bytes: PackedByteArray = Headers.ERRORS.get(n,"Unknown error").to_ascii_buffer()
		bytes.append(0)
		_error_texts[n] = string_ptr(bytes,true)
	return _error_texts[n]


func errno_address() -> int:
	if errno_place == 0:
		errno_place = alloc(4,"static",true)
	return errno_place


func c_perror(p: int) -> void:
	var n: int = read(errno_address(),INT)
	var text: String = Headers.ERRORS.get(n,"Unknown error")+"\n"
	if p:
		text = c_string(p)+": "+text
	put(text.to_utf8_buffer(),3)


# ---------------------------------------------------------------- bloky paměti

func c_memcpy(a: int, b: int, n: int) -> int:
	if valid(a,n,true) and valid(b,n) and not _overlap(a,b,n,"memcpy"):
		copy(a,b,n)
	return a


func c_memmove(a: int, b: int, n: int) -> int:
	if valid(a,n,true) and valid(b,n):
		copy(a,b,n)
	return a


func c_memset(p: int, c: int, n: int) -> int:
	fill(p,c,n)
	return p


## Bajty, které program už zapsal.
func _ready_bytes(p: int, n: int) -> PackedByteArray:
	var data := snapshot(p,n)
	if data.is_empty():
		return PackedByteArray()
	if data.init.find(0) >= 0:
		uninitialized()
	return data.bytes


func c_memcmp(a: int, b: int, n: int) -> int:
	var x := _ready_bytes(a,n)
	var y := _ready_bytes(b,n)
	return _order(x,y) if not halt else 0


func c_memchr(p: int, c: int, n: int) -> int:
	return _at(p,_ready_bytes(p,n).find(c & 255))


func c_malloc(n: int) -> int:
	return alloc(n,"heap")


func c_calloc(count: int, n: int) -> int:
	@warning_ignore("integer_division")
	if count < 0 or n < 0 or (n and count > MAX_BYTES/n):
		return alloc(-1)
	return alloc(count*n,"heap",true)


func c_realloc(p: int, n: int) -> int:
	if p and not p in heap:
		release(p)
		return 0
	var fresh := alloc(n,"heap")
	if p and fresh:
		copy(fresh,p,mini(n,blocks[p >> 32].n))
		release(p)
	return fresh


func c_free(p: int) -> void:
	release(p)


# ---------------------------------------------------------------- řazení a hledání

func _items_ready(p: int, count: int, stride: int, writing: bool) -> bool:
	if count < 0 or count > MAX_BYTES or stride < 1 or stride > MAX_BYTES:
		fail("Zkontroluj počet a velikost prvků.","Check the number and size of the elements.")
		return false
	return count == 0 or valid(p,count*stride,writing)


func _ask(compare: int, a: int, b: int) -> int:
	steps += 2
	if steps >= limit:
		pause(line)
	if halt:
		return 0
	var result: Variant = invoke(compare,[a,b])
	return result if result is int and not halt else 0


## Řazení sléváním: porovnává prvky na jejich místě a přesune je až nakonec.
func c_qsort(p: int, count: int, stride: int, compare: int) -> void:
	if not _items_ready(p,count,stride,true) or count < 2:
		return
	checked_target(compare,"@cmp")
	frames += LIBRARY_DEPTH
	var order := range(count)
	var width := 1
	while width < count and not halt:
		var merged := []
		for start in range(0,count,2*width):
			var i := start
			var middle := mini(start+width,count)
			var j := middle
			var end := mini(start+2*width,count)
			while i < middle and j < end:
				if _ask(compare,p+order[i]*stride,p+order[j]*stride) <= 0:
					merged.append(order[i])
					i += 1
				else:
					merged.append(order[j])
					j += 1
				if halt:
					break
			if halt:
				break
			merged.append_array(order.slice(i,middle))
			merged.append_array(order.slice(j,end))
		order = merged
		width *= 2
	frames -= LIBRARY_DEPTH
	var data := snapshot(p,count*stride) if not halt else {}
	if data.is_empty():
		return
	var bytes := PackedByteArray()
	var init := PackedByteArray()
	for i: int in order:
		bytes.append_array(data.bytes.slice(i*stride,(i+1)*stride))
		init.append_array(data.init.slice(i*stride,(i+1)*stride))
	put_bytes(p,bytes,init)


func c_bsearch(key: int, p: int, count: int, stride: int, compare: int) -> int:
	if not _items_ready(p,count,stride,false) or count == 0:
		return 0
	checked_target(compare,"@cmp")
	frames += LIBRARY_DEPTH
	var low := 0
	var high := count
	var found := 0
	while low < high and not halt:
		@warning_ignore("integer_division")
		var middle := (low+high)/2
		var side := _ask(compare,key,p+middle*stride)
		if side == 0:
			found = p+middle*stride
			break
		if side < 0:
			high = middle
		else:
			low = middle+1
	frames -= LIBRARY_DEPTH
	return found if not halt else 0


# ---------------------------------------------------------------- čísla z textu

func _text(p: int) -> String:
	return c_bytes(p).get_string_from_ascii()


func _set_errno(n: int) -> void:
	write(errno_address(),INT,n)


func _to_whole(p: int, code: int) -> int:
	var whole := parse_whole(_text(p),10)
	if whole.over or convert_to(whole.value,code) != whole.value:
		return overflow(code)
	return whole.value


func c_atoi(p: int) -> int:
	return _to_whole(p,INT)


func c_atol(p: int) -> int:
	return _to_whole(p,LONG)


func c_atoll(p: int) -> int:
	return _to_whole(p,LONG)


func c_atof(p: int) -> float:
	return parse_real(_text(p)).value


func _parsed(p: int, end: int, base: int, unsigned: bool) -> int:
	var whole := parse_whole(_text(p),base,unsigned)
	if end and not halt:
		write(end,PTR,p+whole.end)
	if whole.over:
		_set_errno(34)
	return whole.value


func c_strtol(p: int, end: int, base: int) -> int:
	return _parsed(p,end,base,false)


func c_strtoll(p: int, end: int, base: int) -> int:
	return _parsed(p,end,base,false)


func c_strtoul(p: int, end: int, base: int) -> int:
	return _parsed(p,end,base,true)


func c_strtoull(p: int, end: int, base: int) -> int:
	return _parsed(p,end,base,true)


func c_strtod(p: int, end: int) -> float:
	var number := parse_real(_text(p))
	if end and not halt:
		write(end,PTR,p+number.end)
	return number.value


func c_strtof(p: int, end: int) -> float:
	return convert_to(c_strtod(p,end),FLOAT)


# ---------------------------------------------------------------- program

func c_exit(n: int) -> void:
	exited = true
	status = n
	halt = true


func c_abort() -> void:
	fail("Program ukončila funkce abort.","The program was ended by abort.")


func c_atexit(hook: int) -> int:
	if hooks.size() >= 32:
		return 1
	hooks.append(hook)
	return 0


func c_assert(ok: Variant) -> void:
	if not ok:
		fail("Podmínka assert neplatí.","Assertion failed.")


## Stejná posloupnost jako u překladače, kterým se ověřují úkoly.
func c_rand() -> int:
	_seed = (_seed*214013+2531011) & MASK
	return (_seed >> 16) & 0x7fff


func c_srand(n: int) -> void:
	_seed = n & MASK


## Čas ve hře nezávisí na skutečných hodinách, aby stejný program dopadl vždy stejně.
func c_time(p: int) -> int:
	var now: int = 1700000000+rt._rng.seed%100000
	if p:
		write(p,LONG,now)
	return now


func c_clock() -> int:
	return steps


func c_difftime(a: int, b: int) -> float:
	return float(a-b)


func _pair(t: String, first: int, second: int, code: int) -> Dictionary:
	var bytes := PackedByteArray()
	bytes.resize(size(t))
	if code == INT:
		bytes.encode_s32(0,first)
		bytes.encode_s32(4,second)
	else:
		bytes.encode_s64(0,first)
		bytes.encode_s64(8,second)
	var init := PackedByteArray()
	init.resize(bytes.size())
	init.fill(1)
	return {"bytes":bytes,"init":init}


func c_div(a: int, b: int) -> Dictionary:
	return _pair("div_t",arithmetic("/",a,b,INT),arithmetic("%",a,b,INT),INT)


func c_ldiv(a: int, b: int) -> Dictionary:
	return _pair("ldiv_t",arithmetic("/",a,b,LONG),arithmetic("%",a,b,LONG),LONG)


func c_abs(n: int) -> int:
	return absi(n) if n != -2147483648 else overflow(INT)


func c_labs(n: int) -> int:
	return absi(n) if n != MIN_LONG else overflow(LONG)


func c_llabs(n: int) -> int:
	return c_labs(n)
