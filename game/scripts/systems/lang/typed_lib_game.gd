extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: AtomicInteger, Vec2 a data hry (Damage, Spell, Stats).

const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Num = preload("res://scripts/systems/lang/js_number.gd")


# ---------------------------------------------------------------- AtomicInteger

static func atomic_new(rt, _o, a: Array) -> Variant:
	var out: Holder = rt.new_holder("")
	out.n = a[0] if a.size() > 0 else 0
	return out


static func atomic_get(_rt, o, _a: Array) -> Variant:
	return o.n


static func atomic_set(_rt, o, a: Array) -> Variant:
	o.n = a[0]
	return null


static func _atomic_add(o: Holder, by: int) -> int:
	o.n += by
	if o.t.info.name == "AtomicInteger":
		o.n = wrap32(o.n)
	return o.n


static func atomic_incrementAndGet(_rt, o, _a: Array) -> Variant:
	return _atomic_add(o, 1)


static func atomic_getAndIncrement(_rt, o, _a: Array) -> Variant:
	var old: int = o.n
	_atomic_add(o, 1)
	return old


static func atomic_decrementAndGet(_rt, o, _a: Array) -> Variant:
	return _atomic_add(o, -1)


static func atomic_getAndDecrement(_rt, o, _a: Array) -> Variant:
	var old: int = o.n
	_atomic_add(o, -1)
	return old


static func atomic_addAndGet(_rt, o, a: Array) -> Variant:
	return _atomic_add(o, a[0])


static func atomic_getAndAdd(_rt, o, a: Array) -> Variant:
	var old: int = o.n
	_atomic_add(o, a[0])
	return old


static func atomic_updateAndGet(rt, o, a: Array) -> Variant:
	var v: Variant = rt.call_fn(a[0], [o.n])
	if v is int:
		o.n = v
	return o.n


static func atomic_compareAndSet(_rt, o, a: Array) -> Variant:
	if o.n != a[0]:
		return false
	o.n = a[1]
	return true


# ---------------------------------------------------------------- hra

static func vec_new(_rt, _o, a: Array) -> Variant:
	return Vector2(a[0], a[1]) if a.size() == 2 else Vector2.ZERO


## Vector2 má přesnost 32 bitů, proto se vrací nejkratší číslo, které mu odpovídá.
static func _wide(x: float) -> float:
	if x == floorf(x) or not is_finite(x):
		return x
	return Num.parse(Format.sharp_text(Vector3(x, 0, 0)))


static func vec_x(_rt, o, _a: Array) -> Variant:
	return _wide(o.x)


static func vec_y(_rt, o, _a: Array) -> Variant:
	return _wide(o.y)


static func vec_set_x(_rt, o, a: Array) -> Variant:
	return Vector2(a[0], o.y)


static func vec_set_y(_rt, o, a: Array) -> Variant:
	return Vector2(o.x, a[0])


static func vec_add(_rt, o, a: Array) -> Variant:
	return o + a[0]


static func vec_sub(_rt, o, a: Array) -> Variant:
	return o - a[0]


static func vec_scale(_rt, o, a: Array) -> Variant:
	return o * a[0]


static func vec_length(_rt, o, _a: Array) -> Variant:
	return sqrt(_wide(o.x) * _wide(o.x) + _wide(o.y) * _wide(o.y))


static func vec_normalized(_rt, o, _a: Array) -> Variant:
	return o.normalized()


static func vec_dot(_rt, o, a: Array) -> Variant:
	return _wide(o.x) * _wide(a[0].x) + _wide(o.y) * _wide(a[0].y)


static func data_new(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	var out: Holder = rt.new_holder("", [])
	rt.L.members(type.info)
	var fields := type.info.fields.values()
	for i in fields.size():
		out.d.append(a[i] if i < a.size() else rt.default_of(fields[i].type))
	return out


static func data_0(_rt, o, _a: Array) -> Variant:
	return o.d[0]


static func data_1(_rt, o, _a: Array) -> Variant:
	return o.d[1]


static func data_2(_rt, o, _a: Array) -> Variant:
	return o.d[2]


static func data_3(_rt, o, _a: Array) -> Variant:
	return o.d[3]


static func data_4(_rt, o, _a: Array) -> Variant:
	return o.d[4]


static func data_5(_rt, o, _a: Array) -> Variant:
	return o.d[5]


static func set_data_0(_rt, o, a: Array) -> Variant:
	o.d[0] = a[0]
	return null


static func set_data_1(_rt, o, a: Array) -> Variant:
	o.d[1] = a[0]
	return null


static func set_data_2(_rt, o, a: Array) -> Variant:
	o.d[2] = a[0]
	return null


static func set_data_3(_rt, o, a: Array) -> Variant:
	o.d[3] = a[0]
	return null


static func set_data_4(_rt, o, a: Array) -> Variant:
	o.d[4] = a[0]
	return null


static func set_data_5(_rt, o, a: Array) -> Variant:
	o.d[5] = a[0]
	return null
