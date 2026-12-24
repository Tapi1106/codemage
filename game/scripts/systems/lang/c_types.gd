extends RefCounted
## Typ skládáme zevnitř ven. Např. int!*[3] je pole tří ukazatelů na const int.
## Adresy i long mají osm bajtů (LP64). Typy funkcí internujeme podle signatury.

const SIZES := {"char":1, "uchar":1, "bool":1, "short":2, "ushort":2,
	"int":4, "uint":4, "long":8, "ulong":8, "ll":8, "ull":8, "float":4, "double":8}
const ALIASES := {"size_t":"ulong", "int8_t":"char", "uint8_t":"uchar", "int16_t":"short",
	"uint16_t":"ushort", "int32_t":"int", "uint32_t":"uint", "int64_t":"long", "uint64_t":"ulong",
	"ptrdiff_t":"long", "Element":"int", "Event":"int", "_Bool":"bool"}
const MAX_BYTES := 1048576
const OPAQUE := ["Mage","World","Enemy","Familiar","Target","FILE"]
const LIB := {
	"stdio.h":{
		"printf":"int char!* ...", "snprintf":"int char* ulong char!* ...", "scanf":"int char!* ...",
		"puts":"int char!*", "putchar":"int int", "getchar":"int", "fgets":"char* char* int FILE*"},
	"string.h":{
		"strlen":"ulong char!*", "strcmp":"int char!* char!*", "strncmp":"int char!* char!* ulong",
		"strcpy":"char* char* char!*", "strncpy":"char* char* char!* ulong", "strcat":"char* char* char!*",
		"strchr":"char* char!* int", "strstr":"char* char!* char!*", "memcpy":"void* void* void!* ulong",
		"memset":"void* void* int ulong"},
	"stdlib.h":{
		"abs":"int int", "atoi":"int char!*", "strtol":"long char!* char** int",
		"qsort":"void void* ulong ulong @cmp*", "malloc":"void* ulong", "calloc":"void* ulong ulong",
		"realloc":"void* void* ulong", "free":"void void*", "exit":"void int"},
	"math.h":{"sqrt":"double double", "pow":"double double double", "fabs":"double double",
		"floor":"double double", "ceil":"double double"},
	"ctype.h":{"isalpha":"int int", "isdigit":"int int", "isspace":"int int", "toupper":"int int", "tolower":"int int"},
	"assert.h":{"assert":"void ?"},
	"stdbool.h":{}, "stdint.h":{}, "stddef.h":{}, "limits.h":{}, "codemage.h":{}
}
const GAME_TYPES := {
	"Vec2":"double x double y", "Damage":"int amount int element bool critical int pierce",
	"Spell":"bool hit int damage int element Target* target double speed int count",
	"Stats":"int hp int speed int magic int mana int regen"
}
const GAME_RET := {"hp":"int","maxHp":"int","mana":"int","maxMana":"int","pos":"Vec2","facing":"Vec2",
	"nearestEnemy":"Enemy*","enemies":"int","time":"double","distance":"double","weakness":"int",
	"isBoss":"bool","rand":"int","level":"int"}
const VECTORS := {"vec2_add":"Vec2 Vec2 Vec2", "vec2_sub":"Vec2 Vec2 Vec2", "vec2_scale":"Vec2 Vec2 double",
	"vec2_length":"double Vec2", "vec2_normalized":"Vec2 Vec2", "vec2_dot":"double Vec2 Vec2"}

var records := {}
var signatures := {"@cmp":{"t":"int","params":["void!*","void!*"]}}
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
	return plain(t) in SIZES and plain(t) not in ["float","double"]


static func promote(t: String) -> String:
	t = plain(t)
	return "int" if SIZES.get(t, 8) < 4 else t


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


func record(t: String, fields: Dictionary) -> void:
	var total := 0
	var align := 1
	for key in fields:
		var f: Dictionary = fields[key]
		var a := maxi(1, alignment(f.t))
		align = maxi(align, a)
		total += (a - total % a) % a
		f.offset = total
		total += size(f.t)
	records[t] = {"size":total + (align - total % align) % align, "align":align, "fields":fields}


static func label(t: String) -> String:
	var base := t.get_slice("*",0).get_slice("[",0).trim_suffix("!")
	var names := {"ull":"unsigned long long","ll":"long long","ulong":"unsigned long","uint":"unsigned int",
		"uchar":"unsigned char","ushort":"unsigned short"}
	return names.get(base,base)+t.substr(base.length())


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
