# CurrentState

**Milník:** M6 hotovo (automaticky ověřeno) → další M7 (interpret fáze 5–8)

## Hotovo
- M0–M5, styl D-021/D-023, středověk D-022
- M6 (D-024): questy s testy, dialogy, NPC, inventář, vybavení s kódem (limity, stropy, přehřátí, hooky),
  kovárna, loot (tabulky, pity, seedovaný RNG), bedny se zámky, ukládání/načítání (3 sloty + autosave),
  nastavení, lokalizace cs/en, Kodex, hlavní menu, pauza, přechody mezi regiony
- **Akceptace (GUT `test_m6_region1.gd`):** Region 1 od začátku po bosse (stařešina → 3 úkoly „napiš funkci“
  → boss přes hackování → fáze 2 + bossova bedna), uložit, reset, načíst; brnění s vlastním `onHit` funguje,
  limit příkazů nejde obejít ani psaním na jeden řádek
- Testy: cpplite 197 (670 asercí), GUT 92/92

## Neověřeno / chybí
- Ruční odehrání člověkem (playtest), poslech hudby
- Přemapování kláves v UI (akce jsou v `Controls`, uživatelské přemapování zatím ne), kontrastní téma (jen přepínač)
- Helma `onSpellIncoming`, sety předmětů, minimapa/mapa regionů (PLAN §8)
- Windows/CI (repo není na GitHubu), gamepad
