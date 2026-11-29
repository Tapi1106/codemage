#pragma once

#include "program.hpp"

#include <vector>

namespace cpplite::detail {

// Metody kontejnerů (M7a). Hodnota se ukládá do CallExpr::containerOp.
enum class ContainerOp { Size, PushBack, PopBack, Back, Front, Empty, Clear, At, Resize, Substr, Find, Begin, End, Erase, Insert,
                         SmartGet, SmartReset, SmartUseCount, EmplaceBack, Reserve };

// Sémantická analýza: rozliší jména, spočítá typy, zkontroluje feature flagy
// a doplní do AST anotace, které potřebuje interpret (sloty proměnných, cíle volání…).
void analyze(CompiledProgram& program, std::vector<Diagnostic>& diagnostics);

} // namespace cpplite::detail
