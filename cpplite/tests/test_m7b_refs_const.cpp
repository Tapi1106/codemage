// M7b: vracení referencí a const správnost ukazatelů (const T*, T* const, ukazatel na const objekt).
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: returning references and const pointers") {

TEST_CASE("functions and methods may return references") {
    CHECK(runOk(R"(
        int& prvni(std::vector<int>& v) { return v[0]; }
        int test() { std::vector<int> v = {1, 2}; prvni(v) = 7; prvni(v) += 1; int& r = prvni(v); r *= 2; return v[0]; }
    )").returnValue.asInt() == 16);
    CHECK(runOk(R"(
        struct S { int x; S& inc() { ++x; return *this; } int& ref() { return x; } };
        int test() { S s{1}; s.inc().inc().inc(); s.ref() = s.ref() * 10; return s.x; }
    )").returnValue.asInt() == 40);
    CHECK(runOk(R"(
        struct Batoh { std::vector<int> veci; const std::vector<int>& obsah() const { return veci; } };
        int test() { Batoh b{{1, 2, 3}}; const std::vector<int>& o = b.obsah(); b.veci.push_back(4); return o.size(); }
    )").returnValue.asInt() == 4);
    CHECK(runOk(R"(
        int g = 3;
        const int& vrat() { return g; }
        int test() { int kopie = vrat(); g = 5; return kopie * 10 + vrat(); }
    )").returnValue.asInt() == 35);
}

TEST_CASE("reference return rules") {
    CHECK(hasCode(compileErrors("int& f() { return 5; } int test() { return 0; }"), "return_ref_needs_lvalue"));
    CHECK(hasCode(compileErrors("const int k = 1; int& f() { return k; } int test() { return 0; }"), "ref_to_const"));
    CHECK(hasCode(compileErrors("double d = 1; int& f() { return d; } int test() { return 0; }"), "type_mismatch"));
    CHECK(hasCode(compileErrors("int g = 1; const int& f() { return g; } int test() { f() = 2; return 0; }"), "assign_const"));
    CHECK(hasCode(compileWarnings("int& f() { int x = 1; return x; } int test() { return 0; }"), "return_local_ref"));
    // reference na zaniklou lokální proměnnou: použití je nedefinované chování
    CHECK(runAny("int& f() { int x = 1; return x; } int test() { int& r = f(); return r; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("pointer to const forbids writes but the pointer itself may move") {
    CHECK(runOk("int test() { int x = 1, y = 2; const int* p = &x; p = &y; return *p; }").returnValue.asInt() == 2);
    CHECK(hasCode(compileErrors("int test() { int x = 1; const int* p = &x; *p = 2; return x; }"), "assign_const"));
    CHECK(hasCode(compileErrors("int test() { int x = 1, y = 2; int* const p = &x; p = &y; return 0; }"), "assign_const"));
    CHECK(runOk("int test() { int x = 1; int* const p = &x; *p = 3; return x; }").returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("int test() { int x = 1; const int* p = &x; int* q = p; return *q; }"), "type_mismatch"));
    CHECK(hasCode(compileErrors("int test() { const int x = 1; int* p = &x; return *p; }"), "type_mismatch"));
    CHECK(runOk("int test() { const int x = 4; const int* p = &x; return *p; }").returnValue.asInt() == 4);
    CHECK(runOk("int test() { int a[3] = {1, 2, 3}; const int* p = a; return p[2] + *(p + 1); }").returnValue.asInt() == 5);
    CHECK(hasCode(compileErrors("int test() { int a[3] = {1, 2, 3}; const int* p = a; p[0] = 4; return 0; }"), "assign_const"));
    CHECK(runOk("int f(const int* p) { return *p; } int test() { int x = 6; int* q = &x; return f(q) + f(&x); }")
              .returnValue.asInt() == 12);
    CHECK(runOk("int test() { int x = 1; const int* p = &x; int* q = &x; return p == q; }").returnValue.asInt() == 1);
}

TEST_CASE("pointers to const user objects") {
    const std::string src = "struct S { int x; int get() const { return x; } void set(int v) { x = v; } }; ";
    CHECK(runOk(src + "int test() { S s{3}; const S* p = &s; return p->get() + p->x; }").returnValue.asInt() == 6);
    CHECK(hasCode(compileErrors(src + "int test() { S s{3}; const S* p = &s; p->x = 1; return 0; }"), "assign_const"));
    CHECK(hasCode(compileErrors(src + "int test() { S s{3}; const S* p = &s; p->set(1); return 0; }"), "const_method"));
    CHECK(hasCode(compileErrors(src + "int test() { const S s{3}; S* p = &s; return 0; }"), "type_mismatch"));
    CHECK(runOk(src + "int test() { const S s{3}; const S* p = &s; return (*p).get(); }").returnValue.asInt() == 3);
    CHECK(runOk(R"(
        struct S { int x; const S* ja() const { return this; } bool stejny(const S* o) const { return this == o; } };
        int test() { S s{1}; return s.stejny(s.ja()); }
    )").returnValue.asInt() == 1);
}

} // TEST_SUITE
