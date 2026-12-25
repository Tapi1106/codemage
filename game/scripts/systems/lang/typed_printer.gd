extends "res://scripts/systems/lang/typed_machine.gd"
## Text, rovnost, pořadí a hash hodnot C# a Javy.

const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Order = preload("res://scripts/systems/lang/typed_order.gd")
const SYSTEM := {"int": "Int32", "long": "Int64", "double": "Double", "float": "Single", "bool": "Boolean", "char": "Char", "decimal": "Decimal",
	"byte": "Byte", "sbyte": "SByte", "short": "Int16", "ushort": "UInt16", "uint": "UInt32", "ulong": "UInt64"}
const JAVA_CODES := {"int": "I", "long": "J", "double": "D", "float": "F", "bool": "Z", "char": "C", "byte": "B", "short": "S"}
## Zprávy, které má výjimka C# bez vlastního textu.
const MESSAGES := {"NullReferenceException": "Object reference not set to an instance of an object.", "DivideByZeroException": "Attempted to divide by zero.",
	"OverflowException": "Arithmetic operation resulted in an overflow.", "ArithmeticException": "Overflow or underflow in the arithmetic operation.",
	"ArgumentException": "Value does not fall within the expected range.", "ArgumentNullException": "Value cannot be null.",
	"ArgumentOutOfRangeException": "Specified argument was out of the range of valid values.",
	"InvalidOperationException": "Operation is not valid due to the current state of the object.", "NotSupportedException": "Specified method is not supported.",
	"NotImplementedException": "The method or operation is not implemented.", "IndexOutOfRangeException": "Index was outside the bounds of the array.",
	"InvalidCastException": "Specified cast is not valid.", "FormatException": "One of the identified items was in an invalid format.",
	"KeyNotFoundException": "The given key was not present in the dictionary.", "TimeoutException": "The operation has timed out.",
	"OutOfMemoryException": "Insufficient memory to continue the execution of the program.", "SystemException": "System error.",
	"ApplicationException": "Error in the application.", "IOException": "I/O error occurred.", "UnauthorizedAccessException": "Attempted to perform an unauthorized operation.",
	"FileNotFoundException": "Unable to find the specified file.", "StackOverflowException": "Operation caused a stack overflow.",
	"AggregateException": "One or more errors occurred.", "InvalidDataException": "Found invalid data while decoding.",
	"SwitchExpressionException": "Non-exhaustive switch expression failed to match its input.", "ObjectDisposedException": "Cannot access a disposed object."}

const MAX_NESTED := 400

var _nested := 0
var _nesting := 0
var _identity := 0


# ---------------------------------------------------------------- text

func text(v: Variant, quiet := false) -> String:
	if v is String:
		return v
	if v is V.JStr:
		return v.s
	if v == null:
		return "null" if java else ""
	if v is int:
		return str(v)
	if v is bool:
		return ("true" if v else "false") if java else ("True" if v else "False")
	if v is float or v is Vector3:
		spend_exponent(v if v is float else v.x)
		return Format.java_text(v) if java else Format.sharp_text(v)
	if v is Vector2i:
		return char_text(v.x)
	if v is V.Boxed:
		return str(v.v) if v.v >= 0 or v.t.name != "ulong" else V.unsigned_text(v.v)
	if v is Big:
		return Decimal.big_text(v)
	if v is Vector2:
		return "Vec2@%x" % identity_of(v) if java and not quiet else ("(%s, %s)" % [text(v.x), text(v.y)] if quiet else "CodeMageGame.Vec2")
	if v is Handle:
		return ("%s@%x" % [v.kind, v.id + 4096] if java else "CodeMageGame." + v.kind) if not quiet else v.kind
	if _nested > 60 or _frames > FRAMES:
		if _nested > 200:
			abort("Objekt obsahuje sám sebe, vypsat ho nejde.", "The object contains itself and cannot be printed.")
			return ""
		return on_empty_stack(func() -> Variant: return _thing(v, quiet))
	return _thing(v, quiet)


func _thing(v: Variant, quiet: bool) -> String:
	_nested += 1
	_frames += 6
	var out: String = object_text(v, quiet) if v is V.Obj else thing_text(v, quiet)
	_nested -= 1
	_frames -= 6
	return out


func char_text(n: int) -> String:
	return String.chr(n) if n > 0 and (n < 0xD800 or n > 0xDFFF) else ("\uFFFD" if n == 0 else "?")


func peek(v: Variant) -> String:
	return text(v, true) if v != null else "null"


func object_text(o: V.Obj, quiet: bool) -> String:
	if o.t == null:
		return "?"
	if not quiet and not o.t.info.lib:
		var m := method_named(o, "toString" if java else "ToString", 0)
		if m != null and m.code != null:
			var s: Variant = invoke(m.code, o, [])
			return text(s) if s != null else ("null" if java else "")
	return plain_object_text(o, quiet)


## Text objektu bez hráčovy metody toString: volá ho i super.toString().
func plain_object_text(o: V.Obj, quiet: bool) -> String:
	if o is V.EnumVal:
		return enum_text(o)
	if o.ext.has("message"):
		return exception_full(o)
	var info: V.Info = o.t.info
	if info.kind in ["record", "record struct", "anonymous"] or quiet and not info.lib:
		return record_text(o, quiet)
	if o.ext.has("base"):
		return text(o.ext.base, quiet) if java else type_name(o.t)
	return type_name(o.t) + ("@%x" % (hash_of(o) & 4294967295) if java else "")


func enum_text(o: V.EnumVal) -> String:
	if o.name != "" or java:
		return o.name
	if o.t.info.flags:
		var left := o.v
		var names := []
		var info: V.Info = o.t.info
		var keys := info.constants.duplicate()
		keys.sort_custom(func(a, b): return info.values[a] > info.values[b])
		for name in keys:
			var n: int = info.values[name]
			if n != 0 and left & n == n:
				left &= ~n
				names.push_front(name)
		if left == 0 and not names.is_empty():
			return ", ".join(names)
	return str(o.v)


## Záznam se vypíše i s hodnotami. V tichém režimu tak vypadá každý objekt.
func record_text(o: V.Obj, quiet: bool) -> String:
	var parts := []
	var info: V.Info = o.t.info
	if java:
		for f: V.Field in _shown_fields(info):
			parts.append(f.name + "=" + text(o.f[f.slot], quiet))
		return (info.name if info.name != "" else L.show(o.t)) + "[" + ", ".join(parts) + "]"
	for f: V.Field in _shown_fields(info):
		var v: Variant = null
		if f.slot >= 0:
			v = o.f[f.slot]
		elif not quiet:
			v = call_method(f.getter, o, [])
		else:
			continue
		if _failed:
			return ""
		parts.append(f.name + " = " + text(v, quiet))
	return ("" if info.kind == "anonymous" else info.name + " ") + ("{ " + ", ".join(parts) + " }" if not parts.is_empty() else "{ }")


func _shown_fields(info: V.Info) -> Array:
	var out := []
	if info.base != null and not info.base.info.lib:
		out = _shown_fields(info.base.info)
	for f: V.Field in info.fields.values():
		if not f.is_static and f.name != "EqualityContract" and not f.name.begins_with("this") and (java or info.kind == "anonymous" or f.access == "public" or info.kind not in ["record", "record struct"]):
			if out.any(func(x): return x.name == f.name):
				continue
			if f.slot >= 0 or f.getter != null:
				out.append(f)
	return out


## VIRTUAL (typed_collections.gd): kolekce a další knihovní objekty.
func thing_text(v: Variant, quiet: bool) -> String:
	if v is V.Arr:
		if quiet:
			return "[" + ", ".join(v.a.slice(0, 60).map(func(x): return text(x, true))) + "]"
		return type_name(v.t) + ("@%x" % identity_of(v) if java else "")
	if v is V.Tup:
		return "(" + ", ".join(v.a.map(func(x): return text(x, quiet))) + ")"
	if v is V.Fn:
		return "lambda" if quiet else ("Main$$Lambda@%x" % identity_of(v) if java else type_name(v.t) if v.t != null else "System.Delegate")
	return type_name(v.t) + ("@%x" % identity_of(v) if java else "") if v is V.Thing and v.t != null else ""


# ---------------------------------------------------------------- výjimky

func exception_text(o: V.Obj) -> String:
	var name := "getMessage" if java else "Message"
	var m := method_named(o, name, 0) if not o.t.info.lib else null
	if m != null and m.code != null and _nested < 5 and not _failed:
		_nested += 1
		var s: Variant = invoke(m.code, o, [])
		_nested -= 1
		return text(s) if s != null else ""
	return own_message(o) if o.ext.get("message") != null or not java else ""


## Text výjimky. C# ho má vždycky, i když ho program nezadal.
func own_message(o: V.Obj) -> String:
	var message: Variant = o.ext.get("message")
	if message == null:
		if java:
			return ""
		var name: String = o.t.info.name
		message = MESSAGES.get(name, "") if o.t.info.lib and MESSAGES.has(name) else "Exception of type '%s' was thrown." % type_name(o.t)
	if o.ext.get("param") != null and not java:
		message += " (Parameter '%s')" % o.ext.param
		if o.ext.has("actual"):
			message += "\nActual value was %s." % text(o.ext.actual)
	return message


func exception_full(o: V.Obj) -> String:
	var message := exception_text(o)
	if java:
		var has: bool = o.ext.get("message") != null or message != ""
		return type_name(o.t) + (": " + message if has else "")
	var out := type_name(o.t) + (": " + message if message != "" else "")
	if o.ext.get("cause") != null:
		out += "\n ---> " + text(o.ext.cause) + "\n   --- End of inner exception stack trace ---"
	return out


# ---------------------------------------------------------------- jména typů

func type_name(t: V.Type) -> String:
	if t == null:
		return "Object"
	match t.kind:
		V.PRIM:
			return t.name.replace("bool", "boolean") if java else "System." + SYSTEM[t.name]
		V.ARRAY:
			if java:
				var x: V.Type = t.args[0]
				return "[" + (JAVA_CODES[x.name] if x.kind == V.PRIM else (type_name(x) if x.kind == V.ARRAY else "L" + type_name(x) + ";"))
			return type_name(t.args[0]) + "[" + ",".repeat(t.rank - 1) + "]"
		V.TUPLE:
			return "System.ValueTuple`%d[%s]" % [t.args.size(), ",".join(t.args.map(type_name))]
		V.NULLABLE:
			return "System.Nullable`1[%s]" % type_name(t.args[0])
		V.CLASS:
			var name := t.info.full
			if java:
				if t.info.lib and not "." in name:
					name = ("" if t.info.name in ["Mage", "Enemy", "World", "Familiar", "Damage", "Spell", "Stats", "Target", "Vec2", "Element", "Event"] else "java.lang.") + name
				return name
			if t.args.is_empty():
				return name
			return "%s[%s]" % [_open_name(t.info), ",".join(t.args.map(type_name))]
	return t.name


## Jméno generického typu C# bez argumentů: Seznam`1+Uzel.
func _open_name(info: V.Info) -> String:
	var own := info.tparams.size() - info.borrowed
	var name := info.full.get_slice("`", 0) if info.borrowed == 0 else _open_name(info.outer) + "+" + info.name
	return name + "`%d" % own if own > 0 else name


## Krátké jméno: getSimpleName() a Type.Name.
func short_name(t: V.Type) -> String:
	match t.kind:
		V.PRIM:
			return t.name.replace("bool", "boolean") if java else SYSTEM[t.name]
		V.ARRAY:
			return short_name(t.args[0]) + "[" + ",".repeat(t.rank - 1) + "]"
		V.TUPLE:
			return "ValueTuple`%d" % t.args.size()
		V.NULLABLE:
			return "Nullable`1"
		V.CLASS:
			var own := t.info.tparams.size() - t.info.borrowed
			return t.info.name + ("`%d" % own if not java and own > 0 else "")
	return t.name


# ---------------------------------------------------------------- formát

## $"{hodnota:formát}" a string.Format
func formatted(v: Variant, format: String, type: V.Type = null) -> String:
	if format == "" or v == null or v is String:
		return text(v)
	if v is V.EnumVal:
		match format.to_upper():
			"D":
				return str(v.v)
			"X":
				return "%08X" % v.v
		return enum_text(v)
	if v is bool or v is Vector2i:
		return text(v)
	if format.length() > 100 and not spend(format.length() * format.length() >> 8):
		return ""
	if v is int or v is float or v is Vector3 or v is Big or v is V.Boxed:
		var kind := "int"
		if v is V.Boxed:
			kind = v.t.name
			v = v.v
		elif type != null:
			kind = type.name if type.kind == V.PRIM else (type.args[0].name if type.kind == V.NULLABLE else "int")
		if kind == "ulong" and v < 0 and format[0].to_upper() != "X":
			v = Decimal.parse(V.unsigned_text(v), 1)
		if v is float:
			spend_exponent(v)
		var out: Variant = Format.sharp_number(v, format, kind)
		if out == null:
			fail("FormatException", "Format specifier was invalid.", "Formát „%s“ se k tomuhle číslu nehodí." % format, "The format \"%s\" does not fit this number." % format, "Desetinná čísla formátuje F2, celá D3.", "Use F2 for decimal numbers and D3 for whole numbers.")
			return ""
		return out
	if v is V.Obj and v.t != null and not v.t.info.lib:
		var m := method_named(v, "ToString", 2)
		if m != null and m.code != null:
			return text(invoke(m.code, v, [format, null]))
	return text(v)


# ---------------------------------------------------------------- rovnost

func identity_of(v: Variant) -> int:
	if v is V.Thing or v is V.JStr:
		if not v.has_meta("hash"):
			_identity += 1
			v.set_meta("hash", (_identity * 1640531527 + 460141958) & 1073741823)
		return v.get_meta("hash")
	return hash(v) & 1073741823


## == nad odkazy.
func identical(x: Variant, y: Variant) -> bool:
	if x == null or y == null:
		return x == null and y == null
	if x is V.JStr or y is V.JStr:
		return is_same(x, y)
	if x is String:
		return y is String and x == y
	if x is V.Fn and y is V.Fn:
		return is_same(x, y) if java else same_function(x, y)
	if x is V.Boxed and y is V.Boxed:
		return is_same(x, y) or java and x.v == y.v and x.v >= -128 and x.v <= 127
	if x is RefCounted:
		return is_same(x, y)
	if not java or typeof(x) != typeof(y):
		return false
	match typeof(x):
		TYPE_INT:
			return x == y and x >= -128 and x <= 127
		TYPE_VECTOR2I:
			return x == y and x.x <= 127
		TYPE_BOOL:
			return x == y
	return false


## Rovnost obsahem: equals a Equals.
func equal(x: Variant, y: Variant) -> bool:
	if x is V.JStr:
		x = x.s
	if y is V.JStr:
		y = y.s
	if x is V.Boxed or y is V.Boxed:
		return x is V.Boxed and y is V.Boxed and x.v == y.v and x.t.key == y.t.key
	if x == null or y == null:
		return x == null and y == null
	if typeof(x) != typeof(y):
		return false
	if not x is Object:
		return x == y or x is float and is_nan(x) and is_nan(y)
	if is_same(x, y):
		return true
	if x is Big:
		return y is Big and Decimal.compare_big(x, y) == 0 and (x.kind != 2 or x.scale == y.scale)
	return _nested_work("equals" if java else "Equals", _same_things, [x, y]) == true


## Práce, která se může do sebe vnořovat přes prvky kolekcí. Seznam, který obsahuje sám sebe, skončí výjimkou.
func _nested_work(name: String, work: Callable, args: Array) -> Variant:
	if _nesting >= MAX_NESTED:
		too_deep(name)
		return null
	_nesting += 1
	var out: Variant
	if _frames > FRAMES:
		out = on_empty_stack(work.bindv(args))
	else:
		_frames += 6
		out = work.callv(args)
		_frames -= 6
	_nesting -= 1
	return out


func _same_things(x: Variant, y: Variant) -> bool:
	if x is V.EnumVal:
		return false
	if x is V.Obj:
		return _same_objects(x, y)
	if x is V.Tup:
		return y is V.Tup and same_items(x.a, y.a)
	if x is V.Fn:
		return y is V.Fn and same_function(x, y)
	return same_library(x, y)


## VIRTUAL (typed_collections.gd): rovnost kolekcí.
func same_library(_x: Variant, _y: Variant) -> bool:
	return false


func same_items(a: Array, b: Array) -> bool:
	if a.size() != b.size():
		return false
	for i in a.size():
		if not spend() or not equal(a[i], b[i]):
			return false
	return true


func _same_objects(x: V.Obj, y: Variant) -> bool:
	if x.t == null:
		return false
	var m := equals_method(x, y)
	if m != null:
		return invoke(m.code, x, [y]) == true
	if x.ext.has("base"):
		return equal(x.ext.base, y.ext.base if y is V.Obj and y.ext.has("base") else y) if java else false
	if not y is V.Obj or y.t == null or x.t.info != y.t.info or not x.t.info.kind in ["record", "struct", "record struct", "anonymous"]:
		return false
	return same_items(x.f, y.f)


## equals(Object) nebo Equals, který si napsal hráč. null = platí výchozí rovnost.
func equals_method(x: V.Obj, y: Variant) -> V.Method:
	var info: V.Info = x.t.info
	if info.lib or info.kind == "anonymous":
		return null
	var known: Dictionary = _found.get_or_add(info, {})
	if not known.has("equals"):
		var wide: V.Method = null
		var narrow: V.Method = null
		var i := info
		while i != null and not i.lib:
			for m: V.Method in i.methods.get("equals" if java else "Equals", []):
				if m.is_static or m.code == null or m.params.size() != 1:
					continue
				if m.params[0].type.key == L.object_t.key:
					wide = m if wide == null else wide
				elif not java and narrow == null and i.ifaces.any(func(t): return t.info.name == "IEquatable"):
					narrow = m
			i = i.base.info if i.base != null else null
		known.equals = [wide, narrow]
	var pair: Array = known.equals
	if pair[1] != null and (y == null or is_type(y, L.subst(pair[1].params[0].type, type_map(x.t)))):
		return pair[1]
	return pair[0]


# ---------------------------------------------------------------- hash

static func text_hash(s: String) -> int:
	var h := 0
	for i in s.length():
		var c := s.unicode_at(i)
		if c > 65535:
			c -= 65536
			h = (h * 31 + 55296 + (c >> 10)) & 4294967295
			c = 56320 + (c & 1023)
		h = (h * 31 + c) & 4294967295
	return V.wrap32(h)


func hash_of(v: Variant) -> int:
	if v == null:
		return 0
	if v is V.JStr:
		v = v.s
	if v is String:
		if v.length() > 60:
			spend(v.length() >> 6)
		return text_hash(v)
	match typeof(v):
		TYPE_INT:
			return v if v >= -2147483648 and v <= 2147483647 else long_hash(v)
		TYPE_BOOL:
			return (1231 if v else 1237) if java else int(v)
		TYPE_VECTOR2I:
			return v.x
		TYPE_FLOAT:
			var bytes := PackedByteArray([0, 0, 0, 0, 0, 0, 0, 0])
			bytes.encode_double(0, v)
			return long_hash(bytes.decode_s64(0))
		TYPE_VECTOR3:
			var bytes := PackedByteArray([0, 0, 0, 0])
			bytes.encode_float(0, v.x)
			return bytes.decode_s32(0)
	if v is V.Boxed:
		return long_hash(v.v) if v.t.key in ["Long", "long", "ulong"] else v.v
	if v is Big:
		return _big_hash(v)
	if v is V.EnumVal:
		return identity_of(v) if java else v.v
	var h: Variant = _nested_work("hashCode" if java else "GetHashCode", _thing_hash, [v])
	return h if h is int else 0


func _thing_hash(v: Variant) -> int:
	if v is V.Tup:
		return list_hash(v.a)
	return _object_hash(v) if v is V.Obj else library_hash(v)


static func long_hash(n: int) -> int:
	return V.wrap32((n ^ ((n >> 32) & 4294967295)) & 4294967295)


## VIRTUAL (typed_collections.gd)
func library_hash(v: Variant) -> int:
	return identity_of(v)


func list_hash(items: Array, start := 1) -> int:
	var h := start
	for x in items:
		if not spend():
			break
		h = V.wrap32(h * 31 + hash_of(x))
	return h


func _object_hash(o: V.Obj) -> int:
	var m := method_named(o, "hashCode" if java else "GetHashCode", 0) if o.t != null else null
	if m != null and m.code != null:
		var h: Variant = invoke(m.code, o, [])
		return h if h is int else 0
	return plain_hash(o)


func plain_hash(o: V.Obj) -> int:
	if o.t != null and o.t.info.kind in ["record", "struct", "record struct", "anonymous"]:
		return list_hash(o.f, 0)
	if o.ext.has("base") and java:
		return hash_of(o.ext.base)
	return identity_of(o)


func _big_hash(b: Big) -> int:
	var words := []
	var rest: Big = Decimal.big(b.m, 0, false, 1)
	var unit: Big = Decimal.of_int(4294967296, 1)
	spend(b.m.size() * b.m.size() >> 5)
	while not rest.m.is_empty() and words.size() < 400 and not _failed:
		words.push_front(Decimal.to_whole(Decimal.calculate("%", rest, unit)))
		rest = Decimal.calculate("/", rest, unit)
	var h := 0
	for w in words:
		h = V.wrap32(h * 31 + w)
	h = -h if b.neg else h
	return V.wrap32(31 * h + b.scale) if b.kind == 2 else V.wrap32(h)


# ---------------------------------------------------------------- pořadí

## Výchozí pořadí: compareTo a CompareTo.
func compare(x: Variant, y: Variant) -> int:
	if x is V.JStr:
		x = x.s
	if y is V.JStr:
		y = y.s
	if x is V.Boxed:
		x = x.v
	if y is V.Boxed:
		y = y.v
	if x == null or y == null:
		if java:
			null_error()
			return 0
		return int(x != null) - int(y != null)
	if x is String and y is String:
		return compare_code(x, y) if java else collate(x, y)
	if x is Vector2i and y is Vector2i:
		return x.x - y.x
	if x is bool:
		return int(x) - int(y)
	if x is Object and not x is Big:
		return _compare_objects(x, y)
	var c: int = Decimal.order(x, y)
	if c == 2:
		var a: bool = is_nan(x.x if x is Vector3 else x)
		var b: bool = is_nan(y.x if y is Vector3 else y)
		return (int(a) - int(b)) * (1 if java else -1)
	if c == 0 and java and x is float and x == 0.0:
		return int(1.0 / x > 0.0) - int(1.0 / y > 0.0)     # Double.compare rozlišuje 0.0 a -0.0
	return c


func _compare_objects(x: Variant, y: Variant) -> int:
	if x is V.EnumVal and x.t.info.lib or x is V.EnumVal and method_named(x, "CompareTo", 1) == null:
		return x.v - y.v if java else signi(x.v - y.v)
	if x is V.Tup:
		for i in x.a.size():
			var c := compare(x.a[i], y.a[i])
			if c != 0 or _failed:
				return c
		return 0
	if x is V.Obj:
		var m := method_named(x, "compareTo" if java else "CompareTo", 1)
		if m != null and m.code != null:
			var c: Variant = invoke(m.code, x, [y])
			return c if c is int else 0
	if x is V.Holder and x.t.info.name == "StringBuilder" and java:
		return compare(V.JStr.new(x.d), V.JStr.new(y.d))
	not_comparable(x)
	return 0


func not_comparable(x: Variant) -> void:
	var t := type_of_value(x)
	if java:
		var name := type_name(t)
		fail("ClassCastException", "class %s cannot be cast to class java.lang.Comparable (%s is in unnamed module of loader 'app'; java.lang.Comparable is in module java.base of loader 'bootstrap')" % [name, name],
			"Objekty typu %s nejde seřadit, nemají pořadí." % L.show(t), "Objects of type %s cannot be sorted, they have no order." % L.show(t), "Doplň implements Comparable, nebo předej Comparator.", "Implement Comparable or pass a Comparator.")
	else:
		fail("InvalidOperationException", "Failed to compare two elements in the array.",
			"Objekty typu %s nejde seřadit, nemají pořadí." % L.show(t), "Objects of type %s cannot be sorted, they have no order." % L.show(t), "Doplň IComparable, nebo řaď podle vlastnosti.", "Implement IComparable or sort by a property.")


func compare_code(a: String, b: String) -> int:
	if a.length() > 60:
		spend(mini(a.length(), b.length()) >> 6)
	return Order.compare_code(a, b)


func collate(a: String, b: String) -> int:
	if a.length() > 30:
		spend(mini(a.length(), b.length()) >> 5)
	return Order.collate(a, b)
