# CurrentState

**Milník:** M2 hotovo (Linux) → začíná M3 – 2.5D grafika a pohyb

## Hotovo
- M0: struktura, Godot 4.7.2, CMake + doctest, CI workflow
- M1: interpret `cpplite` fáze 1–4, 197 testů (GCC + Clang/ASan/UBSan)
- M2: GDExtension `CppLiteRuntime` (godot-cpp 10.0.0, API 4.7, CMake)
  - `compile(source, flags, lang)`, `run(entry, args, limits)`, `set_host(Callable)`,
    `count_statements`, `token_diff`, `make_struct`, `flags_for_phase`
  - převody Value ↔ Variant (Vec2↔Vector2, struct↔Dictionary s `_type`, objekty/enumy ↔ int)
  - testovací scéna `scenes/main/code_console.tscn` (CodeEdit + zvýraznění C++ + konzole)
  - GUT 9.7.1: 14 GDScript testů zelených (včetně akceptačního `print(1+2);` → `3`)
  - `game/tools/screenshot.gd` – render scény do PNG pro vizuální kontrolu

## Neověřeno
- Windows (MSVC build + GUT) – CI připravené, repo zatím není na GitHubu

## Jak spustit
```sh
cmake -S gdextension -B gdextension/build -DCMAKE_BUILD_TYPE=Release && cmake --build gdextension/build -j8
godot --path game                                   # konzole kouzel
godot --headless --path game -s res://addons/gut/gut_cmdln.gd -gexit   # GUT testy
```
