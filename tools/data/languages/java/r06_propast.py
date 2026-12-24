"""Propast: sdílené odkazy, obsahová rovnost a samostatné kopie."""
from kit import code, changed
from java._pisarna import demo, exercise, field, hack, method, predict


def fill(lang):
    demo(lang, "r6_d1", "warden", ("Dvě šňůrky k jedné lampě", "Two cords to one lantern"),
         ("Vesna dá stejnému poli dvě jména. Přiřazení `druha = prvni` kopíruje odkaz. Změnu přes jedno jméno uvidíš i při čtení přes druhé.",
          "Vesna gives one array two names. The assignment `druha = prvni` copies the reference. A change through one name is visible through the other."),
         "int[] prvni = {6, 8};\nint[] druha = prvni;\ndruha[0] = 2;\nIO.println(prvni[0]);", "2")

    predict(lang, "r6_q01", "collector", ("Dvě stejné rytiny", "Two matching engravings"),
            ("Sběratel dvakrát vyrobil znak s textem `A7`. Co vypíše srovnání odkazů a co srovnání obsahu? `new String` vyrobí nový objekt i pro stejný text.",
             "The collector makes two marks from the text `A7`. What do the reference comparison and the content comparison print? `new String` creates a fresh object even for identical text."),
            'String prvni = new String("A7");\nString druha = new String("A7");\nIO.println(prvni == druha);\nIO.println(prvni.equals(druha));', "false\ntrue",
            ("Dvě rytiny mohou nést stejný nápis, i když jde o jiné kusy.", "Two engravings can carry the same words on separate pieces."))

    exercise(lang.write, "r6_q02", "lamplighter", ("Přečti lampářův lístek", "Reading the lamplighter's slip"),
             ("Lampář dostane nápis na lístku, případně `null`, když lístek chybí. Vrať počet znaků ASCII nápisu, pro chybějící nebo prázdný lístek vrať 0.",
              "The lamplighter gets the writing from a slip, or `null` if no slip is present. Return its ASCII character count, or 0 for a missing or empty slip."),
             "int delkaListku(String text)", "return 0;", "return text == null ? 0 : text.length();",
             [(["smola"], 5), ([None], 0)], [([""], 0), (["a"], 1)],
             ("Na chybějícím objektu nejde zavolat metodu. Ověř ho před čtením délky.", "A missing object has no method to call. Check it before reading the length."))

    exercise(lang.blanks, "r6_q03", "warden", ("Povolenka k propasti", "A permit for the chasm"),
             ("Vesna pustí dál jen toho, kdo má na cedulce přesně text `VSTUP`. Doplň kontrolu tak, aby i chybějící cedulka `null` bezpečně vrátila false.",
              "Vesna only lets through a sign that reads exactly `VSTUP` (entry). Complete the check so a missing sign, `null`, safely returns false as well."),
             "boolean povoleno(String cedule)", 'return "VSTUP".____(cedule);', 'return "VSTUP".equals(cedule);',
             [(["VSTUP"], True), (["vstup"], False)], [([None], False), ([""], False), (["VSTUP "], False)],
             ("Zkus obsahové porovnání volat na textu, o kterém víš, že existuje.", "Call the content comparison on the text you know is present."))

    exercise(lang.fix, "r6_q04", "cartographer", ("Dvakrát zapsaný průchod", "A passage recorded twice"),
             ("Kartograf přepisuje značky do čistopisu. Stejná značka může přijít jako jiný objekt. Oprav porovnání obsahu dvou textů. Žádný z nich není `null`, mohou ale být prázdné.",
              "The cartographer copies marks into a clean ledger. The same mark may arrive as a different object. Fix the content comparison of two strings. Neither is `null`, but either may be empty."),
             "boolean shodnaZnacka(String leva, String prava)", "return new String(leva) == prava;", "return new String(leva).equals(prava);",
             [(["K18", "K18"], True), (["K18", "k18"], False)], [(["", ""], True), (["a", ""], False)],
             ("Znak == u textových objektů porovnává odkazy.", "The == operator compares references for strings."))

    exercise(lang.write, "r6_q05", "forger", ("Měkké přeměření", "A soft recalibration"),
             ("Kovářka přičte opravu `posun` ke každému měření v novém poli. Původní měření musí zůstat beze změny. Vrať nové hodnoty ve stejném pořadí, prázdný vstup dá prázdné pole.",
              "The smith adds correction `posun` to each measurement in a new array. The original measurements must remain intact. Return the new values in the same order. Empty input gives an empty array."),
             "int[] prepocet(int[] mereni, int posun)", "return new int[0];",
             "int[] novy = new int[mereni.length];\nfor (int i = 0; i < mereni.length; i++) {\n    novy[i] = mereni[i] + posun;\n}\nreturn novy;",
             [([[7, 4], -2], [5, 2]), ([[0, 3], 5], [5, 8])], [([[], 2], []), ([[1], 0], [1])],
             ("Připrav odlišné pole se stejnou délkou a piš jen do něj.", "Create a separate array of the same length and write only to it."))
    lang.quests["r6_q05"]["tests"].append(changed([[8, 3], 2], [[8, 3], 2], visible=False))

    predict(lang, "r6_q06", "lamplighter", ("Nový řádek po směně", "A new line after the shift"),
            ("Lampář drží první řádek pod dvěma jmény, pak jedno jméno přepíše odkazem na nový řádek. Co už po přepnutí uvidí v původním řádku?",
             "The lamplighter holds the first row under two names, then assigns one name to a new row. What does he see in the original row after the reassignment?"),
            "int[] noc = {7};\nint[] dalsi = noc;\ndalsi = new int[] {4};\ndalsi[0]++;\nIO.println(noc[0]);\nIO.println(dalsi[0]);", "7\n5",
            ("Nové přiřazení mění jméno, přes které najdeš pole, nikoli původní pole.", "The new assignment changes what the name refers to, leaving the original array alone."))

    exercise(lang.fix, "r6_q07", "collector", ("Chybějící cedulka v krabici", "A missing tag in the box"),
             ("Sběratel chce nejdřív přečíst aktuální cedulku a při null vzít náhradní. Metoda má vrátit náhradní text právě tehdy, když aktuální odkaz chybí. Prázdný text se bere jako platný.",
              "The collector wants to take the current tag first and the spare when it is null. Return the spare text exactly when the current reference is missing. An empty string is a valid tag."),
             "String skutecnyStitek(String aktualni, String nahradni)", "return aktualni != null ? nahradni : aktualni;",
             "return aktualni != null ? aktualni : nahradni;",
             [([None, "zaloha"], "zaloha"), (["horni", "zaloha"], "horni")], [(["", "zaloha"], ""), ([None, ""], "")],
             ("Ve výrazu s ? patří hned za otazník hodnota pro splněnou podmínku.", "In a ternary expression the value for a true condition comes immediately after ?."))

    lang.write("r6_q08", "cartographer", ("Oprava měřítka na místě", "Correcting the scale in place"),
               ("Kartograf chce posunout všechny výšky v původním poli o `oprava`. Metoda `void` nic nevrací a změna musí být vidět přes původní odkaz. Prázdné pole nemá co měnit.",
                "The cartographer wants all heights in the original array shifted by `oprava`. The `void` method returns nothing and the change must be visible via the original reference. An empty array requires no changes."),
               entry="posunVysky", starter=method("void posunVysky(int[] vysky, int oprava)", "// Uprav původní hodnoty."),
               solution=method("void posunVysky(int[] vysky, int oprava)",
                               "for (int i = 0; i < vysky.length; i++) {\n    vysky[i] += oprava;\n}"),
               tests=[changed([[3, 5], 2], [[5, 7], 2]), changed([[7, 4], -3], [[4, 1], -3]),
                      changed([[], 9], [[], 9], visible=False), changed([[9], 0], [[9], 0], visible=False)],
               hints=[("Změň prvek podle indexu. Celé pole ponech na původním odkazu.",
                       "Change each element by index. Keep working with the original array reference.")])

    overeni = method("boolean samostatnyPlan(ArrayList<Integer> vzor)", code("""
        ArrayList<Integer> kopie = planek(vzor);
        if (kopie == vzor || kopie.size() != vzor.size()) { return false; }
        for (int i = 0; i < vzor.size(); i++) {
            int kus = vzor.get(i);
            if (kopie.get(i) != kus) { return false; }
        }
        return true;
    """)) + "\n"
    lang.modify("r6_q09", "forger", ("Záložní plánek", "A spare plan"),
                ("Kovářka dosud vrací zákazníkovi přímo svůj plánek. Uprav metodu `planek`, aby vracela nový seznam se stejnými položkami ve stejném pořadí. I z prázdného seznamu vytvoř samostatnou kopii. Metoda `samostatnyPlan` kontroluje výsledek.",
                 "The smith currently hands the customer her own plan. Change `planek` so it returns a new list with the same items in the same order. Make a separate copy even when the list is empty. The `samostatnyPlan` method checks the result."),
                entry="samostatnyPlan",
                starter=overeni + method("ArrayList<Integer> planek(ArrayList<Integer> vzor)", "return vzor;"),
                solution=overeni + method("ArrayList<Integer> planek(ArrayList<Integer> vzor)",
                                          "ArrayList<Integer> kopie = new ArrayList<>();\nfor (int kus : vzor) { kopie.add(kus); }\nreturn kopie;"),
                tests=[{"args": args, "expect": True, "visible": visible}
                       for args, visible in (([[3, 9]], True), ([[1]], True), ([[]], False))],
                hints=[("Připrav nový seznam a postupně do něj přidej každou položku.",
                        "Create a new list and append each entry in turn.")])

    predict(lang, "r6_q10", "warden", ("Prázdné místo po značce", "A gap left by a marker"),
            ("Vesna svůj odkaz na značku nastaví na `null`. Jiná hlídka si ho ale předtím uložila. Co ukážou oba výpisy?",
             "Vesna sets her reference to a marker to `null`. Another guard saved it beforehand. What do the two lines show?"),
            'String znak = "A";\nString zaloha = znak;\nznak = null;\nIO.println(znak == null);\nIO.println(zaloha);', "true\nA",
            ("Přiřazení null samo nepřepíše obsah objektu ani jiná jména.", "Assigning null does not overwrite the object or any other names."))

    exercise(lang.blanks, "r6_q11", "cartographer", ("Dva záznamy jedné polohy", "Two records of one position"),
             ("Kartograf potřebuje porovnat dva volitelné texty. Vrať `true`, když mají stejný obsah nebo když chybí oba. Když je `null` jen jeden, vrať `false`. Část za || se vyhodnotí, jen když levá část neplatí.",
              "The cartographer needs to compare two optional strings. Return true for identical contents or if both are missing. Return false when exactly one is null. The expression after || is evaluated only if its left side is false."),
             "boolean stejnaPoloha(String a, String b)", "return a == b || (a ____ null && a.equals(b));",
             "return a == b || (a != null && a.equals(b));",
             [(["A3", "A3"], True), (["A3", None], False), ([None, "A3"], False)], [([None, None], True), (["", ""], True), (["A", "B"], False)],
             ("Než použiješ a.equals, potřebuješ mít jistotu, že a je text.", "Before calling a.equals, make sure a holds a string."))

    hack(lang, "r6_q12", "collector", ("Stín ve dvou lucernách", "A shadow in two lanterns"),
         ("Sběratelův stín čte sílu z políčka `jiskra[0]`. Označený řádek vybere, jestli následující zápis změní pole `jiskra`, nebo zálohu. Spoj odkazy tak, aby se vynulovala síla střely.",
          "The collector's shadow reads its strength from `jiskra[0]`. The marked line decides whether the next assignment changes the `jiskra` array or the spare. Link the references so the bolt's strength becomes zero."),
         "stin", code("""
             Spell stin(Target hrac, Target sberatel) {
                 int[] jiskra = {14};
                 int[] zaloha = {5};
                 int[] ovladac = zaloha; // [EDIT]
                 ovladac[0] = 0;
                 return new Spell(true, jiskra[0], Element.SHADOW, hrac);
             }
         """), "int[] ovladac = zaloha;", "int[] ovladac = jiskra;",
         ("Po změně jednoho prvku se musí nová hodnota ukázat i přes jméno jiskra.", "The changed element must be visible through the name jiskra as well."))

    field(lang, 6, ("Chybějící text nahraď slovem `nic`. Prázdný text ponech.",
                    "Replace a missing string with `nic`. Keep an empty string."),
          "String vypln(String text)", 'return text == null ? "" : text;', 'return text == null ? "nic" : text;',
          [([None], "nic"), (["kamen"], "kamen")], [([""], "")])
    field(lang, 6, ("Vrať `true`, jen když je text přesně `OK`. Pro `null` vrať `false`.", "Return `true` only if the text is exactly `OK`. Return `false` for `null`."),
          "boolean potvrzeno(String text)", 'return "OK" == text;', 'return "OK".equals(text);',
          [(["OK"], True), (["ok"], False)], [([None], False)])
    field(lang, 6, ("Vrať délku pole, nebo -1 u chybějícího pole. Prázdné pole existuje a má délku 0.",
                    "Return the array length, or -1 for a missing array. An empty array exists and has length 0."),
          "int delkaNeboNic(int[] cisla)", "return cisla.length;", "return cisla == null ? -1 : cisla.length;",
          [([None], -1), ([[4, 7]], 2)], [([[]], 0)])
    field(lang, 6, ("Vrať první text, pokud existuje. Jinak vrať druhý, i když je také null.",
                    "Return the first text if present. Otherwise return the second, even if it is null as well."),
          "String zalozniText(String a, String b)", "return a == null ? a : b;", "return a != null ? a : b;",
          [(["a", "b"], "a"), ([None, "b"], "b")], [([None, None], None), (["", "b"], "")])
    field(lang, 6, ("Vrať první hodnotu neprázdného pole zvětšenou o jedna.",
                    "Return the first value of a non-empty array increased by one."),
          "int oJednu(int[] puvodni)", "return puvodni[0];", "return puvodni[0] + 1;", [([[4, 8]], 5), ([[0]], 1)], [([[-1]], 0)])
