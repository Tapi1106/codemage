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
