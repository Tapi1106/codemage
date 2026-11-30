// M7b: šablony funkcí a tříd (typové parametry), dedukce argumentů, explicitní argumenty.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: templates") {

TEST_CASE("function templates deduce their type parameters") {
    CHECK(runOk(R"(
        template<typename T> T vetsi(T a, T b) { return a > b ? a : b; }
        int test() { return vetsi(3, 7) + static_cast<int>(vetsi(1.5, 2.5) * 2) + vetsi<char>('a', 'b'); }
    )").returnValue.asInt() == 7 + 5 + 98);
    CHECK(runOk(R"(
        template<typename T> T soucet(const std::vector<T>& v) { T s{}; for (const T& x : v) s += x; return s; }
        int test() { std::vector<int> v{1, 2, 3}; std::vector<double> d{0.5, 1.5}; return soucet(v) * 10 + static_cast<int>(soucet(d)); }
    )").returnValue.asInt() == 62);
    CHECK(runOk(R"(
        template<class T> void prohod(T& a, T& b) { T t = a; a = b; b = t; }
        int test() { int x = 1, y = 2; std::string s = "a", t = "bc"; prohod(x, y); prohod(s, t); return x * 10 + y + s.size() * 100; }
    )").returnValue.asInt() == 221);
    CHECK(runOk(R"(
        template<typename T> int pocet(T x) { return 1; }
        template<typename A, typename B> double prumer(A a, B b) { return (a + b) / 2.0; }
        int test() { return pocet(1) + pocet("ab") + static_cast<int>(prumer(3, 4.0) * 2); }
    )").returnValue.asInt() == 9);
    CHECK(hasCode(compileErrors("template<typename T> T vetsi(T a, T b) { return a; } int test() { return vetsi(1, 2.5); }"),
                  "template_deduction"));
}

TEST_CASE("class templates are instantiated for each type argument") {
    const std::string src = R"(
        template<typename T>
        class Zasobnik {
            std::vector<T> data;
        public:
            void vloz(const T& x) { data.push_back(x); }
            T vyjmi() { T x = data.back(); data.pop_back(); return x; }
            bool prazdny() const { return data.empty(); }
            int velikost() const { return data.size(); }
        };
        template<typename K, typename V> struct Par { K klic; V hodnota; };
    )";
    CHECK(runOk(src + R"(
        int test() {
            Zasobnik<int> z;
            z.vloz(1); z.vloz(2); z.vloz(3);
            int a = z.vyjmi();
            Zasobnik<std::string> s;
            s.vloz("abc");
            Par<std::string, int> p{"x", 5};
            return a * 100 + z.velikost() * 10 + s.vyjmi().size() + p.hodnota * 1000;
        }
    )").returnValue.asInt() == 5323);
    CHECK(runOk(src + R"(
        template<typename T> struct Box { T v; Box(T x) : v(x) {} Box<T> dvakrat() const { return Box(v + v); } };
        int test() { Box<int> b(4); return b.dvakrat().dvakrat().v; }
    )").returnValue.asInt() == 16);
    CHECK(hasCode(compileErrors(src + "int test() { Zasobnik z; return 0; }"), "template_args"));
}


TEST_CASE("templates combine with overloads, recursion, nesting and containers") {
    CHECK(runOk(R"CPP(
template<typename T> struct Box { T v; Box(T x) : v(x) {} T get() const { return v; } };
int vetsi(int a, int b) { return 1000; }
template<typename T> T vetsi(T a, T b) { return a > b ? a : b; }
template<typename T> T fakt(T n) { return n <= 1 ? 1 : n * fakt(n - 1); }
template<typename T> T maxv(const std::vector<T>& v) { T m = v[0]; for (const T& x : v) m = vetsi(m, x); return m; }
template<typename T> int vel(const Box<T>& b) { return sizeof(T); }
struct Bod { int x, y; bool operator>(const Bod& o) const { return x > o.x; } };
template<typename T, typename U> struct Dvojice { T a; U b; int soucet() const { return a + b; } };
int test() {
    int r = 0;
    r += Box<int>(3).get();                  // 3
    r += vetsi(1, 2);                        // 1000 (nesablonova vyhrava)
    r += static_cast<int>(vetsi<double>(1, 2.5) * 10);   // 25
    r += fakt(5);                             // 120
    r += maxv(std::vector<int>{4, 9, 2});     // nesablonova vetsi -> 1000
    r += vel(Box<double>(1.0)) * 10000;        // 80000
    Bod b = vetsi(Bod{1, 2}, Bod{5, 6});
    r += b.y * 100000;                         // 600000
    std::vector<Box<std::string>> boxy;
    boxy.push_back(Box<std::string>("ahoj"));
    r += boxy[0].get().size() * 1000000;       // 4000000
    Box<Box<int>> bb(Box<int>(7));
    r += bb.get().get() * 10000000;            // 70000000
    Dvojice<int, char> d{1, 'a'};
    r += d.soucet();                           // 98
    return r;
}
)CPP").returnValue.asInt() == 74682246);
}


TEST_CASE("template errors point at the template and at the instantiation") {
    std::vector<Diagnostic> d;
    CHECK_FALSE(Program::compile("struct Bod { int x; };\n"
                                 "template<typename T> T vetsi(T a, T b) { return a > b ? a : b; }\n"
                                 "int test() { Bod p{1}; return vetsi(p, p).x; }",
                                 FeatureFlags::all(), d, Language::Czech).ok());
    CHECK(hasCode(d, "bad_operands"));
    CHECK(hasCode(d, "template_instance_note"));
    for (const auto& x : d) {
        if (x.code == "bad_operands") CHECK(x.line == 2);
        if (x.code == "template_instance_note") CHECK(x.line == 3);
    }
    CHECK(hasCode(compileErrors("template<typename T> struct Box { T v; }; int test() { Box<int, int> b; return 0; }"), "template_args"));
    CHECK(hasCode(compileErrors("template<typename T> T f(T a) { return a; } int test() { return f<int, int>(1); }"), "template_deduction"));
    CHECK(hasCode(compileErrors("template<typename T> T f() { return T{}; } int test() { return f(); }"), "template_deduction"));
    CHECK(runOk("template<typename T> T f() { return T{}; } int test() { return f<int>() + f<double>() + 1; }").returnValue.asInt() == 1);
    // šablona se kontroluje až s typem: nepoužitá šablona s chybou pro int nevadí
    CHECK(runOk("template<typename T> int delka(const T& x) { return x.size(); } int test() { std::string s = \"abc\"; return delka(s); }")
              .returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("template<typename T> int delka(const T& x) { return x.size(); } int test() { return delka(5); }"),
                  "no_methods"));
}

TEST_CASE("scalar brace initialization T{} and T{x}") {
    CHECK(runOk("int test() { return int{} + int{4} + static_cast<int>(double{2.5} * 2); }").returnValue.asInt() == 9);
    CHECK(hasCode(compileErrors("int test() { return int{2.5}; }"), "narrowing_braces"));
}

TEST_CASE("char argument prefers int overload over double (integral promotion)") {
    CHECK(runOk("int vaz(int x) { return 1; } int vaz(double x) { return 2; } int test() { return vaz('a') * 100 + vaz(3) * 10 + vaz(3.0); }")
              .returnValue.asInt() == 112);
}

} // TEST_SUITE
