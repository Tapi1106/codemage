"""C, oblast 1: Vesnice Proměnných. Celá čísla, double, char, dělení, zbytek a printf."""
from kit import code, hide, show


def fill(c):
    c.write("r1_q01", "elder", ("Kolik zbylo v pokladnici", "What is left in the treasury"),
        ("V pokladnici leží 40 zlaťáků a oprava brány stojí 28. Ve funkci zbytek už mají obě částky své proměnné. Vrať, kolik peněz v pokladnici zbude.",
         "The treasury holds 40 coins and the gate repair costs 28. Both amounts already have variables in zbytek. Return how many coins are left."),
        entry="zbytek",
        starter=code("""
            int zbytek(void) {
                int zlataky = 40;
                int oprava = 28;
                return 0;
            }
        """),
        solution=code("""
            int zbytek(void) {
                int zlataky = 40;
                int oprava = 28;
                return zlataky - oprava;
            }
        """),
        tests=[show([], 12), show([], 12, "podruhé stejně"), hide([], 12)],
        hints=[("Obě čísla už mají jméno. Místo nuly vrať výpočet z těch jmen.",
                "Both numbers already have names. Return a calculation with those names instead of zero."),
               ("Proměnná je krabička s číslem. Ve výpočtu stačí napsat její jméno.",
                "A variable is a box holding a number. In a calculation you just write its name.")],
        scene=("Stařešina zavře pokladnici: zůstalo v ní {result} zlaťáků.", "The elder closes the treasury: {result} coins remain.",
               "Stařešina počítá… {result}? To přece nemůže být všechno.", "The elder counts… {result}? That can't be right."),
        similar=(("Jablka v sadu", "Apples in the orchard"), "int jablka(void) {\n    int strom = 9;\n    int snedeno = 4;\n    return strom - snedeno;\n}",
                 ("Dvě pojmenovaná čísla a za return jejich rozdíl.", "Two named numbers and their difference after return.")))

    c.demo("r1_e1", "teacher", ("Ukázka: dvě dělení", "Demo: two divisions"),
        ("Spusť program a porovnej výsledky. Dvě celá čísla dají celé číslo, zlomek se zahodí. Zbytek ukáže %. S číslem 2.0 už vyjde i zlomek.",
         "Run the program and compare the results. Two whole numbers give a whole number and the fraction is dropped. % shows the remainder. With 2.0 you get the fraction too."),
        code("""
            #include <stdio.h>

            int main(void) {
                printf("%d\\n", 7 / 2);
                printf("%d\\n", 7 % 2);
                printf("%.1f\\n", 7 / 2.0);
                return 0;
            }
        """))

    c.predict("r1_e2", "teacher", ("Předpověz: kotlíky a naběračky", "Predict: cauldrons and ladles"),
        ("Učitel rozlévá 17 naběraček lektvaru do kotlíků po pěti. Co program vypíše?",
         "The teacher pours 17 ladles of potion into cauldrons of five. What does the program print?"),
        code("""
            #include <stdio.h>

            int main(void) {
                int naberacky = 17;
                printf("%d\\n", naberacky / 5);
                printf("%d\\n", naberacky % 5);
                return 0;
            }
        """), "3\n2",
        hints=[("Kolik celých pětic se vejde do 17 a kolik naběraček zbude?", "How many whole fives fit into 17, and how many ladles are left over?")])

    c.modify("r1_e3", "teacher", ("Uprav: cesta tam i zpátky", "Modify: there and back"),
        ("Funkce počítá minuty na cestu ke studni. Uprav ji, aby vrátila minuty na cestu tam i zpátky a k tomu 5 minut na nabrání vody.",
         "The function computes the minutes to reach the well. Change it to return the minutes there and back, plus 5 minutes to draw the water."),
        entry="cesta",
        starter=code("""
            int cesta(int tam) {
                return tam;
            }
        """),
        solution=code("""
            int cesta(int tam) {
                return tam * 2 + 5;
            }
        """),
        tests=[show([10], 25), show([3], 11), hide([0], 5, "studna u nohou")],
        hints=[("Cesta tam trvá stejně dlouho jako zpátky.", "The way back takes as long as the way there."),
               ("Násobení má přednost před sčítáním, závorky tu nepotřebuješ.", "Multiplication goes before addition, no parentheses are needed here.")])

    c.blanks("r1_e4", "villager", ("Doplň: vejce do krabiček", "Fill in: eggs into boxes"),
        ("Do krabičky se vejde 6 vajec. Vrať, kolik vajec zbude, když naplníš co nejvíc celých krabiček. Doplň znaménko.",
         "A box holds 6 eggs. Return how many eggs are left after filling as many whole boxes as you can. Fill in the operator."),
        entry="zbyla",
        starter=code("""
            int zbyla(int vejce) {
                return vejce ____ 6;
            }
        """),
        solution=code("""
            int zbyla(int vejce) {
                return vejce % 6;
            }
        """),
        tests=[show([14], 2), show([12], 0), hide([5], 5, "ani jedna krabička"), hide([0], 0, "žádná vejce")],
        hints=[("Nehledáš počet krabiček, ale to, co se do nich nevešlo.", "You are not after the number of boxes but what did not fit."),
               ("Znak % dá zbytek po celočíselném dělení.", "The % sign gives the remainder of whole-number division.")])

    c.parsons("r1_e5", "teacher", ("Seřaď: vážení bylin", "Put in order: weighing herbs"),
        ("Miska váží 30 gramů. Z celkové hmotnosti misky s bylinami urči, kolik gramů připadne na jednu ze dvou stejných porcí bylin. Počítají se celé gramy. Seřaď řádky, dva jsou navíc.",
         "The bowl weighs 30 grams. Given the total weight of the bowl and herbs, work out the weight of one of two equal portions of herbs in whole grams. Put the lines in order. Two are spare."),
        entry="porce",
        lines=["int porce(int vaha) {", "    int miska = 30;", "    int byliny = vaha - miska;", "    return byliny / 2;", "}"],
        distractors=["    return vaha / 2;", "    int byliny = miska - vaha;"],
        tests=[show([130], 50), show([50], 10), hide([30], 0, "prázdná miska")],
        hints=[("Nejdřív pojmenuj misku, teprve pak ji můžeš odečíst.", "Name the bowl first, only then can you subtract it.")])

    c.write("r1_q02", "baker", ("Housky pro celou ves", "Rolls for the whole village"),
        ("Pekař bere dva údaje: počet rodin (rodiny) a počet housek pro každou rodinu (kazda). Vrať, kolik housek musí upéct, když si jednu upeče na ochutnání, i kdyby nikdo nepřišel.",
         "The baker takes two numbers: the number of families (rodiny) and the rolls per family (kazda). Return the total to bake, including one to taste even if nobody comes."),
        entry="upect",
        starter=code("""
            int upect(int rodiny, int kazda) {
                // kolik housek celkem?
                return 0;
            }
        """),
        solution=code("""
            int upect(int rodiny, int kazda) {
                return rodiny * kazda + 1;
            }
        """),
        tests=[show([4, 3], 13), show([1, 6], 7), hide([0, 5], 1, "nikdo doma"), hide([20, 2], 41)],
        hints=[("Spočítej housky pro rodiny a přidej tu na ochutnání.", "Count the rolls for the families and add the one to taste."),
               ("rodiny a kazda jsou parametry: hodnoty, se kterými funkci někdo zavolal.", "rodiny and kazda are parameters: the values somebody called the function with.")],
        scene=("Pekař upeče {result} housek pro {0} rodiny.", "The baker bakes {result} rolls for {0} families.",
               "Pekař vytáhne z pece {result} housek a kroutí hlavou.", "The baker pulls {result} rolls from the oven and shakes his head."),
        similar=(("Svíčky do lustrů", "Candles for chandeliers"), "int svicky(int lustry, int ramena) {\n    return lustry * ramena + 2;\n}",
                 ("Součin dvou parametrů a k němu pevný kus navíc.", "The product of two parameters plus a fixed extra.")))

    c.write("r1_q03", "smith", ("Plot kolem kovárny", "A fence around the forge"),
        ("Kovář chce oplotit obdélníkový dvůr. Dostane délku a šířku v metrech. Vrať, kolik metrů plotu potřebuje, když dva metry obvodu zabere branka.",
         "The smith wants to fence a rectangular yard. Given its length and width in metres, return the length of fence needed, leaving two metres of the perimeter for the gate."),
        entry="plot",
        starter=code("""
            int plot(int delka, int sirka) {
                return 0;
            }
        """),
        solution=code("""
            int plot(int delka, int sirka) {
                return 2 * (delka + sirka) - 2;
            }
        """),
        tests=[show([10, 6], 30), show([4, 4], 14), hide([1, 1], 2, "nejmenší dvůr"), hide([25, 8], 64)],
        hints=[("Obdélník má dvě dlouhé a dvě krátké strany.", "A rectangle has two long sides and two short ones."),
               ("Závorky určí, co se sečte dřív, než se násobí.", "Parentheses decide what gets added before it is multiplied.")],
        scene=("Kovář postaví {result} metrů plotu a pes zůstane na dvoře.", "The smith builds {result} metres of fence and the dog stays in.",
               "Plot měří {result} metrů a pes utekl do polí.", "The fence is {result} metres long and the dog ran off into the fields."))

    c.fix("r1_q04", "merchant", ("Oprav: cena půlky sýra", "Fix: the price of half a cheese"),
        ("Obchodník prodává půlky bochníků sýra. Funkce má vrátit přesnou polovinu ceny i s haléři, ale u lichých cen o půl zlaťáku šidí. Najdi proč.",
         "The merchant sells half wheels of cheese. The function should return the exact half of the price, but it cheats by half a coin on odd prices. Find out why."),
        entry="pulka",
        starter=code("""
            double pulka(int cena) {
                return cena / 2;
            }
        """),
        solution=code("""
            double pulka(int cena) {
                return cena / 2.0;
            }
        """),
        tests=[show([5], 2.5), show([8], 4), hide([1], 0.5, "nejmenší cena"), hide([0], 0, "zadarmo")],
        hints=[("Podívej se na typy: cena je int a 2 taky.", "Look at the types: cena is an int and so is 2."),
               ("Celé číslo děleno celým číslem je v C celé číslo. Zlomek zmizí dřív, než se výsledek vrátí jako double.",
                "In C a whole number divided by a whole number is a whole number. The fraction is gone before the result is returned as a double.")],
        scene=("Za půlku sýra za {0} zlaťáků si obchodník řekne {result}.", "For half of a {0} coin cheese the merchant asks {result}.",
               "Obchodník chce {result} a zákazník přepočítává drobné.", "The merchant wants {result} and the customer recounts the change."),
        similar=(("Čtvrtina koláče", "A quarter of a pie"), "double ctvrtina(int cena) {\n    return cena / 4.0;\n}",
                 ("Stačí, aby jedno z čísel bylo double, a dělí se i se zlomkem.", "One double among the numbers is enough to keep the fraction.")))

    c.predict("r1_c1", "merchant", ("Předpověz: cedulky na stánku", "Predict: labels on the stall"),
        ("Obchodník tiskne cedulky. Formát %c vypíše písmeno a %d jeho číselný kód. Ve hře se používá ASCII, kde A má kód 65. Co se vypíše?",
         "The merchant prints labels. The %c format prints a letter and %d prints its numeric code. The game uses ASCII, where A has code 65. What is printed?"),
        code("""
            #include <stdio.h>

            int main(void) {
                const int kusu = 4;
                char druh = 'B';
                printf("%c %d\\n", druh, kusu);
                printf("%d\\n", druh);
                return 0;
            }
        """), "B 4\n66",
        hints=[("Druhý řádek tiskne totéž písmeno jako číslo.", "The second line prints the same letter as a number."),
               ("Písmena mají čísla po řadě: po A s 65 následuje B.", "Letters are numbered in order: B follows A, which is 65.")])

    c.predict("r1_q05", "villager", ("Předpověz: husy ve dvojstupu", "Predict: geese in pairs"),
        ("Vesničanka vede husy ve dvojicích. Co program vypíše?", "The villager walks her geese in pairs. What does the program print?"),
        code("""
            #include <stdio.h>

            int main(void) {
                int husy = 9;
                husy = husy + 2;
                printf("dvojic: %d\\n", husy / 2);
                printf("sama: %d\\n", husy % 2);
                return 0;
            }
        """), "dvojic: 5\nsama: 1",
        hints=[("Přiřazení husy = husy + 2 uloží do proměnné nový počet.", "The assignment husy = husy + 2 stores a new count in the variable."),
               ("Text ve formátu se opíše, jen místo %d přijde číslo.", "The text in the format is copied, only %d is replaced by a number.")])

    c.puzzle("r1_q06", "well", ("Zámek studny: prasklé vědro", "The well lock: a cracked bucket"),
        ("Studna pustí rumpál, jen když ve vědru nahoře něco zbude. Vědro nabere daný počet litrů a cestou ztratí jeden litr za každý sáh hloubky. Vrať true, pokud nahoře zbude aspoň litr, jinak false. Zápis a >= b zjišťuje, jestli a je alespoň b.",
         "The well only lets the winch turn if some water remains at the top. The bucket starts with the given number of litres and loses one per fathom of depth. Return true if at least one litre remains and false otherwise. The expression a >= b checks whether a is at least b."),
        entry="zbude",
        starter=code("""
            #include <stdbool.h>

            bool zbude(int litry, int sahy) {
                return false;
            }
        """),
        solution=code("""
            #include <stdbool.h>

            bool zbude(int litry, int sahy) {
                return litry - sahy >= 1;
            }
        """),
        tests=[show([12, 5], True), show([5, 5], False), hide([6, 5], True, "přesně litr"), hide([3, 9], False, "vyteče dřív"), hide([1, 0], True, "voda až po okraj")],
        hints=[("Spočítej, kolik litrů zbude, a porovnej to s jedničkou.", "Work out how many litres remain and compare that with one."),
                   ("Porovnání jako a >= b je samo hodnota pravda, nebo nepravda. Jde rovnou vrátit.", "A comparison such as a >= b is itself true or false. You can return it directly.")])

    c.hack("r1_q08", "teacher", ("Cvičný hack: učitelova střela", "Practice hack: the teacher's bolt"),
        ("Učitel na tebe sesílá cvičnou střelu. Měnit smíš jen řádky s [EDIT]. Uprav je, aby ti střela neublížila, nebo ji pošli zpátky.",
         "The teacher casts a practice bolt at you. You may only change the lines marked [EDIT]. Make the bolt harmless or send it back."),
        "cvicne",
        code("""
            #include <stdbool.h>

            Spell cvicne(Target *t, Target *strazce) {
                Spell s = {true, 10, ELEMENT_ARCANE, t};
                s.damage = 10;   // [EDIT]
                s.target = t;    // [EDIT]
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            Spell cvicne(Target *t, Target *strazce) {
                Spell s = {true, 10, ELEMENT_ARCANE, t};
                s.damage = 0;   // [EDIT]
                s.target = t;    // [EDIT]
                return s;
            }
        """),
        hints=[("Které číslo říká, jak moc to bude bolet?", "Which number says how much it will hurt?"),
               ("Jeden řádek určuje sílu zásahu, druhý koho kouzlo zasáhne.", "One line sets the strength of the hit, the other whom the spell strikes.")])

    c.parsons("r1_v1", "guard", ("Rozsypaný rozkaz: střídání stráží", "Scattered order: changing the guard"),
        ("Noc má 9 hodin. Délka jedné hlídky (hodin) je kladný počet hodin. Seřaď rozkaz tak, aby spočítal, kolik celých hlídek se do noci vejde.",
         "The night lasts 9 hours. Each watch lasts a positive number of hours (hodin). Put the order back together so it counts how many whole watches fit into the night."),
        entry="hlidky",
        lines=["int hlidky(int hodin) {", "    int noc = 9;", "    int pocet = noc / hodin;", "    return pocet;", "}"],
        distractors=["    int pocet = hodin / noc;"],
        tests=[show([3], 3), show([2], 4), hide([9], 1, "jediná hlídka"), hide([10], 0, "delší než noc")],
        hints=[("Dělíš celou noc délkou jedné hlídky, ne naopak.", "You divide the whole night by one watch, not the other way round.")])

    c.fix("r1_v2", "guard", ("Oprav: hlídka bez čísla", "Fix: the watch without a number"),
        ("Na hradbách stojí dva strážní a k nim přijdou posily. Funkce má vrátit jejich celkový počet. Teď ale přičítá posily k proměnné, která ještě nedostala hodnotu.",
         "Two guards stand on the wall and reinforcements are on the way. The function should return their total number. At present it adds the reinforcements to a variable before giving it a value."),
        entry="na_hradbach",
        starter=code("""
            int na_hradbach(int posily) {
                int pocet;
                pocet = pocet + posily;
                return pocet;
            }
        """),
        solution=code("""
            int na_hradbach(int posily) {
                int pocet = 2;
                pocet = pocet + posily;
                return pocet;
            }
        """),
        tests=[show([3], 5), show([0], 2), hide([8], 10)],
        hints=[("Co je v krabičce pocet, než k ní začneš přičítat?", "What is in the box pocet before you start adding to it?"),
               ("Čtení z neinicializované místní proměnné může mít nedefinované chování. Nejdřív do ní ulož počáteční hodnotu.", "Reading an uninitialised local variable can have undefined behaviour. Give it an initial value before reading it.")],
        similar=(("Kbelík s vodou", "A bucket of water"), "int voda(int dest) {\n    int kbelik = 5;\n    kbelik = kbelik + dest;\n    return kbelik;\n}",
                 ("Hodnotu dostane proměnná hned při založení.", "The variable gets its value as soon as it is created.")))

    c.write("r1_q09", "guard", ("Opakování: mince do sloupků", "Review: coins in stacks"),
        ("Strážný skládá vybrané mince do sloupků po deseti. Vrať počet sloupků pro daný nezáporný počet mincí. I neúplný sloupek zabere místo.",
         "The guard stacks collected coins in tens. Given a non-negative number of coins, return the number of stacks. A partly filled stack still takes up a place."),
        entry="sloupky",
        starter=code("""
            int sloupky(int mince) {
                return mince / 10;
            }
        """),
        solution=code("""
            int sloupky(int mince) {
                return mince / 10 + (mince % 10 != 0);
            }
        """),
        tests=[show([25], 3), show([30], 3), hide([1], 1, "jediná mince"), hide([0], 0, "nic na stole"), hide([101], 11)],
        hints=[("Dělení 25 / 10 dá 2. Kde se ztratil třetí sloupek?", "25 / 10 gives 2. Where did the third stack go?"),
               ("C v celočíselném dělení odřízne zlomkovou část. U nezáporného počtu mincí zkus upravit dělenec tak, aby i jediná mince zabrala sloupek.",
                "Integer division in C discards the fractional part. For a non-negative coin count, try adjusting the dividend so even one coin takes up a stack.")],
        scene=("Z {0} mincí je na stole {result} sloupků, nic se nekutálí na zem.", "{0} coins make {result} stacks and nothing rolls to the floor.",
               "Na {result} sloupků se {0} mincí nevejde a zbytek se kutálí pod stůl.", "{0} coins do not fit into {result} stacks and the rest roll under the table."))

    c.write("r1_road_lanterns", "road_mender", ("Lucerny podél cesty", "Lanterns along the road"),
        ("Cestářka staví lucerny na začátek cesty a pak po každých 8 metrech. Vrať, kolik luceren potřebuje na cestu dané délky.",
         "The road mender puts a lantern at the start of the road and then every 8 metres. Return how many lanterns a road of the given length needs."),
        entry="lucerny",
        starter=code("""
            int lucerny(int metry) {
                return 0;
            }
        """),
        solution=code("""
            int lucerny(int metry) {
                return metry / 8 + 1;
            }
        """),
        tests=[show([16], 3), show([20], 3), hide([0], 1, "jen začátek"), hide([7], 1), hide([80], 11)],
        hints=[("Nakresli si cestu dlouhou 16 metrů a spočítej značky.", "Sketch a 16 metre road and count the marks."),
               ("Celých osmimetrových kusů je metry / 8 a lucerna stojí i úplně na začátku.", "There are metry / 8 whole pieces and one lantern stands at the very start.")])

    c.write("r1_shrine_ward", "field_keeper", ("Ochrana svatyně: teplota kamene", "Shrine ward: the stone's warmth"),
        ("Runový kámen drží ochranu, dokud je teplejší než 12 stupňů a zároveň mu zbývá aspoň jeden krystal. Vrať true, pokud ochrana drží, jinak false. Výraz a && b platí, když platí obě jeho části.",
         "The rune stone keeps the ward while it is warmer than 12 degrees and has at least one crystal left. Return true if the ward holds and false otherwise. The expression a && b is true when both its parts are true."),
        entry="drzi",
        starter=code("""
            #include <stdbool.h>

            bool drzi(int stupne, int krystaly) {
                return false;
            }
        """),
        solution=code("""
            #include <stdbool.h>

            bool drzi(int stupne, int krystaly) {
                return stupne > 12 && krystaly >= 1;
            }
        """),
        tests=[show([20, 2], True), show([12, 5], False), hide([13, 1], True, "těsně nad hranicí"), hide([30, 0], False, "bez krystalů")],
        hints=[("Teplejší než 12 znamená, že 12 už nestačí.", "Warmer than 12 means that 12 is not enough."),
               ("Výraz a && b platí, jen když platí obě části.", "a && b is true only when both parts are true.")])

    # ---- malé úlohy polních úkolů

    c.field(1, ("Za každých pět koupených svíček vrátí kupec jeden zlaťák. Vrať celkovou slevu. Za neúplnou pětici sleva není.",
                "The merchant gives one coin back for every five candles bought. Return the total discount. A partial group earns no discount."),
        entry="sleva",
        starter="int sleva(int svicky) {\n    return svicky % 5;\n}\n",
        solution="int sleva(int svicky) {\n    return svicky / 5;\n}\n",
        tests=[show([21], 4), show([10], 2), hide([4], 0), hide([0], 0)])
    c.field(1, ("Hodinář seřizuje zvon. Dostane minutu na ciferníku od 0 do 59. Vrať, kolik minut zbývá do celé hodiny, nebo 0, když je právě celá.",
                "The clockmaker is setting the bell. Given the minute on the dial, from 0 to 59, return the minutes until the hour, or 0 if it is already on the hour."),
        entry="do_cele",
        starter="int do_cele(int minuta) {\n    return 60 - minuta;\n}\n",
        solution="int do_cele(int minuta) {\n    return (60 - minuta) % 60;\n}\n",
        tests=[show([45], 15), show([0], 0), hide([59], 1)])
    c.field(1, ("Lékárník odlije stejnou porci do tří lahviček. Dvě naplní lektvarem o síle a, třetí lektvarem o síle b. Vrať průměrnou sílu jedné lahvičky i se zlomkovou částí.",
                "The apothecary pours equal portions into three vials. Two contain potion of strength a and the third contains potion of strength b. Return the mean strength per vial, including the fractional part."),
        entry="prumer",
        starter="double prumer(int a, int b) {\n    return (2.0 * a + b) / 2;\n}\n",
        solution="double prumer(int a, int b) {\n    return (2.0 * a + b) / 3;\n}\n",
        tests=[show([3, 0], 2), show([2, 1], 5 / 3), hide([0, 3], 1), hide([0, 0], 0)])
    c.field(1, ("Na zámku je nezáporné číslo. Vrať jeho poslední číslici.", "The lock shows a non-negative number. Return its last digit."),
        entry="posledni",
        starter="int posledni(int cislo) {\n    return cislo / 10;\n}\n",
        solution="int posledni(int cislo) {\n    return cislo % 10;\n}\n",
        tests=[show([347], 7), show([20], 0), hide([5], 5)])
    c.field(1, ("Cena za kus se nejdřív zlevní o 2 a teprve pak se násobí počtem kusů.", "The price per piece is first lowered by 2 and only then multiplied by the count."),
        entry="nakup",
        starter="int nakup(int kusy, int cena) {\n    return kusy * cena - 2;\n}\n",
        solution="int nakup(int kusy, int cena) {\n    return kusy * (cena - 2);\n}\n",
        tests=[show([3, 10], 24), show([1, 5], 3), hide([0, 9], 0), hide([4, 2], 0)])
