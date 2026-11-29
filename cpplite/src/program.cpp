#include "program.hpp"

#include "interpreter.hpp"
#include "lexer.hpp"
#include "parser.hpp"
#include "sema.hpp"

#include <algorithm>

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
    return execute(*program.impl(), entry, std::move(args), host, limits);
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
