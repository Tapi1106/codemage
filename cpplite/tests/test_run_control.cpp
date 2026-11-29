// Fáze 2–4: podmínky, cykly, funkce, limity.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("run: phase 2 conditions") {

TEST_CASE("if / else") {
    const char* src = "int test(int x) { if (x > 0) return 1; else return -1; }";
    CHECK(runOk(src, "test", {Value::fromInt(5)}).returnValue.asInt() == 1);
    CHECK(runOk(src, "test", {Value::fromInt(-5)}).returnValue.asInt() == -1);
}

TEST_CASE("else-if chain") {
    const char* src = R"(
        int test(int x) {
            if (x < 0) { return -1; }
            else if (x == 0) { return 0; }
            else if (x < 10) { return 1; }
            else { return 2; }
        })";
    CHECK(runOk(src, "test", {Value::fromInt(-3)}).returnValue.asInt() == -1);
    CHECK(runOk(src, "test", {Value::fromInt(0)}).returnValue.asInt() == 0);
    CHECK(runOk(src, "test", {Value::fromInt(5)}).returnValue.asInt() == 1);
    CHECK(runOk(src, "test", {Value::fromInt(50)}).returnValue.asInt() == 2);
}

TEST_CASE("dangling else binds to nearest if") {
    const char* src = "int test(int a) { int r = 0; if (a > 0) if (a > 5) r = 2; else r = 1; return r; }";
    CHECK(runOk(src, "test", {Value::fromInt(3)}).returnValue.asInt() == 1);
    CHECK(runOk(src, "test", {Value::fromInt(-3)}).returnValue.asInt() == 0);
}

TEST_CASE("switch with break and fallthrough") {
    const char* src = R"(
        int test(int x) {
            int r = 0;
            switch (x) {
                case 1: r = 10; break;
                case 2:
                case 3: r = 23; break;
                case 4: r = 4;
                case 5: r += 50; break;
                default: r = -1;
            }
            return r;
        })";
    CHECK(runOk(src, "test", {Value::fromInt(1)}).returnValue.asInt() == 10);
    CHECK(runOk(src, "test", {Value::fromInt(2)}).returnValue.asInt() == 23);
    CHECK(runOk(src, "test", {Value::fromInt(3)}).returnValue.asInt() == 23);
    CHECK(runOk(src, "test", {Value::fromInt(4)}).returnValue.asInt() == 54);
    CHECK(runOk(src, "test", {Value::fromInt(9)}).returnValue.asInt() == -1);
}

TEST_CASE("switch on enum") {
    const char* src = R"(
        int test() {
            Element e = Element::Water;
            switch (e) {
                case Element::Fire: return 1;
                case Element::Water: return 2;
                default: return 0;
            }
        })";
    CHECK(runOk(src).returnValue.asInt() == 2);
}

TEST_CASE("ternary operator") {
    CHECK(evalInt("3 > 2 ? 10 : 20") == 10);
    CHECK(evalDouble("false ? 1 : 2.5") == doctest::Approx(2.5));
}

TEST_CASE("enum comparison") {
    CHECK(evalBool("Element::Fire == Element::Fire"));
    CHECK(evalBool("Element::Fire != Element::Water"));
}

} // TEST_SUITE

TEST_SUITE("run: phase 3 loops") {

TEST_CASE("for loop sum") {
    CHECK(runOk("int test() { int s = 0; for (int i = 1; i <= 10; i++) s += i; return s; }").returnValue.asInt() == 55);
}

TEST_CASE("while loop") {
    CHECK(runOk("int test() { int n = 1; while (n < 100) n *= 2; return n; }").returnValue.asInt() == 128);
}

TEST_CASE("do-while executes at least once") {
    CHECK(runOk("int test() { int n = 0; do { n++; } while (false); return n; }").returnValue.asInt() == 1);
}

TEST_CASE("break exits loop") {
    CHECK(runOk("int test() { int i = 0; for (;;) { if (i == 7) break; i++; } return i; }").returnValue.asInt() == 7);
}

TEST_CASE("continue skips iteration") {
    CHECK(runOk("int test() { int s = 0; for (int i = 0; i < 10; i++) { if (i % 2 == 0) continue; s += i; } return s; }")
              .returnValue.asInt() == 25);
}

TEST_CASE("break only leaves the inner loop") {
    const char* src = R"(
        int test() {
            int count = 0;
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 10; j++) {
                    if (j == 2) break;
                    count++;
                }
            return count;
        })";
    CHECK(runOk(src).returnValue.asInt() == 6);
}

TEST_CASE("loop variable is scoped to the loop") {
    CHECK(runOk("int test() { int i = 100; for (int i = 0; i < 3; i++) {} return i; }").returnValue.asInt() == 100);
}

TEST_CASE("infinite loop is stopped by the step limit") {
    auto r = runAny("void test() {\n  while (true) {\n  }\n}");
    CHECK(r.error == RuntimeErrorKind::StepLimit);
    REQUIRE(r.errors.size() == 1);
    CHECK(r.errors[0].message.find("zacyklilo") != std::string::npos);
    CHECK(r.stepsUsed >= 100000);
}

TEST_CASE("custom step limit") {
    RunLimits limits;
    limits.maxSteps = 50;
    auto r = runAny("void test() { for (int i = 0; i < 1000; i++) {} }", "test", {}, nullptr, limits);
    CHECK(r.error == RuntimeErrorKind::StepLimit);
    CHECK(r.stepsUsed <= 51);
}

TEST_CASE("step count is deterministic and grows with work") {
    auto a = runOk("void test() { for (int i = 0; i < 10; i++) {} }");
    auto b = runOk("void test() { for (int i = 0; i < 10; i++) {} }");
    auto c = runOk("void test() { for (int i = 0; i < 20; i++) {} }");
    CHECK(a.stepsUsed == b.stepsUsed);
    CHECK(c.stepsUsed > a.stepsUsed);
    CHECK(a.stepsUsed > 0);
}

} // TEST_SUITE

TEST_SUITE("run: phase 4 functions") {

TEST_CASE("calling a user function") {
    CHECK(runOk("int sq(int x) { return x * x; } int test() { return sq(7); }").returnValue.asInt() == 49);
}

TEST_CASE("functions can be defined after use") {
    CHECK(runOk("int test() { return twice(4); } int twice(int x) { return 2 * x; }").returnValue.asInt() == 8);
}

TEST_CASE("parameters are passed by value") {
    CHECK(runOk("void inc(int x) { x++; } int test() { int a = 1; inc(a); return a; }").returnValue.asInt() == 1);
}

TEST_CASE("reference parameters modify the caller") {
    CHECK(runOk("void inc(int& x) { x++; } int test() { int a = 1; inc(a); inc(a); return a; }")
              .returnValue.asInt() == 3);
}

TEST_CASE("const reference parameter can be read") {
    CHECK(runOk("int get(const int& x) { return x + 1; } int test() { return get(41); }").returnValue.asInt() == 42);
}

TEST_CASE("overloading by parameter type") {
    const char* src = R"(
        int kind(int x) { return 1; }
        int kind(double x) { return 2; }
        int kind(bool x) { return 3; }
        int test() { return kind(5) * 100 + kind(2.5) * 10 + kind(true); })";
    CHECK(runOk(src).returnValue.asInt() == 123);
}

TEST_CASE("overloading by number of parameters") {
    const char* src = R"(
        int sum(int a, int b) { return a + b; }
        int sum(int a, int b, int c) { return a + b + c; }
        int test() { return sum(1, 2) * 10 + sum(1, 2, 3); })";
    CHECK(runOk(src).returnValue.asInt() == 36);
}

TEST_CASE("default arguments") {
    CHECK(runOk("int f(int a, int b = 10) { return a + b; } int test() { return f(1) + f(1, 1); }")
              .returnValue.asInt() == 13);
}

TEST_CASE("recursion: factorial") {
    CHECK(runOk("int fact(int n) { if (n <= 1) return 1; return n * fact(n - 1); } int test() { return fact(10); }")
              .returnValue.asInt() == 3628800);
}

TEST_CASE("recursion: fibonacci") {
    CHECK(runOk("int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); } int test() { return fib(15); }")
              .returnValue.asInt() == 610);
}

TEST_CASE("infinite recursion hits the depth limit") {
    auto r = runAny("int down(int n) { return down(n + 1); } int test() { return down(0); }");
    CHECK(r.error == RuntimeErrorKind::DepthLimit);
}

TEST_CASE("custom depth limit") {
    RunLimits limits;
    limits.maxDepth = 5;
    auto r = runAny("int d(int n) { if (n == 0) return 0; return d(n - 1); } int test() { return d(10); }", "test", {},
                    nullptr, limits);
    CHECK(r.error == RuntimeErrorKind::DepthLimit);
    auto ok = runAny("int d(int n) { if (n == 0) return 0; return d(n - 1); } int test() { return d(3); }", "test", {},
                     nullptr, limits);
    CHECK(ok.ok());
}

TEST_CASE("falling off a non-void function is a runtime error") {
    auto r = runAny("int pick(int x) { if (x > 0) return 1; } int test() { return pick(-1); }");
    CHECK(r.error == RuntimeErrorKind::MissingReturn);
}

TEST_CASE("entry function arguments are converted") {
    CHECK(runOk("double test(double x) { return x / 2; }", "test", {Value::fromInt(5)}).returnValue.asDouble() ==
          doctest::Approx(2.5));
}

TEST_CASE("unknown entry function") {
    MockHost host;
    Program p = compileOk("void cast() {}");
    auto r = run(p, "nope", {}, host);
    CHECK(r.error == RuntimeErrorKind::BadEntry);
}

TEST_CASE("wrong number of entry arguments") {
    MockHost host;
    Program p = compileOk("void cast(int a) {}");
    CHECK(run(p, "cast", {}, host).error == RuntimeErrorKind::BadEntry);
}

TEST_CASE("running an invalid program") {
    std::vector<Diagnostic> d;
    Program p = Program::compile("void cast() { x = ; }", FeatureFlags::all(), d);
    MockHost host;
    CHECK(run(p, "cast", {}, host).error == RuntimeErrorKind::InvalidProgram);
}

} // TEST_SUITE
