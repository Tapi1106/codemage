# CodeMage

2.5D pixel-art open-world RPG, ve kterém se učíš C++, Python, JavaScript, C#, Javu, C nebo SQL. V hlavním menu
vybereš programovací jazyk nové hry, uložené pozice si ho pamatují. Každý jazyk má vlastní úkoly,
jejich zadavatele a místa ve světě, příručku i kouzla bossů.
**Kouzla i chování výbavy píšeš jako funkce.**

## Stáhnout a hrát

**[⬇ Stáhnout hru](https://github.com/Tapi1106/codemage/releases)** – zdarma, pro Windows a Linux (x86-64), bez účtu na GitHubu.

- **Windows 10/11** – stáhni a spusť `CodeMage-Instalator-Windows.exe`, vyber umístění, zaškrtni jazyky, které se chceš učit, a rozhodni, jestli chceš zástupce na ploše. Instalátor není digitálně podepsaný, proto Windows může zobrazit upozornění: klikni na **Další informace → Přesto spustit**. [Zdroj instalátoru](tools/install/windows)
- **Linux** – stáhni a spusť `bash CodeMage-Instalator-Linux.sh`, vyber umístění a jazyky v instalačním okně a případně přidej hru do nabídky aplikací. [Zdroj instalátoru](tools/install/linux)

Instalátor stáhne hru, ověří ji a připraví skutečné překladače zvolených jazyků a Git. Další jazyk přidáš tak, že ho spustíš znovu, nebo si ho hra dotáhne sama. Další verze si hra stahuje sama, uložené pozice zůstávají. Filmy příběhu se stahují zvlášť v plné (1,6 GB), nebo úsporné kvalitě (0,6 GB). [Podrobný návod a řešení potíží](docs/HRANI.md)

## Co tě čeká ve hře

- **První dějství** používá vestavěný interpret. Postupně se učíš psát kouzla, zkoušet je v soubojích a opravovat chyby v herním editoru.
- **Druhé dějství** v režimu C++ pracuje se skutečným kompilátorem C++20 a více soubory. Ostatní jazyky používají vestavěný interpret a pokračují celými programy, daty, chybami a testy.
- **Po dohrání** přijdou generované výzvy v Režimu Mistra s odděleným žebříčkem pro každý jazyk.

| Město Funkcí | Přístav pod Citadelou |
| --- | --- |
| ![Tržiště a radnice ve Městě Funkcí](docs/screenshots/playtest/mesto-funkci.jpg) | ![Kupecká loď u mola na jezeře](docs/screenshots/playtest/pristav.jpg) |
| **Citadela Tříd** | **Město Hlaviček** |
| ![Hradby a katedrála Citadely Tříd](docs/screenshots/playtest/citadela-hradby.jpg) | ![Kamenný most do Města Hlaviček](docs/screenshots/playtest/mesto-hlavicek-ulice.jpg) |
| **Prolog s Adou** | **Druhé dějství · herní editor** |
| ![Ada v prologu](docs/screenshots/playtest/prolog.jpg) | ![Herní editor s více zdrojovými soubory v Městě Hlaviček](docs/screenshots/playtest/mesto-hlavicek.png) |

## Jak fungují aktualizace

Spouštěj hru přes zástupce vytvořeného grafickým instalátorem. Na Linuxu můžeš použít i `./CodeMage.sh --play` v instalační složce. Spouštěč při startu kontroluje [seznam verzí](tools/install/release.tsv) na GitHubu, ověří stažený balíček pro tvůj systém a přepne na novou verzi. Bez internetu nebo po chybě stahování spustí verzi, kterou už máš. Uložené pozice zůstávají. Pokud se tvoje starší instalace sama neaktualizuje, nainstaluj jednou novou verzi instalátorem do stejné složky. Přenosný ZIP nebo TAR.GZ aktualizuješ ručním stažením nového vydání.

Aby se změna ze zdrojového kódu dostala k hráčům, nejdřív z ní exportuj hru, nahraj balíčky Windows a Linux pod novým tagem v GitHub Releases a potom přepni seznam verzí na tento tag s kontrolními součty SHA-256 obou balíčků. Samotný commit na GitHubu nainstalovanou hru neaktualizuje.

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

## Sestavení ze zdrojového kódu

Tento postup je pro vývojáře, kteří chtějí upravovat hru nebo interpret a zkoušet změny lokálně. Ke hraní stačí instalátor nahoře.

| Krok | Co dělá |
| --- | --- |
| Submoduly | Stáhne závislosti projektu včetně vazeb C++ pro Godot. |
| cpplite a CTest | Sestaví samostatný interpret a spustí jeho jednotkové testy. |
| GDExtension | Sestaví knihovnu interpretu, kterou Godot načte z `game/bin/`. |
| Generátor assetů | Znovu vytvoří herní grafiku, modely a zvuky po změně generátorů. |
| Godot | Otevře místní kopii hry se změnami, které právě vyvíjíš. |

```sh
git submodule update --init --recursive

cmake -S cpplite -B cpplite/build
cmake --build cpplite/build --config Release
ctest --test-dir cpplite/build -C Release --output-on-failure

cmake -S gdextension -B gdextension/build -DCMAKE_BUILD_TYPE=Release -DGODOTCPP_TARGET=template_debug
cmake --build gdextension/build --config Release --target cpplite_gdext

python tools/art/build_all.py
godot --path game
```

Vydání se sestavují a ověřují místně podle [postupu vydávání](docs/RELEASE_LOCAL.md). Hotové balíčky jsou v [Releases](https://github.com/Tapi1106/codemage/releases). Plán a postup vývoje jsou v [PLAN.md](PLAN.md) a [docs/CurrentState.md](docs/CurrentState.md).

## Licence

[MIT](LICENSE) © 2026 Tapi1106. Knihovny a fonty třetích stran: [CREDITS.md](CREDITS.md).
