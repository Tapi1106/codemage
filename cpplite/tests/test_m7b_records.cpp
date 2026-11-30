// M7b: hodnotové typy struct/class bez uživatelských metod.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: record types") {

TEST_CASE("aggregate initialization, defaults, field mutation and independent copies") {
    CHECK(runOk(R"(
        struct Bod { int x; int y = 5; };
        Bod posun(Bod b) { b.x += b.y; return b; }
        int test() {
            Bod a{2};
            Bod b = posun(a);
            Bod c = {9, 4};
            b = Bod(b);
            return a.x * 100 + b.x * 10 + c.y;
        }
    )").returnValue.asInt() == 274);
}

TEST_CASE("plain class respects access while empty braces value-initialize") {
    CHECK(runOk(R"(
        class Pocitadlo { int soukrome = 1; public: int body; };
        int test() { Pocitadlo p{}; return p.body; }
    )").returnValue.asInt() == 0);
    CHECK(hasCode(compileErrors("class C { int x; }; int test() { C c{}; return c.x; }"), "private_member"));
    CHECK(hasCode(compileErrors("class C { int x; }; int test() { C c{1}; return 0; }"), "not_aggregate"));
    CHECK(runOk("class C { public: int x; }; int test() { C c{3}; return c.x; }").returnValue.asInt() == 3);
}

TEST_CASE("default initialization preserves indefinite scalar fields") {
    const std::string src = "struct S { int x; int y = 8; }; ";
    CHECK(runAny(src + "int test() { S s; return s.x; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runAny(src + "int test() { S s[2]; return s[1].x; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runAny(src + "int test() { S s; S kopie = s; return kopie.y; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runOk(src + "S s; int test() { return s.x + s.y; }").returnValue.asInt() == 8);
    CHECK(runOk(src + "int test() { S s{}; return s.x + s.y; }").returnValue.asInt() == 8);
    CHECK(runOk(src + "int test() { S s[2] = {{5}}; return s[1].x + s[0].y; }").returnValue.asInt() == 8);
}

TEST_CASE("heap initialization distinguishes new T, new T() and new T{}") {
    const std::string src = "struct Uzel { int x; Uzel* dalsi = nullptr; }; ";
    CHECK(runAny(src + "int test() { Uzel* p = new Uzel; return p->x; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runAny(src + "int test() { Uzel* p = new Uzel[2]; return p[1].x; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runOk(src + R"(
        int test() {
            Uzel* a = new Uzel();
            Uzel* b = new Uzel{6};
            b->dalsi = a;
            int x = b->dalsi->x + b->x;
            delete b;
            delete a;
            return x;
        }
    )").returnValue.asInt() == 6);
}

TEST_CASE("reject duplicate and unsupported declarations and phase lock") {
    CHECK(hasCode(compileErrors("struct S { int x; int x; }; int test() { return 0; }"), "redeclared_member"));
    CHECK(hasCode(compileErrors("struct S { S value; }; int test() { return 0; }"), "incomplete_member"));
    CHECK(hasCode(compileErrors("struct S { S(); }; int test() { S s; return 0; }"), "undefined_function"));
    CHECK(hasCode(compileErrors("struct S { virtual int f() = 0; }; int test() { S s; return 0; }"), "abstract_class"));
    CHECK(hasCode(compileErrors("struct Vec2 {}; int test() { return 0; }"), "redeclared_type"));
    CHECK(hasCode(compileErrors("struct S {}; struct S {}; int test() { return 0; }"), "redeclared_type"));
    CHECK(hasCode(compileErrors("struct S { int x; }; int test() { S s(4); return s.x; }"), "no_matching_constructor"));
    auto errors = compileErrors("struct S { int x; }; int test() { return 0; }", FeatureFlags::forPhase(6));
    REQUIRE(!errors.empty());
    CHECK(errors[0].code.find("feature_locked") == 0);
}

} // TEST_SUITE
