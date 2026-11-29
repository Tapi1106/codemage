# CodeMage – začátek hry a výuka programování pro úplné začátečníky

> Doplněk k PLAN.md a DESIGN_QUESTS_SPELLS.md. Popisuje, **jak se hráč, který nikdy neprogramoval, naučí programovat**: prolog (první hodina hry), výukové principy, pomůcky v editoru a jak hra pozná, že hráč látku umí.
> Kde se liší od předchozích dokumentů, platí tento.

---

## 1. Pro koho a jaký je cíl

- Hráč **nikdy neprogramoval**, neví, co je proměnná, středník ani funkce. Může mu být 12 i 40 let.
- **Cíl: po dohrání hráč ovládá C++ prakticky** – zvládne samostatně napsat, přeložit, odladit a strukturovat skutečný program v moderním C++ (C++17/20) na úrovni juniorního programátora. Celá osnova je v §14.
- Hra má proto dvě dějství:
  - **1. dějství (Regiony 1–8 + Jádro):** základy až OOP a šablony v herním interpretu.
  - **2. dějství „Za Branou“:** moderní C++ se **skutečným kompilátorem**, více souborů, STL, paměť, chyby, nástroje a vlastní projekty.

## 2. Výukové principy (platí pro celou hru)

1. **Nikdy neukazuj kód, kterému hráč nemůže porozumět.** Co ještě nezná, je skryté nebo zamčené a šedé s popiskem „naučíš se později“.
2. **Jeden nový pojem najednou.** Nový pojem přijde až poté, co hráč ten předchozí použil aspoň 3×.
3. **Nejdřív dělej, pak čti.** Do 30 sekund od představení pojmu ho hráč sám zkouší. Vysvětlující text má max. 3 věty na obrazovku.
4. **Postup PRIMM u každého pojmu:**
   - **P**redict – předpověz, co kód udělá,
   - **R**un – spusť ho a podívej se,
   - **I**nvestigate – prozkoumej (najetí myší, hodnoty proměnných),
   - **M**odify – uprav existující kód,
   - **M**ake – napiš vlastní.
5. **Okamžitá zpětná vazba:** každá změna kódu je vidět ve hře hned (větší koule, jiná barva, víc střel).
6. **Chyba je normální a bezpečná.** Hráč dělá chyby záměrně už v prologu, aby viděl, že se nic nestane. Za neúspěšný pokus není trest.
7. **Vizuální metafory:** proměnná = označená krabička s hodnotou, funkce = svitek s recepturou, cyklus = kruh run, pole = police s očíslovanými přihrádkami, ukazatel = šipka / kouzelná nit k objektu.
8. **Opakování:** staré pojmy se pravidelně vracejí v nových questech, aby se nezapomněly.
9. **Klíčová slova C++ zůstávají anglicky**, vysvětlení je česky. Každé klíčové slovo má v editoru tooltip s českým významem (`int` = celé číslo).

---

## 3. Prolog – první hodina hry krok za krokem

Příběh: v tomto světě je magie zapsaná v **Jazyce Stvoření** (C++). Hráč je učeň, kterého si vezme k sobě **mistryně Ada**, stará čarodějka z Vesnice Proměnných. Prolog se odehrává u její věže na kraji vesnice.

| # | Scéna | Co se hráč naučí | Co dělá | Hotovo když |
|---|---|---|---|---|
| 0 | Probuzení ve věži | ovládání | chodí, mluví s Adou | došel ke dveřím |
| 1 | První svitek | kód existuje a kouzlo je text | dostane hotové kouzlo `me.shoot(Element::Fire, smer, 3);`, sesílá ho klávesou 1 na terč | zasáhl terč |
| 2 | „Co když změníš číslo?“ | čísla mění chování | v editoru jde upravit **jen** číslo 3, ostatní je zamčené. Změní na 10, koule je větší | sešle kouzlo se silou ≥ 8 |
| 3 | Jiný element | slova mají význam, nabídka doplňování | změní `Fire` na `Ice` z nabídky | sešle ledovou kouli |
| 4 | První chyba (záměrná) | chyby jsou normální, co je středník | Ada ho požádá smazat `;`, editor ukáže přátelskou chybu, hráč ji opraví | kód zase funguje |
| 5 | Předpověz | čtení kódu | Ada ukáže 2 kouzla a hráč hádá, které bude silnější | odpověděl (správně i špatně je OK, vysvětlí se) |
| 6 | Krabičky (proměnné) | `int sila = 5;` | v alchymistově dílně jsou krabičky se štítky. V editoru vidí panel proměnných: krabička `sila` s hodnotou 5. Změní hodnotu, krabička se změní | použil proměnnou v `shoot` |
| 7 | První vlastní řádek | psaní od nuly | napíše sám řádek `me.shoot(...)` s pomocí doplňování | kód se zkompiloval |
| 8 | Skládačka | struktura funkce | dostane rozházené řádky funkce `cast` a seřadí je myší (Parsons problém) | funkce funguje |
| 9 | První boj | použití v praxi | 3 slizové u potoka, používá svoje kouzlo | vyhrál |
| 10 | První hack (bez stresu) | čtení cizího kódu | Ada sešle pomalé cvičné kouzlo, čas se zastaví úplně (bez limitu), jde upravit jen `s.damage = 10;` | kouzlo ho nezranilo |
| 11 | Postava | `build()` | u Oltáře Sebe rozdělí prvních 10 bodů. Jen přiřazení čísel, s živou ukázkou statistik | uložil build |
| 12 | Odchod do vesnice | — | Ada mu dá grimoár a první quest od stařešiny | začíná Region 1 |

- Délka prologu: **30–45 minut**. Žádný krok nesmí trvat déle než 5 minut. Když hráč uvízne (90 s bez pokroku), Ada sama nabídne pomoc.
- Prolog jde přeskočit (pro hráče, kteří programovat umí): „Už znám základy“ → krátký test 3 otázek → rovnou do vesnice s odemčeným obsahem prologu.

---

## 4. Žebřík obtížnosti u každého pojmu

Každý nový pojem (např. `if`) projde v regionu těmito kroky, v tomto pořadí:

1. **Ukázka** – mistr ukáže hotový kód a hráč ho spustí (Run).
2. **Předpověz** – co tento kód udělá? (Predict, výběr ze 3 možností)
3. **Uprav** – změň podmínku / hodnotu tak, aby se stalo X (Modify).
4. **Doplň** – doplň chybějící část `if (____)` (fill-in).
5. **Seřaď** – seřaď rozházené řádky (Parsons).
6. **Oprav** – najdi chybu v kódu (bug fix).
7. **Napiš** – napiš funkci od nuly podle zadání (Make).
8. **Použij** – použij pojem v boji / kouzlech / vybavení.
9. **Zkouška** – boss regionu.

Typ questu **Seřaď (Parsons)** se přidává k typům v DESIGN_QUESTS_SPELLS.md §2.1: rozházené řádky (případně i s 1–2 falešnými řádky navíc), hráč je přetahuje myší. Ověření stejně jako u ostatních (testy).

---

## 5. Pomůcky v editoru pro začátečníky

| Pomůcka | Popis |
|---|---|
| **Tooltip na každém slově** | najetí myší na `int`, `if`, `return`, `;`, `{` → krátké české vysvětlení + odkaz do Kodexu |
| **Panel proměnných** | po spuštění ukáže krabičky se jmény a hodnotami (u cyklu hodnoty v každém kroku) |
| **Tlačítko „Vysvětli řádek“** | česky popíše, co dělá vybraný řádek (generované z AST šablonou, ne AI) |
| **Paleta dílků** | kliknutím vloží kostru `if`, `for`, funkce... s prázdnými místy k vyplnění |
| **Doplňování** | nabídka API, proměnných a klíčových slov s popisem |
| **Zvýraznění změn** | při úpravě cizího kódu (hack, oprava) ukáže, co hráč změnil |
| **Přátelské chyby** | každá chyba: kde, co je špatně česky, jak to opravit, odkaz do Kodexu |
| **Detekce častých chyb** | `=` místo `==`, chybějící `return`, celočíselné dělení, off-by-one, chybějící `{}`, středník za `if(...)` → cílená vysvětlení |
| **Krokování** | (od Regionu 3) spouští kód řádek po řádku s panelem proměnných |
| **Historie pokusů** | vrácení na předchozí verzi kódu |

---

## 6. Obtížnost a pomoc

| Režim | Hackování bosse | Nápovědy | Ostatní |
|---|---|---|---|
| **Učeň** (doporučený pro začátečníky) | čas se zastaví úplně, bez limitu | 1. a 2. úroveň zdarma | Ada nabídne pomoc po 90 s bez pokroku |
| **Kouzelník** | časový limit podle PLAN | podle DESIGN §2.5 | standard |
| **Arcimág** | kratší limit, méně Hack Points | jen 1. úroveň | skryté testy bez nápovědy |

- Režim jde změnit kdykoli v nastavení.
- **Adaptivní pomoc:** když hráč 3× neprojde stejným testem, hra mu sama nabídne nápovědu 1. úrovně. Po 5× nabídne „ukázkový podobný příklad“ (jiná úloha, stejný princip).

---

## 7. Jak hra pozná, že hráč látku umí

- **Strom Znalostí:** obrazovka se všemi pojmy C++ jako uzly. Uzel má 3 stavy: neznámý → seznámen (prošel ukázkou) → zvládnutý (aspoň 3 questy s tímto pojmem bez nápovědy 3. úrovně).
- Boss regionu jde vyzvat, až jsou hlavní pojmy regionu zvládnuté. Hra hráče nepustí na zkoušku nepřipraveného.
- **Opakování:** na **nástěnce ve vesnici** jsou krátké „denní výzvy“, které míchají starší pojmy. Hra preferuje pojmy, které hráč dlouho nepoužil nebo v nich chyboval.
- Data o pokroku (které pojmy, kolik pokusů, jaké chyby) se ukládají jen lokálně v savu a slouží k přizpůsobení nápověd a výzev.

---

## 8. Most do skutečného C++

- Po každém regionu má Kodex sekci **„Ve skutečném světě“**: jak stejnou věc napsat v normálním C++ programu (`#include`, `main`, `std::cout`), co je herní API a co skutečné C++.
- V Regionu 4 přijde vedlejší quest **„Kouzlo bez magie“**: hráč napíše první program s `main()` a `std::cout`, který interpret spustí v „terminálové“ konzoli.
- Funkce **Export grimoáru:** kouzla a Knihovna jdou exportovat jako `.cpp` soubor s komentáři, co je herní API.
- Po finále: návod (v Kodexu) jak si nainstalovat kompilátor (g++ / Visual Studio) a spustit první program mimo hru, plus 5 navazujících cvičení.
- Interpret musí být v naučených věcech **věrný skutečnému C++** (žádné výmysly, které by v opravdovém C++ fungovaly jinak). Kde se hra od C++ záměrně liší (herní API, zjednodušení), musí to být v Kodexu jasně řečeno.

---

## 9. Tempo
- Nový pojem zhruba každých **15–20 minut** hraní.
- Mezi pojmy je vždy něco čistě herního (průzkum, boj, příběh, loot), aby hra nebyla jen škola.
- Jeden region ~2–3 hodiny, celá hra ~20–25 hodin.

---

## 10. Přístupnost textu a editoru
- Nastavitelná velikost písma editoru i dialogů.
- Volitelný font přátelský k dyslexii.
- Barvy zvýraznění syntaxe bezpečné pro barvoslepé (+ volba kontrastního tématu).
- Rychlost textu dialogů nastavitelná, možnost dialog přetočit.

---

## 11. Implementace
- `TutorialSystem` (autoload): skriptované kroky prologu z dat (`res://data/tutorial/prologue.json`): spouštěče, podmínky dokončení, zamčené oblasti editoru, zvýraznění UI prvků, repliky Ady.
- Editor: zamykání rozsahů (už existuje u hackování), paleta dílků, tooltipy z `res://data/codex/tokens.json`, panel proměnných (interpret vrací záznam hodnot proměnných v čase), „Vysvětli řádek“ (šablony podle typu AST uzlu), detektor častých chyb (pravidla nad AST + běhovými chybami).
- Nový typ questu `parsons`.
- `KnowledgeSystem`: Strom Znalostí, stav pojmů, výběr opakovacích výzev.
- Režimy obtížnosti v `res://data/balance/difficulty.json`.
- Testy: celý prolog jde projít automatizovaně (skriptovaný hráč), každý krok má referenční řešení.

## 12. Ověření s lidmi (důležité)
- Prolog a Region 1 otestovat aspoň se **3–5 lidmi, kteří nikdy neprogramovali**. Sledovat, kde se zaseknou, ale neradit jim.
- Volitelný lokální log (ne odesílaný nikam) pro playtest: čas na každém kroku, počet pokusů, chyby. Pomůže najít místa, kde hra moc rychle zrychluje.

## 14. Kompletní osnova – aby hráč na konci C++ opravdu ovládal

### 14.1 Proč dvě dějství
Herní interpret nemůže (a nemá) umět celé C++. V 1. dějství učí základy bezpečně a s herní zpětnou vazbou. Ve 2. dějství hráč přejde na **skutečný kompilátor** a skutečné nástroje, protože právě tohle (překlad, linkování, chybové hlášky kompilátoru, debugger, více souborů) je potřeba k opravdovému ovládání C++.

### 14.2 1. dějství – herní interpret (rozšířená osnova Regionů 1–8)
Doplnit do osnovy v DESIGN_QUESTS_SPELLS.md §4 tyto pojmy, které tam chybí:
| Region | Doplnit |
|---|---|
| 1 | `char`, `const`, operátory `+= ++ %`, převody typů (`static_cast`), `auto` |
| 2 | `enum class` (elementy!), vnořené podmínky, logické zkratové vyhodnocení |
| 3 | `do-while`, vnořené cykly, typické algoritmy (součet, maximum, počítání) |
| 4 | předávání hodnotou vs. referencí (`const&`), výchozí parametry, přetěžování, rozsah platnosti (scope), `namespace` |
| 5 | `std::array`, `std::vector` metody (`push_back`, `size`, `erase`), `std::string` metody, iterátory (`begin/end`), 2D pole |
| 6 | ukazatelová aritmetika (jen základ), `nullptr`, životnost objektů, RAII, **`std::unique_ptr`** a **`std::shared_ptr`** jako správné řešení úniků paměti |
| 7 | konstruktory/destruktory, inicializační seznam, zapouzdření, dědičnost, `virtual`, `override`, abstraktní třídy, **pravidlo 0/3/5**, přetěžování operátorů |
| 8 | šablony funkcí i tříd, lambdy se zachytáváním, `std::map`, `std::set`, `std::unordered_map`, `<algorithm>` (`sort`, `find_if`, `transform`, `accumulate`), `std::optional` |
| Jádro | výjimky (`try/catch/throw`), nedefinované chování (přehled), shrnutí všeho |

### 14.3 2. dějství „Za Branou“ – skutečný kompilátor
**Technicky:**
- Hra použije **kompilátor nainstalovaný v počítači hráče**: Linux `g++`/`clang++`, Windows MSVC (`cl`) nebo MinGW `g++`. Na začátku dějství hráče **provede instalací** (quest „Kovárna Překladače“) a sama ověří, že kompilátor funguje.
- Kód hráče se uloží do projektu v `user://projects/<quest>/`, přeloží se s `-std=c++20 -Wall -Wextra` (MSVC: `/std:c++20 /W4`), spustí s časovým limitem a omezeným výstupem a výstup se porovná s testy (stdin → očekávaný stdout, návratový kód).
- Chybové hlášky skutečného kompilátoru se zobrazí **v originále** a vedle nich **české vysvětlení** nejčastějších chyb (parser hlášek g++/clang/MSVC s pravidly). Hráč se tak naučí číst opravdové chyby.
- Projekty jsou normální složky se soubory, které jde otevřít i v jiném editoru (VS Code). Ve hře je vestavěný editor více souborů.
- Bezpečnost: spouští se jen kód, který hráč sám napsal, na jeho počítači, s časovým limitem. Hra o tom hráče jasně informuje.

**Regiony 2. dějství:**
| Region | Téma | Herní obsah | Zkouška |
|---|---|---|---|
| 9 Brána Překladače | `main`, `#include`, `std::cout`/`std::cin`, překlad a spuštění, chyby kompilátoru vs. linkeru | hráč „přenese“ svoje kouzla z grimoáru do opravdového programu | program, který načte vstup a spočítá výsledek |
| 10 Město Hlaviček | více souborů, `.h/.cpp`, include guards / `#pragma once`, deklarace vs. definice, linkování, `namespace` | město, kde každá čtvrť je jeden soubor | projekt ze 3 souborů |
| 11 Sklady STL | kontejnery, iterátory, algoritmy, složitost (Big-O v praxi), výběr vhodného kontejneru | správa skladu, obchodu, žebříčků | výkonový test (musí proběhnout pod časový limit) |
| 12 Kovárna Paměti | RAII, smart pointery, **move sémantika**, kopírování vs. přesun, `std::move`, reference na rvalue | kovář přetavuje předměty (přesun ≠ kopie) | program bez úniků (kontrola přes sanitizer, pokud je dostupný) |
| 13 Soud Výjimek | výjimky, chybové stavy, `std::optional`/`std::expected` (C++23, jen zmínka), `noexcept` | soudní spory, validace vstupů | robustní program, který nespadne na špatný vstup |
| 14 Dílna Nástrojů | **debugger** (gdb/lldb/VS), čtení výpisů, **CMake**, kompilační flagy, warningy, **unit testy** | dílna, kde se opravují rozbité stroje (připravené bugy) | najít 3 bugy debuggerem, projekt s CMake a testy |
| 15 Akademie Moderního C++ | `constexpr`, `auto`, structured bindings, range-for, `std::string_view`, `std::span`, ranges (základ), `enum class`, lambdy pokročile | akademie mágů | refaktor starého kódu na moderní C++ |
| Finále 2 | **Mistrovské dílo** | hráč samostatně vytvoří vlastní projekt podle zadání (např. konzolová hra, správce inventáře, textová adventura) s více soubory, třídami, STL, smart pointery, testy a CMake | projekt projde sadou testů a kontrolou kvality |

### 14.4 Co znamená „ovládá C++“ – závěrečná kontrola
Na konci hry hráč samostatně (bez nápověd 3. úrovně):
1. založí projekt s CMake, rozdělí kód do více souborů, přeloží ho a spustí,
2. použije vhodné kontejnery a algoritmy STL,
3. navrhne třídy s dědičností a polymorfismem,
4. spravuje paměť přes RAII a smart pointery, ví, kdy kopírovat a kdy přesouvat,
5. ošetří chyby výjimkami nebo `optional`,
6. přečte chybu kompilátoru a opraví ji, najde bug debuggerem,
7. napíše unit testy ke svému kódu,
8. pozná nedefinované chování a ví, jak se mu vyhnout.

Strom Znalostí (§7) obsahuje všechny tyto pojmy. Závěrečný titul **„Arcimág C++“** dostane hráč, až má celý strom zvládnutý.

### 14.5 Po dohrání
- **Režim Mistra:** generované výzvy (algoritmické úlohy) s žebříčkem, lokálně.
- **Kodex jako příručka:** zůstává dostupný, s odkazy na cppreference.com.
- Doporučená další cesta (v Kodexu): co se učit dál (vlákna, síťování, herní enginy, Qt), bez nutnosti hry.

### 14.6 Dopad na plán
- 2. dějství je velká samostatná část. Do PLAN.md přidat milníky **M10 (infrastruktura skutečného kompilátoru + Region 9)**, **M11 (Regiony 10–12)**, **M12 (Regiony 13–15 + Finále 2)**.
- Interpret 1. dějství rozšířit o pojmy z §14.2 (v rámci M7).
- Testovat 2. dějství na Linuxu (g++, clang++) i Windows (MSVC, MinGW).

## 13. Pořadí implementace
1. Pomůcky v editoru (tooltipy, panel proměnných, přátelské chyby + detekce častých chyb, paleta dílků).
2. TutorialSystem + prolog (kroky 0–12).
3. Typ questu Parsons, žebřík obtížnosti pro pojmy Regionu 1 (přepracovat questy r1 podle §4).
4. Režimy obtížnosti + adaptivní pomoc.
5. Strom Znalostí + nástěnka s opakováním.
6. Kodex „Ve skutečném světě“ + export grimoáru.
