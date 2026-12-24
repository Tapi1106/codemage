"""Vesnice: první metody, dělení, zbytek a spojování textu."""
from kit import code
from java._pisarna import cases, demo, exercise, field, hack, predict


def fill(lang):
    demo(lang, "r1_e1", "teacher", ("Dva zápisy na vosku", "Two notes on wax"),
         ("Učitel rozdělí sedm dílků vosku mezi dva stoly. Spusť ukázku a porovnej zápis 2 se zápisem 2.0. Při dělení dvou `int` se zlomek zahodí.",
          "The teacher divides seven pieces of wax between two tables. Run the example and compare 2 with 2.0. Dividing two `int` values discards the fraction."),
         "int vosk = 7;\nIO.println(vosk / 2);\nIO.println(vosk / 2.0);", "3\n3.5")
    predict(lang, "r1_e2", "baker", ("Zápis na zásilce", "Label for a delivery"),
            ("Pekař tiskne na štítek, kolik bochníků je ve dvou bednách. Co přesně se na štítku objeví? Znak + dokáže spojit text s číslem.",
             "The baker prints on a label how many loaves are in two crates. What exactly appears on it? The + sign can join text and a number."),
            'int prvni = 6;\nint druha = 4;\nIO.println("Chleb: " + prvni + druha);', "Chleb: 64",
            ("Jakmile má + vlevo text, připojí k němu další hodnotu.", "Once + has text on its left, it appends the next value."))

    exercise(lang.modify, "r1_e3", "merchant", ("Míra na džbánu", "The mark on the jug"),
             ("Obchodník zatím účtuje jen celé litry. Změň metodu, aby vracela skutečný objem v litrech včetně zlomku. Vstup je nezáporný počet mililitrů. Prázdný džbán má objem 0.",
              "The merchant currently charges for whole litres. Change the method to return the actual volume in litres, including any fraction. The input is a non-negative number of millilitres. An empty jug has volume 0."),
             "double litry(int mililitry)", "return mililitry / 1000;", "return mililitry / 1000.0;",
             [([1250], 1.25), ([500], 0.5)], [([0], 0.0, "prázdný džbán")],
             ("Podívej se, jaký typ mají obě čísla při dělení.", "Look at the types of both numbers in the division."),
             scene=("Džbán má {0} ml. Obchodník napsal {result} l.", "The jug holds {0} ml. The merchant wrote {result} l.",
                    "Ryska mezi celými litry zatím nesedí.", "The mark between whole litres is still wrong."),
             similar=(("Podíl na osobu", "Share per person"), "double podil = 5 / 2.0;",
                      ("Dělení číslem 2.0 zachová polovinu.", "Dividing by 2.0 keeps the half.")))

    exercise(lang.blanks, "r1_e4", "smith", ("Zbytek řetězu", "Leftover chain"),
             ("Kovář odměřuje řetěz po sedmi článcích. Doplň, kolik článků po odstřižení všech celých kusů zbude. Článků může být i nula. Zápis a % b vrací zbytek po dělení.",
              "The smith measures chain in lengths of seven links. Fill in how many links remain after cutting all full lengths. There may be zero links. The expression a % b gives the remainder."),
             "int zbytekRetezu(int clanky)", "return clanky ____ 7;", "return clanky % 7;",
             [([18], 4), ([21], 0)], [([2], 2, "příliš krátký řetěz")],
             ("Počítej články mimo hotové kusy.", "Count the links outside the complete lengths."))

    lang.parsons("r1_e5", "villager", ("Rám na sušení", "A drying frame"),
                 ("Vesničanka chystá laťky na obdélníkový rám na sušení. Seřaď řádky, aby metoda ze šířky a výšky vrátila, kolik měří všechny čtyři strany dohromady. I složený rám s šířkou nula má dvě dlouhé laťky.",
                  "A villager is preparing slats for a rectangular drying frame. Arrange the lines so the method returns the total length of all four sides from the width and height. Even a folded frame of width zero has two long slats."),
                 entry="obvod", lines=["int obvod(int sirka, int vyska) {", "    int pulka = sirka + vyska;",
                                        "    int celek = 2 * pulka;", "    return celek;", "}"],
                 distractors=["    int celek = sirka * vyska;"],
                 tests=cases([([3, 5], 16), ([2, 2], 8)], [([0, 7], 14, "složený rám")]),
                 hints=[("Rám má každou ze dvou stran dvakrát.", "Each of the two sides occurs twice.")])

    exercise(lang.blanks, "r1_q01", "elder", ("Dílky na hodinách", "Notches on the clock"),
             ("Stařešina kreslí na dřevěné hodiny rysku po každých pěti minutách. Doplň počet dokončených pětiminutovek od poledne. Vstup jsou nezáporné minuty, rozdělaná pětiminutovka se nepočítá.",
              "The elder marks a wooden clock every five minutes. Fill in the number of complete five-minute intervals since noon. The input is non-negative minutes and a partial interval does not count."),
             "int rysky(int minuty)", "return minuty ____ 5;", "return minuty / 5;",
             [([24], 4), ([30], 6)], [([4], 0, "před první ryskou")],
             ("Výsledkem je počet celých dílků, který se vejde do času.", "The answer counts whole intervals that fit in the time."))

    exercise(lang.write, "r1_q02", "road_mender", ("Zátěž pro vozík", "A load for the cart"),
             ("Cestářka vezme tolik plných pytlů, kolik unese vozík. Každý pytel má kladnou hmotnost `pytel` v kilech. Z kapacity `nosnost` vrať celkovou hmotnost naložených pytlů. Když se nevejde žádný, vrať 0.",
              "The road mender takes as many full sacks as the cart can carry. Each sack weighs a positive `pytel` kilos. Given capacity `nosnost`, return the total weight of the loaded sacks. Return 0 if no sack fits."),
             "int nalozeno(int nosnost, int pytel)", "// Spočítej, kolik plných pytlů se vejde.\nreturn 0;",
             "int pocet = nosnost / pytel;\nreturn pocet * pytel;",
             [([29, 6], 24), ([15, 5], 15)], [([3, 4], 0, "nevejde se žádný pytel")],
             ("Metoda vrací kila. Počet pytlů je jen mezivýsledek.", "The method returns kilos. The sack count is only an intermediate result."),
             scene=("Na vozík s nosností {0} kg naloží {result} kg.", "The cart can carry {0} kg and is loaded with {result} kg.",
                    "Pytle se nedají dělit.", "The sacks cannot be split."),
             similar=(("Celé podnosy", "Full trays"), "int podnosy = 23 / 4;\nint naPodnosech = podnosy * 4;",
                      ("Na čtyřmístné podnosy se takto vejde dvacet hrnků.", "This places twenty cups on four-place trays.")))

    exercise(lang.write, "r1_q03", "field_keeper", ("Náplň vonné misky", "The incense bowl"),
             ("Správce svatyně sype do misky po dvou gramech pryskyřice na každý uhlík. Miska už obsahuje `zaklad` gramů. Vrať celkovou hmotnost pryskyřice. Bez uhlíků má zůstat jen základ.",
              "The shrine keeper adds two grammes of resin for each coal. The bowl already holds `zaklad` grammes. Return the total weight of resin. With no coals, only the base amount remains."),
             "int pryskyrice(int zaklad, int uhliky)", "return 0;",
             "final int naUhlik = 2;\nreturn zaklad + uhliky * naUhlik;",
             [([3, 4], 11), ([7, 3], 13)], [([6, 0], 6, "bez uhlíků"), ([0, 1], 2, "bez základu")],
             ("Misku přičti jen jednou. Dávka za uhlík se opakuje.", "Count the bowl once. The dose per coal is repeated."))

    exercise(lang.fix, "r1_q04", "meadow_patrol", ("Údaj na měřicí šňůře", "The reading on the survey cord"),
             ("Luční hlídka používá šňůru se dvěma dílky na metr. Každý dílek je půl metru. Oprav převod nezáporného počtu dílků na metry, aby nezmizely půlmetry. Nula dílků znamená nula metrů.",
              "The Meadow Patrol uses a cord with two marks per metre. Each mark is half a metre. Fix the conversion from a non-negative mark count to metres so halves are retained. Zero marks means zero metres."),
             "double delkaSnury(int dilky)", "final double metr = 1 / 2;\nreturn dilky * metr;",
             "final double metr = 1.0 / 2;\nreturn dilky * metr;",
             [([7], 3.5), ([4], 2.0)], [([1], 0.5, "jediný dílek"), ([0], 0.0, "bez dílků")],
             ("Typ vlevo od rovnítka nemění to, jak se vydělí dvě čísla vpravo.", "The type on the left of the equals sign does not change how the two numbers on the right are divided."))

    predict(lang, "r1_q05", "guard", ("Vzkaz na závoře", "A note on the barrier"),
            ("Strážný má na závoře cedulku s počtem klíčů. Jak přesně vypadá celý řádek po spojení čísla s textem?",
             "The guard's sign on the barrier shows the number of keys. What does the whole line look like once the number and text are joined?"),
            'int klice = 9 - 2;\nIO.println("Klice (" + klice + ")");', "Klice (7)",
            ("Nejdřív urči hodnotu klice. Mezery uvnitř uvozovek patří do výpisu.", "Find the value of klice first. Spaces inside quotation marks are part of the output."))

    exercise(lang.puzzle, "r1_q06", "well", ("Číslice na vědru", "The digit on the bucket"),
             ("Zámek studny bere poslední číslici nezáporného čísla vyraženého na vědru. Vrať tu jedinou číslici. Když číslo končí nulou, klíčem je 0.",
              "The well lock takes the last digit of the non-negative number stamped on the bucket. Return that single digit. If the number ends in zero, the key is 0."),
             "int otevri(int znacka)", "return 0;", "return znacka % 10;",
             [([6472], 2), ([106], 6)], [([250], 0, "poslední číslice je nula"), ([9], 9, "jednociferný klíč")],
             ("Co zbyde po odebrání všech celých desítek?", "What remains after taking away all the full tens?"),
             scene=("Na vědru je {0}. Zámek dostal číslici {result}.", "The bucket says {0}. The lock receives digit {result}.",
                    "Zámek čeká jedinou číslici z konce.", "The lock expects just the final digit."),
             similar=(("Zbytky po dvanácti", "Remainder after dozens"), "int zbyva = 27 % 12;",
                      ("Po dvou celých tuctech zbudou tři kusy.", "Three pieces remain after two full dozens.")))

    hack(lang, "r1_q08", "smith", ("Jiskra ze zkušební výhně", "Spark from the test forge"),
         ("Kovář zkouší střelu napájenou čtyřmi uhlíky. Uprav řádek [EDIT], aby tě neporanila. Druhá hodnota v `new Spell` je poškození.",
          "The smith tests a bolt fuelled by four coals. Edit the [EDIT] line so it cannot harm you. The second value in `new Spell` is the damage."),
         "jiskra", code("""
             Spell jiskra(Target hrac, Target kovar) {
                 int uhliky = 4; // [EDIT]
                 final int sila = uhliky * 3;
                 return new Spell(true, sila, Element.FIRE, hrac);
             }
         """), "int uhliky = 4;", "int uhliky = 0;",
         ("Kolik škody dává výheň bez jediného uhlíku?", "How much damage does the forge deal with no coals?"))

    exercise(lang.write, "r1_q09", "baker", ("Společné těsto", "A shared batch of dough"),
             ("Pekař má dva zbytky těsta o hmotnosti `prvni` a `druhy` v gramech. Všechno spojí a rozdělí do tří mís rovným dílem. Vrať gramy na mísu i s desetinnou částí. Oba zbytky mohou být nulové.",
              "The baker has two scraps of dough weighing `prvni` and `druhy` grammes. He combines them and shares them equally among three bowls. Return the grammes per bowl including any fraction. Both scraps may be zero."),
             "double testoNaMisu(int prvni, int druhy)", "return 0.0;", "return (prvni + druhy) / 3.0;",
             [([21, 12], 11.0), ([1, 1], 2 / 3)], [([0, 0], 0.0, "bez těsta"), ([0, 9], 3.0, "jediný zbytek")],
             ("Nejdřív jsou oba zbytky jedna hromada. Každá mísa může dostat i zlomek gramu.", "First the two scraps form one pile. Each bowl can receive a fraction of a gramme."))

    exercise(lang.write, "r1_road_lanterns", "meadow_patrol", ("Značka na lucerně", "A lantern label"),
             ("Hlídka rozděluje lucerny do trojic. Z nezáporného čísla lucerny `cislo` vrať značku `skupina/pozice`. Skupiny i pozice se číslují od nuly, takže lucerna s číslem 2 má značku 0/2.",
              "The patrol labels lanterns by group of three and position in it. Given a non-negative `cislo`, return `group/position`. Both counts start at zero, so the third lantern, numbered 2, has label 0/2."),
             "String znackaLucerny(int cislo)", 'return "";', 'return (cislo / 3) + "/" + (cislo % 3);',
             [([2], "0/2"), ([7], "2/1")], [([0], "0/0", "první lucerna"), ([3], "1/0", "nová skupina")],
             ("Část za lomítkem se po každé trojici vrátí na nulu.", "The part after the slash returns to zero after each group of three."))

    exercise(lang.write, "r1_shrine_ward", "road_mender", ("Opravené schody ke svatyni", "Steps to the shrine"),
             ("Cestářka mění na každém poškozeném schodu dvě krajní dlaždice. Vrať, kolik dlaždic zbyde z nezáporné zásoby po opravě nezáporného počtu schodů. Zásoba na opravu vždy stačí.",
              "The road mender replaces two edge tiles on each damaged step. Return the tiles left from a non-negative stock after repairing a non-negative number of steps. There are always enough tiles."),
             "int dlazdice(int zasoba, int schody)", "return 0;", "return zasoba - 2 * schody;",
             [([17, 4], 9), ([8, 3], 2)], [([4, 2], 0, "zásoba přesně stačí"), ([7, 0], 7, "schody jsou celé")],
             ("Zásoba se zmenší o všechny použité dlaždice.", "Subtract all the used tiles from the stock."))

    lang.parsons("r1_v1", "merchant", ("Složený účet", "Putting the bill together"),
                 ("Na účtu se rozsypaly řádky. Seřaď je, aby metoda po zaplacení `kusy` kusů po `zaKus` mincích vrátila počet mincí, které v měšci zůstanou. Na nákup mince vždy stačí a kusů může být i nula.",
                  "The lines of the bill have fallen out of order. Arrange them so the method returns the money left after buying `kusy` items at `zaKus` coins each. The purse always covers the bill and the order may be empty."),
                 entry="mesec", lines=["int mesec(int mince, int kusy, int zaKus) {", "    int utrata = kusy * zaKus;",
                                       "    int zbyva = mince - utrata;", "    return zbyva;", "}"],
                 distractors=["    int zbyva = utrata - mince;"],
                 tests=cases([([22, 3, 5], 7), ([10, 2, 4], 2)], [([12, 4, 3], 0), ([8, 0, 9], 8)]),
                 hints=[("Než můžeš odečíst útratu, potřebuješ ji spočítat.", "You need to calculate the cost before subtracting it.")])

    exercise(lang.fix, "r1_v2", "villager", ("Výška vrstvy", "The height of a layer"),
             ("Vesničanka skládá na polici stejně vysoké balíky na sebe. Police je `sokl` centimetrů nad zemí. Oprav výpočet, jak vysoko sahá hromada `patra` balíků, z nichž každý měří `balik` centimetrů. Bez balíků zbude jen výška police.",
              "A villager stacks equally tall bundles on top of each other on a shelf. The shelf is `sokl` centimetres above the ground. Fix the calculation of how high a stack of `patra` bundles reaches when each is `balik` centimetres tall. With no bundles, the height is that of the shelf."),
             "int vrsek(int sokl, int patra, int balik)", "return (sokl + balik) * patra;", "return sokl + balik * patra;",
             [([12, 3, 5], 27), ([5, 2, 7], 19)], [([9, 0, 4], 9, "prázdná police")],
             ("Kolikrát stojí pod hromadou spodní police?", "How many times does the bottom shelf occur beneath the stack?"))

    predict(lang, "r1_c1", "smith", ("Otisk na výkovku", "A stamp on the forging"),
            ("Kovář značí výkovky po čtveřicích: před dvojtečku napíše číslo čtveřice a za ni pořadí v ní, obojí od nuly. Co přesně vytiskne počitadlo u tohoto výkovku?",
             "The smith marks forgings in groups of four: the group number before the colon and the position in the group after it, both starting at zero. What exactly does the counter print for this forging?"),
            'int cislo = 19;\nIO.println(cislo / 4 + ":" + cislo % 4);', "4:3",
            ("Vlevo od dvojtečky čti celé čtveřice, vpravo zbylé kusy.", "Read whole groups of four to the left of the colon and leftover pieces to the right."))

    field(lang, 1, ("Vrať počet dvojic z nezáporného počtu spon. Lichá spona zůstane stranou.",
                    "Return the number of pairs from a non-negative clasp count. An odd clasp stays aside."),
          "int dvojice(int spony)", "return spony % 2;", "return spony / 2;",
          [([9], 4), ([6], 3)], [([1], 0)])
    field(lang, 1, ("Převeď nezáporný počet půllitrů na litry, i s případnou polovinou.", "Convert non-negative half litres to litres, keeping any half."),
          "double nalev(int pullitry)", "return pullitry / 2;", "return pullitry / 2.0;",
          [([3], 1.5), ([8], 4.0)], [([1], 0.5)])
    field(lang, 1, ("Vrať, kolik korálků zbude po navlečení celých pětic. Počet korálků není záporný.",
                    "Return the beads left from a non-negative count after threading complete groups of five."),
          "int volneKoralky(int koralky)", "return koralky / 5;", "return koralky % 5;",
          [([18], 3), ([10], 0)], [([4], 4)])
    field(lang, 1, ("Na štítku spoj `K` a pořadí zvětšené o jedna.", "On the label, join `K` to the index increased by one."),
          "String kod(int poradi)", 'return "K" + poradi + 1;', 'return "K" + (poradi + 1);',
          [([3], "K4"), ([9], "K10")], [([0], "K1")])
    field(lang, 1, ("Stojan stojí 7 mincí a za každý hák se platí další 3. Háků může být i nula.",
                    "The stand costs 7 coins. Add 3 per hook, even when there are no hooks."),
          "int stojan(int haky)", "return (7 + 3) * haky;", "return 7 + 3 * haky;",
          [([2], 13), ([4], 19)], [([0], 7)])
