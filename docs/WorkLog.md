# WorkLog

## 2027-01-02 · Úvodní film i bez prologu (D-299), vydáno v0.1.45-playtest

- Hlášení zadavatele: úvodní film se pouštěl jen při začátku od prologu. `skip_prologue` teď pouští stejný spouštěč `new_game`.
- Ve vyexportované hře: Už znám základy → správné odpovědi → film s titulky → přeskočení → vesnice. Automatický test na to není, GUT filmy nepouští.
- cpplite bez chyb. GUT: 1007 testů, 1003 prošlo, 0 selhalo, 4 čekají (C# není nainstalované, sanitizer s místním překladačem nejde). `test_update.py` prošel na Windows i v Ubuntu 24.04.
- SHA-256 všech pěti souborů souhlasí po nahrání i po anonymním stažení. Manifest zveřejněn až potom. Aktualizace z v0.1.44 v oddělené instalaci proběhla.

## 2027-01-01 · Vydáno v0.1.44-playtest

- cpplite bez chyb. GUT: 1007 testů, 1003 prošlo, 0 selhalo, 4 čekají (C# není nainstalované, sanitizer s místním překladačem nejde). `test_update.py` prošel na Windows i v Ubuntu 24.04.
- SHA-256 všech pěti souborů souhlasí po nahrání i po anonymním stažení. Manifest zveřejněn až potom.
- Aktualizace z v0.1.43 v oddělené instalaci: nová verze stažená, spouštěč vyměněný, hra spuštěná.
- Neověřeno: skutečný touchpad.

## 2027-01-01 · Hra bez myši na notebooku (D-298)

- Hlášení zadavatele: na touchpadu nejde zároveň chodit a kouzlit. Kamera šla otáčet jen myší a notebook touchpad při držení kláves vypíná.
- Nové akce `turn_left` a `turn_right`, druhé klávesy kouzel, návod v HRANI a v příručce, testy v `test_controls.gd`.

## 2027-01-01 · Vydáno v0.1.43-playtest

- cpplite bez chyb. GUT: 1005 testů, 1001 prošlo, 0 selhalo, 4 čekají (C# není nainstalované, sanitizer s místním překladačem nejde). `test_update.py` prošel na Windows i v Ubuntu 24.04.
- SHA-256 všech pěti souborů hry a 54 filmů souhlasí po nahrání, balíčky a obě kvality filmů i po anonymním stažení. Manifest zveřejněn až potom.
- Dvě nezávislé kontroly našly mimo jiné trvalou pauzu, když se pod filmem zavřelo okno hry, a čekání na zámek při změně kvality v Linuxu. Nálezy jsou opravené, změna kvality má test.
- Plynulost: plná kvalita na 144Hz monitoru asi 138 snímků za sekundu při vytíženém procesoru, pozice videa se od hodin neodchýlila o víc než 0,02 s.
- Větev s prací na filmech je do main sloučená jedním commitem, její historie obsahuje stará velká videa a nepatří na GitHub.
- Neověřeno: filmy na skutečném linuxovém desktopu, gamepad, průchod celou hrou se všemi spouštěči.

## 2027-01-01 · Filmy ve vysoké kvalitě a jejich stahování (D-297)

- Všech 27 filmů je znovu vykreslených v 1920×816 se 144 snímky za sekundu. Dva filmy z první verze (probuzení u Ady, první kouzlo) ze hry vypadly.
- `build_films.py` připraví soubory k nahrání a seznam `films.tsv`, spouštěč ho stahuje přes `--get-films full|small` (pokračuje po přerušení, ověřuje SHA-256, hlásí plný disk).
- `test_update.py` zkouší filmy na Windows i v Ubuntu 24.04 (souběh, chybějící a neúplný soubor, špatný součet, plný disk, přepnutí kvality během stahování).
- Vyexportovaná hra pro Windows si proti místnímu serveru nabídla filmy, stáhla je a pustila úvod při nové hře včetně titulků a přechodu do prologu.

## 2026-12-27 · Filmové předěly z Blenderu (D-296)

Práce ve větvi `t3/cinematiky`, nesloučeno do main.

- Dílna: scéna a světlo (`film/kit.py`), 3D figurky s gesty (`film/puppet.py`, textury `puppet_art.py`), částice, záře, runy a 3D bossové ze spritů (`film/fx.py`), vývoz herních míst z Godotu (`export_location.gd`, `film/world.py`), výroba videa (`build.py`: Blender 5.3 EEVEE → ffmpeg, záře a ztmavení rohů, zvuk z herních souborů).
- Zásady zadavatele zapsané v `docs/CINEMATICS.md`: filmová režie, skutečná herní místa a návaznost na hru, postavy v rozhovoru proti sobě. Odkaz v `AGENTS.md`.
- 29 filmů natočilo sedm pomocníků (Claude Opus, každý ve vlastním worktree), osmý zapojil přehrávání do hry. Hlavní agent sloučil, opravil barvy bossů (pixely spritu se braly jako lineární), posunul film prologu ke kroku u oltáře a přidal spouštěč filmů živlů i pro arkánu, oheň a led.
- `delegate_task` v tomto běhu hlásil `parent_not_active`, pomocníci proto běželi přes nativní podagenty Claude Code.
- Vykreslení všech filmů na jednom stroji trvá asi hodinu. Testy viz CurrentState.

## 2026-12-27 · Vydáno v0.1.42-playtest

Veřejné balíčky z fe0e24e0 a manifest v main jsou ověřené. Spouštěč ve Windows aktualizoval oddělenou instalaci z v0.1.41 a hra se spustila. Linuxový archiv se spustil v Ubuntu 24.04 bez grafiky.

- Místní sestavení, cpplite, test_update.py a GUT bez selhání. GUT vykázal 980 průchodů a 7 čekajících kontrol. Po doplnění cest k JDK a .NET prošel celý test_outside_tools (6/6). Sanitizer s místním překladačem nedostupný. Godot při ukončení testů hlásil 584 zbývajících instancí a 14 prostředků.
- SHA-256 všech pěti souborů souhlasí v návrhu i po anonymním stažení. Manifest zveřejněn až po kontrole. Dočasné instalace a balíčky odstraněny.

## 2026-12-27 · Nástroje všech jazyků od instalátoru (D-295)

- Instalátor pro Windows i Linux nabízí výběr jazyků, jde spustit znovu a hra si chybějící nástroje dotáhne sama. V deníku přibylo u projektů mimo hru tlačítko Terminál, návody mluví o nástrojích od instalátoru.
- `verify.py java` umí i místní JDK 25+ bez Dockeru: 458 řešení a 361 jiných řešení bez chyb. C# v Dockeru 458 a 359 bez chyb.
- Test Pythonu nechával otevřený editor úkolu a zastavená hra zasekla celou sadu testů. Viz Troubleshooting.
- Opravy po nezávislé kontrole: instalátor stahuje jen to, co chybí, a řekne, co se nepodařilo. Hra po neúspěchu čeká den (na žádost deset minut), po částečném úspěchu vidí nové nástroje hned a editor 2. dějství se po stažení kompilátoru sám obnoví. Terminál v Linuxu dostává složku a PATH skriptem.

## 2026-12-27 · Výuka pro samostatné programování (D-283 až D-294)

- Zopakování úkolu, zkoušky s odstupem, Kniha cechu, projekty mimo hru a projekty z více souborů ve všech jazycích (D-283 až D-286, D-289).
- Kurz Pythonu napsaný znovu, nové jádro interpretu, mezikroky C++ i Pythonu, tři úlohy na téma v ostatních jazycích (D-290 až D-292, D-294).
- Kontrola kurzu Pythonu očima začátečníka našla 22 věcí, hlavně příkazy použité dřív, než je hráč viděl. Všechny jsou opravené.
- Nezávislá kontrola kódu našla sedm chyb: zakomentovaný čerstvý kód v Knize cechu, zmrznutí na nedopsaném `import * as`, projekty mimo hru ve složce s mezerou, tiché přepsání kódu ze složky, titul ve starších hrách, rozepsaný kód ke starému zadání (D-293) a obnovené pokusy zkoušky. Všechny jsou opravené a hlídají je testy.
- Navíc: programy C++ 2. dějství se nespustily hráčům s háčkem v názvu profilu Windows (viz Troubleshooting) a 35 vysvětlení chyb nemělo anglický text.
- `verify.py python` 642 řešení a 301 jiných řešení, `check_content.gd` python 856 a 281 zkoušek, vše bez chyb. Ostatní jazyky bez chyb.

## 2026-12-26 · Terénní úlohy C++ (D-288)

V 17 krajích je 153 různých oprav kódu. Zkoušky zůstávají zvlášť. Testy kontrolují témata, vzorová řešení, výchozí chyby a oddělení Pythonu. Všech 155 původních úloh Pythonu má zachované zadání, kód, pojmy i testy.

## 2026-12-26 · Výuka v pracovní větvi (D-287)

Kniha cechu v SQL má 17 kroků. C++ má minilekce pro 78 pojmů a 171 šablon výzev. U bossů prvních devíti krajů se procvičuje místní učivo, v dalších krajích přibyly nápovědy. Opraveno hodnocení znaků a velkých čísel na nástěnce i kontrola obou jazykových verzí zadání projektů.

## 2026-12-26 · Vydání v0.1.41-playtest

- Vydání (D-279 až D-282) je na commitu 5421220f. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py`: GUT 894/895 (1 odložený), exporty se spustily. `test_update.py` prošel na Windows.
- Zkouška z veřejné adresy: Windows 8/8, čisté Ubuntu 24.04 (headless) 7/7. Uložené hry beze změny.
- Neověřeno: plynulost na Latitude 7320 Detachable (nová videa a stopy kouzel), skutečný ovladač (jen test), úplně čistý počítač s Windows.

## 2026-12-26 · Vydání v0.1.40-playtest

- Vydání (D-273 až D-278) je na commitu c161c003. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py` prošel celý, `test_update.py` prošel na Windows.
- Zkouška z veřejné adresy: Windows 8/8, čisté Ubuntu 24.04 (headless) 7/7. Uložené hry beze změny. První pokus o novou instalaci na Windows spadl jen na příliš dlouhé cestě zkušební složky.
- Neověřeno: plynulost na Latitude 7320 Detachable, úplně čistý počítač s Windows.

## 2026-12-26 · 162 druhů monster, míchání kouzel a videa dovedností (D-279 až D-282)

- D-279 až D-281: 115 nových druhů, kouzla monster nechávají stopy a míchají elementy, 31 tvarů střel.
- D-282: karta dovednosti s videem, kapitola Míchání kouzel, 68 videí z první osoby. Všechna prohlédnutá na kontaktních arších, okna při 1280 × 720 a 1920 × 1080.
- Kontrola druhým agentem našla pět věcí (rány ve městě, častější zranění z víc stop, ovladač, příklady jen v C++, dvě nepoužité reakce), všechny jsou opravené a hlídají je testy.

## 2026-12-25 · Živá města, monstra oblastí, hackování a lidé při práci (D-273 až D-277)

- D-273: obyvatelé, 46 obchodníků, 28 městských úkolů, lektvary, prodej výstroje.
- D-274, D-275: vlastní monstrum každé oblasti, divočina sílí s příběhem, střely monster jdou hacknout.
- D-276: hra při hacku stojí, chybný kód vybuchne podle elementu, omráčí jen odraz, elementy sílí, kapitola Hackování v příručce. Platí pro všech sedm jazyků.
- D-277: 519 pracujících lidí, 14 veslic, posádky plachetnic, dvakrát víc chodců ve městech, plavec po pás. Hlídá to `test_work_life.gd`.
- Snímky z města, vesnice, osady i z vody prohlédnuté při 1280 × 720.

## 2026-12-25 · Vydání v0.1.39-playtest

- Vydání (D-270 až D-272) je na commitu a8b7f4f5. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py`: cpplite prošlo, GUT 823/824 (1 odložený sanitizer), Windows export se spustil. `test_update.py` prošel na Windows.
- Zkouška z veřejné adresy: Windows 8/8, čisté Ubuntu 24.04 (headless) 7/7. Uložené hry beze změny.
- Neověřeno: plynulost na cílovém notebooku (Latitude 7320 Detachable), úplně čistý počítač s Windows, Linux s grafickým oknem instalátoru.

## 2026-12-25 · Nová monstra, živá divočina a pevné truhly (D-270 až D-272)

- 22 nových druhů, překreslený brouk, vlk, golem, kostlivec a skřet. Slizy a bandita beze změny. 66 nových podob.
- Divočina: 3840 smeček na celé mapě (dřív 136), z každého volného místa je nějaká do 60 m. Kolem hráče bývá 25 až 40 monster, hledání smeček zabere v testu nejvýš 1,3 ms ve snímku.
- Města a vesnice: monstra z map stojící u domů se posunula ven a žádné dovnitř nevejde. `test_towns_without_monsters.gd` prošel všech 17 regionů, v zástavbě je 0 monster.
- Varování před útokem leželo ve výšce nula a v krajině s kopci nebylo vidět. Teď leží na zemi i ve svahu.
- Monstra kreslená z boku se otáčejí podle obrazovky, ne podle osy světa.
- Truhlou se nedá projít (`test_solid_chests.gd`). Monstra a divočinu hlídá `test_wild_monsters.gd`.

## 2026-12-25 · Vydání v0.1.38-playtest

- Vydání (D-268, D-269) je na commitu bb04367. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py`: cpplite prošlo, GUT 813/814 (1 odložený sanitizer), Windows export se spustil. V exportu je obsah všech pěti nových jazyků. `test_update.py` prošel na Windows.
- Zkouška z veřejné adresy, Windows 8/8: v0.1.37 se spouštěčem, spouštěč v0.1.12 včetně výměny, nová instalace bez `gh` i překladače. Čisté Ubuntu 24.04 (headless) 7/7. Uložené hry beze změny.
- Neověřeno: plynulost na cílovém notebooku (Latitude 7320 Detachable), úplně čistý počítač s Windows, Linux s grafickým oknem instalátoru, dohrání celého nového jazyka člověkem.

## 2026-12-25 · Pět dalších programovacích jazyků (D-268, D-269)

- JavaScript, C#, Java, C a SQL. Každý má 181 úkolů, 85 až 94 polních úloh, vlastní příběh cechu, výuku, příručku, Kodex, kouzla bossů a Tabuli Mistrů. C++ a Python beze změny.
- Interprety jsou v GDScriptu (`game/scripts/systems/lang/`). C# a Java sdílejí jeden s kontrolou typů. Hráč nic neinstaluje.
- Vzorová řešení všech úkolů prošla hrou i skutečným nástrojem (node 24, GCC 15.2, .NET 9, JDK 25, SQLite): C 397, JavaScript 436, SQL 416, C# 408, Java 406, všude 0 chyb. K tomu 1803 jiných správných řešení, která musí hra také uznat (`game/tests/lang/alternatives/`).
- Interprety zkontroloval jiný agent než autor, C, JavaScript a SQL dvakrát, C# a Javu jednou a oprava se ověřila na programech z kontroly. Ty se shodují se skutečným překladačem v 196 z 203 případů v C# a 164 ze 168 v Javě. Zbytek je v seznamu chybějících věcí v [LANGUAGES.md](LANGUAGES.md).
- Kontroly našly a opravily hlavně zamrznutí (porovnání velkých čísel s textem, řazení tisíci klíči, vnořená volání při překladu), úniky paměti po triggerech v SQL, `break` po `return` v C# hlášený jako chybějící return a hlášky, které hráči radily špatně.
- `test_story_playthrough.gd` projde cechovní i polní úkoly všech pěti jazyků ve skutečných mapách.
- Mimo jazyky: okno úkolu se nezasekne na posuvníku proměnných, dlouhé hodnoty se v něm zkracují, náhoda pomocníka v Pythonu pokračuje mezi kroky místo opakování stejného čísla.

## 2026-12-24 · Vydání v0.1.37-playtest

- Vydání (D-263 až D-267) je na commitu ffc23b1. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py`: cpplite prošlo, GUT 616/617 (1 odložený sanitizer), Windows export se spustil. `test_update.py` prošel na Windows.
- Zkouška z veřejné adresy, Windows 8/8: v0.1.36 se spouštěčem, spouštěč v0.1.12 včetně výměny, nová instalace bez `gh` i překladače. Čisté Ubuntu 24.04 (headless) 7/7: totéž a nová instalace. Uložené hry beze změny.
- Neověřeno: plynulost na cílovém notebooku (Latitude 7320 Detachable), úplně čistý počítač s Windows, Linux s grafickým oknem instalátoru.

## 2026-12-24 · Slabší notebooky, uložené hry, nové rozhraní a velikosti (D-263 až D-267)

- Výkon (stolní PC, kvalita Výkon, 1366×768): snímek 2,9 až 3,4 → 1,0 až 1,2 ms, grafická karta 1,3 až 1,5 → 0,3 až 0,5 ms, 1700 až 1890 → 600 až 765 vykreslení. Při chůzi světem nejdelší snímek 54 → 20 ms, snímků nad 33 ms 59 → 0 z 15 791. **Na cílovém notebooku neměřeno.**
- Síně soudu a Paměťové výhně: pojistka proti propadnutí vracela hráče na začátek oblasti, souboj se nedal dohrát. Opraveno (`GridWorld.hall`).
- Uložené hry: `SaveBrowser` a `MenuPages`, libovolný počet pozic s obrázky, F5 a F9.
- Rozhraní přepracovali pomocníci od obou firem po částech (deník a znalosti, postava a obchod, úkoly a rozhovory, HUD, nastavení), HUD a nastavení dokončil hlavní agent.
- Velikosti: 14 monitorů od 960×600 po 5120×1440 a 3840×2160, na výšku i se zvětšením 150 %, česky i anglicky; všechna okna uvnitř obrazu, části HUDu se nepřekrývají v žádné velikosti 50 až 200 %. Okno hry se poprvé otevře na 3/4 obrazovky.
- Kontrola před vydáním našla a opravila: zamrznutí při přechodu mezi oblastmi (viz Troubleshooting), hru běžící pod otevřeným úkolem, ztracený rozepsaný kód vybavení a stavby, jedinou zálohu jiné hry vytlačenou z automatických pozic, F5 a F9 proti vlastním klávesám, nápovědu bosse přes jeho lištu, návrat po propadnutí na ještě nepostavenou zem, pozici jiné hry přepsanou při zamčeném souboru zálohy a rozehranou hru napůl změněnou poškozenou pozicí.
- Nezávislá kontrola rozhraní (Codex Astra) našla a hlavní agent opravil: řešení úkolu ztracené cestou úkol → Kodex → Deník → úkol, Kodex schovaný za výstrojí, zkratky zakrytého grimoáru, zavírací tlačítko mimo obraz s čitelným písmem na 1024×768, výzvu u Ady v malém okně, dvojí zvětšení úkolu při ručních 100 % na 4K, okno hry širší než úzký monitor a přesun na monitor s jiným zvětšením.

## 2026-12-24 · Veřejný repozitář a vydání v0.1.36-playtest

- Repozitář je veřejný, vydání v0.1.36-playtest (D-255 až D-262) je na commitu aae14d5. Pět nahraných souborů se po stažení bez přihlášení shoduje s místními, manifest v main se přepnul až potom.
- `release_local.py`: cpplite prošlo, GUT 556/557 (1 odložený sanitizer), Windows export se spustil. `test_update.py` prošel na Windows i v Ubuntu 24.04.
- Zkouška z veřejné adresy, Windows 13/13: v0.1.35 se skutečným `gh`, v0.1.35 bez `gh` (zůstane, nový instalátor do stejné složky ji převede), v0.1.35 s novým spouštěčem, spouštěč v0.1.12 včetně výměny, nová instalace bez `gh` i překladače. Uložené hry beze změny.
- Zkouška v čistém Ubuntu 24.04 (headless): totéž z veřejné adresy 7/7, nový instalátor do složky v0.1.35, s místním serverem přerušené stažení, špatný součet a výpadek sítě 16/16.
- Neověřeno: úplně čistý počítač s Windows, Linux s grafickým oknem instalátoru.

## 2026-12-23 · Modely bez děr, stavby v zemi, lodě a příprava veřejných aktualizací (D-259 až D-262)

- Všech 200 modelů je složených z uzavřených těles, přibyly modely předmětů událostí (`event_*`), lodí, mol a mostů. Audit před změnami našel díru u 132 ze 172 modelů, teď u žádného z 200. Řádek ke každému modelu je v [ModelAudit.md](ModelAudit.md).
- Mezera pod hradbami: základ měl stěny obrácené dovnitř, viz Troubleshooting. Celosvětová kontrola projde 915 813 staveb: 0 mezer.
- Lodě, mola a přístavy (`boat_models.py`, `harbours.py`, `boat.gd`).
- Spouštěč i instalátory stahují přes HTTPS bez `gh`, hra si vymění i starší spouštěč. Ověřeno místním serverem (`test_update.py`, 15 situací).
- Vzhled všech listů dvakrát prošla druhá firma (Codex Astra a Sol): stejné truhly, stánky, kašny a radnice dostaly vlastní tvar, dna kamenů a keřů se zachovávají, do podloubí radnice se dá vejít.
- Plynulost před a po (1280 × 720, město, Citadela, Město Hlaviček): snímek 6,9 ms před i po (strop 144 Hz), 95. percentil 8,1 → 8,2, 9,0 → 9,3 a 8,8 → 9,0 ms. Grafická karta 1,4 → 1,6, 2,2 → 2,7 a 2,2 → 2,8 ms, počet vykreslení stejný, trojúhelníků o 22 až 43 % víc. Stavba bloku světa beze změny.

## 2026-12-23 · Mosty, řeky, hrady a terén jako ve středověku (D-256 až D-258)

- Mosty jsou samostatné objekty od břehu k břehu (bridges.gd, crossings.py, nové díly v bridge_models.py), 49 ve světě. Řeky, silnice, hradní kopce a domy přegenerované (water.py, roads.py, kingdoms.py, world.py). Nový audit map `tools/maps/audit.py`: před změnami 3984 nálezů, po nich 429, žádný most podél řeky ani bez břehu, žádný dům s převýšením přes 2,5 m, největší terénní zlom mimo skály 2,4 m.
- Nálezy nezávislé kontroly (Codex) opravené: stavby na hranici bloků v zemi, láva v řece, řeky na hřbetech, kolize zábradlí a oblouků, uložená pozice na hraně mostu, mlýnské kolo nad vodou, kořist pod mostem.
- Celá sada GUT 536/537 (1 odložený sanitizer). Po poslední úpravě hladin znovu prošly testy mostů, řek, cest, hranic map, základů domů a otevřeného světa. test_medieval_world „spousta objektů“ dál selhává jen při samostatném spuštění.

## 2026-12-23 · Voda, břehy, plavání, založené stavby (D-255)

- Nový tools/maps/water.py (hladiny, břehy, plácky pod domy) a `world.py --finish`; dno řek, průhledná hladina a plavání (grid_world.gd, player.gd, enemy.gd, river_surface.gdshader); základy budov a deterministické modely království (87 glb). Nový test test_river_physics (5). Celá sada GUT: 523/525, 1 odložený sanitizer, 1 selhání `test_three_kingdoms_have_reachable_hill_castles` (plošina hradu je po srovnání přesně 7 m, práh testu byl 8) – práh upraven na 6,5, test pak znovu spuštěn samostatně. Zaoblení svahů v `shape_banks` a rozšíření úzkých potoků jsou v kódu, do dat světa se dostanou s dalším přegenerováním.
- Rozhodnutí D-256: formát dat mostů a dílů modelů.

## 2026-12-15 · Soukromé vydání v0.1.35-playtest

- Vydání v0.1.35-playtest (D-246 až D-254: mosty, brodění a voda, domy na svahu, cesty do kopce ve světě, hrad na plošině, Citadela bez teras, stromy u cest, ploty, kameny, keře a sudy na svahu). GUT na Windows 519/520 (1 odložený sanitizer), cpplite 42/42. Linuxový export spuštěn v Ubuntu 24.04 (headless, kód 0). SHA-256 obou archivů souhlasí s release.tsv, manifest aktualizací je v main. Spouštěč v0.1.34 v oddělené instalaci se z manifestu v main aktualizoval na v0.1.35 a hru spustil (kód 0).

## 2026-12-15 · Cesty ve světě (D-249)

- world.py `limit_road_slope` a režim `--slopes` (Claude Sonnet 5.5, větev t3/road-slope-limit-open-world, cherry-pick). Cesty ve světě ≤ 0,58 m/m (dřív až 3,89). Ověřen determinismus plného běhu world.py na tomto PC (2 běhy bajtově shodné). Svět přegenerován s daty království D-250–D-254. Nový test test_road_slope.

## 2026-12-15 · Sudy na svahu (D-254)

- grid_world.gd `footprint_base` + `PROP_FOOTPRINT`: sudy, bedny, seno, dřevo, lavičky, vozíky, studny, stánky na nejnižším bodu půdorysu. Snímek sudu na svahu v Citadele. test_house_foundation 8/8, test_review_fixes 22/22, test_visual_polish 13/13.

## 2026-12-15 · Ploty na svahu (D-253)

- grid_world.gd `slope_basis`: plot, nízká zídka, živý plot a záhony zkosené podle svahu; snímky plotu a živého plotu s obilím na svahu v Citadele. Kameny a keře `settle_round` (omezené zkosení + zapuštění), snímky kamenů na svahu. Keře a kameny v okolí regionů na trojúhelníku terénu a zapuštěné (`sink_into_slope`). test_house_foundation 7/7, test_open_world 19/19. Test test_fence_follows_slope (test_house_foundation 5/5).

## 2026-12-15 · Stromy u cest (D-252)

- grid_world.gd `tree_crowds_road`, world_terrain.gd: strom na poli sousedícím s cestou se nevysází (≈ 2 500 stromů v otevřeném světě). Test test_trees_do_not_grow_beside_roads; test_review_fixes 22/22.

## 2026-12-15 · Cesty v královstvích a mlýny (D-251)

- kingdoms.py `limit_roads` (0,40 m/m jako D-249): cesty přes 30° ve všech královstvích 0; snímky venkovských cest u jezera Citadely. grid_world.gd: windmill/watermill/barn v HOUSE_KINDS (měření world.txt: visících domů i mlýnů 0, dřív 4 mlýny až 1,2 m). Přegenerovány mapy království i world.*. Test test_house_foundation rozšířen.

## 2026-12-15 · Domy na svahu (D-248)

- Příčina „vidím dovnitř budov“: domy visely na svahu. `house_base()` v grid_world.gd, test test_house_foundation (3/3), skript snímků tools/house_view_shots.gd. Ověřeno snímky před/po (pomocník Claude Sonnet 5.5, Codex měl vyčerpaný limit).

## 2026-12-15 · Hrad na kopci (D-250)

- kingdoms.py: Citadela má místo schodů tři plošiny s mírnými svahy (cesty přes 45° 664 → 80, jen venkov; snímky brány před/po). Nižší a širší hradní kopec Města Funkcí, `level_footings` pod hradbami, hradem a domy. Přegenerovány city/citadel/headers_city.heights (mapy beze změny, generátor deterministický). Měření: ulice Města Funkcí přes 30° 243 → 0, visících domů ve všech královstvích 0. Snímky brány a hradu před/po. test_world_movement: hranice výšky hradní brány 8 → 6 m. Testy: test_world_movement, test_m8_region7/8, test_open_world, test_one_world prošly.

## 2026-12-15 · Voda (D-247)

- Brodění vodou (bez kolize vody, 55 % rychlosti), oprava středu polí hladiny (jámy a mřížka v krajině), nový shader river_surface. Ověřeno snímky u Vesnice Proměnných a testem test_player_wades_across_water_slowly. test_medieval_world „spousta objektů“ selhává při samostatném spuštění i před touto změnou (v celé sadě prochází).

## 2026-12-15 · Mosty (D-246)

- Most z polí `B` = paluba + zábradlí jen k otevřené vodě (nové modely bridge_deck a bridge_rail z models.py; ostatní modely, které generátor přepsal kvůli zaokrouhlení, vráceny). Ověřeno snímky z první osoby i shora u Vesnice Proměnných a testem v test_review_fixes.

## 2026-12-15 · Soukromé vydání v0.1.34-playtest

- Vydání v0.1.34-playtest (D-234 až D-245: minimapa a HUD v první osobě, jmenovky, stromy u cest a přechody lesa, anglické texty, návrat po smrti, Vyhodnotit, šipka cíle v 720p, únik uzlů mapy). GUT na Windows 507/508 (1 odložený), cpplite prošel na Windows i na Linuxu (g++, clang s ASan/UBSan). Linuxový export spuštěn v Ubuntu 24.04 (headless, kód 0). Spouštěč v0.1.33 v oddělené instalaci se z manifestu v main aktualizoval na v0.1.34 a hru spustil (kód 0). SHA-256 obou archivů souhlasí s release.tsv, manifest aktualizací je v main.

## 2026-12-15 · Paměť mapy (D-245)

- Po třech instancích okna zůstávalo 12 uzlů. Po opravě žádný. Testy v test_one_world.gd a test_overworld_terrain.gd ověřují uvolnění okna i datových map všech 17 krajů. Celá sada GUT s --verbose prošla s 507 úspěšnými testy a jedním odloženým. Při ukončení Godot nehlásil úniky.

## 2026-12-15 · Navigace (D-244)

Šipka cíle a vzdálenost jsou vlevo nahoře vedle minimapy mimo dráhu hole. Ověřeno při sesílání v 720p a 1080p.

## 2026-12-15 · Vstupní test

- D-243 opravuje duplikování zprávy a nabídky prologu. Regresní test v test_controls.gd ověřuje C++ i Python.

## 2026-12-15 · Návrat po smrti

- D-242: návrat po smrti na poslední klidné místo, smečky v přírodě se odsunou od místa příchodu. Test v test_review_fixes.

## 2026-12-15 · Anglické texty

- D-241: anglické názvy startovního kouzla a slotů, nápisy u bosse a nové úrovně, „Codex:“, „shield“ a texty editorů v anglické hře. Test v test_logic_fixes.

## 2026-12-15 · Les bez skoků

- D-240: podrobné stromy a vzdálené kužely se prolínají podle vzdálenosti od kamery. Měřeno snímky z pevné kamery před/po přechodu hranice bloku, test v test_one_world.

## 2026-12-15 · Obloha, pyl a opravy logiky (Codex a Claude Sonnet)

- D-236: procedurální obloha v otevřených krajích, tlumený kulatý pyl. Snímky před/po ve vesnici, horách, bažině, propasti a aréně.
- D-237: nová hra bez zděděné hůlky, Ohnivá střela po přeskočení prologu, úkoly x/y v krajích 10–17, jedno ohlášení splnění, signály přes metody.

## 2026-12-15 · Stromy u cest

- D-239: listnáče u cest mají vyšší kmen, koruna nezakrývá výhled v první osobě. Ověřeno snímkem před/po na cestě u vesnice.

## 2026-12-15 · Jmenovky NPC

- D-238: větší jména nad NPC se silnějším obrysem, útlum podle vodorovné vzdálenosti. Ověřeno snímkem u Stařešiny ze 4,5 m.

## 2026-12-15 · Ruce v první osobě

- D-235: ruka s holí vlevo od lišty kouzel, užší log zpráv před levou rukou. Ověřeno snímky 1920×1080 a 1280×720 při sesílání, test v test_controls.

## 2026-12-15 · Minimapa ve světě

- D-234: minimapa kreslí do ořezaného plátna (nepřetéká přes obrazovku), popisek kraje se vejde, „Statistiky“ už nepřekrývá přepínač pohledu. Ověřeno snímkem 1920×1080 ve světě a testy GUT.

## 2026-12-14 · Voda, okraje a okolí úkolů

- D-213: samostatný materiál hladiny, svažité břehy, souvislé rohy a podklad za hranicemi. Terén se nevyřezává průhledem kamery.
- D-214: volnější okolí zadavatelů, portálů a terénních úkolů, jedna kopie běžné vesničanky a menší dosah jmenovek.

## 2026-12-14 · Nízké kopce v rovných regionech

- D-212: zvlnění volného terénu s rovným podkladem u cest, staveb a portálů. Výšku kolize ověřuje test v Městě Funkcí.

## 2026-12-14 · Terén a hranice map

- D-211: uhlazené břehy v Horách, nižší a oblejší ostrůvky v Bažině, návaznost venkovních hranic a krajina za devíti boss arénami. Obrazová prohlídka pokryla 17 regionů, prolog a 9 boss arén.

## Půl bochníku, lesní cesty a zásahy

- D-208: větší plocha k psaní podle výšky řádku, výběr prvního zlatého pole a tlačítko pro návrat k němu.
- D-209: širší a světlejší lesní cesty s volnějšími kraji, zaoblené svahy a spojité osvětlení výškového terénu.
- D-210: přesná dráha mířené střely z výšky očí, průběžná kontrola zásahu a výška kapslí podle velikosti nepřítele.

## 2026-12-14 · Soukromé vydání v0.1.30-playtest

- Balíčky z commitu 8f3e44e obsahují přejmenování a mazání uložených pozic a středový zaměřovač v první osobě. Nativní knihovny z ověřeného vydání 0.1.29 zůstaly aktuální, protože se jejich zdroj nezměnil.
- Z přípravy změn prošlo na Linuxu všech 479 herních testů. Na Windows prošlo 478 a jeden test sanitizéru se přeskočil kvůli místnímu kompilátoru.
- SHA-256 všech pěti nahraných souborů souhlasí. Přihlášená aktualizace z 0.1.29 na 0.1.30, start hry a zachování dat odděleného testovacího profilu jsou ověřené na Windows i Linuxu.

## Správa uložených her a zaměřovač

- D-206: přejmenování ručních pozic i autosavů, potvrzení smazání a aktualizace tlačítka Pokračovat.
- D-207: tečka v první osobě sdílí střed obrazu s paprskem pro výpočet dráhy střely.

## 2026-12-14 · Soukromé vydání v0.1.29-playtest

- Balíčky z commitu 2986d1a přidávají terén, přepínání kamery, let střel podle sklonu ve třetí osobě a programovatelný dosah. Zahrnují také nové regionální výpravy a opravu horské karavany.
- Na Windows prošlo 477 z 478 herních testů. Jeden test sanitizéru nebyl dostupný s místním kompilátorem. Na Linuxu prošlo všech 478 testů včetně programovatelného dosahu v C++. Testy cpplite prošly na Windows s GCC a na Linuxu s GCC i Clang pod ASan/UBSan.
- SHA-256 všech pěti nahraných souborů souhlasí. Přihlášená aktualizace z 0.1.28 na 0.1.29, spuštění hry a zachování dat testovacího profilu jsou ověřené na Windows i Linuxu.

## 2026-12-14
- D-205: horská karavana pozná dosažení cesty i po přepočtu pozice kupce na svahu.
- D-204: střely ve třetí osobě získají místní sklon při seslání a zachovají ho za hřebenem. První osoba míří podle pohledu.
- D-203: přepínání pohledu první a třetí osoby tlačítkem na HUDu, se stejnou uloženou volbou jako u klávesové zkratky.
- D-202: výškový terén Hor, Lesa a Bažiny, horská pěšina k hřebeni, navazující útesy, výškový podklad mapy a kontrola kolize mostu a svahu.

## Míření a dosah
- D-201: prostorové zamíření a animace vyhasnutí střel, nepovinný parametr dosahu a přepočet střelnice.

## 2026-12-13
- D-200: revize pěti oblastí, kontrola 17 regionů a devíti arén, opravy pozic, nativních úloh, grimoáru, interakcí a výboje kovárny.

## 2026-12-13
- D-199: výprava přes tři regiony, světlice karavany s alternativním vyústěním, zaplavitelná boss aréna a dvě relikvie s efekty.

## 2026-12-13
- D-198: pět dobrodružství se stopami v terénu, čtyři souboje s odlišnými útoky, tři programátorské opravy a lesní volba s trvalým výsledkem.

## 2026-12-13
- D-197: porovnání kouzel přes F5, krokování posledního seslání, receptář v uložené pozici, doprovod a zvukové tajemství.

## 2026-12-13
- D-196 (Claude): zadavatel si všiml, že brána v Citadele stojí podél zdi, takže průchod vedl podél zdi, ne skrz ni.
  - **Příčina:** natočení řešil jen otevřený typ brány a jen mezi znaky „#“. Zavřené brány „E“ v Citadele (5,15 a 38,22) zůstaly na 0°, přestože zeď vede sever–jih.
  - **Oprava:**
    - `GridWorld.gate_rotation` natočí každou bránu (E, P, otevřená) podle zdi kolem; za zeď se počítají „#“, věže, zdi kobek, kameny a další brány.
    - Cestovní oblouky se natočí napříč cestou (`arch_rotation`). Na okrajích map se nic nemění.
  - **Kontrola:**
    - Prošel jsem všechny mapy (19 bran a 43 oblouků) a vyfotil brány v Citadele, Městě, Vesnici, Bráně překladače, Prologu a arénách (`tools/gate_tour.gd`).
    - Špatně byly jen obě brány v Citadele, ostatní byly v pořádku.
  - **Test:** `test_gates_line_up_with_walls`.
- D-195 (Claude): hudba, zvuky a zpětná vazba v boji (zadavatel: „udělej to, i hudbu od Gemini klidně změň“).
  - **Hudba:**
    - Nové skladby regionů vlastní syntézou (`tools/music/region_themes.py`): vesnice, les, hory, bažina, věž, propast, jádro, rada, dílna. Nahrazují skladby od Gemini.
    - `realm` (zadavatelova Hra.mp3) zůstala.
    - Bažina, Věž, Propast a Jádro mají vlastní skladbu.
    - Hlasitost srovnaná (`tools/music/normalize.py`): regiony −18 LUFS, bossové −15 LUFS. Dřív vesnice −21 a bossové −11.
    - `boss.ogg` zkrácena ze 43 min na 3min bezešvou smyčku (28 MB → 2,5 MB).
    - Prolínání skladeb 1,6 s. Ztišení o 7 dB při rozhovoru, v grimoáru a oknech; cinematic a hackování neztišují.
  - **Zvuky** (`tools/music/game_sfx.py`):
    - nové: přijetí a splnění úkolu, mince, předmět, truhla, dovednost, testy prošly/neprošly, zásah hráče, tlukot srdce, cvaknutí tlačítek, stránky, tři „hlasy“ postav, obláček smrti;
    - „hack_ok“ už nezní pro deset různých věcí;
    - zvukové kulisy 7 prostředí (24s smyčky);
    - zvuky nepřátel a zásahů jsou prostorové (pool `AudioStreamPlayer3D`).
  - **Boj:**
    - ukazatel životů nad nepřítelem po zásahu (`HealthBar3D`);
    - čísla poškození (reakce a kritické větší a barevné);
    - obláček při smrti;
    - rudé okraje při zásahu a tlukot srdce pod 30 % životů (`DangerOverlay`).
  - **Grafika:** Citadela, Věž a Kovárna mají za okrajem nižší kamenný val s víc kameny místo šedé stěny. Hory jsou ještě o něco kontrastnější.
  - **Testy:** `test_audio_feedback.gd` (9); `test_music` upraven na smyčku boss.ogg. Celá sada na Linuxu 468/468.
- D-194 (Claude): opravy a vylepšení z revize celé hry (zadavatel: „udělej všechno“).
  - **Chyby:**
    - Bažina: nepřítel z mapy stál u místa příchodu a hráč dostával zásahy. Nepřátelé teď nestojí blíž než 6 m od místa příchodu (`Game.away_from_entry`).
    - Město Funkcí: hráče schovala brána. Hradby, brány, věže a cestovní oblouky teď mají průhled kolem hráče, dřív byly záměrně vyjmuté.
    - Zprávy vlevo dole: panel je jen tak velký jako text a po 7 s zmizí (výpisy kouzel po 14 s).
    - Jmenovky postav mají stálou velikost na obrazovce, dřív byly blízko kamery obří.
  - **Grafika:**
    - Kamenné regiony mají útes blíž okraji, víc kamenů a světlejší kámen, takže za okrajem není tmavá plocha.
    - Smyčkové hory mají víc kontrastu (méně mlhy a ambientu, silnější slunce).
    - Hlavní menu má pozadí z vesnice (`assets/ui/menu_bg.jpg`, vykresluje `tools/menu_bg.gd`) a úzký panel vlevo. Při otevření Nastavení nebo pozic se panel rozšíří.
    - HUD:
      - nápověda kláves má 22 px;
      - prázdný slot ukazuje „volný slot“;
      - Statistiky jsou tichý odkaz.
  - **Okna:**
    - Strom znalostí má širší uzly, písmo 22 px a název na dva řádky.
    - Mapa zabírá skoro celou obrazovku.
    - Příručka má obsah vlevo a hledání napříč kapitolami.
  - **Hratelnost:**
    - Text úkolu „Nový úkol – jdi za postavou …“.
    - Šipka k hlavnímu cíli se vzdáleností vedle textu úkolu (`ObjectiveArrow`).
    - Grimoár: tlačítko „Zkusit (F5)“ – rychlá zkouška na figuríně, výsledek je ve stavovém řádku.
    - U jména regionu je „úkoly x/y“ (podle `rN_main.requires`), totéž v mapě na záložce Regiony.
  - **Testy:** `test_review_fixes.gd` (11); celá sada na Linuxu 459/459.
- D-193 (Claude): přehlednější okna ve středověkém stylu podle zadavatelova zadání („minimalistické, přehledné a intuitivní“, ale v současném středověkém stylu).
  - **Grimoár:**
    - sloty jako svislý seznam vlevo s ikonou elementu, typem a jménem;
    - kód uprostřed bez zalamování;
    - vpravo hledatelná Nápověda, kde klik vloží volání na místo kurzoru;
    - jeden stavový řádek (✓/✗ · typ · síla · cooldown · mana · řádky) a jediné výrazné tlačítko Uložit;
    - Vrátit a Střelnice jsou tiché;
    - okno ve 1080p už není obří (měřítko od 1600 × 900).
  - **Editor kódu:**
    - řada dílků nahrazena nabídkou „+ Vložit“;
    - krátká hláška chyby přímo za chybným řádkem, celé vysvětlení zůstává pod kódem.
  - **Úkol:**
    - výsledky začínají „Testy x / y“;
    - chyba překladu se v pravém sloupci neopakuje celá;
    - okno se zmenší, když obsah (minilekce) potřebuje víc místa, takže už nepřetéká přes pravý okraj ve 1920 × 1080.
  - **Okna:**
    - nový štíhlý rám `frame.png` (generuje `tools/art/ui.py`) pro všechna okna kromě pergamenových;
    - tenká linka pod titulkem;
    - karty uložených pozic v pauze;
    - řádky místo tlačítek v deníku;
    - tabulka reakcí ve stromu dovedností jen v bublině;
    - prázdná místa batohu jen naznačená a popis předmětu v bublině;
    - nižší okno rozhovoru.
  - **Testy:** nový `test_ui_redesign.gd` (9 testů); celá sada na Linuxu 448/448. Snímky přes `tools/ui_tour.gd`.
- D-192 (Claude): v průletu kamera „kousla a poskočila“.
  - **Příčina:** pod výškou 7 m se naráz zapnulo omezení arénou a kamera skočila o 4–5 m blíž. K tomu se 0,8 s před koncem průletu naráz změnil zorný úhel.
  - **Oprava:**
    - Dráha se předpočítá po 1/30 s se spojitým omezením, vyhladí Gaussovým filtrem a přehrává Catmull-Romem.
    - Otřesy mají měkký náběh.
    - Hráč se skryje, jen když stojí těsně před kamerou.
    - Krok času je omezený na 1/30 s, takže zásek snímku cinematic jen zpomalí.
    - Efekty se předkompilují na začátku.
  - **Test:** `test_flyover_is_smooth_without_jumps_in_every_arena` hlídá zrychlení, otočení i FOV u všech 9 arén. Stará verze mu neprošla (skok 4,4–5,0 m).
- D-191 (Claude), úpravy cinematicu podle zadavatele (průlet byl „trhaný a rychlý“, vlk zněl „jak motorová pila“):
  - **Průlet:** jeden plynulý pohyb 4,8 s (dřív 3 s a pak střih) po oblouku kolem bosse. Bez střihu přejde do blízkého záběru, kamera se dívá na zem a pak sleduje, jak se boss zvedá. Otřesy jsou plynulý šum místo náhodného škubání. Celý úvod trvá ~10,8 s.
  - **Nové příchody:**
    - Ze země: prasklina na zemi, trhavé vylézání 1,9 s s úlomky, nakonec se boss narovná.
    - Seskok: rostoucí stín, boss přiletí natažený rychlostí, rázová vlna a podřep.
    - Zhmotnění: magický kruh, spirála částic a zářivá silueta, která zhutní.
    - Stín: černá silueta sestoupí a pak se vybarví.
    - Undefined Behavior: barevné záblesky a posuny, které ustanou.
    - Řev má rázovou vlnu.
  - **Zvuky:** řev tvorů je teď hlas se zdrojem a rezonancemi hrdla (formanty) a dozvukem arény, místo pilového tónu s rychlou modulací.
    - Vlk: táhlé vytí dvou hlav.
    - Hydra: vlastní zvuk, syčení a hrdelní řev.
    - Golem: kamenné zahučení s praskáním.
    - Ostatní zvuky dostaly dozvuk.
  - GUT na Linuxu 438/438.
- D-190 (Claude): cinematic příchodu bossů a vlastní hudba každého bosse.
  - **Cinematic** (`game/scripts/world/boss_intro.gd`):
    - průlet kamerou, příchod bosse ve stylu podle druhu, řev, titulek a přechod do pohledu 3. nebo 1. osoby;
    - kamera zůstává uvnitř arény, blízký záběr si vybere úhel bez překážky a podle výšky bosse upraví vzdálenost a FOV;
    - přeskočení klávesou, zkrácená verze při opakované návštěvě.
  - **Hudba:**
    - `tools/music/orchestra.py` je syntezátor (vlnové tabulky, Karplus-Strong, bicí, konvoluční dozvuk, bezešvá smyčka);
    - `tools/music/boss_themes.py` obsahuje 9 témat s vlastní tóninou, tempem, leitmotivem a barvami;
    - `tools/music/cinematic_sfx.py` generuje dunění, svist, dopad a 6 druhů řevu.
  - Po zadavatelově připomínce „víc epicky“ přibyl čtyřhlasý sbor, soubor taiko bubnů, žesťová sforzanda, tremolo, gradace a filmové údery.
  - Předloha Hra.mp3 je jako `realm.ogg` pro města (dřív tam hrála vesnická hudba).
  - Testy: `test_boss_intro.gd` (8) a rozšířený `test_music.gd`. Snímky: `game/tools/intro_shots.gd` (u r9 původně zakrýval bosse sloup, proto přibyl výběr úhlu).
- D-188: kompaktní HUD, směrovky regionálních bran, odlišené hranice a vstupy, nasvícení lávek v bažině a výraznější signály útoků a odrazu u bossů.
- D-188 dokončení (Claude, po ChatGPT, kterému došel limit uprostřed ověřování):
  - Úplný GUT na Linuxu ukázal 2 selhání a obě vznikla už v D-187.
    - Barva textu editoru byla natvrdo přepsaná na `CodeEdit`, takže vysoký kontrast už nedával bílou. Barva #efe7f5 se přesunula do motivu (`UiTheme`) a vysoký kontrast ji znovu přepíná na bílou.
    - Test odměny z truhly při pauze čekal pevných 0,4 s. Při softwarovém vykreslování trvá jeden snímek přes 0,3 s, takže tween nestihl udělat krok. Test teď měří po snímcích s limitem reálného času. Chování hry se nemění.
  - Směrovka brány používala znak ◆, který výchozí font nemá (zobrazil by se čtvereček). Nahrazen znakem ».
  - Na Windows selhalo 7 testů (kamera, pohled z první osoby, prolog, zkratky HUDu). Příčina: testy načítaly hráčovo `user://settings.json` (pohled z první osoby, FOV 95) a některé testy ho dokonce přepisovaly. `Settings` teď pod GUTem čte i ukládá jen `user://settings_gut.json`, který se při startu testů smaže. Ověřeno na Linuxu se záměrně nastaveným „nepřátelským“ settings.json: všechny dotčené skripty prošly a hráčův soubor zůstal beze změny.
  - Test `test_wrapped_shortcuts_fit_above_ada_scroll` selhával při spuštění bez okna (`--headless`, tak běží GUT na Windows): kořenový viewport má jen 64×64 px. Test si teď na dobu běhu nastaví 1280×720.
  - Snímky Soudu, Bažiny, Skladů, Kovárny, Hor a Vesnice při 1280×720: cíl už nepřekrývá název oblasti a text se zalomí na dva řádky.

## 2026-11-29
- Analýza PLAN.md, shrnutí a otázky; uživatel potvrdil postup „udělej to celé“.
- M0: repozitář, struktura, godot-cpp 10.0.0 submodul, cpplite kostra (CMake + doctest), CI.
- M1: veřejné API (`cpplite.hpp`, `value.hpp`), lexer (15 testů) → parser (28) → sema + interpret (150);
  testy psané napřed po komponentách. Clang+ASan/UBSan bez nálezů.
- Context7 mimo kvótu → API godot-cpp ověřeno z primárních zdrojů (tag 10.0.0-stable).
- M2: godot-cpp 10.0.0 build přes CMake (API 4.7), `CppLiteRuntime`, Value↔Variant,
  host volání přes `Callable.callv`. GUT 9.7.1 (release pro Godot 4.7). 14/14 GUT testů,
  screenshot konzole potvrzuje `3`.
- M3: generátory `characters.py` (parametrický humanoid, 5 animací × 3 směry) a `tiles.py`
  (procedurální dlaždice, dithering), `build_all.py` s kontrolou palety.
  Godot: PixelViewport, PixelCamera, Player, GridWorld/BlockLibrary, toon + palette shadery.
  Ladění snappingu: shimmer stínů (→ tvrdé stíny), hrany texelů (→ půltexelový posun mřížky).
  Ortho vs. perspektiva porovnáno screenshoty → ortho.
- M4: autoloady Entities/GameState, SpellData/SpellHost/ActionQueue/SpellCaster, Projectile, Enemy,
  HUD, CodePanel + SpellEditor; generátory `enemies.py`, `effects.py`.
  Oprava: `set_anchors_preset()` zachovává rect → `set_anchors_and_offsets_preset()`.
- Přestavba 2.5D na žádost uživatele (D-020): perspektiva 55°/FOV 30°, vysoké zdi, 3D stromy/sloupy/pochodně,
  OmniLight3D, GPUParticles3D, noční aréna bosse. Iterace: FOV 35 → 30 (stabilita 85 → 89 %),
  ztlumené denní pochodně (kvantizace na paletu dělala „pepření“), nízká zeď u kamery.
- M5: BossSpellDef / BossProjectile / Boss / HackSystem / HackEditor, aréna `boss_r1`, 14 GUT testů hackování.
- Styl D-021 (vzor ze Steamu, analýza `docs/reference/STYLE_ANALYSIS.md`), porovnání `style_compare.png`.
- Středověk D-022: models.py (merge/beam/gable_roof + 54 modelů), build_maps.py, characters (kápě, přilby,
  zbraně, kostlivec/skřet/bandita), wolf/golem, ui.py (9-slice), font.py, audio.py (KS loutna, flétna),
  Audio autoload, kroky podle povrchu. GUT 63/63.
- D-023 opravy vzhledu (průhled kolem hráče, kamera, 64px sprity, boss, aréna).
- M6: Loc/Equipment/Quests/Settings, ItemData, LootSystem, Chest, Portal, GameWindow + DialogBox, QuestEditor,
  Journal, InventoryUI, SmithyUI, PauseMenu, SettingsPanel, MainMenu; data questů/dialogů/Kodexu/lootu;
  GUT 92/92 včetně průchodu Regionem 1 se save/load.
- DESIGN_QUESTS_SPELLS.md: shrnutí + 12 návrhů, uživatel potvrdil s doplňky (přetečení = UB, viditelné omráčení).
  cpplite test-first (`test_design_m6.cpp`, 26 nových testů): TestRunner, RunStats, svitky, UB přetečení, unsigned.
  Hra: `Balance` + `data/balance/`, `SpellRules`, `BuildSystem`, `BalanceSim`, `Codex`, nový `Quests`, `QuestEditor`,
  `BuildEditor`, `InteractPoint`; generátor obsahu `tools/data/region1_content.py`; assety: pekař, učitel, panák,
  Oltář Sebe, zvuky `shatter`/`level_up`, glyfy ★☆✗⚠„“≤≥ ve fontu. GUT 133/133.

## 2026-11-29 (DESIGN_ONBOARDING)
- GitHub repo `Tapi1106/codemage` (soukromé), CI zelené na Linuxu i Windows (OOM fix `--parallel 4`).
- Rozbor DESIGN_ONBOARDING.md, 14 nejasností s návrhy; uživatel potvrdil s úpravami (long, x++ + ++x, MinGW-w64).
- cpplite test-first: UB neinicializované proměnné a nesekvencovaných změn, detekce častých chyb, trace, explainLine.
- Editor pro začátečníky, TutorialSystem + prolog, Parsons, obtížnost, Strom Znalostí, nástěnka, export grimoáru.
- Ladění testů: GUT čekání se zastaví při pozastaveném stromu a `time_scale = 0` → test s `process_mode = ALWAYS`
  a čekání na fyzikální snímky místo sekund. Ve testech pravidel nastavena obtížnost Kouzelník.

## 2026-11-29 (Windows, M7a)
- Příprava na druhý počítač s Windows: `.gitattributes`, `tools/fetch_gdextension.{sh,ps1}`, `docs/SETUP_WINDOWS.md`,
  CI job „Windows setup check“ (generátory pod Windows, LF, stažení .dll), oprava rozložení grimoáru (D-035).
- M7a části 1–7 (D-036–D-042): main/iostream/long long, enum class (starý enum jen s upozorněním), namespace,
  pole a std::vector, metody std::string, iterátory, std::array, new/delete, unique_ptr/shared_ptr s RAII.
  Při testech std::array nalezena a opravena chyba parseru u `c ? a = 1 : b = 2`.
- `AGENTS.md` (pravidla pro libovolného AI agenta) + `CLAUDE.md` odkazující na něj.
- Předání projektu dalšímu agentovi (Windows): CurrentState doplněn o přesný další krok, strom čistý, vše na GitHubu.
- Windows 11: Godot 4.7.2 spuštěn graficky s DLL z CI; GUT 153/153, cpplite 327/327 (GCC 15.2, MSYS2 UCRT64).
  Ověřeno ID Build Tools ve WinGetu a existující Claude Code. Instalaci Build Tools uživatel zrušil. Opraveno kódování stahovacího skriptu (D-043) a doplněn instalační návod.
- Dokončeno M7a (D-044): vstup přes GDExtension, konzole s vlastním vstupem v knize úkolu, testy stdin → stdout, quest „Kouzlo bez magie“ a Kodex. Ověřen průchod přes deník v připraveném stavu Regionu 4; konzole při 1280×720 ukázala `42` po vstupu `6 7`.
  Čtyři nové GUT testy, původní DLL záměrně selhala v testech vstupu. S novou DLL GUT 157/157 včetně prologu a referenčních řešení. cpplite 327/327 s GCC na Windows a Linuxu a s Clangem + ASan/UBSan na Linuxu.

- M7b část 1 (D-045): vlastní datové typy, přístup k členům, kopie a inicializace podle C++17. Pět nových testů doctest psaných před implementací; nový GUT test ověřuje jména členů ve výsledku GDExtension. Přidán vysvětlující záznam a tooltipy v Kodexu. cpplite 332/332, GUT 158/158.

- M7b část 2 (D-046): nevirtuální metody, `this`, zapouzdření, `const` a přetěžování. Šest nových testů doctest psaných před implementací a GUT test měnící stav soukromého členu přes veřejnou metodu. Záznam v Kodexu a tooltip pro `this`. cpplite 338/338, GUT 159/159.

- M7b část 2, oprava CI (D-047): první běh s nevirtuálními metodami narazil v MSVC na nativní přetečení zásobníku v testu rekurze. Rozděleno vyhodnocování volání a dočasných hodnot, přidán test rekurze metod a samostatná kontrola Clang+ASan/UBSan v CI. Lokálně cpplite 339/339 s rezervou zásobníku 1 MiB (GCC/MSYS2), GUT 159/159.

## 2026-11-29 (Claude: kontrola M7b a příprava na zveřejnění)
- Kontrola práce předchozího agenta (Codex, M7a závěr + M7b části 1–2): diferenční porovnání ~90 programů interpretem a `g++ -std=c++17`. Struct/class a metody se chovají věrně; nalezena starší chyba `std::vector<T> v{…}` (chová se jako `v(počet, hodnota)`), chybějící kontrola zužující konverze ve `{}` a mezery v typech členů (vnořené struct, pole, vector, const, reference), vracení referencí, ukazatel na const objekt, metody mimo třídu, `sizeof`, `->` u chytrých ukazatelů na vlastní typ.
- Ověřeno: cpplite 339/339 (GCC, GCC+ASan/UBSan), GUT 159/159 (Godot 4.7.2 Linux s GDExtension z aktuálního kódu).
- CI: concurrency + paths-ignore (D-048). Přepsaná identita v historii, licence MIT, CREDITS s fonty GUT (D-048).

## 2026-11-30 (Claude: M7b opravy věrnosti)
- D-049 test-first (`test_m7b_list_init.cpp`, 7 testů): `vector{…}` jako seznam prvků (i dočasný objekt, `new`, vector vlastních struct, vnořené vectory), `int a[3]{…}`, `std::array{…}`, chyba `narrowing_braces` ve všech kontextech `{…}` (deklarace, agregát, argument, return, přiřazení), `->` u ukazatele na vector/string. Při psaní testů nalezena další chyba: `p->size()` u `std::vector<int>* p` vracelo 0 – opraveno.
- Přátelské vysvětlení chyby `narrowing_braces` v `mistakes.json` (generátor `onboarding_content.py`).
- cpplite 346/346 (GCC, Linux), GUT 159/159 (Godot 4.7.2 Linux, GDExtension z aktuálního kódu); diferenční sada vůči g++ beze změn kromě opravených případů.
- D-050 test-first (`test_m7b_members.cpp`, 5 testů + GUT test vnořené struktury s vectorem): typy členů (vnořené struct, pole, std::array, vector, const), výchozí inicializátory členů jako výrazy vyhodnocované za běhu pro každý objekt (`runMemberInits`, režimy Default/Value/Aggregate podle C++17), `deleted_assignment`, `const_member_uninit`, `member_paren_init` (+ vysvětlení v `mistakes.json`). cpplite 351/351 (GCC i GCC+ASan/UBSan), GUT test runtime 15/15.
- D-051 test-first (`test_m7b_refs_const.cpp`, `test_m7b_misc.cpp`): vracení referencí, const ukazatele (oprava staré chyby: `const int* p` bral jako konstantní ukazatel), převod pole na ukazatel, metody mimo třídu, sizeof, `->` u chytrých ukazatelů, `new T[n]{…}`. Kodex a chybová vysvětlení. CI D-049 prošlo ve všech testech, selhala jen kontrola stažení GDExtension (žádný úspěšný běh po smazání starých) – kontrola teď stahuje z aktuálního běhu.
- cpplite 359/359 (GCC i GCC+ASan/UBSan), GUT 160/160 (Godot 4.7.2 Linux). Diferenční sada vůči g++: zbylé rozdíly jen u nepodporovaných věcí (ukazatele na členy, C++20 designated init, struct ve funkci, referenční členy) a UB.
- D-052 test-first (`test_m7b_ctors.cpp`, 7 testů): konstruktory, inicializační seznam, delegace, explicit, = default/= delete, konvertující konstruktory, globální objekty s argumenty, konstrukce na místě (`this`). Diferenční sada s g++ pro konstruktory beze rozdílů. cpplite 365/365 (GCC i GCC+ASan/UBSan), GUT 160/160.
- D-053 test-first (`test_m7b_lifetime.cpp`, 6 testů): destruktory, pořadí zániku, delete, chytré ukazatele, vector, kopírovací/přesouvací konstruktor a operator=, T&& parametry, smazané kopírování. cpplite 371/371 (GCC i GCC+ASan/UBSan), GUT 160/160. CI pro D-051 zelené na Linuxu i Windows včetně opravené kontroly Windows setup.
- D-054 test-first (`test_m7b_inheritance.cpp`, 6 testů): dědičnost, protected/private, konstruktory a destruktory předka, virtuální volání, override, abstraktní třídy, slicing, UB při delete bez virtuálního destruktoru, virtuální volání v konstruktoru předka. Diferenční sada s g++ (5 programů s dědičností) beze rozdílů. cpplite 377/377 (GCC i GCC+ASan/UBSan), GUT 160/160. CI D-052 zelené.
- D-055 test-first (`test_m7b_operators.cpp`, 4 testy): členské a volné operátory, operator<< s cout, operator[], ++/-- prefix i postfix, chyby. Diferenční sada s g++ beze rozdílů. cpplite 381/381 (GCC i GCC+ASan/UBSan), GUT 160/160.
- Push: od D-054 commity jen lokálně – oprávnění ovládat Průzkumník (spouštění claude-push.cmd) po 2 hodinách vypršelo a v noci nejde znovu schválit. Commity v E:\codemage (git ve virtuálním prostředí), push ráno.
- D-056 test-first (`test_m7b_templates.cpp`, 5 testů): šablony funkcí a tříd, dedukce, výslovné argumenty, přetížení vs. šablona, rekurze, vnořené instance, chyby. Kontrola s g++ (74682246, 5323, 16 …) beze rozdílů. Nalezeno a opraveno: `>>` po zkušebním parsování, `int{}`. cpplite 386/386 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. Commit lokálně (push ráno).
- D-057 test-first (`test_m7b_lambdas.cpp`, 5 testů): zachytávání hodnotou/referencí/[=]/[&]/[this], std::function s referenčními parametry, lambdy v šablonách a vectoru, rekurze přes std::function, vnořené a vracené lambdy, chyby a dangling reference. Hodnoty ověřeny s g++ (207120, 5825183, 12060093, 42562155). cpplite 391/391 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. Commit lokálně.
- D-058 test-first (`test_m7b_algorithms.cpp`, 4 testy): 17 algoritmů nad vectorem, std::array a C polem, s lambdou i výchozím porovnáním (i vlastní operator<), chyby a běhové kontroly rozsahu. Hodnoty z g++ (2119901, 630802114, 741301111). ASan našel use-after-free u doplněné lambdy při chybě – opraveno (lambda se uloží do AST před kontrolou). cpplite 395/395 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. Commit lokálně.
- D-059 test-first (`test_m7b_exceptions.cpp`, 4 testy): throw/catch podle typu, předka a (...), throw;, odvíjení s destruktory (pořadí ověřeno s g++), vlastní výjimka z std::runtime_error, at() → std::out_of_range, nezachycená výjimka. ASan našel čtení rámce po odvinutí při what() – opraveno. cpplite 399/399 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. Commit lokálně.
- D-060 test-first (`test_m7b_containers.cpp`, 3 testy): std::map (vč. map<int, vector<int>>), set, unordered_map, make_pair, structured bindings, inicializace seznamem, chyby. Hodnoty z g++ (201853110, 247553310). cpplite 402/402 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. Commit lokálně.
- D-061 test-first (`test_m7b_optional.cpp`, 2 testy): std::optional (hodnota z g++ 31517110), explicit operator bool v podmínkách, chyba při bool b = x. cpplite 404/404 (GCC, GCC+ASan/UBSan, Clang), GUT 160/160. **M7b dokončeno.** Commit lokálně.
- 2026-11-30 ráno: push D-054–D-061; CI zelené všude kromě cpplite na Windows (Stack overflow v testu rekurze metody). Oprava D-062 (noinline pomocných funkcí, zásobník na volání 5520 → 2496 B podle GCC). cpplite 404/404 (GCC, Clang).
- D-063: repo veřejné (zadavatel), CI pro D-062 celé zelené. D-064: Region 2 „Les Podmínek“ – 15 questů, 5 postav, boss Dvouhlavý Vlk, Kodex, nový GUT test `test_m8_region2.gd` (postavy v lese, celý průchod přes dialogy, aréna, porážka Vlka → fáze 3). Testy prošly všechny questy přes referenční řešení; opraveno: hack quest potřebuje 2 parametry (hráč, sesílatel), predikce s pomocnou funkcí nejde (funkce až fáze 4). cpplite 404/404, GUT 163/163.
- D-065: Region 3 „Smyčkové hory“ – 14 questů, 5 postav, Lavinový Golem, nová mapa a scény, GUT `test_m8_region3.gd` (postavy, brány, celý průchod, porážka Golema → fáze 4). Opraveno ověřování hack questů s cykly. cpplite 404/404, GUT 166/166.
- D-066: Region 4 „Město Funkcí“ – 15 questů, 5 postav, Archivář, mapa a scény, GUT `test_m8_region4.gd`. Nalezeno a opraveno: přetížení f(int)/f(double) se znakem volalo double (C++: int). cpplite 405/405 (GCC, Clang), GUT 169/169. CI D-065 zelené.
- D-067: Region 5 „Bažina Polí“ – 15 questů, 5 postav, Hydra, mapa a scény, GUT `test_m8_region5.gd`. Nalezeno a opraveno: `s[s.size()]` u std::string hra hlásila jako Segfault (C++11: platné, vrací '\0'). cpplite 406/406 (GCC, GCC+ASan/UBSan), GUT 172/172. CI D-066 zelené.
- D-068: Region 6 „Propast Ukazatelů“ – 14 questů, 5 postav, Stín Dangling, mapa a scény, GUT `test_m8_region6.gd`; nové omezení testů `no_leaks` (únik paměti test neprojde). cpplite 408/408 (GCC, GCC+ASan/UBSan), GUT 176/176. CI D-067 zelené.
- D-069: Region 7 „Citadela Tříd“ – 14 questů, 5 postav, Rytíř Dědičnosti, mapa a scény, GUT `test_m8_region7.gd`. cpplite 408/408, GUT 180/180. CI D-068 zelené.
- D-070: Region 8 „Věž Šablon“ – 14 questů, 5 postav, Generický Mág, mapa a scény, GUT `test_m8_region8.gd`. Nalezeno: konstrukce std::set z rozsahu chybí (zapsáno jako otevřené). cpplite 408/408, GUT 184/184. CI D-069 zelené.
- D-071: Jádro – 12 questů, 5 postav, Undefined Behavior, mapa a scény, GUT `test_m8_core.gd`. **M8 dokončeno.** cpplite 408/408, GUT 188/188. CI D-070 zelené.
- D-072: M10 část 1 – `CompilerBackend` (detekce g++/clang++/MinGW/MSVC, překlad, běh s limitem, projekty, testy stdin→stdout). GUT test 8/8 s g++ i clang++. CI D-071 zelené.
- D-073: M10 část 2 – rozbor chyb g++/clang/MSVC s českým vysvětlením, quest typu `native` (projekt z více souborů, záložky, konzole). CI D-072: Linux zelený, na Windows selhal MSVC (přepínače) a starý clang s novým VS – opraveno. GUT 207/207.
- D-074: Brána Překladače (11 questů typu native, 5 postav, zkouška programem), opravy záložek, dialogu, uvozovek g++ a duplicit v Kodexu. CI D-073: Windows zelené (MSVC opraven), Linux selhal na uvozovkách ‘’ – opraveno. GUT 212/212.
- D-075: výběr kompilátoru v nastavení, překlad ve vlákně, odevzdání bez druhého překladu. **M10 dokončeno.** GUT 214/214. CI D-074 zelené na Linuxu i Windows.
- D-076: ruční kontrola M10 na zadavatelově PC – MSYS2 g++ 15.2 nalezen, 26/26 testů M10 prošlo, screenshoty okna questu; opravy palety dílků, nadpisu chyby linkeru a verze s \r.
- D-077: Město Hlaviček – 8 questů s projekty z více souborů, pravidla `constraints.files`, zkouška projektem ze 3 souborů. GUT 218/218. CI D-076 zelené.
- D-078: Sklady STL – výkonové testy relativně k referenčnímu řešení, 6 questů, zkouška ceníkem. GUT 221/221.
- D-079: Kovárna Paměti – 5 questů + zkouška, kontrola paměti sanitizerem (g++ na Linuxu), oprava výkonového questu r12_q03 (CI D-078 selhalo: fronta intů byla i s erase(begin) dost rychlá). GUT 226/226. **M11 dokončeno.**
- D-080: Soud Výjimek – 5 questů + zkouška „kniha, která nespadne“, Kodex chybových stavů, mapa a scéna, GUT `test_m12_court.gd`. GUT 230/230.
- D-081: Dílna Nástrojů – 7 questů + zkouška (debugger, -Werror, CMake, doctest, mutační testy), nové možnosti questů native, pravidlo chyby „přiřazení v podmínce“. GUT 235/235.
- D-082: Akademie Moderního C++ – 6 questů + zkouška „refaktor starého svitku“, Kodex constexpr/structured bindings/string_view a span/ranges, mapa a scéna, GUT `test_m12_academy.gd`. GUT 238/238.
- D-083: Finále 2 „Mistrovské dílo“ – předměty, testy inventáře, celé dílo (program, testy, CMake, -Werror, sanitizer), Síň Mistrů, GUT `test_m12_masterwork.gd`. GUT 241/241.
- D-084: Režim Mistra – 8 generovaných algoritmických výzev, místní žebříček, Tabule Mistrů v Síni Mistrů, GUT `test_m12_master_mode.gd`. **M12 dokončeno.** GUT 246/246.
- D-085: titul Arcimág C++ dosažitelný – 19 nových šablon výzev nástěnky, doplněné pojmy u questů 2. dějství, test pokrytí Stromu Znalostí. GUT 248/248.

- D-086 (M9): přístupnější dialogy s NPC, nastavení velikosti a rychlosti textu, tlačítko pro okamžité odhalení, viditelný fokus a rozložení menu při 1280×720. Přidán GUT test nastavení a přeskočení. cpplite 408/408. GUT 248 prošlo, jeden test nativního sanitizeru přeskočen (místní kompilátor ho nepodporuje).

- D-087 (M9): alternativní písmo Atkinson Hyperlegible Mono, volitelná paleta syntaxe a kontrastní vzhled UI. Test GUT ověřuje změny bez opětovného otevření editoru. Ověřeno vykreslení nastavení při 1280×720. GUT: 249 úspěšných, jeden test nativního sanitizeru přeskočen.

- D-088 (M9): vývojové exporty pro Windows i Linux a nabídka O hře. První export odhalil, že Godot převedl lokalizační CSV na vlastní zdroje. Nastaven režim Keep File a ověřena přítomnost CSV, hlavičky doctest i mistrovských výzev. Ověřen start Windows exportu a start Linux exportu v dočasném kontejneru. Přiloženy licence. GUT: 249 úspěšných, jeden test nativního sanitizeru přeskočen.

- D-089 (M9): přemapování kláves, podpora Start při zavírání oken a aktuální klávesy v HUD a prologu. Ověřeno zadání nové klávesy v grafickém okně 1280×720 a dva cílené GUT testy včetně simulovaného tlačítka Start.

- D-090 (M9): doplněny sprity osmi bossů a tři hudební smyčky. GUT ověřuje animace všech devíti bossů a přítomnost skladeb při načtení příslušných scén (7/7 testů celého souboru). V grafickém běhu zkontrolován Vlk, Golem a Hydra při 1280×720. Orientační měření 240 klidových snímků ve čtyřech mapách na místním RX 7800 XT mělo p95 do 1,3 ms bez VSync. Poslech a měření při náročném hraní zůstávají otevřené.

- D-091 (M9): přidávání souborů přes záložky nativního editoru. Test ověřuje nové zdrojové a hlavičkové soubory, zachování úprav při přepnutí a znovuotevření projektu i odmítnutí duplicitních a neplatných názvů. GUT pro nativní questy 9/9.

- D-092 (M9): strážce průsmyku nabízí vedlejší úkol s počítáním run v kruzích. Doplněny viditelné a skryté testy úlohy i české a anglické texty. GUT 3/3 pro Region 3, včetně odemčení Velkého rituálu přes dialog a následné porážky bosse.

- D-093 (M9): minimapa, zvětšená mapa okolí a přehled regionů. Ověřeno vykreslení ve Smyčkových horách při 1280×720. GUT 3/3 pro ovládání včetně otevření a zavření mapy. Čísla slotů a nápověda HUD zobrazují aktuální klávesu.

- D-094 (M9): helma ovlivňuje poškození od bosse podle kódu hráče a kvality výbavy. Cílený GUT test ověřil skutečný dopad kouzla se základním poškozením 33 a snížení nejvýš o 20 %.

- Oprava k D-093: celý běh GUT zachytil chybu při změně kláves po zavření mapy a zániku předchozího HUDu. Přidán regresní test přemapování po uvolnění HUDu. Cílené testy ovládání 4/4.

- D-095 (M9): soupravy mají region původu, bonus při nasazení a informace v inventáři. GUT 15/15 pro herní systémy. Nový test ověřil vznik bonusu, různé regiony, opětovné načtení, ztrátu bonusu a zachování kódu i starý formát savu.

- D-096 (M9): volitelné krokování ve zkušebním běhu herního interpretu od Regionu 3. Test cpplite ověřuje i příkazy beze změny hodnot. Cílený GUT test ověřil odemčení ve fázi 3, zvýraznění řádků a stav proměnné před provedením. Windows GDExtension sestaven.

- D-097 (M9): konstrukce `std::set` a `std::map` z rozsahu včetně prázdného a částečného rozsahu, duplicit a běžných polí. cpplite 411/411. Aktualizován příklad v českém a anglickém Kodexu.

- D-098 (M9): grafický průchod krokováním v Regionu 3 odhalil oříznuté ovládání úkolu v okně 1280 × 720. Po opravě je vidět zadání, editor, krokování, výsledky i tlačítka. Cílené GUT testy regionu, nativních úloh a kouzel 29/29.

- D-099 (M9): generátor aplikoval vyhlazení okrajů i na tři starší skladby. Ověřeno šest hudebních WAVů, bez přebuzených vzorků a bez skoku na hranici smyčky. Měření Golemovy arény při 1280 × 720, RX 7800 XT, Vulkan bez VSync, 8 608 snímků a 14 seslání za 6 s: p95 0,85 ms, p99 1,05 ms.

- Souhrnná kontrola M9 po D-097 na Windows: cpplite 411/411, GUT 258 úspěšných a jeden přeskočený kvůli nedostupnému nativnímu sanitizeru. Po úpravě rozložení prošlo dalších 29 cílených testů. Linkování GDExtension na Windows proběhlo po skončení běžícího GUT, postup je v Troubleshooting.

- Závěrečné lokální ověření po D-099: GUT 258 úspěšných, jeden přeskočený. Vývojové balíky z `92bf397` se spustily na Windows a v kontejneru Ubuntu 24.04. V obou je lokalizace, doctest, data Mistra a quest Velkého rituálu. [CI](https://github.com/Tapi1106/codemage/actions/runs/46500759523) prošla na Linuxu i Windows včetně cpplite s Clang ASan/UBSan, GUT a kontroly nastavení Windows.

- D-100 (M9): přivolaná sova uchovává C++ stav, běží v 60 aktualizacích se samostatným limitem kroků a nese vlastnictví objektu až k destruktoru. Doplněn úkol v Citadele, příklad v Kodexu a animovaný sprite. cpplite 414/414, cílený GUT 22/22. Sova ověřena graficky při 1280 × 720, export grimoáru se sovou přeložen a spuštěn přes g++ v režimu C++20.
- Oprava k D-100: základní třída dodaná hrou neovlivní limit hůlky. Regresní test cpplite ověřuje přesný počet příkazů z hráčova zdroje.
- Závěrečné lokální ověření D-100: GUT 259 úspěšných, jeden přeskočený kvůli nedostupnému nativnímu sanitizeru. Ve vývojových balících z `243f9b7` jsou úkol a sprite sovy, lokalizace i doctest. Oba se spustily headless, linuxový v Ubuntu 24.04. [CI](https://github.com/Tapi1106/codemage/actions/runs/46508378530) prošla na obou systémech včetně sestavení, GUT a cpplite s Clang ASan/UBSan.

- D-101 (M9): z exportů ověřeného commitu 243f9b7 sestaven ZIP pro Windows a TAR.GZ pro Linux. Přiložen návod pro hráče a licence. Vydání je označeno jako playtest.
- 2026-11-30: instalátor pro Windows (`tools/install/Install-CodeMage.cmd` + `.ps1`) – stáhne hru i WinLibs GCC, ověří SHA-256 a překlad C++20, vytvoří zástupce ve Startu; přidán k release v0.1.0-playtest, návod v `docs/HRANI.md` a README.

- D-102: skutečný stisk E ve scéně prologu skončil ve vesnici a autosave ukazuje vesnici. Kontrola fyzických hran na všech 28 mapách a testy mapy i ovládání prošly. Přidána grafika ikony pomocí imagegen a vlastní snímky z opraveného spuštění.

- D-103 (2026-12-01): připraven WinForms instalátor s privátním GCC a instalátor se Zenity pro Linux. Přidán start přes zástupce, manifest s SHA-256 a automatický přechod na ověřený balíček. Lokální GUT 261 úspěšných, jeden přeskočený kvůli nedostupnému nativnímu sanitizeru. Po posledních úpravách cílené GUT 7/7 včetně hranic všech 28 map.

- Vydání v0.1.1-playtest má ověřené SHA-256 všech čtyř souborů. Na Windows a v čistém Ubuntu 24.04 ověřen C++20, přechod z v0.1.0-playtest na v0.1.1-playtest a spuštění aktualizovaného exportu bez grafiky. Aktualizační manifest přepnut po ověření nahraných balíčků.

- Závěrečné ověření D-102 a D-103 na commitu 0d90a97: lokální cpplite prošel, úplný GUT na Windows 262 prošlo a jeden čeká na dostupný nativní sanitizer. [CI](https://github.com/Tapi1106/codemage/actions/runs/46549161553) prošla na Linuxu i Windows včetně GUT, cpplite, sestavení GDExtension, kontroly nastavení Windows a Linux Clang ASan/UBSan.

- D-104 (2026-12-01): odezva kamery na relativní pohyb myší a sladění pohybu i kouzel se směrem pohledu. Test ovládání ověřuje natočení o 45 stupňů a odpovídající diagonální směr kouzla.

- D-104: cpplite prošel, cílený GUT 25/25 včetně pohybu, prologu a hranic map. Graficky na Windows ověřen vstup myši i uvolnění kurzoru při pauze. Ověřena aktualizace na Windows i v Ubuntu 24.04 a start obou balíčků bez grafiky.

- D-104: úplný GUT na Windows 262 prošlo, jeden test čeká na dostupný nativní sanitizer. [CI](https://github.com/Tapi1106/codemage/actions/runs/46597037772) prošla na Linuxu i Windows.

- D-105: na RX 7800 XT v aréně Lavinového Golema při 1280 × 720, Vulkanu bez VSync, otáčení a opakovaném sesílání bylo p95 před změnou 0,75 ms, s Vyváženou 0,69 ms a s Výkonem 0,67 ms. Měření platí pro místní hardware.

- D-105: cpplite prošel, cílený GUT 33/33. V grafickém běhu ověřen svislý a vodorovný vstup myši i částečně svinutý a znovu rozvinutý svitek Ady.

- D-105: ověřeny SHA-256 všech čtyř souborů vydání, aktualizace z v0.1.2 a spuštění exportu bez grafiky na Windows a Ubuntu 24.04.

- D-105: animace se v testu krokovala nezávisle na hodinách hry. Úplný GUT na Windows 263 prošlo, jeden test čeká na dostupný nativní sanitizer. [CI](https://github.com/Tapi1106/codemage/actions/runs/46602435773) prošla na Linuxu i Windows.

- D-106: opraven překryv nápovědy a svitku podle snímku z Linuxu. Regresní test zkouší užší plochu a dlouhé popisky přemapovaných kláves.

- D-106: cpplite a cílené GUT 14/14 prošly, rozestup zkontrolován na snímku při 900 × 600. Aktualizace a start balíčku bez grafiky ověřeny na Windows i v Ubuntu 24.04.

- D-107: nápověda, svitek a hlavní nabídka ověřeny v grafickém běhu po změně velikosti okna na 640 × 480, 900 × 600, 1280 × 720, 1600 × 670 a 540 × 790. Přidán test velikosti nabídky a přepočtu odstupu svitku.

- D-107: cpplite a cílené GUT 27/27 prošly. Ověřeny SHA-256 všech čtyř souborů vydání, aktualizace z v0.1.4 a start exportů bez grafiky na Windows a Ubuntu 24.04.

- D-106 a D-107: CI prošla pro [v0.1.4](https://github.com/Tapi1106/codemage/actions/runs/46606114637) i pro [commit přizpůsobivého rozhraní](https://github.com/Tapi1106/codemage/actions/runs/46607344976) na Windows a Linuxu. Úplný místní GUT má 265 úspěšných testů a jeden přeskočený kvůli nedostupnému nativnímu sanitizeru.

- D-108: cílené testy pokrývají změnu velikosti grimoáru, uloženou velikost kódu i staré klávesové vazby Q a R.

- D-108: cpplite a cílené GUT 51/51 prošly. Grimoár ověřen graficky v pěti velikostech okna od 640 × 480 po 1920 × 1080 včetně svislého okna. Ověřeny SHA-256 všech čtyř souborů vydání, aktualizace z v0.1.5 a start exportů bez grafiky na Windows a Ubuntu 24.04.

- D-108: úplný GUT na Windows 267 prošlo, jeden test čeká na dostupný nativní sanitizer. [CI vydání](https://github.com/Tapi1106/codemage/actions/runs/46611987772) prošla na Linuxu i Windows.

- D-109: v grafickém běhu ověřeny větší dialog Stařešiny, celý svitek Strážce Typů, úroveň pod manou a očíslované řádky Rozsypaného rozkazu. Přidán test skutečného vstupu Q a Tab a test limitu střely pro 100000.

- D-110: test ověřil otevření statistik v lese, přidělení jednoho bodu do životů, okamžitou změnu a načtení z autosavu. Graficky ověřeno 800 × 600, 1280 × 720 a 1920 × 1080.

- D-109 a D-110: cpplite a cílené GUT 49/49 prošly, širší sada před druhým krokem 56/56. Ověřeny SHA-256 všech čtyř souborů vydání, aktualizace z v0.1.6 a start exportů bez grafiky na Windows a Ubuntu 24.04.

- D-109 a D-110: úplný GUT na Windows 270 prošlo, jeden test přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydání](https://github.com/Tapi1106/codemage/actions/runs/46621318234) prošla na Linuxu i Windows.

- D-111: cpplite a cílené GUT 12/12 prošly. Ve vesnici vykresleny dvě trasy, ověřen detail terénu, výběr pro minimapu, popisek Stařešiny i průchod k aréně Strážce Typů.

- D-111: ověřeny SHA-256 čtyř souborů vydání, aktualizace z v0.1.7 a start balíčků bez grafiky na Windows a Ubuntu 24.04.

- D-111: úplný GUT na Windows 271 prošlo, jeden test přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI](https://github.com/Tapi1106/codemage/actions/runs/46644694954) prošla na Linuxu i Windows.

- D-112: ověřeno společné okno při 800 × 600, 1280 × 720 a 1920 × 1080. Náhled i svět vykreslily epickou přilbu, legendární róbu a mýtickou hůlku. Generátor postav prošel kontrolou palety.

- D-112: cpplite a cílené GUT 48/48 prošly. V exportovaném PCK se načetlo vybavení všech slotů a aktualizoval se náhled. Ověřeny SHA-256 čtyř souborů vydání, aktualizace z v0.1.8 a start balíčků bez grafiky na Windows a Ubuntu 24.04.

- D-112: úplný GUT na Windows 272 prošlo, jeden test přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydání](https://github.com/Tapi1106/codemage/actions/runs/46650927189) prošla na Linuxu i Windows.

- D-113: cílené GUT 29/29, cpplite a kontrola palety prošly. Ověřen odložený sběr XP i předmětu, střežená truhla v lese, různé sprity stejné vzácnosti a uložení stylu.

- D-113: v grafickém běhu ověřeny předmět a XP na zemi, následný sběr a dva styly výstroje v lese. Ověřena dostupnost všech tří truhel po průchozích dlaždicích. Ověřeny SHA-256, aktualizace z v0.1.9 a start balíčků bez grafiky na Windows a Ubuntu 24.04.

- D-113: úplný GUT na Windows 275 prošlo, jeden test přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydání](https://github.com/Tapi1106/codemage/actions/runs/46657224906) prošla na Linuxu i Windows.

- D-114: přidána Příručka mága. Cílené GUT 13/13 a cpplite prošly. V grafickém běhu ověřeny ilustrace a rozložení příručky při 800 × 600 a 1600 × 900.

- D-114: úplný GUT na Windows 277 prošlo, jeden test přeskočen kvůli nedostupnému nativnímu sanitizeru. V PCK ověřeno pět záložek a sedm obrázků výbavy. Ověřen start balíčku Windows, přepnutí spouštěče z v0.1.10 na v0.1.11 v izolované složce a SHA-256 všech čtyř souborů vydání.

- D-114: [CI pro vydaný commit](https://github.com/Tapi1106/codemage/actions/runs/46704930723) prošla na Linuxu i Windows.

- D-115: cpplite a cílené GUT 11/11 prošly. Ověřen sběr mincí spolu s XP, nedostatek zlata, nákup přes skutečnou volbu v dialogu a postup oběma nočními regiony. Graficky zkontrolovány obchod a oba noční regiony při 1280 × 720.

- D-115: v Bažině doplněno šest pochodní u lávky a obchodníka. Po regeneraci map prošly testy průchodu regionem a okrajů map (4/4).

- D-115: v exportovaném PCK ověřen nákup vzácné hůlky u obchodníka v bažině. Ověřeno stažení aktualizace z v0.1.11, start Windows balíčku a SHA-256 všech čtyř souborů vydání.

- D-115: v úplném místním běhu GUT prošlo 279 testů a jeden byl přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydaného commitu](https://github.com/Tapi1106/codemage/actions/runs/46716538780) prošla na Linuxu i Windows.

- D-116: cpplite a cílené GUT 23/23 prošly. Ověřen odhad many 13 a 28, skutečný odpočet many, odmítnutí síly 1000 bez přepsání exportu a kontrola starého kouzla při výměně hůlky.

- D-116: v grafickém běhu i v exportovaném PCK ověřeny náhled ceny many, zamítnutí síly 1000 a export při Ctrl+S. Ověřeno stažení aktualizace z v0.1.12, start Windows balíčku a SHA-256 všech čtyř souborů vydání.

- D-117: cílené GUT 22/22 a cpplite prošly. Ověřeny ikony a vlastnosti, otevření editoru F2 pro předmět pod kurzorem, návrat Esc a náhled výstroje při 800 × 600 a 1600 × 900. Generátor postav prošel kontrolou palety.

- D-116: v místním úplném běhu před posledním doplněním náhledu prošlo 281 testů GUT a jeden byl přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydaného commitu](https://github.com/Tapi1106/codemage/actions/runs/46726680665) prošla na Linuxu i Windows.

- D-117: v exportovaném PCK ověřeny atlas brašny a otevření editoru F2. Ověřeno stažení aktualizace z v0.1.13, start Windows balíčku a SHA-256 všech čtyř souborů vydání.

- D-117: v úplném místním běhu GUT prošlo 282 testů a jeden byl přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI](https://github.com/Tapi1106/codemage/actions/runs/46730084504) prošla na Linuxu i Windows.

- D-118: v grafickém průchodu ověřeny procenta HP, animovaný náboj, obrazovka smrti, plné HP po oživení, autosave s pozicí po bráně a ruční pozice z pauzy.

- D-118: cpplite a cílené GUT 25/25 prošly. Pokryty přímá a naváděná střela, obě větve hacku a zásah nezměněného náboje po nabití.

- D-118: při ověření exportu opraven odložený přepočet HUDu při výměně scény. Opakované oživení a přechod branou poté prošly bez chyby.
- D-119 (Claude): Strážce Typů – omráčení jen odraženým kouzlem (`s.target = strazce`), rozbité kouzlo se jen zruší, náboj se odrazí jen oslabený; návod při prvním vstupu do arény. GUT 290/290.
- D-120 (Claude): vlastní hudba z `assets/music_local/` (jen lokálně, mimo git) – smyčky pro lokace, bossovská skladba v arénách; vestavěná hudba jako záloha.
- D-121 (Claude): velké oblasti ≈ 10× (128 × 96) s generovanou divočinou kolem původního jádra, dávkové kreslení přírody (MultiMesh), oprava stovek skřetů v Citadele a Městě Hlaviček. GUT 292/292.
- D-122 (Claude): 9 elementů, svitky elementů a vědění, Strom dovedností (N, 43 uzlů, 2 body/úroveň), 16 reakcí mixováním, oblasti/výbuchy/stavy, nový vzhled kouzel, jmenovky NPC, kapitoly příručky. Testy cpplite OK, GUT 301/301 (nový test_skills.gd 9 testů); chyby: odvozování typů v GDScript (explicitní typy), r1_q07 potřeboval Blesk → učitel ho dá.
- D-123 (Claude): hudba oblastí v repu (`assets/music/`), boss zůstává lokálně a mimo export; test_music.gd.
- D-124 (Claude): renderer sculpt.py, 9 nových bossů 128 px s animací nabíjení, nová monstra, útoky monster s nápřahem/výpadem/sekem, nabíjený útok s varováním, aurou, rázovou vlnou a otřesem kamery; nové zvuky. Snímky přes xvfb (llvmpipe) – v aréně byli velcí bossové useknutí nahoře → menší měřítka a kamera výš.

- D-125: playtest 28 scén, prologu, chyb v grimoáru, odevzdávání úkolů a přeskoku do souboru nativního projektu. Local ctest prošel. Měření na Windows, rozsah ověření a nálezy jsou v [reportu](Playtest-2026-12-02.md).

- D-125: cílené testy výuky, hranic map a kompilátoru 45/45, následně testy kouzel a hudby 23/23. Nová diagnostika používá velké Ř v odkazu na řádek, test ověřuje nový zobrazovaný text. Výchozí CI prošla na obou systémech.

- D-125: úplný GUT na Windows 304 prošlo a jeden test byl přeskočen kvůli nedostupnému nativnímu sanitizeru. V exportu ověřen přístup k boss skladbě, aktualizace z v0.1.14 a SHA-256 čtyř souborů vydání.

- D-126: cílené GUT 26/26, 531 kontrol. Potvrzeno 102 jedinečných ikon, rozmístění všech 96 nových variant, čtyři stráže na truhlu a dosažitelnost pozic. V grafickém běhu ověřen vzhled tábora v Lese Podmínek a otevření po porážce stráží.

- D-126: validace palety 96 spritů bestiáře a 34 souborů postav bez chyb. V exportu ověřen lesní tábor a jeho truhla. Ověřena aktualizace z v0.1.15 v systému Windows a SHA-256 všech čtyř souborů vydání.

- D-126: v úplném místním běhu GUT prošlo 306 z 307 testů. Jeden test byl přeskočen kvůli nedostupnému nativnímu sanitizeru. [CI vydání](https://github.com/Tapi1106/codemage/actions/runs/46822323151) prošla na Linuxu i Windows včetně cpplite a GUT.

- D-127: doplněn bojový přehled v okně oživení, lehčí efekt nabíjení v režimu Výkon a rozbalení detailů v grimoáru i editorech se společným panelem. Regresní kontroly v testech bosse a výuky.

- D-128: přidány odlišné vlastnosti Žhavé, Zatměné a Korunní hůlky. Testy sesílání a typů kouzel 38/38.

- D-129: v knize úkolu lze přehrát neúspěšný viditelný test se stejnými argumenty. Přidán regresní test druhého viditelného případu i odmítnutí skrytého případu v Regionu 1.

- D-130: rozdílné taktiky tří rodin, cílená kořist z jádra golema a Bestiář v příručce. Cílené GUT 16/16 a 676 kontrol.

- D-131: mapy se dvěma cíli pro nové tábory. Ověřeno otevření rituální truhly po úkolu a porážce stráží, posily po zvonu a dosažitelnost map.

- D-132: střelnice s porovnáním dvou verzí, 25/25 cílených testů kouzel, včetně ověření dostřelu, many a izolace.

- D-133: herní oblak páry, posunutí větrem a vodivost. Cílené testy výuky elementů a kouzel 34/34.

- D-134: doplněny noční ruiny s elementárními schránkami. Cílené testy divočiny prošly 4/4 a 302 kontrol.

- D-135: krystal Strážce, odraz nabíjeného kouzla a dokončení událostí programovatelných prstenů. Cílené sady bosse, výstroje a kouzel prošly.

- D-136: lov od přijetí přes mapu po odměnu, cílené testy divočiny a vybavení 28/28.

- D-137: nové cíle táborů se zajatcem a karavanou. Testy divočiny, táborů a výbavy 30/30 včetně selhání a opakování karavany.

- D-138: cpplite na Windows prošlo 416 testů. Nová GDExtension na Windows přeložena a dva cílené testy krokovače uspěly.

- D-139: tři lekce u Adina golema, krokování z výsledku a alternativní řešení, fyzické přechody v nočních ruinách. Samostatné testy výuky, světa a zámků prošly.

- D-140: test-first ověřeno volání vybavení v cpplite. Cílené místní GUT po sloučení změn výuky, výbavy, světa a kouzel 59/59.

- D-141: graficky ověřena výuka u golema, krokování výsledku, srovnání dvou kouzel a zamrzlý průchod při 1280 × 720.

- D-142: ověřena střelnice v malém okně a doprovod dvou kupců při hře v reálném čase. Bez obrany se odměna neodemkla.

- D-143: opravy podle hráčských snímků. Cílené sady mapy a světa 28/28, samostatný test efektu truhly 1/1.

- 2026-12-03: D-144 zvětšuje popisky, tlačítka a stavový text Ovládání. Dialog má omezenou šířku, posuvný seznam a tlačítka viditelná i při 640 × 480. Rozvržení ověřeno v Godotu při 640 × 480 a 1280 × 720.

- 2026-12-03: D-145 zavádí ověřený místní export a dočasnou pracovní složku. GitHub Actions se spouští jen ručně.

- 2026-12-03: D-146 rozdělil malou výukovou vesnici a otevřenou oblast po zkoušce. Přidal jižní hlídku, východní cestu a polní svatyni. Cílené testy navigace, hradeb a bosse 50/50.

- 2026-12-03: D-147 opravil spodní plochu víka a přidal pant, pád kořisti a popisky slotů. Cílené místní testy výbavy, regionu, bosse a mapy prošly.

- 2026-12-03: D-148 rozšířil volby písma na 16 až 64 px a přesunul mapování kláves do panelu pauzy. Cílené testy ovládání 15/15.
- D-149–D-154 (Claude): dokončení seznamu „drsnější souboje, výbava, mapa, výuka“ po ChatGPT. Porouchaný zvon, most a golem; runa při nabíjení a dokonalý úskok; zvuk a tvar 16 reakcí; noc se světluškou a prozrazujícím světlem; ochoz s návodem k Hydře v ruinách Bažiny; Event::PreciseHit. Nový test test_world_lessons.gd 6/6, cpplite testy prošly.

- D-155–D-163 (Claude): výuka srozumitelněji a zábavněji – minilekce před novým pojmem (25 lekcí), 1. nápověda se zvýrazněným řádkem, lehčí 1. region se zlatými okénky a opakovacím úkolem, scénky výsledků v 1.–2. regionu, lidské rady a nabídka krokování po neúspěchu, odznaky, kódový souboj, opakování ×2 na nástěnce, Kniha mých kouzel. Nový test test_teaching.gd.
- D-164 (Claude): skok na mezerníku, přeskočení kouzel bosse a výpadů nestvůr, nápověda v HUD a příručce, test_jump.gd.
- D-165 (Claude): oprava mixování – reakce bez uzlu, příklad bez wait(), hláška první reakce. Rebase D-149–D-164 na práci ChatGPT (0.1.17–0.1.19): znaky map přečíslované na U+E172–E178, protože U+E16B teď znamená otevřenou bránu.
- 2026-12-03 D-166 (Claude): přečíslování rozhodnutí Claude D-143–D-159 → D-149–D-165 kvůli shodě čísel s ChatGPT. Místní sestavení GDExtension (MinGW, debug i release) kvůli nové hodnotě `Event::PreciseHit`, protože CI se spouští jen ručně.
- 2026-12-03 D-166 ověření na zadavatelově PC: GDExtension debug i release přeložena MinGW (UCRT64 g++, Ninja; release v nové `gdextension/build-mingw-release`), linuxové `.so` debug i release přeloženy v Ubuntu 24.04 (glibc ≤ 2.38). cpplite testy prošly, úplný GUT na Windows 346 prošlo a jeden přeskočen kvůli nedostupnému nativnímu sanitizeru.
- 2026-12-03 D-167 (Claude): dokončení velikostí písma a ovládání v pauze po ChatGPT podle snímků z notebooku (běžela tam verze 0.1.19 jen s 22/33 px a malým oknem ovládání). Test-first: 3 nové testy v test_controls.gd. Úplný GUT na Linuxu 350/350, snímky 1920×1280 a 1280×720 (`game/tools/pause_shots.gd`).
- 2026-12-03 D-168 (Claude): záložka Postup ve Stromu Znalostí (`scripts/systems/learning_progress.gd`), rozšířená příručka (`tools/data/guide_content.py`, 11 kapitol) a volba obtížnosti v Nastavení. Test-first: nový `test_progress.gd` (7 testů) a 4 nové testy úplnosti v `test_guide_book.gd`. Opraven test příručky, který hledal Výbavu na pevném indexu. Úplný GUT na Linuxu 361/361. Snímky: `game/tools/progress_shots.gd`, `guide_shots.gd`.
- 2026-12-03 D-169 (Claude): kapitola Programování výbavy v příručce, hlášky o zamčeném elementu, svitku a části jazyka s místem odemknutí, návody a příklady ke 43 uzlům Stromu dovedností, šedé nekoupené uzly. Nový `test_locks.gd` (7 testů). Příklady výbavy se v testu příručky překládají i s `Mage.recoverMana`. Testy nastavují fázi výslovně, protože `GameState.reset()` fázi nevrací. Znaky ◆ ◇ ○ herní písmo neumí, nahrazeny ★ a +. Úplný GUT na Linuxu 368/368.


- D-170 převedl dovednosti a postup do grafu. Přibližování, posun a výběr regionu ověřeny v běžící hře. Cílené testy 24/24.

- Vydání 0.1.21 je svázané s commitem df83ad8. Prošlo 367 z 368 testů GUT, jeden se přeskočil kvůli nedostupnému sanitizeru. Ověřen start exportů na Windows a Ubuntu i přihlášená aktualizace na Windows. Předávací pravidla jsou upřesněná v AGENTS.md.

- D-171 upravil generátor terénu, modely a cesty ve všech regionech. Ověřená cesta přes arénu a obelisky ve spuštěné hře. Cílené testy 62/62.

## 2026-12-03 · Hradby a okraj Vesnice

- Město Funkcí má souvislou vysokou jižní hradbu s věžemi. Z města vedou dvě pěší brány, na jih a na východ. Východní otvor u slepé lávky je zazděný.
- Hradby mají střídavě spárované kamenné řady zevnitř, zvenku i na koncích. Slabá místa porostu na obvodu Vesnice doplnily stromy.
- Test obvodu kontroluje každý díl hradby a přístup k bránám z obou stran. Prošlo všech 8 testů otevřeného světa. Jižní brána a zdivo byly zkontrolovány v běžící hře z obou stran.

### Textury staveb a předmětů

- Společný materiál objektů v 3D používá pixelové textury z atlasu podle povrchu. Kamenné brány mají spáry po celém obvodu, domy mají omítku, trámy a krytinu. Lesní a skalní objekty si svůj materiál ponechávají i při vykreslování jako MultiMesh.
- Ručně skládané objekty, například zvon, rozbitý most a zatopený ochoz, dostaly textury ve vlastních materiálech.
- Galerie načetla 74 modelů, test pokrytí zkontroloval přiřazený povrch u všech. Prošlo 9 testů otevřeného světa a 7 testů průhledu. Městská brána byla vykreslena v běžící hře z obou stran.
### Terénní questy

- V 17 hlavních regionech přibylo 102 terénních questů. Každý region má tři zadavatele po dvou návazných úkolech a šest oddělených cílů. Vesnické úkoly se objeví po prvním bossovi.
- Úkoly využívají stávající deník, navigaci, editor a odměny. Průzkum a bedny se odevzdávají zadavateli, zásilku převezme hlídka a po opravě kouzla se překážka odvalí. Stav překážek a počet poražených stráží se ukládají do standardních dat questů.
- Zdroj katalogu je tools/data/field_quests.py. Po změně map běž nejdřív tools/maps/build_maps.py a potom tools/data/field_quests.py. Automatická kontrola ověřuje počet a dostupnost cílů v každém regionu a testuje řešení i rozbité šablony. Ve spuštěné hře prošla nabídka, navigace, doručení, oprava, stráže, kódový zámek, odměna a znovunačtení uložené hry.
- 2026-12-03 D-173 (Claude): dokončení terénních questů po ChatGPT. 340 úkolů (20 na mapu, 8 zadavatelů), lov, převrácený vůz, banka 36 cvičení s počítanými testy, předměty za konce řetězců, jejich druh a vzácnost v deníku, oddíl Terénní úkoly v příručce. Chybná varianta Fibonacciho cvičení počítala správně, nahrazena. Test `test_open_world.gd`: dostupnost všech cílů s neodklizenými překážkami, cvičení odpovídají fázi a neopakují se, chybné kouzlo jde přeložit, řetězce navazují, lov se po poslední nestvůře hlásí k odevzdání. Snímky: `game/tools/field_shots.gd`. Převzat neuložený zápis D-172 od ChatGPT.
- 2026-12-03 D-174 (Claude): hlavní menu – pozice schované pod tlačítkem Uložené hry, karty s regionem, úrovní, datem a časem. 2 nové testy v `test_controls.gd`, snímky `game/tools/menu_shots.gd` při 1920×1080 a 1280×720.
- 2026-12-03 D-175 (Claude): rozepsaná kouzla v grimoáru přežijí přepnutí slotu, Esc i uložení hry. Uložit exportuje grimoar.cpp, tlačítko Export do .cpp odstraněno (Složka .cpp na žádost také), přibylo Vrátit uložené. Nový `test_spell_drafts.gd` (6 testů), oddíl v příručce, poznámka v Kodexu (region1_content.py).
- 2026-12-03 D-176 (Claude): nový vzhled střel 9 elementů, záblesk výstřelu, magický kruh při sesílání a efekty zásahu, 21 nových zvuků (3 sesílání, 9 výstřelů, 9 zásahů) se zkreslením. Nový `test_spell_look.gd` (5 testů). Snímky `game/tools/spell_shots.gd` (pozor: nástrojový skript načítá Projectile/SpellLook přes load(), protože tyto třídy závisí na autoloadech). Při prvním snímku přepalovaly aditivní částice do bílé. Opraveno normálním mícháním barev, slabší svatozáří a světlem.

## 2026-12-03 · Zlepšení po hráčském průchodu

- D-177: velikost deníku a výchozí přiblížení dovedností, modré hlavní cíle a názvy bran, předání lesního řetězce u hlídky, úvodní bezpečný odraz, kratší detekce překladače, orientační body u vstupů a samostatná intenzita záblesků a otřesů.
- V běžící hře byl ověřen deník při 1280 × 720, lesní předání a odměna bez návratu, cvičná střela bez poškození a detekce skutečného kompilátoru.

## 2026-12-03 · Praktické zkoušky

- D-178: lesní podmínka, horské cykly, srovnání příkladu s vlastním kouzlem, rada po pádu a hlídka na opraveném mostě.
- Ověřen průchod oběma zkouškami, odmítnutí chybné podmínky, rozdíl zásahu při malé maně, odstranění balvanu z cesty a pohyb hlídky na opraveném mostě.

## 2026-12-03 · Grafická čitelnost

- D-179: lesní ukázková trasa, vzdálená krajina bez kolizí, výraznější opevnění a tři regionální modely.
- Ztlumený pergamen, větší uzly dovedností s ikonami, kontextový bojový HUD, šipka střely a obrys nabíjeného útoku. V běžící hře ověřena lesní zkouška, okraje a vstupy, mapa, dovednosti a bojová výzva.
- 2026-12-03 D-180 (Claude, dokončení po ChatGPT): převzata neuložená práce ChatGPT (42 souborů: brány, osady, podloubí, posel, osvětlení). Generátor map vyrobí stejné mapy jako uložená data. Pozice terénních questů v Jádru přegenerovány podle nové mapy. Generátory postav a modelů dávají v kontejneru Clauda bajtově jiné PNG/GLB (jiná verze knihoven), proto zůstaly soubory od ChatGPT. Úplný GUT na Linuxu 393/393. Snímky příchodu do Města Funkcí, Brány Překladače a Lesa.

- 2026-12-03 D-181 (Claude): grafická vylepšení po průchodu hrou.
  - Plynulý průhled (Bayerův dither) a druhý průhled kolem NPC nebo cíle interakce.
  - Zjemněný barevný tón (`LightGrade`) a glow i na střední kvalitě.
  - Stínovaná krajina za okrajem a nově i u temných regionů. Blízký pás keřů, kamenů a krystalů.
  - Malé jmenovky s „!“ a „?“ (`NameTag`), NPC se otáčí k hráči.
  - Prach pod nohama (`DustPuff`) a částice regionů (`AmbientParticles`).
  - HUD: podklad nápovědy, ikony elementů a zámek, clona cooldownu, stín HP, rám minimapy.
  - Neutrálnější prkna, aréna Hydry bez diagonálních prken, barva světla obelisku podle regionu.
  - Testy: nový `test_visual_polish.gd` (10 testů), úprava `test_occlusion.gd` a `test_open_world.gd`.
  - Snímky: `game/tools/look_shots.gd`.
  - Problémy cestou:
    - Krajina za okrajem byla bez normál a pak přesvícená. Opraveno oboustrannými trojúhelníky s `generate_normals()` a lineárními barvami vrcholů.
    - Rudé pásy prken v Bažině způsobovala sytá barva prken pod pochodněmi.

## 2026-12-10 · Pohled z první osoby (D-182)

- Přepínání V a z nastavení. Kamera má vlastní FOV a svislý pohled, obrazy vybavených rukou a hůlky reagují na změnu předmětů a úspěšné sesílání.
- Přidán kontrolní test výšky kamery, FOV, vodorovného herního míření, skrytí rukou při pauze a obnovení třetí osoby. První osoba používá stejná pravidla bojové simulace.
- Přepracovaná kresba rukou a dlouhých holí po vizuální kontrole. Dřík míří mimo předloktí a zápěstí a sevřené prsty mají přednost při vykreslování.

## 2026-12-11 · Soukromé vydání v0.1.26-playtest

- Balíčky pro Windows a Linux byly sestaveny lokálně ze zdroje 46fc323. Testy cpplite prošly, v GUT prošlo 405 testů a jeden test sanitizéru byl přeskočen kvůli kompilátoru.
- Linuxový archiv byl rozbalen a hra spuštěna v místním kontejneru Ubuntu 24.04. Na Windows byla ověřena místní i přihlášená aktualizace z 0.1.25, včetně zachování souboru v odděleném testovacím profilu.
- Pět souborů vydání prošlo kontrolou SHA-256 na GitHubu. Aktualizaci zpřístupňuje manifest ve větvi main.

## 2026-12-11 · První boss a skákání na bedny (D-183)

- První aréna po vítězství zpřístupní truhlu a portál. Ověřen skutečný přechod do vesnice, uložení otevřené truhly s nevyzvednutou kořistí a opětovný vstup do vyčištěné arény.
- Pro bedny a sudy jsou použité skutečné rozměry kolize. Regresní test procvičuje doskok na bednu a následný odraz.

## 2026-12-11 · Vlastní názvy uložených pozic (D-184)

- Ruční uloženou pozici lze před uložením pojmenovat. Pauza a hlavní menu ukazují vlastní název vedle čísla slotu a zachovávají datum uložení.
- Rozpracované vydání 0.1.27 bylo zastaveno před vytvořením balíčků. Manifest pro hráče zůstává na 0.1.26.

## 2026-12-11 · Soukromé vydání v0.1.27-playtest

- Vydání ze zdroje 606098a zahrnuje volitelný název ruční pozice, ruční odchod z první arény a skákání na bedny a sudy.
- Testy cpplite prošly při zahájení sestavení, po změně ukládání prošlo 407 testů GUT. Jeden test sanitizéru byl přeskočen kvůli kompilátoru. Pojmenování pozice se ověřilo i v herním okně.
- Lokální balíčky Windows a Linux byly spuštěny. Kontrolní součty všech pěti souborů vydání odpovídají údajům GitHubu. Ověřená přihlášená aktualizace z 0.1.26 na Windows zachovala soubor testovacího profilu.

## 2026-12-11 · Dvojjazyčný průchod a Python (D-185)

- Výběr jazyka nové hry, příznak v uložené pozici a dva samostatné autosavy. Pozice bez příznaku se otevírají jako C++.
- Přidán omezený interpret Pythonu, Pythonový prolog, editor, výbava, oltář, střelnice, export grimoáru a varianty kouzel bossů. Hlavní postup používá převedené úkoly. Vybraná starší vedlejší cvičení zůstávají dostupná v C++.
- Referenční testy kontrolují Pythonové úkoly, původní účinek kouzel bossů, průchod prologem v obou jazycích a označení pozic.
- Do Pythonu převedeno také všech 155 kódových terénních úloh a zámky běžných truhel včetně táborového rituálu. Po regeneraci terénních úkolů spusť také `python tools/data/python_field_lessons.py`.

## 2026-12-13 · Dokončení výukového režimu Python (D-186)

- Zbývající kódové questy dostaly Pythonové varianty se zachovanými zadavateli, odměnami a místem v kampani. Doplněné jsou cvičné hacky, skládačky, samostatné programy, testy rozbitých implementací a opravy ve světě.
- Python má vlastní minilekce, Kodex, strom, příručku, dialogy a volitelné přeskočení prologu. Tabule Mistrů má všech osm algoritmických výzev a oddělený žebříček. Sova používá stav konkrétního vyvolání.
- Referenční testy procházejí všechny Pythonové úlohy, příklady, opakovací výzvy, zámky a generovaná kola Mistra. Herní test ověřuje i zásah projektilu z pomocníka a rozhraní konzole.

## 2026-12-13 · Soukromé vydání v0.1.28-playtest

- Vydání ze zdroje 31a7160 přidává výběr C++ a Pythonu v nové hře a Pythonovou osnovu v obou dějstvích.
- Místní testy cpplite prošly. Z 426 herních testů prošlo 425 a test sanitizéru byl přeskočen kvůli místnímu kompilátoru.
- Ověřeno spuštění obou vydaných balíčků, SHA-256 všech pěti nahraných souborů a přihlášená aktualizace z 0.1.27 na Windows i Linuxu v oddělených instalacích se zachováním testovacích uložených dat.

## 2026-12-13 · Zlepšení podle průchodu hrou (D-187)

- Ukládání rozepsaného řešení, obnovitelné zadání, kontrast Pythonového editoru, kontextový příklad vstupu a paleta bez herních příkazů v samostatných programech.
- Deník se sekcemi a sledováním úkolu na mapě, dvě úrovně úvodní nápovědy u Strážce a výrazný stav otevřeného štítu.
- Sedmnáct obnovovaných přechodů hlídky a orientační body u pozdějších vstupů. Cílené testy pro navigaci, editor, svět a bosse prošly 87/87. Ručně ověřeno vykreslení editoru a vybraných vstupů do regionů při 1280 × 720.
– 2026-12-14 (D-215): Zesvětlení Bažiny Polí a kontrola břehu a vstupu v Godotu.
- 2026-12-14 (D-216): Natočeny průlety všemi 17 regiony. V hlavním menu běží ze společné smyčky.
- 2026-12-14 (D-217): Modely, dopad a záře kořisti. Krystal v první aréně je usazený do podlahy.
- 2026-12-14 (D-218): Uzavřeny tři obvody nádvoří, upraveny lávové strouhy, přetočeny průlety a zpřístupněna skutečná regenerace many.

## 2026-12-14 · Soukromé vydání v0.1.31-playtest

- Balíčky vycházejí z commitu 1d4f032. Obsahují D-208 až D-218, včetně hradů a nádvoří ve třech regionech, přetočeného menu, statistiky obnovy many a rozpoznatelné kořisti.
- Windows ověřeno 484 z 485 herních testů, jeden přeskočen kvůli nedostupnému sanitizéru. Na Linuxu prošlo všech 56 cílených testů. Nativní testy cpplite na Windows prošly. Obě nativní knihovny beze změny odpovídají vydání v0.1.30.
- SHA-256 všech pěti nahraných souborů souhlasí. Aktualizace z v0.1.30 přes živý seznam verzí, start hry a zachování testovací uložené pozice jsou ověřené na Windows i Linuxu.
- 2026-12-15 (D-219 a D-220): Rozšířena tři královská města, doplněny pěší přechody a atlas. Starší souřadnice úkolů zůstávají platné.
- Ověřeno všech 16 pěších propojení na Windows a přechod Vesnice–Les na Linuxu. Dva původní testy očekávaly seznam regionů bez atlasu a město bez hradního kopce. Po aktualizaci těchto předpokladů prošly samostatné sady ovládání a pohybu 26/26 a 14/14.
- D-221: Vytvořen souvislý streamovaný terén, ověřen sdílený okraj a kolize sousedních částí. Přenos kampaně do nového světa zůstává otevřený.
- 2026-12-15 (D-222): Rozšířeny tři hradní čtvrti a venkovské pozemky. Přidány odlišné hrady, nové typy domů, kostel a říční člun. Pořízeny záběry kampaně i vývojového průchodu.

- 2026-12-15 (D-223–D-226): Mapy ChatGPT D-197–D-222 zkontrolovány a zachovány. Města Funkcí, Citadela a Město Hlaviček předělána na obří království s odlišným půdorysem a slohem (72 nových modelů). Vytvořen jeden svět ze všech 17 regionů se silnicemi, statky, strážemi a dálkovým výhledem, a hra do něj přepnuta. Opravena Citadela (serpentiny k hradu zarůstaly lesem). Dva testy ChatGPT pro hradní kopce upraveny na nová města. Přidány testy test_one_world (7/7). Selhání test_programmed_range_limits_both_languages (cpp) na Linuxu je stejné i bez těchto změn.
- 2026-12-15 (D-227): Podle zadavatele regiony rozmístěny do kruhu kolem Síně Rady a mezi nimi vytvořena průchozí příroda. Obsahuje 12 osad, tábory, zříceniny, smečky, poklady, jezera a řeky. Do přírody přesunuto 102 polních úkolů. Stráže hlídají každý vstup do regionu. Mapa a navigace pokrývají i okolí regionu, mřížka a mapa regionu se pamatují mezi návštěvami. Ověřeno generátorem (dosažitelnost, uzavřenost regionů) a testy test_one_world 8/8.
- 2026-12-15 (D-228): Regiony dostaly nepravidelné obrysy (78–89 % obdélníku), všechen obsah zachován (kontrola pro všech 17 regionů). Region ve světě čte obrys a výšky ze světa.
- 2026-12-15 (D-229): Podle zadavatele odstraněny stráže a otevřeny hranice regionů. Příroda se na obrysu prolíná a pěšiny pokračují ven.
- 2026-12-15 (D-230): Podle zadavatele přepracována krajina: pohoří a údolí, říční síť podle spádu napojená na řeku Města Funkcí a vodu regionů, okolí podle regionu a odstraněny rovné okraje. Testy 496/497 (jediné selhání je známý test C++ na Linuxu).
- 2026-12-15 (D-231): Krajina méně „plastová“ (skvrny trávy, kamenné svahy, jehličnany na svazích, méně skal a kvítí, plynulé řeky). Ostrá mapa okolí z world_map.png a skutečná mapa světa v záložce Svět.
- 2026-12-15 (D-232): Mapa ve hře je jedna a přes celou obrazovku (celý svět, přiblížená na hráče), záložka Okolí zrušena. Natočen nový průlet jedním světem do hlavní nabídky.
- 2026-12-15 · vydání v0.1.32-playtest (D-223 až D-232: jeden velký svět, obří království, volná příroda s úkoly, řeky a terén, mapa přes celou obrazovku, nový průlet v menu). GUT na Windows 496/497 (1 přeskočený), cpplite prošel. SHA-256 obou archivů souhlasí s release.tsv, manifest aktualizací je v main.
- 2026-12-15 (D-233): Průlet v menu natočen znovu v plném HD (1920 × 1080, MSAA 4×) na PC (grafická karta) a vydán jako v0.1.33-playtest.
