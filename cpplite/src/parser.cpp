#include "parser.hpp"

#include "lexer.hpp"

#include <optional>

namespace cpplite::detail {

namespace {

// Interní signál: syntaktická chyba – parser se zotaví na nejbližší synchronizační bod.
struct ParseAbort {};

constexpr int kMaxErrors = 25;

class Parser {
public:
    Parser(std::vector<Token> tokens, Language lang, std::vector<Diagnostic>& diags,
           const std::set<std::string>& knownTypes)
        : tokens_(std::move(tokens)), lang_(lang), diags_(diags), knownTypes_(knownTypes) {}

    std::unique_ptr<TranslationUnit> parseUnit();

private:
    // ------------------------------------------------------------ tokeny
    const Token& cur() const { return tokens_[pos_]; }
    const Token& peekTok(int n = 1) const {
        size_t i = pos_ + static_cast<size_t>(n);
        return i < tokens_.size() ? tokens_[i] : tokens_.back();
    }
    const Token& prev() const { return tokens_[pos_ > 0 ? pos_ - 1 : 0]; }
    bool check(TokenKind k) const { return cur().kind == k; }
    bool atEnd() const { return check(TokenKind::End); }
    const Token& advance() {
        if (!atEnd()) ++pos_;
        return prev();
    }
    bool match(TokenKind k) {
        if (!check(k)) return false;
        advance();
        return true;
    }

    SourceLoc spanFrom(SourceLoc start) const {
        const Token& last = prev();
        SourceLoc l = start;
        if (last.line == start.line && last.col + last.length > start.col)
            l.length = last.col + last.length - start.col;
        return l;
    }

    // ------------------------------------------------------------ chyby
    void report(SourceLoc loc, const char* code, Text msg, Text hint = {}) {
        if (speculating_ > 0) throw ParseAbort{};
        if (errorCount_ >= kMaxErrors) throw ParseAbort{};
        // Dvě chyby na stejném místě jsou jen šum.
        if (!diags_.empty() && diags_.back().line == loc.line && diags_.back().col == loc.col) return;
        ++errorCount_;
        diags_.push_back(makeDiagnostic(lang_, loc, code, msg, hint));
    }

    [[noreturn]] void fail(SourceLoc loc, const char* code, Text msg, Text hint = {}) {
        report(loc, code, std::move(msg), std::move(hint));
        throw ParseAbort{};
    }

    // Místo pro hlášení „chybí X“: za předchozím tokenem, pokud je aktuální token na dalším řádku.
    SourceLoc missingLoc() const {
        if (pos_ > 0 && prev().line < cur().line) return {prev().line, prev().col + prev().length, 1};
        return cur().loc();
    }

    std::string describeCurrent() const {
        if (atEnd()) return lang_ == Language::Czech ? "konec kódu" : "end of code";
        return "'" + cur().text + "'";
    }

    void expect(TokenKind k) {
        if (match(k)) return;
        std::string want = tokenSpelling(k);
        fail(missingLoc(), "expected_token",
             {"očekáváno '" + want + "', nalezeno " + describeCurrent(),
              "expected '" + want + "', found " + describeCurrent()},
             k == TokenKind::RBrace ? Text{"Zkontroluj, že každá '{' má svou '}'.",
                                           "Check that every '{' has a matching '}'."}
                                    : Text{});
    }

    void expectSemicolon() {
        if (match(TokenKind::Semicolon)) return;
        // Zotavení: chování, jako by tam středník byl.
        report(missingLoc(), "missing_semicolon",
               {"chybí středník ';' za výrazem", "missing semicolon ';' after expression"},
               {"Každý příkaz v C++ končí středníkem.", "Every statement in C++ ends with a semicolon."});
        if (pos_ > 0 && prev().line == cur().line && !check(TokenKind::RBrace)) throw ParseAbort{};
    }

    std::string expectIdentifier(const char* whatCs, const char* whatEn) {
        if (check(TokenKind::Identifier)) return advance().text;
        fail(missingLoc(), "expected_identifier",
             {std::string("očekáváno ") + whatCs + ", nalezeno " + describeCurrent(),
              std::string("expected ") + whatEn + ", found " + describeCurrent()});
    }

    void syncStatement() {
        while (!atEnd()) {
            if (match(TokenKind::Semicolon)) return;
            if (check(TokenKind::RBrace)) return;
            if (check(TokenKind::LBrace)) {
                skipBalanced();
                return;
            }
            advance();
        }
    }

    void skipBalanced() {
        int depth = 0;
        while (!atEnd()) {
            if (check(TokenKind::LBrace)) ++depth;
            if (check(TokenKind::RBrace)) {
                --depth;
                if (depth <= 0) {
                    advance();
                    return;
                }
            }
            advance();
        }
    }

    void syncTopLevel() {
        int depth = 0;
        while (!atEnd()) {
            if (check(TokenKind::LBrace)) ++depth;
            if (check(TokenKind::RBrace)) {
                advance();
                if (--depth <= 0) {
                    match(TokenKind::Semicolon);
                    return;
                }
                continue;
            }
            if (check(TokenKind::Semicolon) && depth == 0) {
                advance();
                return;
            }
            advance();
        }
    }

    // ------------------------------------------------------------ typy
    bool isKnownType(const std::string& name) const {
        if (knownTypes_.count(name) || structNames_.count(name) || structTemplateNames_.count(name)) return true;
        for (const auto& scope : templateScopes_)
            if (scope.count(name)) return true;
        return false;
    }

    static bool isTypeKeyword(TokenKind k) {
        switch (k) {
        case TokenKind::KwInt: case TokenKind::KwDouble: case TokenKind::KwFloat:
        case TokenKind::KwBool: case TokenKind::KwVoid: case TokenKind::KwAuto:
        case TokenKind::KwChar: case TokenKind::KwLong: case TokenKind::KwShort:
        case TokenKind::KwUnsigned: case TokenKind::KwSigned:
            return true;
        default: return false;
        }
    }

    static bool isStdTypeName(const std::string& n) {
        return n == "string" || n == "vector" || n == "function" || n == "array" || n == "unique_ptr" || n == "shared_ptr" || n == "ostream" || n == "istream" ||
               isStdException(n) || isStdContainer(n);
    }
    static bool isStdContainer(const std::string& n) {
        return n == "map" || n == "set" || n == "unordered_map" || n == "unordered_set" || n == "pair" || n == "initializer_list" ||
               n == "optional" || n == "nullopt_t";
    }
    static bool isStdException(const std::string& n) {
        return n == "exception" || n == "runtime_error" || n == "logic_error" || n == "out_of_range" || n == "invalid_argument" || n == "length_error" || n == "domain_error" || n == "overflow_error" || n == "underflow_error" || n == "range_error";
    }

    bool isStdTypeAhead() const {
        // po „using namespace std;“ i bez předpony: vector<int>, string
        if (usingStd_ && check(TokenKind::Identifier) && isStdTypeName(cur().text) && !peekTok().is(TokenKind::ColonColon) &&
            !peekTok().is(TokenKind::LParen))
            return true;
        if (!(check(TokenKind::Identifier) && cur().text == "std" && peekTok().is(TokenKind::ColonColon)))
            return false;
        const std::string& n = peekTok(2).text;
        return n == "string" || n == "vector" || n == "function" || n == "array" || n == "unique_ptr" || n == "shared_ptr" || n == "ostream" || n == "istream" ||
               isStdException(n) || isStdContainer(n);
    }

    // Začíná na aktuální pozici jednoznačně typ? (klíčové slovo, std:: typ, známé jméno typu)
    bool definitelyTypeAhead() const {
        if (isTypeKeyword(cur().kind) || check(TokenKind::KwConst)) return true;
        if (isStdTypeAhead()) return true;
        return check(TokenKind::Identifier) && isKnownType(cur().text) && !peekTok().is(TokenKind::ColonColon);
    }

    void closeTemplateAngle() {
        if (check(TokenKind::GreaterGreater)) {
            // `>>` v `vector<vector<int>>` – rozdělit na dva tokeny `>`
            // (vložením druhého tokenu – rozdělení přežije i návrat při zkušebním parsování)
            Token second = tokens_[pos_];
            second.kind = TokenKind::Greater;
            second.text = ">";
            second.col += 1;
            second.length = 1;
            tokens_[pos_].kind = TokenKind::Greater;
            tokens_[pos_].text = ">";
            tokens_[pos_].length = 1;
            tokens_.insert(tokens_.begin() + static_cast<std::ptrdiff_t>(pos_) + 1, second);
            advance();
            return;
        }
        expect(TokenKind::Greater);
    }

    // Základ typu bez deklarátoru (bez * a &).
    TypeSpec parseBaseType() {
        TypeSpec t;
        t.loc = cur().loc();
        while (match(TokenKind::KwConst) || match(TokenKind::KwStatic)) {
            if (prev().is(TokenKind::KwConst)) t.isConst = true;
        }
        if (isTypeKeyword(cur().kind)) {
            bool sawInt = false;
            bool sawUnsigned = false;
            int longs = 0;
            std::string name;
            while (isTypeKeyword(cur().kind)) {
                TokenKind k = advance().kind;
                switch (k) {
                case TokenKind::KwInt: sawInt = true; break;
                case TokenKind::KwUnsigned: sawInt = true; sawUnsigned = true; break;
                case TokenKind::KwLong: sawInt = true; ++longs; break;
                case TokenKind::KwShort:
                case TokenKind::KwSigned:
                    sawInt = true; break;
                case TokenKind::KwFloat: case TokenKind::KwDouble: name = "double"; break;
                case TokenKind::KwBool: name = "bool"; break;
                case TokenKind::KwVoid: name = "void"; break;
                case TokenKind::KwAuto: name = "auto"; break;
                case TokenKind::KwChar: name = "char"; break;
                default: break;
                }
                if (!name.empty()) break;
            }
            // long má ve hře 32 bitů (jako int na Windows), long long 64 bitů – viz Kodex „Co je herní a co skutečné C++“
            if (name.empty() && sawInt)
                name = longs >= 2 ? (sawUnsigned ? "unsigned long long" : "long long") : (sawUnsigned ? "unsigned" : "int");
            t.name = name;
        } else if (check(TokenKind::Identifier)) {
            t.name = advance().text;
            while (check(TokenKind::ColonColon) && peekTok().is(TokenKind::Identifier)) {
                advance();
                t.name += "::" + advance().text;
            }
            if (usingStd_ && isStdTypeName(t.name)) t.name = "std::" + t.name;
            if (t.name == "std::array" && check(TokenKind::Less)) {
                // std::array<T, N> – N je číslo nebo jméno konstanty
                advance();
                t.templateArgs.push_back(parseFullType());
                expect(TokenKind::Comma);
                if (check(TokenKind::IntLiteral)) t.arrayLen = static_cast<int>(advance().intValue);
                else t.arrayLenName = expectIdentifier("velikost pole", "array size");
                closeTemplateAngle();
            } else if (structTemplateNames_.count(t.name) && check(TokenKind::Less)) {
                advance();   // Box<int, std::string>
                do t.templateArgs.push_back(parseFullType());
                while (match(TokenKind::Comma));
                closeTemplateAngle();
            } else if ((t.name == "std::vector" || t.name == "std::function" || t.name == "std::unique_ptr" ||
                        t.name == "std::shared_ptr" || t.name == "std::initializer_list") && check(TokenKind::Less)) {
                advance();
                if (t.name == "std::function") {
                    t.isFunctionSig = true;
                    t.templateArgs.push_back(parseFullType());
                    expect(TokenKind::LParen);
                    if (!check(TokenKind::RParen)) {
                        do t.funcParams.push_back(parseFullType());
                        while (match(TokenKind::Comma));
                    }
                    expect(TokenKind::RParen);
                } else {
                    t.templateArgs.push_back(parseFullType());
                }
                closeTemplateAngle();
            }
        } else {
            fail(cur().loc(), "expected_type",
                 {"očekáván typ, nalezeno " + describeCurrent(), "expected a type, found " + describeCurrent()});
        }
        if (match(TokenKind::KwConst)) t.isConst = true;
        t.loc = spanFrom(t.loc);
        return t;
    }

    // Celý typ včetně * a & (parametry, návratové typy, šablony, přetypování).
    TypeSpec parseFullType() {
        TypeSpec t = parseBaseType();
        while (match(TokenKind::Star)) {
            ++t.pointerDepth;
            t.constPointer = match(TokenKind::KwConst);
        }
        if (match(TokenKind::Amp)) t.isRef = true;
        else if (match(TokenKind::AmpAmp)) t.isRef = t.isRvalueRef = true;   // T&& (rvalue reference)
        t.loc = spanFrom(t.loc);
        return t;
    }

    std::optional<TypeSpec> tryParseType(bool full) {
        size_t save = pos_;
        ++speculating_;
        try {
            TypeSpec t = full ? parseFullType() : parseBaseType();
            --speculating_;
            return t;
        } catch (const ParseAbort&) {
            --speculating_;
            pos_ = save;
            return std::nullopt;
        }
    }

    // Je na aktuální pozici deklarace proměnné?
    bool isDeclarationStart() {
        if (isTypeKeyword(cur().kind) || check(TokenKind::KwConst) || check(TokenKind::KwStatic)) return true;
        if (!check(TokenKind::Identifier)) return false;
        if (isStdTypeAhead()) return true;
        size_t save = pos_;
        auto t = tryParseType(true);
        bool result = false;
        if (t && check(TokenKind::Identifier)) {
            // `a * b;` je u neznámého jména výraz, `Foo x;` deklarace (s chybou „neznámý typ“).
            result = (t->pointerDepth == 0 && !t->isRef) || isKnownType(t->name);
        }
        pos_ = save;
        return result;
    }

    // ------------------------------------------------------------ deklarace
    void parseTopLevel(TranslationUnit& unit);
    std::unique_ptr<FunctionDecl> parseFunctionRest(TypeSpec ret, std::string name, SourceLoc nameLoc, bool keepDeclaration = false);
    void parseCtorTail(FunctionDecl& fn);
    std::string parseOperatorSymbol();
    void skipNoexcept() {
        if (check(TokenKind::Identifier) && cur().text == "noexcept") {
            advance();
            if (match(TokenKind::LParen)) { while (!check(TokenKind::RParen) && !atEnd()) advance(); expect(TokenKind::RParen); }
        }
    }
    void parseParams(FunctionDecl& fn);
    std::unique_ptr<DeclStmt> parseDeclRest(TypeSpec base, Declarator first);
    Declarator parseDeclaratorHead();
    void parseDeclaratorTail(Declarator& d);
    void parseStruct(TranslationUnit& unit);
    void parseEnum(TranslationUnit& unit);

    // ------------------------------------------------------------ příkazy
    StmtPtr parseStatement();
    std::unique_ptr<BlockStmt> parseBlock();
    StmtPtr parseIf();
    StmtPtr parseSwitch();
    StmtPtr parseFor();
    StmtPtr parseDeclarationStatement();

    // ------------------------------------------------------------ výrazy
    ExprPtr parseExpression() { return parseAssignment(); }
    ExprPtr parseAssignment();
    ExprPtr parseConditional();
    ExprPtr parseBinary(int minPrec);
    ExprPtr parseUnary();
    ExprPtr parsePostfix(ExprPtr e);
    ExprPtr parsePrimary();
    ExprPtr parseLambda();
    std::vector<std::pair<std::string, SourceLoc>> parseBindingNames();
    StmtPtr makeBindings(const std::vector<std::pair<std::string, SourceLoc>>& names, const std::string& hidden, bool isConst);
    StmtPtr parseBindingDecl();
    int bindingCounter_ = 0;
    ExprPtr parseInitList();
    std::vector<ExprPtr> parseArgs(TokenKind close);

    std::vector<Token> tokens_;
    size_t pos_ = 0;
    Language lang_;
    std::vector<Diagnostic>& diags_;
    const std::set<std::string>& knownTypes_;
    bool usingStd_ = false;   // viděli jsme „using namespace std;“
    std::set<std::string> structNames_;
    std::set<std::string> structTemplateNames_;   // template<…> struct X → X<…> je typ
    std::set<std::string> funcTemplateNames_;     // template<…> T f(…) → f<…>(…)
    bool usesExceptions_ = false;
    bool usesContainers_ = false;
    bool usingStdSeen = false;
public:
    bool usingStdInitial = false;
    std::set<std::string> extraStructTemplates;   // instance šablon: jména šablon z původního kódu
    std::set<std::string> extraFuncTemplates;
private:
    std::vector<std::set<std::string>> templateScopes_;
    int speculating_ = 0;
    int errorCount_ = 0;
    TranslationUnit* unit_ = nullptr;
};

// ================================================================ deklarace

std::unique_ptr<TranslationUnit> Parser::parseUnit() {
    {   // rozdělení `>>` vkládá tokeny – rezerva, aby se vektor nepřesouval (odkazy na tokeny zůstanou platné)
        size_t shifts = 0;
        for (const Token& t : tokens_)
            if (t.kind == TokenKind::GreaterGreater) ++shifts;
        tokens_.reserve(tokens_.size() + shifts + 1);
    }
    auto unit = std::make_unique<TranslationUnit>();
    unit_ = unit.get();
    // Předběžně najdi jména struktur/tříd/enumů, aby šly použít i před definicí.
    for (size_t i = 0; i + 1 < tokens_.size(); ++i) {
        TokenKind k = tokens_[i].kind;
        if ((k == TokenKind::KwStruct || k == TokenKind::KwClass || k == TokenKind::KwEnum) &&
            tokens_[i + 1].kind == TokenKind::Identifier)
            structNames_.insert(tokens_[i + 1].text);
        if (k == TokenKind::KwEnum && tokens_[i + 1].kind == TokenKind::KwClass && i + 2 < tokens_.size())
            structNames_.insert(tokens_[i + 2].text);
        if (k == TokenKind::KwTemplate && tokens_[i + 1].kind == TokenKind::Less) {
            size_t j = i + 2;
            int depth = 1;
            for (; j < tokens_.size() && depth > 0; ++j) {
                if (tokens_[j].kind == TokenKind::Less) ++depth;
                else if (tokens_[j].kind == TokenKind::Greater) --depth;
            }
            if (j + 1 < tokens_.size() && (tokens_[j].kind == TokenKind::KwStruct || tokens_[j].kind == TokenKind::KwClass) &&
                tokens_[j + 1].kind == TokenKind::Identifier) {
                structTemplateNames_.insert(tokens_[j + 1].text);
            } else {
                for (size_t k2 = j; k2 + 1 < tokens_.size(); ++k2) {
                    if (tokens_[k2].kind == TokenKind::LBrace || tokens_[k2].kind == TokenKind::Semicolon) break;
                    if (tokens_[k2].kind == TokenKind::Identifier && tokens_[k2 + 1].kind == TokenKind::LParen) {
                        funcTemplateNames_.insert(tokens_[k2].text);
                        break;
                    }
                }
            }
        }
    }
    if (usingStdInitial) usingStd_ = true;
    for (size_t i = 0; i < tokens_.size(); ++i) {   // výjimky: sémantika připraví std::exception a spol.
        TokenKind k = tokens_[i].kind;
        if (k == TokenKind::KwTry || k == TokenKind::KwThrow || k == TokenKind::KwCatch ||
            (k == TokenKind::Identifier && isStdException(tokens_[i].text) && i >= 2 && tokens_[i - 1].kind == TokenKind::ColonColon &&
             tokens_[i - 2].text == "std"))
            usesExceptions_ = true;
        if (k == TokenKind::Identifier && (isStdContainer(tokens_[i].text) || tokens_[i].text == "make_pair" || tokens_[i].text == "nullopt") && i >= 2 &&
            tokens_[i - 1].kind == TokenKind::ColonColon && tokens_[i - 2].text == "std")
            usesContainers_ = true;
        if (k == TokenKind::KwUsing && i + 2 < tokens_.size() && tokens_[i + 1].kind == TokenKind::KwNamespace && tokens_[i + 2].text == "std")
            usingStdSeen = true;
    }
    for (size_t i = 0; usingStdSeen && i < tokens_.size(); ++i)
        if (tokens_[i].kind == TokenKind::Identifier && (isStdContainer(tokens_[i].text) || tokens_[i].text == "make_pair") &&
            (i == 0 || tokens_[i - 1].kind != TokenKind::ColonColon) && i + 1 < tokens_.size() &&
            (tokens_[i + 1].kind == TokenKind::Less || tokens_[i + 1].kind == TokenKind::LParen))
            usesContainers_ = true;
    if (usesContainers_) {   // std::map<…> a spol. jsou šablony tříd z knihovny (sémantika je doplní)
        for (const char* n : {"map", "set", "unordered_map", "unordered_set", "pair", "optional"}) {
            structTemplateNames_.insert(std::string("std::") + n);
            if (usingStdSeen) structTemplateNames_.insert(n);
        }
        funcTemplateNames_.insert("std::make_pair");
        if (usingStdSeen) funcTemplateNames_.insert("make_pair");
    }
    structTemplateNames_.insert(extraStructTemplates.begin(), extraStructTemplates.end());
    funcTemplateNames_.insert(extraFuncTemplates.begin(), extraFuncTemplates.end());
    while (!atEnd() && errorCount_ < kMaxErrors) {
        size_t before = pos_;
        try {
            parseTopLevel(*unit);
        } catch (const ParseAbort&) {
            if (errorCount_ >= kMaxErrors) break;
            syncTopLevel();
        }
        if (pos_ == before) advance();   // pojistka proti zacyklení
    }
    unit->usesExceptions = usesExceptions_ || usesContainers_;   // map::at vyhazuje std::out_of_range
    unit->usesContainers = usesContainers_;
    return unit;
}

void Parser::parseTopLevel(TranslationUnit& unit) {
    if (match(TokenKind::Semicolon)) return;
    if (check(TokenKind::KwUsing)) {
        advance();
        if (match(TokenKind::KwNamespace)) {
            std::string ns = expectIdentifier("jméno jmenného prostoru", "namespace name");
            while (check(TokenKind::ColonColon) && peekTok().is(TokenKind::Identifier)) {
                advance();
                ns += "::" + advance().text;
            }
            if (ns == "std") unit.usingNamespaceStd = usingStd_ = true;
            else unit.usingNamespaces.push_back(ns);
        } else {
            fail(prev().loc(), "unsupported", {"podporováno je jen 'using namespace std;'",
                                               "only 'using namespace std;' is supported"});
        }
        expectSemicolon();
        return;
    }
    if (check(TokenKind::KwNamespace)) {
        // namespace X { … } – jména funkcí a globálních proměnných dostanou předponu „X::“
        SourceLoc nsLoc = advance().loc();
        std::string ns = expectIdentifier("jméno jmenného prostoru", "namespace name");
        unit.namespaceLocs.push_back(nsLoc);
        expect(TokenKind::LBrace);
        size_t fnBefore = unit.functions.size(), globBefore = unit.globals.size();
        size_t enumBefore = unit.enums.size(), structBefore = unit.structs.size();
        while (!check(TokenKind::RBrace) && !atEnd()) {
            size_t before = pos_;
            try {
                parseTopLevel(unit);
            } catch (const ParseAbort&) {
                syncTopLevel();
            }
            if (pos_ == before) advance();
        }
        expect(TokenKind::RBrace);
        match(TokenKind::Semicolon);
        for (size_t i = fnBefore; i < unit.functions.size(); ++i) unit.functions[i]->name = ns + "::" + unit.functions[i]->name;
        for (size_t i = globBefore; i < unit.globals.size(); ++i)
            for (auto& d : unit.globals[i]->declarators) d.name = ns + "::" + d.name;
        if (unit.enums.size() != enumBefore || unit.structs.size() != structBefore)
            report(nsLoc, "unsupported", {"uvnitř namespace zatím můžou být jen funkce a proměnné",
                                          "only functions and variables are supported inside a namespace for now"});
        return;
    }
    if (check(TokenKind::KwStruct) || check(TokenKind::KwClass)) {
        parseStruct(unit);
        return;
    }
    if (check(TokenKind::KwEnum)) {
        parseEnum(unit);
        return;
    }
    std::vector<std::string> templateParams;
    if (match(TokenKind::KwTemplate)) {
        expect(TokenKind::Less);
        do {
            if (!match(TokenKind::KwTypename)) expect(TokenKind::KwClass);
            templateParams.push_back(expectIdentifier("jméno parametru šablony", "template parameter name"));
        } while (match(TokenKind::Comma));
        expect(TokenKind::Greater);
        templateScopes_.emplace_back(templateParams.begin(), templateParams.end());
        if (check(TokenKind::KwStruct) || check(TokenKind::KwClass)) {
            // šablona třídy: uloží se tokeny definice, instance vytvoří sémantika (Box<int>)
            size_t start = pos_;
            size_t before = unit.structs.size();
            try {
                parseStruct(unit);
            } catch (...) {
                templateScopes_.pop_back();
                throw;
            }
            templateScopes_.pop_back();
            if (unit.structs.size() > before) {
                auto decl = std::move(unit.structs.back());
                unit.structs.pop_back();
                decl->templateParams = templateParams;
                decl->templateTokens.assign(tokens_.begin() + static_cast<std::ptrdiff_t>(start), tokens_.begin() + static_cast<std::ptrdiff_t>(pos_));
                Token end;
                end.kind = TokenKind::End;
                decl->templateTokens.push_back(end);
                unit.structTemplates.push_back(std::move(decl));
            }
            return;
        }
    }
    const size_t declStart = pos_;
    struct ScopeGuard {
        Parser& p;
        bool active;
        ~ScopeGuard() {
            if (active) p.templateScopes_.pop_back();
        }
    } guard{*this, !templateParams.empty()};

    const bool outOfClassCtor = check(TokenKind::Identifier) && peekTok().is(TokenKind::ColonColon) &&
        ((peekTok(2).is(TokenKind::Identifier) && peekTok(2).text == cur().text && peekTok(3).is(TokenKind::LParen)) ||
         (peekTok(2).is(TokenKind::Tilde) && peekTok(3).text == cur().text));
    if (!outOfClassCtor && !definitelyTypeAhead() && !(check(TokenKind::Identifier) && peekTok().is(TokenKind::Identifier)) &&
        !(check(TokenKind::Identifier) && (peekTok().is(TokenKind::Star) || peekTok().is(TokenKind::Amp)))) {
        fail(cur().loc(), "expected_declaration",
             {"tady se čeká deklarace funkce nebo proměnné, nalezeno " + describeCurrent(),
              "expected a function or variable declaration, found " + describeCurrent()},
             {"Příkazy musí být uvnitř funkce, např. void cast(Mage& me, World& world) { ... }",
              "Statements must be inside a function, e.g. void cast(Mage& me, World& world) { ... }"});
    }
    if (outOfClassCtor) {
        // konstruktor / destruktor definovaný mimo třídu: S::S(…) : … { … }, S::~S() { … }
        auto fn = std::make_unique<FunctionDecl>();
        std::string owner = advance().text;
        advance();   // ::
        bool isDtor = match(TokenKind::Tilde);
        fn->loc = cur().loc();
        fn->name = advance().text;
        fn->returnSpec.name = "void";
        fn->isConstructor = !isDtor;
        fn->isDestructor = isDtor;
        fn->definedOutside = owner;
        parseParams(*fn);
        parseCtorTail(*fn);
        if (!fn->body)
            fail(fn->loc, "expected_token", {"definice mimo třídu potřebuje tělo { … }", "a definition outside the class needs a body { … }"});
        unit.outOfClassMethods.push_back(std::move(fn));
        return;
    }
    TypeSpec base = parseBaseType();
    Declarator head = parseDeclaratorHead();
    if (check(TokenKind::ColonColon) &&
        ((peekTok().is(TokenKind::Identifier) && peekTok(2).is(TokenKind::LParen)) || peekTok().is(TokenKind::KwOperator))) {
        // definice metody mimo třídu: int S::f(…) { … }, S& S::operator=(…) { … }
        advance();
        std::string owner = head.name;
        SourceLoc nameLoc = cur().loc();
        std::string method;
        if (match(TokenKind::KwOperator)) method = "operator" + parseOperatorSymbol();
        else method = advance().text;
        TypeSpec ret = base;
        ret.pointerDepth = head.pointerDepth;
        ret.constPointer = head.constPointer;
        ret.isRef = head.isRefDecl;
        auto fn = parseFunctionRest(std::move(ret), method, nameLoc, true);
        if (fn) {
            fn->definedOutside = owner;
            if (!fn->body)
                fail(nameLoc, "expected_token", {"definice metody mimo třídu potřebuje tělo { … }",
                                                 "a method defined outside the class needs a body { … }"});
            unit.outOfClassMethods.push_back(std::move(fn));
        }
        return;
    }
    // S g(9); – globální objekt s argumenty konstruktoru, ne deklarace funkce
    const Token& afterParen = peekTok();
    const bool paramsAhead = afterParen.is(TokenKind::RParen) || isTypeKeyword(afterParen.kind) ||
                             afterParen.is(TokenKind::KwConst) ||
                             (afterParen.is(TokenKind::Identifier) &&
                              (isKnownType(afterParen.text) || afterParen.text == "std" ||
                               (usingStd_ && isStdTypeName(afterParen.text))));
    if (check(TokenKind::LParen) && paramsAhead) {
        TypeSpec ret = base;
        ret.pointerDepth = head.pointerDepth;
        ret.constPointer = head.constPointer;
        ret.isRef = head.isRefDecl;
        auto fn = parseFunctionRest(std::move(ret), head.name, head.loc);
        if (fn) {
            if (!templateParams.empty()) {
                fn->templateTokens.assign(tokens_.begin() + static_cast<std::ptrdiff_t>(declStart), tokens_.begin() + static_cast<std::ptrdiff_t>(pos_));
                Token end;
                end.kind = TokenKind::End;
                fn->templateTokens.push_back(end);
            }
            fn->templateParams = std::move(templateParams);
            unit.functions.push_back(std::move(fn));
        }
        return;
    }
    if (!templateParams.empty())
        fail(head.loc, "unsupported", {"šablony jsou podporované jen pro funkce", "only function templates are supported"});
    unit.globals.push_back(parseDeclRest(std::move(base), std::move(head)));
}

std::unique_ptr<FunctionDecl> Parser::parseFunctionRest(TypeSpec ret, std::string name, SourceLoc nameLoc, bool keepDeclaration) {
    auto fn = std::make_unique<FunctionDecl>();
    fn->returnSpec = std::move(ret);
    fn->name = std::move(name);
    fn->loc = nameLoc;
    parseParams(*fn);
    if (match(TokenKind::KwConst)) fn->isConstMethod = true;
    skipNoexcept();
    fn->isOverride = match(TokenKind::KwOverride);
    if (check(TokenKind::Assign) && (peekTok().is(TokenKind::KwDelete) || peekTok().is(TokenKind::KwDefault))) {
        advance();
        fn->isDeleted = advance().is(TokenKind::KwDelete);
        fn->isDefaulted = !fn->isDeleted;
        expectSemicolon();
        return fn;
    }
    if (check(TokenKind::Assign) && peekTok().is(TokenKind::IntLiteral) && peekTok().text == "0") {   // = 0 (čistě virtuální)
        advance();
        advance();
        fn->isPure = true;
        expectSemicolon();
        return fn;
    }
    if (match(TokenKind::Semicolon)) {
        if (keepDeclaration) return fn;
        return nullptr;   // prototyp volné funkce – pořadí funkcí nevadí
    }
    if (!check(TokenKind::LBrace))
        fail(missingLoc(), "expected_token",
             {"očekáváno '{' (tělo funkce), nalezeno " + describeCurrent(),
              "expected '{' (function body), found " + describeCurrent()});
    fn->body = parseBlock();
    return fn;
}

// Konstruktor za parametry: [: inicializační seznam] { tělo } | ; | = default; | = delete;
void Parser::parseCtorTail(FunctionDecl& fn) {
    skipNoexcept();
    if (match(TokenKind::KwOverride)) fn.isOverride = true;
    if (check(TokenKind::Assign) && (peekTok().is(TokenKind::KwDelete) || peekTok().is(TokenKind::KwDefault))) {
        advance();
        fn.isDeleted = advance().is(TokenKind::KwDelete);
        fn.isDefaulted = !fn.isDeleted;
        expectSemicolon();
        return;
    }
    if (match(TokenKind::Colon)) {
        do {
            FunctionDecl::MemberInit mi;
            mi.loc = cur().loc();
            mi.name = expectIdentifier("jméno členu", "member name");
            while (match(TokenKind::ColonColon)) mi.name += "::" + expectIdentifier("jméno", "name");   // : std::runtime_error(…)
            mi.brace = check(TokenKind::LBrace);
            if (!mi.brace) expect(TokenKind::LParen);
            else advance();
            mi.args = parseArgs(mi.brace ? TokenKind::RBrace : TokenKind::RParen);
            fn.memberInits.push_back(std::move(mi));
        } while (match(TokenKind::Comma));
    }
    if (!match(TokenKind::Semicolon)) fn.body = parseBlock();
}

// Symbol přetíženého operátoru za klíčovým slovem operator: = == + - [] () << …
std::string Parser::parseOperatorSymbol() {
    if (match(TokenKind::LParen)) { expect(TokenKind::RParen); return "()"; }
    if (match(TokenKind::LBracket)) { expect(TokenKind::RBracket); return "[]"; }
    switch (cur().kind) {
    case TokenKind::Assign: case TokenKind::PlusAssign: case TokenKind::MinusAssign: case TokenKind::StarAssign:
    case TokenKind::SlashAssign: case TokenKind::PercentAssign: case TokenKind::EqualEqual: case TokenKind::BangEqual:
    case TokenKind::Less: case TokenKind::Greater: case TokenKind::LessEqual: case TokenKind::GreaterEqual:
    case TokenKind::Plus: case TokenKind::Minus: case TokenKind::Star: case TokenKind::Slash: case TokenKind::Percent:
    case TokenKind::PlusPlus: case TokenKind::MinusMinus: case TokenKind::Bang: case TokenKind::LessLess:
    case TokenKind::GreaterGreater: case TokenKind::Arrow:
        return advance().text;
    default:
        fail(cur().loc(), "unsupported", {"tento operátor nejde přetížit: " + describeCurrent(),
                                          "this operator cannot be overloaded: " + describeCurrent()});
    }
}

void Parser::parseParams(FunctionDecl& fn) {
    expect(TokenKind::LParen);
    if (check(TokenKind::KwVoid) && peekTok().is(TokenKind::RParen)) advance();
    if (!check(TokenKind::RParen)) {
        do {
            Param p;
            p.typeSpec = parseFullType();
            if (check(TokenKind::Identifier)) {
                p.loc = cur().loc();
                p.name = advance().text;
            } else {
                p.loc = p.typeSpec.loc;
            }
            if (match(TokenKind::LBracket)) {   // int a[] jako parametr = ukazatel
                expect(TokenKind::RBracket);
                p.typeSpec.pointerDepth++;
            }
            if (match(TokenKind::Assign)) p.defaultValue = parseAssignment();
            fn.params.push_back(std::move(p));
        } while (match(TokenKind::Comma));
    }
    expect(TokenKind::RParen);
}

Declarator Parser::parseDeclaratorHead() {
    Declarator d;
    while (match(TokenKind::Star)) {
        ++d.pointerDepth;
        d.constPointer = match(TokenKind::KwConst);
    }
    if (match(TokenKind::Amp)) d.isRefDecl = true;
    if (check(TokenKind::KwOperator)) {   // operator=, operator+, operator[] …
        d.loc = cur().loc();
        advance();
        d.name = "operator" + parseOperatorSymbol();
        return d;
    }
    if (!check(TokenKind::Identifier))
        fail(missingLoc(), "expected_identifier",
             {"očekáváno jméno proměnné, nalezeno " + describeCurrent(),
              "expected a variable name, found " + describeCurrent()});
    d.loc = cur().loc();
    d.name = advance().text;
    return d;
}

void Parser::parseDeclaratorTail(Declarator& d) {
    while (match(TokenKind::LBracket)) {
        if (check(TokenKind::RBracket)) d.arrayDimOmitted = true;
        else d.arrayDims.push_back(parseExpression());
        expect(TokenKind::RBracket);
    }
    if (match(TokenKind::Assign)) {
        d.init = check(TokenKind::LBrace) ? parseInitList() : parseAssignment();
    } else if (check(TokenKind::LParen)) {
        advance();
        d.hasCtorArgs = true;
        d.ctorArgs = parseArgs(TokenKind::RParen);
    } else if (check(TokenKind::LBrace)) {
        advance();
        d.hasCtorArgs = true;
        d.braceInit = true;
        d.ctorArgs = parseArgs(TokenKind::RBrace);
    }
}

std::unique_ptr<DeclStmt> Parser::parseDeclRest(TypeSpec base, Declarator first) {
    auto decl = std::make_unique<DeclStmt>(base.loc, std::move(base));
    parseDeclaratorTail(first);
    decl->declarators.push_back(std::move(first));
    while (match(TokenKind::Comma)) {
        Declarator d = parseDeclaratorHead();
        parseDeclaratorTail(d);
        decl->declarators.push_back(std::move(d));
    }
    expectSemicolon();
    return decl;
}

void Parser::parseEnum(TranslationUnit& unit) {
    advance();  // enum
    auto e = std::make_unique<EnumDecl>();
    e->scoped = match(TokenKind::KwClass) || match(TokenKind::KwStruct);
    e->loc = cur().loc();
    e->name = expectIdentifier("jméno výčtu", "enum name");
    expect(TokenKind::LBrace);
    while (!check(TokenKind::RBrace) && !atEnd()) {
        e->valueLocs.push_back(cur().loc());
        e->values.push_back(expectIdentifier("hodnota výčtu", "enum value"));
        if (!match(TokenKind::Comma)) break;
    }
    expect(TokenKind::RBrace);
    expectSemicolon();
    unit.enums.push_back(std::move(e));
}

void Parser::parseStruct(TranslationUnit& unit) {
    bool isClass = advance().is(TokenKind::KwClass);
    auto s = std::make_unique<StructDecl>();
    s->isClass = isClass;
    s->loc = cur().loc();
    s->name = expectIdentifier("jméno struktury", "struct name");
    if (match(TokenKind::Colon)) {
        s->baseAccess = isClass ? 2 : 0;   // class dědí implicitně private, struct public
        if (match(TokenKind::KwPublic)) s->baseAccess = 0;
        else if (match(TokenKind::KwProtected)) s->baseAccess = 1;
        else if (match(TokenKind::KwPrivate)) s->baseAccess = 2;
        if (check(TokenKind::KwVirtual)) fail(cur().loc(), "unsupported", {"virtuální dědičnost hra nepodporuje", "virtual inheritance is not supported"});
        s->baseLoc = cur().loc();
        s->baseName = expectIdentifier("jméno předka", "base class name");
        while (match(TokenKind::ColonColon)) s->baseName += "::" + expectIdentifier("jméno předka", "base class name");
    }
    expect(TokenKind::LBrace);
    if (check(TokenKind::Comma)) fail(cur().loc(), "unsupported", {"vícenásobnou dědičnost hra nepodporuje", "multiple inheritance is not supported"});
    bool isPublic = !isClass;
    bool isProtected = false;
    while (!check(TokenKind::RBrace) && !atEnd()) {
        try {
            if (match(TokenKind::KwPublic) || match(TokenKind::KwPrivate) || match(TokenKind::KwProtected)) {
                isPublic = prev().is(TokenKind::KwPublic);
                isProtected = prev().is(TokenKind::KwProtected);
                expect(TokenKind::Colon);
                continue;
            }
            if (match(TokenKind::Semicolon)) continue;
            bool isExplicit = match(TokenKind::KwExplicit);
            bool isVirtual = match(TokenKind::KwVirtual);
            // konstruktor / destruktor
            bool isDtor = false;
            if (check(TokenKind::Tilde)) {
                advance();
                isDtor = true;
            }
            if (check(TokenKind::Identifier) && cur().text == s->name && peekTok().is(TokenKind::LParen)) {
                auto fn = std::make_unique<FunctionDecl>();
                fn->loc = cur().loc();
                fn->name = advance().text;
                fn->returnSpec.name = "void";
                fn->isConstructor = !isDtor;
                fn->isDestructor = isDtor;
                fn->isVirtual = isVirtual;
                fn->isExplicit = isExplicit;
                fn->isPublic = isPublic;
                fn->isProtected = isProtected;
                parseParams(*fn);
                parseCtorTail(*fn);
                s->methods.push_back(std::move(fn));
                continue;
            }
            if (check(TokenKind::KwOperator) && isTypeKeyword(peekTok().kind)) {   // explicit operator bool() const
                SourceLoc l = advance().loc();
                TypeSpec ret = parseBaseType();
                auto fn = parseFunctionRest(ret, "operator " + ret.name, l, true);
                if (!fn) continue;
                fn->isExplicit = isExplicit;
                fn->isVirtual = isVirtual;
                fn->isPublic = isPublic;
                fn->isProtected = isProtected;
                s->methods.push_back(std::move(fn));
                continue;
            }
            if (isExplicit) fail(prev().loc(), "explicit_ctor", {"explicit patří jen ke konstruktoru", "explicit only applies to constructors"});
            if (isDtor) fail(prev().loc(), "expected_identifier", {"očekáván destruktor ~" + s->name + "()",
                                                                   "expected destructor ~" + s->name + "()"});
            TypeSpec base = parseBaseType();
            Declarator head = parseDeclaratorHead();
            if (check(TokenKind::LParen)) {
                TypeSpec ret = base;
                ret.pointerDepth = head.pointerDepth;
                ret.isRef = head.isRefDecl;
                auto fn = parseFunctionRest(std::move(ret), head.name, head.loc, true);
                if (!fn) continue;
                fn->isVirtual = isVirtual;
                fn->isPublic = isPublic;
                fn->isProtected = isProtected;
                s->methods.push_back(std::move(fn));
                continue;
            }
            // členské proměnné
            if (isVirtual)
                fail(head.loc, "virtual_field", {"členská proměnná nemůže být virtuální", "a data member cannot be virtual"});
            auto addField = [&](Declarator d) {
                parseDeclaratorTail(d);
                StructDecl::Field f;
                f.typeSpec = base;
                f.decl = std::move(d);
                f.isPublic = isPublic;
                f.isProtected = isProtected;
                s->fields.push_back(std::move(f));
            };
            addField(std::move(head));
            while (match(TokenKind::Comma)) addField(parseDeclaratorHead());
            expectSemicolon();
        } catch (const ParseAbort&) {
            if (errorCount_ >= kMaxErrors) throw;
            syncStatement();
        }
    }
    expect(TokenKind::RBrace);
    if (!match(TokenKind::Semicolon))
        report(missingLoc(), "missing_semicolon",
               {"chybí středník ';' za definicí struktury", "missing semicolon ';' after struct definition"},
               {"Na rozdíl od funkcí končí definice struct/class středníkem: };",
                "Unlike functions, struct/class definitions end with a semicolon: };"});
    unit.structs.push_back(std::move(s));
}

// ================================================================ příkazy

std::unique_ptr<BlockStmt> Parser::parseBlock() {
    auto block = std::make_unique<BlockStmt>(cur().loc());
    expect(TokenKind::LBrace);
    while (!check(TokenKind::RBrace) && !atEnd()) {
        size_t before = pos_;
        try {
            block->body.push_back(parseStatement());
        } catch (const ParseAbort&) {
            if (errorCount_ >= kMaxErrors) throw;
            syncStatement();
        }
        if (pos_ == before) advance();
    }
    expect(TokenKind::RBrace);
    return block;
}

StmtPtr Parser::parseDeclarationStatement() {
    TypeSpec base = parseBaseType();
    Declarator head = parseDeclaratorHead();
    return parseDeclRest(std::move(base), std::move(head));
}

StmtPtr Parser::parseStatement() {
    SourceLoc loc = cur().loc();
    {   // auto [a, b] = výraz;  (C++17 structured binding)
        size_t k = pos_;
        if (tokens_[k].is(TokenKind::KwConst)) ++k;
        if (tokens_[k].is(TokenKind::KwAuto)) {
            ++k;
            if (tokens_[k].is(TokenKind::Amp)) ++k;
            if (tokens_[k].is(TokenKind::LBracket)) return parseBindingDecl();
        }
    }
    switch (cur().kind) {
    case TokenKind::LBrace: return parseBlock();
    case TokenKind::Semicolon: advance(); return std::make_unique<SimpleStmt>(StmtKind::Empty, loc);
    case TokenKind::KwIf: return parseIf();
    case TokenKind::KwSwitch: return parseSwitch();
    case TokenKind::KwFor: return parseFor();
    case TokenKind::KwWhile: {
        advance();
        auto s = std::make_unique<WhileStmt>(StmtKind::While, loc);
        expect(TokenKind::LParen);
        s->cond = parseExpression();
        expect(TokenKind::RParen);
        s->body = parseStatement();
        return s;
    }
    case TokenKind::KwDo: {
        advance();
        auto s = std::make_unique<WhileStmt>(StmtKind::DoWhile, loc);
        s->body = parseStatement();
        expect(TokenKind::KwWhile);
        expect(TokenKind::LParen);
        s->cond = parseExpression();
        expect(TokenKind::RParen);
        expectSemicolon();
        return s;
    }
    case TokenKind::KwReturn: {
        advance();
        ExprPtr value;
        if (!check(TokenKind::Semicolon))
            value = check(TokenKind::LBrace) ? parseInitList() : parseExpression();
        expectSemicolon();
        return std::make_unique<ReturnStmt>(loc, std::move(value));
    }
    case TokenKind::KwTry: {
        advance();
        auto t = std::make_unique<TryStmt>(loc);
        t->body = parseBlock();
        if (!check(TokenKind::KwCatch)) expect(TokenKind::KwCatch);   // try bez catch: chyba expected_token
        while (check(TokenKind::KwCatch)) {
            TryStmt::Handler h;
            h.loc = advance().loc();
            expect(TokenKind::LParen);
            if (check(TokenKind::Dot) && peekTok().is(TokenKind::Dot)) {   // catch (...)
                advance(); advance(); expect(TokenKind::Dot);
                h.all = true;
            } else {
                h.typeSpec = parseFullType();
                if (check(TokenKind::Identifier)) h.name = advance().text;
            }
            expect(TokenKind::RParen);
            h.body = parseBlock();
            t->handlers.push_back(std::move(h));
        }
        return t;
    }
    case TokenKind::KwBreak:
    case TokenKind::KwContinue: {
        StmtKind k = cur().is(TokenKind::KwBreak) ? StmtKind::Break : StmtKind::Continue;
        advance();
        expectSemicolon();
        return std::make_unique<SimpleStmt>(k, loc);
    }
    case TokenKind::KwCase:
    case TokenKind::KwDefault: {
        auto c = std::make_unique<CaseStmt>(loc);
        if (advance().is(TokenKind::KwCase)) c->value = parseConditional();
        expect(TokenKind::Colon);
        return c;
    }
    case TokenKind::KwUsing: {
        advance();
        expect(TokenKind::KwNamespace);
        if (expectIdentifier("jméno jmenného prostoru", "namespace name") == "std") unit_->usingNamespaceStd = usingStd_ = true;
        expectSemicolon();
        return std::make_unique<SimpleStmt>(StmtKind::Empty, loc);
    }
    case TokenKind::KwElse:
        fail(loc, "else_without_if", {"'else' bez odpovídajícího 'if'", "'else' without a matching 'if'"},
             {"Nemáš za podmínkou if navíc středník?", "Is there an extra semicolon after the if condition?"});
    default: break;
    }
    if (isDeclarationStart()) return parseDeclarationStatement();
    ExprPtr e = parseExpression();
    expectSemicolon();
    return std::make_unique<ExprStmt>(loc, std::move(e));
}

StmtPtr Parser::parseIf() {
    auto s = std::make_unique<IfStmt>(cur().loc());
    advance();
    expect(TokenKind::LParen);
    s->cond = parseExpression();
    expect(TokenKind::RParen);
    s->then = parseStatement();
    if (match(TokenKind::KwElse)) s->otherwise = parseStatement();
    return s;
}

StmtPtr Parser::parseSwitch() {
    auto s = std::make_unique<SwitchStmt>(cur().loc());
    advance();
    expect(TokenKind::LParen);
    s->cond = parseExpression();
    expect(TokenKind::RParen);
    if (!check(TokenKind::LBrace))
        fail(missingLoc(), "expected_token", {"očekáváno '{' za switch", "expected '{' after switch"});
    s->body = parseBlock();
    return s;
}

std::vector<std::pair<std::string, SourceLoc>> Parser::parseBindingNames() {
    expect(TokenKind::LBracket);
    std::vector<std::pair<std::string, SourceLoc>> names;
    do {
        SourceLoc l = cur().loc();
        names.emplace_back(expectIdentifier("jméno", "name"), l);
    } while (match(TokenKind::Comma));
    expect(TokenKind::RBracket);
    return names;
}

// auto& a = skryta.#0; auto& b = skryta.#1; … (#i = i-tý člen, sémantika doplní jméno)
StmtPtr Parser::makeBindings(const std::vector<std::pair<std::string, SourceLoc>>& names, const std::string& hidden, bool isConst) {
    auto block = std::make_unique<BlockStmt>(names.front().second);
    block->transparent = true;
    for (size_t i = 0; i < names.size(); ++i) {
        TypeSpec t;
        t.name = "auto";
        t.loc = names[i].second;
        t.isConst = isConst;
        t.isRef = true;
        auto d = std::make_unique<DeclStmt>(names[i].second, t);
        Declarator dec;
        dec.loc = names[i].second;
        dec.name = names[i].first;
        dec.isRefDecl = true;
        auto obj = std::make_unique<NameExpr>(names[i].second, std::vector<std::string>{hidden});
        dec.init = std::make_unique<MemberExpr>(names[i].second, std::move(obj), "#" + std::to_string(i), false);
        d->declarators.push_back(std::move(dec));
        block->body.push_back(std::move(d));
    }
    return block;
}

StmtPtr Parser::parseBindingDecl() {
    SourceLoc loc = cur().loc();
    TypeSpec base = parseBaseType();   // [const] auto
    bool isRef = match(TokenKind::Amp);
    auto names = parseBindingNames();
    std::string hidden = "__sb" + std::to_string(++bindingCounter_);
    TypeSpec ht = base;
    ht.isRef = isRef;
    auto d = std::make_unique<DeclStmt>(loc, ht);
    Declarator dec;
    dec.loc = loc;
    dec.name = hidden;
    dec.isRefDecl = isRef;
    dec.bindingCount = static_cast<int>(names.size());
    if (match(TokenKind::Assign)) dec.init = check(TokenKind::LBrace) ? parseInitList() : parseExpression();
    else if (check(TokenKind::LBrace)) dec.init = parseInitList();
    else fail(cur().loc(), "expected_token", {"očekáváno '=' za auto [ … ]", "expected '=' after auto [ … ]"});
    expectSemicolon();
    d->declarators.push_back(std::move(dec));
    auto block = std::make_unique<BlockStmt>(loc);
    block->transparent = true;
    block->body.push_back(std::move(d));
    block->body.push_back(makeBindings(names, hidden, base.isConst));
    return block;
}

StmtPtr Parser::parseFor() {
    SourceLoc loc = cur().loc();
    advance();
    expect(TokenKind::LParen);
    // range-based for: for (Typ x : kolekce)
    if (isDeclarationStart()) {
        size_t save = pos_;
        TypeSpec base = parseBaseType();
        if (base.isAuto() && (check(TokenKind::LBracket) || (check(TokenKind::Amp) && peekTok().is(TokenKind::LBracket)))) {
            // for (auto& [k, v] : m) → for (auto& skryta : m) { auto& k = skryta.#0; auto& v = skryta.#1; … }
            auto r = std::make_unique<RangeForStmt>(loc);
            r->varType = base;
            r->varType.isRef = match(TokenKind::Amp);
            r->varLoc = cur().loc();
            auto names = parseBindingNames();
            r->varName = "__sb" + std::to_string(++bindingCounter_);
            r->bindingCount = static_cast<int>(names.size());
            expect(TokenKind::Colon);
            r->range = parseExpression();
            expect(TokenKind::RParen);
            StmtPtr body = parseStatement();
            auto block = std::make_unique<BlockStmt>(body->loc);
            block->body.push_back(makeBindings(names, r->varName, base.isConst));
            block->body.push_back(std::move(body));
            r->body = std::move(block);
            return r;
        }
        Declarator head = parseDeclaratorHead();
        if (match(TokenKind::Colon)) {
            auto r = std::make_unique<RangeForStmt>(loc);
            r->varType = std::move(base);
            r->varType.pointerDepth = head.pointerDepth;
            r->varType.isRef = head.isRefDecl;
            r->varName = head.name;
            r->varLoc = head.loc;
            r->range = parseExpression();
            expect(TokenKind::RParen);
            r->body = parseStatement();
            return r;
        }
        pos_ = save;
    }
    auto s = std::make_unique<ForStmt>(loc);
    if (!match(TokenKind::Semicolon)) {
        if (isDeclarationStart()) {
            s->init = parseDeclarationStatement();
        } else {
            SourceLoc l = cur().loc();
            ExprPtr e = parseExpression();
            expectSemicolon();
            s->init = std::make_unique<ExprStmt>(l, std::move(e));
        }
    }
    if (!check(TokenKind::Semicolon)) s->cond = parseExpression();
    expectSemicolon();
    if (!check(TokenKind::RParen)) s->step = parseExpression();
    expect(TokenKind::RParen);
    s->body = parseStatement();
    return s;
}

// ================================================================ výrazy

std::vector<ExprPtr> Parser::parseArgs(TokenKind close) {
    std::vector<ExprPtr> args;
    if (!check(close)) {
        do args.push_back(check(TokenKind::LBrace) ? parseInitList() : parseAssignment());
        while (match(TokenKind::Comma));
    }
    expect(close);
    return args;
}

ExprPtr Parser::parseInitList() {
    auto list = std::make_unique<InitListExpr>(cur().loc());
    expect(TokenKind::LBrace);
    if (!check(TokenKind::RBrace)) {
        do {
            if (check(TokenKind::RBrace)) break;   // koncová čárka
            list->elements.push_back(check(TokenKind::LBrace) ? parseInitList() : parseAssignment());
        } while (match(TokenKind::Comma));
    }
    expect(TokenKind::RBrace);
    list->loc = spanFrom(list->loc);
    return list;
}

namespace {
std::optional<Op> assignOp(TokenKind k) {
    switch (k) {
    case TokenKind::Assign: return Op::Assign;
    case TokenKind::PlusAssign: return Op::AddAssign;
    case TokenKind::MinusAssign: return Op::SubAssign;
    case TokenKind::StarAssign: return Op::MulAssign;
    case TokenKind::SlashAssign: return Op::DivAssign;
    case TokenKind::PercentAssign: return Op::ModAssign;
    case TokenKind::AmpAssign: return Op::AndAssign;
    case TokenKind::PipeAssign: return Op::OrAssign;
    case TokenKind::CaretAssign: return Op::XorAssign;
    case TokenKind::LessLessAssign: return Op::ShlAssign;
    case TokenKind::GreaterGreaterAssign: return Op::ShrAssign;
    default: return std::nullopt;
    }
}

struct BinInfo {
    int prec;
    Op op;
};

std::optional<BinInfo> binaryInfo(TokenKind k) {
    switch (k) {
    case TokenKind::PipePipe: return BinInfo{1, Op::Or};
    case TokenKind::AmpAmp: return BinInfo{2, Op::And};
    case TokenKind::Pipe: return BinInfo{3, Op::BitOr};
    case TokenKind::Caret: return BinInfo{4, Op::BitXor};
    case TokenKind::Amp: return BinInfo{5, Op::BitAnd};
    case TokenKind::EqualEqual: return BinInfo{6, Op::Eq};
    case TokenKind::BangEqual: return BinInfo{6, Op::Ne};
    case TokenKind::Less: return BinInfo{7, Op::Lt};
    case TokenKind::Greater: return BinInfo{7, Op::Gt};
    case TokenKind::LessEqual: return BinInfo{7, Op::Le};
    case TokenKind::GreaterEqual: return BinInfo{7, Op::Ge};
    case TokenKind::LessLess: return BinInfo{8, Op::Shl};
    case TokenKind::GreaterGreater: return BinInfo{8, Op::Shr};
    case TokenKind::Plus: return BinInfo{9, Op::Add};
    case TokenKind::Minus: return BinInfo{9, Op::Sub};
    case TokenKind::Star: return BinInfo{10, Op::Mul};
    case TokenKind::Slash: return BinInfo{10, Op::Div};
    case TokenKind::Percent: return BinInfo{10, Op::Mod};
    default: return std::nullopt;
    }
}
} // namespace

ExprPtr Parser::parseAssignment() {
    if (check(TokenKind::KwThrow)) {   // throw je výraz s nejnižší prioritou
        SourceLoc loc = advance().loc();
        ExprPtr value;
        if (!check(TokenKind::Semicolon) && !check(TokenKind::RParen) && !check(TokenKind::Comma) && !check(TokenKind::Colon))
            value = parseAssignment();
        return std::make_unique<ThrowExpr>(loc, std::move(value));
    }
    ExprPtr lhs = parseConditional();
    if (auto op = assignOp(cur().kind)) {
        SourceLoc loc = cur().loc();
        advance();
        ExprPtr rhs = check(TokenKind::LBrace) ? parseInitList() : parseAssignment();
        return std::make_unique<AssignExpr>(loc, *op, std::move(lhs), std::move(rhs));
    }
    return lhs;
}

ExprPtr Parser::parseConditional() {
    ExprPtr cond = parseBinary(1);
    if (check(TokenKind::Question)) {
        SourceLoc loc = cur().loc();
        advance();
        ExprPtr a = parseAssignment();
        expect(TokenKind::Colon);
        ExprPtr b = parseAssignment();   // C++: za : stojí assignment-expression (c ? a = 1 : b = 2)
        return std::make_unique<ConditionalExpr>(loc, std::move(cond), std::move(a), std::move(b));
    }
    return cond;
}

ExprPtr Parser::parseBinary(int minPrec) {
    ExprPtr lhs = parseUnary();
    for (;;) {
        auto info = binaryInfo(cur().kind);
        if (!info || info->prec < minPrec) return lhs;
        SourceLoc opLoc = cur().loc();
        advance();
        ExprPtr rhs = parseBinary(info->prec + 1);
        auto e = std::make_unique<BinaryExpr>(opLoc, info->op, std::move(lhs), std::move(rhs));
        lhs = std::move(e);
    }
}

ExprPtr Parser::parseUnary() {
    SourceLoc loc = cur().loc();
    auto unary = [&](Op op) {
        advance();
        ExprPtr operand = parseUnary();
        return std::make_unique<UnaryExpr>(ExprKind::Unary, loc, op, std::move(operand));
    };
    switch (cur().kind) {
    case TokenKind::Minus: return unary(Op::Neg);
    case TokenKind::Plus: return unary(Op::Plus);
    case TokenKind::Bang: return unary(Op::Not);
    case TokenKind::Tilde: return unary(Op::BitNot);
    case TokenKind::PlusPlus: return unary(Op::PreInc);
    case TokenKind::MinusMinus: return unary(Op::PreDec);
    case TokenKind::Star: return unary(Op::Deref);
    case TokenKind::Amp: return unary(Op::AddressOf);
    case TokenKind::KwSizeof: {
        advance();
        auto sz = std::make_unique<SizeofExpr>(loc);
        if (match(TokenKind::LParen)) {
            static const char* stdTypes[] = {"string", "vector", "array", "unique_ptr", "shared_ptr"};
            bool stdType = false;
            if (check(TokenKind::Identifier) && cur().text == "std" && peekTok().is(TokenKind::ColonColon))
                for (const char* t : stdTypes) stdType = stdType || peekTok(2).text == t;
            bool namedPointer = check(TokenKind::Identifier) && peekTok().is(TokenKind::Star) &&
                                (peekTok(2).is(TokenKind::RParen) || peekTok(2).is(TokenKind::Star));   // sizeof(S*)
            if (isTypeKeyword(cur().kind) || check(TokenKind::KwConst) || stdType || namedPointer) {
                sz->isType = true;
                sz->typeSpec = parseFullType();
            } else {
                sz->operand = parseExpression();   // sizeof(S) se jako typ rozpozná až v sémantice
            }
            expect(TokenKind::RParen);
        } else {
            sz->operand = parseUnary();
        }
        sz->loc = spanFrom(loc);
        return sz;
    }
    case TokenKind::KwNew: {
        advance();
        auto n = std::make_unique<NewExpr>(loc, parseBaseType());
        while (match(TokenKind::Star)) n->typeSpec.pointerDepth++;
        if (match(TokenKind::LBracket)) {
            n->arraySize = parseExpression();
            expect(TokenKind::RBracket);
            if (match(TokenKind::LBrace)) {   // new T[n]{…}
                n->args = parseArgs(TokenKind::RBrace);
                n->braceInit = true;
            }
        } else if (match(TokenKind::LParen)) {
            n->args = parseArgs(TokenKind::RParen);
            n->valueInit = true;
        } else if (match(TokenKind::LBrace)) {
            n->args = parseArgs(TokenKind::RBrace);
            n->valueInit = true;
            n->braceInit = true;
        }
        n->loc = spanFrom(loc);
        return n;
    }
    case TokenKind::KwDelete: {
        advance();
        bool isArray = false;
        if (match(TokenKind::LBracket)) {
            expect(TokenKind::RBracket);
            isArray = true;
        }
        ExprPtr operand = parseUnary();
        return std::make_unique<DeleteExpr>(loc, std::move(operand), isArray);
    }
    case TokenKind::LParen: {
        // C-style přetypování: (double)x
        if (isTypeKeyword(peekTok().kind) ||
            (peekTok().is(TokenKind::Identifier) && isKnownType(peekTok().text) &&
             !peekTok(2).is(TokenKind::ColonColon))) {
            size_t save = pos_;
            advance();
            auto t = tryParseType(true);
            if (t && match(TokenKind::RParen) && !check(TokenKind::LBrace)) {
                ExprPtr operand = parseUnary();
                return std::make_unique<CastExpr>(loc, std::move(*t), std::move(operand));
            }
            pos_ = save;
        }
        break;
    }
    default: break;
    }
    return parsePostfix(parsePrimary());
}

ExprPtr Parser::parsePostfix(ExprPtr e) {
    for (;;) {
        SourceLoc loc = cur().loc();
        if (match(TokenKind::LParen)) {
            auto call = std::make_unique<CallExpr>(e->loc, std::move(e));
            call->args = parseArgs(TokenKind::RParen);
            call->loc = spanFrom(call->callee->loc);
            e = std::move(call);
        } else if (check(TokenKind::Dot) || check(TokenKind::Arrow)) {
            bool arrow = advance().is(TokenKind::Arrow);
            SourceLoc nameLoc = cur().loc();
            std::string name = expectIdentifier("jméno členu", "member name");
            std::string qualifier;
            if (check(TokenKind::ColonColon) && peekTok().is(TokenKind::Identifier)) {   // p->Zaklad::metoda()
                advance();
                qualifier = name;
                name = advance().text;
            }
            auto me = std::make_unique<MemberExpr>(nameLoc, std::move(e), std::move(name), arrow);
            me->qualifier = std::move(qualifier);
            e = std::move(me);
        } else if (match(TokenKind::LBracket)) {
            ExprPtr index = parseExpression();
            expect(TokenKind::RBracket);
            e = std::make_unique<IndexExpr>(loc, std::move(e), std::move(index));
        } else if (check(TokenKind::PlusPlus) || check(TokenKind::MinusMinus)) {
            Op op = advance().is(TokenKind::PlusPlus) ? Op::PostInc : Op::PostDec;
            e = std::make_unique<UnaryExpr>(ExprKind::Postfix, loc, op, std::move(e));
        } else {
            return e;
        }
    }
}

ExprPtr Parser::parseLambda() {
    auto lambda = std::make_unique<LambdaExpr>(cur().loc());
    expect(TokenKind::LBracket);
    while (!check(TokenKind::RBracket) && !atEnd()) {
        if (match(TokenKind::Assign)) {
            lambda->captureAllByValue = true;
        } else if (check(TokenKind::Amp) && !peekTok().is(TokenKind::Identifier)) {
            advance();
            lambda->captureAllByRef = true;
        } else if (check(TokenKind::KwThis)) {
            LambdaExpr::Capture c;
            c.loc = advance().loc();
            c.isThis = true;
            c.name = "this";
            lambda->captures.push_back(std::move(c));
        } else {
            LambdaExpr::Capture c;
            c.byRef = match(TokenKind::Amp);
            c.loc = cur().loc();
            c.name = expectIdentifier("jméno zachycené proměnné", "captured variable name");
            lambda->captures.push_back(std::move(c));
        }
        if (!match(TokenKind::Comma)) break;
    }
    expect(TokenKind::RBracket);
    auto fn = std::make_unique<FunctionDecl>();
    fn->loc = lambda->loc;
    fn->name = "<lambda>";
    if (check(TokenKind::LParen)) parseParams(*fn);
    if (check(TokenKind::Identifier) && cur().text == "mutable") {
        advance();
        lambda->isMutable = true;
    }
    if (match(TokenKind::Arrow)) fn->returnSpec = parseFullType();
    else fn->returnSpec.name = "auto";
    size_t bodyStart = pos_;
    fn->body = parseBlock();
    for (size_t i = bodyStart; i < pos_; ++i) {   // kandidáti pro [=] / [&]
        if (tokens_[i].kind == TokenKind::Identifier) lambda->bodyNames.insert(tokens_[i].text);
        else if (tokens_[i].kind == TokenKind::KwThis) lambda->usesThis = true;
    }
    fn->lambda = lambda.get();
    lambda->function = std::move(fn);
    return lambda;
}

ExprPtr Parser::parsePrimary() {
    const Token& t = cur();
    SourceLoc loc = t.loc();
    switch (t.kind) {
    case TokenKind::IntLiteral: {
        auto e = std::make_unique<LiteralExpr>(ExprKind::IntLit, loc);
        e->value = t.isUnsigned   ? Value::fromUInt(static_cast<std::uint32_t>(t.intValue))
                   : t.isLongLong ? Value::fromInt64(t.intValue)
                                  : Value::fromInt(static_cast<std::int32_t>(t.intValue));
        advance();
        return e;
    }
    case TokenKind::DoubleLiteral: {
        auto e = std::make_unique<LiteralExpr>(ExprKind::DoubleLit, loc);
        e->value = Value::fromDouble(t.doubleValue);
        advance();
        return e;
    }
    case TokenKind::KwTrue:
    case TokenKind::KwFalse: {
        auto e = std::make_unique<LiteralExpr>(ExprKind::BoolLit, loc);
        e->value = Value::fromBool(t.kind == TokenKind::KwTrue);
        advance();
        return e;
    }
    case TokenKind::CharLiteral: {
        auto e = std::make_unique<LiteralExpr>(ExprKind::CharLit, loc);
        e->value = Value::fromChar(static_cast<char>(t.intValue));
        advance();
        return e;
    }
    case TokenKind::StringLiteral: {
        auto e = std::make_unique<LiteralExpr>(ExprKind::StringLit, loc);
        std::string text = t.text;
        advance();
        // sousední literály se spojí: "a" "b"
        while (check(TokenKind::StringLiteral)) text += advance().text;
        e->value = Value::fromString(std::move(text));
        e->loc = spanFrom(loc);
        return e;
    }
    case TokenKind::KwNullptr:
        advance();
        return std::make_unique<LiteralExpr>(ExprKind::Nullptr, loc);
    case TokenKind::KwThis:
        advance();
        return std::make_unique<ThisExpr>(loc);
    case TokenKind::LParen: {
        advance();
        ExprPtr e = parseExpression();
        expect(TokenKind::RParen);
        return e;
    }
    case TokenKind::LBracket: return parseLambda();
    case TokenKind::LBrace: return parseInitList();
    case TokenKind::KwStaticCast: {
        advance();
        expect(TokenKind::Less);
        TypeSpec target = parseFullType();
        closeTemplateAngle();
        expect(TokenKind::LParen);
        ExprPtr operand = parseExpression();
        expect(TokenKind::RParen);
        return std::make_unique<CastExpr>(loc, std::move(target), std::move(operand));
    }
    default: break;
    }
    if (isTypeKeyword(t.kind)) {
        // funkční přetypování: int(x), double(y)
        TypeSpec target = parseBaseType();
        if (check(TokenKind::LParen) && peekTok().is(TokenKind::RParen)) {   // int() = 0 (inicializace hodnotou)
            advance();
            advance();
            return std::make_unique<BraceInitExpr>(loc, std::move(target));
        }
        if (match(TokenKind::LParen)) {
            ExprPtr operand = parseExpression();
            expect(TokenKind::RParen);
            return std::make_unique<CastExpr>(loc, std::move(target), std::move(operand));
        }
        if (match(TokenKind::LBrace)) {   // int{}, double{x} – inicializace seznamem (bez zužování)
            auto b = std::make_unique<BraceInitExpr>(loc, std::move(target));
            b->args = parseArgs(TokenKind::RBrace);
            return b;
        }
        fail(cur().loc(), "expected_token",
             {"očekáváno '(' za jménem typu '" + target.name + "'", "expected '(' after type name '" + target.name + "'"});
    }
    if (t.kind == TokenKind::Identifier) {
        if (isStdTypeAhead() && (peekTok(2).text == "vector" || peekTok(2).text == "function" ||
                                 peekTok(3).is(TokenKind::LBrace))) {
            // std::vector<int>{1, 2} / std::string{"x"}
            TypeSpec type = parseBaseType();
            if (match(TokenKind::LBrace)) {
                auto b = std::make_unique<BraceInitExpr>(loc, std::move(type));
                b->args = parseArgs(TokenKind::RBrace);
                return b;
            }
            if (match(TokenKind::LParen)) {
                auto b = std::make_unique<BraceInitExpr>(loc, std::move(type));
                b->args = parseArgs(TokenKind::RParen);
                return b;
            }
            fail(cur().loc(), "expected_token", {"očekáváno '(' nebo '{'", "expected '(' or '{'"});
        }
        std::vector<std::string> parts{advance().text};
        while (check(TokenKind::ColonColon) && peekTok().is(TokenKind::Identifier)) {
            advance();
            parts.push_back(advance().text);
        }
        auto name = std::make_unique<NameExpr>(spanFrom(loc), std::move(parts));
        // std::make_unique<T>(…) / std::make_shared<T>(…) – explicitní typ v < >
        {
            std::string full = name->full();
            if (usingStd_ && (full == "make_unique" || full == "make_shared")) full = "std::" + full;
            if ((funcTemplateNames_.count(full) || structTemplateNames_.count(full)) && check(TokenKind::Less)) {   // vetsi<int>(…), Box<int>(…)
                advance();
                do name->templateArgs.push_back(parseFullType());
                while (match(TokenKind::Comma));
                closeTemplateAngle();
            } else if ((full == "std::make_unique" || full == "std::make_shared") && check(TokenKind::Less)) {
                advance();
                name->templateArg = parseFullType();
                name->hasTemplateArg = true;
                closeTemplateAngle();
                name->parts = {"std", full.substr(5)};
            }
        }
        if (check(TokenKind::LBrace) && name->parts.size() == 1 && isKnownType(name->parts[0])) {
            TypeSpec type;
            type.loc = name->loc;
            type.name = name->parts[0];
            advance();
            auto b = std::make_unique<BraceInitExpr>(name->loc, std::move(type));
            b->args = parseArgs(TokenKind::RBrace);
            return b;
        }
        return name;
    }
    fail(t.loc(), "expected_expression",
         {"očekáván výraz, nalezeno " + describeCurrent(), "expected an expression, found " + describeCurrent()});
}

} // namespace

const char* opSpelling(Op op) {
    switch (op) {
    case Op::Neg: case Op::Sub: return "-";
    case Op::Plus: case Op::Add: return "+";
    case Op::Not: return "!";
    case Op::BitNot: return "~";
    case Op::PreInc: case Op::PostInc: return "++";
    case Op::PreDec: case Op::PostDec: return "--";
    case Op::Deref: case Op::Mul: return "*";
    case Op::AddressOf: case Op::BitAnd: return "&";
    case Op::Div: return "/";
    case Op::Mod: return "%";
    case Op::Lt: return "<";
    case Op::Gt: return ">";
    case Op::Le: return "<=";
    case Op::Ge: return ">=";
    case Op::Eq: return "==";
    case Op::Ne: return "!=";
    case Op::And: return "&&";
    case Op::Or: return "||";
    case Op::BitOr: return "|";
    case Op::BitXor: return "^";
    case Op::Shl: return "<<";
    case Op::Shr: return ">>";
    case Op::Assign: return "=";
    case Op::AddAssign: return "+=";
    case Op::SubAssign: return "-=";
    case Op::MulAssign: return "*=";
    case Op::DivAssign: return "/=";
    case Op::ModAssign: return "%=";
    case Op::AndAssign: return "&=";
    case Op::OrAssign: return "|=";
    case Op::XorAssign: return "^=";
    case Op::ShlAssign: return "<<=";
    case Op::ShrAssign: return ">>=";
    }
    return "?";
}

std::unique_ptr<TranslationUnit> parseTokens(std::vector<Token> tokens, Language language, std::vector<Diagnostic>& diagnostics,
                                             const std::set<std::string>& knownTypes, bool usingStd,
                                             const std::set<std::string>& structTemplates, const std::set<std::string>& funcTemplates) {
    Parser parser(std::move(tokens), language, diagnostics, knownTypes);
    parser.usingStdInitial = usingStd;
    parser.extraStructTemplates = structTemplates;
    parser.extraFuncTemplates = funcTemplates;
    return parser.parseUnit();
}

std::unique_ptr<TranslationUnit> parseSource(const std::string& source, Language language,
                                             std::vector<Diagnostic>& diagnostics,
                                             const std::set<std::string>& knownTypes) {
    Lexer lexer(source, language, diagnostics);
    std::vector<Token> tokens = lexer.tokenize();
    Parser parser(std::move(tokens), language, diagnostics, knownTypes);
    return parser.parseUnit();
}

} // namespace cpplite::detail
