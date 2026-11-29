extends GutTest
## Testy GDExtension mostu CppLiteRuntime.

var _calls: Array = []


func _host(fn: String, args: Array) -> Variant:
	_calls.append([fn, args])
	match fn:
		"Mage.hp":
			return 25
		"Mage.pos":
			return Vector2(1, 1)
		"World.nearestEnemy":
			return 7
		"Enemy.pos":
			return Vector2(4, 5)
		"Enemy.weakness":
			return 2
		"Mage.heal":
			if args[1] > 100:
				return {"_error": "too much"}
	return null


func before_each() -> void:
	_calls.clear()


func _rt() -> CppLiteRuntime:
	var rt := CppLiteRuntime.new()
	rt.set_host(_host)
	return rt


func test_print_one_plus_two() -> void:
	var rt := _rt()
	var c: Dictionary = rt.compile("void main() { print(1+2); }")
	assert_true(c.ok)
	var r: Dictionary = rt.run("main")
	assert_true(r.ok)
	assert_eq(r.output, "3\n")
	assert_eq(_calls[0][0], "print")
	assert_eq(_calls[0][1][0], "3")


func test_compile_error_has_line_and_message() -> void:
	var rt := _rt()
	var c: Dictionary = rt.compile("void main() {\n  int a = 5\n}")
	assert_false(c.ok)
	assert_eq(c.diagnostics.size(), 1)
	assert_eq(c.diagnostics[0].line, 2)
	assert_eq(c.diagnostics[0].code, "missing_semicolon")
	assert_string_contains(c.diagnostics[0].message, "středník")


func test_english_messages() -> void:
	var c: Dictionary = _rt().compile("void main() { x = 1; }", {}, "en")
	assert_string_contains(c.diagnostics[0].message, "undeclared")


func test_feature_flags_by_phase() -> void:
	var c: Dictionary = _rt().compile("void cast() { for (int i = 0; i < 3; i++) {} }", {"phase": 2})
	assert_false(c.ok)
	assert_eq(c.diagnostics[0].code, "feature_locked.loops")


func test_spell_calls_host_with_game_types() -> void:
	var rt := _rt()
	var src := """
void cast(Mage& me, World& world) {
	Enemy* e = world.nearestEnemy();
	if (e == nullptr) return;
	me.shoot(e->weakness(), e->pos() - me.pos(), 8);
	wait(0.25);
}
"""
	assert_true(rt.compile(src, {"phase": 3}).ok)
	var r: Dictionary = rt.run("cast", [1, 1])
	assert_true(r.ok, str(r.errors))
	var shoot: Array = []
	for c in _calls:
		if c[0] == "Mage.shoot":
			shoot = c[1]
	assert_eq(shoot.size(), 4)
	assert_eq(shoot[0], 1)
	assert_eq(shoot[1], 2)
	assert_eq(shoot[2], Vector2(3, 4))
	assert_eq(shoot[3], 8)
	assert_true(r.steps > 0)


func test_struct_round_trip() -> void:
	var rt := _rt()
	assert_true(rt.compile("Damage onHit(Damage incoming, Mage& me) { incoming.amount /= 2; return incoming; }").ok)
	var dmg := CppLiteRuntime.make_struct("Damage")
	dmg.amount = 40
	dmg.element = 1
	var r: Dictionary = rt.run("onHit", [dmg, 1])
	assert_true(r.ok, str(r.errors))
	assert_eq(r.return_value._type, "Damage")
	assert_eq(r.return_value.amount, 20)
	assert_eq(r.return_value.element, 1)


func test_ref_args_come_back() -> void:
	var rt := _rt()
	assert_true(rt.compile("void onCast(Spell& s, Mage& me) { s.damage += 5; }").ok)
	var spell := CppLiteRuntime.make_struct("Spell")
	spell.damage = 10
	var r: Dictionary = rt.run("onCast", [spell, 1])
	assert_eq(r.ref_args[0].damage, 15)


func test_infinite_loop_reports_step_limit() -> void:
	var rt := _rt()
	assert_true(rt.compile("void cast() { while (true) {} }").ok)
	var r: Dictionary = rt.run("cast", [], {"max_steps": 1000})
	assert_false(r.ok)
	assert_eq(r.error_kind, "step_limit")


func test_host_error_dictionary() -> void:
	var rt := _rt()
	assert_true(rt.compile("void cast(Mage& me) { me.heal(500); }").ok)
	var r: Dictionary = rt.run("cast", [1])
	assert_eq(r.error_kind, "host_failure")


func test_segfault_on_null_enemy() -> void:
	var rt := CppLiteRuntime.new()
	rt.set_host(func(fn, _args): return 0 if fn == "World.nearestEnemy" else null)
	assert_true(rt.compile("void cast(World& w) { w.nearestEnemy()->pos(); }").ok)
	assert_eq(rt.run("cast", [1]).error_kind, "segfault")


func test_count_statements_and_token_diff() -> void:
	var rt := _rt()
	rt.compile("void cast(Mage& me) { me.heal(1); me.heal(2); }")
	assert_eq(rt.count_statements("cast"), 2)
	assert_eq(CppLiteRuntime.token_diff("s.hit = true;", "s.hit = false;"), 1)


func test_flags_for_phase() -> void:
	var f := CppLiteRuntime.flags_for_phase(3)
	assert_true(f.loops)
	assert_false(f.functions)


func test_user_struct_result_keeps_named_fields() -> void:
	var rt := CppLiteRuntime.new()
	assert_true(rt.compile("struct Bod { int x; int y = 4; }; Bod test() { return Bod{3}; }", {"phase": 7}).ok)
	var result := rt.run("test")
	assert_true(result.ok)
	assert_eq(result.return_value, {"_type": "Bod", "x": 3, "y": 4})


func test_user_class_method_mutates_instance() -> void:
	var rt := CppLiteRuntime.new()
	var code := "class C { int n = 1; public: void add() { ++this->n; } int get() const { return n; } }; int test() { C c{}; c.add(); return c.get(); }"
	assert_true(rt.compile(code, {"phase": 7}).ok)
	assert_eq(rt.run("test").return_value, 2)


func test_nested_member_types_and_default_initializers() -> void:
	var rt := CppLiteRuntime.new()
	var code := "struct Bod { int x = 1; int y = x + 1; }; struct Tvar { Bod stred; std::vector<int> body{3, 4}; }; Tvar test() { return Tvar{}; }"
	assert_true(rt.compile(code, {"phase": 7}).ok)
	var result := rt.run("test")
	assert_true(result.ok)
	assert_eq(result.return_value, {"_type": "Tvar", "stred": {"_type": "Bod", "x": 1, "y": 2}, "body": [3, 4]})
