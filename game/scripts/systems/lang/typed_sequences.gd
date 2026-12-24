extends "res://scripts/systems/lang/typed_text.gd"

func index_of(data: Array,needle: Variant) -> int:
	for i in data.size():
		if not rt.tick() or i >= data.size():
			return -1
		if equal(data[i],needle,true):
			return i
	return -1


# Where/Select i mezikroky streamu čtou kolekci až při průchodu.
func query(n: Dictionary,src: Box,callback: Variant) -> Variant:
	if src.stages.size() >= 64:
		rt.abort("Příliš dlouhý řetězec metod.","Too many chained operations.")
		return null
	var next := box(n.ty,[])
	next.source = src if src.source == null else src.source
	next.stages = src.stages.duplicate()
	if n.op != "stream":
		next.stages.append([n,callback])
	return next


func items(v: Variant) -> Array:
	if v is Box and v.source != null:
		return materialize(v)
	return super.items(v)


func array_method(n: Dictionary,args: Array) -> Variant:
	var op: String = n.op.trim_prefix("array_")
	var source: Variant = args[0][0] if op == "resize" else args[0]
	if not source is Box and not (source == null and op == "resize"):
		null_error()
		return null
	var data: Array = [] if source == null else source.d
	match op:
		"sort": sort_data(data,args[1] if args.size() > 1 else null)
		"fill":
			for i in data.size():
				if not rt.tick():
					break
				data[i] = copy_value(args[1])
		"reverse": data.reverse()
		"indexOf": return index_of(data,args[1])
		"equals": return same_sequence(data,items(args[1]))
		"max","min": return extreme(op,data,null)
		"copyOf","copyOfRange","resize":
			var start: int = args[1] if op == "copyOfRange" else 0
			var size: int = args[-1]-start
			if start < 0 or start > data.size() or size < 0:
				bounds()
				return null
			if not reserve(size):
				return null
			var result := box(n.args[0].ty,data.slice(start,start+size))
			while result.d.size() < size and rt.tick():
				result.d.append(default_value(first(result.t)))
			if op == "resize":
				args[0][0] = result
			return result
		"copy","arraycopy":
			var start: int = args[1] if args.size() == 5 else 0
			var offset: int = args[3] if args.size() == 5 else 0
			var dest: Variant = args[2] if args.size() == 5 else args[1]
			var count: int = args[-1]
			if not dest is Box or start < 0 or offset < 0 or count < 0 or count > data.size()-start or count > dest.d.size()-offset:
				bounds()
				return null
			var src := data.slice(start,start+count)
			for i in count:
				if not rt.tick():
					break
				dest.d[i+offset] = copy_value(src[i])
	return null


func same_sequence(a: Array,b: Array) -> bool:
	if a.size() != b.size():
		return false
	for i in a.size():
		if not rt.tick() or not equal(a[i],b[i],true):
			return false
	return true


func order_by(cmp: Variant,x: Variant,y: Variant) -> int:
	if not rt.tick():
		return 0
	if cmp == null:
		return compare(x,y)
	if cmp is Box and cmp.t == "$lambda":
		var value: Variant = rt.invoke_lambda(cmp,[x,y])
		return value if value is int else 0
	if cmp is Box and root(cmp.t) == "Comparator":
		for stage in cmp.d:
			var a: Variant = rt.invoke_lambda(stage[0],[x]) if stage[0] != null else x
			var b: Variant = rt.invoke_lambda(stage[0],[y]) if stage[0] != null else y
			var diff := compare(a,b)
			if diff != 0:
				return diff*stage[1]
	return 0


func sort_data(data: Array,cmp: Variant) -> void:
	if not reserve(data.size()):
		return
	var positions := range(data.size())
	var copy := data.duplicate()
	positions.sort_custom(func(i,j):
		var diff := order_by(cmp,copy[i],copy[j])
		return i < j if diff == 0 else diff < 0)
	if not rt._failed:
		data.assign(positions.map(func(i): return copy[i]))


func materialize(obj: Box,first_only := false) -> Array:
	var src := obj.source if obj.source != null else obj
	var data := super.items(src)
	var begin := 0
	var stages := obj.stages
	while begin <= stages.size():
		var end := begin
		while end < stages.size() and stages[end][0].op not in ["sorted","orderBy","orderByDescending"]:
			end += 1
		var generated: bool = begin == 0 and src.extra is Dictionary and src.extra.has("seed")
		data = walk(data,src.extra if generated else null,stages.slice(begin,end),first_only and end == stages.size())
		if end == stages.size() or rt._failed:
			break
		var sort: Array = stages[end]
		begin = end+1
		if sort[0].op == "sorted":
			sort_data(data,sort[1])
		else:
			var cmp := box("Comparator",[])
			while true:
				cmp.d.append([sort[1],-1 if sort[0].op.ends_with("Descending") else 1])
				if begin >= stages.size() or not stages[begin][0].op.begins_with("thenBy"):
					break
				sort = stages[begin]
				begin += 1
			sort_data(data,cmp)
	return data


func walk(data: Array,generator: Variant,stages: Array,first_only: bool) -> Array:
	var result := []
	var counts := []
	counts.resize(stages.size())
	counts.fill(0)
	var pos := 0
	var seed: Variant = generator.seed if generator != null else null
	while (generator != null or pos < data.size()) and rt.tick():
		for i in stages.size():
			if stages[i][0].op in ["take","limit"] and counts[i] >= stages[i][1]:
				return result
		if generator != null and pos:
			seed = rt.invoke_lambda(generator.fn,[seed])
		var item: Variant = seed if generator != null else data[pos]
		pos += 1
		var keep := true
		for i in stages.size():
			var stage: Array = stages[i]
			var op: String = stage[0].op
			counts[i] += 1
			if op in ["take","limit","boxed"]:
				continue
			if op == "skip":
				if counts[i] <= stage[1]:
					keep = false
					break
				continue
			var args := [item]
			if stage[0].args[0].get("names",[]).size() == 2:
				args.append(counts[i]-1)
			var value: Variant = rt.invoke_lambda(stage[1],args)
			if rt._failed:
				return []
			if op in ["filter","takeWhile"]:
				if not value:
					if op == "takeWhile":
						return result
					keep = false
					break
			else:
				item = value
		if keep and reserve(1):
			result.append(item)
			if first_only:
				break
	return result


func extreme(op: String,data: Array,cmp: Variant) -> Variant:
	if data.is_empty():
		rt.throw_error("NoSuchElementException" if java else "InvalidOperationException","Kolekce je prázdná.","Empty collection.")
		return null
	var best: Variant = data[0]
	for value in data:
		if not rt.tick():
			return null
		var diff := order_by(cmp,value,best)
		if diff < 0 if op.begins_with("min") else diff > 0:
			best = value
	return best


func terminal(n: Dictionary,data: Array,args: Array) -> Variant:
	var op: String = n.op
	var callback: Variant = args[0] if not args.is_empty() else null
	match op:
		"collect": return collect(n,data,callback.d.op,callback.d.args)
		"groupBy","toDictionary": return collect(n,data,op,args)
		"sequenceEqual": return same_sequence(data,items(callback))
		"concatSeq":
			var other := items(callback)
			return box(n.ty,data+other) if reserve(data.size()+other.size()) else null
		"reversedSeq":
			var copy := data.duplicate()
			copy.reverse()
			return box(n.ty,copy)
		"findFirst": return box(n.ty,data.slice(0,1))
		"min","max","minBy","maxBy":
			if java:
				return box(n.ty,[] if data.is_empty() else [extreme(op,data,callback)])
			if op.ends_with("By"):
				return extreme(op,data,box("Comparator",[[callback,1]]))
			if callback != null:
				data = data.map(func(x): return rt.invoke_lambda(callback,[x]))
			return extreme(op,data,null)
		"reduce":
			var acc: Variant = callback if args.size() == 2 else null
			for i in data.size():
				if not rt.tick():
					return null
				acc = data[0] if i == 0 and args.size() == 1 else rt.invoke_lambda(args[-1],[acc,data[i]])
			if java and args.size() == 1:
				return box(n.ty,[] if data.is_empty() else [acc])
			if args.size() == 1 and data.is_empty():
				rt.throw_error("InvalidOperationException","Prázdná posloupnost.","Empty sequence.")
			return acc
		"distinct","chunk","flatMap","selectMany","zip":
			return transform(n,data,args)
	var acc: Variant = 0.0 if n.ty == "double" or op == "average" else 0
	var found := false
	for item in data:
		if not rt.tick():
			return null
		var value: Variant = rt.invoke_lambda(callback,[item]) if callback != null else item
		if rt._failed:
			return null
		match op:
			"forEach": pass
			"sum","average": acc = binary("+",acc,value,"double" if op == "average" else n.ty)
			"count":
				if callback == null or value:
					acc += 1
			"first","firstDefault","any":
				if callback == null or value:
					return item if op != "any" else true
			"last","lastDefault":
				if callback == null or value:
					acc = item
					found = true
			"all":
				if not value:
					return false
	match op:
		"sum","count": return acc
		"all","any": return op == "all"
		"average":
			if java:
				return box(n.ty,[] if data.is_empty() else [acc/data.size()])
			if not data.is_empty():
				return acc/data.size()
		"last","lastDefault","firstDefault","first":
			if found:
				return acc
			if op.ends_with("Default"):
				return default_value(n.ty)
		"forEach": return null
	rt.throw_error("InvalidOperationException","Žádný prvek nevyhovuje.","No matching element.")
	return null


func transform(n: Dictionary,data: Array,args: Array) -> Variant:
	var result := box(n.ty,[])
	var other := items(args[0]) if n.op == "zip" else []
	if n.op == "chunk" and args[0] <= 0:
		rt.throw_error("ArgumentOutOfRangeException","Neplatná velikost.","Invalid size.")
		return null
	for i in data.size():
		if not rt.tick() or i >= data.size() or not reserve(1):
			return null
		match n.op:
			"zip":
				if i >= other.size():
					break
				result.d.append(rt.invoke_lambda(args[1],[data[i],other[i]]))
			"chunk":
				if i%args[0] == 0:
					result.d.append(box(first(n.ty),data.slice(i,i+args[0])))
			"distinct":
				if index_of(result.d,data[i]) < 0:
					result.d.append(data[i])
			"flatMap","selectMany":
				var extra := items(rt.invoke_lambda(args[0],[data[i]]))
				if reserve(extra.size()):
					result.d.append_array(extra)
	return result


func collect(n: Dictionary,data: Array,op: String,args: Array) -> Variant:
	if op == "joining":
		var delim := text(args[0]) if not args.is_empty() else ""
		if not reserve(delim.length()*maxi(0,data.size()-1)):
			return null
		var parts := []
		for v in data:
			var s := text(v)
			if not reserve(s.length()):
				return null
			parts.append(s)
		return string_value(delim.join(parts))
	if op == "counting":
		return data.size()
	if op == "toList":
		return box(n.ty,data.duplicate())
	var d := {}
	if op == "partitioningBy":
		d = {false:box("List",[]),true:box("List",[])}
	for item in data:
		if not rt.tick() or not reserve(1):
			return null
		var value: Variant = rt.invoke_lambda(args[0],[item])
		var k: Variant = unbox(value)
		if op in ["toMap","toDictionary"]:
			if k in d:
				rt.throw_error("IllegalStateException" if java else "ArgumentException","Duplicitní klíč.","Duplicate key.")
				return null
			d[k] = rt.invoke_lambda(args[1],[item]) if args.size() == 2 else item
		elif args.size() == 2 and args[1].d.op == "counting":
			d[k] = d.get(k,0)+1
		else:
			if not d.has(k):
				d[k] = box(first(n.ty) if op == "groupBy" else "List",[])
				d[k].group_key = value
			d[k].d.append(item)
	return box(n.ty,d.values() if op == "groupBy" else d)
