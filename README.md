# CodeMage

2.5D pixel-art open-world RPG, ve kterém se učíš C++. Kouzla, brnění a hůlky jsou
**funkce, které si napíšeš sám** – spouští je bezpečný interpret podmnožiny C++ (`cpplite`).

## Stáhnout a hrát

Hra pro Windows a Linux (x86-64) obsahuje obě dějství. Instalátory stáhnou hru a zajistí kompilátor C++20 pro druhé dějství. Spouštěč kontroluje aktualizace na GitHubu při každém startu.

- **Windows 10/11** – spusť `CodeMage-Instalator-Windows.exe`, vyber umístění a rozhodni, jestli chceš zástupce na ploše. Zástupce v nabídce Start se vytvoří vždy. [Zdroj instalátoru](tools/install/windows)
- **Linux** – spusť `bash CodeMage-Instalator-Linux.sh`, vyber umístění v instalačním okně a případně přidej hru do nabídky aplikací. [Zdroj instalátoru](tools/install/linux)

[Vydání ke stažení](https://github.com/Tapi1106/codemage/releases) · [Podrobný návod](docs/HRANI.md)

![Prolog s Adou](docs/screenshots/playtest/prolog.jpg)
![Vesnice za branou](docs/screenshots/playtest/vesnice.jpg)

Kompletní zadání: [PLAN.md](PLAN.md). Stav vývoje: [docs/CurrentState.md](docs/CurrentState.md).

## Struktura

| Složka | Obsah |
|---|---|
| `cpplite/` | samostatná C++17 knihovna – interpret (CMake + doctest) |
| `gdextension/` | GDExtension wrapper `CppLiteRuntime` (godot-cpp 10, API 4.7) |
| `game/` | Godot 4.7 projekt |
| `tools/art/` | generátory všech assetů (grafika, modely, zvuk) |
| `docs/` | dokumentace vývoje |

> AI agenti (Claude Code, OpenAI Codex, …): začněte souborem [AGENTS.md](AGENTS.md).

## Požadavky pro vývoj ze zdrojového kódu

> Windows 11 od nuly: [docs/SETUP_WINDOWS.md](docs/SETUP_WINDOWS.md). Hotovou knihovnu interpretu z CI stáhne
> `tools/fetch_gdextension.sh` / `tools/fetch_gdextension.ps1` (bez kompilace C++).

- Godot **4.7.2**
- CMake ≥ 3.20, kompilátor C++17 (GCC/Clang na Linuxu, MSVC na Windows)
- Python ≥ 3.10 + Pillow (`pip install -r tools/art/requirements.txt`)

## Build

```sh
git submodule update --init

# interpret + testy
cmake -S cpplite -B cpplite/build && cmake --build cpplite/build && ctest --test-dir cpplite/build

# GDExtension (výsledek v game/bin/)
cmake -S gdextension -B gdextension/build -DCMAKE_BUILD_TYPE=Release
cmake --build gdextension/build --config Release

# assety
python tools/art/build_all.py

# hra
godot --path game
```

## Licence

[MIT](LICENSE) © 2026 Tapi1106. Knihovny a fonty třetích stran: [CREDITS.md](CREDITS.md).
