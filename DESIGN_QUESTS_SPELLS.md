# CodeMage – návrh logiky questů, kouzel a napojení na C++

> Doplněk k PLAN.md. Popisuje, **jak se programování v C++ propojuje s hratelností**: jak se hráč učí, jak quest ověří jeho kód, jak fungují kouzla a co mu každý nový pojem C++ dá ve hře.
> Implementuj v rámci M6 (systémy) a M7/M8 (obsah). Kde se liší od PLAN.md, platí tento dokument.

---

## 1. Hlavní princip

**Každý nový pojem C++ = nová herní schopnost.** Hráč se učí, protože chce být silnější, ne protože musí.

| Pojem C++ | Co dá ve hře |
|---|---|
| proměnné, výrazy | nastavuje síl, směr a element kouzla |
| `if` / `bool` | kouzla reagují na situaci (cílí na slabé místo, léčí jen při nízkém HP) |
| cykly | salvy, opakované efekty, plošná kouzla |
| vlastní funkce | **Knihovna**: pomocné funkce sdílené všemi kouzly a vybavením |
| pole / `vector` / `string` | práce se seznamem nepřátel, kombinace, runové zámky |
| reference, ukazatele | měnění stavu objektů (posílení spojence, teleport na cíl), propojení předmětů |
| `struct` / `class` | **Přivolávání pomocníků** (familiárů) s vlastním chováním |
| šablony, lambdy, STL | univerzální kouzla, callbacky pro vybavení, řazení cílů |

### Herní smyčka učení
```
1. NAUČ SE   → NPC mistr + záznam v Kodexu (krátké vysvětlení + příklad)
2. PROCVIČ   → malé questy ověřené testy (napiš / oprav / doplň / předpověz)
3. POUŽIJ    → nová schopnost v boji a v kouzlech, odemčený svitek API
4. ZKOUŠKA   → boss regionu, jehož kouzla jde porazit jen díky tématu regionu
```

---

## 2. Systém questů

### 2.1 Typy questů
| Typ | Co hráč dělá | Ověření |
|---|---|---|
| **Napiš funkci** | napíše funkci podle zadání a podpisu | sada testů (viditelné + skryté) |
| **Oprav bug** | dostane rozbitý kód a opraví ho | testy + omezení počtu změn |
| **Doplň kód** | vyplní prázdná místa `____` v kódu | testy |
| **Předpověz výstup** | přečte kód a vybere / napíše, co vypíše | porovnání odpovědi (rychlé, učí číst kód) |
| **Optimalizuj** | funkční, ale pomalý kód zrychlí | testy + limit kroků interpretu |
| **Puzzle ve světě** | kódem ovládá mechanismus (most, brána, plošina, zámek) | testy stavu světa po spuštění |
| **Bojová výzva** | porazí nepřátele s omezením (např. jen 1 kouzlo, max 5 řádků) | podmínka výhry v boji |
| **Hack výzva** | upraví kouzlo nepřítele (trénink na bosse) | výsledek kouzla |

### 2.2 Struktura questu (data)
`res://data/quests/r1_q03_max.json`:
```json
{
  "id": "r1_q03",
  "region": 1,
  "type": "write_function",
  "title_key": "quest.r1_q03.title",
  "giver": "npc_kovar",
  "story_key": "quest.r1_q03.story",
  "concepts": ["variables", "comparison", "return"],
  "signature": "int vetsi(int a, int b)",
  "starter_code": "int vetsi(int a, int b) {\n    // tvůj kód\n}",
  "features_required": ["conditions"],
  "constraints": {
    "max_statements": 4,
    "max_steps": 200,
    "must_use": [],
    "forbidden": ["loops"]
  },
  "tests": [
    { "args": [3, 7], "expect": 7, "visible": true },
    { "args": [10, 2], "expect": 10, "visible": true },
    { "args": [-5, -9], "expect": -5, "visible": false },
    { "args": [4, 4], "expect": 4, "visible": false }
  ],
  "hints": ["hint.r1_q03.1", "hint.r1_q03.2", "hint.r1_q03.3"],
  "rewards": { "xp": 50, "gold": 20, "items": [], "unlocks": [] },
  "stars": { "statements_le": 2, "no_hints": true, "first_try": true },
  "prerequisites": ["r1_q02"]
}
```

### 2.3 Ověřování kódu (test harness)
Nový modul v `cpplite`: `TestRunner`.
- Zkompiluje kód hráče s feature flagy questu.
- Zkontroluje omezení: `max_statements` (počítané z AST), `must_use` (AST obsahuje daný uzel, např. `for`), `forbidden`.
- Pro každý test zavolá funkci s argumenty (v izolovaném běhu s limitem kroků) a porovná:
  - návratovou hodnotu (`expect`),
  - nebo výstup `print` (`expect_output`),
  - nebo stav světa / objektu po běhu (`expect_state`, např. `{"bridge.open": true}`).
- Výsledek pro UI: seznam testů ✔/✘, u neúspěšných **viditelných** testů vstup, očekávaná a skutečná hodnota. U skrytých jen „skrytý test č. 3 selhal“ + nápověda, jaký typ vstupu to je (např. „záporná čísla“).
- Testy musí být deterministické. Náhoda jen přes seedovaný `rand`.

### 2.4 Hodnocení a odměny
- Quest splněn = všechny testy prošly a omezení jsou dodržena.
- **Hvězdy (1–3):** 1★ splněno; 2★ bez nápovědy nebo na první pokus; 3★ kratší než `statements_le` / pod limitem kroků. Hvězdy dávají bonusové XP a sbírají se kvůli tajným odměnám (předmět, kosmetika).
- **XP → úroveň mága:** vyšší úroveň = víc many, HP a slotů v Knihovně.
- Nikdy hráče netrestat za špatný pokus kromě ztráty bonusové hvězdy. Učení má být bezpečné.

### 2.5 Nápovědy (3 úrovně)
1. **Připomenutí pojmu:** odkaz na záznam v Kodexu (zdarma).
2. **Navedení:** kde je problém, např. „Co vrátíš, když jsou čísla stejná?“ (stojí 1 runu nápovědy).
3. **Částečné řešení:** kostra s jedním chybějícím kouskem (stojí 2 runy, ruší 2★ a 3★).
- Runy nápovědy se získávají za questy a průzkum světa.

### 2.6 Chybové hlášky (učí, nestraší)
- Chyby při kompilaci: řádek + přátelské vysvětlení + odkaz do Kodexu.
- Chyby za běhu: nekonečný cyklus („kouzlo se zacyklilo“), dělení nulou („magická trhlina“), segfault („kouzlo ti vybuchlo v ruce“). Vždy s ukázáním řádku, kde k chybě došlo.
- Volitelně „režim ladění“ (odemčený v Regionu 3): krokování kódu po řádcích s hodnotami proměnných. Učí debugování.

### 2.7 Kodex
- Každý pojem má záznam: krátké vysvětlení (max. 5 vět), jeden příklad, jedno „častá chyba“, odkaz na questy.
- Záznamy se odemykají postupně od mistrů a ze svitků.
- Data: `res://data/codex/*.json`, texty přes překladové klíče.

### 2.8 Tréninková místnost
- V každé vesnici: cvičný panák + konzole. Hráč tu může zkoušet kouzla bez rizika, s výpisem `print` a statistikou (poškození, mana, kroky).

---

## 3. Systém kouzel

### 3.1 Podpis a spouštění
```cpp
void cast(Mage& me, World& world) { ... }
```
- Spuštění: interpret proběhne celý (limit kroků) a vytvoří **ActionQueue** (časovou osu akcí). Engine ji pak přehrává v reálném čase.
- `wait(sekundy)` posouvá čas dalších akcí. Celková délka kouzla je max. 3 s (víc = chyba „kouzlo je příliš dlouhé“).
- Kouzlo nejde seslat, pokud nemá hráč dost many na **odhadovanou cenu** (spočítá se při uložení kouzla jedním suchým během).

### 3.2 Cena many
```
mana = Σ cena akcí + ceil(kroky_interpretu / 100)
cena shoot  = 2 + power
cena heal   = amount / 2
cena shield = strength * seconds / 2
cena dash   = 5
```
- Hráč tak vidí, že **efektivní kód = levnější kouzlo**. Editor ukazuje živě: `Mana: 18 | Kroky: 340 | Řádky: 6/8`.
- Cooldown kouzla = 0,5 s + délka jeho ActionQueue.

### 3.3 Elementy a slabiny
| Element | Efekt | Silný proti |
|---|---|---|
| Fire | poškození + hoření (DoT) | Ice, rostliny, vlci |
| Ice | poškození + zpomalení | Fire, slizové |
| Lightning | přeskakuje na 2 další cíle | kovové (rytíři, golemové) |
| Earth | odhození, nízké poškození | kostlivci |
| Arcane | neutrální, ignoruje štíty | magické bytosti |
- Slabina = poškození ×2, odolnost = ×0,5. `enemy->weakness()` je dostupné od Regionu 2, takže **`if` má okamžitě smysl**.

### 3.4 Herní API podle regionů (svitky)
API se odemyká **svitky** (questy, mistři, bossové). Volání neodemčené funkce = chyba „Tenhle svitek ještě nemáš“.

| Region | Nové API |
|---|---|
| 1 | `me.shoot(Element, Vec2 dir, int power)`, `me.pos()`, `world.nearestEnemy()`, `e->pos()`, `print()` |
| 2 | `me.hp()`, `me.mana()`, `me.heal(int)`, `e->hp()`, `e->weakness()`, `e->isBoss()` |
| 3 | `wait(double)`, `me.shield(int, double)`, `Vec2::rotate(double deg)` (kruhové salvy) |
| 4 | **Knihovna** (vlastní pomocné funkce), `world.distance(a, b)` |
| 5 | `world.enemies()` → `std::vector<Enemy*>`, `std::string` runy, `me.dash(Vec2)` |
| 6 | `Ally&` reference na spojence, `Enemy*` uložené mezi seslání (značka cíle), `me.teleport(Vec2)` |
| 7 | `class` familiárové: `world.summon(Familiar*)`, rozhraní `Familiar { virtual void update(World&) }` |
| 8 | šablony, lambdy, `std::sort`, `std::find_if`, `std::count_if` nad nepřáteli |

### 3.5 Knihovna (Region 4+)
- Hráč má soubor `knihovna.cpp` s vlastními funkcemi (např. `Enemy* nejslabsi(World& w)`), které může volat ze všech kouzel a z vybavení.
- Počet funkcí v Knihovně omezuje úroveň mága (3 → 15).
- Učí opakované použití kódu, parametry a návratové hodnoty.

### 3.6 Familiárové (Region 7+)
```cpp
class Sova : public Familiar {
public:
    void update(World& world) override {
        Enemy* e = world.nearestEnemy();
        if (e && e->hp() < 20) shoot(Element::Arcane, e->pos() - pos(), 5);
    }
};

void cast(Mage& me, World& world) {
    world.summon(new Sova());   // pozor: kdo ji uklidí? (RAII/leak mechanika)
}
```
- `update` se volá 4× za sekundu po dobu 15 s, každé volání má limit kroků.
- Učí třídy, dědičnost, `virtual`/`override` a správu paměti.

### 3.7 Příklady kouzel podle postupu
```cpp
// Region 1 – proměnné
void cast(Mage& me, World& world) {
    int sila = 5;
    me.shoot(Element::Fire, world.nearestEnemy()->pos() - me.pos(), sila);
}

// Region 2 – podmínky
void cast(Mage& me, World& world) {
    if (me.hp() < 30) { me.heal(20); return; }
    Enemy* e = world.nearestEnemy();
    me.shoot(e->weakness(), e->pos() - me.pos(), 8);
}

// Region 3 – cykly: kruhová salva
void cast(Mage& me, World& world) {
    for (int i = 0; i < 8; i++)
        me.shoot(Element::Ice, Vec2(1, 0).rotate(i * 45), 4);
}
```

---

## 3.8 Programovatelná postava (build hráče)

Hráč si **sám naprogramuje svoje statistiky**. Proměnné jsou doslova jeho postava.

### 3.8.1 Funkce build
```cpp
Stats build() {
    Stats s;
    s.hp = 6;        // body do HP
    s.speed = 2;     // body do rychlosti
    s.magic = 2;     // body do magie
    s.mana = 0;
    s.regen = 0;
    return s;
}
```
- Hodnoty jsou **body**, ne konečná čísla. Hra je přepočítá podle tabulky níže.
- `build()` se spouští: na začátku hry, při level-upu a u **Oltáře Sebe** (v každé vesnici). Jinde build měnit nejde, aby se nepřepínal uprostřed boje.
- Validace: součet ceny bodů ≤ dostupné body, žádná záporná hodnota, limit kroků 500. Při chybě editor ukáže, kolik bodů chybí nebo přebývá.
- Funkce je deterministická: smí číst jen `level()` a vlastní hodnoty, ne stav boje.

### 3.8.2 Body a ceny (klesající výnos)
- Start: **10 bodů**, každá úroveň **+3 body**.
- Cena bodu do stejné vlastnosti roste: body 1–5 stojí 1, body 6–10 stojí 2, body 11–15 stojí 3, 16+ stojí 4.
- Hráč tak raději rozdělí body, než aby všechno nasypal do jedné vlastnosti.

| Vlastnost | Základ | Za 1 bod | Strop |
|---|---|---|---|
| `hp` | 100 HP | +10 HP | 400 HP |
| `speed` | 3,0 m/s | +0,2 m/s | 6,0 m/s |
| `magic` | 0 | +1 magie | 30 |
| `mana` | 100 | +10 max. many | 300 |
| `regen` | 2 many/s | +0,5 many/s | 10 many/s |

### 3.8.3 Odemykání podle postupu (učí jazyk)
| Region | Co jde v `build()` použít |
|---|---|
| 1 | jen přiřazení konstant (proměnné) |
| 2 | `if/else`, např. `if (level() >= 5) s.magic += 2;` |
| 3 | cykly (např. rozdělení bodů rovnoměrně) |
| 4 | pomocné funkce z Knihovny + nová funkce `void onLevelUp(Stats& s, int newPoints)` – hráč naprogramuje, jak se body rozdělí automaticky |
| 7 | `class Build` s metodami, víc uložených buildů (tank / běžec / mág), přepínání u oltáře |

### 3.8.4 Archetypy (vzniknou přirozeně)
- **Tank:** hodně HP, pomalý, slabší kouzla.
- **Běžec:** rychlost a regenerace, uhýbá, hodně levných reflexních kouzel.
- **Mág:** vysoká magie, silné rituály a brnění, ale málo HP.
- Kodex obsahuje vzorové buildy jako příklady kódu.

---

## 3.9 Magie a vybavení
Statistika `magic` škáluje vybavení i kouzla:
- **Síla efektů** kouzel i vybavení: `násobek = 1 + 0,04 × magic` (magie 30 → ×2,2).
- **Řádky navíc ve vybavení:** +1 řádek za každých 6 magie (max. +5) ke stropu daného úrovní předmětu (PLAN §5.5.2).
- Strop snížení poškození u brnění (PLAN §5.5.2) **platí dál**. Magie ho nezvyšuje, aby nevzniklo nesmrtelné brnění.
- Brnění bez magie funguje, jen slabě. Úroveň předmětu = kolik toho jde naprogramovat, magie = jak silně to působí.

---

## 3.10 Typ kouzla podle struktury kódu (Reflex / Rituál / Prastaré)

Síla a cooldown kouzla závisí na tom, **jaké konstrukce C++ skutečně použije**. Hráč se učí, že složitější kód je silnější, ale něco stojí.

### 3.10.1 Typy
| Typ | Podmínka (zjištěno suchým během) | Násobek síly | Základní cooldown | Max. akcí v kouzle | Omezení |
|---|---|---|---|---|---|
| **Reflex** | bez cyklů a rekurze (jen výrazy, `if/else`, `switch`) | ×1,0 | 0,5 s | 3 | – |
| **Rituál** | cyklus, který proběhl **aspoň 2×** | ×1,6 | 3,0 s | 12 | sesílání trvá 0,4 s (hráč stojí) |
| **Velký rituál** | vnořené cykly (oba aspoň 2 iterace) | ×1,9 | 5,0 s | 20 | sesílání 0,8 s |
| **Prastaré kouzlo** | rekurze s hloubkou **aspoň 3** | ×2,5 | 12,0 s | 30 | max. 2 seslání za souboj, sesílání 1,2 s |

- Typ se určuje z **chování za běhu**, ne jen z textu. Cyklus, který proběhne jednou, nebo rekurze hloubky 1 se počítá jako nižší typ. Nejde to obejít prázdnou smyčkou.
- **Ochrana proti ručnímu rozbalení smyčky:** Reflex může obsahovat max. 3 akce (`shoot`, `heal`, ...). Pět `shoot()` za sebou tedy není povoleno, na to je potřeba cyklus → Rituál.
- Do cooldownu se přičítá i výkon: **+0,1 s za každých 100 kroků interpretu**. Efektivní kód = kratší cooldown.

### 3.10.2 Výpočet
```
síla_akce = power × násobek_typu × (1 + 0,04 × magic) × slabina_elementu
cooldown  = základ_typu + 0,1 × (kroky / 100)
mana      = viz 3.2 (beze změny)
```

### 3.10.3 Editor ukazuje živě
```
Typ: Rituál (cyklus, 8 iterací)  |  Síla ×1,6  |  Cooldown 3,4 s  |  Mana 22  |  Řádky 5/8
```
Po najetí myší na typ se ukáže vysvětlení, proč je kouzlo daného typu a co by ho změnilo.

### 3.10.4 Odemykání
- Reflex od Regionu 1 (bez `if`), s `if` od Regionu 2.
- Rituál od Regionu 3, Velký rituál po splnění vedlejšího questu v Regionu 3.
- Prastaré kouzlo od Regionu 4 (rekurze).
- Sloty grimoáru jsou typované: 2 reflexní, 1 rituální, 1 prastarý (počty rostou s úrovní hůlky). Hráč je tak nucen mít mix.

### 3.10.5 Vyvážení
- Všechna čísla z 3.8–3.10 jsou v `res://data/balance/*.json`, ne v kódu.
- Unit testy: klasifikace typu (správný typ pro ukázková kouzla, nejde obejít prázdnou smyčkou ani rozbalením), výpočet ceny bodů, stropy.
- Simulační test: tři vzorové buildy (tank, běžec, mág) musí porazit bosse Regionu 1–2 v rozumném čase. Žádný build nesmí být výrazně silnější než ostatní.

---

## 4. Osnova regionů (co se učí, jak, čím se zkouší)

| Region | Pojmy | Ukázkové questy | Odměna / schopnost | Boss (zkouška) |
|---|---|---|---|---|
| 1 Vesnice Proměnných | `int`, `double`, `bool`, výrazy, `return`, celočíselné dělení | spočítej cenu zboží, převod měn, oprav `int`/`double` chybu v receptu | první kouzlo, svitek `shoot` | **Strážce Typů**: kouzla zneužívají celočíselné dělení a přetečení |
| 2 Les Podmínek | `if/else`, `&&`, `||`, `!`, `switch` | rozcestník (vrať správnou cestu), stráž pustí jen správné heslo, předpověz výstup | slabiny elementů, léčení | **Dvouhlavý Vlk**: každá hlava má podmínku; obrácená logika |
| 3 Hory Opakování | `for`, `while`, `break`, `continue`, off-by-one | spočítej kameny v dole, oprav nekonečnou smyčku, postav most z N prken | salvy, štít, režim ladění | **Lavinový Golem**: smyčky s chybou o jedna |
| 4 Knihovna Funkcí | funkce, parametry, přetěžování, rekurze, `const` | mnich chce funkci pro katalog knih, rekurzivní věž (Hanoj), faktoriál | Knihovna, `distance` | **Archivář**: rekurzivní kouzla, hloubka rekurze |
| 5 Bažina Polí | pole, `vector`, `string`, indexy, range-for | runové zámky (řetězce), seřaď zásoby, najdi nejslabšího | práce se všemi nepřáteli, dash | **Hydra**: útočí polem hlav, indexy mimo rozsah |
| 6 Propast Ukazatelů | `&`, `*`, `nullptr`, `new/delete`, dangling | oprav most z ukazatelů, propoj páky, najdi únik paměti | teleport, značky cílů | **Stín Dangling**: kouzla s neplatnými ukazateli |
| 7 Citadela Tříd | `struct`, `class`, konstruktory, dědičnost, `virtual` | navrhni třídu Rytíř, oprav hierarchii zbraní | familiárové | **Rytíř Dědičnosti**: přepisování virtuálních metod |
| 8 Věž Šablon | šablony, lambdy, STL algoritmy | univerzální funkce `max<T>`, filtr cílů lambdou | univerzální kouzla, chytré cílení | **Generický Mág** |
| Finále Jádro | vše | kombinované výzvy | — | **Undefined Behavior**: mění pravidla za běhu |

Každý region má: 1 mistra (učí), 6–10 questů (procvičení), 1–2 puzzle ve světě, dungeon, bosse.

---

## 5. Region 1 – kompletní zadání (vzor pro ostatní)

| ID | Typ | Zadání | Testy (příklad) |
|---|---|---|---|
| r1_q01 | Doplň | Stařešina: `int zlataki = ____; return zlataki;` má vrátit 10 | → 10 |
| r1_q02 | Napiš | Obchodník: `int cena(int kusy, int zaKus)` | (3,5)→15, (0,9)→0 |
| r1_q03 | Napiš | Kovář: `int vetsi(int a, int b)` (první `if`, mistr ho ukáže) | viz 2.2 |
| r1_q04 | Oprav | Pekař: `double polovina(int x) { return x / 2; }` vrací 2 místo 2.5 | (5)→2.5 |
| r1_q05 | Předpověz | Co vypíše `int a = 7; a = a % 3; print(a);` | „1“ |
| r1_q06 | Puzzle | Studna: `bool otevri(int hloubka)` vrátí true jen pro hloubku 3 až 5 | (4)→true, (6)→false |
| r1_q07 | Boj | Ve tréninkové místnosti poraz 3 panáky jedním kouzlem do 3 řádků | výhra |
| r1_q08 | Hack | Učitel sešle cvičné kouzlo `s.damage = 10;`, změň ho, aby tě nezranilo | výsledek ≤ 0 |
| r1_boss | Boss | Strážce Typů – 3 hackovatelná kouzla (viz níže) | — |

**Hackovatelná kouzla Strážce Typů:**
```cpp
// 1) Dělení: poškození = 100 / stit; hráč má stit 3 → 33.
// Hráč změní typ na double nebo dělitele, aby poškození kleslo.
Spell tlak(Target& t) { Spell s; int stit = 3; s.damage = 100 / stit; /*[EDIT]*/ return s; }

// 2) Přetečení: hráč pochopí, že int má limit.
Spell obr(Target& t) { Spell s; int x = 2147483647; s.damage = x + 1; /*[EDIT: jen "+ 1"]*/ return s; }

// 3) bool: s.hit = (vzdalenost < 5) — hráč změní porovnání.
```

---

## 6. Napojení na technickou část
- `cpplite` musí mít: `TestRunner`, počítání příkazů z AST, detekci použitých prvků (`must_use`/`forbidden`), suchý běh pro odhad many, krokování pro režim ladění.
- GDScript systémy: `QuestSystem`, `HintSystem`, `CodexSystem`, `SpellSystem` (grimoár + Knihovna + cena + cooldown), `ScrollSystem` (odemčené API a feature flagy), `FamiliarSystem` (Region 7).
- Všechna zadání, testy, texty a ceny v datech (`res://data/`), ne v kódu. Unit test kontroluje, že každý quest má platné ID, prerekvizity a že **referenční řešení** (`solution` v JSON, jen pro testy, ne pro hráče) projde všemi jeho testy.
- Každý quest má v datech pole `solution` a CI ho ověří. Tak se zajistí, že žádný quest není neřešitelný.

## 7. Pořadí implementace
1. `TestRunner` + omezení + počítání příkazů v `cpplite` (s testy).
2. QuestSystem + UI výsledků testů + nápovědy + Kodex.
3. SpellSystem rozšíření: cena many, elementy, slabiny, svitky API, **typy kouzel Reflex/Rituál/Prastaré (3.10)**.
3b. **Programovatelná postava** (`build()`, body, Oltář Sebe, 3.8) a škálování vybavení magií (3.9).
4. Region 1 kompletně podle sekce 5 + playtest.
5. Region 2, pak Knihovna (R4), ukazatele (R6), familiárové (R7) postupně v M7/M8.
