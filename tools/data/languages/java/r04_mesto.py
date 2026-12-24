"""Město: pomocné metody, přetížení a rekurze."""
from kit import code, io
from java._pisarna import demo, exercise, field, hack, method, predict


def fill(lang):
    demo(lang, "r4_d1", "librarian", ("Stejný výpočet pro dva listy", "One calculation for two folios"),
         ("Lexa dala výpočet, na kterou polici list patří, do vlastní metody. `police(7)` předá číslo 7 jako parametr. Hodnota z `return` pak putuje do výpisu.",
          "Lexa puts the calculation of which shelf a folio belongs on into its own method. `police(7)` passes 7 as the parameter. The value from `return` goes into the printout."),
         "IO.println(police(7));\nIO.println(police(12));", "1\n3",
         prefix=method("int police(int listy)", "return listy / 4;") + "\n")

    predict(lang, "r4_q01", "scribe", ("Zapůjčené číslo listu", "A borrowed folio number"),
            ("Písař předá číslo pomocné metodě, která ho uvnitř změní. Jak dopadnou oba výpisy? Parametr typu int je vlastní místní proměnná s kopií hodnoty.",
             "The scribe passes a number to a helper that changes it internally. What do the two lines show? An int parameter is a local variable holding a copy of the value."),
            "int list = 6;\nIO.println(posun(list));\nIO.println(list);", "10\n6",
            ("Sleduj zvlášť `list` v main a `list` v posun.", "Track `list` in main and `list` in posun separately."),
            prefix=method("int posun(int list)", "list += 4;\nreturn list;") + "\n")

    exercise(lang.write, "r4_q02", "alchemist", ("Dva nálevy", "Two infusions"),
             ("Alchymistka má hotovou metodu `suchyZbytek`, která spočítá, kolik gramů zbude po odpaření. V metodě `spojNalevy` vrať součet zbytků obou nálevů. Zbytek je původní hmotnost minus odpar, nejméně nula.",
              "The alchemist has a working `suchyZbytek` method for the grammes left after evaporation. In `spojNalevy` return the sum for both infusions. The remainder is the original weight minus evaporation, with a minimum of zero."),
             "int spojNalevy(int prvni, int druhy, int odpar)", "return 0;",
             "return suchyZbytek(prvni, odpar) + suchyZbytek(druhy, odpar);",
             [([13, 9, 4], 14), ([3, 10, 4], 6)], [([4, 1, 4], 0), ([0, 7, 0], 7)],
             ("Hranici nuly uplatni na každý nálev zvlášť.", "Apply the zero bound to each infusion separately."),
             prefix=method("int suchyZbytek(int hmotnost, int odpar)", "return hmotnost > odpar ? hmotnost - odpar : 0;") + "\n")

    exercise(lang.fix, "r4_q03", "architect", ("Záměna plánu a skutečnosti", "Plan and survey mixed up"),
             ("Architekt porovnává šířku domu s plánem. Pomocná metoda odečítá plán od naměřené šířky. Oprav volání, aby rozdíl byl kladný jen u širšího domu a při shodě nulový.",
              "The architect checks a house width against the plan. The helper subtracts the plan from the measured width. Fix the call so the difference is positive only if the house is wider and zero when widths match."),
             "int odchylka(int plan, int skutecnost)", "return rozdil(plan, skutecnost);", "return rozdil(skutecnost, plan);",
             [([10, 13], 3), ([10, 7], -3)], [([10, 10], 0)],
             ("Porovnej pořadí parametrů u obou metod a u volání.", "Compare the parameter order in both methods and in the call."),
             prefix=method("int rozdil(int mereni, int norma)", "return mereni - norma;") + "\n")

    predict(lang, "r4_q04", "messenger", ("Stužka v jedné nebo dvou barvách", "One-colour or two-colour ribbon"),
            ("Posel má dvě metody stejného jména. Jedna bere jednu barvu, druhá dvě. Jaké řádky se vypíší? Java vybere správnou z nich (říká se tomu přetížení) podle počtu a typů argumentů.",
             "The messenger has two methods with the same name. One takes one colour and the other takes two. Which lines are printed? Java chooses an overload by argument count and types."),
            'IO.println(stuzka("zelena"));\nIO.println(stuzka("bila", "modra"));', "zelena\nbila/modra",
            ("Nejdřív přiřaď každé volání k hlavičce se správným počtem hodnot.", "Match each call to the signature with the right number of values."),
            prefix=method("String stuzka(String barva)", "return barva;") + "\n" +
            method("String stuzka(String prvni, String druha)", 'return prvni + "/" + druha;') + "\n")

    exercise(lang.blanks, "r4_q05", "librarian", ("Neoznačené svitky", "Unmarked scrolls"),
             ("Lexa při zápisu bez čísla používá výchozí polici 3. Doplň volání `zapis`, aby metoda vrátila stejný štítek jako plný zápis na polici 3. Text může být prázdný.",
              "Lexa uses shelf 3 when no shelf is given. Complete the call to `zapis` so the method returns the same label as the full entry on shelf 3. The text may be empty."),
             "String bezPolice(String svitek)", "return zapis(svitek, ____);", "return zapis(svitek, 3);",
             [(["mapa"], "3/mapa"), (["rejstrik"], "3/rejstrik")], [([""], "3/")],
             ("Dlouhá metoda už umí sestavit celý štítek.", "The longer method already knows how to build the entire label."),
             prefix=method("String zapis(String svitek, int police)", 'return police + "/" + svitek;') + "\n")

    exercise(lang.write, "r4_q06", "messenger", ("Stálá výplata za výjezd", "A fixed departure payment"),
             ("Posel dostává za každý výjezd dvě mince a k tomu jednou příplatek `navic`. Napiš metodu `vyplata`, která k základu za `jizdy` výjezdů (spočítá ho hotová metoda `zaklad`) přičte příplatek. Příplatek dostane i bez výjezdu.",
              "The messenger earns two coins per trip plus a one-off bonus `navic`. Write `vyplata` to add the bonus to the base pay for `jizdy` trips, which the supplied `zaklad` method calculates. He still receives the bonus with no trips."),
             "int vyplata(int jizdy, int navic)", "return 0;", "return zaklad(jizdy) + navic;",
             [([3, 4], 10), ([1, 9], 11)], [([0, 5], 5), ([4, 0], 8)],
             ("Pomocná metoda má použít jen počet výjezdů. Příplatek patří až do celkové částky.", "The helper uses only the trip count. Add the bonus to the total once."),
             prefix=method("int zaklad(int jizdy)", "return jizdy * 2;") + "\n")

    exercise(lang.write, "r4_q07", "scribe", ("Protokol pro velkou pečeť", "A docket for the great seal"),
             ("Písař píše na protokol písmeno `P` a číslo pečeti. Od čísla 100 přidává na konec `!`, menším číslům stačí jednoduchý štítek z připravené metody `pecet`. Na hranici 100 vykřičník patří.",
              "The scribe writes the letter `P` and the seal number on a docket. From 100 up he appends `!`, while lower numbers get the plain label from the supplied `pecet` helper. Include the exclamation mark at 100."),
             "String protokol(int cislo)", 'return "";', 'return cislo >= 100 ? pecet(cislo) + "!" : pecet(cislo);',
             [([12], "P12"), ([117], "P117!")], [([100], "P100!"), ([99], "P99")],
             ("První část štítku má stejný tvar na obou stranách hranice.", "The first part of the label has the same form on either side of the threshold."),
             prefix=method("String pecet(int cislo)", 'return "P" + cislo;') + "\n")

    predict(lang, "r4_q08", "architect", ("Hromada podpěr", "A stack of props"),
            ("Architekt rozebírá hromadu po jedné podpěře. Metoda volá samu sebe s menším počtem, to je rekurze. Jaké číslo vyjde po návratu ze všech volání?",
             "The architect takes a stack apart one prop at a time. The method calls itself with a smaller count, which is recursion. What number is printed after the calls return?"),
            "IO.println(podpery(3));", "7",
            ("Začni návratem při nule a vrať se přes každé čekající přičtení.", "Start at the return for zero, then work back through each pending addition."),
            prefix=method("int podpery(int n)", "if (n == 0) { return 1; }\nreturn 2 + podpery(n - 1);") + "\n")

    exercise(lang.write, "r4_q09", "librarian", ("Přečti poslední cifry", "Reading the final digits"),
             ("Lexa chce sečíst všechny liché cifry nezáporného inventárního čísla. Pro nulu vrať 0. Zpracuj jednu cifru a zbytek předej dalšímu volání nebo pokračuj v cyklu.",
              "Lexa wants the sum of all odd digits of a non-negative inventory number. Return 0 for zero. Handle one digit and pass the rest to another call or continue in a loop."),
             "int licheCifry(int cislo)", "return 0;",
             "if (cislo == 0) { return 0; }\nint cifra = cislo % 10;\nreturn (cifra % 2 == 1 ? cifra : 0) + licheCifry(cislo / 10);",
             [([1372], 11), ([50], 5)], [([0], 0), ([246], 0), ([9], 9)],
             ("Dělením deseti zkrátíš problém o poslední cifru.", "Dividing by ten removes the final digit from the problem."))

    exercise(lang.fix, "r4_q10", "scribe", ("Příliš hluboká pečeť", "A seal pressed too deep"),
             ("Písař hněte vosk a každým stlačením sníží jeho sílu na polovinu, zlomek zahodí. Jakmile má vosk sílu 1, skončí. Vrať počet stlačení pro počáteční sílu aspoň 1. Oprav místo, kde má rekurze skončit.",
              "The scribe kneads wax and each press halves its thickness, dropping any fraction. He stops once the thickness is 1. Return the number of presses for a starting value of at least 1. Fix the recursive stopping point."),
             "int hneteni(int sila)", "if (sila == 0) { return 0; }\nreturn 1 + hneteni(sila / 2);",
             "if (sila == 1) { return 0; }\nreturn 1 + hneteni(sila / 2);",
             [([8], 3), ([3], 1)], [([1], 0), ([2], 1)],
             ("Při síle jedna už písař nehněte.", "At strength one the scribe has already stopped."))

    exercise(lang.write, "r4_q11", "alchemist", ("Rozlití tinktury", "Sharing the tincture"),
             ("Alchymistka lije do první lahvičky jednu kapku, do každé další o dvě víc. Vrať celkový počet kapek pro nula až dvacet lahviček. Bez lahviček nespotřebuje nic.",
              "The alchemist pours one drop into the first vial and two more into each successive vial. Return the total number of drops for zero to twenty vials. No vials use no drops."),
             "int kapky(int lahvicky)", "return 0;",
             "if (lahvicky == 0) { return 0; }\nreturn (2 * lahvicky - 1) + kapky(lahvicky - 1);",
             [([3], 9), ([4], 16)], [([0], 0), ([1], 1)],
             ("Celý výdej jde rozdělit na poslední lahvičku a menší výdej před ní.", "Split the total into the last vial and the smaller batch before it."))

    exercise(lang.modify, "r4_q12", "messenger", ("Rozvoz přes všechny brány", "Deliveries through all gates"),
             ("Posel objíždí brány od čísla `brana` dolů až po bránu 1, ale metoda ohlásí jen tu první. Uprav ji, aby rekurzí složila celou trasu jako text, například `3>2>1`. Za poslední bránou už šipka není. Pro 0 vrať prázdný text.",
              "The messenger visits the gates from number `brana` down to gate 1, but the method reports only the first one. Change it to build the whole route as text using recursion, for example `3>2>1`. No arrow follows the last gate. For 0 return empty text."),
             "String rozvoz(int brana)", 'return "" + brana;', 'if (brana == 0) { return ""; }\nif (brana == 1) { return "1"; }\nreturn brana + ">" + rozvoz(brana - 1);',
             [([3], "3>2>1"), ([1], "1")], [([0], "", "žádná brána"), ([5], "5>4>3>2>1")],
             ("Celá trasa je první brána, šipka a kratší trasa, která začíná o bránu níž.", "The whole route is the first gate, an arrow and the shorter route starting one gate lower."))

    lang.program("r4_program", None, ("Noční sklad lístků", "Night ticket store"),
                 ("Sklad čte na prvním řádku nezáporný počet lístků a na druhém kladnou velikost balíčku. Vypiš počet plných balíčků, lomítko a počet volných lístků na jednom řádku bez mezer. `Integer.parseInt(IO.readln())` přečte řádek jako celé číslo.",
                  "The store reads a non-negative ticket count on the first line and a positive pack size on the second. Print the number of full packs, a slash, then the loose tickets on one line with no spaces. `Integer.parseInt(IO.readln())` reads a line as an integer."),
                 starter=method("void main()", 'int listky = Integer.parseInt(IO.readln());\nint balik = Integer.parseInt(IO.readln());\nIO.println("0/0");'),
                 solution=method("void main()", 'int listky = Integer.parseInt(IO.readln());\nint balik = Integer.parseInt(IO.readln());\nIO.println((listky / balik) + "/" + (listky % balik));'),
                 tests=[io("37\n8\n", "4/5\n"), io("21\n7\n", "3/0\n"), io("2\n5\n", "0/2\n", False), io("0\n5\n", "0/0\n", False)],
                 hints=[("První číslo ve výpisu počítá balíčky. Druhé počítá kousky mimo ně.",
                         "The first number counts packs. The second counts pieces outside them.")])

    hack(lang, "r4_q13", "architect", ("Nepřesné zaměření chrliče", "The gargoyle's faulty aim"),
         ("Architekt zkouší chrlič, který si volá metodu pro výběr cíle. Změň argument na řádku [EDIT], aby chrlič vrátil střelu na sebe. Cíle mohou být buď `hrac`, nebo `chrlic`.",
          "The architect tests a gargoyle that calls a method to select a target. Change the argument on the [EDIT] line so the gargoyle fires back at itself. Targets are either `hrac` or `chrlic`."),
         "vyboj", code("""
             Target cil(Target vybrany) {
                 return vybrany;
             }

             Spell vyboj(Target hrac, Target chrlic) {
                 Target zamereno = cil(hrac); // [EDIT]
                 return new Spell(true, 13, Element.ARCANE, zamereno);
             }
         """), "Target zamereno = cil(hrac);", "Target zamereno = cil(chrlic);",
         ("Metoda cil vrátí přesně objekt, který do ní vložíš.", "The cil method returns the same object you pass in."))

    field(lang, 4, ("Vrať trojnásobek vstupu, i když je záporný.", "Return three times the input, even when it is negative."),
          "int troji(int n)", "return kNasobek(3, 3);", "return kNasobek(n, 3);",
          [([4], 12), ([7], 21)], [([-1], -3)], prefix=method("int kNasobek(int a, int b)", "return a * b;") + "\n")
    field(lang, 4, ("Vrať štítek z pomocné metody s výchozím číslem 2.", "Return the label from the helper with default number 2."),
          "String predvolenyKod(String misto)", "return kodMista(misto, 0);", "return kodMista(misto, 2);",
          [(["roh"], "roh2"), (["stred"], "stred2")], [([""], "2")],
          prefix=method("String kodMista(String misto, int cislo)", "return misto + cislo;") + "\n")
    field(lang, 4, ("Vrať součet 1 až n. Pro n = 0 vrať 0.", "Return the sum from 1 to n. For n = 0 return 0."),
          "int scitani(int n)", "if (n == 0) { return 1; }\nreturn n + scitani(n - 1);",
          "if (n == 0) { return 0; }\nreturn n + scitani(n - 1);", [([3], 6), ([5], 15)], [([0], 0)])
    field(lang, 4, ("Sečti dvě nezávislé slevy. Každá sleva je polovina původní ceny zaokrouhlená dolů.",
                    "Add two independent discounts. Each discount is half its original price rounded down."),
          "int slevy(int prvni, int druha)", "return pul(prvni + druha);", "return pul(prvni) + pul(druha);",
          [([3, 5], 3), ([6, 8], 7)], [([1, 1], 0)], prefix=method("int pul(int cena)", "return cena / 2;") + "\n")
    field(lang, 4, ("Vrať číslo zmenšené o tři. Pomocná metoda výsledek vrací přes `return`, proměnnou volajícího sama nezmění.",
                    "Return the number reduced by three. The helper gives its result back with `return` and does not change the caller's variable."),
          "int zkrat(int delka)", "zmensi(delka);\nreturn delka;", "return zmensi(delka);",
          [([9], 6), ([3], 0)], [([0], -3)], prefix=method("int zmensi(int delka)", "return delka - 3;") + "\n")
