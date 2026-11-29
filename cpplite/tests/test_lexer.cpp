#include "doctest.h"
#include "lexer.hpp"

using namespace cpplite;
using namespace cpplite::detail;

namespace {
std::vector<Token> lex(const std::string& src, std::vector<Diagnostic>* diags = nullptr) {
    std::vector<Diagnostic> local;
    Lexer lexer(src, Language::English, diags ? *diags : local);
    return lexer.tokenize();
}
} // namespace

TEST_SUITE("lexer") {

TEST_CASE("empty source yields only End") {
    auto t = lex("");
    REQUIRE(t.size() == 1);
    CHECK(t[0].kind == TokenKind::End);
}

TEST_CASE("identifiers, keywords and literals") {
    auto t = lex("int x = 42; double y = 3.5; bool b = true;");
    CHECK(t[0].kind == TokenKind::KwInt);
    CHECK(t[1].kind == TokenKind::Identifier);
    CHECK(t[1].text == "x");
    CHECK(t[2].kind == TokenKind::Assign);
    CHECK(t[3].kind == TokenKind::IntLiteral);
    CHECK(t[3].intValue == 42);
    CHECK(t[4].kind == TokenKind::Semicolon);
    CHECK(t[8].kind == TokenKind::DoubleLiteral);
    CHECK(t[8].doubleValue == doctest::Approx(3.5));
    CHECK(t[13].kind == TokenKind::KwTrue);
}

TEST_CASE("double literal forms") {
    auto t = lex("1.0 .5 2e3 1.5e-2 3.f");
    CHECK(t[0].doubleValue == doctest::Approx(1.0));
    CHECK(t[1].doubleValue == doctest::Approx(0.5));
    CHECK(t[2].doubleValue == doctest::Approx(2000.0));
    CHECK(t[3].doubleValue == doctest::Approx(0.015));
    CHECK(t[4].kind == TokenKind::DoubleLiteral);
}

TEST_CASE("line and column tracking") {
    auto t = lex("int a;\n  a = 1;");
    CHECK(t[0].line == 1);
    CHECK(t[0].col == 1);
    CHECK(t[3].text == "a");
    CHECK(t[3].line == 2);
    CHECK(t[3].col == 3);
}

TEST_CASE("columns count UTF-8 characters, not bytes") {
    auto t = lex("// čeština\n\"žluť\" x");
    CHECK(t[0].kind == TokenKind::StringLiteral);
    CHECK(t[0].text == "žluť");
    CHECK(t[1].col == 8);
}

TEST_CASE("comments are skipped") {
    auto t = lex("a // komentář\n/* blok\n komentář */ b");
    REQUIRE(t.size() == 3);
    CHECK(t[0].text == "a");
    CHECK(t[1].text == "b");
    CHECK(t[1].line == 3);
}

TEST_CASE("preprocessor lines are ignored") {
    auto t = lex("#include <iostream>\nint x;");
    CHECK(t[0].kind == TokenKind::KwInt);
    CHECK(t[0].line == 2);
}

TEST_CASE("multi-character operators") {
    auto t = lex("a += b && c || !d == e != f <= g >= h ++ -- -> :: << >>");
    std::vector<TokenKind> expected = {
        TokenKind::Identifier, TokenKind::PlusAssign, TokenKind::Identifier, TokenKind::AmpAmp,
        TokenKind::Identifier, TokenKind::PipePipe, TokenKind::Bang, TokenKind::Identifier,
        TokenKind::EqualEqual, TokenKind::Identifier, TokenKind::BangEqual, TokenKind::Identifier,
        TokenKind::LessEqual, TokenKind::Identifier, TokenKind::GreaterEqual, TokenKind::Identifier,
        TokenKind::PlusPlus, TokenKind::MinusMinus, TokenKind::Arrow, TokenKind::ColonColon,
        TokenKind::LessLess, TokenKind::GreaterGreater, TokenKind::End};
    REQUIRE(t.size() == expected.size());
    for (size_t i = 0; i < expected.size(); ++i) CHECK(t[i].kind == expected[i]);
}

TEST_CASE("string escapes and char literals") {
    auto t = lex(R"("a\nb\"c" 'x' '\n')");
    CHECK(t[0].text == "a\nb\"c");
    CHECK(t[1].kind == TokenKind::CharLiteral);
    CHECK(t[1].intValue == 'x');
    CHECK(t[2].intValue == '\n');
}

TEST_CASE("unterminated string is an error") {
    std::vector<Diagnostic> d;
    lex("\"abc\nint x;", &d);
    REQUIRE(d.size() == 1);
    CHECK(d[0].code == "unterminated_string");
    CHECK(d[0].line == 1);
}

TEST_CASE("unterminated block comment is an error") {
    std::vector<Diagnostic> d;
    lex("int x; /* never ends", &d);
    REQUIRE(d.size() == 1);
    CHECK(d[0].code == "unterminated_comment");
}

TEST_CASE("unknown character is reported with position") {
    std::vector<Diagnostic> d;
    auto t = lex("int a = 5 @ 3;", &d);
    REQUIRE(d.size() == 1);
    CHECK(d[0].code == "unknown_char");
    CHECK(d[0].col == 11);
    CHECK(t.back().kind == TokenKind::End);
}

TEST_CASE("integer literal overflow") {
    std::vector<Diagnostic> d;
    lex("int a = 99999999999999999999;", &d);   // víc než long long (menší čísla jsou long long, M7a)
    REQUIRE(d.size() == 1);
    CHECK(d[0].code == "int_overflow");
}

TEST_CASE("token length is recorded for underlining") {
    auto t = lex("counter");
    CHECK(t[0].length == 7);
}

} // TEST_SUITE
