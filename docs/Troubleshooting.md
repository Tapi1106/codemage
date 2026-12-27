# Troubleshooting

## Celá sada testů se zasekne na `wait_seconds`, samostatně test projde

Předchozí test otevřel okno (`QuestEditor`, `GameWindow`) a skončil bez `close()`. Okno drží hru zastavenou (`get_tree().paused`) a uvolněním uzlu se to nevrátí. Další test pak čeká na čas, který neběží, nebo postava nespadne na zem. Pusť podezřelou dvojici spolu: `-gconfig= -gtest=res://tests/test_a.gd,res://tests/test_b.gd`.

## Instalátor nepřidá .NET, Node.js nebo GCC: „moc dlouhá cesta“ (Windows)

Rozbalený nástroj má dlouhé vnitřní cesty (.NET 145 znaků, Node.js 125, GCC 111), pracovní složka instalátoru přidá 43 a Windows jich dovolí 259. Složka hry proto smí mít pro .NET nejvýš 67 znaků, pro Node.js 87 a pro GCC 101 (`Tool.TooLong`). Instalátor to pozná před stahováním, `--tools` vrátí 4 a hra to hráči řekne. Při zkouškách nedávej instalaci do hlubokých dočasných složek.

## Hra nástroje jazyka nestahuje znovu

Po neúspěchu to sama zkusí nejdřív za den, po kliknutí na Zkontrolovat nebo Znovu zkontrolovat C++ nejdřív za deset minut (D-295). Hned to jde přes instalátor: nabídka Start, **CodeMage - jazyky**. Při zkouškách smaž `language_tools.json` ve složce s uloženými hrami.

## 2. dějství C++ nespustí žádný program, překladač „chybí“ (Windows, do v0.1.41)

Jméno profilu má háček nebo čárku (`C:\Users\Jiří`). `cmd` čte dávku v kódování konzole (852), hra ji píše v UTF-8, takže cestu nenajde. Stejně zkomolí cestu výstup příkazu `where`, a winget instaluje WinLibs právě do profilu.

- Do dávky nepatří cesta hráče: použij `%~dp0`. Když jinak nejde (vcvars), začni `chcp 65001`.
- Program hledej průchodem `PATH`, ne přes `where`.
- Dávku s argumenty spouštěj přes `CompilerBackend.run_batch`. Bez `/s` a krajních uvozovek `cmd` rozbije cestu s mezerou nebo `&`. Přepínače nech bez uvozovek, `py "-3"` nefunguje.
- Složka z OneDrive má příznak odkazu (`is_link`), i když vede sama na sebe. Rozhoduje `ProjectFiles.leads_away`.

## Pod hradbami a věžemi byly trojúhelníkové mezery (D-259)

![Hradba Citadely před opravou a po ní](model_audit/hradby_pred_po.jpg)

Základ byl v datech, ale vidět nebyl: funkce `foundation()` skládala každou stěnu z bodů v pořadí, které druhému trojúhelníku otočilo normálu dovnitř, a hra zadní strany nekreslí. Ze zdi pod zemí proto zbyly jen zuby. Na svahu, kde terén klesal víc než soklem hradby, bylo skrz ně vidět pod stavbu. Kontrola výšek to neodhalila, protože počítala s vrcholy, ne s viditelnými plochami.

Oprava: základ je uzavřený hranol z téže funkce jako ostatní tělesa (`hull`) a sahá 8 m, u velkých hradů 12 m. Kontrola teď střílí paprsky na viditelné plochy a prochází celý svět (`test_model_audit`, `test_foundations`).

Stejná příčina (jen horní plocha bez spodku) dělala průhledné střechy stánku, kovárny a studny:

![Stánek na tržišti před opravou a po ní](model_audit/stanek_pred_po.jpg)

## Instalátor pro Windows skončí na PathTooLongException

Rozbalený překladač má dlouhé vnitřní cesty a Windows je omezují na 260 znaků. Ve výchozí složce to nevadí, selže to jen v hodně zanořené. Nainstaluj hru do kratší cesty. Při zkouškách nepoužívej hlubokou dočasnou složku.

## Po změně modelu selže test_model_audit

Test porovnává otisk .glb s `tools/art/model_audit.json`. Spusť `py -3.12 tools/art/audit_models.py --write` (asi 10 minut, jen vybrané modely: připiš jejich jména) a commitni report s modely.

## `world.py --finish` mění už hotový svět

Dodělávka není opakovatelná: na dokončených datech posune asi milion vrcholů. Pro změnu světa spusť celé `kingdoms.py` a `world.py`, pro samotné lodě a mola `harbours.py`.

## Osiřelé uzly po testech světa (D-245)

Pokud GUT hlásí TabContainer po uvolnění světa, ověř, že se záložky vytvářejí pouze pro mapu se dvěma kartami. Při spuštění s --verbose ukáže Godot i typy zbylých objektů. Hlášení 17 GridWorld během testů terénu zachycuje datové mapy mimo strom, které ještě používají bloky terénu. Test test_terrain_releases_sector_grids_with_last_chunk ověřuje jejich zánik po uvolnění posledního bloku.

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

## Hra vypadala jako 2D pohled shora místo 2.5D (2026-11-29)
**Hlášeno uživatelem** jako „vznikla 2D tilemapa místo 3D scény“. **Skutečná příčina:** scéna byla
od M3 3D (Node3D, GridMap z kostek, Camera3D, AnimatedSprite3D), ale kombinace
**ortogonální kamery pod 45°**, **zdí jen 2 kostky vysokých**, **chybějících vertikálních objektů**
(stromy, sloupy) a **plochého denního světla bez lokálních světel** dala výsledek, který na první pohled
nerozlišitelně připomínal 2D tilemapu. Akceptační kritérium M3 („pixely ostré, nevlní se“) to nezachytilo,
protože neověřovalo vizuální dojem hloubky.
**Řešení:** viz Decisions D-020. **Prevence:** testy `test_perspective_camera_matches_plan`
a `test_world_is_real_3d_with_tall_walls` hlídají projekci, úhel, FOV, výšku zdí, 3D stromy a světla;
po každé vizuální změně porovnat screenshot se vzorem (`docs/screenshots/`).

## Low-poly svět je bledý/„vyšisovaný“ (D-021)
Barvy ve vrcholech byly zapsané v sRGB, ale shader i glTF je berou jako **lineární** → vše světlé a bez sytosti.
Řešení: v `models.py` převod sRGB→lineární při zápisu `COLOR_0` (glTF spec), v GDScriptu `Color.srgb_to_linear()`
před `SurfaceTool.set_color()`.

## Průhled (dithering) dělal „děravé“ stíny
`discard` ve fragment shaderu se uplatní i ve stínovém průchodu. Stínový průchod směrového světla
má ortogonální projekci → `PROJECTION_MATRIX[3][3] > 0.5` = nediscardovat.

## Referenční obrázky cizí hry
Stažené ze Steam API (`appdetails`) a trailer přes ffmpeg z HLS. Jsou v `.gitignore` (autorská práva),
slouží jen k lokálnímu porovnání stylu.

## Průhled zprůhledňoval hráče a obří bloky v popředí (D-023)
Starý průhled řezal vše v okruhu 5 m od kamery a 50% ditheringem → střecha domu v popředí byla napůl
průhledná a „přes“ ni byl mág vidět jen napůl. Nový průhled = výřez kolem hráče na obrazovce, jen pro
objekty blíž ke kameře než hráč. Uniformy `player_screen`/`player_depth` posílá `FollowCamera`.

## Screenshoty oken M6 oříznuté na 1280×720 (2026-11-29)
- Příčina: projekt má okno 1280×720 bez stretch; okna UI jsou navržená pro 1920×1080.
- Řešení: nástroje screenshotů spouštět s `--resolution 1920x1080`.

## Ve fontu chyběly znaky ★ ⚠ ✗ „ “ (zobrazovaly se jako čtverečky)
- Vlastní pixelový font obsahuje jen definované glyfy. Doplněny do `tools/art/font.py` (★ ☆ ✗ ⚠ „ “ ‚ ‘ ≤ ≥).
  Při použití nového symbolu v UI ho přidat do `font.py` a spustit `python tools/art/font.py`.

## Lambda s odkazem na uvolněný uzel („Lambda capture at index 0 was freed“)
- Znovuoživení panáka přes `create_timer().timeout` s lambdou zachytilo rodiče; po odchodu ze scény Godot hlásil chybu.
- Řešení: `Timer` jako dítě rodiče + statická metoda s `bind` – timer zanikne se scénou.

## Svitky blokují kód vybavení ve starých testech
- `me.heal` je svitek Regionu 2; ve fázi 1 se prsten s léčením nezkompiluje (`scroll_locked`). Je to záměr (D-026).

## GUT test „visí“ (prolog, hack)
- Okna (grimoár, Předpověz) pozastavují strom a cvičný hack nastaví `Engine.time_scale = 0`. `wait_seconds`
  pak nikdy neskončí. Řešení: v testu `process_mode = PROCESS_MODE_ALWAYS` (i pro `gut`) a `wait_physics_frames`.
- Jednotlivý soubor: `godot --headless --path game -s res://addons/gut/gut_cmdln.gd -gconfig= -gtest=res://tests/x.gd -gexit`
  (bez `-gconfig=` se načte `.gutconfig.json` a spustí všechno).
- Výchozí obtížnost je Učeň (hack se zastaveným časem) – testy pravidel nastavují `Settings.difficulty = "kouzelnik"`.

## MSVC narazí na nativní zásobník při testu hluboké rekurze
- V M7b po přidání metod selhal test nekonečné rekurze v MSVC dřív, než interpret dosáhl vlastního limitu.
- Stav a dočasné hodnoty různých variant volání patří do jejich pomocných funkcí, aby společná větev opakovaná při rekurzi měla malý zásobník. Po změně vyhodnocování vždy ověř testy nekonečné rekurze volné funkce i metody ve Windows CI (D-047).

## Windows hlásí při linkování GDExtension `Permission denied`

Pokud chyba ukazuje na `game/bin/libcpplite.windows.template_debug.x86_64.dll`, běžící Godot může mít tuto DLL načtenou. Počkej na konec GUT nebo zavři hru a editor Godotu. Potom zopakuj sestavení GDExtension. Ověřeno při souběhu lokálního GUT a kompilace přes MinGW.

## Vykreslovač Mobile: část země je v noci tmavá, i když u ní stojí lampa
- Příčina: na jeden model svítí nejvýš 8 světel, další se zahodí bez varování.
- Řešení: velkou plochu rozdělit na menší modely (`GridWorld._ground_cell`). Počítat i lampy za hranicí bloku.

## Pády nebo chyby „mem is null“ jen v testech bez obrazovky, když svět staví vlákno
- Příčina: náhradní vykreslovač (`--headless`) v Godotu 4.7 zakládá sítě mimo zámek. Skutečný vykreslovač to umí.
- Řešení: `WorldTerrain._threads()` v tomto režimu vlákno nepoužije.

## Trhnutí při chůzi, přestože bloky staví vlákno
- Příčina: vlákno poprvé načetlo shader nebo model z disku, hlavní vlákno na něj čekalo.
- Řešení: vše potřebné načíst předem v hlavním vlákně (`Visual`), sdílené materiály měnit jen ve `Visual.refit()`.

## Pixelové písmo je poloviční nebo rozsypané
- Písmo má výšku 11 px a zvětšuje se jen celočíselně. Používej 22, 33, 44 a 66. Násobek rozhraní jde po polovinách (`Settings.UI_SCALES`), protože 22 px × 1,5 je zase celý násobek.

## Snímek okna většího než monitor
- Okno s rámečkem Windows zmenší na plochu. V nástroji nastav `DisplayServer.window_set_flag(WINDOW_FLAG_BORDERLESS, true)`, počkej snímek a potom `DisplayServer.window_set_size(Vector2i(3840, 2160))`.

## Hra zamrzne při přechodu mezi oblastmi (hlavní vlákno čeká na vedlejší)
- Příčina: `ShaderMaterial.duplicate()` a podobná volání ve vedlejším vlákně čekají na odpověď vykreslovače z hlavního vlákna. Když hlavní vlákno zrovna čeká přes `WorkerThreadPool.wait_for_task_completion`, čekají obě navždy.
- Řešení: hlavní vlákno čeká jen přes `WorldTerrain._serve_until()`, které mezitím odpovídá (`RenderingServer.force_sync()`). Nikdy nečekej na úlohu se stavbou světa přímo.
