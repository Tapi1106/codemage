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

TEST_SUITE("M7a: user enum class") {

const char* kBarva = "enum class Barva { Cervena, Zelena, Modra };\n";

TEST_CASE("declare, compare, switch, cast and print") {
    std::string src = std::string(kBarva) + R"(
        int kod(Barva b) {
            switch (b) {
                case Barva::Cervena: return 10;
                case Barva::Zelena: return 20;
                default: return 30;
            }
        }
        int test() {
            Barva b = Barva::Zelena;
            print(b);
            return kod(b) + static_cast<int>(Barva::Modra) + (b == Barva::Zelena ? 100 : 0);
        })";
    auto r = runOk(src);
    CHECK(r.returnValue.asInt() == 122);
    CHECK(r.output == "Barva::Zelena\n");
}

TEST_CASE("scoped enum does not convert to int implicitly") {
    CHECK(hasCode(compileErrors(std::string(kBarva) + "int test() { int x = Barva::Modra; return x; }"), "type_mismatch"));
    CHECK(hasCode(compileErrors(std::string(kBarva) + "int test() { Barva b = 1; return 0; }"), "type_mismatch"));
}

TEST_CASE("errors: duplicate value, clash with a game type, unknown value") {
    CHECK(hasCode(compileErrors("enum class A { X, X }; int test() { return 0; }"), "duplicate_enum_value"));
    CHECK(hasCode(compileErrors("enum class Element { Voda }; int test() { return 0; }"), "redeclared_type"));
    CHECK(hasCode(compileErrors(std::string(kBarva) + "int test() { Barva b = Barva::Zluta; return 0; }"), "unknown_enum_value"));
}

TEST_CASE("plain enum works like C++ but warns (enum class is safer)") {
    const char* src = "enum Smer { Sever, Jih, Vychod };\n"
                      "int test() { Smer s = Jih; int n = s; Smer t = Smer::Vychod; return n * 10 + t + (s == Jih ? 100 : 0); }";
    auto w = compileWarnings(src);
    REQUIRE(hasCode(w, "unscoped_enum"));
    for (const auto& d : w)
        if (d.code == "unscoped_enum") CHECK(d.hint.find("enum class") != std::string::npos);
    CHECK(runOk(src).returnValue.asInt() == 112);
}

TEST_CASE("plain enum: int does not convert back implicitly, cout prints the number") {
    CHECK(hasCode(compileErrors("enum Smer { Sever, Jih }; int test() { Smer s = 1; return 0; }"), "type_mismatch"));
    CHECK(runOk("enum Smer { Sever, Jih };\nint main() { std::cout << Jih; }", "main").output == "1");
}

TEST_CASE("enum class needs phase 2") {
    CHECK(hasCode(compileErrors(std::string(kBarva) + "int test() { return 0; }", FeatureFlags::forPhase(1)), "feature_locked.conditions"));
}

} // TEST_SUITE

TEST_SUITE("M7a: namespace") {

const char* kMagie = R"(
namespace magie {
    int sila = 5;
    int dvojita(int x) { return 2 * x; }
    int zesil() { return dvojita(sila); }
    namespace stara {
        int puvodni() { return 1; }
    }
}
)";

TEST_CASE("qualified access to functions and variables") {
    CHECK(runOk(std::string(kMagie) + "int test() { magie::sila = 6; return magie::zesil() + magie::sila + magie::stara::puvodni(); }")
              .returnValue.asInt() == 19);
}

TEST_CASE("using namespace") {
    CHECK(runOk(std::string(kMagie) + "using namespace magie;\nint test() { return dvojita(3) + sila; }").returnValue.asInt() == 11);
}

TEST_CASE("names inside a namespace are not visible unqualified outside") {
    CHECK(hasCode(compileErrors(std::string(kMagie) + "int test() { return dvojita(3); }"), "undeclared"));
    CHECK(hasCode(compileErrors(std::string(kMagie) + "int test() { return magie::nic(); }"), "undeclared"));
}

TEST_CASE("same name in two namespaces") {
    const char* src = "namespace a { int f() { return 1; } }\nnamespace b { int f() { return 2; } }\n"
                      "int test() { return a::f() * 10 + b::f(); }";
    CHECK(runOk(src).returnValue.asInt() == 12);
}

TEST_CASE("namespace needs phase 4") {
    CHECK(!compileErrors(std::string(kMagie) + "int test() { return 0; }", FeatureFlags::forPhase(3)).empty());
}

} // TEST_SUITE

TEST_SUITE("parser fidelity") {

TEST_CASE("assignment in both branches of ?: (C++ grammar)") {
    CHECK(runOk("int test() { int a = 0; int b = 0; true ? a = 1 : b = 2; false ? a = 5 : b = 7; return a * 10 + b; }")
              .returnValue.asInt() == 17);
}

TEST_CASE("nested conditional is right-associative") {
    CHECK(runOk("int test() { int x = 5; return x < 0 ? -1 : x == 0 ? 0 : 1; }").returnValue.asInt() == 1);
}

} // TEST_SUITE
