// M7b: metody definované mimo třídu, sizeof, -> u chytrých ukazatelů na vlastní typ, new T[n]{…}.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: out-of-class methods, sizeof, smart pointers") {

TEST_CASE("methods may be declared in the class and defined outside") {
    CHECK(runOk(R"(
        class Pocitadlo {
            int stav = 0;
        public:
            void pridej(int kolik = 1);
            int hodnota() const;
        };
        void Pocitadlo::pridej(int n) { stav += n; }
        int Pocitadlo::hodnota() const { return stav; }
        int test() { Pocitadlo p; p.pridej(); p.pridej(4); return p.hodnota(); }
    )").returnValue.asInt() == 5);
    CHECK(runOk(R"(
        struct S { int x; S& inc(); };
        S& S::inc() { ++x; return *this; }
        int test() { S s{1}; s.inc().inc(); return s.x; }
    )").returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("struct S { void f(); }; void S::g() {} int test() { return 0; }"), "no_member_decl"));
    CHECK(hasCode(compileErrors("struct S { int f() const; }; int S::f() { return 1; } int test() { return 0; }"),
                  "no_member_decl"));
    CHECK(hasCode(compileErrors("struct S { void f(); }; int test() { S s; s.f(); return 0; }"), "undefined_function"));
    CHECK(hasCode(compileErrors("struct S { void f() {} }; void S::f() {} int test() { return 0; }"), "duplicate_function"));
    CHECK(hasCode(compileErrors("struct S { void f(int a = 1); }; void S::f(int a = 1) {} int test() { return 0; }"),
                  "default_arg_redefined"));
    CHECK(hasCode(compileErrors("void T::f() {} int test() { return 0; }"), "unknown_type"));
    // deklarace bez definice nevadí, dokud se metoda nevolá (jako v C++)
    CHECK(runOk("struct S { int x; void nikdy(); }; int test() { S s{2}; return s.x; }").returnValue.asInt() == 2);
}

TEST_CASE("sizeof follows a typical 64-bit platform") {
    CHECK(evalInt("sizeof(int)") == 4);
    CHECK(evalInt("sizeof(char) + sizeof(bool)") == 2);
    CHECK(evalInt("sizeof(double) + sizeof(long long)") == 16);
    CHECK(evalInt("sizeof(int*)") == 8);
    CHECK(runOk("int test() { int a[10]; return sizeof(a) / sizeof(a[0]); }").returnValue.asInt() == 10);
    CHECK(runOk("struct S { char c; int i; char d; }; int test() { return sizeof(S); }").returnValue.asInt() == 12);
    CHECK(runOk("struct S { char c; double d; }; int test() { S s{}; return sizeof s; }").returnValue.asInt() == 16);
    CHECK(runOk("struct E {}; int test() { return sizeof(E); }").returnValue.asInt() == 1);
    CHECK(runOk("struct S { int a; }; int test() { return sizeof(S*); }").returnValue.asInt() == 8);
    CHECK(runOk("int test() { std::array<int, 5> a{}; return sizeof(a); }").returnValue.asInt() == 20);
    // sizeof výraz nevyhodnotí
    CHECK(runOk("int test() { int i = 0; int s = sizeof(i++); return i * 10 + s; }").returnValue.asInt() == 4);
}

TEST_CASE("arrow works on smart pointers to user types") {
    CHECK(runOk(R"(
        struct Draka { int hp = 10; void zran(int n) { hp -= n; } int zivot() const { return hp; } };
        int test() {
            std::unique_ptr<Draka> d = std::make_unique<Draka>();
            d->zran(3);
            d->hp -= 1;
            std::shared_ptr<Draka> s = std::make_shared<Draka>();
            std::shared_ptr<Draka> t = s;
            t->zran(5);
            return d->zivot() * 10 + s->hp;
        }
    )").returnValue.asInt() == 65);
    CHECK(runOk(R"(
        int test() { auto v = std::make_unique<std::vector<int>>(); v->push_back(4); v->push_back(5); return v->size(); }
    )").returnValue.asInt() == 2);
    CHECK(runAny("struct S { int x; }; int test() { std::unique_ptr<S> p; return p->x; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("new T[n] with an initializer list") {
    CHECK(runOk("int test() { int* a = new int[4]{1, 2}; int r = a[1] * 10 + a[3]; delete[] a; return r; }")
              .returnValue.asInt() == 20);
    CHECK(runOk(R"(
        struct S { int x = 7; };
        int test() { S* a = new S[3]{{1}, {2}}; int r = a[0].x + a[1].x + a[2].x; delete[] a; return r; }
    )").returnValue.asInt() == 10);
    CHECK(hasCode(compileErrors("int test() { int* a = new int[2]{1, 2, 3}; delete[] a; return 0; }"), "too_many_init"));
    CHECK(runAny("int test() { int* a = new int[2]; int r = a[1]; delete[] a; return r; }").error ==
          RuntimeErrorKind::Uninitialized);
}

} // TEST_SUITE
