extends "res://scripts/systems/lang/typed_bodies.gd"
## Překlad celého programu C# nebo Javy: jmenné prostory, třídy, příkazy mimo třídu a funkce, které volá hra.

const SPACES := ["System", "System.Collections", "System.Collections.Generic", "System.Collections.ObjectModel", "System.Collections.Concurrent",
	"System.Linq", "System.Text", "System.Text.RegularExpressions", "System.IO", "System.Threading", "System.Threading.Tasks", "System.Globalization",
	"System.Diagnostics", "System.Numerics", "System.ComponentModel", "System.Runtime.CompilerServices", "CodeMageGame"]
const PACKAGES := ["java.lang", "java.util", "java.util.function", "java.util.stream", "java.util.concurrent", "java.util.concurrent.atomic",
	"java.util.regex", "java.io", "java.math", "java.text", "java.time", "java.time.format", "java.nio.file", "java.nio.charset", "java.net"]


## Přeložený program. Sdílejí ho všechny běhy i pomocník.
class Program extends RefCounted:
	var main: Info = null           ## třída s metodami mimo třídy
	var top: Code = null            ## příkazy C# mimo třídu
	var entries := {}               ## jméno -> Method, kterou smí zavolat hra
	var infos: Array = []
	var own := {}                   ## typy s třídami programu
	var trash: Array = []
	var counts := {}                ## jméno funkce -> počet příkazů

	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE:
			for x in trash:
				x.wipe()
			for t in own.values():
				t.wipe()


func check(runtime: RefCounted, parser: RefCounted) -> Program:
	rt = runtime
	java = rt.dialect == "java"
	L = Library.of(java)
	L.own = {}
	var out := Program.new()
	out.own = L.own
	with_imports = java and parser.members.is_empty() and parser.types.any(func(d): return d.members.any(func(m): return m.k == "method" and m.name == "main"))
	homes = parser.spaces
	_packages(parser.packages)
	var members: Array = parser.members
	var top: Array = parser.top
	if not java and not top.is_empty() and top.all(func(s): return s.k == "func"):
		members = top.map(func(s): return s.m)          # samotné funkce se chovají jako metody jedné třídy
		top = []
	var main: Info = null
	if not members.is_empty() or not top.is_empty():
		var parts: Array = parser.types.filter(func(d): return not java and d.name == "Program" and d.k == "class")
		if not top.is_empty() and parts.any(func(d): return not "partial" in d.mods):
			err(parts[0], "Třída Program už tu je, vznikla z příkazů mimo třídy.", "The class Program already exists, it holds the statements outside classes.", "Napiš partial class Program, nebo třídu přejmenuj.", "Write partial class Program or rename the class.", "name")
		main = _program_class(members + _loose_parts(parts))
		if not parts.is_empty():
			globals["Program"] = main
	for d in parser.types:
		_statement_failed = false
		if main != null and is_same(globals.get(d.name), main):
			continue
		if globals.has(d.name):
			if not _is_partial(globals[d.name], d):
				_twice(d, "Třída", "class")
			continue
		var info := declare_type(d, main if java and not d.has("own_file") else null, null)
		globals[d.name] = info
		if java and main != null and not d.has("own_file"):
			main.nested[d.name] = info
	var roots := globals.values()
	if main != null:
		if java:
			roots = [main] + roots.filter(func(info): return info.outer != main)
		elif not main in roots:
			roots.append(main)
	for entry in _statics:
		if globals.has(entry[0]):
			imported.append(globals[entry[0]])
		else:
			_statement_failed = false
			_unknown_type(entry[1], entry[0])
	_resolve(roots)
	if not top.is_empty():
		_top_statements(main, top, out)
	for info: Info in roots:
		compile_class(info)
	out.main = main
	for info: Info in infos:
		var from := info
		while from != null and not info.wakes:
			info.wakes = from.start != null and (java or info.has_meta("static_ctor"))      # C# bez statického konstruktoru čeká až na první statické pole
			from = from.base.info if java and from.base != null else null
	_find_entries(out, roots)
	if summons:
		_check_familiar(out)
	out.infos = infos
	out.trash = trash
	errors.sort_custom(func(a, b): return a[0] < b[0] or a[0] == b[0] and a[1] < b[1])
	for e in errors:
		rt.report(e[0], e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[8])
	return out


## Členy z partial class Program. Bez modifikátoru jsou soukromé jako v každé třídě.
func _loose_parts(parts: Array) -> Array:
	var out := []
	for d in parts:
		for m in d.members:
			if m.has("mods") and _access_of(m.mods, "") == "":
				m.mods.append("private")
			out.append(m)
	return out


func _program_class(members: Array) -> Info:
	var d := {"k": "class", "kind": "class", "name": "" if java else "Program", "mods": [], "tparams": [], "bases": [], "interfaces": [], "permits": [],
		"members": members, "l": 1, "c": 1, "n": 1}
	var info := declare_type(d, null, null)
	info.name = ""
	info.full = "Main" if java else "Program"
	info.set_meta("program", true)
	if not java:
		info.set_meta("static", members.all(func(m): return m.k in ["method", "field", "prop"] and ("static" in m.mods or "const" in m.mods)))
	return info


## Předci, členové a vztahy všech tříd programu.
func _resolve(roots: Array) -> void:
	later = []
	for info: Info in roots:
		resolve_header(info)
	var list := _with_nested(roots)
	for info: Info in list:
		check_cycle(info)
	for t in L.own.values():
		t.supers = {}
	var bounds: Array = later
	later = null
	for entry in bounds:
		_statement_failed = false
		_check_bounds(entry[0], entry[1], entry[2])
	wait_with_defaults()
	for info: Info in list:
		if info.kind == "enum":
			declare_members(info)
	for info: Info in list:
		declare_members(info)
	finish_defaults()
	for info: Info in list:
		check_class(info)


func _with_nested(list: Array) -> Array:
	var out := []
	for info: Info in list:
		out.append(info)
		out.append_array(_with_nested(info.nested.values()))
	return out


func _top_statements(main: Info, top: Array, out: Program) -> void:
	aside(func():
		var c := open_context("method", main, true, L.void_t)
		c.ret = null
		c.code.name = "Main"
		if top.any(func(s): return returns_value(s)):
			c.ret = L.int_t
		var b := block(top, false)
		c.code.body = b
		c.code.height = b.h + 1
		out.top = c.code
		for name in c.scopes[0]:
			var v: Variant = c.scopes[0][name]
			if v is Local and v.function != null:
				out.entries[name] = v.function)


func returns_value(s: Variant) -> bool:
	if s is Array:
		return s.any(returns_value)
	if not s is Dictionary or not s.has("k") or s.k in ["func", "lambda", "expr", "decl"]:
		return false
	if s.k == "return":
		return s.has("e")
	for key in ["body", "bodies", "other", "arms", "catches", "cleanup"]:
		if s.has(key) and returns_value(s[key]):
			return true
	return false


func _find_entries(out: Program, roots: Array) -> void:
	for info: Info in _with_nested(roots):
		var first: bool = info.has_meta("program") or info.name in ["Main", "Program"]
		for name in info.methods:
			for m: Method in info.methods[name]:
				if m.code != null and not out.entries.has(name) and (first or name.to_lower() == "main" and (m.is_static or java)):
					out.entries[name] = m


## Pomocníka volá hra, a tak musí mít parametry, které mu umí předat.
func _check_familiar(out: Program) -> void:
	var state := "Map<String, Integer> memory" if java else "Dictionary<string, int> memory"
	var update := "update" if java else "Update"
	for entry in [[update, ["Familiar", "World", ""]], ["onFinish" if java else "OnFinish", [""]]]:
		var m: Method = out.entries.get(entry[0])
		if m == null or m.params.size() != entry[1].size() and entry[0] == update:
			continue
		var fits: bool = m.params.size() == entry[1].size() and m.tparams.is_empty()
		for i in m.params.size():
			fits = fits and m.params[i].mode == "" and (_is_memory(m.params[i].type) if entry[1][i] == "" else m.params[i].type.key == entry[1][i])
		if not fits:
			var shown: String = entry[0] + ("(Familiar owl, World world, %s)" % state if entry[0] == update else "(%s)" % state)
			_statement_failed = false
			err(m.ast, "Funkci %s volá hra s jinými parametry." % entry[0], "The game calls %s with different parameters." % entry[0], "Napiš %s." % shown, "Write %s." % shown)


func _is_memory(t: Type) -> bool:
	if t.kind != CLASS or not t.info.lib or t.args.size() != 2 or t.args[0].key != "String":
		return false
	var v: Type = t.args[1]
	return v.kind == PRIM or v.key in ["String", "Object"] or java and L.unboxed(v) != null


# ---------------------------------------------------------------- using a import

func _packages(list: Array) -> void:
	if not java:
		spaces["System"] = true
	for entry in list:
		var at := {"l": entry[0].l, "c": entry[0].c, "n": entry[0].s.length()}
		_statement_failed = false
		var path: String = entry[1]
		if java:
			_import(path, at)
		elif path == "=":
			named[entry[2]] = entry[3]
		elif path.begins_with("static "):
			var name := path.trim_prefix("static ")
			var info: Info = L.info(name.get_slice(".", name.get_slice_count(".") - 1))
			if info != null:
				imported.append(info)
			else:
				_statics.append([name, at])
		elif path in SPACES or homes.has(path):
			spaces[path] = true
		else:
			_unknown_space(path, at, SPACES, "using")


var _statics: Array = []        ## using static s třídou programu


func _unknown_space(path: String, at: Dictionary, all: Array, word: String) -> void:
	var close := nearest(path, all)
	err(at, "%s %s neexistuje." % [word, path], "%s %s does not exist." % [word, path], "Nemyslíš %s?" % close if close != "" else "Zkontroluj jméno.", "Did you mean %s?" % close if close != "" else "Check the name.", "name")


func _import(path: String, at: Dictionary) -> void:
	if path == "java.base":
		spaces[path] = true
		return
	var parts := path.split(".")
	var classes := Array(parts).filter(func(p): return p[0] == p[0].to_upper() and p != "*")
	var space := ".".join(Array(parts).filter(func(p): return p[0] != p[0].to_upper() and p != "*"))
	if classes.is_empty():
		if not space in PACKAGES:
			_unknown_space(path, at, PACKAGES.map(func(p): return p + ".*"), "import")
		elif parts[-1] == "*":
			spaces[space] = true
		elif parts[-1] != "*":
			err(at, "Za import patří třída, nebo hvězdička.", "import needs a class or a star.", "Napiš import %s.*;" % path, "Write import %s.*;" % path)
		return
	var info: Info = L.info(classes[0])
	if info == null and absent(at, classes[0]):
		return
	if info == null:
		_unknown_space(path, at, type_names().map(func(n): return space + "." + n), "import")
		return
	spaces[info.full] = true
	if classes.size() > 1 and L.known(classes[0] + "." + classes[1]):
		short[classes[1]] = L.info(classes[0] + "." + classes[1])
	elif parts[-1] != classes[0]:
		var last := parts[-1]
		if last != "*" and not L.members(info).methods.has(last) and not info.fields.has(last):
			err(at, "Třída %s nemá %s." % [info.name, last], "The class %s has no %s." % [info.name, last], "Zkontroluj jméno.", "Check the name.", "name")
			return
		imported.append(info)
