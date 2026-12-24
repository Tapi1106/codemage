extends "res://scripts/systems/lang/c_library.gd"
## Převody na hranici hry. Při průchodu strukturami hlídáme cykly.
var entities := {}
var visiting := {}
var exported := 0


func import_value(t: String, v: Variant, depth := 0) -> Variant:
	if halt:
		return 0
	if depth > 32:
		fail("Vstup je příliš hluboce vnořený.","Input nested too deeply.")
		return 0
	t = plain(t)
	if t in records:
		if v is Vector2:
			v = {"x":v.x,"y":v.y}
		if not v is Dictionary:
			fail("Čekám strukturu %s." % t,"Expected struct %s." % t)
			return {}
		var p := alloc(size(t),"data",true)
		for key in records[t].fields:
			if key in v:
				var f: Dictionary = records[t].fields[key]
				import_object(p+f.offset,f.t,v[key],depth+1)
		return snapshot(p,size(t))
	if pointer(t):
		var elem := plain(sub(t))
		if v == null or (v is int and v == 0):
			return 0
		if elem in OPAQUE:
			if v is int or v is float:
				v = rt.handle(elem,int(v))
			if not v is Object or not "kind" in v or v.kind != elem:
				fail("Čekám herní objekt %s." % elem,"Expected game object %s." % elem)
				return 0
			if not v in entities:
				var p := alloc(0,"data")
				if p:
					blocks[p >> 32].entity = v
					entities[v] = p
			return entities.get(v,0)
		if elem == "char" and v is String:
			var bytes: PackedByteArray = v.to_utf8_buffer()
			bytes.append(0)
			return string_ptr(bytes)
		if not size(elem):
			fail("Neznámý typ prvku.","Unknown element type.")
			return 0
		var items: Array = v if v is Array else [v]
		var p := alloc(items.size()*size(elem),"data")
		for i in items.size():
			import_object(p+i*size(elem),elem,items[i],depth+1)
			if halt:
				break
		return p
	if t == "char" and v is String and v.length() == 1:
		v = v.unicode_at(0)
	return coerce(v,t)


func import_object(p: int, t: String, v: Variant, depth: int) -> void:
	t = plain(t)
	if t in arrays:
		if not v is Array or v.size() > arrays[t].n:
			fail("Čekám pole správné délky.","Expected an array of matching length.")
			return
		for i in v.size():
			import_object(p+i*size(sub(t)),sub(t),v[i],depth+1)
	else:
		store_at(p,t,import_value(t,v,depth))


func entity(p: int, kind: String) -> Variant:
	if not valid(p,0):
		return null
	var obj: Variant = blocks[p >> 32].entity
	if obj == null or obj.kind != kind or (p & MASK):
		fail("Neplatný herní objekt %s." % kind,"Invalid game object %s." % kind)
		return null
	return obj


func export_value(t: String, v: Variant, own := false, depth := 0) -> Variant:
	t = plain(t)
	if halt or t == "void":
		return null
	exported += 1
	if depth > 32 or exported > 20000:
		fail("Výsledek je příliš rozsáhlý.","Result too large.")
		return null
	if t in records:
		var p := alloc(size(t),"data")
		store_at(p,t,v)
		var data := {}
		for key in records[t].fields:
			var f: Dictionary = records[t].fields[key]
			data[key] = export_value(f.t,load_at(p+f.offset,f.t),own,depth+1)
			if halt:
				break
		return data
	if t in arrays:
		return export_array(v,sub(t),arrays[t].n,own,depth+1)
	if pointer(t):
		if v == 0:
			return null
		var elem := plain(sub(t))
		if elem in OPAQUE:
			var h: Variant = entity(v,elem)
			return h.id if h else null
		if own:
			heap.erase(v & ~MASK)
		if elem == "char":
			return c_string(v)
		if v in visiting or not size(elem):
			fail("Nelze převést cyklický nebo neúplný výsledek.","Cannot convert a cyclic or incomplete result.")
			return null
		visiting[v] = true
		var result: Variant = export_value(elem,load_at(v,elem),own,depth+1)
		visiting.erase(v)
		return result
	if t == "char":
		return String.chr(int(v) & 255)
	if t == "bool":
		return bool(v)
	return v


func export_array(p: int, elem: String, n: int, own := false, depth := 0) -> Array:
	var result := []
	for i in n:
		result.append(export_value(elem,load_at(p+size(elem)*i,elem),own,depth+1))
		if halt:
			break
	return result


func vector(v: Variant) -> Vector2:
	var data: Variant = export_value("Vec2",v)
	return Vector2(data.x,data.y) if not halt else Vector2.ZERO


func game_call(name: String, args: Array) -> Variant:
	if name in VECTORS:
		var a := vector(args[0])
		var b := vector(args[1]) if args.size() > 1 and name != "vec2_scale" else Vector2.ZERO
		match name:
			"vec2_add": return import_value("Vec2",a+b)
			"vec2_sub": return import_value("Vec2",a-b)
			"vec2_scale": return import_value("Vec2",a*args[1])
			"vec2_length": return a.length()
			"vec2_normalized": return import_value("Vec2",a.normalized())
			"vec2_dot": return a.dot(b)
	var api: String = api_names[name]
	var obj: Variant = null
	var first := 0
	if api.contains("."):
		obj = entity(args[0],api.get_slice(".",0))
		first = 1
	var values := []
	if api != "World.enemies":
		for i in range(first,args.size()):
			values.append(vector(args[i]) if args[i] is Dictionary else args[i])
	rt._line = line
	rt._steps = mini(steps,limit)
	var v: Variant = rt.api_call(api,obj,values)
	actions = rt._stats.actions
	sync()
	if halt:
		return 0
	if api == "World.enemies":
		if not v is Array:
			fail("Chybí seznam nepřátel.","Missing enemy list.")
			return 0
		var n := clampi(args[2],0,v.size())
		for i in n:
			store_at(args[1]+i*8,"Enemy*",import_value("Enemy*",v[i]))
		return n
	var t: String = functions[name].t
	return import_value(t,v) if t != "void" else 0
