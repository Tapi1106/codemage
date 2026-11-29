# CurrentState

**Milník:** M7a rozpracováno – hotové části 1 (D-036: `main`, `std::cout/cin/endl`, `long long`) , 2 (D-037: vlastní `enum class`), 3 (D-038: vlastní `namespace`), 4 (D-039: pole, `std::vector`, range-for), 5 (D-040: metody `std::string`, iterátory, `std::array`), 6 (D-041: `new/delete`) a 7 (D-042: chytré ukazatele, RAII).
Projekt připravený na práci z Windows (D-035, `docs/SETUP_WINDOWS.md`). 2. dějství je naplánované (PLAN M10–M12).

## Předání (2026-11-29) – stav pro dalšího agenta
- **Hotovo a ověřené:** M0–M6, M6b (1. dějství podle DESIGN_ONBOARDING), M7a části 1–7 (D-036–D-042).
  Testy: cpplite 327/327 (GCC, Clang+ASan/UBSan, MSVC v CI), GUT 153/153, CI zelené na Linuxu i Windows (commit dbd05e1).
- **Windows 11 ověřeno:** Godot 4.7.2 otevřel grafické okno s DLL z CI. Místní testy cpplite 327/327 (GCC/MSYS2) a GUT 153/153. Stažení obou DLL funguje ve Windows PowerShellu 5.1 (D-043).
- **Přesný další krok (dokončení M7a):** quest „Kouzlo bez magie“ (Region 4, DESIGN_ONBOARDING §8):
  1. v `game/scripts/ui/` terminálová konzole (`CodePanel` + výstupní pole + pole pro stdin → `RunLimits.input`
     přes nový klíč `input` v `CppLiteRuntime.run(..., limits)` v `gdextension/src/cpplite_runtime.cpp`),
  2. typ questu `program` v `Quests.evaluate_def` (entry `main`, testy stdin → očekávaný stdout),
  3. quest a Kodex v `tools/data/` (nový generátor pro R4 nebo rozšíření `region1_content.py`), test GUT,
  4. pak M7b podle `PLAN.md` (vlastní struct/class, šablony, lambdy, map/set/unordered_map, algoritmy, optional, výjimky).
- Začni `AGENTS.md`; nastavení Windows v `docs/SETUP_WINDOWS.md` (knihovnu stáhne `tools/fetch_gdextension.ps1`).

## Hotovo
- **DESIGN_ONBOARDING (§13 kroky 1–6):**
  - cpplite: neinicializovaná proměnná a `x++ + ++x` jako UB, varování `empty_if`/`empty_loop`/`missing_braces`,
    trace proměnných, `explainLine`, `char` od fáze 1
  - editor: tooltip na každém slově (`data/codex/tokens.json`), panel krabiček s historií hodnot, Vysvětli řádek,
    paleta dílků podle fáze, přátelské chyby s „Jak opravit“ a Kodexem (`mistakes.json`), zamčený kód s okénky,
    zvýraznění změn, historie pokusů, doplňování s popisem
  - prolog: mapa s Adinou věží, mistryně Ada, kroky 0–12 (`data/tutorial/prologue.json`), pomoc po 90 s,
    přeskočení testem 3 otázek, cvičný hack se zastaveným časem
  - questy `parsons`, `demo`, `modify`, Předpověz s možnostmi; žebřík R1 = 8 nových questů (strážný, učitel, pekař)
  - režimy Učeň / Kouzelník / Arcimág (`difficulty.json`), adaptivní pomoc (3 → nápověda zdarma, 5 → podobný příklad)
  - Strom Znalostí (K, 78 pojmů obou dějství), brána bosse R1, nástěnka ve vesnici (6 šablon výzev)
  - Kodex „Ve skutečném světě“ + „Co je herní a co skutečné C++“, export grimoáru do `user://export/`
- Testy: cpplite 248 (GCC i Clang+ASan/UBSan), GUT po souborech všechny zelené vč. `test_prologue.gd`
  (skriptovaný hráč projde všech 13 kroků) a `test_onboarding.gd`
- Screenshoty: `docs/screenshots/onboarding/`
- M0–M5, styl D-021/D-023, středověk D-022, M6 (D-024)
- **DESIGN_QUESTS_SPELLS.md §7 kroky 1–4:**
  - cpplite: TestRunner + omezení + `usedConstructs`, statistiky běhu pro typ kouzla, svitky API,
    přetečení signed int jako UB (běhová chyba), `unsigned`, `Stats`/`level()`, `Vec2::rotate`, nové elementy
  - QuestSystem (8 typů questů, viditelné/skryté testy, nápovědy za runy, hvězdy, zlato, prerekvizity),
    kniha úkolu s výsledky, Kodex v novém formátu, generované dialogy
  - SpellSystem: typy Reflex / Rituál / Velký rituál / Prastaré, mana a cooldown podle vzorců,
    typované sloty, živý řádek v editoru, efekty elementů, slabiny/odolnosti
  - `build()` + Oltář Sebe, úrovně z XP, škálování magií (kouzla, vybavení, řádky navíc)
  - Region 1 podle §5: r1_q01–r1_q08 + hlavní quest + boss; pekař, učitel, tréninkový dvůr, studna
  - Strážce Typů: tlak / obr / přesná rána, rozbité kouzlo → omráčení 3,5 s
- Čísla vyvážení: `game/data/balance/*.json`
- Testy: cpplite 223 (769 asercí, GCC i Clang+ASan/UBSan), GUT 133/133 – mj. referenční řešení všech questů,
  klasifikace typu kouzla vč. obejití prázdnou smyčkou a rozbalením, build(), simulace buildů proti bossovi,
  průchod Regionem 1 (všech 8 questů → boss → save/load)
- Screenshoty: `docs/screenshots/m6_design/`, přehled `docs/screenshots/m6_design_overview.png`

## Neověřeno / chybí
- Playtest prologu a R1 s 3–5 neprogramátory (DESIGN_ONBOARDING §12) – ručně
- Přístupnost §10 kromě velikosti písma (font pro dyslexii, barvy pro barvoslepé, rychlost dialogů) – M9
- Krokování kódu (od Regionu 3) – M8; „Kouzlo bez magie“ (std::cout) – M7a
- Celý běh GUT najednou trvá dlouho (prolog + region); spouštět po souborech s `-gconfig=` (Troubleshooting)
- Ruční playtest DESIGN změn (vyvážení je ověřené jen simulací), krokování kódu (režim ladění) – M8
- Velký rituál zatím nemá v Regionu 1 jak se odemknout (příznak `grand_ritual` dá až pozdější region)
- Ruční odehrání člověkem (playtest), poslech hudby
- Přemapování kláves v UI (akce jsou v `Controls`, uživatelské přemapování zatím ne), kontrastní téma (jen přepínač)
- Helma `onSpellIncoming`, sety předmětů, minimapa/mapa regionů (PLAN §8)
- Gamepad
