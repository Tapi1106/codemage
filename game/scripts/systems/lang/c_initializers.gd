extends "res://scripts/systems/lang/c_expressions.gd"
## Počáteční hodnoty. Složená se rozepíše na jednotlivé zápisy: {"offset", "t", "e"}, zbytek paměti je nula.


var _reach := 0                   ## kam až sahají dosud zapsané hodnoty
var _chosen := {}                 ## kterému členu unionu poslední hodnota patří


func initializer(t: String) -> Dictionary:
	if not enter():
		return literal(0,tok())
	var before := [_reach,_chosen]
	_reach = 0
	_chosen = {}
	var n := _initializer(t)
	_reach = before[0]
	_chosen = before[1]
	depth -= 1
	return n


## Nová hodnota celého objektu zahodí všechno, co v něm bylo. count objektů leží vedle sebe po stride bajtech.
func _forget(items: Array, offset: int, bytes: int, count := 1, stride := 1) -> void:
	if offset >= _reach:
		return
	@warning_ignore("integer_division")
	if toil(items.size()/4,tok()):
		items.assign(items.filter(func(item):
			var apart: int = item.offset-offset
			return apart < 0 or apart >= stride*(count-1)+bytes or apart%stride >= bytes and count > 1))


## Union drží jen jeden člen: hodnota jiného členu tu předchozí zahodí.
func _choose(a: String, offset: int, i: int, items: Array) -> void:
	if a in records and records[a].union:
		var key := [a,offset]
		if _chosen.get(key,i) != i:
			_forget(items,offset,size(a))
		_chosen[key] = i


func _initializer(t: String) -> Dictionary:
	var token := tok()
	var a := plain(t)
	if not a in arrays and not a in records:
		var braces := eat("{")
		if braces and peek() == "}":
			at += 1
			return _zero(t,token)
		var e := initializer(t) if braces else expr()
		if braces:
			eat(",")
			expect("}")
		else:
			compatible(t,e,token)
		return e
	if peek() != "{" and a in records:
		var e := expr()
		compatible(t,e,token)
		return e
	var n := {"k":"init","line":token.line,"t":t,"items":[],"lv":true}
	var count := 0
	if peek() == "{" and not (_text_array(a) and tok(1).k == TEXT):
		count = _braced(a,0,n.items)
	elif _text_array(a) and (tok().k == TEXT or peek() == "{"):
		_element(a,0,n.items,{})
		count = n.items[0].e.bytes.size() if n.items else 0
	else:
		error(token,"Pole inicializuj ve složených závorkách.","Use braces for the array initializer.")
	if a in arrays and arrays[a].n == 0:
		n.t = array_type(sub(t),count,token)
		if count == 0:
			error(token,"Pole bez délky potřebuje aspoň jednu hodnotu.","An array without a size needs at least one value.")
	return n


func _zero(t: String, token: Dictionary) -> Dictionary:
	if pointer(t):
		return {"k":"cast","a":literal(0,token),"line":token.line,"t":plain(t)}
	return literal(0 if integer(t) else 0.0,token,plain(t))


func _text_array(a: String) -> bool:
	return a in arrays and plain(sub(a)) in ["char","uchar"]


## Počet přímých členů. Nula znamená pole, jehož délku určí až inicializace.
func _child_count(a: String) -> int:
	if a in arrays:
		return arrays[a].n
	return 1 if records[a].union else records[a].members.size()


func _child(a: String, i: int, constant: bool) -> Dictionary:
	if a in arrays:
		return {"t":sub(a),"offset":i*size(sub(a))}
	var f: Dictionary = records[a].members[i]
	return f


## Hodnota jednoho objektu. Když hráč vynechal vnitřní závorky, bere objekt tolik hodnot, kolik potřebuje.
func _element(t: String, offset: int, items: Array, given: Dictionary, f := {}) -> void:
	if not enter():
		return
	var token := tok()
	var a := plain(t)
	var whole := a in arrays or a in records
	if given.is_empty():
		if peek() == "{":
			if whole and not (_text_array(a) and tok(1).k == TEXT):
				_forget(items,offset,size(a))
				_braced(a,offset,items)
			else:
				at += 1
				if peek() != "}":
					_element(t,offset,items,{},f)
				eat(",")
				expect("}")
			depth -= 1
			return
		given = expr()
	if _text_array(a) and given.k == "str":
		var room: int = arrays[a].n
		if room and room < given.bytes.size()-1:
			warn(token,"Text se do pole nevejde, konec se ztratí.","The string does not fit in the array, its end is lost.",
				"Pole potřebuje místo i pro koncovou nulu.","The array also needs room for the final zero.")
		_forget(items,offset,size(a))
		_reach = maxi(_reach,offset+maxi(size(a),given.bytes.size()))
		items.append({"offset":offset,"t":t,"e":{"k":"text","t":t,"line":token.line,"bytes":given.bytes.slice(0,room) if room else given.bytes}})
	elif whole and not (a in records and bare(given.t) == a):
		if a in arrays and plain(given.t) in arrays and plain(given.t) != "":
			error(token,"Pole inicializuj ve složených závorkách.","Use braces for the array initializer.")
		for i in maxi(1,_child_count(a)):
			if i > 0:
				if peek() != "," or peek(1) in ["}",".","["] or bad:
					break
				at += 1
				given = {}
			var child := _child(a,i,false)
			_choose(a,offset,i,items)
			_element(child.t,offset+child.offset,items,given,child)
	else:
		compatible(t,given,token)
		var item := {"offset":offset,"t":t,"e":given}
		if f.has("bits"):
			item.merge({"bits":f.bits,"shift":f.shift})
		items.append(item)
		_reach = maxi(_reach,offset+size(t))
	depth -= 1


func _braced(a: String, offset: int, items: Array) -> int:
	expect("{")
	var count := _child_count(a)
	var i := 0
	var most := 0
	var excess := false
	while peek() and peek() != "}":
		if peek() in [".","["]:
			i = _designated(a,offset,items)
		elif count and i >= count:
			if not excess:
				warn(tok(),"Příliš mnoho hodnot, navíc se zahodí.","Too many initializers, the extra ones are dropped.")
			excess = true
			_element("int" if peek() != "{" else a,0,[],{})
		else:
			var child := _child(a,i,false)
			_choose(a,offset,i,items)
			_element(child.t,offset+child.offset,items,{},child)
		i += 1
		most = maxi(most,i)
		if i > MAX_BYTES or not eat(","):
			break
	expect("}")
	return most


## .clen = hodnota, [3] = hodnota i delší cesta .roh.x = hodnota. Vrací pořadí nejvyššího členu.
func _designated(a: String, offset: int, items: Array) -> int:
	var path := []                ## [typ celku, jeho posun, pořadí členu] od vnějšího k vnitřnímu
	var last := -1
	var field := {}
	while peek() in [".","["] and not bad:
		var op := take()
		if op.s == ".":
			var key := take()
			if not a in records or not key.s in records[a].fields:
				unknown(key,records[a].fields.keys() if a in records else [])
				return 0
			# Člen bezejmenné struktury leží o úroveň níž.
			while true:
				var i := _member_place(a,key.s)
				path.append([a,offset,i])
				_choose(a,offset,i,items)
				field = records[a].members[i]
				if field.name:
					break
				offset += field.offset
				a = plain(field.t)
		else:
			if not a in arrays:
				error(op,"[index] patří do pole.","[index] belongs in an array.")
				return 0
			var i := const_int(expr(3),op)
			var end := i
			if path.is_empty() and eat("..."):
				last = const_int(expr(3),op)
				end = last
			expect("]")
			if i < 0 or end < i or end-i > 4096 or end > MAX_BYTES or (arrays[a].n and end >= arrays[a].n):
				error(op,"Index %d je mimo pole." % maxi(i,end),"Index %d is outside the array." % maxi(i,end))
				return 0
			path.append([a,offset,i])
			field = {"t":sub(a),"offset":i*size(sub(a))}
		offset += field.offset
		a = plain(field.t)
	expect("=")
	if bad:
		return 0
	if last > path[0][2] and (peek() == "{" or tok().k == TEXT):
		_forget(items,offset,size(field.t),last-path[0][2]+1,size(sub(path[0][0])))
	var from := items.size()
	_element(field.t,offset,items,{},field)
	var first: int = path[0][2]
	if last > first:
		var pattern := items.slice(from)
		if not toil(4*pattern.size()*(last-first),tok()):
			return 0
		for i in range(first+1,last+1):
			for item in pattern:
				var copy: Dictionary = item.duplicate()
				copy.offset += (i-first)*size(sub(path[0][0]))
				items.append(copy)
		_reach = maxi(_reach,offset+(last-first)*size(sub(path[0][0]))+size(field.t))
		return last
	# Další hodnoty bez označení pokračují za tímhle členem, nejdřív uvnitř nejmenšího celku.
	while path.size() > 1 and not bad:
		var level: Array = path.pop_back()
		var i: int = level[2]+1
		while i < _child_count(level[0]) and peek() == "," and peek(1) not in ["}",".","["] and not bad:
			at += 1
			var child := _child(level[0],i,false)
			_element(child.t,level[1]+child.offset,items,{},child)
			i += 1
	return first


## Pořadí členu ve struktuře. U bezejmenné struktury uvnitř je to její pořadí.
func _member_place(a: String, name: String) -> int:
	var members: Array = records[a].members
	for i in members.size():
		if members[i].name == name or (not members[i].name and name in records[plain(members[i].t)].fields):
			return i
	return 0


static func _has_address(root: Dictionary) -> bool:
	var pending := [root]
	while pending:
		var e: Dictionary = pending.pop_back()
		if e.k in ["addr","fn","str","var","index","field"]:
			return true
		for key in ["a","b","yes","no"]:
			if e.get(key) is Dictionary:
				pending.append(e[key])
	return false


## Statická proměnná se nastavuje před spuštěním, smí obsahovat jen konstanty a adresy. Číslo, které nejde spočítat
## už při překladu (1/0), konstanta není.
func static_initializer(root: Dictionary) -> bool:
	var pending := [root]
	while pending:
		var e: Dictionary = pending.pop_back()
		if e.k in ["binary","unary","cond","cast"] and arithmetic_type(e.t):
			if fold(e) != null:
				continue
			if not _has_address(e):
				return false
		match e.k:
			"num","fn","str","text": pass
			"var":
				if not e.d.persistent or plain(e.t) not in arrays:
					return false
			"init":
				for item in e.items:
					pending.append(item.e)
			"addr":
				var v: Dictionary = e.a
				while v.k in ["index","field"]:
					if v.k == "index":
						pending.append(v.b)
						if plain(v.a.t) not in arrays:
							pending.append(v.a)
							v = {}
							break
					elif v.through:
						return false
					v = v.a
				if v and v.k == "init":
					pending.append(v)
				elif v and v.k != "str" and not (v.k == "var" and v.d.persistent):
					return false
			"cast","unary": pending.append(e.a)
			"binary":
				if e.op == ",":
					return false
				pending.append_array([e.a,e.b])
			"cond": pending.append_array([e.a,e.yes,e.no])
			"index","field":
				# Prvek dvourozměrného pole je zase pole, tedy adresa.
				if plain(e.t) not in arrays:
					return false
				pending.append(e.a)
				if e.k == "index":
					pending.append(e.b)
			_: return false
	return true
