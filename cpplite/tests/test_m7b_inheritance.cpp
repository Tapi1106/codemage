// M7b: dědičnost, virtuální metody, override, abstraktní třídy, virtuální destruktor.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: inheritance and virtual functions") {

TEST_CASE("derived class inherits members and methods, base is constructed first") {
    CHECK(runOk(R"(
        std::string zapis;
        class Postava {
        protected:
            int hp;
        public:
            Postava(int h) : hp(h) { zapis += 'P'; }
            int zivoty() const { return hp; }
            void zran(int n) { hp -= n; }
        };
        class Mag : public Postava {
            int mana;
        public:
            Mag(int h, int m) : Postava(h), mana(m) { zapis += 'M'; }
            int sila() const { return hp + mana; }
        };
        std::string test() {
            Mag m(10, 5);
            m.zran(3);
            zapis += std::to_string(m.zivoty()) + std::to_string(m.sila());
            return zapis;
        }
    )").returnValue.asString() == "PM712");
    CHECK(hasCode(compileErrors(R"(
        class B { int tajne = 1; };
        class D : public B { public: int f() { return tajne; } };
        int test() { return 0; }
    )"), "private_member"));
    CHECK(hasCode(compileErrors(R"(
        class B { protected: int x = 1; };
        int test() { B b; return b.x; }
    )"), "private_member"));
    CHECK(runOk(R"(
        struct B { int a = 1; int f() const { return a; } };
        struct D : B { int b = 2; int f() const { return a * 10 + b; } };
        int test() { D d; B& r = d; return d.f() * 100 + r.f(); }
    )").returnValue.asInt() == 1201);
}

TEST_CASE("virtual functions dispatch on the dynamic type") {
    const std::string src = R"(
        struct Zvire {
            virtual ~Zvire() {}
            virtual int zvuk() const { return 0; }
            int jmeno() const { return zvuk() + 100; }
        };
        struct Pes : Zvire { int zvuk() const override { return 1; } };
        struct Kocka : Zvire { int zvuk() const override { return 2; } };
    )";
    CHECK(runOk(src + R"(
        int test() {
            std::vector<std::unique_ptr<Zvire>> zoo;
            zoo.push_back(std::make_unique<Pes>());
            zoo.push_back(std::make_unique<Kocka>());
            zoo.push_back(std::make_unique<Zvire>());
            int t = 0;
            for (const auto& z : zoo) t = t * 10 + z->zvuk();
            Pes p;
            const Zvire& r = p;
            return t * 1000 + r.jmeno();
        }
    )").returnValue.asInt() == 120101);
    CHECK(runOk(src + "int test() { Kocka k; Zvire z = k; return z.zvuk(); }").returnValue.asInt() == 0);   // slicing
    CHECK(runOk(src + "int test() { Pes p; Zvire* z = &p; return z->Zvire::zvuk(); }").returnValue.asInt() == 0);
    CHECK(hasCode(compileErrors("struct B { int f() { return 0; } }; struct D : B { int f() override { return 1; } }; int test() { return 0; }"),
                  "override_nothing"));
    CHECK(hasCode(compileErrors("struct B { virtual int f(int) { return 0; } }; struct D : B { int f(double) override { return 1; } }; int test() { return 0; }"),
                  "override_nothing"));
}

TEST_CASE("abstract classes cannot be instantiated") {
    const std::string src = R"(
        struct Tvar {
            virtual double obsah() const = 0;
            virtual ~Tvar() = default;
        };
        struct Ctverec : Tvar {
            double s;
            Ctverec(double x) : s(x) {}
            double obsah() const override { return s * s; }
        };
    )";
    CHECK(runOk(src + "int test() { Ctverec c(3); const Tvar& t = c; Tvar* p = new Ctverec(2); int r = static_cast<int>(t.obsah() + p->obsah()); delete p; return r; }")
              .returnValue.asInt() == 13);
    CHECK(hasCode(compileErrors(src + "int test() { Tvar t; return 0; }"), "abstract_class"));
    CHECK(hasCode(compileErrors(src + "int test() { Tvar* p = new Tvar; return 0; }"), "abstract_class"));
    CHECK(hasCode(compileErrors(src + "struct Polotovar : Tvar {}; int test() { Polotovar p; return 0; }"), "abstract_class"));
}

TEST_CASE("destructors run derived first, then base") {
    const std::string src = R"(
        std::string zapis;
        struct B { B() { zapis += 'b'; } virtual ~B() { zapis += 'B'; } };
        struct D : B { D() { zapis += 'd'; } ~D() override { zapis += 'D'; } };
    )";
    CHECK(runOk(src + "std::string test() { { D d; } B* p = new D; delete p; return zapis; }").returnValue.asString() == "bdDBbdDB");
    // bez virtuálního destruktoru je delete přes ukazatel na předka nedefinované chování
    CHECK(runAny(R"(
        struct B { ~B() {} };
        struct D : B { int x = 1; };
        int test() { B* p = new D; delete p; return 0; }
    )").error == RuntimeErrorKind::Segfault);
}

TEST_CASE("virtual call in a base constructor uses the base version") {
    CHECK(runOk(R"(
        std::string zapis;
        struct B { B() { zapis += jmeno(); } virtual std::string jmeno() const { return "B"; } };
        struct D : B { D() { zapis += jmeno(); } std::string jmeno() const override { return "D"; } };
        std::string test() { D d; return zapis; }
    )").returnValue.asString() == "BD");
}

TEST_CASE("pointer conversions between base and derived") {
    CHECK(runOk(R"(
        struct B { int a = 1; virtual ~B() {} };
        struct D : B { int b = 2; };
        int vrat(const B* p) { return p->a; }
        int test() { D d; B* p = &d; const B& r = d; return vrat(&d) + p->a + r.a; }
    )").returnValue.asInt() == 3);
    CHECK(hasCode(compileErrors("struct B {}; struct D : B {}; int test() { B b; D* p = &b; return 0; }"), "type_mismatch"));
}

} // TEST_SUITE
