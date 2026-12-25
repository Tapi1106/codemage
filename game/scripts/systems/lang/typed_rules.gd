extends "res://scripts/systems/lang/typed_classes.gd"
## Vztahy metod třídy k předkům: co přepisuje, co provádí za rozhraní a co jí chybí.
## Výsledkem je info.table: metoda předka -> metoda, která ji u této třídy opravdu provádí.

const VISIBLE := {"private": 0, "": 1, "internal": 1, "protected": 2, "public": 3}


## Všichni předci typu, nejdřív třídy od nejbližší, potom rozhraní.
func ancestors(t: Type) -> Array:
	var classes := []
	var faces := []
	var queue := [t]
	var seen := {}
	while not queue.is_empty():
		for p: Type in L.parents(queue.pop_front()):
			if seen.has(p.key):
				continue
			seen[p.key] = true
			queue.append(p)
			(faces if p.info.kind == "interface" else classes).append(p)
	return classes + faces


func check_class(info: Info) -> void:
	if info.has_meta("checked") or info.lib or info.kind == "delegate":
		return
	info.set_meta("checked", true)
	for p in _parent_infos(info):
		check_class(p)
	if info.base != null and not info.base.info.lib:
		info.table = info.base.info.table.duplicate()
	if info.kind == "enum" and not java:
		return
	var saved := ctx
	ctx = null
	open_context("method", info, true, null)
	var family := ancestors(info.self_type)
	for name: String in info.methods:
		for m: Method in info.methods[name]:
			_statement_failed = false
			if m.has_meta("explicit"):
				_link_explicit(info, m)
			elif not name.begins_with("op_") and not m.fn.is_valid():
				_link(info, m, family)
	if not java:
		check_operators(info)
		for f: Field in info.fields.values():
			_statement_failed = false
			if f.getter != null or f.setter != null:
				_link_property(info, f, family)
	_statement_failed = false
	_implement(info, family)
	ctx = saved


func _keep_over(info: Info, m: Method, base: Method) -> void:
	for o in [base] + base.over:
		if not o in m.over:
			m.over.append(o)
		info.table[o] = m


## Dosazení, se kterým se dají porovnat parametry metody předka a metody v třídě.
func _view(base: Method, t: Type, m: Method) -> Dictionary:
	var map := L.mapping(t)
	if java and t.args.is_empty():
		for v: Type in t.info.tparams:
			map[v.key] = L.erase(v)
	for i in mini(base.tparams.size(), m.tparams.size()):
		map[base.tparams[i].key] = m.tparams[i]
	return map


func matches(base: Method, t: Type, m: Method) -> bool:
	if base.params.size() != m.params.size() or base.tparams.size() != m.tparams.size() and not (java and m.tparams.is_empty()):
		return false
	var map := _view(base, t, m)
	for i in m.params.size():
		var want := L.subst(base.params[i].type, map)
		if want.key != m.params[i].type.key and not (java and L.erase(want).key == m.params[i].type.key):
			return false
		if base.params[i].mode != m.params[i].mode:
			return false
	return true


func _link(info: Info, m: Method, family: Array) -> void:
	var found := false
	var marked: bool = ("Override" if java else "override") in m.mods
	for t: Type in family + ([L.object_t] if info.kind == "interface" and java else []):
		for base: Method in L.members(t.info).methods.get(m.name, []):
			if base == m or base.access == "private" and not base.is_abstract or not matches(base, t, m):
				continue
			if java:
				found = _override_java(info, m, base, t) or found
			elif t.info.kind != "interface":
				found = _override_csharp(info, m, base, t) or found
			elif not marked and info.kind != "interface" and not m.is_static:
				_provide(info, m, base, t)
	if marked and not found and not _statement_failed:
		if java and info.kind == "record" and m.params.is_empty() and info.fields.has(m.name):
			return
		_overrides_nothing(info, m, family)


func _overrides_nothing(info: Info, m: Method, family: Array) -> void:
	var names := []
	for t: Type in family:
		names.append_array(t.info.methods.keys())
		if t.info.methods.has(m.name):
			var other := _header(t.info.methods[m.name][0])
			err(m.ast, "Metoda %s má jiné parametry než v předkovi." % m.name, "The method %s has different parameters than in the parent." % m.name, "Předek má %s." % other, "The parent has %s." % other)
			return
	var close := nearest(m.name, names)
	var hint := ["Nemyslíš %s?" % close, "Did you mean %s?" % close] if close != "" else \
		["Zkontroluj jméno a předka, nebo smaž %s." % ("@Override" if java else "override"), "Check the name and the parent, or remove %s." % ("@Override" if java else "override")]
	err(m.ast, "Metoda %s nic nepřepisuje." % m.name, "The method %s does not override anything." % m.name, hint[0], hint[1])


func _override_java(info: Info, m: Method, base: Method, t: Type) -> bool:
	var parent := show(t)
	if base.is_static or m.is_static:
		if base.is_static != m.is_static and t.info.kind != "interface":
			err(m.ast, "Metoda %s je v %s %s." % [m.name, parent, "statická" if base.is_static else "bez static"], "The method %s is %s in %s." % [m.name, "static" if base.is_static else "not static", parent], "Sjednoť slovo static.", "Make both static or both non-static.")
		return false
	if "final" in base.mods:
		err(m.ast, "Metoda %s je v %s final, přepsat nejde." % [m.name, parent], "The method %s is final in %s and cannot be overridden." % [m.name, parent], "Smaž u předka final, nebo zvol jiné jméno.", "Remove final in the parent or choose another name.")
		return true
	var had: String = "public" if base.owner.kind == "interface" else base.access if base.owner.lib else _access_of(base.mods, "")
	if VISIBLE[_access_of(m.mods, "public" if info.kind == "interface" else "")] < VISIBLE[had]:
		err(m.ast, "Metoda %s musí být %s, tak ji slibuje %s." % [m.name, had, parent], "The method %s must be %s as %s declares it." % [m.name, had, parent], "Napiš %s %s %s(…)." % [had, show(m.ret), m.name], "Write %s %s %s(…)." % [had, show(m.ret), m.name])
		return true
	if not _check_result(m, base, t):
		return true
	var allowed_throws := base.throws.map(func(x): return L.subst(x, L.mapping(t)))
	for x: Type in m.throws:
		if is_checked(x) and not allowed_throws.any(func(y): return L.sub(x, y)):
			err(m.ast, "Metoda %s smí vyhodit jen to, co povoluje %s." % [m.name, parent], "The method %s may throw only what %s allows." % [m.name, parent], "Zachyť %s uvnitř metody." % show(x), "Catch %s inside the method." % show(x))
			return true
	_keep_over(info, m, base)
	return true


func _check_result(m: Method, base: Method, t: Type) -> bool:
	var want := L.subst(base.ret, _view(base, t, m))
	if want.key == m.ret.key or want.kind == ERR or m.ret.kind == ERR:
		return true
	if java and (L.is_ref(want) or want.kind == VAR) and m.ret.kind not in [PRIM, VOID] and (L.sub(m.ret, want) or L.sub(L.erase(m.ret), L.erase(want))):
		return true
	if not java and L.is_ref(want) and L.is_ref(m.ret) and "override" in m.mods and L.sub(m.ret, want):
		return true
	err(m.ast.get("ty", m.ast), "Metoda %s má vracet %s, ne %s." % [m.name, show(want), show(m.ret)], "The method %s should return %s, not %s." % [m.name, show(want), show(m.ret)], "Stejný typ má i v %s." % show(t), "It has the same type in %s." % show(t))
	return false


func _override_csharp(info: Info, m: Method, base: Method, t: Type) -> bool:
	if m.is_static or base.is_static:
		return false
	if not "override" in m.mods:
		m.hides = true
		if not "new" in m.mods and not base.owner.lib:
			var changes: bool = base.is_abstract or "virtual" in base.mods or "override" in base.mods
			if base.is_abstract and not info.is_abstract():
				err(m.ast, "Metodě %s chybí override." % m.name, "The method %s is missing override." % m.name, "Napiš %s override %s %s(…)." % [m.access, show(m.ret), m.name], "Write %s override %s %s(…)." % [m.access, show(m.ret), m.name])
			else:
				warn(m.ast, "Metoda %s jen zakrývá stejnou metodu předka." % m.name, "The method %s only hides the same method of the parent." % m.name, "Přidej override." if changes else "Přidej předkovi virtual a sem override.", "Add override." if changes else "Add virtual to the parent and override here.")
		return false
	if m.hides:                     # bližší předek už metodu přepsal
		return true
	if not base.owner.lib and not base.is_abstract and not "virtual" in base.mods and not "override" in base.mods:
		err(m.ast, "Metoda %s není v %s virtual, přepsat nejde." % [m.name, show(t)], "The method %s is not virtual in %s and cannot be overridden." % [m.name, show(t)], "Přidej v %s před typ slovo virtual." % show(t), "Add the word virtual in %s." % show(t))
		return true
	if "sealed" in base.mods:
		err(m.ast, "Metoda %s je v %s sealed." % [m.name, show(t)], "The method %s is sealed in %s." % [m.name, show(t)], "Smaž u předka sealed.", "Remove sealed in the parent.")
		return true
	if m.access != base.access:
		err(m.ast, "Metoda %s musí být %s jako u předka." % [m.name, base.access], "The method %s must be %s as in the parent." % [m.name, base.access], "Napiš %s override." % base.access, "Write %s override." % base.access)
		return true
	if _check_result(m, base, t):
		_keep_over(info, m, base)
	return true


## C#: veřejná metoda provádí metodu rozhraní, když ho třída uvádí mezi předky.
func _provide(info: Info, m: Method, base: Method, t: Type) -> void:
	if m.access != "public" or m.has_meta("skip") or not _lists(info, t) or _is_explicit(info, base):
		return
	if L.subst(base.ret, _view(base, t, m)).key == m.ret.key:
		_keep_over(info, m, base)


## Má metoda rozhraní v téhle třídě vlastní provedení se jménem rozhraní (string IA.Text())?
func _is_explicit(info: Info, base: Method) -> bool:
	var m: Method = info.table.get(base)
	return m != null and m.owner == info and (m.has_meta("explicit") or m.field != null and m.field.ast.has("explicit"))


func _lists(info: Info, t: Type) -> bool:
	return info.ifaces.any(func(i): return i.key == t.key or L.as_super(i, t.info) != null)


func _link_explicit(info: Info, m: Method) -> void:
	var t: Type = m.get_meta("explicit")
	if not _lists(info, t):
		err(m.ast, "Třída %s rozhraní %s neuvádí." % [info.name, show(t)], "The class %s does not list the interface %s." % [info.name, show(t)], "Přidej ho za dvojtečku.", "Add it after the colon.")
		return
	for base: Method in L.members(t.info).methods.get(m.name, []):
		if matches(base, t, m):
			_keep_over(info, m, base)
			return
	err(m.ast, "Rozhraní %s metodu %s nemá." % [show(t), m.name], "The interface %s has no method %s." % [show(t), m.name], "Zkontroluj jméno a parametry.", "Check the name and the parameters.")


# ---------------------------------------------------------------- vlastnosti C#

func _same_property(f: Field, g: Field, t: Type) -> bool:
	if f.parameters.size() != g.parameters.size():
		return false
	var map := L.mapping(t)
	for i in f.parameters.size():
		if L.subst(g.parameters[i].type, map).key != f.parameters[i].type.key:
			return false
	return true


func _properties(t: Type, name: String) -> Array:
	L.members(t.info)
	if not name.begins_with("this"):
		return [t.info.fields[name]] if t.info.fields.has(name) else []
	return t.info.fields.keys().filter(func(k): return k.begins_with("this")).map(func(k): return t.info.fields[k])


func _link_property(info: Info, f: Field, family: Array) -> void:
	var explicit: Dictionary = f.ast.get("explicit", {})
	var name: String = f.ast.get("name", f.name)
	var found := false
	var marked: bool = "override" in f.mods
	for t: Type in family:
		for g: Field in _properties(t, name):
			if g == f or g.access == "private" or not _same_property(f, g, t):
				continue
			if t.info.kind == "interface":
				if explicit.is_empty() and (g.getter != null and _is_explicit(info, g.getter) or g.setter != null and _is_explicit(info, g.setter)):
					continue
				if not marked and (explicit.is_empty() and f.access == "public" and _lists(info, t) or not explicit.is_empty() and f.name.begins_with(show(t) + ".")):
					if L.subst(g.type, L.mapping(t)).key == f.type.key and info.kind != "interface":
						_keep_accessors(info, f, g)
				continue
			if not marked:
				if not "new" in f.mods and not t.info.lib and not f.is_static:
					if g.getter != null and g.getter.is_abstract and not info.is_abstract():
						err(f.ast, "Vlastnosti %s chybí override." % name, "The property %s is missing override." % name, "Napiš public override %s %s." % [show(f.type), name], "Write public override %s %s." % [show(f.type), name])
					else:
						warn(f.ast, "Vlastnost %s jen zakrývá stejnou vlastnost předka." % name, "The property %s only hides the same property of the parent." % name, "Přidej override.", "Add override.")
				continue
			if found:
				continue
			found = true
			if not t.info.lib and not g.mods.any(func(m): return m in ["virtual", "override", "abstract"]):
				err(f.ast, "Vlastnost %s není v %s virtual." % [name, show(t)], "The property %s is not virtual in %s." % [name, show(t)], "Přidej předkovi slovo virtual.", "Add the word virtual in the parent.")
			elif L.subst(g.type, L.mapping(t)).key != f.type.key and not L.sub(f.type, L.subst(g.type, L.mapping(t))):
				err(f.ast.get("ty", f.ast), "Vlastnost %s má mít typ %s." % [name, show(L.subst(g.type, L.mapping(t)))], "The property %s should have the type %s." % [name, show(L.subst(g.type, L.mapping(t)))])
			elif f.setter != null and g.setter == null:
				err(f.ast, "Vlastnost %s nemá v předkovi set." % name, "The property %s has no set in the parent." % name, "Smaž set.", "Remove set.")
			elif f.access != g.access:
				err(f.ast, "Vlastnost %s musí být %s jako u předka." % [name, g.access], "The property %s must be %s as in the parent." % [name, g.access])
			else:
				_keep_accessors(info, f, g)
	if marked and not found:
		err(f.ast, "Vlastnost %s nic nepřepisuje." % name, "The property %s does not override anything." % name, "Zkontroluj jméno a předka, nebo smaž override.", "Check the name and the parent, or remove override.")


func _keep_accessors(info: Info, f: Field, g: Field) -> void:
	if f.getter != null and g.getter != null:
		_keep_over(info, f.getter, g.getter)
	if f.setter != null and g.setter != null:
		_keep_over(info, f.setter, g.setter)


# ---------------------------------------------------------------- co třídě chybí

func _implement(info: Info, family: Array) -> void:
	var open := info.is_abstract()
	var missing := []
	for t: Type in family:
		if t.info.kind != "interface":
			_implement_class(info, t, open, missing)
			continue
		if not java and info.base != null and not _lists(info, t) and not open:
			continue
		L.members(t.info)
		for name: String in t.info.methods:
			for base: Method in t.info.methods[name]:
				if not base.is_static and not info.table.has(base):
					_find_body(info, base, t, family, open, missing)
		if java:
			continue
		for g: Field in t.info.fields.values():
			for base: Method in [g.getter, g.setter]:
				if base != null and not base.is_static and not info.table.has(base):
					_find_accessor(info, base, g, t, open, missing)
	if java and info.kind == "enum":
		if info.ast.constants.any(func(e): return e.has("body")):          # metodu rozhraní může dodat až tělo hodnoty
			for entry in missing:
				for e in info.ast.constants:
					if not e.has("body") and not _statement_failed:
						err(e, "Hodnota %s nemá metodu %s." % [e.name, entry[0].name], "The value %s has no method %s." % [e.name, entry[0].name], "Doplň jí tělo { … } s metodou.", "Give it a body { … } with the method.")
			missing.clear()
		if missing.is_empty():
			for name in info.methods:
				for m: Method in info.methods[name]:
					if m.is_abstract:
						for e in info.ast.constants:
							if not e.has("body") and not _statement_failed:
								err(e, "Hodnota %s nemá metodu %s." % [e.name, m.name], "The value %s has no method %s." % [e.name, m.name], "Doplň jí tělo { … } s metodou.", "Give it a body { … } with the method.")
	if missing.is_empty():
		return
	var base: Method = missing[0][0]
	var t: Type = missing[0][1]
	var map := L.mapping(t)
	var ret := show(L.subst(base.ret, map))
	var label := base.name
	var header := ""
	if base.field != null:
		label = base.field.name if not base.field.name.begins_with("this") else "this[]"
		header = "public %s%s %s { get; %s}" % ["override " if t.info.kind != "interface" else "", show(L.subst(base.field.type, map)), label, "set; " if base.field.setter != null else ""]
	else:
		var letters := "abcd"
		var list := range(base.params.size()).map(func(i): return show(L.subst(base.params[i].type, map)) + " " + (base.params[i].name if base.params[i].name != "" else letters[i % 4]))
		header = "public %s%s %s(%s)" % ["override " if not java and t.info.kind != "interface" else "", ret, label, ", ".join(list)]
	var at := info.ast
	if missing[0][2] != null:
		at = missing[0][2]
	var who := info.name if info.name != "" else show(t)
	err(at, "Třídě %s chybí %s z %s." % [who, label, show(t)], "%s is missing %s from %s." % [who, label, show(t)], "Doplň %s." % header, "Add %s." % header)


func _implement_class(info: Info, t: Type, open: bool, missing: Array) -> void:
	if open or info.kind == "enum":
		return
	for name: String in t.info.methods:
		for base: Method in t.info.methods[name]:
			if base.is_abstract and not info.table.has(base):
				missing.append([base, t, null])
	for g: Field in t.info.fields.values():
		for base: Method in [g.getter, g.setter]:
			if base != null and base.is_abstract and not info.table.has(base):
				missing.append([base, t, null])


## Metoda rozhraní bez vlastní metody ve třídě: provede ji zděděná metoda, výchozí metoda, nebo chybí.
func _find_body(info: Info, base: Method, t: Type, family: Array, open: bool, missing: Array) -> void:
	for p: Type in family:
		if p.info.kind == "interface":
			break
		for m: Method in L.members(p.info).methods.get(base.name, []):
			if not m.is_static and m.access == "public" and not m.is_abstract and matches(base, t, _seen_from(m, p)) and (p.info.lib == false or p.info != L.object_t.info or base.owner.lib):
				info.table[base] = m
				return
	for p: Type in family:
		if p.info.kind == "interface" and p.info != t.info:
			for m: Method in p.info.methods.get(base.name, []):
				if base in m.over and not m.is_abstract:
					info.table[base] = m
					return
	if not base.is_abstract or open or java and base.owner.lib and base.name in ["equals", "hashCode", "toString"]:
		return
	var at: Variant = null
	for m: Method in info.methods.get(base.name, []):
		if java and _access_of(m.mods, "") != "public" and matches(base, t, m):
			return                                   # chybějící public ohlásí kontrola přepsané metody
		if m.access != "public" and not java and matches(base, t, m):
			_statement_failed = false
			err(m.ast, "Metoda %s musí být public, slibuje ji %s." % [m.name, show(t)], "The method %s must be public because %s declares it." % [m.name, show(t)], "Napiš před ni public.", "Write public before it.")
			return
		at = m.ast if m.params.size() == base.params.size() and not java else null
	missing.append([base, t, at])


## Zděděná metoda s typy dosazenými podle předka.
func _seen_from(m: Method, p: Type) -> Method:
	if p.args.is_empty():
		return m
	var out := Method.new()
	out.tparams = m.tparams
	for x: Param in m.params:
		var y := Param.new()
		y.type = L.subst(x.type, L.mapping(p))
		y.mode = x.mode
		out.params.append(y)
	return out


func _find_accessor(info: Info, base: Method, g: Field, t: Type, open: bool, missing: Array) -> void:
	var seen := info.base
	while seen != null and seen.info != null:
		for f: Field in _properties(seen, g.name):
			var m: Method = f.getter if base == g.getter else f.setter
			if m != null and f.access == "public" and _same_property(f, g, t):
				info.table[base] = m
				return
		seen = L.subst(seen.info.base, L.mapping(seen)) if seen.info.base != null else null
	if not base.is_abstract or open:
		return
	var own: Variant = info.fields.get(g.name)
	if own != null and own.getter == null and own.setter == null:
		_statement_failed = false
		err(own.ast, "%s je pole, %s chce vlastnost." % [g.name, show(t)], "%s is a field but %s needs a property." % [g.name, show(t)], "Napiš public %s %s { get; set; }" % [show(own.type), g.name], "Write public %s %s { get; set; }" % [show(own.type), g.name])
		return
	if own != null and own.access != "public":
		_statement_failed = false
		err(own.ast, "Vlastnost %s musí být public, slibuje ji %s." % [g.name, show(t)], "The property %s must be public because %s declares it." % [g.name, show(t)], "Napiš před ni public.", "Write public before it.")
		return
	missing.append([base, t, null])
