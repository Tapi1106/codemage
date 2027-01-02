# CurrentState

## 2027-01-02 · Vydáno v0.1.45-playtest

Úvodní film hraje i po volbě „Už znám základy“ (D-299), ověřeno ve vyexportované hře. Veřejné balíčky z 6d67b5d8 a manifest v main jsou ověřené. Spouštěč ve Windows aktualizoval oddělenou instalaci z v0.1.44 a hra se spustila. Linuxový archiv se spustil v Ubuntu 24.04 bez grafiky.

## 2027-01-01 · Vydáno v0.1.44-playtest

Veřejné balíčky z 68f75567 a manifest v main jsou ověřené. Spouštěč ve Windows aktualizoval oddělenou instalaci z v0.1.43 a hra se spustila. Linuxový archiv se spustil v Ubuntu 24.04 bez grafiky. Filmy zůstávají ve vydání `films-1`.

## 2027-01-01 · Hra bez myši na notebooku (D-298)

Q a R otáčí pohled i za chůze, 7 až 0 sešlou kouzla 1 až 4. Ověřeno testem a v okně hry se současně drženými klávesami. Na skutečném touchpadu nevyzkoušeno.

## 2027-01-01 · Vydáno v0.1.43-playtest

Veřejné balíčky z cd13c45a, filmy ve vydání `films-1` a manifest v main jsou ověřené. Spouštěč ve Windows aktualizoval oddělenou instalaci z v0.1.42, hra nabídla filmy, stáhla je a přehrála úvod. Linuxový archiv se spustil v Ubuntu 24.04 bez grafiky a stáhl filmy v úsporné kvalitě.

## 2027-01-01 · Filmové předěly z Blenderu (D-296, D-297)

- Hra má 27 filmů, dohromady asi 22 minut: úvod světa, nástupy devíti bossů, příběhové předěly po bossech, návrat domů, přechod do druhého dějství, závěr, scéna po titulcích a devět filmů živlů. Mají hudbu a české i anglické titulky, mluvené slovo žádné.
- Vznikají v dílně `tools/cinematics/` ze skutečných herních míst a postav, zásady jsou v `docs/CINEMATICS.md`.
- Nejsou v balíčku hry. Stahují se zvlášť ve dvou kvalitách (1920×816 se 144 snímky, 1280×544 se 72 snímky) z vydání `films-1`. Nabídne je instalátor, po aktualizaci jednou hlavní menu a kdykoli stránka Filmy. Stahuje se na pozadí a bez filmů hra běží jako dřív.
- Hra filmy pouští ve spouštěčích příběhu (autoload `Cinematics`), viděné jsou v galerii hlavního menu, předěly jde vypnout v nastavení.
- Známé mezery: hra nemá závěrečné titulky (film po titulcích hraje hned po závěru). Neověřeno: gamepad, průchod celou hrou se všemi spouštěči.

## 2026-12-27 · Vydáno v0.1.42-playtest

Veřejné balíčky z fe0e24e0 a manifest v main jsou ověřené. Spouštěč ve Windows aktualizoval oddělenou instalaci z v0.1.41 a hra se spustila. Linuxový archiv se spustil v Ubuntu 24.04 bez grafiky.

## 2026-12-27 · Nástroje všech jazyků od instalátoru (D-295)

- Instalátor nabídne jazyky a stáhne jejich překladač a Git. Spustit jde i znovu. Hra si chybějící nástroje dotáhne sama na pozadí.
- `test_update.py` zkouší i nástroje (špatný součet, nefunkční program, souběh dvou procesů), prošel na Windows i v Ubuntu 24.04. Všechny archivy se na obou systémech stáhly a spustily, vyexportovaná hra pro Windows si dotáhla Javu.
- `test_outside_tools` s nástroji od instalátoru prošel ve všech sedmi jazycích. Celá sada: 982 testů, 981 prošlo, 1 čeká na sanitizer.
- Nezávislá kontrola našla deset věcí, všechny jsou opravené: linuxový instalátor po neúspěšné instalaci balíčku tiše skončil, hra stahovala po neúspěchu při každém spuštění, zbytečně se stahoval Git a GCC, zůstávaly dočasné složky, starší balíček vracel novější hru.
- Terminál z deníku v Linuxu: skript vyzkoušený v kontejneru s xterm, gnome-terminal, GNOME Console, Xfce Terminal, Konsole a kitty.
- Neověřeno: okno instalátoru na skutečném linuxovém desktopu (jen s napodobeným `zenity`), terminály Ptyxis, Alacritty a foot, pomalé připojení.

## 2026-12-27 · Výuka pro samostatné programování (D-283 až D-294)

- Postup: úkol s poslední nápovědou jde zopakovat, „zvládnuto“ znamená zkoušku s odstupem, deník vede Knihu cechu (17 kroků jednoho projektu) a čtyři projekty mimo hru se skutečným překladačem a Gitem. Cizí program k opravě (Rezervace klubovny) je ve všech sedmi jazycích.
- Python má vlastní kurz: 181 úkolů, 48 témat, 165 úloh do terénu a 25 nepovinných mezikroků. Jeho interpret běží na novém jádru a chová se jako CPython 3.12.
- C++ má ve 2. dějství 32 mezikroků. JavaScript, C#, Java, C a SQL mají ke každému tématu tři úlohy na nástěnku a ke zkoušce.
- Obsah ověřuje `verify.py` skutečným překladačem nebo interpretem a `check_content.gd` ve hře, obojí i s jinými správnými řešeními.
- Java je ověřená JDK 25 a C# .NET 9, vzorová i jiná správná řešení bez chyb. Neověřeno: sanitizer C++ (na tomto počítači není), skuteční začátečníci.

## 2026-12-26 · Terénní úlohy C++ (D-288)

V 17 krajích je 153 různých oprav kódu. Zkoušky zůstávají zvlášť. Testy kontrolují témata, vzorová řešení, výchozí chyby a oddělení Pythonu. Všech 155 původních úloh Pythonu má zachované zadání, kód, pojmy i testy.

## 2026-12-26 · Výuka v pracovní větvi (D-287)

Kniha cechu v SQL má 17 kroků. C++ má minilekce pro 78 pojmů a 171 šablon výzev. U bossů prvních devíti krajů se procvičuje místní učivo, v dalších krajích přibyly nápovědy. Opraveno hodnocení znaků a velkých čísel na nástěnce i kontrola obou jazykových verzí zadání projektů.

## Lidé při práci a lodě (D-277)

Ve světě pracuje 519 lidí 29 řemesel s vlastní animací, nejvíc ve třech velkých městech, ve vesnicích a osadách jich je pár. Městy chodí 585 obyvatel a chodci jsou i v osadách. Po vodě plují veslice s lodníkem a plachetnice s posádkou. Hráč je při plavání ponořený po pás. Neměřeno na Latitude 7320.

## Hackování a růst síly (D-274 až D-276)

Hacknout jde kouzlo každého bosse a zhruba každá druhá salva střílejících monster. Hra při tom stojí a upravit jde cokoliv v rámci Hack Points. Učeň vidí, kde upravovat, vyšší obtížnosti ne. Kód s chybou vybuchne hráči v rukou, každý element jinak. Omráčí jen odražené kouzlo. Příručka má kapitolu Hackování. Později naučené elementy jsou silnější a posilují i ostatní, divočina sílí s příběhem a každá oblast má vlastní monstrum.

## Monstra a divočina (D-270 až D-279)

V divočině žije 162 druhů monster (D-279), 71 z nich střílí různými tvary střel (D-281), kouzla nechávají na zemi následky a 29 druhů míchá dva elementy (D-280). Dovednosti a všech 16 reakcí mají ukázková videa z první osoby, v kartě ve stromu a v kapitole Míchání kouzel (D-282). Prvních 30 druhů má navíc barevné podoby z bestiáře. Divočina je zalidněná po celé mapě i mimo cesty (`wild_spawner.gd`), ve městech a vesnicích monstra nejsou a ani tam nevejdou. Truhly jsou pevné předměty.

## Slabší notebooky, uložené hry a nové rozhraní (D-263 až D-267)

Hra má jeden úsporný vykreslovač, tři kvality grafiky a hlídání plynulosti, bloky světa se staví ve vlákně. Notebook s grafikou v procesoru začíná v kvalitě Výkon. Uložených pozic je libovolně mnoho a mají obrázky, F5 a F9 rychle ukládá a načítá. Všechna okna mají jednotný vzhled podle [UI.md](UI.md). Rozhraní se samo zvětší podle monitoru a hráč si v Nastavení upraví velikost celku i jednotlivých částí obrazovky. Na cílovém notebooku (Latitude 7320 Detachable) zatím neměřeno.

## Živá města (D-273)

Ve třech velkých městech žije 585 obyvatel, stojí v nich 46 obchodníků deseti druhů a je tam 28 městských úkolů. Výstroj je v pozdějších městech silnější a dražší. Obchodníci jsou zeleně na mapě a mají nad hlavou minci. Nové jsou lektvary (H, G), prodej výstroje a nocleh.

## Modely, základy, lodě a veřejné aktualizace (D-259 až D-262)

Všech 200 modelů je uzavřených ze všech stran a mají detail i zblízka, varianty se liší tvarem. Stavby stojí na základech hluboko v zemi (kontrola 915 813 staveb světa: 0 mezer). Vodu oživují nové lodě a mola na kůlech. Předměty herních událostí jsou skutečné modely. Spouštěč se umí aktualizovat z veřejné adresy bez účtu. Stav každého modelu je v [ModelAudit.md](ModelAudit.md). Repozitář je od 24. 12. 2026 veřejný a hráčům se nabízí v0.1.39-playtest.

## Mosty, řeky, hrady a silnice (D-256 až D-258)

Každý most vede kolmo přes řeku od břehu k břehu a je jeden záznam v `<mapa>.bridges.json`. Řeky tečou údolím od pramene s tůní, v rovině meandrují. Hradní kopce mají širokou mírnou patu, města stojí na rovině. Data kontroluje `py -3.12 tools/maps/audit.py world`. Známé meze: břeh sleduje mřížku 1 m, v Městě Funkcí má 9 starých domů vchod do zástavby.

## Voda, břehy a plavání (D-255)

Řeky klesají jen po proudu, jezera mají rovnou hladinu, z vody jde vyplavat na břeh kdekoli. Hráč i nepřátelé ve vodě plavou. Stavby mají základy pod zemí, hrady stojí celé na rovné plošině. 

## Cesty ve světě (D-249)

Na všechny cesty, dlažbu a mosty v otevřeném světě jde vyjít (sklon ≤ ≈ 30°).

## Sudy na svahu (D-254)

Sudy, bedny, lavičky, vozíky, studny a stánky stojí na svahu na zemi.

## Ploty na svahu (D-253)

Ploty, živé ploty, zídky, záhony, kameny a keře se na svahu sklánějí s terénem a nevisí ve vzduchu.

## Stromy u cest (D-252)

Podél cest, mostů a stezek je volný pruh jednoho pole bez stromů, koruny do cest nezasahují.

## Cesty v královstvích (D-251)

Cesty v Citadele, Městě Funkcí a Hlavičkovém městě nemají úsek strmější než 30°. Mlýny a stodoly stojí na zemi jako domy.

## Domy na svahu (D-248)

Domy stojí na nejnižším bodu půdorysu, pod nimi není mezera a v první osobě nejde vidět dovnitř.

## Hrad na kopci (D-250)

Hrad Města Funkcí stojí na plošině s mírnou cestou od řeky. Hradby, věže a domy ve všech třech královstvích stojí na rovném základu. Otevřený svět je přegenerovaný.

## Voda (D-247)

Vodou se dá pomalu brodit. Hladina je hladká, bez mřížky, s odleskem oblohy a pěnou u břehu.

## Mosty (D-246)

Mosty a lávky mají zábradlí jen podél vody, paluba je průchozí bez sloupků. Ověřeno snímky lávek u Vesnice Proměnných a testem v test_review_fixes.

## Paměť mapy (D-245)

Mapa otevřeného světa nevytváří záložky ani druhý atlas. Po čtyřech načteních a uvolněních lesní scény se počet uzlů pokaždé vrátil na 37 bez osiřelých uzlů.

## Navigace (D-244)

Šipka cíle a vzdálenost jsou vlevo nahoře vedle minimapy mimo dráhu hole. Ověřeno při sesílání v 720p a 1080p.

## Vstupní test (D-243)

Opakované kliknutí na „Vyhodnotit“ zobrazí jediný výsledek. Po změně odpovědi předchozí výsledek zmizí.

## Návrat po smrti (D-242)

Po smrti se hráč objeví na posledním klidném místě, kde kolem nebyl nepřítel, ne u vstupu do kraje.

## Anglická verze bez českých zbytků (D-241)

Startovní kouzlo, prázdné sloty, nápisy u bosse a nové úrovně i texty editorů jsou v anglické hře anglicky.

## Les bez skoků (D-240)

Podrobné stromy a vzdálené kužely se prolínají podle vzdálenosti, les při přechodu mezi bloky neposkakuje.

## Obloha a opravy logiky (D-236, D-237)

Otevřené kraje mají oblohu s modrošedým zenitem a teplým horizontem, pyl ve vesnici je jemný. Nová hra nedědí hůlku, přeskočený prolog zapíše Ohnivou střelu do Knihy kouzel, pokrok úkolů se ukazuje ve všech krajích a splnění úkolu se ohlásí jednou.

## Stromy u cest (D-239)

Listnáče u cest mají vyšší kmen, takže koruna v první osobě nezakrývá výhled.

## Jmenovky NPC (D-238)

Jména nad NPC jsou větší, mají silnější obrys a neblednou kvůli výšce jmenovky nad hlavou.

## Ruce v první osobě (D-235)

Ruka s holí se drží vlevo od lišty kouzel a log zpráv v první osobě končí před levou rukou.

## Minimapa ve světě (D-234)

Minimapa se kreslí jen do svého rámečku a ve světě už nepřekrývá obrazovku. Popisek kraje s pokrokem se vejde vedle mapy.

## Celá hra v jedné velké mapě s volnou přírodou (D-223 až D-227)

Svět má 2101 × 1938 polí (asi 4 km²; `data/maps/world.txt`, výšky `world.heights`). Hra začíná i pokračuje ve scéně `scenes/main/world.tscn`. Šestnáct regionů leží v kruhu kolem Síně Rady uprostřed, v pořadí příběhu. Mezi nimi je volná příroda (D-230): terén s pohořími, hřbety a údolími a řeky, které tečou podle spádu z hor do údolí a dál k odtoku průlomem na jihu. Řeky se spojují v síť a protékají jezery v kotlinách (16 jezer). Řeka Města Funkcí i vodní plochy ostatních regionů na síť navazují. Okolí ladí s regionem: u Hor, Citadely a Věže je vyšší terén se skalami a jehličnany, u Bažiny a Propasti mokřady s tůněmi, u vesnic, Akademie, Soudu a Síně Rady pole a meze, kolem Lesa a Skladů hustší lesy. Přes řeky vedou mosty a lávky, takže je celá příroda průchozí. Najdeš tam 12 osad u silnic (domy, zahrádky, studny, pole, mlýny, vesničané), tábory nepřátel s truhlou, zříceniny, smečky a poklady. Část polních úkolů každého regionu (102) se odehrává v okolní přírodě (`world_field_sites.json`). Zadavatel zůstává v regionu.

Regiony nejsou obdélníky: mají nepravidelný obrys (D-228), který plynule přechází do okolní krajiny. Na hranici se příroda regionu a světa prolíná a pěšiny pokračují ven (D-229). Hranice je otevřená a stráže nejsou, takže hráč může chodit, kam chce. Postup vedou úkoly a navigace a regiony propojují silnice. Arény bossů zůstávají samostatné scény s portálem v regionu (portál dál otevírají úkoly).

Krajina ve hře není „plastová“ (D-231). Tráva má tmavší a sušší skvrny a strmé svahy kamenný odstín. Na svazích rostou jehličnany, skály jsou jen na strmých a vysokých místech a řeky mají plynulé břehy a hladinu. Mapa ve hře je jedna a jde přes celou obrazovku (D-232): celý svět z `world_map.png` (1 pixel = 1 pole, stínovaný reliéf) s názvy regionů, trasami úkolů a hráčem. Otevře se přiblížená na okolí hráče, kolečkem se přibližuje a „1×“ ukáže celý svět. Minimapa jede s hráčem. Hlavní nabídka má na pozadí nový průlet jedním světem (sedm záběrů: Vesnice u jezera, Město Funkcí s řekou, Citadela, horské údolí, Město Hlaviček, pole u Soudu a výhled na střed světa). Motiv je vpravo, protože vlevo je nabídka. Terén se kreslí po blocích 32 × 32 kolem hráče. Dál je vidět hrubý terén, lesy a dominanty (hrady, katedrály, mlýny). Region, k jehož území hráč patří (nejbližší region), dodává postavy, úkoly, nepřátele, hudbu a náladu. Mapa regionu a navigace k úkolům zahrnují i 110 m přírody kolem regionu. Při přechodu do území jiného regionu se vymění jen tato data (krátké prolnutí a nápis kraje), terén zůstává.

Tři hlavní města jsou obří království 256 × 304 polí s vlastním stylem: Město Funkcí (řeka, oválné Staré Město, hrad na kopci, Nové Město), Citadela Tříd (hradní skála se třemi prstenci hradeb a serpentinou) a Město Hlaviček (poloostrov v jezeře, kanály, palác na ostrově). Kolem jsou pole, sady, vinice, mlýny, statky, lesy a potoky.

Uložené hry dál nesou scénu a souřadnice regionu, takže starší pozice fungují. Scény regionů zůstávají pro testy a jako nastavení regionu.

Řeky a jezera mají animované vlnky, mělčiny a šikmé břehy. Navazující krajina vyplňuje mezery za hranicemi. Okolí zadavatelů, úkolů a portálů má volnější průchody a kratší dosah jmenovek (D-213 a D-214).

Dříve rovné regiony mají v otevřených přírodních plochách nízká návrší do výšky přibližně jednoho metru. Cesty, dlažba, základy staveb a portály mají rovný podklad (D-212).

Plynulejší břehy a okraje ve výškovém terénu, za hranicemi boss arén je vidět navazující krajina regionu (D-211).

Půl bochníku a další úkoly se zlatým polem otevřou editor přímo na úpravě. Výška editace se řídí velikostí písma (D-208). Les za vesnickým portálem má světlejší a širší cesty, volnější okraje a plynulejší svahy (D-209). Mířená střela v první osobě vyletí po paprsku zaměřovače. Projektily kontrolují i úsek mezi fyzikálními kroky (D-210).

V hlavní nabídce Uložené hry lze přejmenovat a po potvrzení smazat ruční i automatické pozice (D-206). Zaměřovač v první osobě odpovídá středu pohledu při míření nahoru i dolů (D-207).

Horská karavana vyhodnocuje dosažení cesty s tolerancí pro přepočet souřadnic na svahu (D-205).

## Míření ve třetí osobě na svahu (D-204)

Ve třetí osobě hráč určuje směr v rovině mapy. Při seslání se k němu přidá místní sklon terénu ve směru střely. Let pokračuje rovně i za hřebenem. První osoba dál míří přesně podle pohledu.

## Přepínání pohledu z HUDu (D-203)

Tlačítko vedle statistik ukazuje aktivní pohled. S podrženým Ctrl lze pohled přepnout kliknutím. Tlačítko i nastavitelná klávesa ukládají volbu do stejného nastavení.

## Výškový terén tří regionů (D-202)

Hory mají serpentinovou pěšinu k hřebeni, sedlo a skalní sráz navazující na okolní krajinu. Les dostal zvlněné návrší a Bažina nízké ostrůvky při rovné hladině. Pohyb, skoky, rekvizity, portály, kamera a varovné kruhy střetů používají výšku terénu. Mapa oblasti odstínem znázorňuje vyvýšeniny.

## Míření a programovatelný dosah kouzel (D-201)

Střely ve směru pohledu používají svislé míření v první osobě. Ve třetí osobě lze s uvolněným kurzorem přes Ctrl určit vodorovný směr. Po dosažení limitu střela krátce vyhasne. Čtvrtý nepovinný parametr shoot v C++ a Pythonu udává dosah v metrech a promítá se do střelnice.

## Opravy po revizi kampaně (D-200)

Pozice se zapisují přes vedlejší soubor a načítají se až po ověření struktury. Pozdní výsledek nativního překladu zůstane oddělený od nově otevřeného úkolu. Backend ověřuje názvy souborů projektu před zápisem, čtení výstupu po skončení procesu má časový strop. Grimoár zpřístupňuje sloty klávesnicí a příklad proměnné odpovídá jazyku. Varování kovárny kopíruje bezpečné ostrůvky. Přehled ověření je v [revizi z 13. prosince](Audit-2026-12-13.md).

## Výprava za obeliskem a Zatopená kovárna (D-199)

Ukradený obelisk spojuje Sklady, Bažinu a Hory. Oprava směrování má verzi C++ a Python. Volba kupců otevře obchod a volba hlídky samostatné hlášení. Lesní světlice má časovaný doprovod a alternativní úkryt s banditou. V Kovárně lze před bojem přepnout vodu a změnit pohyb i útok bosse. Lucerna Bludičkáře má F7 a odhalí nepovinnou stopu. Nasazený pečetní prsten při odrazu vrátí manu.

## Pět regionálních dobrodružství (D-198)

Les, Hory, Bažina, Sklady a Soud mají po třech stopách a vlastním zakončení. Žlutou značku lze na mapě zapnout i vypnout. Sledovaná trasa se posouvá za další stopou. Hory, Bažina a Sklady používají stávající editor úloh v C++ i Pythonu. Bludičkář, Kamenný obr a Bednožrout bojují v terénu. Písař bez tváře má samostatnou síň s číslovanými pečetěmi a návratem před portál. Lesní volba určuje zkratku a obyvatele u jejího druhého konce. Hotové zkratky jsou obousměrné a odměnu lze vyzvednout jednou za uloženou pozici.

## Střelnice, záznam seslání a vedlejší zakázky (D-197)

F5 v grimoáru porovnává koncept s uloženým kouzlem na střelnici s volitelným druhým terčem. Přehrání seslání krokuje poslední skutečný běh nezměněného kódu a ukazuje zaznamenané výsledky přímých střel. Receptář uchovává pojmenované verze v uložené pozici. Po Strážci čeká u vesnice doprovod kupců. Ostře slyšitelná stopa ve Skladech vede k jednorázové odměně.

## Hudba, zvuky a zpětná vazba v boji (D-195)

- **Hudba:**
  - Každý region má vlastní středověkou skladbu (vlastní syntéza), města hrají zadavatelovu Hra.mp3.
  - Hlasitost je srovnaná, skladby se prolínají a při rozhovoru a v oknech se hudba ztiší.
- **Zvuky:**
  - Pod hudbou hraje zvuková kulisa prostředí.
  - Úkoly, mince, předměty, truhly, dovednosti a testy mají vlastní zvuky. Tlačítka cvakají, knihy šustí a postavy v rozhovoru „mluví“.
  - Zvuky nepřátel jsou prostorové.
- **Boj:** nepřítel má po zásahu ukazatel životů, vyskakují čísla poškození a při smrti obláček. Při zásahu hráče zrudnou okraje, při nízkých životech je slyšet tlukot srdce.

## Opravy z revize hry (D-194)

- Nepřátelé nestojí u místa příchodu. Hradby a brány se kolem hráče prosvítí.
- Zprávy vlevo dole po chvíli zmizí. Jmenovky postav mají stálou velikost.
- HUD ukazuje šipku a vzdálenost k hlavnímu cíli a u jména regionu pokrok „úkoly x/y“.
- Grimoár umí rychlou zkoušku kouzla (F5).
- Příručka má obsah a hledání. Mapa je velká. Strom znalostí má čitelné uzly.
- Hlavní menu má pozadí z vesnice. Hory jsou kontrastnější a okraje kamenných map jsou dozdobené.

## Přehlednější okna (D-193)

- Všechna okna mají jednotný štíhlý středověký rám (tenké zlaté kování). Čtecí okna, jako deník a lekce, jsou dál na pergamenu.
- **Grimoár:**
  - vlevo sloty s ikonou a typem;
  - uprostřed kód;
  - vpravo hledatelná Nápověda, klik vloží volání do kódu;
  - dole jeden stavový řádek a tlačítko Uložit (Ctrl+S).
- **Editor kódu:** připravené kousky kódu jsou v nabídce „+ Vložit“. Chyba se ukáže krátce přímo za řádkem a podrobně pod kódem.
- **Úkol:** výsledky začínají počtem prošlých testů, u neprošlého viditelného testu je očekávaná a skutečná hodnota. Okno se vždy vejde na obrazovku.
- **Pauza:** pozice jsou karty.
- **Deník:** úkoly jsou řádky.
- **Strom dovedností:** tabulku reakcí ukáže bublina.

## Příchod bossů a hudba (D-190)

- Při vstupu do arény běží cinematic. Kamera nejdřív proletí arénou, pak se z nízkého úhlu dívá na příchod bosse a nakonec plynule dojede do pohledu, který má hráč zvolený (3. nebo 1. osoba).
- Způsob příchodu podle bosse:
  - vyleze ze země: Strážce, Golem, Hydra (ta z bahna),
  - seskočí z výšky: Vlk, Rytíř,
  - zhmotní se: Archivář, Mág,
  - sestoupí z temnoty: Stín,
  - „vyrenderuje se z chyb“: Undefined Behavior.
- Po řevu se ukáže titulek se jménem a přízviskem bosse.
- Jakákoli klávesa úvod přeskočí. Při dalším příchodu do stejné arény se hraje zkrácená verze. Pod GUTem se úvod sám nespouští.
- Každý boss má vlastní skladbu `boss_<id>.ogg` (orchestrální syntéza v `tools/music/`, styl podle zadavatelovy předlohy Boss.mp3). Úvodní 4 takty skladby hrají pod cinematicem.
- Města, Citadela, Soud, Sklady, Město hlaviček a Brána překladače hrají zadavatelovu skladbu Hra.mp3 jako `realm.ogg`.

## Čitelnější HUD a orientace ve světě (D-188)

HUD po úvodním zobrazení zkratek přejde na malý štítek s přehledem při najetí. Cíl má až dva řádky s kontrastním podkladem. Zamčené sloty jsou kompaktní. Okraje venkovních map mají rozmanitější siluety, přístupy k regionálním branám se odlišují povrchem. Soud, bažina, Sklady a Kovárna mají upravené vstupy nebo osvětlení. Varování nabíjených útoků mají uzavřený obrys a odražená střela má vlastní zvuk, záblesk a směrovou značku.

## Čitelnost výuky a orientace (D-187)

Editor ukládá rozepsané kampaňové i terénní úkoly při zavření. Zadání lze obnovit po potvrzení. Deník skupinuje úkoly a umí je sledovat na mapě. Strážce má odstupňovanou nápovědu a viditelný stav štítu. Jedna oprava v každém regionu obnoví trasu hlídky. Vstupy do pozdějších regionů mají nové orientační body.

## Sedm programovacích jazyků (D-268)

Nová hra nabízí C++, Python, JavaScript, C#, Javu, C a SQL. Pět nových jazyků má vlastní interpret, osnovu, úkoly všech 17 oblastí, malé úlohy v terénu, prolog, minilekce, Kodex, příručku, kouzla bossů, háčky výbavy a Tabuli Mistrů. S jazykem se mění zadavatelé úkolů i místa polních úkolů. C++ a Python zůstaly beze změny a jejich uložené hry také. V SQL jsou světem tabulky (`me`, `enemies`, `actions`), okno úkolu ukazuje vstupní tabulky i výsledek dotazu. Každý z pěti jazyků má vlastní příběh cechu ([LANGUAGE_STORIES.md](LANGUAGE_STORIES.md)), 181 úkolů a 85 až 94 polních úloh. Hra uznává i jiná správná řešení než vzorové. Popis je v [LANGUAGES.md](LANGUAGES.md).

## Výukové režimy C++ a Python (D-186)

Další jazyky popisuje D-268. Volba C++ nebo Pythonu patří k uložené pozici a automatická uložení jsou oddělená. Starší pozice bez tohoto údaje používají C++. Python má vlastní prolog i zkoušku přeskočení, kódové úkoly ve všech 17 oblastech, 155 úloh v terénu, zámky a opravy, kouzla a vybavení včetně přivolané sovy. Minilekce, nápovědy, Příručka, Kodex a Strom Znalostí se drží jazyka pozice. Druhé dějství Pythonu nabízí konzoli, výjimky, algoritmy a testy s assert. Po Mistrovském díle je na Tabuli Mistrů osm Pythonových výzev s vlastním místním žebříčkem.

## Názvy uložených pozic (D-184)

Po volbě Uložit v ručním slotu lze vyplnit nepovinný název pozice. Pauza i hlavní menu ukazují název u čísla slotu. Při dalším uložení se nabídne stávající název.

## První aréna a skákání na rekvizity (D-183)

Po porážce Strážce Typů se v aréně objeví truhla a portál k vesnici. Hráč po vítězství odchází interakcí s portálem. Vyčištěnou arénu lze znovu navštívit pro zbylou kořist. Bedny a sudy mají kolizi podle skutečné výšky a hráč na nich může přistát.

## Pohled z první osoby (D-182)

Klávesa V a volba v nastavení přepínají mezi pohledem z první a třetí osoby. První osoba má svislý pohled myší, vlastní FOV 50–95° a ruce reagující na vybavenou hůlku, zbroj, rukavice a prsteny. Pohled a FOV se ukládají do nastavení. Kouzla používají stávající pravidla a jejich projektily letí ve vodorovné bojové rovině.

**Milník:** M12 dokončeno (2. dějství kompletní: regiony 9–15, Finále 2, Režim Mistra); M9 rozpracováno (M8, M10, M11 hotové). Dříve: M8 rozpracováno – Regiony 2 „Les Podmínek“ (D-064), 3 „Smyčkové hory“ (D-065) a 4 „Město Funkcí“ (D-066) hotové. M7b dokončeno (D-045–D-062).

M7a dokončeno (D-036–D-042, D-044) – hotové části 1 (D-036: `main`, `std::cout/cin/endl`, `long long`) , 2 (D-037: vlastní `enum class`), 3 (D-038: vlastní `namespace`), 4 (D-039: pole, `std::vector`, range-for), 5 (D-040: metody `std::string`, iterátory, `std::array`), 6 (D-041: `new/delete`) a 7 (D-042: chytré ukazatele, RAII).
Ověřeno také „Kouzlo bez magie“ s konzolí, automatickým vyhodnocením a obsahem pro Region 4.
Projekt připravený na práci z Windows (D-035, `docs/SETUP_WINDOWS.md`). 2. dějství je naplánované (PLAN M10–M12).

## Vzhled světa a HUD (D-181)

- Stromy a zdi mezi kamerou a hráčem se plynule zprůhlední. Totéž platí kolem NPC nebo cíle „[E]“, ke kterému hráč jde.
- Barevný tón regionů je jemnější (`LightGrade`) a plameny pochodní září.
- Za okrajem mapy je stínovaná krajina s keři, kameny nebo krystaly. Mapy mají velké skvrny světlejší a tmavší země.
- Jmenovky NPC jsou menší a ukazují se jen zblízka. Nad zadavateli svítí „!“ (nabídka) nebo „?“ (odevzdání).
- NPC se otočí k hráči. Pod nohama se při chůzi a po dopadu zvedne prach.
- Každý region má vlastní částice: světlušky, popel, prach, sníh nebo bity.
- HUD:
  - nápověda kláves má tmavý podklad a po minutě zeslábne,
  - sloty ukazují ikonu elementu, zámek a stahující se clonu cooldownu,
  - HP má světlý „stín“ ztraceného zdraví,
  - minimapa má nýtovaný rám.

## Kouzla (D-176)

Každý element má vlastní tvar střely, záblesk výstřelu, efekt i zvuk zásahu. Sesílání má magický kruh pod mágem a zvuk podle typu kouzla.

## Grimoár (D-175)

Rozepsaný kód každého slotu se pamatuje i po přepnutí, zavření a uložení hry. Uložit kouzlo zároveň exportuje do grimoar.cpp.

## Hlavní menu (D-174)

Pozice jsou pod tlačítkem Uložené hry. Každá karta ukazuje region, úroveň, datum a čas uložení.

## Terénní questy a prostředí (D-172)

V 17 hlavních regionech je 340 terénních questů, 20 na každé mapě od 8 zadavatelů (D-173, původně 102 v D-172). Druhy: průzkum, zásilka, lov, střežená bedna a oprava kouzla u překážky. Konce řetězců a bedny dávají předměty. Úkoly vedou k průzkumu, zásilkám, střeženým truhlám se zámky a opravám překážek. Zadavatelé jsou i mimo osady. Stav questů, padlé stráže a odvalené překážky se ukládají do standardních dat uložené hry. Městské hradby mají souvislý obvod s průchozími branami a modely prostředí používají povrchy z atlasu textur.

## Brány a osady (D-180)

Brána mezi regiony postaví hráče na cestu uvnitř mapy a kamera se otočí do oblasti. Vstupy mají orientační modely na obou okrajích, Město Funkcí podloubí a posla.

## Grafická čitelnost (D-179)

Lesní ukázková trasa má čitelnější příchod, hlídku a mýtinu pro zkoušku. Venkovní hranice mají nehratelnou scenérii v dálce. Vybrané vstupy rozlišují vlastní stavby a siluety. Pergamen je klidnější, uzly dovedností čitelnější a projektily i jejich nebezpečná plocha mají jasnější bojové signály.

## Praktické zkoušky (D-178)

Les Podmínek a Smyčkové hory mají navazující zkoušky s výsledkem přímo ve světě. U dokončené runy lze na střelnici porovnat příklad s uloženým kouzlem. Po prohře v aréně se ukáže krátká rada odvozená z odehraného pokusu.

## Hráčská orientace a tempo (D-177)

Deník se přizpůsobuje obrazovce, mapa rozlišuje hlavní cíl a vedlejší nabídky a minimapa ukazuje další krok kampaně. Lesní hlídka přímo navazuje předání zásilky na výpravu ke skrýši. První Strážce nabízí bezpečný nácvik odrazu, první nativní úkol detekuje kompilátor. Regionální vstupy mají orientační body a nastavení umí ztlumit záblesky a otřesy zvlášť.

## Předání (2026-11-29)
- **Hotovo:** M0–M6b a M7a. Testy cpplite 327/327 (GCC na Windows a Linuxu, Clang s ASan/UBSan na Linuxu) a GUT 157/157 na Windows včetně referenčních řešení, prologu a nových testů konzole.
- **Windows 11 ověřeno:** Godot 4.7.2 otevřel grafické okno s DLL z CI. Místní testy cpplite 327/327 (GCC/MSYS2) a GUT 153/153. Stažení obou DLL funguje ve Windows PowerShellu 5.1 (D-043).
- **Kouzlo bez magie:** v Regionu 4 a fázi 4 se úkol nabídne v deníku. V knize úkolu lze spustit `main()` s vlastním vstupem, spustit viditelný a skryté testy a odevzdat řešení. Průchod deníkem a konzolí ověřen v připraveném herním stavu Regionu 4. Podle plánu vznikne mapa Regionu 4 v M8.
- **M7b část 1:** vlastní `struct/class` od fáze 7, členy, přístup, agregátní a výchozí inicializace, hodnotové kopie. Testy cpplite 332/332, GUT 158/158.
- **M7b část 2:** nevirtuální metody zapsané ve třídě, implicitní objekt a `this`, `const` a zapouzdření. Testy cpplite 339/339, GUT 159/159. Clang s ASan/UBSan je součástí GitHub CI (D-047).
- **Kontrola a opravy (Claude, 2026-11-30):** CI šetří minuty, repo připravené ke zveřejnění (MIT, D-048). D-049: `vector{…}` je seznam prvků, zúžení ve `{…}` je chyba, `->` u ukazatele na vector/string. Testy cpplite 346/346, GUT 159/159.
- **D-050:** typy členů (vnořené struct, pole, vector, const) a výchozí inicializátory členů jako výrazy. Testy cpplite 351/351.
- **D-051:** vracení referencí, const ukazatele, převod pole na ukazatel, metody mimo třídu, sizeof, `->` u chytrých ukazatelů, Kodex. Testy cpplite 359/359, GUT 160/160.
- **D-052:** konstruktory, inicializační seznamy, delegace, explicit, = default/= delete. Testy cpplite 365/365, GUT 160/160.
- **D-053:** destruktory, kopírovací a přesouvací konstruktor a operator= (pravidlo 0/3/5), T&&, emplace_back. Testy cpplite 371/371, GUT 160/160.
- **D-054:** dědičnost, virtual/override, abstraktní třídy, virtuální destruktor. Testy cpplite 377/377, GUT 160/160.
- **D-055:** přetěžování operátorů (členské i volné, operator<<, [], ++/--). Testy cpplite 381/381, GUT 160/160.
- **D-056:** šablony funkcí a tříd (dedukce, výslovné argumenty, Box<Box<int>>), `int{}`. Testy cpplite 386/386, GUT 160/160.
- **D-057:** lambdy ([x], [&x], [=], [&], [this]) a std::function. Testy cpplite 391/391, GUT 160/160.
- **D-058:** algoritmy (sort, find_if, count_if, accumulate, transform, min/max_element …). Testy cpplite 395/395, GUT 160/160.
- **D-059:** výjimky try/catch/throw, std::exception a potomci, at() → std::out_of_range. Testy cpplite 399/399, GUT 160/160.
- **D-060:** std::map, std::set, std::unordered_map/set, std::pair, structured bindings. Testy cpplite 402/402, GUT 160/160.
- **D-061:** std::optional, explicit operator bool. Testy cpplite 404/404, GUT 160/160. **M7b je hotové.**
- **CI:** repo je veřejné (D-063), CI bez limitu minut; D-062 (oprava zásobníku na Windows) celé zelené.
- **D-064:** Region 2 „Les Podmínek“ – 15 questů, 5 postav, boss Dvouhlavý Vlk. Testy cpplite 404/404, GUT 163/163.
- **D-065:** Region 3 „Smyčkové hory“ – 14 questů, 5 postav, boss Lavinový Golem. Testy cpplite 404/404, GUT 166/166.
- **D-066:** Region 4 „Město Funkcí“ – 15 questů, 5 postav, boss Archivář; oprava přetížení char→int. Testy cpplite 405/405, GUT 169/169.
- **D-067:** Region 5 „Bažina Polí“ – 15 questů, 5 postav, boss Hydra; oprava čtení `s[s.size()]` u std::string. Testy cpplite 406/406, GUT 172/172.
- **D-068:** Region 6 „Propast Ukazatelů“ – 14 questů, 5 postav, boss Stín Dangling; omezení testů `no_leaks`. Testy cpplite 408/408, GUT 176/176.
- **D-069:** Region 7 „Citadela Tříd“ – 14 questů, 5 postav, boss Rytíř Dědičnosti. Testy cpplite 408/408, GUT 180/180.
- **D-070:** Region 8 „Věž Šablon“ – 14 questů, 5 postav, boss Generický Mág. Testy cpplite 408/408, GUT 184/184.
- **D-071:** Jádro (finále 1. dějství) – 12 questů, 5 postav, boss Undefined Behavior. **M8 dokončeno.** Testy cpplite 408/408, GUT 188/188.
- **D-072:** M10 část 1 – `CompilerBackend`: detekce kompilátorů, překlad a spuštění s limity, projekty v `user://projects/`, testy stdin → stdout.
- **D-073:** M10 část 2 – chyby kompilátoru s českým vysvětlením, quest typu `native` (více souborů, testy stdin → stdout + návratový kód).
- **D-074:** Brána Překladače (2. dějství, ve hře region 10) – 11 questů se skutečným kompilátorem, zkouška programem. GUT 212/212.
- **D-075:** výběr kompilátoru v nastavení (hledání bez restartu), překlad ve vlákně. **M10 dokončeno.** GUT 214/214.
- **D-076:** M10 ověřeno ručně na zadavatelově PC (Windows, MSYS2 g++ 15.2): testy i okno questu fungují; drobné opravy UI.
- **D-077:** Město Hlaviček (2. dějství, ve hře region 11) – více souborů, include guards, linkování, namespace; zkouška projektem ze 3 souborů.
- **D-078:** Sklady STL (2. dějství, ve hře region 12) – výkonové testy relativně k referenci na stejném počítači; složitost a výběr kontejneru.
- **D-079:** Kovárna Paměti (2. dějství, ve hře region 13) – RAII, smart pointery, move sémantika; kontrola úniků sanitizerem (g++ na Linuxu; na Windows jen testy + poznámka). Oprava výkonového questu r12_q03. **M11 dokončeno.** GUT 226/226.
- **D-080:** Soud Výjimek (2. dějství, ve hře region 14) – výjimky, optional, RAII při výjimce, noexcept; zkouška: program, který nespadne na žádný vstup. GUT 230/230.
- **D-081:** Dílna Nástrojů (2. dějství, ve hře region 15) – debugger, varování s -Werror, CMake, unit testy s doctestem a mutačními testy. GUT 235/235.
- **D-082:** Akademie Moderního C++ (2. dějství, ve hře region 16) – constexpr, structured bindings, string_view, span, ranges; zkouška: refaktor kódu ve stylu C. GUT 238/238.
- **D-083:** Finále 2 „Mistrovské dílo“ (Síň Mistrů, ve hře region 17) – hierarchie předmětů, testy ověřené mutanty, celé dílo s CMake, doctestem, -Werror a sanitizerem. GUT 241/241.
- **D-084:** Režim Mistra – Tabule Mistrů v Síni Mistrů, 8 algoritmických výzev s generovanými skrytými testy a místním žebříčkem. **M12 dokončeno.** GUT 246/246.
- **D-085:** titul „Arcimág C++“ je dosažitelný – nástěnka má šablony výzev pro všechny pojmy, které questy nepokrývají třikrát (test pokrytí). GUT 248/248.
- **D-086:** M9 zahájeno. Dialogy s NPC mají volbu velikosti písma, volitelné postupné odkrývání a přeskočení odkrývání. Tlačítka ukazují fokus klávesnice. Rozložení ověřeno při 1280×720.
- **D-087:** Přístupnost editoru a UI: alternativní písmo Atkinson Hyperlegible Mono, paleta syntaxe pro barvoslepé a funkční kontrastní motiv. Nastavení se ihned projeví i v otevřeném editoru.
- **D-088:** Vývojový export Windows a Linux x86_64, nabídka O hře a licence. Exporty obsahují CSV lokalizaci a data druhého dějství včetně `data/compiler/doctest.h` a `data/master`. Oba vývojové balíky znovu sestavené a spuštěné headless s nativními knihovnami z CI commitu `243f9b7`. Linux ověřen v Ubuntu 24.04.
- **D-089:** hlavní klávesy lze měnit v menu i pauze. Prolog a HUD používají aktuální klávesy. Gamepad má přístup k inventáři a znalostem a lze jím zavřít běžná herní okna. Ověřeno simulovaným vstupem.
- **D-090:** Všech devět bossů prvního dějství má vlastní animované sprity. Nové hudební smyčky pro hory, kovárnu s dílnou a síň rady.
- **D-091:** Nativní editor umožňuje přidat `.cpp`, `.h` a `.hpp`, přepínat záložky a znovu otevřít přidané soubory společně s projektem.
- **D-092:** Vedlejší úloha od strážce průsmyku v Regionu 3 odemyká Velký rituál za procvičení vnořených cyklů.
- **D-093:** Po prologu je v HUDu minimapa s polohou hráče a branami. `M` nebo šipka nahoru na gamepadu otevře podrobnější mapu okolí a přehled regionů. Aktualizaci zkratek v HUDu pokrývá regresní test po výměně scény.
- **D-094:** Kód helmy `onSpellIncoming` se spouští před zásahem hráče kouzlem bosse. Snížení poškození má strop podle kvality předmětu.
- **D-095:** Dva nasazené předměty ze stejného regionu aktivují bonus +2 příkazy na kus výbavy s kódem. Původ a aktivní bonus ukazuje inventář.
- **D-096:** Krokování od Regionu 3 ukazuje řádek příštího vykonaného příkazu a hodnoty proměnných ze zkušebního běhu.
- **D-097:** cpplite vytváří `std::set` a `std::map` z rozsahu iterátorů nebo ukazatelů na prvky téhož typu. Doplněn příklad v Kodexu.
- **D-098:** Okno úkolu se přizpůsobí velikosti okna. Prázdná diagnostika nezabírá místo v editoru. Krokování ověřeno graficky při 1280 × 720.
- **D-099:** Hudební smyčky začínají a končí nulovým vzorkem. Orientační měření arény Lavinového Golema při 1280 × 720 má na místním RX 7800 XT p95 pod 1 ms.
- **Testy M9 na Windows:** cpplite 414/414, GUT 259 úspěšných a jeden přeskočený test nativního sanitizeru, který místní MinGW nepodporuje. [CI pro `243f9b7`](https://github.com/Tapi1106/codemage/actions/runs/46508378530) prošla na Linuxu i Windows.
- **D-100:** Citadela Tříd odemyká přivolávání pomocníků. Kód dědí z `Familiar`, hra volá virtuální `update(World&)` čtyřikrát za sekundu po dobu 15 s a každé volání pracuje se stavem téhož objektu. Vedlejší úkol od učence a Kodex ukazují, jak sova používá členskou proměnnou. Limit hůlky počítá příkazy z hráčova kódu.
- **D-101:** Veřejný playtest `v0.1.0-playtest` s přenosnými balíčky pro Windows a Linux x86-64. [Návod pro hráče](HRANI.md) vysvětluje spuštění i požadavek na kompilátor C++20 od druhého dějství.
- **Další krok:** M9 uzavřít ručním playtestem výuky, přístupnosti, fyzického gamepadu, vyvážení a hudby.
- Začni `AGENTS.md`; nastavení Windows v `docs/SETUP_WINDOWS.md` (knihovnu stáhne `tools/fetch_gdextension.ps1`).

## Hotovo
- **DESIGN_ONBOARDING (§13 kroky 1–6):**
  - cpplite: neinicializovaná proměnná a `x++ + ++x` jako UB, varování `empty_if`/`empty_loop`/`missing_braces`,
    trace proměnných, `explainLine`, `char` od fáze 1
  - editor: tooltip na každém slově (`data/codex/tokens.json`), panel krabiček s historií hodnot, Vysvětli řádek,
    paleta dílků podle fáze, přátelské chyby s „Jak opravit“ a Kodexem (`mistakes.json`), zamčený kód s okénky,
    zvýraznění změn, historie pokusů, doplňování s popisem
  - prolog: mapa s Adinou věží, mistryně Ada, kroky 0–12 (`data/tutorial/prologue.json`), pomoc po 90 s,
    přeskočení testem 3 otázek, cvičný hack
  - questy `parsons`, `demo`, `modify`, Předpověz s možnostmi; žebřík R1 = 8 nových questů (strážný, učitel, pekař)
  - režimy Učeň / Kouzelník / Arcimág (`difficulty.json`), adaptivní pomoc (3 → nápověda zdarma, 5 → podobný příklad)
  - Strom Znalostí (K, 78 pojmů obou dějství), brána bosse R1, nástěnka ve vesnici (6 šablon výzev)
  - Kodex „Ve skutečném světě“ + „Co je herní a co skutečné C++“, export grimoáru do `user://export/`
- Testy: cpplite 248 (GCC i Clang+ASan/UBSan), GUT po souborech všechny zelené vč. `test_prologue.gd`
  (skriptovaný hráč projde všech 13 kroků) a `test_onboarding.gd`
- Screenshoty: `docs/screenshots/onboarding/`
- M0–M5, styl D-021/D-023, středověk D-022, M6 (D-024)
- **DESIGN_QUESTS_SPELLS.md §7 kroky 1–4:**
  - cpplite: TestRunner + omezení + `usedConstructs`, statistiky běhu pro typ kouzla, svitky API,
    přetečení signed int jako UB (běhová chyba), `unsigned`, `Stats`/`level()`, `Vec2::rotate`, nové elementy
  - QuestSystem (8 typů questů, viditelné/skryté testy, nápovědy za runy, hvězdy, zlato, prerekvizity),
    kniha úkolu s výsledky, Kodex v novém formátu, generované dialogy
  - SpellSystem: typy Reflex / Rituál / Velký rituál / Prastaré, mana a cooldown podle vzorců,
    typované sloty, živý řádek v editoru, efekty elementů, slabiny/odolnosti
  - `build()` + Oltář Sebe, úrovně z XP, škálování magií (kouzla, vybavení, řádky navíc)
  - Region 1 podle §5: r1_q01–r1_q08 + hlavní quest + boss; pekař, učitel, tréninkový dvůr, studna
  - Strážce Typů: tlak / obr / přesná rána, rozbité kouzlo → omráčení 3,5 s
- Čísla vyvážení: `game/data/balance/*.json`
- Testy: cpplite 223 (769 asercí, GCC i Clang+ASan/UBSan), GUT 133/133 – mj. referenční řešení všech questů,
  klasifikace typu kouzla vč. obejití prázdnou smyčkou a rozbalením, build(), simulace buildů proti bossovi,
  průchod Regionem 1 (všech 8 questů → boss → save/load)
- Screenshoty: `docs/screenshots/m6_design/`, přehled `docs/screenshots/m6_design_overview.png`

## Neověřeno / chybí
- Playtest prologu a R1 s 3–5 neprogramátory (DESIGN_ONBOARDING §12) – ručně
- Ruční ověření přístupnosti s hráči – M9.
- Ruční playtest DESIGN změn (vyvážení je ověřené simulací) včetně krokování kódu.
- Ruční odehrání člověkem (playtest), poslech hudby
- Ruční ověření fyzického gamepadu

- **D-102 (playtest):** bezpečný odchod z prologu i stěny na hranách map, míření a pohyb podle myši, nastavitelná kamera, přiřazení tlačítek myši ke kouzlům a sbalitelné svitky opraveny. Ověřen skutečný přechod do vesnice a hranice všech map.

- **D-103 (playtest):** jeden grafický instalátor na platformu pro obě dějství, aktualizace při spuštění, ikona a návod v README. Přenosné balíčky zůstávají dostupné.

- Aktuální veřejný balíček pro testování hry je [v0.1.1-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.1-playtest).

- **D-104:** Kamera během hraní reaguje na relativní pohyb myši kolem hráče. Ctrl uvolňuje kurzor pro svitky, herní okna jej uvolňují automaticky.

- Aktuální veřejný balíček s kamerou za postavou je [v0.1.2-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.2-playtest).

- **D-105:** Myš otáčí kamerou pouze vodorovně, sklon zůstává nastavitelný v menu. Grafické předvolby odlehčují vykreslení a svitky Ady i aktivních úkolů se animovaně rolují.

- Verze [v0.1.3-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.3-playtest) obsahuje pevný sklon pohledu, grafické předvolby a animované svitky.

- **D-106:** Nápověda prologu je výš v pravém horním rohu a má odstup od svitku Ady i při zalomení zkratek.

- Oprava rozložení prologu je ve veřejné verzi [v0.1.4-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.4-playtest).

- **D-107:** Hlavní nabídka mění měřítko s velikostí okna. V prologu se svitek řadí pod skutečnou výšku nápovědy a spodní HUD se přizpůsobí šířce.

- Přizpůsobivé menu a prolog jsou dostupné v [v0.1.5-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.5-playtest).

- **D-108:** Grimoár má vlastní velikost kódu a mění měřítko s oknem. Nápověda API má v úzkém okně samostatný pohled. Klávesy Q a R byly odebrány z otáčení kamery.

- Grimoár s nastavitelným písmem a odebranými klávesami Q/R je ve verzi [v0.1.6-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.6-playtest).

- **D-109:** Q může sesílat i v lekci 3 → 10 a grimoár se otevírá Tabem. HUD ukazuje úroveň u many. Větší okna ovládání, dialogu a úkolu, hlavní zadání bez posuvníku a čísla řádků ve skládačce.

- **D-110:** Statistiky se otevírají tlačítkem v HUDu nebo klávesou P odkudkoli. Za úroveň je nový přímý bod, grimoár má přehled pěti elementů.

- Opravy z playtestu, statistiky a přehled kouzel jsou ve verzi [v0.1.7-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.7-playtest).

- **D-111:** detailnější minimapa a velká mapa s trasami k aktivním úkolům, výběrem sledovaného úkolu a popisky při najetí myší.

- Detailní minimapa a navigace jsou dostupné v [v0.1.8-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.8-playtest).

- **D-112:** nabídka Postava sdružuje vybavení, inventář a statistiky. Náhled, portrét a postava ve světě zobrazují nasazené předměty.

- Společná nabídka postavy a viditelná výstroj jsou ve verzi [v0.1.9-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.9-playtest).

- **D-113:** poražené nestvůry nechávají XP a mohou nechat výstroj. Kořist se přitahuje k hráči. Róby a hůlky mají čtyři styly a venkovní oblasti střežené truhly.

- Přitahovaná kořist, varianty rób a hůlek a střežené truhly jsou ve verzi [v0.1.10-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.10-playtest).

- **D-114:** Příručka mága se otevírá klávesou B nebo z pauzy. Pět záložek vysvětluje postup, výbavu a její programování, kouzlení, elementy a statistiky. Výbava má ilustrace ze skutečných spritů hry.

- Příručka mága je ve verzi [v0.1.11-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.11-playtest).

- **D-115:** nestvůry a bossové nechávají zlato ve sbírané XP kořisti. Obchodníci ve Vesnici Proměnných a v Bažině Polí prodávají výstroj. Bažina Polí a Propast Ukazatelů mají pevné noční osvětlení.

- Zlato, prodej výstroje a noční oblasti jsou ve verzi [v0.1.12-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.12-playtest).

- **D-116:** hůlky podle vzácnosti umožní základní sílu střely 25 až 100. Grimoár ukáže limit, odhad many a dostupnou manu. Uložením obnoví export C++; při seslání se znovu ověří síla i cena.

- Limity hůlek, přehled many a automatický export jsou ve verzi [v0.1.13-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.13-playtest).

- **D-117:** nabídka Postava ukazuje čtvercovou brašnu, osm slotů kolem náhledu, obrázky předmětů a popisky vlastností. F2 nad předmětem otevře editor výstroje, Esc se vrátí do brašny.

- Obrazový inventář a samostatný editor výstroje jsou ve verzi [v0.1.14-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.14-playtest).

- **D-118:** lišta bosse ukazuje HP v procentech. Strážcův štít část zásahu propustí. Tlak a Přesná rána letí rovně, Obr hráče sleduje a Dvojitý náboj vyžaduje dvě změny. Po smrti lze obnovit oblast u vstupu. Přechody branami ukládají po načtení cíle, ruční sloty zůstávají v pauze.
- **D-119:** Strážce Typů omráčí jen odražené kouzlo (`s.target = strazce`), rozbité se jen zruší; návod k souboji při prvním vstupu do arény. GUT 290/290.
- **D-120:** vlastní hudba jen lokálně z `game/assets/music_local/` (mimo git kvůli licenci).
- **D-121:** velké oblasti ≈ 10× (128 × 96) – původní jádro + generovaná divočina s tábory, ruinami, svatyněmi, jezery a bednami; příroda kreslená přes MultiMesh. GUT 292/292.
- **D-122:** 9 elementů (start Oheň + Led), Svitky elementů/vědění, Strom dovedností (N, 11 větví, 43 uzlů, 2 body za úroveň), 16 reakcí (mixování), hořící/jedové oblasti, výbuchy, nový vzhled kouzel, jmenovky NPC. GUT 301/301. Další krok: zadavatel vyzkouší vyvážení a vzhled; 
- **D-123:** hudba oblastí v repu (`game/assets/music/`); boss skladba jen lokálně a vyloučená z exportu. GUT 303/303.
- **D-124:** noví epičtí bossové (128 px, renderer `tools/art/sculpt.py`), nová monstra, útoky s nápřahem a sekem, vyladěný nabíjený útok (varování, aura, rázová vlna, otřes kamery). GUT 305/305. Další krok: zadavatel zkontroluje vzhled ve hře; případně nabíjené útoky i pro další bossy.

- **D-125:** playtest výuky a výkonu po D-124. Chyby vedou na řádek a uvádějí postup opravy, editorům nepřekáží HUD. Kolize velkých map sdílejí tvary, dál od kamery se nekreslí trsy trávy a obě mapy sdílejí texturu. Boss hudba je přibalená po potvrzení práv. [Report z playtestu](Playtest-2026-12-02.md).

- Playtestové opravy a hudba s očištěnými metadaty jsou ve verzi [v0.1.15-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.15-playtest).

- **D-126:** 102 vzhledových kombinací výstroje, 104 variant běžných nepřátel z osmi rodin a 24 nových táborů se střeženou truhlou ve dvanácti oblastech.

- Rozšířená výstroj, bestiář a tábory jsou ve verzi [v0.1.16-playtest](https://github.com/Tapi1106/codemage/releases/tag/v0.1.16-playtest).

## Rozšíření výuky, boje a divočiny

- **D-127:** začátek rozšíření. Po pádu hráče se zobrazí poslední tři důležité bojové události. Nabíjení v režimu Výkon zachovává varování. Diagnostika ve společném editoru má rozbalitelné původní hlášky.
- Následující body zachycují jednotlivé části rozšíření pro playtest 0.1.17.

- **D-128:** Žhavá, Zatměná a Korunní hůlka mají odlišné schopnosti. Inventář zobrazuje jejich pravidla. Cílené testy kouzel prošly 38/38.

- **D-129:** neúspěšný viditelný test úkolu ukáže očekávaný výsledek, skutečný výsledek a odkaz pro krokování se stejným vstupem už v prvním regionu.

- **D-130:** táboroví vlci předvídají poslední úskok, kostlivci chrání raněného spojence a golemové při nápřahu odhalují jádro. Zásah jádra může odemknout cílenou kořist. V příručce přibyl Bestiář.

- **D-131:** 24 tábory mají dva různé cíle, rituál řešený v editoru nebo poplašný zvon s posilami. Výsledky drží stejné uložené identifikátory truhel jako ve verzi 0.1.16.

- **D-132:** tlačítko Střelnice v grimoáru porovnává rozpracovanou a uloženou verzi. Vzdálenost, odolnost a startovní mana jsou nastavitelné.

- **D-133:** Pára omezuje zrak běžných nepřátel, Vítr ji může posouvat a Blesk má proti promočenému prvnímu cíli lepší řetězení.

- **D-134:** v noční Bažině Polí a Propasti Ukazatelů přibyly ruiny s runami, které na Led či Světlo odhalí jednorázovou schránku.

- **D-135:** oslabený Dvojitý náboj po odrazu rozbíjí krystal štítu Strážce. Programovatelné prsteny reagují i na úskok, zásah, seslání, vyčerpání many a postup úrovně.

- **D-136:** na vesnické nástěnce lze přijmout lov Stříbrného vlka. Mapa v lese ukazuje další stopu, po třech stopách se objeví lovený protivník.

- **D-137:** tábory mají čtyři cíle. Vedle rituálů a zvonů mají jiné tábory zajatce nebo doprovod dvou kupců. Při eskortě lze chránit kupce štítem, tlumit útočníky nebo je porazit.

- **D-138:** krokování ukazuje skutečný výsledek podmínek if a běžných cyklů. Výsledek vychází ze stejného vykonání interpretu jako zobrazené hodnoty proměnných.

- **D-139:** Adin cvičný golem u vstupu do lesa má tři lekce a tři nápovědy na každou. Průchod v nočních ruinách se po aktivaci runy fyzicky otevře a schránka čeká na druhé straně.

- **D-140:** prsten lze naprogramovat na událost zachycení zásahu štítem. Obnoví nejvýš 4 many jednou za 2 s. Příručka popisuje novou výuku, výbavu a průzkum.

- **D-141:** sjednocený grafický průchod novými lekcemi, střelnicí a ledovým přechodem. Popisky střelnice jsou čitelné při 1280 × 720 a obě dráhy jsou vykreslené vedle výpočtů.

- **D-142:** střelnice se přizpůsobí velikosti okna. Grafický průchod ověřen i při 800 × 600 a 640 × 480.

- **D-143:** mapa ukazuje žluté značky dostupných zadavatelů, kliknutím se trasa zapne a druhým kliknutím vypne. Okolí se přibližuje kolečkem nebo tlačítky. Regiony jsou čitelné. Vesnici kryjí kamenné hradby. Efekty truhly po bossovi mají časový úklid.

- D-144 zvětšuje popisky, tlačítka a stavový text Ovládání. Dialog má omezenou šířku, posuvný seznam a tlačítka viditelná i při 640 × 480.

- **D-145 a D-260:** sestavuje se a ověřuje místně, vydání a aktualizace jsou veřejné a nepotřebují účet.

- **D-146:** první oblast se po porážce Strážce rozšíří o divočinu se třemi úkoly a Lesním portálem. Efekt bossovy truhly dobíhá i při zobrazeném menu.

- **D-147:** truhly mají plné odklápěcí víko, fyzické odměny a uložení nezvednutých předmětů. Ruční sloty i autosave ukazují datum a čas.

- **D-148:** editor, grimoár a dialogy mají 12 velikostí písma. Ovládání v pauze je součástí hlavního panelu.
- **D-149–D-154:** porouchané věci (zvon, most, golem) jako dobrovolné lekce, runa nabíjení a dokonalý úskok, zvuk a tvar každé reakce, noc se světluškou a prozrazujícím světlem, ochoz se starým návodem k Hydře, prsten na přesný zásah. Další krok: zadavatel vyzkouší nové lekce a noc v Bažině.
- **D-155–D-163:** minilekce před novým pojmem, nápověda „kde hledat“, lehčí 1. region se zlatými okénky, scénky výsledků, rady po neúspěchu s krokováním, odznaky, kódový souboj, opakování ×2, Kniha mých kouzel. Další krok: zadavatel projde 1. region a řekne, jestli je tempo a vysvětlení dobré.
- **D-164:** skok (mezerník) – přeskočí kouzla bosse i výpady nestvůr.
- **D-165:** mixování elementů funguje od začátku (dřív ho zamykal uzel ve Stromu dovedností), příručka má příklad bez wait().
- **D-166:** rozhodnutí Claude přečíslována na D-149–D-165 (ChatGPT už měl D-143–D-148). Nativní knihovny se sestavují místně (Windows MinGW: `gdextension/build-mingw` a `build-mingw-release`), protože CI běží jen ručně. GUT 346 prošlo, 1 přeskočen.
- **D-167:** velikosti písma 12–80 px (19 voleb), pauza zvýrazní otevřenou sekci, celé názvy kláves. Na notebook se dostane až s dalším vydáním (0.1.20).
- **D-168:** Strom Znalostí (K) má záložku Postup a co umím: co smí hráč psát a co je zamčené, kde se to naučí a podrobný přehled 17 regionů. Příručka má 11 kapitol a pokrývá všechny systémy hry. V Nastavení jde zvolit obtížnost.
- **D-169:** příručka vysvětluje programování výbavy (proměnné, typy, funkce me, manu z prstenu, příklady). Editor u zamčeného elementu, svitku nebo části jazyka napíše, že to hráč ještě neumí a kde to odemkne. Strom dovedností má šedé nekoupené uzly a u každého uzlu Jak to použít s kódem.

- **D-170:** Strom dovedností i přehled učebního postupu mají přibližovatelné plátno s propojenými uzly. Výběr uzlu zobrazí detail pod mapou.

- **D-171:** 17 regionů je propojeno západními vstupy a východními výstupy. Souboj v samostatné aréně vrací hráče před portál, kde čeká kořist. Cestovní obelisky propojí dříve aktivovaná místa. Opravené hradby, střechy, slepé mostky a okraje krajiny.
– **D-215:** Jasnější Bažina Polí a řidší mlha pro čitelnější cesty a nepřátele.
- **D-216:** Plynulé průlety 17 regiony v hlavním menu. Obnova záběrů a videa přes `tools/art/build_menu_flythrough.py` (Godot, FFmpeg a Pillow).
- **D-217:** Kořist z nestvůr a truhel je rozpoznatelná podle vzhledu i barvy vzácnosti. Krystal Strážce stojí v kamenném soklu.
- **D-218:** Opevněné Brána Překladače, Kovárna Paměti a Dílna Nástrojů mají nové záběry v hlavním menu. Statistiky ukazují regeneraci many za sekundu.
- **D-219 a D-220:** Vesnická náves, historicky inspirované ulice, tři hradní města ve zvětšených sektorech, průchozí cesty a společný atlas.
- **D-221:** Vývojový průchod souvislým terénem 1760 × 1408 políček, 17 původních oblastí ve společných souřadnicích. Kampaň dosud používá původní přechody.
- **D-222:** Tři odlišné hrady s podhradími, městskými kostely a nábřežím v Městě Funkcí. Detailnější sdílené domy a venkovské pozemky.
