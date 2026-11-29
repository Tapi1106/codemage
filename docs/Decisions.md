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

## D-010 – Statická sémantická analýza před během · 2026-11-29 · přijato
Sema počítá typy všech výrazů a hlásí chyby jako kompilátor (nedeklarované jméno s návrhem
podobného, špatné typy argumentů, `.` vs `->`, `const`…). Interpret pak už jen vykonává.
Chyby se hlásí v cs/en, s kódem (`code`) pro herní logiku a nápovědou.

## D-011 – Zjednodušení oproti C++ (záměrná) · 2026-11-29 · přijato
- Přetečení `int` je definované (wrap na 32 bitů) – v C++ UB, tady deterministické.
- Neinicializovaná proměnná má hodnotu 0 + **varování** (vysvětluje, že v C++ by byla „smetí“).
- Funkce lze volat před jejich definicí (nemusí se psát prototypy).
- Řetězcové literály mají typ `std::string` (jsou povolené v `print` i bez odemčených řetězců).
- `long`, `short`, `unsigned` se mapují na `int`, `float` na `double`.
- Při syntaktické chybě se sémantika nespouští (chyby přicházejí ve vlnách jako u kompilátoru).

## D-012 – Simulovaná paměť s generacemi bloků · 2026-11-29 · přijato
Každá proměnná je blok v `Memory` (id + generace). Adresa = blok + generace + cesta
(pole struktury / index). Uvolněný a znovu použitý blok má jinou generaci → přístup přes
starou adresu je spolehlivě detekovaný „dangling pointer“ (Segfault). Totéž platí pro
lokální proměnné po skončení bloku. Halda (`new`) se počítá zvlášť kvůli limitu a leakům.

## D-013 – Herní ukazatele `Enemy*` jako handly · 2026-11-29 · přijato
`Enemy*`/`Target*` nejsou ukazatele do simulované paměti, ale `Value::Object` s handlem
(0 = nullptr). Dereference null handle = Segfault (herní mechanika „kouzlo vybuchne v ruce“).

## D-014 – Rozhraní CppLiteRuntime ↔ GDScript · 2026-11-29 · přijato
Herní objekty (Mage/World/Enemy/Target) se z/do GDScriptu předávají jako **int ID**
(0 = nullptr), enumy jako int, Vec2 jako Vector2, struktury jako Dictionary s klíčem `_type`.
Hostitel = jeden `Callable(fn: String, args: Array) -> Variant`; chybu hlásí vrácením
`{"_error": "…"}`. Interpret převádí čísla na handly podle očekávaného typu.

## D-015 – Kamera: ortogonální, snapping s půltexelovým posunem · 2026-11-29 · přijato
Vyzkoušeny obě projekce (screenshoty v WorkLogu). **Ortogonální** drží 1 texel = 1 pixel
v celé scéně (`size = render_height / 16`), perspektiva mění hustotu pixelů s hloubkou.
Pozice kamery se přichytává na mřížku pixelů v rovině kamery **posunutou o půl texelu**
(středy pixelů pak neleží na hranách texelů/trojúhelníků). Subpixelový zbytek se kompenzuje
posunem výsledného obrazu (render je o 2 px větší) → plynulý pohyb bez „vlnění“.
Měřeno (`tools/motion_capture.gd` + porovnání snímků): bez snappingu 94,2 % statických pixelů
shodných mezi snímky, se snappingem 99,1–99,7 %. Stíny slunce: tvrdé (bez PCF), 2 splity.
Billboardy mají `scale.y = 1/cos(pitch)`, aby 1 px spritu = 1 px renderu.

## D-016 – Otáčení kamery Q/R místo Q/E · 2026-11-29 · přijato
PLAN uvádí Q/E jako volitelné. `E` je přirozená klávesa pro interakci s NPC/bednami,
proto otáčení = Q/R (gamepad: d-pad vlevo/vpravo). Přemapovatelné v nastavení (M6).

## D-017 – Generované scény a knihovny za běhu · 2026-11-29 · přijato
UI, MeshLibrary kostek i SpriteFrames postav se skládají v kódu z vygenerovaných PNG/JSON
(žádné ručně editované `.tres`). Mapy jsou textové (`data/maps/*.txt`, znak = sloupec kostek).
Vše tak jde přegenerovat jedním příkazem a styl hromadně změnit.

## D-018 – Model sesílání kouzel · 2026-11-29 · přijato
Kouzlo běží v interpretu nad **snímkem světa** (dotazy vrací stav v okamžiku seslání),
akce se zapisují na časovou osu podle `wait()` (`SpellHost`), `ActionQueue` je přehraje.
Mana = Σ ceny akcí (shoot 1+power/2, heal 0.8×, shield 0.5×síla×s, dash 4) + 1 za 250 kroků;
při nedostatku many se kouzlo nesešle vůbec (deterministické, žádné „půlkouzlo“).
Postihy: zacyklení → −15 many + omráčení 0,6 s; segfault → 10 poškození sobě.
Limity: max. 64 akcí, časová osa ≤ 10 s, power ≤ 50.
Vec2 v C++ = světové (x, z).

## D-019 – Kolizní vrstvy · 2026-11-29 · přijato
1 = svět (GridMap), 2 = hráč, 4 = nepřátelé, 8 = projektily. Hráč a nepřátelé se neblokují.

## D-020 – Přestavba na „pravé“ 2.5D: perspektiva 55° / FOV 30° · 2026-11-29 · přijato (nahrazuje část D-015)
**Kontext:** uživatel hodnotil výsledek M3/M4 jako „2D pohled shora“ a požadoval 2.5D přesně podle
PLAN §3 (perspektiva s malým FOV, sklon 50–60°, vysoké zdi se stíny, 3D objekty, světla, 3D částice).
**Rozhodnutí:**
- `PixelCamera`: **perspektivní** projekce, sklon **55°**, FOV **30°**; vzdálenost se dopočítá tak,
  aby v rovině ostrosti platilo 1 kostka = 16 px renderu (`focus_distance()`). Ortho zůstává jako volba.
- Zdi 3 kostky vysoké (`#`), u kamery nízké (`w`), samostatná textura vršku zdí (`wall_top`).
- 3D rekvizity (`Props`): stromy (kmen + koruna z kvádrů), sloupy, pochodně s `OmniLight3D` (mihotání).
- Billboardy: `scale.y = 1/cos(55°)`, aby 1 px spritu = 1 px renderu.
- Efekty: `GPUParticles3D` (stopa, výbuch jisker 4×4 px podle elementu) + `OmniLight3D` záře kouzel.
- Aréna bosse je noční (slabé slunce, pochodně silnější).
**Důsledky:** perspektiva má paralaxu → stabilita pixelů při pohybu klesla z 99 % (ortho) na ~89 %
(FOV 35° ~85 %, bez snappingu ~70 %). Je to známý kompromis perspektivního pixel artu; snapping
v rovině ostrosti zůstává. Vzorový screenshot od uživatele nedorazil – ladí se podle PLAN §3.
Před/po: `docs/screenshots/before_after_2_5d.png`.

## D-021 – Styl podle vzoru „We Steal From Old People“: nativní 3D + pixel-art sprity · 2026-11-29 · přijato (nahrazuje D-015, D-020)
**Kontext:** uživatel dodal vzor (Steam app 5051080). Analýza (`docs/reference/STYLE_ANALYSIS.md`) ukázala,
že vzor renderuje 3D svět v **nativním rozlišení** (low-poly, plné barvy, teplé světlo, mlha) a pixelové jsou
jen postavy/efekty/UI – v rozporu s PLAN §3 (480×270). Uživatel na dotaz zvolil: render jako vzor,
low-poly prostředí, paleta jen pro sprity.
**Rozhodnutí:** zrušen nízkorozlišovací SubViewport, snapping i kvantizace na paletu; `FollowCamera`
(perspektiva, FOV 40°, sklon 38°, vzdálenost 8,2 m); low-poly modely z `tools/art/models.py` (glTF s barvami
vrcholů, bez externích knihoven); terén z textové mapy s barvami ve vrcholech, zrnitostí a trsy trávy;
`toon_world.gdshader` (3 měkké tóny, průhled ditheringem přes globální uniformy `player_pos`/`camera_pos`);
sprity 48 px (hráč, NPC) s `pixel_size 0.03`, blob stín + reálný stín; „zlatá hodina“, mlha, viněta,
filmic tonemapping, MSAA 4×; vlastní pixelový font 5×7 s českou diakritikou; paleta rozšířena na 40 barev.
**Porovnání:** `docs/screenshots/style_compare.png` (jen lokálně – obsahuje cizí screenshoty).
**Nekopíruje se** nic z cizí hry: všechny modely, sprity a font jsou vlastní, generované skripty.
PLAN §3 přepsán.

## D-022 – Středověká fantasy tematika · 2026-11-29 · přijato
**Kontext:** požadavek uživatele po dokončení stylu D-021; technický styl zůstává.
**Rozhodnutí:**
- `models.py`: skládání dílů (`merge` s rotací, `beam`, sedlová střecha po vrstvách) a 54 středověkých
  modelů – hrázděné domy (došky/šindel), hostinec, kovárna, studna, stánky, ploty, vozy, sudy, bedny,
  kupky sena, hranice dřeva, prapory, listnaté/podzimní/jehličnaté stromy, kameny, klády, dřevěný most,
  hradby s cimbuřím, věž, brána s padací mříží, hrad, zdi a sloupy kobek, řetězy, pavučiny, sarkofág,
  runové kameny, kompilační obelisk (fast travel), krystaly.
- Stavitel úrovní: nová legenda (viz `grid_world.gd`), světla u objektů (výheň, lucerny, obelisk, krystaly),
  podklad pod postavami se dědí ze sousedů, mosty se orientují podle toku potoka.
- `tools/maps/build_maps.py` generuje mapy z „razítek“: `village.txt` (start, Region 1),
  `forest.txt` (Region 2), `boss_r1.txt` (nádvoří pevnosti). Hlavní scéna = vesnice.
- Postavy: mág v kápi, stařešina, kovář, vesničan, obchodník, mnich, rytíř, stráž; nepřátelé kostlivec,
  skřet, bandita (4 směry), vlk (z boku, zrcadlení), golem, slizové. Zbraně: hůl, meč, kopí, sekera, kladivo, kniha.
- UI: 9-slice pergamen/dřevo/železo/kožená kniha (`ui.py`), HUD s portrétem v železném kruhu,
  editor = kouzelná kniha s tmavou stránkou a pixelovým monospace fontem.
- Zvuk (`audio.py`): hudba vesnice (D dórská, 6/8), lesa (A moll s bordunem), bosse (E frygická + buben);
  loutna = Karplus-Strong, flétna = sinus s vibratem; SFX kouzel/zásahů/hacku; kroky tráva/dlažba/dřevo/hlína.
  `Audio` autoload (hudba ve smyčce, pool SFX).
- PLAN §3 doplněn o tematiku, §7 přepsán (prostředí regionů, nepřátelé, NPC).

## D-023 – Opravy vzhledu po review uživatele · 2026-11-29 · přijato
- **Průhled:** kruhový výřez kolem hráče na obrazovce (poloměr 14 % výšky obrazu, okraj dithering).
  Řeže jen fragmenty blíž ke kameře než hráč a nad terénem; postavy mají vlastní materiál → nikdy
  se nezprůhlední. Zrušeno prořeďování „všeho blízko kamery“ (způsobovalo obří průhledné bloky).
  Logika zrcadlená v `Visual.occlusion_cut()` a pokrytá testy (`test_occlusion.gd`).
- **Kamera:** sklon 48°, vzdálenost 11 m (dříve 38°/8,2 m) → víc okolí a postav. Stromy zmenšeny ~20 %.
- **Postavy:** snímky 64×64 (návrh 48 px zvětšený ScaledDraw, stejná hustota pixelů pro všechny sprity),
  automatické třítónové stínování (`auto_shade`), černý obrys; animace idle 4 (mrknutí), chůze 6 (švih rukou,
  rozhoupání róby), sesílání 4, zásah 3 (bolestivý výraz); `pixel_size 0.028` (postavy vůči prostředí velké
  jako ve vzoru). Nepřátelé: slime/brouk 48, vlk 64, golem/boss 96 px.
- **Boss:** zobrazení 1,5× hráče, kamera v aréně míří mezi hráče a bosse (váha 0,68, 15 m), lišta + jméno
  v železném panelu nahoře v HUDu (zlatý text se stínem), ověřeno měřením, že vršek spritu je pod lištou.
- **Aréna:** západ slunce (oranžové nízké slunce, teplý opar, silné pochodně).
- **HUD:** jednotný středověký styl ve všech scénách včetně konzole kouzel (M2).

## D-024 – Architektura systémů M6 · 2026-11-29 · přijato
- **Autoloady:** `Loc` (cs/en z `data/translations/strings.csv`, texty dat jako `*_cs`/`*_en`), `Equipment`
  (vybavení s kódem), `Quests` (stavy, dialogové podmínky/akce, testy funkcí), `Settings` (`user://settings.json`).
- **Questy:** JSON (`data/quests/region1.json`), typy `talk` / `function` (ověření testovacími případy
  v interpretu, i se strukturami – porovnají se jen uvedená pole) / `kill` / `boss`. Odměny: XP, ruda,
  předměty, záznamy Kodexu, odemčení další fáze jazyka (boss Regionu 1 → fáze 2).
- **Dialogy:** JSON uzly s podmínkami `if`/`if_not` a akcemi (`start_quest`, `complete_quest`, `open_quest`,
  `open_smithy`); uzly `only_next` jsou dosažitelné jen přes `next`.
- **Vybavení:** `ItemData` (Resource) – limity úrovně z `tiers.json`; počet příkazů z AST celého kódu
  (víc příkazů na řádek nepomůže), přes limit je předmět neplatný a editor ho neuloží. Brnění: výsledek
  `onHit` omezen stropem snížení dle úrovně; limit kroků → přehřátí 3 s; akce předmětů stojí manu.
  Rukavice max. 2× poškození. Hooky: brnění, rukavice, boty (dash), amulet (4× za s), prsteny (LowHp, EnemyKilled).
  Šablony kódu podle slotu. **Nedokončeno:** helma `onSpellIncoming` (napojení na kouzla bossů), sety.
- **Loot:** `LootSystem` – tabulky z `loot_tables.json`, pity Rare+ po 10 a Legendary po 40 bednách,
  bonus regionu, seedovaný RNG se stavem v uložené hře. Bedny: dřevěná, železná/zlatá (zámek = funkce
  `unlock` ověřená testy), prokletá (vlna nepřátel), bossova.
- **Ukládání:** JSON `user://saves/` (sloty 1–3 + autosave při přechodu regionu a splnění úkolu):
  fáze, grimoár, inventář a vybavení včetně kódu, questy (i rozpracovaná řešení), Kodex, šablony, stav lootu,
  region, pozice, HP/mana.
- **UI:** `GameWindow` (pergamen/kniha/dřevo), dialog s portrétem, kniha úkolu s testy, deník (úkoly + Kodex),
  inventář/vybavení s editorem kódu, kovárna (vylepšení za rudu + výzva ověřená testy), pauza (save/load,
  nastavení), hlavní menu, nápověda k interakci „[E] …“.
- **Regiony:** brána pevnosti (`P`) do arény bosse je zamčená do zadání úkolu, cesta do lesa do jeho splnění.
