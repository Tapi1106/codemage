extends "res://scripts/systems/lang/typed_statements.gd"
## Základ překladu C# a Javy: hlášky, metody a jejich proměnné, přístup k proměnným okolních metod a hledání jmen typů.

const Types = preload("res://scripts/systems/lang/typed_types.gd")
const Library = preload("res://scripts/systems/lang/typed_library.gd")
const Parser = preload("res://scripts/systems/lang/typed_parser.gd")
const JAVA_TWINS := {"string": "String", "bool": "boolean", "Bool": "boolean", "Boolean": "boolean", "Int": "int", "Double": "double",
	"integer": "int", "object": "Object", "decimal": "double", "Dictionary": "Map", "list": "List", "arraylist": "ArrayList", "Arraylist": "ArrayList",
	"Hashmap": "HashMap", "hashmap": "HashMap", "uint": "int", "const": "final"}
const CSHARP_TWINS := {"boolean": "bool", "Boolean": "bool", "Integer": "int", "integer": "int", "Int": "int", "ArrayList": "List", "HashMap": "Dictionary",
	"Map": "Dictionary", "list": "List", "dictionary": "Dictionary", "Str": "string", "str": "string", "Bool": "bool", "Set": "HashSet", "Scanner": "Console",
	"RuntimeException": "Exception", "IllegalArgumentException": "ArgumentException"}
## Skutečné třídy, které hra vědomě nemá: hráč se to má dozvědět, a ne hledat překlep.
const ABSENT := ["DateTime", "DateOnly", "TimeOnly", "DateTimeOffset", "TimeSpan", "Regex", "Task", "ValueTask", "Thread", "Timer", "Parallel", "Mutex", "Semaphore",
	"ConcurrentDictionary", "File", "Directory", "Path", "StreamReader", "StreamWriter", "FileStream", "HttpClient", "JsonSerializer", "BitArray", "Span", "Memory", "Process",
	"LocalDate", "LocalTime", "LocalDateTime", "Duration", "Period", "Instant", "ZonedDateTime", "DateTimeFormatter", "Date", "Calendar", "SimpleDateFormat", "Pattern", "Matcher",
	"ExecutorService", "Executors", "CompletableFuture", "Future", "ConcurrentHashMap", "CountDownLatch", "ReentrantLock", "BufferedReader", "InputStreamReader", "FileReader",
	"FileWriter", "PrintWriter", "Files", "Paths", "ProcessBuilder", "NumberFormat", "DecimalFormat"]


## Jedna metoda, lambda nebo místní funkce, jak ji vidí překlad.
class Context extends RefCounted:
	var code := Code.new()
	var parent: Context = null
	var kind := "method"            ## method, lambda, local
	var info: Info = null
	var is_static := false
	var ret: Type = null            ## null = typ výsledku se teprve zjišťuje
	var rets: Array = []            ## uzly z return, když se typ zjišťuje
	var scopes: Array = [{}]
	var caps: Array = []            ## [Local, slot], u lambdy i rámce okolních metod
	var frames := {}                ## Context -> slot se zachyceným rámcem
	var loops: Array = []
	var handlers: Array = []        ## typy výjimek, které kolem někdo chytá (Java)
	var throws: Array = []
	var method: Method = null
	var tparams := {}               ## jméno -> Type
	var types: Local = null         ## skrytý parametr s typy generické metody C#
	var checked := false
	var wraps := false              ## uvnitř unchecked: konstanta smí přetéct
	var iterator := false
	var ctor := false
	var early := false              ## objekt ještě není hotový: počáteční hodnota pole C#, argumenty super(…)
	var field: Field = null         ## pole, jehož počáteční hodnota se překládá
	var void_lambda := false
	var caught: Array = []          ## sloty zachycených výjimek pro samotné throw;
	var depth := 0                  ## kolik cyklů je kolem

	func wipe() -> void:
		parent = null
		info = null
		scopes = []
		caps = []
		frames = {}
		loops = []
		method = null
		field = null
		types = null
		rets = []


var rt: RefCounted
var L: Types
var java := false
var ctx: Context
var globals := {}               ## jméno -> Info tříd programu
var infos: Array = []           ## všechny třídy hráče
var short := {}                 ## import java.util.Map.Entry: Entry -> Info
var with_imports := false       ## Java: knihovní třídy se musí importovat
var summons := false            ## program vyvolává pomocníka
var spaces := {}                ## načtené jmenné prostory C#
var homes := {}                 ## jmenné prostory, které program sám zakládá
var named := {}                 ## using Jmeno = Typ;
var imported: Array = []        ## třídy z using static
var trash: Array = []           ## objekty s kruhovými odkazy, které se po použití programu rozpojí
var u: Variant = {}             ## nepřiřazené proměnné; false = možná přiřazená, null = sem se program nedostane
var dead := 0                  ## překládá se kód, kam se program nedostane; skok z něj nikam nevede
var split: Variant = null       ## [stav, když poslední výraz platí, stav, když neplatí]
var yes: Variant = null         ## totéž po test()
var no: Variant = null
var silent := 0                 ## zkouška: chyby se jen počítají
var trouble := false            ## ve zkoušce nastala chyba
var errors: Array = []
var _statement_failed := false
var later: Variant = null       ## omezení typových argumentů se ověří, až budou známí předci všech tříd


## Jméno typu ve výrazu, před tečkou.
class TypeName extends Expr:
	var of: Type


## Jméno metody bez závorek nebo to, co se právě volá.
class Group extends Expr:
	var methods: Array = []
	var target: Expr = null         ## objekt před tečkou
	var from: Type = null           ## typ, na kterém se metoda hledala
	var direct := false             ## base.X
	var static_only := false
	var instance := true            ## je k dispozici this
	var hops := 0
	var more: Array = []            ## rozšiřující metody C#


# ---------------------------------------------------------------- co doplní potomci

func expr(_a: Dictionary, _want: Type = null) -> Expr:
	return null


## Jako expr, ale vrátí i jméno typu nebo metody.
func operand(_a: Dictionary, _want: Type = null) -> Expr:
	return null


func block(_list: Array, _own := true) -> Block:
	return null


# ---------------------------------------------------------------- hlášky

func err(at: Dictionary, cs: String, en: String, hint_cs := "", hint_en := "", code := "type", severity := "error") -> void:
	if silent > 0:
		if severity == "error":
			trouble = true
		return
	if severity == "error":
		if _statement_failed:
			return
		_statement_failed = true
	if hint_cs == "":
		hint_cs = "Zkontroluj označené místo."
		hint_en = "Check the marked place."
	errors.append([at.get("l", 1), at.get("c", 1), at.get("n", 1), code, cs, en, hint_cs, hint_en, severity])


## Počet se správným tvarem slova: 1 parametr, 2 parametry, 5 parametrů.
func counted(n: int, one: String, few: String, many: String) -> String:
	return "%d %s" % [n, one if n == 1 else (few if n > 1 and n < 5 else many)]


func counted_en(n: int, word: String) -> String:
	return "%d %s%s" % [n, word, "" if n == 1 else "s"]


func warn(at: Dictionary, cs: String, en: String, hint_cs: String, hint_en: String) -> void:
	err(at, cs, en, hint_cs, hint_en, "warning", "warning")


func bad() -> Expr:
	var n := Expr.new()
	n.t = L.err_t
	return n


func show(t: Type) -> String:
	return L.show(t)


## Nejpodobnější jméno: překlep, velikost písmen.
func nearest(name: String, names: Array) -> String:
	var best := ""
	var score := 0.0
	var low := name.to_lower()
	for other in names:
		if other == name or other.begins_with("$"):
			continue
		var s := 1.0 if other.to_lower() == low else name.similarity(other)
		if s < 0.99 and absi(other.length() - name.length()) <= 2 and _is_swap(name, other):
			s = 0.95
		if s > score:
			score = s
			best = other
	return best if score >= 0.6 else ""


func _is_swap(a: String, b: String) -> bool:
	if a.length() != b.length():
		return a.similarity(b) >= 0.6
	var wrong := 0
	for i in a.length():
		wrong += int(a[i] != b[i])
	return wrong <= 2 and a.length() > 2


# ---------------------------------------------------------------- uzly

## Doplní uzlu typ, řádek a výšku podle dětí.
func made(n: Expr, a: Dictionary, t: Type, kids: Array = []) -> Expr:
	n.t = t
	n.l = a.get("l", 1)
	for k in kids:
		if k != null and k.h >= n.h:
			n.h = k.h + 1
	return n


func const_node(v: Variant, t: Type, a: Dictionary) -> Expr:
	var n := Const.new()
	n.cv = v
	return made(n, a, t)


func pair(n: Pair, a: Expr, b: Expr, at: Dictionary, t: Type) -> Expr:
	n.a = a
	n.b = b
	return made(n, at, t, [a, b])


func get_slot(slot: int, t: Type) -> Expr:
	var n := Get.new()
	n.slot = slot
	n.t = t
	return n


func new_slot() -> int:
	ctx.code.slots += 1
	return ctx.code.slots - 1


func fresh_place(v: Local) -> Fresh:
	var n := Fresh.new()
	n.local = v
	n.slot = v.slot
	n.cell = v.cell
	n.t = v.type
	n.name = v.name
	v.uses.append(n)
	return n


# ---------------------------------------------------------------- přiřazenost proměnných

func join(a: Variant, b: Variant) -> Variant:
	if a == null:
		return b
	if b == null or is_same(a, b) or a.is_empty() and b.is_empty():
		return a
	var out := {}
	for v in a:
		out[v] = a[v] and b.get(v, false)
	for v in b:
		if not a.has(v):
			out[v] = false
	return out


func is_set(v: RefCounted) -> bool:
	return u == null or not u.has(v)


func mark_set(v: RefCounted) -> void:
	if u != null and u.has(v):
		u = u.duplicate()
		u.erase(v)


func mark_unset(v: RefCounted) -> void:
	if u != null:
		u = u.merged({v: true})


# ---------------------------------------------------------------- metody a proměnné

func open_context(kind: String, info: Info, is_static: bool, ret: Type) -> Context:
	var c := Context.new()
	c.kind = kind
	c.info = info
	c.is_static = is_static
	c.ret = ret
	c.parent = ctx
	c.code.result = ret
	if kind == "local":
		c.code.slots = 2
		c.code.first = 2
	trash.append(c)
	trash.append(c.code)
	ctx = c
	return c


func close_context() -> Context:
	var c := ctx
	ctx = c.parent
	return c


func push() -> void:
	ctx.scopes.append({})


func pop() -> void:
	var gone: Dictionary = ctx.scopes.pop_back()
	if java or ctx.scopes.is_empty():
		return
	# C# nedovolí založit proměnnou se jménem, které už použil vnitřní blok.
	var inner: Dictionary = ctx.scopes[-1].get_or_add("$inner", {})
	for name in gone:
		if gone[name] is Local:
			inner[name] = true
	inner.merge(gone.get("$inner", {}))


## Založí místní proměnnou. at = místo jména.
func declare(name: String, t: Type, at: Dictionary, fixed := "") -> Local:
	var v := Local.new()
	v.name = name
	v.type = t
	v.home = ctx
	v.fixed = fixed
	v.ast = at
	v.loop = ctx.depth
	v.slot = new_slot()
	trash.append(v)
	if name == "_" and java or name == "":
		return v
	_check_shadow(name, at)
	ctx.scopes[-1][name] = v
	return v


func _check_shadow(name: String, at: Dictionary) -> void:
	var c := ctx
	if c.scopes[-1].has("$inner") and c.scopes[-1]["$inner"].has(name):
		err(at, "Jméno %s už používá blok nad tímto řádkem." % name, "A block above already uses the name %s." % name,
			"Zvol jiné jméno, nebo proměnnou založ před blokem.", "Choose another name or declare the variable before the block.", "name")
		return
	while c != null:
		for scope: Dictionary in c.scopes:
			var other: Variant = scope.get(name)
			if other is Local and not (java and other.pattern and u != null and u.has(other)):
				if c != ctx and not java:           # lambda a místní funkce C# smí vnější jméno překrýt
					return
				err(at, "Jméno %s už v této metodě je." % name, "The name %s is already used in this method." % name,
					"Zvol jiné jméno, nebo smaž typ a proměnnou jen přiřaď.", "Choose another name, or remove the type to assign the existing variable.", "name")
				return
		if c.kind == "method":
			break
		c = c.parent


## Místní proměnná nebo místní třída podle jména: [Local nebo Info, Context], prázdné pole = není.
func find_local(name: String, from: Context) -> Array:
	var c := from
	while c != null:
		for i in range(c.scopes.size() - 1, -1, -1):
			if c.scopes[i].has(name):
				var v: Variant = c.scopes[i][name]
				if v is Local and v.pattern and java and u != null and u.has(v):
					continue
				return [v, c]
		if c.kind == "method":
			break
		c = c.parent
	return []


## Uzel, který čte a zapisuje proměnnou, ať je v kterékoli okolní metodě.
func reach(v: Local, from: Context) -> Place:
	var out := _reach(v, from)
	out.local = v
	return out


func _reach(v: Local, from: Context) -> Place:
	if v.home == from:
		var n := Get.new()
		n.slot = v.slot
		n.cell = v.cell or v.by_ref
		n.t = v.type
		n.name = v.name
		if not v.by_ref:
			v.uses.append(n)
		return n
	match from.kind:
		"local":
			var n := Far.new()
			n.inner = reach(v, from.parent)
			n.t = v.type
			n.h = n.inner.h + 1
			return n
		"lambda":
			var slot := _capture(v, from)
			var n := Get.new()
			n.slot = slot
			n.cell = not java or v.by_ref
			n.t = v.type
			n.name = v.name
			return n
	var n := Captured.new()
	n.local = v
	n.owner = _captured_owner(v, from)
	n.t = v.type
	n.h = n.owner.h + 1
	return n


func _capture(v: Local, from: Context) -> int:
	for c in from.caps:
		if is_same(c[0], v):
			return c[1]
	if not java and not v.by_ref and not v.cell:
		_make_cell(v)
	from.code.slots += 1
	from.caps.append([v, from.code.slots - 1])
	return from.code.slots - 1


func _make_cell(v: Local) -> void:
	v.cell = true
	for n in v.uses:
		n.cell = true
	if v.parameter:
		v.home.code.cells.append(v.slot)


## Metoda místní třídy najde proměnnou v objektu, který si ji při vzniku uložil.
func _captured_owner(v: Local, from: Context) -> Expr:
	var hops := 0
	var info := from.info
	while info != null:
		if info.home != null and _visible_from(v, info.home):
			if not v in info.captured:
				info.captured.append(v)
			break
		info = info.outer
		hops += 1
	if hops == 0:
		return This.new()
	var n := Outer.new()
	n.hops = hops
	return n


func _visible_from(v: Local, c: Context) -> bool:
	while c != null:
		if v.home == c:
			return true
		if c.kind == "method":
			return false
		c = c.parent
	return false


## Co si lambda při vzniku uloží: buňky a hodnoty z okolní metody.
func capture_nodes(c: Context, into: Context) -> Array:
	var out := []
	for entry in c.caps:
		if entry[0] is Local:
			out.append(_cell_of(entry[0], into))
		else:
			out.append(frame_of(entry[0], into))
	return out


func _cell_of(v: Local, from: Context) -> Expr:
	if v.home == from:
		var n := Cell.new()
		n.slot = v.slot
		return n
	if from.kind == "local":
		var n := FarCell.new()
		n.inner = _cell_of(v, from.parent)
		n.h = n.inner.h + 1
		return n
	if from.kind == "lambda":
		var n := Cell.new()
		n.slot = _capture(v, from)
		return n
	return reach(v, from)


## Rámec metody home z metody from.
func frame_of(home: Context, from: Context) -> Expr:
	if home == from:
		return Frame.new()
	if from.kind == "local":
		var n := FarCell.new()
		n.inner = frame_of(home, from.parent)
		n.h = n.inner.h + 1
		return n
	for entry in from.caps:
		if is_same(entry[0], home):
			var known := Cell.new()
			known.slot = entry[1]
			return known
	from.code.slots += 1
	from.caps.append([home, from.code.slots - 1])
	var n := Cell.new()
	n.slot = from.code.slots - 1
	return n


# ---------------------------------------------------------------- typy z kódu

func type_of(a: Dictionary, may_void := false) -> Type:
	match a.k:
		"bad":
			return L.err_t
		"arr_ty":
			var element := type_of(a.a)
			return element if element.kind == ERR else L.array(element, a.rank)
		"null_ty":
			return L.nullable(type_of(a.a))
		"tup_ty":
			var items := []
			for x in a.items:
				items.append(type_of(x))
			return L.tuple(items, a.names)
		"wild":
			return L.any_t if a.v == "" else L.wild(a.v, type_of(a.a))
	var name: String = a.s
	if name == "void":
		if not may_void:
			err(a, "Typ void smí mít jen metoda.", "Only a method can be void.")
		return L.void_t
	if a.args.is_empty():
		var simple: Variant = L.prims.get("bool" if name == "boolean" and java else name)
		if simple != null and not (java and name == "bool"):
			return simple
		if not java and name == "string":
			return L.string_t
		if not java and name == "object":
			return L.object_t
		var v := _type_variable(name)
		if v != null:
			return v
		if named.has(name):
			var alias: Dictionary = named[name]
			named.erase(name)                    # typ se může jmenovat stejně jako jeho zkratka
			var t := type_of(alias)
			named[name] = alias
			return t
	var args := []
	for x in a.args:
		var t := type_of(x)
		if java and t.kind == PRIM:
			err(x, "Do <> nejde dát %s." % show(t), "%s cannot be used inside <>." % show(t), "Napiš %s." % L.JAVA_BOXES[t.name], "Write %s." % L.JAVA_BOXES[t.name])
			t = L.boxed(t)
		elif not java and t.kind == VOID:
			t = L.err_t
		args.append(t)
	var info := find_type(name, a.get("unbound", args.size()))
	if info != null and a.has("generic_open") and info.tparams.size() == a.unbound:
		return L.make(info, info.tparams)
	if info == null and not java and not args.is_empty():
		info = L.generic(name, 0)                    # Dictionary<string>: jméno sedí, jen počet typů ne
	if info == null:
		_unknown_type(a, name)
		return L.err_t
	check_space(info, a)
	if java and a.has("generic") and args.is_empty() and not a.has("diamond"):
		err(a, "Do <> patří typ.", "A type belongs inside <>.", "Napiš například %s<Integer>." % name, "Write for example %s<Integer>." % name)
	args = whole_arguments(info, args)
	if args.size() != info.tparams.size() and not (java and args.is_empty()):
		var count := info.tparams.size() - (info.borrowed if args.size() != info.tparams.size() - info.borrowed else 0)
		if count == 0:
			err(a, "Typ %s nemá typové parametry." % info.name, "The type %s takes no type arguments." % info.name, "Smaž <…>.", "Remove <…>.")
		else:
			err(a, "Typ %s chce v <> %s." % [info.name, counted(count, "typ", "typy", "typů")], "The type %s needs %s in <>." % [info.name, counted_en(count, "type")],
				"Napiš například %s<%s>." % [info.name, ", ".join(["string", "int", "int", "int"].slice(0, count)) if not java else ", ".join(["String", "Integer", "Integer", "Integer"].slice(0, count))],
				"Write for example %s<%s>." % [info.name, ", ".join(["string", "int", "int", "int"].slice(0, count)) if not java else ", ".join(["String", "Integer", "Integer", "Integer"].slice(0, count))])
		return L.err_t
	if not args.is_empty():
		_check_bounds(info, args, a)
	return L.make(info, args)


## Vnořená třída generické třídy má i její typové argumenty: Uzel uvnitř Seznam<T> je Seznam<T>.Uzel.
func whole_arguments(info: Info, args: Array, from: Type = null) -> Array:
	if info.borrowed == 0 or args.size() != info.tparams.size() - info.borrowed:
		return args
	if from != null:
		return from.args + args if from.args.size() == info.borrowed else args
	var c := ctx
	while c != null:
		var home := c.info
		while home != null:
			var t: Type = L.as_super(home.self_type, info.outer) if home.self_type != null else null
			if t != null and t.args.size() == info.borrowed:
				return t.args + args
			c = home.home if home.home != null else c
			home = home.outer
		c = c.parent
	return args


func _check_bounds(info: Info, args: Array, a: Dictionary) -> void:
	if later != null:
		later.append([info, args, a])
		return
	var map := {}
	for i in args.size():
		map[info.tparams[i].key] = args[i]
	var first: int = args.size() - a.args.size()
	for i in range(first, args.size()):
		var t: Type = args[i]
		if t.kind == WILD:
			continue
		if not L.allowed(info.tparams[i], t, map) or not java and "new" in info.tparams[i].rules and not has_default_constructor(t):
			err(a.args[i - first], "Typ %s nesplňuje omezení parametru %s." % [show(t), info.tparams[i].name], "The type %s does not satisfy the constraint of %s." % [show(t), info.tparams[i].name],
				"Podívej se, co po něm třída %s chce." % info.name, "Look at what the class %s requires from it." % info.name)
			return


func has_default_constructor(t: Type) -> bool:
	if t.kind == VAR:
		return "new" in t.rules or "struct" in t.rules
	if t.kind != CLASS or not L.is_ref(t):
		return t.kind != ARRAY
	if t.info.is_abstract():
		return false
	L.members(t.info)
	return t.info.ctors.is_empty() or t.info.ctors.any(func(m): return m.least == 0)


func _type_variable(name: String) -> Type:
	var c := ctx
	while c != null:
		if c.tparams.has(name):
			return c.tparams[name]
		if c.kind == "method" and c.info != null and c.info.home != null and _class_variable(name, c.info) == null:
			c = c.info.home
			continue
		c = c.parent if c.kind != "method" else null
	return _class_variable(name, ctx.info) if ctx != null else null


func _class_variable(name: String, info: Info) -> Type:
	while info != null:
		for t: Type in info.tparams:
			if t.name == name:
				return t
		if java and info.kind in ["record", "enum", "interface"]:
			break
		info = info.outer
	return null


## Třída podle jména: místní, vnořená, z programu, z knihovny.
func find_type(name: String, count := 0) -> Info:
	if named.has(name) and count == 0:
		return L.info_of(type_of({"k": "ty", "s": name, "args": [], "l": 1, "c": 1, "n": 1}))
	if "." in name:
		var before := name.get_basename()
		while before != "":
			if homes.has(before):
				return find_type(name.substr(before.length() + 1), count)
			before = before.get_basename() if "." in before else ""
		var outer := find_type(name.get_slice(".", 0))
		var rest := name.substr(name.find(".") + 1)
		if outer != null:
			while outer != null and rest != "":
				var part := rest.get_slice(".", 0)
				rest = rest.substr(part.length() + 1) if "." in rest else ""
				outer = _nested(outer, part)
			return outer
		var whole: Info = L.generic(name, count) if L.known(name) else null
		if whole != null:
			return whole
		var last := name.get_slice(".", name.get_slice_count(".") - 1)     # System.Text.StringBuilder
		var full: Info = L.generic(last, count)
		return full if full != null and full.full.get_slice("`", 0) == name else null
	var c := ctx
	while c != null:
		var found := find_local("class " + name, c)
		if not found.is_empty():
			return found[0]
		var info := c.info
		while info != null:
			if info.name == name and info.name != "":
				return info
			var inner := _nested(info, name)
			if inner != null:
				return inner
			if info.home != null:
				break
			info = info.outer
		c = info.home if info != null else null
	if globals.has(name):
		return globals[name]
	if short.has(name):
		return short[name]
	var lib: Info = L.generic(name, count)
	if lib != null and (lib.name != name or name == "Functions" or name in ["Enumerable", "KeyCollection", "ValueCollection", "CollectionExtensions"] and name != "Enumerable" or "." in lib.key and java):
		if not L.aliases.has(name):
			return null
	return lib


func _nested(info: Info, name: String) -> Info:
	if info.nested.has(name):
		return info.nested[name]
	if info.lib:
		return L.info(info.name + "." + name) if L.known(info.name + "." + name) else null
	if info.base != null and info.base.info != null:
		var found := _nested(info.base.info, name)
		if found != null:
			return found
	for i in info.ifaces:
		if i.info != null:
			var found := _nested(i.info, name)
			if found != null:
				return found
	return null


## Třída, která v jazyce je, ale hra ji nemá.
func absent(a: Dictionary, name: String) -> bool:
	if not name in ABSENT:
		return false
	err(a, "Třídu %s hra nemá." % name, "The game does not support the class %s." % name, "Vystač si s kolekcemi, texty a čísly.", "Use collections, strings and numbers instead.", "name")
	return true


func _unknown_type(a: Dictionary, name: String) -> void:
	if absent(a, name):
		return
	var twins: Dictionary = JAVA_TWINS if java else CSHARP_TWINS
	if twins.has(name):
		err(a, "Typ %s v %s není." % [name, "Javě" if java else "C#"], "%s has no type %s." % ["Java" if java else "C#", name],
			"Napiš %s." % twins[name], "Write %s." % twins[name], "name")
		return
	var close := nearest(name, type_names())
	if close != "":
		err(a, "Neznámý typ %s." % name, "Unknown type %s." % name, "Nemyslíš %s?" % close, "Did you mean %s?" % close, "name")
	else:
		err(a, "Neznámý typ %s." % name, "Unknown type %s." % name, "Zkontroluj jméno, nebo třídu %s napiš." % name, "Check the name or write the class %s." % name, "name")


func type_names() -> Array:
	var out := globals.keys()
	out.append_array(["int", "double", "long", "char", "float"])
	out.append_array(["boolean", "String", "Integer", "ArrayList", "HashMap", "HashSet", "List", "Map", "Set", "ArrayDeque", "StringBuilder", "Scanner", "Exception", "System", "Math", "Arrays", "Collections", "Element", "Mage", "World", "Enemy", "Vec2"] if java else
		["bool", "string", "decimal", "List", "Dictionary", "HashSet", "Queue", "Stack", "StringBuilder", "Console", "Math", "Exception", "Element", "Mage", "World", "Enemy", "Vec2"])
	if ctx != null and ctx.info != null:
		out.append_array(ctx.info.nested.keys())
	return out


## Java: program s vlastní třídou s metodou main potřebuje importy, funkce mimo třídu dostanou všechno samy.
func _check_import(info: Info, a: Dictionary) -> void:
	var home := info.outer if info.outer != null else info
	var space := home.full.get_basename()
	if not with_imports or not info.lib or not "." in home.full or space == "java.lang" or "." in a.get("s", "").replace("Map.Entry", "") or short.has(a.get("s", "")):
		return
	if not (spaces.has(space) or spaces.has(home.full) or spaces.has("java.base")):
		err(a, "Pro %s chybí import." % home.name, "%s needs an import." % home.name, "Na začátek programu napiš import %s;" % home.full, "Write import %s; at the start of the program." % home.full, "name")


## C#: StringBuilder a další chtějí using System.Text;
func check_space(info: Info, a: Dictionary) -> void:
	if java:
		_check_import(info, a)
		return
	if not info.lib or spaces.is_empty() or "." in a.get("s", ""):
		return
	var space := info.full.get_basename()
	if space in ["System.Text", "System.Globalization", "System.Diagnostics", "System.Collections.ObjectModel", "System.Collections", "System.Numerics"] and not spaces.has(space):
		err(a, "Pro %s chybí using." % info.name, "%s needs a using directive." % info.name, "Na začátek programu napiš using %s;" % space, "Write using %s; at the start of the program." % space, "name")
