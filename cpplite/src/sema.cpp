#include "sema.hpp"

#include "interpreter.hpp"
#include "lexer.hpp"
#include "parser.hpp"

#include <algorithm>
#include <functional>
#include <map>
#include <optional>
#include <set>

namespace cpplite::detail {

namespace {

// ================================================================ feature flagy

enum class Feature { Conditions, Loops, Functions, Strings, Arrays, References, Pointers, Classes, Templates, Lambdas };

struct FeatureInfo {
    const char* key;
    Text message;
    Text hint;
};

const FeatureInfo& featureInfo(Feature f) {
    static const FeatureInfo table[] = {
        {"conditions", {"Podmínky ještě neovládáš.", "You have not learned conditions yet."},
         {"Najdi Strážkyni Podmínek v Lese Podmínek.", "Find the Keeper of Conditions in the Forest of Conditions."}},
        {"loops", {"Cykly ještě neovládáš.", "You have not learned loops yet."},
         {"Najdi Mistra Cyklů v Horách Opakování.", "Find the Master of Loops in the Mountains of Repetition."}},
        {"functions", {"Vlastní funkce ještě neovládáš.", "You have not learned your own functions yet."},
         {"Navštiv Archiváře v Knihovně Funkcí.", "Visit the Archivist in the Library of Functions."}},
        {"strings", {"Řetězce a znaky ještě neovládáš.", "You have not learned strings yet."},
         {"Prozkoumej Bažinu Polí.", "Explore the Swamp of Arrays."}},
        {"arrays", {"Pole a vektory ještě neovládáš.", "You have not learned arrays and vectors yet."},
         {"Prozkoumej Bažinu Polí.", "Explore the Swamp of Arrays."}},
        {"references", {"Vlastní reference ještě neovládáš.", "You have not learned references yet."},
         {"Sestup do Propasti Ukazatelů.", "Descend into the Abyss of Pointers."}},
        {"pointers", {"Ukazatele ještě neovládáš.", "You have not learned pointers yet."},
         {"Sestup do Propasti Ukazatelů.", "Descend into the Abyss of Pointers."}},
        {"classes", {"Struktury a třídy ještě neovládáš.", "You have not learned structs and classes yet."},
         {"Vydej se do Citadely Tříd.", "Travel to the Citadel of Classes."}},
        {"templates", {"Šablony ještě neovládáš.", "You have not learned templates yet."},
         {"Vystoupej na Věž Šablon.", "Climb the Tower of Templates."}},
        {"lambdas", {"Lambdy a algoritmy ještě neovládáš.", "You have not learned lambdas yet."},
         {"Vystoupej na Věž Šablon.", "Climb the Tower of Templates."}},
    };
    return table[static_cast<int>(f)];
}

bool enabled(const FeatureFlags& flags, Feature f) {
    switch (f) {
    case Feature::Conditions: return flags.conditions;
    case Feature::Loops: return flags.loops;
    case Feature::Functions: return flags.functions;
    case Feature::Strings: return flags.strings;
    case Feature::Arrays: return flags.arrays;
    case Feature::References: return flags.references;
    case Feature::Pointers: return flags.pointers;
    case Feature::Classes: return flags.classes;
    case Feature::Templates: return flags.templates;
    case Feature::Lambdas: return flags.lambdas;
    }
    return false;
}

// ================================================================ pomocné

int editDistance(const std::string& a, const std::string& b) {
    std::vector<int> prev(b.size() + 1), cur(b.size() + 1);
    for (size_t j = 0; j <= b.size(); ++j) prev[j] = static_cast<int>(j);
    for (size_t i = 1; i <= a.size(); ++i) {
        cur[0] = static_cast<int>(i);
        for (size_t j = 1; j <= b.size(); ++j) {
            int sub = prev[j - 1] + (a[i - 1] == b[j - 1] ? 0 : 1);
            cur[j] = std::min({prev[j] + 1, cur[j - 1] + 1, sub});
        }
        std::swap(prev, cur);
    }
    return prev[b.size()];
}

std::string closest(const std::string& name, const std::vector<std::string>& candidates) {
    std::string best;
    int bestDist = std::max(1, static_cast<int>(name.size()) / 3) + 1;
    for (const auto& c : candidates) {
        int d = editDistance(name, c);
        if (d < bestDist) {
            bestDist = d;
            best = c;
        }
    }
    return best;
}

std::string q(const std::string& s) { return "'" + s + "'"; }

// Ukázková hodnota výčtu do nápovědy (druhá hodnota, u herních výčtů první „zajímavá“).
TypeRef innermost(TypeRef t) {
    while (t->kind == Type::Kind::Array) t = t->elem;
    return t;
}

std::string enumExample(const TypeRef& t) {
    const auto& v = t->enumInfo->values;
    return v.empty() ? std::string("…") : v[v.size() > 1 ? 1 : 0];
}

std::string exprText(const Expr& e) {
    if (e.kind == ExprKind::Name) return static_cast<const NameExpr&>(e).full();
    if (e.kind == ExprKind::This) return "this";
    return "…";
}

struct Symbol {
    TypeRef type;
    int slot = -1;
    bool global = false;
    bool isRef = false;
    bool isConst = false;
    bool capturedCopy = false;   // lambda: kopie zachycené proměnné
    Value constant;      // Void = není konstanta
};

// ================================================================ analyzátor

class Analyzer {
public:
    Analyzer(CompiledProgram& prog, std::vector<Diagnostic>& diags)
        : prog_(prog), t_(prog.types), api_(prog.api), diags_(diags), lang_(prog.language), flags_(prog.flags) {}

    void run();

private:
    struct FnCtx {
        FunctionDecl* fn = nullptr;
        int nextSlot = 0;
        int maxSlot = 0;
        int loopDepth = 0;
        int switchDepth = 0;
        TypeRef returnType;
        bool deduceReturn = false;
        bool allowObject = false;
    };

    // ------------------------------------------------------------ hlášení
    void error(SourceLoc loc, const std::string& code, Text msg, Text hint = {}) {
        diags_.push_back(makeDiagnostic(lang_, loc, code, msg, hint));
        ++errors_;
    }
    void warning(SourceLoc loc, const std::string& code, Text msg, Text hint = {}) {
        diags_.push_back(makeDiagnostic(lang_, loc, code, msg, hint, Severity::Warning));
    }
    bool require(Feature f, SourceLoc loc) {
        if (enabled(flags_, f)) return true;
        const FeatureInfo& info = featureInfo(f);
        if (reportedFeatures_.insert(info.key).second)
            error(loc, std::string("feature_locked.") + info.key, info.message, info.hint);
        else
            ++errors_;
        return false;
    }
    void notImplemented(SourceLoc loc, const char* what) {
        error(loc, "not_implemented",
              {std::string("'") + what + "' zatím interpret nepodporuje", std::string("'") + what + "' is not supported yet"});
    }

    // ------------------------------------------------------------ scopes
    void pushScope() { scopes_.emplace_back(); }
    void popScope() { scopes_.pop_back(); }
    const Symbol* lookup(const std::string& name) const {
        for (auto it = scopes_.rbegin(); it != scopes_.rend(); ++it) {
            auto f = it->find(name);
            if (f != it->end()) return &f->second;
        }
        return nullptr;
    }
    Symbol* declare(const std::string& name, SourceLoc loc, Symbol sym) {
        auto& scope = scopes_.back();
        if (scope.count(name)) {
            error(loc, "redeclared", {"proměnná " + q(name) + " už je v tomto bloku deklarovaná",
                                      "variable " + q(name) + " is already declared in this scope"},
                  {"Použij jiné jméno, nebo odstraň typ a jen přiřaď hodnotu: " + name + " = …;",
                   "Use a different name, or drop the type to just assign: " + name + " = …;"});
            return &scope[name];
        }
        if (sym.global) {
            sym.slot = prog_.globalCount++;
        } else {
            sym.slot = ctx_->nextSlot++;
            ctx_->maxSlot = std::max(ctx_->maxSlot, ctx_->nextSlot);
        }
        return &(scope[name] = std::move(sym));
    }
    std::vector<std::string> visibleNames() const {
        std::vector<std::string> names;
        for (const auto& s : scopes_)
            for (const auto& [n, sym] : s) names.push_back(n);
        for (const auto& [n, fns] : prog_.functionsByName) names.push_back(n);
        return names;
    }

    // ------------------------------------------------------------ typy
    TypeRef resolveType(const TypeSpec& spec, bool isParam = false);
    bool isApiRefType(const TypeRef& t) const {
        return t->kind == Type::Kind::HostClass || (t->kind == Type::Kind::Struct && t->structInfo->builtin);
    }
    TypeRef promote(const TypeRef& a) const {
        if (a->kind == Type::Kind::Double) return t_.doubleType();
        if (a->kind == Type::Kind::LongLong) return t_.longLongType();
        return a->kind == Type::Kind::UInt ? t_.uintType() : t_.intType();
    }
    // Obvyklé aritmetické konverze C++: double > long long > unsigned int > int.
    TypeRef common(const TypeRef& a, const TypeRef& b) const {
        if (a->kind == Type::Kind::Double || b->kind == Type::Kind::Double) return t_.doubleType();
        if (a->kind == Type::Kind::LongLong || b->kind == Type::Kind::LongLong) return t_.longLongType();
        if (a->kind == Type::Kind::UInt || b->kind == Type::Kind::UInt) return t_.uintType();
        return t_.intType();
    }
    // Svitky: je funkce herního API odemčená?
    bool apiAllowed(const std::string& name) const {
        if (flags_.allowedApi.empty()) return true;
        for (const auto& a : flags_.allowedApi)
            if (a == name) return true;
        return false;
    }
    void requireScroll(const std::string& name, SourceLoc loc) {
        if (apiAllowed(name)) return;
        error(loc, "scroll_locked", {"Tenhle svitek ještě nemáš: " + name, "You don't have this scroll yet: " + name},
              {"Svitky s novými kouzly získáš od mistrů, za úkoly a od bossů.", "Scrolls are earned from masters, quests and bosses."});
    }
    bool isVec2(const TypeRef& t) const { return t == api_.vec2; }

    // ------------------------------------------------------------ výrazy
    TypeRef check(Expr& e);
    TypeRef checkName(NameExpr& n);
    TypeRef checkUnary(UnaryExpr& u);
    TypeRef checkBinary(BinaryExpr& b);
    TypeRef binaryResult(Op op, const TypeRef& l, const TypeRef& r, SourceLoc loc, bool report);
    TypeRef checkAssign(AssignExpr& a);
    TypeRef checkConditional(ConditionalExpr& c);
    TypeRef checkCall(CallExpr& c);
    TypeRef checkMemberCall(CallExpr& c, MemberExpr& m);
    TypeRef checkMemberObject(MemberExpr& m);
    TypeRef checkThis(Expr& expr, bool receiver);
    StructInfo* currentRecord() const { return ctx_ && ctx_->allowObject ? ctx_->fn->owner : nullptr; }
    // přístup ke členu: public všude, protected ve třídě a potomcích, private jen ve třídě, která ho deklaruje
    bool canAccess(bool isPublic, bool isProtected, const StructInfo* owner) const {
        if (isPublic || !owner) return true;
        const StructInfo* cur = currentRecord();
        if (!cur) return false;
        if (cur == owner) return true;
        return isProtected && cur->derivesFrom(owner);
    }
    void reportAccess(SourceLoc loc, const std::string& name, const std::string& typeName, bool isProtected) {
        error(loc, "private_member", {q(name) + (isProtected ? " je chráněný (protected) člen typu " : " je neveřejný člen typu ") + q(typeName),
                                      q(name) + (isProtected ? " is a protected member of " : " is a non-public member of ") + q(typeName)},
              {isProtected ? Text{"protected člen může používat jen třída a její potomci.", "A protected member is only usable in the class and its descendants."}
                           : Text{"private člen může používat jen sama třída – ani potomek ne.", "A private member is only usable in its own class – not even descendants."}});
    }
    TypeRef checkUserCall(CallExpr& c, const std::string& name, const std::vector<FunctionDecl*>& overloads,
                          CallTarget target = CallTarget::User, bool constReceiver = false);
    TypeRef checkRecordCall(CallExpr& c, const StructInfo& record, const std::string& name, bool constReceiver);
    TypeRef checkMember(MemberExpr& m);
    TypeRef checkCast(CastExpr& c);
    TypeRef checkConstruct(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces = false,
                           CtorBinding* out = nullptr);
    void checkRecordInit(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces,
                         CtorBinding* out = nullptr, bool copyInit = false);
    bool resolveCtor(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces, bool copyInit,
                     CtorBinding& out);
    TypeRef resolveOperator(const std::string& sym, std::vector<ExprPtr*> operands, SourceLoc loc, OperatorBinding& out,
                            bool memberOnly = false);
    static bool isUserRecord(const TypeRef& t) { return t && t->kind == Type::Kind::Struct && !t->structInfo->builtin; }
    void requireDefault(const TypeRef& type, SourceLoc loc);
    bool requireConcrete(const TypeRef& type, SourceLoc loc) {
        TypeRef t = type;
        while (t && (t->kind == Type::Kind::Array || t->kind == Type::Kind::Vector)) t = t->elem;
        if (!t || t->kind != Type::Kind::Struct || t->structInfo->builtin || !t->structInfo->isAbstract) return true;
        error(loc, "abstract_class", {q(t->name) + " je abstraktní třída (má čistě virtuální metodu = 0) – objekt z ní nejde vytvořit",
                                      q(t->name) + " is an abstract class (it has a pure virtual method = 0) – no object can be created"},
              {"Vytvoř objekt potomka, který všechny metody = 0 implementuje, a pracuj s ním přes " + t->name + "& nebo " + t->name + "*.",
               "Create an object of a derived class that implements every = 0 method and use it through " + t->name + "& or " + t->name + "*."});
        return false;
    }
    void finishRecordCtors(StructDecl& decl);
    void checkMemberInitList(FunctionDecl& fn);
    void checkArgsAgainst(std::vector<ExprPtr>& args, const std::vector<TypeRef>& params, const std::string& fnName,
                          SourceLoc loc);
    void reportUndeclared(const NameExpr& n, bool asFunction);

    void checkInit(ExprPtr& init, const TypeRef& target, SourceLoc loc);
    void checkInitList(InitListExpr& list, const TypeRef& target);
    void checkListElement(ExprPtr& el, const TypeRef& target);
    TypeRef applyArrayDims(Declarator& dec, TypeRef type);
    void attachOutOfClassMethods();
    TypeRef checkSizeof(SizeofExpr& e);
    int sizeOf(const TypeRef& t, int* align = nullptr) const;
    void checkMemberInits(StructDecl& decl);
    void checkNarrowing(const Expr& e, const TypeRef& to);
    static ExprPtr makeInitList(std::vector<ExprPtr>& args, SourceLoc loc);
    static bool isSequence(const TypeRef& t) {
        return t && (t->kind == Type::Kind::Vector || t->kind == Type::Kind::Array);
    }
    void checkConversion(Expr& e, const TypeRef& to, SourceLoc loc);
    void checkCondition(Expr& e);
    bool contextualBool(Expr& e);
    void checkUnsequenced(const BinaryExpr& b);
    TypeRef checkStream(BinaryExpr& b, const TypeRef& l, const TypeRef& r);
    TypeRef checkIndex(IndexExpr& e);
    TypeRef checkContainerCall(CallExpr& c, MemberExpr& m, const TypeRef& base);
    TypeRef checkSmartCall(CallExpr& c, MemberExpr& m, const TypeRef& base);
    bool refBinding_ = false;     // vázání na referenci – není to kopie (unique_ptr jde předat přes const&)
    bool implicitMove_ = false;   // return lokální proměnné – v C++ se přesouvá, nekopíruje
    static bool containsUnique(const TypeRef& t) {
        if (!t) return false;
        if (t->kind == Type::Kind::SmartPtr) return !t->sharedPtr;
        if (t->kind == Type::Kind::Vector || t->kind == Type::Kind::Array) return containsUnique(t->elem);
        return false;
    }
    // unique_ptr (i uvnitř kontejneru) nejde zkopírovat z proměnné – jen přesunout přes std::move
    void checkUniqueCopy(const Expr& e, const TypeRef& to) {
        if (refBinding_ || implicitMove_ || !containsUnique(to) || !e.lvalue) return;
        error(e.loc, "unique_copy", {"std::unique_ptr nejde kopírovat – vlastník smí být jen jeden",
                                     "a std::unique_ptr cannot be copied – there can only be one owner"},
              {"Předej vlastnictví přes std::move(" + exprText(e) + ") – původní ukazatel pak bude nullptr. "
               "Kdo má jen číst, ať dostane const std::unique_ptr<…>& nebo obyčejný ukazatel z .get().",
               "Transfer ownership with std::move(" + exprText(e) + "). Readers can take a const reference or .get()."});
    }
    void checkRangeFor(RangeForStmt& r);
    // Kandidáti plného jména podle C++ hledání: nejdřív jmenné prostory aktuální funkce (zevnitř ven),
    // pak globální jméno, nakonec jmenné prostory z „using namespace X;“.
    std::vector<std::string> namespaceCandidates(const std::string& name) const {
        std::vector<std::string> out;
        if (ctx_ && ctx_->fn) {
            std::string ns = ctx_->fn->name;
            for (size_t p = ns.rfind("::"); p != std::string::npos && p > 0; p = ns.rfind("::")) {
                ns = ns.substr(0, p);
                out.push_back(ns + "::" + name);
            }
        }
        out.push_back(name);
        for (const auto& u : prog_.unit->usingNamespaces) out.push_back(u + "::" + name);
        return out;
    }
    const Symbol* lookupQualified(const std::string& name) const {
        for (const std::string& cand : namespaceCandidates(name))
            if (const Symbol* s = lookup(cand)) return s;
        return nullptr;
    }
    void checkBraces(const BlockStmt& b);
    void emptyLoopWarning(const Stmt& body) {
        warning(body.loc, "empty_loop", {"středník hned za hlavičkou cyklu – cyklus opakuje prázdný příkaz",
                                         "a semicolon right after the loop header – the loop repeats an empty statement"},
                {"Smaž ten středník, tělo cyklu patří do { … }.", "Remove that semicolon, the loop body goes in { … }."});
    }
    bool requireLValue(Expr& e, SourceLoc loc);
    std::optional<Value> constEval(const Expr& e) const;

    // ------------------------------------------------------------ příkazy
    void checkStmt(Stmt& s);
    void checkSubStmt(Stmt& s) {
        pushScope();
        int start = ctx_->nextSlot;
        checkStmt(s);
        ctx_->nextSlot = start;
        popScope();
    }
    void checkBlock(BlockStmt& b, bool newScope);
    void checkDecl(DeclStmt& d, bool global);
    void checkFunctionBody(FunctionDecl& fn);
    bool canFallThrough(const Stmt& s) const;

    void registerFunctions();
    void registerRecord(StructDecl& decl);
    void registerSignature(FunctionDecl& fn);
    void registerMethods(StructDecl& decl);

    CompiledProgram& prog_;
    TypeTable& t_;
    const StandardApi& api_;
    std::vector<Diagnostic>& diags_;
    Language lang_;
    const FeatureFlags& flags_;
    std::set<std::string> reportedFeatures_;
    std::vector<std::map<std::string, Symbol>> scopes_;
    FnCtx* ctx_ = nullptr;
    bool assignContext_ = false;
    int errors_ = 0;

    // ------------------------------------------------------------ šablony (D-056)
    std::map<std::string, StructDecl*> structTemplates_;
    std::map<std::string, std::vector<FunctionDecl*>> funcTemplates_;
    std::map<std::string, std::pair<StructDecl*, std::vector<TypeRef>>> instanceArgs_;   // "Box<int>" → (šablona, argumenty)
    std::map<std::string, FunctionDecl*> funcInstances_;
    std::set<std::string> structTemplateNames_, funcTemplateNames_;
    bool memberInitsReady_ = false;
    std::vector<StructDecl*> pendingMemberInits_;
    int instantiationDepth_ = 0;

    std::set<std::string> knownTypeNames() const;
    // lambdy (D-057)
    std::vector<const std::vector<std::map<std::string, Symbol>>*> lambdaOuter_;
    TypeRef checkLambda(LambdaExpr& l);
    void checkTry(TryStmt& t);
    void registerStdExceptions();
    void registerStdContainers();
    TypeRef checkAlgorithm(CallExpr& c, const std::string& name);
    ExprPtr makeDefaultLambda(const std::string& src, const TypeRef& e, const TypeRef& t, SourceLoc loc);
    void bindFunctionArgs(CallExpr& c, const TypeRef& t);
    void instanceNote(SourceLoc loc, const std::string& instance) {
        diags_.push_back(makeDiagnostic(lang_, loc, "template_instance_note",
                                        {"chyba výše vznikla při vytváření " + q(instance) + " odsud",
                                         "the error above happened while creating " + q(instance) + " from here"},
                                        {"Šablona se kontroluje až s dosazeným typem – tento typ nemá všechno, co šablona používá.",
                                         "A template is checked only with the type filled in – this type lacks something the template uses."},
                                        Severity::Note));
    }
    std::vector<Token> typeTokens(const TypeRef& t, const Token& at, std::vector<Diagnostic>& sink) const;
    std::vector<Token> substitute(const std::vector<Token>& src, const std::vector<std::string>& params,
                                  const std::vector<TypeRef>& args, const std::string& selfName, const std::string& mangled);
    std::unique_ptr<TranslationUnit> parseInstance(std::vector<Token> tokens, SourceLoc loc);
    TypeRef templateInstance(const std::string& name, const std::vector<TypeSpec>& args, SourceLoc loc);
    TypeRef instantiateStruct(StructDecl& tmpl, const std::vector<TypeRef>& args, SourceLoc loc);
    FunctionDecl* instantiateFunction(FunctionDecl& tmpl, const std::vector<TypeRef>& args, SourceLoc loc);
    bool unify(const TypeSpec& spec, TypeRef type, const std::vector<std::string>& params, std::map<std::string, TypeRef>& bound);
    FunctionDecl* deduceTemplate(FunctionDecl& tmpl, const std::vector<TypeSpec>& explicitArgs, const std::vector<ExprPtr>& args,
                                 SourceLoc loc);
    template <typename F>
    void withGlobalScope(F&& f) {
        auto saved = std::move(scopes_);
        scopes_.clear();
        if (!saved.empty()) scopes_.push_back(saved.front());
        FnCtx* savedCtx = ctx_;
        f();
        if (!saved.empty() && !scopes_.empty()) saved.front() = std::move(scopes_.front());
        scopes_ = std::move(saved);
        ctx_ = savedCtx;
    }
};

// ================================================================ typy

TypeRef Analyzer::resolveType(const TypeSpec& spec, bool isParam) {
    TypeRef base;
    const std::string& n = spec.name;
    bool usingStd = prog_.unit->usingNamespaceStd;
    if (n == "int") base = t_.intType();
    else if (n == "unsigned") base = t_.uintType();
    else if (n == "long long") base = t_.longLongType();
    else if (n == "double") base = t_.doubleType();
    else if (n == "bool") base = t_.boolType();
    else if (n == "void") base = t_.voidType();
    else if (n == "auto") return nullptr;   // dedukuje se z inicializátoru
    else if (n == "char") {
        base = t_.charType();   // DESIGN_ONBOARDING §14.2: char už v Regionu 1
    } else if (n == "std::ostream" || (n == "ostream" && usingStd)) {
        base = t_.ostreamType();
    } else if (n == "std::istream" || (n == "istream" && usingStd)) {
        base = t_.istreamType();
    } else if (n == "std::string" || (n == "string" && usingStd)) {
        require(Feature::Strings, spec.loc);
        base = t_.stringType();
    } else if (n == "std::initializer_list" || (n == "initializer_list" && usingStd)) {   // ve hře jako std::vector
        if (spec.templateArgs.size() != 1) return t_.error();
        TypeRef elem = resolveType(spec.templateArgs[0]);
        if (!elem || elem->isError()) return t_.error();
        base = t_.vectorOf(elem);
    } else if (n == "__cpplite_iterator" && spec.templateArgs.size() == 1) {
        TypeRef elem = resolveType(spec.templateArgs[0]);
        if (!elem || elem->isError()) return t_.error();
        base = t_.iteratorOf(elem);
    } else if (n == "std::vector" || (n == "vector" && usingStd)) {
        require(Feature::Arrays, spec.loc);
        if (spec.templateArgs.size() != 1) {
            error(spec.loc, "bad_type", {"std::vector potřebuje typ prvků, např. std::vector<int>",
                                         "std::vector needs an element type, e.g. std::vector<int>"});
            return t_.error();
        }
        TypeRef elem = resolveType(spec.templateArgs[0]);
        if (!elem || elem->isError()) return t_.error();
        base = t_.vectorOf(elem);
    } else if (n == "std::unique_ptr" || n == "std::shared_ptr") {
        require(Feature::Pointers, spec.loc);
        if (spec.templateArgs.size() != 1) return t_.error();
        TypeRef elem = resolveType(spec.templateArgs[0]);
        if (!elem || elem->isError()) return t_.error();
        base = t_.smartOf(elem, n == "std::shared_ptr");
    } else if (n == "std::array") {
        require(Feature::Arrays, spec.loc);
        if (spec.templateArgs.size() != 1) return t_.error();
        TypeRef elem = resolveType(spec.templateArgs[0]);
        if (!elem || elem->isError()) return t_.error();
        int len = spec.arrayLen;
        if (len < 0 && !spec.arrayLenName.empty()) {
            const Symbol* s = lookupQualified(spec.arrayLenName);
            if (s && s->isConst && s->constant.isNumeric()) len = s->constant.asInt();
        }
        if (len <= 0) {
            error(spec.loc, "array_size", {"velikost std::array musí být kladná konstanta", "the size of std::array must be a positive constant"},
                  {"Když velikost znáš až za běhu, použij std::vector.", "If the size is only known at run time, use std::vector."});
            return t_.error();
        }
        base = t_.stdArrayOf(elem, len);
    } else if (n == "std::function" || (n == "function" && usingStd)) {
        require(Feature::Lambdas, spec.loc);
        if (spec.templateArgs.empty()) return t_.error();
        TypeRef ret = resolveType(spec.templateArgs[0]);
        std::vector<TypeRef> params;
        std::vector<bool> refs;
        for (const auto& p : spec.funcParams) {
            params.push_back(resolveType(p, true));
            refs.push_back(p.isRef && !p.isConst && p.pointerDepth == 0);
        }
        if (!ret) return t_.error();
        for (auto& p : params)
            if (!p) return t_.error();
        base = t_.functionType(ret, params, refs);
    } else if (structTemplates_.count(n)) {
        base = templateInstance(n, spec.templateArgs, spec.loc);
        if (!base || base->isError()) return t_.error();
    } else if (TypeRef named = t_.findNamed(n)) {
        base = named;
    } else if (TypeRef stdNamed = usingStd ? t_.findNamed("std::" + n) : nullptr) {   // runtime_error po using namespace std
        base = stdNamed;
    } else {
        std::vector<std::string> candidates = {"int", "double", "bool", "void", "auto", "char", "std::string",
                                               "std::vector"};
        for (const auto& name : standardTypeNames()) candidates.push_back(name);
        std::string best = closest(n, candidates);
        if (n == "string" || n == "vector")
            best = "std::" + n;
        error(spec.loc, "unknown_type", {"neznámý typ " + q(n), "unknown type " + q(n)},
              best.empty() ? Text{} : Text{"Nemyslel jsi " + q(best) + "?", "Did you mean " + q(best) + "?"});
        return t_.error();
    }

    TypeRef result = base;
    for (int i = 0; i < spec.pointerDepth; ++i) {
        bool hostHandle = i == 0 && spec.pointerDepth == 1 && base->kind == Type::Kind::HostClass;
        if (!hostHandle) require(Feature::Pointers, spec.loc);
        // const T*: const patří k objektu, na který ukazatel míří (nejvnitřnější úroveň)
        result = t_.pointerTo(result, i == 0 && spec.isConst && !hostHandle);
    }
    if (spec.isRef && !(isParam && spec.pointerDepth == 0 && isApiRefType(base))) require(Feature::References, spec.loc);
    if (result->kind == Type::Kind::Void && spec.pointerDepth == 0 && spec.isRef) return t_.error();
    return result;
}

// ================================================================ registrace

void Analyzer::registerSignature(FunctionDecl& fn) {
    if (fn.returnSpec.isRef) {
        require(Feature::References, fn.returnSpec.loc);
        fn.returnsRef = true;
        fn.returnsConstRef = fn.returnSpec.pointerDepth > 0 ? fn.returnSpec.constPointer : fn.returnSpec.isConst;
    }
    if (fn.returnSpec.isAuto()) {
        fn.returnType = nullptr;
    } else {
        fn.returnType = resolveType(fn.returnSpec);
    }
    // std::ostream& operator<<(…): proud je ve hře jediný globální objekt, vrací se hodnotou
    if (fn.returnsRef && fn.returnType && fn.returnType->kind == Type::Kind::Stream) fn.returnsRef = fn.returnsConstRef = false;
    for (auto& p : fn.params) {
        p.type = resolveType(p.typeSpec, true);
        if (!p.type) {
            error(p.typeSpec.loc, "auto_param", {"parametr nemůže mít typ auto", "a parameter cannot be auto"});
            p.type = t_.error();
        }
        if (p.type->kind == Type::Kind::Void) {
            error(p.typeSpec.loc, "void_param", {"parametr nemůže mít typ void", "a parameter cannot be void"});
            p.type = t_.error();
        }
        p.isConst = p.typeSpec.pointerDepth > 0 ? p.typeSpec.constPointer : p.typeSpec.isConst;
        p.isRef = p.typeSpec.isRef;
        if (!p.isRef && p.type && !p.type->isError() && p.typeSpec.pointerDepth == 0) requireConcrete(p.type, p.typeSpec.loc);
        p.isRvalueRef = p.typeSpec.isRvalueRef;
    }
}

void Analyzer::registerFunctions() {
    int nonTemplate = 0;
    for (auto& fnPtr : prog_.unit->functions) {
        FunctionDecl& fn = *fnPtr;
        if (!fn.templateParams.empty()) continue;   // šablona: instance vznikají při volání (instantiateFunction)
        ++nonTemplate;
        if (nonTemplate > 1) require(Feature::Functions, fn.loc);
        registerSignature(fn);
        auto& overloads = prog_.functionsByName[fn.name];
        for (FunctionDecl* other : overloads) {
            bool same = other->params.size() == fn.params.size();
            for (size_t i = 0; same && i < fn.params.size(); ++i) same = other->params[i].type == fn.params[i].type;
            if (same) {
                error(fn.loc, "duplicate_function",
                      {"funkce " + q(fn.name) + " se stejnými parametry už existuje (řádek " + std::to_string(other->loc.line) + ")",
                       "function " + q(fn.name) + " with the same parameters already exists (line " +
                           std::to_string(other->loc.line) + ")"});
                break;
            }
        }
        fn.id = static_cast<int>(prog_.functionsById.size());
        prog_.functionsById.push_back(&fn);
        overloads.push_back(&fn);
    }
}

void Analyzer::registerRecord(StructDecl& decl) {
    if (!require(Feature::Classes, decl.loc)) return;
    if (t_.findNamed(decl.name)) {
        error(decl.loc, "redeclared_type", {"typ " + q(decl.name) + " už existuje", "type " + q(decl.name) + " already exists"});
        return;
    }
    StructInfo* baseInfo = nullptr;
    if (!decl.baseName.empty()) {
        TypeRef bt = t_.findNamed(decl.baseName);
        if (!bt || bt->kind != Type::Kind::Struct || bt->structInfo->builtin) {
            error(decl.baseLoc, "unknown_type", {"předek " + q(decl.baseName) + " není známá třída (musí být definovaná dřív)",
                                                 "base " + q(decl.baseName) + " is not a known class (it must be defined earlier)"});
            return;
        }
        if (decl.baseAccess != 0) {
            notImplemented(decl.baseLoc, decl.isClass ? "neveřejná dědičnost (class dědí implicitně private – napiš : public Predek)"
                                                      : "neveřejná dědičnost");
            return;
        }
        baseInfo = bt->structInfo;
    }

    auto info = std::make_unique<StructInfo>();
    info->name = decl.name;
    info->isClass = decl.isClass;
    decl.info = info.get();
    t_.addStruct(std::move(info));  // člen smí být ukazatel na právě definovaný typ
    auto names = std::make_shared<std::vector<std::string>>();
    if (baseInfo) {
        // členy předka jsou na začátku objektu (Derived* jde použít jako Base*)
        decl.info->base = baseInfo;
        decl.info->baseFieldCount = baseInfo->fields.size();
        for (const FieldInfo& f : baseInfo->fields) {
            decl.info->fields.push_back(f);
            names->push_back(f.name);
        }
        decl.info->hasConstMember = baseInfo->hasConstMember;
        decl.info->constNeedsInit = baseInfo->constNeedsInit;
    }
    for (auto& field : decl.fields) {
        const Declarator& member = field.decl;
        int existing = decl.info->findField(member.name);
        if (existing >= static_cast<int>(decl.info->baseFieldCount)) {
            error(member.loc, "redeclared_member", {"člen " + q(member.name) + " už existuje", "member " + q(member.name) + " already exists"});
            continue;
        }
        TypeSpec spec = field.typeSpec;
        spec.pointerDepth += member.pointerDepth;
        if (member.pointerDepth > 0) spec.constPointer = member.constPointer;
        bool isConst = spec.pointerDepth > 0 ? spec.constPointer : spec.isConst;
        if (spec.pointerDepth == 0) spec.isConst = false;   // const člen: typ je stejný, zápis hlídá FieldInfo::isConst
        TypeRef type = resolveType(spec);
        if (type && type->isError()) continue;
        if (type && type->structInfo == decl.info) {
            error(member.loc, "incomplete_member", {q(decl.name) + " uvnitř vlastní definice ještě není úplný typ",
                                                      q(decl.name) + " is still incomplete inside its definition"},
                  {"Použij ukazatel, pokud má objekt odkazovat na stejný typ.", "Use a pointer to refer to the same type."});
            continue;
        }
        if (member.arrayDimOmitted) {
            error(member.loc, "array_size", {"člen pole musí mít velikost", "an array member needs a size"});
            continue;
        }
        if (type) type = applyArrayDims(const_cast<Declarator&>(member), type);
        if (!type || type->isError()) continue;
        if (member.isRefDecl) {
            notImplemented(member.loc, "referenční člen struct/class");
            continue;
        }
        if (type->kind == Type::Kind::Void || type->kind == Type::Kind::HostClass || type->kind == Type::Kind::Stream ||
            type->kind == Type::Kind::Function || type->kind == Type::Kind::Iterator) {
            notImplemented(member.loc, "typ členu struct/class");
            continue;
        }
        FieldInfo entry{member.name, type, field.isPublic};
        entry.isProtected = field.isProtected;
        entry.owner = decl.info;
        entry.isConst = isConst;
        const StructInfo* inner = nullptr;
        for (TypeRef t = type; t; t = t->kind == Type::Kind::Array ? t->elem : nullptr)
            if (t->kind == Type::Kind::Struct && !t->structInfo->builtin) inner = t->structInfo;
        if (isConst || (inner && inner->hasConstMember)) decl.info->hasConstMember = true;
        if ((isConst && !member.init && !member.hasCtorArgs) || (inner && inner->constNeedsInit))
            decl.info->constNeedsInit = true;
        names->push_back(member.name);
        decl.info->fields.push_back(std::move(entry));
    }
    decl.info->fieldNames = std::move(names);
}

TypeRef Analyzer::applyArrayDims(Declarator& dec, TypeRef type) {
if ((!dec.arrayDims.empty() || dec.arrayDimOmitted) && type) {
        if (!require(Feature::Arrays, dec.loc)) {
            type = t_.error();
        } else {
            // int a[2][3]: typ se skládá zevnitř – poslední rozměr je nejvnitřnější
            std::vector<int> dims;
            bool ok = true;
            for (auto& d : dec.arrayDims) {
                check(*d);
                auto v = constEval(*d);
                if (!v || !v->isNumeric() || v->asInt() <= 0) {
                    error(d->loc, "array_size", {"velikost pole musí být kladná konstanta (číslo nebo const)",
                                                 "the array size must be a positive constant"},
                          {"Když velikost znáš až za běhu, použij std::vector.", "If the size is only known at run time, use std::vector."});
                    ok = false;
                } else {
                    dims.push_back(v->asInt());
                }
            }
            if (dec.arrayDimOmitted) {
                int n = dec.init && dec.init->kind == ExprKind::InitList
                            ? static_cast<int>(static_cast<InitListExpr&>(*dec.init).elements.size())
                            : 0;
                if (n <= 0) {
                    error(dec.loc, "array_size", {"pole bez velikosti potřebuje seznam hodnot: int a[] = {1, 2};",
                                                  "an array without a size needs an initializer list"});
                    ok = false;
                }
                dims.insert(dims.begin(), n);
            }
            if (ok) {
                for (auto it = dims.rbegin(); it != dims.rend(); ++it) type = t_.arrayOf(type, *it);
            } else {
                type = t_.error();
            }
        }
    }
    return type;
}

// Výchozí inicializátory členů (int y = x + 1;) se kontrolují v kontextu objektu jako tělo metody
// a vyhodnocují se za běhu pro každý nový objekt v pořadí deklarace členů. Literál se spočítá hned.
void Analyzer::checkMemberInits(StructDecl& decl) {
    StructInfo* info = decl.info;
    if (!info) return;
    decl.memberInitFn = std::make_unique<FunctionDecl>();
    FunctionDecl& ctxFn = *decl.memberInitFn;
    ctxFn.loc = decl.loc;
    ctxFn.name = decl.name;
    ctxFn.owner = info;
    ctxFn.returnType = t_.voidType();
    ctxFn.analyzed = true;
    FnCtx ctx;
    ctx.fn = &ctxFn;
    ctx.returnType = t_.voidType();
    ctx.allowObject = true;
    FnCtx* saved = ctx_;
    ctx_ = &ctx;
    std::set<std::string> seen;
    for (auto& field : decl.fields) {
        Declarator& member = field.decl;
        int idx = info->findField(member.name);
        if (idx < 0) continue;
        FieldInfo& fi = info->fields[static_cast<size_t>(idx)];
        if (!seen.insert(member.name).second) continue;   // duplicitní člen už nahlásil registerRecord
        if (member.hasCtorArgs && !member.braceInit) {
            error(member.loc, "member_paren_init", {"výchozí hodnotu členu napiš za = nebo do {…}, ne do (…)",
                                                    "write a default member value after = or in {…}, not in (…)"},
                  {"Např. int x = 5; nebo int x{5};", "E.g. int x = 5; or int x{5};"});
            continue;
        }
        if (member.hasCtorArgs) {
            member.init = makeInitList(member.ctorArgs, member.loc);
            member.hasCtorArgs = false;
        }
        if (!member.init) continue;
        pushScope();
        checkInit(member.init, fi.type, member.init->loc);
        popScope();
        const Expr* init = member.init.get();
        if (init->kind == ExprKind::InitList) {
            const auto& values = static_cast<const InitListExpr&>(*init).elements;
            if (values.size() == 1 && fi.type->isScalar()) init = values.front().get();
        }
        const bool literal = init->kind == ExprKind::Nullptr || init->kind == ExprKind::IntLit ||
                             init->kind == ExprKind::DoubleLit || init->kind == ExprKind::BoolLit ||
                             init->kind == ExprKind::CharLit;
        if (literal && fi.type->isScalar()) {
            fi.initialValue = init->kind == ExprKind::Nullptr ? convertValue(Value::null(), fi.type)
                                                              : convertValue(static_cast<const LiteralExpr&>(*init).value, fi.type);
        } else {
            fi.initExpr = member.init.get();
            fi.initFn = &ctxFn;
        }
    }
    ctxFn.frameSize = ctx.maxSlot;
    ctx_ = saved;
    if (info->base)
        for (size_t i = 0; i < info->baseFieldCount; ++i) {
            info->fields[i].initExpr = info->base->fields[i].initExpr;
            info->fields[i].initFn = info->base->fields[i].initFn;
            info->fields[i].initialValue = info->base->fields[i].initialValue;
        }
    if (info->base && info->base->runtimeInit) info->runtimeInit = true;
    // souhrnné příznaky (vnořené typy jsou registrované dřív, jejich příznaky už platí)
    auto innerRecord = [](TypeRef t) -> const StructInfo* {
        while (t && t->kind == Type::Kind::Array) t = t->elem;
        return t && t->kind == Type::Kind::Struct && !t->structInfo->builtin ? t->structInfo : nullptr;
    };
    for (const FieldInfo& f : info->fields) {
        const StructInfo* inner = innerRecord(f.type);
        if (f.initExpr || (inner && inner->runtimeInit)) info->runtimeInit = true;
    }
}

// void S::f() { … } – tělo se připojí k deklaraci uvnitř třídy se stejnou hlavičkou.
void Analyzer::attachOutOfClassMethods() {
    auto sameSpec = [](const TypeSpec& a, const TypeSpec& b) {
        std::function<bool(const TypeSpec&, const TypeSpec&)> eq = [&](const TypeSpec& x, const TypeSpec& y) {
            if (x.name != y.name || x.pointerDepth != y.pointerDepth || x.isConst != y.isConst || x.isRef != y.isRef ||
                x.constPointer != y.constPointer || x.arrayLen != y.arrayLen || x.templateArgs.size() != y.templateArgs.size())
                return false;
            for (size_t i = 0; i < x.templateArgs.size(); ++i)
                if (!eq(x.templateArgs[i], y.templateArgs[i])) return false;
            return true;
        };
        return eq(a, b);
    };
    for (auto& defPtr : prog_.unit->outOfClassMethods) {
        FunctionDecl& def = *defPtr;
        if (!require(Feature::Classes, def.loc)) continue;
        StructDecl* record = nullptr;
        for (auto& st : prog_.unit->structs)
            if (st->name == def.definedOutside) record = st.get();
        if (!record) {
            error(def.loc, "unknown_type", {"typ " + q(def.definedOutside) + " neexistuje", "type " + q(def.definedOutside) + " does not exist"});
            continue;
        }
        if (def.isDestructor) {
            notImplemented(def.loc, "destruktor");
            continue;
        }
        FunctionDecl* target = nullptr;
        for (auto& m : record->methods) {
            FunctionDecl& d = *m;
            if (d.isConstructor != def.isConstructor || d.isDestructor) continue;
            if (d.name != def.name || d.isConstMethod != def.isConstMethod || d.params.size() != def.params.size()) continue;
            bool same = sameSpec(d.returnSpec, def.returnSpec);
            for (size_t i = 0; same && i < d.params.size(); ++i) same = sameSpec(d.params[i].typeSpec, def.params[i].typeSpec);
            if (same) target = &d;
        }
        if (!target) {
            error(def.loc, "no_member_decl",
                  {q(def.definedOutside + "::" + def.name) + " nemá ve třídě deklaraci se stejnými parametry",
                   q(def.definedOutside + "::" + def.name) + " has no matching declaration in the class"},
                  {"Metodu nejdřív deklaruj uvnitř třídy: " + def.name + "(…);", "Declare the method inside the class first."});
            continue;
        }
        if (target->body) {
            error(def.loc, "duplicate_function", {"metoda " + q(def.name) + " už má tělo", "method " + q(def.name) + " already has a body"});
            continue;
        }
        bool defaultsAgain = false;
        for (size_t i = 0; i < def.params.size(); ++i) {
            if (def.params[i].defaultValue) defaultsAgain = true;
            target->params[i].name = def.params[i].name;   // jména parametrů platí z definice
            target->params[i].loc = def.params[i].loc;
        }
        if (defaultsAgain)
            error(def.loc, "default_arg_redefined", {"výchozí hodnoty parametrů patří jen do deklarace ve třídě",
                                                     "default arguments belong only to the declaration in the class"});
        if (target->isDefaulted || target->isDeleted) {
            error(def.loc, "duplicate_function", {q(def.name) + " je ve třídě = default / = delete", q(def.name) + " is = default / = delete in the class"});
            continue;
        }
        target->body = std::move(def.body);
        target->memberInits = std::move(def.memberInits);
    }
}

void Analyzer::registerMethods(StructDecl& decl) {
    if (!decl.info) return;
    for (auto& ptr : decl.methods) {
        FunctionDecl& fn = *ptr;
        if (fn.isConstructor && !fn.isVirtual) {
            fn.owner = decl.info;
            registerSignature(fn);
            bool copyCtor = fn.params.size() >= 1 && fn.params[0].type && fn.params[0].type->structInfo == decl.info;
            if (copyCtor && !fn.params[0].isRef) {
                error(fn.loc, "bad_copy_ctor", {"parametr kopírovacího konstruktoru musí být reference: " + decl.name + "(const " + decl.name + "& o)",
                                                "a copy constructor parameter must be a reference: " + decl.name + "(const " + decl.name + "& o)"});
                continue;
            }
            if (copyCtor) {
                bool isMove = fn.params[0].isRvalueRef;
                if (fn.params.size() > 1 && !fn.params[1].defaultValue) {
                    error(fn.loc, "bad_copy_ctor", {"kopírovací konstruktor má jediný parametr", "a copy constructor has a single parameter"});
                    continue;
                }
                if (isMove) {
                    decl.info->moveCtor = &fn;
                } else {
                    decl.info->copyCtor = &fn;
                    if (fn.isDeleted) decl.info->copyDeleted = true;
                }
                if (fn.isDefaulted) {   // = default je totéž jako implicitní kopie / přesun
                    if (isMove) decl.info->moveCtor = nullptr; else decl.info->copyCtor = nullptr;
                    decl.info->hasDefaultedCopy = true;
                    continue;
                }
                fn.id = static_cast<int>(prog_.functionsById.size());
                prog_.functionsById.push_back(&fn);
                continue;
            }
            if (fn.isDefaulted && !fn.params.empty()) {
                error(fn.loc, "bad_default", {"= default jde jen u konstruktoru bez parametrů", "= default only works for a constructor without parameters"});
                continue;
            }
            bool dup = false;
            for (const FunctionDecl* other : decl.info->constructors) {
                bool same = other->params.size() == fn.params.size();
                for (size_t i = 0; same && i < fn.params.size(); ++i)
                    same = other->params[i].type == fn.params[i].type && other->params[i].isRef == fn.params[i].isRef;
                if (same) dup = true;
            }
            if (dup) {
                error(fn.loc, "duplicate_function", {"konstruktor se stejnými parametry už existuje", "a constructor with the same parameters already exists"});
                continue;
            }
            fn.id = static_cast<int>(prog_.functionsById.size());
            prog_.functionsById.push_back(&fn);
            decl.info->constructors.push_back(&fn);
            continue;
        }
        if (fn.isDestructor) {
            fn.owner = decl.info;
            registerSignature(fn);
            if (!fn.params.empty()) {
                error(fn.loc, "bad_destructor", {"destruktor nemá parametry: ~" + decl.name + "()", "a destructor has no parameters: ~" + decl.name + "()"});
                continue;
            }
            if (decl.info->destructor) {
                error(fn.loc, "duplicate_function", {"destruktor už existuje", "the destructor already exists"});
                continue;
            }
            if (fn.isDeleted) {
                notImplemented(fn.loc, "smazaný destruktor");
                continue;
            }
            bool baseVirtual = decl.info->base && decl.info->base->virtualDtor;
            if (fn.isVirtual || baseVirtual) decl.info->virtualDtor = true;
            if (fn.isOverride && !baseVirtual)
                error(fn.loc, "override_nothing", {"destruktor je označený override, ale předek nemá virtuální destruktor",
                                                   "the destructor is marked override, but the base has no virtual destructor"});
            if (fn.isDefaulted) continue;
            decl.info->destructor = &fn;
            fn.id = static_cast<int>(prog_.functionsById.size());
            prog_.functionsById.push_back(&fn);
            continue;
        }
        if (fn.isConstructor && fn.isVirtual) {
            error(fn.loc, "bad_virtual", {"konstruktor nemůže být virtuální", "a constructor cannot be virtual"});
            continue;
        }
        if (decl.info->findField(fn.name) >= 0) {
            error(fn.loc, "redeclared_member", {"člen " + q(fn.name) + " už existuje", "member " + q(fn.name) + " already exists"});
            continue;
        }
        fn.owner = decl.info;
        registerSignature(fn);
        for (const FunctionDecl* other : decl.info->methods) {
            bool same = fn.name == other->name && fn.isConstMethod == other->isConstMethod &&
                        fn.params.size() == other->params.size();
            for (size_t i = 0; same && i < fn.params.size(); ++i) {
                const Param& a = fn.params[i];
                const Param& b = other->params[i];
                same = a.type == b.type && a.isRef == b.isRef && (!a.isRef || a.isConst == b.isConst);
            }
            if (same) {
                error(fn.loc, "duplicate_function", {"metoda " + q(fn.name) + " se stejnými parametry už existuje",
                                                        "method " + q(fn.name) + " with the same parameters already exists"});
                break;
            }
        }
        fn.id = static_cast<int>(prog_.functionsById.size());
        prog_.functionsById.push_back(&fn);
        if (fn.name.rfind("operator", 0) == 0 && fn.name != "operator()" && fn.params.size() > 1 &&
            !(fn.name == "operator++" || fn.name == "operator--")) {
            error(fn.loc, "bad_operator", {"členský " + fn.name + " má nejvýš jeden parametr – druhý operand je objekt sám (this)",
                                           "a member " + fn.name + " has at most one parameter – the other operand is the object itself"},
                  {"Pro dva parametry napiš volnou funkci mimo třídu.", "For two parameters, write a free function outside the class."});
            continue;
        }
        decl.info->methods.push_back(&fn);
        // virtuální metody: přepis metody předka se stejnou hlavičkou je také virtuální
        if (fn.isPure && !fn.isVirtual)
            error(fn.loc, "pure_not_virtual", {"= 0 jde jen u virtuální metody (virtual … = 0;)", "= 0 only works on a virtual method"});
        for (const StructInfo* b = decl.info->base; b && !fn.overrides; b = b->base)
            for (FunctionDecl* bm : b->methods) {
                if (bm->name != fn.name || bm->isConstMethod != fn.isConstMethod || bm->params.size() != fn.params.size()) continue;
                bool same = true;
                for (size_t i = 0; same && i < fn.params.size(); ++i)
                    same = bm->params[i].type == fn.params[i].type && bm->params[i].isRef == fn.params[i].isRef;
                if (same && bm->isVirtual) {
                    fn.overrides = bm;
                    fn.isVirtual = true;
                    if (fn.returnType != bm->returnType && !fn.returnType->isError())
                        error(fn.loc, "override_return", {"přepisující metoda musí mít stejný návratový typ jako " + q(b->name + "::" + bm->name),
                                                          "the overriding method must have the same return type as " + q(b->name + "::" + bm->name)});
                    break;
                }
            }
        if (fn.isOverride && !fn.overrides)
            error(fn.loc, "override_nothing", {q(fn.name) + " je označená override, ale v předkovi není virtuální metoda se stejnou hlavičkou",
                                               q(fn.name) + " is marked override, but no base has a virtual method with the same signature"},
                  {"Zkontroluj jméno, typy parametrů i const – musí přesně sedět. A metoda předka musí být virtual.",
                   "Check the name, parameter types and const – they must match exactly. The base method must be virtual."});
        if (fn.name == "operator=" && fn.params.size() == 1 && fn.params[0].type && fn.params[0].type->structInfo == decl.info) {
            if (fn.params[0].isRvalueRef) decl.info->moveAssign = &fn;
            else {
                decl.info->copyAssign = &fn;
                if (fn.isDeleted) decl.info->copyAssignDeleted = true;
            }
            if (fn.isDefaulted) {
                if (fn.params[0].isRvalueRef) decl.info->moveAssign = nullptr; else decl.info->copyAssign = nullptr;
            }
        }
    }
}

void Analyzer::run() {
    for (const SourceLoc& loc : prog_.unit->namespaceLocs) require(Feature::Functions, loc);
    // vlastní výčty: enum class (M7a, Region 2)
    for (auto& e : prog_.unit->enums) {
        if (!require(Feature::Conditions, e->loc)) continue;
        if (!e->scoped)
            warning(e->loc, "unscoped_enum", {"starý enum bez class – funguje, ale enum class je bezpečnější",
                                              "a plain enum without class – it works, but enum class is safer"},
                    {"Hodnoty starého enum jsou vidět bez předpony (Jih místo " + e->name + "::Jih), takže se snadno pletou s jinými "
                     "jmény, a tiše se mění na čísla (int n = Jih;). Ve vlastním kódu piš enum class " + e->name +
                     " – v cizím kódu starý enum ale ještě často potkáš.",
                     "Plain enum values are visible without a prefix and silently turn into numbers. Prefer enum class " + e->name +
                     " in your own code – you will still meet plain enums in other people's code."});
        if (t_.findNamed(e->name)) {
            error(e->loc, "redeclared_type", {"typ " + q(e->name) + " už existuje", "type " + q(e->name) + " already exists"});
            continue;
        }
        auto info = std::make_unique<EnumInfo>();
        info->name = e->name;
        info->scoped = e->scoped;
        bool ok = true;
        for (size_t i = 0; i < e->values.size(); ++i) {
            if (info->find(e->values[i]) >= 0) {
                error(e->valueLocs[i], "duplicate_enum_value", {"hodnota " + q(e->values[i]) + " je ve výčtu dvakrát",
                                                                "value " + q(e->values[i]) + " appears twice"});
                ok = false;
            }
            info->values.push_back(e->values[i]);
        }
        if (ok) t_.addEnum(std::move(info));
    }
    for (auto& s : prog_.unit->structTemplates) {
        if (!require(Feature::Templates, s->loc)) continue;
        structTemplates_[s->name] = s.get();
        structTemplateNames_.insert(s->name);
    }
    for (auto& f : prog_.unit->functions)
        if (!f->templateParams.empty() && require(Feature::Templates, f->loc)) {
            funcTemplates_[f->name].push_back(f.get());
            funcTemplateNames_.insert(f->name);
        }
    if (prog_.unit->usesContainers) registerStdContainers();
    if (prog_.unit->usesExceptions) registerStdExceptions();
    for (auto& s : prog_.unit->structs) registerRecord(*s);
    if (TypeRef familiar = t_.findNamed("Familiar")) installFamiliarApi(t_, prog_.api, familiar);
    attachOutOfClassMethods();
    for (auto& s : prog_.unit->structs) registerMethods(*s);
    for (auto& s : prog_.unit->structs) finishRecordCtors(*s);

    registerFunctions();

    pushScope();   // globální scope
    FnCtx globalCtx;
    ctx_ = &globalCtx;
    for (auto& g : prog_.unit->globals) checkDecl(*g, true);
    ctx_ = nullptr;
    for (auto& st : prog_.unit->structs) checkMemberInits(*st);
    memberInitsReady_ = true;
    for (size_t i = 0; i < pendingMemberInits_.size(); ++i) checkMemberInits(*pendingMemberInits_[i]);
    pendingMemberInits_.clear();

    // index: instance šablon přidávají během kontroly další funkce
    for (size_t i = 0; i < prog_.functionsById.size(); ++i) checkFunctionBody(*prog_.functionsById[i]);
    popScope();

    std::stable_sort(diags_.begin(), diags_.end(), [](const Diagnostic& a, const Diagnostic& b) {
        return a.line != b.line ? a.line < b.line : a.col < b.col;
    });
    prog_.ok = errors_ == 0;
}

void Analyzer::checkFunctionBody(FunctionDecl& fn) {
    if (fn.analyzed || !fn.body) return;
    if (scopes_.size() > 1) {   // volá se zevnitř jiné funkce (auto, instance šablony): vidí jen globální jména
        withGlobalScope([&] { checkFunctionBody(fn); });
        return;
    }
    fn.analyzed = true;
    FnCtx ctx;
    ctx.fn = &fn;
    ctx.returnType = fn.returnType;
    ctx.deduceReturn = fn.returnType == nullptr;
    FnCtx* saved = ctx_;
    ctx_ = &ctx;
    for (auto& p : fn.params)
        if (p.defaultValue && !p.type->isError()) checkInit(p.defaultValue, p.type, p.defaultValue->loc);
    ctx.allowObject = fn.owner != nullptr;
    pushScope();
    for (auto& p : fn.params) {
        Symbol s;
        s.type = p.type;
        s.isRef = p.isRef && p.type->kind != Type::Kind::HostClass && p.type->kind != Type::Kind::Stream;
        s.isConst = p.isConst;
        s.capturedCopy = p.capturedCopy;
        if (p.name.empty()) {
            p.slot = ctx.nextSlot++;
            ctx.maxSlot = ctx.nextSlot;
            continue;
        }
        p.slot = declare(p.name, p.loc, s)->slot;
    }
    if (fn.isConstructor) checkMemberInitList(fn);
    checkBlock(*fn.body, false);
    popScope();
    if (ctx.deduceReturn && !ctx.returnType) ctx.returnType = t_.voidType();
    fn.returnType = ctx.returnType;
    fn.frameSize = ctx.maxSlot;
    if (!(fn.name == "main" && !fn.owner) && fn.returnType && fn.returnType->kind != Type::Kind::Void && !fn.returnType->isError() &&
        canFallThrough(*fn.body)) {
        SourceLoc end = fn.loc;
        warning(end, "missing_return",
                {"funkce " + q(fn.name) + " nemusí vždy vrátit hodnotu", "function " + q(fn.name) + " might not return a value"},
                {"Na konci funkce chybí return – když se k němu kód dostane, kouzlo selže.",
                 "A return is missing at the end – if the code gets there, the spell fails."});
    }
    ctx_ = saved;
}

bool Analyzer::canFallThrough(const Stmt& s) const {
    switch (s.kind) {
    case StmtKind::Return: return false;
    case StmtKind::Expr: return static_cast<const ExprStmt&>(s).expr->kind != ExprKind::Throw;
    case StmtKind::Try: {
        const auto& t = static_cast<const TryStmt&>(s);
        if (canFallThrough(*t.body)) return true;
        for (const auto& h : t.handlers)
            if (canFallThrough(*h.body)) return true;
        return false;
    }
    case StmtKind::Block: {
        for (const auto& st : static_cast<const BlockStmt&>(s).body)
            if (!canFallThrough(*st)) return false;
        return true;
    }
    case StmtKind::If: {
        const auto& i = static_cast<const IfStmt&>(s);
        return !i.otherwise || canFallThrough(*i.then) || canFallThrough(*i.otherwise);
    }
    case StmtKind::While: {
        const auto& w = static_cast<const WhileStmt&>(s);
        auto c = constEval(*w.cond);
        return !(c && c->asBool());   // while(true) bez break – zjednodušeně
    }
    case StmtKind::For: {
        const auto& f = static_cast<const ForStmt&>(s);
        return f.cond != nullptr;
    }
    default: return true;
    }
}

// ================================================================ příkazy

void Analyzer::checkBlock(BlockStmt& b, bool newScope) {
    if (b.transparent) {   // auto [a, b] = …: deklarace patří do okolního bloku
        for (auto& s : b.body) checkStmt(*s);
        b.firstSlot = b.endSlot = 0;
        return;
    }
    if (newScope) pushScope();
    int start = ctx_->nextSlot;
    b.firstSlot = start;
    for (auto& s : b.body) checkStmt(*s);
    checkBraces(b);
    b.endSlot = ctx_->nextSlot;
    if (newScope) {
        ctx_->nextSlot = start;
        popScope();
    }
}

// Častá chyba začátečníka: odsazení naznačuje blok, ale chybí {} – k if/for/while patří jen první příkaz.
void Analyzer::checkBraces(const BlockStmt& b) {
    for (size_t i = 0; i + 1 < b.body.size(); ++i) {
        const Stmt& s = *b.body[i];
        const Stmt* body = nullptr;
        const char* what = nullptr;
        if (s.kind == StmtKind::If && !static_cast<const IfStmt&>(s).otherwise) {
            body = static_cast<const IfStmt&>(s).then.get();
            what = "if";
        } else if (s.kind == StmtKind::For) {
            body = static_cast<const ForStmt&>(s).body.get();
            what = "for";
        } else if (s.kind == StmtKind::While) {
            body = static_cast<const WhileStmt&>(s).body.get();
            what = "while";
        }
        if (!body || body->kind == StmtKind::Block || body->kind == StmtKind::Empty) continue;
        const Stmt& next = *b.body[i + 1];
        if (body->loc.line > s.loc.line && next.loc.line > body->loc.line && next.loc.col == body->loc.col &&
            next.loc.col > s.loc.col) {
            warning(next.loc, "missing_braces",
                    {std::string("tento řádek je odsazený, jako by patřil do '") + what + "', ale bez {} k '" + what +
                         "' patří jen jeden příkaz",
                     std::string("this line is indented as if it belonged to '") + what + "', but without {} only one "
                         "statement belongs to '" + what + "'"},
                    {std::string("Obal příkazy do složených závorek: ") + what + " (…) { … }",
                     std::string("Wrap the statements in braces: ") + what + " (…) { … }"});
        }
    }
}

void Analyzer::checkStmt(Stmt& s) {
    switch (s.kind) {
    case StmtKind::Block: checkBlock(static_cast<BlockStmt&>(s), true); break;
    case StmtKind::Expr: check(*static_cast<ExprStmt&>(s).expr); break;
    case StmtKind::Try: checkTry(static_cast<TryStmt&>(s)); break;
    case StmtKind::Decl: checkDecl(static_cast<DeclStmt&>(s), false); break;
    case StmtKind::Empty: break;
    case StmtKind::Return: {
        auto& r = static_cast<ReturnStmt&>(s);
        if (ctx_->deduceReturn && !ctx_->returnType) {
            if (r.value) {
                TypeRef t = check(*r.value);
                ctx_->returnType = t->kind == Type::Kind::Null ? t_.error() : t;
            } else {
                ctx_->returnType = t_.voidType();
            }
            if (ctx_->fn) ctx_->fn->returnType = ctx_->returnType;
            break;
        }
        TypeRef rt = ctx_->returnType ? ctx_->returnType : t_.error();
        if (rt->kind == Type::Kind::Void) {
            if (r.value) {
                check(*r.value);
                error(r.value->loc, "return_value_in_void",
                      {"funkce typu void nemůže vracet hodnotu", "a void function cannot return a value"},
                      {"Použij jen 'return;' nebo změň návratový typ funkce.", "Use just 'return;' or change the return type."});
            }
        } else if (!r.value) {
            if (!rt->isError())
                error(s.loc, "return_missing_value", {"funkce musí vrátit hodnotu typu " + q(rt->name),
                                                      "the function must return a value of type " + q(rt->name)});
        } else if (ctx_->fn && ctx_->fn->returnsRef) {
            TypeRef vt = check(*r.value);
            if (!vt->isError() && !rt->isError()) {
                if (!r.value->lvalue)
                    error(r.value->loc, "return_ref_needs_lvalue",
                          {"funkce vrací referenci – vrátit jde jen proměnnou (něco s adresou), ne hodnotu",
                           "the function returns a reference – return a variable (something with an address), not a value"});
                else if (r.value->isConst && !ctx_->fn->returnsConstRef)
                    error(r.value->loc, "ref_to_const", {"konstantu nejde vrátit jako nekonstantní referenci",
                                                         "a constant cannot be returned as a non-const reference"});
                else if (vt != rt)
                    error(r.value->loc, "type_mismatch", {"reference typu " + q(rt->name) + " nemůže odkazovat na " + q(vt->name),
                                                          "a reference of type " + q(rt->name) + " cannot bind to " + q(vt->name)});
                else if (r.value->kind == ExprKind::Name) {
                    const auto& n = static_cast<const NameExpr&>(*r.value);
                    if (n.resolved == NameKind::Local && !n.isRefSlot)
                        warning(r.value->loc, "return_local_ref",
                                {"vracíš referenci na lokální proměnnou " + q(n.full()) + " – po návratu z funkce zanikne",
                                 "returning a reference to local variable " + q(n.full()) + " – it dies when the function returns"},
                                {"Použití takové reference je nedefinované chování. Vrať hodnotu (bez &).",
                                 "Using such a reference is undefined behaviour. Return by value (without &)."});
                }
            }
        } else {
            // return lokální proměnné = přesun (C++ „implicit move“), takže unique_ptr jde vrátit bez std::move
            implicitMove_ = r.value->kind == ExprKind::Name && lookup(static_cast<NameExpr&>(*r.value).full()) &&
                            !lookup(static_cast<NameExpr&>(*r.value).full())->global;
            checkInit(r.value, rt, r.value->loc);
            implicitMove_ = false;
        }
        break;
    }
    case StmtKind::If: {
        auto& i = static_cast<IfStmt&>(s);
        require(Feature::Conditions, s.loc);
        checkCondition(*i.cond);
        if (i.then->kind == StmtKind::Empty)
            warning(i.then->loc, "empty_if", {"středník hned za if(…) ukončí if – podmínka pak nic neovládá",
                                              "a semicolon right after if(…) ends the if – the condition controls nothing"},
                    {"Smaž ten středník: if (podmínka) { … }", "Remove that semicolon: if (condition) { … }"});
        checkSubStmt(*i.then);
        if (i.otherwise) checkSubStmt(*i.otherwise);
        break;
    }
    case StmtKind::Switch: {
        auto& sw = static_cast<SwitchStmt&>(s);
        require(Feature::Conditions, s.loc);
        TypeRef ct = check(*sw.cond);
        if (!ct->isError() && !ct->isIntegral() && ct->kind != Type::Kind::Enum)
            error(sw.cond->loc, "bad_switch", {"switch funguje jen s celými čísly a výčty, ne s " + q(ct->name),
                                               "switch only works with integers and enums, not " + q(ct->name)});
        ctx_->switchDepth++;
        std::vector<Value> seen;
        bool seenDefault = false;
        pushScope();
        int start = ctx_->nextSlot;
        sw.body->firstSlot = start;
        for (auto& st : sw.body->body) {
            if (st->kind == StmtKind::Case) {
                auto& c = static_cast<CaseStmt&>(*st);
                if (!c.value) {
                    if (seenDefault) error(c.loc, "duplicate_case", {"switch má dvě větve default", "switch has two default labels"});
                    seenDefault = true;
                    continue;
                }
                TypeRef vt = check(*c.value);
                auto v = constEval(*c.value);
                if (!v) {
                    error(c.value->loc, "case_not_constant", {"hodnota za 'case' musí být konstanta",
                                                              "the value after 'case' must be a constant"});
                    continue;
                }
                if (!ct->isError() && !vt->isError() && conversionCost(vt, ct) < 0)
                    error(c.value->loc, "type_mismatch", {"case " + q(vt->name) + " neodpovídá typu " + q(ct->name),
                                                          "case " + q(vt->name) + " does not match " + q(ct->name)});
                for (const auto& o : seen)
                    if (o == *v) error(c.value->loc, "duplicate_case", {"tato hodnota case už ve switchi je",
                                                                        "this case value is already used"});
                seen.push_back(*v);
                c.constant = *v;
            } else {
                checkStmt(*st);
            }
        }
        sw.body->endSlot = ctx_->nextSlot;
        ctx_->nextSlot = start;
        popScope();
        ctx_->switchDepth--;
        break;
    }
    case StmtKind::Case:
        error(s.loc, "case_outside", {"'case' mimo switch", "'case' outside of switch"});
        break;
    case StmtKind::While:
    case StmtKind::DoWhile: {
        auto& w = static_cast<WhileStmt&>(s);
        require(Feature::Loops, s.loc);
        ctx_->loopDepth++;
        if (s.kind == StmtKind::While) checkCondition(*w.cond);
        if (s.kind == StmtKind::While && w.body->kind == StmtKind::Empty) emptyLoopWarning(*w.body);
        checkSubStmt(*w.body);
        if (s.kind == StmtKind::DoWhile) checkCondition(*w.cond);
        ctx_->loopDepth--;
        break;
    }
    case StmtKind::For: {
        auto& f = static_cast<ForStmt&>(s);
        require(Feature::Loops, s.loc);
        pushScope();
        int start = ctx_->nextSlot;
        f.firstSlot = start;
        if (f.init) checkStmt(*f.init);
        if (f.cond) checkCondition(*f.cond);
        if (f.step) check(*f.step);
        ctx_->loopDepth++;
        if (f.body->kind == StmtKind::Empty) emptyLoopWarning(*f.body);
        checkSubStmt(*f.body);
        ctx_->loopDepth--;
        f.endSlot = ctx_->nextSlot;
        ctx_->nextSlot = start;
        popScope();
        break;
    }
    case StmtKind::RangeFor: {
        require(Feature::Loops, s.loc);
        if (require(Feature::Arrays, s.loc)) checkRangeFor(static_cast<RangeForStmt&>(s));
        break;
    }
    case StmtKind::Break:
        if (ctx_->loopDepth == 0 && ctx_->switchDepth == 0)
            error(s.loc, "break_outside", {"'break' může být jen v cyklu nebo ve switchi",
                                           "'break' can only be used inside a loop or switch"});
        break;
    case StmtKind::Continue:
        if (ctx_->loopDepth == 0)
            error(s.loc, "continue_outside", {"'continue' může být jen v cyklu", "'continue' can only be used inside a loop"});
        break;
    }
}

void Analyzer::checkDecl(DeclStmt& d, bool global) {
    for (auto& dec : d.declarators) {
        Symbol* preDeclared = nullptr;
        TypeSpec spec = d.typeSpec;
        spec.pointerDepth += dec.pointerDepth;
        if (dec.pointerDepth > 0) spec.constPointer = dec.constPointer;
        spec.isRef = dec.isRefDecl;
        bool isConst = spec.pointerDepth > 0 ? spec.constPointer : spec.isConst;
        TypeRef type = spec.isAuto() ? nullptr : resolveType(spec);
        if (spec.isRef && type) { /* reference – feature zkontroloval resolveType */ }
        type = applyArrayDims(dec, type);
        if (type && !spec.isRef && !type->isError()) requireConcrete(type, dec.loc);
        if (type && type->kind == Type::Kind::Void) {
            error(dec.loc, "void_variable", {"proměnná nemůže mít typ void", "a variable cannot have type void"});
            type = t_.error();
        }
        if (!type) {   // auto
            if (!dec.init) {
                error(dec.loc, "auto_uninit", {"proměnná typu auto potřebuje počáteční hodnotu",
                                               "an auto variable needs an initializer"});
                type = t_.error();
            } else if (dec.init->kind == ExprKind::InitList) {
                error(dec.init->loc, "auto_init_list", {"auto nejde odvodit ze {…}", "auto cannot be deduced from {…}"});
                type = t_.error();
            } else {
                type = check(*dec.init);
                checkUniqueCopy(*dec.init, type);
                if (type->kind == Type::Kind::Null || type->kind == Type::Kind::Void) {
                    error(dec.init->loc, "auto_bad", {"z tohoto výrazu nejde odvodit typ", "cannot deduce a type from this"});
                    type = t_.error();
                }
            }
        } else if (dec.init) {
            // C++: proměnná existuje už ve svém inicializátoru – std::function<…> f = [&f](…) { … f(…) … };
            if (type->kind == Type::Kind::Function && !spec.isRef && !scopes_.back().count(dec.name)) {
                Symbol early;
                early.type = type;
                early.global = global;
                preDeclared = declare(dec.name, dec.loc, std::move(early));
            }
            if (spec.isRef) {
                check(*dec.init);
                if (!dec.init->lvalue && !isConst)
                    error(dec.init->loc, "ref_needs_lvalue", {"reference musí odkazovat na proměnnou",
                                                              "a reference must refer to a variable"});
                else if (!isConst && dec.init->isConst)
                    error(dec.init->loc, "ref_to_const", {"konstantu nelze vázat na měnitelnou referenci",
                                                          "a const value cannot bind to a mutable reference"});
                else if (!type->isError() && !dec.init->type->isError() && dec.init->type != type &&
                         !(type->kind == Type::Kind::Struct && dec.init->type->kind == Type::Kind::Struct &&
                           dec.init->type->structInfo->derivesFrom(type->structInfo)))   // Predek& r = potomek;
                    error(dec.init->loc, "type_mismatch", {"reference typu " + q(type->name) + " nemůže odkazovat na " +
                                                               q(dec.init->type->name),
                                                           "a reference of type " + q(type->name) + " cannot bind to " +
                                                               q(dec.init->type->name)});
            } else {
                checkInit(dec.init, type, dec.init->loc);
            }
        } else if (dec.hasCtorArgs && dec.braceInit && isSequence(type)) {
            // T x{…} u vectoru a pole je inicializace seznamem prvků (ne konstruktor počet/hodnota)
            dec.init = makeInitList(dec.ctorArgs, dec.loc);
            dec.hasCtorArgs = false;
            dec.braceInit = false;
            checkInit(dec.init, type, dec.init->loc);
        } else if (dec.hasCtorArgs) {
            checkConstruct(type, dec.ctorArgs, dec.loc, dec.braceInit, &dec.ctorBinding);
        } else {
            if (!spec.isRef && type && !type->isError()) requireDefault(type, dec.loc);
            if (spec.isRef)
                error(dec.loc, "ref_uninit", {"reference musí být hned inicializovaná", "a reference must be initialized"});
            {
                TypeRef inner = type;
                while (inner && inner->kind == Type::Kind::Array) inner = inner->elem;
                if (inner && inner->kind == Type::Kind::Struct && !inner->structInfo->builtin && inner->structInfo->constNeedsInit)
                    error(dec.loc, "const_member_uninit",
                          {q(inner->name) + " má const člen bez hodnoty – objekt musí dostat počáteční hodnoty, např. {…}",
                           q(inner->name) + " has a const member without a value – initialize the object, e.g. with {…}"});
            }
            if (isConst)
                error(dec.loc, "const_uninit", {"konstanta " + q(dec.name) + " musí mít počáteční hodnotu",
                                                "constant " + q(dec.name) + " must be initialized"});
            else if (!global && !type->isError() && (type->isScalar() || (type->kind == Type::Kind::Array && innermost(type)->isScalar())))
                warning(dec.loc, "uninitialized",
                        {"proměnná " + q(dec.name) + " nemá počáteční hodnotu", "variable " + q(dec.name) + " is not initialized"},
                        {"Ve skutečném C++ obsahuje náhodné „smetí“ a její čtení je nedefinované chování. Napiš např. = 0.",
                         "In real C++ it contains random garbage and reading it is undefined behaviour. Write e.g. = 0."});
        }
        Symbol sym;
        sym.type = type;
        sym.global = global;
        sym.isRef = spec.isRef;
        sym.isConst = isConst;
        if (isConst && dec.init && type->isArithmetic())
            if (auto v = constEval(*dec.init)) sym.constant = *v;
        Symbol* s = nullptr;
        if (preDeclared) {
            sym.slot = preDeclared->slot;
            *preDeclared = std::move(sym);
            s = preDeclared;
        } else {
            s = declare(dec.name, dec.loc, std::move(sym));
        }
        dec.type = type;
        dec.isRef = spec.isRef;
        dec.isConst = isConst;
        dec.isGlobal = global;
        dec.slot = s->slot;
        if (dec.bindingCount > 0 && !type->isError() &&
            !(type->kind == Type::Kind::Struct && type->structInfo && type->structInfo->fields.size() == static_cast<size_t>(dec.bindingCount)))
            error(dec.loc, "structured_binding",
                  {"počet jmen v [ ] neodpovídá počtu členů typu " + q(type->name), "the number of names in [ ] does not match the members of " + q(type->name)},
                  {"auto [a, b] = x; potřebuje typ s přesně tolika veřejnými členy, kolik je jmen.",
                   "auto [a, b] = x; needs a type with exactly as many public members as names."});
    }
}

// ================================================================ konverze a inicializace

void Analyzer::checkConversion(Expr& e, const TypeRef& to, SourceLoc loc) {
    const TypeRef& from = e.type;
    if (!from || !to || from->isError() || to->isError()) return;
    if (from->kind == Type::Kind::Array && !from->stdArray && to->kind == Type::Kind::Pointer && from->elem == to->elem) {
        if (e.isConst && !to->pointeeConst) {
            error(loc, "type_mismatch", {"z konstantního pole jde získat jen const ukazatel", "a const array only yields a const pointer"});
            return;
        }
        e.decay = true;
        return;
    }
    if (from == to && to->kind == Type::Kind::Struct && !to->structInfo->builtin && !assignContext_) {
        const StructInfo& s = *to->structInfo;
        bool isMove = e.kind == ExprKind::Call && static_cast<const CallExpr&>(e).target == CallTarget::Move;
        if ((e.lvalue || (isMove && !s.moveCtor)) && s.copyDeleted)
            error(loc, "deleted_function", {"kopírovací konstruktor " + q(s.name) + " je smazaný – objekt nejde zkopírovat",
                                            "the copy constructor of " + q(s.name) + " is deleted – the object cannot be copied"},
                  {"Předej ho referencí (const " + s.name + "&), nebo ho přesuň: std::move(…).",
                   "Pass it by reference (const " + s.name + "&) or move it: std::move(…)."});
        return;
    }
    if (to->kind == Type::Kind::Struct && !to->structInfo->builtin && to->structInfo->hasUserCtor && from != to &&
        (from->kind != Type::Kind::Struct || !from->structInfo || !from->structInfo->derivesFrom(to->structInfo))) {
        // S s = 3; f(3) pro f(S) – implicitní převod ne-explicit konstruktorem s jedním argumentem
        FunctionDecl* best = nullptr;
        int bestCost = 1 << 30;
        for (FunctionDecl* c : to->structInfo->constructors) {
            size_t required = 0;
            for (const auto& p : c->params) required += p.defaultValue ? 0 : 1;
            if (c->isDeleted || c->params.empty() || required > 1) continue;
            int k = conversionCost(from, c->params[0].type);
            if (k >= 0 && k < bestCost) { best = c; bestCost = k; }
        }
        if (best && best->isExplicit) {
            error(loc, "explicit_ctor", {"konstruktor " + q(to->name) + " je explicit – převod musíš napsat výslovně: " + to->name + "(…)",
                                         "the constructor of " + q(to->name) + " is explicit – convert explicitly: " + to->name + "(…)"});
            return;
        }
        if (best) {
            e.convertCtor = best;
            e.convertTo = to;
            return;
        }
    }
    checkUniqueCopy(e, to);
    if (conversionCost(from, to) < 0) {
        Text hint;
        if (from == api_.vec2 && to->isArithmetic())
            hint = {"Vec2 má dvě složky – chceš .x, .y nebo .length()?", "Vec2 has two parts – did you want .x, .y or .length()?"};
        else if (from->kind == Type::Kind::Int && to->kind == Type::Kind::Enum)
            hint = {"Použij hodnotu výčtu, např. " + to->name + "::" + enumExample(to),
                    "Use an enum value, e.g. " + to->name + "::" + enumExample(to)};
        else if (from->kind == Type::Kind::Null)
            hint = {"nullptr jde přiřadit jen ukazateli.", "nullptr can only be assigned to a pointer."};
        error(loc, "type_mismatch", {"nelze převést " + q(from->name) + " na " + q(to->name),
                                     "cannot convert " + q(from->name) + " to " + q(to->name)},
              hint);
        return;
    }
    if (from->kind == Type::Kind::LongLong && (to->kind == Type::Kind::Int || to->kind == Type::Kind::UInt || to->kind == Type::Kind::Char))
        warning(loc, "narrowing", {"převod long long na " + to->name + " může ztratit horní bity", "converting long long to " + to->name + " may lose high bits"},
                {"int má jen 32 bitů. Pokud je to záměr, napiš static_cast<int>(…).", "int has only 32 bits; use static_cast if intended."});
    if (from->kind == Type::Kind::Double && (to->kind == Type::Kind::Int || to->kind == Type::Kind::Char || to->kind == Type::Kind::LongLong))
        warning(loc, "narrowing", {"převod double na int zahodí desetinnou část", "converting double to int drops the fraction"},
                {"Pokud je to záměr, napiš static_cast<int>(…).", "If that is intended, write static_cast<int>(…)."});
    if (to->kind == Type::Kind::Double && e.kind == ExprKind::Binary) {
        const auto& b = static_cast<const BinaryExpr&>(e);
        if (b.op == Op::Div && b.lhs->type && b.rhs->type && b.lhs->type->isIntegral() && b.rhs->type->isIntegral())
            warning(loc, "integer_division", {"dělení dvou celých čísel je celočíselné – desetinná část se ztratí",
                                              "dividing two integers is integer division – the fraction is lost"},
                    {"Napiš aspoň jedno číslo jako double: 1.0 / 2 nebo static_cast<double>(a) / b.",
                     "Make one operand a double: 1.0 / 2 or static_cast<double>(a) / b."});
    }
}

void Analyzer::checkInit(ExprPtr& init, const TypeRef& target, SourceLoc loc) {
    if (init->kind == ExprKind::InitList) {
        checkInitList(static_cast<InitListExpr&>(*init), target);
        return;
    }
    check(*init);
    checkConversion(*init, target, loc);
}

void Analyzer::checkInitList(InitListExpr& list, const TypeRef& target) {
    list.type = target;
    if (target->isError()) {
        for (auto& e : list.elements)
            if (e->kind != ExprKind::InitList) check(*e);
        return;
    }
    if (target->kind == Type::Kind::Struct) {
        const StructInfo& s = *target->structInfo;
        if (!s.builtin) {
            checkRecordInit(target, list.elements, list.loc, true, &list.ctorBinding, true);
            return;
        }
        if (list.elements.size() > s.fields.size()) {
            error(list.loc, "too_many_init", {"příliš mnoho hodnot pro " + q(s.name), "too many values for " + q(s.name)});
            return;
        }
        for (size_t i = 0; i < list.elements.size(); ++i) checkListElement(list.elements[i], s.fields[i].type);
        return;
    }
    if (target->isScalar() || target->kind == Type::Kind::String) {
        if (list.elements.size() > 1) {
            error(list.loc, "too_many_init", {"příliš mnoho hodnot", "too many values"});
            return;
        }
        if (!list.elements.empty()) checkListElement(list.elements[0], target);
        return;
    }
    if (target->kind == Type::Kind::Array || target->kind == Type::Kind::Vector) {
        if (target->kind == Type::Kind::Array && static_cast<int>(list.elements.size()) > target->arraySize) {
            error(list.loc, "too_many_init", {"pole má jen " + std::to_string(target->arraySize) + " prvků",
                                              "the array has only " + std::to_string(target->arraySize) + " elements"});
            return;
        }
        for (auto& el : list.elements) checkListElement(el, target->elem);
        return;
    }
    error(list.loc, "bad_init_list", {"typ " + q(target->name) + " nejde inicializovat pomocí {…}",
                                      "type " + q(target->name) + " cannot be initialized with {…}"});
}

void Analyzer::checkListElement(ExprPtr& el, const TypeRef& target) {
    checkInit(el, target, el->loc);
    if (el->kind != ExprKind::InitList) checkNarrowing(*el, target);
}

ExprPtr Analyzer::makeInitList(std::vector<ExprPtr>& args, SourceLoc loc) {
    auto list = std::make_unique<InitListExpr>(loc);
    list->elements = std::move(args);
    args.clear();
    return list;
}

// Zužující konverze ve {} jsou v C++ chyba překladu ([dcl.init.list]): desetinné → celé, celé → desetinné
// a celé → užší celé, kromě konstanty, jejíž hodnota se do cílového typu vejde přesně.
void Analyzer::checkNarrowing(const Expr& e, const TypeRef& to) {
    const TypeRef& from = e.type;
    if (!from || !to || from->isError() || to->isError() || !from->isArithmetic() || !to->isArithmetic()) return;
    if (from->kind == to->kind) return;
    auto range = [](Type::Kind k, long double& lo, long double& hi) {
        switch (k) {
        case Type::Kind::Bool: lo = 0; hi = 1; return;
        case Type::Kind::Char: lo = -128; hi = 127; return;
        case Type::Kind::Int: lo = -2147483648.0L; hi = 2147483647.0L; return;
        case Type::Kind::UInt: lo = 0; hi = 4294967295.0L; return;
        default: lo = -9223372036854775808.0L; hi = 9223372036854775807.0L; return;
        }
    };
    bool narrowing = false;
    if (from->kind == Type::Kind::Double) {
        narrowing = true;   // desetinné → celé je zužující vždy, i u konstanty
    } else {
        std::optional<Value> c = constEval(e);
        if (to->kind == Type::Kind::Double) {
            // celé → double: zužující, pokud nejde o konstantu přesně vyjádřitelnou v double
            if (!c) narrowing = true;
            else {
                std::int64_t v = c->asInt64();
                narrowing = static_cast<std::int64_t>(static_cast<double>(v)) != v;
            }
        } else {
            long double flo, fhi, tlo, thi;
            range(from->kind, flo, fhi);
            range(to->kind, tlo, thi);
            if (flo < tlo || fhi > thi) {
                if (!c) narrowing = true;
                else {
                    long double v = from->kind == Type::Kind::UInt ? static_cast<long double>(static_cast<std::uint32_t>(c->asInt64()))
                                                                   : static_cast<long double>(c->asInt64());
                    narrowing = v < tlo || v > thi;
                }
            }
        }
    }
    if (!narrowing) return;
    error(e.loc, "narrowing_braces",
          {"ve {…} nejde převést " + q(from->name) + " na " + q(to->name) + " – hodnota by se mohla změnit",
           "cannot convert " + q(from->name) + " to " + q(to->name) + " inside {…} – the value could change"},
          {"Inicializace složenými závorkami nedovolí ztrátu přesnosti. Pokud ji chceš, napiš static_cast<" + to->name + ">(…).",
           "Brace initialization forbids losing precision. If you mean it, write static_cast<" + to->name + ">(…)."});
}

bool Analyzer::contextualBool(Expr& e) {
    const TypeRef& t = e.type;
    if (!t || t->kind != Type::Kind::Struct || !t->structInfo || t->structInfo->builtin) return false;
    for (const StructInfo* r = t->structInfo; r; r = r->base)
        for (FunctionDecl* m : r->methods)
            if (m->name == "operator bool" && m->params.empty()) {
                if (e.isConst && !m->isConstMethod) return false;
                e.convertOp = m;
                return true;
            }
    return false;
}

void Analyzer::checkCondition(Expr& e) {
    TypeRef t = check(e);
    if (t->isError()) return;
    if (contextualBool(e)) return;   // if (opt): explicit operator bool
    if (!t->isScalar() && t->kind != Type::Kind::HostClass && t->kind != Type::Kind::SmartPtr)
        error(e.loc, "bad_condition", {"podmínka musí být pravda/nepravda, ne " + q(t->name),
                                       "a condition must be true/false, not " + q(t->name)});
    if (e.kind == ExprKind::Assign && static_cast<AssignExpr&>(e).op == Op::Assign)
        warning(e.loc, "assign_in_condition", {"v podmínce je přiřazení '=' – nechtěl jsi porovnání '=='?",
                                               "assignment '=' in a condition – did you mean comparison '=='?"});
}

bool Analyzer::requireLValue(Expr& e, SourceLoc loc) {
    if (e.type && e.type->isError()) return false;
    if (!e.lvalue) {
        error(loc, "not_lvalue", {"sem nejde přiřadit – vlevo musí být proměnná", "cannot assign here – the left side must be a variable"});
        return false;
    }
    if (e.capturedCopy) {
        error(loc, "lambda_capture_const",
              {"kopii zachycenou lambdou nejde měnit: " + q(exprText(e)), "a copy captured by the lambda cannot change: " + q(exprText(e))},
              {"[x] zachytí kopii jen pro čtení. Chceš-li měnit původní proměnnou, zachyť ji referencí: [&x].",
               "[x] captures a read-only copy. To change the original variable, capture it by reference: [&x]."});
        return false;
    }
    if (e.isConst) {
        error(loc, "assign_const", {"nelze měnit konstantu " + q(exprText(e)), "cannot modify constant " + q(exprText(e))},
              {"Hodnota označená const se po vytvoření nedá změnit.", "A value marked const cannot change after creation."});
        return false;
    }
    return true;
}

std::optional<Value> Analyzer::constEval(const Expr& e) const {
    switch (e.kind) {
    case ExprKind::IntLit:
    case ExprKind::CharLit:
    case ExprKind::BoolLit: return static_cast<const LiteralExpr&>(e).value;
    case ExprKind::Name: {
        const auto& n = static_cast<const NameExpr&>(e);
        if (!n.constant.isVoid()) return n.constant;
        return std::nullopt;
    }
    case ExprKind::Unary: {
        const auto& u = static_cast<const UnaryExpr&>(e);
        auto v = constEval(*u.operand);
        if (!v || !v->isNumeric()) return std::nullopt;
        if (u.op == Op::Neg) return Value::fromInt(-v->asInt());
        if (u.op == Op::Plus) return Value::fromInt(v->asInt());
        if (u.op == Op::Not) return Value::fromBool(!v->asBool());
        return std::nullopt;
    }
    case ExprKind::Binary: {
        const auto& b = static_cast<const BinaryExpr&>(e);
        auto l = constEval(*b.lhs), r = constEval(*b.rhs);
        if (!l || !r || !l->isNumeric() || !r->isNumeric()) return std::nullopt;
        std::int64_t a = l->asInt(), c = r->asInt();
        switch (b.op) {
        case Op::Add: return Value::fromInt(static_cast<std::int32_t>(a + c));
        case Op::Sub: return Value::fromInt(static_cast<std::int32_t>(a - c));
        case Op::Mul: return Value::fromInt(static_cast<std::int32_t>(a * c));
        case Op::Div: return c ? std::optional<Value>(Value::fromInt(static_cast<std::int32_t>(a / c))) : std::nullopt;
        case Op::Mod: return c ? std::optional<Value>(Value::fromInt(static_cast<std::int32_t>(a % c))) : std::nullopt;
        default: return std::nullopt;
        }
    }
    default: return std::nullopt;
    }
}

// ================================================================ výrazy

TypeRef Analyzer::check(Expr& e) {
    TypeRef t;
    switch (e.kind) {
    case ExprKind::IntLit:
        t = static_cast<LiteralExpr&>(e).value.kind() == Value::Kind::UInt    ? t_.uintType()
            : static_cast<LiteralExpr&>(e).value.kind() == Value::Kind::Int64 ? t_.longLongType()
                                                                              : t_.intType();
        break;
    case ExprKind::DoubleLit: t = t_.doubleType(); break;
    case ExprKind::BoolLit: t = t_.boolType(); break;
    case ExprKind::CharLit:
        t = t_.charType();
        break;
    case ExprKind::StringLit: t = t_.stringType(); break;
    case ExprKind::Nullptr: t = t_.nullType(); break;
    case ExprKind::Name: t = checkName(static_cast<NameExpr&>(e)); break;
    case ExprKind::Unary:
    case ExprKind::Postfix: t = checkUnary(static_cast<UnaryExpr&>(e)); break;
    case ExprKind::Binary: t = checkBinary(static_cast<BinaryExpr&>(e)); break;
    case ExprKind::Assign: t = checkAssign(static_cast<AssignExpr&>(e)); break;
    case ExprKind::Conditional: t = checkConditional(static_cast<ConditionalExpr&>(e)); break;
    case ExprKind::Call: t = checkCall(static_cast<CallExpr&>(e)); break;
    case ExprKind::Member: t = checkMember(static_cast<MemberExpr&>(e)); break;
    case ExprKind::Cast: t = checkCast(static_cast<CastExpr&>(e)); break;
    case ExprKind::Sizeof: t = checkSizeof(static_cast<SizeofExpr&>(e)); break;
    case ExprKind::BraceInit: {
        auto& b = static_cast<BraceInitExpr&>(e);
        TypeRef type = resolveType(b.typeSpec);
        if (!type) {
            error(e.loc, "bad_type", {"auto tady nejde použít", "auto cannot be used here"});
            type = t_.error();
        }
        if (isSequence(type)) {
            b.listInit = makeInitList(b.args, e.loc);
            checkInitList(static_cast<InitListExpr&>(*b.listInit), type);
            t = type;
        } else {
            t = checkConstruct(type, b.args, e.loc, true, &b.ctorBinding);
        }
        break;
    }
    case ExprKind::InitList:
        error(e.loc, "init_list_here", {"{…} tady nejde použít – napiš typ, např. Vec2{1, 2}",
                                        "{…} cannot be used here – write a type, e.g. Vec2{1, 2}"});
        for (auto& el : static_cast<InitListExpr&>(e).elements)
            if (el->kind != ExprKind::InitList) check(*el);
        t = t_.error();
        break;
    case ExprKind::Index: t = checkIndex(static_cast<IndexExpr&>(e)); break;
    case ExprKind::Lambda: t = checkLambda(static_cast<LambdaExpr&>(e)); break;
    case ExprKind::Throw: {
        auto& th = static_cast<ThrowExpr&>(e);
        if (th.value) {
            TypeRef vt = th.value->kind == ExprKind::InitList ? t_.error() : check(*th.value);
            if (th.value->kind == ExprKind::InitList)
                error(th.value->loc, "bad_throw", {"throw {…} nejde – napiš typ, např. throw Chyba{…}", "throw {…} is not allowed – write a type"});
            else if (vt->kind == Type::Kind::Void)
                error(th.value->loc, "bad_throw", {"tohle nic nevrací – nejde to vyhodit", "this returns nothing – cannot throw it"});
        }
        t = t_.voidType();
        break;
    }
    case ExprKind::New: {
        auto& n = static_cast<NewExpr&>(e);
        if (!require(Feature::Pointers, e.loc)) {
            t = t_.error();
            break;
        }
        TypeRef at = resolveType(n.typeSpec);
        if (!at || at->isError()) {
            t = t_.error();
            break;
        }
        if (at->kind == Type::Kind::HostClass || at->kind == Type::Kind::Void) {
            error(e.loc, "bad_new", {"new nejde použít na " + q(at->name), "cannot use new with " + q(at->name)});
            t = t_.error();
            break;
        }
        n.allocType = at;
        requireConcrete(at, e.loc);
        if (n.arraySize) {
            TypeRef st = check(*n.arraySize);
            if (!st->isError() && (!st->isIntegral() || st->kind == Type::Kind::Bool))
                error(n.arraySize->loc, "bad_index", {"velikost pole musí být celé číslo", "the array size must be an integer"});
            if (n.braceInit) {   // new T[n]{…}
                auto count = constEval(*n.arraySize);
                if (count && count->isNumeric() && static_cast<std::int64_t>(n.args.size()) > count->asInt64())
                    error(e.loc, "too_many_init", {"pole má jen " + std::to_string(count->asInt64()) + " prvků",
                                                   "the array has only " + std::to_string(count->asInt64()) + " elements"});
                for (auto& a : n.args) checkListElement(a, at);
            }
        } else if (!n.valueInit && at->kind == Type::Kind::Struct && !at->structInfo->builtin && at->structInfo->constNeedsInit) {
            error(e.loc, "const_member_uninit",
                  {q(at->name) + " má const člen bez hodnoty – napiš new " + at->name + "{…}",
                   q(at->name) + " has a const member without a value – write new " + at->name + "{…}"});
        } else if (n.braceInit && isSequence(at)) {
            n.listInit = makeInitList(n.args, e.loc);
            checkInitList(static_cast<InitListExpr&>(*n.listInit), at);
        } else {
            if (!n.valueInit) requireDefault(at, e.loc);
            checkConstruct(at, n.args, e.loc, n.braceInit, &n.ctorBinding);
        }
        t = t_.pointerTo(at);
        break;
    }
    case ExprKind::Delete: {
        auto& d = static_cast<DeleteExpr&>(e);
        TypeRef ot = check(*d.operand);
        if (!require(Feature::Pointers, e.loc) || ot->isError()) {
            t = t_.error();
            break;
        }
        if (ot->kind != Type::Kind::Pointer || ot->isHostPointer()) {
            error(e.loc, "bad_delete", {"delete jde použít jen na ukazatel z new, ne na " + q(ot->name),
                                        "delete only works on a pointer from new, not " + q(ot->name)});
            t = t_.error();
            break;
        }
        t = t_.voidType();
        break;
    }
    case ExprKind::This: t = checkThis(e, false); break;
    }
    e.type = t ? t : t_.error();
    return e.type;
}

void Analyzer::reportUndeclared(const NameExpr& n, bool asFunction) {
    const std::string name = n.full();
    Text hint;
    if (name == "cout" || name == "cin" || name == "endl" || name == "std::cout" || name == "std::cin" ||
        name == "std::endl" || name == "printf") {
        hint = {"Ve skutečném C++ se píše std::cout << x; (nebo nejdřív using namespace std;). V kouzlech stačí print(…).",
                "Real C++ writes std::cout << x; (or using namespace std; first). In spells print(…) is enough."};
    } else if (n.parts.size() == 1) {
        for (const auto& f : api_.functions)
            if (f.name == "std::" + name) {
                hint = {"Funkce " + q(name) + " je ve jmenném prostoru std – napiš std::" + name,
                        "Function " + q(name) + " lives in namespace std – write std::" + name};
                break;
            }
        if (hint.empty())
            for (TypeRef e : {api_.element, api_.event}) {
                if (e->enumInfo->find(name) >= 0) {
                    hint = {"Hodnoty výčtu se píšou i s jeho jménem: " + e->name + "::" + name,
                            "Enum values are written with the enum name: " + e->name + "::" + name};
                    break;
                }
            }
        if (hint.empty()) {
            std::vector<std::string> candidates = visibleNames();
            for (const auto& f : api_.functions)
                if (f.name.rfind("std::", 0) != 0) candidates.push_back(f.name);
            std::string best = closest(name, candidates);
            if (!best.empty()) hint = {"Nemyslel jsi " + q(best) + "?", "Did you mean " + q(best) + "?"};
        }
    } else if (n.parts[0] == "std") {
        error(n.loc, "unknown_std", {q(name) + " v této hře není k dispozici", q(name) + " is not available in this game"}, hint);
        return;
    }
    if (asFunction)
        error(n.loc, "undeclared", {"neznámá funkce " + q(name), "unknown function " + q(name)}, hint);
    else
        error(n.loc, "undeclared", {"nedeklarovaná proměnná " + q(name), "undeclared variable " + q(name)},
              hint.empty() ? Text{"Proměnnou je potřeba nejdřív vytvořit, např. int " + name + " = 0;",
                                  "Declare the variable first, e.g. int " + name + " = 0;"}
                           : hint);
}

TypeRef Analyzer::checkName(NameExpr& n) {
    if ((n.full() == "std::nullopt" || (n.full() == "nullopt" && prog_.unit->usingNamespaceStd && !lookup("nullopt"))))
        if (TypeRef nt = t_.findNamed("std::nullopt_t")) {
            n.resolved = NameKind::Constant;
            n.constant = Value::aggregate("std::nullopt_t", {Value::fromInt(0)}, std::make_shared<std::vector<std::string>>(std::vector<std::string>{"x_"}));
            return nt;
        }
    if (n.parts.size() > 1 && !(n.parts.size() == 2 && t_.findNamed(n.parts[0]))) {
        // proměnná z jmenného prostoru: magie::sila
        if (const Symbol* s = lookupQualified(n.full())) {
            n.resolved = s->global ? NameKind::Global : NameKind::Local;
            n.slot = s->slot;
            n.isRefSlot = s->isRef;
            n.constant = s->constant;
            n.lvalue = true;
            n.isConst = s->isConst;
            return s->type ? s->type : t_.error();
        }
    }
    if (n.parts.size() == 1) {
        const Symbol* s = lookup(n.parts[0]);
        if (!s) s = lookupQualified(n.parts[0]);   // jméno ze stejného / použitého jmenného prostoru
        if (!s || s->global) {
            if (const StructInfo* record = currentRecord()) {
                int idx = record->findField(n.parts[0]);
                if (idx >= 0) {
                    const FieldInfo& fi = record->fields[static_cast<size_t>(idx)];
                    if (!canAccess(fi.isPublic, fi.isProtected, fi.owner)) {
                        reportAccess(n.loc, n.parts[0], fi.owner ? fi.owner->name : record->name, fi.isProtected);
                        return t_.error();
                    }
                    n.resolved = NameKind::Field;
                    n.slot = idx;
                    n.lvalue = true;
                    n.isConst = ctx_->fn->isConstMethod || record->fields[static_cast<size_t>(idx)].isConst;
                    return record->fields[static_cast<size_t>(idx)].type;
                }
            }
        }
        if (s) {
            n.resolved = s->global ? NameKind::Global : NameKind::Local;
            n.slot = s->slot;
            n.isRefSlot = s->isRef;
            n.constant = s->constant;
            n.lvalue = true;
            n.isConst = s->isConst;
            n.capturedCopy = s->capturedCopy;
            return s->type ? s->type : t_.error();
        }
        if (!lambdaOuter_.empty()) {   // proměnná okolní funkce, kterou lambda nezachytila
            for (const auto& scope : *lambdaOuter_.back())
                if (auto f = scope.find(n.parts[0]); f != scope.end() && !f->second.global) {
                    error(n.loc, "lambda_capture",
                          {"lambda nezachytila proměnnou " + q(n.parts[0]), "the lambda did not capture " + q(n.parts[0])},
                          {"Lambda vidí jen to, co zachytí v [ ]: [" + n.parts[0] + "] zkopíruje hodnotu, [&" + n.parts[0] +
                               "] dovolí ji měnit, [=] / [&] zachytí vše použité.",
                           "A lambda only sees what it captures in [ ]: [" + n.parts[0] + "] copies, [&" + n.parts[0] +
                               "] refers, [=] / [&] capture everything used."});
                    return t_.error();
                }
        }
        if (prog_.functionsByName.count(n.parts[0])) {
            if (require(Feature::Lambdas, n.loc)) notImplemented(n.loc, "ukazatel na funkci");
            return t_.error();
        }
        for (const auto& en : prog_.unit->enums) {
            if (en->scoped) continue;
            TypeRef et = t_.findNamed(en->name);
            if (!et || et->kind != Type::Kind::Enum) continue;
            int idx = et->enumInfo->find(n.parts[0]);
            if (idx >= 0) {
                n.resolved = NameKind::Constant;
                n.constant = Value::enumValue(et->name, idx);
                return et;
            }
        }
        if (t_.findNamed(n.parts[0])) {
            error(n.loc, "type_as_value", {q(n.parts[0]) + " je typ, ne hodnota", q(n.parts[0]) + " is a type, not a value"});
            return t_.error();
        }
    } else if (n.parts.size() == 2) {
        if (TypeRef t = t_.findNamed(n.parts[0]); t && t->kind == Type::Kind::Enum) {
            int idx = t->enumInfo->find(n.parts[1]);
            if (idx < 0) {
                std::string best = closest(n.parts[1], t->enumInfo->values);
                std::string all;
                for (const auto& v : t->enumInfo->values) all += (all.empty() ? "" : ", ") + v;
                error(n.loc, "unknown_enum_value",
                      {q(n.parts[0]) + " nemá hodnotu " + q(n.parts[1]), q(n.parts[0]) + " has no value " + q(n.parts[1])},
                      best.empty() ? Text{"Možnosti: " + all, "Options: " + all}
                                   : Text{"Nemyslel jsi " + n.parts[0] + "::" + best + "?",
                                          "Did you mean " + n.parts[0] + "::" + best + "?"});
                return t_.error();
            }
            n.resolved = NameKind::Constant;
            n.constant = Value::enumValue(t->name, idx);
            return t;
        }
    }
    // std::cout / std::cin / std::endl (M7a, Region 4 „Kouzlo bez magie“)
    {
        const std::string full = n.full();
        const bool viaUsing = n.parts.size() == 1 && prog_.unit->usingNamespaceStd;
        TypeRef stream;
        if (full == "std::string::npos" || (prog_.unit->usingNamespaceStd && full == "string::npos")) {
            require(Feature::Strings, n.loc);
            n.resolved = NameKind::Constant;
            n.constant = Value::fromInt(-1);   // ve hře -1 (v C++ největší size_t), viz Kodex
            return t_.intType();
        }
        if (full == "std::cout" || (viaUsing && full == "cout")) stream = t_.ostreamType();
        else if (full == "std::cin" || (viaUsing && full == "cin")) stream = t_.istreamType();
        else if (full == "std::endl" || (viaUsing && full == "endl")) stream = t_.endlType();
        if (stream) {
            if (!require(Feature::Functions, n.loc)) return t_.error();
            n.resolved = NameKind::Constant;
            n.constant = Value::object(stream->name, 1);
            return stream;
        }
    }
    reportUndeclared(n, false);
    return t_.error();
}

TypeRef Analyzer::checkStream(BinaryExpr& b, const TypeRef& l, const TypeRef& r) {
    if (l == t_.ostreamType() && b.op == Op::Shl) {
        if (r->kind == Type::Kind::Enum && !r->enumInfo->scoped) return l;   // starý enum vypíše číslo
        if (r->kind == Type::Kind::Enum) {
            error(b.rhs->loc, "bad_operands", {"enum class nejde přímo vypsat přes cout", "an enum class cannot be printed with cout"},
                  {"Převeď ho na číslo: static_cast<int>(hodnota).", "Convert it: static_cast<int>(value)."});
            return t_.error();
        }
        if (r->isArithmetic() || r->kind == Type::Kind::String || r == t_.endlType()) return l;
        if (isUserRecord(r))
            if (TypeRef res = resolveOperator("<<", {&b.lhs, &b.rhs}, b.loc, b.opBinding)) return res;
        error(b.rhs->loc, "bad_operands", {"přes cout nejde vypsat " + q(r->name), "cannot print " + q(r->name) + " with cout"},
              isUserRecord(r) ? Text{"Napiš std::ostream& operator<<(std::ostream& os, const " + r->name + "& x) { return os << …; }",
                                     "Write std::ostream& operator<<(std::ostream& os, const " + r->name + "& x)."} : Text{});
        return t_.error();
    }
    if (l == t_.istreamType() && b.op == Op::Shr) {
        if (!(r->isArithmetic() || r->kind == Type::Kind::String)) {
            error(b.rhs->loc, "bad_operands", {"cin umí načíst jen čísla, znaky a text, ne " + q(r->name),
                                               "cin can only read numbers, characters and text, not " + q(r->name)});
            return t_.error();
        }
        requireLValue(*b.rhs, b.rhs->loc);
        return l;
    }
    error(b.loc, "bad_operands", {"s " + q(l->name) + " jde jen " + (l == t_.istreamType() ? std::string("cin >> proměnná") : std::string("cout << hodnota")),
                                  "with " + q(l->name) + " only " + (l == t_.istreamType() ? std::string("cin >> variable") : std::string("cout << value"))});
    return t_.error();
}

// a[i] – pole, std::vector, std::string (M7a)
TypeRef Analyzer::checkIndex(IndexExpr& e) {
    TypeRef ot = check(*e.object);
    TypeRef it = check(*e.index);
    if (ot->isError() || it->isError()) return t_.error();
    if (isUserRecord(ot)) {
        if (TypeRef res = resolveOperator("[]", {&e.object, &e.index}, e.loc, e.opBinding, true)) {
            e.lvalue = e.opBinding.fn->returnsRef;
            e.isConst = e.opBinding.fn->returnsConstRef;
            return res;
        }
        error(e.loc, "bad_index", {q(ot->name) + " nemá operator[] pro tento index", q(ot->name) + " has no operator[] for this index"});
        return t_.error();
    }
    if (!require(Feature::Arrays, e.loc)) return t_.error();
    if (!it->isIntegral() || it->kind == Type::Kind::Bool) {
        error(e.index->loc, "bad_index", {"index musí být celé číslo, ne " + q(it->name), "an index must be an integer, not " + q(it->name)});
        return t_.error();
    }
    TypeRef elem;
    if (ot->kind == Type::Kind::Array || ot->kind == Type::Kind::Vector) elem = ot->elem;
    else if (ot->kind == Type::Kind::String) elem = t_.charType();
    else if (ot->kind == Type::Kind::Pointer && !ot->isHostPointer()) {   // p[i] == *(p + i)
        e.lvalue = true;
        e.isConst = ot->pointeeConst;
        return ot->elem;
    } else {
        error(e.loc, "bad_index", {q(ot->name) + " nejde indexovat [ ]", q(ot->name) + " cannot be indexed with [ ]"});
        return t_.error();
    }
    e.lvalue = e.object->lvalue;
    e.isConst = e.object->isConst;
    return elem;
}

// for (T x : kontejner) – pole, std::vector, std::string
void Analyzer::checkRangeFor(RangeForStmt& r) {
    TypeRef rt = check(*r.range);
    if (rt->kind == Type::Kind::Struct && rt->structInfo &&
        (rt->name.rfind("std::map<", 0) == 0 || rt->name.rfind("std::set<", 0) == 0 || rt->name.rfind("std::unordered_map<", 0) == 0 ||
         rt->name.rfind("std::unordered_set<", 0) == 0)) {
        // průchod knihovním kontejnerem = průchod jeho seřazeným vectorem prvků
        SourceLoc l = r.range->loc;
        r.range = std::make_unique<MemberExpr>(l, std::move(r.range), "d_", false);
        rt = check(*r.range);
    }
    pushScope();
    int start = ctx_->nextSlot;
    r.firstSlot = start;
    TypeRef elem = t_.error();
    if (!rt->isError()) {
        if (rt->kind == Type::Kind::Array || rt->kind == Type::Kind::Vector) elem = rt->elem;
        else if (rt->kind == Type::Kind::String) elem = t_.charType();
        else error(r.range->loc, "bad_range", {"přes " + q(rt->name) + " nejde procházet cyklem for (x : …)",
                                               "cannot iterate over " + q(rt->name)},
                   {"Range-for umí pole, std::vector a std::string.", "Range-for works with arrays, std::vector and std::string."});
    }
    TypeRef vt = r.varType.isAuto() ? elem : resolveType(r.varType);
    if (!vt) vt = t_.error();
    r.varIsRef = r.varType.isRef;
    if (r.varIsRef) {
        if (!r.range->lvalue)
            error(r.range->loc, "ref_needs_lvalue", {"reference v cyklu potřebuje proměnnou, ne dočasnou hodnotu",
                                                     "a reference loop variable needs a variable, not a temporary"});
        else if (rt->kind == Type::Kind::String)
            error(r.varLoc, "unsupported", {"char& přes std::string hra zatím neumí – použij index s[i]",
                                            "char& over std::string is not supported yet – use s[i]"});
        else if (!vt->isError() && !elem->isError() && vt != elem)
            error(r.varLoc, "type_mismatch", {"reference typu " + q(vt->name) + " nemůže odkazovat na " + q(elem->name),
                                              "a reference of type " + q(vt->name) + " cannot bind to " + q(elem->name)});
        else if (r.range->isConst && !r.varType.isConst)
            error(r.varLoc, "ref_to_const", {"prvky konstantního kontejneru jde procházet jen přes const&",
                                             "elements of a const container need const&"});
    } else if (!vt->isError() && !elem->isError() && conversionCost(elem, vt) < 0) {
        error(r.varLoc, "type_mismatch", {"nelze převést " + q(elem->name) + " na " + q(vt->name),
                                          "cannot convert " + q(elem->name) + " to " + q(vt->name)});
    }
    r.elemType = vt;
    if (r.bindingCount > 0 && !vt->isError() &&
        !(vt->kind == Type::Kind::Struct && vt->structInfo && vt->structInfo->fields.size() == static_cast<size_t>(r.bindingCount)))
        error(r.varLoc, "structured_binding",
              {"počet jmen v [ ] neodpovídá počtu členů typu " + q(vt->name), "the number of names in [ ] does not match the members of " + q(vt->name)});
    // skrytý slot pro adresu kontejneru, pak proměnná cyklu
    r.rangeSlot = ctx_->nextSlot++;
    Symbol sym;
    sym.type = vt;
    sym.isRef = r.varIsRef;
    sym.isConst = r.varType.isConst;
    r.varSlot = declare(r.varName, r.varLoc, std::move(sym))->slot;
    ctx_->maxSlot = std::max(ctx_->maxSlot, ctx_->nextSlot);
    ctx_->loopDepth++;
    checkSubStmt(*r.body);
    ctx_->loopDepth--;
    r.endSlot = ctx_->nextSlot;
    ctx_->nextSlot = start;
    popScope();
}

// p.get() / p.reset() / p.use_count() (M7a)
TypeRef Analyzer::checkSmartCall(CallExpr& c, MemberExpr& m, const TypeRef& base) {
    auto argc = [&](size_t n) {
        if (c.args.size() == n) return true;
        error(c.loc, "arg_count", {m.name + "() nemá argumenty", m.name + "() takes no arguments"});
        return false;
    };
    c.target = CallTarget::Method;
    if (m.name == "get") {
        if (!argc(0)) return t_.error();
        c.containerOp = static_cast<int>(ContainerOp::SmartGet);
        return t_.pointerTo(base->elem);
    }
    if (m.name == "reset") {
        if (!argc(0)) return t_.error();
        if (!requireLValue(*m.object, m.loc)) return t_.error();
        c.containerOp = static_cast<int>(ContainerOp::SmartReset);
        return t_.voidType();
    }
    if (m.name == "use_count" && base->sharedPtr) {
        if (!argc(0)) return t_.error();
        c.containerOp = static_cast<int>(ContainerOp::SmartUseCount);
        return t_.intType();
    }
    std::string all = base->sharedPtr ? "get(), reset(), use_count()" : "get(), reset()";
    error(m.loc, "unknown_member", {q(base->name) + " nemá metodu " + q(m.name), q(base->name) + " has no method " + q(m.name)},
          {"Dostupné metody: " + all + ". K hodnotě se dostaneš přes *p.", "Available methods: " + all + ". Use *p for the value."});
    return t_.error();
}

TypeRef Analyzer::checkContainerCall(CallExpr& c, MemberExpr& m, const TypeRef& base) {
    // kind: 0 = vector i string, 1 = jen vector, 2 = jen string; minArgs..args = počet argumentů
    struct Entry { const char* name; ContainerOp op; int args; bool mutates; int kind; int minArgs = -1; };
    static const Entry table[] = {
        {"substr", ContainerOp::Substr, 2, false, 2, 1},    {"find", ContainerOp::Find, 1, false, 2},
        {"begin", ContainerOp::Begin, 0, false, 1},         {"end", ContainerOp::End, 0, false, 1},
        {"erase", ContainerOp::Erase, 1, true, 1},          {"insert", ContainerOp::Insert, 2, true, 1},
        {"size", ContainerOp::Size, 0, false, 0},           {"length", ContainerOp::Size, 0, false, 2},
        {"empty", ContainerOp::Empty, 0, false, 0},         {"push_back", ContainerOp::PushBack, 1, true, 0},
        {"pop_back", ContainerOp::PopBack, 0, true, 0},     {"back", ContainerOp::Back, 0, false, 0},
        {"front", ContainerOp::Front, 0, false, 0},         {"clear", ContainerOp::Clear, 0, true, 0},
        {"at", ContainerOp::At, 1, false, 0},               {"resize", ContainerOp::Resize, 1, true, 1},
        {"reserve", ContainerOp::Reserve, 1, true, 1},
    };
    const bool isString = base->kind == Type::Kind::String;
    const bool isStdArray = base->kind == Type::Kind::Array;   // std::array: pevná velikost
    TypeRef elem = isString ? t_.charType() : base->elem;
    auto available = [&](const Entry& en) {
        if (isStdArray)
            return en.op == ContainerOp::Size || en.op == ContainerOp::Empty || en.op == ContainerOp::At || en.op == ContainerOp::Back ||
                   en.op == ContainerOp::Front || en.op == ContainerOp::Begin || en.op == ContainerOp::End;
        return en.kind == 0 || (en.kind == 1 && !isString) || (en.kind == 2 && isString);
    };
    if (m.name == "emplace_back" && base->kind == Type::Kind::Vector) {
        // emplace_back(args…): prvek vznikne přímo ve vectoru jako T(args…)
        if (m.object->isConst || !m.object->lvalue) {
            error(m.loc, "assign_const", {"emplace_back jde volat jen na měnitelném vectoru", "emplace_back needs a mutable vector"});
            return t_.error();
        }
        for (auto& a : c.args)
            if (a->kind != ExprKind::InitList) check(*a);
        c.target = CallTarget::Method;
        c.containerOp = static_cast<int>(ContainerOp::EmplaceBack);
        c.constructType = elem;
        if (c.args.size() == 1 && c.args[0]->kind != ExprKind::InitList && c.args[0]->type == elem) checkInit(c.args[0], elem, c.args[0]->loc);
        else checkConstruct(elem, c.args, c.loc, false, &c.ctorBinding);
        return t_.voidType();
    }
    for (const Entry& en : table) {
        if (m.name != en.name || !available(en)) continue;
        const int minArgs = en.minArgs >= 0 ? en.minArgs : en.args;
        if (static_cast<int>(c.args.size()) < minArgs || static_cast<int>(c.args.size()) > en.args) {
            error(c.loc, "arg_count", {m.name + "() potřebuje " + std::to_string(en.args) + " argument(y)",
                                       m.name + "() takes " + std::to_string(en.args) + " argument(s)"});
            return t_.error();
        }
        if (en.mutates && m.object->isConst) {
            error(m.loc, "assign_const", {"konstantní " + q(base->name) + " nejde měnit (" + m.name + ")",
                                          "a const " + q(base->name) + " cannot be modified (" + m.name + ")"});
            return t_.error();
        }
        if (en.mutates && !m.object->lvalue) {
            error(m.loc, "not_lvalue", {m.name + "() jde volat jen na proměnné", m.name + "() needs a variable"});
            return t_.error();
        }
        c.target = CallTarget::Method;
        c.containerOp = static_cast<int>(en.op);
        switch (en.op) {
        case ContainerOp::Size: return t_.intType();   // ve hře int (v C++ size_t bez znaménka) – Kodex
        case ContainerOp::Empty: return t_.boolType();
        case ContainerOp::PushBack: checkInit(c.args[0], elem, c.args[0]->loc); return t_.voidType();
        case ContainerOp::Reserve: checkInit(c.args[0], t_.intType(), c.args[0]->loc); return t_.voidType();
        case ContainerOp::At:
        case ContainerOp::Resize: checkInit(c.args[0], t_.intType(), c.args[0]->loc); return en.op == ContainerOp::At ? elem : t_.voidType();
        case ContainerOp::Back:
        case ContainerOp::Front: return elem;
        case ContainerOp::Substr:
            for (auto& a : c.args) checkInit(a, t_.intType(), a->loc);
            return t_.stringType();
        case ContainerOp::Find:
            if (!(c.args[0]->type && (c.args[0]->type->kind == Type::Kind::Char)))
                checkInit(c.args[0], t_.stringType(), c.args[0]->loc);
            return t_.intType();   // -1 = nenalezeno (std::string::npos), viz Kodex
        case ContainerOp::Begin:
        case ContainerOp::End: return t_.iteratorOf(elem);
        case ContainerOp::Erase:
            checkInit(c.args[0], t_.iteratorOf(elem), c.args[0]->loc);
            return t_.iteratorOf(elem);
        case ContainerOp::Insert:
            checkInit(c.args[0], t_.iteratorOf(elem), c.args[0]->loc);
            checkInit(c.args[1], elem, c.args[1]->loc);
            return t_.iteratorOf(elem);
        default: return t_.voidType();
        }
    }
    std::string all;
    for (const Entry& en : table)
        if (available(en)) all += (all.empty() ? "" : ", ") + std::string(en.name) + "()";
    error(m.loc, "unknown_member", {q(base->name) + " nemá metodu " + q(m.name), q(base->name) + " has no method " + q(m.name)},
          {"Dostupné metody: " + all, "Available methods: " + all});
    return t_.error();
}

TypeRef Analyzer::checkUnary(UnaryExpr& u) {
    TypeRef t = check(*u.operand);
    if (t->isError()) return t_.error();
    if (isUserRecord(t) && u.op != Op::AddressOf) {
        TypeRef res;
        if (u.op == Op::PostInc || u.op == Op::PostDec) {   // a++ = operator++(int)
            ExprPtr dummy = std::make_unique<LiteralExpr>(ExprKind::IntLit, u.loc);
            static_cast<LiteralExpr&>(*dummy).value = Value::fromInt(0);
            dummy->type = t_.intType();
            res = resolveOperator(opSpelling(u.op), {&u.operand, &dummy}, u.loc, u.opBinding);
            u.opBinding.postfix = true;
        } else {
            res = resolveOperator(opSpelling(u.op), {&u.operand}, u.loc, u.opBinding);
        }
        if (res) {
            u.lvalue = u.opBinding.fn->returnsRef;
            u.isConst = u.opBinding.fn->returnsConstRef;
            return res;
        }
        if (u.op == Op::Not && contextualBool(*u.operand)) return t_.boolType();   // !opt
        error(u.loc, "bad_operand", {"pro " + q(t->name) + " není operátor " + q(std::string("operator") + opSpelling(u.op)),
                                     "no " + q(std::string("operator") + opSpelling(u.op)) + " for " + q(t->name)});
        return t_.error();
    }
    auto bad = [&]() {
        error(u.loc, "bad_operand", {"operátor " + q(opSpelling(u.op)) + " nejde použít na " + q(t->name),
                                     "operator " + q(opSpelling(u.op)) + " cannot be applied to " + q(t->name)});
        return t_.error();
    };
    switch (u.op) {
    case Op::Neg:
    case Op::Plus:
        if (t->isArithmetic()) return promote(t);
        if (u.op == Op::Neg && isVec2(t)) return t;
        return bad();
    case Op::Not:
        if (t->isScalar() || t->kind == Type::Kind::HostClass) return t_.boolType();
        return bad();
    case Op::BitNot:
        if (t->isIntegral()) return promote(t);
        return bad();
    case Op::PreInc:
    case Op::PreDec:
    case Op::PostInc:
    case Op::PostDec:
        if (!t->isArithmetic() && !(t->kind == Type::Kind::Pointer && !t->isHostPointer()) && t->kind != Type::Kind::Iterator) return bad();
        if (t->kind == Type::Kind::Bool) return bad();
        requireLValue(*u.operand, u.loc);
        if (u.op == Op::PreInc || u.op == Op::PreDec) {
            u.lvalue = true;
        }
        return t;
    case Op::Deref:
        if (t->kind == Type::Kind::Iterator || t->kind == Type::Kind::SmartPtr) {   // *it, *p
            u.lvalue = true;
            return t->elem;
        }
        if (t->kind != Type::Kind::Pointer) {
            error(u.loc, "deref_non_pointer", {"'*' jde použít jen na ukazatel, ne na " + q(t->name),
                                               "'*' can only be applied to a pointer, not " + q(t->name)});
            return t_.error();
        }
        if (!t->isHostPointer()) require(Feature::Pointers, u.loc);
        u.lvalue = true;
        u.isConst = t->pointeeConst;
        return t->elem;
    case Op::AddressOf:
        if (!require(Feature::Pointers, u.loc)) return t_.error();
        if (!u.operand->lvalue) {
            error(u.loc, "address_of_rvalue", {"adresu '&' má jen proměnná", "only a variable has an address '&'"});
            return t_.error();
        }
        if (t->kind == Type::Kind::HostClass) {
            error(u.loc, "address_of_host", {"adresu herního objektu nejde získat", "cannot take the address of a game object"});
            return t_.error();
        }
        return t_.pointerTo(t, u.operand->isConst);   // &const_promenna je const T*
    default: return bad();
    }
}

TypeRef Analyzer::binaryResult(Op op, const TypeRef& lIn, const TypeRef& rIn, SourceLoc loc, bool report) {
    using K = Type::Kind;
    // starý enum (bez class) se v aritmetice a při porovnání s číslem chová jako int
    auto plain = [](const TypeRef& t) { return t->kind == K::Enum && t->enumInfo && !t->enumInfo->scoped; };
    const bool mixPlain = (plain(lIn) && rIn != lIn) || (plain(rIn) && rIn != lIn) ||
                          (plain(lIn) && op != Op::Eq && op != Op::Ne && op != Op::Lt && op != Op::Gt && op != Op::Le && op != Op::Ge);
    const TypeRef& l = mixPlain && plain(lIn) ? t_.intType() : lIn;
    const TypeRef& r = mixPlain && plain(rIn) ? t_.intType() : rIn;
    auto bad = [&]() {
        if (report) {
            Text hint;
            if ((op == Op::Mod) && (l->kind == K::Double || r->kind == K::Double))
                hint = {"Zbytek po dělení % funguje jen s celými čísly. Pro double použij std::fmod.",
                        "Remainder % only works with integers."};
            error(loc, "bad_operands",
                  {"operátor " + q(opSpelling(op)) + " nejde použít na " + q(l->name) + " a " + q(r->name),
                   "operator " + q(opSpelling(op)) + " cannot be applied to " + q(l->name) + " and " + q(r->name)},
                  hint);
        }
        return t_.error();
    };
    switch (op) {
    case Op::Add:
    case Op::Sub:
    case Op::Mul:
    case Op::Div:
        if (l->isArithmetic() && r->isArithmetic()) return common(l, r);
        if (isVec2(l) && isVec2(r) && (op == Op::Add || op == Op::Sub)) return l;
        if (isVec2(l) && r->isArithmetic() && (op == Op::Mul || op == Op::Div)) return l;
        if (l->isArithmetic() && isVec2(r) && op == Op::Mul) return r;
        if (op == Op::Add && l->kind == K::String && (r->kind == K::String || r->kind == K::Char)) {
            if (report) require(Feature::Strings, loc);
            return t_.stringType();
        }
        if (l->kind == K::Pointer && !l->isHostPointer() && r->isIntegral() && (op == Op::Add || op == Op::Sub)) return l;
        if (l->kind == K::Iterator && r->isIntegral() && (op == Op::Add || op == Op::Sub)) return l;
        if (l->kind == K::Iterator && l == r && op == Op::Sub) return t_.intType();
        if (l->kind == K::Pointer && l == r && op == Op::Sub) return t_.intType();
        return bad();
    case Op::Mod:
    case Op::BitAnd:
    case Op::BitOr:
    case Op::BitXor:
    case Op::Shl:
    case Op::Shr:
        if (l->isIntegral() && r->isIntegral()) return (op == Op::Shl || op == Op::Shr) ? promote(l) : common(l, r);
        return bad();
    case Op::And:
    case Op::Or:
        if ((l->isScalar() || l->kind == K::HostClass) && (r->isScalar() || r->kind == K::HostClass)) return t_.boolType();
        return bad();
    case Op::Lt:
    case Op::Gt:
    case Op::Le:
    case Op::Ge:
        if (l->isArithmetic() && r->isArithmetic()) return t_.boolType();
        if (l->kind == K::Enum && l == r) return t_.boolType();
        if (l->kind == K::String && r->kind == K::String) return t_.boolType();
        if (l->kind == K::Pointer && l == r) return t_.boolType();
        if (l->kind == K::Iterator && l == r) return t_.boolType();
        return bad();
    case Op::Eq:
    case Op::Ne:
        if (l->isArithmetic() && r->isArithmetic()) return t_.boolType();
        if (l->kind == K::Enum && l == r) return t_.boolType();
        if (l->kind == K::String && r->kind == K::String) return t_.boolType();
        if (l->isPointerLike() && r->isPointerLike() &&
            (l->kind == K::Null || r->kind == K::Null || l == r || conversionCost(l, r) >= 0 || conversionCost(r, l) >= 0))
            return t_.boolType();
        if (l->kind == K::HostClass && l == r) return t_.boolType();
        if (l->kind == K::Iterator && l == r) return t_.boolType();
        if (l->kind == K::SmartPtr && (r->kind == K::Null || l == r)) return t_.boolType();
        if (r->kind == K::SmartPtr && l->kind == K::Null) return t_.boolType();
        if (isVec2(l) && isVec2(r)) return t_.boolType();
        if (l->kind == K::Enum && r->isArithmetic()) {
            if (report)
                error(loc, "bad_operands", {"výčet " + q(l->name) + " nejde porovnat s číslem",
                                            "enum " + q(l->name) + " cannot be compared with a number"},
                      {"Porovnej s hodnotou výčtu, např. " + l->name + "::" + l->enumInfo->values[0],
                       "Compare with an enum value, e.g. " + l->name + "::" + l->enumInfo->values[0]});
            return t_.error();
        }
        return bad();
    default: return bad();
    }
}

namespace {

// Přístupy k proměnným ve výrazu (pro detekci nedefinovaného pořadí změn).
std::string accessPath(const Expr& e) {
    if (e.kind == ExprKind::Name) {
        const auto& n = static_cast<const NameExpr&>(e);
        if (n.resolved == NameKind::Local || n.resolved == NameKind::Global || n.resolved == NameKind::Field ||
            n.resolved == NameKind::Capture)
            return n.full();
        return {};
    }
    if (e.kind == ExprKind::Member) {
        const auto& m = static_cast<const MemberExpr&>(e);
        std::string base = accessPath(*m.object);
        return base.empty() ? std::string() : base + "." + m.name;
    }
    return {};
}

void collectAccess(const Expr& e, std::set<std::string>& reads, std::set<std::string>& writes) {
    switch (e.kind) {
    case ExprKind::Name:
    case ExprKind::Member: {
        std::string p = accessPath(e);
        if (!p.empty()) reads.insert(p);
        else if (e.kind == ExprKind::Member) collectAccess(*static_cast<const MemberExpr&>(e).object, reads, writes);
        break;
    }
    case ExprKind::Unary:
    case ExprKind::Postfix: {
        const auto& u = static_cast<const UnaryExpr&>(e);
        bool modifies = u.op == Op::PreInc || u.op == Op::PreDec || u.op == Op::PostInc || u.op == Op::PostDec;
        std::string p = modifies ? accessPath(*u.operand) : std::string();
        if (!p.empty()) {
            writes.insert(p);
            reads.insert(p);
        } else {
            collectAccess(*u.operand, reads, writes);
        }
        break;
    }
    case ExprKind::Assign: {
        const auto& a = static_cast<const AssignExpr&>(e);
        std::string p = accessPath(*a.target);
        if (!p.empty()) {
            writes.insert(p);
            if (a.op != Op::Assign) reads.insert(p);
        } else {
            collectAccess(*a.target, reads, writes);
        }
        collectAccess(*a.value, reads, writes);
        break;
    }
    case ExprKind::Binary: {
        const auto& b = static_cast<const BinaryExpr&>(e);
        collectAccess(*b.lhs, reads, writes);
        collectAccess(*b.rhs, reads, writes);
        break;
    }
    case ExprKind::Conditional: {
        const auto& c = static_cast<const ConditionalExpr&>(e);
        collectAccess(*c.cond, reads, writes);
        collectAccess(*c.then, reads, writes);
        collectAccess(*c.otherwise, reads, writes);
        break;
    }
    case ExprKind::Call: {
        const auto& c = static_cast<const CallExpr&>(e);
        if (c.callee->kind == ExprKind::Member) collectAccess(*static_cast<const MemberExpr&>(*c.callee).object, reads, writes);
        for (const auto& a : c.args) collectAccess(*a, reads, writes);
        break;
    }
    case ExprKind::Cast: collectAccess(*static_cast<const CastExpr&>(e).operand, reads, writes); break;
    case ExprKind::Index: {
        const auto& i = static_cast<const IndexExpr&>(e);
        collectAccess(*i.object, reads, writes);
        collectAccess(*i.index, reads, writes);
        break;
    }
    case ExprKind::BraceInit:
        for (const auto& a : static_cast<const BraceInitExpr&>(e).args) collectAccess(*a, reads, writes);
        break;
    case ExprKind::InitList:
        for (const auto& a : static_cast<const InitListExpr&>(e).elements) collectAccess(*a, reads, writes);
        break;
    default: break;
    }
}

std::string firstConflict(const std::set<std::string>& writes, const std::set<std::string>& reads,
                          const std::set<std::string>& otherWrites) {
    for (const auto& w : writes)
        if (reads.count(w) || otherWrites.count(w)) return w;
    return {};
}

} // namespace

void Analyzer::checkUnsequenced(const BinaryExpr& b) {
    // && a || mají pevné pořadí (zkratové vyhodnocení) – tam je změna i čtení v pořádku.
    if (b.op == Op::And || b.op == Op::Or) return;
    std::set<std::string> lr, lw, rr, rw;
    collectAccess(*b.lhs, lr, lw);
    collectAccess(*b.rhs, rr, rw);
    std::string name = firstConflict(lw, rr, rw);
    if (name.empty()) name = firstConflict(rw, lr, lw);
    if (name.empty()) return;
    error(b.loc, "unsequenced",
          {"proměnná " + q(name) + " se v jednom výrazu mění a zároveň znovu používá – pořadí není určené, je to nedefinované chování",
           "variable " + q(name) + " is modified and used again in one expression – the order is unsequenced, which is undefined behaviour"},
          {"Rozděl to do dvou příkazů, např. nejdřív " + name + "++; a pak výpočet. Skutečné kompilátory to obvykle "
           "přeloží jen s varováním, ale výsledek může být jakýkoli.",
           "Split it into two statements, e.g. " + name + "++; first and then the calculation. Real compilers usually "
           "accept it with just a warning, but the result can be anything."});
}

TypeRef Analyzer::checkBinary(BinaryExpr& b) {
    TypeRef l = check(*b.lhs);
    TypeRef r = check(*b.rhs);
    if (l->isError() || r->isError()) return t_.error();
    if (l->kind == Type::Kind::Stream || r->kind == Type::Kind::Stream) {
        if (l->kind != Type::Kind::Stream || l == t_.endlType()) {
            error(b.loc, "bad_operands", {"std::endl a proudy jde použít jen za cout <<", "std::endl and streams can only follow cout <<"});
            return t_.error();
        }
        return checkStream(b, l, r);
    }
    if ((b.op == Op::And || b.op == Op::Or) && (isUserRecord(l) || isUserRecord(r))) {   // opt && x: explicit operator bool
        bool okL = isUserRecord(l) ? contextualBool(*b.lhs) : (l->isScalar() || l->kind == Type::Kind::SmartPtr);
        bool okR = isUserRecord(r) ? contextualBool(*b.rhs) : (r->isScalar() || r->kind == Type::Kind::SmartPtr);
        if (okL && okR) return t_.boolType();
    }
    if (isUserRecord(l) || isUserRecord(r)) {
        if (TypeRef res = resolveOperator(opSpelling(b.op), {&b.lhs, &b.rhs}, b.loc, b.opBinding)) {
            b.lvalue = b.opBinding.fn->returnsRef;
            b.isConst = b.opBinding.fn->returnsConstRef;
            return res;
        }
        std::string sym = opSpelling(b.op);
        error(b.loc, "bad_operands", {"pro " + q(l->name) + " " + sym + " " + q(r->name) + " není operátor " + q("operator" + sym),
                                      "no " + q("operator" + sym) + " for " + q(l->name) + " " + sym + " " + q(r->name)},
              {"Napiš ho jako metodu (" + l->name + " operator" + sym + "(const " + r->name + "& o) const) nebo volnou funkci. "
               "U const objektu musí být metoda const.",
               "Write it as a member function or a free function. On a const object the method must be const."});
        return t_.error();
    }
    checkUnsequenced(b);
    // pole + n: pole se převede na ukazatel na první prvek (std::sort(a, a + 5))
    if ((b.op == Op::Add || b.op == Op::Sub) && l->kind == Type::Kind::Array && !l->stdArray && r->isIntegral()) {
        require(Feature::Pointers, b.loc);
        b.lhs->decay = true;
        l = b.lhs->type = t_.pointerTo(l->elem, b.lhs->isConst);
    }
    return binaryResult(b.op, l, r, b.loc, true);
}

TypeRef Analyzer::checkAssign(AssignExpr& a) {
    TypeRef target = check(*a.target);
    if (a.op == Op::Assign && target->kind == Type::Kind::Struct && !target->structInfo->builtin &&
        (target->structInfo->copyAssign || target->structInfo->moveAssign)) {
        // uživatelský operator= (kopírovací / přesouvací) – volá se jako metoda levé strany
        StructInfo& info = *target->structInfo;
        requireLValue(*a.target, a.loc);
        std::vector<FunctionDecl*> ops;
        for (FunctionDecl* m : info.methods)
            if (m->name == "operator=") ops.push_back(m);
        CallExpr call(a.loc, nullptr);
        call.args.push_back(std::move(a.value));
        if (call.args[0]->kind != ExprKind::InitList) check(*call.args[0]);
        int before = errors_;
        TypeRef r = checkUserCall(call, "operator=", ops, CallTarget::UserMethod, a.target->isConst);
        a.value = std::move(call.args[0]);
        bool selected = !r->isError() && call.function;
        if (!selected && info.copyAssignDeleted) {
            // chyba „&& se neváže na proměnnou“ zde znamená: kopírovací přiřazení neexistuje
            diags_.erase(std::remove_if(diags_.begin(), diags_.end(), [&](const Diagnostic& d) { return d.code == "rvalue_ref_needs_rvalue" && d.line == a.loc.line; }), diags_.end());
            errors_ = before;
            error(a.loc, "deleted_function", {"kopírovací přiřazení " + q(target->name) + " je smazané – použij std::move",
                                              "copy assignment of " + q(target->name) + " is deleted – use std::move"});
        }
        if (!r->isError() && call.function) {
            a.opFn = call.function;
            a.argByRef = call.argByRef[0];
        }
        a.lvalue = true;
        return target;
    }
    if (a.op != Op::Assign && isUserRecord(target)) {   // a += b – členský operator+=
        OperatorBinding ob;
        if (a.value->kind != ExprKind::InitList) check(*a.value);
        if (TypeRef res = resolveOperator(opSpelling(a.op), {&a.target, &a.value}, a.loc, ob, true)) {
            a.opFn = ob.fn;
            a.argByRef = !ob.byRef.empty() && ob.byRef[0];
            a.lvalue = ob.fn->returnsRef;
            return res;
        }
        error(a.loc, "bad_operands", {q(target->name) + " nemá " + q(std::string("operator") + opSpelling(a.op)),
                                      q(target->name) + " has no " + q(std::string("operator") + opSpelling(a.op))});
        return t_.error();
    }
    if (a.op == Op::Assign && target->kind == Type::Kind::Struct && !target->structInfo->builtin &&
        target->structInfo->copyAssignDeleted && !target->structInfo->hasConstMember) {
        error(a.loc, "deleted_function", {"kopírovací přiřazení " + q(target->name) + " je smazané",
                                          "copy assignment of " + q(target->name) + " is deleted"},
              {"Třída s vlastním přesunem (&&) nebo smazaným kopírováním nejde kopírovat pomocí =. Použij std::move.",
               "A class with custom move (&&) or deleted copy cannot be copied with =. Use std::move."});
    }
    if (a.op == Op::Assign && target->kind == Type::Kind::Struct && !target->structInfo->builtin &&
        (target->structInfo->needsCopyCall || target->structInfo->needsDtor))
        a.recordAssign = true;
    if (a.op == Op::Assign && target->kind == Type::Kind::Struct && !target->structInfo->builtin &&
        target->structInfo->hasConstMember) {
        error(a.loc, "deleted_assignment", {"objekt typu " + q(target->name) + " má const člen, a proto ho nejde přiřadit",
                                            "an object of type " + q(target->name) + " has a const member and cannot be assigned"},
              {"Const člen se po vytvoření nesmí změnit – vytvoř raději nový objekt.",
               "A const member cannot change after creation – create a new object instead."});
    }
    if (a.op == Op::Assign) {
        assignContext_ = true;   // přiřazení objektu nevolá kopírovací konstruktor
        if (!target->isError()) checkInit(a.value, target, a.value->loc);
        else if (a.value->kind != ExprKind::InitList) check(*a.value);
        assignContext_ = false;
    } else {
        TypeRef v = check(*a.value);
        if (!target->isError() && !v->isError()) {
            Op bin = Op::Add;
            switch (a.op) {
            case Op::AddAssign: bin = Op::Add; break;
            case Op::SubAssign: bin = Op::Sub; break;
            case Op::MulAssign: bin = Op::Mul; break;
            case Op::DivAssign: bin = Op::Div; break;
            case Op::ModAssign: bin = Op::Mod; break;
            case Op::AndAssign: bin = Op::BitAnd; break;
            case Op::OrAssign: bin = Op::BitOr; break;
            case Op::XorAssign: bin = Op::BitXor; break;
            case Op::ShlAssign: bin = Op::Shl; break;
            case Op::ShrAssign: bin = Op::Shr; break;
            default: break;
            }
            TypeRef res = binaryResult(bin, target, v, a.loc, true);
            if (!res->isError() && conversionCost(res, target) < 0)
                error(a.loc, "type_mismatch", {"výsledek " + q(res->name) + " nejde uložit do " + q(target->name),
                                               "result " + q(res->name) + " cannot be stored in " + q(target->name)});
        }
    }
    if (!target->isError()) requireLValue(*a.target, a.loc);
    a.lvalue = true;
    return target;
}

TypeRef Analyzer::checkConditional(ConditionalExpr& c) {
    require(Feature::Conditions, c.loc);
    checkCondition(*c.cond);
    TypeRef a = check(*c.then);
    TypeRef b = check(*c.otherwise);
    if (a->isError() || b->isError()) return t_.error();
    if (a == b) {
        c.lvalue = c.then->lvalue && c.otherwise->lvalue;
        return a;
    }
    if (a->isArithmetic() && b->isArithmetic()) return common(a, b);
    if (a->kind == Type::Kind::Null && b->kind == Type::Kind::Pointer) return b;
    if (b->kind == Type::Kind::Null && a->kind == Type::Kind::Pointer) return a;
    error(c.loc, "type_mismatch", {"obě větve ?: musí mít stejný typ (" + a->name + " vs. " + b->name + ")",
                                   "both branches of ?: must have the same type (" + a->name + " vs. " + b->name + ")"});
    return t_.error();
}

TypeRef Analyzer::checkCast(CastExpr& c) {
    TypeRef target = resolveType(c.target);
    TypeRef from = check(*c.operand);
    if (!target) {
        error(c.loc, "bad_cast", {"na auto nejde přetypovat", "cannot cast to auto"});
        return t_.error();
    }
    if (target->isError() || from->isError()) return t_.error();
    bool ok = from == target || (from->isArithmetic() && target->isArithmetic()) ||
              (from->kind == Type::Kind::Enum && target->isArithmetic()) ||
              (from->isArithmetic() && target->kind == Type::Kind::Enum);
    if (!ok) {
        error(c.loc, "bad_cast", {"nelze přetypovat " + q(from->name) + " na " + q(target->name),
                                  "cannot cast " + q(from->name) + " to " + q(target->name)});
        return t_.error();
    }
    return target;
}

void Analyzer::checkRecordInit(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces,
                               CtorBinding* out, bool copyInit) {
    if (type->structInfo->hasUserCtor) {
        CtorBinding local;
        resolveCtor(type, args, loc, braces, copyInit, out ? *out : local);
        return;
    }
    if (args.empty()) {
        if (braces)
            for (const FieldInfo& f : type->structInfo->fields)
                if (!f.initExpr && f.initialValue.isVoid()) requireDefault(f.type, loc);
        return;
    }
    if (args.size() == 1 && args.front()->kind != ExprKind::InitList) {
        Expr& arg = *args.front();
        if (!arg.type) check(arg);
        if (arg.type == type) checkConversion(arg, type, arg.loc);   // smazané kopírování
        if (arg.type == type || arg.type->isError()) return;  // implicitní kopírovací konstruktor
    }
    if (!braces) {
        error(loc, "no_matching_constructor", {"typ " + q(type->name) + " nemá odpovídající konstruktor",
                                                 "type " + q(type->name) + " has no matching constructor"},
              {"Ve složených závorkách můžeš zadat hodnoty veřejných členů.", "Use braces to initialize public members."});
        return;
    }
    const auto& fields = type->structInfo->fields;
    if (std::any_of(fields.begin(), fields.end(), [](const FieldInfo& f) { return !f.isPublic; })) {
        error(loc, "not_aggregate", {q(type->name) + " má neveřejné členy a není agregát",
                                       q(type->name) + " has non-public members and is not an aggregate"});
        return;
    }
    if (args.size() > fields.size()) {
        error(loc, "too_many_init", {"příliš mnoho hodnot pro " + q(type->name), "too many values for " + q(type->name)});
        return;
    }
    for (size_t i = 0; i < args.size(); ++i) {
        if (args[i]->type) {
            checkConversion(*args[i], fields[i].type, args[i]->loc);
            if (args[i]->kind != ExprKind::InitList) checkNarrowing(*args[i], fields[i].type);
        } else {
            checkListElement(args[i], fields[i].type);
        }
    }
    for (size_t i = args.size(); i < fields.size(); ++i)
        if (!fields[i].initExpr && fields[i].initialValue.isVoid()) requireDefault(fields[i].type, loc);
}

// Objekt typu T vznikne bez argumentů (T x; vector<T>(n); člen bez inicializace) – musí mít výchozí konstruktor.
void Analyzer::requireDefault(const TypeRef& type, SourceLoc loc) {
    TypeRef t = type;
    while (t && t->kind == Type::Kind::Array) t = t->elem;
    if (!t || t->kind != Type::Kind::Struct || t->structInfo->builtin) return;
    const StructInfo& s = *t->structInfo;
    if (s.defaultCtor && s.defaultCtor->isDeleted) {
        error(loc, "deleted_function", {"výchozí konstruktor " + q(s.name) + " je smazaný (= delete)",
                                        "the default constructor of " + q(s.name) + " is deleted (= delete)"});
        return;
    }
    if (s.defaultCtor && !s.defaultCtor->isPublic && currentRecord() != t->structInfo) {
        error(loc, "private_member", {"výchozí konstruktor " + q(s.name) + " je neveřejný", "the default constructor of " + q(s.name) + " is not public"});
        return;
    }
    if (s.defaultCtor && !s.defaultCtor->isDefaulted && !s.defaultCtor->body) {
        error(loc, "undefined_function", {"výchozí konstruktor " + q(s.name) + " je deklarovaný, ale nemá tělo",
                                          "the default constructor of " + q(s.name) + " is declared but has no body"});
        return;
    }
    if (s.noDefault)
        error(loc, "no_default_ctor", {q(s.name) + " nemá výchozí konstruktor – objekt potřebuje argumenty, např. " + s.name + " x(…);",
                                       q(s.name) + " has no default constructor – the object needs arguments, e.g. " + s.name + " x(…);"},
              {"Konstruktor s parametry potlačí automatický výchozí konstruktor. Přidej " + s.name + "() nebo " + s.name + "() = default;",
               "A constructor with parameters suppresses the implicit default constructor. Add " + s.name + "() or " + s.name + "() = default;"});
}

// Výběr konstruktoru podle argumentů (přetěžování jako u metod). braces: kontrola zúžení, copyInit: zákaz explicit.
bool Analyzer::resolveCtor(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces, bool copyInit,
                           CtorBinding& out) {
    StructInfo& s = *type->structInfo;
    // T{a, b, c} s konstruktorem T(std::initializer_list<E>): všechny hodnoty jdou do seznamu (C++ ho upřednostní)
    if (braces && !args.empty()) {
        bool listCtor = false;
        for (const FunctionDecl* m : s.constructors)
            if (m->params.size() == 1 &&
                (m->params[0].typeSpec.name == "std::initializer_list" || m->params[0].typeSpec.name == "initializer_list"))
                listCtor = true;
        bool copy = args.size() == 1 && args[0]->kind != ExprKind::InitList && args[0]->type == type;
        bool alreadyList = args.size() == 1 && args[0]->kind == ExprKind::InitList;
        if (listCtor && alreadyList) static_cast<InitListExpr&>(*args[0]).fromListCtor = true;
        if (listCtor && !copy && !alreadyList) {
            ExprPtr list = makeInitList(args, loc);
            static_cast<InitListExpr&>(*list).fromListCtor = true;
            args.clear();
            args.push_back(std::move(list));
        }
    }
    for (auto& a : args)
        if (a->kind != ExprKind::InitList && !a->type) check(*a);
    if (args.size() == 1 && args.front()->kind != ExprKind::InitList && args.front()->type &&
        (args.front()->type == type || args.front()->type->isError())) {
        if (args.front()->type == type) checkConversion(*args.front(), type, args.front()->loc);   // smazané kopírování
        return true;   // kopírovací / přesouvací konstruktor
    }
    if (args.empty()) {
        requireDefault(type, loc);
        out.ctor = s.defaultCtor && !s.defaultCtor->isDefaulted ? s.defaultCtor : nullptr;
        return !s.noDefault;
    }
    std::vector<FunctionDecl*> ctors;
    for (FunctionDecl* f : s.constructors) ctors.push_back(f);
    CallExpr call(loc, nullptr);
    call.args = std::move(args);
    int before = errors_;
    TypeRef r = checkUserCall(call, s.name, ctors, CallTarget::UserMethod, false);
    args = std::move(call.args);
    if (r->isError() || !call.function) {
        if (errors_ == before)
            error(loc, "no_matching_constructor", {"žádný konstruktor " + q(s.name) + " nesedí na tyto argumenty",
                                                   "no constructor of " + q(s.name) + " matches these arguments"});
        for (auto& d : diags_)
            if ((d.code == "no_matching_overload" || d.code == "arg_count") && d.line == loc.line) d.code = "no_matching_constructor";
        return false;
    }
    FunctionDecl* ctor = call.function;
    if (ctor->isDeleted) {
        error(loc, "deleted_function", {"tento konstruktor " + q(s.name) + " je smazaný (= delete)", "this constructor of " + q(s.name) + " is deleted"});
        return false;
    }
    if (ctor->isExplicit && copyInit) {
        error(loc, "explicit_ctor", {"konstruktor " + q(s.name) + " je explicit – napiš typ výslovně, např. " + s.name + " x(…);",
                                     "the constructor of " + q(s.name) + " is explicit – name the type, e.g. " + s.name + " x(…);"});
        return false;
    }
    if (braces)
        for (size_t i = 0; i < args.size(); ++i)
            if (args[i]->kind != ExprKind::InitList && i < ctor->params.size()) checkNarrowing(*args[i], ctor->params[i].type);
    out.ctor = ctor;
    out.byRef = call.argByRef;
    return true;
}


// Přetížený operátor: nejdřív členská metoda levého operandu (a.operator+(b)), pak volná funkce operator+(a, b).
// Vrací typ výsledku, nebo nullptr, když žádná verze neexistuje / nesedí (chybu pak ohlásí volající).
TypeRef Analyzer::resolveOperator(const std::string& sym, std::vector<ExprPtr*> operands, SourceLoc loc, OperatorBinding& out,
                                  bool memberOnly) {
    const std::string name = "operator" + sym;
    Expr& first = **operands[0];
    auto attempt = [&](std::vector<FunctionDecl*> cands, bool member) -> TypeRef {
        if (cands.empty()) return nullptr;
        CallExpr call(loc, nullptr);
        for (size_t i = member ? 1 : 0; i < operands.size(); ++i) call.args.push_back(std::move(*operands[i]));
        size_t diagBefore = diags_.size();
        int errBefore = errors_;
        TypeRef r = checkUserCall(call, name, cands, member ? CallTarget::UserMethod : CallTarget::User, member && first.isConst);
        for (size_t i = member ? 1 : 0, k = 0; i < operands.size(); ++i, ++k) *operands[i] = std::move(call.args[k]);
        if (r->isError() || !call.function) {
            diags_.resize(diagBefore);
            errors_ = errBefore;
            return nullptr;
        }
        out.fn = call.function;
        out.member = member;
        out.byRef = call.argByRef;
        return r;
    };
    if (isUserRecord(first.type)) {
        std::vector<FunctionDecl*> cands;
        bool exists = false;
        for (const StructInfo* level = first.type->structInfo; level && !exists; level = level->base)
            for (FunctionDecl* m : level->methods)
                if (m->name == name && m->params.size() + 1 == operands.size()) {
                    exists = true;
                    if (!first.isConst || m->isConstMethod) cands.push_back(m);
                }
        if (TypeRef r = attempt(cands, true)) return r;
    }
    if (memberOnly) return nullptr;
    std::vector<FunctionDecl*> free;
    auto it = prog_.functionsByName.find(name);
    if (it != prog_.functionsByName.end())
        for (FunctionDecl* f : it->second)
            if (!f->owner && f->params.size() == operands.size()) free.push_back(f);
    return attempt(free, false);
}

// Inicializační seznam konstruktoru: členy (v pořadí deklarace), nebo delegace na jiný konstruktor.
void Analyzer::checkMemberInitList(FunctionDecl& fn) {
    StructInfo* record = fn.owner;
    TypeRef self = t_.findNamed(record->name);
    std::vector<int> done(record->fields.size(), 0);
    int lastIndex = -1;
    bool orderWarned = false;
    for (auto& mi : fn.memberInits) {
        if (mi.name == record->name) {
            mi.isDelegate = true;
            if (fn.memberInits.size() > 1)
                error(mi.loc, "delegating_with_others", {"delegující konstruktor nesmí inicializovat i členy",
                                                         "a delegating constructor cannot also initialize members"});
            resolveCtor(self, mi.args, mi.loc, mi.brace, false, mi.ctorBinding);
            if (mi.ctorBinding.ctor == &fn)
                error(mi.loc, "delegate_self", {"konstruktor deleguje sám na sebe – nikdy by neskončil", "the constructor delegates to itself"});
            continue;
        }
        if (record->base && mi.name == record->base->name) {   // Potomek(…) : Predek(…)
            mi.isBase = true;
            if (&mi != &fn.memberInits.front())
                warning(mi.loc, "init_order", {"předek se inicializuje vždy jako první, ať je v seznamu kdekoli",
                                               "the base is always initialized first, wherever it is in the list"});
            resolveCtor(t_.findNamed(record->base->name), mi.args, mi.loc, mi.brace, false, mi.ctorBinding);
            continue;
        }
        int idx = record->findField(mi.name);
        if (idx >= 0 && static_cast<size_t>(idx) < record->baseFieldCount) {
            error(mi.loc, "base_member_init", {"člen předka " + q(mi.name) + " inicializuje konstruktor předka – napiš " + record->base->name + "(…)",
                                               "a base member " + q(mi.name) + " is initialized by the base constructor – write " + record->base->name + "(…)"});
            continue;
        }
        if (idx < 0) {
            error(mi.loc, "unknown_member", {q(record->name) + " nemá člen " + q(mi.name), q(record->name) + " has no member " + q(mi.name)});
            for (auto& a : mi.args) if (a->kind != ExprKind::InitList) check(*a);
            continue;
        }
        if (done[static_cast<size_t>(idx)]++) {
            error(mi.loc, "duplicate_init", {"člen " + q(mi.name) + " je v seznamu dvakrát", "member " + q(mi.name) + " is initialized twice"});
            continue;
        }
        mi.fieldIndex = idx;
        if (idx < lastIndex && !orderWarned) {
            orderWarned = true;
            warning(mi.loc, "init_order",
                    {"členy se inicializují v pořadí deklarace, ne v pořadí tohoto seznamu",
                     "members are initialized in declaration order, not in the order of this list"},
                    {"Seřaď seznam podle pořadí členů ve třídě, ať je jasné, co se děje dřív.",
                     "Order the list like the member declarations so it is clear what happens first."});
        }
        lastIndex = std::max(lastIndex, idx);
        const TypeRef& ft = record->fields[static_cast<size_t>(idx)].type;
        if (mi.brace && isSequence(ft)) {
            mi.listInit = makeInitList(mi.args, mi.loc);
            checkInitList(static_cast<InitListExpr&>(*mi.listInit), ft);
        } else {
            checkConstruct(ft, mi.args, mi.loc, mi.brace, &mi.ctorBinding);
        }
    }
    bool delegating = !fn.memberInits.empty() && fn.memberInits.front().isDelegate;
    if (delegating) return;
    if (record->base) {
        bool baseListed = std::any_of(fn.memberInits.begin(), fn.memberInits.end(), [](const FunctionDecl::MemberInit& m) { return m.isBase; });
        if (!baseListed) requireDefault(t_.findNamed(record->base->name), fn.loc);
    }
    for (size_t i = record->baseFieldCount; i < record->fields.size(); ++i) {
        const FieldInfo& f = record->fields[i];
        if (done[i] || f.initExpr || !f.initialValue.isVoid()) continue;
        if (f.isConst && f.type->isScalar())
            error(fn.loc, "const_member_uninit", {"const člen " + q(f.name) + " musí dostat hodnotu v inicializačním seznamu konstruktoru",
                                                  "const member " + q(f.name) + " must be initialized in the constructor's initializer list"});
        else
            requireDefault(f.type, fn.loc);
    }
}

// Po registraci metod: výchozí konstruktor, agregát, konvertující konstruktory.
void Analyzer::finishRecordCtors(StructDecl& decl) {
    StructInfo* info = decl.info;
    if (!info) return;
    for (FunctionDecl* c : info->constructors) {
        if (!c->isDefaulted) info->hasUserCtor = true;   // C++17: = default na místě deklarace není „user-provided“
        if (c->isExplicit) info->hasUserCtor = true;
        size_t required = 0;
        for (const auto& p : c->params) required += p.defaultValue ? 0 : 1;
        if (required == 0) info->defaultCtor = c;
        if (!c->isExplicit && !c->isDeleted && required <= 1 && !c->params.empty() && c->params[0].type)
            info->convertingFrom.push_back(c->params[0].type);
    }
    bool implicitDefaultOk = !info->constNeedsInit;
    if (info->base) {
        if (info->base->noDefault) implicitDefaultOk = false;
        info->hasUserCtor = true;   // třída s předkem se ve hře inicializuje konstruktorem (ne agregátně)
        if (info->base->virtualDtor) info->virtualDtor = true;
        if (info->base->runtimeInit || (info->base->defaultCtor && !info->base->defaultCtor->isDefaulted)) info->runtimeInit = true;
    }
    // abstraktní třída: některá čistě virtuální metoda nemá v této třídě (ani předcích) implementaci
    {
        std::vector<FunctionDecl*> chainMethods;
        std::vector<const StructInfo*> chain;
        for (const StructInfo* c = info; c; c = c->base) chain.insert(chain.begin(), c);
        std::vector<FunctionDecl*> finalOverriders;
        for (const StructInfo* c : chain)
            for (FunctionDecl* m : c->methods) {
                if (!m->isVirtual) continue;
                bool replaced = false;
                for (auto& fo : finalOverriders)
                    if (m->overrides && (fo == m->overrides || fo->overrides == m->overrides || m->overrides == fo->overrides)) {
                        fo = m;
                        replaced = true;
                    }
                if (!replaced) finalOverriders.push_back(m);
            }
        for (FunctionDecl* fo : finalOverriders)
            if (fo->isPure) info->isAbstract = true;
    }
    for (const FieldInfo& f : info->fields) {
        TypeRef t = f.type;
        while (t && t->kind == Type::Kind::Array) t = t->elem;
        bool hasInit = !f.initialValue.isVoid() || f.initExpr ||
                       [&] { for (auto& fd : decl.fields) if (fd.decl.name == f.name) return fd.decl.init || fd.decl.hasCtorArgs; return false; }();
        if (!hasInit && t && t->kind == Type::Kind::Struct && !t->structInfo->builtin && t->structInfo->noDefault) implicitDefaultOk = false;
    }
    if (info->defaultCtor && !info->defaultCtor->isDefaulted) info->runtimeInit = true;
    // pravidlo 0/3/5: uživatelský přesun potlačí implicitní kopírování
    bool declMoveCtor = false, declMoveAssign = false, declCopyCtor = false, declCopyAssign = false;
    for (auto& m : decl.methods) {
        const FunctionDecl& f = *m;
        bool selfParam = f.params.size() >= 1 && f.params[0].type && f.params[0].type->structInfo == info && f.params[0].isRef;
        if (!selfParam) continue;
        if (f.isConstructor) (f.params[0].isRvalueRef ? declMoveCtor : declCopyCtor) = true;
        else if (f.name == "operator=") (f.params[0].isRvalueRef ? declMoveAssign : declCopyAssign) = true;
    }
    if ((declMoveCtor || declMoveAssign) && !declCopyCtor) info->copyDeleted = true;
    if ((declMoveCtor || declMoveAssign) && !declCopyAssign) info->copyAssignDeleted = true;
    if (info->destructor) info->needsDtor = true;
    if (info->base) {
        if (info->base->needsDtor) info->needsDtor = true;
        if (info->base->needsCopyCall) info->needsCopyCall = true;
        if (info->base->copyDeleted) info->copyDeleted = true;
        if (info->base->copyAssignDeleted) info->copyAssignDeleted = true;
    }
    if (info->copyCtor || info->moveCtor || info->copyAssign || info->moveAssign) info->needsCopyCall = true;
    for (const FieldInfo& f : info->fields) {
        TypeRef t = f.type;
        while (t && (t->kind == Type::Kind::Array || t->kind == Type::Kind::Vector)) t = t->elem;
        if (!t || t->kind != Type::Kind::Struct || t->structInfo->builtin) continue;
        const StructInfo& in = *t->structInfo;
        if (in.needsDtor) info->needsDtor = true;
        if (in.needsCopyCall) info->needsCopyCall = true;
        if (in.copyDeleted) info->copyDeleted = true;
        if (in.copyAssignDeleted) info->copyAssignDeleted = true;
    }
    if (info->constructors.empty()) info->noDefault = !implicitDefaultOk;
    else info->noDefault = !info->defaultCtor || info->defaultCtor->isDeleted;
    if (info->defaultCtor && info->defaultCtor->isDefaulted) info->noDefault = !implicitDefaultOk;
    if ((declCopyCtor || declMoveCtor) && info->constructors.empty()) {
        info->noDefault = true;   // uživatelský kopírovací/přesouvací konstruktor potlačí implicitní výchozí
        info->hasUserCtor = true;
    }
    if (info->copyCtor || info->moveCtor) info->hasUserCtor = true;
}



TypeRef Analyzer::checkConstruct(const TypeRef& type, std::vector<ExprPtr>& args, SourceLoc loc, bool braces,
                                 CtorBinding* out) {
    if (type->isError()) {
        for (auto& a : args)
            if (a->kind != ExprKind::InitList) check(*a);
        return type;
    }
    if (type->kind == Type::Kind::Struct) {
        const StructInfo& s = *type->structInfo;
        if (!s.builtin) {
            if (!requireConcrete(type, loc)) return type;
            checkRecordInit(type, args, loc, braces, out);
            return type;
        }
        if (args.size() > s.fields.size()) {
            error(loc, "arg_count", {q(s.name) + " má jen " + std::to_string(s.fields.size()) + " složky",
                                     q(s.name) + " has only " + std::to_string(s.fields.size()) + " fields"});
            return type;
        }
        for (size_t i = 0; i < args.size(); ++i) {
            if (braces) checkListElement(args[i], s.fields[i].type);
            else checkInit(args[i], s.fields[i].type, args[i]->loc);
        }
        return type;
    }
    if (type->isScalar() || type->kind == Type::Kind::String) {
        if (args.size() > 1) {
            error(loc, "arg_count", {"příliš mnoho hodnot pro " + q(type->name), "too many values for " + q(type->name)});
            return type;
        }
        if (!args.empty()) {
            if (braces) checkListElement(args[0], type);
            else checkInit(args[0], type, args[0]->loc);
        }
        return type;
    }
    if (type->kind == Type::Kind::Vector) {
        // std::vector<T> v(n) / v(n, hodnota)
        if (args.size() > 2) {
            error(loc, "arg_count", {"std::vector(počet, hodnota) má nejvýš 2 argumenty", "std::vector(count, value) takes at most 2 arguments"});
            return type;
        }
        if (!args.empty()) checkInit(args[0], t_.intType(), args[0]->loc);
        if (args.size() == 2) checkInit(args[1], type->elem, args[1]->loc);
        else if (args.size() == 1) requireDefault(type->elem, loc);
        return type;
    }
    if (type->kind == Type::Kind::HostClass) {
        error(loc, "construct_host", {"herní objekt " + q(type->name) + " nejde vytvořit – dostaneš ho od hry",
                                      "game object " + q(type->name) + " cannot be created – the game gives it to you"});
        return t_.error();
    }
    error(loc, "bad_construct", {"typ " + q(type->name) + " takto nejde vytvořit", "type " + q(type->name) + " cannot be created this way"});
    return t_.error();
}

void Analyzer::checkArgsAgainst(std::vector<ExprPtr>& args, const std::vector<TypeRef>& params,
                                const std::string& fnName, SourceLoc loc) {
    if (args.size() != params.size()) {
        auto plural = [](size_t n) { return n == 1 ? "argument" : (n >= 2 && n <= 4 ? "argumenty" : "argumentů"); };
        error(loc, "arg_count",
              {q(fnName) + " čeká " + std::to_string(params.size()) + " " + plural(params.size()) + ", dostala " +
                   std::to_string(args.size()),
               q(fnName) + " expects " + std::to_string(params.size()) + " argument(s), got " + std::to_string(args.size())});
        return;
    }
    for (size_t i = 0; i < args.size(); ++i) {
        if (args[i]->kind == ExprKind::InitList) {
            checkInitList(static_cast<InitListExpr&>(*args[i]), params[i]);
            continue;
        }
        const TypeRef& at = args[i]->type;
        if (!at || at->isError() || params[i]->isError()) continue;
        if (conversionCost(at, params[i]) < 0) {
            Text hint;
            if (params[i]->kind == Type::Kind::Enum)
                hint = {"Čeká se hodnota výčtu, např. " + params[i]->name + "::" + enumExample(params[i]),
                        "An enum value is expected, e.g. " + params[i]->name + "::" + enumExample(params[i])};
            error(args[i]->loc, "arg_type",
                  {"argument " + std::to_string(i + 1) + " funkce " + q(fnName) + ": nelze převést " + q(at->name) +
                       " na " + q(params[i]->name),
                   "argument " + std::to_string(i + 1) + " of " + q(fnName) + ": cannot convert " + q(at->name) +
                       " to " + q(params[i]->name)},
                  hint);
        } else {
            checkConversion(*args[i], params[i], args[i]->loc);
        }
    }
}

TypeRef Analyzer::checkUserCall(CallExpr& c, const std::string& name, const std::vector<FunctionDecl*>& overloads,
                                CallTarget target, bool constReceiver) {
    FunctionDecl* best = nullptr;
    int bestCost = 1 << 30;
    bool ambiguous = false;
    struct Candidate {
        FunctionDecl* fn;
        std::vector<int> ranks;   // implicitní objekt následovaný výslovnými argumenty
    };
    std::vector<Candidate> methods;
    std::vector<FunctionDecl*> tied;
    for (FunctionDecl* f : overloads) {
        size_t required = 0;
        for (const auto& p : f->params)
            if (!p.defaultValue) ++required;
        if (c.args.size() < required || c.args.size() > f->params.size()) continue;
        int cost = 0;
        bool viable = true;
        std::vector<int> ranks;
        if (target == CallTarget::UserMethod) ranks.push_back(!constReceiver && f->isConstMethod ? 1 : 0);
        for (size_t i = 0; i < c.args.size() && viable; ++i) {
            const Expr& arg = *c.args[i];
            const Param& param = f->params[i];
            int k = arg.kind == ExprKind::InitList ? 0 : conversionCost(arg.type, param.type);
            if (k < 0) viable = false;
            if (param.isRvalueRef && arg.lvalue) viable = false;   // && se neváže na proměnnou
            if (!ranks.empty()) {
                if (overloads.size() > 1 && param.isRef && !param.isConst && !param.isRvalueRef && param.type->kind != Type::Kind::HostClass &&
                    (!arg.lvalue || arg.isConst || arg.type != param.type))
                    viable = false;
                ranks.push_back(k);
            }
            cost += k;
        }
        if (!viable) continue;
        if (!ranks.empty()) {
            methods.push_back({f, std::move(ranks)});
        } else if (cost < bestCost) {
            best = f;
            bestCost = cost;
            ambiguous = false;
            tied = {f};
        } else if (cost == bestCost) {
            ambiguous = true;
            tied.push_back(f);
        }
    }
    if (ambiguous) {   // při shodě vyhrává obyčejná funkce nad instancí šablony
        std::vector<FunctionDecl*> plain;
        for (FunctionDecl* f : tied)
            if (!f->isTemplateInstance) plain.push_back(f);
        if (plain.size() == 1) {
            best = plain[0];
            ambiguous = false;
        }
    }
    for (const Candidate& candidate : methods) {
        bool dominated = std::any_of(methods.begin(), methods.end(), [&](const Candidate& other) {
            bool better = false;
            for (size_t i = 0; i < candidate.ranks.size(); ++i) {
                int lhs = other.ranks[i];
                int rhs = candidate.ranks[i];
                if (i > 0 && lhs == rhs) {
                    const Param& left = other.fn->params[i - 1];
                    const Param& right = candidate.fn->params[i - 1];
                    if (left.isRef && right.isRef && left.type == right.type) {
                        lhs = left.isConst ? 1 : 0;
                        rhs = right.isConst ? 1 : 0;
                    }
                }
                if (lhs > rhs) return false;
                if (lhs < rhs) better = true;
            }
            return better;
        });
        if (dominated) continue;
        if (best) ambiguous = true;
        else best = candidate.fn;
    }
    if (!best) {
        if (overloads.size() == 1) {
            FunctionDecl* f = overloads[0];
            std::vector<TypeRef> ps;
            for (const auto& p : f->params) ps.push_back(p.type);
            if (c.args.size() < ps.size() && c.args.size() >= [&] {
                    size_t r = 0;
                    for (const auto& p : f->params) r += p.defaultValue ? 0 : 1;
                    return r;
                }())
                ps.resize(c.args.size());
            int before = errors_;
            checkArgsAgainst(c.args, ps, name, c.loc);
            if (errors_ == before)
                for (size_t i = 0; i < c.args.size() && i < f->params.size(); ++i)
                    if (f->params[i].isRvalueRef && c.args[i]->lvalue) {
                        error(c.args[i]->loc, "rvalue_ref_needs_rvalue",
                              {"parametr " + q(f->params[i].name) + " je && – přijme jen dočasnou hodnotu nebo std::move(proměnná)",
                               "parameter " + q(f->params[i].name) + " is && – it only takes a temporary or std::move(variable)"},
                              {"Napiš std::move(" + exprText(*c.args[i]) + "), pokud už hodnotu nepotřebuješ.",
                               "Write std::move(" + exprText(*c.args[i]) + ") if you no longer need the value."});
                        break;
                    }
        } else {
            error(c.loc, "no_matching_overload", {"žádná verze funkce " + q(name) + " nesedí na tyto argumenty",
                                                  "no overload of " + q(name) + " matches these arguments"});
        }
        return t_.error();
    }
    if (ambiguous) {
        error(c.loc, "ambiguous_call", {"volání " + q(name) + " je nejednoznačné – sedí víc verzí funkce",
                                        "call to " + q(name) + " is ambiguous – several overloads match"},
              {"Přetypuj argumenty, aby byla jasná jediná verze.", "Cast the arguments so only one overload matches."});
        return t_.error();
    }
    if (target == CallTarget::UserMethod && !canAccess(best->isPublic, best->isProtected, best->owner)) {
        error(c.loc, "private_member", {q(name) + " je neveřejná metoda", q(name) + " is a non-public method"});
        return t_.error();
    }
    c.target = target;
    c.function = best;
    c.argByRef.assign(c.args.size(), false);
    for (size_t i = 0; i < c.args.size(); ++i) {
        const Param& p = best->params[i];
        if (c.args[i]->kind == ExprKind::InitList)
            checkInitList(static_cast<InitListExpr&>(*c.args[i]), p.type);
        bool byRef = p.isRef && p.type->kind != Type::Kind::HostClass && p.type->kind != Type::Kind::Stream;
        if (p.isRvalueRef) {
            // T&&: jen dočasná hodnota nebo std::move(x); std::move předá adresu původního objektu
            if (c.args[i]->lvalue) {
                error(c.args[i]->loc, "rvalue_ref_needs_rvalue",
                      {"parametr " + q(p.name) + " je && – přijme jen dočasnou hodnotu nebo std::move(proměnná)",
                       "parameter " + q(p.name) + " is && – it only takes a temporary or std::move(variable)"},
                      {"Napiš std::move(" + exprText(*c.args[i]) + "), pokud už hodnotu nepotřebuješ.",
                       "Write std::move(" + exprText(*c.args[i]) + ") if you no longer need the value."});
                continue;
            }
            const Expr& a = *c.args[i];
            c.argByRef[i] = a.kind == ExprKind::Call && static_cast<const CallExpr&>(a).target == CallTarget::Move &&
                            a.type == p.type;
            if (!c.argByRef[i] && a.kind != ExprKind::InitList) checkConversion(*c.args[i], p.type, c.args[i]->loc);
            continue;
        }
        if (byRef && !p.isConst) {
            if (!c.args[i]->lvalue) {
                error(c.args[i]->loc, "ref_needs_lvalue",
                      {"parametr " + q(p.name) + " je reference – musíš předat proměnnou, ne hodnotu",
                       "parameter " + q(p.name) + " is a reference – pass a variable, not a value"});
                continue;
            }
            if (c.args[i]->isConst) {
                error(c.args[i]->loc, "ref_to_const", {"konstantu nejde předat jako nekonstantní referenci",
                                                       "a constant cannot be passed as a non-const reference"});
                continue;
            }
            bool derivedToBase = p.type->kind == Type::Kind::Struct && c.args[i]->type->kind == Type::Kind::Struct &&
                                 c.args[i]->type->structInfo->derivesFrom(p.type->structInfo);
            if (c.args[i]->type != p.type && !c.args[i]->type->isError() && !derivedToBase) {
                error(c.args[i]->loc, "arg_type", {"reference typu " + q(p.type->name) + " nemůže odkazovat na " +
                                                       q(c.args[i]->type->name),
                                                   "a reference of type " + q(p.type->name) + " cannot bind to " +
                                                       q(c.args[i]->type->name)});
                continue;
            }
        }
        bool sameOrDerived = c.args[i]->type == p.type ||
                             (p.type->kind == Type::Kind::Struct && c.args[i]->type && c.args[i]->type->kind == Type::Kind::Struct &&
                              c.args[i]->type->structInfo->derivesFrom(p.type->structInfo));
        c.argByRef[i] = byRef && (!p.isConst || (c.args[i]->lvalue && sameOrDerived));
        refBinding_ = byRef;
        if (!c.argByRef[i] && c.args[i]->kind != ExprKind::InitList) checkConversion(*c.args[i], p.type, c.args[i]->loc);
        refBinding_ = false;
    }
    if (!best->returnType) {
        if (best->analyzed) {
            error(c.loc, "auto_recursion", {"návratový typ auto funkce zatím není známý", "the auto return type is not known yet"});
            return t_.error();
        }
        checkFunctionBody(*best);
    }
    if (best->isDeleted) {
        error(c.loc, "deleted_function", {q(name) + " je smazaná funkce (= delete)", q(name) + " is a deleted function (= delete)"});
        return t_.error();
    }
    if (best->owner && !best->body && !best->lambda && !best->isDefaulted && !best->isPure) {
        error(c.loc, "undefined_function",
              {"metoda " + q(name) + " je deklarovaná, ale nemá tělo (definici)", "method " + q(name) + " is declared but has no body (definition)"},
              {"Doplň tělo { … } ve třídě nebo definici " + best->owner->name + "::" + name + "(…) { … } mimo třídu.",
               "Add a body { … } in the class or a definition " + best->owner->name + "::" + name + "(…) { … } outside it."});
        return t_.error();
    }
    // volání funkce vracející referenci je lvalue (f() = 5; f().metoda())
    c.lvalue = best->returnsRef;
    c.isConst = best->returnsConstRef;
    return best->returnType ? best->returnType : t_.error();
}

TypeRef Analyzer::checkRecordCall(CallExpr& c, const StructInfo& record, const std::string& name, bool constReceiver) {
    std::vector<FunctionDecl*> candidates;
    bool exists = false;
    // metody se hledají od třídy objektu k předkům; jméno v potomkovi zakryje všechny stejnojmenné v předkovi
    for (const StructInfo* level = &record; level && !exists; level = level->base)
        for (FunctionDecl* method : level->methods) {
            if (method->name != name) continue;
            exists = true;
            if (!constReceiver || method->isConstMethod) candidates.push_back(method);
        }
    if (!candidates.empty()) return checkUserCall(c, name, candidates, CallTarget::UserMethod, constReceiver);
    if (exists)
        error(c.loc, "const_method", {"na const objektu lze volat pouze const metody",
                                       "only const member functions can be called on a const object"});
    else
        error(c.loc, "unknown_member", {q(record.name) + " nemá metodu " + q(name),
                                          q(record.name) + " has no method " + q(name)});
    return t_.error();
}

TypeRef Analyzer::checkCall(CallExpr& c) {
    if (c.callee->kind == ExprKind::Member) return checkMemberCall(c, static_cast<MemberExpr&>(*c.callee));

    for (auto& a : c.args)
        if (a->kind != ExprKind::InitList) check(*a);

    if (c.callee->kind == ExprKind::Name) {
        auto& n = static_cast<NameExpr&>(*c.callee);
        const std::string name = n.full();
        // lokální proměnná typu funkce (lambda)
        const Symbol* symbol = n.parts.size() == 1 ? lookup(name) : nullptr;
        const StructInfo* record = n.parts.size() == 1 ? currentRecord() : nullptr;
        auto hasMethod = [](const StructInfo* r, const std::string& mname) {
            for (; r; r = r->base)
                for (const FunctionDecl* f : r->methods)
                    if (f->name == mname) return true;
            return false;
        };
        if (record && (!symbol || symbol->global) && record->findField(name) < 0 && hasMethod(record, name)) {
            c.implicitObject = true;
            TypeRef r = checkRecordCall(c, *record, name, ctx_->fn->isConstMethod);
            c.virtualDispatch = c.function && c.function->isVirtual;
            return r;
        }
        // Predek::metoda() uvnitř metody potomka – konkrétní verze předka nad tímto objektem
        if (n.parts.size() == 2 && currentRecord()) {
            TypeRef qt = t_.findNamed(n.parts[0]);
            if (qt && qt->kind == Type::Kind::Struct && !qt->structInfo->builtin && currentRecord()->derivesFrom(qt->structInfo) &&
                hasMethod(qt->structInfo, n.parts[1])) {
                c.implicitObject = true;
                return checkRecordCall(c, *qt->structInfo, n.parts[1], ctx_->fn->isConstMethod);
            }
        }
        if (symbol || (record && record->findField(name) >= 0)) {
            TypeRef t = check(n);
            if (t->kind == Type::Kind::Function) {
                c.target = CallTarget::FunctionValue;
                checkArgsAgainst(c.args, t->params, name, c.loc);
                bindFunctionArgs(c, t);
                return t->ret;
            }
            if (!t->isError())
                error(n.loc, "not_callable", {q(name) + " není funkce", q(name) + " is not a function"});
            return t_.error();
        }
        // std::make_unique<T>(…) / std::make_shared<T>(…)
        if ((name == "std::make_unique" || name == "std::make_shared") && n.hasTemplateArg) {
            if (!require(Feature::Pointers, n.loc)) return t_.error();
            TypeRef et = resolveType(n.templateArg);
            if (!et || et->isError()) return t_.error();
            checkConstruct(et, c.args, c.loc, false, &c.ctorBinding);
            c.target = CallTarget::MakeSmart;
            c.constructType = et;
            return t_.smartOf(et, name == "std::make_shared");
        }
        // std::move(x) – přesun vlastnictví
        if (name == "std::move" || (prog_.unit->usingNamespaceStd && name == "move")) {
            if (!require(Feature::Pointers, n.loc)) return t_.error();
            if (c.args.size() != 1) {
                error(c.loc, "arg_count", {"std::move má jeden argument", "std::move takes one argument"});
                return t_.error();
            }
            if (!c.args[0]->type || c.args[0]->type->isError()) return t_.error();
            if (!requireLValue(*c.args[0], c.args[0]->loc)) return t_.error();
            c.target = CallTarget::Move;
            return c.args[0]->type;
        }
        if (n.parts.size() <= 2)
            if (TypeRef r = checkAlgorithm(c, name)) return r;
        // uživatelské funkce
        auto uf = prog_.functionsByName.end();
        for (const std::string& cand : namespaceCandidates(name)) {
            uf = prog_.functionsByName.find(cand);
            if (uf != prog_.functionsByName.end()) break;
        }
        // šablony funkcí: dedukce typových parametrů z argumentů (nebo vetsi<int>(…))
        if (auto ft = funcTemplates_.find(name); ft != funcTemplates_.end()) {
            for (auto& a : c.args)
                if (a->kind != ExprKind::InitList && a->type && a->type->isError()) return t_.error();
            std::vector<FunctionDecl*> cands;
            if (uf != prog_.functionsByName.end() && n.templateArgs.empty()) cands = uf->second;
            for (FunctionDecl* tmpl : ft->second)
                if (FunctionDecl* inst = deduceTemplate(*tmpl, n.templateArgs, c.args, c.loc)) cands.push_back(inst);
            if (cands.empty()) {
                error(c.loc, "template_deduction",
                      {"z argumentů nejde odvodit typ šablony " + q(name), "cannot deduce the template type of " + q(name) + " from the arguments"},
                      {"Každý parametr typu T musí dostat stejný typ (vetsi(1, 2.5) dává T = int i double). Napiš typ výslovně: " + name +
                           "<double>(…), nebo převeď argument.",
                       "Every parameter of type T must get the same type. Spell the type explicitly: " + name + "<double>(…)."});
                return t_.error();
            }
            return checkUserCall(c, name, cands);
        }
        if (uf != prog_.functionsByName.end()) {
            require(Feature::Functions, n.loc);
            return checkUserCall(c, name, uf->second);
        }
        // vestavěné funkce
        std::vector<const BuiltinFunction*> builtins;
        for (const auto& f : api_.functions) {
            if (f.name == name || (prog_.unit->usingNamespaceStd && n.parts.size() == 1 && f.name == "std::" + name))
                builtins.push_back(&f);
        }
        if (!builtins.empty()) {
            const BuiltinFunction* best = nullptr;
            int bestCost = 1 << 30;
            for (const BuiltinFunction* f : builtins) {
                if (f->variadic) {
                    best = f;
                    break;
                }
                if (f->params.size() != c.args.size()) continue;
                int cost = 0;
                bool viable = true;
                for (size_t i = 0; i < c.args.size() && viable; ++i) {
                    int k = conversionCost(c.args[i]->type, f->params[i]);
                    if (k < 0) viable = false;
                    cost += k;
                }
                if (viable && cost < bestCost) {
                    best = f;
                    bestCost = cost;
                }
            }
            if (!best) {
                checkArgsAgainst(c.args, builtins[0]->params, name, c.loc);
                return t_.error();
            }
            if (best->needsStrings) require(Feature::Strings, c.loc);
            if (best->libraryOnly) {
                if (!ctx_ || !ctx_->fn || !ctx_->fn->isLibrary) {
                    error(c.loc, "unknown_function", {"Neznámá funkce " + name, "Unknown function " + name});
                    return t_.error();
                }
            } else if (best->name.rfind("std::", 0) != 0) requireScroll(best->name, c.loc);
            if (best->variadic) {
                for (auto& a : c.args)
                    if (a->type && a->type->kind == Type::Kind::Void)
                        error(a->loc, "void_arg", {"tato hodnota nic nevrací – nejde vypsat", "this returns nothing – cannot print it"});
            } else {
                for (size_t i = 0; i < c.args.size(); ++i) checkConversion(*c.args[i], best->params[i], c.args[i]->loc);
            }
            c.target = best->id == BuiltinId::Host ? CallTarget::HostFunction : CallTarget::Builtin;
            c.builtinId = static_cast<int>(best - api_.functions.data());
            return best->ret;
        }
        // konstrukce typu: Vec2(1, 2), Spell()
        if (name == "std::string" || (name == "string" && prog_.unit->usingNamespaceStd && !lookup(name))) {   // std::string("…")
            if (!require(Feature::Strings, n.loc)) return t_.error();
            c.target = CallTarget::Construct;
            c.constructType = t_.stringType();
            return checkConstruct(c.constructType, c.args, c.loc, false, &c.ctorBinding);
        }
        TypeRef stdRecord = n.parts.size() == 2 && n.parts[0] == "std" ? t_.findNamed(name) : nullptr;   // std::runtime_error("…")
        if (!stdRecord && n.parts.size() == 1 && prog_.unit->usingNamespaceStd && !t_.findNamed(name)) stdRecord = t_.findNamed("std::" + name);
        if (n.parts.size() == 1 || stdRecord) {
            TypeRef templ = structTemplates_.count(name) ? templateInstance(name, n.templateArgs, n.loc) : nullptr;
            if (templ && templ->isError()) return t_.error();
            if (TypeRef t = templ ? templ : (stdRecord ? stdRecord : t_.findNamed(name))) {
                c.target = CallTarget::Construct;
                c.constructType = t;
                if (t->kind == Type::Kind::Struct && !t->structInfo->builtin)
                    return checkConstruct(t, c.args, c.loc, false, &c.ctorBinding);
                // argumenty už jsou zkontrolované – checkConstruct je zkontroluje proti polím
                for (size_t i = 0; i < c.args.size() && t->kind == Type::Kind::Struct; ++i) {
                    const auto& fields = t->structInfo->fields;
                    if (i < fields.size()) {
                        if (c.args[i]->kind == ExprKind::InitList)
                            checkInitList(static_cast<InitListExpr&>(*c.args[i]), fields[i].type);
                        else
                            checkConversion(*c.args[i], fields[i].type, c.args[i]->loc);
                    }
                }
                if (t->kind == Type::Kind::Struct && c.args.size() > t->structInfo->fields.size())
                    error(c.loc, "arg_count", {q(name) + " má jen " + std::to_string(t->structInfo->fields.size()) + " složky",
                                               q(name) + " has only " + std::to_string(t->structInfo->fields.size()) + " fields"});
                if (t->kind == Type::Kind::HostClass) return checkConstruct(t, c.args, c.loc);
                return t;
            }
        }
        reportUndeclared(n, true);
        return t_.error();
    }

    TypeRef t = check(*c.callee);
    if (t->kind == Type::Kind::Function) {
        c.target = CallTarget::FunctionValue;
        checkArgsAgainst(c.args, t->params, "lambda", c.loc);
        bindFunctionArgs(c, t);
        return t->ret;
    }
    if (!t->isError()) error(c.loc, "not_callable", {"tohle se nedá zavolat", "this is not callable"});
    return t_.error();
}

// Velikosti odpovídají typické 64bitové platformě (Linux x86-64 / Windows x64, libstdc++):
// int 4, long long 8, double 8, ukazatel 8, std::string 32, std::vector 24, zarovnání členů struktur.
int Analyzer::sizeOf(const TypeRef& t, int* align) const {
    int a = 1, size = -1;
    using K = Type::Kind;
    switch (t->kind) {
    case K::Bool: case K::Char: size = a = 1; break;
    case K::Int: case K::UInt: case K::Enum: size = a = 4; break;
    case K::LongLong: case K::Double: case K::Pointer: case K::Iterator: size = a = 8; break;
    case K::String: size = 32; a = 8; break;
    case K::Vector: size = 24; a = 8; break;
    case K::SmartPtr: size = t->sharedPtr ? 16 : 8; a = 8; break;
    case K::Function: size = 32; a = 8; break;
    case K::Array: {
        int ea = 1;
        int es = sizeOf(t->elem, &ea);
        if (es >= 0) { size = es * t->arraySize; a = ea; }
        break;
    }
    case K::Struct: {
        int offset = 0;
        a = 1;
        size = 0;
        for (const FieldInfo& f : t->structInfo->fields) {
            int fa = 1;
            int fs = sizeOf(f.type, &fa);
            if (fs < 0) { size = -1; break; }
            offset = (offset + fa - 1) / fa * fa;
            offset += fs;
            a = std::max(a, fa);
        }
        if (size == 0) size = std::max(1, (offset + a - 1) / a * a);   // prázdná struktura má 1 bajt
        break;
    }
    default: break;
    }
    if (align) *align = a;
    return size;
}

TypeRef Analyzer::checkSizeof(SizeofExpr& e) {
    TypeRef target;
    if (e.isType) {
        target = resolveType(e.typeSpec);
    } else if (e.operand->kind == ExprKind::Name && !lookup(static_cast<NameExpr&>(*e.operand).full())) {
        auto& n = static_cast<NameExpr&>(*e.operand);
        target = t_.findNamed(n.full());
        if (target) n.namesType = true;
        else target = check(n);
    } else {
        target = check(*e.operand);   // výraz se nevyhodnotí – sizeof potřebuje jen jeho typ
    }
    if (!target || target->isError()) return t_.error();
    e.bytes = sizeOf(target);
    if (e.bytes < 0) {
        error(e.loc, "bad_sizeof", {"velikost typu " + q(target->name) + " hra nezná", "the size of " + q(target->name) + " is unknown"});
        return t_.error();
    }
    return t_.intType();
}

TypeRef Analyzer::checkThis(Expr& expr, bool receiver) {
    if (!require(Feature::Classes, expr.loc)) return t_.error();
    const StructInfo* record = currentRecord();
    if (!record) {
        error(expr.loc, "this_outside_member", {"this je dostupný jen v metodě", "this is only available in a member function"});
        return t_.error();
    }
    (void)receiver;
    // v const metodě je this typu const T* – přes něj nejde objekt měnit
    return t_.pointerTo(t_.findNamed(record->name), ctx_->fn->isConstMethod);
}

TypeRef Analyzer::checkMemberObject(MemberExpr& m) {
    if (m.arrow && m.object->kind == ExprKind::This) {
        m.object->type = checkThis(*m.object, true);
        return m.object->type;
    }
    return check(*m.object);
}

TypeRef Analyzer::checkMemberCall(CallExpr& c, MemberExpr& m) {
    TypeRef objType = checkMemberObject(m);
    for (auto& a : c.args)
        if (a->kind != ExprKind::InitList) check(*a);
    if (objType->isError()) return t_.error();
    TypeRef base = objType;
    if (m.arrow) {
        if (objType->kind != Type::Kind::Pointer && objType->kind != Type::Kind::SmartPtr && objType->kind != Type::Kind::Iterator) {
            error(m.loc, "arrow_on_value", {q(exprText(*m.object)) + " není ukazatel – místo '->' použij '.'",
                                            q(exprText(*m.object)) + " is not a pointer – use '.' instead of '->'"},
                  {"Napiš " + exprText(*m.object) + "." + m.name + "(…)", "Write " + exprText(*m.object) + "." + m.name + "(…)"});
            return t_.error();
        }
        base = objType->elem;
    } else if (objType->kind == Type::Kind::Pointer) {
        error(m.loc, "dot_on_pointer", {q(exprText(*m.object)) + " je ukazatel – na jeho členy se sahá přes '->'",
                                        q(exprText(*m.object)) + " is a pointer – access members with '->'"},
              {"Napiš " + exprText(*m.object) + "->" + m.name + "(…)", "Write " + exprText(*m.object) + "->" + m.name + "(…)"});
        return t_.error();
    }
    if (base->kind == Type::Kind::Struct && !base->structInfo->builtin)
    {
        const StructInfo* recv = base->structInfo;
        if (!m.qualifier.empty()) {   // p->Zaklad::metoda(): konkrétní verze předka, bez virtuálního rozhodnutí
            TypeRef qt = t_.findNamed(m.qualifier);
            if (!qt || qt->kind != Type::Kind::Struct || !base->structInfo->derivesFrom(qt->structInfo)) {
                error(m.loc, "unknown_type", {q(m.qualifier) + " není předek typu " + q(base->name), q(m.qualifier) + " is not a base of " + q(base->name)});
                return t_.error();
            }
            recv = qt->structInfo;
        }
        TypeRef r = checkRecordCall(c, *recv, m.name, m.arrow ? objType->pointeeConst : m.object->isConst);
        c.virtualDispatch = c.function && c.function->isVirtual && m.qualifier.empty();
        return r;
    }
    const std::vector<NativeMethod>* methods = nullptr;
    if (base->kind == Type::Kind::HostClass) methods = &base->hostInfo->methods;
    else if (base->kind == Type::Kind::Struct) methods = &base->structInfo->nativeMethods;
    if (!methods) {
        if (base->kind == Type::Kind::Vector || base->kind == Type::Kind::String || (base->kind == Type::Kind::Array && base->stdArray))
            return checkContainerCall(c, m, base);
        if (base->kind == Type::Kind::SmartPtr) return checkSmartCall(c, m, base);
        error(m.loc, "no_methods", {"typ " + q(base->name) + " nemá metody", "type " + q(base->name) + " has no methods"});
        return t_.error();
    }
    const NativeMethod* candidate = nullptr;
    for (const NativeMethod& nm : *methods) {
        if (nm.name != m.name) continue;
        if (!candidate) candidate = &nm;
        if (nm.params.size() == c.args.size()) {
            candidate = &nm;
            break;
        }
    }
    if (candidate) {
        checkArgsAgainst(c.args, candidate->params, exprText(*m.object) + "." + m.name, c.loc);
        if (base->kind == Type::Kind::HostClass) requireScroll(base->name + "." + m.name, m.loc);
        c.target = CallTarget::Method;
        c.method = candidate;
        m.type = candidate->ret;
        return candidate->ret;
    }
    std::string all;
    for (const auto& nm : *methods) all += (all.empty() ? "" : ", ") + nm.name + "()";
    Text hint{"Dostupné metody: " + all, "Available methods: " + all};
    if (base->kind == Type::Kind::Struct && base->structInfo->findField(m.name) >= 0)
        hint = {q(m.name) + " je proměnná, ne metoda – napiš ji bez závorek", q(m.name) + " is a field, not a method – drop the parentheses"};
    error(m.loc, "unknown_member", {q(base->name) + " nemá metodu " + q(m.name), q(base->name) + " has no method " + q(m.name)},
          hint);
    return t_.error();
}

TypeRef Analyzer::checkMember(MemberExpr& m) {
    TypeRef objType = checkMemberObject(m);
    if (objType->isError()) return t_.error();
    if (!m.name.empty() && m.name[0] == '#') {   // structured binding: i-tý člen
        size_t idx = static_cast<size_t>(std::stoi(m.name.substr(1)));
        if (objType->kind != Type::Kind::Struct || !objType->structInfo || idx >= objType->structInfo->fields.size()) return t_.error();
        m.name = objType->structInfo->fields[idx].name;
    }
    TypeRef base = objType;
    if (m.arrow) {
        if (objType->kind != Type::Kind::Pointer && objType->kind != Type::Kind::SmartPtr && objType->kind != Type::Kind::Iterator) {
            error(m.loc, "arrow_on_value", {q(exprText(*m.object)) + " není ukazatel – místo '->' použij '.'",
                                            q(exprText(*m.object)) + " is not a pointer – use '.' instead of '->'"});
            return t_.error();
        }
        base = objType->elem;
    } else if (objType->kind == Type::Kind::Pointer) {
        error(m.loc, "dot_on_pointer", {q(exprText(*m.object)) + " je ukazatel – na jeho členy se sahá přes '->'",
                                        q(exprText(*m.object)) + " is a pointer – access members with '->'"});
        return t_.error();
    }
    if (base->kind == Type::Kind::Struct) {
        int idx = base->structInfo->findField(m.name);
        if (idx >= 0) {
            const FieldInfo& field = base->structInfo->fields[static_cast<size_t>(idx)];
            if (!canAccess(field.isPublic, field.isProtected, field.owner ? field.owner : base->structInfo)) {
                reportAccess(m.loc, m.name, base->name, field.isProtected);
                return t_.error();
            }
            m.fieldIndex = idx;
            m.lvalue = m.arrow || m.object->lvalue;
            m.isConst = (m.arrow ? objType->pointeeConst : m.object->isConst) || field.isConst;
            return field.type;
        }
        for (const auto& nm : base->structInfo->nativeMethods)
            if (nm.name == m.name) {
                error(m.loc, "method_as_field", {q(m.name) + " je metoda – chybí závorky", q(m.name) + " is a method – parentheses are missing"},
                      {"Napiš " + exprText(*m.object) + "." + m.name + "()", "Write " + exprText(*m.object) + "." + m.name + "()"});
                return t_.error();
            }
        std::vector<std::string> names;
        for (const auto& f : base->structInfo->fields) names.push_back(f.name);
        std::string best = closest(m.name, names);
        std::string all;
        for (const auto& n : names) all += (all.empty() ? "" : ", ") + n;
        error(m.loc, "unknown_member", {q(base->name) + " nemá člen " + q(m.name), q(base->name) + " has no member " + q(m.name)},
              best.empty() ? Text{"Členy: " + all, "Members: " + all}
                           : Text{"Nemyslel jsi " + q(best) + "?", "Did you mean " + q(best) + "?"});
        return t_.error();
    }
    if (base->kind == Type::Kind::HostClass) {
        std::string sep = m.arrow ? "->" : ".";
        for (const auto& nm : base->hostInfo->methods)
            if (nm.name == m.name) {
                error(m.loc, "method_as_field", {q(m.name) + " je metoda – chybí závorky", q(m.name) + " is a method – parentheses are missing"},
                      {"Napiš " + exprText(*m.object) + sep + m.name + "()", "Write " + exprText(*m.object) + sep + m.name + "()"});
                return t_.error();
            }
        std::string all;
        for (const auto& nm : base->hostInfo->methods) all += (all.empty() ? "" : ", ") + nm.name + "()";
        error(m.loc, "unknown_member", {q(base->name) + " nemá člen " + q(m.name), q(base->name) + " has no member " + q(m.name)},
              {"Dostupné metody: " + all, "Available methods: " + all});
        return t_.error();
    }
    error(m.loc, "no_members", {"typ " + q(base->name) + " nemá členy", "type " + q(base->name) + " has no members"});
    return t_.error();
}

} // namespace


// ================================================================ šablony (D-056)
// Instance vzniká dosazením typů do tokenů definice a novým rozparsováním – stejně jako v C++ je každá
// instance samostatná třída/funkce (Box<int> a Box<double> nemají nic společného).

std::set<std::string> Analyzer::knownTypeNames() const {
    std::set<std::string> names = standardTypeNames();
    for (const auto& s : prog_.unit->structs) names.insert(s->name);
    for (const auto& s : prog_.unit->instantiatedStructs) names.insert(s->name);
    for (const auto& e : prog_.unit->enums) names.insert(e->name);
    return names;
}

std::vector<Token> Analyzer::typeTokens(const TypeRef& t, const Token& at, std::vector<Diagnostic>& sink) const {
    Lexer lexer(t->name, lang_, sink);
    std::vector<Token> out = lexer.tokenize();
    if (!out.empty() && out.back().kind == TokenKind::End) out.pop_back();
    if (instanceArgs_.count(t->name)) {   // Box<int> jako argument: jedno jméno (je to už hotová třída)
        out.clear();
        Token id;
        id.kind = TokenKind::Identifier;
        id.text = t->name;
        out.push_back(id);
    }
    for (Token& tok : out) {
        tok.line = at.line;
        tok.col = at.col;
        tok.length = at.length;
    }
    return out;
}

std::vector<Token> Analyzer::substitute(const std::vector<Token>& src, const std::vector<std::string>& params,
                                        const std::vector<TypeRef>& args, const std::string& selfName, const std::string& mangled) {
    std::vector<Token> out;
    std::vector<Diagnostic> sink;
    for (size_t i = 0; i < src.size(); ++i) {
        const Token& tok = src[i];
        bool afterMember = i > 0 && (src[i - 1].kind == TokenKind::Dot || src[i - 1].kind == TokenKind::Arrow);
        if (tok.kind == TokenKind::Identifier && !afterMember) {
            auto p = std::find(params.begin(), params.end(), tok.text);
            if (p != params.end()) {
                auto tt = typeTokens(args[static_cast<size_t>(p - params.begin())], tok, sink);
                out.insert(out.end(), tt.begin(), tt.end());
                continue;
            }
            // jméno šablony třídy bez <…> uvnitř její definice znamená tuto instanci (injected-class-name)
            if (!selfName.empty() && tok.text == selfName && !(i + 1 < src.size() && src[i + 1].kind == TokenKind::Less)) {
                Token id = tok;
                id.text = mangled;
                out.push_back(id);
                continue;
            }
        }
        out.push_back(tok);
    }
    return out;
}

std::unique_ptr<TranslationUnit> Analyzer::parseInstance(std::vector<Token> tokens, SourceLoc loc) {
    std::vector<Diagnostic> parseDiags;
    std::set<std::string> known = knownTypeNames();
    for (const auto& [name, inst] : instanceArgs_) known.insert(name);
    auto unit = parseTokens(std::move(tokens), lang_, parseDiags, known, prog_.unit->usingNamespaceStd, structTemplateNames_,
                            funcTemplateNames_);
    const Diagnostic* failed = nullptr;
    for (auto& d : parseDiags)
        if (d.severity == Severity::Error && !failed) failed = &d;
    if (failed) {
        error(loc, "template_instance", {"šablonu pro tyto typy nejde vytvořit (" + failed->message + ")",
                                         "the template cannot be instantiated for these types (" + failed->message + ")"});
        return nullptr;
    }
    return unit;
}

TypeRef Analyzer::templateInstance(const std::string& name, const std::vector<TypeSpec>& args, SourceLoc loc) {
    StructDecl& tmpl = *structTemplates_.at(name);
    if (args.size() != tmpl.templateParams.size()) {
        std::string example = name + "<";
        for (size_t i = 0; i < tmpl.templateParams.size(); ++i) example += i ? ", int" : "int";
        example += ">";
        error(loc, "template_args",
              {"šablona " + q(name) + " potřebuje " + std::to_string(tmpl.templateParams.size()) + " typový argument(y), např. " + q(example),
               "template " + q(name) + " needs " + std::to_string(tmpl.templateParams.size()) + " type argument(s), e.g. " + q(example)},
              {"Šablona sama o sobě není typ – typ vznikne až dosazením: " + example + ".",
               "A template alone is not a type – the type appears once you fill in the arguments: " + example + "."});
        return t_.error();
    }
    std::vector<TypeRef> resolved;
    for (const auto& a : args) {
        TypeRef t = resolveType(a);
        if (!t || t->isError()) return t_.error();
        resolved.push_back(t);
    }
    return instantiateStruct(tmpl, resolved, loc);
}

TypeRef Analyzer::instantiateStruct(StructDecl& tmpl, const std::vector<TypeRef>& args, SourceLoc loc) {
    std::string mangled = tmpl.name + "<";
    for (size_t i = 0; i < args.size(); ++i) mangled += (i ? ", " : "") + args[i]->name;
    mangled += ">";
    if (TypeRef t = t_.findNamed(mangled)) return t;
    if (instantiationDepth_ > 32) {
        error(loc, "template_instance", {"příliš hluboké vnoření šablon", "templates nested too deeply"});
        return t_.error();
    }
    instanceArgs_[mangled] = {&tmpl, args};
    auto unit = parseInstance(substitute(tmpl.templateTokens, tmpl.templateParams, args, tmpl.name, mangled), loc);
    if (!unit || unit->structs.empty()) return t_.error();
    ++instantiationDepth_;
    StructDecl* decl = unit->structs.front().get();
    prog_.unit->instantiatedStructs.push_back(std::move(unit->structs.front()));
    if (tmpl.isLibrary)
        for (auto& m : decl->methods) m->isLibrary = true;
    int before = errors_;
    registerRecord(*decl);
    registerMethods(*decl);
    finishRecordCtors(*decl);
    if (memberInitsReady_) withGlobalScope([&] { checkMemberInits(*decl); });
    else pendingMemberInits_.push_back(decl);
    --instantiationDepth_;
    if (errors_ > before) instanceNote(loc, mangled);
    TypeRef t = t_.findNamed(mangled);
    return t ? t : t_.error();
}

FunctionDecl* Analyzer::instantiateFunction(FunctionDecl& tmpl, const std::vector<TypeRef>& args, SourceLoc loc) {
    std::string mangled = tmpl.name + "<";
    for (size_t i = 0; i < args.size(); ++i) mangled += (i ? ", " : "") + args[i]->name;
    mangled += ">";
    // přetížené šablony stejného jména se liší počtem parametrů
    std::string key = mangled + "#" + std::to_string(tmpl.params.size()) + "@" + std::to_string(tmpl.loc.line);
    if (auto f = funcInstances_.find(key); f != funcInstances_.end()) return f->second;
    if (instantiationDepth_ > 32) {
        error(loc, "template_instance", {"příliš hluboké vnoření šablon", "templates nested too deeply"});
        return nullptr;
    }
    auto unit = parseInstance(substitute(tmpl.templateTokens, tmpl.templateParams, args, "", ""), loc);
    if (!unit || unit->functions.empty()) return nullptr;
    ++instantiationDepth_;
    FunctionDecl* fn = unit->functions.front().get();
    prog_.unit->instantiatedFunctions.push_back(std::move(unit->functions.front()));
    fn->name = mangled;
    fn->templateParams.clear();
    fn->isTemplateInstance = true;
    funcInstances_[key] = fn;
    int before = errors_;
    registerSignature(*fn);
    fn->id = static_cast<int>(prog_.functionsById.size());
    prog_.functionsById.push_back(fn);
    checkFunctionBody(*fn);
    --instantiationDepth_;
    if (errors_ > before) instanceNote(loc, mangled);
    return fn;
}

bool Analyzer::unify(const TypeSpec& spec, TypeRef type, const std::vector<std::string>& params, std::map<std::string, TypeRef>& bound) {
    if (!type || type->isError()) return false;
    for (int d = 0; d < spec.pointerDepth; ++d) {
        if (type->kind != Type::Kind::Pointer) {
            bool dependent = std::find(params.begin(), params.end(), spec.name) != params.end();
            return !dependent;
        }
        type = type->elem;
    }
    if (std::find(params.begin(), params.end(), spec.name) != params.end() && spec.templateArgs.empty()) {
        auto b = bound.find(spec.name);
        if (b == bound.end()) {
            bound[spec.name] = type;
            return true;
        }
        return b->second == type;
    }
    if (spec.templateArgs.empty()) return true;   // nezávislý typ – kontrola převodu až při volání
    bool isVector = spec.name == "std::vector" || (spec.name == "vector" && prog_.unit->usingNamespaceStd);
    if (isVector && spec.templateArgs.size() == 1) {
        if (type->kind != Type::Kind::Vector) return true;
        return unify(spec.templateArgs[0], type->elem, params, bound);
    }
    if (structTemplates_.count(spec.name)) {
        auto inst = instanceArgs_.find(type->name);
        if (inst == instanceArgs_.end() || inst->second.first->name != spec.name) return true;
        for (size_t i = 0; i < spec.templateArgs.size() && i < inst->second.second.size(); ++i)
            if (!unify(spec.templateArgs[i], inst->second.second[i], params, bound)) return false;
    }
    return true;
}

FunctionDecl* Analyzer::deduceTemplate(FunctionDecl& tmpl, const std::vector<TypeSpec>& explicitArgs, const std::vector<ExprPtr>& args,
                                       SourceLoc loc) {
    if (explicitArgs.size() > tmpl.templateParams.size()) return nullptr;
    size_t required = 0;
    for (const auto& p : tmpl.params)
        if (!p.defaultValue) ++required;
    if (args.size() < required || args.size() > tmpl.params.size()) return nullptr;
    std::map<std::string, TypeRef> bound;
    for (size_t i = 0; i < explicitArgs.size(); ++i) {
        TypeRef t = resolveType(explicitArgs[i]);
        if (!t || t->isError()) return nullptr;
        bound[tmpl.templateParams[i]] = t;
    }
    for (size_t i = 0; i < args.size(); ++i) {
        if (args[i]->kind == ExprKind::InitList || !args[i]->type) continue;
        TypeRef at = args[i]->type;
        // T x z pole: rozpad na ukazatel; reference T& drží celé pole
        if (at->kind == Type::Kind::Array && !at->stdArray && !tmpl.params[i].typeSpec.isRef) at = t_.pointerTo(at->elem);
        std::map<std::string, TypeRef> trial = bound;
        if (!unify(tmpl.params[i].typeSpec, at, tmpl.templateParams, trial)) {
            // výslovně zadaný parametr se nededukuje – argument se jen převede
            bool explicitParam = false;
            for (size_t k = 0; k < explicitArgs.size(); ++k)
                if (tmpl.params[i].typeSpec.name == tmpl.templateParams[k]) explicitParam = true;
            if (!explicitParam) return nullptr;
            continue;
        }
        bound = std::move(trial);
    }
    std::vector<TypeRef> ordered;
    for (const auto& p : tmpl.templateParams) {
        auto b = bound.find(p);
        if (b == bound.end()) return nullptr;
        ordered.push_back(b->second);
    }
    return instantiateFunction(tmpl, ordered, loc);
}


// ================================================================ kontejnery std::map / std::set / std::pair (D-060)
// Knihovní šablony napsané v C++ a přeložené stejně jako šablony hráče. std::unordered_* je ve hře seřazená
// varianta (pořadí průchodu v C++ není určené).

void Analyzer::registerStdContainers() {
    static const std::string kPrelude = "template<typename A, typename B> struct PAIR { A first; B second; };\ntemplate<typename A, typename B> PAIR<A, B> MKPAIR(A a, B b) { PAIR<A, B> p{a, b}; return p; }\nstruct NULLOPT_T { int x_; };\ntemplate<typename T> class OPT {\n    bool ma_;\n    T h_;\npublic:\n    OPT() : ma_(false), h_() {}\n    OPT(NULLOPT_T n) : ma_(false), h_() {}\n    OPT(const T& v) : ma_(true), h_(v) {}\n    bool has_value() const { return ma_; }\n    explicit operator bool() const { return ma_; }\n    T& value() { if (!ma_) throw std::bad_optional_access(); return h_; }\n    const T& value() const { if (!ma_) throw std::bad_optional_access(); return h_; }\n    T value_or(const T& d) const { if (ma_) return h_; return d; }\n    T& operator*() { return h_; }\n    const T& operator*() const { return h_; }\n    void reset() { ma_ = false; h_ = T(); }\n};\ntemplate<typename K, typename V> class MAP {\npublic:\n    std::vector<PAIR<K, V>> d_;\nprivate:\n    int najdi_(const K& k) const { int lo = 0; int hi = d_.size(); while (lo < hi) { int s = (lo + hi) / 2; if (d_[s].first < k) lo = s + 1; else hi = s; } return lo; }\n    bool je_(int i, const K& k) const { return i < d_.size() && !(k < d_[i].first); }\npublic:\n    MAP() {}\n    MAP(std::initializer_list<PAIR<K, V>> s) { for (const PAIR<K, V>& p : s) insert(p); }\n    MAP(__cpplite_iterator<PAIR<K, V>> first, __cpplite_iterator<PAIR<K, V>> last) { for (; first != last; ++first) insert(*first); }\n    MAP(const PAIR<K, V>* first, const PAIR<K, V>* last) { for (; first != last; ++first) insert(*first); }\n    V& operator[](const K& k) { int i = najdi_(k); if (!je_(i, k)) { V h{}; PAIR<K, V> p{k, h}; d_.insert(d_.begin() + i, p); } return d_[i].second; }\n    V& at(const K& k) { int i = najdi_(k); if (!je_(i, k)) throw std::out_of_range(\"map::at\"); return d_[i].second; }\n    const V& at(const K& k) const { int i = najdi_(k); if (!je_(i, k)) throw std::out_of_range(\"map::at\"); return d_[i].second; }\n    int count(const K& k) const { return je_(najdi_(k), k) ? 1 : 0; }\n    int size() const { return d_.size(); }\n    bool empty() const { return d_.empty(); }\n    void clear() { d_.clear(); }\n    int erase(const K& k) { int i = najdi_(k); if (!je_(i, k)) return 0; d_.erase(d_.begin() + i); return 1; }\n    void insert(const PAIR<K, V>& p) { int i = najdi_(p.first); if (!je_(i, p.first)) d_.insert(d_.begin() + i, p); }\n    void emplace(const K& k, const V& v) { PAIR<K, V> p{k, v}; insert(p); }\n    auto begin() { return d_.begin(); }\n    auto end() { return d_.end(); }\n    auto find(const K& k) { int i = najdi_(k); if (je_(i, k)) return d_.begin() + i; return d_.end(); }\n};\ntemplate<typename T> class SET {\npublic:\n    std::vector<T> d_;\nprivate:\n    int najdi_(const T& k) const { int lo = 0; int hi = d_.size(); while (lo < hi) { int s = (lo + hi) / 2; if (d_[s] < k) lo = s + 1; else hi = s; } return lo; }\n    bool je_(int i, const T& k) const { return i < d_.size() && !(k < d_[i]); }\npublic:\n    SET() {}\n    SET(std::initializer_list<T> s) { for (const T& x : s) insert(x); }\n    SET(__cpplite_iterator<T> first, __cpplite_iterator<T> last) { for (; first != last; ++first) insert(*first); }\n    SET(const T* first, const T* last) { for (; first != last; ++first) insert(*first); }\n    void insert(const T& x) { int i = najdi_(x); if (!je_(i, x)) d_.insert(d_.begin() + i, x); }\n    int count(const T& k) const { return je_(najdi_(k), k) ? 1 : 0; }\n    int size() const { return d_.size(); }\n    bool empty() const { return d_.empty(); }\n    void clear() { d_.clear(); }\n    int erase(const T& k) { int i = najdi_(k); if (!je_(i, k)) return 0; d_.erase(d_.begin() + i); return 1; }\n    auto begin() { return d_.begin(); }\n    auto end() { return d_.end(); }\n    auto find(const T& k) { int i = najdi_(k); if (je_(i, k)) return d_.begin() + i; return d_.end(); }\n};\n";
    std::string src = kPrelude;
    // unordered_map / unordered_set: stejný kód s jiným jménem
    auto mapStart = src.find("template<typename K, typename V> class MAP {");
    auto setStart = src.find("template<typename T> class SET {");
    std::string umap = src.substr(mapStart, setStart - mapStart);
    std::string uset = src.substr(setStart);
    auto rename = [](std::string s, const std::string& from, const std::string& to) {
        for (size_t p = s.find(from); p != std::string::npos; p = s.find(from, p + to.size())) s.replace(p, from.size(), to);
        return s;
    };
    src += rename(umap, "MAP", "UMAP") + rename(uset, "SET", "USET");
    static const std::map<std::string, std::string> names = {{"PAIR", "std::pair"}, {"MKPAIR", "std::make_pair"}, {"MAP", "std::map"},
                                                             {"SET", "std::set"},   {"UMAP", "std::unordered_map"}, {"USET", "std::unordered_set"},
                                                             {"OPT", "std::optional"}, {"NULLOPT_T", "std::nullopt_t"}};
    std::vector<Diagnostic> sink;
    Lexer lexer(src, lang_, sink);
    std::vector<Token> tokens = lexer.tokenize();
    for (Token& tok : tokens) {
        tok.line = 1;
        tok.col = 1;
        if (tok.kind == TokenKind::Identifier)
            if (auto f = names.find(tok.text); f != names.end()) tok.text = f->second;
    }
    std::set<std::string> st = {"std::pair", "std::map", "std::set", "std::unordered_map", "std::unordered_set", "std::optional"};
    st.insert("__cpplite_iterator");
    structTemplateNames_.insert("__cpplite_iterator");
    std::set<std::string> ft = {"std::make_pair"};
    std::vector<Diagnostic> parseDiags;
    auto unit = parseTokens(std::move(tokens), lang_, parseDiags, knownTypeNames(), false, st, ft);
    for (auto& d : parseDiags)
        if (d.severity == Severity::Error) {
            error({1, 1, 1}, "internal", {"knihovna kontejnerů se nepřeložila: " + d.message, "container library failed: " + d.message});
            return;
        }
    bool usingStd = prog_.unit->usingNamespaceStd;
    for (auto& s : unit->structTemplates) {
        s->isLibrary = true;
        structTemplates_[s->name] = s.get();
        structTemplateNames_.insert(s->name);
        if (usingStd) {
            structTemplates_[s->name.substr(5)] = s.get();
            structTemplateNames_.insert(s->name.substr(5));
        }
        prog_.unit->structTemplates.push_back(std::move(s));
    }
    for (auto& st : unit->structs) {   // obyčejné knihovní třídy (std::nullopt_t)
        StructDecl* decl = st.get();
        prog_.unit->instantiatedStructs.push_back(std::move(st));
        registerRecord(*decl);
        registerMethods(*decl);
        finishRecordCtors(*decl);
        pendingMemberInits_.push_back(decl);
    }
    for (auto& f : unit->functions) {
        if (f->templateParams.empty()) continue;
        funcTemplates_[f->name].push_back(f.get());
        funcTemplateNames_.insert(f->name);
        if (usingStd) {
            funcTemplates_[f->name.substr(5)].push_back(f.get());
            funcTemplateNames_.insert(f->name.substr(5));
        }
        prog_.unit->instantiatedFunctions.push_back(std::move(f));
    }
}

// ================================================================ výjimky (D-059)

// std::exception a odvozené třídy jako obyčejné třídy napsané v C++ (what() vrací ve hře std::string).
void Analyzer::registerStdExceptions() {
    struct Def { const char* name; const char* base; };
    static const Def defs[] = {
        {"std::exception", nullptr},           {"std::logic_error", "std::exception"},   {"std::runtime_error", "std::exception"},
        {"std::out_of_range", "std::logic_error"}, {"std::invalid_argument", "std::logic_error"}, {"std::length_error", "std::logic_error"},
        {"std::domain_error", "std::logic_error"}, {"std::overflow_error", "std::runtime_error"}, {"std::underflow_error", "std::runtime_error"},
        {"std::range_error", "std::runtime_error"}, {"std::bad_optional_access", "std::exception"}};
    SourceLoc loc{1, 1, 1};
    for (const Def& d : defs) {
        if (t_.findNamed(d.name)) continue;
        std::string src;
        if (!d.base)
            src = "class EXC { public: EXC() {} virtual std::string what() const { return \"std::exception\"; } };";
        else if (std::string(d.name) == "std::bad_optional_access")
            src = "class EXC : public BASE { public: EXC() : BASE() {} std::string what() const override { return \"bad optional access\"; } };";
        else if (std::string(d.base) == "std::exception")
            src = "class EXC : public BASE { std::string zprava_; public: explicit EXC(const std::string& m) : BASE(), zprava_(m) {} "
                  "std::string what() const override { return zprava_; } };";
        else
            src = "class EXC : public BASE { public: explicit EXC(const std::string& m) : BASE(m) {} };";
        std::vector<Diagnostic> sink;
        Lexer lexer(src, lang_, sink);
        std::vector<Token> tokens = lexer.tokenize();
        for (Token& tok : tokens) {
            tok.line = loc.line;
            tok.col = loc.col;
            if (tok.kind == TokenKind::Identifier && tok.text == "EXC") tok.text = d.name;
            if (tok.kind == TokenKind::Identifier && tok.text == "BASE") tok.text = d.base;
        }
        auto unit = parseInstance(std::move(tokens), loc);
        if (!unit || unit->structs.empty()) return;
        StructDecl* decl = unit->structs.front().get();
        prog_.unit->instantiatedStructs.push_back(std::move(unit->structs.front()));
        registerRecord(*decl);
        registerMethods(*decl);
        finishRecordCtors(*decl);
        pendingMemberInits_.push_back(decl);
    }
}

void Analyzer::checkTry(TryStmt& t) {
    checkBlock(*t.body, true);
    for (size_t i = 0; i < t.handlers.size(); ++i) {
        auto& h = t.handlers[i];
        if (h.all) {
            if (i + 1 != t.handlers.size())
                error(h.loc, "catch_all_last", {"catch (...) musí být poslední – za ním by se žádný catch nedostal ke slovu",
                                                "catch (...) must be the last handler"});
        } else {
            h.type = resolveType(h.typeSpec);
            if (!h.type) {
                error(h.typeSpec.loc, "auto_bad", {"catch (auto …) nejde – napiš typ výjimky", "catch (auto …) is not allowed – write the exception type"});
                h.type = t_.error();
            }
            h.isRef = h.typeSpec.isRef;
            if (!h.type->isError() && h.type->kind == Type::Kind::Struct && !h.isRef)
                warning(h.typeSpec.loc, "catch_by_value",
                        {"výjimku chytej referencí: catch (const " + h.type->name + "& e)", "catch exceptions by reference: catch (const " + h.type->name + "& e)"},
                        {"Chycení hodnotou výjimku zkopíruje a z potomka zbude jen předek (slicing) – what() pak vrátí text předka.",
                         "Catching by value copies the exception and slices a derived one – what() then returns the base text."});
        }
        pushScope();
        int start = ctx_->nextSlot;
        if (!h.all) {
            Symbol s;
            s.type = h.type;
            s.isRef = h.isRef;
            s.isConst = h.typeSpec.pointerDepth > 0 ? h.typeSpec.constPointer : h.typeSpec.isConst;
            if (h.name.empty()) {
                h.slot = ctx_->nextSlot++;
                ctx_->maxSlot = std::max(ctx_->maxSlot, ctx_->nextSlot);
            } else {
                h.slot = declare(h.name, h.typeSpec.loc, s)->slot;
            }
        }
        checkBlock(*h.body, false);
        ctx_->nextSlot = start;
        popScope();
    }
}

// ================================================================ algoritmy (D-058)

ExprPtr Analyzer::makeDefaultLambda(const std::string& src, const TypeRef& e, const TypeRef& t, SourceLoc loc) {
    std::vector<Diagnostic> sink;
    const std::string text = "auto __f = " + src + ";";   // Lexer drží odkaz na zdroj
    Lexer lexer(text, lang_, sink);
    std::vector<Token> tokens = lexer.tokenize();
    for (Token& tok : tokens) {
        tok.line = loc.line;
        tok.col = loc.col;
        tok.length = loc.length;
    }
    std::vector<std::string> params{"E", "T"};
    std::vector<TypeRef> args{e, t ? t : e};
    auto unit = parseInstance(substitute(tokens, params, args, "", ""), loc);
    if (!unit || unit->globals.empty() || unit->globals[0]->declarators.empty()) return nullptr;
    return std::move(unit->globals[0]->declarators[0].init);
}

TypeRef Analyzer::checkAlgorithm(CallExpr& c, const std::string& rawName) {
    std::string name = rawName;
    if (name.rfind("std::", 0) == 0) name = name.substr(5);
    else if (!prog_.unit->usingNamespaceStd) return nullptr;
    static const std::map<std::string, Algo> algos = {
        {"sort", Algo::Sort}, {"stable_sort", Algo::StableSort}, {"find", Algo::Find}, {"find_if", Algo::FindIf},
        {"count", Algo::Count}, {"count_if", Algo::CountIf}, {"accumulate", Algo::Accumulate}, {"transform", Algo::Transform},
        {"for_each", Algo::ForEach}, {"reverse", Algo::Reverse}, {"fill", Algo::Fill}, {"min_element", Algo::MinElement},
        {"max_element", Algo::MaxElement}, {"any_of", Algo::AnyOf}, {"all_of", Algo::AllOf}, {"none_of", Algo::NoneOf},
        {"iota", Algo::Iota}};
    auto found = algos.find(name);
    if (found == algos.end()) return nullptr;
    if (prog_.functionsByName.count(rawName)) return nullptr;   // vlastní funkce stejného jména
    const std::string full = "std::" + name;
    if (!require(Feature::Lambdas, c.loc)) return t_.error();
    Algo algo = found->second;
    for (auto& a : c.args)
        if (a->kind == ExprKind::InitList || !a->type || a->type->isError()) {
            if (a->kind == ExprKind::InitList) error(a->loc, "algo_args", {"{…} tady nejde použít", "{…} cannot be used here"});
            return t_.error();
        }
    auto isIter = [](const TypeRef& t) {
        return t && (t->kind == Type::Kind::Iterator || (t->kind == Type::Kind::Pointer && !t->isHostPointer() && t->elem));
    };
    // počet argumentů: iterátory + hodnoty + volatelný argument (nepovinný = doplní se)
    struct Shape { int values; bool callable; bool optional; };
    Shape shape{0, false, false};
    switch (algo) {
    case Algo::Sort: case Algo::StableSort: case Algo::MinElement: case Algo::MaxElement: shape = {0, true, true}; break;
    case Algo::Find: case Algo::Count: shape = {1, false, false}; break;
    case Algo::FindIf: case Algo::CountIf: case Algo::ForEach: case Algo::AnyOf: case Algo::AllOf: case Algo::NoneOf: shape = {0, true, false}; break;
    case Algo::Accumulate: shape = {1, true, true}; break;
    case Algo::Transform: shape = {1, true, false}; break;
    case Algo::Reverse: shape = {0, false, false}; break;
    case Algo::Fill: case Algo::Iota: shape = {1, false, false}; break;
    }
    size_t minArgs = 2 + static_cast<size_t>(shape.values) + (shape.callable && !shape.optional ? 1 : 0);
    size_t maxArgs = 2 + static_cast<size_t>(shape.values) + (shape.callable ? 1 : 0);
    if (c.args.size() < minArgs || c.args.size() > maxArgs) {
        error(c.loc, "arg_count", {q(full) + " čeká " + std::to_string(minArgs) + (minArgs != maxArgs ? "–" + std::to_string(maxArgs) : "") + " argumentů",
                                   q(full) + " expects " + std::to_string(minArgs) + " argument(s)"});
        return t_.error();
    }
    for (size_t i = 0; i < c.args.size() && i < (algo == Algo::Transform ? 3u : 2u); ++i) {   // C pole → ukazatel
        Expr& a = *c.args[i];
        if (a.type->kind == Type::Kind::Array && !a.type->stdArray) {
            a.decay = true;
            a.type = t_.pointerTo(a.type->elem, a.isConst);
        }
    }
    TypeRef it = c.args[0]->type;
    if (!isIter(it) || c.args[1]->type != it) {
        error(c.args[0]->loc, "algo_iterators",
              {q(full) + " čeká dva iterátory stejného kontejneru, např. v.begin(), v.end()",
               q(full) + " expects two iterators of the same container, e.g. v.begin(), v.end()"},
              {"Rozsah je [začátek, konec): první prvek a místo za posledním.", "A range is [first, last): the first element and one past the last."});
        return t_.error();
    }
    TypeRef e = it->elem;
    c.target = CallTarget::Algorithm;
    c.builtinId = static_cast<int>(algo);
    c.argByRef.assign(c.args.size(), false);
    // výchozí volatelný argument
    if (shape.callable && c.args.size() < maxArgs) {
        ExprPtr def;
        if (algo == Algo::Accumulate) def = makeDefaultLambda("[](T acc, const E& x) { T r = acc + x; return r; }", e, c.args[2]->type, c.loc);
        else def = makeDefaultLambda("[](const E& a, const E& b) { return a < b; }", e, nullptr, c.loc);
        if (!def) return t_.error();
        c.args.push_back(std::move(def));   // nejdřív uložit: lambda se registruje mezi funkce programu
        c.argByRef.push_back(false);
        int before = errors_;
        check(*c.args.back());
        if (errors_ > before) return t_.error();
    }
    if (algo == Algo::Find || algo == Algo::Count) {   // porovnání ==
        ExprPtr eq = makeDefaultLambda("[](const E& a, const T& b) { return a == b; }", e, c.args[2]->type, c.loc);
        if (!eq) return t_.error();
        c.args.push_back(std::move(eq));
        c.argByRef.push_back(false);
        int before = errors_;
        check(*c.args.back());
        if (errors_ > before) return t_.error();
    }
    if (algo == Algo::Fill || algo == Algo::Iota) checkConversion(*c.args[2], e, c.args[2]->loc);
    // kontrola volatelného argumentu
    auto checkCallable = [&](Expr& f, std::vector<TypeRef> args, bool predicate, TypeRef resultTo, const char* what) -> bool {
        const TypeRef& ft = f.type;
        bool ok = ft && ft->kind == Type::Kind::Function && ft->params.size() == args.size();
        for (size_t i = 0; ok && i < args.size(); ++i) {
            if (conversionCost(args[i], ft->params[i]) < 0) ok = false;
            if (ft->paramRefs[i] && args[i] != ft->params[i]) ok = false;
        }
        if (ok && predicate && !(ft->ret->isScalar())) ok = false;
        if (ok && resultTo && conversionCost(ft->ret, resultTo) < 0) ok = false;
        if (ok) return true;
        std::string sig;
        for (size_t i = 0; i < args.size(); ++i) sig += (i ? ", " : "") + args[i]->name;
        std::string ret = predicate ? "bool" : (resultTo ? resultTo->name : "cokoli");
        error(f.loc, "algo_callable",
              {q(full) + " potřebuje " + what + ": funkci (lambdu) s parametry (" + sig + ") vracející " + ret,
               q(full) + " needs " + what + ": a function (lambda) taking (" + sig + ") returning " + ret},
              {"Např. [](" + (args.empty() ? std::string() : "const " + args[0]->name + "& a") + (args.size() > 1 ? ", const " + args[1]->name + "& b" : "") +
                   ") { return …; }",
               "E.g. [](" + (args.empty() ? std::string() : "const " + args[0]->name + "& a") + (args.size() > 1 ? ", const " + args[1]->name + "& b" : "") +
                   ") { return …; }"});
        return false;
    };
    Expr& fn = *c.args.back();
    switch (algo) {
    case Algo::Sort: case Algo::StableSort: case Algo::MinElement: case Algo::MaxElement:
        if (!checkCallable(fn, {e, e}, true, nullptr, "porovnání")) return t_.error();
        return (algo == Algo::Sort || algo == Algo::StableSort) ? t_.voidType() : it;
    case Algo::Find:
        if (!checkCallable(fn, {e, c.args[2]->type}, true, nullptr, "porovnání ==")) return t_.error();
        return it;
    case Algo::Count:
        if (!checkCallable(fn, {e, c.args[2]->type}, true, nullptr, "porovnání ==")) return t_.error();
        return t_.intType();
    case Algo::FindIf: case Algo::CountIf: case Algo::AnyOf: case Algo::AllOf: case Algo::NoneOf:
        if (!checkCallable(fn, {e}, true, nullptr, "podmínku")) return t_.error();
        if (algo == Algo::FindIf) return it;
        if (algo == Algo::CountIf) return t_.intType();
        return t_.boolType();
    case Algo::ForEach:
        if (!checkCallable(fn, {e}, false, nullptr, "funkci pro každý prvek")) return t_.error();
        return fn.type;
    case Algo::Accumulate:
        if (!checkCallable(fn, {c.args[2]->type, e}, false, c.args[2]->type, "sčítání")) return t_.error();
        return c.args[2]->type;
    case Algo::Transform: {
        TypeRef out = c.args[2]->type;
        if (!isIter(out)) {
            error(c.args[2]->loc, "algo_iterators", {"třetí argument std::transform je iterátor, kam se zapisuje (např. w.begin())",
                                                     "the third argument of std::transform is the output iterator (e.g. w.begin())"});
            return t_.error();
        }
        if (!checkCallable(fn, {e}, false, out->elem, "převod prvku")) return t_.error();
        return out;
    }
    case Algo::Reverse: case Algo::Fill: case Algo::Iota: return t_.voidType();
    }
    return t_.error();
}

// ================================================================ lambdy (D-057)
// Lambda = funkce se skrytými parametry: zachycené proměnné. [x] předá kopii (jen pro čtení), [&x] adresu,
// [this] objekt metody. Typ lambdy je ve hře std::function<R(A…)> (v C++ má každá lambda vlastní typ).

void Analyzer::bindFunctionArgs(CallExpr& c, const TypeRef& t) {
    c.argByRef.assign(c.args.size(), false);
    for (size_t i = 0; i < c.args.size() && i < t->paramRefs.size(); ++i) {
        if (!t->paramRefs[i] || c.args[i]->kind == ExprKind::InitList) continue;
        Expr& a = *c.args[i];
        if (!a.type || a.type->isError()) continue;
        if (!requireLValue(a, a.loc)) continue;
        if (a.type != t->params[i]) {
            error(a.loc, "arg_type", {"reference typu " + q(t->params[i]->name) + " nemůže odkazovat na " + q(a.type->name),
                                      "a reference of type " + q(t->params[i]->name) + " cannot bind to " + q(a.type->name)});
            continue;
        }
        c.argByRef[i] = true;
    }
}

TypeRef Analyzer::checkLambda(LambdaExpr& l) {
    if (!require(Feature::Lambdas, l.loc)) return t_.error();
    FunctionDecl& fn = *l.function;
    if (l.isMutable) {
        notImplemented(l.loc, "mutable lambda (zachyť proměnnou referencí [&x])");
        return t_.error();
    }
    if (fn.id >= 0) return l.type;
    const StructInfo* record = currentRecord();
    // 1) seznam zachycení: výslovná + implicitní pro [=] / [&]
    std::vector<LambdaExpr::Capture> caps;
    bool thisCaptured = false;
    std::set<std::string> listed;
    for (auto& c : l.captures) {
        if (c.isThis) {
            if (!record) {
                error(c.loc, "lambda_capture", {"this jde zachytit jen v metodě", "this can only be captured in a method"});
                continue;
            }
            thisCaptured = true;
            continue;
        }
        listed.insert(c.name);
        const Symbol* s = lookup(c.name);
        if (!s || s->global) {
            if (!s && !lookupQualified(c.name)) {
                error(c.loc, "undeclared", {"zachycená proměnná " + q(c.name) + " neexistuje", "captured variable " + q(c.name) + " does not exist"});
                continue;
            }
            warning(c.loc, "lambda_capture_global",
                    {"globální proměnnou " + q(c.name) + " lambda nemusí zachytávat – vidí ji vždy",
                     "a lambda does not need to capture the global " + q(c.name) + " – it always sees it"});
            continue;
        }
        caps.push_back(std::move(c));
    }
    if (l.captureAllByValue || l.captureAllByRef) {
        for (const std::string& name : l.bodyNames) {
            if (listed.count(name)) continue;
            const Symbol* s = lookup(name);
            if (!s || s->global || !s->type) continue;
            LambdaExpr::Capture c;
            c.name = name;
            c.byRef = l.captureAllByRef;
            c.loc = l.loc;
            caps.push_back(std::move(c));
        }
        if (record && !thisCaptured) {
            bool usesMember = l.usesThis;
            for (const std::string& name : l.bodyNames) {
                if (lookup(name) && !lookup(name)->global) continue;
                if (record->findField(name) >= 0) usesMember = true;
                for (const StructInfo* r = record; r && !usesMember; r = r->base)
                    for (const FunctionDecl* m : r->methods)
                        if (m->name == name) usesMember = true;
            }
            thisCaptured = usesMember;
        }
    }
    // 2) výraz pro čtení zachycené proměnné v okolní funkci
    l.explicitParams = fn.params.size();
    registerSignature(fn);
    std::vector<Param> hidden;
    std::vector<LambdaExpr::Capture> kept;
    for (auto& c : caps) {
        auto ref = std::make_unique<NameExpr>(c.loc, std::vector<std::string>{c.name});
        TypeRef t = check(*ref);
        if (!t || t->isError()) continue;
        if (!c.byRef) {
            bool lifecycle = (t->kind == Type::Kind::Struct && t->structInfo && (t->structInfo->needsDtor || t->structInfo->copyDeleted)) ||
                             (t->kind == Type::Kind::SmartPtr);
            if (lifecycle) {
                if (std::find(listed.begin(), listed.end(), c.name) == listed.end()) continue;   // [=] nekopíruje, co nejde
                notImplemented(c.loc, "zachycení objektu s destruktorem nebo chytrého ukazatele hodnotou (zachyť ho referencí [&x])");
                continue;
            }
            if (t->kind == Type::Kind::Array && !t->stdArray) {
                notImplemented(c.loc, "zachycení C pole hodnotou (použij std::array nebo [&pole])");
                continue;
            }
        }
        Param p;
        p.name = c.name;
        p.loc = c.loc;
        p.type = t;
        p.isRef = c.byRef;
        p.isConst = c.byRef ? ref->isConst : true;
        p.capturedCopy = !c.byRef;
        hidden.push_back(std::move(p));
        c.outer = std::move(ref);
        kept.push_back(std::move(c));
    }
    if (thisCaptured) {
        LambdaExpr::Capture c;
        c.isThis = true;
        c.name = "this";
        c.loc = l.loc;
        kept.push_back(std::move(c));
        fn.owner = const_cast<StructInfo*>(record);
        fn.isConstMethod = ctx_->fn->isConstMethod;
    }
    l.captures = std::move(kept);
    for (auto& p : hidden) fn.params.push_back(std::move(p));
    // 3) tělo: vidí globální jména, parametry a zachycené proměnné
    fn.id = static_cast<int>(prog_.functionsById.size());
    prog_.functionsById.push_back(&fn);
    auto outer = scopes_;
    lambdaOuter_.push_back(&outer);
    withGlobalScope([&] { checkFunctionBody(fn); });
    lambdaOuter_.pop_back();
    std::vector<TypeRef> params;
    std::vector<bool> refs;
    for (size_t i = 0; i < l.explicitParams; ++i) {
        params.push_back(fn.params[i].type);
        refs.push_back(fn.params[i].isRef && !fn.params[i].isConst);
    }
    TypeRef ret = fn.returnType ? fn.returnType : t_.voidType();
    l.type = t_.functionType(ret, params, refs);
    return l.type;
}

void analyze(CompiledProgram& program, std::vector<Diagnostic>& diagnostics) {
    Analyzer analyzer(program, diagnostics);
    analyzer.run();
}

} // namespace cpplite::detail
