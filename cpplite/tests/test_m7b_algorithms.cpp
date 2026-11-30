// M7b: algoritmy z <algorithm> a <numeric> nad iterátory vectoru, std::array a C pole.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: algorithms") {

const std::string kAlgo = R"CPP(
struct Hrac { std::string jmeno; int body; };
bool operator<(const Hrac& a, const Hrac& b) { return a.body < b.body; }
int t1() {
    std::vector<int> v{5, 3, 9, 1, 7};
    std::sort(v.begin(), v.end());
    int r = v[0] * 10000 + v[4] * 1000;                         // 19000
    std::sort(v.begin(), v.end(), [](int a, int b) { return a > b; });
    r += v[0] * 100 + v[4];                                     // 901
    auto it = std::find(v.begin(), v.end(), 7);
    r += static_cast<int>(it - v.begin()) * 100000;              // index 1 -> 100000
    auto it2 = std::find(v.begin(), v.end(), 42);
    if (it2 == v.end()) r += 2000000;
    return r;
}
int t2() {
    std::vector<int> v{1, 2, 3, 4, 5, 6};
    int sude = std::count_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; });
    int trojky = std::count(v.begin(), v.end(), 3);
    int soucet = std::accumulate(v.begin(), v.end(), 0);
    int soucin = std::accumulate(v.begin(), v.end(), 1, [](int a, int b) { return a * b; });
    std::vector<int> ctverce(v.size());
    std::transform(v.begin(), v.end(), ctverce.begin(), [](int x) { return x * x; });
    auto velke = std::find_if(v.begin(), v.end(), [](int x) { return x > 4; });
    std::reverse(v.begin(), v.end());
    int prah = 3;
    bool vse = std::all_of(v.begin(), v.end(), [prah](int x) { return x > 0; });
    bool nejaky = std::any_of(v.begin(), v.end(), [prah](int x) { return x > prah * 2; });
    return sude + trojky * 10 + soucet * 100 + soucin * 10000 + ctverce[5] * 100000 + *velke * 10000000 + v[0] * 100000000
           + vse * 1 + nejaky * 2;
}
int t3() {
    std::vector<Hrac> h{{"Ada", 30}, {"Bob", 10}, {"Cyr", 20}, {"Dan", 10}};
    std::stable_sort(h.begin(), h.end());
    int r = (h[0].jmeno == "Bob") + (h[1].jmeno == "Dan") * 10 + (h[3].jmeno == "Ada") * 100;
    std::sort(h.begin(), h.end(), [](const Hrac& a, const Hrac& b) { return a.jmeno > b.jmeno; });
    r += (h[0].jmeno == "Dan") * 1000;
    auto nej = std::max_element(h.begin(), h.end());
    r += nej->body * 10000;                                       // 300000
    auto nejmensi = std::min_element(h.begin(), h.end(), [](const Hrac& a, const Hrac& b) { return a.jmeno < b.jmeno; });
    r += (nejmensi->jmeno == "Ada") * 1000000;
    std::for_each(h.begin(), h.end(), [](Hrac& x) { x.body += 1; });
    int celkem = std::accumulate(h.begin(), h.end(), 0, [](int s, const Hrac& x) { return s + x.body; });
    r += celkem * 10000000;                                        // 74
    int pole[5] = {4, 2, 5, 1, 3};
    std::sort(pole, pole + 5);
    std::array<int, 4> a{3, 1, 2, 0};
    std::fill(a.begin(), a.begin() + 2, 7);
    std::vector<int> cisla(4);
    std::iota(cisla.begin(), cisla.end(), 10);
    return r + pole[0] + pole[4] * 0 + (a[1] == 7) + cisla[3] - 13 - 2;
}
)CPP";

TEST_CASE("sort and find") { CHECK(runOk(kAlgo, "t1").returnValue.asInt() == 2119901); }

TEST_CASE("counting, accumulate, transform, reverse, all_of/any_of") { CHECK(runOk(kAlgo, "t2").returnValue.asInt() == 630802114); }

TEST_CASE("algorithms on user types, arrays and std::array") { CHECK(runOk(kAlgo, "t3").returnValue.asInt() == 741301111); }

TEST_CASE("algorithm errors") {
    CHECK(hasCode(compileErrors("struct Bod { int x; }; int test() { std::vector<Bod> v{{2}, {1}}; std::sort(v.begin(), v.end()); return 0; }"),
                  "bad_operands"));
    CHECK(hasCode(compileErrors("int test() { std::vector<int> v{1}; std::sort(v.begin(), v.end(), [](int a) { return a > 0; }); return 0; }"),
                  "algo_callable"));
    CHECK(hasCode(compileErrors("int test() { std::vector<int> v{1}; std::vector<double> d{1.0}; std::sort(v.begin(), d.end()); return 0; }"),
                  "algo_iterators"));
    auto r = runAny("int test() { std::vector<int> a{3, 1}; std::vector<int> b{2}; std::sort(a.begin(), b.end()); return a[0]; }");
    CHECK_FALSE(r.errors.empty());
    auto w = runAny("int test() { std::vector<int> a{1, 2, 3}; std::vector<int> b(1); std::transform(a.begin(), a.end(), b.begin(), [](int x) { return x; }); return b[0]; }");
    CHECK_FALSE(w.errors.empty());
}

} // TEST_SUITE
