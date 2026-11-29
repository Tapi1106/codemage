// M7b: destruktory, kopírovací a přesouvací konstruktor a přiřazení (pravidlo 0/3/5).
#include "helpers.hpp"

using namespace test;

namespace {
std::string logOf(const std::string& src) {
    return runOk(src).returnValue.asString();
}
const std::string kLog = R"(
    std::string zapis;
    struct S {
        char c;
        S(char x) : c(x) { zapis += '+'; zapis += c; }
        ~S() { zapis += '-'; zapis += c; }
    };
)";
} // namespace

TEST_SUITE("M7b: destructors and the rule of 0/3/5") {

TEST_CASE("locals are destroyed at the end of their scope in reverse order") {
    CHECK(logOf(kLog + R"(
        std::string test() {
            {
                S a('a');
                S b('b');
                { S c('c'); }
                zapis += '|';
            }
            return zapis;
        }
    )") == "+a+b+c-c|-b-a");
    CHECK(logOf(kLog + R"(
        void f(S s) { zapis += '!'; }
        std::string test() { S a('a'); f(S('t')); zapis += '|'; return zapis; }
    )") == "+a+t!-t|");
    CHECK(logOf(kLog + R"(
        std::string test() { for (int i = 0; i < 2; ++i) { S x('x'); } return zapis; }
    )") == "+x-x+x-x");
    CHECK(logOf(kLog + R"(
        int g() { S a('a'); return 1; }
        std::string test() { g(); zapis += '|'; return zapis; }
    )") == "+a-a|");
}

TEST_CASE("delete, smart pointers and containers run destructors") {
    CHECK(logOf(kLog + R"(
        std::string test() {
            S* p = new S('p');
            delete p;
            S* arr = new S[2]{'q', 'r'};
            delete[] arr;
            { std::unique_ptr<S> u = std::make_unique<S>('u'); }
            std::shared_ptr<S> s1 = std::make_shared<S>('s');
            { std::shared_ptr<S> s2 = s1; }
            zapis += '|';
            s1.reset();
            return zapis;
        }
    )") == "+p-p+q+r-r-q+u-u+s|-s");
    CHECK(logOf(kLog + R"(
        std::string test() {
            {
                std::vector<S> v;
                v.reserve(4);
                v.push_back(S('a'));
                v.emplace_back('b');
                zapis += '|';
                v.pop_back();
                zapis += '|';
            }
            return zapis;
        }
    )").find("|-b|-a") != std::string::npos);
}

TEST_CASE("members are destroyed after the destructor body, in reverse order") {
    CHECK(logOf(kLog + R"(
        struct Obal {
            S a{'a'};
            S b{'b'};
            ~Obal() { zapis += '#'; }
        };
        std::string test() { { Obal o; } return zapis; }
    )") == "+a+b#-b-a");
    // pravidlo 0: bez vlastního destruktoru se členy zničí samy
    CHECK(logOf(kLog + R"(
        struct Obal { S a{'a'}; std::vector<int> v{1, 2}; };
        std::string test() { { Obal o; } return zapis; }
    )") == "+a-a");
}

TEST_CASE("copy constructor and copy assignment (rule of 3)") {
    const std::string src = R"(
        std::string zapis;
        struct K {
            int* data;
            K(int v) : data(new int(v)) {}
            K(const K& o) : data(new int(*o.data)) { zapis += 'C'; }
            K& operator=(const K& o) {
                zapis += 'A';
                if (this != &o) { *data = *o.data; }
                return *this;
            }
            ~K() { delete data; zapis += 'D'; }
        };
    )";
    CHECK(logOf(src + R"(
        std::string test() {
            {
                K a(1);
                K b = a;
                K c(a);
                *b.data = 5;
                c = b;
                zapis += std::to_string(*a.data) + std::to_string(*c.data);
            }
            return zapis;
        }
    )") == "CCA15DDD");
    CHECK(logOf(src + R"(
        int vrat(K k) { return *k.data; }
        std::string test() { K a(3); int r = vrat(a); zapis += std::to_string(r); std::vector<K> v; v.push_back(a); return zapis; }
    )") == "CD3C");
    CHECK(runOk(src + "int test() { K a(1); K b(2); a = b; a = a; *b.data = 9; return *a.data; }").leakedBlocks == 0);
}

TEST_CASE("move constructor and move assignment (rule of 5)") {
    const std::string src = R"(
        std::string zapis;
        struct M {
            int* p;
            M(int v) : p(new int(v)) {}
            M(const M& o) : p(new int(*o.p)) { zapis += 'C'; }
            M(M&& o) noexcept : p(o.p) { o.p = nullptr; zapis += 'V'; }
            M& operator=(M&& o) noexcept { delete p; p = o.p; o.p = nullptr; zapis += 'W'; return *this; }
            ~M() { delete p; }
        };
    )";
    CHECK(logOf(src + R"(
        std::string test() {
            M a(1);
            M b = std::move(a);
            M c(2);
            c = std::move(b);
            zapis += a.p == nullptr ? 'n' : 'x';
            zapis += std::to_string(*c.p);
            return zapis;
        }
    )") == "VWn1");
    CHECK(logOf(src + R"(
        std::string test() { std::vector<M> v; v.reserve(2); M a(4); v.push_back(std::move(a)); v.push_back(M(5)); return zapis; }
    )") == "VV");
    CHECK(hasCode(compileErrors(src + "int test() { M a(1); M b(2); a = b; return 0; }"), "deleted_function"));
}

TEST_CASE("deleted copy and lifetime errors") {
    CHECK(hasCode(compileErrors(R"(
        struct U { U() {} U(const U&) = delete; };
        int test() { U a; U b = a; return 0; }
    )"), "deleted_function"));
    CHECK(hasCode(compileErrors("struct S { ~S(int x) {} }; int test() { return 0; }"), "bad_destructor"));
    CHECK(hasCode(compileErrors("int f(int&& x) { return x; } int test() { int a = 1; return f(a); }"), "rvalue_ref_needs_rvalue"));
    CHECK(runOk("int f(int&& x) { return x + 1; } int test() { int a = 1; return f(std::move(a)) + f(5); }").returnValue.asInt() == 8);
}

} // TEST_SUITE
