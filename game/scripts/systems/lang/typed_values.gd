extends "res://scripts/systems/lang/typed_model.gd"
## Hodnoty za běhu. Celá čísla jsou int, double je float, bool je bool, text je String. float je Vector3(x, 0, 0)
## (má přesnost 32 bitů), char je Vector2i(kód, 1) a Vec2 je Vector2, takže každou hodnotu poznáme i v kolekci.


class Thing extends RefCounted:
	var t: Type

	## Rozpojí odkazy, aby po běhu nezůstaly v paměti kruhy.
	func drop() -> void:
		pass


## Objekt třídy, struktury nebo záznamu.
class Obj extends Thing:
	var f: Array = []
	var outer: Obj = null
	var cap := {}                   ## Local -> hodnota zachycená místní třídou
	var ext := {}                   ## data knihovního předka, u výjimek zpráva a příčina

	func drop() -> void:
		f = []
		outer = null
		cap = {}
		ext = {}


class EnumVal extends Obj:
	var name := ""
	var v := 0


class Arr extends Thing:
	var a: Array = []
	var dims: Array = []            ## délky rozměrů pole C# [,]

	func drop() -> void:
		a = []


## Seznam, fronta, zásobník. ro: 0 jde měnit, 1 pevná délka (Arrays.asList), 2 jen pro čtení, 3 pohled na jiný seznam.
class Lst extends Thing:
	var a: Array = []
	var version := 0
	var ro := 0
	var cap := 0                    ## List.Capacity v C#

	func drop() -> void:
		a = []


## N-tice C#.
class Tup extends Thing:
	var a: Array = []

	func drop() -> void:
		a = []


## Lambda nebo odkaz na metodu.
class Fn extends Thing:
	var code: Code
	var self_value: Variant = null
	var caps: Array = []            ## zachycené hodnoty nebo buňky
	var slots: Array = []           ## kam v rámci patří
	var link: Variant = null        ## rámec okolní metody u místní funkce C#
	var native: Callable            ## knihovní funkce (Comparator.naturalOrder)
	var key: Variant = null         ## metoda, ze které lambda vznikla: kvůli porovnání a odhlášení z události
	var many: Array = []            ## složený delegát C#

	func drop() -> void:
		caps = []
		self_value = null
		link = null
		native = Callable()
		many = []


## Text Javy, který vznikl za běhu: == ho porovnává podle totožnosti.
class JStr extends RefCounted:
	var s := ""

	func _init(text: String) -> void:
		s = text


## long, short a další celá čísla uložená do Object, aby bylo poznat, co byla.
class Boxed extends RefCounted:
	var v := 0
	var t: Type

	func _init(value: int, type: Type) -> void:
		v = value
		t = type


## Obal pro knihovní objekty s vlastními daty (StringBuilder, Random, iterátor…).
class Holder extends Thing:
	var d: Variant = null
	var e: Variant = null
	var n := 0

	func drop() -> void:
		d = null
		e = null


## Podíl a zbytek čísel typu ulong, která jsou v paměti jako záporná.
static func divided(x: int, y: int) -> Array:
	if x >= 0 and y > 0:
		return [x / y, x % y]
	if y < 0:
		return [0, x] if x >= 0 or x < y else [1, x - y]
	var q := (((x >> 1) & 9223372036854775807) / y) << 1
	var rest := x - q * y
	return [q + 1, rest - y] if rest < 0 or rest >= y else [q, rest]


static func unsigned_text(n: int) -> String:
	if n >= 0:
		return str(n)
	var parts := divided(n, 10)
	return str(parts[0]) + str(parts[1])


static func wrap32(n: int) -> int:
	return ((n + 2147483648) & 4294967295) - 2147483648


## Zúžení celého čísla na typ dané šířky.
static func narrow(n: int, name: String) -> int:
	match name:
		"int":
			return ((n + 2147483648) & 4294967295) - 2147483648
		"byte_java", "sbyte":
			return ((n + 128) & 255) - 128
		"byte":
			return n & 255
		"short":
			return ((n + 32768) & 65535) - 32768
		"ushort", "char":
			return n & 65535
		"uint":
			return n & 4294967295
	return n
