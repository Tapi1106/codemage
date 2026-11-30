// M7a část 4: pole, std::vector, range-for, indexování std::string (DESIGN_ONBOARDING §14.2, Region 5).
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7a: arrays") {

TEST_CASE("declare, index, assign, sum") {
    CHECK(runOk("int test() { int a[5] = {1, 2, 3, 4, 5}; a[0] = 10; int s = 0; for (int i = 0; i < 5; i++) s += a[i]; return s; }")
              .returnValue.asInt() == 24);
}

TEST_CASE("size from initializer and zero fill") {
    CHECK(runOk("int test() { int a[] = {4, 5, 6}; int b[4] = {1}; return a[2] * 10 + b[3]; }").returnValue.asInt() == 60);
}

TEST_CASE("2D array") {
    CHECK(runOk("int test() { int m[2][3] = {{1, 2, 3}, {4, 5, 6}}; m[1][2] = 60; return m[0][1] + m[1][2]; }").returnValue.asInt() == 62);
}

TEST_CASE("out of bounds is undefined behaviour (runtime error)") {
    auto r = runAny("int test() { int a[3] = {1, 2, 3}; return a[3]; }");
    CHECK(r.error == RuntimeErrorKind::Segfault);
    REQUIRE(!r.errors.empty());
    CHECK(r.errors[0].message.find("mimo pole") != std::string::npos);
    CHECK(runAny("int test() { int a[3] = {}; int i = -1; return a[i]; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("array size must be a constant") {
    CHECK(!compileErrors("int test() { int n = 3; int a[n]; return 0; }").empty());
    CHECK(runOk("int test() { const int N = 3; int a[N] = {1, 1, 1}; return a[2]; }").returnValue.asInt() == 1);
}

TEST_CASE("range-based for over an array, by value and by reference") {
    CHECK(runOk("int test() { int a[] = {1, 2, 3}; int s = 0; for (int x : a) s += x; return s; }").returnValue.asInt() == 6);
    CHECK(runOk("int test() { int a[] = {1, 2, 3}; for (int& x : a) x *= 2; return a[0] + a[1] + a[2]; }").returnValue.asInt() == 12);
    CHECK(runOk("int test() { int a[] = {1, 2, 3}; for (int x : a) x = 0; return a[0]; }").returnValue.asInt() == 1);
}

TEST_CASE("arrays need phase 5") {
    CHECK(hasCode(compileErrors("int test() { int a[3]; return 0; }", FeatureFlags::forPhase(4)), "feature_locked.arrays"));
}

} // TEST_SUITE

TEST_SUITE("M7a: std::vector") {

TEST_CASE("push_back, size, index, back, pop_back") {
    const char* src = R"(
        int test() {
            std::vector<int> v;
            v.push_back(3);
            v.push_back(4);
            v.push_back(5);
            v[0] = 30;
            int last = v.back();
            v.pop_back();
            return v.size() * 1000 + v[0] + v[1] + last * 100;
        })";
    CHECK(runOk(src).returnValue.asInt() == 2534);
}

TEST_CASE("initializer list, count constructor, empty, clear, front, at") {
    CHECK(runOk("int test() { std::vector<int> v = {7, 8, 9}; return v.front() + v.at(2); }").returnValue.asInt() == 16);
    CHECK(runOk("int test() { std::vector<int> v(4, 2); int s = 0; for (int x : v) s += x; return s; }").returnValue.asInt() == 8);
    CHECK(runOk("bool test() { std::vector<int> v = {1}; v.clear(); return v.empty(); }").returnValue.asBool());
    CHECK(runOk("int test() { std::vector<double> v(3); v.resize(5); return v.size(); }").returnValue.asInt() == 5);
}

TEST_CASE("using namespace std and range-for by reference") {
    CHECK(runOk("using namespace std;\nint test() { vector<int> v = {1, 2, 3}; for (int& x : v) x += 10; return v[2]; }")
              .returnValue.asInt() == 13);
}

TEST_CASE("index out of range is UB, at() reports it clearly") {
    CHECK(runAny("int test() { std::vector<int> v = {1}; return v[5]; }").error == RuntimeErrorKind::Segfault);
    auto r = runAny("int test() { std::vector<int> v = {1}; return v.at(5); }");
    CHECK(r.error == RuntimeErrorKind::UncaughtException);   // D-059: at() vyhodí std::out_of_range
    CHECK(r.errors[0].message.find("at") != std::string::npos);
    CHECK(runAny("int test() { std::vector<int> v; v.pop_back(); return 0; }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("vector passed by reference and by value") {
    const char* src = R"(
        void pridej(std::vector<int>& v) { v.push_back(1); }
        int soucet(std::vector<int> v) { int s = 0; for (int x : v) s += x; v.clear(); return s; }
        int test() { std::vector<int> v = {5}; pridej(v); pridej(v); return soucet(v) * 10 + v.size(); })";
    CHECK(runOk(src).returnValue.asInt() == 73);
}

TEST_CASE("vector of vectors (2D)") {
    CHECK(runOk("int test() { std::vector<std::vector<int>> m = {{1, 2}, {3, 4}}; m[1].push_back(5); return m[1][2] + m.size(); }")
              .returnValue.asInt() == 7);
}

TEST_CASE("returning a vector") {
    CHECK(runOk("std::vector<int> tri() { return {1, 2, 3}; } int test() { std::vector<int> v = tri(); return v[1]; }")
              .returnValue.asInt() == 2);
}

TEST_CASE("mutating a const vector is an error") {
    CHECK(!compileErrors("int test() { const std::vector<int> v = {1}; v.push_back(2); return 0; }").empty());
}

TEST_CASE("unknown method lists the available ones") {
    auto e = compileErrors("int test() { std::vector<int> v; v.add(1); return 0; }");
    REQUIRE(!e.empty());
    CHECK(e[0].code == "unknown_member");
    CHECK(e[0].hint.find("push_back") != std::string::npos);
}

} // TEST_SUITE

TEST_SUITE("M7a: std::string indexing") {

TEST_CASE("size, index and range-for over characters") {
    const char* src = R"(
        int test() {
            std::string s = "abc";
            s[0] = 'x';
            int n = 0;
            for (char c : s) if (c != 'b') n++;
            return s.size() * 10 + n + (s[0] == 'x' ? 100 : 0);
        })";
    CHECK(runOk(src).returnValue.asInt() == 132);
}

} // TEST_SUITE

TEST_SUITE("M7a: std::string methods") {

TEST_CASE("+=, +, substr, find, npos") {
    const char* src = R"(
        int test() {
            std::string s = "kouzlo";
            s += " ohne";
            s += 'm';
            std::string t = s.substr(0, 6) + "!";
            int a = s.find("ohne");
            int b = s.find("led") == std::string::npos ? 1 : 0;
            print(s);
            print(t);
            return a * 10 + b;
        })";
    auto r = runOk(src);
    CHECK(r.output == "kouzlo ohnem\nkouzlo!\n");
    CHECK(r.returnValue.asInt() == 71);
}

TEST_CASE("substr past the end is an error (C++ throws out_of_range)") {
    CHECK(runAny("int test() { std::string s = \"ab\"; std::string t = s.substr(5); return 0; }").error == RuntimeErrorKind::Segfault);
    CHECK(runOk("int test() { std::string s = \"abc\"; return s.substr(1).size(); }").returnValue.asInt() == 2);
}

TEST_CASE("std::to_string and comparison") {
    CHECK(runOk("bool test() { std::string s = \"hp: \" + std::to_string(42); return s == \"hp: 42\"; }").returnValue.asBool());
}

} // TEST_SUITE

TEST_SUITE("M7a: iterators") {

TEST_CASE("begin/end loop with dereference") {
    CHECK(runOk("int test() { std::vector<int> v = {1, 2, 3}; int s = 0; for (auto it = v.begin(); it != v.end(); ++it) s += *it; return s; }")
              .returnValue.asInt() == 6);
}

TEST_CASE("write through an iterator, distance") {
    CHECK(runOk("int test() { std::vector<int> v = {1, 2, 3}; auto it = v.begin() + 1; *it = 20; return v[1] + (v.end() - v.begin()); }")
              .returnValue.asInt() == 23);
}

TEST_CASE("erase and insert") {
    const char* src = R"(
        int test() {
            std::vector<int> v = {1, 2, 3, 4};
            v.erase(v.begin() + 1);          // 1 3 4
            v.insert(v.begin(), 9);          // 9 1 3 4
            v.insert(v.end(), 5);            // 9 1 3 4 5
            int s = 0;
            for (int x : v) s = s * 10 + x;
            return s;
        })";
    CHECK(runOk(src).returnValue.asInt() == 91345);
}

TEST_CASE("dereferencing end() is undefined behaviour") {
    CHECK(runAny("int test() { std::vector<int> v = {1}; return *v.end(); }").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("iterators need phase 5, not pointers") {
    std::vector<Diagnostic> d;
    CHECK(Program::compile("int test() { std::vector<int> v = {1}; return *v.begin(); }", FeatureFlags::forPhase(5), d).ok());
}

} // TEST_SUITE

TEST_SUITE("M7a: std::array") {

TEST_CASE("fixed size, size(), at(), range-for, copy by value") {
    const char* src = R"(
        int soucet(std::array<int, 3> a) { int s = 0; for (int x : a) s += x; a[0] = 100; return s; }
        int test() {
            std::array<int, 3> a = {1, 2, 3};
            a.at(2) == 3 ? a[2] = 30 : a[2] = 0;
            return soucet(a) * 10 + a.size() + a[0];
        })";
    CHECK(runOk(src).returnValue.asInt() == 334);
}

TEST_CASE("std::array cannot grow") {
    auto e = compileErrors("int test() { std::array<int, 2> a = {1, 2}; a.push_back(3); return 0; }");
    REQUIRE(!e.empty());
    CHECK(e[0].code == "unknown_member");
}

TEST_CASE("std::array size must be a constant") {
    CHECK(!compileErrors("int test() { int n = 2; std::array<int, n> a; return 0; }").empty());
}

} // TEST_SUITE

TEST_CASE("string s[s.size()] reads the terminating '\\0' (C++11), one further is UB") {
    CHECK(runAny("int test() { std::string s = \"oko\"; return s[s.size()] == '\\0' ? 1 : 0; }").returnValue.asInt() == 1);
    CHECK(runAny("int test() { std::string s = \"\"; return s[0] == '\\0' ? 7 : 0; }").returnValue.asInt() == 7);
    CHECK(runAny("int test() { std::string s = \"oko\"; return s[4]; }").error == RuntimeErrorKind::Segfault);
}
