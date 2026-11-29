#include "doctest.h"
#include "parser.hpp"

using namespace cpplite;
using namespace cpplite::detail;

namespace {
struct Parsed {
    std::unique_ptr<TranslationUnit> unit;
    std::vector<Diagnostic> diags;
};

Parsed parse(const std::string& src) {
    Parsed p;
    p.unit = parseSource(src, Language::English, p.diags, {"Vec2", "Mage", "World", "Enemy", "Spell"});
    return p;
}

const Stmt& firstStmt(const Parsed& p) {
    REQUIRE(!p.unit->functions.empty());
    REQUIRE(!p.unit->functions[0]->body->body.empty());
    return *p.unit->functions[0]->body->body[0];
}

const Expr& firstExpr(const Parsed& p) {
    const Stmt& s = firstStmt(p);
    REQUIRE(s.kind == StmtKind::Expr);
    return *static_cast<const ExprStmt&>(s).expr;
}
} // namespace

TEST_SUITE("parser") {

TEST_CASE("function with parameters") {
    auto p = parse("void cast(Mage& me, World& world) { }");
    CHECK(p.diags.empty());
    REQUIRE(p.unit->functions.size() == 1);
    const auto& f = *p.unit->functions[0];
    CHECK(f.name == "cast");
    CHECK(f.returnSpec.name == "void");
    REQUIRE(f.params.size() == 2);
    CHECK(f.params[0].typeSpec.name == "Mage");
    CHECK(f.params[0].typeSpec.isRef);
    CHECK(f.params[1].name == "world");
}

TEST_CASE("operator precedence: 1 + 2 * 3") {
    auto p = parse("void f() { 1 + 2 * 3; }");
    const auto& e = firstExpr(p);
    REQUIRE(e.kind == ExprKind::Binary);
    const auto& b = static_cast<const BinaryExpr&>(e);
    CHECK(b.op == Op::Add);
    REQUIRE(b.rhs->kind == ExprKind::Binary);
    CHECK(static_cast<const BinaryExpr&>(*b.rhs).op == Op::Mul);
}

TEST_CASE("left associativity: 10 - 3 - 2") {
    auto p = parse("void f() { 10 - 3 - 2; }");
    const auto& b = static_cast<const BinaryExpr&>(firstExpr(p));
    CHECK(b.op == Op::Sub);
    CHECK(b.lhs->kind == ExprKind::Binary);
    CHECK(b.rhs->kind == ExprKind::IntLit);
}

TEST_CASE("assignment is right associative") {
    auto p = parse("void f() { a = b = 3; }");
    const auto& a = static_cast<const AssignExpr&>(firstExpr(p));
    CHECK(a.value->kind == ExprKind::Assign);
}

TEST_CASE("logical operators bind weaker than comparison") {
    auto p = parse("void f() { a < 1 && b > 2 || c; }");
    const auto& o = static_cast<const BinaryExpr&>(firstExpr(p));
    CHECK(o.op == Op::Or);
    CHECK(static_cast<const BinaryExpr&>(*o.lhs).op == Op::And);
}

TEST_CASE("ternary operator") {
    auto p = parse("void f() { x = a > b ? a : b; }");
    const auto& a = static_cast<const AssignExpr&>(firstExpr(p));
    CHECK(a.value->kind == ExprKind::Conditional);
}

TEST_CASE("declaration with multiple declarators") {
    auto p = parse("void f() { int a = 1, b, c = a + 1; }");
    const auto& s = firstStmt(p);
    REQUIRE(s.kind == StmtKind::Decl);
    const auto& d = static_cast<const DeclStmt&>(s);
    CHECK(d.typeSpec.name == "int");
    REQUIRE(d.declarators.size() == 3);
    CHECK(d.declarators[1].init == nullptr);
    CHECK(d.declarators[2].init != nullptr);
}

TEST_CASE("const and auto declarations") {
    auto p = parse("void f() { const double pi = 3.14; auto x = 2; }");
    CHECK(p.diags.empty());
    const auto& d = static_cast<const DeclStmt&>(firstStmt(p));
    CHECK(d.typeSpec.isConst);
    CHECK(d.typeSpec.name == "double");
}

TEST_CASE("host pointer declaration and arrow call") {
    auto p = parse("void f() { Enemy* e = world.nearestEnemy(); e->pos(); }");
    CHECK(p.diags.empty());
    const auto& d = static_cast<const DeclStmt&>(firstStmt(p));
    CHECK(d.typeSpec.name == "Enemy");
    CHECK(d.declarators[0].pointerDepth == 1);
    const auto& body = p.unit->functions[0]->body->body;
    const auto& call = static_cast<const CallExpr&>(*static_cast<const ExprStmt&>(*body[1]).expr);
    REQUIRE(call.callee->kind == ExprKind::Member);
    CHECK(static_cast<const MemberExpr&>(*call.callee).arrow);
}

TEST_CASE("scoped enum name") {
    auto p = parse("void f() { me.shoot(Element::Fire, d, 10); }");
    const auto& call = static_cast<const CallExpr&>(firstExpr(p));
    REQUIRE(call.args.size() == 3);
    REQUIRE(call.args[0]->kind == ExprKind::Name);
    CHECK(static_cast<const NameExpr&>(*call.args[0]).full() == "Element::Fire");
}

TEST_CASE("if / else if / else") {
    auto p = parse("void f() { if (a) x = 1; else if (b) x = 2; else { x = 3; } }");
    CHECK(p.diags.empty());
    const auto& s = static_cast<const IfStmt&>(firstStmt(p));
    REQUIRE(s.otherwise != nullptr);
    CHECK(s.otherwise->kind == StmtKind::If);
}

TEST_CASE("for, while, do-while, break, continue") {
    auto p = parse(R"(
        void f() {
            for (int i = 0; i < 5; i++) { if (i == 2) continue; }
            while (true) break;
            do { x--; } while (x > 0);
        })");
    CHECK(p.diags.empty());
    const auto& b = p.unit->functions[0]->body->body;
    CHECK(b[0]->kind == StmtKind::For);
    CHECK(b[1]->kind == StmtKind::While);
    CHECK(b[2]->kind == StmtKind::DoWhile);
}

TEST_CASE("for with empty clauses") {
    auto p = parse("void f() { for (;;) { break; } }");
    CHECK(p.diags.empty());
    const auto& s = static_cast<const ForStmt&>(firstStmt(p));
    CHECK(s.init == nullptr);
    CHECK(s.cond == nullptr);
    CHECK(s.step == nullptr);
}

TEST_CASE("switch with cases") {
    auto p = parse("void f() { switch (x) { case 1: y = 1; break; case 2: default: y = 0; } }");
    CHECK(p.diags.empty());
    CHECK(firstStmt(p).kind == StmtKind::Switch);
}

TEST_CASE("casts: static_cast, C-style and functional") {
    auto p = parse("void f() { a = static_cast<double>(x) + (double)y + int(z); }");
    CHECK(p.diags.empty());
    const auto& a = static_cast<const AssignExpr&>(firstExpr(p));
    const auto& sum = static_cast<const BinaryExpr&>(*a.value);
    CHECK(sum.rhs->kind == ExprKind::Cast);
    const auto& inner = static_cast<const BinaryExpr&>(*sum.lhs);
    CHECK(inner.lhs->kind == ExprKind::Cast);
    CHECK(inner.rhs->kind == ExprKind::Cast);
}

TEST_CASE("brace init of a known type") {
    auto p = parse("void f() { Vec2 v{1, 2}; v = Vec2{3, 4}; }");
    CHECK(p.diags.empty());
    const auto& d = static_cast<const DeclStmt&>(firstStmt(p));
    CHECK(d.declarators[0].braceInit);
    CHECK(d.declarators[0].ctorArgs.size() == 2);
}

TEST_CASE("prefix and postfix increment") {
    auto p = parse("void f() { ++i; i++; }");
    CHECK(p.diags.empty());
    const auto& b = p.unit->functions[0]->body->body;
    CHECK(static_cast<const ExprStmt&>(*b[0]).expr->kind == ExprKind::Unary);
    CHECK(static_cast<const ExprStmt&>(*b[1]).expr->kind == ExprKind::Postfix);
}

TEST_CASE("global variable and using namespace std") {
    auto p = parse("using namespace std; int counter = 0; int get() { return counter; }");
    CHECK(p.diags.empty());
    CHECK(p.unit->usingNamespaceStd);
    CHECK(p.unit->globals.size() == 1);
    CHECK(p.unit->functions.size() == 1);
}

TEST_CASE("missing semicolon is reported at end of previous token") {
    auto p = parse("void f() {\n  int a = 5\n  a = 3;\n}");
    REQUIRE(p.diags.size() == 1);
    CHECK(p.diags[0].code == "missing_semicolon");
    CHECK(p.diags[0].line == 2);
    CHECK(p.diags[0].col == 12);
}

TEST_CASE("missing closing parenthesis") {
    auto p = parse("void f() {\n  me.heal(5;\n}");
    REQUIRE(!p.diags.empty());
    CHECK(p.diags[0].code == "expected_token");
    CHECK(p.diags[0].line == 2);
}

TEST_CASE("missing closing brace") {
    auto p = parse("void f() {\n  int a = 1;\n");
    REQUIRE(!p.diags.empty());
    CHECK(p.diags[0].code == "expected_token");
}

TEST_CASE("parser recovers and reports multiple errors") {
    auto p = parse("void f() {\n  int a = ;\n  int b = 2;\n  b = * ;\n}");
    CHECK(p.diags.size() == 2);
    CHECK(p.diags[0].line == 2);
    CHECK(p.diags[1].line == 4);
}

TEST_CASE("unknown type in declaration still parses as declaration") {
    auto p = parse("void f() { Foo x = 1; }");
    CHECK(p.diags.empty());
    CHECK(firstStmt(p).kind == StmtKind::Decl);
}

TEST_CASE("nested template closing >> is split") {
    auto p = parse("void f() { std::vector<std::vector<int>> grid; }");
    CHECK(p.diags.empty());
    const auto& d = static_cast<const DeclStmt&>(firstStmt(p));
    CHECK(d.typeSpec.name == "std::vector");
    REQUIRE(d.typeSpec.templateArgs.size() == 1);
    CHECK(d.typeSpec.templateArgs[0].name == "std::vector");
}

TEST_CASE("string literal and print call") {
    auto p = parse("void f() { print(\"hp: \", me.hp()); }");
    CHECK(p.diags.empty());
    const auto& call = static_cast<const CallExpr&>(firstExpr(p));
    CHECK(call.args[0]->kind == ExprKind::StringLit);
}

TEST_CASE("pointer belongs to the declarator: int* a, b;") {
    auto p = parse("void f() { int* a, b; }");
    const auto& d = static_cast<const DeclStmt&>(firstStmt(p));
    CHECK(d.declarators[0].pointerDepth == 1);
    CHECK(d.declarators[1].pointerDepth == 0);
}

TEST_CASE("struct, enum, template and lambda syntax") {
    auto p = parse(R"(
        enum class Color { Red, Green };
        struct Point { int x = 0; int y; Point(int a, int b) : x(a), y(b) {} int sum() const { return x + y; } };
        class Animal { public: virtual int legs() { return 4; } private: int age; };
        class Bird : public Animal { public: int legs() override { return 2; } };
        template <typename T> T biggest(T a, T b) { return a > b ? a : b; }
        void f() {
            auto add = [&](int a, int b) -> int { return a + b; };
            int* p = new int(5);
            delete p;
            std::vector<int> v = {1, 2, 3};
            for (int x : v) { v[0] = x; }
        })");
    CHECK(p.diags.empty());
    CHECK(p.unit->enums.size() == 1);
    CHECK(p.unit->structs.size() == 3);
    CHECK(p.unit->structs[0]->methods.size() == 2);
    CHECK(p.unit->structs[2]->baseName == "Animal");
    CHECK(p.unit->functions.size() == 2);
    CHECK(p.unit->functions[0]->templateParams.size() == 1);
}

TEST_CASE("top-level statement outside function is an error") {
    auto p = parse("print(1);");
    REQUIRE(!p.diags.empty());
}

} // TEST_SUITE
