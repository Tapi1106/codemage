#pragma once

#include "ast.hpp"

#include <memory>
#include <set>
#include <string>
#include <vector>

namespace cpplite::detail {

// Rozparsuje zdrojový kód do AST. knownTypes = jména typů z herního API,
// aby parser poznal deklarace (`Enemy* e = ...`) od výrazů.
std::unique_ptr<TranslationUnit> parseSource(const std::string& source, Language language,
                                             std::vector<Diagnostic>& diagnostics,
                                             const std::set<std::string>& knownTypes);

} // namespace cpplite::detail
