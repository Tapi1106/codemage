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
| `assets/sprites/characters/*.png` (+ `.json`) | snímky 64×64 | hráč (mág v kápi) + NPC (stařešina, kovář, vesničan, obchodník, mnich, rytíř, stráž); řádky = animace × směr (down, up, side): idle 4, walk 6, cast 4, hit 3, death 4 | `characters.py` |
| `assets/sprites/enemies/*.png` (+ `.json`) | 48 až 96 | slizy (`monsters.py`), 27 dalších druhů monster (`beasts.py`), domácí monstra oblastí (`natives.py`), 115 druhů divočiny (`wildlife.py`, `casters.py`, vlastnosti `tools/data/species.py`), bossové (`bosses.py`); idle, move, attack, hit, death | `monsters.py` |
| `assets/sprites/effects/*.png` | 8×8, 4×4, 32×32 | projektily 7 elementů, jiskry, plamen pochodně, štít, aura hacku | `effects.py`, střely monster `shots.py`, díly následků `zones.py` |
| `assets/video/*/*.ogv` | 384×240 | ukázky dovedností, reakcí a stop elementů, němé, 30 fps | `build_clips.py` (Godot a FFmpeg) |
| `data/cinematics.json`, videa mimo git i balíček v `build/films/{full,small}/*.ogv` | 1920×816 a 1280×544 | filmové předěly se zvukem, 144 a 72 fps (D-296, D-297, `docs/CINEMATICS.md`) | `tools/cinematics/build.py` (Godot, Blender a FFmpeg) |
| `assets/models/*.glb` | glTF 2.0, barvy vrcholů (lineární) | 54 středověkých modelů: hrázděné domy ×4, hostinec, kovárna, studna, stánky ×3, plot, sud, bedna, vůz, kupka sena, hranice dřeva, prapory ×3, lavička, lucerna, stromy ×3, podzimní ×3, jehličnany ×3, keř, kameny ×2, kláda, most (celý, paluba, zábradlí), hradba, věž, brána, hrad, nízká zídka, zeď a sloup kobky, sloup, řetězy, pavučina, sarkofág, runové kameny ×3, obelisk, krystaly ×3, pochodeň, truhly ×5 (zavřené i otevřené) | `models.py` |
| `assets/sprites/characters/enemy_*.png` | snímky 64×64 | kostlivec, skřet, bandita (4 směry, animace postav) | `characters.py` |
| `assets/ui/*.png` (+ `ui.json`) | 9-slice 48×48 (zobrazení 3×) | pergamen, dřevěný panel, železný rám, kožená kniha, tlačítka ×4, rám portrétu 64×64, ikony elementů 7×16×16 | `ui.py` |
| `assets/audio/music_*.wav` | WAV 22 050 Hz mono | hudba vesnice (31 s), lesa (24 s), bosse (15 s) – smyčky | `audio.py` |
| `assets/audio/sfx_*.wav`, `step_*_*.wav` | WAV | kouzlo, oheň, zásah, smrt, hack, chyba, klik; kroky tráva/dlažba/dřevo/hlína ×3 | `audio.py` |
| `assets/fonts/codemage_pixel.fnt` + `.png` | BMFont, buňka 6×11 | pixelový font 5×7 + česká diakritika, šipky, × ✓ ▸ | `font.py` |

Mapy regionů generuje `python tools/maps/build_maps.py` (`game/data/maps/village.txt`, `forest.txt`, `boss_r1.txt`).
Vizuální kontrola: `godot --path game -s res://tools/model_gallery.gd -- out.png [filtr]`,
`godot --path game --resolution 1920x1080 -s res://tools/region_shots.gd -- <složka>`.
