extends RefCounted
## Hodnoty běžícího programu v JavaScriptu. undefined je null z GDScriptu, čísla jsou vždy float, texty String
## a pravdivost bool. Symbol je StringName, BigInt PackedInt32Array (js_bigint.gd). Zvláštní hodnoty používají Vector2i,
## protože ten se jinde v programu neobjeví a jde porovnat i jako klíč slovníku.

const Num := preload("res://scripts/systems/lang/js_number.gd")

const NULL := Vector2i(0, 0)        ## null z JavaScriptu
const TDZ := Vector2i(1, 0)         ## proměnná před svou deklarací
const HOLE := Vector2i(2, 0)        ## vynechané místo v poli
const SHORT := Vector2i(3, 0)       ## zbytek řetězu za ?. se přeskočí
const MISSING := Vector2i(4, 0)     ## vlastnost neexistuje

## Druh "chyby", kterou se generátor po return() vrací ze svého těla; catch ji nechytí, finally proběhne.
const RETURNING := "%return"
## Začátek symbolu a tím i klíče vlastnosti pojmenované symbolem. Znak ze soukromé oblasti Unicode text hráče nemá.
const SYMBOL := "\uE0F0"
const ITERATOR := &"\uE0F0@\uE0F1Symbol.iterator"
const ASYNC_ITERATOR := &"\uE0F0@\uE0F1Symbol.asyncIterator"
const HAS_INSTANCE := &"\uE0F0@\uE0F1Symbol.hasInstance"
const TO_PRIMITIVE := &"\uE0F0@\uE0F1Symbol.toPrimitive"
const TO_STRING_TAG := &"\uE0F0@\uE0F1Symbol.toStringTag"

const MAX_SAFE := 9007199254740991 * 1.0   ## zápis s tečkou by GDScript přečetl o jedničku menší

enum Op { ADD, SUB, MUL, LESS, GREATER, LESS_EQUAL, GREATER_EQUAL, SAME, NOT_SAME, DIV, MOD, POW, EQUAL, NOT_EQUAL,
	BIT_AND, BIT_OR, BIT_XOR, SHIFT_LEFT, SHIFT_RIGHT, SHIFT_UNSIGNED, IN, INSTANCE_OF }
enum Resume { NEXT, THROW, RETURN }  ## čím se pozastavený generátor pustí dál
const OPERATORS := {"+": Op.ADD, "-": Op.SUB, "*": Op.MUL, "<": Op.LESS, ">": Op.GREATER, "<=": Op.LESS_EQUAL,
	">=": Op.GREATER_EQUAL, "===": Op.SAME, "!==": Op.NOT_SAME, "/": Op.DIV, "%": Op.MOD, "**": Op.POW, "==": Op.EQUAL,
	"!=": Op.NOT_EQUAL, "&": Op.BIT_AND, "|": Op.BIT_OR, "^": Op.BIT_XOR, "<<": Op.SHIFT_LEFT, ">>": Op.SHIFT_RIGHT,
	">>>": Op.SHIFT_UNSIGNED, "in": Op.IN, "instanceof": Op.INSTANCE_OF}


## Proměnné jednoho volání funkce nebo jednoho průchodu blokem.
class Scope extends RefCounted:
	var vars: Array
	var parent: Scope
	var kept := false               ## drží ho funkce, po běhu se musí rozpojit

	func _init(values: Array, outer: Scope) -> void:
		vars = values
		parent = outer

	func clear() -> void:
		vars = []
		parent = null


class JsObject extends RefCounted:
	var kind := "Object"
	var props := {}                 ## vlastnosti, které vypíše Object.keys
	var hidden: Variant = null      ## vlastnosti mimo výčet: metody tříd, zpráva chyby
	var privates: Variant = null    ## soukromá pole #x podle třídy
	var proto: JsObject
	var frozen := false
	var closed := false             ## vlastnosti nejde přidávat
	var sealed := false             ## ani mazat
	var locked: Variant = null      ## omezení z defineProperty: klíč -> 1 nejde změnit, 2 nejde smazat, 3 obojí

	func _init(prototype: JsObject) -> void:
		proto = prototype

	func clear() -> void:
		props = {}
		hidden = null
		privates = null
		proto = null

	func hide(key: String, value: Variant) -> void:
		if hidden == null:
			hidden = {}
		hidden[key] = value


class JsArray extends JsObject:
	var items: Array

	func _init(prototype: JsObject, values: Array) -> void:
		super(prototype)
		kind = "Array"
		items = values

	func clear() -> void:
		super()
		items = []


## Map i Set. Set má jako hodnotu znovu klíč.
class JsMap extends JsObject:
	var entries := {}
	var stamps := {}                ## klíč -> kolikátý byl přidaný, aby průchod poznal nové a znovu přidané klíče
	var added := 0

	func put(key: Variant, value: Variant) -> void:
		if key is float and key == 0.0:
			key = 0.0  # -0 a 0 je tentýž klíč a zapisuje se jako 0
		if not entries.has(key):
			added += 1
			stamps[key] = added
		entries[key] = value

	func remove(key: Variant) -> bool:
		stamps.erase(key)
		return entries.erase(key)

	func clear() -> void:
		super()
		entries = {}
		stamps = {}


class JsIterator extends JsObject:
	var cursor: Cursor

	func clear() -> void:
		super()
		cursor = null


class JsPromise extends JsObject:
	enum { WAITING, DONE, REJECTED }
	var state := WAITING
	var result: Variant = null
	var reactions: Array = []       ## [při splnění, při odmítnutí, slib s výsledkem]
	var handled := false            ## někdo se o odmítnutí postará
	var line := 1                   ## kde vznikla chyba

	func _init(prototype: JsObject) -> void:
		super(prototype)
		kind = "Promise"

	func clear() -> void:
		super()
		result = null
		reactions = []


class JsAsyncGenerator extends JsObject:
	var flow: Flow
	var requests: Array = []        ## [jak pokračovat, hodnota, slib]
	var busy := false

	func _init(prototype: JsObject) -> void:
		super(prototype)
		kind = "AsyncGenerator"

	func clear() -> void:
		super()
		flow = null
		requests = []


## Okamžik v milisekundách od začátku roku 1970, NaN u neplatného data.
class JsDate extends JsObject:
	var time := 0.0

	func _init(prototype: JsObject, moment: float) -> void:
		super(prototype)
		kind = "Date"
		time = moment


class JsRegExp extends JsObject:
	var source := ""
	var flags := ""
	var engine: RefCounted          ## přeložený výraz, viz js_regex.gd

	func _init(prototype: JsObject) -> void:
		super(prototype)
		kind = "RegExp"


class JsFunction extends JsObject:
	var name := ""
	var node: RefCounted            ## FunctionNode hráčovy funkce
	var scope: Scope
	var native := Callable()        ## vestavěná funkce: (běh, this, argumenty) -> hodnota
	var data: Array = []            ## čím funkce vytvořená za běhu knihovnou pracuje, třeba slib u resolve
	var arity := 0
	var owner := 0                  ## jaké this vestavěná metoda potřebuje (Builtins.Needs)
	var api := ""                   ## volání hry ("Mage.hp"), jinak prázdné
	var class_node: RefCounted      ## ClassNode, když je to třída
	var parent: JsFunction          ## předek třídy
	var derived := false
	var fields: JsFunction          ## naplní soukromá a veřejná pole nového objektu
	var builds := ""                ## vestavěná třída, kterou jde vytvořit přes new
	var prototype: JsObject
	var bound: Array = []           ## [funkce, this, argumenty] po bind

	func clear() -> void:
		super()
		native = Callable()
		data.clear()
		node = null
		scope = null
		class_node = null
		parent = null
		fields = null
		prototype = null
		bound = []


## Vlastnost s getterem nebo setterem.
class Accessor extends RefCounted:
	var getter: JsFunction
	var setter: JsFunction


## Tělo generátoru nebo async funkce, které jde pozastavit. Běží na vlastním vlákně, viz js_threads.gd.
class Flow extends RefCounted:
	var name := ""
	var body := Callable()
	var worker: RefCounted
	var frames := 0
	var loops := 0                  ## cykly otevřené v pozastaveném těle
	var started := false
	var running := false
	var done := false
	var lost := false               ## zbyl z dřívějšího běhu, jeho vlákno už neexistuje
	var awaiting := false           ## stojí na await, ne na yield
	var how := 0
	var value: Variant = null       ## co jde dovnitř nebo ven
	var returning: Variant = null

	func clear() -> void:
		body = Callable()
		worker = null
		returning = null


## Průchod hodnotami. Pole a kolekce čte živě: co cyklus přidá na konec, to také projde.
class Cursor extends RefCounted:
	var source: Variant
	var mode: String                ## values, keys nebo entries
	var current: Variant = null
	var _index := 0
	var _keys: Array = []
	var _added := 0

	func _init(value: Variant, what: String) -> void:
		source = value
		mode = what

	func next(rt) -> bool:
		if source is String:
			if _index >= source.length():
				return false
			current = source[_index]
			_index += 1
			return true
		if source is JsArray:
			if _index >= source.items.size():
				source = ""
				_index = 0
				return false
			var item: Variant = source.items[_index]
			if item is Vector2i and item == HOLE:
				item = null
			_index += 1
			current = item if mode == "values" else (float(_index - 1) if mode == "keys" else rt.new_array([float(_index - 1), item]))
			return true
		if source is JsMap:
			while true:
				if _index >= _keys.size():
					if _added == source.added:
						break
					var from := _added
					_added = source.added
					_keys = source.entries.keys().filter(func(key): return source.stamps[key] > from)
					_index = 0
					continue
				var key: Variant = _keys[_index]
				_index += 1
				if _waits(key):
					current = key if mode == "keys" else (source.entries[key] if mode == "values" else rt.new_array([key, source.entries[key]]))
					return true
			source = ""
			_index = 0
		return false

	## Cyklus skončil dřív, než došly hodnoty. Generátor při tom provede své finally.
	func close(_rt) -> void:
		pass

	## Klíč z připravené várky, který mezitím nikdo nesmazal ani nepřidal znovu.
	func _waits(key: Variant) -> bool:
		return source.stamps.has(key) and source.stamps[key] <= _added

	## Klíče kolekce, které průchod teprve čekají.
	func remaining() -> Array:
		return [] if not source is JsMap else _keys.slice(_index).filter(_waits) + source.entries.keys().filter(func(key): return source.stamps[key] > _added)
