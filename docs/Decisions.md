# Decisions

Formát: **D-číslo – název** · datum · stav. Kontext → rozhodnutí → důsledky.

## D-001 – Godot 4.7.2 + godot-cpp 10.0.0-stable · 2026-11-29 · přijato
godot-cpp od verze 10 verzuje nezávisle na Godotu a cílovou verzi API volí parametrem
`api_version` (`GODOTCPP_API_VERSION` v CMake). Výchozí hodnota v 10.0.0 je `4.7`.
Ověřeno přímo z README a `cmake/godotcpp.cmake` tagu `10.0.0-stable`
(Context7 byl mimo kvótu). Používáme `GODOTCPP_API_VERSION=4.7`.

## D-002 – CMake i pro GDExtension (místo SCons) · 2026-11-29 · přijato
godot-cpp 10 má plnohodnotnou CMake podporu (`GODOTCPP_TARGET`, `GODOTCPP_API_VERSION`).
Jeden build systém pro knihovnu, testy i extension, bez závislosti na SCons. PLAN to povoluje.

## D-003 – doctest pro C++, GUT pro GDScript · 2026-11-29 · přijato
doctest 2.5.3 je single-header (vendorováno v `cpplite/tests/third_party`).

## D-004 – „API povrch“ vs. „jazyk hráče“ · 2026-11-29 · přijato
PLAN v příkladech fáze 1–3 používá `Mage&`, `Enemy*`, `nullptr`, `->`, `Spell s; s.hit`
dříve, než se odemknou reference (6), ukazatele (6) a struktury (7). Řešení:
herní typy (`Mage`, `World`, `Enemy`, `Spell`, `Damage`, `Vec2`, `Element`, `Event`, `Target`)
jsou **vestavěné**, jejich členy/metody, `Enemy*` handle, `nullptr` a reference v parametrech
vstupní funkce jsou dostupné vždy. Feature flagy zamykají jen konstrukce, které hráč
vytváří sám (vlastní funkce, vlastní pointery/`new`, vlastní `struct`/`class`, šablony…).

## D-005 – Rozšířené FeatureFlags + předvolby fází · 2026-11-29 · přijato
`FeatureFlags` z PLAN 4.7 rozšířeno o jemnější přepínače a `FeatureFlags::forPhase(n)`.

## D-006 – Limity řádků hůlky · 2026-11-29 · přijato
PLAN dává jen Common 5 a Mythic 40. Doplněno: 5 / 8 / 12 / 20 / 30 / 40, sloty 2/2/3/3/4/4.
Vše v datech (`game/data/items/tiers.json`).

## D-007 – Vlastní assety od začátku, bez Kenney; vlastní bitmapový font · 2026-11-29 · přijato
Uživatel chce veškerou grafiku vytvořenou programově. Kenney placeholdery se přeskakují,
rovnou se generují jednoduché vlastní assety. Pixel font je také generovaný (`tools/art/font.py`).

## D-008 – glTF bez externích knihoven · 2026-11-29 · přijato
`.glb` se zapisuje přímo (json + struct) – odpadá závislost na `pygltflib`/`trimesh`,
jediná Python závislost je Pillow (+ numpy volitelně).

## D-009 – Dokumentace: `docs/` je master, Obsidian je kopie · 2026-11-29 · přijato
`tools/sync_obsidian.py` kopíruje `docs/*.md` do `~/Obsidian Vault/Projects/CodeMage/`
(cesta přes proměnnou `CODEMAGE_OBSIDIAN_DIR`, výchozí ve vaultu).
