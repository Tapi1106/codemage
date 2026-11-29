// M7a část 6: ukazatele, nullptr, halda new/delete, životnost (DESIGN_ONBOARDING §14.2, Region 6).
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7a: pointers") {

TEST_CASE("address-of, dereference, write through a pointer") {
    CHECK(runOk("int test() { int x = 5; int* p = &x; *p = 7; return x; }").returnValue.asInt() == 7);
}

TEST_CASE("nullptr dereference is a segfault") {
    auto r = runAny("int test() { int* p = nullptr; return *p; }");
    CHECK(r.error == RuntimeErrorKind::Segfault);
    CHECK(r.errors[0].message.find("nullptr") != std::string::npos);
}

TEST_CASE("pointer arithmetic over an array") {
    CHECK(runOk("int test() { int a[3] = {1, 2, 3}; int* p = &a[0]; p++; return *(p + 1) * 10 + *p; }").returnValue.asInt() == 32);
    CHECK(runAny("int test() { int a[3] = {1, 2, 3}; int* p = &a[0]; return *(p + 3); }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("pointer to a local that died is dangling") {
    CHECK(runAny("int* f() { int x = 1; return &x; } int test() { return *f(); }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("pointers need phase 6") {
    CHECK(hasCode(compileErrors("int test() { int x = 1; int* p = &x; return 0; }", FeatureFlags::forPhase(5)), "feature_locked.pointers"));
}

} // TEST_SUITE

TEST_SUITE("M7a: heap new/delete") {

TEST_CASE("new and delete a single value") {
    auto r = runOk("int test() { int* p = new int(5); *p += 1; int v = *p; delete p; return v; }");
    CHECK(r.returnValue.asInt() == 6);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("forgotten delete is a memory leak") {
    auto r = runOk("int test() { int* p = new int(1); return *p; }");
    CHECK(r.leakedBlocks == 1);
}

TEST_CASE("use after delete and double delete") {
    CHECK(runAny("int test() { int* p = new int(1); delete p; return *p; }").error == RuntimeErrorKind::Segfault);
    CHECK(runAny("int test() { int* p = new int(1); delete p; delete p; return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("deleting nullptr does nothing (C++ rule)") {
    CHECK(runOk("int test() { int* p = nullptr; delete p; return 1; }").returnValue.asInt() == 1);
}

TEST_CASE("new[] and delete[], indexing through a pointer") {
    auto r = runOk("int test() { int n = 3; int* a = new int[n]; a[0] = 1; a[2] = 5; int s = a[0] + a[2]; delete[] a; return s; }");
    CHECK(r.returnValue.asInt() == 6);
    CHECK(r.leakedBlocks == 0);
    CHECK(runAny("int test() { int* a = new int[2]; a[2] = 1; delete[] a; return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("delete vs delete[] mismatch is undefined behaviour") {
    CHECK(runAny("int test() { int* a = new int[2]; delete a; return 0; }").error == RuntimeErrorKind::Segfault);
    CHECK(runAny("int test() { int* a = new int(2); delete[] a; return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("deleting a stack address is an error") {
    CHECK(runAny("int test() { int x = 1; int* p = &x; delete p; return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("new int without initializer is uninitialized") {
    CHECK(runAny("int test() { int* p = new int; int v = *p; delete p; return v; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runOk("int test() { int* p = new int(); int v = *p; delete p; return v; }").returnValue.asInt() == 0);
}

} // TEST_SUITE

TEST_SUITE("M7a: smart pointers (RAII)") {

TEST_CASE("unique_ptr frees its memory at the end of the scope") {
    auto r = runOk("int test() { int v = 0; { std::unique_ptr<int> p = std::make_unique<int>(5); *p += 1; v = *p; } return v; }");
    CHECK(r.returnValue.asInt() == 6);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("unique_ptr cannot be copied, std::move transfers ownership") {
    auto e = compileErrors("int test() { std::unique_ptr<int> p = std::make_unique<int>(1); std::unique_ptr<int> q = p; return 0; }");
    REQUIRE(!e.empty());
    CHECK(e[0].code == "unique_copy");
    CHECK(e[0].hint.find("std::move") != std::string::npos);
    auto r = runOk(R"(
        int test() {
            std::unique_ptr<int> p = std::make_unique<int>(7);
            std::unique_ptr<int> q = std::move(p);
            return (p == nullptr ? 100 : 0) + *q;
        })");
    CHECK(r.returnValue.asInt() == 107);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("dereferencing a moved-from unique_ptr is a segfault") {
    CHECK(runAny("int test() { auto p = std::make_unique<int>(1); auto q = std::move(p); return *p; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("returning and passing unique_ptr") {
    const char* src = R"(
        std::unique_ptr<int> vyrob(int x) { auto p = std::make_unique<int>(x); return p; }
        int precti(const std::unique_ptr<int>& p) { return *p; }
        int spotrebuj(std::unique_ptr<int> p) { return *p * 2; }
        int test() {
            std::unique_ptr<int> a = vyrob(4);
            int x = precti(a);
            int y = spotrebuj(std::move(a));
            vyrob(9);                       // dočasný – hned se uvolní
            return x * 10 + y;
        })";
    auto r = runOk(src);
    CHECK(r.returnValue.asInt() == 48);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("reset, get, bool conversion") {
    auto r = runOk(R"(
        int test() {
            auto p = std::make_unique<int>(3);
            int* raw = p.get();
            int a = *raw;
            p.reset();
            int b = p ? 1 : 0;
            p = std::make_unique<int>(8);
            return a * 100 + b * 10 + *p;
        })");
    CHECK(r.returnValue.asInt() == 308);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("shared_ptr counts owners and frees with the last one") {
    auto r = runOk(R"(
        int test() {
            std::shared_ptr<int> a = std::make_shared<int>(5);
            int c1 = a.use_count();
            int c2 = 0;
            {
                std::shared_ptr<int> b = a;
                *b = 6;
                c2 = a.use_count();
            }
            return c1 * 100 + c2 * 10 + *a + (a.use_count() == 1 ? 1000 : 0);
        })");
    CHECK(r.returnValue.asInt() == 1126);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("vector of unique_ptr owns its elements") {
    auto r = runOk(R"(
        int test() {
            std::vector<std::unique_ptr<int>> v;
            v.push_back(std::make_unique<int>(1));
            auto p = std::make_unique<int>(2);
            v.push_back(std::move(p));
            int s = *v[0] + *v[1];
            v.pop_back();
            return s;
        })");
    CHECK(r.returnValue.asInt() == 3);
    CHECK(r.leakedBlocks == 0);
}

TEST_CASE("delete on memory owned by a smart pointer is an error") {
    CHECK(runAny("int test() { auto p = std::make_unique<int>(1); delete p.get(); return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("smart pointers need phase 6") {
    CHECK(!compileErrors("int test() { auto p = std::make_unique<int>(1); return 0; }", FeatureFlags::forPhase(5)).empty());
}

} // TEST_SUITE
