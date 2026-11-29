// M7b: typy členů (vnořené struktury, pole, kontejnery, const) a výchozí inicializátory členů.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: member types and default member initializers") {

TEST_CASE("nested records are values copied with their owner") {
    CHECK(runOk(R"(
        struct Bod { int x; int y; };
        struct Usecka { Bod a; Bod b; };
        int test() {
            Usecka u{{1, 2}, {3, 4}};
            Usecka v = u;
            v.b.x = 7;
            u.a = v.b;
            return u.a.x * 1000 + u.a.y * 100 + v.b.x * 10 + u.b.x;
        }
    )").returnValue.asInt() == 7473);
    CHECK(runOk(R"(
        struct A { int x; };
        struct B { A a; int get() const { return a.x; } void set(int v) { a.x = v; } };
        int test() { B b{{6}}; b.set(b.get() + 1); B* p = &b; return p->a.x; }
    )").returnValue.asInt() == 7);
    CHECK(runOk("struct V { Vec2 pos; int hp; }; int test() { V v{{1, 2}, 3}; return static_cast<int>(v.pos.y) + v.hp; }")
              .returnValue.asInt() == 5);
}

TEST_CASE("array, std::array and std::vector members") {
    CHECK(runOk(R"(
        struct S { int v[3]; };
        int test() { S s{{1, 2, 3}}; S t = s; t.v[0] = 9; return s.v[0] * 10 + t.v[0]; }
    )").returnValue.asInt() == 19);
    CHECK(runOk(R"(
        struct M { int m[2][2]; };
        int test() { M a{}; a.m[1][0] = 5; return a.m[1][0] + a.m[0][1]; }
    )").returnValue.asInt() == 5);
    CHECK(runOk(R"(
        struct S { std::vector<int> v; std::array<int, 2> a; };
        int test() {
            S s{};
            s.v.push_back(2);
            S t = s;
            t.v.push_back(3);
            t.a[1] = 4;
            return s.v.size() * 100 + t.v.size() * 10 + t.a[1] + s.a[1];
        }
    )").returnValue.asInt() == 124);
    CHECK(runOk(R"(
        struct Batoh { std::vector<std::string> veci; int pocet() const { return veci.size(); } };
        int test() { Batoh b{{"mec", "stit"}}; b.veci.push_back("lektvar"); return b.pocet(); }
    )").returnValue.asInt() == 3);
    CHECK(runAny("struct S { int v[2]; }; int test() { S s; return s.v[1]; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runOk("struct S { int v[2]; }; int test() { S s{}; return s.v[1]; }").returnValue.asInt() == 0);
}

TEST_CASE("const members can be initialized but not changed") {
    CHECK(runOk("struct S { const int x; int y; }; int test() { S s{4, 1}; s.y = 2; return s.x + s.y; }")
              .returnValue.asInt() == 6);
    CHECK(runOk("struct S { const int x = 3; }; int test() { S s{}; return s.x; }").returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("struct S { const int x; }; int test() { S s{1}; s.x = 2; return 0; }"), "assign_const"));
    CHECK(hasCode(compileErrors("struct S { const int x; }; int test() { S a{1}, b{2}; a = b; return 0; }"),
                  "deleted_assignment"));
    CHECK(hasCode(compileErrors("struct S { const int x; }; int test() { S s; return 0; }"), "const_member_uninit"));
}

TEST_CASE("default member initializers may be any expression evaluated per object") {
    CHECK(runOk("struct S { int x = 1; int y = x + 1; }; int test() { S s{}; return s.y; }").returnValue.asInt() == 2);
    CHECK(runOk("struct S { int x = 1; int y = x + 1; }; int test() { S s{5}; return s.y; }").returnValue.asInt() == 6);
    CHECK(runOk(R"(
        int pocitadlo = 0;
        int dalsi() { return ++pocitadlo; }
        struct S { int id = dalsi(); };
        int test() { S a{}; S b{}; S c = b; return a.id * 100 + b.id * 10 + c.id; }
    )").returnValue.asInt() == 122);
    CHECK(runOk(R"(
        struct S { std::vector<int> v{1, 2, 3}; std::string jmeno = "Ada"; double r = 1.0 / 4; };
        int test() { S s; return s.v.size() * 100 + s.jmeno.size() * 10 + static_cast<int>(s.r * 4); }
    )").returnValue.asInt() == 331);
    CHECK(runOk(R"(
        struct S { int a = 2; int dvojnasobek() const { return a * 2; } int b = dvojnasobek(); };
        int test() { S s{}; return s.b; }
    )").returnValue.asInt() == 4);
    CHECK(runOk(R"(
        struct In { int v = 7; };
        struct Out { In in; int w = in.v * 2; };
        int test() { Out o; std::vector<Out> v(2); Out* p = new Out{}; int r = o.w + v[1].w + p->in.v; delete p; return r; }
    )").returnValue.asInt() == 35);
    CHECK(runOk(R"(
        struct S { int x = 4; };
        struct T { S arr[2]; };
        int test() { T t; S s[3]; return t.arr[1].x + s[2].x; }
    )").returnValue.asInt() == 8);
    // člen deklarovaný později ještě nemá hodnotu – čtení je nedefinované chování
    CHECK(runAny("struct S { int y = x; int x = 1; }; int test() { S s{}; return s.y; }").error ==
          RuntimeErrorKind::Uninitialized);
}

TEST_CASE("member type errors") {
    CHECK(hasCode(compileErrors("struct S { S value; }; int test() { return 0; }"), "incomplete_member"));
    CHECK(hasCode(compileErrors("struct S { int x = \"a\"; }; int test() { return 0; }"), "type_mismatch"));
    CHECK(hasCode(compileErrors("struct S { int x{2.5}; }; int test() { return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("struct S { int x = y; }; int test() { return 0; }"), "undeclared"));
}

} // TEST_SUITE
