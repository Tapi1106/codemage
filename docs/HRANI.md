# Jak nainstalovat a spustit CodeMage

Všechno ke stažení je na stránce **[GitHub Releases](https://github.com/Tapi1106/codemage/releases)**. Účet na GitHubu nepotřebuješ. Hra je pro 64bitové počítače s procesorem Intel nebo AMD (x86-64).

**Co je potřeba:**
- **Instalátor** připraví všechno: hru, skutečné překladače jazyků, které si zaškrtneš, a Git. Na všechny jazyky je potřeba asi 2,3 GB na disku.
- Bez nástrojů hraješ taky, hra má vlastní interprety všech jazyků. Skutečný překladač potřebuješ pro **2. dějství C++** (od Brány Překladače: GCC 10+, Clang 16+ nebo Visual Studio 2019 16.10+) a pro **projekty mimo hru**.
- Když začneš hrát v jazyce, jehož nástroje chybí, hra je stáhne sama na pozadí a v levém dolním rohu ti to napíše.

Godot, Visual Studio, VS Code ani Docker ke hraní **nepotřebuješ**.

---

## Filmy příběhu

Příběh doprovází 27 filmů. Stahují se zvlášť, bez nich hra běží normálně.

- **Plná kvalita** (asi 1,6 GB): 1920×816, 144 snímků za sekundu. **Úsporná** (asi 0,6 GB): menší obraz a 72 snímků, pro slabší počítač nebo pomalé připojení.
- Při instalaci si kvalitu vybereš v instalátoru. Po aktualizaci ze starší verze se hra jednou zeptá v hlavním menu.
- Kdykoli později: hlavní menu → **Filmy**. Tam filmy stáhneš, přepneš kvalitu a pustíš si znovu ty, které jsi viděl. Položka je i v přenosném balíčku.
- Stahuje se na pozadí a můžeš u toho hrát. Přerušené stahování naváže při dalším spuštění.
- Filmy leží ve složce `films` v instalační složce (u přenosné hry vedle programu). Když jsou trhané, přepni na úspornou kvalitu. Přeskočíš je libovolnou klávesou, vypneš v **Nastavení → Hra**.

## Windows 10 / 11

### Způsob A – instalátor (doporučeno, hra i nástroje najednou)

1. Stáhni [CodeMage-Instalator-Windows.exe](https://github.com/Tapi1106/codemage/releases).
2. Spusť ho, vyber cílovou složku a nech zaškrtnuté jazyky, které se chceš učit. Případně zaškrtni zástupce na ploše. Hru si stáhne sám. Bez internetu ji nainstaluje z `CodeMage-Windows-x86_64.zip` a `release.tsv`, když leží ve stejné složce.
3. Po dokončení otevři **CodeMage** z nabídky Start. Nástroje jsou ve složce hry, ve zbytku počítače se nic nemění.

**Další jazyky** přidáš kdykoli: v nabídce Start otevři **CodeMage - jazyky** (nebo spusť znovu instalátor), zaškrtni je a klikni na **Přidat**. Kdo hru jen aktualizoval ze starší verze, zástupce v nabídce nemá a spustí `CodeMage Launcher.exe` ve složce hry. Nástroje jazyka, ve kterém právě hraješ, si hra stáhne sama.

Výchozí složka je `%LOCALAPPDATA%\CodeMage`. Instalátor není digitálně podepsaný, proto Windows může ukázat modré okno „Systém Windows ochránil váš počítač“. Klikni na **Další informace** a **Přesto spustit**. Stahuj ho jen z odkazu výše.
Při ručním odebrání smaž instalační složku a zástupce. Uložené hry najdeš v `%APPDATA%\Godot\app_userdata\CodeMage`.

### Způsob B – jen hra (ručně)

1. Z [Releases](https://github.com/Tapi1106/codemage/releases) stáhni `CodeMage-Windows-x86_64.zip`.
2. Klikni na archiv pravým tlačítkem → **Extrahovat vše…** → **Extrahovat**.
3. V rozbalené složce `CodeMage` spusť `CodeMage.exe`. Soubory `CodeMage.pck` a `libcpplite…dll` musí zůstat vedle něj.
4. Nástroje svého jazyka si hra stáhne do své složky sama. Můžeš použít i vlastní kompilátor (viz níže).

**Kompilátor na Windows ručně** (stačí jeden):
- WinLibs přes winget – v PowerShellu: `winget install BrechtSanders.WinLibs.POSIX.UCRT`
- MSYS2 (`C:\msys64`) s balíčkem `mingw-w64-ucrt-x86_64-gcc` – hra ho najde sama
- Visual Studio 2022 (i zdarma Community) se sadou **Vývoj desktopových aplikací pomocí C++**

---

## Linux

### Grafický instalátor

1. Stáhni [CodeMage-Instalator-Linux.sh](https://github.com/Tapi1106/codemage/releases). Hru si stáhne sám, bez internetu použije `CodeMage-Linux-x86_64.tar.gz` a `release.tsv` ze stejné složky.
2. V terminálu v adresáři se staženým souborem spusť `bash CodeMage-Instalator-Linux.sh`.
3. V okně vyber umístění hry, jazyky, které se chceš učit, a případně zástupce v nabídce aplikací. Při instalaci chybějících balíčků může správce balíčků vyžádat heslo. Další jazyky přidáš, když instalátor spustíš znovu (u ikony hry volba **Přidat jazyky**).
4. Spusť hru z nabídky nebo souborem `codemage` v instalační složce.

### Přenosný balíček

1. Z [Releases](https://github.com/Tapi1106/codemage/releases) stáhni `CodeMage-Linux-x86_64.tar.gz`.
2. Rozbal ho – ve správci souborů (pravé tlačítko → *Rozbalit sem*) nebo v terminálu:
   ```sh
   cd ~/Stažené          # nebo ~/Downloads – kam se archiv stáhl
   tar -xzf CodeMage-Linux-x86_64.tar.gz
   ```
3. Spusť hru:
   ```sh
   cd CodeMage
   ./CodeMage.x86_64
   ```
   Když systém hlásí *Permission denied*, nastav spustitelnost: `chmod +x CodeMage.x86_64`.

Potřebuješ grafické prostředí (X11 nebo Wayland) a ovladače grafiky s Vulkanem nebo OpenGL 3.3 – na běžné desktopové distribuci už jsou. Balíček byl ověřen na Ubuntu 24.04.

### 2. Kompilátor pro 2. dějství

Většina distribucí ho má v repozitáři. Do terminálu zadej příkaz pro svou distribuci:

| Distribuce | Příkaz |
|---|---|
| Ubuntu, Debian, Linux Mint, Pop!_OS | `sudo apt install g++` |
| Fedora | `sudo dnf install gcc-c++` |
| Arch, Manjaro, CachyOS, EndeavourOS | `sudo pacman -S gcc` |
| openSUSE | `sudo zypper install gcc-c++` |

Ověření: `g++ --version` musí ukázat verzi **10 nebo novější**. Hra kompilátor najde sama (umí i `clang++`); případně ho vybereš v **Nastavení → Programování → Kompilátor C++ → Hledat**. Na Linuxu hra navíc hlídá paměť sanitizerem (Kovárna Paměti, Mistrovské dílo) – s GCC z repozitáře to funguje bez dalšího nastavení.

---

## Aktualizace

Hru spouštěj zástupcem, který vytvořil instalátor. Při každém startu se podívá po nové verzi, stáhne ji, ověří a spustí. Uložené hry zůstávají. Bez internetu nebo při nepovedeném stažení se spustí verze, kterou už máš.

**Hra se sama neaktualizuje?** Máš starší spouštěč, který potřeboval GitHub CLI. Stáhni jednou nový instalátor a nainstaluj hru **do stejné složky**. O uložené hry nepřijdeš a další aktualizace už přijdou samy. Přenosný ZIP nebo TAR.GZ se neaktualizuje, stáhni si nový.

---

## Když něco nefunguje

- **Hra se nespustí / černé okno (Windows):** aktualizuj ovladače grafiky; v rozbalené složce nesmí chybět `CodeMage.pck` ani `libcpplite…dll`.
- **Instalátor hlásí „Kontrolní součet nesouhlasí“ nebo „Nepodařilo se přidat“:** stažení se pokazilo – spusť ho znovu.
- **Složka instalace má moc dlouhou cestu:** vyber kratší, třeba `C:\Hry\CodeMage`. Windows cestu souboru omezuje.
- **Ve 2. dějství hra píše, že nenašla kompilátor:** spusť znovu instalátor a přidej C++, nebo ho nainstaluj podle návodu výše a v **Nastavení → Programování** klikni na **Hledat**. Na Windows po ruční instalaci restartuj hru.
- **Chyba nebo nápad:** napiš do [Issues](https://github.com/Tapi1106/codemage/issues) – pomůže, když přidáš systém, verzi hry a co jsi zrovna dělal.

## Kamera a kurzor

Myš otáčí kamerou kolem postavy vodorovně. Její výšku nastavíš v menu. W tě vede dopředu a A/D do stran. Drž Ctrl pro uvolnění kurzoru a kliknutí na svitky. Nastavení, editor a ostatní herní okna uvolní kurzor automaticky.

## Notebook s touchpadem

Notebook při držení kláves touchpad schválně vypíná, aby ses ho nedotkl dlaní. Všechno důležité proto zvládneš jen klávesnicí:

- **W A S D** chůze, **Q** a **R** otočení pohledu, a tím i míření. Krátký stisk míří přesně, podržení otočí rychle.
- **1 až 4**, nebo pravou rukou **7, 8, 9, 0** sešle kouzlo 1 až 4. Jde to i za chůze. Jen u rituálů postava při sesílání chvíli stojí.
- Klávesy změníš v pauze v **Ovládání**.

Kdo chce raději mířit touchpadem, může ve Windows 11 zvolit **Nastavení → Bluetooth a zařízení → Touchpad → Klepnutí → Citlivost touchpadu: Nejcitlivější**. Jestli to pomůže, záleží na notebooku.

## Slabší počítač nebo notebook

Notebook s grafikou v procesoru začne sám v kvalitě **Výkon**. Změníš ji v **Nastavení → Obraz a výkon**. Text a rozhraní zůstanou ostré v každé kvalitě. Když se hra stejně trhá:

1. Zapni **Ukázat FPS** a nech zapnuté **Hlídat plynulost**. Hra pak sama sníží rozlišení 3D obrazu.
2. Připoj nabíječku a ve Windows zvol režim napájení **Nejlepší výkon**. Na baterii notebook zpomaluje.
3. Nastav **Limit snímků** na 30 FPS. Obraz bude pravidelnější a notebook se méně zahřeje.

## Velikost písma, oken a mapy

Hra velikost rozhraní zvolí podle monitoru. V **Nastavení → Velikost** ji můžeš změnit a zvlášť upravit stav postavy, kouzla, mapu, úkol a zprávy (50 až 200 %). Malý náhled vedle ukáže výsledek a hra napíše, když se zvolená velikost na obrazovku nevejde. Tlačítko **Obnovit výchozí velikosti** vše vrátí.

Velikost kódu, písmo a barvy změníš v **Nastavení → Čitelnost**. Na menší obrazovce dostane v grimoáru místo kód a nápovědu k funkcím otevřeš tlačítkem **Nápověda**.


## Uložené hry

Hra se ukládá sama při příchodu do oblasti a po důležitých událostech. V pauze otevři **Uložit / načíst hru**: pozic můžeš mít kolik chceš, každá má obrázek, místo, úroveň, odehraný čas a můžeš ji pojmenovat. **F5** hru rychle uloží, **F9** poslední rychlé uložení načte. V hlavním menu tě **Pokračovat** vrátí k poslední pozici. Uložení ze starší verze hry fungují dál.

## Navigace k úkolům

Stiskni **M**, vyber úkol a sleduj barevnou trasu na minimapě. Na velké mapě najeď myší na trasu nebo její kosočtverec pro název a cíl. Pokud úkol vede do jiné oblasti, trasa končí u brány, kterou máš použít.


## Postava a výstroj

Klávesa **I** otevře nabídku Postava na kartě vybavení a inventáře. **P** nebo tlačítko **Statistiky** otevře kartu vlastností. V obou kartách vidíš náhled se stejnou výstrojí, jakou máš na sobě ve světě.


## Kořist

Po porážce nestvůry se přibliž k zelené kouli zkušeností a případnému barevnému předmětu. Přitáhnou se k tobě. Silnější protivníci mají větší šanci na vzácnou výstroj. V lese, horách a bažině najdeš truhly, které otevřeš po poražení stráží.

### Příručka mága

Klávesa **B** nebo tlačítko **Příručka** v nabídce pauzy otevře knihu se záložkami **Postup**, **Výbava**, **Kouzlení**, **Elementy** a **Statistiky**. U výbavy najdeš obrázek každého typu a funkci, kterou hra volá. Hůlka určuje limity kouzel, vlastní kouzla píšeš v grimoáru. Zkratku příručky můžeš změnit v nabídce Ovládání.

### Zlato, nákup výstroje a noční oblasti

Po výcviku u Ady začínáš ve Vesnici Proměnných. Po porážce Strážce Typů se otevře okolní krajina. Na mapě najdeš úkoly u jižní louky, východní cesty a polní svatyně. Do dalšího regionu vede označený průchod na východě. Ze sousedního regionu přicházíš u západního průchodu. Název aktuálního regionu najdeš pod minimapou.

Do arény bosse vstoupíš samostatným fialovým portálem. Po vítězství tě vrátí do regionu a odměna čeká u portálu. Cestovní obelisky jsou označené modrým kosočtvercem na mapě. Použij obelisk u osady, abys ho zpřístupnil pro příští cestu. Jeho nabídka tě přenese k dříve použitým obeliskům.

Když otevřeš truhlu, kořist dopadne vedle ní. Přibliž se k předmětům, aby se sebraly. Nezvednutá kořist se uloží s pozicí.

Zlato získáš z odměn za úkoly i sběrem kořisti po nestvůrách. Zůstatek ukazuje **Deník** a okno obchodu. U obchodníka ve Vesnici Proměnných nebo u obchodníka s bylinami v Bažině Polí vyber **Prohlédnout výstroj**. Nakoupené předměty přibudou do inventáře. V Bažině Polí a Propasti Ukazatelů je stálá noc.

### Síla střely, mana a export

Limit základní síly střely najdeš v grimoáru a podrobnostech hůlky. Běžná hůlka unese 25, mýtická 100. Jedna střela stojí 2 many plus zadanou sílu a jednoduchý kód přidá 1 manu za kroky. Střela se silou 10 tedy běžně stojí 13 many. **Uložit** i **Ctrl+S** zároveň obnoví soubory `grimoar.cpp` a `codemage_api.hpp` v podsložce `export` uživatelských dat.

### Brašna a kód výstroje

Klávesa **I** otevře brašnu. Nasazená výstroj je kolem postavy, volné předměty v mřížce. Najetím myší zobrazíš podrobnosti. Nad programovatelným předmětem stiskni **F2**, případně ho vyber a klikni na **Kódovat**. **Esc** tě z editoru vrátí do brašny. Hůlka v brašně ukazuje své limity a její kouzla se upravují v grimoáru.

### Boj se Strážcem a oživení

Lišta ukazuje procenta HP bosse. Typový štít Strážce propustí jen 20 % tvého poškození. Když na tebe sešle kouzlo, stiskni **F** a uprav jeho kód:

- **Zrušení** – rozbité kouzlo (poškození 0, dělení nulou, přetečení intu, `s.hit = false`) tě nezraní, ale štít drží dál.
- **Odraz** – změň `s.target = t;` na `s.target = strazce;`. Kouzlo se vrátí, ubere Strážci svou sílu a na 3,5 s ho omráčí. Teď útoč naplno.
- **Dvojitý náboj** poznáš podle svítících prstenců. Odrazí se, jen když ho zároveň oslabíš na nejvýš 40 (dvě úpravy). Jinak po výstřelu uskoč stranou.

Tlak a Přesná rána letí rovně, Obr se navádí. Při prvním vstupu do arény se ukáže krátký návod a Strážce počká, než ho zavřeš. Stejný návod je v Příručce v kapitole Boj s bossy.

Po smrti zvol **Oživit se**. Vrátíš se ke vstupu do aktuální oblasti s plným zdravím a manou. Průchod branou automaticky uloží pozici v cíli. Vlastní uložení najdeš v kapitole Uložené hry.

### Tábory a nové styly výstroje

Ve venkovních částech oblastí můžeš narazit na nové tábory. Každý hlídají čtyři tematičtí protivníci. Truhla může navíc vyžadovat vypnutí rituálu, odražení posil, osvobození zajatce nebo doprovod kupců. Róby a hůlky mohou padnout i v Zatměném nebo Žhavém stylu, který je vidět v inventáři i na postavě.


### Mapa a hledání úkolů

Klávesou **M** otevři mapu. Žlutá tečka s vykřičníkem značí postavu, od které můžeš přijmout úkol. Klikni na tečku pro navigaci. Druhým kliknutím navigaci vypneš. Kolečkem přiblížíš místo pod ukazatelem, tažením pravým tlačítkem posuneš mapu. Tlačítko **1×** vrátí celkový pohled. Záložka **Regiony** ukáže seznam oblastí a označí, kde právě jsi.
