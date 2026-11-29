# CurrentState

**Milník:** M3 hotovo (Linux) → začíná M4 – Kouzla hráče

## Hotovo
- M0–M2: repo, interpret cpplite (197 testů), GDExtension `CppLiteRuntime`, konzole
- M3: 2.5D pixel art
  - `PixelViewport`: SubViewport 480×270 (+2 px rezerva), celočíselné škálování, nearest filtr,
    post-process kvantizace na paletu (`shaders/palette_post.gdshader`, vypínatelná)
  - `PixelCamera`: ortho 45°, lerp sledování, otáčení po 90° (Q/R), snapping na půltexelovou mřížku
  - `Player`: CharacterBody3D, 8 směrů relativně ke kameře, dash, AnimatedSprite3D (billboard fixed Y,
    alpha discard, 1 px = 1 px), kulatý stín, 4 směry (vlevo zrcadlením)
  - `GridWorld` + `BlockLibrary`: kostky z atlasu, textová mapa `data/maps/test_map.txt`
  - toon shader (3 úrovně světla), tvrdé stíny slunce
  - assety: `python tools/art/build_all.py` (paleta, 14 dlaždic, hráč + 4 NPC) – kontrola palety OK
  - GUT: 27 testů zelených; měření stability pixelů 99,1–99,7 % (bez snappingu 94 %)

## Neověřeno
- Windows build a GUT (CI připravené, repo není na GitHubu)
- Wayland vs. X11 ručně (vývoj probíhá na Hyprland/Wayland – funguje), gamepad fyzicky netestován
- Outline post-process (v PLAN volitelný) zatím není

## Další krok
- M4: grimoár, editor kódu (Tab), ActionQueue, projektily, mana, nepřítel s HP
