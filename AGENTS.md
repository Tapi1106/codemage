# AGENTS.md – pokyny pro AI agenty (Claude Code, OpenAI Codex, …)

Tento soubor čte každý agent, který na projektu pokračuje. `CLAUDE.md` na něj jen odkazuje – pravidla jsou na jednom místě.

## Co je projekt

**CodeMage** – 2.5D pixel-art RPG v Godotu 4.7.2, ve kterém si hráč vybere programovací jazyk: **C++, Python, JavaScript, C#, Java, C nebo SQL**.
Kouzla, vybavení a hackování kouzel bossů jsou funkce, které hráč píše v herním editoru. Kampaň, výuka a výzvy se vybírají podle jazyka uložené hry (D-185, D-186 a D-268).
- `cpplite/` – vlastní bezpečný interpret podmnožiny C++ (C++17, CMake, doctest). Musí být **věrný skutečnému C++**;
  každá záměrná odchylka patří do Kodexu („Co je herní a co skutečné C++“) a do `docs/Decisions.md`.
- `gdextension/` – most do Godotu (`CppLiteRuntime`, godot-cpp 10.0.0 jako submodul).
- `game/` – Godot projekt (GDScript, testy GUT v `game/tests/`).
- `tools/` – generátory assetů (`tools/art`), dat (`tools/data`), map (`tools/maps`), skripty (stažení GDExtension z CI, sync do Obsidianu).
- C++ používá herní interpret v prvním dějství a kompilátor ve druhém. Python používá omezený interpret s vlastním obsahem v obou dějstvích. Generátory Pythonových variant jsou v tools/data/python_*.py. JavaScript, C#, Java, C a SQL mají omezené interprety v `game/scripts/systems/lang/` a obsah v `tools/data/languages/`, pravidla a postup jsou v [docs/LANGUAGES.md](docs/LANGUAGES.md).

Jazyk komunikace s uživatelem, dokumentace a herních textů: **čeština**.

## Veřejná vydání CodeMage

- Jediným repozitářem hry a vydání je veřejný `Tapi1106/codemage`. Hru stáhne a aktualizuje kdokoli bez účtu (D-260). Všechno, co se sem commitne nebo přiloží k vydání, je veřejné: žádná hesla, tokeny, osobní údaje, cesty s uživatelským jménem ani soubory, které se nesmějí šířit.
- Manifest `tools/install/release.tsv` ve větvi `main` určuje, co dostanou hráči. Jeho cestu, tři pole ani jména balíčků neměň, čtou je i starší spouštěče. Nové vydání publikuj jen se souhlasem zadavatele.
- Sestavuj a ověřuj vydání na autorově PC podle [postupu vydávání](docs/RELEASE_LOCAL.md). GitHub Actions spouštěj jen ručně, pokud si to uživatel vyžádá.
- Po ověření nahrávej pouze hotové balíčky, instalátory a soubor s údaji o vydání. Dočasné sestavení a testovací profil odstraň automaticky. Uložené hry a vývojové soubory při úklidu zůstanou.

## Pořadí čtení dokumentů

1. `docs/CurrentState.md` – kde projekt je, co je hotové, co zbývá v aktuálním milníku.
2. `PLAN.md` – celkové zadání a milníky (§12).
3. Návrhové dokumenty – mají přednost před PLAN.md tam, kde se liší, v tomto pořadí:
   `DESIGN_ONBOARDING.md` > `DESIGN_QUESTS_SPELLS.md` > `PLAN.md`.
4. `docs/Decisions.md` – všechna rozhodnutí (D-001 …), včetně odchylek od C++ a od návrhů.
5. Podle potřeby: `docs/Troubleshooting.md` (známé problémy), `docs/WorkLog.md` (historie), `docs/SETUP_WINDOWS.md`.

## Pravidla práce

- **Předání mezi Codexem a Claudem:** začni příkazy `git status --short --branch` a `git fetch --prune --tags`. Čistou větev `main` aktualizuj přes `git pull --ff-only`. Projdi poslední commity a porovnej `main` s tagem v `tools/install/release.tsv`. Tak poznáš, které změny už dostávají hráči a které čekají na vydání. Rozpracované změny jiného agenta nejdřív zkontroluj a zachovej.
- **Čísla rozhodnutí při souběhu:** zkontroluj poslední nadpis D-xxx v aktuálním `origin/main` i ve své větvi. Před pushem znovu načti vzdálenou větev a ověř, že se čísla neopakují. Případnou kolizi v rozpracovaných změnách oprav podle D-166.
- **Hudba:** soubory v `game/assets/music_local/` slouží jen pro místní přehrávání. Volba hudby se řídí klíčem scény a pořadím v `Audio.music_stream()`. Před změnou klíče, názvu nebo přípony zkontroluj oba adresáře a výsledný export. Soukromé skladby, kopie a jména autorů řeš pouze po výslovném zadání uživatele.

- **Milníky:** pracuj po milnících a jejich částech z `docs/CurrentState.md` / `PLAN.md`. Větší odchylky od návrhu,
  mazání souborů nebo změny architektury nejdřív odsouhlas s uživatelem.
- **Testy před dokončením:** `cpplite` se vyvíjí **test-first** (nejdřív test v `cpplite/tests/`, pak kód).
  Krok je hotový, až projdou: testy cpplite (GCC i Clang s ASan/UBSan, kód musí jít přeložit i MSVC),
  všechny testy GUT a referenční řešení questů / prologu.
- **Testy na Linuxu i Windows**: prováděj lokálně. Ruční Actions běh po spuštění zkontroluj a oprav, co selže. Žádný platformně specifický kód ve hře (jen `res://` a `user://`; jedinou výjimkou je plánovaný
  `CompilerBackend`, D-034). Žádné `__builtin_*` bez náhrady pro MSVC.
- **Dokumentace po každém kroku:** aktualizuj `docs/CurrentState.md`, přidej rozhodnutí do `docs/Decisions.md`,
  záznam do `docs/WorkLog.md`, při problému `docs/Troubleshooting.md`, u milníků `PLAN.md`.
  `docs/` je zdroj pravdy; Obsidian je jen kopie (`python tools/sync_obsidian.py`, na Windows se přeskočí, pokud vault není).
- **Commit + push** po každém logickém kroku (malé, srozumitelné commity v češtině). Před prací `git pull`.
- **Assety a data se generují** (`tools/art/build_all.py`, `tools/data/*.py`, `tools/maps/build_maps.py`) a výsledky
  se commitují (D-035) – needituj vygenerované soubory ručně, uprav generátor a spusť ho.
- **Filmové předěly (cinematiky)** se vyrábějí v Blenderu podle `docs/CINEMATICS.md`. Zásady v něm jsou trvalé
  pravidlo zadavatele: každý předěl je filmová scéna (režie, kamera v 3D prostoru, světlo, živé prostředí, hrající
  postavy, střih, zvuk), ne záznam hraní. Před finálním renderem je povinná kontrola celého průběhu.
  Hotová videa se generují (`tools/cinematics/build.py`) a needitují se ručně.
- Herní texty a obsah questů/Kodexu/prologu jsou v generátorech `tools/data/region1_content.py` a `tools/data/onboarding_content.py`.
- Konce řádků řídí `.gitattributes` (LF; `.ps1/.bat` CRLF).

## Build, testy, hra

Předpoklady: Godot 4.7.2, CMake ≥ 3.20, kompilátor C++17 (GCC/Clang, na Windows MSVC – Build Tools 2022), Python ≥ 3.10.
Postup pro čisté Windows 11: **[docs/SETUP_WINDOWS.md](docs/SETUP_WINDOWS.md)**.

```sh
git submodule update --init --recursive

# interpret + testy
cmake -S cpplite -B cpplite/build && cmake --build cpplite/build --parallel 4
ctest --test-dir cpplite/build --output-on-failure          # nebo ./cpplite/build/cpplite_tests
# sanitizery (Linux/Clang):
cmake -S cpplite -B cpplite/build-asan -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" && cmake --build cpplite/build-asan && ./cpplite/build-asan/cpplite_tests

# GDExtension → game/bin/ (nebo bez kompilace: tools/fetch_gdextension.sh / tools/fetch_gdextension.ps1)
cmake -S gdextension -B gdextension/build -DGODOTCPP_TARGET=template_debug
cmake --build gdextension/build --config Release --parallel 4 --target cpplite_gdext

# import (po nových class_name / assetech), testy GUT, hra
godot --headless --editor --path game --quit
godot --headless --path game -s res://addons/gut/gut_cmdln.gd -gexit
godot --headless --path game -s res://addons/gut/gut_cmdln.gd -gconfig= -gtest=res://tests/test_prologue.gd -gexit
godot --path game

# screenshoty (okno 1920×1080)
godot --path game --resolution 1920x1080 -s tools/onboarding_shots.gd -- <výstupní složka>
```

Na Windows místo `godot` použij `Godot_v4.7.2-stable_win64_console.exe` (viz SETUP_WINDOWS.md).

## Užitečné vědět

- GUT čekání (`wait_seconds`) se zastaví, když je strom pozastavený nebo `Engine.time_scale = 0` – viz Troubleshooting.
- Testy pravidel nastavují `Settings.difficulty = "kouzelnik"`; výchozí režim hry je Učeň.
- Nové `class_name` vyžadují import projektu, jinak GUT hlásí „Could not find type“.
- Commity končí řádkem `Co-Authored-By:` agenta, který je napsal (pokud to nástroj vyžaduje).
