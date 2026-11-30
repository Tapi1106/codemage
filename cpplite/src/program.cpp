#include "program.hpp"

#include "interpreter.hpp"
#include "lexer.hpp"
#include "parser.hpp"
#include "sema.hpp"

#include <algorithm>
#include <cmath>
#include <map>

namespace cpplite {

using namespace detail;

FeatureFlags FeatureFlags::all() { return forPhase(8); }

FeatureFlags FeatureFlags::forPhase(int phase) {
    FeatureFlags f;
    f.conditions = phase >= 2;
    f.loops = phase >= 3;
    f.functions = phase >= 4;
    f.strings = phase >= 5;
    f.arrays = phase >= 5;
    f.references = phase >= 6;
    f.pointers = phase >= 6;
    f.classes = phase >= 7;
    f.templates = phase >= 8;
    f.lambdas = phase >= 8;
    return f;
}

Program Program::compile(const std::string& source, const FeatureFlags& flags, std::vector<Diagnostic>& out,
                         Language language) {
    auto prog = std::make_shared<CompiledProgram>();
    prog->language = language;
    prog->flags = flags;
    prog->api = installStandardApi(prog->types);

    std::vector<Diagnostic> diags;
    prog->unit = parseSource(source, language, diags, standardTypeNames());
    if (flags.classes && (source.find("Familiar") != std::string::npos || source.find("summon") != std::string::npos)) {
        auto prelude = parseSource(R"(
class Familiar {
public:
    virtual ~Familiar() = default;
    virtual void update(World& world) = 0;
    Vec2 pos() const { return __codemage_familiar_pos(); }
    void shoot(Element element, Vec2 direction, int power) {
        __codemage_familiar_shoot(element, direction, power);
    }
};
)", language, diags, standardTypeNames());
        if (!prelude->structs.empty()) {
            auto base = std::move(prelude->structs.front());
            base->isLibrary = true;
            for (auto& m : base->methods) m->isLibrary = true;
            prog->unit->structs.insert(prog->unit->structs.begin(), std::move(base));
        }
    }
    bool parseOk = std::none_of(diags.begin(), diags.end(), [](const Diagnostic& d) { return d.severity == Severity::Error; });
    if (parseOk) {
        analyze(*prog, diags);
    } else {
        prog->ok = false;
    }
    out.insert(out.end(), diags.begin(), diags.end());
    Program p;
    p.impl_ = std::move(prog);
    return p;
}

bool Program::ok() const { return impl_ && impl_->ok; }

bool Program::hasFunction(const std::string& name) const {
    return impl_ && impl_->functionsByName.count(name) > 0;
}

Language Program::language() const { return impl_ ? impl_->language : Language::Czech; }

Value Program::makeStruct(const std::string& typeName) {
    static const auto shared = [] {
        auto p = std::make_shared<CompiledProgram>();
        p->api = installStandardApi(p->types);
        return p;
    }();
    TypeRef t = shared->types.findNamed(typeName);
    return t ? defaultValue(t) : Value();
}

RunResult run(const Program& program, const std::string& entry, std::vector<Value> args, HostApi& host,
              const RunLimits& limits) {
    if (!program.ok()) {
        RunResult r;
        r.error = RuntimeErrorKind::InvalidProgram;
        Diagnostic d;
        d.line = 1;
        d.col = 1;
        d.code = "invalid_program";
        d.message = program.language() == Language::Czech ? "kouzlo obsahuje chyby a nejde seslat"
                                                           : "the spell has errors and cannot be cast";
        r.errors.push_back(d);
        return r;
    }
    return execute(program, entry, std::move(args), host, limits);
}

// ---------------------------------------------------------------- počítání příkazů

namespace {

int countStmt(const Stmt& s);

int countExpr(const Expr* e) {
    if (!e) return 0;
    // Lambda uvnitř výrazu nesmí obejít limit řádků – její příkazy se počítají.
    switch (e->kind) {
    case ExprKind::Lambda: {
        const auto& l = static_cast<const LambdaExpr&>(*e);
        return l.function && l.function->body ? countStmt(*l.function->body) : 0;
    }
    case ExprKind::Unary:
    case ExprKind::Postfix: return countExpr(static_cast<const UnaryExpr*>(e)->operand.get());
    case ExprKind::Binary: {
        const auto* b = static_cast<const BinaryExpr*>(e);
        return countExpr(b->lhs.get()) + countExpr(b->rhs.get());
    }
    case ExprKind::Assign: {
        const auto* a = static_cast<const AssignExpr*>(e);
        return countExpr(a->target.get()) + countExpr(a->value.get());
    }
    case ExprKind::Conditional: {
        const auto* c = static_cast<const ConditionalExpr*>(e);
        return countExpr(c->cond.get()) + countExpr(c->then.get()) + countExpr(c->otherwise.get());
    }
    case ExprKind::Call: {
        const auto* c = static_cast<const CallExpr*>(e);
        int n = countExpr(c->callee.get());
        for (const auto& a : c->args) n += countExpr(a.get());
        return n;
    }
    case ExprKind::Member: return countExpr(static_cast<const MemberExpr*>(e)->object.get());
    case ExprKind::Index: {
        const auto* i = static_cast<const IndexExpr*>(e);
        return countExpr(i->object.get()) + countExpr(i->index.get());
    }
    case ExprKind::Cast: return countExpr(static_cast<const CastExpr*>(e)->operand.get());
    case ExprKind::InitList: {
        int n = 0;
        for (const auto& el : static_cast<const InitListExpr*>(e)->elements) n += countExpr(el.get());
        return n;
    }
    case ExprKind::BraceInit: {
        int n = 0;
        for (const auto& a : static_cast<const BraceInitExpr*>(e)->args) n += countExpr(a.get());
        return n;
    }
    default: return 0;
    }
}

int countDecl(const DeclStmt& d) {
    int n = 0;
    for (const auto& dec : d.declarators) {
        n += 1 + countExpr(dec.init.get());
        for (const auto& a : dec.ctorArgs) n += countExpr(a.get());
    }
    return n;
}

int countStmt(const Stmt& s) {
    switch (s.kind) {
    case StmtKind::Block: {
        int n = 0;
        for (const auto& st : static_cast<const BlockStmt&>(s).body) n += countStmt(*st);
        return n;
    }
    case StmtKind::Expr: return 1 + countExpr(static_cast<const ExprStmt&>(s).expr.get());
    case StmtKind::Decl: return countDecl(static_cast<const DeclStmt&>(s));
    case StmtKind::Return: return 1 + countExpr(static_cast<const ReturnStmt&>(s).value.get());
    case StmtKind::Break:
    case StmtKind::Continue: return 1;
    case StmtKind::Empty:
    case StmtKind::Case: return 0;
    case StmtKind::Try: {
        const auto& t = static_cast<const TryStmt&>(s);
        int n = 1 + countStmt(*t.body);
        for (const auto& h : t.handlers) n += 1 + countStmt(*h.body);
        return n;
    }
    case StmtKind::If: {
        const auto& i = static_cast<const IfStmt&>(s);
        return 1 + countExpr(i.cond.get()) + countStmt(*i.then) + (i.otherwise ? countStmt(*i.otherwise) : 0);
    }
    case StmtKind::Switch: {
        const auto& sw = static_cast<const SwitchStmt&>(s);
        return 1 + countStmt(*sw.body);
    }
    case StmtKind::While:
    case StmtKind::DoWhile: {
        const auto& w = static_cast<const WhileStmt&>(s);
        return 1 + countExpr(w.cond.get()) + countStmt(*w.body);
    }
    case StmtKind::For: {
        const auto& f = static_cast<const ForStmt&>(s);
        // inicializace, podmínka a krok jsou součástí jednoho příkazu for
        int n = 1 + countExpr(f.cond.get()) + countExpr(f.step.get()) + countStmt(*f.body);
        if (f.init && f.init->kind == StmtKind::Decl) {
            const auto& d = static_cast<const DeclStmt&>(*f.init);
            for (const auto& dec : d.declarators) n += countExpr(dec.init.get());
        }
        return n;
    }
    case StmtKind::RangeFor: {
        const auto& r = static_cast<const RangeForStmt&>(s);
        return 1 + countExpr(r.range.get()) + countStmt(*r.body);
    }
    }
    return 0;
}

int countFunction(const FunctionDecl& fn) {
    int n = 0;
    for (const auto& p : fn.params) n += countExpr(p.defaultValue.get());
    return n + (fn.body ? countStmt(*fn.body) : 0);
}

} // namespace

int countStatements(const Program& program) {
    if (!program.impl() || !program.impl()->unit) return 0;
    const TranslationUnit& unit = *program.impl()->unit;
    int n = 0;
    for (const auto& g : unit.globals) n += countDecl(*g);
    for (const auto& f : unit.functions) n += countFunction(*f);
    for (const auto& s : unit.structs) {
        if (s->isLibrary) continue;
        n += static_cast<int>(s->fields.size());
        for (const auto& m : s->methods) n += countFunction(*m);
    }
    return n;
}

int countStatements(const Program& program, const std::string& function) {
    if (!program.impl() || !program.impl()->unit) return 0;
    int n = 0;
    for (const auto& f : program.impl()->unit->functions)
        if (f->name == function) n += countFunction(*f);
    return n;
}

// ---------------------------------------------------------------- Hack Points

int tokenDiff(const std::string& before, const std::string& after) {
    std::vector<Diagnostic> ignored;
    Lexer la(before, Language::English, ignored);
    Lexer lb(after, Language::English, ignored);
    std::vector<Token> a = la.tokenize(), b = lb.tokenize();
    a.pop_back();
    b.pop_back();
    auto same = [](const Token& x, const Token& y) { return x.kind == y.kind && x.text == y.text; };
    // Levenshtein nad tokeny: každá vložená, smazaná nebo změněná položka = 1 Hack Point.
    std::vector<int> prev(b.size() + 1), cur(b.size() + 1);
    for (size_t j = 0; j <= b.size(); ++j) prev[j] = static_cast<int>(j);
    for (size_t i = 1; i <= a.size(); ++i) {
        cur[0] = static_cast<int>(i);
        for (size_t j = 1; j <= b.size(); ++j) {
            int sub = prev[j - 1] + (same(a[i - 1], b[j - 1]) ? 0 : 1);
            cur[j] = std::min({prev[j] + 1, cur[j - 1] + 1, sub});
        }
        std::swap(prev, cur);
    }
    return prev[b.size()];
}

} // namespace cpplite

namespace cpplite::detail {

std::string CompiledProgram::enumName(const std::string& type, int ordinal) const {
    TypeRef t = types.findNamed(type);
    if (t && t->enumInfo && ordinal >= 0 && ordinal < static_cast<int>(t->enumInfo->values.size()))
        return type + "::" + t->enumInfo->values[static_cast<size_t>(ordinal)];
    return type + "(" + std::to_string(ordinal) + ")";
}

} // namespace cpplite::detail

namespace cpplite {

// ---------------------------------------------------------------- použité konstrukce

namespace {

void walkExpr(const detail::Expr* e, std::set<std::string>& out);

void walkStmt(const detail::Stmt* s, std::set<std::string>& out) {
    using namespace detail;
    if (!s) return;
    switch (s->kind) {
    case StmtKind::Block:
        for (const auto& st : static_cast<const BlockStmt*>(s)->body) walkStmt(st.get(), out);
        break;
    case StmtKind::Expr: walkExpr(static_cast<const ExprStmt*>(s)->expr.get(), out); break;
    case StmtKind::Decl:
        for (const auto& d : static_cast<const DeclStmt*>(s)->declarators) {
            walkExpr(d.init.get(), out);
            for (const auto& a : d.ctorArgs) walkExpr(a.get(), out);
            if (!d.arrayDims.empty() || d.arrayDimOmitted) out.insert("array");
            if (d.pointerDepth > 0) out.insert("pointer");
            if (d.isRefDecl) out.insert("reference");
        }
        break;
    case StmtKind::Return:
        out.insert("return");
        walkExpr(static_cast<const ReturnStmt*>(s)->value.get(), out);
        break;
    case StmtKind::If: {
        out.insert("if");
        const auto* i = static_cast<const IfStmt*>(s);
        walkExpr(i->cond.get(), out);
        walkStmt(i->then.get(), out);
        walkStmt(i->otherwise.get(), out);
        break;
    }
    case StmtKind::Switch:
        out.insert("switch");
        walkExpr(static_cast<const SwitchStmt*>(s)->cond.get(), out);
        walkStmt(static_cast<const SwitchStmt*>(s)->body.get(), out);
        break;
    case StmtKind::While:
    case StmtKind::DoWhile: {
        out.insert(s->kind == StmtKind::While ? "while" : "do");
        const auto* w = static_cast<const WhileStmt*>(s);
        walkExpr(w->cond.get(), out);
        walkStmt(w->body.get(), out);
        break;
    }
    case StmtKind::For: {
        out.insert("for");
        const auto* f = static_cast<const ForStmt*>(s);
        walkStmt(f->init.get(), out);
        walkExpr(f->cond.get(), out);
        walkExpr(f->step.get(), out);
        walkStmt(f->body.get(), out);
        break;
    }
    case StmtKind::RangeFor:
        out.insert("range_for");
        walkExpr(static_cast<const RangeForStmt*>(s)->range.get(), out);
        walkStmt(static_cast<const RangeForStmt*>(s)->body.get(), out);
        break;
    case StmtKind::Break: out.insert("break"); break;
    case StmtKind::Continue: out.insert("continue"); break;
    default: break;
    }
}

void walkExpr(const detail::Expr* e, std::set<std::string>& out) {
    using namespace detail;
    if (!e) return;
    switch (e->kind) {
    case ExprKind::Unary:
    case ExprKind::Postfix: {
        const auto* u = static_cast<const UnaryExpr*>(e);
        if (u->op == Op::Deref || u->op == Op::AddressOf) out.insert("pointer");
        walkExpr(u->operand.get(), out);
        break;
    }
    case ExprKind::Binary:
        walkExpr(static_cast<const BinaryExpr*>(e)->lhs.get(), out);
        walkExpr(static_cast<const BinaryExpr*>(e)->rhs.get(), out);
        break;
    case ExprKind::Assign:
        walkExpr(static_cast<const AssignExpr*>(e)->target.get(), out);
        walkExpr(static_cast<const AssignExpr*>(e)->value.get(), out);
        break;
    case ExprKind::Conditional: {
        out.insert("ternary");
        const auto* c = static_cast<const ConditionalExpr*>(e);
        walkExpr(c->cond.get(), out);
        walkExpr(c->then.get(), out);
        walkExpr(c->otherwise.get(), out);
        break;
    }
    case ExprKind::Call: {
        const auto* c = static_cast<const CallExpr*>(e);
        if (c->target == CallTarget::User) out.insert("call");
        walkExpr(c->callee.get(), out);
        for (const auto& a : c->args) walkExpr(a.get(), out);
        break;
    }
    case ExprKind::Member: walkExpr(static_cast<const MemberExpr*>(e)->object.get(), out); break;
    case ExprKind::Index:
        out.insert("array");
        walkExpr(static_cast<const IndexExpr*>(e)->object.get(), out);
        walkExpr(static_cast<const IndexExpr*>(e)->index.get(), out);
        break;
    case ExprKind::Cast:
        out.insert("cast");
        walkExpr(static_cast<const CastExpr*>(e)->operand.get(), out);
        break;
    case ExprKind::Lambda: out.insert("lambda"); break;
    case ExprKind::New: out.insert("new"); break;
    case ExprKind::Delete: out.insert("delete"); break;
    default: break;
    }
}

bool hasConstruct(const std::set<std::string>& used, const std::string& name) {
    if (name == "loops") return used.count("for") || used.count("while") || used.count("do") || used.count("range_for");
    if (name == "conditions") return used.count("if") || used.count("switch") || used.count("ternary");
    return used.count(name) > 0;
}

std::string constructName(const std::string& n) {
    static const std::map<std::string, std::string> cs = {
        {"loops", "cyklus"}, {"conditions", "podmínku"}, {"for", "cyklus for"}, {"while", "cyklus while"},
        {"if", "podmínku if"}, {"switch", "switch"}, {"ternary", "ternární operátor ?:"}, {"call", "volání funkce"}};
    auto it = cs.find(n);
    return it != cs.end() ? it->second : n;
}

} // namespace

std::set<std::string> usedConstructs(const Program& program) {
    std::set<std::string> out;
    if (!program.impl() || !program.impl()->unit) return out;
    const auto& unit = *program.impl()->unit;
    for (const auto& g : unit.globals) walkStmt(g.get(), out);
    for (const auto& f : unit.functions) walkStmt(f->body.get(), out);
    if (std::any_of(unit.structs.begin(), unit.structs.end(), [](const auto& record) { return !record->isLibrary; }))
        out.insert("class");
    return out;
}

// ---------------------------------------------------------------- TestRunner

TestRunResult runTests(const Program& program, const std::string& entry, const std::vector<TestCase>& tests,
                       const TestConstraints& constraints, HostApi& host) {
    TestRunResult out;
    out.statements = countStatements(program);
    if (!program.ok()) {
        out.constraintViolations.push_back("kód se nezkompiloval");
        return out;
    }
    if (constraints.maxStatements >= 0 && out.statements > constraints.maxStatements)
        out.constraintViolations.push_back("příliš mnoho příkazů: " + std::to_string(out.statements) + " / " +
                                           std::to_string(constraints.maxStatements));
    auto used = usedConstructs(program);
    for (const auto& m : constraints.mustUse)
        if (!hasConstruct(used, m)) out.constraintViolations.push_back("kód musí použít " + constructName(m));
    for (const auto& f : constraints.forbidden)
        if (hasConstruct(used, f)) out.constraintViolations.push_back("kód nesmí použít " + constructName(f));

    bool all = true;
    RunLimits limits;
    limits.maxSteps = constraints.maxSteps;
    for (const auto& t : tests) {
        TestResult tr;
        tr.visible = t.visible;
        tr.category = t.category;
        RunResult r = run(program, entry, t.args, host, limits);
        tr.actual = r.returnValue;
        tr.actualOutput = r.output;
        tr.error = r.error;
        if (!r.ok()) {
            tr.message = r.errors.empty() ? "chyba" : r.errors[0].message;
        } else {
            bool ok = true;
            if (!t.expect.isVoid()) {
                if (t.expect.isNumeric() && r.returnValue.isNumeric())
                    ok = std::abs(t.expect.asDouble() - r.returnValue.asDouble()) < 1e-6;
                else
                    ok = t.expect == r.returnValue;
            }
            if (!t.expectOutput.empty()) ok = ok && r.output == t.expectOutput;
            if (ok && constraints.noLeaks && r.leakedBlocks > 0) {
                ok = false;
                tr.error = RuntimeErrorKind::MemoryLeak;
                tr.message = "únik paměti: " + std::to_string(r.leakedBlocks) +
                             (r.leakedBlocks == 1 ? " blok new zůstal" : " bloky new zůstaly") + " bez delete";
            }
            tr.passed = ok;
        }
        all = all && tr.passed;
        out.results.push_back(std::move(tr));
    }
    out.passed = all && out.constraintViolations.empty();
    return out;
}

} // namespace cpplite
