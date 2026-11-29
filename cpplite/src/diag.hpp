#pragma once

#include "cpplite/cpplite.hpp"

#include <string>

namespace cpplite::detail {

struct SourceLoc {
    int line = 0;
    int col = 0;
    int length = 1;
};

// Dvojjazyčný text: vybere se podle jazyka programu.
struct Text {
    std::string cs;
    std::string en;
    const std::string& pick(Language lang) const { return lang == Language::Czech ? cs : en; }
    bool empty() const { return cs.empty() && en.empty(); }
};

inline Diagnostic makeDiagnostic(Language lang, SourceLoc loc, std::string code, const Text& message,
                                 const Text& hint = {}, Severity severity = Severity::Error) {
    Diagnostic d;
    d.line = loc.line;
    d.col = loc.col;
    d.length = loc.length < 1 ? 1 : loc.length;
    d.code = std::move(code);
    d.message = message.pick(lang);
    d.hint = hint.pick(lang);
    d.severity = severity;
    return d;
}

} // namespace cpplite::detail
