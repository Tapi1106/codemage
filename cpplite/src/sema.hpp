#pragma once

#include "program.hpp"

#include <vector>

namespace cpplite::detail {

// Sémantická analýza: rozliší jména, spočítá typy, zkontroluje feature flagy
// a doplní do AST anotace, které potřebuje interpret (sloty proměnných, cíle volání…).
void analyze(CompiledProgram& program, std::vector<Diagnostic>& diagnostics);

} // namespace cpplite::detail
