# WorkLog

## 2026-11-29
- Analýza PLAN.md, shrnutí a otázky; uživatel potvrdil postup „udělej to celé“.
- M0: repozitář, struktura, godot-cpp 10.0.0 submodul, cpplite kostra (CMake + doctest), CI.
- M1: veřejné API (`cpplite.hpp`, `value.hpp`), lexer (15 testů) → parser (28) → sema + interpret (150);
  testy psané napřed po komponentách. Clang+ASan/UBSan bez nálezů.
- Context7 mimo kvótu → API godot-cpp ověřeno z primárních zdrojů (tag 10.0.0-stable).
