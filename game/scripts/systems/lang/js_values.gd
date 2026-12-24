extends RefCounted
## Hodnoty běžícího programu v JavaScriptu. undefined je null z GDScriptu, čísla jsou vždy float, texty String
## a pravdivost bool. Zvláštní hodnoty používají Vector2i, protože ten se jinde v programu neobjeví a jde porovnat i jako
## klíč slovníku.

const Num := preload("res://scripts/systems/lang/js_number.gd")

const NULL := Vector2i(0, 0)        ## null z JavaScriptu
const TDZ := Vector2i(1, 0)         ## proměnná před svou deklarací
const HOLE := Vector2i(2, 0)        ## vynechané místo v poli
const SHORT := Vector2i(3, 0)       ## zbytek řetězu za ?. se přeskočí
const MISSING := Vector2i(4, 0)     ## vlastnost neexistuje

const MAX_SAFE := 9007199254740991 * 1.0   ## zápis s tečkou by GDScript přečetl o jedničku menší

enum Op { ADD, SUB, MUL, LESS, GREATER, LESS_EQUAL, GREATER_EQUAL, SAME, NOT_SAME, DIV, MOD, POW, EQUAL, NOT_EQUAL,
	BIT_AND, BIT_OR, BIT_XOR, SHIFT_LEFT, SHIFT_RIGHT, SHIFT_UNSIGNED, IN, INSTANCE_OF }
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


class JsFunction extends JsObject:
	var name := ""
	var node: RefCounted            ## FunctionNode hráčovy funkce
	var scope: Scope
	var native := Callable()        ## vestavěná funkce: (běh, this, argumenty) -> hodnota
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

	## Klíč z připravené várky, který mezitím nikdo nesmazal ani nepřidal znovu.
	func _waits(key: Variant) -> bool:
		return source.stamps.has(key) and source.stamps[key] <= _added

	## Klíče kolekce, které průchod teprve čekají.
	func remaining() -> Array:
		return [] if not source is JsMap else _keys.slice(_index).filter(_waits) + source.entries.keys().filter(func(key): return source.stamps[key] > _added)
