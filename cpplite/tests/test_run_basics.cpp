// Fáze 1: proměnné, typy, výrazy.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("run: phase 1 expressions") {

TEST_CASE("arithmetic precedence") { CHECK(evalInt("1 + 2 * 3 - 4") == 3); }
TEST_CASE("parentheses") { CHECK(evalInt("(1 + 2) * (3 + 4)") == 21); }
TEST_CASE("integer division truncates") { CHECK(evalInt("7 / 2") == 3); }
TEST_CASE("negative integer division truncates toward zero") { CHECK(evalInt("-7 / 2") == -3); }
TEST_CASE("modulo keeps sign of dividend") { CHECK(evalInt("-7 % 3") == -1); }
TEST_CASE("double division") { CHECK(evalDouble("7.0 / 2") == doctest::Approx(3.5)); }
TEST_CASE("mixed int and double promotes to double") { CHECK(evalDouble("1 + 0.5") == doctest::Approx(1.5)); }
TEST_CASE("int overflow is undefined behaviour (runtime error)") { CHECK(runAny("int test() { return 2147483647 + 1; }").error == RuntimeErrorKind::Overflow); }
TEST_CASE("unary minus and plus") { CHECK(evalInt("-(3) + +2") == -1); }

TEST_CASE("comparisons") {
    CHECK(evalBool("3 < 4"));
    CHECK(evalBool("4 <= 4"));
    CHECK_FALSE(evalBool("5 == 6"));
    CHECK(evalBool("5 != 6"));
    CHECK(evalBool("2.5 > 2"));
}

TEST_CASE("logical operators") {
    CHECK(evalBool("true && !false"));
    CHECK(evalBool("false || 3 > 2"));
    CHECK_FALSE(evalBool("!(1 < 2)"));
}

TEST_CASE("logical operators short-circuit") {
    // pravá strana by dělila nulou – nesmí se vyhodnotit
    auto r = runOk("bool test() { int z = 0; return false && (10 / z == 1); }");
    CHECK(r.returnValue.asBool() == false);
    r = runOk("bool test() { int z = 0; return true || (10 / z == 1); }");
    CHECK(r.returnValue.asBool() == true);
}

TEST_CASE("bitwise operators") {
    CHECK(evalInt("6 & 3") == 2);
    CHECK(evalInt("6 | 3") == 7);
    CHECK(evalInt("6 ^ 3") == 5);
    CHECK(evalInt("1 << 4") == 16);
    CHECK(evalInt("~0") == -1);
}

TEST_CASE("bool converts to int") { CHECK(evalInt("true + true") == 2); }

TEST_CASE("variables and assignment") {
    CHECK(runOk("int test() { int a = 5; int b = a * 2; a = b + 1; return a; }").returnValue.asInt() == 11);
}

TEST_CASE("compound assignment") {
    CHECK(runOk("int test() { int a = 10; a += 5; a -= 3; a *= 2; a /= 4; a %= 4; return a; }")
              .returnValue.asInt() == 2);
}

TEST_CASE("prefix vs postfix increment") {
    CHECK(runOk("int test() { int a = 5; int b = a++; return b * 10 + a; }").returnValue.asInt() == 56);
    CHECK(runOk("int test() { int a = 5; int b = ++a; return b * 10 + a; }").returnValue.asInt() == 66);
    CHECK(runOk("int test() { int a = 5; a--; --a; return a; }").returnValue.asInt() == 3);
}

TEST_CASE("multiple declarators") {
    CHECK(runOk("int test() { int a = 1, b = 2, c = a + b; return c; }").returnValue.asInt() == 3);
}

TEST_CASE("auto deduces type from initializer") {
    auto r = runOk("double test() { auto x = 7; auto y = 2.0; return x / y; }");
    CHECK(r.returnValue.asDouble() == doctest::Approx(3.5));
    r = runOk("int test() { auto x = 7; auto y = 2; return x / y; }");
    CHECK(r.returnValue.asInt() == 3);
}

TEST_CASE("static_cast to double avoids integer division") {
    CHECK(evalDouble("static_cast<double>(7) / 2") == doctest::Approx(3.5));
}

TEST_CASE("C-style and functional casts") {
    CHECK(evalDouble("(double)7 / 2") == doctest::Approx(3.5));
    CHECK(evalInt("int(3.99)") == 3);
    CHECK(evalInt("(int)-3.99") == -3);
}

TEST_CASE("assigning double to int truncates") {
    CHECK(runOk("int test() { int a = 9.75; return a; }").returnValue.asInt() == 9);
}

TEST_CASE("double literal forms evaluate") { CHECK(evalDouble("1e2 + .5") == doctest::Approx(100.5)); }

TEST_CASE("long, short and unsigned map to int") {
    CHECK(runOk("int test() { long a = 3; unsigned int b = 4; short c = 5; return a + b + c; }")
              .returnValue.asInt() == 12);
}

TEST_CASE("const variable can be read") {
    CHECK(runOk("int test() { const int base = 40; return base + 2; }").returnValue.asInt() == 42);
}

TEST_CASE("global variables are initialized before entry") {
    CHECK(runOk("int bonus = 5; int test() { bonus += 1; return bonus; }").returnValue.asInt() == 6);
}

TEST_CASE("globals reset between runs (determinism)") {
    MockHost host;
    Program p = compileOk("int counter = 0; int test() { counter++; return counter; }");
    CHECK(run(p, "test", {}, host).returnValue.asInt() == 1);
    CHECK(run(p, "test", {}, host).returnValue.asInt() == 1);
}

TEST_CASE("block scope shadows outer variable") {
    CHECK(runOk("int test() { int a = 1; { int a = 2; a = 3; } return a; }").returnValue.asInt() == 1);
}

TEST_CASE("division by zero is a runtime error with line") {
    auto r = runAny("int test() {\n  int z = 0;\n  return 5 / z;\n}");
    CHECK(r.error == RuntimeErrorKind::DivisionByZero);
    REQUIRE(r.errors.size() == 1);
    CHECK(r.errors[0].line == 3);
}

TEST_CASE("modulo by zero is a runtime error") {
    CHECK(runAny("int test() { int z = 0; return 5 % z; }").error == RuntimeErrorKind::DivisionByZero);
}

TEST_CASE("double division by zero gives infinity, not an error") {
    auto r = runOk("double test() { double z = 0; return 1.0 / z; }");
    CHECK(r.returnValue.asDouble() > 1e300);
}

TEST_CASE("std math functions") {
    CHECK(evalInt("std::abs(-5)") == 5);
    CHECK(evalDouble("std::abs(-2.5)") == doctest::Approx(2.5));
    CHECK(evalInt("std::min(3, 8) + std::max(3, 8)") == 11);
    CHECK(evalDouble("std::sqrt(16.0)") == doctest::Approx(4.0));
    CHECK(evalDouble("std::pow(2, 10)") == doctest::Approx(1024));
    CHECK(evalInt("std::clamp(15, 0, 10)") == 10);
    CHECK(evalDouble("std::floor(2.7) + std::ceil(2.1)") == doctest::Approx(5.0));
}

TEST_CASE("using namespace std allows unqualified calls") {
    CHECK(runOk("using namespace std; int test() { return abs(-3) + max(1, 2); }").returnValue.asInt() == 5);
}

TEST_CASE("print writes to output") {
    auto r = runOk("void test() { print(\"hp: \", 42, \" x=\", 1.5, \" \", true); }");
    CHECK(r.output == "hp: 42 x=1.5 true\n");
}

TEST_CASE("print shows enum names") {
    auto r = runOk("void test() { print(Element::Fire); }");
    CHECK(r.output == "Element::Fire\n");
}

TEST_CASE("void function returns void") {
    auto r = runOk("void test() { int a = 1; }");
    CHECK(r.returnValue.isVoid());
}

TEST_CASE("comments and includes are ignored") {
    CHECK(runOk("#include <iostream>\n// komentář\nint test() { /* vrať */ return 1; }").returnValue.asInt() == 1);
}

} // TEST_SUITE
