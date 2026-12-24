from kit import code, io
from java._ulohy import field, method


def fill(lang):
    lang.demo("r10_q01",
        "translator",
        ("Vzkaz pod závorou", "A note under the barrier"),
        ("Tlumočnice dostala lístek se dvěma čísly oddělenými čárkou. Ukáže ti, jak `split` rozdělí text na kousky a `Integer.parseInt` udělá z druhého kousku číslo.", "The translator received a note with two numbers separated by a comma. Watch `split` cut the text into pieces and `Integer.parseInt` turn the second piece into a number."),
        code("void main() {\n    String[] list = \"14,6\".split(\",\");\n    int peceti = Integer.parseInt(list[1]);\n    IO.println(peceti);\n}"))

    lang.program("r10_kovarna",
        "forgemaster",
        ("Měrka na nýty", "A rivet gauge"),
        ("Kovář počítá nýty po tucetech. Přečti jeden řádek s nezáporným počtem nýtů. Vypiš počet celých tuctů a počet zbylých kusů, každé číslo na vlastní řádek. Prázdná miska dává dvě nuly.", "The smith counts rivets by the dozen. Read one line containing a non-negative rivet count. Print whole dozens and leftover rivets on separate lines. An empty bowl gives two zeroes."),
        code("void main() {\n    int nyty = Integer.parseInt(IO.readln());\n    IO.println(nyty);\n}"),
        code("void main() {\n    int nyty = Integer.parseInt(IO.readln());\n    IO.println(nyty / 12);\n    IO.println(nyty % 12);\n}"),
        [io("31\n", "2\n7\n"), io("9\n", "0\n9\n"), io("0\n", "0\n0\n", False), io("24\n", "2\n0\n", False)],
        hints=[("Podíl a zbytek popisují dvě různé části téže misky.", "The quotient and remainder describe two different parts of the bowl.")])

    lang.program("r10_q02",
        "courier",
        ("Noční předávka", "Night handover"),
        ("Kurýr zná hodinu vyzvednutí (0 až 23) a nezápornou délku cesty v hodinách. Přečti je ze dvou řádků a vypiš hodinu doručení na ciferníku 0 až 23. Půlnoc je 0.", "The courier knows the collection hour (0 to 23) and the non-negative journey length in hours. Read them from two lines and print the delivery hour on a 0 to 23 clock. Midnight is 0."),
        code("void main() {\n    int odchod = Integer.parseInt(IO.readln());\n    int cesta = Integer.parseInt(IO.readln());\n    IO.println(odchod);\n}"),
        code("void main() {\n    int odchod = Integer.parseInt(IO.readln());\n    int cesta = Integer.parseInt(IO.readln());\n    IO.println((odchod + cesta % 24) % 24);\n}"),
        [io("22\n5\n", "3\n"), io("7\n9\n", "16\n"), io("23\n1\n", "0\n", False), io("4\n72\n", "4\n", False)],
        hints=[("Po každých 24 hodinách se ciferník vrací na stejné místo.", "Every 24 hours the clock returns to the same position.")])

    lang.program("r10_q03",
        "gatekeeper",
        ("Závora pro povozy", "The cart barrier"),
        ("Strážkyně zapisuje výšku vozu a světlou výšku průjezdu v centimetrech na jeden řádek `vuz,prujezd`. Přečti obě celá čísla. Vypiš `VOLNO`, když nad vozem zůstane aspoň 8 cm. Jinak vypiš `STUJ`.", "The gatekeeper notes the cart height and the clearance in centimetres on one `cart,clearance` line. Read both integers. Print `VOLNO` (go) when at least 8 cm remains above the cart. Otherwise print `STUJ` (stop)."),
        code("void main() {\n    String[] rozmery = IO.readln().split(\",\");\n    IO.println(\"STUJ\");\n}"),
        code("void main() {\n    String[] rozmery = IO.readln().split(\",\");\n    int vuz = Integer.parseInt(rozmery[0]);\n    int prujezd = Integer.parseInt(rozmery[1]);\n    IO.println(prujezd - vuz >= 8 ? \"VOLNO\" : \"STUJ\");\n}"),
        [io("190,210\n", "VOLNO\n"), io("206,210\n", "STUJ\n"), io("202,210\n", "VOLNO\n", False), io("220,210\n", "STUJ\n", False)],
        hints=[("Rozhoduje mezera mezi vozem a klenbou.", "The gap between the cart and the arch decides.")])

    method(lang, "fix",
        "r10_q04",
        "linker",
        ("Dvě značky na jedné zásilce", "Two marks on one parcel"),
        ("Spojovač chce vědět, zda dvě neprázdné značky označují tutéž zásilku. Metoda dostane dva řetězce a má porovnat jejich obsah přesně včetně velikosti písmen. Oprav porovnání.", "The linker wants to know whether two nonempty marks identify the same parcel. The method receives two strings and must compare their contents, including case. Fix the comparison."),
        "stejna",
        "boolean stejna(String prvni, String druha) {\n    return prvni == druha;\n}",
        "boolean stejna(String prvni, String druha) {\n    return prvni.equals(druha);\n}",
        [[["V07","V07"],True],[["V07","v07"],False],[["A","B"],False]],
        ("Dva nápisy mohou mít stejná písmena, i když jde o dvě různé cedulky.", "Two signs can bear the same letters while being separate objects."))

    lang.program("r10_q05",
        "translator",
        ("Řádky z pečetidla", "Lines from the seal press"),
        ("Tlumočnice dostane řádek `znak,pocet`. Znak je jediné velké písmeno a počet je 0 až 10. Vypiš jediný řádek, na kterém je písmeno zopakované tolikrát, kolik říká počet. Při nule vypiš prázdný řádek.", "The translator receives a `letter,count` line. The letter is a single capital and the count is 0 to 10. Print one line with the letter repeated that many times. For zero, print an empty line."),
        code("void main() {\n    String[] razba = IO.readln().split(\",\");\n    IO.println(razba[0]);\n}"),
        code("void main() {\n    String[] razba = IO.readln().split(\",\");\n    int pocet = Integer.parseInt(razba[1]);\n    StringBuilder radek = new StringBuilder();\n    for (int i = 0; i < pocet; i++) {\n        radek.append(razba[0]);\n    }\n    IO.println(radek.toString());\n}"),
        [io("R,4\n", "RRRR\n"), io("S,2\n", "SS\n"), io("X,0\n", "\n", False), io("A,1\n", "A\n", False)],
        hints=[("Sestav celý řádek a vypiš ho až po cyklu.", "Build the whole line and print it after the loop.")])

    lang.program("r10_q06",
        "forgemaster",
        ("Večerní přetavení", "Evening remelt"),
        ("Večer se přetavují jen kousky lehčí než 100 gramů. Kovář dostane řádek s nezápornými hmotnostmi v gramech oddělenými čárkami. Řádek může být i prázdný. Vypiš, kolik gramů váží kousky k přetavení dohromady. Když žádný není, vypiš 0.", "In the evening only pieces lighter than 100 grams are remelted. The smith receives a line of non-negative weights in grams separated by commas. The line can be empty. Print the total weight of the pieces to remelt. Print 0 when there are none."),
        code("void main() {\n    String radek = IO.readln();\n    IO.println(0);\n}"),
        code("void main() {\n    String radek = IO.readln();\n    int soucet = 0;\n    if (!radek.isEmpty()) {\n        for (String cast : radek.split(\",\")) {\n            int gramy = Integer.parseInt(cast);\n            if (gramy < 100) {\n                soucet += gramy;\n            }\n        }\n    }\n    IO.println(soucet);\n}"),
        [io("50,104,75\n", "125\n"), io("8,35,100\n", "43\n"), io("\n", "0\n", False), io("100\n", "0\n", False)],
        hints=[("Prázdný řádek neobsahuje číslo, které by šlo převést.", "An empty line contains no number to parse.")])

    method(lang, "modify",
        "r10_q07",
        "gatekeeper",
        ("Propustka s doprovodem", "An escorted pass"),
        ("Strážkyně dosud pouštěla jen držitele pečeti. Uprav metodu se dvěma hodnotami boolean, aby stačila pečeť nebo doprovod. Bez obojího průchod zamítni.", "The guard used to admit only seal holders. Change the method with two boolean inputs to admit a seal holder or anyone with an escort. Refuse entry when neither is present."),
        "pruchod",
        "boolean pruchod(boolean pecet, boolean doprovod) {\n    return pecet;\n}",
        "boolean pruchod(boolean pecet, boolean doprovod) {\n    return pecet || doprovod;\n}",
        [[[False,True],True],[[True,False],True],[[False,False],False],[[True,True],True]],
        ("Doprovod je druhý samostatný důvod k průchodu.", "An escort is a second independent reason to admit someone."))

    lang.program("r10_q08",
        "linker",
        ("Vyúčtování mýta", "Toll statement"),
        ("Spojovač vybírá mýto. Na prvním řádku dostane sazbu za jeden vůz a na druhém počty vozů z jednotlivých směn oddělené čárkami. Přečti nezáporná celá čísla a vypiš celkové mýto. Prázdný druhý řádek znamená, že žádný vůz neprojel.", "The linker collects the toll. The first line gives the toll per cart and the second the cart counts of each shift, separated by commas. Read the non-negative integers and print the total toll. An empty second line means no cart passed."),
        code("void main() {\n    int sazba = Integer.parseInt(IO.readln());\n    String smeny = IO.readln();\n    IO.println(sazba);\n}"),
        code("void main() {\n    int sazba = Integer.parseInt(IO.readln());\n    String smeny = IO.readln();\n    int vozy = 0;\n    if (!smeny.isEmpty()) {\n        for (String pocet : smeny.split(\",\")) {\n            vozy += Integer.parseInt(pocet);\n        }\n    }\n    IO.println(vozy * sazba);\n}"),
        [io("3\n2,5\n", "21\n"), io("4\n2,0,1\n", "12\n"), io("8\n\n", "0\n", False), io("0\n7\n", "0\n", False)],
        hints=[("Počty směn spoj ještě před použitím sazby.", "Combine the shift counts before applying the rate.")])

    lang.program("r10_boss",
        "gatekeeper",
        ("Kniha otevřených průjezdů", "The open passage ledger"),
        ("Před ranním otevřením dostaneš na prvním řádku nosnost průjezdu. Každý další řádek je dvojice `vaha,oprava` s celými čísly. Oprava může být záporná. Řádek `KONEC` uzavírá knihu. Opravená váha je `vaha` plus `oprava`. Průjezd povol jen tehdy, když je opravená váha kladná a nepřesahuje nosnost. Vypiš počet povolených průjezdů a součet jejich opravených vah ve tvaru `pocet:soucet`. Prázdná kniha dává `0:0`.", "Before the morning opening, the first line gives the passage capacity. Each following line is a `weight,correction` pair of integers. A correction can be negative. The line `KONEC` ends the ledger. The corrected weight is `weight` plus `correction`. Admit a cart only if its corrected weight is positive and no higher than the capacity. Print the number of admitted carts and their total corrected weight as `count:total`. An empty ledger gives `0:0`."),
        code("void main() {\n    int nosnost = Integer.parseInt(IO.readln());\n    IO.println(\"0:0\");\n}"),
        code("void main() {\n    int nosnost = Integer.parseInt(IO.readln());\n    int pocet = 0;\n    int soucet = 0;\n    String radek = IO.readln();\n    while (!radek.equals(\"KONEC\")) {\n        String[] udaje = radek.split(\",\");\n        int vaha = Integer.parseInt(udaje[0]) + Integer.parseInt(udaje[1]);\n        if (vaha > 0 && vaha <= nosnost) {\n            pocet++;\n            soucet += vaha;\n        }\n        radek = IO.readln();\n    }\n    IO.println(pocet + \":\" + soucet);\n}"),
        [io("100\n90,10\n80,25\n60,-3\nKONEC\n", "2:157\n"), io("70\n70,1\n7,-8\n8,0\nKONEC\n", "1:8\n"), io("20\nKONEC\n", "0:0\n", False), io("40\n5,-5\n40,0\nKONEC\n", "1:40\n", False)],
        hints=[("Než rozdělíš řádek na čísla, ověř, zda už kniha neskončila.", "Before splitting a line into numbers, check whether the ledger has ended.")])

    field(lang, 10,
        ("Převeď text se znaménkem na celé číslo.", "Convert signed text to an integer."),
        "int precti(String cislo)",
        "return cislo.length();",
        "return Integer.parseInt(cislo);",
        [[["25"],25],[["-6"],-6],[["0"],0]])

    field(lang, 10,
        ("Text má dvě neprázdné části oddělené čárkou. Vrať tu druhou.", "The text has two nonempty parts separated by a comma. Return the second one."),
        "String druha(String radek)",
        "return radek.split(\",\")[0];",
        "return radek.split(\",\")[1];",
        [[["A,K"],"K"],[["R,stop"],"stop"],[["B,B"],"B"]])

    field(lang, 10,
        ("Přečti celé číslo, které může mít kolem sebe mezery.", "Read an integer that may be surrounded by spaces."),
        "int vaha(String text)",
        "return Integer.parseInt(text);",
        "return Integer.parseInt(text.trim());",
        [[[" 14 "],14],[["-4 "],-4],[["0"],0]])

    field(lang, 10,
        ("Spoj dvě celá čísla do textu a dej mezi ně dvojtečku.", "Join two integers into a text with a colon between them."),
        "String zapis(int rada, int misto)",
        "return rada + misto + \":\";",
        "return rada + \":\" + misto;",
        [[[7,4],"7:4"],[[12,3],"12:3"],[[0,0],"0:0"]])

    field(lang, 10,
        ("Vrať text `ano`, když číslo dosáhlo meze, jinak `ne`.", "Return `ano` (yes) if the number reaches the limit, otherwise `ne` (no)."),
        "String dosah(int pocet, int mez)",
        "return pocet > mez ? \"ano\" : \"ne\";",
        "return pocet >= mez ? \"ano\" : \"ne\";",
        [[[7,7],"ano"],[[2,8],"ne"],[[0,0],"ano"]])
