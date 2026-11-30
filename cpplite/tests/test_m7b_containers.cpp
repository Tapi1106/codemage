// M7b: std::map, std::set, std::unordered_map, std::pair, structured bindings (C++17).
#include "helpers.hpp"

using namespace test;

TEST_SUITE("M7b: containers") {

const std::string kKont = R"CPP(
int t1() {
    std::map<std::string, int> sklad;
    sklad["meč"] = 3;
    sklad["lektvar"] += 5;
    sklad["meč"]++;
    sklad.insert({"luk", 1});
    sklad.insert({"luk", 99});            // klíč už je – nic se nezmění
    int r = sklad.size() * 1000 + sklad["luk"] * 100 + sklad.count("meč") * 10 + sklad.count("štít");
    auto it = sklad.find("lektvar");
    if (it != sklad.end()) r += it->second * 10000;
    std::string poradi;
    for (const auto& [jmeno, pocet] : sklad) poradi += jmeno[0];
    for (auto& p : sklad) p.second *= 2;
    r += sklad.at("meč") * 100000;
    try { sklad.at("drak"); } catch (const std::out_of_range& e) { r += 1000000; }
    sklad.erase("luk");
    r += (poradi == "lml") * 10000000 + sklad.size() * 100000000;
    return r;
}
int t2() {
    std::set<int> s{5, 1, 3, 1, 5};
    s.insert(4);
    s.erase(1);
    int r = s.size() * 100 + s.count(3) * 10 + s.count(1);
    int prvni = *s.begin();
    std::vector<int> v;
    for (int x : s) v.push_back(x);
    std::unordered_map<int, std::string> jmena;
    jmena[2] = "dva";
    jmena[1] = "jedna";
    auto p = std::make_pair(7, std::string("sedm"));
    auto [cislo, slovo] = p;
    std::map<int, std::vector<int>> skupiny;
    skupiny[1].push_back(10);
    skupiny[1].push_back(20);
    return r + prvni * 1000 + v[2] * 10000 + jmena[1].size() * 100000 + cislo * 1000000 + slovo.size() * 10000000
           + skupiny[1].size() * 100000000;
}
)CPP";

TEST_CASE("set and map accept half-open iterator ranges") {
    const char* source = R"(
int test() {
    std::vector<int> values{9, 3, 5, 3, 1};
    std::set<int> unique(values.begin() + 1, values.end() - 1);
    std::vector<std::pair<int, int>> entries{{2, 4}, {1, 5}, {2, 8}};
    std::map<int, int> map(entries.begin(), entries.end());
    std::set<int> empty(values.end(), values.end());
    return unique.size() == 2 && unique.count(3) && unique.count(5) &&
           map.size() == 2 && map.at(1) == 5 && map.at(2) == 4 && empty.empty();
}
)";
    CHECK(runOk(source).returnValue.asInt() == 1);
}

TEST_CASE("set and map accept pointer ranges over arrays") {
    const char* source = R"(
int test() {
    int values[] = {7, 5, 7};
    std::set<int> unique(values, values + 3);
    std::pair<int, int> entries[] = {{2, 4}, {1, 5}};
    std::map<int, int> map(entries, entries + 2);
    return unique.size() == 2 && unique.count(7) && map.size() == 2 && map.at(1) == 5;
}
)";
    CHECK(runOk(source).returnValue.asInt() == 1);
}

TEST_CASE("std::map: [], insert, find, count, at, erase and ordered iteration") { CHECK(runOk(kKont, "t1").returnValue.asInt() == 201853110); }

TEST_CASE("std::set, unordered_map, make_pair and structured bindings") { CHECK(runOk(kKont, "t2").returnValue.asInt() == 247553310); }

TEST_CASE("container errors") {
    CHECK(hasCode(compileErrors("int test() { std::map<int, int> m; auto [a, b, c] = std::make_pair(1, 2); return a; }"), "structured_binding"));
    CHECK(hasCode(compileErrors("struct B { int x; }; int test() { std::set<B> s; s.insert(B{1}); return 0; }"), "bad_operands"));
}

} // TEST_SUITE
