"""C#, oblast 1: Vesnice Proměnných. int, double, var, dělení, zbytek a $"{x}"."""
from kit import code, hide, show


def fill(cs):
    cs.blanks("r1_q01", "elder", ("Lavice na dožínky", "Benches for the harvest feast"),
        ("Stařešina chystá dožínky. Z každého domu přijdou čtyři lidé a jedno místo navíc patří stařešinovi. Doplň znaménko, ať vyjde počet míst.",
         "The elder is preparing the harvest feast. Four people come from every house and one extra seat is for the elder. Fill in the sign so that the number of seats comes out right."),
        entry="Mista",
        starter=code("""
            int Mista(int domy)
            {
                int lide = domy * 4;
                return lide ____ 1;
            }
        """),
        solution=code("""
            int Mista(int domy)
            {
                int lide = domy * 4;
                return lide + 1;
            }
        """),
        tests=[show([3], 13), show([10], 41), hide([0], 1, "jen stařešina"), hide([1], 5)],
        hints=[("V proměnné lide už jsou všichni z domů. Kdo ještě chybí?", "The variable lide already holds everyone from the houses. Who is still missing?"),
               ("Jméno proměnné zastupuje číslo v ní uložené a jde s ním dál počítat.", "A variable name stands for the number stored in it and you can keep calculating with it.")],
        scene=("Stařešina napočítal {result} míst a lavice vyjdou akorát.", "The elder counts {result} seats and the benches fit exactly.",
               "Na {result} míst se vesnice nevejde a stařešina stojí.", "The village does not fit on {result} seats and the elder is left standing."),
        similar=(("Poleny do krbu", "Logs for the hearth"), "int Polena(int noci)\n{\n    int zaNoci = noci * 6;\n    return zaNoci + 2;\n}",
                 ("Mezivýsledek dostane jméno a k němu se přičte zbytek.", "The middle result gets a name and the rest is added to it.")))

    cs.demo("r1_e1", "teacher", ("Ukázka: proměnné a vypsaný text", "Demo: variables and printed text"),
        ("Spusť program a sleduj výpis. Slovo var nechá typ na překladači. Text se znakem $ dosadí za {jmeno} hodnotu proměnné.",
         "Run the program and watch the output. The word var leaves the type to the compiler. A text starting with $ puts the value of a variable in place of {name}."),
        code("""
            int svicky = 7;
            double vosk = 7;
            var jmeno = "Ada";

            Console.WriteLine($"{jmeno} má {svicky} svíček");
            Console.WriteLine($"Po dvou: {svicky / 2}, zbude {svicky % 2}");
            Console.WriteLine($"Vosk napůl: {vosk / 2}");
        """))

    cs.predict("r1_e2", "baker", ("Předpověz: rohlíky na plechy", "Predict: rolls on trays"),
        ("Pekař skládá 23 rohlíků na plechy po šesti a pak počítá, kolik plechů by to bylo i se zlomkem. Co program vypíše?",
         "The baker puts 23 rolls on trays of six and then works out how many trays that is, fraction included. What does the program print?"),
        code("""
            int rohliky = 23;
            Console.WriteLine(rohliky / 6);
            Console.WriteLine(rohliky % 6);
            Console.WriteLine(9 / 4);
            Console.WriteLine(9 / 4.0);
        """), "3\n5\n2\n2.25",
        hints=[("U každého dělení se podívej, jestli jsou obě čísla celá.", "For every division, check whether both numbers are whole."),
               ("Dvě celá čísla dají celý výsledek. Stačí jedno číslo s tečkou a zlomek zůstane.", "Two whole numbers give a whole result. One number with a point is enough to keep the fraction.")])

    cs.modify("r1_e3", "smith", ("Uprav: podkovy do zásoby", "Modify: horseshoes in stock"),
        ("Funkce počítá podkovy, čtyři na každého koně. Kovář chce ke každému koni přibalit jednu náhradní a navíc nechat dvě podkovy viset nad dveřmi. Uprav ji.",
         "The function counts horseshoes, four per horse. The smith wants one spare for every horse and two more horseshoes hung above the door. Change it."),
        entry="Podkovy",
        starter=code("""
            int Podkovy(int kone)
            {
                return kone * 4;
            }
        """),
        solution=code("""
            int Podkovy(int kone)
            {
                return kone * 5 + 2;
            }
        """),
        tests=[show([3], 17), show([1], 7), hide([0], 2, "žádný kůň"), hide([12], 62)],
        hints=[("Náhradní podkova roste s počtem koní, ty nad dveřmi ne.", "The spare grows with the number of horses, the ones above the door do not."),
               ("Co se opakuje pro každého, patří do násobení. Pevný kus se jen přičte.", "What repeats for each one goes into the multiplication. A fixed extra is just added.")])

    cs.blanks("r1_e4", "merchant", ("Doplň: tucty vajec", "Fill in: eggs by the dozen"),
        ("Obchodník hlásí vejce po tuctech. Pro 27 vajec má funkce vrátit text „tuctů: 2, navíc: 3“. Doplň obě znaménka, první pro celé tucty a druhé pro to, co zbylo.",
         "The merchant reports eggs by the dozen. For 27 eggs the function should return the text \"tuctů: 2, navíc: 3\" (dozens: 2, extra: 3). Fill in both signs, one for the whole dozens and one for what is left."),
        entry="Tucty",
        starter=code("""
            string Tucty(int vejce)
            {
                return $"tuctů: {vejce ____ 12}, navíc: {vejce ____ 12}";
            }
        """),
        solution=code("""
            string Tucty(int vejce)
            {
                return $"tuctů: {vejce / 12}, navíc: {vejce % 12}";
            }
        """),
        tests=[show([27], "tuctů: 2, navíc: 3"), show([24], "tuctů: 2, navíc: 0"), hide([5], "tuctů: 0, navíc: 5", "ani jeden tucet"), hide([0], "tuctů: 0, navíc: 0", "prázdný koš")],
        hints=[("Jedno znaménko dá počet celých tuctů, druhé zbytek.", "One sign gives the number of whole dozens, the other the remainder."),
               ("Uvnitř složených závorek v textu s $ může stát celý výpočet.", "Inside the braces of a $ text you can write a whole calculation.")])

    cs.parsons("r1_e5", "villager", ("Seřaď: mléko do konví", "Put in order: milk into churns"),
        ("Vesničanka slije mléko od dvou koz, hrnek si nechá a zbytek plní do konví po pěti hrncích. Funkce vrací počet plných konví. Seřaď řádky, dva nepatří nikam.",
         "The villager pours together the milk of two goats, keeps one mug and fills churns of five mugs with the rest. The function returns the number of full churns. Order the lines, two belong nowhere."),
        entry="Konve",
        lines=["int Konve(int bila, int strakata)", "{", "    int mleko = bila + strakata;", "    mleko = mleko - 1;", "    return mleko / 5;", "}"],
        distractors=["    return mleko % 5;", "    mleko = 1 - mleko;"],
        tests=[show([8, 8], 3), show([6, 5], 2), hide([3, 2], 0, "necelá konev"), hide([1, 0], 0, "jen hrnek")],
        hints=[("Mléko se nejdřív slije, teprve potom z něj ubude hrnek.", "The milk is poured together first, only then does a mug go from it."),
               ("Celé konve dá celočíselné dělení. Zbytek by byl to, co se do konví nevešlo.", "Whole-number division gives full churns. The remainder would be what did not fit.")])

    cs.write("r1_q02", "guard", ("Mýto na mostě", "The bridge toll"),
        ("Za každý vůz na mostě se platí 3 zlaťáky a za každého koně 2. Vrať, kolik vybereme za daný počet vozů a koní.",
         "Every cart on the bridge pays 3 coins and every horse pays 2. Return how much we collect for the given numbers of carts and horses."),
        entry="Myto",
        starter=code("""
            int Myto(int vozy, int kone)
            {
                // sem přijde výpočet
                return 0;
            }
        """),
        solution=code("""
            int Myto(int vozy, int kone)
            {
                return vozy * 3 + kone * 2;
            }
        """),
        tests=[show([2, 4], 14), show([1, 1], 5), hide([0, 0], 0, "prázdný most"), hide([0, 7], 14, "jen koně"), hide([9, 0], 27)],
        hints=[("Spočítej zvlášť peníze za vozy a zvlášť za koně.", "Work out the money for carts and for horses separately."),
               ("Násobení se provede dřív než sčítání, takže obě části jde napsat do jednoho výrazu.", "Multiplication happens before addition, so both parts fit into one expression.")],
        scene=("Strážný vybere {result} zlaťáků a zvedne závoru.", "The guard collects {result} coins and lifts the barrier.",
               "Strážný chce {result} zlaťáků a vozka se hádá.", "The guard asks for {result} coins and the carter argues."))

    cs.write("r1_q03", "smith", ("Hřebíky z prutů", "Nails from iron rods"),
        ("Z jednoho prutu kovář naseká hřebíky po 7 centimetrech. Zbytek prutu je krátký a slepit ho s jiným nejde. Vrať, kolik hřebíků vyjde z daného počtu stejně dlouhých prutů. Délka jednoho prutu je v centimetrech.",
         "The smith cuts 7 centimetre nails from a rod. The leftover end is too short and cannot be joined to another. Return how many nails come from the given number of equally long rods. The length of one rod is in centimetres."),
        entry="Hrebiky",
        starter=code("""
            int Hrebiky(int pruty, int delka)
            {
                return 0;
            }
        """),
        solution=code("""
            int Hrebiky(int pruty, int delka)
            {
                int zJednoho = delka / 7;
                return pruty * zJednoho;
            }
        """),
        tests=[show([3, 20], 6), show([2, 14], 4), hide([5, 6], 0, "krátký prut"), hide([0, 50], 0, "žádný prut"), hide([10, 13], 10)],
        hints=[("Zkus si to pro 3 pruty po 20 cm. Kolik hřebíků dá jeden prut?", "Try it with 3 rods of 20 cm. How many nails does one rod give?"),
               ("Na pořadí záleží. Když nejdřív vynásobíš, slepíš tím zbytky dohromady.", "Order matters. If you multiply first, you glue the leftovers together.")],
        scene=("Z {0} prutů leží na kovadlině {result} hřebíků.", "{result} nails from {0} rods lie on the anvil.",
               "Kovář počítá {result} hřebíků a hledá, kde se vzaly.", "The smith counts {result} nails and wonders where they came from."),
        similar=(("Kolíky z latí", "Pegs from laths"), "int Koliky(int late, int delka)\n{\n    return late * (delka / 9);\n}",
                 ("Nejdřív celé kusy z jedné latě, potom krát počet latí.", "First the whole pieces from one lath, then times the number of laths.")))

    cs.fix("r1_q04", "merchant", ("Oprav: průměrná cena vlny", "Fix: the average price of wool"),
        ("Obchodník chce průměrnou cenu jednoho balíku vlny i s desetinami. Z funkce ale vždycky vyjde celé číslo. Oprav ji. Balíků je vždy aspoň jeden.",
         "The merchant wants the average price of one bale of wool, decimals included. The function always returns a whole number. Fix it. There is always at least one bale."),
        entry="Prumer",
        starter=code("""
            double Prumer(int zaplaceno, int baliky)
            {
                double cena = zaplaceno / baliky;
                return cena;
            }
        """),
        solution=code("""
            double Prumer(int zaplaceno, int baliky)
            {
                double cena = (double)zaplaceno / baliky;
                return cena;
            }
        """),
        tests=[show([10, 4], 2.5), show([12, 3], 4), hide([1, 2], 0.5, "méně než zlaťák"), hide([0, 5], 0, "zadarmo")],
        hints=[("Podívej se, jaké typy stojí po obou stranách lomítka.", "Look at the types on both sides of the slash."),
               ("To, že výsledek ukládáš do double, dělení nezmění. Desetinné musí být už některé z dělených čísel, třeba přes (double).",
                "Storing the result in a double does not change the division. One of the numbers must be a double already, for example through (double).")],
        similar=(("Půl soudku", "Half a cask"), "double Pul(int litry)\n{\n    return (double)litry / 2;\n}",
                 ("Zápis (double) udělá z celého čísla desetinné ještě před dělením.", "Writing (double) turns a whole number into a decimal one before the division.")))

    cs.predict("r1_c1", "villager", ("Předpověz: cedulky na sklenicích", "Predict: labels on the jars"),
        ("Vesničanka píše cedulky na zavařeniny. Pozor na to, co je uvnitř složených závorek a co je obyčejný text. Co program vypíše?",
         "The villager writes labels for her preserves. Watch what is inside the braces and what is plain text. What does the program print?"),
        code("""
            var ovoce = "švestky";
            int sklenice = 4;
            Console.WriteLine($"{ovoce}: {sklenice} ks");
            Console.WriteLine($"sklenice po dvou: {sklenice / 2}");
            Console.WriteLine("zbude {sklenice}");
        """), "švestky: 4 ks\nsklenice po dvou: 2\nzbude {sklenice}",
        hints=[("Porovnej poslední řádek s těmi nad ním.", "Compare the last line with the ones above it."),
               ("Bez znaku $ jsou složené závorky jen obyčejné znaky v textu.", "Without the $ the braces are just ordinary characters in the text.")])

    cs.predict("r1_q05", "elder", ("Předpověz: slepice v obecním kurníku", "Predict: hens in the village coop"),
        ("Stařešina vede záznam o slepicích a během dne ho přepisuje. Co program vypíše?",
         "The elder keeps a record of the hens and rewrites it during the day. What does the program print?"),
        code("""
            int slepice = 14;
            int vejce = slepice * 2;
            slepice += 3;
            vejce -= 5;
            Console.WriteLine($"slepic {slepice}");
            Console.WriteLine($"vajec {vejce}");
            Console.WriteLine($"na jeden hrnec {vejce % 6}");
        """), "slepic 17\nvajec 23\nna jeden hrnec 5",
        hints=[("Vejce se spočítají ve chvíli, kdy je řádek vykonán. Kolik bylo tehdy slepic?", "The eggs are counted at the moment the line runs. How many hens were there then?"),
               ("Proměnná drží hotové číslo. Když se později změní slepice, vejce se samy nepřepočítají.", "A variable holds a finished number. When the hens change later, the eggs are not recalculated.")])

    cs.puzzle("r1_q06", "well", ("Zámek studny: tři kameny", "The well lock: stones in threes"),
        ("Víko studny se odsune, jen když se kameny na okraji dají rozdělit do trojic a žádný nezbude. Vrať true, nebo false.",
         "The lid of the well slides away only when the stones on the rim can be split into groups of three with none left over. Return true or false."),
        entry="Otevri",
        starter=code("""
            bool Otevri(int kameny)
            {
                return false;
            }
        """),
        solution=code("""
            bool Otevri(int kameny)
            {
                return kameny % 3 == 0;
            }
        """),
        tests=[show([9], True), show([10], False), hide([0], True, "žádný kámen"), hide([2], False, "méně než trojice"), hide([33], True)],
        hints=[("Zajímá tě jen to, co po rozdělení do trojic zbude.", "All you care about is what is left after grouping in threes."),
               ("Porovnání s == je samo hodnota true nebo false a jde ho rovnou vrátit.", "A comparison with == is itself true or false and can be returned directly.")])

    cs.hack("r1_q08", "teacher", ("Cvičný hack: jiskra za učením", "Practice hack: a spark for a lesson"),
        ("Učitel na tebe pošle jiskru. Přepsat smíš jen řádky s [EDIT]. Zařiď, aby ti neublížila, nebo ji nasměruj zpátky na něj.",
         "The teacher sends a spark at you. You may rewrite only the lines marked [EDIT]. Make sure it does not hurt you, or aim it back at them."),
        "Jiskra",
        code("""
            Spell Jiskra(Target t, Target ucitel)
            {
                int zaklad = 4;
                int sila = zaklad * 3;   // [EDIT]
                var cil = t;             // [EDIT]
                return new Spell { Hit = true, Damage = sila, Element = Element.Arcane, Target = cil };
            }
        """),
        code("""
            Spell Jiskra(Target t, Target ucitel)
            {
                int zaklad = 4;
                int sila = zaklad * 0;   // [EDIT]
                var cil = t;             // [EDIT]
                return new Spell { Hit = true, Damage = sila, Element = Element.Arcane, Target = cil };
            }
        """),
        hints=[("Sleduj, odkud se berou hodnoty v posledním řádku.", "Follow where the values in the last line come from."),
               ("Proměnná sila určuje, jak to bude bolet, proměnná cil koho to zasáhne.", "The variable sila decides how much it hurts, the variable cil decides whom it hits.")])

    cs.parsons("r1_v1", "guard", ("Rozsypaný rozkaz: obě věže", "Scattered order: both towers"),
        ("Strážný dělí muže rovným dílem mezi dvě věže. Kdo zbude, hlídá bránu. Funkce vrací počet mužů u brány. Seřaď řádky, jeden nepatří nikam.",
         "The guard splits the men evenly between two towers. Whoever is left over guards the gate. The function returns the number of men at the gate. Order the lines, one belongs nowhere."),
        entry="UBrany",
        lines=["int UBrany(int muzi, int posily)", "{", "    int vsichni = muzi + posily;", "    int uBrany = vsichni % 2;", "    return uBrany;", "}"],
        distractors=["    int uBrany = vsichni / 2;"],
        tests=[show([7, 2], 1), show([6, 2], 0), hide([1, 0], 1, "jediný muž"), hide([0, 0], 0, "nikdo")],
        hints=[("Nejdřív je potřeba vědět, kolik mužů je dohromady.", "First you need to know how many men there are altogether."),
               ("Lomítko dá muže na jedné věži, procento toho, kdo zbyl.", "The slash gives the men in one tower, the percent sign whoever is left.")])

    cs.fix("r1_v2", "guard", ("Oprav: zapomenutá první vlna", "Fix: the forgotten first wave"),
        ("Na hradbách stojí čtyři muži a ve dvou vlnách k nim dorazí posily. Funkce ale vrátí jen poslední číslo, které do proměnné přišlo. Oprav ji, ať vrací počet všech mužů.",
         "Four men stand on the wall and reinforcements arrive in two waves. The function returns only the last number put into the variable. Fix it so that it returns the number of all the men."),
        entry="NaHradbach",
        starter=code("""
            int NaHradbach(int prvni, int druha)
            {
                int muzi = 4;
                muzi = prvni;
                muzi = druha;
                return muzi;
            }
        """),
        solution=code("""
            int NaHradbach(int prvni, int druha)
            {
                int muzi = 4;
                muzi += prvni;
                muzi += druha;
                return muzi;
            }
        """),
        tests=[show([3, 2], 9), show([1, 6], 11), hide([0, 0], 4, "bez posil"), hide([0, 5], 9)],
        hints=[("Co zůstane v proměnné po každém řádku? Projdi to s čísly 3 a 2.", "What is in the variable after each line? Walk through it with 3 and 2."),
               ("Znak = starou hodnotu přepíše. Zápis += k ní přičte.", "The = sign overwrites the old value. Writing += adds to it.")],
        similar=(("Dřevo do kůlny", "Wood in the shed"), "int Drevo(int dovezeno)\n{\n    int hromada = 10;\n    hromada += dovezeno;\n    return hromada;\n}",
                 ("x += y je zkratka za x = x + y.", "x += y is short for x = x + y.")))

    cs.write("r1_q09", "elder", ("Opakování: groše na zlaťáky", "Review: groats into coins"),
        ("Jeden zlaťák má 30 grošů. Stařešina dostane výnos trhu v groších a chce ho zapsat ve tvaru „2 zl 5 gr“. Vrať takový text pro daný počet grošů.",
         "One gold coin is worth 30 groats. The elder gets the market takings in groats and wants them written as \"2 zl 5 gr\". Return that text for the given number of groats."),
        entry="Zapis",
        starter=code("""
            string Zapis(int grose)
            {
                return "";
            }
        """),
        solution=code("""
            string Zapis(int grose)
            {
                int zlataky = grose / 30;
                int zbytek = grose % 30;
                return $"{zlataky} zl {zbytek} gr";
            }
        """),
        tests=[show([65], "2 zl 5 gr"), show([90], "3 zl 0 gr"), hide([29], "0 zl 29 gr", "méně než zlaťák"), hide([0], "0 zl 0 gr", "nic se neprodalo"), hide([301], "10 zl 1 gr")],
        hints=[("Potřebuješ dvě čísla: kolik celých zlaťáků a kolik grošů zbylo.", "You need two numbers: how many whole coins and how many groats are left."),
               ("Obě čísla spočítej do proměnných a dosaď je do textu se znakem $.", "Work out both numbers into variables and put them into a $ text.")],
        scene=("Stařešina zapíše do knihy: {result}.", "The elder writes in the book: {result}.",
               "Stařešina čte „{result}“ a přepočítává měšec znovu.", "The elder reads \"{result}\" and counts the purse again."))

    cs.write("r1_road_lanterns", "road_mender", ("Kroky na metry", "Paces into metres"),
        ("Cestářka měří cestu krokem dlouhým přesně 75 centimetrů. Vrať délku jako text „6 m 75 cm“ pro daný počet kroků.",
         "The road mender measures the road with a pace of exactly 75 centimetres. Return the length as the text \"6 m 75 cm\" for the given number of paces."),
        entry="Delka",
        starter=code("""
            string Delka(int kroky)
            {
                return "";
            }
        """),
        solution=code("""
            string Delka(int kroky)
            {
                int cm = kroky * 75;
                return $"{cm / 100} m {cm % 100} cm";
            }
        """),
        tests=[show([9], "6 m 75 cm"), show([4], "3 m 0 cm"), hide([1], "0 m 75 cm", "jediný krok"), hide([0], "0 m 0 cm", "bez kroku"), hide([10], "7 m 50 cm")],
        hints=[("Nejdřív spočítej celou délku v centimetrech.", "First work out the whole length in centimetres."),
               ("Metry jsou celé stovky centimetrů, zbytek zůstane v centimetrech.", "Metres are the whole hundreds of centimetres, the remainder stays in centimetres.")])

    cs.write("r1_shrine_ward", "field_keeper", ("Olej ve věčné lampě", "Oil in the ever-burning lamp"),
        ("Lampa ve svatyni spálí každou noc čtvrt litru oleje, tedy 0.25. Vrať, kolik litrů z dané zásoby zbude po daném počtu nocí. Oleje je vždy dost.",
         "The lamp in the shrine burns a quarter of a litre of oil every night, that is 0.25. Return how many litres of the given stock are left after the given number of nights. There is always enough oil."),
        entry="Zbyde",
        starter=code("""
            double Zbyde(double zasoba, int noci)
            {
                return 0;
            }
        """),
        solution=code("""
            double Zbyde(double zasoba, int noci)
            {
                return zasoba - noci * 0.25;
            }
        """),
        tests=[show([3.0, 2], 2.5), show([1.5, 4], 0.5), hide([2.0, 0], 2.0, "první večer"), hide([1.0, 4], 0.0, "přesně do dna"), hide([10.0, 3], 9.25)],
        hints=[("Spočítej, kolik se spálí za všechny noci, a to odečti.", "Work out how much burns over all the nights and take that away."),
               ("Celé číslo krát desetinné dá desetinný výsledek, nic se neztratí.", "A whole number times a decimal gives a decimal result, nothing gets lost.")])

    # ---- malé úlohy polních úkolů

    cs.field(1, ("Obdélníkový rám má jednu stranu dlouhou a, druhou b. Vrať jeho obvod.", "A rectangular frame has one side of length a and the other of length b. Return its perimeter."),
        entry="Obvod",
        starter="int Obvod(int a, int b)\n{\n    return a + b * 2;\n}\n",
        solution="int Obvod(int a, int b)\n{\n    return (a + b) * 2;\n}\n",
        tests=[show([3, 5], 16), show([4, 1], 10), hide([0, 7], 14)])
    cs.field(1, ("Dostaneš čas jako hodiny a minuty. Vrať, kolik minut uplynulo od půlnoci.", "You get a time as hours and minutes. Return how many minutes have passed since midnight."),
        entry="OdPulnoci",
        starter="int OdPulnoci(int hodiny, int minuty)\n{\n    return hodiny + minuty;\n}\n",
        solution="int OdPulnoci(int hodiny, int minuty)\n{\n    return hodiny * 60 + minuty;\n}\n",
        tests=[show([2, 15], 135), show([10, 0], 600), hide([0, 0], 0)])
    cs.field(1, ("Sečti obě čísla a vrať čtvrtinu součtu i s desetinami.", "Add the two numbers and return a quarter of the sum, decimals included."),
        entry="Ctvrtina",
        starter="double Ctvrtina(int a, int b)\n{\n    return (a + b) / 4;\n}\n",
        solution="double Ctvrtina(int a, int b)\n{\n    return (a + b) / 4.0;\n}\n",
        tests=[show([3, 3], 1.5), show([4, 4], 2.0), hide([1, 0], 0.25)])
    cs.field(1, ("Kusy se skládají po pěti. Vrať, kolik jich zbude mimo pětice.", "Pieces are stacked in fives. Return how many are left outside the fives."),
        entry="Zbude",
        starter="int Zbude(int kusy)\n{\n    return kusy / 5;\n}\n",
        solution="int Zbude(int kusy)\n{\n    return kusy % 5;\n}\n",
        tests=[show([13], 3), show([20], 0), hide([4], 4)])
    cs.field(1, ("Vrať štítek ve tvaru „bedna č. 7“.", "Return a label shaped like \"bedna č. 7\"."),
        entry="Stitek",
        starter="string Stitek(int cislo)\n{\n    return \"bedna č. {cislo}\";\n}\n",
        solution="string Stitek(int cislo)\n{\n    return $\"bedna č. {cislo}\";\n}\n",
        tests=[show([7], "bedna č. 7"), show([12], "bedna č. 12"), hide([0], "bedna č. 0")])
    cs.field(1, ("K zásobě přibude dnešní sběr a ubude to, co se snědlo. Vrať výsledek.", "Today's harvest is added to the stock and what was eaten is taken away. Return the result."),
        entry="Zasoba",
        starter="int Zasoba(int zasoba, int sber, int snedeno)\n{\n    zasoba = sber;\n    zasoba -= snedeno;\n    return zasoba;\n}\n",
        solution="int Zasoba(int zasoba, int sber, int snedeno)\n{\n    zasoba += sber;\n    zasoba -= snedeno;\n    return zasoba;\n}\n",
        tests=[show([10, 5, 3], 12), show([8, 2, 2], 8), hide([0, 0, 0], 0)])
