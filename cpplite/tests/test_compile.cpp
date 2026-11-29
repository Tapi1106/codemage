// Sémantická analýza: chyby, varování, feature flagy, počítání příkazů.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("compile: errors") {

TEST_CASE("undeclared identifier has line and column") {
    auto e = compileErrors("void cast() {\n  int a = 1;\n  a = b + 1;\n}");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "undeclared");
    CHECK(e[0].line == 3);
    CHECK(e[0].col == 7);
}

TEST_CASE("undeclared identifier suggests a similar name") {
    auto e = compileErrors("void cast() { int counter = 0; countr++; }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("counter") != std::string::npos);
}

TEST_CASE("type mismatch in initialization") {
    auto e = compileErrors("void cast() { int a = Vec2(1, 2); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "type_mismatch");
}

TEST_CASE("assigning to const variable") {
    auto e = compileErrors("void cast() {\n  const int a = 1;\n  a = 2;\n}");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "assign_const");
    CHECK(e[0].line == 3);
}

TEST_CASE("const without initializer") {
    CHECK(hasCode(compileErrors("void cast() { const int a; }"), "const_uninit"));
}

TEST_CASE("assigning to an rvalue") {
    CHECK(hasCode(compileErrors("void cast() { int a = 1; a + 1 = 5; }"), "not_lvalue"));
}

TEST_CASE("calling unknown method on Mage lists hint") {
    auto e = compileErrors("void cast(Mage& me) { me.fly(); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "unknown_member");
    CHECK(e[0].hint.find("shoot") != std::string::npos);
}

TEST_CASE("accessing method as field gives a hint") {
    auto e = compileErrors("void cast(Mage& me) { int h = me.hp; }");
    REQUIRE(!e.empty());
    CHECK(e[0].hint.find("me.hp()") != std::string::npos);
}

TEST_CASE("wrong number of arguments") {
    auto e = compileErrors("void cast(Mage& me) { me.heal(1, 2); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "arg_count");
}

TEST_CASE("wrong argument type") {
    auto e = compileErrors("void cast(Mage& me) { me.shoot(5, Vec2(1, 0), 10); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "arg_type");
}

TEST_CASE("dot on pointer suggests arrow") {
    auto e = compileErrors("void cast(World& world) { Enemy* e = world.nearestEnemy(); e.pos(); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("->") != std::string::npos);
}

TEST_CASE("arrow on non-pointer suggests dot") {
    auto e = compileErrors("void cast(Mage& me) { me->heal(1); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "arrow_on_value");
}

TEST_CASE("returning a value from void function") {
    CHECK(hasCode(compileErrors("void cast() { return 5; }"), "return_value_in_void"));
}

TEST_CASE("missing return value") {
    CHECK(hasCode(compileErrors("int cast() { return; }"), "return_missing_value"));
}

TEST_CASE("break outside of loop") {
    CHECK(hasCode(compileErrors("void cast() { break; }"), "break_outside"));
}

TEST_CASE("continue outside of loop") {
    CHECK(hasCode(compileErrors("void cast() { switch (1) { case 1: continue; } }"), "continue_outside"));
}

TEST_CASE("redeclaration in the same scope") {
    CHECK(hasCode(compileErrors("void cast() { int a = 1; double a = 2; }"), "redeclared"));
}

TEST_CASE("unknown type") {
    auto e = compileErrors("void cast() { Dragon d; }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "unknown_type");
}

TEST_CASE("unknown type suggests similar") {
    auto e = compileErrors("void cast() { Vec3 v; }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("Vec2") != std::string::npos);
}

TEST_CASE("duplicate function definition") {
    CHECK(hasCode(compileErrors("int f(int a) { return a; } int f(int b) { return b; }"), "duplicate_function"));
}

TEST_CASE("ambiguous overload") {
    CHECK(hasCode(compileErrors("void f(int a, double b) {} void f(double a, int b) {} void cast() { f(1, 1); }"),
                  "ambiguous_call"));
}

TEST_CASE("modulo requires integers") {
    CHECK(hasCode(compileErrors("void cast() { double a = 5.5 % 2; }"), "bad_operands"));
}

TEST_CASE("duplicate case label") {
    CHECK(hasCode(compileErrors("void cast(int x) { switch (x) { case 1: break; case 1: break; } }"), "duplicate_case"));
}

TEST_CASE("case label must be constant") {
    CHECK(hasCode(compileErrors("void cast(int x, int y) { switch (x) { case y: break; } }"), "case_not_constant"));
}

TEST_CASE("unknown enum value") {
    auto e = compileErrors("void cast(Mage& me) { me.shoot(Element::Fir, Vec2(1, 0), 1); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("Fire") != std::string::npos);
}

TEST_CASE("unscoped enum value hints the scope") {
    auto e = compileErrors("void cast(Mage& me) { me.shoot(Fire, Vec2(1, 0), 1); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("Element::Fire") != std::string::npos);
}

TEST_CASE("abs without std hints the namespace") {
    auto e = compileErrors("int cast() { return abs(-1); }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].hint.find("std::abs") != std::string::npos);
}

TEST_CASE("cout without std:: hints std::cout and print") {
    auto e = compileErrors("void cast() { cout << 1; }");
    REQUIRE(!e.empty());
    CHECK(e[0].hint.find("print") != std::string::npos);
}

TEST_CASE("non-const reference needs an lvalue") {
    CHECK(hasCode(compileErrors("void inc(int& x) { x++; } void cast() { inc(5); }"), "ref_needs_lvalue"));
}

TEST_CASE("const reference parameter cannot be modified") {
    CHECK(hasCode(compileErrors("void f(const int& x) { x = 1; }"), "assign_const"));
}

TEST_CASE("condition must be a scalar") {
    CHECK(hasCode(compileErrors("void cast() { if (Vec2(1, 2)) {} }"), "bad_condition"));
}

TEST_CASE("calling a non-function") {
    CHECK(hasCode(compileErrors("void cast() { int a = 1; a(); }"), "not_callable"));
}

TEST_CASE("errors are sorted by position and keep going") {
    auto e = compileErrors("void cast() {\n  x = 1;\n  y = 2;\n}");
    REQUIRE(e.size() == 2);
    CHECK(e[0].line == 2);
    CHECK(e[1].line == 3);
}

TEST_CASE("english messages") {
    auto e = compileErrors("void cast() { x = 1; }", FeatureFlags::all(), Language::English);
    REQUIRE(e.size() == 1);
    CHECK(e[0].message.find("undeclared") != std::string::npos);
}

TEST_CASE("czech messages") {
    auto e = compileErrors("void cast() { x = 1; }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].message.find("nedeklarovan") != std::string::npos);
}

TEST_CASE("syntax error from parser keeps line numbers") {
    auto e = compileErrors("void cast() {\n  int a = 5\n}");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "missing_semicolon");
    CHECK(e[0].line == 2);
}

} // TEST_SUITE

TEST_SUITE("compile: warnings") {

TEST_CASE("narrowing double to int warns but compiles") {
    auto w = compileWarnings("void cast() { int a = 2.5; }");
    REQUIRE(w.size() == 1);
    CHECK(w[0].code == "narrowing");
}

TEST_CASE("uninitialized variable warns") {
    auto w = compileWarnings("void cast() { int a; a = 1; }");
    REQUIRE(w.size() == 1);
    CHECK(w[0].code == "uninitialized");
}

TEST_CASE("missing return at end of non-void function warns") {
    auto w = compileWarnings("int f(int x) { if (x) return 1; }");
    REQUIRE(w.size() == 1);
    CHECK(w[0].code == "missing_return");
}

TEST_CASE("integer division assigned to double warns") {
    auto w = compileWarnings("void cast() { double half = 1 / 2; }");
    REQUIRE(w.size() == 1);
    CHECK(w[0].code == "integer_division");
}

} // TEST_SUITE

TEST_SUITE("compile: feature flags") {

TEST_CASE("phase 1 allows the spell function and the game api") {
    std::vector<Diagnostic> d;
    auto p = Program::compile(
        "void cast(Mage& me, World& world) { int power = 3 * 2; me.shoot(Element::Fire, Vec2(1, 0), power); }",
        FeatureFlags::forPhase(1), d);
    CHECK(p.ok());
}

TEST_CASE("phase 1 rejects if with a helpful message") {
    auto e = compileErrors("void cast(Mage& me) { if (me.hp() < 10) me.heal(5); }", FeatureFlags::forPhase(1));
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "feature_locked.conditions");
    CHECK(e[0].message.find("Podmínky") != std::string::npos);
}

TEST_CASE("phase 1 rejects ternary") {
    CHECK(hasCode(compileErrors("int cast() { return 1 ? 2 : 3; }", FeatureFlags::forPhase(1)),
                  "feature_locked.conditions"));
}

TEST_CASE("phase 2 rejects loops and points to the Master of Loops") {
    auto e = compileErrors("void cast() { for (int i = 0; i < 3; i++) {} }", FeatureFlags::forPhase(2));
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "feature_locked.loops");
    CHECK(e[0].message.find("Cykly ještě neovládáš") != std::string::npos);
    CHECK(e[0].hint.find("Mistra Cyklů") != std::string::npos);
}

TEST_CASE("phase 3 rejects a second function") {
    auto e = compileErrors("int helper() { return 1; } void cast() { }", FeatureFlags::forPhase(3));
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "feature_locked.functions");
}

TEST_CASE("phase 3 rejects recursion") {
    CHECK(hasCode(compileErrors("int cast(int n) { return cast(n - 1); }", FeatureFlags::forPhase(3)),
                  "feature_locked.functions"));
}

TEST_CASE("phase 4 allows functions, overloading and recursion") {
    std::vector<Diagnostic> d;
    auto p = Program::compile("int f(int n) { return n <= 0 ? 0 : f(n - 1); } double f(double x) { return x; }",
                              FeatureFlags::forPhase(4), d);
    CHECK(p.ok());
}

TEST_CASE("phase 4 rejects own references and pointers") {
    CHECK(hasCode(compileErrors("void inc(int& x) { x++; }", FeatureFlags::forPhase(4)), "feature_locked.references"));
    CHECK(hasCode(compileErrors("void cast() { int a = 1; int* p = &a; }", FeatureFlags::forPhase(4)),
                  "feature_locked.pointers"));
}

TEST_CASE("phase 4 rejects std::string variables") {
    CHECK(hasCode(compileErrors("void cast() { std::string s = \"a\"; }", FeatureFlags::forPhase(4)),
                  "feature_locked.strings"));
}

TEST_CASE("string literals in print are always allowed") {
    std::vector<Diagnostic> d;
    CHECK(Program::compile("void cast() { print(\"ahoj\"); }", FeatureFlags::forPhase(1), d).ok());
}

TEST_CASE("each locked feature is reported once") {
    auto e = compileErrors("void cast() { if (1) {} if (2) {} if (3) {} }", FeatureFlags::forPhase(1));
    CHECK(e.size() == 1);
}

TEST_CASE("forPhase is cumulative") {
    auto f = FeatureFlags::forPhase(6);
    CHECK(f.conditions);
    CHECK(f.loops);
    CHECK(f.functions);
    CHECK(f.arrays);
    CHECK(f.pointers);
    CHECK_FALSE(f.classes);
    CHECK_FALSE(f.templates);
}

} // TEST_SUITE

TEST_SUITE("compile: statement counting") {

TEST_CASE("braces, comments and the signature do not count") {
    auto p = compileOk(R"(
        Damage onHit(Damage incoming, Mage& me) {
            // komentář
            if (incoming.element == Element::Fire)
                incoming.amount /= 2;              // odolnost proti ohni
            if (me.hp() < 30)
            {
                me.shield(10, 1.0);
            }
            return incoming;
        })");
    // if, přiřazení, if, volání, return
    CHECK(countStatements(p, "onHit") == 5);
}

TEST_CASE("many statements on one line still count") {
    auto p = compileOk("void cast(Mage& me) { me.heal(1); me.heal(1); me.heal(1); me.heal(1); }");
    CHECK(countStatements(p, "cast") == 4);
}

TEST_CASE("each declarator counts") {
    auto p = compileOk("void cast() { int a = 1, b = 2, c = 3; }");
    CHECK(countStatements(p, "cast") == 3);
}

TEST_CASE("loops count once plus their body") {
    auto p = compileOk("void cast(Mage& me) { for (int i = 0; i < 3; i++) { me.heal(1); wait(0.1); } }");
    CHECK(countStatements(p, "cast") == 3);
}

TEST_CASE("empty statements do not count") {
    auto p = compileOk("void cast() { ;;; }");
    CHECK(countStatements(p, "cast") == 0);
}

TEST_CASE("whole program count sums all functions and globals") {
    auto p = compileOk("int g = 1; int helper() { return 1; } void cast() { helper(); }");
    CHECK(countStatements(p) == 3);
    CHECK(countStatements(p, "helper") == 1);
    CHECK(countStatements(p, "missing") == 0);
}

TEST_CASE("switch counts switch, statements and break but not labels") {
    auto p = compileOk("void cast(int x) { switch (x) { case 1: x = 2; break; default: x = 3; } }");
    CHECK(countStatements(p, "cast") == 4);
}

} // TEST_SUITE
