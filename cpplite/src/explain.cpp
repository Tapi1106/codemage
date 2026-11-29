// „Vysvětli řádek“ (DESIGN_ONBOARDING §5): česká věta pro příkaz na daném řádku,
// generovaná šablonami podle typu uzlu AST.
#include "program.hpp"

#include <string>

namespace cpplite {

namespace {

using namespace detail;

std::string text(const Expr& e);

std::string args(const std::vector<ExprPtr>& a) {
    std::string s;
    for (size_t i = 0; i < a.size(); ++i) s += (i ? ", " : "") + text(*a[i]);
    return s;
}

std::string text(const Expr& e) {
    switch (e.kind) {
    case ExprKind::IntLit:
    case ExprKind::DoubleLit:
    case ExprKind::BoolLit: return static_cast<const LiteralExpr&>(e).value.toString();
    case ExprKind::CharLit: return "'" + static_cast<const LiteralExpr&>(e).value.toString() + "'";
    case ExprKind::StringLit: return "\"" + static_cast<const LiteralExpr&>(e).value.toString() + "\"";
    case ExprKind::Nullptr: return "nullptr";
    case ExprKind::This: return "this";
    case ExprKind::Name: return static_cast<const NameExpr&>(e).full();
    case ExprKind::Unary: {
        const auto& u = static_cast<const UnaryExpr&>(e);
        return std::string(opSpelling(u.op)) + text(*u.operand);
    }
    case ExprKind::Postfix: {
        const auto& u = static_cast<const UnaryExpr&>(e);
        return text(*u.operand) + opSpelling(u.op);
    }
    case ExprKind::Binary: {
        const auto& b = static_cast<const BinaryExpr&>(e);
        return text(*b.lhs) + " " + opSpelling(b.op) + " " + text(*b.rhs);
    }
    case ExprKind::Assign: {
        const auto& a = static_cast<const AssignExpr&>(e);
        return text(*a.target) + " " + opSpelling(a.op) + " " + text(*a.value);
    }
    case ExprKind::Conditional: {
        const auto& c = static_cast<const ConditionalExpr&>(e);
        return text(*c.cond) + " ? " + text(*c.then) + " : " + text(*c.otherwise);
    }
    case ExprKind::Call: {
        const auto& c = static_cast<const CallExpr&>(e);
        return text(*c.callee) + "(" + args(c.args) + ")";
    }
    case ExprKind::Member: {
        const auto& m = static_cast<const MemberExpr&>(e);
        return text(*m.object) + (m.arrow ? "->" : ".") + m.name;
    }
    case ExprKind::Index: {
        const auto& i = static_cast<const IndexExpr&>(e);
        return text(*i.object) + "[" + text(*i.index) + "]";
    }
    case ExprKind::Cast: {
        const auto& c = static_cast<const CastExpr&>(e);
        return "static_cast<" + (c.type ? c.type->name : c.target.name) + ">(" + text(*c.operand) + ")";
    }
    case ExprKind::BraceInit: {
        const auto& b = static_cast<const BraceInitExpr&>(e);
        return b.typeSpec.name + "{" + args(b.args) + "}";
    }
    case ExprKind::InitList: return "{" + args(static_cast<const InitListExpr&>(e).elements) + "}";
    default: return "…";
    }
}

std::string typeWord(const TypeRef& t) {
    if (!t) return "";
    switch (t->kind) {
    case Type::Kind::Int: return "int (celé číslo)";
    case Type::Kind::UInt: return "unsigned (celé číslo bez znaménka)";
    case Type::Kind::Double: return "double (desetinné číslo)";
    case Type::Kind::Bool: return "bool (pravda/nepravda)";
    case Type::Kind::Char: return "char (jeden znak)";
    default: return t->name;
    }
}

std::string explainExpr(const Expr& e) {
    if (e.kind == ExprKind::Assign) {
        const auto& a = static_cast<const AssignExpr&>(e);
        std::string t = text(*a.target), v = text(*a.value);
        switch (a.op) {
        case Op::Assign: return "Uloží do " + t + " hodnotu " + v + ". Co v " + t + " bylo předtím, se přepíše.";
        case Op::AddAssign: return "Přičte " + v + " k " + t + " (totéž jako " + t + " = " + t + " + " + v + ").";
        case Op::SubAssign: return "Odečte " + v + " od " + t + " (totéž jako " + t + " = " + t + " - " + v + ").";
        case Op::MulAssign: return "Vynásobí " + t + " číslem " + v + " (totéž jako " + t + " = " + t + " * " + v + ").";
        case Op::DivAssign: return "Vydělí " + t + " číslem " + v + " (totéž jako " + t + " = " + t + " / " + v + ").";
        case Op::ModAssign: return "Uloží do " + t + " zbytek po dělení " + v + ".";
        default: return "Změní " + t + " pomocí operátoru " + opSpelling(a.op) + ".";
        }
    }
    if (e.kind == ExprKind::Postfix || e.kind == ExprKind::Unary) {
        const auto& u = static_cast<const UnaryExpr&>(e);
        if (u.op == Op::PostInc || u.op == Op::PreInc) return "Zvětší " + text(*u.operand) + " o 1.";
        if (u.op == Op::PostDec || u.op == Op::PreDec) return "Zmenší " + text(*u.operand) + " o 1.";
    }
    if (e.kind == ExprKind::Call) {
        const auto& c = static_cast<const CallExpr&>(e);
        std::string name = text(*c.callee);
        std::string a = c.args.empty() ? "bez argumentů" : "s argumenty: " + args(c.args);
        if (c.target == CallTarget::Method && c.callee->kind == ExprKind::Member)
            return "Zavolá " + name + " " + a + ". Tečka znamená: použij schopnost objektu " +
                   text(*static_cast<const MemberExpr&>(*c.callee).object) + ".";
        if (c.target == CallTarget::User) return "Zavolá tvou funkci " + name + " " + a + ".";
        return "Zavolá " + name + " " + a + ".";
    }
    return "Vyhodnotí výraz " + text(e) + ".";
}

std::string explainStmt(const Stmt& s) {
    switch (s.kind) {
    case StmtKind::Decl: {
        const auto& d = static_cast<const DeclStmt&>(s);
        std::string out;
        for (const auto& dec : d.declarators) {
            std::string kind = dec.isConst ? "konstantu (nejde změnit) " : (dec.isRef ? "referenci (jiné jméno pro proměnnou) " : "proměnnou (krabičku) ");
            std::string t = d.typeSpec.isAuto() ? "auto – typ " + (dec.type ? dec.type->name : std::string("?")) + " se odvodí z hodnoty"
                                                : typeWord(dec.type);
            out += (out.empty() ? "" : " ") + std::string("Vytvoří ") + kind + dec.name + " typu " + t;
            if (dec.init) out += " a vloží do ní " + text(*dec.init) + ".";
            else if (dec.hasCtorArgs) out += " z hodnot (" + args(dec.ctorArgs) + ").";
            else if (dec.type && dec.type->isScalar()) out += " bez počáteční hodnoty – než ji přečteš, musíš do ní něco uložit.";
            else out += " s výchozími hodnotami.";
        }
        return out;
    }
    case StmtKind::Expr: return explainExpr(*static_cast<const ExprStmt&>(s).expr);
    case StmtKind::Return: {
        const auto& r = static_cast<const ReturnStmt&>(s);
        if (!r.value) return "Ukončí funkci (nic nevrací).";
        return "Vrátí hodnotu " + text(*r.value) + " tomu, kdo funkci zavolal, a funkce tím skončí.";
    }
    case StmtKind::If: {
        const auto& i = static_cast<const IfStmt&>(s);
        std::string out = "Když platí podmínka " + text(*i.cond) + ", provede to, co následuje";
        if (i.then->kind != StmtKind::Block && i.then->loc.line == s.loc.line)
            out += " (" + explainStmt(*i.then) + ")";
        out += i.otherwise ? ", jinak větev else." : ".";
        return out;
    }
    case StmtKind::While: {
        const auto& w = static_cast<const WhileStmt&>(s);
        return "Opakuje tělo cyklu, dokud platí podmínka " + text(*w.cond) + ".";
    }
    case StmtKind::DoWhile: {
        const auto& w = static_cast<const WhileStmt&>(s);
        return "Provede tělo aspoň jednou a pak ho opakuje, dokud platí " + text(*w.cond) + ".";
    }
    case StmtKind::For: {
        const auto& f = static_cast<const ForStmt&>(s);
        std::string out = "Opakuje: na začátku ";
        out += f.init ? explainStmt(*f.init) : std::string("nic nepřipraví.");
        out += " Dokud platí " + (f.cond ? text(*f.cond) : std::string("true")) + ", provede tělo";
        out += f.step ? " a potom " + text(*f.step) + "." : ".";
        if (f.body->kind != StmtKind::Block && f.body->loc.line == s.loc.line) out += " Tělo: " + explainStmt(*f.body);
        return out;
    }
    case StmtKind::Switch: return "Vybere větev case podle hodnoty " + text(*static_cast<const SwitchStmt&>(s).cond) + ".";
    case StmtKind::Case: {
        const auto& c = static_cast<const CaseStmt&>(s);
        return c.value ? "Sem skočí switch, když je hodnota " + text(*c.value) + "." : "Sem skočí switch, když nesedí žádný case.";
    }
    case StmtKind::Break: return "Okamžitě ukončí nejbližší cyklus nebo switch.";
    case StmtKind::Continue: return "Přeskočí zbytek těla a pokračuje dalším kolem cyklu.";
    case StmtKind::Empty: return "Prázdný příkaz – samotný středník nic nedělá.";
    default: return {};
    }
}

const Stmt* findStmt(const Stmt& s, int line) {
    if (s.kind != StmtKind::Block && s.loc.line == line) return &s;
    auto inner = [&](const Stmt* c) -> const Stmt* { return c ? findStmt(*c, line) : nullptr; };
    switch (s.kind) {
    case StmtKind::Block:
        for (const auto& c : static_cast<const BlockStmt&>(s).body)
            if (const Stmt* f = findStmt(*c, line)) return f;
        return nullptr;
    case StmtKind::If: {
        const auto& i = static_cast<const IfStmt&>(s);
        if (const Stmt* f = inner(i.then.get())) return f;
        return inner(i.otherwise.get());
    }
    case StmtKind::While:
    case StmtKind::DoWhile: return inner(static_cast<const WhileStmt&>(s).body.get());
    case StmtKind::For: return inner(static_cast<const ForStmt&>(s).body.get());
    case StmtKind::Switch: return inner(static_cast<const SwitchStmt&>(s).body.get());
    default: return nullptr;
    }
}

std::string explainFunction(const FunctionDecl& fn) {
    std::string out = "Začátek funkce " + fn.name + " – svitku s recepturou, který jde zavolat jménem.";
    if (fn.params.empty()) out += " Nemá žádné parametry.";
    else {
        out += " Dostane: ";
        for (size_t i = 0; i < fn.params.size(); ++i) {
            const Param& p = fn.params[i];
            out += (i ? ", " : "") + p.name + " (" + (p.type ? p.type->name : p.typeSpec.name) + (p.isRef ? ", referencí" : "") + ")";
        }
        out += ".";
    }
    if (!fn.returnType || fn.returnType->kind == Type::Kind::Void) out += " Nic nevrací (void).";
    else out += " Vrací " + typeWord(fn.returnType) + ".";
    return out;
}

} // namespace

std::string explainLine(const Program& program, int line) {
    if (!program.impl() || !program.impl()->unit) return {};
    const TranslationUnit& unit = *program.impl()->unit;
    for (const auto& g : unit.globals)
        if (g->loc.line == line) return explainStmt(*g) + " Je globální – vidí ji všechny funkce.";
    for (const auto& f : unit.functions) {
        if (f->loc.line == line) return explainFunction(*f);
        if (f->body)
            if (const Stmt* s = findStmt(*f->body, line)) return explainStmt(*s);
    }
    return {};
}

} // namespace cpplite
