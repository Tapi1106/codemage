// M7b: přetěžování operátorů (členské i volné), operator<< pro std::ostream, [] a ++.
#include "helpers.hpp"

using namespace test;

namespace {
const std::string kVec = R"CPP(
    struct V {
        int x, y;
        V operator+(const V& o) const { return {x + o.x, y + o.y}; }
        V operator-() const { return {-x, -y}; }
        V& operator+=(const V& o) { x += o.x; y += o.y; return *this; }
        bool operator==(const V& o) const { return x == o.x && y == o.y; }
        bool operator!=(const V& o) const { return !(*this == o); }
        bool operator<(const V& o) const { return x < o.x || (x == o.x && y < o.y); }
        int& operator[](int i) { return i == 0 ? x : y; }
    };
    V operator*(const V& v, int k) { return {v.x * k, v.y * k}; }
    V operator*(int k, const V& v) { return v * k; }
    std::ostream& operator<<(std::ostream& os, const V& v) { return os << "(" << v.x << ", " << v.y << ")"; }
)CPP";
} // namespace

TEST_SUITE("M7b: operator overloading") {

TEST_CASE("member and free binary operators") {
    CHECK(runOk(kVec + R"(
        int test() {
            V a{1, 2}, b{3, 4};
            V c = a + b * 2;
            V d = 3 * a;
            c += d;
            V e = -c;
            return c.x * 1000 + c.y * 10 + (e.x < 0) + (a == V{1, 2}) * 2 + (a != b) * 4;
        }
    )").returnValue.asInt() == 10167);
    CHECK(runOk(kVec + "int test() { V a{1, 2}; a[1] = 9; a[0] += 1; return a[0] * 10 + a[1]; }").returnValue.asInt() == 29);
    CHECK(runOk(kVec + "int test() { V a{1, 2}, b{1, 3}; return (a < b) * 10 + (b < a); }").returnValue.asInt() == 10);
}

TEST_CASE("operator<< prints user types with std::cout") {
    auto r = runOk(kVec + "int main() { V a{1, 2}; std::cout << \"a = \" << a << \"!\" << std::endl; return 0; }", "main");
    CHECK(r.output == "a = (1, 2)!\n");
}

TEST_CASE("increment operators and comparison of counters") {
    CHECK(runOk(R"(
        struct Pocitadlo {
            int n = 0;
            Pocitadlo& operator++() { ++n; return *this; }
            Pocitadlo operator++(int) { Pocitadlo stary = *this; ++n; return stary; }
        };
        int test() { Pocitadlo p; ++p; Pocitadlo s = p++; ++++p; return p.n * 10 + s.n; }
    )").returnValue.asInt() == 41);
}

TEST_CASE("operator errors") {
    CHECK(hasCode(compileErrors("struct S { int x; }; int test() { S a{1}, b{2}; S c = a + b; return 0; }"), "bad_operands"));
    CHECK(hasCode(compileErrors("struct S { int x; bool operator==(const S& o) { return x == o.x; } }; int test() { const S a{1}; return a == a; }"),
                  "bad_operands"));
    CHECK(hasCode(compileErrors("struct S { int x; S operator+(const S& a, const S& b); }; int test() { return 0; }"), "bad_operator"));
}

} // TEST_SUITE
