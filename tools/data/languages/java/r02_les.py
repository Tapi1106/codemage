"""Les: booleovské podmínky a větvení."""
from kit import code
from java._pisarna import cases, demo, exercise, field, hack, predict


def fill(lang):
    demo(lang, "r2_d1", "ranger", ("Píšťalka ve větru", "A whistle in the wind"),
         ("Vela nevolá přes les, když vane silný vítr. Sleduj, jak `if` ověří podmínku a kdy se místo první větve provede větev `else`.",
          "Vela does not call through the forest in strong wind. Watch `if` test a condition and `else` run the other branch."),
         'int vitr = 7;\nif (vitr >= 6) {\n    IO.println("gesto");\n} else {\n    IO.println("hvizd");\n}', "gesto")

    predict(lang, "r2_q01", "woodcutter", ("Míza a piliny", "Sap and sawdust"),
            ("Dřevorubec odkládá špalek na zátop jen tehdy, když má smůlu a zároveň je suchý. Který nápis program opravdu vypíše? Zápis a && b vyžaduje obě podmínky.",
             "The woodcutter puts a log aside for kindling only when it is both resinous and dry. Which label does the program actually print? The expression a && b requires both conditions."),
            'boolean smola = true;\nboolean suchy = false;\nif (smola && suchy) {\n    IO.println("stranou");\n} else {\n    IO.println("na ponk");\n}', "na ponk",
            ("Zkontroluj každou ze dvou podmínek samostatně.", "Check each condition on its own."))

    exercise(lang.blanks, "r2_q02", "herbalist", ("Třezalka pod plachtou", "St John's wort under canvas"),
             ("Bylinkářka zakrývá třezalku při dešti nebo při teplotě pod pěti stupni. Doplň rozhodnutí. Při přesně pěti stupních a bez deště vrať `false`. U operátoru || stačí, aby platila jedna strana.",
              "The herbalist covers St John's wort when it rains or the temperature is below five degrees. Complete the decision. At exactly five degrees with no rain, return `false`. The || operator needs only one side to be true."),
             "boolean prikryt(boolean dest, int teplota)", "return dest ____ teplota < 5;", "return dest || teplota < 5;",
             [([True, 16], True), ([False, 3], True), ([False, 8], False)], [([False, 5], False), ([True, 0], True)],
             ("Déšť sám o sobě stačí, i když je teplo.", "Rain alone is enough, even when it is warm."),
             scene=("Déšť: {0}. Přikrýt: {result}.", "Rain: {0}. Cover: {result}.",
                    "Zkus chladné ráno bez deště.", "Try a cold morning without rain."),
             similar=(("Varování na cestě", "A warning on the road"), "boolean pozor = led || mlha;",
                      ("K výstraze stačí námraza nebo mlha.", "Either ice or fog warrants a warning.")))

    exercise(lang.write, "r2_q03", "scout", ("Značka pro posla", "A marker for the runner"),
             ("Zvěd značí stezku počtem zářezů. Když je hloubka vody `voda` aspoň 8, vrať 2. Při 4 až 7 vrať 1. Pod 4 vrať 0.",
              "The scout marks the path with notches. If water depth `voda` is at least 8, return 2. From 4 to 7, return 1. Below 4, return 0."),
             "int zarezy(int voda)", "return 0;", "if (voda >= 8) {\n    return 2;\n}\nif (voda >= 4) {\n    return 1;\n}\nreturn 0;",
             [([9], 2), ([6], 1), ([0], 0)], [([8], 2, "hluboká voda"), ([4], 1, "první zářez"), ([3], 0, "bez zářezu")],
             ("Při hluboké vodě platí i nižší hranice. Záleží na pořadí kontrol.", "Deep water also meets the lower threshold. Consider the order of the checks."),
             scene=("Hloubka: {0}. Zářezů na stezce: {result}.", "Depth: {0}. Notches on the path: {result}.",
                    "Jeden zářez patří i na spodní hranici.", "The lower threshold gets a notch too."),
             similar=(("Výška bidla", "Perch height"), "if (vyska >= 10) { return 3; }\nif (vyska >= 5) { return 2; }\nreturn 1;",
                      ("První provedený return ukončí metodu.", "The first return reached ends the method.")))

    exercise(lang.modify, "r2_q04", "hermit", ("Podávka u srubu", "An offering at the hut"),
             ("Poustevník dá poutníkovi za deště voskované plátno, jinak suchý chléb. Po mrazivé noci chce vždy nejdřív nabídnout čaj. Přidej tuto přednost a vrať přesně `caj`, `platno` nebo `chleb`.",
              "The hermit offers a traveller waxed cloth in the rain and dry bread otherwise. After a freezing night he always offers tea first. Give it priority and return exactly `caj` (tea), `platno` (cloth) or `chleb` (bread)."),
             "String podavka(boolean mraz, boolean dest)", 'return dest ? "platno" : "chleb";',
             'if (mraz) {\n    return "caj";\n}\nreturn dest ? "platno" : "chleb";',
             [([True, True], "caj"), ([False, True], "platno"), ([False, False], "chleb")], [([True, False], "caj")],
             ("Čaj má přednost. Výraz a ? b : c jinak vybírá b při pravdivém a, jinak c.", "Tea comes first. The expression a ? b : c chooses b when a is true, otherwise c."))

    lang.parsons("r2_q05", "ranger", ("Práh pozorovatelny", "The lookout threshold"),
                 ("Vela otevře pozorovatelnu pouze s platným žetonem a za světla. Seřaď řádky metody. Bez žetonu nebo za tmy vrátí `false`.",
                  "Vela opens the lookout only with a valid token and in daylight. Arrange the method's lines. Without a token or in darkness, it returns `false`."),
                 entry="otevreno", lines=["boolean otevreno(boolean zeton, boolean svetlo) {",
                   "    boolean smiDovnit = zeton && svetlo;", "    return smiDovnit;", "}"],
                 distractors=["    boolean smiDovnit = zeton || svetlo;"],
                 tests=cases([([True, True], True), ([True, False], False)], [([False, True], False), ([False, False], False)]),
                 hints=[("Dvě povinné věci patří do jednoho společného testu.", "The two requirements belong in one joint check.")])

    exercise(lang.fix, "r2_q06", "woodcutter", ("Kmínek do ohrady", "A sapling for the pen"),
             ("Dřevorubec hledá tyče o tloušťce od 3 do 6 centimetrů včetně. Oprav kontrolu, aby odmítla příliš úzké i příliš široké tyče.",
              "The woodcutter needs poles from 3 to 6 centimetres thick, inclusive. Fix the check so it rejects poles that are too thin or too thick."),
             "boolean pasujeTycka(int tloustka)", "return tloustka >= 3 || tloustka <= 6;", "return tloustka >= 3 && tloustka <= 6;",
             [([4], True), ([8], False)], [([2], False), ([3], True), ([6], True)],
             ("Jedna hranice vylučuje tenké tyče, druhá silné. Obě musí platit zároveň.", "One bound excludes thin poles, the other thick ones. Both must hold."))

    exercise(lang.fix, "r2_q07", "herbalist", ("Štítek na sušárně", "A label for the drying rack"),
             ("Bylinkářka zve pomocníka do otevřené sušárny jen tehdy, když uvnitř není kouř. Oprav podmínku. Při kouři nebo za zavřenými dveřmi vrať `false`.",
              "The herbalist admits a helper to the open drying rack only when there is no smoke inside. Fix the condition. Return `false` with smoke present or the door closed."),
             "boolean vstup(boolean kour, boolean otevreno)", "return otevreno && kour;", "return otevreno && !kour;",
             [([True, True], False), ([False, True], True)], [([False, False], False)],
             ("Znak ! obrací hodnotu pravda a nepravda.", "The ! sign reverses true and false."))

    predict(lang, "r2_q08", "hermit", ("Tři misky u prahu", "Three bowls on the doorstep"),
            ("Poustevník značí misky čísly. Co program vypíše pro misku se značkou 0? Ve výrazu `switch` zápis `case číslo -> hodnota` určí hodnotu pro jedno číslo a `default` platí pro všechna ostatní.",
             "The hermit marks bowls with numbers. What does he print for the broken mark numbered 0? In a switch expression, `case number -> value` selects one option and `default` covers the rest."),
            'int znak = 0;\nString miska = switch (znak) {\n    case 1 -> "voda";\n    case 2 -> "zrni";\n    default -> "prazdna";\n};\nIO.println(miska);', "prazdna",
            ("Hledej větev přesně pro 0.", "Look for a branch that matches 0 exactly."))

    exercise(lang.write, "r2_q09", "ranger", ("Stezka podle zářezu", "A trail by its notch"),
             ("Vela řeže do směrovky 1 pro sever, 2 pro jih a 3 pro západ. Vrať přesně `sever`, `jih`, `zapad`. Při každém jiném čísle vrať `neznamy`.",
              "Vela cuts 1 for north, 2 for south and 3 for west into the signpost. Return exactly `sever` (north), `jih` (south) or `zapad` (west). For any other number return `neznamy` (unknown)."),
             "String smer(int zarez)", 'return "neznamy";',
             'return switch (zarez) {\n    case 1 -> "sever";\n    case 2 -> "jih";\n    case 3 -> "zapad";\n    default -> "neznamy";\n};',
             [([1], "sever"), ([2], "jih"), ([3], "zapad")], [([0], "neznamy"), ([-1], "neznamy")],
             ("Každý zářez se porovnává se stejnou hodnotou. Jeden switch může obsloužit všechny možnosti.", "Every choice checks the same value. One switch can cover all the choices."),
             scene=("Na směrovce je {0}. Vela čte {result}.", "The signpost says {0}. Vela reads {result}.",
                    "Neznámé značky nemají směr.", "Unknown marks give no direction."),
             similar=(("Miska pro ptáky", "A bowl for birds"), 'return switch (cislo) { case 7 -> "zrni"; default -> "voda"; };',
                      ("Výraz switch může přímo vyrobit návratovou hodnotu.", "A switch expression can produce the return value directly.")))

    exercise(lang.modify, "r2_q10", "scout", ("Přednost u lávky", "Priority at the footbridge"),
             ("Zvěd pouští přes lávku vozíky do 8 pytlů včetně. Změň pravidlo. Uzavřenou lávkou nesmí nikdo, otevřenou mohou vozíky s nejvýše osmi pytli nebo s lékem bez ohledu na počet pytlů.",
              "The scout allows carts with up to 8 sacks onto the footbridge. Change the rule. Nobody crosses a closed bridge. When open, carts can cross with at most eight sacks or if carrying medicine, regardless of sack count."),
             "boolean prejezd(int pytle, boolean lek, boolean otevrena)", "return pytle <= 8;",
             "return otevrena && (pytle <= 8 || lek);",
             [([8, False, True], True), ([11, True, True], True), ([2, False, False], False)],
             [([9, False, True], False), ([15, True, False], False)],
             ("Podmínku, která platí pro všechny vozíky, vyhodnoť samostatně.", "Treat the condition that applies to all carts separately."))

    hack(lang, "r2_q11", "woodcutter", ("Kouzlo proti třískám", "The splinter drill"),
         ("Dřevorubec pouští z dřevěné makety třísky jako cvičné střely. Změň [EDIT], aby tě střela minula. První hodnota v `new Spell` říká, jestli střela zasáhne.",
          "The woodcutter lets a wooden dummy fire splinters as practice bolts. Change [EDIT] so the bolt misses you. The first value in `new Spell` says whether it hits."),
         "triska", code("""
             Spell triska(Target hrac, Target maketa) {
                 int vzdalenost = 4;
                 boolean zasah = vzdalenost <= 4; // [EDIT]
                 return new Spell(zasah, 8, Element.EARTH, hrac);
             }
         """), "boolean zasah = vzdalenost <= 4;", "boolean zasah = vzdalenost < 4;",
         ("Vzdálenost je přesně na hranici porovnání.", "The distance is exactly at the comparison boundary."))

    demo(lang, "r2_s1", "hermit", ("Kontrola mokré značky", "Checking a wet mark"),
         ("Poustevník čte šipku až na suché destičce. U && se pravá část vyhodnotí, jen když platí levá. Všimni si, že se slovo `ctu` nevypíše.",
          "The hermit reads an arrow only when its board is dry. With &&, the right side is evaluated only if the left is true. Notice that `ctu` is never printed."),
         'boolean sucha = false;\nIO.println(sucha && ctu());', "false",
         prefix='boolean ctu() {\n    IO.println("ctu");\n    return true;\n}\n\n')
    predict(lang, "r2_s2", "scout", ("Hvízdnutí na druhém břehu", "A whistle across the ford"),
            ("Zvěd sáhne po píšťalce, jen když nemá po ruce lucernu. Napiš přesně a ve správném pořadí všechny řádky, které program vypíše. U || se pravá část zkouší, až když levá neplatí.",
             "The scout reaches for the whistle only when no lantern is handy. Write every line in order. With ||, the right side is tried only when the left is false."),
            "boolean lucerna = false;\nIO.println(lucerna || hvizd());", "hvizd\ntrue",
            ("Podívej se, jestli se při tomto vstupu vůbec zavolá hvizd().", "Check whether hvizd() is called with this input."),
            prefix='boolean hvizd() {\n    IO.println("hvizd");\n    return true;\n}\n\n')

    field(lang, 2, ("Tichý vstup povol až od 12 hodin včetně.", "Allow quiet entry from hour 12 inclusive."),
          "boolean tichyVstup(int hodina)", "return hodina > 12;", "return hodina >= 12;",
          [([12], True), ([14], True)], [([11], False)])
    field(lang, 2, ("Otevři víko jen s klíčem a bez závory.", "Open the lid only with a key and no latch."),
          "boolean viko(boolean klic, boolean zavora)", "return klic && zavora;", "return klic && !zavora;",
          [([True, False], True), ([True, True], False)], [([False, False], False)])
    field(lang, 2, ("Vrať nosnost 3 pro vlhkost alespoň 6. Při nižší vlhkosti vrať 7.",
                    "Return a load limit of 3 for moisture of at least 6. At lower moisture, return 7."),
          "int silaSnury(int vlhkost)", "return vlhkost > 6 ? 3 : 7;", "return vlhkost >= 6 ? 3 : 7;",
          [([8], 3), ([5], 7)], [([6], 3)])
    field(lang, 2, ("Zvon udeří při nárazu nebo zatáhnutí. Vrať, zda udeří.", "The bell rings when bumped or pulled. Return whether it rings."),
          "boolean zvoni(boolean naraz, boolean tah)", "return naraz && tah;", "return naraz || tah;",
          [([True, False], True), ([False, True], True)], [([False, False], False), ([True, True], True)])
    field(lang, 2, ("Vrať kód 6 jen pro žeton číslo 3. Pro ostatní vrať 0.", "Return code 6 only for token number 3. Otherwise return 0."),
          "int kodZetonu(int cislo)", "return switch (cislo) { case 6 -> 6; default -> 0; };",
          "return switch (cislo) { case 3 -> 6; default -> 0; };",
          [([3], 6), ([1], 0)], [([6], 0)])
