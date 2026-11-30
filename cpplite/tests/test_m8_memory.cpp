// M8 Region 6 (Propast Ukazatelů): test runner hlídá úniky paměti, když to quest chce (no_leaks).
#include "helpers.hpp"

using namespace test;

TEST_SUITE("test runner: memory leaks") {

TEST_CASE("leak fails a test only with noLeaks") {
    auto p = compileOk("int f(int k) { int* x = new int(k); if (k > 10) return 0; int r = *x + 1; delete x; return r; }");
    MockHost host;
    std::vector<TestCase> tests = {
        {{Value::fromInt(3)}, Value::fromInt(4), "", true, ""},
        {{Value::fromInt(20)}, Value::fromInt(0), "", false, "velké k"},
    };
    auto loose = runTests(p, "f", tests, {}, host);
    CHECK(loose.passed);
    TestConstraints c;
    c.noLeaks = true;
    auto strict = runTests(p, "f", tests, c, host);
    CHECK_FALSE(strict.passed);
    CHECK(strict.results[0].passed);
    CHECK_FALSE(strict.results[1].passed);
    CHECK(strict.results[1].error == RuntimeErrorKind::MemoryLeak);
    CHECK(strict.results[1].message.find("únik paměti") != std::string::npos);
}

TEST_CASE("unique_ptr and delete[] leave no leaks") {
    auto p = compileOk(
        "int f(int k) {\n"
        "    std::unique_ptr<int> x = std::make_unique<int>(k);\n"
        "    if (k > 10) return 0;\n"
        "    int* a = new int[3]{1, 2, 3};\n"
        "    int s = a[0] + a[2] + *x;\n"
        "    delete[] a;\n"
        "    return s;\n"
        "}\n");
    MockHost host;
    TestConstraints c;
    c.noLeaks = true;
    auto r = runTests(p, "f", {{{Value::fromInt(3)}, Value::fromInt(7), "", true, ""}, {{Value::fromInt(30)}, Value::fromInt(0), "", true, ""}}, c, host);
    CHECK(r.passed);
}

}
