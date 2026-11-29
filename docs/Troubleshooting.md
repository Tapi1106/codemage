# Troubleshooting

## Context7 – „Monthly quota exceeded“ (2026-11-29)
Context7 MCP vrací vyčerpanou kvótu. Náhrada: číst primární zdroje přímo
(README, `doc/`, CMake soubory z tagu godot-cpp, `godot --doctool` / `--dump-extension-api`
z nainstalovaného Godotu 4.7.2 – to je nejpřesnější zdroj API pro danou verzi).

## Bez sudo – Godot instalován uživatelsky
Godot 4.7.2 stažen z oficiálního GitHub release, ověřen SHA512,
v `~/.local/opt/godot/`, symlink `~/.local/bin/godot`.

## GitHub repo / push zablokované bezpečnostním filtrem (2026-11-29)
`gh repo create codemage --private --source . --push` bylo zamítnuto auto-mode klasifikátorem
Claude Code. Repo je jen lokálně (`~/Projekty/codemage`), CI (`.github/workflows/build.yml`)
je připravené, ale nespuštěné. **Řešení:** uživatel vytvoří repo sám
(`gh repo create codemage --private --source . --push`) nebo povolí akci v nastavení.
Do té doby se Windows/MSVC build neověřuje (lokálně není MSVC ani MinGW, bez sudo).

## Ověření portability lokálně
Bez Windows se kód kontroluje GCC 16 + Clang s `-Wall -Wextra -Wshadow -Wconversion`
a ASan/UBSan (`cmake -B build-asan -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined"`).

## Pixely se při pohybu kamery „vlní“ (M3)
1. Kamera musí být ortogonální a přichycená na mřížku pixelů v rovině kamery.
2. Mřížka posunutá o **půl texelu** – jinak středy pixelů padají přesně na hrany texelů
   a trojúhelníků a podle zaokrouhlení „blikají“ celé řádky/sloupce.
3. Měkké stíny (PCF) shimmerují → `soft_shadow_filter_quality=0`, `shadow_blur=0`.
4. Ověření: `godot --path game -s res://tools/motion_capture.gd -- <dir>` a porovnání
   snímků s nejlepším celočíselným posunem (skript v WorkLogu / scratchpad).

## Skript s `extends SceneTree` po `quit()` visí
Při držených `Input.action_press` a běžící scéně se proces neukončil – pomohlo uvolnit akce
a `queue_free()` scény před `quit()`; v nástrojích se navíc používá `timeout`.

## UI prvky mají nulovou velikost / jsou mimo obrazovku (M4)
`Control.set_anchors_preset(PRESET_FULL_RECT)` v Godotu 4 jen změní kotvy a **zachová** aktuální
obdélník (u nového prvku 0×0 → záporné offsety). Použij `set_anchors_and_offsets_preset()`.

## „The variable type is being inferred from a Variant value“ jako chyba
Godot 4.7 bere toto varování jako chybu. `var x := dict.get(...)` → `var x: String = dict.get(...)`.
Při `--check-only` se navíc hlásí „Identifier not found“ u autoloadů – to je artefakt režimu,
skutečné chyby ukáže až `godot --headless --editor --quit`.
