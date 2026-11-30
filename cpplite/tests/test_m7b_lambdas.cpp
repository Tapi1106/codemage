// M7b: lambdy – zachytávání hodnotou i referencí, [=]/[&]/[this], std::function, lambdy v šablonách a kontejnerech.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: lambdas") {

const std::string kLambdy = R"CPP(
int t1() {
    auto dvakrat = [](int x) { return x * 2; };
    int k = 10;
    auto plusK = [k](int x) { return x + k; };
    k = 100;                       // kopie v lambde se nemeni
    int soucet = 0;
    auto pridej = [&soucet](int x) { soucet += x; };
    pridej(3); pridej(4);
    auto vse = [&](int x) { soucet += x * k; };
    vse(1);
    auto kopie = [=]() { return k + soucet; };
    soucet = 0;
    return dvakrat(5) + plusK(1) * 10 + kopie() * 1000;    // 10 + 110 + 207000
}
int aplikuj(const std::function<int(int)>& f, int x) { return f(f(x)); }
template<typename F> int dvakrat(F f, int x) { return f(f(x)); }
int t2() {
    std::function<int(int)> f = [](int x) { return x + 1; };
    int r = aplikuj(f, 1) + aplikuj([](int x) { return x * 3; }, 2) * 10;   // 3 + 180
    int n = 5;
    r += dvakrat([n](int x) { return x * n; }, 1) * 1000;                     // 25000
    std::function<void(int&)> zvys = [](int& x) { x += 7; };
    int y = 1; zvys(y);
    r += y * 100000;                                                         // 800000
    auto vrat = [](double d) -> int { return d * 2; };
    r += vrat(2.6) * 1000000;                                                // 5000000
    return r;
}
struct Pocitadlo {
    int pocet = 0;
    std::function<void()> zvysovac() { return [this]() { ++pocet; }; }
    int celkem(const std::vector<int>& v) { int s = 0; auto f = [&](int x) { s += x + pocet; }; for (int x : v) f(x); return s; }
};
int t3() {
    Pocitadlo p;
    auto z = p.zvysovac();
    z(); z(); z();
    std::vector<std::function<int(int)>> ops;
    for (int i = 1; i <= 3; ++i) ops.push_back([i](int x) { return x * i; });
    int r = 0;
    for (auto& op : ops) r += op(10);                                         // 60
    auto fakt = [](int n) { int v = 1; for (int i = 2; i <= n; ++i) v *= i; return v; };
    return p.pocet + p.celkem({1, 2}) * 10 + r * 1000 + fakt(5) * 100000;      // 3 + 90 + 60000 + 12000000
}
)CPP";

TEST_CASE("lambdas capture by value and by reference") {
    CHECK(runOk(kLambdy, "t1").returnValue.asInt() == 207120);
}

TEST_CASE("lambdas work with std::function, templates and reference parameters") {
    CHECK(runOk(kLambdy, "t2").returnValue.asInt() == 5825183);
}

TEST_CASE("lambdas capture this and live in containers") {
    CHECK(runOk(kLambdy, "t3").returnValue.asInt() == 12060093);
}

TEST_CASE("recursive, nested and returned lambdas") {
    CHECK(runOk(R"CPP(
struct Bod { int x, y; };
int t4() {
    std::function<int(int)> fib = [&fib](int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); };
    int a = 2;
    auto vnejsi = [a](int x) { auto vnitrni = [a, x]() { return a * x; }; return vnitrni() + 1; };
    auto tvurce = [](int k) { return [k](int x) { return x + k; }; };
    auto plus5 = tvurce(5);
    Bod b{3, 4};
    auto delka2 = [b]() { return b.x * b.x + b.y * b.y; };
    b.x = 0;
    std::string s = "ab";
    auto pripoj = [&s](const std::string& t) { s += t; return s.size(); };
    int n = pripoj("cd");
    return fib(10) + vnejsi(10) * 100 + plus5(1) * 10000 + delka2() * 100000 + n * 10000000;   // 55 + 2100 + 60000 + 2500000 + 40000000
}
)CPP", "t4").returnValue.asInt() == 42562155);
}

TEST_CASE("lambda capture errors") {
    CHECK(hasCode(compileErrors("int test() { int k = 1; auto f = []() { return k; }; return f(); }"), "lambda_capture"));
    CHECK(hasCode(compileErrors("int test() { int k = 1; auto f = [k]() { k = 2; }; f(); return k; }"), "lambda_capture_const"));
    CHECK(hasCode(compileErrors("int test() { auto f = [y]() { return y; }; return f(); }"), "undeclared"));
    // reference na zaniklou proměnnou: v C++ nedefinované chování, ve hře běhová chyba
    auto r = runAny("std::function<int()> tvor() { int x = 5; return [&x]() { return x; }; } int test() { auto f = tvor(); return f(); }");
    CHECK_FALSE(r.errors.empty());
}

} // TEST_SUITE
