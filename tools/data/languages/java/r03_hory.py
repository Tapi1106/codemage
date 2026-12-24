"""Hory: opakování, ukončovací podmínky a dvojice cyklů."""
from kit import code
from java._pisarna import cases, demo, exercise, field, hack, predict


def fill(lang):
    demo(lang, "r3_d1", "sage", ("Tři horské odrazy", "Three mountain echoes"),
         ("Orm klepne na každý zvon postupně. V cyklu `for (int i = 1; i <= 3; i++)` začíná `i` na 1, před každým úderem se ověří hranice a po úderu se `i` zvětší o jedna.",
          "Orm strikes each bell in turn. In `for (int i = 1; i <= 3; i++)`, i starts at 1, the bound is checked before each strike and i increases by one afterwards."),
         'for (int i = 1; i <= 3; i++) {\n    IO.println("zvon " + i);\n}', "zvon 1\nzvon 2\nzvon 3")

    predict(lang, "r3_q01", "miner", ("Tři výřezy v kolejnici", "Three notches in the rail"),
            ("Horník kreslí zářezy každý druhý krok, dokud je krok menší než sedm. Jaká čísla vypíše? Zápis i += 2 zvětší i o dva.",
             "The miner draws notches every second step while the step is less than seven. What numbers are printed? The expression i += 2 increases i by two."),
            'for (int i = 1; i < 7; i += 2) {\n    IO.println(i);\n}', "1\n3\n5",
            ("Před každým výpisem znovu zkontroluj hranici.", "Check the bound again before each printed line."))

    exercise(lang.blanks, "r3_q02", "shepherd", ("Sůl pro berany", "Salt for the rams"),
             ("Pastevkyně připraví na první den jednu odměrku soli, na druhý dvě a dál vždy o jednu víc. Doplň součet pro `dny` dní. Pro nula dní je součet 0.",
              "The shepherdess prepares one measure of salt for day one, two for day two and one more on each later day. Complete the total for `dny` days. The total for zero days is 0."),
             "int odmerky(int dny)", "int soucet = 0;\nfor (int den = 1; den <= dny; den++) {\n    soucet += ____;\n}\nreturn soucet;",
             "int soucet = 0;\nfor (int den = 1; den <= dny; den++) {\n    soucet += den;\n}\nreturn soucet;",
             [([3], 6), ([5], 15)], [([0], 0), ([1], 1)],
             ("Denní dávku určuje číslo dne, ne počet dní v plánu.", "Today's dose follows the day number, rather than the length of the plan."),
             scene=("Dny: {0}. Odměrek soli celkem: {result}.", "Days: {0}. Measures of salt in total: {result}.",
                    "Dávka se mění každý den.", "The dose changes every day."),
             similar=(("Přibývající otisky", "Increasing stamps"), "for (int i = 1; i <= 4; i++) { soucet += 2 * i; }",
                      ("V každém průchodu se přičte hodnota pro právě zpracované i.", "Each pass adds the value for the current i.")))

    exercise(lang.fix, "r3_q03", "builder", ("Poslední trám", "The last beam"),
             ("Stavitel razí značky na trámy očíslované od 1 do `tramy` včetně. Oprav cyklus, aby do součtu značek započítal i poslední trám. Bez trámů vrať 0.",
              "The builder stamps beams numbered 1 to `tramy` inclusive. Return the sum of the marks. Fix the loop so it includes the final beam. Return 0 when there are none."),
             "int soucetTramu(int tramy)", "int n = 0;\nfor (int i = 1; i < tramy; i++) {\n    n += i;\n}\nreturn n;",
             "int n = 0;\nfor (int i = 1; i <= tramy; i++) {\n    n += i;\n}\nreturn n;",
             [([4], 10), ([2], 3)], [([1], 1, "jediný trám"), ([0], 0)],
             ("Rozepiš si průchody cyklem zvlášť pro jeden trám.", "Write out the loop iterations for a single beam."))

    exercise(lang.fix, "r3_q04", "pass_guard", ("Sestup ve dvou krocích", "Two steps at a time"),
             ("Strážce sestoupí jedním skokem o dvě příčky. Pod sebou má `pricky` příček (nezáporný počet) a skáče, jen když zbývají aspoň dvě. Vrať počet skoků. Oprav chybnou změnu vzdálenosti.",
              "The pass guard descends two rungs in one jump. He has a non-negative `pricky` rungs and jumps only while at least two remain. Return the number of jumps. Fix the faulty distance update."),
             "int skoky(int pricky)", "int pocet = 0;\nwhile (pricky >= 2) {\n    pricky--;\n    pocet++;\n}\nreturn pocet;",
             "int pocet = 0;\nwhile (pricky >= 2) {\n    pricky -= 2;\n    pocet++;\n}\nreturn pocet;",
             [([6], 3), ([9], 4)], [([1], 0), ([2], 1)],
             ("Počítadlo skoků a počet příček se mění různě rychle.", "The jump count and the rung count change at different rates."))

    exercise(lang.write, "r3_q05", "miner", ("Lanová zkouška", "Testing rope lengths"),
             ("Horník má zkušební lano dlouhé jeden metr. Při každém kroku délku zdvojnásobí. Vrať počet zdvojnásobení, aby délka dosáhla alespoň `cil` metrů. Cíl je od 1 do 1000.",
              "The miner has a one-metre test rope. Each step doubles its length. Return the number of doublings needed to reach at least `cil` metres. The target is from 1 to 1000."),
             "int zkouskyLana(int cil)", "return 0;",
             "int lano = 1;\nint kroky = 0;\nwhile (lano < cil) {\n    lano *= 2;\n    kroky++;\n}\nreturn kroky;",
             [([8], 3), ([9], 4)], [([1], 0), ([2], 1)],
             ("Nevíš předem, kolik kroků bude potřeba. Znáš ale podmínku, kdy máš přestat.", "You do not know the number of steps in advance, but you know when to stop."),
             scene=("Cíl je {0} m. Lano se prodloužilo {result}krát.", "The target is {0} m. The rope was doubled {result} times.",
                    "Přesná délka už stačí.", "Reaching the exact length is enough."),
             similar=(("Přikládání závaží", "Adding weights"), "while (vaha < cil) { vaha += 3; kroky++; }",
                      ("Podmínka se ověří ještě před prvním krokem.", "The condition is checked even before the first step.")))

    lang.parsons("r3_q06", "shepherd", ("Otisky paznehtů", "Hoofprints in the snow"),
                 ("Pastevkyně zapisuje jen stopy na lichých značkách od 1 do `konec` včetně. Seřaď řádky metody, která vrátí jejich počet. Pro konec 0 vrať 0.",
                  "The shepherdess records prints only at odd markers from 1 through `konec`. Arrange the method that returns their count. When the end is 0, return 0."),
                 entry="lichych", lines=["int lichych(int konec) {", "    int pocet = 0;", "    for (int i = 1; i <= konec; i += 2) {",
                   "        pocet++;", "    }", "    return pocet;", "}"],
                 distractors=["    for (int i = 0; i <= konec; i += 2) {"],
                 tests=cases([([5], 3), ([8], 4)], [([0], 0), ([1], 1)]),
                 hints=[("První lichá značka je 1. Další je až o dvě místa dál.", "The first odd marker is 1. The next is two places further on.")])

    exercise(lang.modify, "r3_q07", "sage", ("Čtení kamenů", "Reading the stones"),
             ("Orm dostává krátký seznam značek v poli `znacky`. Zápis `for (int znak : znacky)` vezme postupně každou hodnotu. Změň součet všech značek na součet kladných. Bez kladné značky vrať 0.",
              "Orm receives a short array of marks, `znacky`. The loop `for (int znak : znacky)` takes each value in turn. Change the total of all marks to the total of positive marks. Return 0 when there are none."),
             "int kladneZnacky(int[] znacky)", "int soucet = 0;\nfor (int znak : znacky) {\n    soucet += znak;\n}\nreturn soucet;",
             "int soucet = 0;\nfor (int znak : znacky) {\n    if (znak > 0) {\n        soucet += znak;\n    }\n}\nreturn soucet;",
             [([[4, -2, 7]], 11), ([[-8, 2]], 2)], [([[]], 0, "bez značek"), ([[-4, 0]], 0)],
             ("Uvnitř cyklu máš právě jednu značku. Ostatní při rozhodování nepotřebuješ.", "Inside the loop you have one mark at a time. The others are irrelevant to that decision."),
             scene=("Orm čte {0} a hlásí kladný součet {result}.", "Orm reads {0} and reports a positive total of {result}.",
                    "Záporné značky mají být stranou.", "Negative marks should be ignored."),
             similar=(("Povolené zavěšení", "Allowed hanging weights"), "for (int vaha : vahy) { if (vaha <= 4) { soucet += vaha; } }",
                      ("Podmínka vybírá jednotlivé hodnoty, které přičteš.", "The condition selects individual values to add.")))

    predict(lang, "r3_q08", "builder", ("Dělené fošny", "Split planks"),
            ("Stavitel krátí fošnu na polovic v celých metrech, dokud měří přes dva metry. Jaké délky program postupně vypíše?",
             "The builder halves a plank in whole metres while it is over two metres long. What sequence of lengths is printed after cuts?"),
            "int fosna = 13;\nwhile (fosna > 2) {\n    fosna /= 2;\n    IO.println(fosna);\n}",
            "6\n3\n1", ("Výpis je až po každém dělení.", "The print happens after each division."))

    exercise(lang.write, "r3_q09", "builder", ("Dvojitý nýt", "A pair of rivets"),
             ("Stavitel zkouší rampu s `patra` patry. Na patře číslo 1 spojí jedno prkno, na patře 2 dvě a tak dál. Na každé prkno dá dva nýty. Vrať počet nýtů pro nezáporný počet pater.",
              "The builder tests a ramp with `patra` levels. On level 1 he joins one board, on level 2 he joins two and so on. Every board takes two rivets. Return the rivet count for a non-negative level count."),
             "int nytyRampy(int patra)", "return 0;",
             "int nyty = 0;\nfor (int patro = 1; patro <= patra; patro++) {\n    for (int prkno = 1; prkno <= patro; prkno++) {\n        nyty += 2;\n    }\n}\nreturn nyty;",
             [([3], 12), ([5], 30)], [([0], 0), ([1], 2)],
             ("Počet prken ve vnitřním cyklu určuje právě rozepsané patro.", "The current level determines the number of boards in the inner loop."))

    exercise(lang.fix, "r3_q10", "miner", ("Vozíky ve štolách", "Carts in the galleries"),
             ("Horník pošle do každé z `stoly` štol `voziky` vozíků. Oprav vnořené cykly, aby metoda spočítala všechna odeslání. Jeden z obou nezáporných počtů může být nula.",
              "The miner sends `voziky` carts into each of `stoly` galleries. Fix the nested loops so the method counts all departures. Either non-negative count can be zero."),
             "int odjezdy(int stoly, int voziky)",
             "int pocet = 0;\nfor (int s = 0; s < stoly; s++) {\n    for (int v = 0; v < stoly; v++) {\n        pocet++;\n    }\n}\nreturn pocet;",
             "int pocet = 0;\nfor (int s = 0; s < stoly; s++) {\n    for (int v = 0; v < voziky; v++) {\n        pocet++;\n    }\n}\nreturn pocet;",
             [([2, 5], 10), ([3, 1], 3)], [([3, 0], 0), ([0, 3], 0)],
             ("U každé nové štoly začínají vozíky zase od prvního.", "The carts start from the first one for each new gallery."))

    predict(lang, "r3_q11", "shepherd", ("První ztracený zvonec", "The first lost bell"),
            ("Pastevkyně kontroluje zvonce v pořadí štítků. Nula značí ztrátu. `break` ukončí aktuální cyklus. Které štítky program vypíše, než ho tento příkaz ukončí?",
             "The shepherdess checks bells in label order. Zero marks a missing bell. `break` exits the current loop. Which labels are printed before it does?"),
            "int[] stitky = {8, 4, 0, 6};\nfor (int stitek : stitky) {\n    if (stitek == 0) { break; }\n    IO.println(stitek);\n}", "8\n4",
            ("K příkazu výpisu se u nuly vůbec nedojde.", "The print instruction is never reached for zero."))

    exercise(lang.write, "r3_grand_ritual", "pass_guard", ("Zápis z průsmyku", "A record from the pass"),
             ("Strážce počítá vysoké strážní značky a končí u první záporné hodnoty, která ukončuje zápis. Vrať, kolik značek před touto zarážkou má hodnotu aspoň 6. Když zarážka chybí, projdi celé pole. Prázdný zápis má výsledek 0.",
              "The pass guard counts tall watch markers and stops at the first negative value, which ends the record. Return how many marks before that stop have a value of at least 6. If it is absent, consider the whole array. An empty record gives 0."),
             "int vysokeZnacky(int[] znacky)", "return 0;",
             "int pocet = 0;\nfor (int znak : znacky) {\n    if (znak < 0) { break; }\n    if (znak >= 6) { pocet++; }\n}\nreturn pocet;",
             [([[7, 6, 2, -1, 9]], 2), ([[5, 6, 0, 7]], 2), ([[-2, 8]], 0)], [([[]], 0), ([[6]], 1)],
             ("Zarážka není jen další nízká značka. Za ní už nic nečti.", "The stop mark does more than mark a low point. Read nothing after it."))

    hack(lang, "r3_q12", "miner", ("Ozvěna v prázdné štole", "Echo in an empty gallery"),
         ("Horník zkouší kouzlo, kterému každý úder kladiva přidá sílu. Uprav řádek [EDIT], aby výsledná střela neměla žádné poškození. Počet řádků zachovej.",
          "The miner tests a spell that adds damage for each hammer stroke. Edit [EDIT] so it ends without dealing damage. Keep the line count."),
         "ozvena", code("""
             Spell ozvena(Target hrac, Target hornik) {
                 int sila = 0;
                 for (int uder = 0; uder < 3; uder++) { // [EDIT]
                     sila += 2;
                 }
                 return new Spell(true, sila, Element.EARTH, hrac);
             }
         """), "for (int uder = 0; uder < 3; uder++) {", "for (int uder = 0; uder < 0; uder++) {",
         ("Pokud hranice neplatí už na začátku, tělo cyklu se neprovede.", "If the bound fails at the start, the loop body never runs."))

    field(lang, 3, ("Sečti čísla od 1 do `konec` včetně. Konec není záporný.", "Sum the numbers from 1 through `konec`, which is not negative."),
          "int kSoucet(int konec)", "int s = 0;\nfor (int i = 1; i < konec; i++) { s += i; }\nreturn s;",
          "int s = 0;\nfor (int i = 1; i <= konec; i++) { s += i; }\nreturn s;", [([4], 10), ([1], 1)], [([0], 0)])
    field(lang, 3, ("Vrať počet celých odměrek po čtyřech jednotkách z nezáporné zásoby.", "Count full measures of four units from a non-negative stock."),
          "int krat(int zasoba)", "int n = 0;\nwhile (zasoba > 4) { zasoba -= 4; n++; }\nreturn n;",
          "int n = 0;\nwhile (zasoba >= 4) { zasoba -= 4; n++; }\nreturn n;", [([8], 2), ([10], 2)], [([3], 0), ([4], 1)])
    field(lang, 3, ("Sečti pouze záporné značky v poli.", "Sum only negative marks in the array."),
          "int zaporne(int[] znacky)", "int s = 0;\nfor (int x : znacky) { if (x > 0) { s += x; } }\nreturn s;",
          "int s = 0;\nfor (int x : znacky) { if (x < 0) { s += x; } }\nreturn s;", [([[-1, 7]], -1), ([[-3, -2]], -5)], [([[]], 0)])
    field(lang, 3, ("Vrať, jestli je v poli nula. Pro pole bez nuly i pro prázdné pole vrať `false`.", "Find zero in the array. If it is absent, return false, including for an empty array."),
          "boolean maNulu(int[] znacky)", "for (int x : znacky) { if (x == 0) { break; } }\nreturn false;",
          "for (int x : znacky) { if (x == 0) { return true; } }\nreturn false;", [([[4, 0]], True), ([[8, 1]], False)], [([[]], False)])
    field(lang, 3, ("Spočítej sudá čísla od 2 do `konec` včetně. Konec není záporný.", "Count the even numbers from 2 through `konec`, which is not negative."),
          "int sudych(int konec)", "int n = 0;\nfor (int i = 2; i <= konec; i++) { n++; }\nreturn n;",
          "int n = 0;\nfor (int i = 2; i <= konec; i += 2) { n++; }\nreturn n;", [([7], 3), ([8], 4)], [([1], 0)])
