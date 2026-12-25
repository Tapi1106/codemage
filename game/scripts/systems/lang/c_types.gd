extends RefCounted
## Typ skládáme zevnitř ven. Např. int!*[3] je pole tří ukazatelů na const int.
## Adresy i long mají osm bajtů (LP64). Typy funkcí internujeme podle signatury.

const Headers := preload("res://scripts/systems/lang/c_headers.gd")
const SIZES := {"char":1, "uchar":1, "bool":1, "short":2, "ushort":2,
	"int":4, "uint":4, "long":8, "ulong":8, "ll":8, "ull":8, "float":4, "double":8, "va_list":8}
const MAX_BYTES := 1048576
const OPAQUE := ["Mage","World","Enemy","Familiar","Target","FILE"]
const GAME_ALIASES := {"Element":"int", "Event":"int"}
## Kódy typů pro přístup do paměti za běhu.
enum {CHAR, UCHAR, BOOL, SHORT, USHORT, INT, UINT, LONG, ULONG, FLOAT, DOUBLE, PTR, RECORD, ARRAY, VOID}
const CODES := {"char":CHAR, "uchar":UCHAR, "bool":BOOL, "short":SHORT, "ushort":USHORT, "int":INT, "uint":UINT,
	"long":LONG, "ll":LONG, "ulong":ULONG, "ull":ULONG, "va_list":ULONG, "float":FLOAT, "double":DOUBLE, "void":VOID}
const GAME_TYPES := {
	"Vec2":"double x double y", "Damage":"int amount int element bool critical int pierce",
	"Spell":"bool hit int damage int element Target* target double speed int count",
	"Stats":"int hp int speed int magic int mana int regen"
}
const GAME_RET := {"hp":"int","maxHp":"int","mana":"int","maxMana":"int","pos":"Vec2","facing":"Vec2",
	"nearestEnemy":"Enemy*","enemies":"int","time":"double","distance":"double","weakness":"int",
	"isBoss":"bool","rand":"int","level":"int"}
const LIB_RECORDS := {"div_t":"int quot int rem", "ldiv_t":"long quot long rem"}
const VECTORS := {"vec2_add":"Vec2 Vec2 Vec2", "vec2_sub":"Vec2 Vec2 Vec2", "vec2_scale":"Vec2 Vec2 double",
	"vec2_length":"double Vec2", "vec2_normalized":"Vec2 Vec2", "vec2_dot":"double Vec2 Vec2"}

var records := {}
## "@cmp" je porovnání pro qsort a bsearch, "@hook" funkce pro atexit.
var signatures := {"@cmp":{"t":"int","params":["void!*","void!*"]},"@hook":{"t":"void","params":[]}}
var nicknames := {}               ## jak hráč pojmenoval bezejmennou strukturu
var arrays := {}
var functions := {}
var globals := []
var api_names := {}
var rt

static func plain(t: String) -> String:
	return t.trim_suffix("!")


static func pointer(t: String) -> bool:
	return plain(t).ends_with("*")


static func sub(t: String) -> String:
	t = plain(t)
	return t.left(t.rfind("[")) if t.ends_with("]") else t.left(-1)


static func decay(t: String) -> String:
	t = plain(t)
	return sub(t) + "*" if t.ends_with("]") else t


static func integer(t: String) -> bool:
	return plain(t) in SIZES and plain(t) not in ["float","double","va_list"]


static func promote(t: String) -> String:
	t = plain(t)
	return "int" if SIZES.get(t, 8) < 4 else t


static func arithmetic_type(t: String) -> bool:
	return plain(t) in SIZES and plain(t) != "va_list"


func type_code(t: String) -> int:
	t = plain(t)
	if t.ends_with("*"):
		return PTR
	if t in CODES:
		return CODES[t]
	return RECORD if t in records else ARRAY


static func common(a: String, b: String) -> String:
	a = promote(a)
	b = promote(b)
	for t in ["double","float","ull","ll","ulong","long","uint"]:
		if a == t or b == t:
			if t == "ll" and (a == "ulong" or b == "ulong"):
				return "ull"
			return t
	return "int"


func size(t: String) -> int:
	t = plain(t)
	if t.ends_with("*"):
		return 8
	if t in records:
		return records[t].size
	if t in arrays:
		return arrays[t].size
	return SIZES.get(t, 0)


func alignment(t: String) -> int:
	t = plain(t)
	if t in records:
		return records[t].align
	if t in arrays:
		return arrays[t].align
	return size(t)


## Rozloží členy struktury nebo unionu. members je pořadí pro inicializaci, fields hledání podle jména včetně
## členů bezejmenných struktur. Bitová pole se skládají jako v GCC na Linuxu.
func record(t: String, members: Array, overlay := false) -> void:
	var bits := 0
	var align := 1
	var total := 0
	var fields := {}
	for f in members:
		var a := maxi(1,alignment(f.t))
		if overlay:
			bits = 0
		if "bits" in f:
			var unit := size(f.t)*8
			@warning_ignore("integer_division")
			if f.bits == 0 or bits/unit != (bits+f.bits-1)/unit:
				bits += (unit-bits%unit)%unit
			@warning_ignore("integer_division")
			f.offset = bits/8
			f.shift = bits%8
			bits += f.bits
		else:
			bits += (a*8-bits%(a*8))%(a*8)
			@warning_ignore("integer_division")
			f.offset = bits/8
			bits += size(f.t)*8
		if f.name or not "bits" in f:
			align = maxi(align,a)
		@warning_ignore("integer_division")
		total = maxi(total,(bits+7)/8)
		if f.name:
			fields[f.name] = f
		elif not "bits" in f:
			var inner: Dictionary = records[plain(f.t)].fields
			for key in inner:
				var copy: Dictionary = inner[key].duplicate()
				copy.offset += f.offset
				fields[key] = copy
	records[t] = {"size":total+(align-total%align)%align, "align":align, "fields":fields, "union":overlay,
		"frozen":members.any(func(f): return frozen(f.t)),
		"members":members.filter(func(f): return f.name or not "bits" in f)}


## Hodnota jen pro čtení: const, nebo struktura s členem const.
func frozen(t: String) -> bool:
	while t.ends_with("]"):
		t = sub(t)
	return t.ends_with("!") or records.get(t,{}).get("frozen",false)


## Typ tak, jak ho hráč píše v C.
func label(t: String) -> String:
	_described = 0
	return _describe(t,"")


var _described := 0               ## dlouhý typ se vypíše jen zčásti


func _describe(t: String, inner: String) -> String:
	_described += 1
	if _described > 60:
		return "…"
	var constant := t.ends_with("!")
	t = plain(t)
	if t.ends_with("]"):
		var n := t.substr(t.rfind("["))
		return _describe(sub(t),(("("+inner+")") if inner.begins_with("*") else inner)+("[]" if n in ["[0]"] or n.begins_with("[~") else n))
	if t.ends_with("*"):
		return _describe(sub(t),"*"+("const"+(" " if inner else "") if constant else "")+inner)
	if t in signatures:
		var params: Array = signatures[t].params.map(func(p): return _describe(p,""))
		if signatures[t].get("variadic",false):
			params.append("...")
		return _describe(signatures[t].t,(("("+inner+")") if inner else "")+"("+(", ".join(params) if params else ("" if signatures[t].get("open",false) else "void"))+")")
	const NAMES := {"ull":"unsigned long long","ll":"long long","ulong":"unsigned long","uint":"unsigned int",
		"uchar":"unsigned char","ushort":"unsigned short"}
	return ("const " if constant else "")+NAMES.get(t,nicknames.get(t,t))+((" " if not inner.begins_with("[") else "")+inner if inner else "")


static func fit(n: int, t: String) -> int:
	if t == "bool":
		return int(n != 0)
	var bits: int = SIZES.get(t, 8) * 8
	if bits == 64:
		return n
	var mask := 1 << bits
	n &= mask - 1
	return n - mask if not t.begins_with("u") and n >= (mask >> 1) else n


static func api_label(api: String) -> String:
	return "rand_between" if api == "rand" else api.replace(".", "_").to_snake_case()


## GDScript spadne na dělení nejmenšího čísla číslem -1, tady vyjde zase nejmenší číslo.
@warning_ignore("integer_division")
static func signed_div(x: int, y: int) -> int:
	return -x if y == -1 else x/y


@warning_ignore("integer_division")
static func unsigned_div(x: int, y: int) -> int:
	if y < 0:
		return int(x < 0 and x >= y)
	if x >= 0:
		return x/y
	var q := (((x >> 1) & 0x7fffffffffffffff)/y) << 1
	var remainder := x-q*y
	return q+int(remainder < 0 or remainder >= y)


## Godot při neplatném UTF-8 vypisuje chybu i u jinak platného pole bajtů.
## Pro binární data použijeme jednobajtový převod.
static func decode(bytes: PackedByteArray) -> String:
	var i := 0
	while i < bytes.size():
		var lead := bytes[i]
		i += 1
		if lead < 128:
			continue
		var extra := 1 if lead < 224 else (2 if lead < 240 else 3)
		if lead < 194 or lead > 244 or i+extra > bytes.size():
			return bytes.get_string_from_ascii()
		var second := bytes[i]
		if (lead == 224 and second < 160) or (lead == 237 and second >= 160) or (lead == 240 and second < 144) or (lead == 244 and second >= 144):
			return bytes.get_string_from_ascii()
		for j in extra:
			if bytes[i] < 128 or bytes[i] >= 192:
				return bytes.get_string_from_ascii()
			i += 1
	return bytes.get_string_from_utf8()
