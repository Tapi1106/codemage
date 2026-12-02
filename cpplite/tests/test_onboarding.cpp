// DESIGN_ONBOARDING.md: věrnost C++ (§8), detekce častých chyb (§5), panel proměnných (trace),
// „Vysvětli řádek“ (šablony nad AST).
#include "helpers.hpp"

using namespace test;


TEST_SUITE("fidelity: uninitialized variables are undefined behaviour") {

TEST_CASE("reading an uninitialized local is a runtime error") {
    auto r = runAny("int test() {\n  int a;\n  return a + 1;\n}");
    CHECK(r.error == RuntimeErrorKind::Uninitialized);
    REQUIRE(r.errors.size() == 1);
    CHECK(r.errors[0].line == 3);
    CHECK(r.errors[0].message.find("nedefinované chování") != std::string::npos);
}

TEST_CASE("assigning before reading is fine") {
    CHECK(runOk("int test(int c) { int x; if (c > 0) x = 1; else x = 2; return x; }", "test", {Value::fromInt(1)})
              .returnValue.asInt() == 1);
}

TEST_CASE("increment and compound assignment read the value") {
    CHECK(runAny("int test() { int a; a++; return 0; }").error == RuntimeErrorKind::Uninitialized);
    CHECK(runAny("int test() { int a; a += 2; return 0; }").error == RuntimeErrorKind::Uninitialized);
}

TEST_CASE("passing by reference does not read; the callee may assign") {
    CHECK(runOk("void set(int& x) { x = 7; } int test() { int a; set(a); return a; }").returnValue.asInt() == 7);
}

TEST_CASE("passing by value reads") {
    CHECK(runAny("int id(int x) { return x; } int test() { int a; return id(a); }").error == RuntimeErrorKind::Uninitialized);
}

TEST_CASE("globals are zero-initialized like in C++") {
    CHECK(runOk("int g; int test() { return g; }").returnValue.asInt() == 0);
}

TEST_CASE("struct with default member initializers is initialized") {
    CHECK(runOk("int test() { Spell s; return s.damage; }").returnValue.asInt() == 0);
}

TEST_CASE("compile-time warning still explains it") {
    auto w = compileWarnings("int test() { int a; a = 1; return a; }");
    REQUIRE(hasCode(w, "uninitialized"));
}

} // TEST_SUITE

TEST_SUITE("fidelity: unsequenced modifications") {

TEST_CASE("x++ + ++x is rejected") {
    auto e = compileErrors("int test() { int x = 5; return x++ + ++x; }");
    REQUIRE(e.size() == 1);
    CHECK(e[0].code == "unsequenced");
    CHECK(e[0].message.find("nedefinované") != std::string::npos);
}

TEST_CASE("modify and read in the same expression") {
    CHECK(compileErrors("int test() { int x = 1; return x + x++; }").size() == 1);
    CHECK(compileErrors("int test() { int x = 1; int y = (x = 2) + x; return y; }").size() == 1);
}

TEST_CASE("well-defined expressions are accepted") {
    CHECK(runOk("int test() { int x = 1; x = x + 1; return x; }").returnValue.asInt() == 2);
    CHECK(runOk("int test() { int x = 1; int y = x++; return x + y; }").returnValue.asInt() == 3);
    CHECK(runOk("int test() { int x = 1; int y = 2; return x++ + y++; }").returnValue.asInt() == 3);
    CHECK(runOk("int test() { int x = 0; bool b = x++ == 0 && x == 1; return b ? 1 : 0; }").returnValue.asInt() == 1);
    CHECK(runOk("int test() { int i = 0; i += 1; i++; return i; }").returnValue.asInt() == 2);
}

} // TEST_SUITE

TEST_SUITE("common mistakes (DESIGN_ONBOARDING §5)") {

TEST_CASE("semicolon after if") {
    auto w = compileWarnings("int test(int a) {\n  if (a > 0);\n  return 1;\n}");
    REQUIRE(hasCode(w, "empty_if"));
}

TEST_CASE("semicolon after for / while") {
    CHECK(hasCode(compileWarnings("int test() { int s = 0; for (int i = 0; i < 3; i++); s = 1; return s; }"), "empty_loop"));
    CHECK(hasCode(compileWarnings("int test() { int i = 0; while (i < 3); return i; }"), "empty_loop"));
}

TEST_CASE("missing braces: indentation suggests a block") {
    const char* src = "int test(int a) {\n"
                      "  int r = 0;\n"
                      "  if (a > 0)\n"
                      "    r = 1;\n"
                      "    r = r + 10;\n"
                      "  return r;\n"
                      "}";
    auto w = compileWarnings(src);
    REQUIRE(hasCode(w, "missing_braces"));
    CHECK_FALSE(hasCode(compileWarnings("int test(int a) {\n  int r = 0;\n  if (a > 0)\n    r = 1;\n  r = r + 10;\n  return r;\n}"),
                        "missing_braces"));
}

TEST_CASE("braced blocks are fine") {
    CHECK(compileWarnings("int test(int a) {\n  if (a > 0) {\n    a = 1;\n    a = 2;\n  }\n  return a;\n}").empty());
}

} // TEST_SUITE

TEST_SUITE("variable trace (variables panel)") {

TEST_CASE("debug trace includes executed statements without variable writes") {
    RunLimits limits;
    limits.trace = true;
    limits.traceStatements = true;
    auto r = runOk("int test() {\n  int x = 1;\n  if (x != 0) {\n    print(x);\n  }\n  return x;\n}\n", "test", {}, nullptr, limits);
    std::vector<int> lines;
    for (const auto& entry : r.trace)
        if (entry.statement) lines.push_back(entry.line);
    CHECK(lines == std::vector<int>{2, 3, 4, 6});
}

TEST_CASE("debug trace reports the outcomes of conditions without reevaluation") {
    RunLimits limits;
    limits.trace = true;
    limits.traceStatements = true;
    auto r = runOk("int test() { int i = 0; if (i++ != 0) return 99; "
                   "while (i++ < 3) {} for (int j = 0; j < 1; ++j) {} "
                   "do {} while (i++ < 4); return i; }", "test", {}, nullptr, limits);
    std::vector<std::string> outcomes;
    for (const auto& entry : r.trace)
        if (!entry.condition.empty()) outcomes.push_back(entry.condition + ":" + entry.value);
    CHECK(outcomes == std::vector<std::string>{"if:false", "while:true", "while:true", "while:false",
                                                "for:true", "for:false", "do:false"});
    CHECK(r.returnValue.asInt() == 5);
}

TEST_CASE("trace is off by default") {
    CHECK(runOk("int test() { int a = 5; return a; }").trace.empty());
}

TEST_CASE("declarations and assignments are recorded with line and value") {
    RunLimits l;
    l.trace = true;
    auto r = runAny("int test() {\n  int sila = 5;\n  sila = sila * 2;\n  return sila;\n}", "test", {}, nullptr, l);
    REQUIRE(r.ok());
    REQUIRE(r.trace.size() == 2);
    CHECK(r.trace[0].name == "sila");
    CHECK(r.trace[0].value == "5");
    CHECK(r.trace[0].line == 2);
    CHECK(r.trace[0].type == "int");
    CHECK(r.trace[1].value == "10");
    CHECK(r.trace[1].line == 3);
}

TEST_CASE("loop iterations are recorded step by step") {
    RunLimits l;
    l.trace = true;
    auto r = runAny("int test() { int s = 0; for (int i = 1; i <= 3; i++) s += i; return s; }", "test", {}, nullptr, l);
    std::vector<std::string> sValues;
    for (const auto& t : r.trace)
        if (t.name == "s") sValues.push_back(t.value);
    CHECK(sValues == std::vector<std::string>{"0", "1", "3", "6"});
}

TEST_CASE("member assignment and uninitialized declaration") {
    RunLimits l;
    l.trace = true;
    auto r = runAny("void test(Spell& s) { int x; s.damage = 10; x = 1; }", "test", {Program::makeStruct("Spell")}, nullptr, l);
    REQUIRE(r.ok());
    REQUIRE(r.trace.size() == 3);
    CHECK(r.trace[0].value == "?");
    CHECK(r.trace[1].name == "s.damage");
    CHECK(r.trace[1].value == "10");
}

TEST_CASE("trace is capped") {
    RunLimits l;
    l.trace = true;
    l.maxTrace = 10;
    auto r = runAny("int test() { int s = 0; for (int i = 0; i < 100; i++) s++; return s; }", "test", {}, nullptr, l);
    CHECK(r.trace.size() == 10);
    CHECK(r.traceTruncated);
}

} // TEST_SUITE

TEST_SUITE("explain line") {

TEST_CASE("declaration") {
    auto p = compileOk("void cast(Mage& me) {\n  int sila = 5;\n  me.shoot(Element::Fire, me.facing(), sila);\n}");
    auto e = explainLine(p, 2);
    REQUIRE(!e.empty());
    CHECK(e.find("sila") != std::string::npos);
    CHECK(e.find("int") != std::string::npos);
    CHECK(e.find("5") != std::string::npos);
}

TEST_CASE("method call") {
    auto p = compileOk("void cast(Mage& me) {\n  int sila = 5;\n  me.shoot(Element::Fire, me.facing(), sila);\n}");
    auto e = explainLine(p, 3);
    CHECK(e.find("me.shoot") != std::string::npos);
    CHECK(e.find("Element::Fire") != std::string::npos);
}

TEST_CASE("function header, return, if, for, assignment") {
    const char* src = "int f(int a) {\n"
                      "  int s = 0;\n"
                      "  for (int i = 0; i < a; i++) s += i;\n"
                      "  if (s > 10) return 10;\n"
                      "  s = s * 2;\n"
                      "  return s;\n"
                      "}";
    auto p = compileOk(src);
    CHECK(explainLine(p, 1).find("funkce") != std::string::npos);
    CHECK(explainLine(p, 3).find("Opakuje") != std::string::npos);
    CHECK(explainLine(p, 4).find("Když") != std::string::npos);
    CHECK(explainLine(p, 5).find("Uloží") != std::string::npos);
    CHECK(explainLine(p, 6).find("Vrátí") != std::string::npos);
    CHECK(explainLine(p, 7).empty());
}

} // TEST_SUITE

TEST_SUITE("syllabus 14.2: Region 1 additions") {

TEST_CASE("char is available from phase 1 (std::string stays locked)") {
    std::vector<Diagnostic> d;
    CHECK(Program::compile("void test() { char c = 'A'; c++; print(c); }", FeatureFlags::forPhase(1), d).ok());
    CHECK(hasCode(compileErrors("void test() { std::string s = \"a\"; }", FeatureFlags::forPhase(1)), "feature_locked.strings"));
}

TEST_CASE("const, auto, static_cast and compound operators in phase 1") {
    std::vector<Diagnostic> d;
    CHECK(Program::compile("int test() { const int N = 3; auto x = 7 / 2.0; int s = static_cast<int>(x); s += N; s++; return s % 4; }",
                           FeatureFlags::forPhase(1), d).ok());
}

} // TEST_SUITE
