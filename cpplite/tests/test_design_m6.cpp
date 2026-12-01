// DESIGN_QUESTS_SPELLS.md (M6): přetečení jako UB, unsigned, statistiky běhu (typ kouzla),
// svitky API, TestRunner, Stats/level(), Vec2::rotate, elementy.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("overflow is undefined behaviour") {

TEST_CASE("signed addition overflow is a runtime error") {
    auto r = runAny("int test() {\n  int x = 2147483647;\n  return x + 1;\n}");
    CHECK(r.error == RuntimeErrorKind::Overflow);
    REQUIRE(r.errors.size() == 1);
    CHECK(r.errors[0].line == 3);
    CHECK(r.errors[0].message.find("Přetečení") != std::string::npos);
}

TEST_CASE("signed multiplication, subtraction, negation and increment overflow") {
    CHECK(runAny("int test() { int x = 100000; return x * x; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("int test() { int x = -2147483647; return x - 2; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("int test() { int x = -2147483647 - 1; return -x; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("int test() { int x = 2147483647; x++; return x; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("int test() { int x = 2147483647; x += 1; return x; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("int test() { int x = -2147483647 - 1; return x / -1; }").error == RuntimeErrorKind::Overflow);
}

TEST_CASE("values at the edge do not overflow") {
    CHECK(evalInt("2147483646 + 1") == 2147483647);
    CHECK(evalInt("-2147483647 - 1") == -2147483647 - 1);
}

TEST_CASE("unsigned wraps around by definition") {
    CHECK(runOk("unsigned int test() { unsigned int u = 4294967295u; u = u + 1; return u; }").returnValue.asInt() == 0);
    CHECK(runOk("unsigned int test() { unsigned int u = 0; u = u - 1; return u; }").returnValue.toString() == "4294967295");
    CHECK(runOk("unsigned test() { unsigned u = 3000000000u; return u * 2u; }").returnValue.toString() == "1705032704");
}

TEST_CASE("unsigned compares as unsigned") {
    CHECK(evalBool("4000000000u > 5u"));
}

} // TEST_SUITE

TEST_SUITE("run statistics for spell classification") {

TEST_CASE("no loops: zero loop iterations") {
    auto r = runOk("void cast(Mage& me) { me.heal(1); me.heal(1); }", "cast", {mage()});
    CHECK(r.stats.actions == 2);
    CHECK(r.stats.maxProductiveIterations == 0);
    CHECK_FALSE(r.stats.nestedProductiveLoops);
    CHECK(r.stats.maxRecursionDepth == 1);
}

TEST_CASE("loop with actions counts productive iterations") {
    auto r = runOk("void cast(Mage& me) { for (int i = 0; i < 5; i++) me.heal(1); }", "cast", {mage()});
    CHECK(r.stats.maxProductiveIterations == 5);
    CHECK(r.stats.actions == 5);
}

TEST_CASE("empty loop is not productive") {
    auto r = runOk("void cast(Mage& me) { for (int i = 0; i < 100; i++) {} me.heal(1); }", "cast", {mage()});
    CHECK(r.stats.maxProductiveIterations == 0);
}

TEST_CASE("loop with action only in one iteration is not a ritual") {
    auto r = runOk("void cast(Mage& me) { for (int i = 0; i < 10; i++) { if (i == 3) me.heal(1); } }", "cast", {mage()});
    CHECK(r.stats.maxProductiveIterations == 1);
}

TEST_CASE("nested productive loops") {
    auto r = runOk("void cast(Mage& me) { for (int i = 0; i < 2; i++) for (int j = 0; j < 3; j++) me.heal(1); }", "cast", {mage()});
    CHECK(r.stats.nestedProductiveLoops);
    auto flat = runOk("void cast(Mage& me) { for (int i = 0; i < 2; i++) { for (int j = 0; j < 1; j++) me.heal(1); } }", "cast", {mage()});
    CHECK_FALSE(flat.stats.nestedProductiveLoops);
}

TEST_CASE("recursion depth and productive recursion") {
    const char* src = R"(
        void boom(Mage& me, int n) { if (n == 0) return; me.heal(1); boom(me, n - 1); }
        void cast(Mage& me) { boom(me, 4); })";
    auto r = runOk(src, "cast", {mage()});
    CHECK(r.stats.maxRecursionDepth == 5);
    CHECK(r.stats.recursiveActions >= 2);
    const char* empty = R"(
        int down(int n) { if (n == 0) return 0; return down(n - 1); }
        void cast(Mage& me) { down(10); me.heal(1); })";
    auto e = runOk(empty, "cast", {mage()});
    CHECK(e.stats.maxRecursionDepth == 11);
    CHECK(e.stats.recursiveActions == 0);
}

TEST_CASE("wait and print are not actions") {
    auto r = runOk("void cast(Mage& me) { wait(0.1); print(1); me.heal(1); }", "cast", {mage()});
    CHECK(r.stats.actions == 1);
}

} // TEST_SUITE

TEST_SUITE("scrolls (allowed API)") {

TEST_CASE("locked API call is a compile error") {
    FeatureFlags f = FeatureFlags::forPhase(1);
    f.allowedApi = {"Mage.shoot", "Mage.pos", "World.nearestEnemy", "Enemy.pos", "print"};
    auto e = compileErrors("void cast(Mage& me, World& w) { me.heal(5); }", f);
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "scroll_locked");
    CHECK(e[0].message.find("svitek") != std::string::npos);
}

TEST_CASE("allowed API call compiles") {
    FeatureFlags f = FeatureFlags::forPhase(1);
    f.allowedApi = {"Mage.shoot", "Mage.pos", "World.nearestEnemy", "Enemy.pos", "print"};
    std::vector<Diagnostic> d;
    CHECK(Program::compile("void cast(Mage& me, World& w) { me.shoot(Element::Fire, w.nearestEnemy()->pos() - me.pos(), 5); }", f, d).ok());
}

TEST_CASE("empty allow-list means everything is allowed") {
    std::vector<Diagnostic> d;
    CHECK(Program::compile("void cast(Mage& me) { me.heal(1); wait(1.0); }", FeatureFlags::forPhase(1), d).ok());
}

TEST_CASE("math helpers and native vector methods are always allowed") {
    FeatureFlags f = FeatureFlags::forPhase(1);
    f.allowedApi = {"print"};
    std::vector<Diagnostic> d;
    CHECK(Program::compile("double test() { return std::abs(-1.0) + Vec2(1, 0).length(); }", f, d).ok());
}

} // TEST_SUITE

TEST_SUITE("test runner") {

TEST_CASE("all tests pass with visible and hidden results") {
    auto p = compileOk("int vetsi(int a, int b) { return a > b ? a : b; }");
    std::vector<TestCase> tests = {
        {{Value::fromInt(3), Value::fromInt(7)}, Value::fromInt(7), "", true, ""},
        {{Value::fromInt(-5), Value::fromInt(-9)}, Value::fromInt(-5), "", false, "záporná čísla"},
    };
    MockHost host;
    auto r = runTests(p, "vetsi", tests, {}, host);
    CHECK(r.passed);
    REQUIRE(r.results.size() == 2);
    CHECK(r.results[0].passed);
    CHECK_FALSE(r.results[1].visible);
}

TEST_CASE("failing test reports actual value") {
    auto p = compileOk("int vetsi(int a, int b) { return a; }");
    std::vector<TestCase> tests = {{{Value::fromInt(3), Value::fromInt(7)}, Value::fromInt(7), "", true, ""}};
    MockHost host;
    auto r = runTests(p, "vetsi", tests, {}, host);
    CHECK_FALSE(r.passed);
    CHECK(r.results[0].actual.asInt() == 3);
}

TEST_CASE("double expectation uses tolerance") {
    auto p = compileOk("double polovina(int x) { return x / 2.0; }");
    MockHost host;
    auto r = runTests(p, "polovina", {{{Value::fromInt(5)}, Value::fromDouble(2.5), "", true, ""}}, {}, host);
    CHECK(r.passed);
}

TEST_CASE("expected output from print") {
    auto p = compileOk("void ukaz() { int a = 7; a = a % 3; print(a); }");
    MockHost host;
    auto r = runTests(p, "ukaz", {{{}, Value(), "1\n", true, ""}}, {}, host);
    CHECK(r.passed);
}

TEST_CASE("constraints: max statements, must use and forbidden") {
    auto p = compileOk("int s(int n) { int t = 0; for (int i = 1; i <= n; i++) t += i; return t; }");
    MockHost host;
    TestConstraints c;
    c.maxStatements = 2;
    auto r = runTests(p, "s", {{{Value::fromInt(3)}, Value::fromInt(6), "", true, ""}}, c, host);
    CHECK_FALSE(r.passed);
    CHECK(r.constraintViolations.size() == 1);
    TestConstraints c2;
    c2.forbidden = {"for"};
    CHECK_FALSE(runTests(p, "s", {{{Value::fromInt(3)}, Value::fromInt(6), "", true, ""}}, c2, host).passed);
    TestConstraints c3;
    c3.mustUse = {"for"};
    CHECK(runTests(p, "s", {{{Value::fromInt(3)}, Value::fromInt(6), "", true, ""}}, c3, host).passed);
    TestConstraints c4;
    c4.mustUse = {"while"};
    CHECK_FALSE(runTests(p, "s", {{{Value::fromInt(3)}, Value::fromInt(6), "", true, ""}}, c4, host).passed);
}

TEST_CASE("step limit per test (optimize quests)") {
    auto p = compileOk("int s(int n) { int t = 0; for (int i = 1; i <= n; i++) t += i; return t; }");
    MockHost host;
    TestConstraints c;
    c.maxSteps = 50;
    auto r = runTests(p, "s", {{{Value::fromInt(1000)}, Value::fromInt(500500), "", true, ""}}, c, host);
    CHECK_FALSE(r.passed);
    CHECK(r.results[0].error == RuntimeErrorKind::StepLimit);
}

TEST_CASE("used constructs") {
    auto p = compileOk("int f(int x) { if (x > 0) { while (x > 10) x--; } switch (x) { case 1: break; } return x > 1 ? 1 : 0; }");
    auto u = usedConstructs(p);
    CHECK(u.count("if"));
    CHECK(u.count("while"));
    CHECK(u.count("switch"));
    CHECK(u.count("ternary"));
    CHECK_FALSE(u.count("for"));
}

} // TEST_SUITE

TEST_SUITE("build and api additions") {

TEST_CASE("Stats struct and level()") {
    struct LevelHost : MockHost {
        Value call(const std::string& fn, const std::vector<Value>& args) override {
            if (fn == "level") return Value::fromInt(5);
            return MockHost::call(fn, args);
        }
    } host;
    auto r = runOk("Stats build() { Stats s; s.hp = 6; s.magic = level() >= 5 ? 3 : 1; return s; }", "build", {}, &host);
    CHECK(r.returnValue.field("hp").asInt() == 6);
    CHECK(r.returnValue.field("magic").asInt() == 3);
    CHECK(r.returnValue.field("speed").asInt() == 0);
}

TEST_CASE("Vec2::rotate in degrees") {
    CHECK(evalDouble("Vec2(1, 0).rotate(90).y") == doctest::Approx(1.0));
    CHECK(evalDouble("Vec2(1, 0).rotate(180).x") == doctest::Approx(-1.0));
}

TEST_CASE("elements: Arcane, Fire, Ice, Lightning, Earth") {
    CHECK(runOk("void test() { print(Element::Ice); }").output == "Element::Ice\n");
    CHECK(compileErrors("void test() { Element e = Element::Water; }").size() == 1);
}

TEST_CASE("elements D-122: Poison, Wind, Light, Shadow") {
    CHECK(runOk("void test() { print(Element::Poison); print(Element::Shadow); }").output == "Element::Poison\nElement::Shadow\n");
    CHECK(runOk("void test() { Element e = Element::Wind; if (e == Element::Wind) print(\"vitr\"); }").output == "vitr\n");
}

} // TEST_SUITE
