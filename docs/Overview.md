# CodeMage – Overview

2.5D pixel-art open-world RPG na učení C++. Kouzla, vybavení a hackování kouzel bossů
jsou C++ funkce, které hráč píše v herním editoru; spouští je bezpečný interpret `cpplite`.

- **Repozitář:** `~/Projekty/codemage`
- **Zadání:** `PLAN.md` (hlavní zdroj pravdy)
- **Engine:** Godot 4.7.2 (GDScript) + GDExtension (godot-cpp 10.0.0, API 4.7)
- **Interpret:** `cpplite/` – C++17, CMake, doctest
- **Platformy:** Linux x86_64 (X11 + Wayland), Windows x86_64
- **Assety:** generované skripty v `tools/art/` (`python tools/art/build_all.py`)

## Dokumenty
- [[CurrentState]] – kde projekt právě je
- [[WorkLog]] – chronologický deník
- [[Decisions]] – architektonická rozhodnutí (ADR)
- [[Troubleshooting]] – problémy a jejich řešení
