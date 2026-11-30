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

// Rozparsuje už rozdělené tokeny (instance šablon – tokeny definice s dosazenými typy).
std::unique_ptr<TranslationUnit> parseTokens(std::vector<Token> tokens, Language language, std::vector<Diagnostic>& diagnostics,
                                             const std::set<std::string>& knownTypes, bool usingStd,
                                             const std::set<std::string>& structTemplates, const std::set<std::string>& funcTemplates);

} // namespace cpplite::detail
