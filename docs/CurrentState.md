# CurrentState

**Milník:** M6 + DESIGN_QUESTS_SPELLS (D-025–D-030) hotovo, automaticky ověřeno → čeká na „pokračuj“ (M7)

## Hotovo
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
- Ruční playtest DESIGN změn (vyvážení je ověřené jen simulací), krokování kódu (režim ladění) – M8
- Velký rituál zatím nemá v Regionu 1 jak se odemknout (příznak `grand_ritual` dá až pozdější region)
- Ruční odehrání člověkem (playtest), poslech hudby
- Přemapování kláves v UI (akce jsou v `Controls`, uživatelské přemapování zatím ne), kontrastní téma (jen přepínač)
- Helma `onSpellIncoming`, sety předmětů, minimapa/mapa regionů (PLAN §8)
- Windows/CI (repo není na GitHubu), gamepad
