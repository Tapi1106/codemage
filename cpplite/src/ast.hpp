#pragma once

#include "cpplite/value.hpp"
#include "diag.hpp"
#include "lexer.hpp"
#include "types.hpp"

#include <memory>
#include <string>
#include <set>
#include <vector>

namespace cpplite::detail {

// ---------------------------------------------------------------- typy v syntaxi

// Typ tak, jak je zapsaný ve zdrojáku. Sémantická analýza ho převede na TypeRef.
struct TypeSpec {
    SourceLoc loc;
    std::string name;                  // "int", "std::string", "std::vector", "Vec2", "auto", ...
    std::vector<TypeSpec> templateArgs;
    // std::function<R(A, B)>: návratový typ je templateArgs[0], parametry funcParams
    std::vector<TypeSpec> funcParams;
    bool isFunctionSig = false;
    int pointerDepth = 0;
    bool isConst = false;         // const základ typu (const int, const S* → S je const)
    bool constPointer = false;    // int* const p – const je sám ukazatel (nejvnější úroveň)
    bool isRef = false;
    bool isRvalueRef = false;     // T&& (parametr: váže se jen na dočasnou hodnotu / std::move)
    int arrayLen = -1;            // std::array<T, N>: N jako číslo …
    std::string arrayLenName;     // … nebo jméno konstanty

    bool isAuto() const { return name == "auto" && pointerDepth == 0; }
};

// ---------------------------------------------------------------- výrazy

enum class ExprKind {
    IntLit, DoubleLit, BoolLit, CharLit, StringLit, Nullptr,
    Name, Unary, Postfix, Binary, Assign, Conditional, Call, Member, Index,
    Cast, BraceInit, InitList, Lambda, New, Delete, This, Sizeof, Throw,
};

enum class Op {
    // unární
    Neg, Plus, Not, BitNot, PreInc, PreDec, PostInc, PostDec, Deref, AddressOf,
    // binární
    Add, Sub, Mul, Div, Mod, Lt, Gt, Le, Ge, Eq, Ne, And, Or, BitAnd, BitOr, BitXor, Shl, Shr,
    // přiřazení
    Assign, AddAssign, SubAssign, MulAssign, DivAssign, ModAssign,
    AndAssign, OrAssign, XorAssign, ShlAssign, ShrAssign,
};

const char* opSpelling(Op op);

struct Expr {
    explicit Expr(ExprKind k, SourceLoc l) : kind(k), loc(l) {}
    virtual ~Expr() = default;
    ExprKind kind;
    SourceLoc loc;
    // anotace ze sémantické analýzy
    TypeRef type;
    bool lvalue = false;
    bool isConst = false;
    bool capturedCopy = false;   // jméno je kopie zachycená lambdou hodnotou
    bool decay = false;     // pole se tu převádí na ukazatel na první prvek (int* p = a;)
    FunctionDecl* convertCtor = nullptr;   // implicitní převod konvertujícím konstruktorem (S s = 3;)
    FunctionDecl* convertOp = nullptr;     // podmínka if (opt): převod operátorem bool (explicit operator bool)
    TypeRef convertTo;                     // cílový typ převodu konstruktorem
};
using ExprPtr = std::unique_ptr<Expr>;

struct LiteralExpr : Expr {
    using Expr::Expr;
    Value value;
};

struct FunctionDecl;
struct LambdaExpr;

// Přetížený operátor (anotace): členská metoda operatorX nebo volná funkce operatorX.
struct OperatorBinding {
    FunctionDecl* fn = nullptr;
    bool member = false;
    std::vector<bool> byRef;   // pro členský operátor jen argumenty za objektem
    bool postfix = false;      // a++ / a-- (skrytý argument int)
};

// Vybraný konstruktor pro inicializaci objektu (anotace). ctor == nullptr: agregát / implicitní kopie.
struct CtorBinding {
    FunctionDecl* ctor = nullptr;
    std::vector<bool> byRef;   // argument předaný referencí
};

enum class NameKind { Unresolved, Local, Global, Constant, Function, Field, Capture };

struct NameExpr : Expr {
    NameExpr(SourceLoc l, std::vector<std::string> p) : Expr(ExprKind::Name, l), parts(std::move(p)) {}
    std::vector<std::string> parts;   // ["Element","Fire"], ["x"], ["std","abs"]
    std::string full() const {
        std::string s;
        for (size_t i = 0; i < parts.size(); ++i) s += (i ? "::" : "") + parts[i];
        return s;
    }
    // anotace
    NameKind resolved = NameKind::Unresolved;
    int slot = -1;                 // Local/Global/Field/Capture
    bool isRefSlot = false;
    Value constant;                // Constant (hodnota enumu)
    std::vector<FunctionDecl*> overloads;   // Function
    bool namesType = false;        // sizeof(S) – jméno je typ (anotace)
    TypeSpec templateArg;          // std::make_unique<T>
    bool hasTemplateArg = false;
    std::vector<TypeSpec> templateArgs;   // vetsi<int>(…) – explicitní argumenty šablony funkce
};

struct UnaryExpr : Expr {
    UnaryExpr(ExprKind k, SourceLoc l, Op o, ExprPtr e) : Expr(k, l), op(o), operand(std::move(e)) {}
    Op op;
    ExprPtr operand;
    OperatorBinding opBinding;   // anotace: přetížený operátor
};

struct BinaryExpr : Expr {
    BinaryExpr(SourceLoc l, Op o, ExprPtr a, ExprPtr b)
        : Expr(ExprKind::Binary, l), op(o), lhs(std::move(a)), rhs(std::move(b)) {}
    Op op;
    ExprPtr lhs, rhs;
    OperatorBinding opBinding;   // anotace: přetížený operátor (vlastní struktura)
};

struct AssignExpr : Expr {
    AssignExpr(SourceLoc l, Op o, ExprPtr t, ExprPtr v)
        : Expr(ExprKind::Assign, l), op(o), target(std::move(t)), value(std::move(v)) {}
    Op op;
    ExprPtr target, value;
    // anotace: přiřazení objektu uživatelským operator= (kopírovací / přesouvací)
    FunctionDecl* opFn = nullptr;
    bool argByRef = false;
    bool recordAssign = false;   // přiřazení objektu, jehož členy potřebují volat kopírování / destruktory
};

struct ConditionalExpr : Expr {
    ConditionalExpr(SourceLoc l, ExprPtr c, ExprPtr a, ExprPtr b)
        : Expr(ExprKind::Conditional, l), cond(std::move(c)), then(std::move(a)), otherwise(std::move(b)) {}
    ExprPtr cond, then, otherwise;
};

// Algoritmy z <algorithm> / <numeric> (D-058). Volatelný argument je vždy poslední; když chybí (std::sort(f, l)),
// sémantika doplní lambdu s operátorem < / == / +.
enum class Algo { Sort, StableSort, Find, FindIf, Count, CountIf, Accumulate, Transform, ForEach, Reverse, Fill, MinElement,
                  MaxElement, AnyOf, AllOf, NoneOf, Iota };

enum class CallTarget {
    None,
    User,          // uživatelská funkce
    Builtin,       // vestavěná funkce (print, rand, std::abs, ...)
    HostFunction,  // wait() – volá se přes HostApi
    Method,        // nativní/herní metoda (me.shoot, v.length, vec.push_back)
    UserMethod,    // metoda vlastní třídy
    Construct,     // Vec2(1, 2), Spell(), vlastní konstruktor
    FunctionValue, // volání lambdy / std::function
    Algorithm,     // std::sort, std::find_if, std::accumulate … (builtinId = Algo)
    MakeSmart,     // std::make_unique<T>(…) / std::make_shared<T>(…)
    Move,          // std::move(x)
};

struct CallExpr : Expr {
    CallExpr(SourceLoc l, ExprPtr c) : Expr(ExprKind::Call, l), callee(std::move(c)) {}
    ExprPtr callee;
    std::vector<ExprPtr> args;
    // anotace
    CallTarget target = CallTarget::None;
    FunctionDecl* function = nullptr;
    int builtinId = -1;
    const NativeMethod* method = nullptr;
    TypeRef constructType;
    std::vector<bool> argByRef;    // parametr je reference -> předat adresu
    bool virtualDispatch = false;
    bool implicitObject = false;    // volání metody bez výslovného objektu
    int containerOp = -1;          // metoda kontejneru (std::vector / std::string), viz ContainerOp v sema.hpp
    CtorBinding ctorBinding;       // S(…) s konstruktorem
};

// throw x; / throw; (znovu vyhodí právě zpracovávanou výjimku)
struct ThrowExpr : Expr {
    ThrowExpr(SourceLoc l, ExprPtr v) : Expr(ExprKind::Throw, l), value(std::move(v)) {}
    ExprPtr value;   // nullptr = throw;
};

struct MemberExpr : Expr {
    MemberExpr(SourceLoc l, ExprPtr o, std::string n, bool a)
        : Expr(ExprKind::Member, l), object(std::move(o)), name(std::move(n)), arrow(a) {}
    ExprPtr object;
    std::string name;
    bool arrow;
    std::string qualifier;   // p->Zaklad::metoda() – volání konkrétní verze bez virtuálního rozhodnutí
    int fieldIndex = -1;   // anotace: index pole struktury
};

struct IndexExpr : Expr {
    IndexExpr(SourceLoc l, ExprPtr o, ExprPtr i)
        : Expr(ExprKind::Index, l), object(std::move(o)), index(std::move(i)) {}
    ExprPtr object, index;
    OperatorBinding opBinding;   // anotace: operator[] vlastní třídy
};

// sizeof(T) / sizeof výraz – velikost v bajtech na typické 64bitové platformě
struct SizeofExpr : Expr {
    explicit SizeofExpr(SourceLoc l) : Expr(ExprKind::Sizeof, l) {}
    bool isType = false;
    TypeSpec typeSpec;
    ExprPtr operand;
    int bytes = 0;   // anotace
};

struct CastExpr : Expr {
    CastExpr(SourceLoc l, TypeSpec t, ExprPtr e)
        : Expr(ExprKind::Cast, l), target(std::move(t)), operand(std::move(e)) {}
    TypeSpec target;
    ExprPtr operand;
};

// Vec2{1, 2}, Spell{} – inicializace typu složenými závorkami
struct BraceInitExpr : Expr {
    BraceInitExpr(SourceLoc l, TypeSpec t) : Expr(ExprKind::BraceInit, l), typeSpec(std::move(t)) {}
    TypeSpec typeSpec;
    std::vector<ExprPtr> args;
    FunctionDecl* constructor = nullptr;   // anotace
    CtorBinding ctorBinding;               // anotace: S{…} s konstruktorem
    ExprPtr listInit;                      // anotace: std::vector<T>{…} / pole – seznam prvků (InitListExpr)
};

// {1, 2, 3} bez typu – typ se odvodí z kontextu (deklarace)
struct InitListExpr : Expr {
    explicit InitListExpr(SourceLoc l) : Expr(ExprKind::InitList, l) {}
    bool fromListCtor = false;   // anotace: prvky pro konstruktor s std::initializer_list
    std::vector<ExprPtr> elements;
    CtorBinding ctorBinding;   // anotace: S s = {…} s konstruktorem
};

struct NewExpr : Expr {
    NewExpr(SourceLoc l, TypeSpec t) : Expr(ExprKind::New, l), typeSpec(std::move(t)) {}
    TypeSpec typeSpec;
    std::vector<ExprPtr> args;
    ExprPtr arraySize;     // new T[n]
    bool valueInit = false;   // new T() / new T{} – hodnotová inicializace
    bool braceInit = false;   // new T{…} – pro agregáty (C++17)
    TypeRef allocType;     // anotace
    FunctionDecl* constructor = nullptr;
    CtorBinding ctorBinding;   // anotace
    ExprPtr listInit;      // anotace: new std::vector<T>{…} – seznam prvků (InitListExpr)
};

struct DeleteExpr : Expr {
    DeleteExpr(SourceLoc l, ExprPtr e, bool arr)
        : Expr(ExprKind::Delete, l), operand(std::move(e)), isArray(arr) {}
    ExprPtr operand;
    bool isArray;
};

struct ThisExpr : Expr {
    explicit ThisExpr(SourceLoc l) : Expr(ExprKind::This, l) {}
};

// ---------------------------------------------------------------- příkazy

enum class StmtKind {
    Block, Expr, Decl, Return, If, Switch, Case, While, DoWhile, For, RangeFor, Break, Continue, Empty, Try,
};

struct Stmt {
    Stmt(StmtKind k, SourceLoc l) : kind(k), loc(l) {}
    virtual ~Stmt() = default;
    StmtKind kind;
    SourceLoc loc;
};
using StmtPtr = std::unique_ptr<Stmt>;

struct BlockStmt : Stmt {
    explicit BlockStmt(SourceLoc l) : Stmt(StmtKind::Block, l) {}
    std::vector<StmtPtr> body;
    int firstSlot = 0, endSlot = 0;   // anotace: sloty proměnných deklarovaných v bloku
    bool transparent = false;         // auto [a, b] = …;: příkazy patří do okolního bloku (bez vlastního rozsahu)
};

struct ExprStmt : Stmt {
    ExprStmt(SourceLoc l, ExprPtr e) : Stmt(StmtKind::Expr, l), expr(std::move(e)) {}
    ExprPtr expr;
};

struct Declarator {
    SourceLoc loc;
    std::string name;
    std::vector<ExprPtr> arrayDims;   // int a[5]
    bool arrayDimOmitted = false;     // int a[] = {...}
    ExprPtr init;                     // = výraz / = {…}
    std::vector<ExprPtr> ctorArgs;    // Vec2 v(1, 2)
    bool hasCtorArgs = false;
    bool braceInit = false;           // Vec2 v{1, 2}
    int pointerDepth = 0;             // int *p – ukazatel patří k deklarátoru
    bool constPointer = false;        // int* const p
    bool isRefDecl = false;           // int &r
    int bindingCount = 0;             // skrytá proměnná auto [a, b] = …: počet jmen
    // anotace
    CtorBinding ctorBinding;
    TypeRef type;
    bool isRef = false;
    bool isConst = false;
    int slot = -1;
    bool isGlobal = false;
    FunctionDecl* constructor = nullptr;
};

struct DeclStmt : Stmt {
    DeclStmt(SourceLoc l, TypeSpec t) : Stmt(StmtKind::Decl, l), typeSpec(std::move(t)) {}
    TypeSpec typeSpec;
    std::vector<Declarator> declarators;
};

// try { … } catch (const T& e) { … } catch (...) { … }
struct TryStmt : Stmt {
    explicit TryStmt(SourceLoc l) : Stmt(StmtKind::Try, l) {}
    struct Handler {
        SourceLoc loc;
        bool all = false;          // catch (...)
        TypeSpec typeSpec;
        std::string name;          // může chybět: catch (const std::exception&)
        std::unique_ptr<BlockStmt> body;
        // anotace
        TypeRef type;
        bool isRef = false;
        int slot = -1;
    };
    std::unique_ptr<BlockStmt> body;
    std::vector<Handler> handlers;
};

struct ReturnStmt : Stmt {
    ReturnStmt(SourceLoc l, ExprPtr v) : Stmt(StmtKind::Return, l), value(std::move(v)) {}
    ExprPtr value;
};

struct IfStmt : Stmt {
    explicit IfStmt(SourceLoc l) : Stmt(StmtKind::If, l) {}
    ExprPtr cond;
    StmtPtr then, otherwise;
};

struct CaseStmt : Stmt {
    explicit CaseStmt(SourceLoc l) : Stmt(StmtKind::Case, l) {}
    ExprPtr value;          // nullptr = default
    Value constant;         // anotace
};

struct SwitchStmt : Stmt {
    explicit SwitchStmt(SourceLoc l) : Stmt(StmtKind::Switch, l) {}
    ExprPtr cond;
    std::unique_ptr<BlockStmt> body;
};

struct WhileStmt : Stmt {
    WhileStmt(StmtKind k, SourceLoc l) : Stmt(k, l) {}
    ExprPtr cond;
    StmtPtr body;
};

struct ForStmt : Stmt {
    explicit ForStmt(SourceLoc l) : Stmt(StmtKind::For, l) {}
    StmtPtr init;
    ExprPtr cond, step;
    StmtPtr body;
    int firstSlot = 0, endSlot = 0;
};

struct RangeForStmt : Stmt {
    explicit RangeForStmt(SourceLoc l) : Stmt(StmtKind::RangeFor, l) {}
    TypeSpec varType;
    std::string varName;
    SourceLoc varLoc;
    ExprPtr range;
    StmtPtr body;
    // anotace
    TypeRef elemType;
    bool varIsRef = false;
    int varSlot = -1, rangeSlot = -1;
    int firstSlot = 0, endSlot = 0;
    int bindingCount = 0;   // for (auto& [k, v] : m): proměnná cyklu je skrytá, jména jsou reference na členy
};

struct SimpleStmt : Stmt {   // break, continue, ;
    using Stmt::Stmt;
};

// ---------------------------------------------------------------- deklarace

struct Param {
    TypeSpec typeSpec;
    std::string name;
    SourceLoc loc;
    ExprPtr defaultValue;
    // anotace
    TypeRef type;
    bool isRef = false;
    bool isRvalueRef = false;
    bool isConst = false;
    bool capturedCopy = false;   // skrytý parametr lambdy: kopie zachycené proměnné (bez mutable jen pro čtení)
    int slot = -1;
};

struct FunctionDecl {
    SourceLoc loc;          // jméno funkce
    TypeSpec returnSpec;
    std::string name;
    std::vector<Param> params;
    std::unique_ptr<BlockStmt> body;
    std::vector<std::string> templateParams;
    // metody
    StructInfo* owner = nullptr;
    bool isConstructor = false;
    bool isDestructor = false;
    bool isVirtual = false;
    bool isOverride = false;
    bool isConstMethod = false;
    bool isPublic = true;
    std::string definedOutside;     // void S::f() { … } – jméno třídy u definice mimo třídu
    std::vector<Token> templateTokens;   // šablona funkce: tokeny definice (pro instanciaci)
    bool isTemplateInstance = false;
    bool isLibrary = false;              // metoda knihovní třídy (std::map …) – nezapisuje se do panelu proměnných     // vetsi<int> vytvořená ze šablony (při shodě prohrává s obyčejnou funkcí)
    bool returnsRef = false;        // anotace: T& f() / const T& f()
    bool returnsConstRef = false;
    struct MemberInit {
        std::string name;
        SourceLoc loc;
        std::vector<ExprPtr> args;
        bool brace = false;
        int fieldIndex = -1;
        bool isBase = false;
        bool isDelegate = false;   // S() : S(0) {}
        FunctionDecl* baseCtor = nullptr;
        CtorBinding ctorBinding;   // anotace
        ExprPtr listInit;          // anotace: člen-vector/pole inicializovaný {…}
    };
    bool isExplicit = false;
    bool isProtected = false;
    bool isPure = false;        // = 0 (čistě virtuální)
    FunctionDecl* overrides = nullptr;   // anotace: přepisovaná virtuální metoda předka
    bool isDefaulted = false;   // = default
    bool isDeleted = false;     // = delete
    std::vector<MemberInit> memberInits;
    // anotace
    TypeRef returnType;
    int frameSize = 0;
    int id = -1;
    bool analyzed = false;
    LambdaExpr* lambda = nullptr;   // tělo lambdy
    // šablony: instance podle typových argumentů
    std::vector<std::unique_ptr<FunctionDecl>> instances;
    std::vector<TypeRef> instanceArgs;
    FunctionDecl* templateOrigin = nullptr;
};

struct LambdaExpr : Expr {
    explicit LambdaExpr(SourceLoc l) : Expr(ExprKind::Lambda, l) {}
    struct Capture {
        std::string name;
        bool byRef = false;
        SourceLoc loc;
        int outerSlot = -1;       // anotace
        bool outerIsGlobal = false;
        bool isThis = false;      // [this]
        ExprPtr outer;            // anotace: proměnná v okolní funkci (čte se při vytvoření lambdy)
    };
    std::vector<Capture> captures;   // po sémantice i implicitní ([=], [&]) v pořadí skrytých parametrů
    bool captureAllByValue = false;
    bool captureAllByRef = false;
    bool isMutable = false;
    bool usesThis = false;              // v těle je this
    std::set<std::string> bodyNames;    // identifikátory v těle (kandidáti na zachycení)
    size_t explicitParams = 0;          // anotace: parametry lambdy; za nimi skryté parametry zachycených proměnných
    std::unique_ptr<FunctionDecl> function;
};

struct StructDecl {
    SourceLoc loc;
    std::string name;
    bool isClass = false;
    std::string baseName;
    SourceLoc baseLoc;
    int baseAccess = 0;   // 0 = public, 1 = protected, 2 = private (dědičnost)
    struct Field {
        TypeSpec typeSpec;
        Declarator decl;
        bool isPublic = true;
        bool isProtected = false;
    };
    std::vector<Field> fields;
    std::vector<std::unique_ptr<FunctionDecl>> methods;
    StructInfo* info = nullptr;   // anotace
    std::vector<std::string> templateParams;   // template<typename T> struct …
    std::vector<Token> templateTokens;         // tokeny definice (pro instanciaci)
    bool isLibrary = false;                    // šablona z knihovny (std::map …)
    std::unique_ptr<FunctionDecl> memberInitFn;   // anotace: kontext výchozích inicializátorů členů
};

struct EnumDecl {
    SourceLoc loc;
    std::string name;
    std::vector<std::string> values;
    std::vector<SourceLoc> valueLocs;
    bool scoped = false;   // enum class (enum bez class hra nepodporuje – D-037)
};

struct TranslationUnit {
    std::vector<std::unique_ptr<FunctionDecl>> functions;
    std::vector<std::unique_ptr<FunctionDecl>> outOfClassMethods;   // void S::f() { … }
    std::vector<std::unique_ptr<StructDecl>> structTemplates;        // template<typename T> struct …
    std::vector<std::unique_ptr<StructDecl>> instantiatedStructs;    // Box<int> … (vytváří sémantika)
    std::vector<std::unique_ptr<FunctionDecl>> instantiatedFunctions; // vetsi<int> …
    std::vector<std::unique_ptr<DeclStmt>> globals;
    std::vector<std::unique_ptr<StructDecl>> structs;
    std::vector<std::unique_ptr<EnumDecl>> enums;
    bool usingNamespaceStd = false;
    bool usesExceptions = false;   // try / throw / std výjimky – sémantika zaregistruje std::exception a spol.
    bool usesContainers = false;   // std::map, std::set, std::pair … – sémantika doplní šablony z knihovny
    std::vector<std::string> usingNamespaces;   // using namespace X; (vlastní jmenné prostory)
    std::vector<SourceLoc> namespaceLocs;       // kde se deklaruje vlastní namespace (kvůli fázi jazyka)
};

} // namespace cpplite::detail
