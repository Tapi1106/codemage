#pragma once

// cpplite – bezpečný interpret podmnožiny C++ pro hru CodeMage.
//
// Zdrojový kód → Lexer → Parser (AST) → Sémantická analýza → tree-walking interpret.
// Nikdy se nespouští nativní kód; běh je omezený počtem kroků, hloubkou rekurze
// a velikostí simulované haldy a je plně deterministický.

#include "cpplite/value.hpp"
#include "cpplite/version.hpp"

#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace cpplite {

enum class Language { Czech, English };

enum class Severity { Error, Warning, Note };

struct Diagnostic {
    int line = 0;          // 1-based
    int col = 0;           // 1-based, ve znacích (UTF-8 code points)
    int length = 1;        // délka podtržení ve znacích
    std::string message;
    std::string hint;      // volitelná nápověda
    std::string code;      // strojově čitelný kód, např. "missing_semicolon", "feature_locked.loops"
    Severity severity = Severity::Error;
};

// Které prvky jazyka má hráč odemčené. Herní API (Mage, World, Enemy*, Spell, Vec2, ...)
// je dostupné vždy – flagy zamykají jen konstrukce, které hráč tvoří sám (viz Decisions D-004).
struct FeatureFlags {
    bool conditions = false;  // fáze 2: if/else, switch, ?:
    bool loops = false;       // fáze 3: for, while, do-while, break, continue
    bool functions = false;   // fáze 4: vlastní funkce, přetěžování, rekurze, const
    bool strings = false;     // fáze 5: std::string (char je dostupný od fáze 1)
    bool arrays = false;      // fáze 5: pole, std::vector, range-based for
    bool references = false;  // fáze 6: vlastní reference &
    bool pointers = false;    // fáze 6: ukazatele, new/delete, nullptr, &x, *p
    bool classes = false;     // fáze 7: struct, class, metody, dědičnost, virtual
    bool templates = false;   // fáze 8: šablony funkcí
    bool lambdas = false;     // fáze 8: lambdy, algoritmy (std::sort, std::find, std::count_if)
    // Svitky (DESIGN 3.4): povolené funkce herního API ("Mage.shoot", "wait", "print", "level", ...).
    // Prázdný seznam = vše povoleno. Matematika (std::…) a nativní metody Vec2 jsou povolené vždy.
    std::vector<std::string> allowedApi;

    static FeatureFlags none() { return {}; }
    static FeatureFlags all();
    static FeatureFlags forPhase(int phase);  // 1..8, vše do dané fáze včetně
};

struct RunLimits {
    int maxSteps = 100000;      // vyhodnocených uzlů na jedno spuštění
    int maxDepth = 256;         // hloubka volání (rekurze)
    int maxHeapBlocks = 1024;   // současně živých bloků na simulované haldě
    std::uint64_t seed = 1;     // seed pro rand()
    bool trace = false;         // zaznamenávat hodnoty proměnných (panel proměnných v editoru)
    int maxTrace = 500;         // max. počet záznamů
    std::string input;          // standardní vstup pro std::cin (čísla a slova oddělená mezerami)
    bool keepFamiliar = false;  // živé seslání může převzít přivolaného pomocníka
    bool traceStatements = false;  // při trace zaznamená i vstup do prováděného příkazu
};

// Herní API – implementuje ho hostitel (Godot strana nebo testy).
// fn má tvar "Typ.metoda" (např. "Mage.shoot", args[0] je objekt) nebo "funkce" (např. "wait").
class HostApi {
public:
    virtual ~HostApi() = default;
    virtual Value call(const std::string& fn, const std::vector<Value>& args) = 0;
};

// Hostitel může touto výjimkou ohlásit chybu volání (zobrazí se hráči jako chyba kouzla).
class HostError : public std::runtime_error {
public:
    using std::runtime_error::runtime_error;
};

namespace detail { struct CompiledProgram; }

// Výsledek kompilace (AST + tabulky symbolů). Kopírování je levné (sdílená data).
class Program {
public:
    static Program compile(const std::string& source, const FeatureFlags& flags,
                           std::vector<Diagnostic>& out, Language language = Language::Czech);

    bool ok() const;
    bool hasFunction(const std::string& name) const;
    Language language() const;

    // Výchozí hodnota vestavěné struktury (Spell, Damage, Vec2, ...) – pro hostitele.
    static Value makeStruct(const std::string& typeName);

    const detail::CompiledProgram* impl() const { return impl_.get(); }

private:
    std::shared_ptr<const detail::CompiledProgram> impl_;
};

enum class RuntimeErrorKind {
    None,
    StepLimit,        // „Kouzlo se zacyklilo“
    DepthLimit,       // příliš hluboká rekurze
    HeapLimit,        // došla simulovaná paměť
    Segfault,         // nullptr, dangling pointer, mimo pole
    DivisionByZero,
    MissingReturn,
    HostFailure,
    BadEntry,         // vstupní funkce neexistuje / špatné argumenty
    InvalidProgram,   // program se nezkompiloval
    Overflow,         // přetečení signed int – v C++ nedefinované chování
    Uninitialized,    // čtení neinicializované proměnné – v C++ nedefinované chování
    UncaughtException,   // výjimka, kterou nikdo nezachytil (v C++ std::terminate)
    MemoryLeak,          // jen runTests s noLeaks: po návratu zůstala neuvolněná paměť na haldě
};

// Jeden záznam panelu proměnných: deklarace nebo přiřazení pojmenované proměnné.
struct TraceEntry {
    int line = 0;
    int step = 0;          // pořadí kroku interpretu (roste)
    int depth = 0;         // hloubka volání (1 = vstupní funkce)
    std::string function;  // jméno funkce
    std::string name;      // "sila", "s.damage"
    std::string type;      // "int", "double", ...
    std::string value;     // textová podoba ("?" = neinicializovaná)
    bool declaration = false;
    bool statement = false;  // začátek příkazu bez vlastního záznamu proměnné
    std::string condition;   // if, while, for nebo do, pokud jde o výsledek podmínky
};

// Statistiky běhu pro klasifikaci kouzel (DESIGN 3.10): typ se určuje z chování, ne z textu.
struct RunStats {
    int actions = 0;                   // volání herních akcí (void metody/funkce kromě wait/print)
    int maxProductiveIterations = 0;   // nejvíc iterací jednoho cyklu, ve kterých proběhla akce
    bool nestedProductiveLoops = false;// vnořený cyklus s ≥2 produktivními iteracemi uvnitř takového cyklu
    int maxRecursionDepth = 0;         // nejvíc současných volání téže funkce
    int recursiveActions = 0;          // akce provedené uvnitř rekurze (hloubka ≥ 2)
};

class FamiliarSession;

struct RunResult {
    Value returnValue;
    std::vector<Diagnostic> errors;
    int stepsUsed = 0;
    RuntimeErrorKind error = RuntimeErrorKind::None;
    std::vector<Value> refArgs;   // konečné hodnoty argumentů předaných referencí (např. Spell&)
    std::string output;           // výstup print()
    int leakedBlocks = 0;         // bloky na haldě, které nikdo neuvolnil (memory leak)
    RunStats stats;
    std::vector<TraceEntry> trace;
    bool traceTruncated = false;
    std::shared_ptr<FamiliarSession> familiar;

    bool ok() const { return error == RuntimeErrorKind::None; }
};

// Jeden pomocník a jeho paměť. Hostitel nastaví délku života a periodu volání.
class FamiliarSession {
public:
    virtual ~FamiliarSession() = default;
    virtual RunResult update(HostApi& host) = 0;
    virtual RunResult finish(HostApi& host) = 0;
};

RunResult run(const Program& program, const std::string& entry, std::vector<Value> args,
              HostApi& host, const RunLimits& limits = {});

// Počet příkazů (ne fyzických řádků) – pro limity řádků předmětů. Podpisy funkcí,
// závorky a komentáře se nepočítají. Bez názvu funkce sečte všechny funkce programu.
int countStatements(const Program& program);
int countStatements(const Program& program, const std::string& function);

// Počet změněných tokenů mezi dvěma verzemi kódu (Hack Points při hackování kouzel bossů).
int tokenDiff(const std::string& before, const std::string& after);

// „Vysvětli řádek“ (DESIGN_ONBOARDING §5): česká věta o tom, co dělá příkaz začínající na řádku.
// Generuje se šablonou z AST (žádná AI). Prázdný řetězec = na řádku není co vysvětlit.
std::string explainLine(const Program& program, int line);

// ---------------------------------------------------------------- TestRunner (DESIGN 2.3)

struct TestCase {
    std::vector<Value> args;
    Value expect;                 // Void = neporovnávat návratovou hodnotu
    std::string expectOutput;     // prázdné = neporovnávat výstup print
    bool visible = true;
    std::string category;         // u skrytých testů nápověda, o jaký vstup jde („záporná čísla“)
};

struct TestConstraints {
    int maxStatements = -1;       // -1 = bez limitu
    int maxSteps = 100000;        // na jeden test
    std::vector<std::string> mustUse;    // konstrukce, které kód musí obsahovat („for“, „if“, …)
    std::vector<std::string> forbidden;  // konstrukce, které kód nesmí obsahovat
    bool noLeaks = false;         // test selže, když po návratu zůstane neuvolněná paměť (new bez delete)
};

struct TestResult {
    bool passed = false;
    bool visible = true;
    std::string category;
    Value actual;
    std::string actualOutput;
    RuntimeErrorKind error = RuntimeErrorKind::None;
    std::string message;
};

struct TestRunResult {
    bool passed = false;
    std::vector<TestResult> results;
    std::vector<std::string> constraintViolations;
    int statements = 0;
};

TestRunResult runTests(const Program& program, const std::string& entry, const std::vector<TestCase>& tests,
                       const TestConstraints& constraints, HostApi& host);

// Konstrukce použité v kódu: if, switch, ternary, for, while, do, break, continue, return, call,
// recursion-capable (vlastní funkce), pointer, new, delete, array, lambda, class, cast.
std::set<std::string> usedConstructs(const Program& program);

} // namespace cpplite
