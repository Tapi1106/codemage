#include "interpreter.hpp"
#include "sema.hpp"

#include <algorithm>
#include <optional>
#include <limits>
#include <map>
#include <cctype>
#include <cmath>
#include <cstdlib>

namespace cpplite::detail {

namespace {

std::int32_t wrapInt(std::int64_t v) {
    // Bitové operace: výsledek se vždy vejde (zbytek kódu kontroluje přetečení přes checkedInt).
    return static_cast<std::int32_t>(static_cast<std::uint32_t>(static_cast<std::uint64_t>(v)));
}

std::string q(const std::string& s) { return "'" + s + "'"; }

// Přetečení signed int je v C++ nedefinované chování – interpret ho hlásí jako běhovou chybu.
[[noreturn]] void failOverflow(SourceLoc loc);

struct RuntimeError {
    RuntimeErrorKind kind;
    SourceLoc loc;
    Text message;
    Text hint;
};

// Pomocné funkce mimo hlavní cestu rekurze se nesmí vkládat do eval/exec – jinak roste nativní zásobník na jedno
// volání interpretu (MSVC: přetečení při limitu 256 volání, D-047, D-062).
#if defined(_MSC_VER)
#define CPPLITE_NOINLINE __declspec(noinline)
#else
#define CPPLITE_NOINLINE __attribute__((noinline))
#endif

// Vyhozená výjimka C++ programu (throw): objekt žije v simulované paměti, dokud ho handler nedokončí.
struct ThrownException {
    Address object;
    TypeRef type;
    SourceLoc loc;
};

[[noreturn]] void fail(RuntimeErrorKind kind, SourceLoc loc, Text message, Text hint = {}) {
    throw RuntimeError{kind, loc, std::move(message), std::move(hint)};
}

[[noreturn]] void failOverflow(SourceLoc loc) {
    fail(RuntimeErrorKind::Overflow, loc,
         {"Přetečení – nedefinované chování: výsledek se nevejde do int", "Overflow – undefined behaviour: the result does not fit into int"},
         {"Rozsah int je -2147483648 až 2147483647. V C++ je přetečení signed int nedefinované chování (UB); "
          "unsigned typy se naopak přetáčejí podle definice.",
          "int ranges from -2147483648 to 2147483647. In C++ signed overflow is undefined behaviour (UB); "
          "unsigned types wrap around by definition."});
}

[[noreturn]] void failUninitialized(SourceLoc loc) {
    fail(RuntimeErrorKind::Uninitialized, loc,
         {"Neinicializovaná proměnná – nedefinované chování: čteš hodnotu, kterou jsi do ní nikdy neuložil",
          "Uninitialized variable – undefined behaviour: reading a value that was never stored"},
         {"Dej proměnné počáteční hodnotu, např. int x = 0;. Ve skutečném C++ by obsahovala náhodné „smetí“.",
          "Give the variable an initial value, e.g. int x = 0;. In real C++ it would contain random garbage."});
}

Value checkedInt(std::int64_t v, SourceLoc loc) {
    if (v > 2147483647LL || v < -2147483648LL) failOverflow(loc);
    return Value::fromInt(static_cast<std::int32_t>(v));
}

Value fromU(std::uint64_t v) { return Value::fromUInt(static_cast<std::uint32_t>(v & 0xFFFFFFFFull)); }

[[noreturn]] void failOverflow64(SourceLoc loc) {
    fail(RuntimeErrorKind::Overflow, loc,
         {"Přetečení – nedefinované chování: výsledek se nevejde do long long",
          "Overflow – undefined behaviour: the result does not fit into long long"},
         {"Rozsah long long je zhruba ±9,2 × 10^18. Přetečení signed typu je v C++ nedefinované chování.",
          "long long ranges about ±9.2e18. Signed overflow is undefined behaviour in C++."});
}

// 64bitová aritmetika s kontrolou přetečení – bez __builtin (MSVC), přenositelně.
constexpr std::int64_t kMax64 = std::numeric_limits<std::int64_t>::max();
constexpr std::int64_t kMin64 = std::numeric_limits<std::int64_t>::min();

std::int64_t add64(std::int64_t a, std::int64_t b, SourceLoc loc) {
    if ((b > 0 && a > kMax64 - b) || (b < 0 && a < kMin64 - b)) failOverflow64(loc);
    return a + b;
}
std::int64_t sub64(std::int64_t a, std::int64_t b, SourceLoc loc) {
    if ((b < 0 && a > kMax64 + b) || (b > 0 && a < kMin64 + b)) failOverflow64(loc);
    return a - b;
}
std::int64_t mul64(std::int64_t a, std::int64_t b, SourceLoc loc) {
    if (a == 0 || b == 0) return 0;
    bool over = a > 0 ? (b > 0 ? a > kMax64 / b : b < kMin64 / a) : (b > 0 ? a < kMin64 / b : b < kMax64 / a);
    if (over) failOverflow64(loc);
    return a * b;
}

// Lokální pole skalárů bez inicializace: prvky jsou neinicializované (jejich čtení je v C++ UB).
Value initializeValue(const TypeRef& type, bool valueInit) {
    if (!type) return {};
    if (type->kind == Type::Kind::Array) {
        std::vector<Value> elements(static_cast<size_t>(type->arraySize), initializeValue(type->elem, valueInit));
        return Value::aggregate(type->name, std::move(elements));
    }
    if (type->kind == Type::Kind::Struct) {
        std::vector<Value> fields;
        const StructInfo& info = *type->structInfo;
        for (const auto& field : info.fields) {
            if (field.initialValue.isVoid()) fields.push_back(initializeValue(field.type, valueInit || info.builtin));
            else fields.push_back(field.initialValue);
        }
        return Value::aggregate(type->name, std::move(fields), info.fieldNames);
    }
    return !valueInit && type->isScalar() ? Value() : defaultValue(type);
}

// ================================================================ simulovaná paměť

struct Block {
    Value value;
    std::uint32_t generation = 0;
    bool alive = false;
    bool heap = false;
    bool arrayAlloc = false;   // new T[n] → smí se uvolnit jen delete[]
    bool smart = false;        // patří chytrému ukazateli (std::unique_ptr / std::shared_ptr)
    int homes = 0;             // kolik proměnných / prvků kontejnerů na blok ukazuje (use_count)
    int tokens = 0;            // dočasné hodnoty (žetony do konce příkazu)
};

class Memory {
public:
    explicit Memory(int maxHeap) : maxHeap_(maxHeap) {}

    Address allocate(Value v, bool heap, SourceLoc loc) {
        if (heap && heapLive_ >= maxHeap_)
            fail(RuntimeErrorKind::HeapLimit, loc, {"došla paměť – na haldě je moc živých bloků (max. " + std::to_string(maxHeap_) + ")",
                                                    "out of memory – too many live heap blocks (max " + std::to_string(maxHeap_) + ")"},
                 {"Uvolňuješ paměť pomocí delete?", "Are you freeing memory with delete?"});
        int id;
        if (!free_.empty()) {
            id = free_.back();
            free_.pop_back();
        } else {
            id = static_cast<int>(blocks_.size());
            blocks_.emplace_back();
        }
        Block& b = blocks_[static_cast<size_t>(id)];
        b.value = std::move(v);
        b.alive = true;
        b.heap = heap;
        b.generation++;
        if (heap) ++heapLive_;
        Address a;
        a.block = id;
        a.generation = b.generation;
        return a;
    }

    void release(int id) {
        Block& b = blocks_[static_cast<size_t>(id)];
        if (!b.alive) return;
        if (b.heap) --heapLive_;
        b.alive = false;
        b.value = Value();
        free_.push_back(id);
    }

    bool isLive(const Address& a) const {
        return a.block >= 0 && static_cast<size_t>(a.block) < blocks_.size() &&
               blocks_[static_cast<size_t>(a.block)].alive &&
               blocks_[static_cast<size_t>(a.block)].generation == a.generation;
    }

    Value& resolve(const Address& a, SourceLoc loc) {
        if (a.isNull())
            fail(RuntimeErrorKind::Segfault, loc, {"Segfault! Přístup přes nullptr", "Segfault! Access through nullptr"},
                 {"Před použitím ukazatele zkontroluj, jestli není nullptr.", "Check the pointer is not nullptr before using it."});
        if (!isLive(a))
            fail(RuntimeErrorKind::Segfault, loc, {"Segfault! Paměť už byla uvolněná (dangling pointer)",
                                                   "Segfault! The memory was already freed (dangling pointer)"},
                 {"Ukazatel ukazuje na místo, které už neexistuje.", "The pointer refers to memory that no longer exists."});
        Value* v = &blocks_[static_cast<size_t>(a.block)].value;
        for (int idx : a.path) {
            if (idx < 0 || static_cast<size_t>(idx) >= v->elements().size())
                fail(RuntimeErrorKind::Segfault, loc, {"Segfault! Přístup mimo pole (index " + std::to_string(idx) + ")",
                                                       "Segfault! Out of bounds access (index " + std::to_string(idx) + ")"});
            v = &v->elements()[static_cast<size_t>(idx)];
        }
        return *v;
    }

    bool isHeap(int id) const { return blocks_[static_cast<size_t>(id)].heap; }
    bool isArrayAlloc(int id) const { return blocks_[static_cast<size_t>(id)].arrayAlloc; }
    Block& block(int id) { return blocks_[static_cast<size_t>(id)]; }
    void setArrayAlloc(int id, bool v) { blocks_[static_cast<size_t>(id)].arrayAlloc = v; }
    int liveHeapBlocks() const { return heapLive_; }

private:
    std::vector<Block> blocks_;
    std::vector<int> free_;
    int heapLive_ = 0;
    int maxHeap_;
};

// Deterministický generátor (splitmix64) – stejný seed = stejné kouzlo.
class Rng {
public:
    explicit Rng(std::uint64_t seed) : state_(seed) {}
    std::uint64_t next() {
        std::uint64_t z = (state_ += 0x9E3779B97F4A7C15ull);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
        return z ^ (z >> 31);
    }

private:
    std::uint64_t state_;
};

// ================================================================ interpret

class Interpreter : public FamiliarSession {
public:
    Interpreter(const Program& program, HostApi& host, const RunLimits& limits)
        : program_(program), prog_(*program_.impl()), host_(&host), limits_(limits),
          memory_(limits.maxHeapBlocks), rng_(limits.seed) {}

    RunResult run(const std::string& entry, std::vector<Value> args);
    RunResult update(HostApi& host) override { return invokeFamiliar(host, false); }
    RunResult finish(HostApi& host) override { return invokeFamiliar(host, true); }
    bool hasFamiliar() const { return !familiar_.isNull(); }
    void detachHost() { host_ = nullptr; }

private:
    enum class Flow { Normal, Break, Continue, Return };

    struct Frame {
        const FunctionDecl* fn = nullptr;
        Address self;
        std::vector<Address> slots;
        std::vector<char> owned;
        Value returnValue;
        Address returnRef;   // return ve funkci vracející referenci
    };

    void tick(SourceLoc loc) {
        if (++steps_ > limits_.maxSteps)
            fail(RuntimeErrorKind::StepLimit, loc,
                 {"Kouzlo se zacyklilo – překročen limit " + std::to_string(limits_.maxSteps) + " kroků",
                  "The spell got stuck in a loop – step limit of " + std::to_string(limits_.maxSteps) + " exceeded"},
                 {"Zkontroluj podmínku cyklu – skončí někdy?", "Check the loop condition – does it ever end?"});
    }

    Frame& frame() { return frames_.back(); }

    // --- proměnné
    void declareSlot(int slot, Value v, SourceLoc loc) {
        Frame& f = frame();
        releaseSlot(slot);
        retain(v);
        f.slots[static_cast<size_t>(slot)] = memory_.allocate(std::move(v), false, loc);
        f.owned[static_cast<size_t>(slot)] = 1;
    }

    // --- chytré ukazatele (RAII): počet „domovů“ + žetony dočasných hodnot; při nule se blok uvolní
    struct Token {
        int block;
        std::uint32_t generation;
        size_t depth;
    };
    std::vector<Token> tokens_;
    bool liveSmart(const Value& v) {
        return v.kind() == Value::Kind::Pointer && v.smartKind() != 0 && memory_.isLive(v.address()) &&
               memory_.block(v.address().block).smart;
    }
    void retain(const Value& v) {
        if (liveSmart(v)) memory_.block(v.address().block).homes++;
        else if (v.kind() == Value::Kind::Aggregate)
            for (const auto& e : v.elements()) retain(e);
    }
    void releaseValue(const Value& v) {
        if (liveSmart(v)) {
            memory_.block(v.address().block).homes--;
            maybeFree(v.address().block);
        } else if (v.kind() == Value::Kind::Aggregate) {
            for (const auto& e : v.elements()) releaseValue(e);
        }
    }
    void maybeFree(int id) {
        Block& b = memory_.block(id);
        if (!b.alive || b.homes > 0 || b.tokens > 0) return;
        if (lifecycle_) {
            Address a;
            a.block = id;
            a.generation = b.generation;
            b.homes++;   // během destruktoru blok nesmí zaniknout
            destroyAt(a, {});
            memory_.block(id).homes--;
        }
        Block& blk = memory_.block(id);
        Value inner = blk.value;   // destruktor: uvolni i chytré ukazatele uvnitř (vector<unique_ptr> …)
        memory_.release(id);
        releaseValue(inner);
    }
    void addToken(const Value& v, size_t depth) {
        if (liveSmart(v)) {
            Block& b = memory_.block(v.address().block);
            b.tokens++;
            tokens_.push_back({v.address().block, b.generation, depth});
        } else if (v.kind() == Value::Kind::Aggregate) {
            for (const auto& e : v.elements()) addToken(e, depth);
        }
    }
    // Konec příkazu (nebo návrat z funkce): dočasné hodnoty z této a hlubších úrovní zanikají.
    void consumeTokens(size_t minDepth) {
        std::vector<Token> keep;
        std::vector<int> touched;
        for (const Token& t : tokens_) {
            if (t.depth < minDepth) {
                keep.push_back(t);
                continue;
            }
            Block& b = memory_.block(t.block);
            if (b.alive && b.generation == t.generation) {
                b.tokens--;
                touched.push_back(t.block);
            }
        }
        tokens_ = std::move(keep);
        for (int id : touched) maybeFree(id);
    }
    void aliasSlot(int slot, Address a) {
        Frame& f = frame();
        releaseSlot(slot);
        f.slots[static_cast<size_t>(slot)] = std::move(a);
        f.owned[static_cast<size_t>(slot)] = 0;
    }
    void releaseSlot(int slot) {
        Frame& f = frame();
        auto i = static_cast<size_t>(slot);
        if (f.owned[i] == 1 && lifecycle_ && memory_.isLive(f.slots[i])) {
            Address a = f.slots[i];
            destroyAt(a, {});   // destruktor lokální proměnné (konec rozsahu)
        }
        Frame& g = frame();   // destruktor mohl rámec přesunout
        if (g.owned[i] && memory_.isLive(g.slots[i])) {
            Value old = memory_.resolve(g.slots[i], {});
            memory_.release(g.slots[i].block);
            releaseValue(old);
        } else if (g.owned[i]) {
            memory_.release(g.slots[i].block);
        }
        g.owned[i] = 0;
        g.slots[i] = Address{};
    }
    void releaseRange(int first, int end) {
        for (int s = end - 1; s >= first; --s) releaseSlot(s);   // opačné pořadí než deklarace (destruktory)
    }

    // --- životní cyklus objektů (destruktory, kopírování, přesun)
    bool lifecycle_ = false;   // program má třídu s destruktorem / vlastním kopírováním
    struct Phase { Address object; const StructInfo* cls; };
    std::vector<Phase> destroying_;   // objekt, jehož destruktor právě běží (virtuální volání → verze té třídy)
    const StructInfo* recordOf(const Value& v) const {
        if (v.kind() != Value::Kind::Aggregate || !v.fieldNames()) return nullptr;
        const TypeRef t = prog_.types.findNamed(v.typeName());
        return t && t->kind == Type::Kind::Struct && !t->structInfo->builtin ? t->structInfo : nullptr;
    }
    void destroyAt(const Address& a, SourceLoc loc);
    void destroyValue(Value v, SourceLoc loc);
    Value copyFrom(const Address& src, const TypeRef& type, SourceLoc loc, bool move);
    void assignRecord(const Address& dst, const Address& src, const TypeRef& type, SourceLoc loc, bool move);

    Value load(const Address& a, SourceLoc loc) {
        const Value& v = memory_.resolve(a, loc);
        if (v.isVoid()) failUninitialized(loc);
        if (v.fieldNames()) {
            const TypeRef type = prog_.types.findNamed(v.typeName());
            if (type && type->kind == Type::Kind::Struct && !type->structInfo->builtin)
                for (const Value& field : v.elements())
                    if (field.isVoid()) failUninitialized(loc);
        }
        return v;
    }

    // --- panel proměnných
    void record(SourceLoc loc, std::string name, const TypeRef& type, const Value& v, bool declaration,
                bool statement = false, const char* condition = nullptr) {
        if (!limits_.trace || (!statement && !condition && (name.empty() || name.rfind("__sb", 0) == 0))) return;
        if (!frames_.empty() && frame().fn && frame().fn->isLibrary) return;   // vnitřek std::map apod. do panelu nepatří
        if (static_cast<int>(trace_.size()) >= limits_.maxTrace) {
            traceTruncated_ = true;
            return;
        }
        TraceEntry t;
        t.line = loc.line;
        t.step = steps_;
        t.depth = static_cast<int>(frames_.size());
        if (!frames_.empty() && frame().fn) t.function = frame().fn->name;
        t.name = std::move(name);
        t.type = type ? type->name : std::string();
        if (!statement) t.value = v.isVoid() ? "?" : format(v);
        t.declaration = declaration;
        t.statement = statement;
        if (condition) t.condition = condition;
        trace_.push_back(std::move(t));
    }
    bool evalCondition(const Expr& expr, SourceLoc loc, const char* kind) {
        const bool passed = eval(expr).asBool();
        if (limits_.traceStatements)
            record(loc, {}, nullptr, Value::fromBool(passed), false, false, kind);
        return passed;
    }
    void recordStatement(SourceLoc loc) {
        if (limits_.traceStatements) record(loc, {}, nullptr, Value(), false, true);
    }
    static std::string traceName(const Expr& e) {
        if (e.kind == ExprKind::Name) return static_cast<const NameExpr&>(e).full();
        if (e.kind == ExprKind::Member) {
            const auto& m = static_cast<const MemberExpr&>(e);
            std::string base = traceName(*m.object);
            return base.empty() ? std::string() : base + (m.arrow ? "->" : ".") + m.name;
        }
        if (e.kind == ExprKind::Unary && static_cast<const UnaryExpr&>(e).op == Op::Deref) {
            std::string base = traceName(*static_cast<const UnaryExpr&>(e).operand);
            return base.empty() ? std::string() : "*" + base;
        }
        return {};
    }
    void store(const Address& a, Value v, SourceLoc loc) {
        retain(v);
        Value& slot = memory_.resolve(a, loc);
        Value old = std::move(slot);
        slot = std::move(v);
        releaseValue(old);
    }

    // --- příkazy
    Flow exec(const Stmt& s);
    Flow execBlock(const BlockStmt& b);
    Flow execSwitch(const SwitchStmt& s);
    Flow execRangeFor(const RangeForStmt& r);
    Value evalContainer(const CallExpr& c);
    Address callForReference(const CallExpr& call);
    CPPLITE_NOINLINE Value callOperator(const OperatorBinding& ob, const std::vector<const Expr*>& operands, SourceLoc loc);
    Address lastRefReturn_;   // adresa z posledního return ve funkci vracející referenci
    CPPLITE_NOINLINE Value evalNew(const NewExpr& n);
    CPPLITE_NOINLINE void evalDelete(const DeleteExpr& d);
    Address indexAddress(const IndexExpr& e);
    [[noreturn]] void failIndex(SourceLoc loc, std::int64_t idx, size_t size, const char* how);
    void execDecl(const DeclStmt& d, bool global);
    Value initialValue(const Declarator& d);

    // --- výrazy
    Value eval(const Expr& e);
    Value evalValue(const Expr& e);
    Value evalInit(const Expr& e, const TypeRef& target);
    Value evalInitList(const InitListExpr& list, const TypeRef& target);
    Address addressOf(const Expr& e);
    CPPLITE_NOINLINE Value evalUnary(const UnaryExpr& u);
    CPPLITE_NOINLINE Value evalBinary(const BinaryExpr& b);
    Value evalStream(const BinaryExpr& b);
    CPPLITE_NOINLINE Value evalAssign(const AssignExpr& a);
    Value evalCall(const CallExpr& c);
    Value invokeUser(const CallExpr& c, const Address* self = nullptr, const FunctionDecl* target = nullptr);
    CPPLITE_NOINLINE Value evalLambda(const LambdaExpr& l);
    CPPLITE_NOINLINE Value convertByOp(const Expr& e);
    // výjimky (D-059)
    std::vector<ThrownException> handling_;   // právě zpracovávané výjimky (catch), pro throw;
    [[noreturn]] CPPLITE_NOINLINE void evalThrow(const ThrowExpr& t);
    [[noreturn]] CPPLITE_NOINLINE void throwStd(const std::string& type, const std::string& what, SourceLoc loc);
    CPPLITE_NOINLINE Flow execTry(const TryStmt& t);
    CPPLITE_NOINLINE Flow execBlockGuarded(const BlockStmt& b);
    Flow runBody(const FunctionDecl& fn) {
        if (fn.isConstructor) initMembers(fn);
        return execBlock(*fn.body);
    }
    CPPLITE_NOINLINE Flow runBodyGuarded(const FunctionDecl& fn, int& calls);
    void destroyException(const ThrownException& ex);
    CPPLITE_NOINLINE std::string exceptionText(const ThrownException& ex);
    CPPLITE_NOINLINE Value evalFunctionValue(const CallExpr& c);
    CPPLITE_NOINLINE Value invokeFunctionValue(const Value& callee, std::vector<Value> values, std::vector<Address> refs, SourceLoc loc);
    CPPLITE_NOINLINE Value callWith(const Value& callee, const std::vector<Address>& addrs, const std::vector<Value>& vals, SourceLoc loc);
    struct IterRange {
        Address base;
        int first = 0, last = 0;
    };
    IterRange iterRange(const Value& first, const Value& last, SourceLoc loc);
    CPPLITE_NOINLINE Value evalAlgorithm(const CallExpr& c);
    const FunctionDecl* finalOverrider(const FunctionDecl& fn, const Address& self, SourceLoc loc);
    Value evalUserMethod(const CallExpr& c);
    Value evalTemporaryMethod(const CallExpr& c, const MemberExpr& member);
    Address methodAddress(const MemberExpr& member);
    CPPLITE_NOINLINE Value evalMakeSmart(const CallExpr& c);
    CPPLITE_NOINLINE Value evalMove(const CallExpr& c);
    CPPLITE_NOINLINE Value evalIndex(const IndexExpr& e);
    CPPLITE_NOINLINE Value evalMethod(const CallExpr& c);
    CPPLITE_NOINLINE Value evalBuiltin(const CallExpr& c);
    Value construct(const TypeRef& type, const std::vector<ExprPtr>& args, const CtorBinding* binding = nullptr);
    // konstruktory (M7b): objekt na adrese self už existuje (zástupná hodnota), konstruktor ho naplní
    void runCtorAt(const Address& self, const TypeRef& type, const std::vector<ExprPtr>& args, const CtorBinding& b, SourceLoc loc);
    void defaultConstructAt(const Address& self, const TypeRef& type, SourceLoc loc);
    void initMembers(const FunctionDecl& ctor);
    void evalMemberDefault(const Address& obj, const FieldInfo& f, const Address& fa);
    static bool hasRunnableDefault(const TypeRef& t) {
        TypeRef in = t;
        while (in && in->kind == Type::Kind::Array) in = in->elem;
        return in && in->kind == Type::Kind::Struct && in->structInfo->defaultCtor && !in->structInfo->defaultCtor->isDefaulted;
    }
    Value convertByCtor(const Expr& e);
    Value evalNoConvert(const Expr& e);
    // nový objekt včetně výchozích inicializátorů členů (int y = x + 1;) – ty se počítají za běhu
    static bool needsRuntimeInit(const TypeRef& t) {
        TypeRef in = t;
        while (in && in->kind == Type::Kind::Array) in = in->elem;
        return in && in->kind == Type::Kind::Struct && in->structInfo->runtimeInit;
    }
    Value freshObject(const TypeRef& type, bool valueInit, SourceLoc loc);
    enum class InitMode { Default, Value, Aggregate };
    void runMemberInits(const Address& obj, const TypeRef& type, size_t firstField, SourceLoc loc, InitMode mode);
    Value takeTemporary(const Address& a, SourceLoc loc);
    Value arith(Op op, const Value& l, const Value& r, SourceLoc loc);
    bool equal(const Value& l, const Value& r) const;
    Value callUser(const FunctionDecl& fn, std::vector<Value> values, std::vector<Address> refs, SourceLoc callLoc,
                   const Address* self = nullptr);
    Value callHost(const std::string& name, std::vector<Value> args, const TypeRef& ret, SourceLoc loc);
    std::string format(const Value& v) const;

    Program program_;
    const CompiledProgram& prog_;
    HostApi* host_;
    Address familiar_;
    bool allowSummon_ = true;
    Value familiarWorld_;
    void summon(const Value& object, const Value& world, SourceLoc loc);
    void destroyFamiliar(SourceLoc loc);
    void destroyGlobals(SourceLoc loc);
    RunResult invokeFamiliar(HostApi& host, bool finalize);
    RunLimits limits_;
    Memory memory_;
    Rng rng_;
    std::vector<Frame> frames_;
    std::vector<Address> globals_;
    int steps_ = 0;
    // --- statistiky pro typ kouzla (DESIGN 3.10)
    struct LoopFrame {
        int productive = 0;
        bool childMulti = false;
    };
    RunStats stats_;
    std::vector<LoopFrame> loops_;
    std::map<const FunctionDecl*, int> active_;
    int recursionNest_ = 0;
    void loopBegin() { loops_.push_back({}); }
    void iterEnd(int actionsBefore) {
        if (stats_.actions > actionsBefore) loops_.back().productive++;
    }
    void loopEnd() {
        LoopFrame f = loops_.back();
        loops_.pop_back();
        stats_.maxProductiveIterations = std::max(stats_.maxProductiveIterations, f.productive);
        if (f.productive >= 2) {
            if (f.childMulti) stats_.nestedProductiveLoops = true;
            if (!loops_.empty()) loops_.back().childMulti = true;
        }
    }
    struct LoopGuard {
        Interpreter& in;
        explicit LoopGuard(Interpreter& i) : in(i) { in.loopBegin(); }
        ~LoopGuard() { in.loopEnd(); }
    };
    std::string output_;
    std::vector<TraceEntry> trace_;
    bool traceTruncated_ = false;
    size_t inputPos_ = 0;   // pozice ve standardním vstupu (std::cin)
};

// ================================================================ příkazy

Interpreter::Flow Interpreter::execBlock(const BlockStmt& b) {
    if (b.transparent) {   // auto [a, b] = …: proměnné uklidí okolní blok
        for (const auto& s : b.body) {
            Flow flow = exec(*s);
            if (flow != Flow::Normal) return flow;
        }
        return Flow::Normal;
    }
    if (prog_.unit->usesExceptions) return execBlockGuarded(b);   // úklid při odvíjení jen u programů s výjimkami
    Flow flow = Flow::Normal;
    for (const auto& s : b.body) {
        flow = exec(*s);
        if (flow != Flow::Normal) break;
    }
    releaseRange(b.firstSlot, b.endSlot);
    return flow;
}

Interpreter::Flow Interpreter::execSwitch(const SwitchStmt& s) {
    Value v = eval(*s.cond);
    const auto& body = s.body->body;
    size_t start = body.size();
    size_t defaultIdx = body.size();
    for (size_t i = 0; i < body.size(); ++i) {
        if (body[i]->kind != StmtKind::Case) continue;
        const auto& c = static_cast<const CaseStmt&>(*body[i]);
        if (!c.value) {
            defaultIdx = i;
            continue;
        }
        if (equal(v, c.constant)) {
            start = i;
            break;
        }
    }
    if (start == body.size()) start = defaultIdx;
    Flow flow = Flow::Normal;
    for (size_t i = start; i < body.size(); ++i) {
        flow = exec(*body[i]);
        if (flow != Flow::Normal) break;
    }
    releaseRange(s.body->firstSlot, s.body->endSlot);
    return flow == Flow::Break ? Flow::Normal : flow;
}

Value Interpreter::initialValue(const Declarator& d) {
    if (d.init) return evalInit(*d.init, d.type);
    if (d.hasCtorArgs) return construct(d.type, d.ctorArgs);
    // Globální objekty jsou nulované; u lokálních může skalární člen zůstat neinicializovaný.
    return freshObject(d.type, d.isGlobal, d.loc);
}

void Interpreter::execDecl(const DeclStmt& d, bool global) {
    for (const auto& dec : d.declarators) {
        tick(dec.loc);
        if (dec.isRef) {
            Address a = addressOf(*dec.init);
            if (global) globals_[static_cast<size_t>(dec.slot)] = a;
            else aliasSlot(dec.slot, a);
            continue;
        }
        // objekt s konstruktorem vzniká přímo na svém místě (this ukazuje na proměnnou)
        const CtorBinding* binding = nullptr;
        const std::vector<ExprPtr>* ctorArgs = nullptr;
        static const std::vector<ExprPtr> noArgs;
        if (dec.hasCtorArgs && dec.ctorBinding.ctor) { binding = &dec.ctorBinding; ctorArgs = &dec.ctorArgs; }
        else if (dec.init && dec.init->kind == ExprKind::InitList &&
                 static_cast<const InitListExpr&>(*dec.init).ctorBinding.ctor) {
            const auto& list = static_cast<const InitListExpr&>(*dec.init);
            binding = &list.ctorBinding;
            ctorArgs = &list.elements;
        }
        bool defaultCtor = !binding && !dec.init && (!dec.hasCtorArgs || dec.ctorArgs.empty()) && hasRunnableDefault(dec.type);
        if (binding || defaultCtor) {
            Address a;
            if (global) a = globals_[static_cast<size_t>(dec.slot)] = memory_.allocate(initializeValue(dec.type, false), false, dec.loc);
            else {
                declareSlot(dec.slot, initializeValue(dec.type, false), dec.loc);
                a = frame().slots[static_cast<size_t>(dec.slot)];
            }
            if (binding) runCtorAt(a, dec.type, *ctorArgs, *binding, dec.loc);
            else defaultConstructAt(a, dec.type, dec.loc);
            (void)noArgs;
            record(dec.loc, dec.name, dec.type, load(a, dec.loc), true);
            continue;
        }
        if (dec.type && dec.type->kind == Type::Kind::Function && dec.init) {
            // std::function f = [&f](…){…}: proměnná existuje (a má adresu) už během inicializace
            Address a;
            if (global) a = globals_[static_cast<size_t>(dec.slot)] = memory_.allocate(Value::function(-1), false, dec.loc);
            else {
                declareSlot(dec.slot, Value::function(-1), dec.loc);
                a = frame().slots[static_cast<size_t>(dec.slot)];
            }
            Value v = initialValue(dec);
            record(dec.loc, dec.name, dec.type, v, true);
            store(a, std::move(v), dec.loc);
            continue;
        }
        Value v = initialValue(dec);
        record(dec.loc, dec.name, dec.type, v, true);
        if (global) globals_[static_cast<size_t>(dec.slot)] = memory_.allocate(std::move(v), false, dec.loc);
        else declareSlot(dec.slot, std::move(v), dec.loc);
    }
}

Interpreter::Flow Interpreter::exec(const Stmt& s) {
    if (s.kind != StmtKind::Block && s.kind != StmtKind::Case && s.kind != StmtKind::Empty) {
        tick(s.loc);
        recordStatement(s.loc);
    }
    switch (s.kind) {
    case StmtKind::Block: return execBlock(static_cast<const BlockStmt&>(s));
    case StmtKind::Try: return execTry(static_cast<const TryStmt&>(s));
    case StmtKind::Expr: {
        const Expr& ex = *static_cast<const ExprStmt&>(s).expr;
        Value discarded = eval(ex);
        // nepoužitý dočasný objekt (make(); S(1);) zanikne na konci příkazu
        bool temporary = ex.kind == ExprKind::BraceInit;
        if (ex.kind == ExprKind::Call) {
            const auto& c = static_cast<const CallExpr&>(ex);
            temporary = c.target == CallTarget::Construct ||
                        ((c.target == CallTarget::User || c.target == CallTarget::UserMethod) && c.function && !c.function->returnsRef);
        }
        if (lifecycle_ && temporary && discarded.kind() == Value::Kind::Aggregate) destroyValue(std::move(discarded), s.loc);
        if (!tokens_.empty()) consumeTokens(frames_.size());
        return Flow::Normal;
    }
    case StmtKind::Decl:
        execDecl(static_cast<const DeclStmt&>(s), false);
        if (!tokens_.empty()) consumeTokens(frames_.size());
        return Flow::Normal;
    case StmtKind::Empty:
    case StmtKind::Case: return Flow::Normal;
    case StmtKind::Return: {
        const auto& r = static_cast<const ReturnStmt&>(s);
        if (frame().fn && frame().fn->returnsRef && r.value) {
            frame().returnRef = addressOf(*r.value);
            return Flow::Return;
        }
        frame().returnValue = r.value ? eval(*r.value) : Value();
        if (lifecycle_ && r.value && r.value->kind == ExprKind::Name) {
            // return lokální_objekt; – objekt se stane návratovou hodnotou (NRVO), lokální kopie se nezničí
            const auto& n = static_cast<const NameExpr&>(*r.value);
            if (n.resolved == NameKind::Local && !n.isRefSlot && recordOf(frame().returnValue))
                frame().owned[static_cast<size_t>(n.slot)] = frame().owned[static_cast<size_t>(n.slot)] ? 2 : 0;
        }
        // vrácený chytrý ukazatel musí přežít úklid lokálních proměnných (žeton pro volajícího)
        addToken(frame().returnValue, frames_.size() - 1);
        return Flow::Return;
    }
    case StmtKind::Break: return Flow::Break;
    case StmtKind::Continue: return Flow::Continue;
    case StmtKind::If: {
        const auto& i = static_cast<const IfStmt&>(s);
        if (evalCondition(*i.cond, s.loc, "if")) return exec(*i.then);
        if (i.otherwise) return exec(*i.otherwise);
        return Flow::Normal;
    }
    case StmtKind::Switch: return execSwitch(static_cast<const SwitchStmt&>(s));
    case StmtKind::While: {
        const auto& w = static_cast<const WhileStmt&>(s);
        LoopGuard guard(*this);
        while (evalCondition(*w.cond, s.loc, "while")) {
            int before = stats_.actions;
            Flow f = exec(*w.body);
            iterEnd(before);
            if (f == Flow::Break) break;
            if (f == Flow::Return) return f;
            tick(s.loc);
            recordStatement(s.loc);
        }
        return Flow::Normal;
    }
    case StmtKind::DoWhile: {
        const auto& w = static_cast<const WhileStmt&>(s);
        LoopGuard guard(*this);
        do {
            int before = stats_.actions;
            Flow f = exec(*w.body);
            iterEnd(before);
            if (f == Flow::Break) break;
            if (f == Flow::Return) return f;
            tick(s.loc);
            recordStatement(s.loc);
        } while (evalCondition(*w.cond, w.cond->loc, "do"));
        return Flow::Normal;
    }
    case StmtKind::For: {
        const auto& f = static_cast<const ForStmt&>(s);
        Flow result = Flow::Normal;
        if (f.init) exec(*f.init);
        LoopGuard guard(*this);
        while (!f.cond || evalCondition(*f.cond, s.loc, "for")) {
            int before = stats_.actions;
            Flow fl = exec(*f.body);
            iterEnd(before);
            if (fl == Flow::Break) break;
            if (fl == Flow::Return) {
                result = fl;
                break;
            }
            if (f.step) eval(*f.step);
            tick(s.loc);
            recordStatement(s.loc);
        }
        releaseRange(f.firstSlot, f.endSlot);
        return result;
    }
    case StmtKind::RangeFor: return execRangeFor(static_cast<const RangeForStmt&>(s));
    }
    return Flow::Normal;
}

// ================================================================ výrazy

Value Interpreter::evalInit(const Expr& e, const TypeRef& target) {
    if (e.kind == ExprKind::InitList) return evalInitList(static_cast<const InitListExpr&>(e), target);
    if (lifecycle_ && target && e.type == target && !e.convertCtor) {
        // kopie / přesun objektu s vlastním kopírovacím či přesouvacím konstruktorem (i uvnitř vectoru)
        TypeRef inner = target;
        while (inner && (inner->kind == Type::Kind::Vector || inner->kind == Type::Kind::Array)) inner = inner->elem;
        if (inner && inner->kind == Type::Kind::Struct && !inner->structInfo->builtin && inner->structInfo->needsCopyCall) {
            bool isMove = e.kind == ExprKind::Call && static_cast<const CallExpr&>(e).target == CallTarget::Move;
            if (isMove) return copyFrom(addressOf(*static_cast<const CallExpr&>(e).args[0]), target, e.loc, true);
            if (e.lvalue) return copyFrom(addressOf(e), target, e.loc, false);
        }
    }
    return convertValue(eval(e), target);
}

Value Interpreter::evalInitList(const InitListExpr& list, const TypeRef& target) {
    tick(list.loc);
    if (target->kind == Type::Kind::Struct) return construct(target, list.elements, &list.ctorBinding);
    if (target->kind == Type::Kind::Array) {
        Value v = defaultValue(target);   // zbytek pole se doplní nulami (agregátní inicializace C++)
        for (size_t i = 0; i < list.elements.size(); ++i)
            v.elements()[i] = evalInit(*list.elements[i], target->elem);
        if (needsRuntimeInit(target->elem))
            for (size_t i = list.elements.size(); i < v.elements().size(); ++i)
                v.elements()[i] = freshObject(target->elem, true, list.loc);
        return v;
    }
    if (target->kind == Type::Kind::Vector) {
        std::vector<Value> elems;
        for (const auto& el : list.elements) elems.push_back(evalInit(*el, target->elem));
        return Value::aggregate(target->name, std::move(elems));
    }
    if (list.elements.empty()) return defaultValue(target);
    return evalInit(*list.elements[0], target);
}

Address Interpreter::addressOf(const Expr& e) {
    switch (e.kind) {
    case ExprKind::Name: {
        const auto& n = static_cast<const NameExpr&>(e);
        if (n.resolved == NameKind::Global) return globals_[static_cast<size_t>(n.slot)];
        if (n.resolved == NameKind::Field) {
            Address member = frame().self;
            member.path.push_back(n.slot);
            return member;
        }
        return frame().slots[static_cast<size_t>(n.slot)];
    }
    case ExprKind::Member: {
        const auto& m = static_cast<const MemberExpr&>(e);
        Address a;
        if (m.arrow) {
            Value p = eval(*m.object);
            a = p.address();
            memory_.resolve(a, m.loc);   // ověří nullptr / dangling
        } else {
            a = addressOf(*m.object);
        }
        a.path.push_back(m.fieldIndex);
        return a;
    }
    case ExprKind::Unary:
    case ExprKind::Postfix: {
        const auto& u = static_cast<const UnaryExpr&>(e);
        if (u.opBinding.fn && u.opBinding.fn->returnsRef) {
            callOperator(u.opBinding, {u.operand.get()}, u.loc);
            return lastRefReturn_;
        }
        if (u.opBinding.fn) break;
        if (u.op == Op::Deref) {
            Value p = eval(*u.operand);
            memory_.resolve(p.address(), u.loc);
            return p.address();
        }
        evalUnary(u);   // ++x / --x
        return addressOf(*u.operand);
    }
    case ExprKind::Assign: {
        const auto& a = static_cast<const AssignExpr&>(e);
        evalAssign(a);
        return addressOf(*a.target);
    }
    case ExprKind::Conditional: {
        const auto& c = static_cast<const ConditionalExpr&>(e);
        return eval(*c.cond).asBool() ? addressOf(*c.then) : addressOf(*c.otherwise);
    }
    case ExprKind::Call: {
        const auto& c = static_cast<const CallExpr&>(e);
        if (c.function && c.function->returnsRef) return callForReference(c);
        if (c.target == CallTarget::Move) return addressOf(*c.args[0]);   // std::move(x) – x jako xvalue
        break;
    }
    case ExprKind::Index: {
        const auto& ix = static_cast<const IndexExpr&>(e);
        if (ix.opBinding.fn && ix.opBinding.fn->returnsRef) {
            callOperator(ix.opBinding, {ix.object.get(), ix.index.get()}, ix.loc);
            return lastRefReturn_;
        }
        if (ix.opBinding.fn) break;
        return indexAddress(ix);
    }
    case ExprKind::Binary: {
        const auto& b = static_cast<const BinaryExpr&>(e);
        if (b.opBinding.fn && b.opBinding.fn->returnsRef) {
            callOperator(b.opBinding, {b.lhs.get(), b.rhs.get()}, b.loc);
            return lastRefReturn_;
        }
        break;
    }
    default: break;
    }
    // Dočasná hodnota (např. const int& x = 5) – uloží se do nového bloku.
    return memory_.allocate(eval(e), false, e.loc);
}

Value Interpreter::eval(const Expr& e) {
    if (e.convertCtor) return convertByCtor(e);
    if (e.convertOp) return convertByOp(e);   // if (opt): explicit operator bool
    return evalNoConvert(e);
}

// S s = 3; – hodnota výrazu se předá konvertujícímu konstruktoru dočasného objektu
Value Interpreter::convertByCtor(const Expr& e) {
    const FunctionDecl& ctor = *e.convertCtor;
    Value raw = evalNoConvert(e);
    std::vector<Value> values(ctor.params.size());
    std::vector<Address> refs(ctor.params.size());
    values[0] = convertValue(raw, ctor.params[0].type);
    for (size_t i = 1; i < ctor.params.size(); ++i) values[i] = evalInit(*ctor.params[i].defaultValue, ctor.params[i].type);
    Address a = memory_.allocate(initializeValue(e.convertTo, false), false, e.loc);
    callUser(ctor, std::move(values), std::move(refs), e.loc, &a);
    return takeTemporary(a, e.loc);
}

Value Interpreter::evalNoConvert(const Expr& e) {
    tick(e.loc);
    if (e.decay) {   // pole → ukazatel na první prvek
        Address a = addressOf(e);
        a.path.push_back(0);
        return Value::pointer(a, e.type->elem->name);
    }
    // Rekurzivní volání neponechává na nativním zásobníku dočasné hodnoty
    // větví pro ostatní výrazy a nativní funkce.
    if (e.kind != ExprKind::Call) return evalValue(e);
    const auto& call = static_cast<const CallExpr&>(e);
    if (call.function && call.function->returnsRef &&
        (call.target == CallTarget::User || call.target == CallTarget::UserMethod)) {
        Address a = callForReference(call);
        return load(a, call.loc);
    }
    if (call.target == CallTarget::User) return invokeUser(call);
    if (call.target == CallTarget::UserMethod) return evalUserMethod(call);
    return evalCall(call);
}

// Přetížený operátor: členský (objekt = první operand) nebo volná funkce. Operátor vracející referenci
// nechá adresu v lastRefReturn_ (volající si hodnotu načte, nebo ji použije jako lvalue).
Value Interpreter::callOperator(const OperatorBinding& ob, const std::vector<const Expr*>& operands, SourceLoc loc) {
    const FunctionDecl& fn = *ob.fn;
    std::vector<Value> values(fn.params.size());
    std::vector<Address> refs(fn.params.size());
    size_t first = ob.member ? 1 : 0;
    for (size_t i = 0; i < fn.params.size(); ++i) {
        size_t opIdx = i + first;
        if (ob.postfix && opIdx >= operands.size()) { values[i] = Value::fromInt(0); continue; }   // a++ → operator++(int)
        const Expr& arg = *operands[opIdx];
        if (i < ob.byRef.size() && ob.byRef[i]) refs[i] = addressOf(arg);
        else values[i] = evalInit(arg, fn.params[i].type);
    }
    if (!ob.member) return callUser(fn, std::move(values), std::move(refs), loc, nullptr);
    const Expr& obj = *operands[0];
    if (obj.lvalue) {
        Address self = addressOf(obj);
        const FunctionDecl* target = fn.isVirtual ? finalOverrider(fn, self, loc) : &fn;
        return callUser(*target, std::move(values), std::move(refs), loc, &self);
    }
    // dočasný objekt (a + b + c): žije jen po dobu volání
    Address self = memory_.allocate(eval(obj), false, loc);
    Value r = callUser(fn, std::move(values), std::move(refs), loc, &self);
    destroyAt(self, loc);
    Value gone = memory_.resolve(self, loc);
    memory_.release(self.block);
    releaseValue(gone);
    return r;
}

// Volání funkce, která vrací referenci: výsledkem je adresa (lvalue).
Address Interpreter::callForReference(const CallExpr& call) {
    if (call.target == CallTarget::User) invokeUser(call);
    else evalUserMethod(call);
    return lastRefReturn_;
}

Value Interpreter::evalValue(const Expr& e) {
    switch (e.kind) {
    case ExprKind::IntLit:
    case ExprKind::DoubleLit:
    case ExprKind::BoolLit:
    case ExprKind::CharLit:
    case ExprKind::StringLit: return static_cast<const LiteralExpr&>(e).value;
    case ExprKind::Nullptr: return Value::null();
    case ExprKind::Sizeof: return Value::fromInt(static_cast<const SizeofExpr&>(e).bytes);
    case ExprKind::Lambda: return evalLambda(static_cast<const LambdaExpr&>(e));
    case ExprKind::Throw: evalThrow(static_cast<const ThrowExpr&>(e));
    case ExprKind::This: return Value::pointer(frame().self, e.type->elem->name);
    case ExprKind::Name: {
        const auto& n = static_cast<const NameExpr&>(e);
        if (n.resolved == NameKind::Constant) return n.constant;
        return load(addressOf(n), n.loc);
    }
    case ExprKind::Unary:
    case ExprKind::Postfix: return evalUnary(static_cast<const UnaryExpr&>(e));
    case ExprKind::Binary: return evalBinary(static_cast<const BinaryExpr&>(e));
    case ExprKind::Assign: return evalAssign(static_cast<const AssignExpr&>(e));
    case ExprKind::Conditional: {
        const auto& c = static_cast<const ConditionalExpr&>(e);
        Value v = eval(*c.cond).asBool() ? eval(*c.then) : eval(*c.otherwise);
        return convertValue(v, e.type);
    }
    case ExprKind::Member: {
        const auto& m = static_cast<const MemberExpr&>(e);
        if (m.lvalue) return load(addressOf(m), m.loc);
        Value obj = eval(*m.object);
        const Value& field = obj.elements().at(static_cast<size_t>(m.fieldIndex));
        if (field.isVoid()) failUninitialized(m.loc);
        return field;
    }
    case ExprKind::Cast: {
        const auto& c = static_cast<const CastExpr&>(e);
        return convertValue(eval(*c.operand), e.type);
    }
    case ExprKind::BraceInit: {
        const auto& b = static_cast<const BraceInitExpr&>(e);
        if (b.listInit) return evalInitList(static_cast<const InitListExpr&>(*b.listInit), e.type);
        return construct(e.type, b.args, &b.ctorBinding);
    }
    case ExprKind::New: return evalNew(static_cast<const NewExpr&>(e));
    case ExprKind::Delete: evalDelete(static_cast<const DeleteExpr&>(e)); return {};
    case ExprKind::InitList: return evalInit(e, e.type);
    case ExprKind::Index: return evalIndex(static_cast<const IndexExpr&>(e));
    default:
        fail(RuntimeErrorKind::InvalidProgram, e.loc, {"nepodporovaný výraz", "unsupported expression"});
    }
}

Value Interpreter::evalIndex(const IndexExpr& ix) {
    if (ix.opBinding.fn) {
        Value r = callOperator(ix.opBinding, {ix.object.get(), ix.index.get()}, ix.loc);
        return ix.opBinding.fn->returnsRef ? load(lastRefReturn_, ix.loc) : r;
    }
    if (ix.object->type && ix.object->type->kind == Type::Kind::Pointer) return load(indexAddress(ix), ix.loc);
    if (ix.object->type && ix.object->type->kind == Type::Kind::String) {
        Value s = eval(*ix.object);
        std::int64_t idx = eval(*ix.index).asInt64();
        // C++11: s[s.size()] je platné čtení a vrátí '\0' (zápis jiného znaku tam je UB – viz evalAssign).
        if (idx < 0 || static_cast<std::uint64_t>(idx) > s.asString().size()) failIndex(ix.loc, idx, s.asString().size(), " (řetězec)");
        if (static_cast<std::uint64_t>(idx) == s.asString().size()) return Value::fromChar('\0');
        return Value::fromChar(s.asString()[static_cast<size_t>(idx)]);
    }
    if (!ix.object->lvalue) {   // dočasný kontejner (např. návratová hodnota funkce)
        Value c = eval(*ix.object);
        std::int64_t idx = eval(*ix.index).asInt64();
        if (idx < 0 || static_cast<std::uint64_t>(idx) >= c.elements().size()) failIndex(ix.loc, idx, c.elements().size(), "");
        return c.elements()[static_cast<size_t>(idx)];
    }
    return load(indexAddress(ix), ix.loc);
}

Value Interpreter::evalUnary(const UnaryExpr& u) {
    if (u.opBinding.fn) {
        Value r = callOperator(u.opBinding, {u.operand.get()}, u.loc);
        return u.opBinding.fn->returnsRef ? load(lastRefReturn_, u.loc) : r;
    }
    switch (u.op) {
    case Op::Neg: {
        Value v = eval(*u.operand);
        if (v.kind() == Value::Kind::Double) return Value::fromDouble(-v.asDouble());
        if (v.kind() == Value::Kind::Aggregate)
            return Value::vec2(-v.elements()[0].asDouble(), -v.elements()[1].asDouble());
        if (v.kind() == Value::Kind::UInt) return fromU(0ull - v.asUInt());
        if (v.kind() == Value::Kind::Int64) return Value::fromInt64(sub64(0, v.asInt64(), u.loc));
        return checkedInt(-static_cast<std::int64_t>(v.asInt()), u.loc);
    }
    case Op::Plus: {
        Value v = eval(*u.operand);
        if (v.kind() == Value::Kind::Double || v.kind() == Value::Kind::Int64 || v.kind() == Value::Kind::UInt) return v;
        return Value::fromInt(v.asInt());
    }
    case Op::Not: return Value::fromBool(!eval(*u.operand).asBool());
    case Op::BitNot: {
        Value v = eval(*u.operand);
        if (v.kind() == Value::Kind::Int64) return Value::fromInt64(~v.asInt64());
        if (v.kind() == Value::Kind::UInt) return Value::fromUInt(~v.asUInt());
        return Value::fromInt(~v.asInt());
    }
    case Op::PreInc:
    case Op::PreDec:
    case Op::PostInc:
    case Op::PostDec: {
        Address a = addressOf(*u.operand);
        Value& slot = memory_.resolve(a, u.loc);
        if (slot.isVoid()) failUninitialized(u.loc);
        Value old = slot;
        int delta = (u.op == Op::PreInc || u.op == Op::PostInc) ? 1 : -1;
        switch (old.kind()) {
        case Value::Kind::Double: slot = Value::fromDouble(old.asDouble() + delta); break;
        case Value::Kind::Char: slot = Value::fromChar(static_cast<char>(old.asInt() + delta)); break;
        case Value::Kind::Pointer: {
            Address p = old.address();
            if (p.path.empty()) p.path.push_back(0);
            p.path.back() += delta;
            slot = Value::pointer(p, old.typeName());
            break;
        }
        case Value::Kind::UInt: slot = fromU(static_cast<std::uint64_t>(old.asUInt()) + static_cast<std::uint64_t>(static_cast<std::int64_t>(delta))); break;
        case Value::Kind::Int64: slot = Value::fromInt64(add64(old.asInt64(), delta, u.loc)); break;
        default: slot = checkedInt(static_cast<std::int64_t>(old.asInt()) + delta, u.loc); break;
        }
        Value now = slot;
        record(u.loc, traceName(*u.operand), u.operand->type, now, false);
        return (u.op == Op::PostInc || u.op == Op::PostDec) ? old : now;
    }
    case Op::Deref: {
        Value p = eval(*u.operand);
        if (p.kind() == Value::Kind::Object) {
            if (p.handle() == 0)
                fail(RuntimeErrorKind::Segfault, u.loc, {"Segfault! Dereference nullptr", "Segfault! Dereferencing nullptr"});
            return p;
        }
        return load(p.address(), u.loc);
    }
    case Op::AddressOf: return Value::pointer(addressOf(*u.operand), u.operand->type->name);
    default: break;
    }
    fail(RuntimeErrorKind::InvalidProgram, u.loc, {"neznámý operátor", "unknown operator"});
}

bool Interpreter::equal(const Value& l, const Value& r) const {
    using K = Value::Kind;
    // herní ukazatel (Enemy*) vs. nullptr
    if (l.kind() == K::Object && r.kind() == K::Pointer) return r.address().isNull() && l.handle() == 0;
    if (r.kind() == K::Object && l.kind() == K::Pointer) return l.address().isNull() && r.handle() == 0;
    if (l.kind() == K::Object && r.kind() == K::Object) return l.handle() == r.handle();
    if ((l.kind() == K::Enum && r.isNumeric()) || (r.kind() == K::Enum && l.isNumeric()))   // starý enum vs. číslo
        return l.asInt64() == r.asInt64();
    if (l.isNumeric() && r.isNumeric()) {
        if (l.kind() == K::Double || r.kind() == K::Double) return l.asDouble() == r.asDouble();
        if (l.kind() == K::Int64 || r.kind() == K::Int64) return l.asInt64() == r.asInt64();
        return l.asInt() == r.asInt();
    }
    return l == r;
}

Value Interpreter::arith(Op op, const Value& l, const Value& r, SourceLoc loc) {
    using K = Value::Kind;
    // Vec2
    if (l.kind() == K::Aggregate || r.kind() == K::Aggregate) {
        if (op == Op::Eq) return Value::fromBool(equal(l, r));
        if (op == Op::Ne) return Value::fromBool(!equal(l, r));
        if (l.kind() == K::Aggregate && r.kind() == K::Aggregate) {
            double x = l.elements()[0].asDouble(), y = l.elements()[1].asDouble();
            double ox = r.elements()[0].asDouble(), oy = r.elements()[1].asDouble();
            return op == Op::Add ? Value::vec2(x + ox, y + oy) : Value::vec2(x - ox, y - oy);
        }
        const Value& vec = l.kind() == K::Aggregate ? l : r;
        double s = (l.kind() == K::Aggregate ? r : l).asDouble();
        double x = vec.elements()[0].asDouble(), y = vec.elements()[1].asDouble();
        if (op == Op::Div) {
            return Value::vec2(x / s, y / s);
        }
        return Value::vec2(x * s, y * s);
    }
    // řetězce
    if (l.kind() == K::String || r.kind() == K::String) {
        const std::string& a = l.asString();
        std::string b = r.kind() == K::Char ? std::string(1, r.asChar()) : r.asString();
        switch (op) {
        case Op::Add: return Value::fromString(a + b);
        case Op::Eq: return Value::fromBool(a == b);
        case Op::Ne: return Value::fromBool(a != b);
        case Op::Lt: return Value::fromBool(a < b);
        case Op::Gt: return Value::fromBool(a > b);
        case Op::Le: return Value::fromBool(a <= b);
        case Op::Ge: return Value::fromBool(a >= b);
        default: break;
        }
    }
    if (op == Op::Eq) return Value::fromBool(equal(l, r));
    if (op == Op::Ne) return Value::fromBool(!equal(l, r));
    // ukazatele
    if (l.kind() == K::Pointer) {
        if (r.kind() == K::Pointer) {
            int a = l.address().path.empty() ? 0 : l.address().path.back();
            int b = r.address().path.empty() ? 0 : r.address().path.back();
            switch (op) {
            case Op::Sub: return Value::fromInt(a - b);
            case Op::Lt: return Value::fromBool(a < b);
            case Op::Gt: return Value::fromBool(a > b);
            case Op::Le: return Value::fromBool(a <= b);
            case Op::Ge: return Value::fromBool(a >= b);
            default: break;
            }
        }
        Address p = l.address();
        if (p.path.empty()) p.path.push_back(0);
        p.path.back() += (op == Op::Add ? r.asInt() : -r.asInt());
        return Value::pointer(p, l.typeName());
    }
    if (l.kind() == K::Enum || r.kind() == K::Enum) {
        int a = l.enumOrdinal(), b = r.enumOrdinal();
        switch (op) {
        case Op::Lt: return Value::fromBool(a < b);
        case Op::Gt: return Value::fromBool(a > b);
        case Op::Le: return Value::fromBool(a <= b);
        case Op::Ge: return Value::fromBool(a >= b);
        default: break;
        }
    }
    bool isDouble = l.kind() == K::Double || r.kind() == K::Double;
    if (isDouble) {
        double a = l.asDouble(), b = r.asDouble();
        switch (op) {
        case Op::Add: return Value::fromDouble(a + b);
        case Op::Sub: return Value::fromDouble(a - b);
        case Op::Mul: return Value::fromDouble(a * b);
        case Op::Div: return Value::fromDouble(a / b);
        case Op::Lt: return Value::fromBool(a < b);
        case Op::Gt: return Value::fromBool(a > b);
        case Op::Le: return Value::fromBool(a <= b);
        case Op::Ge: return Value::fromBool(a >= b);
        default: break;
        }
    }
    auto divZero = [&]() {
        fail(RuntimeErrorKind::DivisionByZero, loc, {"dělení nulou", "division by zero"},
             {"Celé číslo nejde dělit nulou – zkontroluj dělitele před dělením.",
              "An integer cannot be divided by zero – check the divisor first."});
    };
    if (l.kind() == K::Int64 || r.kind() == K::Int64) {
        // long long (unsigned int se do něj vejde celý → výsledek je long long, jako v C++)
        std::int64_t a = l.asInt64(), b = r.asInt64();
        switch (op) {
        case Op::Add: return Value::fromInt64(add64(a, b, loc));
        case Op::Sub: return Value::fromInt64(sub64(a, b, loc));
        case Op::Mul: return Value::fromInt64(mul64(a, b, loc));
        case Op::Div:
            if (b == 0) divZero();
            if (a == kMin64 && b == -1) failOverflow64(loc);
            return Value::fromInt64(a / b);
        case Op::Mod:
            if (b == 0) divZero();
            if (a == kMin64 && b == -1) failOverflow64(loc);
            return Value::fromInt64(a % b);
        case Op::BitAnd: return Value::fromInt64(a & b);
        case Op::BitOr: return Value::fromInt64(a | b);
        case Op::BitXor: return Value::fromInt64(a ^ b);
        case Op::Shl: return Value::fromInt64(static_cast<std::int64_t>(static_cast<std::uint64_t>(a) << (b & 63)));
        case Op::Shr: return Value::fromInt64(a >> (b & 63));
        case Op::Lt: return Value::fromBool(a < b);
        case Op::Gt: return Value::fromBool(a > b);
        case Op::Le: return Value::fromBool(a <= b);
        case Op::Ge: return Value::fromBool(a >= b);
        default: break;
        }
    }
    if (l.kind() == K::UInt || r.kind() == K::UInt) {
        // unsigned: aritmetika modulo 2^32 (podle definice C++)
        std::uint64_t ua = l.asUInt(), ub = r.asUInt();
        switch (op) {
        case Op::Add: return fromU(ua + ub);
        case Op::Sub: return fromU(ua - ub);
        case Op::Mul: return fromU(ua * ub);
        case Op::Div:
            if (ub == 0) divZero();
            return fromU(ua / ub);
        case Op::Mod:
            if (ub == 0) divZero();
            return fromU(ua % ub);
        case Op::BitAnd: return fromU(ua & ub);
        case Op::BitOr: return fromU(ua | ub);
        case Op::BitXor: return fromU(ua ^ ub);
        case Op::Shl: return fromU(ua << (ub & 31));
        case Op::Shr: return fromU(ua >> (ub & 31));
        case Op::Lt: return Value::fromBool(ua < ub);
        case Op::Gt: return Value::fromBool(ua > ub);
        case Op::Le: return Value::fromBool(ua <= ub);
        case Op::Ge: return Value::fromBool(ua >= ub);
        default: break;
        }
    }
    std::int64_t a = l.asInt(), b = r.asInt();
    switch (op) {
    case Op::Add: return checkedInt(a + b, loc);
    case Op::Sub: return checkedInt(a - b, loc);
    case Op::Mul: return checkedInt(a * b, loc);
    case Op::Div:
        if (b == 0) divZero();
        return checkedInt(a / b, loc);
    case Op::Mod:
        if (b == 0) divZero();
        return Value::fromInt(wrapInt(a % b));
    case Op::BitAnd: return Value::fromInt(wrapInt(a & b));
    case Op::BitOr: return Value::fromInt(wrapInt(a | b));
    case Op::BitXor: return Value::fromInt(wrapInt(a ^ b));
    case Op::Shl: return checkedInt(a * (std::int64_t{1} << (b & 31)), loc);
    case Op::Shr: return Value::fromInt(wrapInt(a >> (b & 31)));
    case Op::Lt: return Value::fromBool(a < b);
    case Op::Gt: return Value::fromBool(a > b);
    case Op::Le: return Value::fromBool(a <= b);
    case Op::Ge: return Value::fromBool(a >= b);
    default: break;
    }
    fail(RuntimeErrorKind::InvalidProgram, loc, {"neznámý operátor", "unknown operator"});
}

// std::cout << x  /  std::cin >> x  (M7a)
Value Interpreter::evalStream(const BinaryExpr& b) {
    Value stream = eval(*b.lhs);
    if (b.op == Op::Shl) {
        if (b.rhs->type && b.rhs->type->name == "std::endl") {
            output_ += "\n";
            return stream;
        }
        Value v = eval(*b.rhs);
        switch (v.kind()) {
        case Value::Kind::Bool: output_ += v.asBool() ? "1" : "0"; break;   // jako C++ (print vypisuje true/false)
        case Value::Kind::Enum: output_ += std::to_string(v.enumOrdinal()); break;   // starý enum: číslo
        default: output_ += v.toString(); break;
        }
        return stream;
    }
    // cin >> proměnná: čte slovo oddělené bílými znaky; když vstup dojde, uloží 0 (C++11 failbit)
    Address a = addressOf(*b.rhs);
    while (inputPos_ < limits_.input.size() && std::isspace(static_cast<unsigned char>(limits_.input[inputPos_]))) ++inputPos_;
    const TypeRef& t = b.rhs->type;
    std::string word;
    if (t->kind == Type::Kind::Char) {
        if (inputPos_ < limits_.input.size()) word = limits_.input.substr(inputPos_++, 1);
    } else {
        while (inputPos_ < limits_.input.size() && !std::isspace(static_cast<unsigned char>(limits_.input[inputPos_])))
            word += limits_.input[inputPos_++];
    }
    Value v;
    switch (t->kind) {
    case Type::Kind::String: v = Value::fromString(word); break;
    case Type::Kind::Char: v = Value::fromChar(word.empty() ? '\0' : word[0]); break;
    case Type::Kind::Double: v = Value::fromDouble(word.empty() ? 0.0 : std::strtod(word.c_str(), nullptr)); break;
    case Type::Kind::Bool: v = Value::fromBool(word == "1"); break;
    default: {
        long long n = word.empty() ? 0 : std::strtoll(word.c_str(), nullptr, 10);
        v = convertValue(Value::fromInt64(n), t);
        break;
    }
    }
    store(a, v, b.loc);
    record(b.loc, traceName(*b.rhs), t, v, false);
    return stream;
}

Value Interpreter::evalBinary(const BinaryExpr& b) {
    if (b.opBinding.fn) {
        Value r = callOperator(b.opBinding, {b.lhs.get(), b.rhs.get()}, b.loc);
        return b.opBinding.fn->returnsRef ? load(lastRefReturn_, b.loc) : r;
    }
    if (b.lhs->type && b.lhs->type->kind == Type::Kind::Stream) return evalStream(b);
    if (b.op == Op::And) return Value::fromBool(eval(*b.lhs).asBool() && eval(*b.rhs).asBool());
    if (b.op == Op::Or) return Value::fromBool(eval(*b.lhs).asBool() || eval(*b.rhs).asBool());
    Value l = eval(*b.lhs);
    Value r = eval(*b.rhs);
    return arith(b.op, l, r, b.loc);
}

// Přístup mimo pole/vektor je v C++ nedefinované chování – hra ho zastaví.
void Interpreter::failIndex(SourceLoc loc, std::int64_t idx, size_t size, const char* how) {
    fail(RuntimeErrorKind::Segfault, loc,
         {std::string("Segfault! Přístup mimo pole") + how + ": index " + std::to_string(idx) + ", velikost " + std::to_string(size) +
              " – nedefinované chování",
          std::string("Segfault! Out of bounds") + how + ": index " + std::to_string(idx) + ", size " + std::to_string(size) +
              " – undefined behaviour"},
         {"Platné indexy jsou 0 až velikost − 1. Poslední prvek je a[velikost − 1].",
          "Valid indices are 0 to size − 1."});
}

Address Interpreter::indexAddress(const IndexExpr& e) {
    if (e.object->type && e.object->type->kind == Type::Kind::Pointer) {   // p[i] == *(p + i)
        Value p = eval(*e.object);
        Address a = p.address();
        std::int64_t idx = eval(*e.index).asInt64();
        if (a.isNull()) memory_.resolve(a, e.loc);   // hláška o nullptr
        if (a.path.empty()) a.path.push_back(static_cast<int>(idx));
        else a.path.back() += static_cast<int>(idx);
        return a;
    }
    if (e.object->type && e.object->type->kind == Type::Kind::String)
        fail(RuntimeErrorKind::InvalidProgram, e.loc, {"na znak v řetězci jde jen číst nebo do něj přiřadit (s[i] = 'x')",
                                                       "a character in a string can only be read or assigned (s[i] = 'x')"});
    Address a = addressOf(*e.object);
    std::int64_t idx = eval(*e.index).asInt64();
    const Value& container = memory_.resolve(a, e.loc);
    size_t size = container.elements().size();
    if (idx < 0 || static_cast<std::uint64_t>(idx) >= size) failIndex(e.loc, idx, size, "");
    a.path.push_back(static_cast<int>(idx));
    return a;
}

Value Interpreter::evalAssign(const AssignExpr& a) {
    if (a.target->kind == ExprKind::Index) {
        const auto& ix = static_cast<const IndexExpr&>(*a.target);
        if (ix.object->type && ix.object->type->kind == Type::Kind::String && a.op == Op::Assign) {
            Value ch = evalInit(*a.value, a.target->type);
            Address sa = addressOf(*ix.object);
            std::int64_t idx = eval(*ix.index).asInt64();
            Value& str = memory_.resolve(sa, a.loc);
            if (idx < 0 || static_cast<std::uint64_t>(idx) >= str.asString().size()) failIndex(a.loc, idx, str.asString().size(), " (řetězec)");
            str.asString()[static_cast<size_t>(idx)] = ch.asChar();
            return ch;
        }
    }
    if (a.opFn) {   // uživatelský operator= / operator+= …
        Address self = addressOf(*a.target);
        std::vector<Value> values(1);
        std::vector<Address> refs(1);
        if (a.argByRef) refs[0] = addressOf(*a.value);
        else values[0] = evalInit(*a.value, a.opFn->params[0].type);
        callUser(*a.opFn, std::move(values), std::move(refs), a.loc, &self);
        return Value();
    }
    if (a.op == Op::Assign && a.recordAssign && lifecycle_) {   // implicitní přiřazení po členech
        Address dst = addressOf(*a.target);
        const Expr& src = *a.value;
        bool isMove = src.kind == ExprKind::Call && static_cast<const CallExpr&>(src).target == CallTarget::Move;
        if (src.lvalue || isMove) {
            Address sa = isMove ? addressOf(*static_cast<const CallExpr&>(src).args[0]) : addressOf(src);
            assignRecord(dst, sa, a.target->type, a.loc, isMove);
        } else {
            Address tmp = memory_.allocate(evalInit(src, a.target->type), false, a.loc);
            assignRecord(dst, tmp, a.target->type, a.loc, true);
            destroyAt(tmp, a.loc);
            Value gone = memory_.resolve(tmp, a.loc);
            memory_.release(tmp.block);
            releaseValue(gone);
        }
        return Value();
    }
    if (a.op == Op::Assign) {
        Value v = evalInit(*a.value, a.target->type);
        Address addr = addressOf(*a.target);
        store(addr, v, a.loc);
        record(a.loc, traceName(*a.target), a.target->type, v, false);
        return v;
    }
    Value r = eval(*a.value);
    Address addr = addressOf(*a.target);
    Value old = load(addr, a.loc);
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
    Value v = convertValue(arith(bin, old, r, a.loc), a.target->type);
    store(addr, v, a.loc);
    record(a.loc, traceName(*a.target), a.target->type, v, false);
    return v;
}

Value Interpreter::construct(const TypeRef& type, const std::vector<ExprPtr>& args, const CtorBinding* binding) {
    if (type->kind == Type::Kind::Struct && !type->structInfo->builtin && args.size() == 1 && args.front()->type == type)
        return evalInit(*args.front(), type);   // kopírovací / přesouvací konstruktor
    if ((binding && binding->ctor) || (args.empty() && hasRunnableDefault(type))) {
        // dočasný objekt s konstruktorem: vznikne v pomocném bloku a přesune se dál
        SourceLoc loc = args.empty() ? SourceLoc{} : args.front()->loc;
        Address a = memory_.allocate(initializeValue(type, false), false, loc);
        if (binding && binding->ctor) runCtorAt(a, type, args, *binding, loc);
        else defaultConstructAt(a, type, loc);
        return takeTemporary(a, loc);
    }
    if (type->kind == Type::Kind::Struct && type->structInfo->runtimeInit) {
        // agregát: zadané členy v pořadí, zbytek podle výchozích inicializátorů (nebo nula)
        SourceLoc loc = args.empty() ? SourceLoc{} : args.front()->loc;
        // agregátní inicializace objekt nenuluje: člen čtený dřív, než dostal hodnotu, je neinicializovaný
        Address a = memory_.allocate(initializeValue(type, false), false, loc);
        for (size_t i = 0; i < args.size(); ++i) {
            Address f = a;
            f.path.push_back(static_cast<int>(i));
            store(f, evalInit(*args[i], type->structInfo->fields[i].type), args[i]->loc);
        }
        runMemberInits(a, type, args.size(), loc, InitMode::Aggregate);
        return takeTemporary(a, loc);
    }
    Value v = defaultValue(type);
    if (type->kind == Type::Kind::Struct) {
        for (size_t i = 0; i < args.size(); ++i)
            v.elements()[i] = evalInit(*args[i], type->structInfo->fields[i].type);
        return v;
    }
    if (type->kind == Type::Kind::Vector) {
        int n = args.empty() ? 0 : eval(*args[0]).asInt();
        if (n < 0 || n > 100000)
            fail(RuntimeErrorKind::HeapLimit, args[0]->loc, {"neplatná velikost vektoru " + std::to_string(n), "invalid vector size " + std::to_string(n)});
        if (args.size() < 2 && needsRuntimeInit(type->elem)) {
            std::vector<Value> elems;
            for (int i = 0; i < n; ++i) elems.push_back(freshObject(type->elem, true, args[0]->loc));
            return Value::aggregate(type->name, std::move(elems));
        }
        Value fill = args.size() > 1 ? evalInit(*args[1], type->elem) : defaultValue(type->elem);
        return Value::aggregate(type->name, std::vector<Value>(static_cast<size_t>(n), fill));
    }
    if (!args.empty()) return evalInit(*args[0], type);
    return v;
}

Value Interpreter::freshObject(const TypeRef& type, bool valueInit, SourceLoc loc) {
    if (!needsRuntimeInit(type)) return initializeValue(type, valueInit);
    Address a = memory_.allocate(initializeValue(type, valueInit), false, loc);
    if (hasRunnableDefault(type)) defaultConstructAt(a, type, loc);
    else runMemberInits(a, type, 0, loc, valueInit ? InitMode::Value : InitMode::Default);
    return takeTemporary(a, loc);
}

// Výchozí inicializátory členů se vyhodnotí v kontextu objektu (this = obj), v pořadí deklarace.
// mode: Default (T x;) – členy bez inicializátoru zůstanou neinicializované, Value (T(), vector(n)) – objekt
// se nejdřív vynuluje, Aggregate (T{…}) – členy bez inicializátoru dostanou hodnotu z prázdného {}.
void Interpreter::runMemberInits(const Address& obj, const TypeRef& type, size_t firstField, SourceLoc loc, InitMode mode) {
    if (type->kind == Type::Kind::Array) {
        if (!needsRuntimeInit(type->elem)) {
            if (mode == InitMode::Aggregate) store(obj, initializeValue(type, true), loc);
            return;
        }
        for (int i = 0; i < type->arraySize; ++i) {
            Address e = obj;
            e.path.push_back(i);
            runMemberInits(e, type->elem, 0, loc, mode);
        }
        return;
    }
    if (type->kind != Type::Kind::Struct || !type->structInfo->runtimeInit) {
        if (mode == InitMode::Aggregate) store(obj, initializeValue(type, true), loc);
        return;
    }
    if (hasRunnableDefault(type)) {   // objekt s výchozím konstruktorem: postará se o členy sám
        store(obj, initializeValue(type, false), loc);
        defaultConstructAt(obj, type, loc);
        return;
    }
    const auto& fields = type->structInfo->fields;
    if (const StructInfo* base = type->structInfo->base; base && firstField < type->structInfo->baseFieldCount) {
        TypeRef bt = prog_.types.findNamed(base->name);
        if (hasRunnableDefault(bt)) defaultConstructAt(obj, bt, loc);
        else runMemberInits(obj, bt, firstField, loc, mode);
        firstField = type->structInfo->baseFieldCount;
    }
    // dokud člen nedostal hodnotu, je neinicializovaný (nebo nulový u hodnotové inicializace)
    for (size_t i = firstField; i < fields.size(); ++i) {
        const FieldInfo& f = fields[i];
        if (!f.initExpr && f.initialValue.isVoid()) continue;
        Address fa = obj;
        fa.path.push_back(static_cast<int>(i));
        store(fa, initializeValue(f.type, mode == InitMode::Value), loc);
    }
    for (size_t i = firstField; i < fields.size(); ++i) {
        const FieldInfo& f = fields[i];
        Address fa = obj;
        fa.path.push_back(static_cast<int>(i));
        if (!f.initExpr) {
            if (!f.initialValue.isVoid()) store(fa, f.initialValue, loc);
            else runMemberInits(fa, f.type, 0, loc, mode);
            continue;
        }
        evalMemberDefault(obj, f, fa);
    }
}

// Výchozí inicializátor členu (int y = x + 1;) se vyhodnotí ve vlastním rámci s this = obj.
void Interpreter::evalMemberDefault(const Address& obj, const FieldInfo& f, const Address& fa) {
    if (!f.initExpr) {
        if (!f.initialValue.isVoid()) store(fa, f.initialValue, SourceLoc{});
        return;
    }
    if (static_cast<int>(frames_.size()) >= limits_.maxDepth)
        fail(RuntimeErrorKind::DepthLimit, f.initExpr->loc,
             {"Přetečení zásobníku – inicializace členů se zacyklila", "Stack overflow – member initialization recursed too deep"});
    frames_.emplace_back();
    Frame& fr = frame();
    fr.fn = f.initFn;
    fr.self = obj;
    fr.slots.resize(static_cast<size_t>(f.initFn ? f.initFn->frameSize : 0));
    fr.owned.assign(fr.slots.size(), 0);
    Value v = evalInit(*f.initExpr, f.type);
    for (size_t k = 0; k < frame().slots.size(); ++k) releaseSlot(static_cast<int>(k));
    frames_.pop_back();
    store(fa, std::move(v), f.initExpr->loc);
}

// Zavolá vybraný konstruktor nad objektem na adrese self (argumenty se vyhodnotí v aktuálním rámci).
void Interpreter::runCtorAt(const Address& self, const TypeRef& type, const std::vector<ExprPtr>& args, const CtorBinding& b,
                            SourceLoc loc) {
    if (!b.ctor) {
        if (args.empty()) defaultConstructAt(self, type, loc);
        else store(self, construct(type, args), loc);
        return;
    }
    const FunctionDecl& fn = *b.ctor;
    std::vector<Value> values(fn.params.size());
    std::vector<Address> refs(fn.params.size());
    for (size_t i = 0; i < fn.params.size(); ++i) {
        const Param& p = fn.params[i];
        if (i >= args.size()) values[i] = evalInit(*p.defaultValue, p.type);
        else if (i < b.byRef.size() && b.byRef[i]) refs[i] = addressOf(*args[i]);
        else values[i] = evalInit(*args[i], p.type);
    }
    callUser(fn, std::move(values), std::move(refs), loc, &self);
}

// T x; / prvek vector<T>(n): výchozí konstruktor (nebo implicitní výchozí inicializace členů).
void Interpreter::defaultConstructAt(const Address& self, const TypeRef& type, SourceLoc loc) {
    if (type->kind == Type::Kind::Array) {
        for (int i = 0; i < type->arraySize; ++i) {
            Address e = self;
            e.path.push_back(i);
            defaultConstructAt(e, type->elem, loc);
        }
        return;
    }
    if (type->kind != Type::Kind::Struct) return;
    const StructInfo& s = *type->structInfo;
    if (s.defaultCtor && !s.defaultCtor->isDefaulted) {
        static const std::vector<ExprPtr> none;
        CtorBinding b;
        b.ctor = s.defaultCtor;
        runCtorAt(self, type, none, b, loc);
        return;
    }
    if (s.runtimeInit) runMemberInits(self, type, 0, loc, InitMode::Default);
}

// Před tělem konstruktoru: delegace, nebo členy v pořadí deklarace (seznam → výchozí hodnota → výchozí inicializace).
void Interpreter::initMembers(const FunctionDecl& ctor) {
    const Address self = frame().self;
    if (!ctor.memberInits.empty() && ctor.memberInits.front().isDelegate) {
        const auto& mi = ctor.memberInits.front();
        TypeRef type = mi.ctorBinding.ctor ? nullptr : nullptr;
        (void)type;
        CtorBinding b = mi.ctorBinding;
        const FunctionDecl& target = *b.ctor;
        std::vector<Value> values(target.params.size());
        std::vector<Address> refs(target.params.size());
        for (size_t i = 0; i < target.params.size(); ++i) {
            const Param& p = target.params[i];
            if (i >= mi.args.size()) values[i] = evalInit(*p.defaultValue, p.type);
            else if (i < b.byRef.size() && b.byRef[i]) refs[i] = addressOf(*mi.args[i]);
            else values[i] = evalInit(*mi.args[i], p.type);
        }
        callUser(target, std::move(values), std::move(refs), mi.loc, &self);
        return;
    }
    const auto& fields = ctor.owner->fields;
    if (const StructInfo* base = ctor.owner->base) {   // nejdřív předek
        TypeRef bt = prog_.types.findNamed(base->name);
        const FunctionDecl::MemberInit* bi = nullptr;
        for (const auto& mi : ctor.memberInits)
            if (mi.isBase) bi = &mi;
        if (bi) runCtorAt(self, bt, bi->args, bi->ctorBinding, bi->loc);
        else defaultConstructAt(self, bt, ctor.loc);
    }
    std::vector<const FunctionDecl::MemberInit*> byField(fields.size(), nullptr);
    for (const auto& mi : ctor.memberInits)
        if (mi.fieldIndex >= 0) byField[static_cast<size_t>(mi.fieldIndex)] = &mi;
    for (size_t i = ctor.owner->baseFieldCount; i < fields.size(); ++i) {
        const FieldInfo& f = fields[i];
        Address fa = self;
        fa.path.push_back(static_cast<int>(i));
        if (const auto* mi = byField[i]) {
            tick(mi->loc);
            if (mi->listInit) store(fa, evalInitList(static_cast<const InitListExpr&>(*mi->listInit), f.type), mi->loc);
            else if (mi->ctorBinding.ctor) runCtorAt(fa, f.type, mi->args, mi->ctorBinding, mi->loc);
            else if (mi->args.empty()) store(fa, freshObject(f.type, true, mi->loc), mi->loc);   // člen() = hodnotová inicializace
            else store(fa, construct(f.type, mi->args), mi->loc);
            if (!mi->listInit && !mi->ctorBinding.ctor) record(mi->loc, f.name, f.type, load(fa, mi->loc), false);
            continue;
        }
        if (f.initExpr || !f.initialValue.isVoid()) {
            evalMemberDefault(self, f, fa);
            continue;
        }
        if (needsRuntimeInit(f.type) || hasRunnableDefault(f.type)) defaultConstructAt(fa, f.type, ctor.loc);
    }
}


// ================================================================ životní cyklus objektů (M7b, pravidlo 0/3/5)

// Destruktor objektu na adrese a: tělo destruktoru, pak členy v opačném pořadí. Pole se ničí od konce,
// prvky std::vector od začátku (jako libstdc++).
void Interpreter::destroyAt(const Address& a, SourceLoc loc) {
    if (!lifecycle_ || !memory_.isLive(a)) return;
    const Value* v = &memory_.resolve(a, loc);
    if (v->kind() != Value::Kind::Aggregate || v->isVoid()) return;
    if (const StructInfo* s = recordOf(*v)) {
        if (!s->needsDtor) return;
        // potomek: tělo destruktoru, vlastní členy; pak předek (jeho destruktor a členy)
        for (const StructInfo* level = s; level; level = level->base) {
            if (!level->needsDtor) break;
            if (level->destructor) {
                destroying_.push_back({a, level});
                callUser(*level->destructor, {}, {}, loc, &a);
                destroying_.pop_back();
            }
            for (size_t i = level->fields.size(); i-- > level->baseFieldCount;) {
                Address f = a;
                f.path.push_back(static_cast<int>(i));
                destroyAt(f, loc);
            }
        }
        return;
    }
    if (v->elements().empty()) return;
    // rychlá kontrola: obsahuje kontejner vůbec objekty s destruktorem?
    const Value* probe = &v->elements().front();
    while (probe->kind() == Value::Kind::Aggregate && !probe->fieldNames() && !probe->elements().empty()) probe = &probe->elements().front();
    const StructInfo* inner = recordOf(*probe);
    if (!inner || !inner->needsDtor) return;
    size_t n = v->elements().size();
    bool vector = v->typeName().rfind("std::vector", 0) == 0;
    for (size_t k = 0; k < n; ++k) {
        size_t i = vector ? k : n - 1 - k;
        Address e = a;
        e.path.push_back(static_cast<int>(i));
        destroyAt(e, loc);
    }
}

void Interpreter::destroyValue(Value v, SourceLoc loc) {
    Address tmp = memory_.allocate(std::move(v), false, loc);
    destroyAt(tmp, loc);
    Value gone = memory_.resolve(tmp, loc);
    memory_.release(tmp.block);
    releaseValue(gone);
}

// Kopie (move = přesun) objektu ze zdrojové adresy: uživatelský konstruktor, jinak po členech / prvcích.
Value Interpreter::copyFrom(const Address& src, const TypeRef& type, SourceLoc loc, bool move) {
    if (type->kind == Type::Kind::Struct && !type->structInfo->builtin && type->structInfo->needsCopyCall) {
        const StructInfo& s = *type->structInfo;
        const FunctionDecl* ctor = move && s.moveCtor ? s.moveCtor : s.copyCtor;
        if (ctor) {
            Address a = memory_.allocate(initializeValue(type, false), false, loc);
            std::vector<Value> values(ctor->params.size());
            std::vector<Address> refs(ctor->params.size());
            refs[0] = src;
            for (size_t i = 1; i < ctor->params.size(); ++i) values[i] = evalInit(*ctor->params[i].defaultValue, ctor->params[i].type);
            callUser(*ctor, std::move(values), std::move(refs), loc, &a);
            return takeTemporary(a, loc);
        }
        Value out = initializeValue(type, false);
        size_t first = 0;
        if (s.base && s.base->needsCopyCall) {   // část předka kopíruje jeho (uživatelský) konstruktor
            Value basePart = copyFrom(src, prog_.types.findNamed(s.base->name), loc, move);
            for (size_t i = 0; i < s.baseFieldCount; ++i) out.elements()[i] = basePart.elements()[i];
            first = s.baseFieldCount;
        }
        for (size_t i = first; i < s.fields.size(); ++i) {
            Address f = src;
            f.path.push_back(static_cast<int>(i));
            out.elements()[i] = copyFrom(f, s.fields[i].type, loc, move);
        }
        return out;
    }
    if (type->kind == Type::Kind::Vector || type->kind == Type::Kind::Array) {
        TypeRef in = type->elem;
        while (in && (in->kind == Type::Kind::Vector || in->kind == Type::Kind::Array)) in = in->elem;
        if (in && in->kind == Type::Kind::Struct && !in->structInfo->builtin && in->structInfo->needsCopyCall) {
            size_t n = memory_.resolve(src, loc).elements().size();
            Value out = memory_.resolve(src, loc);
            for (size_t i = 0; i < n; ++i) {
                Address e = src;
                e.path.push_back(static_cast<int>(i));
                out.elements()[i] = copyFrom(e, type->elem, loc, move);
            }
            if (move && type->kind == Type::Kind::Vector) store(src, Value::aggregate(type->name, {}), loc);   // přesunutý vector je prázdný
            return out;
        }
    }
    Value v = load(src, loc);
    if (move && (type->kind == Type::Kind::Vector || type->kind == Type::Kind::SmartPtr)) store(src, defaultValue(type), loc);
    return v;
}

// a = b; po členech – volá uživatelské operator= členů, prvky kontejnerů se zkopírují znovu.
void Interpreter::assignRecord(const Address& dst, const Address& src, const TypeRef& type, SourceLoc loc, bool move) {
    if (dst == src) return;
    if (type->kind == Type::Kind::Struct && !type->structInfo->builtin) {
        const StructInfo& s = *type->structInfo;
        const FunctionDecl* op = move && s.moveAssign ? s.moveAssign : s.copyAssign;
        if (op) {
            std::vector<Value> values(1);
            std::vector<Address> refs{src};
            callUser(*op, std::move(values), std::move(refs), loc, &dst);
            return;
        }
        size_t first = 0;
        if (s.base && (s.base->copyAssign || s.base->moveAssign || s.base->needsCopyCall)) {
            assignRecord(dst, src, prog_.types.findNamed(s.base->name), loc, move);
            first = s.baseFieldCount;
        }
        for (size_t i = first; i < s.fields.size(); ++i) {
            Address d = dst, f = src;
            d.path.push_back(static_cast<int>(i));
            f.path.push_back(static_cast<int>(i));
            assignRecord(d, f, s.fields[i].type, loc, move);
        }
        return;
    }
    if (type->kind == Type::Kind::Vector) {
        TypeRef in = type->elem;
        if (in && in->kind == Type::Kind::Struct && !in->structInfo->builtin && (in->structInfo->needsDtor || in->structInfo->needsCopyCall)) {
            Value fresh = copyFrom(src, type, loc, move);
            destroyAt(dst, loc);   // staré prvky zaniknou
            store(dst, std::move(fresh), loc);
            return;
        }
    }
    if (type->kind == Type::Kind::Array) {
        for (int i = 0; i < type->arraySize; ++i) {
            Address d = dst, f = src;
            d.path.push_back(i);
            f.path.push_back(i);
            assignRecord(d, f, type->elem, loc, move);
        }
        return;
    }
    Value v = load(src, loc);
    if (move && (type->kind == Type::Kind::Vector || type->kind == Type::Kind::SmartPtr)) store(src, defaultValue(type), loc);
    store(dst, std::move(v), loc);
}

// Hodnota pomocného bloku se předá dál jako dočasná (chytré ukazatele uvnitř přežijí do konce příkazu).
Value Interpreter::takeTemporary(const Address& a, SourceLoc loc) {
    Value v = std::move(memory_.resolve(a, loc));
    memory_.release(a.block);
    addToken(v, frames_.size());
    releaseValue(v);
    return v;
}

Value Interpreter::callUser(const FunctionDecl& fn, std::vector<Value> values, std::vector<Address> refs,
                            SourceLoc callLoc, const Address* self) {
    if (static_cast<int>(frames_.size()) >= limits_.maxDepth)
        fail(RuntimeErrorKind::DepthLimit, callLoc,
             {"Přetečení zásobníku – rekurze je příliš hluboká (max. " + std::to_string(limits_.maxDepth) + ")",
              "Stack overflow – recursion is too deep (max " + std::to_string(limits_.maxDepth) + ")"},
             {"Má rekurzivní funkce podmínku, kdy přestane volat sama sebe?",
              "Does the recursive function have a condition to stop calling itself?"});
    frames_.emplace_back();
    Frame& f = frame();
    f.fn = &fn;
    if (self) f.self = *self;
    f.slots.resize(static_cast<size_t>(std::max(fn.frameSize, static_cast<int>(fn.params.size()))));
    f.owned.assign(f.slots.size(), 0);
    int& calls = active_[&fn];
    ++calls;
    if (calls >= 2) ++recursionNest_;
    stats_.maxRecursionDepth = std::max(stats_.maxRecursionDepth, calls);
    for (size_t i = 0; i < fn.params.size(); ++i) {
        if (i < refs.size() && !refs[i].isNull()) aliasSlot(fn.params[i].slot, refs[i]);
        else {
            if (limits_.trace && fn.params[i].type && fn.params[i].type->kind != Type::Kind::HostClass)
                record(fn.params[i].loc, fn.params[i].name, fn.params[i].type, values[i], true);
            declareSlot(fn.params[i].slot, std::move(values[i]), fn.params[i].loc);
        }
    }
    Flow flow = prog_.unit->usesExceptions ? runBodyGuarded(fn, calls) : runBody(fn);
    Value result = std::move(frame().returnValue);
    Address returnRef = frame().returnRef;
    for (size_t i = frame().slots.size(); i-- > 0;) releaseSlot(static_cast<int>(i));
    frames_.pop_back();
    if (!tokens_.empty()) consumeTokens(frames_.size() + 1);
    if (calls >= 2) --recursionNest_;
    --calls;
    if (fn.returnsRef) {
        if (flow != Flow::Return)
            fail(RuntimeErrorKind::MissingReturn, fn.loc,
                 {"funkce " + q(fn.name) + " skončila bez return", "function " + q(fn.name) + " ended without return"});
        lastRefReturn_ = returnRef;
        return Value();
    }
    if (fn.returnType && fn.returnType->kind != Type::Kind::Void) {
        // C++: doběhnutí na konec main() je totéž jako return 0;
        if (flow != Flow::Return && fn.name == "main" && !fn.owner) return Value::fromInt(0);
        if (flow != Flow::Return)
            fail(RuntimeErrorKind::MissingReturn, fn.loc,
                 {"funkce " + q(fn.name) + " skončila bez return", "function " + q(fn.name) + " ended without return"},
                 {"Každá cesta funkcí, která má vracet hodnotu, musí končit příkazem return.",
                  "Every path through a value-returning function must end with return."});
        return convertValue(result, fn.returnType);
    }
    return Value();
}

Value Interpreter::callHost(const std::string& name, std::vector<Value> args, const TypeRef& ret, SourceLoc loc) {
    Value result;
    if ((!ret || ret->kind == Type::Kind::Void) && name != "wait" && name != "print") {
        ++stats_.actions;
        if (recursionNest_ > 0) ++stats_.recursiveActions;
    }
    try {
        result = host_->call(name, args);
    } catch (const HostError& e) {
        fail(RuntimeErrorKind::HostFailure, loc, {std::string("chyba hry: ") + e.what(), std::string("game error: ") + e.what()});
    } catch (const std::exception& e) {
        fail(RuntimeErrorKind::HostFailure, loc, {std::string("chyba hry: ") + e.what(), std::string("game error: ") + e.what()});
    }
    if (!ret || ret->kind == Type::Kind::Void) return Value();
    if (result.isVoid()) return defaultValue(ret);
    return convertValue(result, ret);
}

// Dispečer volání může být současně na zásobníku mnohokrát. Lokální hodnoty
// jednotlivých variant patří do jejich pomocných funkcí.
Value Interpreter::evalCall(const CallExpr& c) {
    switch (c.target) {
    case CallTarget::Builtin:
    case CallTarget::HostFunction: return evalBuiltin(c);
    case CallTarget::Method: return evalMethod(c);
    case CallTarget::Construct: return construct(c.constructType, c.args, &c.ctorBinding);
    case CallTarget::MakeSmart: return evalMakeSmart(c);
    case CallTarget::Move: return evalMove(c);
    case CallTarget::FunctionValue: return evalFunctionValue(c);
    case CallTarget::Algorithm: return evalAlgorithm(c);
    default: break;
    }
    fail(RuntimeErrorKind::InvalidProgram, c.loc, {"nepodporované volání", "unsupported call"});
}

// ================================================================ výjimky (D-059)

void Interpreter::evalThrow(const ThrowExpr& t) {
    if (!t.value) {
        if (handling_.empty())
            fail(RuntimeErrorKind::UncaughtException, t.loc,
                 {"throw; bez zpracovávané výjimky – program skončil (v C++ std::terminate)",
                  "throw; with no exception being handled – the program ended (std::terminate in C++)"},
                 {"Samotné throw; znovu vyhodí výjimku jen uvnitř catch.", "A bare throw; rethrows only inside catch."});
        throw handling_.back();
    }
    Value v = evalInit(*t.value, t.value->type);
    Address a = memory_.allocate(std::move(v), false, t.loc);
    throw ThrownException{a, t.value->type, t.loc};
}

void Interpreter::throwStd(const std::string& type, const std::string& what, SourceLoc loc) {
    TypeRef t = prog_.types.findNamed(type);
    if (!t || t->kind != Type::Kind::Struct)   // program výjimky nepoužívá: rovnou nezachycená výjimka
        fail(RuntimeErrorKind::UncaughtException, loc,
             {"nezachycená výjimka " + type + ": " + what + " – program skončil (v C++ std::terminate)",
              "uncaught exception " + type + ": " + what + " – the program ended (std::terminate in C++)"},
             {"Index musí být menší než size(). Výjimku můžeš zachytit: try { … } catch (const std::out_of_range& e) { … }",
              "The index must be less than size(). You can catch it: try { … } catch (const std::out_of_range& e) { … }"});
    Value obj = initializeValue(t, true);
    if (obj.hasField("zprava_")) obj.field("zprava_") = Value::fromString(what);
    Address a = memory_.allocate(std::move(obj), false, loc);
    throw ThrownException{a, t, loc};
}

void Interpreter::destroyException(const ThrownException& ex) {
    if (!memory_.isLive(ex.object)) return;
    if (lifecycle_) destroyAt(ex.object, ex.loc);
    Value gone = memory_.resolve(ex.object, ex.loc);
    memory_.release(ex.object.block);
    releaseValue(gone);
}

std::string Interpreter::exceptionText(const ThrownException& ex) {
    if (!memory_.isLive(ex.object)) return {};
    Value v = memory_.resolve(ex.object, ex.loc);
    if (ex.type && ex.type->kind == Type::Kind::Struct && ex.type->structInfo) {
        for (const StructInfo* r = ex.type->structInfo; r; r = r->base)
            for (const FunctionDecl* m : r->methods)
                if (m->name == "what" && m->params.empty() && m->body) {
                    size_t depth = frames_.size();
                    frames_.emplace_back();   // po odvinutí už žádný rámec nemusí existovat
                    std::string text;
                    try {
                        const FunctionDecl* target = m->isVirtual ? finalOverrider(*m, ex.object, ex.loc) : m;
                        Value w = callUser(*target, {}, {}, ex.loc, &ex.object);
                        text = w.kind() == Value::Kind::String ? w.asString() : w.toString();
                    } catch (...) {
                    }
                    frames_.resize(depth);
                    return text;
                }
        return {};
    }
    return v.kind() == Value::Kind::String ? "\"" + v.asString() + "\"" : v.toString();
}

Interpreter::Flow Interpreter::execBlockGuarded(const BlockStmt& b) {
    Flow flow = Flow::Normal;
    try {
        for (const auto& s : b.body) {
            flow = exec(*s);
            if (flow != Flow::Normal) break;
        }
    } catch (const ThrownException&) {
        releaseRange(b.firstSlot, b.endSlot);   // odvíjení: destruktory lokálních proměnných bloku
        throw;
    }
    releaseRange(b.firstSlot, b.endSlot);
    return flow;
}

Interpreter::Flow Interpreter::runBodyGuarded(const FunctionDecl& fn, int& calls) {
    try {
        return runBody(fn);
    } catch (const ThrownException&) {
        for (size_t i = frame().slots.size(); i-- > 0;) releaseSlot(static_cast<int>(i));
        frames_.pop_back();
        if (!tokens_.empty()) consumeTokens(frames_.size() + 1);
        if (calls >= 2) --recursionNest_;
        --calls;
        throw;
    }
}

Interpreter::Flow Interpreter::execTry(const TryStmt& t) {
    size_t depth = frames_.size();
    try {
        return execBlock(*t.body);
    } catch (const ThrownException& thrown) {
        if (frames_.size() != depth) throw;   // nemá nastat: rámce se uklízejí při odvíjení
        ThrownException ex = thrown;
        const TryStmt::Handler* handler = nullptr;
        for (const auto& h : t.handlers) {
            if (h.all) { handler = &h; break; }
            if (!h.type || !ex.type) continue;
            bool match = h.type == ex.type ||
                         (h.type->kind == Type::Kind::Struct && ex.type->kind == Type::Kind::Struct && ex.type->structInfo &&
                          ex.type->structInfo->derivesFrom(h.type->structInfo));
            if (match) { handler = &h; break; }
        }
        if (!handler) throw;
        handling_.push_back(ex);
        Flow flow = Flow::Normal;
        try {
            if (!handler->all) {
                if (handler->isRef) aliasSlot(handler->slot, ex.object);
                else declareSlot(handler->slot, convertValue(load(ex.object, ex.loc), handler->type), handler->loc);
            }
            flow = execBlock(*handler->body);
        } catch (const ThrownException& inner) {
            if (!handler->all) releaseSlot(handler->slot);
            handling_.pop_back();
            if (!(inner.object == ex.object)) destroyException(ex);   // throw; nese stejný objekt dál
            throw;
        }
        if (!handler->all) releaseSlot(handler->slot);
        handling_.pop_back();
        destroyException(ex);
        return flow;
    }
}

// Lambda: hodnota = id funkce + zachycené proměnné (kopie, adresy, this)
Value Interpreter::convertByOp(const Expr& e) {
    if (e.lvalue) {
        Address self = addressOf(e);
        return callUser(*e.convertOp, {}, {}, e.loc, &self);
    }
    Address self = memory_.allocate(evalNoConvert(e), false, e.loc);
    Value r = callUser(*e.convertOp, {}, {}, e.loc, &self);
    destroyAt(self, e.loc);
    Value gone = memory_.resolve(self, e.loc);
    memory_.release(self.block);
    releaseValue(gone);
    return r;
}

Value Interpreter::evalLambda(const LambdaExpr& l) {
    auto caps = std::make_shared<std::vector<Value>>();
    for (const auto& c : l.captures) {
        if (c.isThis) caps->push_back(Value::pointer(frame().self));
        else if (c.byRef) caps->push_back(Value::pointer(addressOf(*c.outer)));
        else caps->push_back(evalInit(*c.outer, c.outer->type));
    }
    return Value::function(l.function->id, std::move(caps));
}

Value Interpreter::evalFunctionValue(const CallExpr& c) {
    Value callee = eval(*c.callee);
    if (callee.functionId() < 0 || callee.functionId() >= static_cast<int>(prog_.functionsById.size()))
        fail(RuntimeErrorKind::InvalidProgram, c.loc,
             {"volání prázdné std::function – nebyla do ní přiřazena žádná funkce (v C++ výjimka std::bad_function_call)",
              "calling an empty std::function (in C++ std::bad_function_call)"});
    const FunctionDecl& fn = *prog_.functionsById[static_cast<size_t>(callee.functionId())];
    std::vector<Value> values(fn.params.size());
    std::vector<Address> refs(fn.params.size());
    for (size_t i = 0; i < c.args.size() && i < fn.params.size(); ++i) {
        if (i < c.argByRef.size() && c.argByRef[i]) refs[i] = addressOf(*c.args[i]);
        else values[i] = evalInit(*c.args[i], fn.params[i].type);
    }
    return invokeFunctionValue(callee, std::move(values), std::move(refs), c.loc);
}

Value Interpreter::invokeFunctionValue(const Value& callee, std::vector<Value> values, std::vector<Address> refs, SourceLoc loc) {
    if (callee.functionId() < 0 || callee.functionId() >= static_cast<int>(prog_.functionsById.size()))
        fail(RuntimeErrorKind::InvalidProgram, loc,
             {"volání prázdné std::function – nebyla do ní přiřazena žádná funkce (v C++ výjimka std::bad_function_call)",
              "calling an empty std::function (in C++ std::bad_function_call)"});
    const FunctionDecl& fn = *prog_.functionsById[static_cast<size_t>(callee.functionId())];
    values.resize(fn.params.size());
    refs.resize(fn.params.size());
    Address self;
    bool hasSelf = false;
    if (fn.lambda && callee.captures()) {
        size_t slot = fn.lambda->explicitParams;
        const auto& caps = *callee.captures();
        for (size_t k = 0; k < fn.lambda->captures.size() && k < caps.size(); ++k) {
            const auto& cap = fn.lambda->captures[k];
            if (cap.isThis) {
                self = caps[k].address();
                hasSelf = true;
                continue;
            }
            if (cap.byRef) refs[slot] = caps[k].address();
            else values[slot] = caps[k];
            ++slot;
        }
    }
    return callUser(fn, std::move(values), std::move(refs), loc, hasSelf ? &self : nullptr);
}

// Zavolá lambdu / std::function s prvky kontejneru: parametr T& dostane adresu prvku, jinak kopii.
Value Interpreter::callWith(const Value& callee, const std::vector<Address>& addrs, const std::vector<Value>& vals, SourceLoc loc) {
    if (callee.functionId() < 0 || callee.functionId() >= static_cast<int>(prog_.functionsById.size()))
        return invokeFunctionValue(callee, {}, {}, loc);   // prázdná std::function → běhová chyba
    const FunctionDecl& fn = *prog_.functionsById[static_cast<size_t>(callee.functionId())];
    size_t n = addrs.size();
    std::vector<Value> values(n);
    std::vector<Address> refs(n);
    for (size_t i = 0; i < n && i < fn.params.size(); ++i) {
        const Param& p = fn.params[i];
        if (!addrs[i].isNull() && p.isRef && !p.isConst) refs[i] = addrs[i];
        else values[i] = convertValue(addrs[i].isNull() ? vals[i] : load(addrs[i], loc), p.type);
    }
    return invokeFunctionValue(callee, std::move(values), std::move(refs), loc);
}

Interpreter::IterRange Interpreter::iterRange(const Value& first, const Value& last, SourceLoc loc) {
    const Address& a = first.address();
    const Address& b = last.address();
    if (a.isNull() || b.isNull() || a.path.empty() || b.path.empty())
        fail(RuntimeErrorKind::Segfault, loc, {"neplatný iterátor (nullptr) – nedefinované chování", "invalid iterator (nullptr) – undefined behaviour"});
    IterRange r;
    r.base = a;
    r.base.path.pop_back();
    Address bb = b;
    bb.path.pop_back();
    if (!(bb == r.base))
        fail(RuntimeErrorKind::Segfault, loc,
             {"začátek a konec rozsahu patří k různým kontejnerům – nedefinované chování",
              "the first and last iterator belong to different containers – undefined behaviour"},
             {"Rozsah musí být z jednoho kontejneru: v.begin(), v.end().", "A range must come from one container: v.begin(), v.end()."});
    r.first = a.path.back();
    r.last = b.path.back();
    const Value& cont = memory_.resolve(r.base, loc);
    int size = static_cast<int>(cont.elements().size());
    if (r.first < 0 || r.last > size || r.first > r.last)
        fail(RuntimeErrorKind::Segfault, loc, {"rozsah iterátorů je mimo kontejner nebo obrácený – nedefinované chování",
                                               "the iterator range is outside the container or reversed – undefined behaviour"});
    return r;
}

Value Interpreter::evalAlgorithm(const CallExpr& c) {
    Algo algo = static_cast<Algo>(c.builtinId);
    Value f = eval(*c.args[0]);
    Value l = eval(*c.args[1]);
    IterRange r = iterRange(f, l, c.loc);
    auto at = [&](int i) {
        Address a = r.base;
        a.path.push_back(i);
        return a;
    };
    auto iter = [&](int i) { return Value::pointer(at(i), c.args[0]->type->elem->name); };
    std::vector<Value> extra;   // hodnoty mezi iterátory a volatelným argumentem
    for (size_t i = 2; i + 1 < c.args.size(); ++i) extra.push_back(eval(*c.args[i]));
    if (algo == Algo::Reverse || algo == Algo::Fill || algo == Algo::Iota) {
        if (algo == Algo::Reverse) {
            for (int i = r.first, j = r.last - 1; i < j; ++i, --j) {
                Value a = load(at(i), c.loc), b = load(at(j), c.loc);
                store(at(i), std::move(b), c.loc);
                store(at(j), std::move(a), c.loc);
            }
        } else {
            const TypeRef& et = c.args[0]->type->elem;
            Value v = convertValue(eval(*c.args[2]), et);
            for (int i = r.first; i < r.last; ++i) {
                tick(c.loc);
                store(at(i), v, c.loc);
                if (algo == Algo::Iota) v = convertValue(Value::fromDouble(v.asDouble() + 1), et);
            }
        }
        return Value();
    }
    Value fn = eval(*c.args.back());
    auto pred = [&](int i) { return callWith(fn, {at(i)}, {Value()}, c.loc).asBool(); };
    auto less = [&](const Value& a, const Value& b) { return callWith(fn, {Address{}, Address{}}, {a, b}, c.loc).asBool(); };
    switch (algo) {
    case Algo::Sort:
    case Algo::StableSort: {
        // stabilní řazení slučováním: bezpečné i pro špatné porovnání (C++: nedefinované chování)
        std::vector<Value> items;
        for (int i = r.first; i < r.last; ++i) items.push_back(load(at(i), c.loc));
        std::vector<Value> tmp(items.size());
        for (size_t width = 1; width < items.size(); width *= 2) {
            for (size_t lo = 0; lo < items.size(); lo += 2 * width) {
                size_t mid = std::min(lo + width, items.size()), hi = std::min(lo + 2 * width, items.size());
                size_t i = lo, j = mid, k = lo;
                while (i < mid && j < hi) {
                    tick(c.loc);
                    if (less(items[j], items[i])) tmp[k++] = items[j++];
                    else tmp[k++] = items[i++];
                }
                while (i < mid) tmp[k++] = items[i++];
                while (j < hi) tmp[k++] = items[j++];
            }
            items.swap(tmp);
        }
        for (size_t i = 0; i < items.size(); ++i) store(at(r.first + static_cast<int>(i)), std::move(items[i]), c.loc);
        return Value();
    }
    case Algo::MinElement:
    case Algo::MaxElement: {
        if (r.first == r.last) return iter(r.last);
        int best = r.first;
        Value bv = load(at(best), c.loc);
        for (int i = r.first + 1; i < r.last; ++i) {
            Value v = load(at(i), c.loc);
            bool better = algo == Algo::MinElement ? less(v, bv) : less(bv, v);
            if (better) {
                best = i;
                bv = std::move(v);
            }
        }
        return iter(best);
    }
    case Algo::Find:
    case Algo::Count: {
        int count = 0;
        for (int i = r.first; i < r.last; ++i) {
            tick(c.loc);
            if (callWith(fn, {at(i), Address{}}, {Value(), extra[0]}, c.loc).asBool()) {
                if (algo == Algo::Find) return iter(i);
                ++count;
            }
        }
        return algo == Algo::Find ? iter(r.last) : Value::fromInt(count);
    }
    case Algo::FindIf:
    case Algo::CountIf:
    case Algo::AnyOf:
    case Algo::AllOf:
    case Algo::NoneOf: {
        int count = 0;
        for (int i = r.first; i < r.last; ++i) {
            tick(c.loc);
            bool p = pred(i);
            if (algo == Algo::FindIf && p) return iter(i);
            if (algo == Algo::AnyOf && p) return Value::fromBool(true);
            if (algo == Algo::NoneOf && p) return Value::fromBool(false);
            if (algo == Algo::AllOf && !p) return Value::fromBool(false);
            if (p) ++count;
        }
        if (algo == Algo::FindIf) return iter(r.last);
        if (algo == Algo::CountIf) return Value::fromInt(count);
        return Value::fromBool(algo != Algo::AnyOf);
    }
    case Algo::ForEach:
        for (int i = r.first; i < r.last; ++i) {
            tick(c.loc);
            callWith(fn, {at(i)}, {Value()}, c.loc);
        }
        return fn;
    case Algo::Accumulate: {
        Value acc = convertValue(extra[0], c.args[2]->type);
        for (int i = r.first; i < r.last; ++i) {
            tick(c.loc);
            acc = convertValue(callWith(fn, {Address{}, at(i)}, {acc, Value()}, c.loc), c.args[2]->type);
        }
        return acc;
    }
    case Algo::Transform: {
        const Address& o = extra[0].address();
        if (o.isNull() || o.path.empty())
            fail(RuntimeErrorKind::Segfault, c.loc, {"neplatný výstupní iterátor", "invalid output iterator"});
        Address ob = o;
        ob.path.pop_back();
        int start = o.path.back();
        int n = r.last - r.first;
        int outSize = static_cast<int>(memory_.resolve(ob, c.loc).elements().size());
        if (start < 0 || start + n > outSize)
            fail(RuntimeErrorKind::Segfault, c.loc,
                 {"std::transform zapisuje za konec cílového kontejneru (má " + std::to_string(outSize - std::max(0, start)) + " místa, potřeba " +
                      std::to_string(n) + ") – nedefinované chování",
                  "std::transform writes past the end of the output container – undefined behaviour"},
                 {"Cíl musí mít dost prvků předem: std::vector<int> w(v.size());", "The output needs enough elements first: std::vector<int> w(v.size());"});
        const TypeRef& outElem = c.args[2]->type->elem;
        for (int i = 0; i < n; ++i) {
            tick(c.loc);
            Value v = convertValue(callWith(fn, {at(r.first + i)}, {Value()}, c.loc), outElem);
            Address d = ob;
            d.path.push_back(start + i);
            store(d, std::move(v), c.loc);
        }
        Address end = ob;
        end.path.push_back(start + n);
        return Value::pointer(end, outElem->name);
    }
    default: break;
    }
    return Value();
}

Value Interpreter::invokeUser(const CallExpr& c, const Address* self, const FunctionDecl* target) {
    const FunctionDecl& fn = target ? *target : *c.function;
    std::vector<Value> values(fn.params.size());
    std::vector<Address> refs(fn.params.size());
    for (size_t i = 0; i < fn.params.size(); ++i) {
        const Param& p = fn.params[i];
        if (i >= c.args.size()) values[i] = evalInit(*p.defaultValue, p.type);
        else if (c.argByRef[i]) refs[i] = addressOf(*c.args[i]);
        else values[i] = evalInit(*c.args[i], p.type);
    }
    return callUser(fn, std::move(values), std::move(refs), c.loc, self);
}

Value Interpreter::evalUserMethod(const CallExpr& c) {
    Address self;
    if (c.implicitObject) {
        self = frame().self;
    } else {
        const auto& member = static_cast<const MemberExpr&>(*c.callee);
        if (!member.arrow && !member.object->lvalue) return evalTemporaryMethod(c, member);
        self = methodAddress(member);
    }
    memory_.resolve(self, c.loc);   // nullptr nebo zaniklý objekt selže před voláním
    if (c.virtualDispatch) return invokeUser(c, &self, finalOverrider(*c.function, self, c.loc));
    return invokeUser(c, &self);
}

// Virtuální volání: verze metody podle skutečného (dynamického) typu objektu. Během konstruktoru
// a destruktoru předka je objekt ještě / už jen typu předka (jako v C++).
const FunctionDecl* Interpreter::finalOverrider(const FunctionDecl& fn, const Address& self, SourceLoc loc) {
    const StructInfo* dyn = nullptr;
    if (!destroying_.empty() && destroying_.back().object == self) dyn = destroying_.back().cls;
    else if (!frames_.empty() && frame().fn && frame().fn->isConstructor && frame().self == self) dyn = frame().fn->owner;
    else dyn = recordOf(memory_.resolve(self, loc));
    for (const StructInfo* level = dyn; level; level = level->base)
        for (const FunctionDecl* m : level->methods) {
            if (m->name != fn.name || m->isConstMethod != fn.isConstMethod || m->params.size() != fn.params.size()) continue;
            bool same = true;
            for (size_t i = 0; same && i < m->params.size(); ++i)
                same = m->params[i].type == fn.params[i].type && m->params[i].isRef == fn.params[i].isRef;
            if (!same) continue;
            if (m->isPure)
                fail(RuntimeErrorKind::InvalidProgram, loc,
                     {"volání čistě virtuální metody " + q(fn.name) + " – objekt ještě (nebo už) není potomkem, který ji implementuje",
                      "call to pure virtual method " + q(fn.name)});
            return m;
        }
    return &fn;
}

Value Interpreter::evalTemporaryMethod(const CallExpr& c, const MemberExpr& member) {
    Address self = memory_.allocate(eval(*member.object), false, member.loc);
    Value result = invokeUser(c, &self);
    destroyAt(self, member.loc);   // dočasný objekt zanikne po volání
    Value gone = memory_.resolve(self, member.loc);
    memory_.release(self.block);
    releaseValue(gone);
    return result;
}

Address Interpreter::methodAddress(const MemberExpr& member) {
    if (member.arrow) return eval(*member.object).address();
    return addressOf(*member.object);
}

Value Interpreter::evalMakeSmart(const CallExpr& c) {
    // std::make_unique<T>(…) / std::make_shared<T>(…) – blok na haldě patří chytrému ukazateli
    Address a;
    if (c.ctorBinding.ctor || (c.args.empty() && hasRunnableDefault(c.constructType))) {
        a = memory_.allocate(initializeValue(c.constructType, false), true, c.loc);
        if (c.ctorBinding.ctor) runCtorAt(a, c.constructType, c.args, c.ctorBinding, c.loc);
        else defaultConstructAt(a, c.constructType, c.loc);
    } else {
        Value v = c.args.empty() ? freshObject(c.constructType, true, c.loc) : construct(c.constructType, c.args);
        a = memory_.allocate(std::move(v), true, c.loc);
    }
    memory_.block(a.block).smart = true;
    Value p = Value::smartPointer(a, c.constructType->name, c.type->sharedPtr ? 2 : 1);
    addToken(p, frames_.size());
    return p;
}

Value Interpreter::evalMove(const CallExpr& c) {
    Address a = addressOf(*c.args[0]);
    Value v = load(a, c.loc);
    const TypeRef& t = c.args[0]->type;
    addToken(v, frames_.size());
    // přesun: zdroj zůstane prázdný (unique_ptr/shared_ptr = nullptr, kontejner s unique_ptr prázdný)
    if (t->kind == Type::Kind::SmartPtr || t->kind == Type::Kind::Vector) store(a, defaultValue(t), c.loc);
    return v;
}

// Metody std::vector / std::string (M7a).
Value Interpreter::evalContainer(const CallExpr& c) {
    const auto& m = static_cast<const MemberExpr&>(*c.callee);
    const auto op = static_cast<ContainerOp>(c.containerOp);
    // p->size() u ukazatele na vector/string pracuje s objektem, na který p ukazuje
    const TypeRef contType = m.arrow && m.object->type && (m.object->type->kind == Type::Kind::Pointer ||
                                                           m.object->type->kind == Type::Kind::SmartPtr) ? m.object->type->elem
                                                                                                        : m.object->type;
    std::optional<Address> arrowTarget;   // ukazatel se vyhodnotí jen jednou (vedlejší účinky)
    auto containerAddress = [&]() -> Address {
        if (!m.arrow) return addressOf(*m.object);
        if (!arrowTarget) arrowTarget = eval(*m.object).address();
        memory_.resolve(*arrowTarget, m.loc);   // ověří nullptr / dangling
        return *arrowTarget;
    };
    const bool isString = contType && contType->kind == Type::Kind::String;
    if (op == ContainerOp::SmartGet || op == ContainerOp::SmartUseCount) {
        Value p = eval(*m.object);
        if (op == ContainerOp::SmartGet) return Value::pointer(p.address(), p.typeName());
        return Value::fromInt(liveSmart(p) ? memory_.block(p.address().block).homes : 0);
    }
    if (op == ContainerOp::SmartReset) {
        const TypeRef& t = m.object->type;
        store(addressOf(*m.object), Value::smartPointer(Address{}, t->elem->name, t->sharedPtr ? 2 : 1), c.loc);
        return {};
    }
    const bool mutates = op == ContainerOp::PushBack || op == ContainerOp::PopBack || op == ContainerOp::Clear ||
                         op == ContainerOp::Resize || op == ContainerOp::Erase || op == ContainerOp::Insert ||
                         op == ContainerOp::EmplaceBack || op == ContainerOp::Reserve;
    auto elementAddress = [&](size_t i) {
        Address e = containerAddress();
        e.path.push_back(static_cast<int>(i));
        return e;
    };
    if (op == ContainerOp::Begin || op == ContainerOp::End) {
        Address a = containerAddress();
        const Value& cont = memory_.resolve(a, m.loc);
        a.path.push_back(op == ContainerOp::Begin ? 0 : static_cast<int>(cont.elements().size()));
        return Value::pointer(a, contType->elem->name);
    }
    if (op == ContainerOp::Erase || op == ContainerOp::Insert) {
        Address ca = containerAddress();
        Value it = eval(*c.args[0]);
        Value ins = op == ContainerOp::Insert ? evalInit(*c.args[1], contType->elem) : Value();
        Address ia = it.address();
        int idx = ia.path.empty() ? -1 : ia.path.back();
        if (!ia.path.empty()) ia.path.pop_back();
        if (!(ia == ca))
            fail(RuntimeErrorKind::Segfault, c.loc, {"iterátor nepatří k tomuto kontejneru – nedefinované chování",
                                                     "the iterator does not belong to this container – undefined behaviour"});
        Value& cont = memory_.resolve(ca, m.loc);
        auto& el = cont.elements();
        size_t limit = op == ContainerOp::Erase ? el.size() : el.size() + 1;
        if (idx < 0 || static_cast<size_t>(idx) >= limit) failIndex(c.loc, idx, el.size(), op == ContainerOp::Erase ? " (erase)" : " (insert)");
        if (op == ContainerOp::Erase) {
            if (lifecycle_) {
                Address ea = ca;
                ea.path.push_back(idx);
                destroyAt(ea, c.loc);   // zjednodušeně: zanikne smazaný prvek (C++ posune prvky a zničí poslední)
            }
            auto& el2 = memory_.resolve(ca, m.loc).elements();
            Value gone = el2[static_cast<size_t>(idx)];
            el2.erase(el2.begin() + idx);
            releaseValue(gone);
        } else {
            retain(ins);
            el.insert(el.begin() + idx, std::move(ins));
        }
        Address r = ca;
        r.path.push_back(idx);
        return Value::pointer(r, contType->elem->name);
    }
    Value temp;
    Value* obj = nullptr;
    if (mutates || m.object->lvalue || m.arrow) {
        obj = &memory_.resolve(containerAddress(), m.loc);
    } else {
        temp = eval(*m.object);
        obj = &temp;
    }
    if (obj->isVoid()) failUninitialized(m.loc);
    size_t size = isString ? obj->asString().size() : obj->elements().size();
    auto element = [&](size_t i) { return isString ? Value::fromChar(obj->asString()[i]) : obj->elements()[i]; };
    switch (op) {
    case ContainerOp::Size: return Value::fromInt(static_cast<std::int32_t>(size));
    case ContainerOp::Empty: return Value::fromBool(size == 0);
    case ContainerOp::Clear:
        if (isString) obj->asString().clear();
        else {
            if (lifecycle_)
                for (size_t i = 0; i < size; ++i) destroyAt(elementAddress(i), c.loc);
            obj = &memory_.resolve(containerAddress(), m.loc);
            std::vector<Value> old = std::move(obj->elements());
            obj->elements().clear();
            for (const auto& e : old) releaseValue(e);
        }
        return {};
    case ContainerOp::Reserve: {
        std::int64_t n = eval(*c.args[0]).asInt64();
        if (n < 0 || n > 100000)
            fail(RuntimeErrorKind::HeapLimit, c.loc, {"neplatná velikost reserve " + std::to_string(n), "invalid reserve size " + std::to_string(n)});
        return {};   // kapacita se ve hře nesleduje – prvky se nikdy nepřesouvají
    }
    case ContainerOp::EmplaceBack: {
        // prvek vznikne přímo na konci vectoru (žádná dočasná kopie)
        obj = &memory_.resolve(containerAddress(), m.loc);
        if (obj->elements().size() >= 100000)
            fail(RuntimeErrorKind::HeapLimit, c.loc, {"kontejner je příliš velký (max. 100000 prvků)", "container too large (max 100000 elements)"});
        size_t idx = obj->elements().size();
        obj->elements().push_back(initializeValue(contType->elem, false));
        Address e = elementAddress(idx);
        if (c.ctorBinding.ctor) runCtorAt(e, contType->elem, c.args, c.ctorBinding, c.loc);
        else if (c.args.size() == 1 && c.args[0]->type == contType->elem) store(e, evalInit(*c.args[0], contType->elem), c.loc);
        else store(e, c.args.empty() ? freshObject(contType->elem, true, c.loc) : construct(contType->elem, c.args), c.loc);
        return {};
    }
    case ContainerOp::PushBack: {
        const Expr& arg = *c.args[0];
        const StructInfo* rec = !isString && contType->elem->kind == Type::Kind::Struct && !contType->elem->structInfo->builtin
                                    ? contType->elem->structInfo : nullptr;
        bool prvalue = !arg.lvalue && !(arg.kind == ExprKind::Call && static_cast<const CallExpr&>(arg).target == CallTarget::Move) &&
                       arg.kind != ExprKind::InitList;
        Value v;
        if (lifecycle_ && rec && prvalue && (rec->needsDtor || rec->needsCopyCall)) {
            // push_back(T&&): dočasný objekt se přesune do vectoru a pak zanikne
            Address tmp = memory_.allocate(evalInit(arg, contType->elem), false, c.loc);
            v = copyFrom(tmp, contType->elem, c.loc, true);
            destroyAt(tmp, c.loc);
            Value gone = memory_.resolve(tmp, c.loc);
            memory_.release(tmp.block);
            releaseValue(gone);
        } else {
            v = evalInit(arg, isString ? contType : contType->elem);
        }
        // pozor: vyhodnocení argumentu mohlo kontejner změnit – adresu je potřeba vyřešit znovu
        obj = &memory_.resolve(containerAddress(), m.loc);
        if ((isString ? obj->asString().size() : obj->elements().size()) >= 100000)
            fail(RuntimeErrorKind::HeapLimit, c.loc, {"kontejner je příliš velký (max. 100000 prvků)", "container too large (max 100000 elements)"});
        if (isString) obj->asString().push_back(v.asChar());
        else {
            retain(v);
            obj->elements().push_back(std::move(v));
        }
        return {};
    }
    case ContainerOp::PopBack:
        if (size == 0) failIndex(c.loc, -1, 0, " (pop_back na prázdném kontejneru)");
        if (isString) obj->asString().pop_back();
        else {
            if (lifecycle_) {
                destroyAt(elementAddress(size - 1), c.loc);
                obj = &memory_.resolve(containerAddress(), m.loc);
            }
            Value last = obj->elements().back();
            obj->elements().pop_back();
            releaseValue(last);
        }
        return {};
    case ContainerOp::Back:
    case ContainerOp::Front:
        if (size == 0) failIndex(c.loc, 0, 0, op == ContainerOp::Back ? " (back na prázdném kontejneru)" : " (front na prázdném kontejneru)");
        return element(op == ContainerOp::Back ? size - 1 : 0);
    case ContainerOp::At: {
        std::int64_t idx = eval(*c.args[0]).asInt64();
        if (idx < 0 || static_cast<std::uint64_t>(idx) >= size) {
            // C++: at() vyhodí std::out_of_range se zprávou jako v libstdc++
            std::string n = std::to_string(static_cast<std::uint64_t>(idx)), sz = std::to_string(size);
            std::string what = isString ? "basic_string::at: __n (which is " + n + ") >= this->size() (which is " + sz + ")"
                               : (contType->kind == Type::Kind::Array ? "array::at: __n (which is " + n + ") >= _Nm (which is " + sz + ")"
                                                                       : "vector::_M_range_check: __n (which is " + n + ") >= this->size() (which is " + sz + ")");
            throwStd("std::out_of_range", what, c.loc);
        }
        return element(static_cast<size_t>(idx));
    }
    case ContainerOp::Substr: {
        const std::string& s = obj->asString();
        std::int64_t pos = eval(*c.args[0]).asInt64();
        std::int64_t len = c.args.size() > 1 ? eval(*c.args[1]).asInt64() : static_cast<std::int64_t>(s.size());
        if (pos < 0 || static_cast<std::uint64_t>(pos) > s.size())
            fail(RuntimeErrorKind::Segfault, c.loc,
                 {"substr(" + std::to_string(pos) + ") je za koncem řetězce (délka " + std::to_string(s.size()) + ") – v C++ by vyhodilo std::out_of_range",
                  "substr(" + std::to_string(pos) + ") is past the end (length " + std::to_string(s.size()) + ") – C++ throws std::out_of_range"});
        if (len < 0) len = static_cast<std::int64_t>(s.size());
        return Value::fromString(s.substr(static_cast<size_t>(pos), static_cast<size_t>(len)));
    }
    case ContainerOp::Find: {
        Value what = eval(*c.args[0]);
        const std::string& s = obj->asString();
        size_t p = what.kind() == Value::Kind::Char ? s.find(what.asChar()) : s.find(what.asString());
        return Value::fromInt(p == std::string::npos ? -1 : static_cast<std::int32_t>(p));
    }
    case ContainerOp::Begin:
    case ContainerOp::End:
    case ContainerOp::Erase:
    case ContainerOp::Insert:
    case ContainerOp::SmartGet:
    case ContainerOp::SmartReset:
    case ContainerOp::SmartUseCount: return {};
    case ContainerOp::Resize: {
        int n = eval(*c.args[0]).asInt();
        if (n < 0 || n > 100000)
            fail(RuntimeErrorKind::HeapLimit, c.loc, {"neplatná velikost " + std::to_string(n), "invalid size " + std::to_string(n)});
        obj = &memory_.resolve(containerAddress(), m.loc);
        if (lifecycle_ && static_cast<size_t>(n) < obj->elements().size()) {
            for (size_t k = static_cast<size_t>(n); k < obj->elements().size(); ++k) destroyAt(elementAddress(k), c.loc);
            obj = &memory_.resolve(containerAddress(), m.loc);
        }
        auto& elr = obj->elements();
        std::vector<Value> removed;
        for (size_t k = static_cast<size_t>(n); k < elr.size(); ++k) removed.push_back(elr[k]);
        if (needsRuntimeInit(contType->elem)) {
            if (elr.size() > static_cast<size_t>(n)) elr.resize(static_cast<size_t>(n));
            while (obj->elements().size() < static_cast<size_t>(n)) {
                Value fresh = freshObject(contType->elem, true, c.loc);
                obj = &memory_.resolve(containerAddress(), m.loc);   // vyhodnocení mohlo kontejner přesunout
                retain(fresh);
                obj->elements().push_back(std::move(fresh));
            }
        } else {
            elr.resize(static_cast<size_t>(n), defaultValue(contType->elem));
        }
        for (const auto& r : removed) releaseValue(r);
        return {};
    }
    }
    return {};
}

// new T / new T(…) / new T[n] – blok na simulované haldě (počítá se do úniků paměti)
Value Interpreter::evalNew(const NewExpr& n) {
    const TypeRef& t = n.allocType;
    if (n.arraySize) {
        std::int64_t count = eval(*n.arraySize).asInt64();
        if (count < 0 || count > 100000)
            fail(RuntimeErrorKind::HeapLimit, n.loc, {"neplatná velikost new[] " + std::to_string(count), "invalid new[] size " + std::to_string(count)});
        std::vector<Value> elems;
        if (static_cast<std::int64_t>(n.args.size()) > count)
            fail(RuntimeErrorKind::HeapLimit, n.loc, {"new[]: víc hodnot než prvků pole", "new[]: more values than array elements"});
        for (size_t i = 0; i < n.args.size(); ++i) elems.push_back(evalInit(*n.args[i], t));
        // new T[n]{…}: zbytek se inicializuje z prázdného {}, new T[n]: výchozí inicializace
        const bool valueRest = n.braceInit;
        for (std::int64_t i = static_cast<std::int64_t>(n.args.size()); i < count; ++i)
            elems.push_back(needsRuntimeInit(t) ? freshObject(t, valueRest, n.loc) : initializeValue(t, valueRest));
        Address a = memory_.allocate(Value::aggregate(t->name + "[]", std::move(elems)), true, n.loc);
        memory_.setArrayAlloc(a.block, true);
        a.path.push_back(0);
        return Value::pointer(a, t->name);
    }
    if (n.ctorBinding.ctor || (n.args.empty() && hasRunnableDefault(t))) {
        Address a = memory_.allocate(initializeValue(t, false), true, n.loc);
        memory_.setArrayAlloc(a.block, false);
        if (n.ctorBinding.ctor) runCtorAt(a, t, n.args, n.ctorBinding, n.loc);
        else defaultConstructAt(a, t, n.loc);
        return Value::pointer(a, t->name);
    }
    Value v;
    if (n.listInit) v = evalInitList(static_cast<const InitListExpr&>(*n.listInit), t);
    else if (n.valueInit) v = construct(t, n.args);
    else v = freshObject(t, false, n.loc);
    Address a = memory_.allocate(std::move(v), true, n.loc);
    memory_.setArrayAlloc(a.block, false);
    return Value::pointer(a, t->name);
}

void Interpreter::evalDelete(const DeleteExpr& d) {
    Value p = eval(*d.operand);
    const Address& a = p.address();
    if (a.isNull()) return;   // delete nullptr nic nedělá
    if (!memory_.isLive(a))
        fail(RuntimeErrorKind::Segfault, d.loc, {"Segfault! delete už uvolněné paměti (dvojité delete / dangling pointer)",
                                                 "Segfault! delete of already freed memory (double delete / dangling pointer)"},
             {"Po delete nastav ukazatel na nullptr, ať ho omylem nepoužiješ znovu.", "Set the pointer to nullptr after delete."});
    if (a.block == familiar_.block && a.generation == familiar_.generation)
        fail(RuntimeErrorKind::Segfault, d.loc, {"Pomocníka už vlastní svět.", "The world already owns this familiar."});
    if (memory_.block(a.block).smart)
        fail(RuntimeErrorKind::Segfault, d.loc, {"tuhle paměť vlastní chytrý ukazatel – uvolní ji sám, delete je chyba (dvojité uvolnění)",
                                                 "this memory is owned by a smart pointer – it frees it itself, delete is a double free"},
             {"U std::unique_ptr / std::shared_ptr se delete nepíše vůbec (RAII).", "Never call delete on memory owned by a smart pointer (RAII)."});
    if (!memory_.isHeap(a.block))
        fail(RuntimeErrorKind::Segfault, d.loc, {"Segfault! delete adresy, která nepochází z new (proměnná na zásobníku)",
                                                 "Segfault! delete of an address that did not come from new"},
             {"delete patří jen k paměti vytvořené přes new.", "delete only belongs to memory created with new."});
    bool arr = memory_.isArrayAlloc(a.block);
    if (arr != d.isArray)
        fail(RuntimeErrorKind::Segfault, d.loc,
             {arr ? "pole z new[] se uvolňuje delete[] – nesoulad je nedefinované chování" : "delete[] patří jen k new[] – nesoulad je nedefinované chování",
              arr ? "an array from new[] must be freed with delete[] – mismatch is undefined behaviour"
                  : "delete[] only matches new[] – mismatch is undefined behaviour"});
    bool start = arr ? (a.path.size() == 1 && a.path[0] == 0) : a.path.empty();
    if (!start)
        fail(RuntimeErrorKind::Segfault, d.loc, {"delete musí dostat přesně ukazatel vrácený z new (ne posunutý)",
                                                 "delete needs exactly the pointer returned by new (not an offset one)"});
    Address root;
    root.block = a.block;
    root.generation = a.generation;
    if (!arr && d.operand->type && d.operand->type->kind == Type::Kind::Pointer) {
        const TypeRef& st = d.operand->type->elem;
        const StructInfo* dyn = recordOf(memory_.resolve(root, d.loc));
        if (st && st->kind == Type::Kind::Struct && dyn && dyn != st->structInfo && !st->structInfo->virtualDtor)
            fail(RuntimeErrorKind::Segfault, d.loc,
                 {"delete objektu " + q(dyn->name) + " přes ukazatel na předka " + q(st->name) + " bez virtuálního destruktoru – nedefinované chování",
                  "deleting a " + q(dyn->name) + " through a pointer to base " + q(st->name) + " without a virtual destructor – undefined behaviour"},
                 {"Dej předkovi virtual ~" + st->name + "() (stačí = default).", "Give the base virtual ~" + st->name + "() (= default is enough)."});
    }
    destroyAt(root, d.loc);   // destruktor (u delete[] všech prvků od konce)
    Value gone = memory_.resolve(root, d.loc);
    memory_.release(a.block);
    releaseValue(gone);
}

Interpreter::Flow Interpreter::execRangeFor(const RangeForStmt& r) {
    Address range;
    if (r.range->lvalue) {
        range = addressOf(*r.range);
    } else {
        range = memory_.allocate(eval(*r.range), false, r.loc);
        declareSlot(r.rangeSlot, Value(), r.loc);       // jen aby blok uvolnilo releaseRange
        releaseSlot(r.rangeSlot);
        frame().slots[static_cast<size_t>(r.rangeSlot)] = range;
        frame().owned[static_cast<size_t>(r.rangeSlot)] = 1;
    }
    const bool isString = r.range->type && r.range->type->kind == Type::Kind::String;
    Flow result = Flow::Normal;
    LoopGuard guard(*this);
    for (size_t i = 0;; ++i) {
        const Value& c = memory_.resolve(range, r.loc);
        size_t size = isString ? c.asString().size() : c.elements().size();
        if (i >= size) break;
        if (r.varIsRef) {
            Address a = range;
            a.path.push_back(static_cast<int>(i));
            aliasSlot(r.varSlot, a);
        } else {
            Value v = isString ? Value::fromChar(c.asString()[i]) : c.elements()[i];
            if (v.isVoid()) failUninitialized(r.range->loc);
            v = convertValue(v, r.elemType);
            record(r.varLoc, r.varName, r.elemType, v, false);
            declareSlot(r.varSlot, std::move(v), r.loc);
        }
        int before = stats_.actions;
        Flow f = exec(*r.body);
        iterEnd(before);
        if (f == Flow::Break) break;
        if (f == Flow::Return) {
            result = f;
            break;
        }
        tick(r.loc);
        recordStatement(r.loc);
    }
    releaseRange(r.firstSlot, r.endSlot);
    return result;
}

Value Interpreter::evalMethod(const CallExpr& c) {
    if (c.containerOp >= 0) return evalContainer(c);
    const auto& m = static_cast<const MemberExpr&>(*c.callee);
    const NativeMethod& nm = *c.method;
    Value obj = eval(*m.object);
    if (m.arrow) {
        if (obj.kind() == Value::Kind::Object) {
            if (obj.handle() == 0)
                fail(RuntimeErrorKind::Segfault, m.loc,
                     {"Segfault! Volání " + m.name + "() přes nullptr", "Segfault! Calling " + m.name + "() through nullptr"},
                     {"Ukazatel je nullptr – nejdřív zkontroluj: if (e != nullptr)",
                      "The pointer is nullptr – check first: if (e != nullptr)"});
        } else {
            obj = load(obj.address(), m.loc);
        }
    }
    std::vector<Value> args;
    args.reserve(c.args.size());
    for (size_t i = 0; i < c.args.size(); ++i) args.push_back(evalInit(*c.args[i], nm.params[i]));
    if (nm.nativeId >= 0) {
        switch (static_cast<NativeId>(nm.nativeId)) {
        case NativeId::Vec2Length: return Value::fromDouble(std::hypot(obj.elements()[0].asDouble(), obj.elements()[1].asDouble()));
        case NativeId::Vec2Normalized: {
            double x = obj.elements()[0].asDouble(), y = obj.elements()[1].asDouble();
            double len = std::hypot(x, y);
            return len > 0 ? Value::vec2(x / len, y / len) : Value::vec2(0, 0);
        }
        case NativeId::Vec2Dot:
            return Value::fromDouble(obj.elements()[0].asDouble() * args[0].elements()[0].asDouble() +
                                     obj.elements()[1].asDouble() * args[0].elements()[1].asDouble());
        case NativeId::Vec2Rotate: {
            double a = args[0].asDouble() * 3.14159265358979323846 / 180.0;
            double x = obj.elements()[0].asDouble(), y = obj.elements()[1].asDouble();
            return Value::vec2(x * std::cos(a) - y * std::sin(a), x * std::sin(a) + y * std::cos(a));
        }
        case NativeId::WorldSummon:
            summon(args[0], obj, c.loc);
            return Value();
        case NativeId::WorldDistance:
            return Value::fromDouble(std::hypot(args[0].elements()[0].asDouble() - args[1].elements()[0].asDouble(),
                                                args[0].elements()[1].asDouble() - args[1].elements()[1].asDouble()));
        }
    }
    args.insert(args.begin(), obj);
    return callHost(nm.hostName, std::move(args), nm.ret, c.loc);
}

std::string Interpreter::format(const Value& v) const {
    switch (v.kind()) {
    case Value::Kind::Enum: return prog_.enumName(v.typeName(), v.enumOrdinal());
    case Value::Kind::Object:
        return v.handle() == 0 ? "nullptr" : v.typeName() + "#" + std::to_string(v.handle());
    case Value::Kind::Aggregate: {
        bool vec = v.typeName() == "Vec2";
        std::string s = vec ? "(" : "{";
        for (size_t i = 0; i < v.elements().size(); ++i) {
            if (i) s += ", ";
            s += format(v.elements()[i]);
        }
        return s + (vec ? ")" : "}");
    }
    default: return v.toString();
    }
}

Value Interpreter::evalBuiltin(const CallExpr& c) {
    const BuiltinFunction& f = prog_.api.functions[static_cast<size_t>(c.builtinId)];
    std::vector<Value> args;
    args.reserve(c.args.size());
    for (size_t i = 0; i < c.args.size(); ++i)
        args.push_back(f.variadic ? eval(*c.args[i]) : evalInit(*c.args[i], f.params[i]));
    switch (f.id) {
    case BuiltinId::Print: {
        std::string line;
        for (const auto& a : args) line += format(a);
        output_ += line + "\n";
        callHost("print", {Value::fromString(line)}, nullptr, c.loc);
        return Value();
    }
    case BuiltinId::Rand: {
        std::int64_t lo = args[0].asInt(), hi = args[1].asInt();
        if (lo > hi) std::swap(lo, hi);
        auto range = static_cast<std::uint64_t>(hi - lo + 1);
        return Value::fromInt(static_cast<std::int32_t>(lo + static_cast<std::int64_t>(rng_.next() % range)));
    }
    case BuiltinId::AbsInt: return checkedInt(std::llabs(static_cast<std::int64_t>(args[0].asInt())), c.loc);
    case BuiltinId::AbsDouble: return Value::fromDouble(std::fabs(args[0].asDouble()));
    case BuiltinId::MinInt: return Value::fromInt(std::min(args[0].asInt(), args[1].asInt()));
    case BuiltinId::MinDouble: return Value::fromDouble(std::min(args[0].asDouble(), args[1].asDouble()));
    case BuiltinId::MaxInt: return Value::fromInt(std::max(args[0].asInt(), args[1].asInt()));
    case BuiltinId::MaxDouble: return Value::fromDouble(std::max(args[0].asDouble(), args[1].asDouble()));
    case BuiltinId::ClampInt:
        return Value::fromInt(std::max(args[1].asInt(), std::min(args[2].asInt(), args[0].asInt())));
    case BuiltinId::ClampDouble:
        return Value::fromDouble(std::max(args[1].asDouble(), std::min(args[2].asDouble(), args[0].asDouble())));
    case BuiltinId::Sqrt: return Value::fromDouble(std::sqrt(args[0].asDouble()));
    case BuiltinId::Pow: return Value::fromDouble(std::pow(args[0].asDouble(), args[1].asDouble()));
    case BuiltinId::Floor: return Value::fromDouble(std::floor(args[0].asDouble()));
    case BuiltinId::Ceil: return Value::fromDouble(std::ceil(args[0].asDouble()));
    case BuiltinId::Round: return Value::fromDouble(std::round(args[0].asDouble()));
    case BuiltinId::Sin: return Value::fromDouble(std::sin(args[0].asDouble()));
    case BuiltinId::Cos: return Value::fromDouble(std::cos(args[0].asDouble()));
    case BuiltinId::Atan2: return Value::fromDouble(std::atan2(args[0].asDouble(), args[1].asDouble()));
    case BuiltinId::ToString:
        return Value::fromString(args[0].kind() == Value::Kind::Int ? std::to_string(args[0].asInt()) : format(args[0]));
    case BuiltinId::Host: return callHost(f.hostName, std::move(args), f.ret, c.loc);
    }
    return Value();
}

void Interpreter::summon(const Value& object, const Value& world, SourceLoc loc) {
    if (!allowSummon_ || hasFamiliar())
        fail(RuntimeErrorKind::HostFailure, loc, {"Jedno seslání může přivolat jednoho pomocníka.", "One cast can summon one familiar."});
    if (object.kind() != Value::Kind::Pointer || !memory_.isLive(object.address()) ||
        !object.address().path.empty() || !memory_.isHeap(object.address().block) ||
        memory_.isArrayAlloc(object.address().block) || memory_.block(object.address().block).smart)
        fail(RuntimeErrorKind::HostFailure, loc,
             {"Pomocník musí být samostatný objekt z new.", "A familiar must be an individual object allocated with new."});
    const auto base = prog_.types.findNamed("Familiar");
    const auto* type = recordOf(memory_.resolve(object.address(), loc));
    while (type && type != base->structInfo) type = type->base;
    if (!type)
        fail(RuntimeErrorKind::HostFailure, loc,
             {"Objekt musí dědit z Familiar.", "The object must derive from Familiar."});
    familiar_ = object.address();
    familiarWorld_ = world;
    callHost("World.summon", {world}, nullptr, loc);
}

void Interpreter::destroyFamiliar(SourceLoc loc) {
    if (!hasFamiliar()) return;
    Address self = familiar_;
    destroyAt(self, loc);
    Value value = memory_.resolve(self, loc);
    memory_.release(self.block);
    releaseValue(value);
    familiar_ = {};
}

void Interpreter::destroyGlobals(SourceLoc loc) {
    if (lifecycle_) {
        frames_.emplace_back();
        for (size_t i = globals_.size(); i-- > 0;)
            if (memory_.isLive(globals_[i])) destroyAt(globals_[i], loc);
        frames_.pop_back();
    }
    for (const Address& address : globals_) {
        if (!memory_.isLive(address)) continue;
        Value value = memory_.resolve(address, loc);
        memory_.release(address.block);
        releaseValue(value);
    }
    globals_.clear();
}

RunResult Interpreter::invokeFamiliar(HostApi& host, bool finalize) {
    RunResult result;
    if (!hasFamiliar()) {
        result.error = RuntimeErrorKind::BadEntry;
        return result;
    }
    const SourceLoc loc{1, 1, 1};
    host_ = &host;
    steps_ = 0;
    stats_ = {};
    limits_.maxSteps = 2000;
    limits_.trace = false;
    output_.clear();
    try {
        if (finalize) {
            destroyFamiliar(loc);
            destroyGlobals(loc);
        } else {
            const auto base = prog_.types.findNamed("Familiar");
            for (const auto* method : base->structInfo->methods) {
                if (method->name != "update") continue;
                callUser(*finalOverrider(*method, familiar_, loc), {familiarWorld_}, {}, loc, &familiar_);
                break;
            }
        }
        consumeTokens(0);
    } catch (const RuntimeError& e) {
        result.error = e.kind;
        result.errors.push_back(makeDiagnostic(prog_.language, e.loc, "runtime", e.message, e.hint));
        familiar_ = {};
    } catch (const ThrownException& e) {
        result.error = RuntimeErrorKind::UncaughtException;
        result.errors.push_back(makeDiagnostic(prog_.language, e.loc, "runtime",
            {"Nezachycená výjimka pomocníka.", "Uncaught exception in familiar."}, {}));
        familiar_ = {};
    }
    detachHost();
    result.stepsUsed = steps_;
    result.stats = stats_;
    result.output = output_;
    result.leakedBlocks = memory_.liveHeapBlocks();
    return result;
}

// ================================================================ vstup

RunResult Interpreter::run(const std::string& entry, std::vector<Value> args) {
    RunResult result;
    auto addError = [&](RuntimeErrorKind kind, SourceLoc loc, const Text& msg, const Text& hint) {
        result.error = kind;
        result.errors.push_back(makeDiagnostic(prog_.language, loc, "runtime", msg, hint));
    };
    auto it = prog_.functionsByName.find(entry);
    const FunctionDecl* fn = nullptr;
    if (it != prog_.functionsByName.end())
        for (const FunctionDecl* f : it->second)
            if (f->params.size() == args.size()) fn = f;
    if (!fn) {
        addError(RuntimeErrorKind::BadEntry, {1, 1, 1},
                 it == prog_.functionsByName.end()
                     ? Text{"chybí funkce " + q(entry), "function " + q(entry) + " is missing"}
                     : Text{"funkce " + q(entry) + " má jiný počet parametrů", "function " + q(entry) + " has a different number of parameters"},
                 {});
        return result;
    }
    try {
        // globální proměnné
        globals_.assign(static_cast<size_t>(prog_.globalCount), Address{});
        for (const auto& st : prog_.unit->structs)
            if (st->info && (st->info->needsDtor || st->info->needsCopyCall)) lifecycle_ = true;
        for (const auto& st : prog_.unit->instantiatedStructs)
            if (st->info && (st->info->needsDtor || st->info->needsCopyCall)) lifecycle_ = true;
        Frame globalFrame;
        frames_.push_back(std::move(globalFrame));
        for (const auto& g : prog_.unit->globals) execDecl(*g, true);
        frames_.pop_back();

        std::vector<Address> refs(fn->params.size());
        std::vector<Value> values(fn->params.size());
        for (size_t i = 0; i < fn->params.size(); ++i) {
            const Param& p = fn->params[i];
            // testy questů zadávají znak jako jednopísmenný řetězec ("h" → 'h')
            if (p.type->kind == Type::Kind::Char && args[i].kind() == Value::Kind::String && args[i].asString().size() == 1)
                args[i] = Value::fromChar(args[i].asString()[0]);
            Value v = convertValue(args[i], p.type);
            if (p.isRef && p.type->kind != Type::Kind::HostClass) refs[i] = memory_.allocate(v, false, p.loc);
            values[i] = std::move(v);
        }
        result.returnValue = callUser(*fn, values, refs, fn->loc);
        result.refArgs.resize(fn->params.size());
        for (size_t i = 0; i < fn->params.size(); ++i)
            result.refArgs[i] = refs[i].isNull() ? values[i] : load(refs[i], fn->loc);
        allowSummon_ = false;
        consumeTokens(0);
        for (const Address& ref : refs)
            if (memory_.isLive(ref)) memory_.release(ref.block);
        if (!limits_.keepFamiliar || !hasFamiliar()) {
            destroyFamiliar(fn->loc);
            destroyGlobals(fn->loc);
        }
    } catch (const RuntimeError& e) {
        addError(e.kind, e.loc, e.message, e.hint);
    } catch (const ThrownException& ex) {
        std::string what = exceptionText(ex);
        std::string type = ex.type ? ex.type->name : "?";
        addError(RuntimeErrorKind::UncaughtException, ex.loc,
                 {"nezachycená výjimka " + type + (what.empty() ? "" : ": " + what) + " – program skončil (v C++ std::terminate)",
                  "uncaught exception " + type + (what.empty() ? "" : ": " + what) + " – the program ended (std::terminate in C++)"},
                 {"Obal volání, které může selhat, do try { … } catch (const " + type + "& e) { … }.",
                  "Wrap the call that can fail in try { … } catch (const " + type + "& e) { … }."});
    }
    result.stepsUsed = steps_;
    result.stats = stats_;
    result.output = output_;
    result.leakedBlocks = memory_.liveHeapBlocks();
    result.trace = std::move(trace_);
    result.traceTruncated = traceTruncated_;
    return result;
}

} // namespace

// ================================================================ veřejné pomocné funkce

Value defaultValue(const TypeRef& type) {
    if (!type) return Value();
    switch (type->kind) {
    case Type::Kind::Int: return Value::fromInt(0);
    case Type::Kind::UInt: return Value::fromUInt(0);
    case Type::Kind::LongLong: return Value::fromInt64(0);
    case Type::Kind::Double: return Value::fromDouble(0.0);
    case Type::Kind::Bool: return Value::fromBool(false);
    case Type::Kind::Char: return Value::fromChar('\0');
    case Type::Kind::String: return Value::fromString("");
    case Type::Kind::Enum: return Value::enumValue(type->name, 0);
    case Type::Kind::HostClass: return Value::object(type->name, 0);
    case Type::Kind::Pointer:
        if (type->isHostPointer()) return Value::object(type->elem->name, 0);
        return Value::null();
    case Type::Kind::Null: return Value::null();
    case Type::Kind::Struct:
    case Type::Kind::Array: return initializeValue(type, true);
    case Type::Kind::Vector: return Value::aggregate(type->name, {});
    case Type::Kind::SmartPtr: return Value::smartPointer(Address{}, type->elem->name, type->sharedPtr ? 2 : 1);
    case Type::Kind::Function: return Value::function(-1);
    default: return Value();
    }
}

Value convertValue(const Value& v, const TypeRef& to) {
    if (!to) return v;
    using K = Type::Kind;
    switch (to->kind) {
    case K::Int: return v.isNumeric() || v.kind() == Value::Kind::Enum ? Value::fromInt(v.asInt()) : v;
    case K::UInt: return v.isNumeric() ? Value::fromUInt(v.asUInt()) : v;
    case K::LongLong: return v.isNumeric() || v.kind() == Value::Kind::Enum ? Value::fromInt64(v.asInt64()) : v;
    case K::Double: return v.isNumeric() || v.kind() == Value::Kind::Enum ? Value::fromDouble(v.asDouble()) : v;
    case K::Bool: return Value::fromBool(v.asBool());
    case K::Char: return v.isNumeric() ? Value::fromChar(v.asChar()) : v;
    case K::Enum:
        if (v.kind() == Value::Kind::Enum) return v;
        if (v.isNumeric()) return Value::enumValue(to->name, v.asInt());
        return v;
    case K::Pointer:
        if (to->isHostPointer()) {
            if (v.kind() == Value::Kind::Pointer) return Value::object(to->elem->name, 0);
            // hostitel (GDScript) předává herní objekty jako celočíselné ID
            if (v.isNumeric() || v.isVoid()) return Value::object(to->elem->name, v.isVoid() ? 0 : v.asInt());
            return v;
        }
        return v;
    case K::HostClass:
        if (v.kind() == Value::Kind::Pointer) return Value::object(to->name, 0);
        if (v.isNumeric()) return Value::object(to->name, v.asInt());
        return v;
    case K::Struct:
        // Predek p = potomek; – kopie jen části předka (slicing)
        if (v.kind() == Value::Kind::Aggregate && to->structInfo && !to->structInfo->builtin && v.fieldNames() &&
            v.typeName() != to->name && v.elements().size() >= to->structInfo->fields.size()) {
            std::vector<Value> part(v.elements().begin(), v.elements().begin() + static_cast<std::ptrdiff_t>(to->structInfo->fields.size()));
            return Value::aggregate(to->name, std::move(part), to->structInfo->fieldNames);
        }
        return v;
    case K::SmartPtr:
        if (v.kind() == Value::Kind::Pointer && v.smartKind() == 0 && v.address().isNull())   // = nullptr
            return Value::smartPointer(Address{}, to->elem->name, to->sharedPtr ? 2 : 1);
        return v;
    case K::Vector:
        if (v.kind() == Value::Kind::Aggregate && to->elem) {
            Value copy = v;
            for (auto& e : copy.elements()) e = convertValue(e, to->elem);
            return copy;
        }
        return v;
    default: return v;
    }
}

RunResult execute(const Program& program, const std::string& entry, std::vector<Value> args, HostApi& host,
                  const RunLimits& limits) {
    if (!limits.keepFamiliar || !program.impl()->types.findNamed("Familiar")) {
        Interpreter interp(program, host, limits);
        return interp.run(entry, std::move(args));
    }
    auto session = std::make_shared<Interpreter>(program, host, limits);
    auto result = session->run(entry, std::move(args));
    session->detachHost();
    if (result.ok() && session->hasFamiliar()) result.familiar = std::move(session);
    return result;
}

} // namespace cpplite::detail
