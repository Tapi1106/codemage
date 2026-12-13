# CodeMage – plán hry na učení C++

> Pracovní název: **CodeMage** (lze změnit).
> Tento dokument je zadání pro Claude Code. Pracuj podle milníků (sekce 12), každý milník dokonči, ověř podle akceptačních kritérií a teprve pak pokračuj dalším.

---

## 1. Vize hry

Open-world 2.5D pixel-art RPG, ve kterém se hráč učí C++. Místo zbraní používá **kouzla, která jsou funkce v C++** a hráč si je sám napíše v herním editoru kódu.

Hlavní mechaniky:
1. **Psaní kouzel:** hráč píše funkce (např. `void cast(Mage& me, World& world)`), které volají herní API (`me.shoot(...)`, `me.heal(...)`, ...). Kód se spouští v bezpečném interpretu podmnožiny C++.
2. **Hackování nepřátelských kouzel:** když boss sešle kouzlo, čas se zpomalí a hráč vidí jeho kód. Má omezený čas a omezený počet úprav na to, aby kód změnil, třeba `hit = true` na `false` (uhne), poškození na léčení nebo cíl na bosse.
3. **Open world rozdělený do regionů:** každý region učí jedno téma C++, má questy, NPC a bosse, který dané téma testuje.
4. **Postupné odemykání jazyka:** interpret na začátku umí jen proměnné a výrazy. S postupem hrou se odemykají podmínky, cykly, funkce, pole, ukazatele, třídy a šablony.

Cílová skupina: začátečníci až mírně pokročilí. Hra má být zábavná i bez znalosti C++ a znalost má přicházet hraním.

Jazyk UI: čeština + angličtina (lokalizace). **Herní API a kód jsou anglicky**, jak je v C++ zvykem, komentáře v příkladech mohou být česky.

---

## 2. Platformy a technologie

| Oblast | Volba | Důvod |
|---|---|---|
| Engine | **Godot 4.x** (nejnovější stabilní, ověř přes Context7 / web) | Zdarma, open source, nativní export na **Linux i Windows**, dobrá podpora 2.5D |
| Herní logika | **GDScript** | Rychlý vývoj, žádná kompilace |
| Interpret C++ | **C++17 knihovna `cpplite`** + **GDExtension** (godot-cpp) | Výkon, testovatelnost mimo engine, tematicky sedí |
| Build interpretu | **CMake** pro knihovnu a testy, **SCons** (nebo CMake) pro GDExtension | Funguje na Linuxu (GCC/Clang) i Windows (MSVC/MinGW) |
| Testy interpretu | **doctest** nebo **Catch2** | Header-only, jednoduché |
| Testy herní logiky | **GUT** (Godot Unit Test) nebo gdUnit4 | Testy GDScriptu |
| CI | **GitHub Actions**, matrix `ubuntu-latest` + `windows-latest` | Build GDExtension a export hry na obě platformy |
| Grafika (sprity) | **Aseprite** nebo **LibreSprite** (zdarma) | Pixel art + sprite sheety |
| 3D modely | **Blockbench** (export glTF), volitelně Blender | Low-poly kostkové modely, jednoduché |
| Placeholder assety | **Kenney.nl** (CC0) | Hratelný prototyp před finální grafikou |
| Font | Pixelový font pod licencí OFL (např. z Google Fonts) | Licenčně bezpečné |

### Pravidla pro multiplatformnost (povinná)
- Všechny cesty přes `res://` a `user://`, nikdy absolutní cesty ani `\` oddělovače.
- Uložené hry a nastavení pouze v `user://`.
- GDExtension se kompiluje zvlášť pro `linux.x86_64` (`.so`) a `windows.x86_64` (`.dll`). Obojí musí být uvedeno v souboru `.gdextension`.
- Žádné platformně specifické API v C++ (žádné `<windows.h>`, `<unistd.h>`). Jen standardní knihovna.
- Testovat na Linuxu pod **X11 i Waylandem** (vývojář používá Hyprland) a na Windows 10/11.
- Podpora klávesnice + myši i **gamepadu** (Input Map v Godotu).
- Volitelně později: Steam Deck (Linux build by měl fungovat).

---

## 3. Grafický styl (2.5D: low-poly 3D svět + pixel-art postavy)

> Aktualizováno 2026-11-29 podle stylového vzoru (viz `docs/reference/STYLE_ANALYSIS.md`, Decisions D-021).
> Původní varianta „celá scéna v 480×270“ byla po porovnání se vzorem opuštěna.

### Cíl
Stylizovaný **low-poly 3D svět v nativním rozlišení** (hladké hrany, antialiasing) a v něm
**pixel-art postavy jako vzpřímené billboardy** („papírové figurky“). Pixelové jsou jen postavy,
efekty a UI; prostředí je čistá low-poly 3D grafika s teplým světlem.

### Technická realizace v Godotu
1. **Render:** 3D scéna přímo v hlavním viewportu v nativním rozlišení, **MSAA 4×**, filmic tonemapping,
   jemná záře (glow), mírně zvýšená saturace a kontrast, viněta. UI přes `CanvasLayer`.
2. **Kamera:** `Camera3D` **perspektivní**, FOV **~40°**, sklon **~38° od vodorovné roviny**, vzdálenost
   ~8 m – kamera je **blízko**, postava zabírá cca 1/5 výšky obrazu. Plynulé sledování (lerp),
   otáčení po 90° (Q/R). Objekty mezi kamerou a hráčem se prořídí ditheringem (průhled).
3. **Postavy:** `AnimatedSprite3D` – `billboard = BILLBOARD_FIXED_Y`, `alpha_cut = DISCARD`,
   `texture_filter = NEAREST`, `pixel_size = 0.03` (48px mág ≈ 1,4 m), svislá kompenzace
   `scale.y = 1/cos(sklon)`. Sprity jsou **zvětšené** (1 px spritu ≈ 5–6 px obrazovky) a mají černý obrys.
   Pod postavou měkký elipsový **blob stín**, postavy vrhají i reálný stín od slunce.
4. **Animace postav:** snímky **48×48** (hráč, NPC; karikaturní proporce s velkou hlavou), nepřátelé 32×32,
   bossové 64×64 (zobrazení 1,6×). Animace idle, walk, cast, hit, death ve 4 směrech (vlevo zrcadlením).
5. **Svět:** **low-poly modely** (glTF z `tools/art/models.py`) a terén generovaný z textové mapy –
   plné barvy ve vrcholech, jemná pixelová zrnitost ve světových souřadnicích, trsy trávy (MultiMesh),
   dlaždicové/prkenné vzory shaderem, propadlá voda s animovanými odlesky.
6. **Světlo a stíny:** `DirectionalLight3D` „zlatá hodina“ (teplé, nízké slunce), měkké stíny (PCF),
   ambientní světlo do fialova, `OmniLight3D` pochodně a záře kouzel; **toon shader** se 3 měkkými tóny.
   Atmosférická **mlha/opar** v teplé barvě. Noční scény (aréna bosse) chladně fialové.
7. **Efekty kouzel:** `GPUParticles3D` s pixelovými jiskrami + světlo kouzla; pixelové sprity záblesků.
   Barva podle elementu: oheň = oranžová, voda = modrá, blesk = žlutá, léčení = zelená, „hack“ = fialová.
8. **UI:** v nativním rozlišení, vlastní **pixelový font** (`assets/fonts/codemage_pixel.fnt`),
   výrazné panely s tlustým obrysem; editor kódu čitelný (monospace na tmavém pozadí).

### Tematika (D-022)
**Středověká fantasy:** hrázděné vesnice s tržišti, lesy, hrady s hradbami a branami, kobky a krypty,
runové kameny a kompilační obelisky. Technický styl výše zůstává (low-poly, nativní 3D, toon, mlha,
pixel-art postavy). UI: pergamen, dřevo a železné kování; editor kódu = kouzelná kniha s tmavou, dobře
čitelnou monospace „stránkou“. Hudba: středověké chiptune (loutna = Karplus-Strong, flétna), kroky podle povrchu.

### Paleta a konzistence
- **Sprity, efekty a UI:** pevná paleta 40 barev (`assets/palette.png`, kontroluje `build_all.py`).
- **3D svět:** plynulé toon stínování v teplých tónech (nevázané na paletu), barvy modelů vychází z palety.

---

## 4. Interpret C++ podmnožiny („CppLite“)

Nejdůležitější a nejtěžší část projektu. Vyvíjí se **nejdřív jako samostatná C++ knihovna s testy**, až potom se napojí na Godot.

### 4.1 Architektura
```
zdrojový kód (string)
   → Lexer (tokeny s řádkem/sloupcem)
   → Parser (rekurzivní sestup → AST)
   → Sémantická analýza (typy, scopes, kontrola feature flagů)
   → Interpret (tree-walking, krokový rozpočet)
   → výsledek: návratová hodnota + fronta herních akcí + chyby/diagnostika
```

### 4.2 Bezpečnost (povinné)
- **Nikdy se nespouští nativní kód.** Žádný skutečný kompilátor, žádné `system()`, žádný přístup k souborům.
- **Limit kroků** (např. 100 000 vyhodnocených uzlů na jedno seslání). Při překročení vznikne chyba „Kouzlo se zacyklilo“ a hráč dostane herní postih.
- **Limit hloubky rekurze** (např. 256).
- **Limit paměti** (počet alokací v simulované haldě).
- Interpret musí být **deterministický**: stejný vstup dá stejný výsledek. Náhoda jen přes herní `rand()` se seedem.

### 4.3 Podporované prvky jazyka (podle fáze, řízené feature flagy)
| Fáze / region | Prvky |
|---|---|
| 1 | `int`, `double`, `bool`, `auto`, proměnné, aritmetika, porovnání, logické operátory, `return` |
| 2 | `if` / `else`, `switch`, ternární operátor |
| 3 | `for`, `while`, `do-while`, `break`, `continue` |
| 4 | vlastní funkce, parametry, přetěžování, rekurze, `const` |
| 5 | `std::string`, pole, `std::vector`, range-based `for` |
| 6 | reference `&`, ukazatele `*`, `new`/`delete` (simulovaná halda), `nullptr` |
| 7 | `struct`, `class`, konstruktory, metody, `public`/`private`, dědičnost, `virtual` |
| 8 | jednoduché šablony funkcí, lambdy, vybrané algoritmy (`std::sort`, `std::find`, `std::count_if`) |

Když hráč použije prvek, který ještě nemá odemčený, interpret vrátí srozumitelnou chybu, např.: *„Cykly ještě neovládáš. Najdi Mistra Cyklů v Horách Opakování.“*

### 4.4 Ukazatele a nedefinované chování jako herní mechanika
- Simulovaná halda s ID bloků. Dereference `nullptr`, přístup po `delete` (dangling pointer) nebo mimo pole → **„Segfault“**: kouzlo vybuchne hráči v ruce (poškození sobě), ne pád hry.
- Memory leak (chybějící `delete`) → postupný úbytek maximální many, dokud hráč leak neopraví. Učí to RAII.

### 4.5 Chybové hlášky
- Každá chyba má řádek, sloupec, krátký popis česky/anglicky a volitelnou nápovědu.
- Styl podobný kompilátoru, ale přátelštější:
  `řádek 3: chybí středník ';' za výrazem` + podtržení v editoru.

### 4.6 Model spouštění
- Kouzlo se při seslání **spustí celé najednou** (v rámci limitu kroků) a vytvoří **časovou osu akcí** (`ActionQueue`):
  - `me.shoot(Element::Fire, dir, 10)` → akce „vystřel“ v čase t,
  - `wait(0.2)` → posune čas dalších akcí o 0,2 s.
- Herní engine pak akce přehrává v reálném čase. Je to deterministické a snadno testovatelné.
- **Mana** = základní cena akcí + cena za počet kroků interpretu. Efektivní kód je tak levnější.

### 4.7 Rozhraní knihovny (návrh)
```cpp
namespace cpplite {
  struct Diagnostic { int line, col; std::string message, hint; };
  struct FeatureFlags { bool conditions, loops, functions, arrays, pointers, classes, templates; };
  struct RunLimits { int maxSteps = 100000; int maxDepth = 256; int maxHeapBlocks = 1024; };

  class Program {            // výsledek kompilace (AST + tabulky symbolů)
  public:
    static Program compile(const std::string& src, const FeatureFlags&, std::vector<Diagnostic>& out);
    bool ok() const;
  };

  class HostApi {            // herní API, implementuje ho Godot strana
  public:
    virtual ~HostApi() = default;
    virtual Value call(const std::string& fn, const std::vector<Value>& args) = 0;
  };

  struct RunResult { Value returnValue; std::vector<Diagnostic> errors; int stepsUsed; };
  RunResult run(const Program&, const std::string& entry, std::vector<Value> args,
                HostApi&, const RunLimits&);
}
```

### 4.8 GDExtension wrapper
- Třída `CppLiteRuntime : RefCounted` dostupná z GDScriptu:
  - `compile(source: String, flags: Dictionary) -> Dictionary` (ok, diagnostika),
  - `run(entry: String, args: Array) -> Dictionary` (výsledek, akce, chyby, kroky),
  - signál nebo callback pro herní API.
- Herní API (`Mage`, `World`, `Enemy`, `Spell`, `Element`, `Vec2`) se registruje jako nativní typy interpretu a volání se předávají do GDScriptu.

---

## 5. Herní API pro kouzla hráče

Základní podpis kouzla:
```cpp
void cast(Mage& me, World& world) {
    // tvůj kód
}
```

Dostupné (postupně odemykané):
```cpp
// Mage
void   me.shoot(Element e, Vec2 dir, int power);  // projektil
void   me.heal(int amount);
void   me.shield(int strength, double seconds);
void   me.dash(Vec2 dir);
int    me.hp(); int me.mana(); Vec2 me.pos();

// World
std::vector<Enemy*> world.enemies();
Enemy* world.nearestEnemy();
double world.distance(Vec2 a, Vec2 b);

// Enemy
int  e->hp(); Vec2 e->pos(); Element e->weakness(); bool e->isBoss();

// Utility
void wait(double seconds);
int  rand(int min, int max);
void print(...);   // výpis do herní konzole (debug)
```

Příklad kouzla (fáze 3):
```cpp
void cast(Mage& me, World& world) {
    for (int i = 0; i < 5; i++) {
        Enemy* e = world.nearestEnemy();
        if (e == nullptr) return;
        me.shoot(e->weakness(), e->pos() - me.pos(), 8);
        wait(0.15);
    }
}
```

**Grimoár:** hráč si ukládá pojmenovaná kouzla do slotů (1–4 na klávesách / tlačítkách gamepadu). Každé kouzlo se při uložení zkompiluje, takže chyby jsou vidět hned.

---

## 5.5 Vybavení s kódem (brnění, hůlky, prsteny) a úrovně předmětů

Hráč si kromě kouzel programuje i **vybavení**. Každý kus vybavení obsahuje funkci (nebo několik funkcí), kterou si hráč sám napíše. Funkce určí, co předmět dělá: jak brání, na co reaguje a jaké má pasivní efekty.

### 5.5.1 Sloty vybavení a jejich funkce
| Slot | Funkce, kterou hráč píše | Kdy se volá |
|---|---|---|
| **Helma** | `void onSpellIncoming(Spell& s, Mage& me)` | když na hráče letí kouzlo (před zásahem) |
| **Brnění (hruď)** | `Damage onHit(Damage incoming, Mage& me)` | při každém zásahu, vrací upravené poškození |
| **Rukavice** | `void onCast(Spell& mySpell, Mage& me)` | když hráč sesílá vlastní kouzlo (může ho posílit) |
| **Boty** | `void onMove(Mage& me, Vec2 dir)` / `void onDash(Mage& me)` | při pohybu / dashi |
| **Amulet** | `void onTick(Mage& me, double dt)` | pravidelně (např. 4× za sekundu) – pasivní efekty |
| **Prsten (2×)** | `void onEvent(Event e, Mage& me)` | na vybrané události (`LowHp`, `EnemyKilled`, `ManaEmpty`, ...) |
| **Hůlka** | omezuje **kouzla** v grimoáru (viz 5.5.3) | při psaní/sesílání kouzel |

Příklad brnění (úroveň Rare, max. 8 řádků):
```cpp
Damage onHit(Damage incoming, Mage& me) {
    if (incoming.element == Element::Fire)
        incoming.amount /= 2;              // odolnost proti ohni
    if (me.hp() < 30)
        me.shield(10, 1.0);                // nouzový štít
    return incoming;
}
```

### 5.5.2 Úrovně (tiery) předmětů a limit řádků
Každý předmět má **úroveň**. Úroveň určuje, kolik řádků kódu do něj jde napsat, a další limity. Lepší předměty = víc řádků = složitější a chytřejší chování.

| Úroveň | Barva | Max. řádků | Max. kroků interpretu na jedno volání | Max. snížení poškození | Kde se získá |
|---|---|---|---|---|---|
| Common (Běžný) | šedá | 3 | 200 | 20 % | start, obchody v Regionu 1 |
| Uncommon (Neobvyklý) | zelená | 5 | 500 | 30 % | questy, nepřátelé |
| Rare (Vzácný) | modrá | 8 | 1 000 | 40 % | dungeony, vedlejší bossové |
| Epic (Epický) | fialová | 12 | 2 500 | 55 % | hlavní bossové |
| Legendary (Legendární) | oranžová | 20 | 5 000 | 70 % | finální bossové regionů, těžké questy |
| Mythic (Mýtický) | červená / duhová | 30 | 10 000 | 80 % | finále, tajné výzvy |

**Jak se počítají řádky (aby nešlo podvádět):**
- Nepočítá se **fyzický řádek**, ale **příkaz** (statement): přiřazení, volání, `return`, deklarace, `if`, `for`, `while`, ... Složené závorky, prázdné řádky a komentáře se nepočítají.
- Napsat 10 příkazů na jeden řádek tedy nepomůže.
- Hlavička funkce (podpis) se nepočítá.
- Editor ukazuje živě počítadlo: `Řádky: 6 / 8` a při překročení se předmět nedá uložit (podtržení + chybová hláška).
- Počítání dělá interpret (`cpplite`) po parsování z AST: funkce `countStatements(const Program&, entry)`.

**Další ochrana proti „nesmrtelnému“ brnění:**
- **Strop snížení poškození** podle úrovně (tabulka výše). I když kód vrátí `amount = 0`, hra uplatní maximálně povolené snížení.
- **Limit kroků** na jedno volání. Při překročení se efekt předmětu na tom zásahu nepoužije a předmět se krátce „přehřeje“ (cooldown).
- **Energie vybavení:** volání akcí z vybavení (`me.shield()`, `me.heal()`) stojí manu jako kouzla.
- Pozdější bossové mají útoky typu **„průraz“** (ignorují část brnění) nebo **„korupce“** (dočasně změní kód v předmětu hráče, který ho musí opravit). Je to obrácená verze hackování.

### 5.5.3 Hůlka a limity kouzel
- Stejný systém úrovní platí i pro **kouzla**: úroveň vybavené **hůlky** určuje max. počet řádků každého kouzla v grimoáru (Common 5 → Mythic 40) a počet rychlých slotů (2 → 4).
- Kouzla napsaná pro lepší hůlku se se slabší hůlkou nedají seslat (UI to ukáže).

### 5.5.4 Získávání a vylepšování
- **Loot:** z nepřátel, bossů a truhel. Předmět přijde **prázdný** (bez kódu), nebo s **ukázkovým kódem**, který si hráč může přepsat.
- **Vylepšení u kováře:** předmět jde zvednout o úroveň za materiály + splnění **programátorské výzvy** (např. „napiš onHit, který sníží poškození o 25 % a při kritickém zásahu sešle štít“, ověřeno testy).
- **Šablony kódu:** hráč si může uložit kód předmětu jako šablonu a použít ho v jiném předmětu (pokud se vejde do limitu).
- **Sety:** kombinace předmětů ze stejného regionu odemknou bonus (např. +2 řádky na všech kusech setu).

### 5.5.4b Bedny a šance na drop (platí pro brnění, hůlky, prsteny i amulety)
Všechny předměty, hůlky i brnění, padají z beden a nepřátel podle **procentuálních šancí**. Úroveň se losuje z tabulky podle zdroje.

**Typy beden ve světě:**
| Bedna | Kde | Jak se otevře |
|---|---|---|
| Dřevěná | volně ve světě, hodně | stačí interakce |
| Železná | dungeony, skrytá místa | jednoduchý **zámek s kódem**: hráč napíše funkci, která vrátí správnou kombinaci (např. `int unlock(int a, int b)`) |
| Zlatá | konec dungeonů, vedlejší bossové | těžší zámek (cyklus, pole) |
| Prokletá | vzácně, náhodně | otevře se, ale spustí vlnu nepřátel; lepší drop |
| Bossova truhla | po poražení bosse | automaticky, garantovaná minimální úroveň |

**Šance na úroveň předmětu (v %):**
| Zdroj | Common | Uncommon | Rare | Epic | Legendary | Mythic |
|---|---|---|---|---|---|---|
| Běžný nepřítel (šance na drop předmětu 8 %) | 70 | 25 | 5 | 0 | 0 | 0 |
| Elitní nepřítel (šance na drop 35 %) | 35 | 40 | 20 | 5 | 0 | 0 |
| Dřevěná bedna | 60 | 30 | 9 | 1 | 0 | 0 |
| Železná bedna | 25 | 40 | 27 | 7 | 1 | 0 |
| Zlatá bedna | 0 | 25 | 45 | 23 | 6.5 | 0.5 |
| Prokletá bedna | 0 | 10 | 40 | 35 | 13 | 2 |
| Bossova truhla (hlavní boss) | 0 | 0 | 30 | 50 | 18 | 2 |
| Finální boss | 0 | 0 | 0 | 40 | 50 | 10 |

**Typ předmětu:** po určení úrovně se losuje slot: brnění 20 %, helma 15 %, boty 15 %, rukavice 15 %, **hůlka 15 %**, prsten 12 %, amulet 8 %.

**Pravidla:**
- **Pity systém:** když hráč 10 beden po sobě nedostane Rare nebo lepší, další bedna má garantovaný Rare+. Pro Legendary platí čítač 40 beden.
- **Bonus regionu:** v pozdějších regionech se tabulka posouvá nahoru (každý region +1 % do Epic a vyšších, ubírá se z Common). Hodnoty se ladí v datech, ne v kódu.
- **Bossové mají unikátní drop:** každý hlavní boss má jeden tematický předmět (např. Lavinový Golem → „Boty Smyčky“ s extra řádky pro cykly), šance 25 %, při opakovaném souboji roste.
- **Žádné mikrotransakce**, bedny jsou jen herní.
- Losování je přes seedovaný RNG (seed uložený v save), takže loot nejde „přeloadovat“ znovunačtením hry.
- Všechny tabulky v datech: `res://data/loot/loot_tables.json` (zdroj → procenta úrovní, procenta slotů, pity čítače). Unit test kontroluje, že každý řádek dává součet 100 %.
- UI: při otevření bedny animace se zářením v barvě úrovně; Legendary/Mythic mají speciální efekt a zvuk.

### 5.5.5 Implementace
- `ItemData` (Resource): id, slot, úroveň, `max_statements`, `max_steps`, `damage_reduction_cap`, ikona, sprite na postavě, kód hráče (String), zkompilovaný `Program` (cache).
- `EquipmentSystem` (autoload): drží vybavené předměty, při herních událostech volá příslušné funkce přes `CppLiteRuntime` s limity dané úrovně.
- Vybavení je vidět na postavě: vrstvené sprity (helma, brnění, plášť), barevný nádech podle úrovně.
- Ukládá se do save souboru včetně kódu.

---

## 6. Hackování nepřátelských kouzel (hlavní mechanika soubojů s bossy)

### Průběh
1. Boss začne sesílat „hackovatelné“ kouzlo. Projektil se zvýrazní fialovou aurou.
2. Hráč stiskne **Hack** (např. `F` / `Y` na gamepadu), když je projektil v dosahu.
3. Čas se zpomalí (`Engine.time_scale = 0.05`), obraz ztmavne a otevře se editor s kódem kouzla.
4. Hráč má **časový limit** (reálný čas, např. 10–30 s podle obtížnosti) a **rozpočet úprav** (Hack Points: počet změněných tokenů).
5. Po potvrzení se kód zkompiluje a spustí a výsledek určí, co kouzlo udělá.
6. Pokud kód nejde zkompilovat nebo vyprší čas, kouzlo zasáhne v původní podobě.

### Formát kouzla bosse
```cpp
Spell fireball(Target& target) {
    Spell s;
    s.hit = true;          // [EDIT]
    s.damage = 40;         // [EDIT]
    s.element = Element::Fire;
    s.target = target;     // [EDIT]
    return s;
}
```
- Řádky označené `[EDIT]` jdou upravit, ostatní jsou zamčené (šedé).
- Možné výsledky: `hit = false` → uhnutí; `damage = -40` → léčení; `target = caster` → odražení na bosse.

### Eskalace obtížnosti (učí číst kód)
- Pozdější bossové chrání kouzla: `const`, `private` členy, `std::abs()` na poškození (záporné číslo už neléčí), výsledek počítaný v cyklu nebo rekurzi, ukazatele na cíl, virtuální metody.
- Hráč musí kód **pochopit**, ne jen přepsat jedno číslo.
- Některá kouzla obsahují **záměrnou chybu**. Když ji hráč najde a využije (např. off-by-one v cyklu), získá bonus.

### Implementace
- Kouzla bossů jsou uložená jako `.cpp` textové soubory v `res://data/boss_spells/` + metadata (`.tres` nebo JSON): editovatelné rozsahy, časový limit, rozpočet úprav, odměny.
- Diff původního a upraveného kódu na úrovni tokenů počítá spotřebované Hack Points.

---

## 7. Svět, regiony a obsah

### Struktura open worldu
- Svět je rozdělený na **regiony**. Každý region je samostatná scéna načítaná podle potřeby (chunking / přechody s krátkým fade).
- Mezi regiony se dá rychle cestovat (fast travel) přes odemčené „kompilační obelisky“.
- Každý region má: vesnici/hub s NPC, 3–6 vedlejších questů, 1 hlavní quest, dungeon a bosse.

### Regiony (středověká fantasy – D-022)
| # | Region | Prostředí | Téma C++ | Boss |
|---|---|---|---|---|
| 1 | Vesnice Proměnných | středověká vesnička s tržištěm, studnou, hostincem a kovárnou (start) | proměnné, typy, výrazy | Strážce Typů – runový kamenný strážce na nádvoří staré pevnosti, plete `int` a `double` |
| 2 | Les Podmínek | hustý temný jehličnatý les s rozcestími, runovými rozcestníky a potoky | `if`, `bool`, logika | Dvouhlavý Vlk – každá hlava jiná podmínka |
| 3 | Hory Opakování | horský průsmyk, opuštěné doly, kamenné mosty | cykly | Lavinový Golem – kouzla ve smyčkách, off-by-one |
| 4 | Knihovna Funkcí | klášter s velkou knihovnou a skriptoriem | funkce, parametry, rekurze | Archivář – mnich s rekurzivními kouzly |
| 5 | Bažina Polí | mlžná bažina s dřevěnými chodníky na kůlech | pole, `vector`, `string` | Hydra – útoky polem hlav, indexace |
| 6 | Propast Ukazatelů | zřícenina nad propastí, rozbité visuté mosty | reference, ukazatele, paměť | Stín Dangling – přízrak odkazující na zničené mosty (uvolněnou paměť) |
| 7 | Citadela Tříd | rytířský hrad s nádvořím a trůnním sálem | `struct`, `class`, OOP | Rytíř Dědičnosti – `virtual`, přepisování metod |
| 8 | Věž Šablon | věž mágů nad mraky | šablony, lambdy, STL | Generický Mág |
| Finále | Jádro | prastarý podzemní chrám | vše | **Undefined Behavior** – nepředvídatelný boss |

Nepřátelé: vlci, kostlivci, skřeti, banditi, slizové, golemové. NPC: vesničané, kovář, mnich-knihovník,
rytíři, stráže, obchodník, stařešina.

### Typy questů
- **Napiš funkci:** NPC chce funkci s daným podpisem a quest ji ověří **testovacími případy** (jako unit testy), např. „napiš `int maxOfThree(int a, int b, int c)`“.
- **Oprav kód:** NPC má rozbitý kód (bug), hráč ho opraví.
- **Puzzle ve světě:** mechanismy (mosty, dveře) ovládané kódem, např. otevřít bránu, když `isOpen()` vrátí `true` jen pro správnou kombinaci.
- **Souboj:** porazit nepřátele pomocí vlastních kouzel.

### Dialogy a questy – data
- Dialogy v JSON nebo vlastních `.tres` (strom: uzly, volby, podmínky, akce).
- Questy jako `Resource` (`QuestData`): id, název, popis, kroky, testy, odměny, prerekvizity.
- Veškerý text přes překladové klíče (`tr("quest.r1.q1.title")`).

---

## 8. Herní systémy (seznam)
- **Pohyb hráče:** `CharacterBody3D`, 8 směrů, dash, kolize, pohyb relativní ke kameře.
- **Staty:** HP, mana, regenerace many, úroveň, XP.
- **Kouzla:** grimoár (4 rychlé sloty + knihovna), cooldowny, cena many.
- **Editor kódu:** `CodeEdit` se zvýrazněním syntaxe C++, čísly řádků, automatickým odsazením, doplňováním herního API, podtržením chyb a tooltipem s hláškou. Otevírá se klávesou `Tab`, hra se při tom pozastaví (mimo souboje s bossem).
- **Herní konzole:** výstup `print()` a diagnostika.
- **Nepřátelé:** jednoduchá AI (state machine: idle → chase → attack), slabiny vůči elementům.
- **Bossové:** fáze, patterny útoků, hackovatelná kouzla.
- **Inventář:** svitky (nové funkce API / odemčené prvky jazyka), klíčové předměty.
- **Questy:** quest log, sledování cílů, značky na mapě.
- **Mapa:** minimapa + celá mapa regionů.
- **Uložení hry:** JSON v `user://saves/`, 3 sloty + autosave. Ukládá i kód kouzel hráče.
- **Nastavení:** rozlišení renderu, fullscreen/okno, VSync, hlasitost, ovládání (přemapování), jazyk, obtížnost (časový limit hackování), přístupnost (velikost písma v editoru, kontrastní téma).
- **Zvuk:** hudba podle regionu (chiptune), SFX kouzel. Asset licence CC0/CC-BY, evidované v `CREDITS.md`.
- **Nápovědy / výuka:** „Kodex“ – herní encyklopedie C++ pojmů, odemyká se postupně. Každý pojem má krátké vysvětlení a příklad.

---

## 9. Struktura projektu
```
codemage/
├── PLAN.md
├── README.md
├── CREDITS.md
├── .github/workflows/build.yml
├── cpplite/                     # samostatná C++ knihovna
│   ├── CMakeLists.txt
│   ├── include/cpplite/*.hpp
│   ├── src/ (lexer, parser, ast, sema, interpreter, heap, value)
│   └── tests/
├── gdextension/                 # wrapper pro Godot
│   ├── SConstruct (nebo CMakeLists.txt)
│   ├── godot-cpp/  (git submodule, verze odpovídající Godotu)
│   └── src/ (cpplite_runtime.cpp, register_types.cpp)
└── game/                        # Godot projekt
    ├── project.godot
    ├── bin/ (zkompilované .so/.dll + cpplite.gdextension)
    ├── assets/ (sprites/, models/, textures/, fonts/, audio/, palette.png)
    ├── data/ (quests/, dialogs/, boss_spells/, codex/, translations/)
    ├── scenes/ (main/, player/, enemies/, bosses/, world/regions/, ui/)
    ├── scripts/ (autoload/, systems/, ui/)
    ├── shaders/
    └── tests/ (GUT)
```

---

## 10. Build a export (Linux + Windows)
1. `cpplite`: `cmake -B build && cmake --build build && ctest --test-dir build` musí projít na obou OS.
2. GDExtension: build pro `linux.x86_64` a `windows.x86_64` (debug i release). Na Windows MSVC, na Linuxu GCC/Clang. Volitelně cross-compile Windows z Linuxu přes MinGW.
3. `game/bin/cpplite.gdextension` odkazuje na obě knihovny.
4. Export presets v Godotu: **Linux/X11** (x86_64) a **Windows Desktop** (x86_64).
5. GitHub Actions:
   - job `build-extension` (matrix ubuntu/windows) → artefakty `.so`/`.dll`,
   - job `test` (cpplite testy + GUT headless),
   - job `export` → `CodeMage-linux.zip`, `CodeMage-windows.zip`.
6. Před vydáním ručně otestovat: Linux X11, Linux Wayland, Windows 10/11, gamepad.

---

## 11. Grafické assety – postup
1. **Prototyp:** Kenney assety + jednoduché barevné obdélníky jako sprity.
2. **Paleta a styl:** definovat paletu, velikost tilu (16 px), velikost postav (32 px).
3. **Hráč:** mág s pláštěm, animace idle/walk/cast/hit/death ve 4 směrech.
4. **Region 1 tileset + modely**, NPC, 2–3 nepřátelé, boss.
5. **Efekty kouzel**, UI skin (rámečky, ikony elementů, terminálový editor).
6. Pak pokračovat region po regionu.
### Grafiku vytváří Claude Code (programově)
Všechny assety vytváří Claude Code sám, **kódem**, ne ručním kreslením:
- **Pixel art sprity:** Python skripty (Pillow) v `tools/art/`. Každý sprite je definovaný jako pixelová mřížka (text/ASCII mapa znaků → barvy z palety) nebo složený z parametrických částí (hlava, tělo, plášť, hůlka). Skript vygeneruje PNG sprite sheety se všemi snímky a směry.
- **Animace:** generované transformacemi snímků (posun nohou při chůzi, záklon při sesílání, blikání při zásahu, rozpad při smrti).
- **Varianty:** recolor podle palety (nepřátelé, NPC, úrovně předmětů), vrstvení vybavení na postavu.
- **Tilesety a textury 16×16:** procedurálně (šum, dithering, vzory) jen v barvách palety.
- **3D modely:** jednoduché low-poly/kostkové modely generované skriptem (Python → glTF, např. přes `trimesh` / `pygltflib`), nebo přímo v Godotu z `MeshInstance3D`/`CSG` primitiv uložených jako scény.
- **Ikony předmětů, UI rámečky, efekty částic:** stejně, Python skripty.
- **Zvuky a hudba:** procedurálně generované chiptune SFX (např. styl sfxr, Python syntéza do `.wav`), jednoduché smyčky hudby.
- Každý asset musí jít **znovu vygenerovat jedním příkazem** (`python tools/art/build_all.py`), aby šel styl hromadně změnit.
- Po vygenerování Claude Code assety **zkontroluje vizuálně** (otevře PNG, případně screenshot ze hry) a upraví je, dokud nejsou čitelné a stylově konzistentní.
- Kenney CC0 assety slouží jen jako dočasná náhrada, než jsou vlastní hotové.
- `docs/ASSETS.md` obsahuje seznam všech assetů (rozměry, snímky, skript, který je generuje).

---

## 12. Milníky (pořadí práce)

### M0 – Příprava
- Repozitář, struktura složek, `.gitignore` (Godot + CMake), README, CI kostra.
- **Hotovo když:** prázdný Godot projekt se otevře, CI proběhne na obou OS.

### M1 – Jádro interpretu (fáze 1–4)
- Lexer, parser, AST, sémantika, interpret, limity, diagnostika, feature flagy.
- **Hotovo když:** ≥ 100 unit testů prochází na Linuxu i Windows; nekonečný cyklus je zastaven limitem; chyby mají správné řádky.

### M2 – Napojení na Godot
- GDExtension `CppLiteRuntime`, registrace herního API, test scéna s editorem a konzolí.
- **Hotovo když:** v Godotu napíšu `print(1+2);`, zobrazí se `3`, a funguje to na obou OS.

### M3 – 2.5D grafika a pohyb
- SubViewport nízké rozlišení, kamera, billboard hráč s animacemi, GridMap testovací mapa, shadery.
- **Hotovo když:** hráč chodí po malé 3D mapě, pixely jsou ostré a při pohybu se nevlní.

### M4 – Kouzla hráče
- Grimoár, editor kódu (`CodeEdit`), ActionQueue, projektily, mana, nepřítel s HP.
- **Hotovo když:** napíšu kouzlo s cyklem, které vystřelí 5 střel, a nepřítel zemře.

### M5 – Vertical slice: boss + hackování
- Jeden boss se 3 hackovatelnými kouzly, zpomalení času, editovatelné rozsahy, Hack Points, vyhodnocení.
- **Hotovo když:** boss jde porazit jen díky hackování a hra je zábavná (playtest).

### M6 – Systémy hry
- Questy s testy, dialogy, NPC, inventář, ukládání/načítání, nastavení, lokalizace cs/en, Kodex.
- Vybavení s kódem (sekce 5.5): sloty, úrovně, počítání příkazů, limity, stropy, kovář.
- Loot systém: bedny (včetně zámků s kódem), tabulky šancí, pity systém, seedovaný RNG.
- **Hotovo když:** jde odehrát celý Region 1 od začátku po bosse, uložit, vypnout a načíst; brnění s vlastním `onHit` funguje a limit řádků nejde obejít.

### M6b – 1. dějství podle DESIGN_ONBOARDING (hotovo, D-031–D-033)
- Pomůcky editoru, TutorialSystem + prolog, Parsons a žebřík R1, režimy obtížnosti + adaptivní pomoc,
  Strom Znalostí + nástěnka, Kodex „Ve skutečném světě“ + export grimoáru, věrnost interpretu.

### M7a – Interpret: věrnost, program a data (DESIGN_ONBOARDING §14.2)
- Dokončeno (D-036–D-042, D-044). „Kouzlo bez magie“ je připravené pro Region 4, jehož mapa patří do M8.
- `long long`, `std::cout`/`std::cin`/`std::endl`, `int main()` (quest „Kouzlo bez magie“, R4), vlastní `namespace`,
  vlastní `enum class` (herní `Element` jako `enum class`).
- `std::array`, `std::vector` (`push_back`, `size`, `erase`, `begin`/`end`), metody `std::string`, iterátory, range-for, 2D pole.
- Ukazatele a základní ukazatelová aritmetika, `nullptr`, simulovaná halda, životnost, RAII, `std::unique_ptr`, `std::shared_ptr`.
- **Hotovo když:** testy pokrývají každý prvek; segfault/leak jako herní mechaniky fungují; chování odpovídá C++.

### M7b – Interpret: OOP, šablony, STL
- Část 1 hotová (D-045): vlastní `struct/class` s datovými členy, inicializace, přístup a kopírování hodnotou.
- Část 2 hotová (D-046): nevirtuální metody, `this`, `const` a zapouzdření.
- Dokončeno (D-047–D-061): konstruktory/destruktory, pravidlo 0/3/5, dědičnost a virtual, operátory, šablony, lambdy, algoritmy, map/set/pair, structured bindings, optional, výjimky. Odchylky v Kodexu a Decisions.md.
- Třídy, konstruktory/destruktory, inicializační seznam, `private`/`public`, dědičnost, `virtual`/`override`,
  abstraktní třídy, kopírovací konstruktor a přiřazení (pravidlo 0/3/5), přetěžování operátorů.
- Šablony funkcí i tříd, lambdy se zachytáváním, `std::map`, `std::set`, `std::unordered_map`,
  `<algorithm>` (`sort`, `find_if`, `transform`, `accumulate`), `std::optional`, výjimky `try`/`catch`/`throw` (Jádro).
- **Hotovo když:** testy pokrývají každý prvek a Kodex popisuje každou záměrnou odchylku od C++.

### M8 – Obsah regionů 2–8 + finále
- Region po regionu: mapa, questy, nepřátelé, boss, kouzla bossů, Kodex záznamy.
- Dokončeno (D-064–D-071): regiony 2–8 a finále 1. dějství Jádro – mapy, 5 postav a 12–15 questů na region, bossové se 3 kouzly, Kodex, GUT průchod každým regionem. Familiárové (§3.6) doplněni v D-100.

### M10 – 2. dějství: infrastruktura skutečného kompilátoru + Region 9 „Brána Překladače“
- `CompilerBackend` (D-034): detekce g++/clang++ na Linuxu (podle distribuce ukáže příkaz pro balíčkovač),
  na Windows výchozí MinGW-w64 (průvodce winget / MSYS2 krok za krokem), MSVC volitelně; quest „Kovárna Překladače“ ověří instalaci.
- Projekty v `user://projects/<quest>/`, editor více souborů, překlad `-std=c++20 -Wall -Wextra` (MSVC `/std:c++20 /W4`),
  spuštění s časovým limitem a omezeným výstupem, testy stdin → stdout + návratový kód.
- Parser chyb g++/clang/MSVC: originální hláška + české vysvětlení nejčastějších chyb.
- Obsah Regionu 9: `main`, `#include`, `cout`/`cin`, chyby kompilátoru vs. linkeru; přenos kouzel z exportu grimoáru.
- CI: integrační testy s g++ a clang (Linux), MinGW a MSVC (Windows).
- **Hotovo když:** hráč na obou OS přeloží program, který načte vstup a spočítá výsledek, a hra ho ověří testy.
- Dokončeno (D-072–D-075): `CompilerBackend` (g++/clang++/MinGW/MSVC), rozbor chyb s českým vysvětlením, quest typu `native` s editorem více souborů, překlad ve vlákně, výběr kompilátoru v nastavení, Brána Překladače (ve hře region 10). CI ověřuje překlad a testy s g++ a clang++ na Linuxu a MinGW a MSVC na Windows.

### M11 – Regiony 10–12
- Město Hlaviček (více souborů, `.h`/`.cpp`, include guards, linkování), Sklady STL (kontejnery, algoritmy,
  složitost – výkonový test relativně k referenčnímu řešení na stejném stroji), Kovárna Paměti (RAII, smart pointery,
  move sémantika – kontrola úniků sanitizerem, pokud je dostupný).
- **Hotovo když:** projekt ze 3 souborů, výkonový test a program bez úniků projdou na Linuxu i Windows.
- Dokončeno (D-077–D-079): Město Hlaviček (pravidla `constraints.files`), Sklady STL (výkonové testy relativně k referenci), Kovárna Paměti (sanitizer, kde je dostupný).

### M12 – Regiony 13–15 + Finále 2
- Soud Výjimek (výjimky, `optional`, `noexcept`), Dílna Nástrojů (debugger – úlohy s odpovědí zjištěnou v debuggeru,
  CMake, unit testy s přibaleným doctestem), Akademie Moderního C++, Mistrovské dílo (sada testů + kontrola kvality:
  bez varování s `-Werror`, sanitizery, clang-tidy jen pokud je k dispozici). Titul „Arcimág C++“, Režim Mistra.
- **Hotovo když:** jde splnit závěrečná kontrola DESIGN_ONBOARDING §14.4.
- Dokončeno (D-080–D-084): Soud Výjimek, Dílna Nástrojů (debugger, -Werror, CMake, doctest, mutační testy), Akademie Moderního C++, Finále 2 „Mistrovské dílo“ (Síň Mistrů) a Režim Mistra (generované výzvy, místní žebříček).

### M9 – Polish a vydání
- Část 1 (D-086): velikost a rychlost textu dialogů, okamžité zobrazení a viditelný fokus tlačítek.
- Část 2 (D-087): čitelné písmo, paleta syntaxe pro barvoslepé a kontrastní motiv.
- Část 3 (D-088): ověřené vývojové exporty pro Windows a Linux, titulky a licenční oznámení.
- Část 4 (D-089): přemapování hlavních kláves, aktuální klávesy v HUD a prologu a doplnění akcí gamepadu.
- Část 5 (D-090): vlastní vzhled všech bossů prvního dějství a nové hudební smyčky pro hory, kovárnu, dílnu a radu.
- Část 6 (D-091): přidávání zdrojových a hlavičkových souborů v editoru druhého dějství.
- Část 7 (D-092): Velký rituál se odemyká vedlejší úlohou ve Smyčkových horách.
- Část 8 (D-093): minimapa a přehled regionů s polohou hráče a branami.
- Část 9 (D-094): programovatelná helma mění poškození při dopadu kouzla bosse.
- Část 10 (D-095): soupravy regionální výbavy přidávají dva příkazy k limitu kódu předmětů.
- Část 11 (D-096): krokování vykonaných příkazů v editoru od Regionu 3.
- Část 12 (D-097): konstrukce `std::set` a `std::map` z rozsahu ve fázi šablon.
- Část 13 (D-098): okno úkolu a krokování se vejdou do 1280 × 720.
- Část 14 (D-099): sjednocené konce hudebních smyček a orientační měření výkonu v aréně.
- Část 15 (D-100): familiárové s vlastním C++ stavem, kouzlo `World.summon` a úloha v Citadele Tříd.
- Část 16 (D-101): přenosné balíčky pro Windows a Linux a návod pro hráče u veřejného playtestu.
- Zvuk, hudba, efekty, vyvážení obtížnosti, výkon, přístupnost, credits.
- Export Linux + Windows, ruční testy, release na GitHubu (případně itch.io).

---

## 13. Pokyny pro Claude Code
- Pracuj **po milnících**, nepřeskakuj. Na konci každého milníku spusť testy a ověř akceptační kritéria.
- Aktuální API Godotu a godot-cpp **ověřuj přes Context7**, nehádej podle starých znalostí (Godot 4 se mezi verzemi mění).
- Verze `godot-cpp` musí odpovídat verzi Godotu.
- Interpret piš testy napřed (TDD), je to kritická část.
- Po každém milníku aktualizuj dokumentaci projektu (`docs/` a Obsidian: `Projects/CodeMage/` – `CurrentState.md`, `WorkLog.md`, `Decisions.md`, `Troubleshooting.md`).
- Kód piš čitelně. Je to výuková hra, takže i vnitřní kód má být příkladem dobrého C++.
- Před velkými architektonickými změnami oproti tomuto plánu se zeptej.

---

## 14. Rizika a jak je řešit
| Riziko | Řešení |
|---|---|
| Interpret C++ je obrovský úkol | Striktní podmnožina, fáze, feature flagy, testy; nesnažit se o plné C++ |
| Hackování je pod časovým tlakem frustrující | Nastavitelný časový limit, nápovědy, režim „bez limitu“ pro začátečníky |
| Nesmrtelné brnění (`return 0` poškození) | Strop snížení poškození podle úrovně, limit kroků, cena many, útoky „průraz“ |
| Obcházení limitu řádků (vše na jeden řádek) | Počítají se příkazy z AST, ne fyzické řádky |
| Hráč najde triviální exploit (vždy `hit = false`) | Zamčené řádky, Hack Points, chráněné kódy bossů, různé typy úkolů |
| Rozdíly Linux/Windows při buildu GDExtension | CI od prvního dne na obou OS |
| Grafika zabere hodně času | Placeholdery, malé sprity, omezená paleta, region po regionu |
| Open world přeroste síly | Nejdřív vertical slice (M5), potom regiony jeden po druhém |

- Distribuce obou dějství pro veřejný playtest zahrnuje grafické instalátory a aktualizace při spuštění (D-103).

## Výukové režimy C++ a Python (D-185, D-186)

- Jedna hra se společnými mapami a dvěma výukovými režimy. Jazyk zvolí hráč při nové hře a uloží se do pozice.
- Python pokrývá obě dějství, vedlejší výuku včetně terénu, Kodex, strom znalostí a Režim Mistra. Programy používají herní interpret Pythonu, konzoli a vlastní sadu testů.
