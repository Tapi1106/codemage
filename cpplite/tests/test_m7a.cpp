// M7a (DESIGN_ONBOARDING §14.2): skutečný program – main(), std::cout/std::cin/std::endl, long long.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7a: main and iostream") {

TEST_CASE("main without return returns 0 (C++ rule)") {
    CHECK(runOk("int main() { int a = 1; }", "main").returnValue.asInt() == 0);
    CHECK(runOk("int main() { return 3; }", "main").returnValue.asInt() == 3);
}

TEST_CASE("other functions still need return") {
    CHECK(runAny("int f() { int a = 1; } int main() { return f(); }", "main").error == RuntimeErrorKind::MissingReturn);
}

TEST_CASE("std::cout prints like C++") {
    auto r = runOk("int main() { std::cout << \"a\" << 1 << ' ' << 2.5 << true << std::endl; return 0; }", "main");
    CHECK(r.output == "a1 2.51\n");
}

TEST_CASE("using namespace std") {
    CHECK(runOk("using namespace std;\nint main() { cout << \"x\" << endl; cout << 7 / 2 << \"\\n\"; }", "main").output == "x\n3\n");
}

TEST_CASE("cout without using namespace std needs std::") {
    auto e = compileErrors("int main() { cout << 1; }");
    REQUIRE(!e.empty());
    CHECK(e[0].code == "undeclared");
    CHECK(e[0].hint.find("std::cout") != std::string::npos);
}

TEST_CASE("std::cin reads whitespace-separated values") {
    RunLimits l;
    l.input = "5 7\n2.5 slovo";
    auto r = runAny("int main() { int a; int b; double d; std::cin >> a >> b >> d; std::cout << a + b << \" \" << d * 2; }",
                    "main", {}, nullptr, l);
    REQUIRE(r.ok());
    CHECK(r.output == "12 5");
}

TEST_CASE("cin past end of input stores 0 (C++11 failbit)") {
    RunLimits l;
    l.input = "4";
    auto r = runAny("int main() { int a = 9; int b = 9; std::cin >> a >> b; std::cout << a << b; }", "main", {}, nullptr, l);
    CHECK(r.output == "40");
}

TEST_CASE("cout needs phase 4 (functions)") {
    auto e = compileErrors("int main() { std::cout << 1; }", FeatureFlags::forPhase(3));
    REQUIRE(!e.empty());
    CHECK(e[0].code.find("feature_locked") == 0);
    std::vector<Diagnostic> d;
    CHECK(Program::compile("int main() { std::cout << 1; }", FeatureFlags::forPhase(4), d).ok());
}

TEST_CASE("cout in an expression of wrong type is an error") {
    CHECK(!compileErrors("int main() { int x = std::cout; }").empty());
}

} // TEST_SUITE

TEST_SUITE("M7a: long long") {

TEST_CASE("64-bit arithmetic") {
    CHECK(runOk("long long test() { long long x = 3000000000LL; return x * 2; }").returnValue.toString() == "6000000000");
    CHECK(runOk("long long test() { int a = 2000000000; long long b = a; return b + a; }").returnValue.toString() == "4000000000");
}

TEST_CASE("large literal without suffix is long long") {
    CHECK(runOk("bool test() { auto x = 3000000000; return x > 2147483647; }").returnValue.asBool());
}

TEST_CASE("long long overflow is undefined behaviour") {
    CHECK(runAny("long long test() { long long x = 9223372036854775807LL; return x + 1; }").error == RuntimeErrorKind::Overflow);
    CHECK(runAny("long long test() { long long x = 4000000000LL; return x * x; }").error == RuntimeErrorKind::Overflow);
}

TEST_CASE("long is 32-bit in the game, long long is 64-bit") {
    CHECK(runAny("long test() { long x = 2147483647; return x + 1; }").error == RuntimeErrorKind::Overflow);
    CHECK(runOk("long long test() { long long x = 2147483647; return x + 1; }").returnValue.toString() == "2147483648");
}

TEST_CASE("int mixed with long long promotes; division and modulo") {
    CHECK(runOk("long long test() { long long a = 10000000000LL; return a / 3 + a % 7; }").returnValue.toString() == "3333333337");
}

TEST_CASE("printing long long") {
    CHECK(runOk("void test() { long long a = 123456789012LL; print(a); }").output == "123456789012\n");
}

TEST_CASE("narrowing long long to int warns") {
    auto w = compileWarnings("int test() { long long a = 5; int b = a; return b; }");
    CHECK(hasCode(w, "narrowing"));
}

} // TEST_SUITE
