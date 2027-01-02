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

## D-025 – DESIGN_QUESTS_SPELLS.md jako zdroj pravdy pro questy a kouzla · 2026-11-29 · přijato
- `DESIGN_QUESTS_SPELLS.md` má přednost před PLAN.md tam, kde se liší (pokyn uživatele). Zapracováno do M6
  podle §7 (kroky 1–4). Potvrzené body 1–12 návrhu níže (D-026 až D-030).
- Všechna čísla vyvážení jsou v `res://data/balance/*.json` (`spells`, `build`, `magic`, `levels`, `boss`,
  `elements`, `scrolls`), čte je autoload `Balance`; v kódu nejsou natvrdo.

## D-026 – cpplite: TestRunner, statistiky běhu, svitky, přetečení jako UB · 2026-11-29 · přijato
- **TestRunner** (`runTests`): viditelné/skryté testy s kategorií, porovnání návratové hodnoty (double s tolerancí)
  nebo výstupu `print`, omezení `max_statements` (z AST), `max_steps`, `must_use` / `forbidden`
  (`usedConstructs` z AST; skupiny `loops`, `conditions`). GDExtension: `run_tests`, `used_constructs`.
- **Přetečení signed int = nedefinované chování** (doplněk uživatele): interpret ho hlásí jako běhovou chybu
  `Overflow` „Přetečení – nedefinované chování“ (+, −, ×, ÷, unární −, ++/−−, složené přiřazení, posuny, abs).
  **`unsigned`** (typ i literál `u`) se přetáčí modulo 2³² podle definice. Kodex `overflow` a nápověda kouzla
  „Obr“ vysvětlují rozdíl.
- **Statistiky běhu** (`RunStats`) pro typ kouzla: akce = volání hostitelské funkce s návratem `void`
  kromě `wait`/`print`; *produktivní iterace* = iterace cyklu, ve které proběhla aspoň jedna akce;
  vnoření se počítá jen u produktivních cyklů; hloubka rekurze a akce uvnitř rekurze.
  Prázdný cyklus ani cyklus s akcí v jediné iteraci tedy nevytvoří Rituál.
- **Svitky API:** `FeatureFlags.allowedApi` – volání neodemčené funkce/metody herního API je chyba
  `scroll_locked` „Tenhle svitek ještě nemáš“. Prázdný seznam = vše povoleno; `std::` a nativní metody
  `Vec2` jsou vždy povolené. Platí pro kouzla, vybavení i `build()`; kód bossů a questů má vlastní seznam.
  `Mage.facing` je v Regionu 1 navíc (míření bez nepřítele).
- Nové: `Stats` (hp, speed, magic, mana, regen), `level()`, `Vec2::rotate(stupně)`,
  `enum Element { Arcane, Fire, Ice, Lightning, Earth }` (léčení a hack jsou jen vizuál).

## D-027 – Typy kouzel, mana, cooldown, typované sloty · 2026-11-29 · přijato
- Typ se určí **z chování za běhu** (`SpellRules.classify`): Prastaré (rekurze ≥ 3 s akcemi) > Velký rituál
  (vnořené produktivní cykly; odemyká příznak `grand_ritual`) > Rituál (≥ 2 produktivní iterace) > Reflex.
  Typ nad fází jazyka se sníží (cykly fáze 3, rekurze fáze 4).
- **Ochrana proti ručnímu rozbalení:** překročení `max_actions` typu (Reflex 3) = kouzlo neplatné, nejde seslat.
- Mana = Σ akcí (shoot 2 + síla, heal síla/2, shield síla·s/2, dash 5) + ceil(kroky/100). Cooldown = základ typu
  + délka ActionQueue + 0,1 s / 100 kroků. Rituály mají čas sesílání (hráč stojí), Prastaré max. 2× za souboj.
  Max. délka kouzla 3 s.
- Grimoár má **typované sloty podle hůlky** (`slots_by_wand`); do slotu vyššího typu jde slabší kouzlo.
  Editor kouzla ukazuje živý řádek „Typ: Rituál (cyklus, 8 iterací) | Síla ×1,6 | Cooldown … | Mana … | Řádky …“
  ze suchého běhu nad fantomovým nepřítelem; vysvětlení typu a vliv magie jsou v tooltipu.
- Elementy: oheň hoří (DoT), led zpomaluje, blesk přeskočí na 2 další, země odhazuje, Arcane ignoruje štíty;
  slabina ×2, odolnost ×0,5 (`elements.json`).

## D-028 – Programovatelná postava `build()` a Oltář Sebe · 2026-11-29 · přijato
- `Stats build()` rozdělí body (10 + 3 za úroveň) do vlastností; cena bodu do jedné vlastnosti 1/2/3/4
  po pětici; stropy podle tabulky DESIGN 3.8. Smí volat jen `level()`, limit 500 kroků, žádné záporné hodnoty.
- Spouští se na začátku hry, při level-upu a na **Oltáři Sebe** (vesnice, znak mapy `!`, vlastní model
  `altar_self`), editor ukazuje body, ceny, výsledné vlastnosti a stropy; vzory tank / běžec / mág.
- Magie: efekty kouzel a vybavení ×(1 + 0,04·magie), +1 řádek vybavení za 6 magie (max. +5),
  strop snížení brnění zůstává. Úrovně: `levels.json` (100 XP, pak ×1,5).
- Simulace (GUT): tank / běžec / mág porazí Strážce za 44 / 38 / 40 s (limit 240 s, poměr < 1,8).

## D-029 – QuestSystem podle DESIGN 2 a Region 1 podle §5 · 2026-11-29 · přijato
- Questy: jeden JSON na quest (`data/quests/r1_*.json`) podle schématu 2.2; texty přes klíče
  (`data/translations/quests.csv`, `codex.csv`), generované z `tools/data/region1_content.py`.
- Typy: napiš funkci, oprav chybu (max. úprav = token diff), doplň `____`, předpověz výstup, puzzle (studna),
  bojová výzva (tři panáci jedním kouzlem do 3 příkazů – blesk přeskakuje), hack (cvičné kouzlo učitele,
  bonus: odraz na učitele). Každý quest má `solution` ověřené testem (`test_design_quests.gd`).
- `r1_q03` dočasně odemyká podmínky (`features_required`). Hvězdy: 1★ splněno, +1★ bez nápovědy nebo na první
  pokus, +1★ při ≤ `statements_le` příkazech; `statements_le` u `vetsi` je 3, protože počítáme i příkazy uvnitř `if`.
- Nápovědy: 1. zdarma (Kodex), 2. 1 runa, 3. 2 runy a ruší 2★/3★. Runy za 3★. Odměny: XP s bonusem za hvězdy, zlato,
  předměty, odemčení (Kodex, příznaky, fáze).
- Dialogy NPC se generují z questů (nabídka / rozpracovaný úkol), data drží jen úvod a předání bosse.
  Noví NPC: pekař, učitel (tréninkový dvůr s panáky, kteří se po 3 s znovu postaví).
- Kodex: vysvětlení, příklad, častá chyba, odkazy na questy (`data/codex/region1.json`).
- Staré questy (`r1_double`, `r1_average`, `r1_smith`, `r1_slimes`) a kouzla bosse (`r1_int_strike`,
  `r1_divide`, `r1_self_heal`) nahrazeny podle bodu 12.

## D-030 – Strážce Typů: rozbité kouzlo → omráčení · 2026-11-29 · přijato
- Kouzla `tlak` (celočíselné dělení `100 / stit`), `obr` (síla těsně pod hranou intu – větší `rana` přeteče),
  `presnost` (`s.hit = vzdalenost < 5`). Podpis `Spell x(Target& t)`, původní kouzla běží bez UB.
- Kouzlo je **rozbité**, když hack vede k běhové chybě (přetečení, dělení nulou), poškození ≤ 0 nebo `hit == false`.
  Boss je pak 3,5 s omráčený (`boss.json`): tříštivý zvuk, jiskry a hvězdy nad hlavou, nápis „Kouzlo rozbito!“;
  jen během omráčení ho zraní kouzla hráče, jinak je imunní (Typový štít).

## D-031 – DESIGN_ONBOARDING: výuka začátečníků a dvě dějství · 2026-11-29 · přijato
- DESIGN_ONBOARDING.md má přednost před PLAN.md a DESIGN_QUESTS_SPELLS.md. Uživatel potvrdil body 1–14
  z rozboru (prolog na vlastní mapě u Adiny věže, krok 1 s `me.facing()` místo nevysvětleného `smer`,
  Předpověz s výběrem i volným textem, plný žebřík jen pro hlavní pojmy R1, `if` v r1_q03 jako „seznámen“,
  boss R1 hlídá zvládnutí proměnných, výrazů a celočíselného dělení, Arcimág −1 Hack Point a limit ×0,6,
  pole `similar`, výzvy na nástěnce se obnovují při každém návratu do vesnice, export s `codemage_api.hpp`).
- Přístupnost (§10) mimo velikost písma editoru → M9; lokální log playtestu je volba `Settings.playtest_log`.

## D-032 – Věrnost interpretu skutečnému C++ · 2026-11-29 · přijato
- Čtení neinicializované lokální proměnné = běhová chyba `Uninitialized` („nedefinované chování“); globální
  proměnné jsou jako v C++ nulové. Varování při deklaraci zůstává.
- Změna a čtení téže proměnné v jednom výrazu (`x++ + ++x`, `x + x++`) = chyba překladu `unsequenced`.
  Kodex výslovně říká, že skutečné kompilátory to obvykle přeloží jen s varováním a výsledek je UB.
  `&&` a `||` (pevné pořadí) se nehlásí; argumenty funkcí také ne (v C++17 jen nespecifikované pořadí).
- `long` má ve hře 32 bitů; Kodex „Co je herní a co skutečné C++“ uvádí, že ve skutečném C++ závisí na
  platformě (Windows 32 bitů, Linux/macOS 64 bitů). `long long` (64 bitů) přijde v M7a.
- `print` je herní API (bool vypíše `true`), `std::cout` v M7a se bude chovat jako v C++ (`1`).
- `char` je dostupný od fáze 1 (§14.2), `std::string` dál až od fáze 5.
- Nová upozornění (detekce častých chyb): `empty_if`, `empty_loop`, `missing_braces` (odsazení bez `{}`).

## D-033 – TutorialSystem, editor pro začátečníky a Strom Znalostí · 2026-11-29 · přijato
- Prolog řídí autoload `Tutorial` z `data/tutorial/prologue.json` (generuje `tools/data/onboarding_content.py`);
  každý krok má setup, trigger, repliky, nápovědu ve 2 úrovních a referenční řešení. Test `test_prologue.gd`
  ho projde skriptovaným hráčem stejnými cestami jako člověk.
- Zamčený kód s „okénky“ `[[…]]`: text musí odpovídat regexu z pevných úseků, jinak se změna vrátí.
- Panel proměnných používá `RunLimits.trace` z cpplite; „Vysvětli řádek“ je `cpplite::explainLine` (šablony nad AST).
- Pomoc po 90 s v prologu vždy, mimo prolog jen v režimu Učeň. Výchozí režim nové instalace = Učeň.
- `KnowledgeSystem`: zvládnuto = 3 úlohy (questy nebo výzvy) s pojmem bez nápovědy 3. úrovně; Ukázka (demo) dává jen „seznámen“.
  Strom obsahuje všech 78 pojmů obou dějství; titul „Arcimág C++“ = celý strom zvládnutý.

## D-034 – 2. dějství: výjimka z „žádné platformní API“ pro CompilerBackend · 2026-11-29 · přijato (plán)
- Jediná povolená výjimka z pravidla „jen res:// a user://, žádné platformně specifické API“: `CompilerBackend`
  s větvemi pro OS (detekce `g++`/`clang++`, na Windows MinGW-w64 a volitelně MSVC přes vswhere), spouštění
  přes `OS.execute_with_pipe` s časovým limitem a ukončením procesu. Vše ostatní zůstává multiplatformní.
- Windows: začátečníkům doporučit **MinGW-w64** (instalace přes winget nebo MSYS2, průvodce krok za krokem),
  MSVC jako volitelnou možnost. Linux: g++ z balíčkovače – hra detekuje distribuci (`/etc/os-release`)
  a ukáže správný příkaz (apt / dnf / pacman / zypper).

## D-035 – Vygenerované assety a data se commitují; práce na Linuxu i Windows · 2026-11-29 · přijato
- Výstupy generátorů (`game/assets/**` z `tools/art/build_all.py`, `game/data/**` z `tools/data/*.py`, mapy
  z `tools/maps/build_maps.py`) **jsou v gitu**: hru jde spustit hned po klonu bez Pythonu a změny assetů jsou
  vidět v historii. Generátory jsou deterministické (seedy) – opakované spuštění na Linuxu dá bajtově stejné soubory.
- Generátory zapisují UTF-8 a LF (`newline="\n"`) i na Windows a přepínají konzoli na UTF-8.
  CI job „Windows setup check“ ověřuje: LF po checkoutu, běh `build_all.py` a generátorů dat pod Windows,
  shodu vygenerovaných textových dat s repozitářem a stažení GDExtension skriptem `tools/fetch_gdextension.ps1`.
  (PNG/GLB z Windows se jen kontrolují, že vzniknou – binární shodu nevynucujeme, liší se verze zlib/Pillow.)
- Do gitu **nepatří**: zkompilované knihovny `game/bin/*.dll|*.so`, `.godot/`, build složky. Na počítači bez
  kompilátoru se knihovna stáhne z posledního úspěšného CI běhu (`tools/fetch_gdextension.{sh,ps1}`).
- `.gitattributes`: LF pro zdrojáky, skripty a data, CRLF jen pro `.ps1/.bat/.cmd`, binární soubory jako `binary`.
- Postup pro Windows 11: `docs/SETUP_WINDOWS.md`. Zdroj pravdy je `docs/` v repozitáři, Obsidian je kopie.

## D-036 – M7a část 1: main, iostream, long long · 2026-11-29 · přijato
- `int main()`: doběhnutí na konec vrací 0 (pravidlo C++), jiné funkce dál hlásí chybějící `return`.
- `std::cout << …` / `std::cin >> …` / `std::endl` (s `using namespace std;` i bez `std::`), dostupné od fáze 4
  (Region 4, „Kouzlo bez magie“). `cout` vypisuje bool jako `1/0` jako C++ (herní `print` dál `true/false`),
  `enum class` přes `cout` vypsat nejde (jako v C++ – je potřeba `static_cast<int>`). Výstup jde do stejné konzole jako `print`.
- `std::cin` čte slova oddělená bílými znaky z `RunLimits.input`; když vstup dojde nebo slovo není číslo, uloží 0
  (chování C++11 při failbit). Stav proudu (`if (cin >> x)`) zatím neexistuje – M7a později / 2. dějství.
- `long long` (64 bitů, `Value::Kind::Int64`): přetečení je UB → běhová chyba; obvyklé aritmetické konverze
  double > long long > unsigned > int. Celočíselný literál bez sufixu dostane první typ, do kterého se vejde
  (int → long long, protože `long` má ve hře 32 bitů), sufix `LL` vynutí long long. Zúžení long long → int je varování.
  Implementace kontroly přetečení bez `__builtin_*` (MSVC).

## D-037 – M7a část 2: vlastní enum class · 2026-11-29 · přijato
- `enum class Jmeno { A, B };` od fáze 2 (Region 2, §14.2). Hodnoty se nepřevádějí na int implicitně (`static_cast<int>` ano),
  fungují ve `switch`, porovnání a `print` (`Barva::Zelena`).
- Starý `enum` bez `class` se chová jako v C++ (hodnoty bez předpony i s ní, implicitní převod na int, `cout` vypíše číslo),
  jen s **upozorněním** `unscoped_enum`, proč je `enum class` lepší (změna na přání uživatele: hráč ho potká v cizím kódu).
- Explicitní hodnoty (`A = 5`) a podkladový typ (`enum class X : char`) zatím nejsou – v Kodexu až s M7b.

## D-038 – M7a část 3: vlastní namespace · 2026-11-29 · přijato
- `namespace X { … }` (i vnořené) s funkcemi a globálními proměnnými, přístup `X::f()`, `X::y::g()`, `using namespace X;`,
  uvnitř jmenného prostoru se sousední jména najdou bez kvalifikace (hledání zevnitř ven jako v C++). Od fáze 4.
- Zatím bez typů (`enum class`/`struct`) uvnitř namespace a bez aliasů (`namespace m = …`) – hlásí `unsupported`.

## D-039 – M7a část 4: pole, std::vector, range-for, indexování řetězce · 2026-11-29 · přijato
- C pole `int a[5]`, `int a[] = {…}`, 2D `int m[2][3]`, velikost jen jako konstanta (jinak rada „použij std::vector“);
  agregátní inicializace doplní zbytek nulami; **lokální pole bez inicializace má neinicializované prvky** (čtení = UB → chyba).
- `std::vector<T>` (i `vector<T>` po `using namespace std;`): `{…}`, `(n)`, `(n, hodnota)`, `[]`, `size`, `empty`, `push_back`,
  `pop_back`, `back`, `front`, `clear`, `at`, `resize`; vektory vektorů, předání hodnotou/referencí, vracení z funkce.
- `for (T x : c)` a `for (T& x : c)` přes pole, vector a string (char& přes string zatím ne).
- `std::string`: `s[i]` (čtení a přiřazení), `size()/length()`, `empty`, `push_back`, `pop_back`, `back`, `front`, `clear`, `at`.
- **Záměrné odchylky (v Kodexu):** `size()` vrací `int` (C++: `size_t`); přístup mimo rozsah přes `[]` (v C++ UB) i `at()`
  (v C++ výjimka `std::out_of_range`, výjimky přijdou v Jádru) hra zastaví běhovou chybou. Max. 100 000 prvků v kontejneru.
- Zbývá z M7a: `std::array`, iterátory `begin/end` a `erase/insert`, další metody `std::string` (`substr`, `find`, `+=`…), ukazatele a halda, smart pointery.

## D-040 – M7a část 5: metody std::string, iterátory, std::array; oprava ?: · 2026-11-29 · přijato
- `std::string`: `+=`, `substr(pos[, len])`, `find(text|znak)`, `std::string::npos`, `std::to_string`. Odchylka: `find`
  vrací `int` a `npos` je ve hře −1 (v C++ největší `size_t`); `substr` za koncem zastaví hru (v C++ výjimka).
- Iterátory `begin()/end()` vectoru a `std::array`: `*it`, `++/--`, `it + n`, `it2 - it1`, porovnání, `erase(it)`, `insert(it, x)`;
  za běhu jsou to adresy do simulované paměti, takže `*v.end()` je chyba (UB). Odchylka: iterátor zůstává platný i po
  `push_back/erase` (v C++ může přestat platit) – v Kodexu jako „nespoléhej na to“. Typ se píše přes `auto`.
- `std::array<T, N>` (N číslo nebo `const`): pevná velikost, `size/at/front/back/begin/end`, kopíruje se hodnotou.
- **Oprava věrnosti parseru:** `c ? a = 1 : b = 2` se teď čte jako v C++ (`c ? (a = 1) : (b = 2)`), dřív jako `(c ? a = 1 : b) = 2`.
- Starý `enum` bez `class` už není chyba, jen upozornění (D-037 upraveno).

## D-041 – M7a část 6: halda new/delete · 2026-11-29 · přijato
- `new T`, `new T(…)`, `new T()`, `new T[n]`, `delete`, `delete[]`, indexování přes ukazatel `p[i]`. Bloky na simulované haldě
  se počítají do úniků paměti (`leakedBlocks`, max. 1024 živých bloků).
- Jako C++: `new int` bez závorek a prvky `new int[n]` jsou neinicializované (čtení = UB → chyba), `new int()` je 0,
  `delete nullptr` nic nedělá. Hra zastaví (místo UB): dvojité `delete`, použití po `delete`, `delete` adresy ze zásobníku,
  nesoulad `delete`/`delete[]`, `delete` posunutého ukazatele, přístup mimo pole přes ukazatel, ukazatel na zaniklou lokální proměnnou.

## D-042 – M7a část 7: chytré ukazatele a RAII · 2026-11-29 · přijato
- `std::unique_ptr<T>`, `std::shared_ptr<T>`, `std::make_unique<T>(…)`, `std::make_shared<T>(…)`, `std::move`, `*p`, `p.get()`,
  `p.reset()`, `p.use_count()`, `if (p)`, `p == nullptr`, `p = nullptr`, kontejnery chytrých ukazatelů. Od fáze 6.
- Model v simulované paměti: blok chytrého ukazatele počítá „domovy“ (proměnné, parametry, prvky kontejnerů) a „žetony“
  dočasných hodnot, které platí do konce příkazu (vrácená hodnota dostane žeton pro volajícího). Když obojí klesne na nulu,
  blok se uvolní a rekurzivně i chytré ukazatele uvnitř → konec bloku = destruktor (RAII), `leakedBlocks` zůstane 0.
- Jako C++: `unique_ptr` nejde kopírovat (`unique_copy` s radou `std::move`), `return lokalni;` přesouvá bez `std::move`,
  přes `const std::unique_ptr<T>&` jde jen číst, moved-from ukazatel je `nullptr` (dereference = segfault),
  `delete` na paměti chytrého ukazatele je chyba (dvojité uvolnění). `std::move` vektoru ho ve hře vyprázdní (v C++ „platný, nespecifikovaný stav“).
- Zatím bez `->` na chytrém ukazateli (vlastní struktury přijdou v M7b), bez `weak_ptr`, `make_unique<T[]>` a vlastních deleterů.

## D-043 – Stažení GDExtension ve Windows PowerShellu 5.1 · 2026-11-29 · přijato
- `tools/fetch_gdextension.ps1` se ukládá jako UTF-8 s BOM kvůli českým textům ve Windows PowerShellu 5.1. Ověřeno stažení debug i release DLL.
- Pro místní testy cpplite lze využít GCC/MSYS2. Windows CI dál ověřuje MSVC.

## D-044 – M7a: vedlejší quest „Kouzlo bez magie“ · 2026-11-29 · přijato
- `CppLiteRuntime.run` přijímá v `limits.input` celý stdin pro jeden běh. Kniha úkolu spouští `main()` bez herního hostu a se stejným limitem kroků pro vlastní vstup i pro testy.
- Typ questu `program` porovnává přesný stdout včetně nových řádků. Testovací případy mají vlastní vstup. Skryté případy hráči ukazují stav a případnou kategorii podle obtížnosti. Vlastní běh z konzole neovlivní průchod testy ani odměny.
- Quest je dostupný z deníku v Regionu 4 od fáze 4. Data a Kodex generuje `tools/data/region1_content.py`. Mapa Regionu 4 je plánovaná v M8.

## D-045 – M7b část 1: vlastní datové typy struct/class · 2026-11-29 · přijato
- Od fáze 7: datové členy, `.` a `->`, výchozí public pro `struct`, private pro `class`, kontrola přístupu, kopie hodnotou. Přímo zadané hodnoty agregátu patří do `{}` podle C++17. `T()` a `T{ }` bez argumentů použijí hodnotovou inicializaci.
- Deklarace bez inicializátoru u místního objektu a `new T` ponechá skalární členy bez výchozí hodnoty neinicializované. Čtení se zastaví běhovou chybou. Globální objekty a členy vynechané v agregátním inicializátoru používají nulovou hodnotu, pokud člen nemá vlastní inicializátor.
- První část podporuje skaláry a řetězce jako členy, výchozí inicializaci členů literálem nebo prázdným seznamem a obvyklé konverze cpplite. Další typy členů, inicializační výrazy, metody a konstruktory přijdou v navazujících částech. Omezení dokumentuje Kodex.

## D-046 – M7b část 2: nevirtuální metody a zapouzdření · 2026-11-29 · přijato
- Metody definované v těle `struct/class` pracují nad původním objektem. Lze je volat přes `.`, `->` nebo implicitně uvnitř jiné metody stejné třídy. Soukromé členy může používat metoda téhož typu, i když pracuje s jinou jeho instancí.
- Podporujeme argumenty včetně lvalue referencí, výchozí argumenty a přetížené metody. `const` metoda nepovolí zápis do členů ani volání měnitelné metody nad stejným objektem. Ve shodném typu aliasuje `const&` lvalue místo pořízení kopie. Dočasný objekt pro volání metody se po dokončení uvolní.
- `this` v `const` metodě se užívá ve tvaru `this->člen`. Typy ukazatelů na `const` uživatelské objekty a definice metod mimo tělo třídy tato část nepřidává. Konstruktory, destruktory a virtuální metody navazují podle plánu. Omezení jsou v Kodexu.

## D-047 – M7b: rekurze a kontrola sanitizerů v CI · 2026-11-29 · přijato
- Dispečer volání a čtení indexu oddělují dočasné hodnoty podle operace, aby se při rekurzi zbytečně nezvětšoval nativní zásobník. Limit interpretu zůstává 256 volání. Testy ověřují, že nekonečná rekurze vrací `DepthLimit` pro volné funkce i metody.
- GitHub CI má samostatnou kontrolu cpplite s Clangem a ASan/UBSan na Ubuntu, takže ji lze ověřit i z Windows bez lokálního linuxového prostředí.

## D-048 – Veřejný repozitář, licence MIT, identita v gitu · 2026-11-29 · přijato
- Repo `Tapi1106/codemage` se připravuje ke zveřejnění (neomezené minuty CI). Licence **MIT** pro celý projekt, copyright „Tapi1106“; hra nebude na prodej. Fonty GUT (OFL 1.1) doplněny do `CREDITS.md`.
- Historie přepsána (`git filter-repo --mailmap`): autor i committer všech commitů je `Tapi1106 <183594409+Tapi1106@users.noreply.github.com>`. Obsah souborů v celé historii osobní údaje neobsahoval. Repo má lokálně nastavené `user.name`/`user.email` na tuto identitu – nové commity musí používat jen ji.
- Kontrola historie před zveřejněním: žádná tajemství, žádné obrázky vzoru (jsou v `.gitignore`), `docs/reference/STYLE_ANALYSIS.md` zůstává jako textový rozbor.
- CI šetří minuty: `concurrency` s `cancel-in-progress`, `paths-ignore` pro `docs/**` a `*.md`, ruční `workflow_dispatch`.

## D-049 – Inicializace seznamem a zužující konverze ve {} · 2026-11-30 · přijato
- `T x{…}`, `T{…}` a `new T{…}` u `std::vector`, C pole a `std::array` jsou inicializace seznamem prvků jako v C++ (`std::vector<int> v{3, 7}` má dva prvky). Kulaté závorky `v(počet, hodnota)` zůstávají konstruktorem. Dříve se `v{…}` chovalo jako `v(počet, hodnota)` – chyba z M7a části 4.
- Zužující konverze uvnitř `{…}` (desetinné → celé, celé → desetinné a celé → užší celé, kromě konstanty, jejíž hodnota se vejde přesně) jsou chyba překladu `narrowing_braces` podle [dcl.init.list]. Bez závorek (`int a = 2.5;`) zůstává jen upozornění `narrowing`, protože C++ to dovoluje. `char` je ve hře 8bitový se znaménkem (rozsah −128…127), jako na x86.
- `p->size()`, `p->push_back()` atd. u ukazatele na `std::vector` / `std::string` pracují s objektem, na který `p` ukazuje (dříve vracely nesmysly z hodnoty ukazatele). Ukazatel se vyhodnotí jednou, `nullptr` je běhová chyba.

## D-050 – Typy členů, const členy a výchozí inicializátory členů · 2026-11-30 · přijato
- Člen struct/class může být vnořený vlastní typ, vestavěná struktura (Vec2 …), C pole (i vícerozměrné), `std::array`, `std::vector`, `std::string`, ukazatel nebo chytrý ukazatel. Kopie objektu kopíruje i vnořené hodnoty. Referenční členy zatím ne (`not_implemented`, přijdou s konstruktory).
- `const` člen: lze ho nastavit inicializací (`S s{4}` nebo výchozí hodnotou), zápis je `assign_const`, přiřazení celého objektu je `deleted_assignment` (v C++ je `operator=` smazaný) a `S s;` bez hodnot je `const_member_uninit` (smazaný výchozí konstruktor).
- Výchozí inicializátor členu může být libovolný výraz (`int y = x + 1;`, `std::vector<int> v{1, 2};`, volání funkce či metody). Kontroluje se jako tělo metody a za běhu se vyhodnotí **pro každý nový objekt** v pořadí deklarace členů. Literál se spočítá při překladu. `int x(5);` jako výchozí hodnota je chyba `member_paren_init` jako v C++.
- Pořadí a neinicializované hodnoty podle C++17: agregátní inicializace `S{…}` objekt nenuluje (člen čtený dřív, než dostal hodnotu, je běhová chyba UB), hodnotová inicializace (`S()`, `std::vector<S>(n)`) nejdřív nuluje, výchozí (`S s;`) nechá členy bez inicializátoru neinicializované.
- Odchylka: objekt se při vytvoření inicializuje v pomocném bloku a pak se přesune na místo, takže `this` uložený z výchozího inicializátoru by ukazoval na zaniklý blok (hra to ohlásí jako zaniklý objekt). V C++17 by díky povinnému vynechání kopie ukazoval na hotový objekt. Konstruktory (další část M7b) budou stavět objekt přímo na místě.

## D-051 – Vracení referencí, const u ukazatelů, metody mimo třídu, sizeof · 2026-11-30 · přijato
- Funkce a metody mohou vracet `T&` / `const T&`. Volání je lvalue (`prvni(v) = 7;`, `s.inc().inc();`). `return` musí vrátit lvalue stejného typu (`return_ref_needs_lvalue`, `ref_to_const`, `type_mismatch`); návrat reference na lokální proměnnou je upozornění `return_local_ref` a její použití je za běhu chyba zaniklé paměti (UB).
- Const správnost ukazatelů jako v C++: `const T*` (přes ukazatel nejde zapisovat, ukazatel jde přesměrovat), `T* const` (ukazatel nejde přesměrovat), `T*` → `const T*` je povolené, opačně chyba; `&` konstanty dává `const T*`; `this` v const metodě je `const T*`. Dříve hra `const int* p` chybně brala jako konstantní ukazatel a `int* const` ignorovala.
- Pole se při převodu na ukazatel (inicializace, argument, return) převede na ukazatel na první prvek (`int* p = a;`, `f(a)` pro `f(const int* a)`). Implicitní převod pole v aritmetice (`a + 1`) zatím ne.
- Metodu lze ve třídě deklarovat a definovat mimo ni (`int S::f() const { … }`). Hlavička musí sedět (`no_member_decl`), výchozí argumenty jen v deklaraci (`default_arg_redefined`), volání metody bez těla je `undefined_function` (jako chyba linkeru).
- `sizeof(T)` / `sizeof výraz` podle typické 64bitové platformy (int 4, double 8, ukazatel 8, std::string 32, std::vector 24, zarovnání členů); výraz se nevyhodnotí. Vrací `int` (v C++ `size_t`) – odchylka v Kodexu.
- `->` funguje i u `std::unique_ptr` / `std::shared_ptr` na vlastní typ a kontejner; `new T[n]{…}` s výčtem prvků.
- CI: kontrola „Windows setup check“ stahuje GDExtension z právě běžícího buildu (`CODEMAGE_RUN_ID`, `needs: build-extension`) místo posledního úspěšného běhu – po smazání starých běhů neměla odkud stahovat.
- Kodex: nové záznamy „const u ukazatelů a vracení referencí“ a „sizeof“, aktualizované poznámky u vlastních typů a metod, odchylky v „Co je herní a co skutečné C++“.

## D-052 – M7b: konstruktory a inicializační seznamy · 2026-11-30 · přijato
- Konstruktory (i mimo třídu `S::S(…) : … {}`), inicializační seznam `člen(…)` / `člen{…}`, delegující konstruktory `S() : S(0) {}`, `explicit`, `= default`, `= delete`. Výběr konstruktoru přetěžováním jako u metod; ve `{…}` platí kontrola zúžení, při kopírovací inicializaci (`S s = 3;`, `S s = {1, 2};`, argument, return) se explicit nepoužije (`explicit_ctor`).
- Pořadí jako v C++: členy v pořadí deklarace (inicializační seznam → výchozí hodnota členu → výchozí inicializace), pak tělo. Jiné pořadí v seznamu je upozornění `init_order`. Člen bez inicializace v konstruktoru zůstane neinicializovaný; `S s{}` s uživatelským konstruktorem objekt nenuluje.
- Agregát podle C++17: třída přestane být agregátem s uživatelským (ne `= default`) nebo explicit konstruktorem. Konstruktor s parametry potlačí implicitní výchozí (`no_default_ctor` u `S s;`, `S s{}`, `std::vector<S>(n)`, `new S`, člen bez inicializace).
- Konvertující konstruktor (ne-explicit, jeden argument) dělá uživatelský převod: `S s = 3;`, `f(3)` pro `f(S)`, `f(const S&)`; v přetěžování má nižší prioritu než standardní převody.
- Objekt deklarovaný jako proměnná (i globální), přes `new` a `std::make_unique/shared` vzniká přímo na svém místě, takže `this` uložený v konstruktoru ukazuje na hotový objekt. Dočasné objekty (`S(1)` ve výrazu, `push_back(S(1))`, návrat z funkce) vznikají v pomocném bloku a přesunou se – rozhodnuto bez zadavatele – ke kontrole (C++17 by u `S s = S(1);` vynechal kopii, `this` uložený z takového konstruktoru je ve hře zaniklý).
- Globální `S g(9);` se čte jako objekt (ne deklarace funkce), pokud za `(` nenásleduje typ.
- Vlastní kopírovací konstruktor je zatím `not_implemented` (přijde s pravidlem 0/3/5 spolu s destruktory); `S(const S&) = default` je totéž jako implicitní kopie. Destruktory zatím `not_implemented`.
- Kodex: nový záznam „Konstruktory a inicializační seznam“, tooltip `explicit`, vysvětlení 7 nových chyb.

## D-053 – M7b: destruktory, kopírování a přesun (pravidlo 0/3/5) · 2026-11-30 · přijato
- Destruktor `~S()` (i `= default`) se volá jako v C++: konec rozsahu (lokální proměnné v opačném pořadí, parametry na konci funkce), `delete` / `delete[]` (prvky pole od konce), zánik posledního `unique_ptr`/`shared_ptr`, `pop_back`/`clear`/`erase`/`resize` u vectoru, zánik vectoru (prvky od začátku jako libstdc++), dočasný objekt nepoužitý v příkazu (`make();`, `S(1);`), globální objekty na konci programu (opačné pořadí). Po těle destruktoru zanikají členy od posledního.
- Kopírovací konstruktor `S(const S&)`, kopírovací `operator=`, přesouvací `S(S&&)` a `operator=(S&&)`, `= default` / `= delete`, `noexcept`. Parametry `T&&` (i u volných funkcí) se váží jen na dočasnou hodnotu nebo `std::move(x)` (`rvalue_ref_needs_rvalue`); `std::move(x)` předá původní objekt (xvalue). Přetěžování dává pro dočasné hodnoty přednost `&&` před `const&`.
- Implicitní kopie/přiřazení po členech volá uživatelské kopírování členů a prvků vectoru. Uživatelský přesun potlačí implicitní kopírování (`deleted_function`), uživatelský kopírovací/přesouvací konstruktor potlačí implicitní výchozí konstruktor.
- Zjednodušení – rozhodnuto bez zadavatele – ke kontrole: (1) `return lokální_objekt;` předá objekt vždy bez kopie a bez destruktoru (NRVO jako GCC/Clang/MSVC, standard to nezaručuje); (2) vector nemá kapacitu, `reserve` nic nemění a prvky se při růstu nepřesouvají (v C++ by se volaly přesouvací/kopírovací konstruktory); (3) `erase` zničí přímo smazaný prvek (C++ posune prvky přiřazením a zničí poslední); (4) dočasný objekt předaný hodnotou do parametru zaniká na konci volané funkce; (5) dočasné objekty uvnitř složitějšího výrazu (`S(1).x + 2`) destruktor nevolají.
- `std::vector::emplace_back(args…)` staví prvek přímo ve vectoru, `reserve(n)` je bez efektu (viz výše).
- Diferenční sada s g++ pro destruktory a kopie (NRVO, předání const&, kopie vectoru, pořadí členů, delete, globální objekt, unique_ptr) beze rozdílů.
- Kodex: záznam „Destruktor a pravidlo 0/3/5“, tooltip `noexcept`, vysvětlení `bad_destructor`, `bad_copy_ctor`, `rvalue_ref_needs_rvalue`.

## D-054 – M7b: dědičnost, virtual/override, abstraktní třídy · 2026-11-30 · přijato
- Jeden veřejný předek (`class D : public B`, `struct D : B`). Členy předka jsou na začátku objektu, takže `D*` → `B*`, `D&` → `B&` a `unique_ptr<D>` → `unique_ptr<B>` fungují bez úprav adresy. `protected` jako v C++ (třída a potomci), `private` člen předka potomek nevidí. Jméno v potomkovi zakryje stejnojmenné metody předka.
- Konstruktor potomka nejdřív zavolá konstruktor předka (`D(…) : B(…)`, jinak výchozí), pak vlastní členy. Člen předka v seznamu potomka je chyba `base_member_init`. Destruktory: tělo potomka, jeho členy, pak předek.
- `virtual` / `override` / `= 0`: volání přes ukazatel, referenci nebo implicitní `this` se rozhodne podle skutečného typu objektu, `obj.B::f()` / `B::f()` volá konkrétní verzi. `override` bez virtuální metody předka se stejnou hlavičkou je `override_nothing`, jiný návratový typ `override_return`. Třída s neimplementovanou `= 0` je abstraktní (`abstract_class` u proměnné, `new`, dočasného objektu i parametru hodnotou). V konstruktoru a destruktoru předka volá virtuální metoda verzi předka (přímé volání v těle).
- Kopie potomka do proměnné předka ořízne objekt (slicing). `delete` přes ukazatel na předka bez virtuálního destruktoru, když objekt je potomek, je běhová chyba UB (jinak by se v C++ nezavolal destruktor potomka).
- Rozhodnuto bez zadavatele – ke kontrole: třída s předkem není ve hře agregát (C++17 dovoluje `D d{{…}, …}`), neveřejná, vícenásobná a virtuální dědičnost nejsou podporované (`not_implemented` / `unsupported`), virtuální volání z metody volané nepřímo z konstruktoru předka se rozhodne podle hotového typu.
- Kodex: „Dědičnost a virtuální metody“, tooltipy virtual/override/protected, 4 nová vysvětlení chyb.

## D-055 – M7b: přetěžování operátorů · 2026-11-30 · přijato
- Členské i volné operátory: aritmetické, porovnávací, unární (`-`, `!`, `~`), `++`/`--` (prefix, postfix `operator++(int)`), složené přiřazení (`+=` …, jen členské), `operator[]` (jen členský), `operator=` (D-053) a `std::ostream& operator<<(std::ostream&, const T&)` pro `std::cout`. Operátor vracející referenci je lvalue (`a[1] = 9`, `++++p`). Virtuální členský operátor se rozhodne podle skutečného typu.
- Rozhodnuto bez zadavatele – ke kontrole: hra zkouší nejdřív členský operátor levého operandu a teprve když žádný nesedí, volné funkce (C++ porovnává obě skupiny najednou – rozdíl jen u nejednoznačných kombinací). `std::ostream` je jediný globální proud, do funkcí se předává hodnotou a `std::ostream&` návrat se vrací hodnotou (pro cout se chová stejně). `operator()`, `operator->` a operátory pro `std::istream` zatím nejsou (přijdou s lambdami / podle potřeby).
- Členský operátor s více parametry je chyba `bad_operator`; chybějící operátor je `bad_operands` s nápovědou, jak ho napsat.
- Kodex: „Přetěžování operátorů“, tooltip `operator`.

## D-056 – M7b: šablony funkcí a tříd · 2026-11-30 · přijato
- `template<typename T>` / `template<class T>` pro funkce i třídy, více parametrů (`Par<K, V>`), dedukce z argumentů (`T`, `const T&`, `T*`, `std::vector<T>`, `Box<T>`), výslovné argumenty (`vetsi<double>(1, 2.5)`, `f<int>()`), vnořené instance (`Box<Box<int>>`, `std::vector<Box<std::string>>`), jméno šablony uvnitř její definice = tato instance (`Box(v + v)`), `Box<int>(3)` ve výrazu.
- Implementace: parser uloží tokeny definice, sémantika při prvním použití dosadí typy do tokenů a instanci rozparsuje a zkontroluje jako samostatnou třídu/funkci (jako v C++; tělo šablony se kontroluje až s typem). Chyby v těle ukazují na řádek šablony, poznámka `template_instance_note` na místo volání.
- Při shodě vyhrává obyčejná funkce nad instancí šablony (C++ [over.match.best]).
- Opravy nalezené při testech: `>>` v `Box<Box<int>>` se při zkušebním parsování rozdělil jen jednou (teď se vloží druhý token), skalární `int{}` / `double{x}` (s kontrolou zúžení), tělo funkce kontrolované zevnitř jiné funkce (auto návrat, instance) vidí jen globální jména.
- Rozhodnuto bez zadavatele – ke kontrole: nepodporováno – netypové parametry (`template<int N>`), výchozí argumenty šablon, specializace, variadické šablony, metody šablony mimo třídu. Jména v těle šablony se hledají až při dosazení (C++ hledá nezávislá jména už v místě definice – rozdíl jen když se obyčejné přetížení deklaruje až za šablonou). Chyby `template_args`, `template_deduction`, `template_instance`.
- Kodex „Šablony“ s odchylkami, tooltipy `template`, `typename`, vysvětlení chyb v `mistakes.json`.

## D-057 – M7b: lambdy a std::function · 2026-11-30 · přijato
- Lambdy se zachytáváním `[x]` (kopie jen pro čtení), `[&x]`, `[=]`, `[&]`, `[this]` (i implicitně přes `[=]`/`[&]` v metodě), návratový typ odvozený nebo `-> T`, `std::function<R(A&…)>` včetně referenčních parametrů, lambdy jako argumenty šablon, ve `std::vector`, vrácené z funkcí, vnořené a rekurzivní (`std::function<int(int)> fib = [&fib](…)` – proměnná existuje už ve svém inicializátoru jako v C++).
- Implementace: lambda je funkce se skrytými parametry (zachycené proměnné); hodnota za běhu = id funkce + zachycené kopie/adresy. Reference na zaniklou proměnnou se pozná jako přístup do zaniklé paměti (běhová chyba místo UB). Volání prázdné `std::function` je běhová chyba (C++: `std::bad_function_call`).
- Rozhodnuto bez zadavatele – ke kontrole: typ lambdy je ve hře přímo `std::function<…>` (v C++ vlastní nepojmenovaný typ); `[=]`/`[&]` zachytí kandidáty podle jmen v těle (může zachytit i nepoužité jméno – bez vlivu na výsledek). Zatím nepodporováno: `mutable`, generické lambdy s `auto` parametry, zachycení objektu s destruktorem / chytrého ukazatele hodnotou (hláška radí `[&x]`), ukazatele na funkce.
- Chyby `lambda_capture`, `lambda_capture_const`, varování `lambda_capture_global`; Kodex „Lambdy“, tooltip `mutable`.

## D-058 – M7b: algoritmy <algorithm> a <numeric> · 2026-11-30 · přijato
- `std::sort`, `stable_sort`, `find`, `find_if`, `count`, `count_if`, `accumulate`, `transform`, `for_each`, `reverse`, `fill`, `min_element`, `max_element`, `any_of`, `all_of`, `none_of`, `iota` nad iterátory `std::vector` / `std::array` i C poli (`std::sort(a, a + n)`); s lambdou, `std::function` i bez ní (porovnání `<`, `==`, `+` – i uživatelské operátory). `->` na iterátoru, `pole + n` → ukazatel.
- Implementace: nativně v interpretu; chybějící volatelný argument sémantika doplní jako lambdu vytvořenou z tokenů (stejný mechanismus jako šablony), takže chybějící `operator<` pro vlastní typ hlásí `bad_operands` na řádku volání. Kontroly rozsahu: iterátory z různých kontejnerů, obrácený rozsah, `transform` za konec cíle → běhová chyba (v C++ UB).
- Rozhodnuto bez zadavatele – ke kontrole: řazení je vždy stabilní (merge sort) – u `std::sort` může skutečné C++ seřadit stejné prvky jinak (pořadí není určené); špatné porovnání (`<=`) nezpůsobí pád. Prvky se přesouvají bez volání vlastního `operator=`/kopírovacího konstruktoru. `count` vrací `int`. Nepodporováno: iterátory `std::string`, `std::back_inserter`, ukazatele na funkce, verze se dvěma vstupními rozsahy.
- Chyby `algo_iterators`, `algo_callable`, `algo_args`; Kodex „Algoritmy“, tooltipy `sort`, `find_if`, `count_if`, `accumulate`, `transform`.

## D-059 – M7b: výjimky try/catch/throw · 2026-11-30 · přijato
- `throw výraz;`, `throw;` (znovu vyhodí stejný objekt), `try { } catch (T) / (const T&) / (...) { }`, výběr handleru podle typu i předka, odvíjení zásobníku s destruktory lokálních objektů v pořadí jako v C++, nezachycená výjimka = nový druh běhové chyby `UncaughtException` (GDExtension `uncaught_exception`) se zprávou z `what()`.
- `std::exception`, `logic_error`, `runtime_error`, `out_of_range`, `invalid_argument`, `length_error`, `domain_error`, `overflow_error`, `underflow_error`, `range_error` – zapsané jako obyčejné třídy (stejný mechanismus jako instance šablon), takže od nich jde dědit (`struct MaloMany : std::runtime_error { … }`). `v.at(i)` / `s.at(i)` / `std::array::at` mimo rozsah vyhodí `std::out_of_range` se zprávou jako libstdc++ (dřív běhová chyba Segfault – test M7a upraven). `std::string("…")` jako výraz.
- Rozhodnuto bez zadavatele – ke kontrole: `what()` vrací ve hře `std::string` (v C++ `const char*`), proto vlastní `what()` s `const char*` nejde – zpráva se předává konstruktoru. Úklid při odvíjení (try/catch v interpretu) běží jen u programů, které výjimky používají (kvůli hloubce nativního zásobníku v MSVC, viz D-047); jinak výjimka rovnou ukončí program jako `std::terminate`. Nepodporováno: kontrola `noexcept`, function-try-block, `std::exception_ptr`, výjimky z destruktorů.
- Chyby `catch_all_last`, `bad_throw`, varování `catch_by_value`; Kodex „Výjimky“, tooltipy `try`, `catch`, `throw`.

## D-060 – M7b: std::map, std::set, std::unordered_*, std::pair, structured bindings · 2026-11-30 · přijato
- `std::map<K, V>` (`[]`, `at` s `std::out_of_range("map::at")`, `insert({k, v})`, `emplace`, `find`, `count`, `erase`, `size`, `empty`, `clear`, seřazený průchod), `std::set<T>`, `std::unordered_map` / `unordered_set`, `std::pair`, `std::make_pair`, inicializace seznamem (`std::set<int> s{5, 1, 3}`, `std::map<…> m{{k, v}, …}`) přes konstruktor s `std::initializer_list` (ve hře jako `std::vector`; C++ pravidlo: seznam má přednost). C++17 structured bindings `auto [a, b] = x;`, `auto& [a, b]`, `for (const auto& [k, v] : m)` – jména jsou reference na členy skryté proměnné jako v C++.
- Implementace: kontejnery jsou knihovní šablony napsané v C++ (seřazený `std::vector` + hledání půlením) a překládají se stejně jako šablony hráče; jejich vnitřní proměnné se nezapisují do panelu proměnných.
- Rozhodnuto bez zadavatele – ke kontrole: `unordered_*` prochází seřazeně (v C++ nedefinované pořadí) a místo hashe potřebuje `<`; iterátor se po vložení může posunout (v C++ u map zůstává platný); klíč páru jde změnit (v C++ `const K`); `insert` vrací `void`; typ `std::map<…>::iterator` nejde napsat (použij `auto`). Chybí `multimap`, `lower_bound`, vlastní porovnání a `std::optional` (další krok).
- Chyba `structured_binding`; Kodex „std::map, std::set a std::pair“, tooltipy `map`, `set`, `pair`.

## D-061 – M7b: std::optional, explicit operator bool · 2026-11-30 · přijato
- `std::optional<T>` (knihovní šablona jako D-060): `has_value`, `if (o)`, `!o`, `*o`, `value()` s výjimkou `std::bad_optional_access`, `value_or`, `reset`, přiřazení hodnoty, `return i;` / `return std::nullopt;` / `return {};`.
- Obecně: převodní funkce `explicit operator bool() const` u vlastních tříd funguje v podmínkách (`if`, `while`, `?:`, `!`, `&&`, `||`), ne v `bool b = x;` (jako v C++). Konvertující konstruktor teď přijme i jiný struct (`Optional(std::nullopt_t)`), dřív jen základní typy. `int()` = 0 (inicializace hodnotou).
- Rozhodnuto bez zadavatele – ke kontrole: T musí mít výchozí konstruktor; chybí `operator->`, porovnání `o == x`, `emplace`, implicitní (ne-explicit) převodní operátory; `*o` u prázdného optional nehlásí chybu (v C++ UB).
- Tím je M7b podle PLAN.md hotové (třídy, OOP, šablony, lambdy, STL kontejnery a algoritmy, optional, výjimky). Kodex „std::optional“, tooltipy `optional`, `nullopt`.

## D-062 – Oprava: přetečení nativního zásobníku na Windows (MSVC) · 2026-11-30 · přijato
- CI po D-054–D-061 selhalo jen v `cpplite tests (windows-latest)`: test nekonečné rekurze metody (limit 256 volání, D-047) spadl na Stack overflow. Příčina: kompilátor vložil nové pomocné funkce (operátory, lambdy, výjimky, algoritmy, převod `operator bool`) do `eval`/`evalValue`/`evalCall`, takže každé volání interpretu bralo víc nativního zásobníku.
- Oprava: makro `CPPLITE_NOINLINE` na pomocných funkcích mimo hlavní cestu rekurze; převod `operator bool` přesunut z `eval` do samostatné funkce. Měřeno GCC `-fstack-usage` (součet rámců na cestě rekurze): D-053 4592 B, D-061 5520 B, po opravě 2496 B. Pravidlo do budoucna: nové větve v `eval`/`exec` volat přes funkci s `CPPLITE_NOINLINE`.

## D-063 – Repo veřejné · 2026-11-30 · přijato (rozhodl zadavatel)
- GitHub Actions v soukromém repu vyčerpaly měsíční limit minut (joby GUT a Windows setup se nespustily: „spending limit“). Zadavatel rozhodl repo zveřejnit (MIT licence, historie vyčištěná v D-048). Od teď CI bez limitu; běh pro D-062 je celý zelený.

## D-064 – M8: Region 2 „Les Podmínek“ · 2026-11-30 · přijato
- Obsah generuje `tools/data/region2_content.py` (volá ho `region1_content.py`, sdílí texty a CSV): 15 questů (Ukázka, Předpověz, Doplň, Napiš, Uprav, Seřaď, Oprav, cvičný hack) pro if/else, else if, &&, ||, !, zkratové vyhodnocení, De Morgana a switch; hlavní quest `r2_main` (hraničářka Vela) a boss `r2_boss`. Kodex: else if, switch, &&/|| a zkratové vyhodnocení, De Morganova pravidla. Dialogy `data/dialogs/region2.json`.
- Les (`forest.txt`): hraničářka, dřevorubec, bylinkářka, zvěd u brodu, poustevník (nové znaky mapy `i ( ) { }` = postava|klíč dialogu) a brána k mýtině. Aréna `boss_r2.tscn` (lesní varianta mapy Regionu 1). Boss **Dvouhlavý Vlk**: 3 hackovatelná kouzla – `r2_kousnuti` (|| místo &&), `r2_vyti` (switch bez break), `r2_obe_hlavy` (! a De Morgan); porážka odemkne fázi 3. Bossy se nastavují z exportu scény `boss_config` (id, jméno, sprite, HP, fáze), `Quests.on_boss_defeated` hledá boss quest podle `boss_id`.
- Obecné změny: dialogy ze všech `data/dialogs/*.json`, questy regionu se nabízejí po startu `rN_main`, `{missing}` v dialogu podle pole `boss`; cpplite: test questu smí předat znak jako jednopísmenný řetězec (`"h"` → `'h'`).
- Rozhodnuto bez zadavatele – ke kontrole: Vlk zatím používá sprite obyčejného vlka zvětšený 1,8× (vlastní dvouhlavý sprite patří do M9 – polish); postavy Regionu 2 sdílejí sprity s vesnicí (rytíř, kovář, vesničanka, strážný, mnich); bez světového puzzle (Region 1 má studnu) – místo něj cvičný hack u poustevníka. Pořadí regionů 3–8 a jejich obsah podle tabulky DESIGN_QUESTS_SPELLS §4.

## D-065 – M8: Region 3 „Smyčkové hory“ · 2026-11-30 · přijato
- `tools/data/region3_content.py` (regiony M8 se teď generují smyčkou v `region1_content.py`): 14 questů pro for, while, do-while, break, continue, chybu o jedna, nekonečnou smyčku, vnořené cykly a jednoduché algoritmy (součet, počítání, zdvojování); hlavní quest `r3_main` (horský mudrc Orm), boss `r3_boss`. Kodex: cykly, chyba o jedna, nekonečná smyčka, break/continue, vnořené cykly, do-while.
- Mapa `mountains.txt` z generátoru (serpentina vzhůru, důl, tábořiště, jezero, golemové a brouci), postavy mudrc, horník, pastevkyně, stavitel mostů, strážce průsmyku (znaky `? < > ; :`). Z lesa vede cesta do hor až po porážce Vlka. Aréna `boss_r3.tscn` (skalní varianta).
- Boss **Lavinový Golem**: `r3_lavina` (cyklus, který neproběhne), `r3_valouny` (nekonečná smyčka – hra ji zastaví limitem kroků a kouzlo se rozpadne), `r3_otresy` (vnořený cyklus); porážka odemkne fázi 4.
- Oprava: hack questy se překládají s fází questu (`flags_for`), ne jen s fází hráče – jinak cvičný hack s cyklem nešel ověřit.
- Rozhodnuto bez zadavatele – ke kontrole: Golem používá sprite běžného golema zvětšený 1,6×; postavy sdílejí sprity; hudba lesa (vlastní horská hudba patří do M9).

## D-066 – M8: Region 4 „Město Funkcí“ · 2026-11-30 · přijato
- `tools/data/region4_content.py`: 15 questů pro vlastní funkce, parametry hodnotou a referencí, výchozí parametry, přetěžování, scope, namespace a rekurzi (faktoriál, chybějící základní případ, Hanojská věž); hlavní quest `r4_main` (knihovnice Lexa), boss `r4_boss`. Kodex: funkce, reference, výchozí parametry, přetěžování, scope, namespace, rekurze. Deníkový quest „Kouzlo bez magie“ (r4_program) zůstává bez zadavatele.
- Mapa `city.txt` z generátoru (hradby, ulice, náměstí se studnou, cechy, Velká knihovna), postavy knihovnice, písař, alchymistka, posel, architekt (znaky mapy: pomlčka, lomítko, hranatá závorka, zpětné lomítko, obrácený apostrof). Z hor vede cesta do města až po porážce Golema. Aréna `boss_r4.tscn` (síň s pilíři).
- Boss **Archivář**: `r4_katalog` (rekurze – menší argument), `r4_odkaz` (kopie místo reference – přidej &), `r4_pretizeni` (přetížení – zavolej verzi s double); porážka odemkne fázi 5.
- Věrnost C++: char/bool → int je teď integrální povýšení a vyhrává nad převodem na double (`vaz('a')` volá `vaz(int)`, ověřeno g++; dřív hra volala double). Nový test v cpplite.
- Rozhodnuto bez zadavatele – ke kontrole: vlastní reference (`int&`) jsou podle plánu až fáze 6, ale Region 4 je učí u parametrů – questy a kouzlo bosse si je zapínají přes `features_required` / `features` (stejně jako r1_q03 podmínky). Archivář zatím používá sprite Strážce Typů; hudba vesnice.

## D-067 – M8: Region 5 „Bažina Polí“ · 2026-11-30 · přijato
- `tools/data/region5_content.py`: 15 questů pro pole, std::vector, range-based for, std::string, přístup mimo rozsah a 2D pole (součet a maximum ve vectoru, `i <= v.size()`, byliny podle prvního písmene s prázdným jménem, obrácení řetězce, palindrom, hloubky řeky v 2D poli, vodní pole ve `vector<string>`, přeskočení záporných hodnot); hlavní quest `r5_main` (čarodějnice Runa), boss `r5_boss`. Kodex: pole, vector a range-for, string, přístup mimo rozsah, 2D pole.
- Mapa `swamp.txt` z generátoru (bažina s vodou, ostrůvky, chatrče), postavy čarodějnice, rybář, obchodník, převozník, runař (znaky mapy á é í ó ú). Z města (západní brána) vede cesta do bažiny až po porážce Archiváře. Aréna `boss_r5.tscn` (tůň).
- Boss **Hydra**: `r5_hlavy` (cyklus přes pole hlav – změň mez, i mimo pole), `r5_jed` (délka řetězce – prázdný řetězec), `r5_utoky` (vector – zeslab nebo vynech druhý úder); porážka odemkne fázi 6. Boss vyžaduje pojmy arrays, vector, string.
- Věrnost C++: čtení `s[s.size()]` u std::string je od C++11 platné a vrátí `'\0'` (dřív hra hlásila Segfault); `s[s.size() + 1]` zůstává UB. Nový test v cpplite.
- Rozhodnuto bez zadavatele – ke kontrole: názvy regionů ve Stromu Znalostí upraveny podle PLAN (5 „Bažina Polí“ místo „Knihovna Polí“, 6 „Propast Ukazatelů“ místo „Ukazatelové bažiny“). Hydra používá sprite modrého slizu (zvětšený 2,2×), hudbu lesa.

## D-068 – M8: Region 6 „Propast Ukazatelů“ · 2026-11-30 · přijato
- `tools/data/region6_content.py`: 14 questů pro ukazatele (&, *, přesměrování, prohození přes ukazatele), nullptr (kontrola před dereferencí), haldu (new/delete, new[]/delete[]), dangling pointer, únik paměti a RAII, std::unique_ptr (make_unique, std::move) a std::shared_ptr (use_count); hlavní quest `r6_main` (strážkyně Vesna), boss `r6_boss`. Kodex: ukazatele, nullptr, halda, dangling pointer, RAII, chytré ukazatele.
- Nové omezení testů `no_leaks` (cpplite `TestConstraints::noLeaks`, GDExtension `constraints.no_leaks`): test, po kterém zůstane neuvolněná paměť na haldě, selže se zprávou „únik paměti“ (`RuntimeErrorKind::MemoryLeak`, jen v test runneru). Používají ho questy s haldou (r6_q07–r6_q09). Testy v `test_m8_memory.cpp` a GUT.
- Mapa `abyss.txt` z generátoru (kamenné římsy nad propastí, lávky, sloupy, pochodně, krystaly, kostlivci), postavy strážkyně, kartograf, lampář, kovářka haldy, sběratel (znaky ě š č ř ž). Z bažiny (jižní lávka) vede cesta do propasti až po porážce Hydry. Aréna `boss_r6.tscn` (síň kobky).
- Boss **Stín Dangling**: `r6_stin` (rána přes ukazatel – přesměruj na nullptr), `r6_halda` (pole ran z new[] – vynuluj), `r6_presun` (úder vlastní unique_ptr – přesuň vlastnictví std::move, pak dereference prázdného ukazatele); porážka odemkne fázi 7. Boss vyžaduje pojmy pointers, heap, smart_pointers.
- Rozhodnuto bez zadavatele – ke kontrole: RAII se v Regionu 6 učí jen přes chytré ukazatele (vlastní třídy s destruktorem až v Regionu 7). Stín Dangling zatím používá sprite Strážce Typů (1,7×), hudbu lesa; odměna za bosse je zbroj (slot armor). Hack „Vlastněný úder“ má 8 Hack Points (přepis make_unique na std::move je víc tokenů).

## D-069 – M8: Region 7 „Citadela Tříd“ · 2026-11-30 · přijato
- `tools/data/region7_content.py`: 14 questů pro struct/class a kopie objektů, metody, konstruktory (zakrytý člen `sila = sila`), destruktory a pořadí zániku, zapouzdření (private, const metody, měšec, který nejde do mínusu), dědičnost, virtual/override (Lancelot volá metodu předka), abstraktní třídu (napiš potomka Led), přetěžování operátoru +, pravidlo nuly (prapor s ukazatelem a dvojitým delete po kopii); hlavní quest `r7_main` (kastelánka Ilsa), boss `r7_boss`. Kodex: třídy, konstruktory, zapouzdření, dědičnost, virtual, pravidlo 0/3/5, přetěžování operátorů.
- Mapa `citadel.txt` z generátoru (hradby s věžemi, západní brána, nádvoří, donjon s trůnním sálem, cvičiště s figurínami, zbrojnice, studna), postavy kastelánka, panoš, zbrojíř, hlasatel, učenec (znaky ů ý ť ď ň). Z propasti (východní lávka) vede cesta do citadely až po porážce Stínu Dangling. Aréna `boss_r7.tscn`.
- Boss **Rytíř Dědičnosti**: `r7_uder` (virtuální volání přes referenci na předka – hack: kopie do předka = slicing), `r7_pancir` (síla z konstruktoru), `r7_dedictvi` (přepsaná metoda volá `Predek::rana()`); porážka odemkne fázi 8. Boss vyžaduje pojmy classes, inheritance, virtual.
- Rozhodnuto bez zadavatele – ke kontrole: název regionu 7 ve Stromu Znalostí sjednocen s PLAN.md („Citadela Tříd“ místo „Akademie Tříd“). Familiárové (DESIGN_QUESTS_SPELLS §3.6) zatím nejsou – jsou to herní systém navíc, ne obsah regionu; zařadit do pozdějšího milníku. Rytíř zatím používá sprite Strážce Typů (1,9×).

## D-070 – M8: Region 8 „Věž Šablon“ · 2026-11-30 · přijato
- `tools/data/region8_content.py`: 14 questů pro šablony funkcí a tříd (obecné maximum pro čísla i řetězce, `Truhla<int>` vs `Truhla<double>`), lambdy (zachytávání hodnotou vs. referencí), `std::count_if` bez cyklu (omezení `forbidden: loops`), `std::sort` s porovnávací lambdou, `std::map` (počty run, seřazené klíče, `[]` zakládá klíč), `std::set`, `std::optional` (návrat `std::nullopt` místo 0), `std::transform` + `std::accumulate`; hlavní quest `r8_main` (arcimág Tobiáš), boss `r8_boss`. Kodex: šablony, lambdy, map/set/unordered_map, STL algoritmy, std::optional.
- Mapa `tower.txt` z generátoru (prostranství kolem věže, kruhy runových kamenů, krystaly, sloupy, golemové), postavy arcimág, učeň, zaklínačka, kovář golemů, věštkyně (znaky à è ì ò ù). Z citadely vede východní branka k věži až po porážce Rytíře. Aréna `boss_r8.tscn`.
- Boss **Generický Mág**: `r8_sablona` (šablona – vnuť typ `zdvoj<int>(0.5)`), `r8_lambda` (lambda s `[&nasobek]` vidí pozdější změnu), `r8_mapa` (`at()` s chybějícím klíčem → nezachycená výjimka). Boss vyžaduje pojmy templates, lambdas, stl_algorithms.
- Rozhodnuto bez zadavatele – ke kontrole: porážka Mága už neodemyká další fázi jazyka (fáze 8 je poslední, kterou cpplite zná; výjimky jsou dostupné vždy). Jádro (finále 1. dějství, výjimky, boss Undefined Behavior) se otevře přes `quest_done:r8_boss`. Mág zatím používá sprite Strážce Typů (2×).
- Známá mezera interpretu (otevřené): `std::set<int> s(v.begin(), v.end())` (konstrukce kontejneru z rozsahu) zatím nejde – Kodex na to upozorňuje, questy vkládají v cyklu. Doplnit v rámci věrnosti cpplite.

## D-071 – M8: finále 1. dějství „Jádro“ · 2026-11-30 · přijato
- `tools/data/region9_content.py`: 12 questů pro výjimky (throw/try/catch, tok programu po výjimce, vlastní kontrola vstupu, správný typ v catch, at() a std::out_of_range, odvíjení zásobníku s destruktory, vlastní výjimka z std::runtime_error, RAII při výjimce s `no_leaks`) a opakování nedefinovaného chování (neinicializované počítadlo, dělení nulou → výjimka); hlavní quest `r9_main` (Strážce Jádra), boss `r9_boss`. Kodex: výjimky (včetně rozdílu výjimka × nedefinované chování).
- Mapa `core.txt` z generátoru (podzemní chrám ze zdí kobky, čtyři síně, sarkofágy, oltář, runy, krystaly), postavy Strážce, poutnice, ladička, kronikář, hlídka (znaky ô â ê î û). Od Věže Šablon vede jižní sestup do Jádra až po porážce Mága. Aréna `boss_r9.tscn`.
- Boss **Undefined Behavior** (sprite brouka 2,6× – „bug“): `r9_nahoda` (neinicializovaná proměnná), `r9_vyjimka` (výjimka do catch vynuluje poškození), `r9_preteceni` (index za koncem pole). Porážka nastaví příznak `act1_done`. Boss vyžaduje pojem exceptions.
- Rozhodnuto bez zadavatele – ke kontrole: Jádro má ve hře interní číslo regionu 9 (questy `r9_*`, kvůli `available()` a kořistí); ve Stromu Znalostí zůstává sloupec „jadro“ a regiony 2. dějství mají v Kodexu klíče "9"–"15" – ve hře (scény) dostanou čísla 10+. Fáze jazyka zůstává 8.
- **M8 dokončeno.** Další podle PLAN.md je M10 (2. dějství: skutečný kompilátor, Region „Brána Překladače“).

## D-072 – M10 část 1: CompilerBackend · 2026-11-30 · přijato
- `game/scripts/systems/compiler_backend.gd` (třída `CompilerBackend`, jediné místo s platformním kódem podle D-034):
  - detekce: Linux `g++`/`clang++` přes `command -v`; Windows `where g++/clang++`, obvyklé složky MSYS2/WinLibs/MinGW a MSVC přes `vswhere` → `vcvars64.bat`; verze z `--version` (MSVC z banneru `cl`).
  - nápověda k instalaci: distribuce z `/etc/os-release` (ID/ID_LIKE → apt/dnf/pacman/zypper), Windows `winget install BrechtSanders.WinLibs.POSIX.UCRT`.
  - překlad: g++/clang++ `-std=c++20 -Wall -Wextra -O0 -g`, MSVC `/nologo /std:c++20 /W4 /EHsc /utf-8` (přes dávku s vcvars), limit 60 s.
  - spuštění: stdin ze souboru (program čtoucí do EOF se ho dočká; Linux `sh -c 'exec …'`, aby se při limitu ukončil přímo program; Windows dávka + `taskkill /T`), limit 3 s, výstup max. 64 KiB (čtou ho vlákna, aby se roura nezaplnila), UTF-8.
  - projekty: `user://projects/<quest>/` jako běžné složky, překládají se všechny `.cpp`; testy stdin → stdout (porovnání bez koncových mezer a prázdných řádků) + návratový kód.
- Testy `test_m10_compiler.gd`: čisté funkce vždy; integrační (stdin, čtení do EOF, projekt ze 3 souborů, chyba překladu, nekonečný cyklus s limitem a ořezem výstupu) pro každý nalezený kompilátor, bez kompilátoru „pending“. Ověřeno lokálně s g++ 13 a clang++ 18.
- Rozhodnuto bez zadavatele – ke kontrole: doporučený balík pro Windows je WinLibs (UCRT, POSIX vlákna) přes winget – jeden příkaz bez MSYS2; MSYS2 a MSVC zůstávají podporované. Ověření na Windows obstará CI (GUT na windows-latest).

## D-073 – M10 část 2: chyby kompilátoru a quest „native“ · 2026-11-30 · přijato
- `CompilerErrors` (`game/scripts/systems/compiler_errors.gd`) rozebere výstup g++ / clang++ / MSVC na hlášky {soubor, řádek, sloupec, chyba/varování, kompilátor/linker, poznámky} a přidá české i anglické vysvětlení podle `game/data/compiler/error_rules.json` (17 pravidel: chybějící středník/závorka/include, std:: bez hlavičky nebo prefixu, nedeklarované jméno, nesedící volání, převod typu, nedefinovaná reference a vícenásobná definice v linkeru, chybějící return, neinicializovaná proměnná, nepoužitá proměnná, porovnání signed/unsigned …). Hráč vidí originální hlášku i vysvětlení. Testy na skutečných výstupech g++ 13, clang 18 a MSVC a na živém překladu každým nalezeným kompilátorem.
- Nový typ questu `native`: řešení je text se značkami souborů (`// ===== soubor: jméno =====`, bez značek = main.cpp), Quests ho přeloží `CompilerBackend` a testy {input, expect_output, expect_exit} porovnají stdout a návratový kód; chybí-li kompilátor, quest to oznámí s příkazem k instalaci. Okno questu má záložky souborů, konzoli „spustit s vlastním vstupem“ a pro skutečné C++ vypíná kontrolu herním interpretem.
- Oprava D-072 podle CI na Windows: přepínače MSVC se v dávce nepřepisovaly správně (`/W4` → `\W4`), cl teď běží ve složce projektu (vcvars mění pracovní složku); clang++ na Windows se použije jen tehdy, když přeloží zkušební program (starší clang nezvládne hlavičky nového Visual Studia).
- Rozhodnuto bez zadavatele – ke kontrole: překlad v okně questu zatím běží synchronně (hra na 1–3 s zamrzne); přesun do vlákna s ukazatelem průběhu patří do části s UI Kovárny Překladače.

## D-074 – M10 část 3: Brána Překladače · 2026-11-30 · přijato
- `tools/data/region10_content.py`: první region 2. dějství (ve Stromu Znalostí „9“, ve hře region 10, questy `r10_*`), všechny questy typu `native`: Kovárna Překladače (hotový „Ahoj, světe!“ – ověří instalaci kompilátoru; příkazy pro apt/pacman/dnf a winget), první program s std::cout, std::cin (součet a součin, getline se jménem s mezerami, čtení do konce vstupu), oprava chyb kompilátoru, chyba linkeru v projektu ze 3 souborů (deklarace `sila(int)` × definice `sila(double)`), kouzlo z grimoáru jako funkce s vlastním main, návratový kód a std::cerr. Zkouška `r10_boss` je program (N čísel → min, max, součet; skryté testy s jednou hodnotou, zápornými a velkými čísly) – bez arény, podle DESIGN_ONBOARDING §14.3. Kodex: překlad a spuštění, chyby kompilátoru vs. linkeru, std::cin.
- Mapa `compiler_gate.txt` (hradba s bránou, nádvoří, Kovárna Překladače, věž spojovače), postavy strážkyně brány, kovář překladače, tlumočnice, spojovač, kurýr (znaky ä ö ü ë ï). Z Jádra vede východní cesta k Bráně až po porážce Undefined Behavior. Porážka zkoušky nastaví příznak `compiler_gate_open`.
- Opravy nalezené testy: přidání záložek souborů v okně questu přepsalo nový projekt starým kódem; dialog nenabízel otevření questu typu `native`; hlášky g++ v UTF-8 prostředí mají typografické uvozovky (CI Linux) – kompilátory se teď spouštějí s `LC_ALL=C` a MSVC s `VSLANG=1033` (anglické hlášky), parser navíc převede ‘’„“ na apostrofy. Kodex: záznam se stejným id z více regionů se generuje jen jednou (dřív se např. „classes“ a „exceptions“ zobrazily dvakrát a jejich texty si přepisovaly překladové klíče).
- CI Windows: po testech s MSVC se v CI ukončí vctip.exe/mspdbsrv.exe (`CompilerBackend.ci_cleanup`, jen s proměnnou CI) – držely výstup kroku a GUT na Windows pak čekal ~14 minut.
- Rozhodnuto bez zadavatele – ke kontrole: zkouška Brány je program místo souboje v aréně (souboje s hackováním kouzel patří herní magii 1. dějství); test „výchozí kód nesmí projít“ má výjimku `starter_passes` pro Kovárnu. Hra zatím po instalaci kompilátoru vyžaduje restart (detekce jednou za běh).

## D-075 – M10 dokončení: výběr kompilátoru, překlad ve vlákně · 2026-11-30 · přijato
- Nastavení má řádek „Kompilátor C++“: tlačítko Hledat znovu vyhledá kompilátory (po instalaci bez restartu hry), výběr se uloží do `Settings.compiler_path` („Automaticky“ = první nalezený); bez kompilátoru ukáže příkaz k instalaci. `Quests.rescan_compilers()` / `select_compiler()`.
- Okno questu typu `native` překládá a testuje ve vlákně (`run_tests_async`, stav „Překládám a spouštím testy…“, tlačítka se zatím zablokují) – hra nezamrzne. Odevzdání kódu, který právě prošel testy, už znovu nepřekládá (`Quests.submit_result`).
- CI D-074 celé zelené, GUT na Windows po úklidu vctip.exe trvá zase ~11 minut. **M10 dokončeno** (akceptační kritérium: program se vstupem přeložený a ověřený testy na Linuxu i Windows – v CI s g++, clang++, MinGW a MSVC).

## D-076 – M10: ruční kontrola na zadavatelově PC (Windows) · 2026-11-30 · přijato
- Na zadavatelově PC (Windows, Godot 4.7.2, GDExtension z CI) hra našla MSYS2 g++ 15.2 (`C:\msys64\ucrt64\bin\g++.exe`) a všech 26 testů M10 prošlo včetně celého průchodu Bránou Překladače se skutečným překladem. Visual Studio ani clang tam nejsou.
- Screenshoty okna questu (nástroj `game/tools/m10_shots.gd`, v CI se nespouští – otevírá okno hry): záložky souborů, hláška linkeru s českým vysvětlením a úspěšné testy fungují. Nalezeno a opraveno: v editoru skutečného C++ se nabízely dílky 1. dějství (`print`, `výstřel`), které do C++ nepatří – u questů `native` je paleta vypnutá; u chyb jen z linkeru nadpis říká „Překlad prošel, ale linker nesestavil program“ místo „Kód se nezkompiloval“; verze kompilátoru na Windows měla na konci `\r`.
- Poznámka pro příští kontroly: screenshoty otevírají okno hry na ploše – spouštět jen po domluvě s zadavatelem, ne během jeho práce.

## D-077 – M11 část 1: Město Hlaviček · 2026-11-30 · přijato
- `tools/data/region11_content.py` (ve Stromu Znalostí „10“, ve hře region 11, questy `r11_*`, všechny `native`): rozdělení funkce do .h/.cpp, include guard / `#pragma once` (struktura vložená dvakrát), definice v hlavičce → multiple definition (oprava `inline`), chybějící definice → undefined reference, dvě funkce stejného jména → `namespace sever/jih`, pomocné funkce dvou cechů → `static`/anonymní namespace, třída rozdělená do sklad.h a sklad.cpp (`Sklad::pridej`). Zkouška `r11_boss`: projekt ze 3 souborů (statistika.h s `#pragma once` a `namespace stat`, statistika.cpp, hotový main.cpp) se skrytými testy včetně prázdného vstupu (návratový kód 1). Kodex: více souborů, include guards, deklarace vs. definice a linkování.
- Nové pravidlo questů `constraints.files` = [{file, contains_any, forbid, message}] (`Quests.file_rule_violations`): testy ověří chování, pravidla ověří, že je kód opravdu rozdělený (jinak by šlo nechat vše v main.cpp).
- Mapa `headers_city.txt` (čtvrti jako bloky domů, hlavní třída, řeka s mostem, radnice), postavy starostka Ota, notářka, strážný, mostař, zeměměřička (znaky ç ñ ł ő ű). Z Brány Překladače vede severní cesta do města až po zkoušce Brány; příznak `city_of_headers_done`.
- Rozhodnuto bez zadavatele – ke kontrole: soubory projektu dává quest (záložky); vlastní přidávání nových souborů v editoru zatím není – přijde s CMake v Dílně Nástrojů.

## D-078 – M11 část 2: Sklady STL a výkonové testy · 2026-11-30 · přijato
- Výkonové testy questů `native` (DESIGN_ONBOARDING §14.3, PLAN M11): test `{perf: true, generator: "<C++>", factor: 5}`. Generátor (C++ s pevným semínkem) vyrobí velký vstup, referenční řešení questu přeložené **stejným kompilátorem na stejném počítači** dá očekávaný výstup a čas (lepší ze dvou běhů); limit = 5 × čas reference + 0,5 s. Test tak nezávisí na rychlosti počítače. Generátor i reference se překládají jen jednou (`CompilerBackend.cached_build`, mezipaměť podle obsahu).
- `tools/data/region12_content.py` (ve Stromu Znalostí „11“, ve hře region 12): různé kódy (unordered_set), nejčastější slovo (map), fronta (vector.erase(begin) → deque), součty úseků (prefixové součty), „kolik stojí nejvýš x“ (sort + upper_bound); zkouška: ceník se 100 000 položkami a dotazy (unordered_map + partial_sort). Kodex: složitost (Big-O), výběr kontejneru. Pomalé, ale správné řešení projde malé testy a neprojde výkonový – test to ověřuje.
- Mapa `warehouses.txt` (řady skladišť kolem dvora výdejny), postavy správkyně Mira, písař, výdejčí, účetní (znaky ğ ş ţ ŕ). Z Města Hlaviček vede východní cesta do Skladů po zkoušce města; příznak `stl_warehouses_done`.
- Rozhodnuto bez zadavatele – ke kontrole: faktor 5× a rezerva 0,5 s (stejný počítač, -O0) – dost volné pro šum, dost přísné, aby O(n²) na 10^5–2·10^5 prvků neprošlo.

## D-079 – M11 část 3: Kovárna Paměti, sanitizer a oprava výkonového questu · 2026-11-30 · přijato
- Questy `native` mohou mít `constraints.sanitize: true`: s g++ na Linuxu/macOS (ověřeno zkušebním překladem, výsledek v mezipaměti) se program přeloží s `-fsanitize=address,undefined`, LeakSanitizer je zapnutý a nález vrací kód 86 → test neprojde s českým vysvětlením (únik, use-after-free, double free, přetečení). Bez sanitizeru (Windows/MSVC, MinGW) se quest hodnotí jen testy výstupu a hráč dostane informační poznámku, že kontrola paměti neproběhla.
- `tools/data/region13_content.py` (ve Stromu Znalostí „12“, ve hře region 13): RAII, unique_ptr, shared_ptr/weak_ptr, pravidlo 0/3/5, move sémantika; zkouška: správa zdrojů bez úniku. Mapa `memory_forge.txt`, postavy ŧ ŋ đ ħ, cesta ze Skladů STL po jejich zkoušce.
- Oprava D-078 (CI selhalo na Linuxu i Windows): fronta v r12_q03 držela `int` a `vector::erase(begin())` je jen memmove, takže pomalé řešení prošlo výkonovým testem. Nově fronta jmen (`std::string`), 100 000 příchodů a 100 000 výdejů – pomalé řešení trvá desítky sekund, `deque` setiny.
- Rozhodnuto bez zadavatele – ke kontrole: sanitizer jen jako doplněk (na Windows se nevyžaduje), aby šlo hru dohrát na obou OS; akceptační „program bez úniků“ na Windows ověřují testy výstupu a omezení kódu.

## D-080 – M12 část 1: Soud Výjimek · 2026-11-30 · přijato
- `tools/data/region14_content.py` (ve Stromu Znalostí „13“, ve hře region 14), questy typu `native`: nezachycená výjimka z `std::stoi` ukončí program (zachyť `invalid_argument` i `out_of_range`), vlastní výjimka z `std::runtime_error`, `std::optional` místo výjimky (včetně pasti `stoi("4x") == 4` → kontrola počtu přečtených znaků), RAII při výjimce (počítadlo otevřených spisů), `noexcept` u přesunu (bez něj `std::vector` při růstu kopíruje – počítadlo kopií). Zkouška: soudní kniha, která nespadne na žádný vstup (překlepy, chybějící slova, obří i záporná čísla, prázdné řádky).
- Kodex `error_handling` (výjimky vs. optional, `std::expected` z C++23 jen zmínka, noexcept). Boss vyžaduje pojem `error_handling` (4 questy).
- Mapa `court.txt` (soudní budova na kopci, nádvoří se sloupy a lavicemi), postavy soudkyně Lex, zapisovatel, advokát, soudní sluha (znaky ĉ ĝ ĥ ĵ). Z Kovárny Paměti vede cesta po její zkoušce; příznak `court_done`.
- Rozhodnuto bez zadavatele – ke kontrole: `std::expected` jen v Kodexu (GCC 12+/MSVC 2022 ho mají, ale starší MinGW ne – hra nesmí vyžadovat C++23); výstupy questů nezávisí na strategii růstu vectoru (vypisuje se jen počet kopií, který je s noexcept vždy 0).

## D-081 – M12 část 2: Dílna Nástrojů (debugger, varování, CMake, unit testy) · 2026-11-30 · přijato
- `tools/data/region15_content.py` (ve Stromu Znalostí „14“, ve hře region 15): tajný kód zámku zjištěný v debuggeru (hodnota se nikde nevypisuje; pravidlo `matches` vyžaduje číselnou konstantu), pád na `std::out_of_range` (catch throw + bt), přetečení int (watch), překlad s `-Werror`/`/WX`, oprava CMakeLists.txt (chybějící .cpp, C++20), oprava kódu podle selhaných testů doctestu, psaní testů ověřené mutanty. Zkouška: rozbitý stroj na statistiku (oprava kódu, CMake se dvěma programy, testy mediánu, které odhalí medián bez řazení; vše s -Werror).
- Nové možnosti questů `native`: `constraints.werror`; pravidlo souboru `matches` (regex); `bundled` (soubory z `data/compiler/`, které hráč v editoru nevidí – doctest.h); test `sources` (které .cpp se překládají – projekt se dvěma programy); test `expect_contains`; test `mutant` ({soubor: chybná verze} – hráčovy testy musí selhat). Testy se překládají po skupinách podle `sources`/`mutant`.
- doctest 2.4.11 (MIT, jeden hlavičkový soubor) přibalen v `game/data/compiler/doctest.h`, uvedeno v CREDITS.md.
- Rozhodnuto bez zadavatele – ke kontrole: hra neověřuje, že hráč opravdu použil debugger (nejde to); úloha je postavená tak, že hodnotu zjistí debuggerem nebo dočasným výpisem. CMake se nespouští – CMakeLists.txt se kontroluje pravidly a hra překládá sama (CMake nemusí být nainstalovaný a na Windows by volil jiný kompilátor). Při exportu hry (M9) přidat do filtru exportu `data/compiler/doctest.h` (není to Godot resource).

## D-082 – M12 část 3: Akademie Moderního C++ · 2026-11-30 · přijato
- `tools/data/region16_content.py` (ve Stromu Znalostí „15“, ve hře region 16): constexpr a static_assert (starý kód se nepřeloží), structured bindings při průchodu mapou, `std::string_view` + `starts_with`, `std::span<const int>` + `std::ranges::max` místo dvou přetížení, `views::filter | views::transform` + `ranges::sort`, pokladna s `constexpr`, `ranges::count_if`, `ranges::max_element` s projekcí a rozbalením. Zkouška: refaktor kódu ve stylu C (char pole, new[]/delete[], #define, qsort, strcpy/strcmp, scanf/printf) na moderní C++ se stejným chováním.
- Úlohy „Uprav“ a zkouška: starý kód projde testy, pravidla souborů (`forbid`, `matches`) vyžadují moderní zápis – hráč vidí, že refaktor nemění chování. Boss vyžaduje pojem `ranges` (3 questy).
- Mapa `academy.txt` (alej, hlavní budova, věže kateder), postavy děkanka Moderna, docent, studentka, zkoušející (znaky ǎ ǐ ǒ ǔ); cesta z Dílny Nástrojů po její zkoušce; příznak `academy_done`.
- Rozhodnuto bez zadavatele – ke kontrole: ranges vyžadují GCC 10+/Clang 16+/MSVC 2019 16.10+ – stejné minimum jako `-std=c++20`, které hra už používá; `std::print`/`std::expected` (C++23) se ve hře nepoužívají.

## D-083 – M12 část 4: Finále 2 „Mistrovské dílo“ · 2026-11-30 · přijato
- `tools/data/region17_content.py` (ve Stromu Znalostí „finale2“, ve hře region 17, Síň Mistrů): dílo ve třech krocích, aby šel pojem `masterwork` zvládnout (3 questy): 1) předměty – abstraktní třída Predmet (čistě virtuální metody, virtuální destruktor), Zbran a Lektvar; main drží `vector<unique_ptr<Predmet>>`; 2) testy hotového inventáře ověřené dvěma mutanty; 3) celé dílo z kostry – správce inventáře podle zadání v main.cpp (příkazy, chybové stavy), Inventar s `vector<unique_ptr<Predmet>>`, unit testy (≥ 5 CHECK), CMakeLists.txt se dvěma programy, C++20, bez new/delete.
- Kontrola kvality díla: testy chování (vlastní sada, i skryté), doctest, `-Werror` (MSVC `/WX`), sanitizer, kde je, a pravidla souborů. Boss vyžaduje zvládnuté `unit_tests`, `smart_pointers`, `virtual`. Odměna: příznaky `masterwork_done`, `act2_done`.
- Titul „Arcimág C++“ už počítá `Knowledge.archmage()` (celý strom zvládnutý); pojmy, které questy nepokrývají třikrát, se dozvládají přes nástěnku výzev.
- Rozhodnuto bez zadavatele – ke kontrole: zadání díla je jedno pevné (správce inventáře), ne volba ze tří (DESIGN uvádí příklady) – jde automaticky a spravedlivě ověřit. Režim Mistra (generované výzvy se žebříčkem) jako další samostatná část.

## D-084 – M12 část 5: Režim Mistra · 2026-11-30 · přijato
- `MasterMode` (`game/scripts/systems/master_mode.gd`) a okno Tabule Mistrů (`MasterModeUI`) v Síni Mistrů (znak mapy `¶`, interakce `master`), odemčené příznakem `masterwork_done`. 8 algoritmických výzev v `game/data/master/challenges.json` (generuje `tools/data/master_content.py`, CI kontroluje shodu): prvočísla v intervalu (síto), nejdelší rostoucí úsek, závorky (zásobník), dvojice se součtem (hash), ostrovy (DFS), nejkratší cesta bludištěm (BFS), batoh (DP), nejdelší rostoucí podposloupnost (O(n log n)).
- Kolo výzvy: generátor (C++, semínko na stdin) a referenční řešení se přeloží hráčovým kompilátorem (`cached_build`), 4 skryté testy z různých semínek, očekávané výstupy spočítá reference na stejném počítači – každé kolo je jiné a nezávisí na rychlosti počítače. Pomalé řešení neprojde limitem 3 s.
- Body: 100 × obtížnost + až 100 za rychlost (klesá do 30 minut) − 10 za každý neúspěšný běh testů, nejméně polovina základu. Místní žebříček (5 nejlepších na výzvu) v `user://master_mode.json`; testy používají vlastní soubor, aby hráčův žebříček nesmazaly.
- Rozhodnuto bez zadavatele – ke kontrole: žebříček jen lokálně (DESIGN §14.5), bez jména hráče; výzvy jsou pevné šablony s generovanými vstupy, ne generované zadání.
- M12 tím splňuje §14.4 obsahem (CMake a více souborů, STL, třídy, RAII a move, výjimky/optional, chyby kompilátoru a debugger, unit testy, UB). Zjištěno: titul „Arcimág C++“ (celý strom zvládnutý) je zatím prakticky nedosažitelný – 27 pojmů má méně než 3 questy a nástěnka má jen 6 šablon výzev. Další krok: doplnit šablony výzev nástěnky tak, aby každý pojem šel zvládnout.

## D-085 – Titul „Arcimág C++“ dosažitelný: výzvy nástěnky pro všechny pojmy · 2026-11-30 · přijato
- Nástěnka měla 6 šablon výzev a 27 pojmů mělo méně než 3 questy – celý Strom Znalostí (a tím titul) nešel zvládnout. Přidáno 19 šablon (funkce, středníky, char, auto, static_cast, bloky a rozsah, Element, UB – neinicializovaná proměnná, enum class, do-while, výchozí parametry, přetěžování, namespace, iterátory, 2D pole, nullptr, zapouzdření, pravidlo 0/3/5 – hluboká kopie, přetěžování operátorů); výzvy se opakují a každá splněná se počítá.
- Pojmy 2. dějství doplněny přímo u questů, které je opravdu procvičují: `main_cout` (r10_q02), `compiler_errors` (r11_q04 – oprava chyby linkeru), `warnings` (r17_q01 – překlad s -Werror).
- Nový GUT test `test_knowledge_coverage.gd`: každý pojem má ≥ 3 questy nebo šablonu výzvy; každá šablona má funkční řešení a kostra neprojde.
- Rozhodnuto bez zadavatele – ke kontrole: výzvy na nástěnce jsou jen pro interpret (1. dějství); pojmy 2. dějství se zvládají questy.
- Oprava CI D-084: `master_content.py` padal ve „Windows setup check“ na výpisu „→“ do konzole cp1252 – výstup přepnut na UTF-8 jako u `build_maps.py`.

## D-086 – M9 část 1: velikost a rychlost textu dialogů · 2026-11-30 · přijato
- Dialogy s NPC mají velikost písma 22 nebo 33 px a rychlost okamžitě, 30 nebo 60 znaků za sekundu. Výchozí je stávající okamžité zobrazení. Nastavení se ukládá do `user://settings.json`.
- Odkrývání lze dokončit tlačítkem „Zobrazit celý text“, na něž při postupném zobrazení míří počáteční fokus. Dlouhé repliky lze posouvat. Tlačítka mají viditelný fokus a rozložení dialogu a menu se přizpůsobuje výchozímu oknu 1280×720.

## D-087 – M9: alternativní písmo, paleta syntaxe a kontrast · 2026-11-30 · přijato
- Nastavení vzhledu platí i pro otevřené UI. Čitelná varianta používá Atkinson Hyperlegible Mono Regular od Braille Institute s přiloženou licencí OFL. Písmo je monospace, aby v editoru drželo sloupce a odsazení. [Zdroj písma](https://github.com/googlefonts/atkinson-hyperlegible-next-mono/tree/154d50362016cc3e873eb21d242cd0772384c8f9).
- Paleta syntaxe rozlišuje klíčová slova a typy oranžovou a modrou. Kontrastní téma mění texturovaná pozadí na jednolité plochy, zesvětluje čísla řádků a mění pozadí a výběr editoru.

## D-088 – M9: ověřitelné exporty a titulky · 2026-11-30 · přijato
- Exporty Windows a Linux x86_64 používají oficiální release šablony Godotu 4.7.2 a release GDExtension z CI. `tools/export_desktop.py` kontroluje výstupní binárku, PCK a nativní knihovnu. Testovací soubory a nástroje nejsou součástí balíku.
- Lokalizační CSV jsou importované jako Keep File, protože je `Loc` čte přímo. Filter zahrnuje neimportovaná data, především mapy, projekty úkolů s `doctest.h` a mistrovské výzvy.
- V hlavním menu je O hře. Ke složkám exportu se přikládají licence CodeMage, písma, Godotu a godot-cpp a oznámení o třetích stranách v enginu. [Licenční podklady Godotu](https://github.com/godotengine/godot/tree/ed1daf0bf).
- Headless režim nepřehrává zvuk. Tím se odstraní ukončovací hlášky přehrávače při krátkých kontrolních bězích.

## D-089 – M9: přemapování hlavních kláves a gamepad · 2026-11-30 · přijato
- Ovládání v hlavním menu a pauze mění první klávesu aktivních akcí. Nastavení je v `user://settings.json` a lze ho vrátit k výchozímu. Alternativní klávesy a mapování gamepadu zůstávají. Rozhraní upozorní na konflikt a Escape zůstává pro zavírání.
- HUD a prolog zobrazují aktuální klávesu. Tlačítka páček gamepadu otevírají inventář a Strom Znalostí. Start ovládá pauzu a zavírání běžných herních oken. Fyzický gamepad čeká na ruční ověření.

## D-090 – M9: vizuální rozlišení bossů a hudba lokací · 2026-11-30 · přijato
- První boss si ponechává vzhled Strážce. Ostatních osm bossů prvního dějství dostává vlastní animovaný sprite odvozený od námětu souboje, generovaný v původním pixelovém stylu hry.
- Hory a síň rady mají vlastní hudební smyčku. Kovárna Paměti a Dílna Nástrojů sdílejí motiv dílny. Všechny smyčky jsou generované stávajícím nástrojem projektu.

## D-091 – M9: přidávání souborů v nativním editoru · 2026-11-30 · přijato
- Editor druhého dějství dovoluje v projektu přidat soubory `.cpp`, `.h` a `.hpp`. Používá se stávající formát projektu. Zadání vyžaduje jedinečný název použitelný na Windows i Linuxu a chrání názvy souborů dodávaných zadáním.

## D-092 – M9: odemčení Velkého rituálu ve Smyčkových horách · 2026-11-30 · přijato
- Podle návrhu §4 odemyká Velký rituál vedlejší úkol v Regionu 3. Strážce jej nabídne po dokončení úkolu s `do-while`. Odměna nastaví existující `grand_ritual` a úkol není podmínkou souboje s Golemem.

## D-093 – M9: minimapa a přehled regionů · 2026-11-30 · přijato
- Minimapa a mapa okolí vycházejí z mřížky aktuální scény. Zobrazují hráče a brány. Přehled regionů čte pořadí a názvy ze Stromu Znalostí a zvýrazňuje aktuální region. Prolog zůstává bez mapy.
- Akce mapy používá stávající `M` a směrovou šipku nahoru na gamepadu a je součástí přemapování kláves. Signál změny ovládání přijímá přímo běžící HUD, aby připojení zaniklo společně se scénou.

## D-094 – M9: kód helmy při zásahu kouzlem bosse · 2026-11-30 · přijato
- Kód `onSpellIncoming` se volá u zásahu zranitelného hráče. Z upraveného `Spell&` se použije poškození, které podléhá stávajícímu stropu výbavy. Identita cíle a úspěch zásahu zůstávají součástí logiky projektilu a hackování. Brnění a štít se počítají po helmě.

## D-095 – M9: soupravy regionální výbavy · 2026-11-30 · přijato
- U kořisti a odměn se do uložené hry přidává region původu. Po nasazení alespoň dvou předmětů stejného původu dostává každý z nich s vlastním kódem +2 povolené příkazy. Hůlka může tvořit soupravu, její limity grimoáru se řídí kvalitou.
- Po změně vybavení se limity přepočítají. Kód přes snížený limit zůstane uložený a znovu se aktivuje po obnovení soupravy nebo úpravě kódu. Předměty ze starších savů nemají známý původ.

## D-096 – M9: krokování vykonaného kódu · 2026-11-30 · přijato
- Editor od Regionu 3 nabízí záznam zkušebního běhu interpretu. Ukazuje příští vykonaný příkaz a historii zachycených hodnot před jeho vykonáním. Záznam přeskakuje nevykonané větve, respektuje existující strop kroků i délky záznamu a neposílá akce do hry.
- Stávající panel historie proměnných používá původní záznam beze značek příkazů. Kód druhého dějství používá vlastní kompilátor a jeho ladění.

## D-097 – M9: kontejnery z rozsahu · 2026-11-30 · přijato
- Knihovní implementace `std::set`, `std::map` i jejich varianty `unordered` přijímá rozsah `[first, last)` z iterátorů cpplite nebo ukazatelů na prvky shodného typu. Existující `insert` řeší duplicity a uspořádání.
- Podporovanou podmnožinu popisuje Kodex. Obecné členské šablony a automatické převody mezi různými typy prvků v rozsahu tímto nejsou přidány.

## D-098 – M9: rozložení okna úkolu při 1280 × 720 · 2026-11-30 · přijato
- Okno úkolu přizpůsobuje oba rozměry dostupnému prostoru u všech typů úloh. Panel výsledků zachovává poměr prostoru a editor nezobrazuje prázdný panel diagnostiky.

## D-099 – M9: konce hudebních smyček a měření arény · 2026-11-30 · přijato
- Každá hudební stopa má na začátku a konci 12ms náběh nebo doběh, aby na hranici smyčky nevznikl skok mezi vzorky.
- Spuštění balíků po úpravách ověřuje přiloženou release knihovnu a čtení zabalených dat. Vyhodnocení poslechem je součástí ručního playtestu.
- Měření zatížení používá vykreslené snímky v aréně Lavinového Golema se stejným nastavením jako předchozí měření, tentokrát při opakovaném sesílání. Výsledek platí pro místní hardware.

## D-100 – M9: familiárové v Citadele Tříd · 2026-11-30 · přijato
- Od fáze 7 je přístupný `Familiar` s virtuálním `update(World&)`. `World.summon` přebírá jediný objekt z `new` v jednom seslání. Třída může používat vlastní pole a metody. Kompilátorem sestavený program a simulovaná paměť zůstávají u pomocníka, i když hráč zdroj kouzla mezitím změní. Vestavěná základní třída se nepočítá do limitu příkazů ani do požadovaných konstrukcí úkolu.
- Hráč má jednoho aktivního pomocníka s animovaným spritem sovy. Další přivolání ho nahradí. Pomocník zůstává poblíž místa přivolání a během 15 s má 60 aktualizací po 0,25 s herního času. Každá má limit 2 000 kroků. Při uplynutí času, nahrazení nebo opuštění scény se spustí destruktor. Běhová chyba pomocníka ukončí a uvolní paměť jeho interpretu.
- Vyvolání stojí 10 many plus běžná cena kroků seslání. Akce pomocníka mají stejné ceny jako akce hráče. Čas aktualizací řídí hra, `wait()` v nich tedy vyvolá diagnostiku. Exportovaný C++ grimoár přebírá vlastnictví pomocí `std::unique_ptr` a vypíše přivolání do konzole.

## D-101 – M9: přenosné balíčky pro veřejný playtest · 2026-11-30 · přijato
- GitHub Releases distribuuje ZIP pro Windows a TAR.GZ pro Linux x86-64 včetně přibaleného Godotu, interpretu a dat hry. Linuxový archiv zachovává právo spuštění.
- Verze v0.1.0-playtest je označena jako předběžná. Pro spuštění a první dějství stačí rozbalit archiv. Ve druhém dějství Brána Překladače provede hráče volbou samostatného kompilátoru C++20.

## D-102 – Opravy z veřejného playtestu · 2026-12-01 · přijato
- Přechod bránou se provede až po zpracování vstupu. Autosave přechodu zapisuje cílovou scénu a polohu. Hranice hratelných dlaždic jsou fyzicky uzavřené a neplatné pozice ze starších savů použijí bezpečný start mapy.
- Myš míří na vodorovnou rovinu hráče. Pohyb vpřed a `me.facing()` používají plynulý směr kurzoru, projektily drží původní výšku. Kód kouzel s vlastním vektorem zachová zadaný směr. Kamera má nastavení vzdálenosti a výšky pohledu.
- Kouzla přijímají tlačítka myši jako další vazby. Ada má sbalitelný svitek a aktivní questy jsou samostatné rozbalovací svitky pod sebou. Při otevření oken se svitky schovají.

## D-103 – Grafická instalace a aktualizace playtestu · 2026-12-01 · přijato

- Windows používá WinForms s volbou umístění a volitelným zástupcem na ploše. Windows instaluje ověřený WinLibs GCC do instalační složky a přidá ho do PATH procesu hry. Linux používá Zenity a nabídku aplikací, kompilátor případně zajistí správce balíčků. Oba instalátory ověřují skutečný překlad C++20.
- Spouštěč při startu ověří hash balíčku podle manifestu z GitHubu, připraví novou verzi v instalační složce a poté přepne aktivní verzi. Při výpadku stažení spouští dostupnou verzi. Uložené pozice zůstávají v uživatelském adresáři Godotu.

## D-104 – Myš ovládá kameru za postavou · 2026-12-01 · přijato

- Relativní pohyb myši otáčí kamerou a mění její sklon. Kamera zůstává za postavou, W jde dopředu ve směru pohledu a `me.facing()` vrací vodorovný směr kamery. Výchozí sklon a vzdálenost se nastavují v nastavení.
- Kurzor se uvolní při otevření okna nebo podržení Ctrl, aby bylo možné kliknout na svitky. Po vstupu z gamepadu animace znovu sleduje směr pohybu.

## D-105 – Pevný sklon pohledu, grafické předvolby a animace svitků · 2026-12-01 · přijato

- Myš mění jen azimut a kamera zapisuje transformaci a informace pro shader nejvýše jednou za snímek. Sklon se mění v nastavení.
- Výchozí předvolba Vyvážená kreslí 3D v měřítku 0,85 bez MSAA a bez záře. Výkon používá měřítko 0,65 a vypíná také dynamické stíny. Vysoká používá plné rozlišení, 4× MSAA, stíny a záři. Rozhraní má stále nativní rozlišení.
- Svitek Ady a aktivní questy používají stejnou animaci maskovaného pergamenu s pohyblivým válečkem. Sousední svitky se posouvají podle odkryté výšky.

## D-106 – Odstup nápovědy od svitku Ady · 2026-12-01 · přijato

- V prologu je nápověda výš a může využít větší šířku, aby se vešly přemapované klávesy. Výška popisku se přizpůsobí po zalomení textu.

## D-107 – Rozložení podle velikosti okna · 2026-12-01 · přijato

- Hlavní menu mění měřítko podle obou rozměrů okna. V úzkém okně se nastavení a vstupní test skládají pod hlavní tlačítka. Delší obsah je posuvný.
- Tlačítko svitku Ady leží pod skutečnou výškou nápovědy. Dlouhý pergamen se posouvá ve vyhrazeném prostoru. Spodní ukazatele a sloty se v úzkém okně zmenší, aby se vešly vedle sebe.

## D-108 – Velikost kódu a rozložení grimoáru · 2026-12-01 · přijato

- Grimoár ukládá vlastní volbu 22, 33, 44 nebo 55 px, výchozí hodnota 33 px. Dlouhé řádky se zobrazují zalomené. Okno se mění s viewportem, úzké zobrazení přepíná mezi kódem a API. Pauza zpřístupňuje nastavení i v malém okně pomocí posuvného obsahu.
- Q a R nejsou klávesové akce kamery. Starší vazby kamery se ignorují. Myš a směrová tlačítka ovladače kamerou dál otáčejí.

## D-109 – Druhé kolo oprav čitelnosti a prologu · 2026-12-01 · přijato

- Tab je pevná klávesová vazba grimoáru. Při vstupu do lekce se grimoár neotevře automaticky. Vstup z ovladače zůstává dostupný.
- Základní síla střely má stávající limit 50. Suchý běh grimoáru zobrazí zprávu, pokud zadaná síla překročí tento limit. Úroveň se zobrazuje pod manou.
- Dialog je větší a leží nad sloty kouzel. Svitky aktivních úkolů nemají posuvník a využívají dostupný prostor. Ve skládačce jsou očíslované řádky sestavené funkce.

## D-110 – Statistiky odkudkoli a přehled elementů · 2026-12-01 · přijato

- Každá dosažená úroveň nad první odemkne jeden přímý bod. Hráč ho přidělí tlačítkem ve Statistikách. Body jsou aditivní vůči existujícímu C++ buildu, dodržují stropy a ukládají se. Starší pozice mají k přidělení body za dosažené úrovně. Rozpočet C++ buildu používá stávající pravidla.
- Herní API v grimoáru uvádí účinky Arcane, Fire, Ice, Lightning a Earth. Explosion API nepodporuje.

## D-111 – Navigace aktivních úkolů · 2026-12-01 · přijato

- Obě mapy používají stejnou trasu přes průchozí políčka bez diagonálního procházení stěn. Cíle se určují podle stavu úkolu, NPC, místa boje a dostupných bran. U úkolu vedeného pouze v deníku se trasa nevykresluje.
- Velká mapa ukazuje všechny trasy nebo vybraný úkol. Minimapě předá výběr a bez výběru ukáže nejvýše jednu trasu. Najetím na trasu se zobrazí úkol a cíl. Terén se vytváří jednou pro daný pohled.

## D-112 – Společná nabídka postavy a vzhled výstroje · 2026-12-01 · přijato

- I otevře vybavení a inventář, P nebo tlačítko Statistiky otevře druhou kartu stejného okna. Náhled postavy je společný oběma kartám. Přepnutí karty zachová rozepsaný kód.
- Výstroj se skládá ze spritů vygenerovaných pro slot a kvalitu předmětu. Herní postava, náhled a portrét sdílejí výslednou podobu. Vrstvy se složí při změně výstroje, animace používá složené snímky. Nasazení a sundání přes nabídku se uloží do autosavu.

## D-113 – Přitahovaná kořist a střežené truhly · 2026-12-01 · přijato

- Porážka běžné nestvůry ponechá její XP na zemi a provede jeden stávající seedovaný hod na výstroj. Zdroje běžný, veterán a elita mají šanci 8, 18 a 35 procent a lepší zdroje poskytují vyšší vzácnost. Bossové nechávají XP a vlastní truhlu. Cvičný panák odměny nemá.
- Přitažení začne do 2,6 m, pokud cestu neblokuje překážka. Odměna se přidá při doletu k postavě. Kořist je v aktuální scéně. Nasbírané předměty používají stávající uložení.
- Róby a hůlky losují jeden ze čtyř stylů pro každou ze šesti vzácností. Podoba se ukládá s předmětem. Les, hory a bažina mají po jedné nové truhle, která se otevře po poražení stráží z okolí. Otevření těchto truhel se ukládá.

## D-114 – Samostatná příručka mága · 2026-12-01 · přijato

- Příručka má pět záložek a je dostupná z pauzy a přes přemapovatelnou akci s výchozí klávesou B. Pokud starší nastavení B už používá, příručka vybere volnou alternativu F1–F3. Otevření pozastaví hru.
- Podrobné účinky elementů jsou na kartě Elementy. Grimoár poskytuje příruční seznam funkcí herního API a odkaz na příručku. Kodex pojmů C++ zůstává v deníku.
- Obrázky výbavy vycházejí ze stejných spritů jako vzhled postavy. Signatury v příručce používají stejná data jako editor výbavy. Česko-anglický obsah generuje `tools/data/guide_content.py`.

## D-115 – Zlato, prodej výstroje a noční oblasti · 2026-12-01 · přijato

- Zlato za úkoly zůstává součástí nastavených odměn. Do stejné přitahované kořisti jako XP přibývají 2, 5 nebo 9 zlatých podle typu nestvůry. Bossové dávají 12 + trojnásobek čísla regionu. Cvičné panáky se z odměn vylučují.
- Obchodník ve Vesnici Proměnných nabízí neobvyklou výstroj a obchodník s bylinami v Bažině Polí vzácnou. Nabídka je dostupná volbou v rozhovoru. Úspěšný nákup odečte zlato, vloží předmět do inventáře a uloží stav.
- Bažina Polí a Propast Ukazatelů používají stálou noc se studeným směrovým světlem a teplými pochodněmi. Příručka popisuje měnu, obchod i noční oblasti.

## D-116 – Síla střely, cena many a automatický export · 2026-12-01 · přijato

- Základní síla střely od běžné po mýtickou hůlku má limity 25, 35, 50, 65, 80 a 100. Počáteční limit pokrývá referenční střelu pro úkol Tři panáci. Násobky typu kouzla a Magie se uplatňují až na herní účinek.
- Překročení zjištěné suchým během zablokuje uložení a ukáže požadovanou sílu i limit. Při seslání se ověřuje aktuální hůlka a skutečné větve programu. Zamítnuté kouzlo nespotřebuje manu. Samostatné akce již vyvolaného pomocníka používají aktuální strop.
- Cena střely zůstává 2 + síla, k ceně akcí se přičte 1 za každých započatých 100 kroků. Náhled ukazuje odhad a dostupnou manu. Při uložení se přepisuje export grimoáru do C++ stejnou cestou jako při ručním exportu.

## D-117 – Mřížka brašny a samostatný editor výstroje · 2026-12-01 · přijato

- V inventáři je vlevo postava se sloty po obou stranách a vpravo mřížka předmětů. Počet sloupců vychází z dostupné šířky. Barva okraje ukazuje vzácnost a zvýraznění označuje vybraný předmět.
- Atlas ilustrací generuje `tools/art/characters.py` ze stejné palety a podle stejných variant jako výstroj na postavě. Stejný atlas používá příručka. Popisek při najetí ukazuje limity kódu či hůlky a původ, pokud ho předmět má.
- F2 otevírá editor předmětu pod kurzorem. Vybraný předmět lze otevřít i tlačítkem Kódovat. Esc z editoru vrátí brašnu. Hůlky nadále odkazují na kouzla v grimoáru. Uložení kódu výstroje se zapisuje i do autosavu.

## D-118 – Procenta bosse, nabíjený útok a oživení · 2026-12-01 · přijato

- Typový štít Strážce propustí 20 % zásahu, nejméně jeden bod u kladného poškození. Rozbité kouzlo štít dočasně vypne. Lišta ve všech arénách ukazuje procenta HP a stav omráčení. Zásah se číselně vypisuje do HUDu.
- U Strážce má Tlak a Přesná rána jednorázově zvolený směr, Obr zůstává naváděný. Dvojitý náboj se nabíjí 2,4 s s animovanými prstenci a pak vypálí přímou střelu. Hack nabízí dva dělitele a 14 sekund před úpravou obtížností. Obě větve musí přestat přidávat poškození. Výchozí chování střel ostatních bossů zachovává navádění.
- Smrt pozastaví hru a nabídne obnovu aktuální oblasti od příchozího bodu s plným HP a manou. Obnoví se stav souboje, dosavadní postup postavy zůstane. Brány a přeskočení prologu ukládají po příchodu. Ruční pozice jsou oddělené od autosavu.

## D-119 – Strážce Typů: omráčení jen odrazem, návod k souboji · 2026-12-01 · přijato
- Na přání zadavatele: rozbité kouzlo Strážce (poškození 0, běhová chyba, minutí) se jen zruší – hráče nezraní, ale Typový štít drží. Omráčí ho jen odraz: kouzla Strážce mají druhý parametr `Target& strazce` a editovatelný řádek `s.target = t;`. Odražené kouzlo se vrátí, ubere Strážci svou sílu mimo štít a omráčí ho na 3,5 s. Ostatní bossové se chovají jako dřív (omráčení po rozbitém kouzle).
- Dvojitý náboj: přetížený náboj (víc než 40) se neodrazí – odraz chce dvě úpravy (cíl + jeden dělitel). Zneškodnění obou dělitelů ho jen zruší.
- Nové: `BossSpellDef.meta.reflectable` (druhý argument = id sesílatele), výsledek hacku `reflected`, `Boss.on_spell_reflected`, `Balance.boss.type_guardian.stun_only_on_reflect`, `Boss.hold` (boss nesesílá). Simulace vyvážení počítá odhad poškození odrazem 25.
- Návod „Jak porazit Strážce Typů“ se ukáže při prvním příchodu do arény (příznak `guardian_guide_seen`), Strážce do zavření čeká. Stejný text je v Příručce, dialogu starosty, zadání zkoušky a nápovědách hacku.
- Rozhodnuto bez zadavatele – ke kontrole: odraz dává plné poškození kouzla (Tlak 33, Obr 25, Přesná rána 18, náboj 40); omráčení 3,5 s jako dřív.

## D-120 – Vlastní hudba jen lokálně · 2026-12-01 · přijato
- Zadavatel připravil hudbu (smyčky pro oblasti a bossovskou skladbu). `Audio.music_stream()` nejdřív hledá `res://assets/music_local/<stopa>.ogg|.mp3|.wav` (village, forest, mountains, council, workshop, boss), jinak hraje vestavěnou hudbu z `assets/audio`.
- Složka `game/assets/music_local/` je v `.gitignore` – soubory, které nemají být v repu, hrají jen na zadavatelově PC.

## D-121 – Velké oblasti (open world) · 2026-12-01 · přijato
- Na přání zadavatele („aspoň 10× větší, jako open world“): 15 velkých oblastí (Vesnice až Akademie) má teď plochu ≈ 10× větší – 128 × 96 políček (Vesnice 141 × 102), napříč asi 32 s chůze. Prolog, arény bossů, Jádro a Síň Mistrů (interiéry) zůstaly.
- Ručně navržené jádro oblasti zůstává vlevo nahoře na stejných souřadnicích – portály, postavy, úkoly, uložené pozice i testy platí dál. Kolem něj `tools/maps/build_maps.py` (`expand_all`) vygeneruje divočinu podle biomu (louka, les, bažina, hory, skály): souvislé lesy a louky ze šumu, jezera, okrajový val a body zájmu – tábory (bedna, stráž), ruiny (železná bedna, kostlivci), svatyně (krystaly, zlatá bedna, strážce), jezero s mostkem, mýtina se studnou, statky. Z pravého a dolního okraje jádra vedou průchody a cesty ke všem bodům zájmu; vše důležité je dosažitelné ze startu (kontrola v generátoru i v testu `test_open_world.gd`). Ve Vesnici jsou v divočině jen slizové a brouci.
- Výkon: stromy, keře a kameny se kreslí dávkově (MultiMesh po blocích 24 × 24) místo tisíců samostatných uzlů; kolize vody jsou v mapě podle buňky (most ji odstraní bez procházení všech kolizí). Načtení oblasti v testu 0,25–0,6 s, ve světě ~300–450 uzlů.
- Oprava: Citadela Tříd a Město Hlaviček měly výplň „g“ = skřet – místo trávy se v nich objevilo 243, resp. 731 skřetů. Výplň je teď tráva.
- Rozhodnuto bez zadavatele – ke kontrole: velikost 3,2× v každém směru (plocha ≈ 10×), nepřátelé ~1 smečka na 520 políček divočiny; jádro zůstává v rohu (žádná změna souřadnic). Další krok podle hraní: víc ručně navrženého obsahu v divočině (vedlejší úkoly, tábory s bossy, výzvy).


## D-122 – Elementy, svitky, Strom dovedností, reakce, jmenovky NPC · 2026-12-01 · přijato
- Na přání zadavatele: 9 elementů (`enum class Element { Arcane, Fire, Ice, Lightning, Earth, Poison, Wind, Light, Shadow }` v cpplite i exportu grimoáru). Hráč začíná s Ohněm a Ledem, Arkánu umí vždy. Kouzlo s neznámým elementem se nesešle (`element_locked`, hláška s radou), v doplňování kódu je zámek 🔒.
- Odemykání: Svitek elementu (bedna 30 %, nestvůra 2 %, boss vždy; dá další element v pořadí Elementální brány) nebo uzel Elementální brány (Blesk úr. 3, Země 4, Jed 6, Vítr 7, Světlo 9, Stín 10). Svitek vědění = +1 bod dovedností. Bojový úkol, který element učí (r1_q07 Blesk), ho dá hráči při převzetí.
- Strom dovedností (klávesa N, `SkillTreeUI`, data `tools/data/skills_content.py` → `data/skills/skill_tree.json`, autoload `Skills`): 2 body za úroveň (oddělené od bodů statistik), 11 větví, 43 uzlů – mj. Hořící zem, Výbuch, Peklo, Zmrazení, Roztříštění, Ledová nova, Přetížení, Bouře, Otřes, Rozsedlina, Kamenná kůže, Jedový mrak, Tornádo, Svatozář, Pijavice many, Kritický zásah, Mixování elementů, Velká syntéza.
- Mixování: s uzlem Mixování elementů zásah elementem označí cíl na 4 s; zásah jiným elementem spustí jednu ze 16 reakcí (Pára, Plazma, Magma, Supravodič, Vánice, Bouře, Zatmění, Černý oheň…) – násobič poškození a výbuch / hořící či jedová oblast / omráčení / šíření / řetěz.
- Vzhled: střely mají barvu elementu (stopa, světlo), zásah hráčova kouzla dělá záblesk, rázovou vlnu a jiskry, blesk kreslí klikatý výboj, oblasti (oheň, jed, bažina) mají disk, stoupající částice a světlo, nad nepřítelem plovoucí texty (reakce, krit, zmrazení).
- Jmenovky nad NPC (Pekař, Kovář, Učitel magie…) podle jmen z dialogů.
- Rozhodnuto bez zadavatele – ke kontrole: startovní elementy Oheň + Led; čísla (šance svitků, násobiče reakcí 1,4–2,2×, úrovně uzlů); staré uložené hry dostanou elementy, jejichž uzel brány má úroveň ≤ jejich úrovni; učitel v Regionu 1 dá Blesk kvůli úkolu r1_q07. Vzhled kouzel ověřen jen testy (headless), ne očima.

## D-123 – Hudba oblastí v repu · 2026-12-01 · přijato
- Na přání zadavatele jsou smyčky pro oblasti v `game/assets/music/` (village, forest, mountains, council, workshop) a hrají i z čistého klonu a z vydané hry. Uvedeno v CREDITS.md.
- Pořadí v `Audio.music_stream()`: `assets/music_local/` (jen PC) → `assets/music/` (repo) → vestavěná `music_<stopa>.wav`.
- Bossovská skladba zůstává jen lokálně. `assets/music_local/*` je navíc vyloučené z exportu, aby se do vydání nedostala.

## D-124 – Epičtí bossové, nová monstra, útoky a nabíjený útok · 2026-12-01 · přijato
- Na přání zadavatele (reference: kamenný golem, obrněný válečník, přízrak – jen jako styl, žádné kopie): nový renderer `tools/art/sculpt.py`. Postava = části (mnohoúhelníky, končetiny, elipsy) s materiálovou rampou z palety; renderer odhadne objem, nasvítí zleva shora, dělí kámen na desky (fazety se spárami), kreslí vnitřní obrysy, svítící prvky rozsvítí okolí. Jen barvy palety (kontrola v build_all).
- 9 bossů znovu (`tools/art/bosses.py`, 128 × 128 místo 96 / 64 / 48): Strážce Typů (kamenný kolos, runové jádro, žíly), Dvouhlavý Vlk, Lavinový Golem (led, krystaly, rampouchy), Archivář (kápě, svitek, létající knihy), Hydra (tři zahnuté krky), Stín Dangling (přízrak s chapadly a řetězy), Rytíř Dědičnosti (rohatá helmice, štít s erbem dědičnosti, runový meč), Generický Mág (hůl s krystalem, obíhající runy), Undefined Behavior (brouk-monstrum s glitchem). Animace: idle 4, move 4, attack 6 (nápřah → úder s obloukem a aurou), hit 2, death 8 (rozpad s jiskrami), nová **charge** 4 (aura, energie se stahuje).
- Monstra znovu (`tools/art/monsters.py`): sliz, modrý sliz, bug, vlk, golem – 5snímkový útok a 6snímková smrt. Humanoidní nepřátelé (kostlivec, skřet, bandita) mají sprity postav beze změny.
- Útok monster v kódu: nápřah (0,26–0,62 s podle druhu, nepřítel zčervená, na zemi varovný pruh), pak výpad, sek (svítící srpek) a zvuk švihu. Poškození jen když je hráč pořád v dosahu ×1,5 – útoku se dá uhnout; zásah během nápřahu ho přeruší.
- Nabíjený útok bosse: animace charge, stoupající hučení, varovný pruh ke hráči, částice se stahují do bosse, světlo sílí, boss se třese a kamera se chvěje čím dál víc; výstřel = úder, zvuk exploze, rázová vlna, záblesk a otřes kamery. Nové zvuky `sfx_swing`, `sfx_charge`, `sfx_boom`, otřes kamery `FollowCamera.shake`.
- Rozhodnuto bez zadavatele – ke kontrole: měřítka bossů v arénách (1,0–1,3) a kamera v aréně posunutá o 0,6 m výš, aby byl velký boss celý v záběru; nabíjený útok zatím má jen Strážce (Dvojitý náboj) – ostatním bossům jsem nové nabíjené útoky nepřidával, protože by se změnila jejich hackovací mechanika. Vzhled ověřen snímky přes xvfb (`game/tools/d124_shots.gd`), ne hraním.

## D-125 – Playtest výuky, výkon velkých map a boss hudba · 2026-12-02 · přijato

- Chyby ukazují odkaz na řádek, stručnou diagnózu a konkrétní krok. Výsledky úkolů používají stejné vysvětlení. Výpis nativního kompilátoru může otevřít správný soubor a řádek. Editor s chybou vyhradí prostor pod kódem pro diagnostiku a HUD ustoupí.
- Kolize terénu zachovávají tvary a masky. Jednotlivé tvary jsou přidány přímo ke statickému tělesu a kvádry stejné velikosti sdílejí zdroj. Trsy trávy používají dávky po prostorových blocích. Minimapa a velká mapa sdílejí texturu stejného terénu.
- Správce potvrdil veřejné šíření dodané boss skladby. V repozitáři a exportu je úplná stopa v Ogg Vorbis. Veřejné hudební soubory mají očištěná metadata. Místní náhrady zůstávají mimo export.

## D-126 – Výstroj a táborový bestiář · 2026-12-02 · přijato

- Zatměná a Žhavá rozšiřují šest vzácností rób a hůlek na 36 vzhledů pro každý typ. S ostatními druhy je ve hře 102 odlišných ikon. Nové vrstvy jsou vidět při nasazení. Starší pozice zachovávají indexy svých stylů.
- Dvanáct témat přidává 96 animovaných variant osmi stávajících rodin, celkem 104 běžných nepřátel včetně původních podob. Varianty mají názvy, vlastní kresbu, jiné slabiny či odolnosti a odstupňované odměny. Typ rodiny zůstává stejný pro questy a útoky.
- Ve dvanácti venkovních částech vznikly vždy dva tábory. Čtyři varianty hlídají každou z 24 truhel, jejichž otevření se ukládá. Cesty a počet stráží ověřuje test generovaných map.

## D-127 – Čitelnost bojových událostí a editoru · přijato

- Po porážce se zobrazí až tři poslední různé události ze scény. Záznam obsahuje ztracené HP (včetně zdroje, když je známý), pohlcené nebo zeslabené kouzlo a nedostatek many. Oživení zachová současný návrat ke vstupu do oblasti.
- Režim Výkon zachovává zvuk, animaci, varovný pás a tlakovou vlnu útoku. Světlo a částice nabíjení využijí vyšší režimy. Ladění a pravidla hackování jsou stejná.
- Když je dostupné srozumitelné vysvětlení, společný editor zobrazí originální diagnostiku na vyžádání. U chyby zůstane řádek, postup a odkaz do Kodexu.

## D-128 – Bojové vlastnosti hůlek · přijato

- Žhavá přidává 15 % k poškození střel od poloviny limitu síly a při rychlém sesílání přidává 0,25 s ke stávající obnově slotu. Korunní používá existující styl a dá stejný bonus první střele prvního kouzla do sekundy po úskoku. Zatměná vrací nejvýš 4 many za první zraňující zásah v poslední čtvrtině dostřelu, maximálně do ceny daného kouzla.
- Strop zadané síly a základní cena many platí dál. Efekty se rozhodují při úspěšném seslání střeleckého kouzla, stav tepla ani okno po úskoku se neukládají. Popisky jsou v inventáři.

## D-129 – Krokování konkrétního testu už od prvního regionu · přijato

- Ve funkcích s viditelnými testy poskytne výsledek odkaz na krokování právě tohoto vstupu. Editor znovu přeloží aktuální kód a lépe popíše rozdíl mezi výsledkem a očekáváním. Skryté případy neprozrazují vstupy a krokování nepodporují.

## D-130 – Taktiky táborových nepřátel a trofej z jádra · přijato

- Změněny táborové varianty. Vlk zamkne směr výpadu podle nedávného úskoku, kostlivec při úderu na 2 s sesílá ochranu na nejvíc zraněného souseda. Golem při nápřahu dostává 1,5× poškození z přímého kouzla a při dorážce může pustit vzácnou Runovou hůlku.
- Za každou variantu golema hra povolí jednu sebranou trofej podle uloženého příznaku. Příručka popisuje barvy varování a přesný způsob získání hůlky.

## D-131 – Rituál a poplašný zvon v táborech · přijato

- Jeden tábor v každé z dvanácti oblastí dostal krátkou výpočetní hádanku. Dovolí více kódových řešení a vyžaduje i porážku stráží. V druhém táboře se po kontaktu se zvonem objeví dva další strážci.
- Souřadnice truhel a uložené příznaky jejich otevření zůstávají stabilní. Původní tábory s běžnou střeženou truhlou nemají další úkol.

## D-132 – Střelnice v grimoáru · přijato

- Střelnice zkouší dvě verze stejného slotu v izolovaném běhu, kreslí směr střel a měří přímé zásahy, základní poškození a cenu many. Terč se nehýbe. Výsledek respektuje strop síly a dostupné sloty. Živý svět ani uložený slot se při zkoušce nemění.

## D-133 – Pára, vítr a vodivost · přijato

- Pára z reakce Ohně a Ledu vytvoří na 3,5 s viditelný oblak. Zakrývá výhled mimo krátkou vzdálenost na běžného nepřítele. Vítr oblak odstrčí a pevná překážka ho zastaví. Pára a močál namočí nepřátele zhruba na 3 s.
- Blesk ze zasaženého promočeného prvního cíle přeskočí dál a ztrácí méně síly. Režim Výkon ponechává čitelné objemy oblastí a vynechává světla a stoupající částice.

## D-134 – Dobrovolné elementární runy v nočních ruinách · přijato

- V prvních venkovních ruinách Bažiny reaguje runový kámen na Led a v Propasti noční runa na Světlo. Interakce poradí element, skutečný zásah změní scénu, přidá Runovou hůlku a zapíše objev do uložené hry. Místa se nevážou na postup hlavního příběhu.

## D-135 – Krystal při odrazu a události programovatelné výstroje · přijato

- Dvojitý náboj má vedle směrového varování viditelné praskliny. Po oslabení a odrazu dopadne na krystal Strážcova štítu. Omráčení i poškození zůstává stejné jako při odrazu, krystal se obnoví se štítem.
- Stávající enum Event prstenu má teď napojeny všechny deklarované události. Hit se volá i při plném pohlcení aktivním štítem. Zanořené akce se nemohou vracet do stejného aktivního slotu. Limity kroků a platby many zůstávají.

## D-136 – Lov Stříbrného vlka · přijato

- Jednorázová dobrovolná zakázka z vesnické nástěnky. Tři lesní stopy se odkrývají postupně a aktualizují minimapu i trasu velké mapy. Odměna 35 zl. se uloží už při porážce vlka vedle běžné kořisti.

## D-137 – Zajatci a doprovod ve venkovních táborech · přijato

- Ve střídavých regionech jsou tábory se zajatcem a doprovodem. Zajatec dá po osvobození klíč k truhle. Doprovod musí dovést oba kupce živé na cestu, selhání lze zopakovat. Kouzlo štítu v blízkosti podpoří oba kupce a běžné efekty na útočníky fungují nadále.
- Po aktivaci průchod trvá několik sekund. Dokončení odmění přežití obou kupců bez ohledu na počet poražených přepadových útočníků. Původní stráže tábora musí padnout před spuštěním doprovodu.

## D-138 – Výsledek podmínky v krokování · přijato

- Interpret zaznamená výsledek vyhodnocení podmínky if, while, for a do/while, pokud se pořizuje záznam pro debugger. Výraz se hodnotí jednou a zachovává vedlejší účinky. Události se zobrazí jako samostatný krok s vysvětlením a hodnotami proměnných.

## D-139 – Adin golem a průchody v nočních ruinách · přijato

- Dobrovolná výuková postava ukáže úpravu čísla, doplnění podmínky a samostatnou funkci. Přípustná jsou různá řešení se stejným správným chováním. Tři lokální nápovědy jsou na vyžádání bez run. Po odevzdání golem předvede pohyb, štít či střelbu podle výsledků úlohy.
- Led v Bažině zamrazí přechod a Světlo v Propasti jej odhalí. Se stavem runy se ukládá i oddělené vyzvednutí schránky. Starší objev se nepřevádí, protože obě funkce poprvé vyjdou společně.

## D-140 – Programovatelná obnova many při zachycení zásahu · přijato

- Herní API má Event::ShieldBlock a Mage::recoverMana(int). Akce je ve hře dostupná pouze z prstenu a jen když aktivní štít skutečně pohltil poškození. Maximálně obnoví 4 many za 2 s na hráče. Dva prsteny se nesčítají a nelze překročit maximum many.
- Exportovaná hlavička popisuje volání výpisem. Nová funkce patří hernímu API, samotná syntaxe C++ ani běžný režim interpretu se nemění.

## D-141 – Rozložení střelnice · přijato

- Nastavení má širší popisky a srovnání kreslí vodorovné dráhy střel. Cíle, zásahy a rozdíly v elementech zůstávají viditelné při 1280 × 720.

## D-142 – Střelnice v malém okně · přijato

- Okno střelnice zmenšuje panel podle skutečného volného místa a svého minimálního obsahu. Obě srovnání, ovládací prvky a tlačítko návratu jsou při 640 × 480 viditelné.

## D-143 – Čitelná a ovladatelná mapa, hradby a úklid efektů · přijato

- Nabídky úkolů se vyznačují u NPC podle dostupnosti a úvodních dialogů. Kliknutí přepíná navigaci. Mapa okolí se přibližuje k ukazateli a při tažení se drží v hranicích zobrazené oblasti.
- Hradby Vesnice Proměnných obepínají západní břeh. Východní brána a portály mají průchod pro hráče a samostatnou kolizi pro běžné nepřátele. Po porážce se skryje lišta bosse a jednorázové částice zmizí i při zastavení herního času.

## D-144 – Čitelnější nastavení kláves · 2026-12-03 · přijato
D-144 zvětšuje popisky, tlačítka a stavový text Ovládání. Dialog má omezenou šířku, posuvný seznam a tlačítka viditelná i při 640 × 480.

## D-145 – Soukromá vydání a místní sestavení · nahrazeno D-260 (vydání jsou veřejná, sestavuje se dál místně)
Vydání patří do stejného soukromého repozitáře jako zdroj. Spouštěč využívá přihlášení GitHub CLI, případně instalátor použije archiv a manifest stažený uživatelem.

## D-146 – Vesnice před zkouškou a divočina po ní
Stav úkolu Strážce Typů vybírá podobu téže scény. Zápis uložené pozice zůstává stejný. Lesní portál je na východě a jižní a východní brány vedou pěšky ven. U bossovy truhly jiskry animuje tween, který pokračuje i při pauze.

## D-147 – Víko truhly, kořist na zemi a údaje slotu
Víko má uzavřenou geometrii a vlastní pant. Předměty mají identifikátor ve stavu uložené hry a zpráva o získání přijde až po sebrání. Sloty zobrazují čas z uložené hry a u starých souborů používají čas jejich poslední úpravy.

## D-148 – Velikosti textu a ovládání v pauze
Editor, grimoár a dialogy mají stejnou sadu voleb a samostatná nastavení. Ovládání se v pauze zobrazuje v pravé části stejného okna, na úzkém displeji pod hlavními tlačítky.

## D-149 – Porouchané věci jako dobrovolné lekce · přijato
- Rozbitá logika je nejdřív vidět ve světě. Zvon na tržišti ve Vesnici bije pořád dokola (`while (true)`). Kouzelnému mostu přes potok v Lese chybí prkno (cyklus začíná na 1) a zavírá zkratku. Strážný golem na mýtině jiskří po poutnících, protože má obrácenou podmínku.
- Oprava se otevře ve stejném editoru jako Adin golem (`open_function`): viditelné i skryté testy, tři stupně nápovědy, přípustná jsou různá řešení. Zvon a most chtějí cykly (fáze 3), golem podmínky (fáze 2); dřív hra jen řekne, kde se to hráč naučí.
- Odměny: zvon 30 zl. + 20 XP, most zkratka + 25 zl. + 2 rudy, golem rukavice + 20 XP. Stav se ukládá příznakem `broken:<scéna>:<druh>`. Data: `tools/data/onboarding_content.py` → `data/tutorial/broken_things.json`.

## D-150 – Runa nabíjení a dokonalý úskok · přijato
- Při nabíjeném útoku boss vyryje do země obří runu (kruhy, pentagram, znaky), která se během nabíjení dokresluje a otáčí; drží se i v režimu Výkon. Výstřel nebo omráčení ji rozplyne.
- Dobře načasovaný úskok (během úskoku a 0,12 s po něm) nechá nabitý útok minout: „Úskok!“, hláška bosse „Dokonalý úskok“. Běžná kouzla bosse se úskokem nevyhýbají jinak než pohybem.

## D-151 – Zvuk a tvar každé reakce · přijato
- Každá z 16 reakcí má vlastní zvuk z osmi rodin (pára, výboj, magma, mráz, jed, hrom, záře, prázdnota) a tvar efektu (oblak, blesk z nebe, sloup, ledové hroty, rázová vlna, bubliny, paprsky, vír). Data v `skills_content.py` (`sound`, `shape`), zvuky `sfx_rx_*.wav` generuje `tools/art/audio.py`.

## D-152 – Noc: světluška a prozrazující světlo · přijato
- V nočních oblastech (Bažina, Propast) tma skrývá – nestvůry tě zahlédnou na 70 % běžné vzdálenosti. Svítící kouzlo (Oheň, Blesk, Světlo) tě na 3 s prozradí (dohled ×1,8); při prvním výskytu hra vysvětlí proč.
- Světluška putuje od nory k hnízdu na druhém konci oblasti a nechává stopy, které se rozsvítí, když jimi proletí, a hasnou zhruba za 20 s. Stopy jsou vidět jen do ~12 m, takže je opravdu musíš sledovat. Hnízdo dá jednou Svitek vědění a 20 zl.
- Rozhodnuto bez zadavatele – ke kontrole: koeficienty tmy (0,7) a světla (1,8), délka stopy (celá oblast).

## D-153 – Ruiny: zamrzlý přepad zvedne ochoz se starým návodem · přijato
- V ruinách Bažiny po zamrazení přepadu (runa Ledem, D-134) voda odteče jinudy a ze zatopené jámy vystoupá kamenný ochoz. Na pultíku leží starý návod lovců Hydry: radí rozbíjet kouzla hlav a v souboji s Hydrou dává omráčené Hydře +25 % poškození (+15 XP při prvním čtení).

## D-154 – Prsten na přesný zásah · přijato
- `Event::PreciseHit` (index 8, za `ShieldBlock`) dostanou prsteny, když kouzlo hráče trefí slabinu nepřítele; nejvýš 4× za sekundu. Interpret, export hlavičky, `Equipment.RingEvent` a příručka jsou sladěné. Mění se enum v cpplite → po CI je třeba stáhnout novou GDExtension (`tools/fetch_gdextension.ps1`).
- Ostatní body seznamu (1–6, 8, 11, 13, 15–18, 20) už pokrývají D-125 až D-142.

## D-155 – Minilekce před novým pojmem · přijato
- Když úkol přináší pojem, který hráč v minilekci ještě neviděl, kniha úkolu nejdřív ukáže lekci: zadavatel úkolu pojem vysvětlí ve 2–3 větách, v živém příkladu si hráč změní číslo a hned vidí výsledek (běží v interpretu), pak odpoví na jednu rychlou otázku s vysvětlením. Lekci jde přeskočit; každý pojem se ukáže jen jednou (`lesson:<pojem>`) a jeho Kodex se odemkne zdarma.
- 25 lekcí pro pojmy regionů 1–8 (`tools/data/lessons_content.py` → `data/tutorial/lessons.json`); aliasy (`compound_ops` → výrazy apod.). Lekce se neukazují u boje, hacku a projektů 2. dějství.

## D-156 – První nápověda ukáže, kde hledat · přijato
- 1. nápověda (dál zdarma) místo pouhého „Kodex: …“ zvýrazní řádek, kde se startovní kód liší od řešení, a připomene zásadu pojmu z lekce; odkaz do Kodexu zůstane v závorce. 2. a 3. stupeň (princip, vzorový řádek) se nemění.

## D-157 – Lehčí 1. region a zlatá okénka · přijato
- „Těžší prut“ (if) nahradil úkol „Dva stejné pruty“ (průměr, závorky) a „Zámek studny“ chce jen porovnání `hloubka >= 3` (&& se učí v Lese, r2_q04). Podmínky tak poprvé přicházejí až v Lese Podmínek.
- Nový opakovací úkol r1_q09 „Večer na trhu“ u strážného (proměnná + výraz + zbytek) před bossem; je v požadavcích hlavního úkolu.
- Úkoly psaní a opravy v 1. regionu mají `guided_template` – hráč píše jen do zlatých okének jako v prologu, zbytek funkce je zamčený. Jen ve fázi 1 a jen pro čerstvě otevřený úkol.
- Rozhodnuto bez zadavatele – ke kontrole: náhrada if/&& úkolů v 1. regionu a nový úkol u strážného.

## D-158 – Scénka výsledku ve světě · přijato
- Úkoly 1. a 2. regionu mají `showcase`: výsledky testů ukážou větu, co kód udělal (obchodník napíše cenu, bochníky, vozy, strážný u brány…), i při chybě (s vtipným důsledkem). Po odevzdání vyskočí scénka nad zadavatelem ve světě se zvukem a jiskrami.

## D-159 – Lidská rada po neúspěchu · přijato
- K neúspěšným testům se přidá „častá chyba“ pojmu z lekce a hláška zadavatele (kovář, obchodník, pekař…). Po druhém neúspěšném běhu nabídne kniha „Ukaž mi, co se stalo“ – krokování prvního neúspěšného viditelného testu.

## D-160 – Odznaky stylu · přijato
- Po odevzdání úkolu se ukáže řádek s hvězdami a odznaky: bez nápovědy, na první pokus, nejkratší řešení.

## D-161 – Kódový souboj s učitelem · přijato
- Na nástěnce je tlačítko souboje: náhodná výzva ze známých pojmů s limitem 60 s (odpočet v titulku). Splnění v limitu dá +25 zl., po limitu jde výzvu dokončit bez bonusu.

## D-162 – Opakování na nástěnce · přijato
- Výzva, jejíž pojmy hráč nepoužil aspoň 6 dokončených úloh, je označená „Opakování ×2“ a dá 30 XP a 15 zl. místo 15 XP.

## D-163 – Kniha mých kouzel · přijato
- Každé funkční uložené kouzlo se zapíše pod svým jménem do deníku (záložka Moje kouzla) a jde vrátit do libovolného slotu. Ukládá se v savu (`spellbook`).

## D-164 – Skok na mezerníku · přijato
- Na přání zadavatele: mezerník = skok (akce `jump`, jde přemapovat). Výška ≈ 1,3 m, ve vzduchu ≈ 0,7 s, skočit jde jen ze země; při odrazu a dopadu se postavička zmáčkne, při dopadu zvíří prach.
- Kouzla bosse letí nízko nad zemí (0,6 m); když je hráč ve vzduchu výš než 0,45 m, proletí pod ním („Přeskočeno!“, výsledek `jumped`) – platí i pro nabitý útok. Výpad nestvůry ve chvíli úderu skákajícího hráče mine. Zdi a voda mají kolize vysoké 2 m, takže je skokem nejde obejít.
- Rozhodnuto bez zadavatele – ke kontrole: výška a délka skoku, to, že skok přeskočí i nabitý útok.

## D-165 – Mixování elementů funguje od začátku · přijato
- Hlášení zadavatele: mixování nefunguje. Příčiny: (1) reakce vyžadovaly uzel „Mixování elementů“ (úroveň 3, 2 body), o kterém hráč nevěděl; (2) příklad v příručce používal `wait(0.3)`, které je ve fázi 1 za svitkem („Svitek ještě nemáš“).
- Oprava: reakce fungují od začátku (hráč začíná s Ohněm a Ledem). Uzel v Alchymii se jmenuje „Zesílené mixování“ a reakce zesílí o 20 %. Příklad v příručce = dvě střely v jednom kouzle bez `wait` (nebo dvě kouzla ve slotech rychle po sobě). Při první reakci hra vysvětlí, co se stalo.
- Test: kouzlo se dvěma střelami (Led, Oheň) ve fázi 1 opravdu spustí reakci.

## D-166 – Přečíslování rozhodnutí Claude po souběžné práci · přijato · rozhodnuto bez zadavatele – ke kontrole
- ChatGPT a Claude pracovali souběžně a oba použili čísla D-143 až D-148. Čísla ChatGPT zůstávají, rozhodnutí Claude jsou posunutá o 6: dřívější D-143–D-159 jsou teď D-149–D-165 (v dokumentaci i komentářích kódu, skripty snímků `game/tools/d149_shots.gd` a `d155_shots.gd`).
- Názvy už pushnutých commitů (a4da35a, 57e095a, ecc2598, 6a45488) uvádějí stará čísla; historie se kvůli tomu nepřepisuje.
- Nové rozhodnutí si před přidáním ověří poslední číslo v `main`.

## D-167 – Víc velikostí písma a dokončení ovládání v pauze · přijato
- Velikosti písma editoru, grimoáru a dialogů: 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 33, 36, 38, 44, 50, 55, 64, 72 a 80 px. Všechny dřívější hodnoty zůstávají, takže uložená nastavení platí dál.
- Pauza zvýrazní otevřenou sekci (Nastavení / Ovládání). Nastavení na širokém displeji začíná nahoře, takže tlačítko Pokračovat zůstane vidět.
- Tlačítka kláves jsou širší (250 px), aby se vešel celý název, například „Mezerník“.

## D-168 – Postup učení, úplná příručka a volba obtížnosti · přijato · rozhodnuto bez zadavatele – ke kontrole
- Strom Znalostí má záložku „Postup a co umím“ (`LearningProgress`). Ukazuje fáze jazyka 1–8 jako Odemčeno/Zamčeno, region, kde se věc učí, jestli tam hráč už byl, a bosse, který ji odemkne. Pod tím je každý ze 17 regionů: hotové úkoly, každý pojem se stavem, rozpracované úkoly, boss, co chce znát a co odemkne. Postup je ve Stromu Znalostí, protože tam hráč už pojmy po regionech hledá.
- Příručka má nové kapitoly Ovládání, Úkoly a učení, Svět a průzkum a Pokročilé a 2. dějství. Postup a Kouzlení mají nové oddíly (fáze jazyka, regiony a bossové, typy kouzel, sloty, hůlky, svitky API, ceny akcí, hackování). Text se rozrostl z asi 25 000 na 54 000 znaků. Úplnost hlídá test podle dat hry: regiony, události prstenů, vzácnosti, obtížnosti, typy kouzel, vstupní funkce výbavy, svitky API a klávesy všech akcí. Příklady kódu v příručce se musí přeložit.
- Tři režimy obtížnosti existovaly, ale nešly zvolit. Nastavení má teď řádek Obtížnost s popisem režimu v tooltipu.

## D-169 – Programování výbavy v příručce, hlášky o zamčených věcech a návody ve Stromu dovedností · přijato
- Příručka má kapitolu Programování výbavy (13 oddílů). Popisuje, kdy hra kterou funkci volá, limity podle vzácnosti, parametry, co umí `me` a od které fáze, typy Damage, Spell, Vec2, Element a Event a příklad pro každý kus výbavy. U prstenu vysvětluje i manu: `me.recoverMana` funguje jen při `Event::ShieldBlock`, nejvýš 4 many za 2 s. Následují časté chyby. Všechny příklady musí projít překladem.
- Editor kouzel a výbavy (`CodePanel.check_elements`) hlásí element, který hráč ještě neumí, jako chybu. Hláška řekne, že ho nemá odemčený, a ukáže uzel Elementální brány, úroveň, cenu a volné body. Kouzlo s ním nejde uložit.
- Hlášky `scroll_locked` a `feature_locked.*` říkají konkrétně, co hráč ještě neumí, ve které fázi a regionu se to naučí, jestli tam už byl a kterého bosse musí porazit (`EditorHelp._locked`, `LearningProgress.unlock_text`). Změna je jen v GDScriptu, knihovnu cpplite nebylo potřeba přestavět.
- Strom dovedností: nekoupené uzly jsou šedé, koupené mají barvu větve a ★. Uzel, který jde hned koupit, má +. Výrazně je vidět počet bodů k utracení. U každého ze 43 uzlů je „Jak to použít“ s příkladem kódu (`tools/data/skills_content.py`, USAGE). Tlačítko se jmenuje Koupit / Koupeno.


## D-170 – Mapy dovedností a učebního postupu
Dovednosti kreslí hrany podle požadavků v datech. Přehled učebního postupu propojuje 17 regionů a pod mapou zobrazuje stav úkolů, pojmů, bosse a jazyka pro vybraný region. Obě mapy používají společné přibližování kolem kurzoru a posun pravým nebo prostředním tlačítkem.

## D-171 – Průchod světem, arénové portály a obelisky
Generátor umístí jednosměrně čitelné vstupy ze západu a výstupy na východě a zapíše místa příchodu do travel.json. Zpáteční brána funguje. Povrch mapy končí viditelným srázem a pevnou kolizí. Hradby mají neprůhledný materiál bez výřezu kamery. Fialový portál vede do samostatné arény, výhra vrací hráče a odkládá odměnu k portálu. Obelisk je třeba aktivovat na místě, aby přes něj šlo cestovat.

## D-172 – Terénní řetězce a povrchy prostředí

V každém hlavním regionu jsou tři dvoukrokové řetězce s rozdílnými stanovišti. Polohy i definice generuje tools/data/field_quests.py nad hotovými mapami. Questy používají běžný deník, navigaci, editor a odměny. Opravená překážka zanikne jako kolize a její stav obnoví načtení uložené hry. Zámek střežené truhly se otevře až po porážce místních stráží.

Brány, budovy a předměty používají povrchy ze stávajícího atlasu podle druhu modelu. Hradby mají kamenné řady v geometrii ze všech stran. Modely sdružené v MultiMesh používají stejný materiál jako samostatné instance.

## D-173 – Terénních úkolů je 20 na mapu, lov a předměty za řetězce · přijato · rozhodnuto bez zadavatele – ke kontrole
- Navazuje na D-172 od ChatGPT a plní zadání „na každé mapě jich je požehnaně“: každá ze 17 map má 8 zadavatelů s řetězci 2–3 kroků, celkem 20 úkolů na mapu a 340 celkem. Prvních 102 úkolů z D-172 má stejná ID, místa i druh kroku, takže uložené hry platí dál.
- Nový druh kroku Lov (`hunt`): u praporu se objeví 2–5 nestvůr regionu a po poslední se úkol hlásí k odevzdání. Mezi opravami přibyl převrácený vůz (`cart`).
- Cvičení vybírá banka `tools/data/field_bank.py` (36 úloh, každá s referenčním řešením v Pythonu a dvěma chybnými variantami). Testy se počítají z referenčního řešení. V jednom regionu se cvičení neopakuje a obtížnost odpovídá fázi jazyka, kterou hráč v regionu má (regiony 1–2 nejvýš podmínky, od regionu 3 cykly).
- Odměny: každý krok dá XP a zlato, bedna i poslední krok řetězce předmět. Vzácnost roste s regionem (neobvyklý, vzácný, epický, legendární, mýtický). Deník ukazuje i druh a vzácnost předmětu.
- Nová místa drží odstup aspoň 5 políček od postav a objektů z mapy. Žádná oprava neuzavře cestu k jinému zadavateli ani cíli (kontroluje generátor i test).

## D-174 – Uložené hry pod jedním tlačítkem v hlavním menu · přijato
- Hlavní menu už neukazuje všechny sloty pod sebou. Zůstalo Pokračovat (automatické uložení) a nové tlačítko Uložené hry otevře vpravo seznam: automatické uložení a sloty 1–3. Každá karta ukazuje region a úroveň, vpravo datum a čas uložení a tlačítko Načíst. Prázdný nebo poškozený slot je ztlumený a nejde načíst.
- `GameState.save_slot_info()` / `save_file_info()` vrací údaje o pozici. U starých pozic bez času se použije čas úpravy souboru (UTC).

## D-175 – Rozepsaná kouzla v grimoáru a export při uložení · přijato
- Grimoár si pamatuje rozepsaný kód a jméno každého slotu (`GameState.spell_drafts`). Přepnutí slotu, zavření grimoáru ani uložení a načtení hry je nesmaže. Rozepsaná verze zmizí jen po Uložit nebo po tlačítku Vrátit uložené. Informační řádek ukazuje, že je slot rozepsaný a neuložený. V prologu se rozepsané verze neřeší, tam platí zamčená šablona.
- Uložit exportovalo .cpp už od 1. 12., ale samostatné tlačítko Export do .cpp budilo dojem, že je potřeba ho mačkat zvlášť. Tlačítko je odstraněné, a na zadavatelovu žádost i krátce zkoušené tlačítko Složka .cpp. Hláška po uložení říká, že kouzla jsou v grimoar.cpp.

## D-176 – Epický vzhled, animace a zvuky kouzel · přijato · rozhodnuto bez zadavatele – ke kontrole
- Střela má tvar podle elementu (`scripts/combat/spell_look.gd`): arkána rotující runový prstenec, oheň plameny a jiskry, led rotující krystal a mráz, blesk praskající výboje, země rotující balvan a prach, jed bubliny a kapky, vítr dvě kroužící koule, světlo hvězdná záře, stín temné jádro a kouř. Výstřel má záblesk u hůlky a zásah má vlastní efekt elementu (ohnivý sloup, ledové střepy, blesk, prachový otřes, cákanec jedu, vír, světelný sloup, imploze stínu).
- Sesílání: pod mágem se vykreslí magický kruh, vyletí sloup jisker a rázová vlna, hůlka blikne. Kruh roste s typem kouzla (reflex, rituál, velký rituál, prastaré). Velký rituál a prastaré kouzlo zatřesou kamerou.
- Zvuky (`tools/art/audio.py`): 3 zvuky sesílání (reflex, rituál, prastaré) a pro 9 elementů zvuk výstřelu a zásahu. Vrstvený švih, úder a textura elementu prochází měkkým zkreslením (tanh), aby zněly drsněji. Stejný zvuk se nepřehraje častěji než jednou za 70 ms, aby kouzlo v cyklu nevrstvilo desítky stejných zvuků.
- Částice používají běžné míchání barev. Aditivní jsou jen jiskry blesku a světla, protože herní bloom aditivní barvy přepaloval do bílé. Pixelový sprite střely zůstal jen u blesku a větru.

## D-177 – Přístupnost a orientace po hráčském průchodu

Deník používá dostupný rozměr obrazovky. Strom dovedností se otevře u vybraného nebo nejbližšího dostupného uzlu. Mapa odlišuje hlavní úkol modře a pojmenovává brány, minimapa vede k dalšímu kroku. Po předání mapy lesní hlídka nabídne skrýš přímo v terénu a bedna vyplatí odměnu na místě. ID úkolů zůstávají stabilní.

První střela Strážce je po potvrzení nácviku bezpečná pro hráče a dá se odrazit. Vysvětlení dvojitého náboje se objeví při jeho prvním nabíjení. Kovárna Překladače ukazuje zjištěný stav kompilátoru a jediný místní postup při jeho absenci. Vstupy dostaly orientační modely a kamera se obrací do oblasti. Záblesky a otřesy mají samostatné nastavení.

## D-178 – Terénní zkoušky s demonstrací výsledku

Lesní hlídka po skrýši nabídne runu s podmínkou, která zastaví vlka a pustí cestujícího. Horská zkouška naváže na opravu cesty a cyklem aktivuje tři runy. Demonstrace po úspěšném běhu ukáže výsledek ve světě. U horské runy zmizí i kolize překážky a stav se obnoví z uloženého questu.

Hotové runy otevřou porovnání krátkého příkladu s uloženým kouzlem na střelnici. Střelnice ukazuje i čas seslání. Bossova rada po pádu vychází z výsledků střel v daném pokusu. Opravený most používá animovaná hlídka i při další návštěvě.

## D-179 – Lesní kompozice, vzdálená krajina a bojové signály

U západního vstupu do lesa, hlídky a zkušební runy nahradila část vysokých stromů nízká vegetace. Runa má kamenný prostor pro animaci. Polohy dosavadních lesních questů zůstaly zachované a generátor je reprodukuje. Venkovní mapy mají za hranicí nehratelnou krajinu bez kolizí a navigace. Les, skalnaté regiony, bažina a města používají různé profily scenérie. Nové vstupní modely odlišují městskou arkádu, horskou mohylu a komín Kovárny. Věže, hradby a brány mají výraznější patu a rámy.

Pergamen zachovává ozdobný rám a tlumí kresbu pod textem. Strom dovedností má širší uzly s ikonami. V aréně je zřetelný směr střely, dosah hacku a okraj nebezpečného pruhu při nabíjení. Výzva používá přemapovanou klávesu.

## D-180 – Příchod branou, osady a podloubí · přijato · rozhodnuto bez zadavatele – ke kontrole
- Dokončení rozpracované práce ChatGPT (převzal Claude). Při průchodu branou mezi regiony se hráč objeví na cestě uvnitř mapy, 2–4 políčka od brány (`travel.json` → `arrivals`), a kamera se otočí a předsadí do nové oblasti (`GameState.pending_gate_arrival`, `FollowCamera.snap_to_target(lead)`). Při načtení uložené hry se kamera neotáčí.
- Orientační model stojí u vstupů na obou okrajích mapy. Brány do arén se za regionální bránu nepočítají.
- `build_maps.py` přidal úpravu osad (`paint_settlement`), podloubí ve Městě Funkcí (nový znak U+E197 `city_arcade`, blokuje průchod) a zídky v horách. Brána Překladače a Kovárna Paměti mají tlumenější odstín země (`GridWorld.ground_tint`). Upraveno osvětlení lesa a Brány Překladače. Nová postava posla (`npc_messenger`) ve Městě Funkcí. Nový tvar domů, kovárny a krčmy.
- Kvůli změněné mapě Jádra se znovu vygenerovaly pozice 14 terénních questů v Jádru (`field_quests.py`). Ostatní regiony se nezměnily.


## D-181 – Grafické vylepšení po průchodu hrou · přijato · rozhodnuto bez zadavatele – ke kontrole
- Zadavatel schválil všechny navržené body. Konkrétní podobu jsem zvolil sám.
- **Průhled:**
  - Okraj kruhu kolem hráče je plynulý (Bayerův dither 4×4).
  - Druhý průhled patří cíli „[E]“, jinak nejbližšímu NPC do 7 m.
  - Globální uniformy `focus_screen`, `focus_depth` a `focus_strength`.
- **Barvy:**
  - `LightGrade` stáhne ambient o 55 %, slunce o 60 % a mlhu o 35 % k neutrální barvě stejného jasu.
  - Sytost 1,05 místo 1,15.
  - Glow běží od střední kvality.
  - Pochodně v tmavých regionech svítí 1,7 místo 2,6 a mají žlutější barvu.
  - Prkna mají neutrálnější hnědou (#8a6f57).
- **Okraje map:**
  - Krajina za hranicí navazuje skoro v úrovni hrací plochy, používá toon materiál a barvu terénu a má blízký pás drobných objektů.
  - Temné regiony (Propast, Jádro, Radní síň) se propadají do tmy s krystaly.
- **Jmenovky:**
  - Plně viditelné do 6,5 m, skryté od 9,5 m.
  - Značka „!“ nebo „?“ je vidět z dálky.
- **NPC:** otočí se k hráči do 3,5 m (strana nebo směr podle kamery).
- **Částice:**
  - Styl podle mapy.
  - Na výkonové grafice vypnuté, kromě prachu po dopadu.
- **HUD:**
  - Ikony elementů (atlas rozšířen o jed, vítr, světlo, stín, arkánu a zámek).
  - Element slotu = první střela ze suchého běhu (`analysis.element`).
- **Aréna Hydry:** diagonální prkna nahrazena lesní půdou.

## D-182 – Přepínatelný pohled z první osoby

Přepínání V je přemapovatelné a pohled lze vybrat i v nastavení. Kamera první osoby sdílí natočení se třetí osobou, má samostatný svislý úhel a ukládané svislé FOV 50–95° s výchozí hodnotou 72°. Pohled může hráč ovládat myší a v první osobě i pravou páčkou. Hráčův sprite se v první osobě skryje a shader stěn nepoužívá průhled z třetí osoby.

Ruce vykresluje pixelová vrstva pod HUD. Dlouhé hole mají šest siluet hlavice podle stylu a krystaly podle vzácnosti. Dřík se kreslí za předloktí a prsty, spodní část míří od rukávu. Rukávy, rukavice a prsteny se aktualizují při změně výbavy. Signál úspěšného seslání animuje zdvih hole podle skutečné doby přípravy. Vodorovná simulace a C++ API zůstávají stejné. Značka míření ukazuje projekci jejich bojové roviny.

## D-183 – Ruční odchod z první arény a skákání na bedny

Vítězství nad Strážcem Typů zpřístupní truhlu, bonusovou kořist a označený portál k vesnici. Truhla drží stálou souřadnici kvůli ukládání a portálem lze přijít zpět do vyčištěné arény pro zbývající kořist. Uložené hry ze starších vydání mohou získat původní odměnu ve vesnici.

Bedny a sudy mají nízký fyzický kolizní tvar podle modelu a zůstávají překážkou pro plánování trasy. Hráč na jejich horní plochu doskočí běžným skokem.

## D-184 – Vlastní názvy uložených pozic

Před ručním uložením lze přidat název, potvrdit Enterem nebo uložení zrušit. Stávající název je při přepsání předvyplněný. Volitelné pole `save_name` v JSON má nejvýše 48 znaků. Starší pozice, bezejmenné sloty i automatické uložení používají původní zobrazení.

## D-185 – Jazyk průchodu a první výuková větev Pythonu

Hra sdílí svět, souboje i systém odměn. Jazyk je metadatový údaj uložené pozice. Starším pozicím zůstává C++ a pokračování vybírá nejnovější automatickou pozici mezi dvěma soubory.

Python se interpretuje uvnitř hry. Používá funkce, odsazení, větvení, cykly, rekurzi, seznamy a slovníky, skutečné dělení `/` a dělení dolů `//`. Podmnožina nemá importy, souborový systém ani spouštění procesů. Kvůli hernímu rozpočtu má omezené délky, hloubku volání, počet kroků a číselný rozsah, i když běžný Python pracuje s celými čísly bez tohoto pevného limitu. Herní objekty nabízí přes uzavřenou tabulku povolených metod.

Existující C++ kapitoly se nemění. Pythonové přepisy úloh, prologu a kouzel bossů generují `tools/data/python_quests.py`, `python_prologue.py`, `python_boss_spells.py` a `python_field_lessons.py`. Pro Python se z hlavních povinných řetězců vyřadí zatím nepřevedená cvičení a pozdní regiony mají vlastní přípravné a závěrečné Python zkoušky. Režim je označený jako zkušební do portu zbytku vedlejších úloh, Kodexu a Režimu Mistra.

## D-186 – Samostatná výuková osnova Pythonu v celé kampani

Výběr jazyka používá stejnou hru a mapy. Pythonové úkoly nahrazují témata vázaná na kompilátor, ruční správu paměti a standardní knihovnu C++ tématy Pythonu, která hra skutečně spouští. Používají vlastní vstup a výstup, výjimky, slovníky, sdílené seznamy a hraniční testy. Úlohy na psaní testů spouštějí hráčovy assert proti správné a záměrně rozbité implementaci. Pythonový pomocník má update(owl, world, state) a volitelný on_finish(state). Stav patří konkrétnímu vyvolání.

Oba režimy mají vlastní Kodex, minilekce, příručku, nástěnku a místní žebříček Mistra. Pythonový interpret je výuková podmnožina, pracuje v paměti a nepouští systémové příkazy, importy ani soubory. Nové podoby úkolů generuje python_quests.py s python_campaign.py. Osnovu, dialogy, příručku, opravy a Mistra generují python_curriculum.py, python_dialogue.py, python_world.py a python_master.py. U starých Pythonových pozic se dokončené úkoly zachovají. Editor u rozepsaného C++ úkolu nabídne novou Pythonovou šablonu.

## D-187 – Rozepsané úkoly a orientace při hraní

Návrhy kampaně a terénních úloh se ukládají do existujících dat úkolů a do automatické pozice zvoleného výukového jazyka. Deník použije stávající navigaci. U Strážce Typů je přesná úprava samostatná nápověda a otevřený štít je vidět u ukazatele zdraví.

Generátor terénních úkolů označí pro každý region existující opravu s průchodnými sousedními políčky pro hlídku. Stav questu určuje otevřený průchod i po návratu. Orientační body u vstupů a nástupu jsou dekorace bez nové kolize.

## D-188 – Čitelnost HUDu, navigace v terénu a značení útoků

Přehled kláves je dostupný na štítku Zkratky i po úvodní nápovědě. Kontextová bojová nápověda má přednost. Hlavní cíl se zalamuje do dvou řádků a názvy destinací zůstávají u bran. Regionální siluety, lampy a vstupní objekty používají stávající geometrii map a průchody. Odraz střely používá signál při otočení k bossovi. Obrys nabíjeného útoku vyznačuje stávající trajektorii.

## D-189 – Testy nepoužívají hráčovo nastavení · přijato · rozhodnuto bez zadavatele – ke kontrole
Při běhu GUT (`gut_cmdln` v argumentech) `Settings` nečte ani nezapisuje `user://settings.json`, ale `user://settings_gut.json`, který se na začátku smaže. Testy tak běží z výchozích hodnot nezávisle na tom, jak má hráč hru nastavenou (pohled z první osoby, FOV, velikosti písma, klávesy), a nemůžou hráči nastavení přepsat.

## D-190 – Cinematic příchodu bossů a hudba bossů · přijato · rozhodnuto bez zadavatele – ke kontrole
- Zadavatel chtěl:
  - průlet kamerou, krutou animaci příchodu bosse (např. vyleze ze země) a přechod do zvoleného pohledu (1. i 3. osoba);
  - vlastní hudbu pro každého bosse ve středověkém, hrdinském a epickém stylu podle předlohy od Gemini;
  - podle uvážení i předělat hudbu ve hře.
- **Časová osa cinematicu:**
  - 0–3 s průlet,
  - 3,25 s příchod,
  - 4,55 s řev a titulek,
  - od 6 s přechod 1,35 s do pohledu hráče.
  - Cíl přechodu je aktuální transformace a FOV herní kamery, takže funguje pro 1. i 3. osobu bez zvláštních větví.
- **Ovládání cinematicu:**
  - Přeskočit jde jakoukoli klávesou nebo klikem (po 0,35 s).
  - Opakovaná návštěva hraje zkrácenou verzi (příznak `boss_intro:<id>` v GameState.flags).
  - Hráč i boss mají během cinematicu vypnutou fyziku a HUD je skrytý.
- **Hudba:**
  - Generuje se vlastní syntézou (deterministicky, reprodukovatelně ze skriptu), ne z cizích nahrávek.
  - Předloha Boss.mp3 posloužila jako vzor tempa, hutnosti a nástrojů.
  - Zadavatelovy skladby od Gemini zůstávají v regionech. Novou Hra.mp3 jsem nasadil do měst a citadely jako `realm`, protože jejich hudba byla zatím vesnická.

## D-191 – Plynulejší cinematic, nové příchody a zvuky bossů · přijato · rozhodnuto bez zadavatele – ke kontrole
Časová osa: průlet 0–4,8 s, příchod 5,2 s, řev a titulek 7,3 s, přechod do pohledu hráče 9,0–10,8 s. Zkrácená verze začíná ve 4,4 s. Hydra má vlastní řev (`sfx_roar_hydra`). Kamera se v blízkém záběru dívá nejdřív na zem a sleduje odhalení bosse.

## D-193 – Přehlednější okna ve středověkém stylu · přijato · rozhodnuto bez zadavatele – ke kontrole
Zadavatel schválil návrh minimalističtějších oken s podmínkou zachovat středověký styl. Konkrétní podoba je moje rozhodnutí:
- **Rámy:** místo tří rámů (kniha, dřevo, pergamen) jsou jen dva. Pergamen zůstává pro čtení, ostatní okna mají štíhlý rám s tenkým kováním, který nechává víc místa obsahu. Vlastní tlačítka (dřevěná) se neměnila.
- **Grimoár:**
  - Nápověda je místo dlouhého textu seznam volání. Klik vkládá do kódu. Typy kouzel a mana jsou v Příručce a v bublině stavového řádku.
  - Měřítko grimoáru vychází z 1600 × 900 (dřív 1280 × 720), takže ve 1080p je kód menší a vejde se víc.
- **Editor kódu:**
  - Velikost písma kódu zůstává podle nastavení hráče.
  - Kód se v grimoáru nezalamuje, delší řádek se posouvá vodorovně.
  - Řada tlačítek s dílky je ve všech editorech nahrazená nabídkou „+ Vložit“. Původní tlačítka zůstávají skrytě kvůli kompatibilitě.
- **Testy:** batoh dál ukazuje 16 míst (test i uspořádání), ale prázdná jsou jen naznačená.
- **Nápady ze hry:**
  - Konkrétní řádek chyby už hra měla a teď je i přímo u řádku. Očekávanou a skutečnou hodnotu výsledky ukazovaly už dřív.
  - Rychlé „zkusit seslat“ zůstává přes Střelnici. Samostatné tlačítko jsem nepřidal, aby okno zůstalo klidné.

## D-194 – Opravy z revize hry · přijato · rozhodnuto bez zadavatele – ke kontrole
Zadavatel schválil všech 14 bodů revize. Způsob provedení je moje rozhodnutí:
- **Nepřátelé u příchodu:** ty, kteří stojí blíž než 6 m od místa příchodu, posouvám po mapě dál od něj. Nemažu je, aby počty pro úkoly zůstaly stejné.
- **Průhled:** hradby a brány měly průhled záměrně vypnutý. Zapnul jsem ho, protože průhled působí jen v kruhu kolem hráče a před ním. Kdyby se hradby zdály „děravé“, lze vrátit jednou řádkou v `grid_world.gd`.
- **Jmenovky:** stálá velikost odpovídá dřívější velikosti při běžné vzdálenosti kamery.
- **Šipka k cíli:** je v HUD vedle textu úkolu, ne ve světě. Míří na bod trasy kousek před hráčem, takže vede kolem zdí.
- **Pokrok regionu:** počítá se z úkolů potřebných k bossovi (`rN_main.requires`), ne ze všech vedlejších úkolů.
- **Pozadí menu:** je statický snímek vesnice vykreslený hrou (bez cizích obrázků). Živá 3D scéna by zdržovala spuštění.

## D-195 – Vlastní hudba regionů, zvuky a zpětná vazba v boji · přijato · rozhodnuto bez zadavatele – ke kontrole
- **Hudba od Gemini:** zadavatel ji dovolil změnit, tak jsem regionální skladby nahradil vlastními (syntéza, reprodukovatelná ze skriptu). Zadavatelovu Hra.mp3 (`realm`) jsem nechal, protože ji zadavatel výslovně dodal.
- **Hlasitost:** regiony −18 LUFS, bossové −15 LUFS. Boss je o 3 dB výraznější, už ne o 10.
- **boss.ogg:** zkrácená na 3min smyčku. Hraje jen ve vyčištěné aréně, Jádro má teď vlastní skladbu.
- **Ztišení hudby:** při rozhovoru, v grimoáru a v herních oknech, ne při cinematicu a hackování v boji.
- **Prostorové zvuky:** jen u zvuků ze světa (nepřátelé, dopady, truhly). Zvuky hráče a UI zůstávají „v hlavě“.
- **Čísla poškození:** u všech zásahů nepřátel. Ukazatel životů jen u běžných nepřátel, bossové mají vlastní velký pruh.

## D-196 – Brány se natáčejí podle zdi · přijato
Natočení brány se odvozuje z okolních buněk mapy: když zeď vede sever–jih, brána se otočí o 90°. Pravidlo platí pro všechny druhy bran, ne jen pro otevřenou bránu mezi „#“, takže nová mapa nepotřebuje ruční natočení.


## D-197 – Střelnice a dobrovolný terénní obsah

Test v grimoáru používá suchý běh s jedním nebo dvěma terči. Běh v boji zaznamená nejvýše 200 kroků a uchová poslední záznam v instanci sesilatele. Vlastní receptář ukládá nejvýše 40 pojmenovaných verzí v konkrétní pozici C++ či Python a při načtení receptu připraví koncept. Vesnický doprovod používá existující posádku a účinky kouzel. Stopa ve Skladech je dostupná při běžné návštěvě, protože oblast nemá střídání dne a noci.

## D-198 – Samostatná dobrodružství v pěti regionech

Stopy a závěrečné místo se vybírají deterministicky v dosažitelné části regionu při stavbě scény. Základní mapy a kampaň zůstávají sdílené s oběma výukovými jazyky. Uložené příznaky sledují stopy, vyřešení opravy a volbu lesní cesty. Pomocné zkratky propojují dva značené průchody v témže regionu. Izolovaná soudní síň má nouzový odchod a ukládá souřadnice místa před portálem. Přerušený souboj lze začít znovu u místa střetu. Odměna se přidá přímo do inventáře spolu se zlatem a XP.

## D-199 – Výprava za obeliskem, světlice, kovárna a relikvie

Fáze meziregionální výpravy a výsledky karavany jsou příznaky v uložené pozici. Opravuje se síť nákladu, běžné rychlé cestování hráče se kvůli úloze neblokuje. Kovárna používá uložení před vstupem a jeden porazitelný střet se dvěma variantami podle stavu ventilu. Relikvie používají nepovinný identifikátor ve vybavení a po dokončení starších dobrodružství lze jednou získat jejich nové verze.

## D-200 – Odolnější uložení a oddělení nativních testů od editoru

Validace pozice má proběhnout před přepnutím jazyka či resetem rozehrané hry. Soubor se nahrazuje až po ověření zápisu. Opuštěný nativní test doběhne pod správou Quests a neodevzdá výsledek dalšímu oknu. Při zavírání aplikace se na pracovní vlákna čeká. Názvy C++ souborů mají stejná omezení v editoru i backendu. Čtení výstupu po ukončení sledovaného procesu má konečný čas, úplné ukončení všech potomků nezávisle na chování rodiče vyžaduje samostatný platformní mechanismus.

Rozměry bezpečných ostrůvků kovárny používá vyhodnocení výboje i varování. Před vyhodnocením interakce se testuje vzdálenost a závěr lovu uloží stav připravený k odevzdání jedním zápisem.

## D-201 – Míření v prostoru a volitelný dosah střely

Tříargumentová podoba Mage.shoot dál počítá s dosahem daným rychlostí elementu a dosavadní životností. Čtvrtý číselný parametr nastaví délku letu od 1 do 30 metrů. Nepřepisuje sílu ani rychlost střely. C++ rozlišuje obě varianty podle počtu argumentů, Python přijímá tři nebo čtyři. Směr pohledu se při seslání uloží jako prostorový směr. Výslovný jiný směr Vec2 zachovává vodorovný let. Pohyb hráče používá svou původní vodorovnou reprezentaci. Střelnice měří naprogramovaný dosah v rovině terčů.

## D-202 – Výškový terén, skalní okraj a cesta na hřeben

Hory, Les a Bažina používají deterministický výškový profil nad textovou mapou. Výšku určují dvě trojúhelníkové plochy na dlaždici. Vykreslení, kolize a interpolace pro umístění předmětů používají stejné vrcholy. Voda zůstává rovná a břeh k ní sestupuje. Dlaždice s mostem má výslovně podlahu u hladiny souše. Vysoký okraj se mimo hratelnou plochu napojuje na svažitou scenérii a průchod ven dál zastaví hraniční kolize. Generátor horské mapy propojí přístup s hřebenem serpentinní pěšinou. Stávající pozice dál ukládají souřadnice X a Z a při načtení se doplní výška.

## D-203 – Přepnutí pohledu z HUDu

Tlačítko vedle statistik zobrazuje aktivní perspektivu a přepíná ji stejnou cestou jako nastavitelná klávesa. Kurzor uvolňuje stávající Ctrl. Při pauze a otevřeném herním okně se pohled tlačítkem nepřepne.

## D-204 – Přímý let střely podle sklonu u hráče ve třetí osobě

Ve třetí osobě dodává pohled, kurzor nebo naprogramovaný Vec2 vodorovný směr střely. Výšková složka vychází z místního sklonu povrchu v tomto směru a zapíše se při sestavení akcí kouzla. Střela pak drží tento směr i při změně povrchu pod ní. První osoba nadále používá prostorový paprsek kamery pro míření ve směru pohledu a vodorovný let pro výslovný jiný Vec2. Dosah se měří podél skutečné dráhy.

## D-205 – Dosažení cíle horské karavany

Přepočet pozice kupce mezi lokálními a globálními souřadnicemi při dorovnání výšky může změnit poslední desetinná místa. Dosažení konce přesunu používá přibližnou rovnost.

## D-206 – Správa pozic v hlavním menu

Přejmenování upraví nepovinný název pomocí stejného zápisu jako u ukládání a zachová datum i pořadí pozice. Prázdný název vrací výchozí popisek. Automatická uložení zachovávají název i při dalším zápisu. Smazání vyžaduje potvrzení, jde i u poškozené pozice. Nabídka Pokračovat znovu vybere nejnovější platný autosave.

## D-207 – Středový zaměřovač v první osobě

Tečka i paprsek kamery používají střed obrazu. Střela ve směru pohledu míří z místa seslání do průsečíku s cílem nebo do bodu na paprsku ve vzdálenosti dosahu. Výslovný Vec2 dál řídí kouzla, která mají naprogramovaný jiný směr.

## D-208 – Viditelné pole úpravy v editoru úkolů

Editor úkolu má prostor na nejméně pět řádků podle aktuální velikosti písma. V šabloně se při otevření vybere první zlaté pole. Stejné místo otevře tlačítko nad kódem.

## D-209 – Čitelné cesty a oblé svahy v Lese

Generátor rozšiřuje stávající lesní pěšiny a uvolňuje porost v těsném sousedství. Rozložení bran, postav a cílů zůstává stejné. Terén v Lese má širší návrší a pozvolnější přechod ke břehu. Normály sousedních plošek se počítají ze sdílených výšek vrcholů, kolizní síť používá tentýž výškový profil.

## D-210 – Paprsek zaměřovače jako dráha mířené střely

Střela ve směru pohledu v první osobě začíná přímo na paprsku kamery a pokračuje podle jeho směru. Tím se odstraňuje rozdíl mezi výškou seslání a zaměřovačem u blízkých hran terénu. Naprogramované směry mají původní výchozí bod. Hráčovy projektily kontrolují průsečík na projetém úseku a současně zachovávají kontrolu překryvu. Nepřátelské kapsle používají výšku odvozenou od velikosti postavy.

## D-211 – Přechody břehů a krajina za arénami

Hora zachovává výškový profil hřebene a zaobluje spoj mezi břehem a svahem v úzkém výškovém pásu. Bažina používá plynulejší profil ostrůvků a přechod k vodě stejně jako Les. Vzdálená krajina navazuje těsněji na hranu venkovních map. Boss arény přebírají okolí z odpovídajícího regionu, bez dalších kolizí a změny bojové plochy.

## D-212 – Nízká návrší v přírodních plochách regionů

Původně rovné regiony používají deterministický výškový profil s maximem 1,15 m. Cesty, dlažba, voda, vstupy a okraj mapy mají nulovou výšku. Vliv návrší narůstá plynule do vzdálenosti pěti dlaždic od rovných ploch. Vykreslení a kolize používají shodné vrcholy. Chráněné plochy zahrnují podklad půdorysů staveb. Profil je určený mapám kampaně včetně obou velikostí vesnice.

## D-213 – Hladina vody a souvislý podklad mapy

Hladina používá plynulé vlnky ve světových souřadnicích. Odstín mělčin vychází ze sousedních dlaždic. Šikmé břehy jsou vizuální a mosty používají původní kolizní podlahu. Pásy krajiny se v rozích setkají na stejné výšce a pod nepravidelnými okraji je široký podklad bez kolize. Průhled kamery se vztahuje na překážky a nekreslí díry do terénu.

## D-214 – Volnější okolí interakcí

Generátor odstraňuje vybrané kulisy v těsném sousedství zadavatelů, míst úkolů a bran. Jedna kopie běžné vesničanky stačí k nabídce jejího úkolu. Mapa a questy dál pracují s původními identifikátory a souřadnicemi interakcí. Jména a značky mají samostatný dosah a respektují překážky.

## D-215 – Čitelnost Bažiny Polí

Bažina má světlejší rozptýlené světlo, silnější směrové světlo a řidší přízemní i vzdálenou mlhu. Chladný odstín a déšť zachovávají atmosféru regionu.

## D-216 – Průlety regiony v hlavním menu

Pozadí menu přehrává tiché video zaznamenané přímo v Godotu. Průlety pokrývají všech 17 cestovních destinací, běží v 30 snímcích za sekundu a prolínají se i na spoji opakování. Během přehrávání se nenačítají herní scény. Statický snímek kryje start a slouží jako záloha.

## D-217 – Rozpoznatelná kořist a usazený krystal Strážce

Vybavení na zemi používá prostorový model z pixelartové ikony konkrétního typu, stylu a kvality. Předměty dopadají, pomalu se otáčejí a pohupují. Záře využívá barvu vzácnosti, mýtická je zlatá a legendární oranžová. Runové svitky, ruda a mince mají rozlišitelné tvary. Odražený náboj stále rozbíjí krystal Strážcova štítu, který je nyní zasazený do kamenného soklu.

## D-218 – Opevněná nádvoří a regenerace many

Brána Překladače, Kovárna Paměti a Dílna Nástrojů mají uzavřený obvod s kamennými věžemi a průchozími oblouky napojenými na cesty. Generátor kontroluje, že hradby nepřekryjí místa úkolů ani herní objekty. Kovárenské strouhy používají lávový odstín a záři. Menu přehrává znovu natočené záběry s dokončenými nádvořími. Statistiky rozlišují skutečnou regeneraci hráče a regeneraci náhledu buildu. Obě započítávají Proud many a uvádějí hodnotu za sekundu.

## D-219 – Náves, měšťanské domy a královská města

Vesnice Proměnných používá náves s pěšinami a pásy obdělávaných polí. Půdorysy českých vesnic a plužin dokládá [Archeologický atlas Čech](https://www.archeologickyatlas.cz/en/lokace/slavonice_jh_ves_pfaffenschlag) a [studie NPÚ](https://zpp.npu.cz/en/artkey/zpp-201506-0003_seeking-out-the-invisible-historic-plowfield-relics-of-extinct-medieval-villages-and-the-possibilities-of-dete.php). Dlážděná tržiště, úzké městské parcely a okružní hradby vycházejí z půdorysů [Českého Krumlova](https://whc.unesco.org/en/list/617/) a [Telče](https://whc.unesco.org/en/list/621/). Tři nové hrady stojí na hratelných kopcích v prodloužených sektorech Města Funkcí, Citadely Tříd a Města Hlaviček.

## D-220 – Propojené cesty a atlas světa

Sedmnáct venkovních sektorů je v jednom atlasu a spojují je pěší cesty. Na hranici sektoru hra krátce prolne obraz a načte souseda s původním zdravím a manou. Portály do arén a postupové podmínky používají dosavadní pravidla. Uložené pozice ponechávají identifikátory a souřadnice původních regionů. Tři královská města přidávají novou plochu na jih, aby existující souřadnice úkolů zůstaly platné.

## D-221 – Vývojový průchod souvislým světem

Venkovní svět používá jediný souřadný prostor 1760 × 1408 políček (11,74násobek součtu původních map). Původní terén 17 oblastí je vložený do společné krajiny. Cesty vedou přes svažité okolí, mezi oblastmi se plynule mění zalesnění a středem území prochází řeka. Na třech cestách stojí osady s návsí, studnou a zemědělskými pásy. Segmenty po 32 políčkách sdílejí výšky i kolize a přibývají před hráčem ve stejné scéně. Bosové mají nadále používat vlastní arény.

Vývojový průchod lze spustit příkazem `godot --path game --script res://tools/overworld_preview.gd`. Zdrojové mapy kampaně zůstávají dostupné. Úkoly, NPC, souboje, návraty z arén a uložené pozice zatím nejsou přepojené na globální souřadnice.

## D-222 – Architektura hradních měst a venkovských staveb

Město Funkcí, Citadela Tříd a Město Hlaviček mají odlišné modely hradů, městské kostely, další řady domů a ulice spojující podhradí s pevností. Město Funkcí dostalo nábřeží, most a přivázané čluny. Sdílené modely domů a hostince mají členěné podezdívky, okenní příčky a dveřní kování. Okraje vesnických polí doplňují drobné stavby a stromy. Vývojový souvislý svět vykresluje stejné hrady a používá oplocené dvory v osadách mezi regiony.


## D-223 – Obří království (rozhodnuto bez zadavatele – ke kontrole)

Města Funkcí, Citadela Tříd a Město Hlaviček mají 256 × 304 polí. Původní jádro 128 × 97 (D-219) zůstává beze změny, aby platily souřadnice úkolů. Generátor `tools/maps/kingdoms.py` staví hradby s věžemi a branami, ulice s domy natočenými do ulice, náměstí s kašnou, katedrálu, radnici a velký hrad. Každé město má jiný půdorys i sloh (říční město, horská citadela, jezerní město). Venkov tvoří pole, sady, vinice, mlýny, statky, lesy a potoky. Výšky terénu ukládá do `<mapa>.heights`. Nové modely pochází z `tools/art/kingdom_models.py`. Původní mapy ChatGPT jsou uložené v `tools/maps/kingdom_cores/`.

## D-224 – Jedna velká mapa místo jednotlivých map (podle zadání zadavatele)

`tools/maps/world.py` skládá regiony za sebou (od západu k východu) do `world.txt` a doplní krajinu. Mezi regiony vede 46 polí divočiny, silnice a statek. Divočina je kulisa: neprostupný pás lesa podél cesty a uzavřené okraje regionů. Generátor ověří, že se dojde do všech regionů, že nejde utéct do divočiny a že stráž nejde obejít. Stráž (`road_guard.gd`) převezme podmínku dřívější brány do dalšího regionu. Arény zůstávají zvlášť (podle zadavatele).

Rozhodnuto bez zadavatele – ke kontrole:

- Síně Jádra a Rady mají východ proražený ve zdi k silnici.
- Ve světě se nepoužívá zmenšená vesnice před první zkouškou (village_core), cestu dál hlídá stráž.

## D-225 – Kreslení po blocích a dálkový pohled (rozhodnuto bez zadavatele – ke kontrole)

`WorldTerrain` staví bloky 32 × 32 (stejný GridWorld) v okruhu 4 bloků. Za ním je hrubý terén (krok 4 m, barvy `world_lod.png`), kuželové stromy do 14 bloků a dominanty jako samostatné modely. Mlha ve světě je 0,22× hustoty regionu (0,0035–0,011), kamera dohlédne 900 m. Části dávkových modelů jsou v mezipaměti, normály terénu se počítají jednou a navazují přes švy bloků.

## D-226 – Přechod mezi kraji výměnou dat regionu (rozhodnuto bez zadavatele – ke kontrole)

Postavy, úkoly, mapy a okna hry jsou svázané s regionem. Proto se na hranici kraje vymění scéna se stejným světem. Terén se přenese (`WorldTerrain.kept`), hráč pokračuje na stejném místě se stejným natočením kamery, zdravím a manou. Na hranici se krátce prolne obraz, zobrazí se jméno kraje a hra se uloží. Souřadnice uvnitř scény jsou souřadnice regionu (terén je posunutý o počátek regionu). Klíče uložených truhel, pečetí a pozic se proto nemění. Plynulý přechod bez prolnutí by vyžadoval přepojit všechna okna a úkoly na světové souřadnice. Zůstává jako možný další krok.

## D-227 – Regiony v kruhu a volná příroda (podle zadání zadavatele)

Zadavatel chtěl regiony rozházet po mapě a okolí s přírodou a úkoly, kam se dá jít. `tools/maps/world.py` proto skládá regiony do kruhu kolem Síně Rady a mezi ně generuje průchozí krajinu:

- lesy s průchody, louky, jezera s rovnou hladinou, řeky s mosty, kopce a horský okraj;
- osady u silnic, tábory, zříceniny, smečky a poklady (`wild` ve `world.json`);
- 6 polních úkolů každého regionu s místem v přírodě (`world_field_sites.json`, souřadnice regionu, jen ve světě).

Silnice hledá A* v hrubé mřížce. Hranice regionů jsou uzavřené, kromě průchodů se strážemi. Generátor ověří, že:

- se po první zkoušce dojde do všech regionů,
- se do žádného regionu nedá vejít mimo stráž,
- příroda je souvislá a místa úkolů v ní jsou dosažitelná.

Rozhodnuto bez zadavatele – ke kontrole:

- Území regionu = nejbližší region (s rezervou 8 m proti přepínání).
- Stráž je u každého vstupu do regionu, ne na půli cesty.
- Z vesnice se ven dostane až po první zkoušce (jako dřív brána do Lesa).
- Nepřátelé v přírodě jsou ze stejných druhů jako v regionu, kterému území patří.
- Zvolené úkoly v přírodě jsou typu průzkum, lov, skrýš a zkouška.
- Mapa regionu ukazuje i okolní přírodu, podklad z barev dálky.

## D-228 – Nepravidelné obrysy regionů (podle zadání zadavatele)

`world.py` vytváří každému regionu obrys uvnitř jeho obdélníku: zaoblený tvar s vlnitým okrajem. Ten se rozšíří o vše důležité (vše kromě trávy, lesa, kamení, dlažby, cest a polí), o místa a zadavatele polních úkolů, obelisk a cesty k východům. Odtržené části se k hlavnímu tvaru připojí pásem. Za obrysem je krajina světa a podél obrysu pás stromů, kromě průchodů se strážemi. Regiony zabírají 78–89 % svého obdélníku (Jádro a Síň Rady jsou síně se zdmi a zůstávají celé). Data regionu ve světě se berou z `world.txt` (výřez + cestovní značky z mapy regionu) a výšky ze světa, takže mapa a navigace odpovídají obrysu.

Rozhodnuto bez zadavatele – ke kontrole: pěšiny vedoucí k okraji mapy regionu teď končí u stromového pásu na obrysu. Uvnitř regionu se nic nepřesunulo.

## D-229 – Otevřený svět bez stráží (podle zadání zadavatele)

Stráže jsou zrušené (`road_guard.gd` odstraněn). Hráč chodí, kam chce, a postup vedou úkoly, navigace a podmínky portálů do arén. Hranice regionu už není pás stromů: v pásu 8 polí kolem obrysu se příroda regionu a krajina světa náhodně prolínají a směrem ven řídnou. Pěšiny regionu pokračují až 14 polí za obrys. Generátor ověří, že aspoň čtvrtina hranice každého regionu je průchozí (kromě síní Jádra a Rady).

Rozhodnuto bez zadavatele – ke kontrole: do pozdějších regionů a jejich okolí se dá dojít hned. Silnější nepřátelé tam nejsou nijak zamčení, a pokud by to vadilo, zvážit varování nebo úrovně oblastí.

## D-230 – Krajina jako ve skutečnosti: terén, řeky a okolí podle regionu (podle připomínek zadavatele)

Zadavatel upozornil na tři věci: řeka Města Funkcí končila uříznutá, vodní plochy byly nespojené a na hranicích byly rovné čáry. Generátor (`tools/maps/world.py`) proto:

- **Terén:** kopce z šumu, pohoří z „hřebenového“ šumu (do ~90 m, mimo okolí regionů), hory na okraji s průlomem na jihu a mírný sklon celého kraje k průlomu.
- **Regiony v terénu:** sedí na průměrné výšce svého okolí, vlastní reliéf mají zachovaný (posun výšek).
- **Voda:** odtok se počítá zaplavením od průlomu (priority flood, mřížka 2 × 2 m), regiony jsou pro vodu překážka. Kotliny bez jezera jsou zanesené. Jezer je 16 největších kotlin (bez obřích bezodtokých ploch). Řeky jsou místa s velkým povodím a šířku mají podle povodí. Rovinou teče voda v obloucích (šum v pořadí zaplavení).
- **Voda regionů:** voda na hranici regionu (řeka Města Funkcí, jezera, kanály) se napojí na síť. Nižší konec teče po spádu dál, vyšší dostane přítok od pramene.
- **Okolí podle regionu:** hory, mokřady, lesy, pole nebo údolí s vlivem do ~300 m od regionu.
- **Rovné čáry:** původní pásy stromů na okrajích map regionů a okraj jádra v královstvích nahradila krajina.
- **Průchodnost:** ostrovy souše odříznuté vodou se napojí lávkou nebo průsekem.

Rozhodnuto bez zadavatele – ke kontrole: odtok vody je na jihu světa a hory na okraji zůstávají neprostupné.

## D-231 – Ostřejší a méně „plastová“ krajina a mapy (podle připomínky zadavatele)

- **Terén:** v přírodě jemné nerovnosti (šum 5 m) na vyhlazeném terénu, bez schodů po zaplavení kotlin.
- **Řeky:** plynulé čáry mezi buňkami povodí se zaoblenými břehy a hladinou klesající po proudu (vyhlazená výška).
- **Skály a stromy:** skály jen na strmých svazích a vysoko (výška se měří nad sklonem kraje, ne absolutně), na svazích jehličnany, méně kvítí.
- **Barva země:** `GridWorld._land_tint` v blocích světa míchá do trávy skvrny tmavší a sušší trávy (šum ve světových souřadnicích) a strmé svahy do kamene.
- **Mapy:** mapa okolí ve hře používá `world_map.png` (1 pixel = 1 pole, stínovaný reliéf), takže je ostrá i v přírodě a nemá obdélník regionu. Záložka Svět ukazuje v jednom světě skutečnou mapu s názvy regionů a hráčem (dřív schéma karet).

Rozhodnuto bez zadavatele – ke kontrole: vzdálená krajina (nad ~150 m) zůstává hrubá s barvami po 4 m. Doostření by stálo výkon.

## D-232 – Mapa přes celou obrazovku a nový průlet v menu (podle zadání zadavatele)

- **Mapa:** okno mapy v jednom světě nemá záložky (Okolí a Svět). Je to jedna mapa celého světa přes celou obrazovku, přiblížená na okolí hráče (šířka ~650 m nebo víc), s názvy regionů, trasami a značkami úkolů. Navigace k úkolům dál počítá s okolím regionu. Minimapa je výřez ~190 m kolem hráče. Ve scénách regionů (testy, starší postup) zůstává původní okno se záložkami.
- **Průlet v menu:** `tools/world_flythrough.gd` zachytí 7 záběrů po 150 snímcích (960 × 540, 30 fps) bez postav, s oblohou a čistším vzduchem. `tools/art/build_menu_flythrough.py --world --frames-dir …` z nich složí `assets/ui/menu_flythrough.ogv` s prolínačkami. Pohled je posunutý tak, aby motiv ležel vpravo od nabídky.

Rozhodnuto bez zadavatele – ke kontrole: výběr a pořadí záběrů, denní světlo ve všech záběrech.

## D-233 – Ostrý průlet v menu v plném HD (podle připomínky zadavatele)

Video v menu bylo v 960 × 540 a přes celou obrazovku vypadalo rozmazaně. Průlet se proto zachytává v 1920 × 1080 s vyhlazováním hran (MSAA 4×), na vlastní plátno (SubViewport), takže nezáleží na velikosti okna. Kolem kamery je víc podrobného terénu (7 bloků). Natáčí se na zadavatelově PC (grafická karta, software ve vývojovém kontejneru by to renderoval hodiny). Kóduje ffmpeg (prolínačky `xfade`, Theora kvalita 6 – kvalita 8 dala 127 MB, přes limit GitHubu 100 MB; 6 je na pohled stejně ostrá a má zhruba poloviční velikost), Pillow už není potřeba.

Rozhodnuto bez zadavatele – ke kontrole: kvalita videa 6 místo 8 kvůli velikosti (limit souboru na GitHubu 100 MB, menší stahování).

## D-234 – Minimapa ve světě se kreslí jen do svého rámečku (podle hlášení zadavatele)

Po startu „znám základy“ (hra rovnou v otevřeném světě) zabírala minimapa pravou třetinu obrazovky. Ve světě je podkladem celá mapa světa přiblížená na okolí hráče a minimapa se neořezávala (`clip_contents` jen u velké mapy), takže přiblížený podklad přetékal přes HUD i 3D pohled. Ořez celé minimapy nešel, protože jméno kraje, hlavní cíl a šipka jsou její děti a leží pod ní. Minimapa proto kreslí do vnitřního ořezaného plátna (`MapView`, interní dítě pod popisky). Popisek kraje s pokrokem („· úkoly 0/9“) má šířku jako řádek cíle a při přetečení se zkrátí. Odkaz „Statistiky“ a přepínač pohledu jsou v jedné řadě, pevná pozice přepínače překrývala konec slova.

## D-235 – Ruce v první osobě se nepřekrývají s logem a lištou kouzel (podle zadání zadavatele)

Ruce se kreslí pod HUDem: lišta kouzel přeřízla rukáv a hůl a log zpráv při sesílání zakrýval levou ruku. Ruka s holí se teď drží vlevo od lišty kouzel (podle skutečné polohy slotů), ale nepřekročí střed obrazu. Na úzkých oknech (1280 × 720) tak rukáv pod lištu ještě trochu zasáhne. Log v první osobě končí před levou rukou (šířka 320–560 px), ve třetí osobě má plnou šířku. Hlavice hole může při sesílání v 720p krátce zasáhnout šipku cíle, která se ale kreslí nad ní.

## D-236 – Obloha v krajích a jemnější pyl (podle revize grafiky, Codex)

Pozadí bylo barvou mlhy (`fog_sky_affect` 1,0), takže obloha byla jednolitě hnědooranžová a splývala s horami. Otevřené kraje mají statickou procedurální oblohu: modrošedý zenit, horizont podle palety kraje (mlha a slunce), slabší vliv mlhy na oblohu (0,12). Bažina má tlumené odstíny z mlhy. Propast, jádro, Síň Rady a arény bossů dál používají pozadí v barvě mlhy. Okolní světlo zůstává z palety kraje, odrazy oblohy jsou vypnuté a radiance 32 × 32 (výkon); obloha se kreslí i v režimu Výkon. Ve světě odpadla vzdušná perspektiva mlhy (`fog_aerial_perspective`), která by vzdálený terén barvila oblohou. Vesnický pyl je tlumenější, má kulatou texturu s průhledným okrajem a mezi 3,5 a 1,5 m od kamery mizí (už nevypadá jako vadné pixely).

## D-237 – Opravy herní logiky z revize (Claude Sonnet)

- Nová hra nedědí `wand_tier` z předchozí hry v téže relaci (dřív šlo po načtení savu se vzácnou hůlkou začít novou hru s ní).
- „Znám základy“ (`skip_prologue`) vždy zapíše závěrečné kouzlo prologu přes `set_spell`, takže je Ohnivá střela i v Knize mých kouzel.
- Pokrok „· úkoly x/y“ u jména kraje se ukazuje ve všech krajích (zrušené omezení `region <= 9`), shodně s mapou.
- Quest splněný bojem vyšle `quest_changed(id, "done")` jen jednou (zvuk splnění hrál dvakrát).
- Napojení HUDu a hry na signály autoloadů jsou metody místo lambd, lambda cíle se v `_exit_tree` odpojí. Únik se v Godotu 4.7.2 nepotvrdil (lambdy se po uvolnění odpojí samy), změna je pojistka a čitelnější kód.
- Testy: `game/tests/test_logic_fixes.gd`.

## D-238 – Čitelné jmenovky NPC (podle zadání zadavatele)

Jméno nad NPC mělo na obrazovce asi 10 px a na světlé zdi vesnice se ztrácelo. Navíc se útlum počítal z 3D vzdálenosti od chodidel hráče ke jmenovce ve výšce 2,3 m, takže jméno blednulo už u NPC 3–4 m daleko. Jméno je teď asi 2,4× větší (`NAME_SCALE` 0,011 místo 0,0045, stále stálá velikost na obrazovce) a má silnější obrys. Útlum se počítá z vodorovné vzdálenosti, dosah (3,5–6,5 m, D-214) zůstal, aby se jména v davu nepřekrývala.

## D-239 – Vyšší listnáče u cest (podle zadání zadavatele)

Spodek koruny listnáče byl zhruba ve výšce očí v první osobě (1,15 m), takže strom u cesty zakryl velkou část výhledu. Listnáče (`tree`, `autumn_tree`) do dvou polí od cesty, dlažby, náměstí nebo lávek jsou při skládání dávek protažené na výšku (`WALKWAY_TREE_STRETCH` 1,4), koruna začíná nad hlavou hráče. Model ani generátor se nemění, jehličnany a stromy dál od cest zůstávají jak byly.

## D-240 – Les se mezi podrobnými stromy a kužely prolíná (podle revize grafiky)

Kolem hráče jsou bloky 32 × 32 v plném detailu (±4 bloky), dál les z kuželů. Když hráč přešel hranici bloku, celá řada bloků na okraji se skokem přepnula z kuželů na podrobné stromy (a zpět), takže les „poskočil“. Teď o tom rozhoduje vzdálenost od kamery s prolnutím (visibility range, `FADE_SELF`): podrobné stromy mizí mezi 110 a 130 m, kužely se u postavených bloků objevují od 90 m (krátké překrytí místo díry). Nepostavený blok je vždy dál než 144 m, takže se díra neotevře. U bloků bez podrobného detailu jsou kužely vidět vždy. Kompromis: podrobné stromy končí kolem 120 m místo na okraji pásma bloků (128–180 m). Při pevné kameře a posunu hráče o 20 cm přes hranici bloku se snímek mění o 0,07 % pixelů místo 0,14 % (zbytek jsou keře a kameny nového bloku).

## D-241 – Anglická hra bez zbylých českých textů (podle revize logiky)

V anglické hře zůstávaly české texty: název startovního kouzla a prázdných slotů (ukládají se do pozice), nápisy „Odraženo!“ / „Kouzlo rozbito!“ u bosse, nápis a zpráva o nové úrovni, „Kodex:“ v logu, „štít“ u životů, hláška portálu prologu a několik textů editorů (build, hack, úlohy, grimoár, konzole). Všechny mají anglickou větev podle `Loc.language`. Závěrečné kouzlo prologu má v datech `name_en` (generátor `tools/data/onboarding_content.py`), název se volí podle jazyka v okamžiku zápisu, takže pozice z jednoho jazyka si název ponechá. Test: `test_logic_fixes.gd`.

## D-242 – Po smrti na poslední klidné místo (podle revize logiky)

Hráč se po smrti vracel tam, kudy do kraje vstoupil. Po načtení pozice uprostřed boje to znamenalo návrat přímo do boje s čerstvými nepřáteli, ve světě zase cestu z hranice kraje. Hra si teď každou sekundu pamatuje poslední klidné místo: hráč stojí na zemi, na průchozím poli a v okruhu 16 m není živý nepřítel. Po smrti se kraj načte s příchodem na toto místo, takže se od něj nově postavení nepřátelé odsunou (`away_from_entry`, D-194). Totéž teď platí i pro smečky ve volné přírodě, které se dřív stavěly bez odsunu. V aréně bosse zůstává návrat na místo vstupu. Test: `test_review_fixes.gd`.

## D-243 – Opakované vyhodnocení vstupního testu

Panel testu vytvoří zprávu a tlačítko prologu jen jednou. Při neúspěchu je zobrazí a při změně odpovědi skryje. Hráč tak může odpovědi opravit bez hromadění výsledků.

## D-244 – Šipka cíle vedle minimapy

Při sesílání v 720p se hůl překrývala se šipkou, v 1080p i s údajem o vzdálenosti. Šipku s údajem proto zarovnáváme k hornímu okraji minimapy s mezerou 12 px vlevo od mapy. Při změně rozlišení zůstává na stejném místě vůči mapě.

## D-245 – Mapa vytváří jen používané ovládací prvky

V otevřeném světě se místní mapa přidá přímo do okna. Pouze samostatné kraje vytvářejí TabContainer, jeho signál a atlas s přehledem krajů. Nepřipojený panel dříve přežíval zánik scény i se třemi vnitřními uzly. Vlastnictví datových map terénu zůstává beze změny.

## D-246 – Mosty skládané z paluby a zábradlí k vodě

Každé pole mostu (`B`) dřív neslo celý model `bridge` se sloupky a zábradlím na obou bocích. Široké mosty a lávky v mokřadech z mnoha polí tak měly mřížku sloupků přes celou plochu. Pole mostu teď skládá palubu (`bridge_deck`) a zábradlí (`bridge_rail`) jen na stranách k otevřené vodě. Ke břehu, k dalšímu poli mostu ani k porouchanému mostu zábradlí nepřidává. Prkna leží napříč směrem chůze. Voda, která sousedí s více poli mostu (díra v lávce, zub šikmého mostu), zábradlí nedostane, a osamělý kus zábradlí s jedním sloupkem se vynechá, pokud nejde o jednopolový most přes potok. Původní model `bridge` zůstává pro samostatné mosty v dobrodružstvích krajů.

## D-247 – Brodění vodou a nová hladina

Podle zadavatele se dá vodou brodit. Pole vody (`~`) už nemají krabicovou kolizi, hráč jde po hladině 0,35 m pod okolním terénem, takže to vypadá jako brodění, a ve vodě jde rychlostí 55 % (`Player.WADE_SPEED`). Most je proto pořád rychlejší. `is_walkable` vodu dál nepočítá jako pochozí, takže se do ní nic nestaví a navigace i bezpečná místa ji obcházejí. Střed každého pole hladiny byl napevno ve výšce −0,35 m místo ve výšce rohů, takže v krajině s výškami tvořilo každé pole jámu a vznikal vzor mřížky. Hladina má nově vlny ze šumu, odlesk oblohy podle úhlu pohledu, pěnu u břehu a jiskry na hřebenech.

## D-250 – Hrad na plošině, stavby na rovném základu

Hradní kopec Města Funkcí byl kužel 13 m s plochým vrcholem jen do poloměru 14 polí. Hradby (poloměr 24 × 20) proto stály ve svahu a srovnání břehu řeky na hladinu usekávalo kopec do srázu, po kterém vedla cesta od mostu k bráně. Kopec má teď 7 m, plochý vrchol do poloměru 27 polí a svah končí před řekou. `Kingdom.level_footings` (kingdoms.py) srovná terén pod hradbami, věžemi, branami a půdorysem hradu na nejvyšší roh. Pod domy, radnicí, katedrálou, stodolami a mlýny srovná terén na nejnižší bod půdorysu, domy mají vždy 3 × 3 pole a sdílený roh dostane vyšší z úrovní. Vrcholy ulic se nemění, aby na nich nevznikly schody. Platí pro všechna tři království. Věž hradeb do 3 polí od brány se mění na hradbu, protože brána má vlastní věže a prolínaly se. Ve Městě Funkcí není žádná ulice strmější než 30° (dřív 243 polí) a žádný dům nevisí (dřív až 2,5 m). Citadela: terasy byly schody 6–10 m na 6 polích přímo pod hradbami, takže hradby visely nad srázem a cesty přes brány se nedaly vyjít. Teď jsou to tři plošiny spojené mírnými svahy (max. ≈ 28°) a každý prstenec hradeb stojí na rovné hraně své plošiny. Cesty strmější než 45° v Citadele: 664 → 80, zbylé leží na venkovských cestách a řeší je D-251.

## D-248 – Domy na svahu stojí na nejnižším bodu půdorysu

Domy nemají podlahu ani základy a stály ve výšce středu půdorysu, takže na svahu visela jejich spodní strana ve vzduchu a hráč v první osobě viděl zespodu do nitra. Shader ani kamera to nezpůsobují: v první osobě je `player_depth = 0` a `occlusion_cut` nic neřeže. `GridWorld.house_base()` usadí `town_house`, `khouse`, chalupy, hostinec a kovárnu na nejnižší bod půdorysu (3 × 3 vzorky, ±1,7 m), vyšší terén se zarývá do stěn a kolize se posouvá se základem. Doplňuje D-250 (srovnání terénu pod stavbami v generátoru). Implementace: Claude Sonnet 5.5 (pomocník).

## D-251 – Cesty v královstvích bez strmých úseků, mlýny na zemi

`Kingdom.limit_roads` (kingdoms.py) omezí výšku každého vrcholu cesty na nejnižší sousední vrchol cesty + 0,40 m (ROAD_RISE, po úhlopříčce a-d × √2 – stejně jako `limit_road_slope` ve world.py, D-249), takže cesta se do kopce zařízne a k vodě či mostu sjede plynule. Terén do 6 m od cesty na ni navazuje svahem nejvýš 0,8 m na metr (BANK_RISE, zářez i násep). Běží před `level_footings`, takže základy staveb zůstávají rovné. Ve všech třech královstvích není žádné pole cesty strmější než 30° (Citadela dřív 664 polí přes 45°, Hlavičkovo město 110 přes 30°); krok D-249 ve world.py tak cesty království už nemění a nehýbe základy staveb. Mlýny, vodní mlýny a stodoly patří do `GridWorld.HOUSE_KINDS` a stojí na nejnižším bodu půdorysu jako domy. Dřív stály ve výšce středu a 4 větrné mlýny v otevřeném světě visely až 1,2 m nad svahem. Cesty v otevřeném světě mimo království (Smyčkové hory) řeší D-249 ve world.py.

## D-252 – Stromy nerostou na okraji cest

Na poli s cestou strom nikdy nestál. Koruna stromu (poloměr ≈ 1,2 m) z pole těsně vedle cesty ale sahala do cesty a strom vypadal, že roste na ní; v otevřeném světě takových bylo ≈ 2 500 z 370 000. `GridWorld.tree_crowds_road` vrátí true, když některé z 8 sousedních polí je cesta, ulice, dlažba, most nebo stezka (`ROADSIDE` + U+E190–E196). Na takovém poli se strom nevysází: podrobný model, kolize ani vzdálený kužel (`WorldTerrain._build_tree_lod`). Je to pravidlo vykreslení, data map se nemění, takže platí pro všechny mapy bez přegenerování.

## D-253 – Ploty, zídky, záhony a kameny kopírují svah

Plot (`|`), nízká zídka (`w`), živý plot a záhony plodin (obilí, zelenina, vinná réva) jsou rovný pruh přes celé pole a stály ve výšce středu pole, takže na svahu jeden konec visel ve vzduchu (v Citadele až 1,8 m převýšení na poli) a druhý byl v zemi. `GridWorld.slope_basis` je zkosí podle rozdílu terénu na okrajích pole v ose x i z (`SLOPE_FOLLOWERS`). Konce sedí na zemi a sloupky zůstávají svislé, protože jde o zkosení, ne o rotaci. Platí pro dávkové ploty, živé ploty a záhony v královstvích i samostatné uzly v ostatních mapách. Kameny, velké balvany a keře (`settle_round`) se zkosí nejvýš o 0,5 (`ROUND_MAX_SHEAR`), protože větší zkosení z nich dělalo dlouhé placky. Zbytek sklonu dorovná zapuštění o (sklon − 0,5) × poloměr modelu, takže dolní okraj nikde nevisí a na velmi prudkém svahu kámen vyčnívá ze svahu. Keře a kameny v okolní krajině kolem regionů (`region_backdrop.gd`) stály bilineárně uprostřed čtyřúhelníku pásu, tedy nad jeho dvěma trojúhelníky, a na svahu okraje (pokles 2,6 m) visely. Teď stojí přímo na trojúhelníku a zapustí se o sklon × poloměr (`sink_into_slope`).

## D-254 – Sudy a drobné předměty stojí na zemi

Sudy, bedny, kupky sena, hranice dřeva, lavičky, vozíky, studny a stánky stály ve výšce středu pole, takže jim na svahu visela strana z kopce. Jsou svislé, a proto se nezkosí jako ploty (D-253), ale stojí na nejnižším bodu půdorysu (`GridWorld.footprint_base`, poloviny půdorysu v `PROP_FOOTPRINT` podle tools/art/models.py), stejně jako domy (`house_base` je teď `footprint_base` s HOUSE_FOOTPRINT). Platí pro dávkové předměty v královstvích i samostatné uzly.

## D-249 – Na cesty ve světě jde vyjít

Cesty (`=`, `c`, `s`, `p`) a mosty (`B`) v otevřeném světě měly místy převýšení až 3,89 m na metr (243 polí `=` a 550 polí `c` přes 45°), takže je postava (floor_max_angle 45°) nevyšla, např. na silnici za západním východem ze Smyčkových hor. Krok `limit_road_slope` v tools/maps/world.py omezí převýšení po hranách polí cest na 0,40 m/m (sklon trojúhelníku ≤ 0,40·√2 ≈ 29,5°): výšky vrcholů pod cestou jsou průměr dvou Lipschitzových obálek, takže se mění jen to, co limit porušuje, a strmý schod se rozloží do rampy. Okolní terén změnu sleduje a s odstupem ji ztrácí (násyp, zářez), vrcholy uprostřed vody se nehýbou. Krok běží po `connect_islands` (mosty). Režim `world.py --slopes` upraví hotová data bez nového generování krajiny (6 s místo 18 min). Plný běh je na stejném počítači deterministický (dva běhy bajtově shodné); na jiných verzích numpy/scipy se ve `world.txt` liší průseky `connect_islands` v pásu hor u okraje mapy. Cesty v královstvích omezuje stejným limitem už kingdoms.py (D-251), takže krok základy staveb nemění. Test test_road_slope.gd hlídá sklon všech polí cest ve world.heights.

## D-255 – Voda podle fyziky, plavání a založené stavby

Hladina ve světě byla příčně nakloněná, tekla i do kopce a břehy byly kolmé stěny, ze kterých se nedalo vylézt. Úprava výšek je v novém tools/maps/water.py (volá ji `finish_terrain` ve world.py): jezera a rybníky mají jednu hladinu, řeky klesají jen po proudu (nejvýš 0,28 m/m) a napříč jsou rovné, voda v regionech zůstává daná mapou regionu. Směr toku určuje zaplavení od odtoků a hladiny nejmenší celková změna krajiny (lineární program, scipy `highs`). `shape_banks` srovná břehy na sklon do 0,55 m/m a zaoblí svahy nad nimi, `level_pads` dá domům, stodolám a mlýnům v přírodě rovný plácek. `world.py --finish` zopakuje jen tuto úpravu na hotových souborech (nahrazuje `--slopes`).

Ve hře má řeka opravdové dno (`GridWorld._bed_outline`, `_water_with_bed`), hladina je průhledná a hráč i nepřátelé v ní plavou (`water_surface`, `buoyancy`, `Player.is_swimming`): vztlak drží postavu na hladině, z vody jde vyskočit a po dně dojít na břeh. Mapy bez výšek zůstávají beze změny.

Stavby mají základ pod zemí (`Mesh.foundation` v tools/art/models.py, 2,5 m, hrady a katedrály 4 m) a velký hrad stojí celý i s nárožními věžemi na rovné plošině (`Kingdom.level_castles`). Náhoda v kingdom_models.py jde přes `zlib.crc32`, takže se modely generují pokaždé stejně.

## D-256 – Most je jeden objekt: formát dat mostů

Most byl jen znak `B` v mapě a hra kladla samostatný dílek paluby na každé pole; směr a zábradlí hádala ze sousedů. Silnice navíc každé pole vody, kterého se dotkly, přepsaly na `B`, takže mosty vedly podél řeky nebo úhlopříčně korytem. Nově je každý most jeden záznam v souboru vedle mapy: `game/data/maps/<mapa>.bridges.json` (`world.bridges.json`, `city.bridges.json`, …). Soubor píše jen generátor map (tools/maps/crossings.py).

```json
{"version": 1, "bridges": [
  {"id": "world_012", "type": "wood", "a": [612.5, 334.0], "b": [612.5, 348.0], "width": 3.0,
   "ha": 12.31, "hb": 12.40, "crown": 0.45, "water": 11.6, "bed": 10.2, "spans": 4}]}
```

- Souřadnice jsou v metrech mapy (x, z), pole (x, z) má střed v x + 0,5 a z + 0,5. `a` a `b` jsou konce paluby v ose mostu, oba na souši 1–2 m za hranou vody. Osa je kolmá na proud (odchylka nejvýš 20°) a může mít libovolný úhel.
- `ha`, `hb` = výška terénu na koncích, `crown` = převýšení středu nad spojnicí konců, `water` = hladina, `bed` = nejnižší dno pod mostem.
- Výška paluby v místě t (0 u `a`, 1 u `b`) je ha + (hb − ha)·t + crown·4t(1 − t), počítaná na hranicích `spans` stejně dlouhých polí; mezi nimi je rovná. Stejnou lomenou čáru používá model i kolize.
- `type`: `ford` (brod s plochými kameny, do 8 m), `log` (kláda, do 5 m), `plank` (prkenná lávka, do 9 m), `wood` (dřevěný most na pilotách, do 26 m), `stone` (kamenný obloukový most s pilíři, do 60 m), `draw` (padací most hradního příkopu, do 8 m). Šířky: 2,4 / 1,0 / 1,4 / 3,0 / 4,0 / 3,2 m.
- Znak `B` zůstává v mapě jen jako půdorys nad vodou (chůze, minimapa, testy). Je to vždy souvislý pruh šířky mostu mezi oběma břehy a každé `B` patří právě jednomu záznamu.

**Díly modelů** (tools/art/bridge_models.py → game/assets/models/). Osa mostu je místní Z, šířka X, Y = 0 je horní plocha paluby. Díl pole sahá v Z od −S/2 do +S/2 a na obou koncích navazuje na další bez mezery. Hra ho podél osy natáhne nejvýš o ±20 % a zkosí podle sklonu paluby (svislice zůstanou svislé). Pilíř má střed v z = 0 a stojí na hranici dvou polí. Opěra má hranu mostu v z = 0 a pokračuje do břehu ve směru +Z.

| Díl | S | Obsah |
|---|---|---|
| `bridge_log` | 4 | dvě až tři otesané klády, šířka 1,0 |
| `bridge_plank` | 3 | dva trámy, prkna napříč, zábradlí na jedné straně, šířka 1,4 |
| `bridge_plank_pier` | – | dva kůly do −5 |
| `bridge_wood` | 4 | podélné trámy, prkna napříč, jednoduché zábradlí po stranách, šířka 3,0 |
| `bridge_wood_pier` | – | řada pilot do −8, příčný práh, vzpěry |
| `bridge_wood_end` | – | opěra z trámů a kamene, z 0 až 1,2, do −3 |
| `bridge_stone` | 6 | jedna klenba (spodek vrcholu −0,45, pata −2,2), čelní zdi, dlažba, parapet 0,75 m; průchozí šířka 4,0, vnější 4,7 |
| `bridge_stone_pier` | – | pilíř tloušťky 1,2 s ledolamy na obou stranách do −9 |
| `bridge_stone_end` | – | opěra s křídly a koncovými sloupky parapetu, z 0 až 2, do −4 |
| `bridge_draw` | 4 | dřevěná deska s kováním, u z = −2 dva sloupy s řetězy k desce, šířka 3,2 |
| `ford_stones` | 2 | ploché kameny, horní plochy v Y 0 až −0,06, šířka 2,4 |
| `retaining_wall` | – | nízká opěrná zeď, délka 2 podél X, koruna Y = 0, do −2,5 |

## D-257 – Hradní kopce, reliéf a domy jako ve skutečném středověku

Města stojí na rovině, hrad na přirozené ostrožně (`spur` v kingdoms.py): široká mírná pata, cesta k bráně z přístupné strany, strmá nejvýš jedna až dvě strany. Na strmém svahu jsou skály, sad a vinice, ne domy (`mild`, hranice STEEP). Hrad Města Funkcí je na východním břehu řeky, město pod ním má most v ose brány. Citadela má dál tři okruhy hradeb, dolní město je skoro ploché. Palác Hlavičkova města stojí na ostrově s kamenným obloukovým mostem od východní brány. Z jižních bran Citadely a Hlavičkova města vede silnice ven.

Průčelí domu nesmí mířit do dvorku souseda, do hradby ani do stromu (`GridWorld.street_rotation`; dvorek `h` se dřív počítal jako ulice a dveře stovek domů vedly do zdi). Stejné pravidlo má audit i `Kingdom.doors`, který domu bez přístupu prošlápne vchod, nebo ho nahradí zahradou.

Krajina světa nemá svislé schody: `relax_slopes` (water.py) rozloží skoky mezi sousedními vrcholy do svahu, voda, cesty a stavby se přitom nehýbou. Šum reliéfu se pokroutí, aby jezera a hřbety neměly rovné hrany podle os. Svah přes 1,1 m/m je kamenitý. Osady stojí nejblíž 34 m od řeky a 60 m od jezera.

## D-258 – Řeky a silnice světa

Řeky (water.py `trace_courses`, `shape_courses`, `draw_courses`, `shape_valley`) jsou hladké čáry nad sítí odtoku: v rovině meandrují, v horách jsou užší a rovnější, šířka roste s povodím, přítok se vlévá šikmo po proudu, vnitřní strana zákrutu má štěrk a podél řeky je niva. Tok se drží dál od hranic a výjezdů regionů. Řeka, která regionem protéká, začíná z přirozeného toku (`capture_rivers`), ne z ničeho. Tůňky vznikají jen na rovině s odstupem od řek a svahů. Láva je jen v samotné Paměťové výhni, řeky kolem ní jsou voda.

Silnice (roads.py) hledá trasu po souši s mírným stoupáním a odstupem od vody. Řeku přejde jen v místě, které `crossings.candidates` uznalo za vhodné: osa nejvýš 16° od kolmice na proud, pevné břehy, další most nejblíž 70 m. Vedlejší cesty království se napojují na nejbližší silnici. Odlehlé kusy přírody spojí `crossings.link` brodem, kládou nebo lávkou, jezera se obcházejí. `tools/maps/audit.py` data kontroluje (mosty, řeky, domy, cesty, sklony, dosažitelnost).

Hladina se počítá najednou pro celou síť (`settle_water`): voda klesá po proudu, prudší místo je peřej (`RAPIDS`, u mostů zakázaná), jezero je vodní plocha s poloměrem nad 11 m (`LAKE`) a řeka nestojí nad sousední zemí regionu (`RIM`). Tok drží údolí i na bočním svahu (`course_level`) a pramen má tůň s kameny. Kořist a efekty kouzel vzniklé pod mostem zůstanou pod ním (`GridWorld.grounded_below`). Uložená pozice ve zdi, ve vodě nebo na hraně mostu se posune na nejbližší volné místo (`nearest_walkable`).

## D-259 – Modely jako uzavřená tělesa a stavby se základem hluboko v zemi

Model se skládá jen z uzavřených vypuklých těles (`tools/art/lowpoly.py`: box, cylinder, tube, beam, rod, loft, prism, sheet, blob, gable_roof). `cull_disabled` ani obrácená druhá plocha se na silných věcech nepoužívá. Při zápisu `prune` vyřadí jen plochy zakryté jiným tělesem, `settle` rozsune plochy ležící v jedné rovině a `foundation` prodlouží půdorys každého tělesa stojícího na zemi jako plný hranol: domy, hradby, věže a brány 8 m, velké hrady a katedrály 12 m, drobnosti 3 m. Nová stavba základ dostane sama; výjimky jsou vyjmenované s důvodem v `LOOSE`.

Střecha má bednění, krokve, řady krytiny po spádu, okapovou hranu, hřeben a štíty. Zeď pod zemí a sokl mají v shaderu kamenné řady, sluneční světlo se od země mírně odráží zespodu (`ground_bounce`), takže podhled ve stínu není černý.

Dům stojí ve výšce terénu před dveřmi (`GridWorld.house_base`), nejvýš 0,9 m nad nejnižším rohem, vodní mlýn 2 m. Generátor mapy mu při větším rozdílu srovná plácek (`door_pads`).

Hlídají to dvě trvalé kontroly:
- `tools/art/audit_models.py` pouští na každý model paprsky z 90 směrů koule a zblízka pod převisy. Test `test_model_audit` selže, když je díra nad 0, nebo když se .glb změní bez nového auditu.
- `game/tests/foundation_survey.gd` (test `test_foundations`, výpis `game/tools/foundation_check.gd`) projde všechny stavby světa, asi 916 tisíc, a porovná jejich spodek s terénem i s hrubým terénem dálky.

## D-260 – Veřejné aktualizace bez účtu

Spouštěč i instalátory čtou manifest `tools/install/release.tsv` z veřejné větve `main` a archivy z GitHub Releases přes HTTPS, bez GitHub CLI a bez přihlášení. Manifest má dál přesně tři pole oddělená tabulátorem (tag, SHA-256 archivu Windows, SHA-256 archivu Linux) a cesta ani jména balíčků se nemění, protože je čtou i starší spouštěče. Oba archivy obsahují v `CodeMage/launcher` novou verzi spouštěče; hra ho při startu vymění, takže další změny spouštěče dojdou k hráčům samy. Neúplné stažení nebo špatný součet se zahodí a spustí se poslední funkční verze.

Spouštěč v0.1.17 až v0.1.35 stahoval přes `gh`. Kdo `gh` nemá, potřebuje jednou nový instalátor do stejné složky; uložené hry jsou mimo ni. Spouštěče v0.1.10 až v0.1.16 čtou veřejnou adresu a aktualizují se samy.

Před vydáním se spouští `python tools/install/test_update.py`, který projde aktualizace proti místnímu serveru (`CODEMAGE_UPDATE_BASE`).

## D-261 – Lodě, mola a přístavy

Trup je skořápka z příčných řezů s překládanými prkny (`tools/art/boat_models.py`): veslice, nákladní prám, rybářská loď a kupecká loď podle hanzovní kogy, každá ve 2–3 variantách. Molo se skládá jako most z polí na kůlech, které sahají pod dno (`jetty`, `jetty_pier`).

O umístění rozhoduje `tools/maps/harbours.py` z hloubky, šířky a směru vody a zapisuje `world.harbour.json`: loď kotví u břehu nebo mola po proudu a je uvázaná lanem ke kolíku. Stožár nesmí tam, kde by neprošel pod mostem. Znaky `\uE1B0`/`\uE1B1` v mapách krajů zůstávají jako kotviště a ve světě se mění na vodu. Po jezerech pomalu krouží několik lodí s napnutou plachtou.

Ve hře loď staví `Boat` (`game/scripts/world/boat.gd`). Houpe se jen model, kolize stojí, aby hráče neodhodila. Lano vede ke skutečné špičce modelu. Na veslici a prám se dá vylézt.

## D-262 – Kolik detailu modely unesou a kdy je předmět model

Podrobnosti patří tam, kde se na ně hráč dívá zblízka: dům má 1 300 až 3 800 trojúhelníků, brána 2 600, katedrála asi 12 000, velký hrad 29 000 až 36 000. Věci kreslené po tisících (stromy, keře, pole, živý plot, hradba) zůstávají zhruba na původním počtu a detail nese tvar: chomáče listí, trsy obilí, kvádry v řadách.

Varianty se liší tvarem, ne jen barvou. Platí to i pro truhly (každý druh má vlastní stavbu a víko), stánky, kašny, vršky radnic, venkovskou bránu a věž, veslice a ovocné stromy. U domů: Vesnice má šest vlastních stavení (chalupa, patrový dům, chalupa s chlívkem, dům se zápražím, s pavlačí a s chlebovou pecí) a městské domy mají zadní průčelí podle varianty. Co stojí ve světě jako předmět, je model z `tools/art/` (`event_models.py` pro předměty událostí a síň souboje), ne hranoly skládané ve skriptu; skript přidává jen kolizi, světlo a pohyb.

Kolize odpovídá tomu, co je vidět: do podloubí radnice se dá vejít, má proto samostatné sloupy, sokl a tělo za nimi (`_add_town_hall_colliders`), ne jeden kvádr.

Volné věci bez základu (`LOOSE` v `lowpoly.py`) mají dno a kameny s keři sahají 0,35 až 0,55 m pod zem, aby na prudkém svahu neodstávaly.

Pořadí generátorů: `models.py`, `kingdom_models.py`, `bridge_models.py`, `boat_models.py`, `event_models.py`, potom import a `audit_models.py --write`. Syté barvy (vitráže, praporce, zlacení) nedostávají v shaderu kamennou texturu.

## D-263 – Testy a nástroje nikdy nesahají na data hráče

Hra spuštěná se skriptem (`-s`, `--script`) ukládá do `user://nastroje/`, testy GUT do vlastních souborů. Platí to pro uložené hry, nastavení, grimoár i projekty překladače (`Settings.data_root()`). Nový nástroj se proto smí pustit i na počítači, kde se hraje.

## D-264 – Hra pro slabší notebooky

Cílový stroj je notebook s grafikou v procesoru (Dell Latitude 7320 Detachable, 1920×1280). Pravidla:

- **Jeden vykreslovač pro všechny** (Mobile). Shadery světa jsou rozdělené podle toho, co opravdu potřebují (`toon_solid`, `toon_ground`, `toon_grass`, `toon_far`, společný základ `toon_core.gdshaderinc`).
- **Tři kvality v jedné tabulce** (`GraphicsDetail.LEVELS`): rozlišení 3D obrazu, dohledy, hustota trávy, zjednodušení modelů. Text a rozhraní mají vždy plné rozlišení. Nový drobný předmět dostává dohled přes `Visual.vanishing`, nic se nevypíná natvrdo ve scéně.
- **Volba kvality**: první spuštění na grafice v procesoru přepne Vyváženou na Výkon, a to jednou i u starších nastavení (`graphics_detected`). Další volbu hráče už hra nemění.
- **Plynulost hlídá `SmoothFrames`**: když grafika nestíhá 60 snímků, sníží rozlišení 3D obrazu (nejníž 0,45), po čase ho zkusí vrátit. Na tahání z procesoru nereaguje, tam by nižší rozlišení nepomohlo.
- **Svět staví vlákno na pozadí** (`WorldTerrain`). Vlákno nikdy nečte z disku a nesahá na sdílené materiály, vše načte předem hlavní vlákno; mezipaměť `Visual` chrání zámek. V režimu bez obrazovky se staví rovnou, protože náhradní vykreslovač Godotu 4.7 není pro vlákna bezpečný.
- Vykreslovač Mobile zvládne na jeden model nejvýš 8 světel. Zem se proto při více než třech lampách dělí na díly 8×8 m, do počtu patří i lampy těsně za hranicí bloku.
- Nepřátelé daleko od hráče odpočívají, mimo boj a dohled se nepočítá jejich pohyb ani animace.

Měří `game/tools/perf_bench.gd`. Síně soubojů (soud, Paměťová výheň) stojí mimo krajinu; výšku v nich určuje `GridWorld.hall`, jinak pojistka proti propadnutí vracela hráče na začátek oblasti.

## D-265 – Uložené hry jako v ostatních hrách

- Pozic je libovolně mnoho, každá má obrázek z hry, místo, úroveň, odehraný čas, datum a volitelné jméno. Seznam se řadí od nejnovější a záložky oddělí vlastní uložení od automatických.
- **Pokračovat** v hlavním menu načte nejnovější pozici. Rychlé uložení F5 a načtení F9 (klávesy jdou změnit) mají vlastní místo a F9 se neptá. Na ovladači tyto dvě akce nejsou.
- Automatické uložení zůstává jedno pro každý jazyk. Když by nová hra přepsala rozehranou, nebo je poslední uložení starší než 10 minut, dosavadní se odloží mezi tři zálohy. Přednostně ustoupí nejstarší záloha stejné hry. Když pozici jiné hry nejde odložit (soubor drží třeba antivirus), automatické uložení se vynechá a cizí pozice zůstane. Pozice bez čísla hry z dřívějších verzí se berou jako různé hry.
- Poškozená pozice se buď celá odmítne, nebo celá načte, rozehranou hru nikdy nezmění napůl.
- Starší uložené hry se otevřou beze změny, jen jejich odehraný čas začíná na nule a obrázek přibude při příštím uložení.
- Mazání a přepsání se ptá, přepsání jde vždy z tlačítka u vybrané pozice.

## D-266 – Jednotný vzhled všech oken

Pravidla jsou v [UI.md](UI.md). Shrnutí: jeden motiv místo stylů v každém okně, jedna lišta oddílů, seznam vlevo a podrobnosti vpravo, nejvýš jedna hlavní akce, písmo jen 22/33/44/66. Postava má sloty kolem postavy a kartu vybraného předmětu s porovnáním. V obchodě se nejdřív vybírá a teprve potom kupuje, takže jedno kliknutí neutratí zlato.

## D-267 – Velikost rozhraní na každém monitoru

- Rozhraní je navržené pro 1920×1080 a musí se vejít do 1280×720. Větší obrazovce ho zvětší celé `content_scale_factor` (`Settings.fit_interface`): podle výšky okna a podle zvětšení, které má hráč ve Windows. 4K monitor má 2×, 2560×1440 1,5×, malý jemný displej notebooku 1,5×.
- Násobek jde po polovinách, aby pixelové písmo zůstalo ostré, a nikdy nenechá oknům méně než 1280×720. Totéž platí pro ruční volbu, takže si hráč nemůže nastavení zvětšit mimo obrazovku.
- Kód rozhraní počítá v logických jednotkách (`get_viewport_rect().size`), nikdy ne ve skutečných pixelech okna.
- Stav, kouzla, mapa, úkol a zprávy mají vlastní velikost (`Settings.hud_size`, 50 až 200 %). Když se nastavené velikosti na obrazovku nevejdou, HUD je zmenší, části se nikdy nepřekryjí.

## D-268 – Další programovací jazyky

- Nová hra nabízí i JavaScript, C#, Javu, C a SQL. Svět, příběh, souboje a odměny jsou společné, podle jazyka se mění úkoly, jejich zadavatelé a místa, výuka, příručka, kouzla bossů i háčky výbavy. Jazyk patří k uložené hře a během ní se nemění.
- Kód hry se neptá na konkrétní jazyk. Vlastnosti jazyka popisuje `profile_<id>.gd` a čte je `CodeLanguage`, úkol nese klíč `code_language`. Další jazyk znamená profil, interpret a obsah, ne podmínky po celé hře.
- Každý nový jazyk má vlastní interpret v GDScriptu se společným základem `lang_runtime.gd`. Hra nikdy nespouští cizí překladač ani proces, na počítači hráče nemusí být nic nainstalované. C# a Java sdílejí jeden interpret se dvěma nářečími, protože se liší hlavně knihovnou a drobnostmi zápisu.
- Podmnožina musí být platný kód skutečného jazyka a dávat stejný výsledek. Interprety se porovnávají s node, gcc, JDK 25, .NET 9 a SQLite, vzorová řešení a výpisy úkolů ověřuje `verify.py`. JavaScript podporuje `Promise` a `async`/`await`. Časovače používají simulovaný čas a fronta se vyprázdní hned po doběhnutí programu.
- Obsah se nepřekládá z C++. Každý jazyk má osnovu podle toho, co je pro něj typické (C ukazatele a paměť, C# LINQ, Java kolekce a rozhraní, JavaScript uzávěry a objekty, SQL spojování a okna). Píše se v `tools/data/languages/<id>/*.py`, JSON ve hře je vygenerovaný.
- C++ a Python mají polní úkoly původní, aby se nerozbily uložené hry. Ostatní jazyky viz D-269.
- SQL nemá funkce ani cykly: kouzlo čte tabulky světa a akce vkládá do tabulky `actions`, více řádků z jednoho dotazu hra bere jako cyklus. Pořadí řádků se v úkolech hodnotí, jen když je zadání chce.

## D-269 – Další jazyk je jiná hra

- Kdo dohraje jeden jazyk, nemá v dalším hrát totéž s jiným zápisem. Svět, mapy, bossové a hlavní postavy zůstávají, protože drží hru pohromadě. Mění se všechno kolem nich: kódové úkoly, jejich příběhy, polní zadavatelé, místa a velký příběh.
- Každý z pěti nových jazyků má vlastní cech s příběhem přes všech 17 oblastí ([LANGUAGE_STORIES.md](LANGUAGE_STORIES.md)): C stroj pod královstvím, JavaScript putovní divadlo, SQL detektivka, C# turnaj, Java obchodní kompanie. Liší se i tím, co hráč nejčastěji dělá. Za poslední kapitolu je památka, předmět s vlastností, kterou jiné vybavení nemá.
- Polní úkoly nového jazyka jsou vlastní (`game/data/languages/<id>/field_quests.json`), ne přetextované ze společných. Místa se berou z původního katalogu, protože u nich je ověřená dostupnost, a rozdělí se v každém jazyce jinak. Součet odměn oblasti je stejný, takže obtížnost bossů platí dál.
- Nové druhy úkolů jsou hledání, obrana a hádanka z kódu (`field_errand.gd`), lov může mít pojmenovaného vůdce. Hádanka jde řešit znovu, po chybě dá radu.
- C++ a Python se nemění.

## D-270 – Monstra po celé mapě a nové druhy

- Monstrum v terénu nesmí vypadat jako boss. Všechna kromě slizů a bandity mají vlastní kresbu v `tools/art/beasts.py`, bossové zůstávají v `bosses.py`. Druhy, značky v mapách a jména původních monster se nemění, visí na nich úkoly a uložené hry.
- Ručně rozmístěné smečky stačí pro regiony, ne pro svět 2 × 2 km. Krajina je proto rozdělená na políčka 24 × 24 m a obsah políčka se počítá z jeho souřadnic (`WildSpawner.pack_of`). Nic se neukládá do mapy ani do uložené hry. Ve hře jsou jen smečky do 74 m od hráče, nejvýš 26 až 40 monster podle kvality grafiky.
- Zabité monstrum se vrátí po 8 minutách, a to jen když je hráč pryč. Nikdo se neobjeví blíž než 26 m od hráče.
- Druh určuje krajina (louka, les, hory, břeh, písek, bažina) a nálada blízkého regionu (temno, oheň). Sílu omezuje pořadí nejbližšího regionu v příběhu: u Vesnice žijí jen slabá monstra.
- Nové podoby v `bestiary.json` nemají značku mapy a hledají se podle id. Značky 0xE100 až 0xE15F se nesmí posunout.
- Kobra, bludička, rarach a zírač střílejí. Míří tam, kde hráč stál při nápřahu, takže se dá uhnout.

## D-271 – Pevné truhly

- Truhla má kolizi jako bedna. Zapne se, až když v ní hráč nestojí, aby ho neuvěznila po načtení staré pozice nebo po porážce bosse. Kontrola map: žádná truhla neuzavírá průchod.

## D-272 – Města a vesnice bez monster

- Zástavba je okolí obytných domů do 9 m a dlažba do 22 m od nich (`GridWorld.is_settled`). Monstrum z mapy, které by tam stálo, se při načtení postaví na nejbližší volné místo venku. Mapy se kvůli tomu nemění.
- Monstrum do zástavby nevejde ani při pronásledování, a když je hráč uvnitř, nechá ho být. Odhozené dovnitř jde zpátky ven.
- Výjimka jsou souboje, které hráč nebo úkol vyvolá přímo ve městě (prokletá truhla, poplašný zvon). Jinak by nešly dohrát.

## D-273 – Živá města a obchodníci

- Velká města měla stovky domů, ale postavy jen v původním rohu mapy. Obyvatele, obchodníky a městské úkoly rozmístí `tools/data/town_life.py` podle hotových map a obsahu v `town_content.py`. Píše `game/data/towns.json` a `town_quests.json`, mapy ani příběhové postavy se nemění.
- Městské úkoly (28, `town: true`) jsou bez kódu a stejné ve všech jazycích. Jdou plnit hned po příchodu, i když hráč do města došel rovnou z Vesnice. Lov je vždy za hradbami, ve městě monstra nejsou (D-272).
- Každý obchodník má vlastní zboží a vlastní výhodu (`Market`). Město dál v příběhu vede silnější a dražší výstroj: Město Funkcí neobvyklou až epickou, Citadela vzácnou až legendární, Hlavičkové město epickou až mýtickou. Jinde stojí jeden potulný kupec.
- Epickou, legendární a mýtickou výstroj je v obchodě vidět hned, ale prodají ji až po dokončení 4., 7. a 11. oblasti. Bohatý začátečník tak nepřeskočí bosse.
- Nabídka se mění po 20 minutách hraní a počítá se ze jména obchodníka, oblasti a času, do uložené hry jde jen to, co si hráč vzal. Nic se nedá koupit a jinde prodat dráž, hlídá to test.
- Lektvary jsou nové: klávesy H a G, nejvýš pět od každého a 8 sekund mezi nimi, aby nenahradily obranu u bossů.
- Lidé ve městech jsou jen kolem hráče (nejvýš 10, 18 nebo 26 podle kvality grafiky), nemají kolizi a nic neukládají.

## D-274 – Monstra oblastí a síla podle příběhu

- Každá ze 17 oblastí má vlastní monstrum (`tools/art/natives.py`, 8 snímků na pohyb, úder i smrt). Kolem oblasti tvoří asi 42 % smeček, zbytek zůstává společný podle krajiny.
- Divočina sílí s pořadím nejbližší oblasti v příběhu: životy o 6 %, poškození o 3 % a zkušenosti o 8 % za oblast. Úder je vidět dopředu, snímek dopadu odpovídá konci nápřahu.

## D-275 – Střely monster jdou hacknout

- Každá druhá salva střelce letí jako hackovatelné kouzlo (`game/data/monster_spells.json`, šest kouzel v sedmi jazycích). Těžší kód přichází až s pozdější oblastí. Naráz jsou ve vzduchu nejvýš dvě.
- Drak střílí tři střely, hackovat jde jedna. Výška letu se počítá od země pod hráčem, protože krajina není rovná jako aréna.

## D-276 – Nová pravidla hackování

- Hra při hacku úplně stojí a časový limit zmizel, u bossů i u monster. Měnit jde cokoliv, omezují to jen Hack Points (počítají se slova, ne řádky).
- Učeň vidí zvýrazněné řádky [EDIT] a nápovědu. Kouzelník a Arcimág nevidí nic a místo si najdou sami.
- Kód, který nejde přeložit nebo nevrátí kouzlo, vybuchne hráči v rukou silou původního kouzla. Kód, který dává smysl, letí dál i se silou 0, jen neublíží. Pád za běhu (dělení nulou, přetečení, nekonečný cyklus) kouzlo zničí ve vzduchu, protože přesně tohle učí nápovědy bossů.
- Omráčí jen odraz, a to každého bosse i monstrum. Kouzlům oblastí 2 až 9 proto `tools/data/reflect.py` doplňuje sesílatele a řádek s cílem ve všech jazycích. Odražená síla je nejvýš dvojnásobek původní.
- Každý element má vlastní výbuch (`tools/art/explosions.py`), jeden sprite bez částic.
- Elementy sílí v pořadí učení (5 % za stupeň) a každý naučený přidá 3 % všem kouzlům (`balance/elements.json`, `growth`).
- Hackovací úkoly od postav si nechávají zamčené řádky, protože hodnotí konkrétní dovednost.

## D-277 – Lidé při práci, veslice a plavec po pás

- 29 řemesel a zábav má vlastní animaci (`tools/art/workers.py`, `trades.py`). Kdo kde pracuje, počítá `tools/data/work_life.py` nad hotovým světem a píše `game/data/work_life.json`. Spouští se po `town_life.py`. Velké město má 80 až 135 pracujících, vesnice kolem 13, osada nejvýš 6.
- Pracují u cest a ne za domem, který by je kameře zakryl. Městem chodí dvakrát víc lidí než dřív a chodci jsou nově i ve 12 osadách.
- Ve hře stojí jen lidé kolem hráče: nejvýš 8, 14 nebo 22 pracujících a 12, 24 nebo 36 chodců podle kvality grafiky. Pracující je jeden sprite bez kolize a bez výpočtu ve snímku.
- Po řekách a jezerech pluje 14 veslic s lodníkem. Trasa vede jen po volné vodě mimo mosty, mola a jiné lodě. Poloha závisí jen na čase, hráč se může svézt. Plachetnice mají posádku.
- Plavec je ve vodě po pás a kraulem plave, na místě šlape vodu. Hůl si v hloubce dá na záda a na břehu zase do ruky (řady `swim`, `tread`, `stow`, jen hráč, i se všemi vrstvami výstroje). V první osobě plavou ruce před očima. Při plavání nejde kouzlit; hackovat ano, hra při tom stojí. Klesá jen obrázek (`Player._sink`), fyzika plavání (D-255) se nemění, takže u břehu i pod mosty platí totéž co dřív.

## D-278 – Těžší monstrum, lepší kořist

- Kořist v divočině určuje oblast, kde monstrum žije, ne jen postup v příběhu: každá další přidá 1 % k šanci na epický, legendární i mýtický předmět a 10 % zlata.
- Počítá se nejvýš tři oblasti před postupem hráče. Kdo na začátku doběhne na konec světa, výstroj z konce hry tam nezíská.

## D-279 – Přes 160 druhů monster

- Divočina má 162 druhů místo 47. Nejsou to barevné varianty, každý má vlastní kresbu a pět animací po osmi snímcích (`tools/art/wildlife.py`, `casters.py`).
- Vlastnosti, jména a domovy jsou v tabulce `tools/data/species.py`, která píše `game/data/monsters/species.json`. `Enemy.KINDS` je spojuje s ručně psanými druhy, `wild_spawner.gd` podle nich doplňuje krajiny. Nový druh = kresba a jeden řádek tabulky.
- Velikost rámečku a nápřah si tabulka bere z kresby, rána proto padne vždy na snímek úderu.
- Síla má šest stupňů místo čtyř, takže nové druhy přibývají až do konce příběhu. Druhy, které v dřívější oblasti nežily, se objevují častěji.
- 61 nových druhů střílí, každý z devíti elementů aspoň tři. Žádný nestřílí elementem, který je jeho slabinou.

## D-280 – Kouzla monster nechávají následky a míchají elementy

- Středová střela monstra nechá po dopadu na zemi na chvíli stopu svého elementu: oheň hořící zem, led krystaly a zpomalení, vítr odhodí (`monster_magic.gd`). Stopa zraňuje jen hráče a až po půl vteřině, takže se dá uskočit nebo přeskočit.
- 29 druhů míchá dva elementy (`mix` v tabulce druhů). Vznikne stejná reakce jako u hráče, například oheň a led dají páru. Platí pro všech 16 dvojic.
- Nová stopa nahradí tu pod sebou a najednou jich je nejvýš šest. Zranění se nesčítá a postava zůstane vidět. Mraky a smrště jsou ze stejného důvodu průhledné.
- Kouzla monster nemají popisek reakce, na přání zadavatele. U hráčových kouzel zůstal.
- Ve městech a vesnicích stopa nevznikne.

## D-281 – Tvar střely podle monstra

- 31 tvarů střel (nota, trojzubec, mince, lebka…) kreslí `tools/art/shots.py`, přiřazení druhům je v `monster_shot.gd`. Barvu a stopu dává element, takže slabina i odraz se čtou jako dřív.
- Stejný tvar má i střela, kterou jde hacknout.

## D-282 – Ukázková videa dovedností a míchání

- Strom dovedností nemá postranní panel. Po najetí na uzel se vedle něj ukáže karta (`skill_card.gd`): video, úroveň, cena, předchozí dovednosti a tlačítko Naučit se. Kliknutí ji připne.
- Příručka má kapitolu Míchání kouzel: všech 16 dvojic s videem, výsledkem, radou, kdy se hodí, a kódem ve zvoleném jazyce. Skládá se z dat reakcí (`use` v `skills_content.py`), takže nová reakce v ní nechybí.
- 68 videí (43 dovedností, 16 reakcí, 9 stop elementů) natáčí `game/tools/clips.gd` z první osoby na rovné louce bez HUD, `tools/art/build_clips.py` je rozstříhá. Po změně vzhledu kouzla se dá přetočit jen vybraná ukázka.
- `ClipPlayer` přehrává jen videa ve viditelné části okna, aby příručka nezatížila slabší počítač.
- Oblasti a reakce hráče mají stejný vzhled jako kouzla monster (`MonsterMagic.show_look`). Zásahy se nezměnily.
- Hoření, zmrazení a omráčení jsou na monstru vidět jako plamínky, led a hvězdičky (`status_look.gd`).
- Karta píše příklady i názvy elementů v jazyce hry (`codes` skládá `skills_content.py` z C++ vzoru, test je v každém jazyce přeloží).
- Na ovladači se mezi oddíly přechází tlačítky LB a RB a strom dovedností jde projít bez myši.
- Hráče ve městě nezraní ani střela nebo rána, kterou monstrum začalo venku (`Enemy.spares`). Souboje vyvolané úkolem ve městě platí dál.
- Víc stop kolem hráče zraňuje stejně často jako jedna.

## D-283 – Zopakování úkolu bez nápovědy

- Úkol s poslední nápovědou se nepočítá do procvičení. Pojmy s přesně třemi úkoly (switch, reference a dalších 11) tak šly jednou nápovědou navždy pokazit a boss zůstal zamčený.
- Takový úkol jde v deníku zopakovat od zadání a bez nápověd (`Quests.can_retake`). Započítá se a hráč dostane druhou polovinu odměny. Text před bossem řekne, který úkol zopakovat. Pomůže i starším uloženým hrám.
- Úkol s poslední nápovědou proto dává jen polovinu zlata a zkušeností. Hra na to předem upozorní.

## D-284 – Zvládnuto znamená zkoušku s odstupem

- Tři úkoly bez poslední nápovědy znamenají „procvičeno“ a stačí na bosse. „Zvládnuto“ dá až zkouška z nástěnky: vlastní kód bez nápověd, tři spuštění testů, nejdřív po čtyřech dalších úkolech. Další zkouška přijde po 8, 16, 32… úkolech, po neúspěchu po dvou.
- Neúspěch nikdy nezamkne bosse a nic nebere. Kdo titul Arcimág získal dřív, má ho dál.
- Poslední nápověda jazyků mimo C++ je kostra s mezerami místo celého řešení (`hint_skeleton.gd`). Celé řešení hra nabídne až po deseti neúspěších.
- Nástěnka platí 25, 45 a 60 zkušeností, tedy stejně jako úkoly ve světě.

## D-285 – Kniha cechu, jeden projekt přes celou hru

- V deníku je projekt o 17 krocích, v každé oblasti jeden. Krok se otevře s vlastním kódem hráče z předchozího kroku, nic hotového nedostane. Na konci má několik set vlastních řádků.
- Testy ověřují jen vstup a výstup, stavbu programu si hráč navrhuje sám. Každý krok zkouší i dřívější chování, takže se pozná, když nový kód rozbil starý.
- Vedení mizí: kroky 1 až 3 dávají hlavičku funkce, 4 až 10 popis a dvě nápovědy, 11 až 14 jednu, 15 až 17 žádnou a poslední je jen dopis zákaznice. Kostra ani řešení se u projektu nenabízí.
- Zadání a testy píše `tools/data/projects/ledger.py`, očekávané výstupy počítá vzorové řešení v Pythonu. Vzorová řešení jazyků jsou v `game/tests/projects`, do hry se nebalí.
- Projekt je nepovinný a příběh nezamyká. Krok jde splnit kdykoli po otevření své oblasti, i ve starší uložené hře.
- V C++ běží kroky 9 až 17 ve skutečném kompilátoru, krok 9 proto čeká na Bránu Překladače.
- Program projektu má strop 200 000 kroků místo 20 000. Po prvním nekonečném cyklu se další testy nespouštějí.
- SQL má vlastní knihu (`tools/data/projects/ledger_sql.py`): skript roste o pojmenované stránky, dotaz je pohled a data vlastní tabulka. Test pustí celý skript a kontrolním dotazem přečte jednu stránku, takže starší kroky zůstávají jako skryté testy.

## D-286 – Projekty mimo hru ve vlastní složce s Gitem

- Čtyři volitelné projekty v deníku: Vlastní dílna (po 10. kroku Knihy cechu), Kam mizí peníze? (zadání od nuly, po 17. kroku), Rezervace klubovny (oprava a rozšíření cizího programu) a Tvůj vlastní nápad. Poslední dává titul Mistr jazyka.
- Hráč píše ve svém editoru do složky `CodeMage/<jazyk>/<projekt>` v Dokumentech. Hra tam zapisuje jen na stisk tlačítka a existující soubor nikdy nepřepíše, novou verzi uloží vedle s příponou `.copyN`.
- Zkontrolovat zkopíruje zdrojové soubory do dočasné složky a spustí je skutečným překladačem nebo interpretem s právy hráče. Není to sandbox, zadání na to upozorňuje. Nástroje dodává D-295.
- Commity se čtou z historie `.git/logs/HEAD`, Git se nespouští. Počítají se různé nové commity a dny.
- U vlastního nápadu hra ověří jen to, co jde změřit (README, soubory, řádky, testy, commity, spuštění). Kvalitu posoudí hráč třemi otázkami.
- Projekty jsou nepovinné a příběh nezamykají. Zadání píše `tools/data/projects/outside.py`, cizí program jazyka patří do `game/data/projects/cizi/<jazyk>`.

## D-287 – Přesnost výzev C++ na nástěnce

U výzev vracejících char a long long porovnáváme výsledek hráče s výsledkem vzoru přímo v Godotu. Zpětný převod do CppLite měnil znak na řetězec a zužoval velká čísla. Výsledek musí mít stejný typ i přesnou hodnotu. Každá výzva s přeložitelnou chybnou kostrou má skrytý test, na kterém kostra selže.

## D-288 – Terénní úlohy podle učiva kraje

Každý kraj má devět různých oprav C++ pro místní učivo, poslední kraj opakuje předchozí látku. Každá oprava má alespoň dva viditelné a jeden skrytý test. Chyba v zadání se projeví už na viditelném testu. Místa, odměny a identifikátory zůstávají. Python přebírá z vlastní banky zároveň zadání, testy a pojmy, aby se hráči nezapočítávala témata z jiné úlohy. Generátory spouštěj v pořadí field_quests.py a python_field_lessons.py.

## D-289 – Projekty z více souborů ve všech jazycích

- Vlastní dílna učí dělit program do souborů, jenže interprety JavaScriptu, C#, Javy a C uměly jen jeden. Teď čtou celý projekt, takže „Načíst ze složky“ funguje i po rozdělení.
- Soubory mají v JavaScriptu oddělená jména. Zapomenutý import proto skončí chybou jako v Node, ne tichým úspěchem.
- C, C# a Java jsou v tom mírnější než skutečný překladač (seznam je v `docs/LANGUAGES.md`). Konečné slovo má kontrola skutečným nástrojem z D-286.

## D-290 – Kurz Pythonu má vlastní úkoly

- Python už není překlad úkolů z C++. Má 181 vlastních úkolů, 48 témat a 165 úloh do terénu, které učí Python tak, jak se v něm opravdu píše (slovníky, výjimky, soubory, třídy, testy, generátory). Příběh, postavy, místa a identifikátory úkolů zůstávají společné s C++, takže uložené hry fungují dál.
- Obsah píše `tools/data/languages/python` stejným nástrojem jako ostatní jazyky a hra ho čte z `game/data/languages/python`. Staré soubory `python_*.json` a generátory `tools/data/python_*.py` zanikly. Jména oblastí, seznam kouzel bossů a oprav bere `kit.py` z dat C++.
- Hotové úkoly zůstávají hotové. Rozepsaný kód ke starému zadání se převede podle D-293.
- Úloha na nástěnce smí mít čísla k dosazení i uvnitř seznamů a slovníků (`"{a}"` je tam číslo, jiný text zůstane textem).

## D-291 – Mezikroky 2. dějství C++

- Oblasti 11 až 17 mají v C++ 32 nepovinných menších úkolů (`rN_pM`, data v `game/data/practice/`). Vedou od jedné věci k celému programu, v oblasti 17 se po krocích staví jeden větší program. Úkol s otevřeným návrhem popisuje jen chování a příklady.
- Nezadává je hlavní postava oblasti jako povinnost: v rozhovoru má povinný úkol vždy přednost a k mezikroku vede odpověď „Máš něco menšího na procvičení?“. Nic na nich nezávisí a jdou dodělat i po dokončení oblasti, takže uložené hry a příběh se nemění.
- Rady v oblastech 10 až 17 už nedávají celé řešení. Píše je `tools/data/act2_practice.py`, který spouští `region1_content.py`; po něm je nutné spustit `boss_hints.py`.

## D-292 – Nové jádro interpretu Pythonu a cena kouzel

- Interpret Pythonu běží na vlastním bajtkódu a chová se jako CPython 3.12 (135 ze 137 dřívějších nálezů dává stejný výpis). Kurz Pythonu ve hře projde celý, včetně 280 jiných správných řešení.
- Jádro počítá kroky po celých příkazech, takže stejný cyklus stojí zhruba pětinu kroků proti ostatním jazykům. Limity úkolů jsou tím v Pythonu velkorysejší. Do many a cooldownu kouzla se krok Pythonu počítá čtyřikrát (`step_weight` v profilu jazyka), aby stejné kouzlo stálo ve všech jazycích podobně.
- Neumí: `bytes` a `encode`, `complex`, `async`, `except*`, moduly `decimal` a `logging`, `os.remove`. Kurz je nepotřebuje; projekty mimo hru běží ve skutečném Pythonu.

## D-293 – Verze zadání v uložené hře

- Když vydaný úkol dostane zadání, ke kterému starý kód neplatí, zvýší se jeho `revision` (kód jazyků v `kit.py`, terén C++ ve `field_tasks.py`) a s ní `Quests.ASSIGNMENTS`. Uložená hra si pamatuje, s jakou verzí vznikla.
- Rozepsaný kód ke staršímu zadání převede hra jednou při načtení: nahoře je nové zadání, starý kód zůstane pod ním v komentáři, nápovědy a neúspěchy začnou znovu. Hacky a otázky začínají od začátku. Hotové úkoly se nemění.
- Podle jména funkce v kódu to poznat nejde. Kniha cechu a dočasně přejmenovaná funkce tak hráči zakomentovaly i čerstvý kód.
- Hra z v0.1.41 a starší si nechá titul Arcimág podle tehdejších pojmů. Pojmy, které hotové úkoly dostaly až potom, má jako poznané, takže je nabízí nástěnka.

## D-294 – Python: mezikroky, malé programy a cesta ven ze hry

- Python má 25 vlastních mezikroků oblastí 12 až 17 na místech z D-291 (`tools/data/languages/python/mezikroky.py`). Zadavatel, oblast a odměny jsou společné. Jazyk bez vlastní varianty mezikrok nenačte a povinný úkol na mezikrok nikdy nečeká.
- Oblast 17 staví po krocích Půjčovnu, jiný program než zkouška oblasti. Krok s `continues` otevře vlastní soubory hráče z předchozího kroku.
- V každé z oblastí 3 až 9 je aspoň jeden malý celý program se vstupem a výpisem, aby program od nuly v oblasti 10 nebyl skok.
- Každý příkaz, který vzorové řešení potřebuje, hráč předtím vidí ve výkladu, v zadání nebo v prvních dvou nápovědách. Platí i pro nové úkoly.
- Příručka má v Pythonu oddíl „Python mimo hru“: instalace, spuštění souboru, `help()`, testy a virtuální prostředí.

## D-295 – Instalátor dodá nástroje všech jazyků

- Hráč v instalátoru zaškrtne jazyky, které se chce učit (nová instalace má zaškrtnuté všechny), a dostane jejich skutečný překladač nebo interpret a Git. Instalátor jde spustit znovu a další jazyky přidat. Ve Windows je v nabídce Start jako „CodeMage - jazyky“, v Linuxu u ikony hry jako „Přidat jazyky“.
- Když hráč hraje v jazyce, jehož nástroje chybí (zapomněl na ně, nebo přišel přes aktualizaci), hra zavolá svou přibalenou kopii instalátoru s `--tools` a seznamem toho, co chybí: jazyk, `git`, nebo obojí. Ta to stáhne na pozadí, hráč zatím hraje. Testy, editor ani hra bez okna nic nestahují.
- Stahuje se jen to, co hráč nemá. Git ne, když ho má v PATH. GCC hra sama nestahuje, když najde clang nebo Visual Studio. Stáhne ho až na hráčovu žádost (kontrola projektu, Znovu zkontrolovat C++), protože návody píšou `g++`.
- Archivy jsou přímo od vydavatelů s pevnou verzí a SHA-256 v `Installer.cs` a `CodeMage-Instalator-Linux.sh`: OpenJDK 25 (Temurin), .NET SDK 10, Node.js 26, ve Windows i Python 3.14, SQLite, GCC (WinLibs) a MinGit. Zbytek v Linuxu dodá správce balíčků. Nástroj se přesune do složky hry, až když projde součet a zkušební spuštění.
- Nástroje leží vedle složek s verzemi, takže je aktualizace hry nemaže. Systémová proměnná PATH se nemění, složky si do svého prostředí přidá jen hra. Terminál ve složce projektu proto otevírá tlačítko v deníku. V Linuxu mu hra předá složku i PATH skriptem `terminal.sh`, protože terminály GNOME prostředí hry nedědí. Hráčův vlastní Git má přednost, u jazyků má přednost verze od instalátoru.
- Chyba při stahování nástroje nezastaví instalaci ani hru. Instalátor na konci řekne, co se nepodařilo. Hra to sama zkusí znovu nejdřív za den a na hráčovu žádost nejdřív za deset minut, jinak by nástroj, který nejde přidat, stahovala při každém spuštění. Čas neúspěchu si pamatuje v `language_tools.json` u uložených her.
- Moc dlouhou cestu ve Windows pozná instalátor před stahováním (`--tools` vrátí 4). Kód 3 v Linuxu znamená, že zbytek musí doinstalovat správce balíčků.
- Starší balíček vedle instalátoru nevrátí novější nainstalovanou hru.
- Hra vypíná statistiky .NET pro programy, které sama spustí.

## D-296 – Filmové předěly z Blenderu

- Hra má filmové předěly vyrobené v Blenderu a přehrávané jako hotové video (Ogg Theora se zvukem, rozměry a dodání viz D-297). Blender potřebuje jen autor, hráči se nic neinstaluje. Závazná pravidla, postup a popis nástrojů jsou v `docs/CINEMATICS.md`.
- Zásady zadavatele: každý předěl je režírovaná filmová scéna (kamera vypráví, hloubka, světlo, živé prostředí, postavy hrají), ne záznam hraní. Odehrává se přesně v herním místě, kde se událost děje, navazuje na stav hry před filmem i po něm a postavy v rozhovoru stojí proti sobě.
- Skutečná místa: `tools/cinematics/export_location.gd` vyveze z Godotu svět scény (prolog, arény, výřez otevřeného světa) jako jednu síť s barvami a k němu popis – kde stojí hráč, postavy, boss, herní kamera, světla, slunce, mlha a obloha. `film.world.Location` z toho v Blenderu postaví totéž místo se stejnou denní dobou.
- Filmové podoby herních podkladů: postavy jsou 3D figurky z kvádrů s pixelovými texturami podle `LOOKS` (`puppet_art.py`), bossové jsou hranaté 3D modely z malovaných kvádrů (`creature_cast.py`); všichni mají černou obrysovou linku. Prostředí zůstává takové jako ve hře. Barvy jen z herní palety, stínování ve třech tónech jako ve hře.
- Jeden film = jeden soubor `tools/cinematics/scenes/<id>.py` s `META` (spouštěč, pořadí, titulky cs/en, zvuky, místa) a funkcemi `build` a `frame`. `build.py` vyveze místa, vykreslí snímky, přidá záři a zvuk a zapíše video a `game/data/cinematics.json`. Video i seznam jsou generované, ručně se neupravují.
- Ve hře filmy řídí autoload `Cinematics`: pustí dosud neviděné filmy daného spouštěče, pozná je podle značky `cine:<id>` v uložené hře a nabízí je v galerii hlavního menu. Bez seznamu nebo videa hra běží jako dřív. Film jde přeskočit a předěly jdou vypnout v nastavení. Před soubojem s bossem hraje film a po něm zkrácený herní nástup.
- Zvuk příběhových filmů a živlů je jen filmová hudba. Filmy bossů mají dramatickou hudbu, řev a skutečné filmové efekty. Kroky a hlasy zadavatel odmítl, řeč nesou titulky. Řev je složený z volných nahrávek skutečných zvířat (`CREDITS.md`) – výjimka z D-007, protože umělé hlasy zněly nepřirozeně.
- Filmy jsou jazykově neutrální (v obraze žádný kód, jen runy a světlo), protože je vidí hráči všech jazykových cechů. Nemění příběh, výuku ani souboje.
- Filmy živlů jsou vize u oltáře v prologu, protože živel se odemyká kdekoli ve světě. Arkána, oheň a led jsou známé od začátku, jejich film proto pustí první naučená dovednost v jejich větvi.
- Hra zatím nemá závěrečné titulky, takže film po titulcích hraje hned po závěrečném filmu.

## D-297 – Filmy ve vysoké kvalitě se stahují zvlášť

- Zadavatel chce filmy ostré a plynulé: 1920×816 a 144 snímků za sekundu. Dohromady mají asi 1,6 GB, proto nejsou v gitu ani v balíčku hry. Jinak by se stahovaly znovu s každou verzí.
- Každý film je samostatný soubor u vydání s tagem `films-N`. Seznam `tools/install/films.tsv` (kvalita, film, soubor, velikost, SHA-256, tag) dostává hra s sebou v `launcher/films.tsv`, takže ho chrání součet balíčku. Jméno souboru nese kousek součtu: po změně jednoho filmu se stahuje jen ten.
- Kvality jsou dvě, plná a úsporná (1280×544, 72 snímků za sekundu) pro slabší počítače a pomalé připojení. Theora se dekóduje na procesoru.
- Stahuje spouštěč přibalený ke hře (`--get-films full|small`) do složky `films` vedle verzí, stejně jako nástroje jazyků (D-295), ale s vlastním zámkem. Kód 5 znamená plný disk.
- Nový hráč si kvalitu vybere v instalátoru. Ten stáhne jen úvod, zbytek si hra dotáhne na pozadí. Kdo hru aktualizoval, toho se hlavní menu jednou zeptá. Později jde kvalitu stáhnout i přepnout v oddílu Filmy.
- Bez filmů hra běží jako dřív. Film, který v příběhu chyběl, galerie po stažení nabídne odemčený.

## D-298 – Hra bez myši na notebooku

- Notebooky vypínají touchpad, dokud hráč drží klávesy (ochrana proti dotyku dlaní). Pohled šel otáčet jen myší, takže za chůze nešlo mířit a při míření chodit.
- Q a R plynule otáčí pohled v obou pohledech kamery. Krátký stisk otáčí pomalu kvůli míření, podržení zrychlí. Jsou to samostatné akce `turn_left` a `turn_right` a jdou přemapovat. Gamepad má dál `camera_left` a `camera_right` po 90 stupních.
- 7, 8, 9 a 0 jsou druhé klávesy kouzel 1 až 4, aby levá ruka zůstala na pohybu.
- Kdo si Q, R nebo 7 až 0 dřív dal na jinou akci, tomu jeho volba zůstává.
- Zvláštní režim pro touchpad ani automatické míření nejsou, obtížnost soubojů se nemění.

## D-299 – Úvodní film i po volbě „Už znám základy“

- Úvodní film vypráví o světě a neučí, proto ho vidí i hráč, který přeskočí prolog testem. Hraje po úspěšném testu, před vstupem do vesnice.
- Jde přeskočit a vypnout stejně jako ostatní filmy.
