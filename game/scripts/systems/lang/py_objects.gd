extends RefCounted
## Hodnoty Pythonu. None je null; bool, int, float a str jsou přímo hodnoty GDScriptu, celé číslo mimo 64 bitů je
## PackedInt32Array (py_numbers.gd) a směr nebo pozice ze hry Vector2. Všechno ostatní je potomek Obj.

## Zvláštní výsledky. Vector2i se jako hodnota Pythonu nikdy neobjeví, takže stačí test "is Vector2i".
const FAIL := Vector2i(0, 0)        ## vznikla výjimka (rt.exc) nebo se běh zastavil (rt.dead)
const DONE := Vector2i(1, 0)        ## iterátor skončil
const UNSET := Vector2i(2, 0)       ## proměnná nemá hodnotu, atribut nebo klíč neexistuje
const CALL := Vector2i(3, 0)        ## výsledek dodá rámec rt.top, který se teprve provede (viz py_calls.gd)
const DEEP := 40                    ## od tohoto vnoření se kolekce uvolňuje zvlášť, viz Obj.deep


class Obj extends RefCounted:
	var cls: Type
	var d: Variant = null           ## atributy (Dictionary), null = objekt je mít nemůže


## Třída. Vestavěné třídy jsou společné všem běhům a neměnné, uživatelské patří jednomu.
class Type extends Obj:
	var name := ""
	var qualname := ""
	var module: Variant = "builtins"
	var bases: Array = []
	var mro: Array = []
	var all := {}                   ## třída -> true pro celé mro, rychlý test dědičnosti
	var ns := {}                    ## obsah těla třídy
	var cache := {}                 ## jméno -> nalezený atribut nebo UNSET
	var children: Array = []        ## potomci, kterým se musí při změně smazat cache
	var user := false               ## vznikla příkazem class nebo type()
	var library := false            ## ... v knihovně
	var layout: Type                ## nejbližší vestavěná třída, podle ní se tvoří instance
	var make := Callable()          ## vestavěný konstruktor func(rt, args, kw)
	var show := Callable()          ## vlastní výpis repr vestavěné třídy func(rt, object)
	var slots: Variant = null       ## povolené atributy při __slots__
	var final := false              ## nejde z ní dědit
	var data := {}                  ## jména atributů, které mají přednost před atributy instance (property, __set__)
	var guarded := false            ## třída má vlastní __getattribute__, __setattr__ nebo __delattr__
	var abstract: Array = []        ## jména abstraktních metod

	## Atribut podle mro, UNSET když není.
	func find(key: String) -> Variant:
		if cache.has(key):
			return cache[key]
		var out: Variant = UNSET
		for t: Type in mro:
			if t.ns.has(key):
				out = t.ns[key]
				break
		cache[key] = out
		return out

	## Přepočítá odvozené údaje po založení nebo změně třídy.
	func refresh() -> void:
		cache.clear()
		data = {}
		for base: Type in bases:
			for t: Type in ([base] if base.user else base.mro):   # vestavěné třídy znají jen vlastní jména
				data.merge(t.data)
		for key: String in ns:
			var value: Variant = ns[key]
			if value is Property or value is Slot or (value is Obj and not value is Type and value.cls != null
					and value.cls.user and (value.cls.find("__set__") is Obj or value.cls.find("__delete__") is Obj)):
				data[key] = true
		guarded = false
		for key in ["__getattribute__", "__setattr__", "__delattr__"]:
			var hook: Variant = find(key)
			guarded = guarded or (hook is Obj and not hook is Native)
		for child: Type in children:
			child.refresh()

	func is_a(other: Type) -> bool:
		return all.has(other)


## Seznam. deep je hloubka vnoření kolekcí; hlubší se při úklidu rozpojují po jedné, aby dlouhý řetěz nepřetekl zásobník.
class List extends Obj:
	var a: Array = []
	var deep := 0
	var kept := false               ## už ji zná úklid (rt.keep)


class Tuple extends Obj:
	var a: Array = []
	var deep := 0
	var key: Variant = null         ## základní tvar pro klíč slovníku, viz py_equal.gd


## Slovník: m má klíče v základním tvaru (viz key_of), odd původní podobu těch, které se liší (True, 1.0, n-tice).
class Dict extends Obj:
	var m := {}
	var odd := {}
	var kept := false
	var deep := 0

	func original(key: Variant) -> Variant:
		return odd[key] if odd.has(key) else key

	## Klíče v původní podobě.
	func keys() -> Array:
		var out := m.keys()
		if not odd.is_empty():
			for i in out.size():
				if odd.has(out[i]):
					out[i] = odd[out[i]]
		return out


## Množina: základní tvar -> původní hodnota. Patří sem i frozenset.
class SetObj extends Obj:
	var m := {}
	var key: Variant = null


## Instance potomka str, int nebo float.
class Value extends Obj:
	var v: Variant = null


class Func extends Obj:
	var name := ""
	var qualname := ""
	var code: Code
	var globals := {}
	var defaults: Array = []        ## hodnoty posledních pozičních parametrů
	var kw_defaults := {}
	var cells: Array = []
	var doc: Variant = null
	var annotations: Variant = null
	var active := 0                 ## kolikrát je právě rozběhnutá


class Bound extends Obj:
	var fn: Variant = null
	var me: Variant = null


## Vestavěná funkce: fn(rt, args, kw). U metod je první argument objekt.
class Native extends Obj:
	var name := ""
	var fn := Callable()
	var least := 0
	var most := -1                  ## -1 = bez omezení
	var keys: Variant = null        ## povolené pojmenované argumenty; null žádné, ["*"] všechny
	var owner: Type = null
	var me: Variant = null          ## funkce modulu a třídní metody nemají objekt
	var binds := false              ## chová se ve třídě jako funkce hráče (obal z lru_cache)


## Vestavěný atribut (get, set), třeba __name__ funkce.
class Slot extends Obj:
	var name := ""
	var read := Callable()          ## func(rt, object)
	var write := Callable()         ## func(rt, object, value); value UNSET = smazat


class Property extends Obj:
	var getter: Variant = null
	var setter: Variant = null
	var deleter: Variant = null
	var doc: Variant = null
	var name := ""


## classmethod a staticmethod
class Wrapper extends Obj:
	var fn: Variant = null


class Super extends Obj:
	var after: Type
	var me: Variant = null
	var start: Type                 ## čí mro se prochází


class Module extends Obj:
	var name := ""
	var path := ""                  ## soubor hráče, prázdný u knihovny


class Slice extends Obj:
	var start: Variant = null
	var stop: Variant = null
	var step: Variant = null


class RangeObj extends Obj:
	var start := 0
	var step := 1
	var count := 0


class Cell extends Obj:
	var v: Variant = UNSET


## Živý pohled na slovník: "keys", "values" nebo "items".
class View extends Obj:
	var of: Dict
	var what := ""


class Exc extends Obj:
	var args: Array = []
	var cause: Variant = null
	var context: Variant = null
	var suppress := false
	var live := false               ## právě se šíří
	var chained := false            ## jiná výjimka ji má v __context__
	var line := 0                   ## řádek v souboru hráče, 0 = ještě neurčený
	var file := ""
	var hint: Array = []            ## vlastní rada [česky, anglicky], jinak ji doplní py_advice.gd
	var info: Variant = null        ## podrobnost pro radu, třeba hledané jméno
	var place: Code = null          ## kde vznikla, kvůli jménům do rady


## Popis typu v anotaci: list[int], int | None.
class Alias extends Obj:
	var origin: Variant = null
	var args: Array = []


## functools.partial
class Partial extends Obj:
	var fn: Variant = null
	var args: Array = []
	var kw := {}


## Základ vestavěných iterátorů. next vrací hodnotu, DONE, FAIL nebo CALL.
class Iter extends Obj:
	static var type: Type           ## vnitřní třída nevidí proměnné skriptu, doplní _iterator_type()

	func _init() -> void:
		cls = type

	func next(_rt: Object) -> Variant:
		return DONE


## Přeložená funkce, modul nebo tělo třídy. Nic z běhu v ní není, takže ji sdílejí všechny běhy programu.
class Code extends RefCounted:
	var name := ""
	var qualname := ""
	var file := ""
	var line := 0
	var library := false            ## zdroj knihovny; chyba v něm se ukáže na řádku hráče
	var kind := ""                  ## def, lambda, comp, class nebo module
	var params: Array = []          ## jména: poziční, jen pojmenované, *args, **kw
	var positional := 0             ## kolik parametrů jde předat pořadím
	var positional_only := 0
	var keyword_only := 0
	var star := -1                  ## registr *args
	var star_star := -1
	var plain := true               ## jen poziční parametry
	var ops := PackedInt32Array()   ## instrukce, viz py_compiler.gd
	var lines := PackedInt32Array() ## řádek pro každé místo v ops
	var registers: Array = []       ## výchozí obsah registrů: místní proměnné UNSET, konstanty, pomocné hodnoty
	var cell_params: Array = []     ## registry parametrů, které používá vnořená funkce
	var cell_locals: Array = []
	var scratch := 0                ## registr na výsledky, které nikdo nečte
	var free: Array = []            ## registry, do kterých přijdou buňky z okolních funkcí
	var free_names: Array = []
	var outer: Array = []           ## registry okolní funkce, ze kterých se tyto buňky vezmou
	var loops: Array = []           ## [od, do] těla cyklů, pro počítání vnořených cyklů kouzla
	var names := {}                 ## jméno proměnné -> registr (pro locals())
	var guards: Array = []          ## zachycení výjimek [od, do, kam, registr výjimky, registr předchozí výjimky], vnitřní první
	var generator := false
	var watched := false            ## funkce main, viz _ran_main v python_runtime.gd
	var first_param := -1
	var doc: Variant = null


## Rozběhnutá funkce.
class Frame extends RefCounted:
	var code: Code
	var r: Array                    ## registry
	var pc := 0
	var back: Frame = null          ## kdo ji zavolal
	var target := 0                 ## registr volajícího, kam přijde výsledek
	var fn: Func = null
	var globals := {}
	var space: Variant = null       ## jména třídy, u modulu totéž co globals
	var made: Variant = null        ## u __init__ právě vytvořený objekt
	var plain := true               ## obyčejné volání: po návratu stačí uložit výsledek volajícímu
	var then: Array = []            ## dvojice [úprava výsledku, záchrana při výjimce], viz defer() v py_calls.gd
	var base := false               ## vnořený běh tady končí
	var handling: Variant = null    ## výjimka, kterou obsluhuje except
	var generator: Generator = null
	var traced := {}                ## proměnné, které už jsou v záznamu běhu


class Generator extends Iter:
	var frame: Frame
	var name := ""
	var qualname := ""
	var state := 0                  ## 0 nový, 1 čeká na yield, 2 běží, 3 skončil
	var result: Variant = null
	var wanted := -1                ## registr, kam přijde hodnota ze send()
	var inner: Variant = null       ## iterátor z yield from

	func next(rt: Object) -> Variant:
		return rt.resume(self, null)


# ---------------------------------------------------------------- vestavěné třídy

static var types := {}              ## jméno -> Type
static var TYPE := _root_type()
static var OBJECT: Type = types["object"]
static var NONE := builtin("NoneType")
static var INT := builtin("int")
static var BOOL := builtin("bool", INT)
static var FLOAT := builtin("float")
static var STR := builtin("str")
static var LIST := builtin("list")
static var TUPLE := builtin("tuple")
static var DICT := builtin("dict")
static var SET := builtin("set")
static var FROZENSET := builtin("frozenset")
static var RANGE := builtin("range")
static var SLICE := builtin("slice")
static var FUNCTION := builtin("function")
static var METHOD := builtin("method")
static var NATIVE := builtin("builtin_function_or_method")
static var GETSET := builtin("getset_descriptor")
static var PROPERTY := builtin("property")
static var CLASSMETHOD := builtin("classmethod")
static var STATICMETHOD := builtin("staticmethod")
static var SUPER := builtin("super")
static var MODULE := builtin("module")
static var CELL := builtin("cell")
static var CODE := builtin("code")
static var PARTIAL := builtin("partial", null, "functools")
static var ITERATOR := _iterator_type()
static var GENERATOR := builtin("generator")
static var ELLIPSIS := builtin("ellipsis")
static var NOT_IMPLEMENTED := builtin("NotImplementedType")
static var ALIAS := builtin("GenericAlias", null, "types")
static var UNION := builtin("UnionType", null, "types")
static var TYPE_VAR := builtin("TypeVar", null, "typing")     ## T ze zápisu class X[T], jméno je v args
static var DICT_KEYS := builtin("dict_keys")
static var DICT_VALUES := builtin("dict_values")
static var DICT_ITEMS := builtin("dict_items")
static var VECTOR := builtin("Vector2", null, "game")
static var HANDLE := {"Mage": builtin("Mage", null, "game"), "World": builtin("World", null, "game"),
	"Enemy": builtin("Enemy", null, "game"), "Familiar": builtin("Familiar", null, "game")}
static var DOTS := _single(ELLIPSIS)
static var NOT_HANDLED := _single(NOT_IMPLEMENTED)

const EXCEPTIONS := {
	"BaseException": "object", "Exception": "BaseException", "SystemExit": "BaseException", "KeyboardInterrupt": "BaseException",
	"GeneratorExit": "BaseException", "ArithmeticError": "Exception", "ZeroDivisionError": "ArithmeticError",
	"OverflowError": "ArithmeticError", "FloatingPointError": "ArithmeticError", "AssertionError": "Exception",
	"AttributeError": "Exception", "BufferError": "Exception", "EOFError": "Exception", "ImportError": "Exception",
	"ModuleNotFoundError": "ImportError", "LookupError": "Exception", "IndexError": "LookupError", "KeyError": "LookupError",
	"MemoryError": "Exception", "NameError": "Exception", "UnboundLocalError": "NameError", "OSError": "Exception",
	"FileNotFoundError": "OSError", "FileExistsError": "OSError", "PermissionError": "OSError", "IsADirectoryError": "OSError",
	"NotADirectoryError": "OSError", "TimeoutError": "OSError", "ConnectionError": "OSError", "ReferenceError": "Exception",
	"RuntimeError": "Exception", "NotImplementedError": "RuntimeError", "RecursionError": "RuntimeError", "StopIteration": "Exception",
	"StopAsyncIteration": "Exception", "SyntaxError": "Exception", "IndentationError": "SyntaxError", "TabError": "IndentationError",
	"SystemError": "Exception", "TypeError": "Exception", "ValueError": "Exception", "UnicodeError": "ValueError",
	"UnicodeDecodeError": "UnicodeError", "UnicodeEncodeError": "UnicodeError", "Warning": "Exception", "UserWarning": "Warning",
	"DeprecationWarning": "Warning", "RuntimeWarning": "Warning", "FutureWarning": "Warning", "SyntaxWarning": "Warning",
	"PendingDeprecationWarning": "Warning", "ImportWarning": "Warning", "ResourceWarning": "Warning",
}
static var BASE_EXCEPTION := _exception_types()


static func _root_type() -> Type:
	var object := Type.new()
	var type := Type.new()
	object.name = "object"
	type.name = "type"
	type.bases = [object]
	object.mro = [object]
	type.mro = [type, object]
	for t: Type in [object, type]:
		t.qualname = t.name
		t.cls = type
		t.layout = t
		for base in t.mro:
			t.all[base] = true
		types[t.name] = t
	return type


## Založí vestavěnou třídu; metody jí doplní soubor, který se o ni stará.
static func builtin(name: String, base: Type = null, module := "builtins") -> Type:
	if types.has(name):
		return types[name]
	var out := Type.new()
	out.cls = TYPE
	out.name = name
	out.qualname = name
	out.module = module
	out.bases = [base if base != null else types["object"]]
	out.mro = [out] + out.bases[0].mro
	for t in out.mro:
		out.all[t] = true
	out.layout = out
	types[name] = out
	return out


static func _iterator_type() -> Type:
	Iter.type = builtin("iterator")
	return Iter.type


static func _exception_types() -> Type:
	for name: String in EXCEPTIONS:
		builtin(name, types[EXCEPTIONS[name]])
	return types["BaseException"]


static func _single(type: Type) -> Obj:
	var out := Obj.new()
	out.cls = type
	return out


# ---------------------------------------------------------------- výroba hodnot

static func list(items: Array) -> List:
	var out := List.new()
	out.cls = LIST
	out.a = items
	return out


static func tuple(items: Array) -> Tuple:
	var out := Tuple.new()
	out.cls = TUPLE
	out.a = items
	return out


static func dict(items := {}) -> Dict:
	var out := Dict.new()
	out.cls = DICT
	out.m = items
	return out


static func value(content: Variant, type: Type) -> Value:
	var out := Value.new()
	out.cls = type
	out.v = content
	return out


static func set_of(items := {}, type := SET) -> SetObj:
	var out := SetObj.new()
	out.cls = type
	out.m = items
	return out


static func native(name: String, fn: Callable, least := 0, most := -1, keys: Variant = null, owner: Type = null) -> Native:
	var out := Native.new()
	out.cls = NATIVE
	out.name = name
	out.fn = fn
	out.least = least
	out.most = most
	out.keys = keys
	out.owner = owner
	return out


static func slot(name: String, read: Callable, write := Callable()) -> Slot:
	var out := Slot.new()
	out.cls = GETSET
	out.name = name
	out.read = read
	out.write = write
	return out


static func bound(fn: Variant, me: Variant) -> Bound:
	var out := Bound.new()
	out.cls = NATIVE if fn is Native else METHOD
	out.fn = fn
	out.me = me
	return out


static func range_of(start: int, step: int, count: int) -> RangeObj:
	var out := RangeObj.new()
	out.cls = RANGE
	out.start = start
	out.step = step
	out.count = count
	return out


static func module(name: String, content := {}) -> Module:
	var out := Module.new()
	out.cls = MODULE
	out.name = name
	out.d = content
	return out


static func alias(origin: Variant, args: Array, type := ALIAS) -> Alias:
	var out := Alias.new()
	out.cls = type
	out.origin = origin
	out.args = args
	return out


## Doplní vestavěné třídě metody. Popis: jméno -> [funkce, nejméně, nejvýš argumentů bez objektu, pojmenované].
static func methods(type: Type, table: Dictionary) -> void:
	for name: String in table:
		var row: Array = table[name]
		type.ns[name] = native(name, row[0], row[1] if row.size() > 1 else 0, row[2] if row.size() > 2 else (row[1] if row.size() > 1 else 0),
			row[3] if row.size() > 3 else null, type)
	seal(type)


## Doplní vestavěné třídě atributy. Popis: jméno -> čtení, nebo [čtení, zápis].
static func slots(type: Type, table: Dictionary) -> void:
	for name: String in table:
		var row: Variant = table[name]
		type.ns[name] = slot(name, row[0], row[1]) if row is Array else slot(name, row)
	seal(type)


## classmethod nebo staticmethod nad vestavěnou funkcí.
static func wrapped(name: String, fn: Callable, type: Type, least := 0, most := -1, keys: Variant = null) -> Wrapper:
	var out := Wrapper.new()
	out.cls = type
	out.fn = native(name, fn, least, most, keys)
	return out


## Po doplnění metod vestavěné třídy přepočítá, co z nich plyne.
static func seal(type: Type) -> void:
	type.cache.clear()
	type.data = {}
	for t: Type in type.mro:
		for name: String in t.ns:
			if t.ns[name] is Slot:
				type.data[name] = true
