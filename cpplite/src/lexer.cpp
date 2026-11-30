#include "lexer.hpp"

#include <cctype>
#include <cstdlib>
#include <limits>
#include <unordered_map>

namespace cpplite::detail {

namespace {

bool isIdentStart(char c) { return std::isalpha(static_cast<unsigned char>(c)) || c == '_'; }
bool isIdentChar(char c) { return std::isalnum(static_cast<unsigned char>(c)) || c == '_'; }
bool isDigit(char c) { return c >= '0' && c <= '9'; }
bool isContinuationByte(char c) { return (static_cast<unsigned char>(c) & 0xC0) == 0x80; }

const std::unordered_map<std::string, TokenKind>& keywords() {
    static const std::unordered_map<std::string, TokenKind> table = {
        {"int", TokenKind::KwInt},         {"double", TokenKind::KwDouble},
        {"float", TokenKind::KwFloat},     {"bool", TokenKind::KwBool},
        {"void", TokenKind::KwVoid},       {"auto", TokenKind::KwAuto},
        {"char", TokenKind::KwChar},       {"long", TokenKind::KwLong},
        {"short", TokenKind::KwShort},     {"unsigned", TokenKind::KwUnsigned},
        {"signed", TokenKind::KwSigned},   {"const", TokenKind::KwConst},
        {"if", TokenKind::KwIf},           {"else", TokenKind::KwElse},
        {"switch", TokenKind::KwSwitch},   {"case", TokenKind::KwCase},
        {"default", TokenKind::KwDefault}, {"for", TokenKind::KwFor},
        {"while", TokenKind::KwWhile},     {"do", TokenKind::KwDo},
        {"break", TokenKind::KwBreak},     {"continue", TokenKind::KwContinue},
        {"return", TokenKind::KwReturn},   {"true", TokenKind::KwTrue},
        {"false", TokenKind::KwFalse},     {"nullptr", TokenKind::KwNullptr},
        {"struct", TokenKind::KwStruct},   {"class", TokenKind::KwClass},
        {"public", TokenKind::KwPublic},   {"private", TokenKind::KwPrivate},
        {"protected", TokenKind::KwProtected}, {"virtual", TokenKind::KwVirtual},
        {"override", TokenKind::KwOverride}, {"new", TokenKind::KwNew},
        {"delete", TokenKind::KwDelete},   {"template", TokenKind::KwTemplate},
        {"typename", TokenKind::KwTypename}, {"using", TokenKind::KwUsing},
        {"namespace", TokenKind::KwNamespace}, {"operator", TokenKind::KwOperator},
        {"this", TokenKind::KwThis},       {"sizeof", TokenKind::KwSizeof},
        {"static", TokenKind::KwStatic},   {"enum", TokenKind::KwEnum},
        {"static_cast", TokenKind::KwStaticCast}, {"explicit", TokenKind::KwExplicit},
        {"try", TokenKind::KwTry},         {"catch", TokenKind::KwCatch},   {"throw", TokenKind::KwThrow},
    };
    return table;
}

struct Punct {
    const char* text;
    TokenKind kind;
};

// Seřazeno od nejdelších, aby vyhrálo nejdelší shodné (maximal munch).
const Punct kPunctuators[] = {
    {"<<=", TokenKind::LessLessAssign}, {">>=", TokenKind::GreaterGreaterAssign},
    {"->", TokenKind::Arrow},   {"::", TokenKind::ColonColon}, {"++", TokenKind::PlusPlus},
    {"--", TokenKind::MinusMinus}, {"+=", TokenKind::PlusAssign}, {"-=", TokenKind::MinusAssign},
    {"*=", TokenKind::StarAssign}, {"/=", TokenKind::SlashAssign}, {"%=", TokenKind::PercentAssign},
    {"&=", TokenKind::AmpAssign}, {"|=", TokenKind::PipeAssign}, {"^=", TokenKind::CaretAssign},
    {"==", TokenKind::EqualEqual}, {"!=", TokenKind::BangEqual}, {"<=", TokenKind::LessEqual},
    {">=", TokenKind::GreaterEqual}, {"&&", TokenKind::AmpAmp}, {"||", TokenKind::PipePipe},
    {"<<", TokenKind::LessLess}, {">>", TokenKind::GreaterGreater},
    {"(", TokenKind::LParen}, {")", TokenKind::RParen}, {"{", TokenKind::LBrace},
    {"}", TokenKind::RBrace}, {"[", TokenKind::LBracket}, {"]", TokenKind::RBracket},
    {";", TokenKind::Semicolon}, {",", TokenKind::Comma}, {".", TokenKind::Dot},
    {":", TokenKind::Colon}, {"?", TokenKind::Question}, {"+", TokenKind::Plus},
    {"-", TokenKind::Minus}, {"*", TokenKind::Star}, {"/", TokenKind::Slash},
    {"%", TokenKind::Percent}, {"=", TokenKind::Assign}, {"<", TokenKind::Less},
    {">", TokenKind::Greater}, {"!", TokenKind::Bang}, {"&", TokenKind::Amp},
    {"|", TokenKind::Pipe}, {"^", TokenKind::Caret}, {"~", TokenKind::Tilde},
};

} // namespace

const char* tokenSpelling(TokenKind kind) {
    switch (kind) {
    case TokenKind::End: return "konec souboru";
    case TokenKind::Identifier: return "identifikátor";
    case TokenKind::IntLiteral: return "celé číslo";
    case TokenKind::DoubleLiteral: return "desetinné číslo";
    case TokenKind::StringLiteral: return "řetězec";
    case TokenKind::CharLiteral: return "znak";
    default: break;
    }
    for (const auto& p : kPunctuators)
        if (p.kind == kind) return p.text;
    for (const auto& [text, k] : keywords())
        if (k == kind) return text.c_str();
    return "?";
}

Lexer::Lexer(const std::string& source, Language language, std::vector<Diagnostic>& diagnostics)
    : src_(source), lang_(language), diags_(diagnostics) {}

char Lexer::peek(int offset) const {
    size_t i = pos_ + static_cast<size_t>(offset);
    return i < src_.size() ? src_[i] : '\0';
}

char Lexer::advance() {
    char c = src_[pos_++];
    if (c == '\n') {
        ++line_;
        col_ = 1;
    } else if (!isContinuationByte(c)) {
        ++col_;
    }
    return c;
}

void Lexer::error(int line, int col, int length, const char* code, Text message, Text hint) {
    diags_.push_back(makeDiagnostic(lang_, {line, col, length}, code, message, hint));
}

Token Lexer::make(TokenKind kind, int line, int col, std::string text) {
    Token t;
    t.kind = kind;
    t.text = std::move(text);
    t.line = line;
    t.col = col;
    t.length = (line_ == line) ? std::max(1, col_ - col) : 1;
    return t;
}

void Lexer::skipWhitespaceAndComments() {
    bool lineStart = (pos_ == 0);
    while (!atEnd()) {
        char c = peek();
        if (c == '\n') {
            advance();
            lineStart = true;
        } else if (std::isspace(static_cast<unsigned char>(c))) {
            advance();
        } else if (c == '#' && lineStart) {
            // Direktivy preprocesoru (#include ...) se ignorují.
            while (!atEnd() && peek() != '\n') advance();
        } else if (c == '/' && peek(1) == '/') {
            while (!atEnd() && peek() != '\n') advance();
        } else if (c == '/' && peek(1) == '*') {
            int line = line_, col = col_;
            advance();
            advance();
            bool closed = false;
            while (!atEnd()) {
                if (peek() == '*' && peek(1) == '/') {
                    advance();
                    advance();
                    closed = true;
                    break;
                }
                advance();
            }
            if (!closed)
                error(line, col, 2, "unterminated_comment",
                      {"neukončený komentář – chybí '*/'", "unterminated comment – missing '*/'"});
            lineStart = false;
        } else {
            break;
        }
    }
}

std::vector<Token> Lexer::tokenize() {
    std::vector<Token> tokens;
    for (;;) {
        skipWhitespaceAndComments();
        if (atEnd()) break;
        char c = peek();
        if (isDigit(c) || (c == '.' && isDigit(peek(1)))) {
            tokens.push_back(lexNumber());
        } else if (isIdentStart(c)) {
            tokens.push_back(lexIdentifier());
        } else if (c == '"') {
            tokens.push_back(lexString());
        } else if (c == '\'') {
            tokens.push_back(lexChar());
        } else {
            bool matched = false;
            for (const auto& p : kPunctuators) {
                size_t len = std::char_traits<char>::length(p.text);
                if (src_.compare(pos_, len, p.text) == 0) {
                    int line = line_, col = col_;
                    for (size_t i = 0; i < len; ++i) advance();
                    tokens.push_back(make(p.kind, line, col, p.text));
                    matched = true;
                    break;
                }
            }
            if (!matched) {
                int line = line_, col = col_;
                std::string ch(1, advance());
                while (!atEnd() && isContinuationByte(peek())) ch += advance();
                error(line, col, 1, "unknown_char",
                      {"neznámý znak '" + ch + "'", "unknown character '" + ch + "'"});
            }
        }
    }
    Token end;
    end.kind = TokenKind::End;
    end.line = line_;
    end.col = col_;
    tokens.push_back(end);
    return tokens;
}

Token Lexer::lexNumber() {
    int line = line_, col = col_;
    size_t start = pos_;
    bool isDouble = false;
    while (isDigit(peek())) advance();
    if (peek() == '.') {
        isDouble = true;
        advance();
        while (isDigit(peek())) advance();
    }
    if ((peek() == 'e' || peek() == 'E') &&
        (isDigit(peek(1)) || ((peek(1) == '+' || peek(1) == '-') && isDigit(peek(2))))) {
        isDouble = true;
        advance();
        if (peek() == '+' || peek() == '-') advance();
        while (isDigit(peek())) advance();
    }
    std::string text = src_.substr(start, pos_ - start);
    bool isUnsigned = false;
    bool longSuffix = false;
    if (!isDouble && (peek() == 'u' || peek() == 'U')) {
        isUnsigned = true;
        advance();
    }
    if (!isDouble && (peek() == 'l' || peek() == 'L')) {
        // L = long (ve hře 32 bitů jako int), LL = long long (64 bitů)
        advance();
        if (peek() == 'l' || peek() == 'L') {
            advance();
            longSuffix = true;
        }
    }
    if (peek() == 'f' || peek() == 'F') {
        isDouble = true;
        advance();
    }
    Token t = make(isDouble ? TokenKind::DoubleLiteral : TokenKind::IntLiteral, line, col, text);
    if (isDouble) {
        t.doubleValue = std::strtod(text.c_str(), nullptr);
    } else {
        // Ruční převod, aby šlo spolehlivě poznat přetečení na všech platformách.
        std::int64_t value = 0;
        bool overflow = false;
        const std::int64_t limit = isUnsigned ? 4294967295LL : std::numeric_limits<std::int64_t>::max();
        t.isUnsigned = isUnsigned;
        for (char d : text) {
            int digit = d - '0';
            if (value > (limit - digit) / 10) {
                overflow = true;
                break;
            }
            value = value * 10 + digit;
        }
        if (overflow)
            error(line, col, t.length, "int_overflow",
                  isUnsigned ? Text{"číslo " + text + " je pro typ unsigned příliš velké (max. 4294967295)",
                                    "number " + text + " is too large for unsigned (max 4294967295)"}
                             : Text{"číslo " + text + " je příliš velké i pro long long (max. 9223372036854775807)",
                                    "number " + text + " is too large even for long long"});
        // C++: literál bez sufixu má první typ, do kterého se vejde (int → long → long long; long má ve hře 32 bitů)
        t.isLongLong = !isUnsigned && (longSuffix || value > std::numeric_limits<std::int32_t>::max());
        t.intValue = overflow ? 0 : value;
    }
    return t;
}

Token Lexer::lexIdentifier() {
    int line = line_, col = col_;
    size_t start = pos_;
    while (isIdentChar(peek())) advance();
    std::string text = src_.substr(start, pos_ - start);
    auto it = keywords().find(text);
    return make(it != keywords().end() ? it->second : TokenKind::Identifier, line, col, text);
}

bool Lexer::lexEscape(char& out) {
    char e = advance();
    switch (e) {
    case 'n': out = '\n'; return true;
    case 't': out = '\t'; return true;
    case 'r': out = '\r'; return true;
    case '0': out = '\0'; return true;
    case '\\': out = '\\'; return true;
    case '\'': out = '\''; return true;
    case '"': out = '"'; return true;
    default: out = e; return false;
    }
}

Token Lexer::lexString() {
    int line = line_, col = col_;
    advance();  // "
    std::string value;
    while (!atEnd() && peek() != '"' && peek() != '\n') {
        char c = advance();
        if (c == '\\' && !atEnd()) {
            char e;
            if (!lexEscape(e))
                error(line_, col_ - 2, 2, "bad_escape",
                      {"neznámá escape sekvence", "unknown escape sequence"});
            value += e;
        } else {
            value += c;
        }
    }
    if (atEnd() || peek() != '"') {
        error(line, col, 1, "unterminated_string",
              {"neukončený řetězec – chybí uvozovka '\"'", "unterminated string – missing '\"'"});
    } else {
        advance();
    }
    return make(TokenKind::StringLiteral, line, col, value);
}

Token Lexer::lexChar() {
    int line = line_, col = col_;
    advance();  // '
    char value = '\0';
    if (peek() == '\\') {
        advance();
        lexEscape(value);
    } else if (!atEnd() && peek() != '\n') {
        value = advance();
    }
    if (peek() == '\'') {
        advance();
    } else {
        error(line, col, 1, "unterminated_char",
              {"neukončený znak – chybí apostrof '''", "unterminated character literal"});
    }
    Token t = make(TokenKind::CharLiteral, line, col, std::string(1, value));
    t.intValue = static_cast<unsigned char>(value);
    return t;
}

} // namespace cpplite::detail
