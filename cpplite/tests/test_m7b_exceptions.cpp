// M7b: výjimky – throw, try/catch podle typu a předka, catch (...), throw; (znovu), úklid při odvíjení, std výjimky.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: exceptions") {

const std::string kVyjimky = R"CPP(
std::string zapis;
struct Strazce { std::string jm; Strazce(std::string j) : jm(j) {} ~Strazce() { zapis += "~" + jm; } };
struct MaloMany : public std::runtime_error {
    int chybi;
    MaloMany(int c) : std::runtime_error("malo many"), chybi(c) {}
};
int sesli(int mana) {
    Strazce s("s");
    if (mana < 10) throw MaloMany(10 - mana);
    if (mana > 100) throw std::invalid_argument("prilis");
    return mana * 2;
}
int t1() {
    int r = 0;
    try { r += sesli(20); } catch (const MaloMany& e) { r += 1000; }          // 40
    try { r += sesli(7); } catch (const MaloMany& e) { r += e.chybi * 100; zapis += "|"; zapis += e.what(); }   // 300
    try { sesli(500); } catch (const std::logic_error& e) { r += 10000; zapis += "|L"; } catch (...) { r += 1; }
    try { sesli(3); } catch (const std::exception& e) { r += 100000; zapis += "|E:"; zapis += e.what(); }
    try { throw 42; } catch (int x) { r += x * 1000000; }
    try { try { throw std::string("vnitrni"); } catch (const std::string& s) { zapis += "|" + s; throw; } }
    catch (const std::string& s) { r += 1; zapis += "|znovu"; }
    return r;
}
std::string t2() { t1(); return zapis; }
int t3() {
    std::vector<int> v{1, 2, 3};
    try { return v.at(5); } catch (const std::out_of_range& e) { return 7; }
}
)CPP";

TEST_CASE("throw and catch by type, base class and catch-all") { CHECK(runOk(kVyjimky, "t1").returnValue.asInt() == 42110341); }

TEST_CASE("stack unwinding runs destructors and rethrow keeps the object") {
    CHECK(runOk(kVyjimky, "t2").returnValue.asString() == "~s~s|malo many~s|L~s|E:malo many|vnitrni|znovu");
}

TEST_CASE("vector::at throws std::out_of_range") { CHECK(runOk(kVyjimky, "t3").returnValue.asInt() == 7); }

TEST_CASE("uncaught exceptions and errors") {
    auto r = runAny("int test() { throw std::runtime_error(\"bum\"); return 0; }");
    REQUIRE(r.errors.size() == 1);
    CHECK(r.error == RuntimeErrorKind::UncaughtException);
    CHECK(r.errors[0].message.find("bum") != std::string::npos);
    auto r2 = runAny("int test() { std::vector<int> v; return v.at(2); }");
    CHECK(r2.error == RuntimeErrorKind::UncaughtException);
    CHECK(hasCode(compileErrors("int test() { try { return 1; } }"), "expected_token"));
    CHECK(runAny("int test() { throw; return 0; }").error == RuntimeErrorKind::UncaughtException);   // throw; bez výjimky → std::terminate
    CHECK(hasCode(compileErrors("int test() { try { return 1; } catch (...) { return 2; } catch (int x) { return 3; } }"), "catch_all_last"));
}

} // TEST_SUITE
