# Assety

Vše generuje `python tools/art/build_all.py` (Pillow; bez dalších knihoven). Žádné assety třetích stran.
Paleta pro sprity/efekty/UI: 40 barev (`tools/art/palette.py` → `game/assets/palette.png`); build kontroluje,
že každý PNG spritů používá jen ji (výjimky: `shadow.png`, `noise.png`, font – obarvují se za běhu).
3D svět (D-021) používá barvy ve vrcholech odvozené z palety + toon stínování.

| Soubor | Formát / rozměry | Obsah | Skript |
|---|---|---|---|
| `assets/palette.png` | 40×1 | paleta | `tiles.py` |
| `assets/textures/noise.png` | 32×32 šedá | zrnitost terénu (násobí barvu) | `tiles.py` |
| `assets/textures/shadow.png` | 16×8 | blob stín pod postavy | `tiles.py` |
| `assets/textures/tiles*/` | 16×16 | starší dlaždice (zatím ponechané pro ikony/UI) | `tiles.py` |
| `assets/sprites/characters/*.png` (+ `.json`) | snímky 48×48 | hráč + NPC; řádky = animace × směr (down, up, side): idle 2, walk 4, cast 3, hit 2, death 4 | `characters.py` |
| `assets/sprites/enemies/*.png` (+ `.json`) | 32×32, boss 64×64 | slime ×2, brouk, Strážce Typů; idle, move, attack, hit, death | `enemies.py` |
| `assets/sprites/effects/*.png` | 8×8, 4×4, 32×32 | projektily 7 elementů, jiskry, plamen pochodně, štít, aura hacku | `effects.py` |
| `assets/models/*.glb` | glTF 2.0, barvy vrcholů | zeď, nízká zeď, sloup, pochodeň, lavička, lampa, bedna, obelisk, keř, kámen, stromy ×3, podzimní stromy ×3, domky ×3 | `models.py` |
| `assets/fonts/codemage_pixel.fnt` + `.png` | BMFont, buňka 6×11 | pixelový font 5×7 + česká diakritika | `font.py` |
