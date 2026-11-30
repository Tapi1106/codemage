// M7b: std::optional, std::nullopt, explicit operator bool.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: optional") {

TEST_CASE("std::optional holds a value or nothing") {
    CHECK(runOk(R"CPP(
std::optional<int> najdi(const std::vector<int>& v, int x) {
    for (int i = 0; i < static_cast<int>(v.size()); ++i)
        if (v[i] == x) return i;
    return std::nullopt;
}
std::optional<std::string> jmeno(int id) { if (id == 1) return "Ada"; return {}; }
int t1() {
    std::vector<int> v{4, 8, 15};
    int r = 0;
    auto a = najdi(v, 8);
    if (a) r += *a * 10;                       // 10
    auto b = najdi(v, 99);
    if (!b) r += 100;
    r += b.value_or(7) * 1000;                 // 7000
    if (a.has_value() && !b.has_value()) r += 10000;
    std::optional<int> c;
    c = 5;
    r += c.value() * 100000;
    c.reset();
    try { c.value(); } catch (const std::bad_optional_access& e) { r += 1000000; }
    auto j = jmeno(1);
    r += (*j).size() * 10000000 + (jmeno(2) ? 1 : 0);
    return r;
}
)CPP", "t1").returnValue.asInt() == 31517110);
}

TEST_CASE("explicit operator bool works only in conditions") {
    CHECK(runOk("struct S { int v; explicit operator bool() const { return v > 0; } }; int test() { S a{1}, b{0}; return (a ? 1 : 0) + (!b ? 10 : 0) + ((a && !b) ? 100 : 0); }")
              .returnValue.asInt() == 111);
    CHECK(hasCode(compileErrors("struct S { int v; explicit operator bool() const { return v > 0; } }; int test() { S a{1}; bool b = a; return b; }"),
                  "type_mismatch"));
}

} // TEST_SUITE
