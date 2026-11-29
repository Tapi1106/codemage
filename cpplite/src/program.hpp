#pragma once

#include "api.hpp"
#include "ast.hpp"
#include "cpplite/cpplite.hpp"
#include "types.hpp"

#include <map>
#include <memory>
#include <string>
#include <vector>

namespace cpplite::detail {

// Zkompilovaný program: AST s anotacemi + tabulky symbolů.
// Pořadí členů je důležité: typy musí žít déle než AST, které na ně ukazuje.
struct CompiledProgram {
    Language language = Language::Czech;
    FeatureFlags flags;
    TypeTable types;
    StandardApi api;
    std::unique_ptr<TranslationUnit> unit;
    std::map<std::string, std::vector<FunctionDecl*>> functionsByName;
    std::vector<FunctionDecl*> functionsById;   // všechny funkce včetně lambd a instancí šablon
    int globalCount = 0;
    bool ok = false;

    // Jméno hodnoty výčtu (pro print): "Element::Fire".
    std::string enumName(const std::string& type, int ordinal) const;
};

} // namespace cpplite::detail
