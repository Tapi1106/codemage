# Assety

Vše generuje `python tools/art/build_all.py` (Pillow + numpy). Žádné ruční kreslení,
žádné assety třetích stran. Paleta: 32 barev (`tools/art/palette.py` → `game/assets/palette.png`),
build kontroluje, že každý PNG používá jen ji (výjimka: poloprůhledný `shadow.png`).

| Soubor | Rozměry | Snímky / obsah | Skript |
|---|---|---|---|
| `assets/palette.png` | 32×1 | 32 barev palety | `tiles.py` |
| `assets/textures/tiles_atlas.png` (+ `.json`) | 64×64 | 14 dlaždic 16×16 (tráva ×3, bok trávy, hlína, písek, kámen, dlažba, zeď, voda ×2, prkna, střecha, kódový kámen) | `tiles.py` |
| `assets/textures/tiles/*.png` | 16×16 | jednotlivé dlaždice | `tiles.py` |
| `assets/textures/shadow.png` | 16×8 | kulatý stín pod postavy | `tiles.py` |
| `assets/sprites/characters/player.png` (+ `.json`) | 128×480 | snímky 32×32; řádky = animace × směr (down, up, side); idle 2, walk 4, cast 3, hit 2, death 4 | `characters.py` |
| `assets/sprites/characters/npc_*.png` | 128×480 | NPC (stařešina, kovář, vesničan, obchodník) – stejné rozvržení | `characters.py` |

Směr „vlevo“ = zrcadlení „side“ (`flip_h`). Metadata `.json` popisují řádek, počet snímků, fps a smyčku
každé animace; `CharacterFrames.load_frames()` z nich staví `SpriteFrames`.
