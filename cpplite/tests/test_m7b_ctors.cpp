// M7b: konstruktory, inicializační seznamy členů, delegující a explicit konstruktory, = default / = delete.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: constructors") {

TEST_CASE("constructor runs for declarations, temporaries, new and containers") {
    const std::string src = R"(
        class Bod {
            int x_, y_;
        public:
            Bod() : x_(0), y_(0) {}
            Bod(int x, int y) : x_(x), y_{y} {}
            int x() const { return x_; }
            int y() const { return y_; }
        };
    )";
    CHECK(runOk(src + "int test() { Bod a; Bod b(1, 2); Bod c{3, 4}; Bod d = {5, 6}; return a.x() + b.y() * 10 + c.x() * 100 + d.y() * 1000; }")
              .returnValue.asInt() == 6320);
    CHECK(runOk(src + "int test() { return Bod(7, 8).y() + Bod{1, 1}.x() + Bod().x(); }").returnValue.asInt() == 9);
    CHECK(runOk(src + "int test() { Bod* p = new Bod(2, 3); int r = p->x() * p->y(); delete p; Bod* q = new Bod; r += q->x(); delete q; return r; }")
              .returnValue.asInt() == 6);
    CHECK(runOk(src + R"(
        int soucet(Bod b) { return b.x() + b.y(); }
        Bod vyrob() { return {4, 5}; }
        int test() {
            std::vector<Bod> v;
            v.push_back(Bod(1, 2));
            v.push_back({3, 4});
            std::vector<Bod> w(2);
            return soucet(v[1]) + soucet({1, 1}) + vyrob().y() + w[1].x() + v.size();
        }
    )").returnValue.asInt() == 16);
}

TEST_CASE("members are initialized in declaration order, then the body runs") {
    CHECK(runOk(R"(
        int poradi = 0;
        int dalsi() { return ++poradi; }
        struct S {
            int a;
            int b = dalsi() * 10;
            int c;
            S() : c(dalsi() * 100), a(dalsi()) { a += 1000; }
        };
        int test() { S s; return s.a + s.b + s.c; }
    )").returnValue.asInt() == 1321);
    CHECK(hasCode(compileWarnings("struct S { int a; int b; S() : b(1), a(2) {} }; int test() { S s; return s.a; }"),
                  "init_order"));
    // člen inicializovaný z dalšího, ještě neinicializovaného členu je nedefinované chování
    CHECK(runAny("struct S { int a; int b; S() : a(b), b(1) {} }; int test() { S s; return s.a; }").error ==
          RuntimeErrorKind::Uninitialized);
    // člen bez inicializace v konstruktoru zůstane neinicializovaný
    CHECK(runAny("struct S { int a; S() {} }; int test() { S s; return s.a; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runAny("struct S { int a; S() {} }; int test() { S s{}; return s.a; }").error == RuntimeErrorKind::Uninitialized);
}

TEST_CASE("this, methods and nested objects inside constructors") {
    CHECK(runOk(R"(
        struct Vnitrni { int v; Vnitrni(int n) : v(n * 2) {} };
        struct Vnejsi {
            Vnitrni in;
            const int limit;
            int pocet = 0;
            Vnejsi(int n) : in(n), limit(n + 1) { pridej(); this->pridej(); }
            void pridej() { pocet += in.v; }
        };
        int test() { Vnejsi o(3); return o.pocet * 10 + o.limit; }
    )").returnValue.asInt() == 124);
    CHECK(runOk(R"(
        struct Seznam { int pocet = 0; };
        struct Clen {
            Seznam* s;
            Clen* ja;
            Clen(Seznam* sez) : s(sez), ja(this) { s->pocet++; }
        };
        int test() { Seznam s; Clen a(&s); Clen b(&s); return s.pocet * 10 + (a.ja == &a); }
    )").returnValue.asInt() == 21);
}

TEST_CASE("delegating, default and explicit constructors") {
    CHECK(runOk(R"(
        struct Cas {
            int h, m;
            Cas(int hod, int min) : h(hod), m(min) {}
            Cas(int min) : Cas(min / 60, min % 60) {}
            Cas() : Cas(0) {}
        };
        int test() { Cas a(135); Cas b; return a.h * 100 + a.m + b.m; }
    )").returnValue.asInt() == 215);
    CHECK(runOk("struct S { int x = 5; S() = default; S(int v) : x(v) {} }; int test() { S a; S b(2); return a.x * 10 + b.x; }")
              .returnValue.asInt() == 52);
    CHECK(runOk("struct S { int x; explicit S(int v) : x(v) {} }; int test() { S a(3); S b{4}; return a.x + b.x; }")
              .returnValue.asInt() == 7);
    CHECK(hasCode(compileErrors("struct S { int x; explicit S(int v) : x(v) {} }; int test() { S a = 3; return 0; }"),
                  "explicit_ctor"));
    CHECK(hasCode(compileErrors("struct S { int x; explicit S(int v) : x(v) {} }; int f(S s) { return s.x; } int test() { return f(3); }"),
                  "arg_type"));
    CHECK(runOk("struct S { int x; S(int v) : x(v) {} }; int f(S s) { return s.x; } int test() { S a = 3; return f(4) + a.x; }")
              .returnValue.asInt() == 7);
    CHECK(hasCode(compileErrors("struct S { S() = delete; }; int test() { S s; return 0; }"), "deleted_function"));
}

TEST_CASE("global objects with constructor arguments") {
    CHECK(runOk(R"(
        struct S { int x; S(int v) : x(v) {} int get() const { return x; } };
        S g(9);
        S h{2};
        int dvoj(const S& s) { return s.get() * 2; }
        int test() { const S c(4); return c.get() + g.get() * 10 + dvoj(5) * 100 + h.x * 1000; }
    )").returnValue.asInt() == 3094);
}

TEST_CASE("constructor errors") {
    const std::string src = "struct S { int x; S(int v) : x(v) {} }; ";
    CHECK(hasCode(compileErrors(src + "int test() { S s; return 0; }"), "no_default_ctor"));
    CHECK(hasCode(compileErrors(src + "int test() { S s{}; return 0; }"), "no_default_ctor"));
    CHECK(hasCode(compileErrors(src + "int test() { std::vector<S> v(3); return 0; }"), "no_default_ctor"));
    CHECK(hasCode(compileErrors(src + "int test() { S s(1, 2); return 0; }"), "no_matching_constructor"));
    CHECK(hasCode(compileErrors(src + "int test() { S s{2.5}; return 0; }"), "narrowing_braces"));
    CHECK(runOk(src + "int test() { S s(2.5); return s.x; }").returnValue.asInt() == 2);
    CHECK(hasCode(compileErrors("struct S { int x; S() : y(1) {} }; int test() { return 0; }"), "unknown_member"));
    CHECK(hasCode(compileErrors("struct S { int x; S() : x(1), x(2) {} }; int test() { return 0; }"), "duplicate_init"));
    CHECK(hasCode(compileErrors("struct S { const int x; S() {} }; int test() { return 0; }"), "const_member_uninit"));
    CHECK(hasCode(compileErrors("class C { C() {} }; int test() { C c; return 0; }"), "private_member"));
    CHECK(hasCode(compileErrors("struct S { S(int) {} int S2; }; S::S(int) {} int test() { return 0; }"), "duplicate_function"));
    CHECK(hasCode(compileErrors("struct S { int x; S(int v); }; int test() { S s(1); return s.x; }"), "undefined_function"));
    CHECK(runOk("struct S { int x; S(int v); }; S::S(int v) : x(v * 2) {} int test() { S s(4); return s.x; }")
              .returnValue.asInt() == 8);
}

} // TEST_SUITE
