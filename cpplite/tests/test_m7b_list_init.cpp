// M7b oprava: přímá inicializace seznamem (T x{…}) a zužující konverze ve {} podle C++17.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: list initialization") {

TEST_CASE("direct-list-initialized vector lists elements") {
    CHECK(runOk("int test() { std::vector<int> v{1, 2}; return v.size() * 10 + v[1]; }").returnValue.asInt() == 22);
    CHECK(runOk("int test() { std::vector<int> v{5}; return v.size() * 10 + v[0]; }").returnValue.asInt() == 15);
    CHECK(runOk("int test() { std::vector<int> v{3, 7}; return v.size() * 10 + v[1]; }").returnValue.asInt() == 27);
    CHECK(runOk("int test() { std::vector<int> v(3, 7); return v.size() * 10 + v[2]; }").returnValue.asInt() == 37);
    CHECK(runOk("int test() { std::vector<int> v(5); return v.size(); }").returnValue.asInt() == 5);
    CHECK(runOk("int test() { std::vector<int> v{}; return v.size(); }").returnValue.asInt() == 0);
    CHECK(runOk("int test() { std::vector<double> v{1, 2.5}; return v.size() * 10 + static_cast<int>(v[1] * 2); }")
              .returnValue.asInt() == 25);
    CHECK(runOk(R"(
        int test() { std::vector<std::string> v{"a", "bc"}; return v.size() * 10 + v[1].size(); }
    )").returnValue.asInt() == 22);
    CHECK(runOk(R"(
        int test() { std::vector<std::vector<int>> v{{1, 2}, {3}}; return v[0][1] * 10 + v[1][0]; }
    )").returnValue.asInt() == 23);
}

TEST_CASE("vector of user structs initialized with braces") {
    const std::string src = "struct S { int x; int y = 4; }; ";
    CHECK(runOk(src + "int test() { std::vector<S> v{{1}, {2}}; return v.size() * 100 + v[1].x * 10 + v[0].y; }")
              .returnValue.asInt() == 224);
    CHECK(runOk(src + "int test() { std::vector<S> v{{1}, {2}, {3}}; return v.size(); }").returnValue.asInt() == 3);
    CHECK(runOk(src + R"(
        int test() {
            std::vector<S> v{{1}, {2}};
            for (auto& s : v) s.x *= 10;
            int t = 0;
            for (const S& s : v) t += s.x;
            return t;
        }
    )").returnValue.asInt() == 30);
    CHECK(runOk(src + "int test() { std::vector<S> v = {{1, 2}}; v.push_back({3}); return v[1].y; }")
              .returnValue.asInt() == 4);
}

TEST_CASE("temporaries and heap objects use the same list rules") {
    CHECK(runOk("int test() { return std::vector<int>{1, 2, 3}.size(); }").returnValue.asInt() == 3);
    CHECK(runOk("int test() { return std::vector<int>{4}[0]; }").returnValue.asInt() == 4);
    CHECK(runOk(R"(
        int test() { std::vector<int>* p = new std::vector<int>{1, 2}; int n = p->size(); delete p; return n; }
    )").returnValue.asInt() == 2);
}

TEST_CASE("arrays and std::array accept direct-list-initialization") {
    CHECK(runOk("int test() { int a[3]{1, 2, 3}; return a[2]; }").returnValue.asInt() == 3);
    CHECK(runOk("int test() { int a[3]{1}; return a[0] * 10 + a[2]; }").returnValue.asInt() == 10);
    CHECK(runOk("int test() { std::array<int, 3> a{1, 2, 3}; return a[2]; }").returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("int test() { int a[2]{1, 2, 3}; return 0; }"), "too_many_init"));
}

TEST_CASE("narrowing conversions inside braces are compile errors") {
    CHECK(hasCode(compileErrors("int test() { int a{2.5}; return a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { int a = {2.5}; return a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { double d = 2.5; int a{d}; return a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("struct S { int a; }; int test() { S s{2.5}; return s.a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("struct S { int a; }; int test() { S s = {2.5}; return s.a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { std::vector<int> v{1, 2.5}; return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { long long big = 5; int a{big}; return a; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { unsigned u{-1}; return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { char c{300}; return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { int n = 3; double d{n}; return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { int n = 3; char c{n}; return 0; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int f(int x) { return x; } int test() { return f({2.5}); }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { return {2.5}; }"), "narrowing_braces"));
    CHECK(hasCode(compileErrors("int test() { int a = 1; a = {2.5}; return a; }"), "narrowing_braces"));
}

TEST_CASE("non-narrowing brace conversions are allowed") {
    CHECK(runOk("int test() { double d{1}; return static_cast<int>(d * 3); }").returnValue.asInt() == 3);
    CHECK(runOk("int test() { int a{'A'}; return a; }").returnValue.asInt() == 65);
    CHECK(runOk("int test() { long long l{5}; int x = 2; long long m{x}; return l + m; }").returnValue.asInt() == 7);
    CHECK(runOk("int test() { unsigned u{5}; char c{65}; return u + c; }").returnValue.asInt() == 70);
    CHECK(runOk("int test() { const int k = 66; char c{k}; return c; }").returnValue.asInt() == 66);
    CHECK(runOk("int test() { double d{2.5}; return static_cast<int>(d * 2); }").returnValue.asInt() == 5);
    CHECK(runOk("int test() { bool b{true}; int a{b}; return a; }").returnValue.asInt() == 1);
    CHECK(runOk("struct S { double x; long long y; }; int test() { int i = 3; S s{i * 1.0, i}; return s.y; }")
              .returnValue.asInt() == 3);
    // bez složených závorek zůstává jen upozornění jako v C++
    CHECK(runOk("int test() { int a = 2.5; return a; }").returnValue.asInt() == 2);
}

TEST_CASE("arrow calls container methods on the pointed-to vector or string") {
    CHECK(runOk(R"(
        int test() {
            std::vector<int> v = {1, 2};
            std::vector<int>* p = &v;
            p->push_back(3);
            return p->size() * 10 + v.size();
        }
    )").returnValue.asInt() == 33);
    CHECK(runOk("int test() { std::string s = \"abc\"; std::string* p = &s; p->push_back('d'); return p->size(); }")
              .returnValue.asInt() == 4);
    CHECK(runOk(R"(
        int test() {
            std::vector<int> v = {5, 6, 7};
            std::vector<int>* p = &v;
            int t = 0;
            for (auto it = p->begin(); it != p->end(); ++it) t += *it;
            p->erase(p->begin());
            return t * 10 + v.size();
        }
    )").returnValue.asInt() == 182);
    CHECK(runAny("int test() { std::vector<int>* p = nullptr; return p->size(); }").error == RuntimeErrorKind::Segfault);
}

} // TEST_SUITE
