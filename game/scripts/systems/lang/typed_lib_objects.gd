extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: Object, typy, výčty, výjimky, dvojice, Optional a objekty hry.
## Každá funkce dostane stroj, objekt před tečkou (u statických null) a pole argumentů.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Num = preload("res://scripts/systems/lang/js_number.gd")


# ---------------------------------------------------------------- Object

static func obj_new(rt, _o, _a: Array) -> Variant:
	var out := Obj.new()
	rt._heap.append(out)
	return out


## Výchozí equals: co si napsal hráč, najde stroj sám, sem se dostane jen jeho volání předka.
static func obj_equals(rt, o, a: Array) -> Variant:
	var other: Variant = a[0]
	if o is Obj and not o is EnumVal:
		if not o.t.info.kind in ["record", "struct", "record struct", "anonymous"]:
			return is_same(o, other)
		return other is Obj and other.t.info == o.t.info and rt.same_items(o.f, other.f)
	if o is Boxed or other is Boxed:
		return o is Boxed and other is Boxed and o.v == other.v and o.t.key == other.t.key
	return rt.equal(o, other)


static func obj_same(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return a[0] == null and a[1] == null
	if a[0] is Boxed or a[1] is Boxed:
		return obj_equals(rt, a[0], [a[1]])
	return rt.equal(a[0], a[1])


static func obj_referenceEquals(rt, _o, a: Array) -> Variant:
	return a[0] == a[1] if a[0] is String and a[1] is String else rt.identical(a[0], a[1])


static func obj_hashCode(rt, o, _a: Array) -> Variant:
	return rt.plain_hash(o) if o is Obj else rt.hash_of(o)


static func obj_getHashCode(rt, o, a: Array) -> Variant:
	return obj_hashCode(rt, o, a)


static func obj_toString(rt, o, _a: Array) -> Variant:
	return rt.plain_object_text(o, false) if o is Obj else rt.text(o)


static func obj_text(rt, _o, a: Array) -> Variant:
	return rt.text(a[0])


static func obj_toStringFormat(rt, o, a: Array) -> Variant:
	return rt.formatted(o, a[0] if a[0] != null else "", rt._want if rt._want != null and rt._want.kind == PRIM else null)


static func obj_getType(rt, o, _a: Array) -> Variant:
	return rt.type_object(rt.type_of_value(o))


static func obj_getClass(rt, o, _a: Array) -> Variant:
	return rt.type_object(rt.type_of_value(o))


static func obj_memberwiseClone(rt, o, _a: Array) -> Variant:
	var out := Obj.new()
	out.t = o.t
	out.f = o.f.duplicate()
	out.outer = o.outer
	out.cap = o.cap
	rt._heap.append(out)
	return out


static func obj_itself(_rt, o, _a: Array) -> Variant:
	return o


static func obj_culture(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("Locale" if rt.java else "CultureInfo")


static func set_obj_culture(_rt, _o, _a: Array) -> Variant:
	return null


static func obj_emptyArgs(rt, _o, a: Array) -> Variant:
	var out: Obj = obj_new(rt, null, a)
	out.t = rt.L.make(rt.L.info("EventArgs"))
	return out


# ---------------------------------------------------------------- Type a Class

static func type_name(rt, o, _a: Array) -> Variant:
	return rt.short_name(o.d)


static func type_fullName(rt, o, _a: Array) -> Variant:
	return rt.type_name(o.d)


static func type_baseType(rt, o, _a: Array) -> Variant:
	if o.d.kind == CLASS and o.d.info.base != null:
		return rt.type_object(rt.L.subst(o.d.info.base, rt.L.mapping(o.d)))
	return null if o.d == rt.L.object_t or o.d.kind == CLASS and o.d.info.kind == "interface" else rt.type_object(rt.L.object_t)


static func type_getSuperclass(rt, o, a: Array) -> Variant:
	return type_baseType(rt, o, a)


static func type_isClass(rt, o, _a: Array) -> Variant:
	return rt.L.is_ref(o.d) and not (o.d.kind == CLASS and o.d.info.kind == "interface")


static func type_isValueType(rt, o, _a: Array) -> Variant:
	return not rt.L.is_ref(o.d)


static func type_isInterface(_rt, o, _a: Array) -> Variant:
	return o.d.kind == CLASS and o.d.info.kind == "interface"


static func type_isEnum(_rt, o, _a: Array) -> Variant:
	return o.d.kind == CLASS and o.d.info.kind == "enum"


static func type_isRecord(_rt, o, _a: Array) -> Variant:
	return o.d.kind == CLASS and o.d.info.kind == "record"


static func type_isAbstract(_rt, o, _a: Array) -> Variant:
	return o.d.kind == CLASS and o.d.info.is_abstract()


static func type_isInstance(rt, o, a: Array) -> Variant:
	return rt.is_type(a[0], o.d)


static func type_cast(rt, o, a: Array) -> Variant:
	if a[0] != null and not rt.is_type(a[0], o.d):
		rt.bad_cast(a[0], o.d)
		return null
	return a[0]


static func type_getEnumConstants(rt, o, _a: Array) -> Variant:
	return rt.new_array(rt.L.array(o.d), rt.enum_all(o.d.info))


# ---------------------------------------------------------------- výčty

static func enum_name(_rt, o, _a: Array) -> Variant:
	return o.name


static func enum_ordinal(_rt, o, _a: Array) -> Variant:
	return o.v


static func enum_compareTo(rt, o, a: Array) -> Variant:
	if a[0] == null:
		if rt.java:
			rt.null_error()
			return null
		return 1
	return o.v - a[0].v if rt.java or _enum_type(o.t).info.under in ["byte", "sbyte", "short", "ushort"] else signi(o.v - a[0].v)


static func enum_getDeclaringClass(rt, o, _a: Array) -> Variant:
	return rt.type_object(_enum_type(o.t))


static func _enum_type(t: Type) -> Type:
	return t.info.base if t.info.kind != "enum" and t.info.base != null else t


static func enum_hasFlag(_rt, o, a: Array) -> Variant:
	return o.v & a[0].v == a[0].v


static func enum_of_values(rt, _o, _a: Array, info: Info) -> Variant:
	return rt.new_array(rt.L.array(info.self_type), rt.enum_all(info))


static func enum_of_valueOf(rt, _o, a: Array, info: Info) -> Variant:
	if a[0] == null:
		rt.fail("NullPointerException", "Name is null", "Jméno konstanty je null.", "The constant name is null.")
		return null
	var name: String = rt.text(a[0])
	if name in info.constants:
		return rt.enum_constant(info, name)
	rt.fail("IllegalArgumentException", "No enum constant %s.%s" % [info.full.replace("$", "."), name], "Výčet %s konstantu „%s“ nemá." % [info.name, name],
		"The enum %s has no constant \"%s\"." % [info.name, name], "Konstanty: %s." % ", ".join(info.constants), "Constants: %s." % ", ".join(info.constants))
	return null


static func enum_valueOfClass(rt, _o, a: Array) -> Variant:
	return enum_of_valueOf(rt, null, [a[1]], a[0].d.info)


static func _wanted(rt) -> Info:
	var t: Type = rt._want
	return (t.args[0] if t.kind == ARRAY else t).info


static func _enum_values(rt, info: Info) -> Array:
	var list: Array = rt.enum_all(info).duplicate()
	list.sort_custom(func(x, y): return x.v < y.v if x.v >= 0 and y.v >= 0 or x.v < 0 and y.v < 0 else x.v >= 0)
	return list


static func enum_getValues(rt, _o, _a: Array) -> Variant:
	return rt.new_array(rt._want, _enum_values(rt, _wanted(rt)))


static func enum_valuesOf(rt, _o, a: Array) -> Variant:
	return rt.new_array(rt.L.array(a[0].d), _enum_values(rt, a[0].d.info))


static func enum_getNames(rt, _o, _a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.string_t), _enum_values(rt, _wanted(rt)).map(func(v): return v.name))


static func enum_namesOf(rt, _o, a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.string_t), _enum_values(rt, a[0].d.info).map(func(v): return v.name))


static func _enum_parse(rt, info: Info, s: Variant, ignore: bool) -> EnumVal:
	if s == null:
		return null
	var total := 0
	for part in s.split(","):
		var name: String = part.strip_edges()
		if name.is_valid_int():
			total |= name.to_int()
			continue
		var hit := ""
		for c in info.constants:
			if c == name or ignore and c.to_lower() == name.to_lower():
				hit = c
				break
		if hit == "":
			return null
		total |= info.values[hit]
	return rt.enum_value(info, total)


static func enum_parse(rt, _o, a: Array) -> Variant:
	return _enum_parsed(rt, _wanted(rt), a[0], a.size() > 1 and a[1])


static func enum_parseOf(rt, _o, a: Array) -> Variant:
	return _enum_parsed(rt, a[0].d.info, a[1], a.size() > 2 and a[2])


static func _enum_parsed(rt, info: Info, s: Variant, ignore: bool) -> Variant:
	var out := _enum_parse(rt, info, s, ignore)
	if out == null:
		if s == null:
			rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 'value')", "Text je null.", "The text is null.")
		else:
			rt.fail("ArgumentException", "Must specify valid information for parsing in the string. (Parameter 'value')" if s.strip_edges() == "" else "Requested value '%s' was not found." % s, "Výčet %s hodnotu „%s“ nemá." % [info.name, s],
				"The enum %s has no value \"%s\"." % [info.name, s], "Zkus Enum.TryParse.", "Try Enum.TryParse.")
	return out


static func enum_tryParse(rt, _o, a: Array) -> Variant:
	return _enum_try(rt, a[0], false, a[1])


static func enum_tryParseCase(rt, _o, a: Array) -> Variant:
	return _enum_try(rt, a[0], a[1], a[2])


static func _enum_try(rt, s: Variant, ignore: bool, cell: Array) -> bool:
	var info := _wanted(rt)
	var out := _enum_parse(rt, info, s, ignore)
	cell[0] = out if out != null else rt.enum_value(info, 0)
	return out != null


static func enum_isDefined(_rt, _o, a: Array) -> Variant:
	return a[0].name != ""


static func enum_isDefinedOf(_rt, _o, a: Array) -> Variant:
	var info: Info = a[0].d.info
	if a[1] is String:
		return a[1] in info.constants
	return (a[1].v if a[1] is EnumVal or a[1] is Boxed else a[1]) in info.values.values()


static func enum_getName(_rt, _o, a: Array) -> Variant:
	return a[0].name if a[0].name != "" else null


static func enum_getNameOf(rt, _o, a: Array) -> Variant:
	var v: EnumVal = a[1] if a[1] is EnumVal else rt.enum_value(a[0].d.info, a[1])
	return v.name if v.name != "" else null


# ---------------------------------------------------------------- rozhraní

static func any_compareTo(rt, o, a: Array) -> Variant:
	if a[0] == null and not rt.java:
		return 1
	return rt.compare(o, a[0])


static func any_compare(rt, o, a: Array) -> Variant:
	return rt.compare(a[0], a[1]) if o == null else rt.compare_by(o, a[0], a[1])


static func any_equalsBy(rt, o, a: Array) -> Variant:
	return rt.equal(a[0], a[1]) if o == null else rt.equal_by(o, a[0], a[1])


static func any_hashBy(rt, o, a: Array) -> Variant:
	return rt.hash_of(a[0]) if o == null else rt.hash_by(o, a[0])


static func any_dispose(rt, o, _a: Array) -> Variant:
	if o is C.Iter:
		o.close(rt)
	return null


static func any_clone(rt, o, _a: Array) -> Variant:
	if o is Arr:
		var out: Arr = rt.new_array(o.t, o.a.duplicate())
		out.dims = o.dims
		return out
	return o


static func any_getEnumerator(rt, o, _a: Array) -> Variant:
	return rt.iterate(o)


# ---------------------------------------------------------------- výjimky

static func _text_or_null(rt, v: Variant) -> Variant:
	return null if v == null else rt.text(v)


static func _exception(rt, o: Variant) -> Obj:
	var out: Obj = o
	if out == null:
		out = Obj.new()
		out.t = rt._want
		rt._heap.append(out)
	out.ext.message = null
	out.ext.cause = null
	return out


static func exc_new(rt, o, a: Array) -> Variant:
	var out := _exception(rt, o)
	if a.size() == 1 and a[0] is Obj:
		out.ext.cause = a[0]
		out.ext.message = rt.text(a[0])
	elif a.size() > 0:
		out.ext.message = _text_or_null(rt, a[0])
		if a.size() > 1:
			out.ext.cause = a[1]
	if a.size() == 1 and out.t.info.lib and not rt.java and out.t.info.name in ["ArgumentNullException", "ArgumentOutOfRangeException", "ObjectDisposedException"]:
		var name: Variant = out.ext.message
		out.ext.message = null
		if out.t.info.name == "ObjectDisposedException":
			return exc_newDisposed(rt, out, [name, null])
		if name != null:
			out.ext.param = name
	return out


static func exc_newArgument(rt, o, a: Array) -> Variant:
	var out := _exception(rt, o)
	out.ext.message = _text_or_null(rt, a[0])
	out.ext.param = a[1]
	if a.size() > 2:
		out.ext.cause = a[2]
	return out


static func exc_newNull(rt, o, a: Array) -> Variant:
	return exc_newArgument(rt, o, [a[1], a[0]])


static func exc_newRange(rt, o, a: Array) -> Variant:
	var out: Obj = exc_newArgument(rt, o, [a[-1], a[0]])
	if a.size() > 2 and a[1] != null:
		out.ext.actual = a[1]
	return out


static func exc_newDisposed(rt, o, a: Array) -> Variant:
	var out := _exception(rt, o)
	out.ext.object_name = a[0]
	out.ext.message = "%s\nObject name: '%s'." % [a[1] if a[1] != null else "Cannot access a disposed object.", a[0]]
	return out


static func exc_newIndex(rt, o, a: Array) -> Variant:
	return exc_new(rt, o, ["Index out of range: %d" % a[0]])


static func exc_newObject(rt, o, a: Array) -> Variant:
	var out: Obj = exc_new(rt, o, [rt.text(a[0])])
	if a[0] is Obj and a[0].ext.has("message"):
		out.ext.cause = a[0]
	return out


static func exc_message(rt, o, _a: Array) -> Variant:
	return null if rt.java and o.ext.get("message") == null else rt.own_message(o)


static func exc_innerException(_rt, o, _a: Array) -> Variant:
	return o.ext.get("cause")


static func exc_toString(rt, o, _a: Array) -> Variant:
	return rt.exception_full(o)


static func exc_stackTrace(_rt, _o, _a: Array) -> Variant:
	return null


static func exc_getBaseException(_rt, o, _a: Array) -> Variant:
	while o.ext.get("cause") != null:
		o = o.ext.cause
	return o


static func exc_printStackTrace(_rt, _o, _a: Array) -> Variant:
	return null                        # píše na chybový výstup, ten hra neukazuje


static func exc_initCause(_rt, o, a: Array) -> Variant:
	o.ext.cause = a[0]
	return o


static func exc_addSuppressed(rt, o, a: Array) -> Variant:
	rt.suppress(o, a[0])
	return null


static func exc_getSuppressed(rt, o, _a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.make(rt.L.info("Throwable"))), o.ext.get("suppressed", []).duplicate())


static func exc_getStackTrace(rt, _o, _a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.make(rt.L.info("StackTraceElement"))), [])


static func exc_paramName(_rt, o, _a: Array) -> Variant:
	return o.ext.get("param")


static func exc_actualValue(_rt, o, _a: Array) -> Variant:
	return o.ext.get("actual")


static func exc_objectName(_rt, o, _a: Array) -> Variant:
	return o.ext.get("object_name", "")


static func _bad_argument(rt, name: String, message: String, parameter: Variant, actual: Variant = null) -> Variant:
	if parameter != null:
		message += " (Parameter '%s')" % parameter
	if actual != null:
		message += "\nActual value was %s." % rt.text(actual)
	rt.fail(name, message, "Argument %s má nepovolenou hodnotu." % (parameter if parameter != null else ""), "The argument %s has a value that is not allowed." % (parameter if parameter != null else ""))
	return null


static func exc_ifNull(rt, _o, a: Array) -> Variant:
	return _bad_argument(rt, "ArgumentNullException", "Value cannot be null.", a[1] if a.size() > 1 else null) if a[0] == null else null


static func exc_ifEmpty(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return exc_ifNull(rt, o, a)
	return _bad_argument(rt, "ArgumentException", "The value cannot be an empty string.", a[1] if a.size() > 1 else null) if a[0] == "" else null


static func exc_ifBlank(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return exc_ifNull(rt, o, a)
	return _bad_argument(rt, "ArgumentException", "The value cannot be an empty string or composed entirely of whitespace.", a[1] if a.size() > 1 else null) if a[0].strip_edges() == "" else null


static func _out_of_range(rt, a: Array, at: int, text: String) -> Variant:
	var name: Variant = a[at] if a.size() > at else ""
	return _bad_argument(rt, "ArgumentOutOfRangeException", "%s ('%s') must be %s." % [name, rt.text(a[0]), text], name, a[0])


static func _sign(v: Variant) -> int:
	if v is Vector3:
		v = v.x
	if v is C.Big:
		return 0 if v.m.is_empty() else (-1 if v.neg else 1)
	return int(signf(v)) if v is float else signi(v)


static func exc_ifNegative(rt, _o, a: Array) -> Variant:
	return _out_of_range(rt, a, 1, "a non-negative value") if _sign(a[0]) < 0 else null


static func exc_ifNotPositive(rt, _o, a: Array) -> Variant:
	return _out_of_range(rt, a, 1, "a non-negative and non-zero value") if _sign(a[0]) <= 0 else null


static func exc_ifZero(rt, _o, a: Array) -> Variant:
	return _out_of_range(rt, a, 1, "a non-zero value") if _sign(a[0]) == 0 else null


static func exc_ifGreater(rt, _o, a: Array) -> Variant:
	return _out_of_range(rt, a, 2, "less than or equal to '%s'" % rt.text(a[1])) if rt.compare(a[0], a[1]) > 0 else null


static func exc_ifLess(rt, _o, a: Array) -> Variant:
	return _out_of_range(rt, a, 2, "greater than or equal to '%s'" % rt.text(a[1])) if rt.compare(a[0], a[1]) < 0 else null


# ---------------------------------------------------------------- n-tice a dvojice

static func tuple_create(rt, _o, a: Array) -> Variant:
	var out := Tup.new()
	out.t = rt._want
	out.a = a
	return out


static func pair_new(rt, _o, a: Array) -> Variant:
	var out := Holder.new()
	out.t = rt._want
	out.d = a
	rt._heap.append(out)
	return out


static func pair_create(rt, o, a: Array) -> Variant:
	return pair_new(rt, o, a)


static func pair_item1(_rt, o, _a: Array) -> Variant:
	return o.d[0]


static func pair_item2(_rt, o, _a: Array) -> Variant:
	return o.d[1]


static func pair_item3(_rt, o, _a: Array) -> Variant:
	return o.d[2]


static func entry_new(rt, _o, a: Array) -> Variant:
	return rt.new_entry(a[0], a[1], rt._want)


static func entry_create(rt, _o, a: Array) -> Variant:
	return rt.new_entry(a[0], a[1], rt._want)


static func entry_key(_rt, o, _a: Array) -> Variant:
	return o.key


static func entry_value(_rt, o, _a: Array) -> Variant:
	return o.value


static func entry_deconstruct(_rt, o, a: Array) -> Variant:
	a[0][0] = o.key
	a[1][0] = o.value
	return null


static func entry_setValue(_rt, o, a: Array) -> Variant:
	var old: Variant = o.value
	o.value = a[0]
	return old


static func entry_comparingByKey(rt, _o, a: Array) -> Variant:
	var by: Variant = a[0] if a.size() > 0 else null
	return rt.native_fn(func(r, x): return r.compare_by(by, x[0].key, x[1].key))


static func entry_comparingByValue(rt, _o, a: Array) -> Variant:
	var by: Variant = a[0] if a.size() > 0 else null
	return rt.native_fn(func(r, x): return r.compare_by(by, x[0].value, x[1].value))


static func lazy_new(rt, _o, a: Array) -> Variant:
	var out: Holder = rt.new_holder("")
	out.e = a[0]
	return out


static func lazy_value(rt, o, _a: Array) -> Variant:
	if o.n == 0:
		o.d = rt.call_fn(o.e, [])
		o.n = 1
	return o.d


static func lazy_isValueCreated(_rt, o, _a: Array) -> Variant:
	return o.n == 1


# ---------------------------------------------------------------- Optional

static func _maybe(rt, v: Variant, type: Type = null) -> Holder:
	var out: Holder = rt.new_holder("", v)
	if type != null:
		out.t = type
	return out


static func optional_of(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	return _maybe(rt, a[0])


static func optional_ofNullable(rt, _o, a: Array) -> Variant:
	return _maybe(rt, a[0])


static func optional_empty(rt, _o, _a: Array) -> Variant:
	return _maybe(rt, null)


static func optional_isPresent(_rt, o, _a: Array) -> Variant:
	return o.d != null


static func optional_isEmpty(_rt, o, _a: Array) -> Variant:
	return o.d == null


static func optional_get(rt, o, _a: Array) -> Variant:
	if o.d == null:
		rt.fail("NoSuchElementException", "No value present", "Optional je prázdný.", "The Optional is empty.", "Použij orElse, nebo nejdřív ověř isPresent().", "Use orElse or check isPresent() first.")
	return o.d


static func optional_orElse(_rt, o, a: Array) -> Variant:
	return o.d if o.d != null else a[0]


static func optional_orElseGet(rt, o, a: Array) -> Variant:
	return o.d if o.d != null else rt.call_fn(a[0], [])


static func optional_orElseThrow(rt, o, a: Array) -> Variant:
	if o.d == null:
		var v: Variant = rt.call_fn(a[0], [])
		if not rt._failed:
			rt.throw_value(v)
	return o.d


static func optional_ifPresent(rt, o, a: Array) -> Variant:
	if o.d != null:
		rt.call_fn(a[0], [o.d])
	return null


static func optional_ifPresentOrElse(rt, o, a: Array) -> Variant:
	if o.d != null:
		rt.call_fn(a[0], [o.d])
	else:
		rt.call_fn(a[1], [])
	return null


static func optional_map(rt, o, a: Array) -> Variant:
	var type: Type = rt._want
	return _maybe(rt, rt.call_fn(a[0], [o.d]) if o.d != null else null, type)


static func optional_flatMap(rt, o, a: Array) -> Variant:
	return rt.call_fn(a[0], [o.d]) if o.d != null else o


static func optional_filter(rt, o, a: Array) -> Variant:
	return o if o.d == null or rt.call_fn(a[0], [o.d]) else _maybe(rt, null, o.t)


static func optional_or(rt, o, a: Array) -> Variant:
	return o if o.d != null else rt.call_fn(a[0], [])


static func optional_stream(rt, o, _a: Array) -> Variant:
	var data := [o.d] if o.d != null else []
	return rt.new_seq(func(r): return r.iterate(r.new_array(null, data)))


static func objects_hash(rt, _o, a: Array) -> Variant:
	return rt.list_hash(a[0].a)


static func objects_hashCode(rt, _o, a: Array) -> Variant:
	return rt.hash_of(a[0])


static func objects_toString(rt, _o, a: Array) -> Variant:
	return rt.text(a[0]) if a[0] != null else a[1]


static func objects_requireNonNull(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.fail("NullPointerException", a[1] if a.size() > 1 else null, "Hodnota nesmí být null.", "The value must not be null.")
	return a[0]


static func objects_isNull(_rt, _o, a: Array) -> Variant:
	return a[0] == null


static func objects_nonNull(_rt, _o, a: Array) -> Variant:
	return a[0] != null


static func objects_requireNonNullElse(rt, _o, a: Array) -> Variant:
	return a[0] if a[0] != null else objects_requireNonNull(rt, null, [a[1], "defaultObj"])


static func objects_compare(rt, _o, a: Array) -> Variant:
	return 0 if rt.identical(a[0], a[1]) else rt.compare_by(a[2], a[0], a[1])


static func objects_checkIndex(rt, _o, a: Array) -> Variant:
	if a[0] < 0 or a[0] >= a[1]:
		rt.fail("IndexOutOfBoundsException", "Index %d out of bounds for length %d" % [a[0], a[1]], "Index %d je mimo délku %d." % [a[0], a[1]], "Index %d is outside the length %d." % [a[0], a[1]])
	return a[0]


# ---------------------------------------------------------------- HashCode v C#

static func hashcode_new(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("HashCode", [17])


static func hashcode_add(rt, o, a: Array) -> Variant:
	o.d[0] = (o.d[0] * 31 + rt.hash_of(a[0])) & 0x7FFFFFFF
	return null


static func hashcode_toHashCode(_rt, o, _a: Array) -> Variant:
	return o.d[0]


static func hashcode_combine(rt, _o, a: Array) -> Variant:
	var out := 17
	for x in a:
		out = (out * 31 + rt.hash_of(x)) & 0x7FFFFFFF
	return out


# ---------------------------------------------------------------- Index, Range a delegáti v C#

static func index_new(rt, _o, a: Array) -> Variant:
	return rt.end_index(a[0], a.size() > 1 and a[1], rt.L.make(rt.L.info("Index")))


static func index_value(_rt, o, _a: Array) -> Variant:
	return o.d[0]


static func index_isFromEnd(_rt, o, _a: Array) -> Variant:
	return o.d[1]


static func index_getOffset(_rt, o, a: Array) -> Variant:
	return a[0] - o.d[0] if o.d[1] else o.d[0]


static func range_new(rt, _o, a: Array) -> Variant:
	return rt.new_holder("Range", a[0].d + a[1].d)


static func range_start(rt, o, _a: Array) -> Variant:
	return rt.end_index(o.d[0], o.d[1], rt.L.make(rt.L.info("Index")))


static func range_end(rt, o, _a: Array) -> Variant:
	return rt.end_index(o.d[2], o.d[3], rt.L.make(rt.L.info("Index")))


static func fn_getInvocationList(rt, o, _a: Array) -> Variant:
	var list: Array = [o] if o.many.is_empty() else o.many
	return rt.new_array(rt._want, list.duplicate()) if rt.reserve(list.size()) else null


static func fn_method(rt, o, _a: Array) -> Variant:
	var one = o if o.many.is_empty() else o.many[-1]
	return rt.new_holder("MethodInfo", one.key[0].name if one.key != null else "<Main>b__0")


static func fn_target(_rt, o, _a: Array) -> Variant:
	var one = o if o.many.is_empty() else o.many[-1]
	return one.key[1] if one.key != null else null


static func method_name(_rt, o, _a: Array) -> Variant:
	return o.d
