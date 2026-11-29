# CurrentState

**Milník:** M1 hotovo (lokálně) → začíná M2 – Napojení na Godot

## Hotovo
- M0: struktura repozitáře, Godot 4.7.2 projekt, CMake + doctest, CI workflow (nespuštěné – viz Troubleshooting)
- M1: interpret `cpplite` – lexer, parser (s recovery), sémantika, tree-walking interpret
  - fáze 1–4: proměnné, výrazy, if/switch/?:, cykly, funkce, přetěžování, rekurze, const, reference parametrů
  - herní API: Mage, World, Enemy*, Target, Vec2, Spell, Damage, Element, Event, wait, rand, print, std::math
  - limity kroků / hloubky / haldy, deterministický RNG, Segfault na nullptr
  - feature flagy + hlášky („Cykly ještě neovládáš…“), countStatements, tokenDiff
  - **193 testů, 657 asercí** – GCC 16 i Clang + ASan/UBSan čisté

## Neověřeno
- Windows/MSVC build (čeká na GitHub repo + CI)

## Další krok
- M2: GDExtension `CppLiteRuntime`, test scéna s editorem a konzolí
