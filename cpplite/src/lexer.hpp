#pragma once

#include "diag.hpp"

#include <cstdint>
#include <string>
#include <vector>

namespace cpplite::detail {

enum class TokenKind {
    End,
    Identifier,
    IntLiteral,
    DoubleLiteral,
    StringLiteral,
    CharLiteral,

    // klíčová slova
    KwInt, KwDouble, KwFloat, KwBool, KwVoid, KwAuto, KwChar, KwLong, KwShort, KwUnsigned, KwSigned,
    KwConst, KwIf, KwElse, KwSwitch, KwCase, KwDefault, KwFor, KwWhile, KwDo, KwBreak, KwContinue,
    KwReturn, KwTrue, KwFalse, KwNullptr, KwStruct, KwClass, KwPublic, KwPrivate, KwProtected,
    KwVirtual, KwOverride, KwNew, KwDelete, KwTemplate, KwTypename, KwUsing, KwNamespace,
    KwOperator, KwThis, KwSizeof, KwStatic, KwEnum, KwStaticCast, KwExplicit, KwTry, KwCatch, KwThrow,

    // interpunkce a operátory
    LParen, RParen, LBrace, RBrace, LBracket, RBracket, Semicolon, Comma, Dot, Arrow,
    ColonColon, Colon, Question,
    Plus, Minus, Star, Slash, Percent, PlusPlus, MinusMinus,
    Assign, PlusAssign, MinusAssign, StarAssign, SlashAssign, PercentAssign,
    AmpAssign, PipeAssign, CaretAssign, LessLessAssign, GreaterGreaterAssign,
    EqualEqual, BangEqual, Less, Greater, LessEqual, GreaterEqual,
    AmpAmp, PipePipe, Bang, Amp, Pipe, Caret, Tilde, LessLess, GreaterGreater,
};

const char* tokenSpelling(TokenKind kind);

struct Token {
    TokenKind kind = TokenKind::End;
    std::string text;      // identifikátor / obsah řetězce / původní zápis
    int line = 1;
    int col = 1;
    int length = 1;        // ve znacích
    std::int64_t intValue = 0;
    double doubleValue = 0.0;
    bool isUnsigned = false;   // literál se sufixem u (unsigned)
    bool isLongLong = false;   // literál se sufixem LL nebo větší než int (C++: první typ, do kterého se vejde)

    SourceLoc loc() const { return {line, col, length}; }
    bool is(TokenKind k) const { return kind == k; }
};

class Lexer {
public:
    Lexer(const std::string& source, Language language, std::vector<Diagnostic>& diagnostics);
    std::vector<Token> tokenize();

private:
    char peek(int offset = 0) const;
    char advance();
    bool atEnd() const { return pos_ >= src_.size(); }
    void skipWhitespaceAndComments();
    Token lexNumber();
    Token lexIdentifier();
    Token lexString();
    Token lexChar();
    bool lexEscape(char& out);
    Token make(TokenKind kind, int line, int col, std::string text);
    void error(int line, int col, int length, const char* code, Text message, Text hint = {});

    const std::string& src_;
    Language lang_;
    std::vector<Diagnostic>& diags_;
    size_t pos_ = 0;
    int line_ = 1;
    int col_ = 1;
};

} // namespace cpplite::detail
