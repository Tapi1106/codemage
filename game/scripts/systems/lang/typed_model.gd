extends RefCounted
## Popis typů, tříd a proměnných, se kterým pracuje překlad C# a Javy. Vztahy mezi typy řeší typed_types.gd.

enum {PRIM, CLASS, ARRAY, VAR, NULL, VOID, NULLABLE, WILD, HOLE, ERR, TUPLE}
## Druhy implicitního převodu. NO = nejde to.
enum {NO = -1, SAME, SUB, NUM, BOX, UNBOX, WRAP, LIFT, PAIRS, USER, LITERAL}


class Type extends RefCounted:
	var kind := CLASS
	var name := ""
	var args: Array = []            ## typové argumenty, prvek pole, prvky n-tice, hodnota za otazníkem, mez zástupce ?
	var info: Info = null
	var key := ""                   ## stejný klíč = stejný typ
	var id := ""                    ## klíč i se jmény prvků n-tic
	var names: Array = []           ## jména prvků n-tice
	var bounds: Array = []          ## horní meze typové proměnné
	var rules: Array = []           ## omezení C#: class, struct, new()
	var variance := ""              ## + nebo - u parametru rozhraní C# (out, in) a u zástupce Javy (extends, super)
	var rank := 1                   ## počet rozměrů pole C# [,]
	var open := false               ## obsahuje typovou proměnnou
	var supers := {}                ## Info -> Type, předpočítaní předkové

	func wipe() -> void:
		args = []
		bounds = []
		supers = {}
		info = null


## Třída, rozhraní, struktura, záznam, výčet nebo delegát, z knihovny i od hráče.
class Info extends RefCounted:
	var name := ""
	var key := ""
	var kind := "class"
	var lib := false
	var mods: Array = []
	var tparams: Array = []
	var borrowed := 0               ## kolik prvních typových parametrů patří vnější generické třídě
	var base: Type = null
	var ifaces: Array = []
	var fields := {}                ## jméno -> Field
	var methods := {}               ## jméno -> pole Method
	var ctors: Array = []
	var nested := {}                ## jméno -> Info
	var outer: Info = null
	var inner := false              ## objekt drží odkaz na vnější objekt
	var home: RefCounted = null     ## Context, ve kterém je místní třída
	var permits: Array = []
	var constants: Array = []       ## jména konstant výčtu
	var values := {}                ## číselné hodnoty konstant výčtu C#
	var under := "int"              ## podkladový typ výčtu C#
	var primary: Array = []         ## parametry záznamu nebo primárního konstruktoru (Param)
	var ast := {}
	var text := ""                  ## ještě nepřečtený popis členů knihovní třídy
	var slots := 0                  ## počet polí objektu i s předky
	var statics := 0
	var layout: Array = []          ## [Field, inicializace nebo null, Code] v pořadí zápisu
	var static_layout: Array = []
	var start: Code = null          ## statická inicializace
	var wakes := false              ## první použití třídy spustí statickou inicializaci její nebo (Java) předka
	var setup: Code = null          ## počáteční hodnoty polí objektu
	var captured: Array = []        ## [Local, slot pole] zachycené proměnné místní třídy
	var complete := false           ## místní třída je celá přeložená, captured už se nezmění
	var prefix := ""                ## začátek jmen funkcí, které knihovní třídu provádějí
	var full := ""                  ## celé jméno, jak ho vypíše GetType() nebo výjimka
	var self_type: Type = null
	var single: Variant = null      ## jediná abstraktní metoda rozhraní, false = žádná
	var flags := false
	var table := {}                 ## přepsané metody: Method -> Method, doplňuje se za běhu
	var index := 0
	var needed := false             ## knihovní členy už jsou přečtené

	func is_static() -> bool:
		return "static" in mods

	func is_abstract() -> bool:
		return "abstract" in mods or kind == "interface"

	func wipe() -> void:
		base = null
		ifaces = []
		fields = {}
		methods = {}
		ctors = []
		nested = {}
		outer = null
		home = null
		permits = []
		primary = []
		ast = {}
		layout = []
		static_layout = []
		start = null
		setup = null
		captured = []
		self_type = null
		single = null
		table = {}
		tparams = []


class Field extends RefCounted:
	var name := ""
	var type: Type
	var owner: Info
	var mods: Array = []
	var access := "public"
	var is_static := false
	var read_only := false
	var is_const := false
	var value: Variant = null       ## hodnota konstanty
	var slot := -1
	var ast := {}
	var getter: Method = null       ## vlastnost
	var setter: Method = null
	var init_only := false
	var required := false
	var property := false           ## vlastnost s vlastním kódem (samočinná je obyčejné pole)
	var auto := false               ## samočinná vlastnost
	var event := false
	var parameters: Array = []      ## indexer
	var given := false              ## má počáteční hodnotu
	var busy := false               ## právě se zjišťuje hodnota konstanty

	func wipe() -> void:
		owner = null
		type = null
		getter = null
		setter = null
		value = null
		ast = {}
		parameters = []


class Param extends RefCounted:
	var name := ""
	var type: Type
	var mode := ""                  ## ref, out, in
	var variadic := false
	var optional := false
	var value: RefCounted = null    ## výchozí hodnota (Node)
	var ast := {}


class Method extends RefCounted:
	var name := ""
	var owner: Info
	var tparams: Array = []
	var params: Array = []
	var ret: Type
	var mods: Array = []
	var access := "public"
	var is_static := false
	var is_abstract := false
	var extension := false
	var ctor := false
	var throws: Array = []
	var fn: Callable                ## knihovní funkce
	var code: Code = null           ## přeložené tělo
	var ast := {}
	var over: Array = []            ## metody, které přepisuje nebo provádí
	var least := 0                  ## nejmenší počet argumentů
	var api := ""                   ## volání hry
	var pure := false               ## výsledek nejde zahodit jako příkaz jen v kontrole (new, výraz)
	var hides := false
	var local: Local = null         ## místní funkce C#
	var field: Field = null         ## get nebo set vlastnosti
	var unwrap: Array = []          ## které argumenty knihovní funkce jsou String

	func variadic() -> bool:
		return not params.is_empty() and params[-1].variadic

	func wipe() -> void:
		owner = null
		tparams = []
		params = []
		ret = null
		code = null
		ast = {}
		over = []
		local = null
		field = null


## Přeložené tělo metody nebo lambdy.
class Code extends RefCounted:
	var name := ""
	var slots := 1
	var count := 0                  ## parametry; první je ve slotu first
	var first := 1
	var cells: Array = []           ## sloty parametrů, které sdílí lambda
	var pinned: Array = []          ## sloty proměnných sdílených s místní funkcí
	var body: RefCounted = null
	var value: RefCounted = null    ## výraz místo těla (lambda a metoda se šipkou)
	var height := 1
	var iterator := false
	var result: Type = null
	var types := -1                 ## slot se skutečnými typy generické metody
	var tparams: Array = []
	var statements := 0
	var line := 1
	var copies: Array = []          ## sloty parametrů, které jsou struktury a je nutné je zkopírovat
	var before: Array = []          ## u konstruktoru: volání předka a počáteční hodnoty polí

	func wipe() -> void:
		body = null
		value = null
		before = []
		result = null
		tparams = []


## Místní proměnná nebo parametr.
class Local extends RefCounted:
	var name := ""
	var type: Type
	var slot := 0
	var home: RefCounted = null     ## Context, ve kterém proměnná žije
	var cell := false               ## hodnota je v poli o jednom prvku, aby ji mohla sdílet lambda
	var uses: Array = []            ## uzly, kterým je potřeba říct, že je hodnota v buňce
	var fixed := ""                 ## proč ji nejde měnit: const, final, foreach, using, in
	var constant := false
	var value: Variant = null
	var by_ref := false
	var writes := 0
	var seen := {}                  ## první místo, kde ji čte lambda nebo místní třída (Java)
	var ast := {}
	var pattern := false
	var parameter := false
	var function: Method = null     ## místní funkce C#
	var read := false
	var loop := 0                   ## v kolika cyklech vznikla

	func wipe() -> void:
		home = null
		uses = []
		function = null
		type = null
		ast = {}
		seen = {}
