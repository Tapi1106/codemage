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
				if f.has("bits"):
					store_bits(p+f.offset,f.shift,f.bits,int(coerce(v[key],f.t)))
				else:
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
		var stride := data_size(elem,items[0]) if items else 0
		var p := alloc(items.size()*stride,"data")
		for i in items.size():
			if open_array(elem) and data_size(elem,items[i]) != stride:
				fail("Čekám pole se stejně dlouhými řádky.","Expected an array with rows of equal length.")
				break
			import_object(p+i*stride,elem,items[i],depth+1)
			if halt:
				break
		return p
	if t == "char" and v is String and v.length() == 1:
		v = v.unicode_at(0)
	return coerce(v,t)


func import_object(p: int, t: String, v: Variant, depth: int) -> void:
	t = plain(t)
	if t in arrays:
		if not v is Array or (v.size() > arrays[t].n and not open_array(t)):
			fail("Čekám pole správné délky.","Expected an array of matching length.")
			return
		var stride := data_size(sub(t),v[0]) if v else 0
		for i in v.size():
			if halt:
				return
			import_object(p+i*stride,sub(t),v[i],depth+1)
	else:
		store_at(p,t,import_value(t,v,depth))


static func open_array(t: String) -> bool:
	return t.contains("[~") and not pointer(t)


## Velikost typu. U pole proměnné délky ji určí data, která do něj přijdou.
func data_size(t: String, v: Variant) -> int:
	if not open_array(t):
		return size(t)
	if not v is Array or v.is_empty():
		fail("Čekám pole správné délky.","Expected an array of matching length.")
		return 0
	var each := data_size(sub(t),v[0])
	for part in v:
		if not halt and data_size(sub(t),part) != each:
			fail("Čekám pole se stejně dlouhými řádky.","Expected an array with rows of equal length.")
	return v.size()*each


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
			data[key] = export_value(f.t,_field_value(p,f),own,depth+1)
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
		return _character(v)
	if t == "bool":
		return bool(v)
	return v


static func _character(v: int) -> String:
	return String.chr(v & 255) if v & 255 else ""


func export_array(p: int, elem: String, n: int, own := false, depth := 0) -> Array:
	var result := []
	for i in n:
		result.append(export_value(elem,load_at(p+size(elem)*i,elem),own,depth+1))
		if halt:
			break
	return result


func _field_value(p: int, f: Dictionary) -> Variant:
	if f.has("bits"):
		return load_bits(p+f.offset,f.shift,f.bits,not plain(f.t).begins_with("u") and plain(f.t) != "bool")
	return load_at(p+f.offset,f.t)


## Parametr po doběhnutí programu ve stejném tvaru, v jakém ho hra předala. Kam program mezitím namířil neplatný
## ukazatel nebo nechal hodnotu nenastavenou, je null.
func mirror(t: String, v: Variant, original: Variant) -> Variant:
	if not pointer(t):
		return original
	var elem := plain(sub(t))
	if original is Object and "id" in original:
		return original.id
	if v == 0:
		return null
	if elem in OPAQUE or not (size(elem) or open_array(elem)):
		return original
	if halt or not _readable(v,0) or v in visiting or visiting.size() > 32:
		return null
	if elem == "char" and (original is String or original == null):
		return c_string(v)
	visiting[v] = true
	var result: Variant
	if original is Array:
		result = []
		var stride := data_size(elem,original[0]) if original else 0
		for i in original.size():
			if not _readable(v+i*stride,stride):
				break
			result.append(_mirror_object(v+i*stride,elem,original[i]))
	else:
		result = _mirror_object(v,elem,original)
	visiting.erase(v)
	return result


func _mirror_object(p: int, t: String, original: Variant) -> Variant:
	t = plain(t)
	exported += 1
	if halt or exported > 20000 or not (open_array(t) or _readable(p,size(t))):
		return null
	if t in arrays:
		var row := []
		var count: int = original.size() if original is Array else maxi(0,arrays[t].n)
		var stride := data_size(sub(t),original[0]) if original is Array and original else size(sub(t))
		for i in count:
			row.append(_mirror_object(p+i*stride,sub(t),original[i] if original is Array else null))
		return row
	if t in records:
		var data := {}
		for key in records[t].fields:
			var f: Dictionary = records[t].fields[key]
			var was: Variant = original.get(key) if original is Dictionary else null
			if not f.has("bits"):
				data[key] = _mirror_object(p+f.offset,f.t,was)
			elif _is_set(p+f.offset,(f.shift+f.bits+7) >> 3):
				data[key] = _field_value(p,f)
		return Vector2(data.x,data.y) if original is Vector2 else data
	if not _is_set(p,size(t)):
		return null
	var v: Variant = load_at(p,t)
	if pointer(t):
		return mirror(t,v,original)
	if t == "char" and (original is String or original == null):
		return _character(v)
	return bool(v) if t == "bool" else v


func _readable(p: int, n: int) -> bool:
	var id := p >> 32
	return id > 0 and id < blocks.size() and (p & MASK)+n <= blocks[id].n


func _is_set(p: int, n: int) -> bool:
	return _readable(p,n) and not blocks[p >> 32].init.slice(p & MASK,(p & MASK)+n).has(0)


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
