// M7b: nevirtuální metody, implicitní objekt a přístup.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: member functions") {

TEST_CASE("non-const methods mutate the original object through dot and arrow") {
    CHECK(runOk(R"(
        class Pocitadlo {
            int stav = 0;
            void zvys(int oKolik) { this->stav += oKolik; }
        public:
            void pridej(int stav) { zvys(stav); }
            int hodnota() const { return this->stav; }
        };
        int test() {
            Pocitadlo a{};
            a.pridej(3);
            Pocitadlo* p = &a;
            p->pridej(5);
            return a.hodnota();
        }
    )").returnValue.asInt() == 8);
}

TEST_CASE("access and const checks apply to both receiver and implicit fields") {
    CHECK(hasCode(compileErrors("class C { int f() { return 0; } }; int test() { C c{}; return c.f(); }"), "private_member"));
    CHECK(hasCode(compileErrors("struct C { int x; void set() const { x = 1; } }; int test() { return 0; }"), "assign_const"));
    CHECK(hasCode(compileErrors("struct C { int x; void set() const { int& r = x; r = 1; } }; int test() { return 0; }"), "ref_to_const"));
    CHECK(hasCode(compileErrors("struct C { int x; void set() const { this->x = 1; } }; int test() { return 0; }"), "assign_const"));
    CHECK(hasCode(compileErrors("struct C { void set() {} }; int test() { const C c{}; c.set(); return 0; }"), "const_method"));
    CHECK(hasCode(compileErrors("int test() { return this == nullptr; }"), "this_outside_member"));
    CHECK(hasCode(compileErrors("struct C {}; int test() { const C c{}; C& alias = c; return 0; }"), "ref_to_const"));
}

TEST_CASE("methods share parameter rules and may call another instance") {
    CHECK(runOk(R"(
        struct Zdroj {
            int stav;
            void predej(Zdroj& cil, int kolik = 2) { cil.stav += kolik; stav -= kolik; }
            int precti() const { return stav; }
        };
        int test() {
            Zdroj a{5}, b{3};
            a.predej(b);
            return a.precti() * 100 + b.precti() * 10 + Zdroj{1}.precti();
        }
    )").returnValue.asInt() == 351);
}

TEST_CASE("a private member can be read from another instance inside the class") {
    CHECK(runOk(R"(
        class C {
            int hodnota = 3;
        public:
            int porovnej(const C& druha) const { return hodnota + druha.hodnota; }
        };
        int test() { const C a{}, b{}; return a.porovnej(b); }
    )").returnValue.asInt() == 6);
    CHECK(runOk(R"(
        struct C {
            int x;
            int pozoruj(const C& ovsem, C& stejny) { stejny.x = 7; return ovsem.x; }
        };
        int test() { C a{0}; return a.pozoruj(a, a); }
    )").returnValue.asInt() == 7);
}

TEST_CASE("method overloads prefer a mutable receiver and enforce const on a const one") {
    CHECK(runOk(R"(
        struct C {
            int f(int n) { return n; }
            int f(int n) const { return n + 4; }
            int f(double n) { return static_cast<int>(n) + 8; }
        };
        int test() { C a{}; const C b{}; return a.f(1) + b.f(2) + a.f(3.5); }
    )").returnValue.asInt() == 18);
    CHECK(runOk(R"(
        struct C { int f(int& n) { return n; } int f(const int& n) { return n + 2; } };
        int test() { C c{}; int n = 3; const int k = 4; return c.f(n) + c.f(k); }
    )").returnValue.asInt() == 9);
    CHECK(hasCode(compileErrors(R"(
        struct C { int f(double n) { return 1; } int f(int n) const { return 2; } };
        int test() { C c{}; return c.f(1); }
    )"), "ambiguous_call"));
}

TEST_CASE("recursive method reaches interpreter depth limit") {
    CHECK(runAny("struct C { int f(int n) { return f(n + 1); } }; int test() { C c{}; return c.f(0); }")
          .error == RuntimeErrorKind::DepthLimit);
}

TEST_CASE("null receiver fails before running a method") {
    CHECK(runAny("struct C { int f() { return 3; } }; int test() { C* p = nullptr; return p->f(); }")
          .error == RuntimeErrorKind::Segfault);
}

} // TEST_SUITE
