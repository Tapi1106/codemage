"""Bažina: čtení polí, růst seznamu a skládání textu."""
from kit import code
from java._pisarna import cases, demo, exercise, field, hack, predict


def fill(lang):
    demo(lang, "r5_d1", "witch", ("Hloubky u tří kůlů", "Depths at three stakes"),
         ("Runa uloží měření do `int[]`. Pozice začínají nulou, takže `hloubky[0]` je první hodnota. Počet hodnot je `hloubky.length`.",
          "Runa saves soundings in an `int[]`. Positions start at zero, so `hloubky[0]` is the first value. The number of values is `hloubky.length`."),
         "int[] hloubky = {3, 8, 6};\nIO.println(hloubky[0]);\nIO.println(hloubky.length);", "3\n3")

    predict(lang, "r5_q01", "fisher", ("Obsazená oka sítě", "Occupied mesh squares"),
            ("Rybář zapisuje obsazenost tří ok. Jaká čísla vypíše po uvolnění prostředního oka? Klidně si nakresli tři políčka s indexy 0, 1, 2.",
             "The fisher records occupancy in three mesh squares. Which numbers are printed after clearing the middle square? Try drawing three boxes numbered 0, 1, 2."),
            "int[] oka = {2, 5, 1};\noka[1] = 0;\nIO.println(oka[1]);\nIO.println(oka[2]);", "0\n1",
            ("Přiřazení do jednoho políčka nemění ostatní.", "Assigning to one slot leaves the others alone."))

    exercise(lang.write, "r5_q02", "ferryman", ("Poslední bezpečná mělčina", "The last safe shoal"),
             ("Převozník měří hloubku podél břehu. Vrať index posledního měření, které ukazuje aspoň 6. Pokud není bezpečné žádné místo nebo je pole prázdné, vrať -1.",
              "The ferryman measures depth along the bank. Return the index of the last reading at least 6. Return -1 if no place is safe or the array is empty."),
             "int melcina(int[] hloubky)", "return -1;",
             "for (int i = hloubky.length - 1; i >= 0; i--) {\n    if (hloubky[i] >= 6) { return i; }\n}\nreturn -1;",
             [([[6, 8, 3]], 1), ([[4, 6, 9]], 2)], [([[]], -1), ([[5]], -1), ([[6]], 0)],
             ("Začni tam, kde hledáš výsledek, a skonči u prvního vyhovujícího bodu.", "Start where you want the answer and stop at the first qualifying point."))

    exercise(lang.write, "r5_q03", "trader", ("Dva sousední koše", "Two neighbouring baskets"),
             ("Obchodník chce spojit dva sousední koše s nejvyšším součtem hmotností. Vrať tento součet. Hmotnosti jsou nezáporné. S méně než dvěma koši vrať 0.",
              "The trader wants the two neighbouring baskets with the greatest combined weight. Return that sum. Weights are non-negative. With fewer than two baskets, return 0."),
             "int dvojiceKosu(int[] kosiky)", "return 0;",
             "int nej = 0;\nfor (int i = 1; i < kosiky.length; i++) {\n    int vaha = kosiky[i - 1] + kosiky[i];\n    if (vaha > nej) { nej = vaha; }\n}\nreturn nej;",
             [([[8, 1, 9, 7]], 16), ([[6, 5, 1]], 11)], [([[]], 0), ([[4]], 0), ([[4, 3]], 7)],
             ("U každého koše po prvním se podívej i na jeho levého souseda.", "For every basket after the first, look at its neighbour on the left."))

    exercise(lang.fix, "r5_q04", "fisher", ("Kbelík bez víka", "A bucket without a lid"),
             ("Rybář má pole úlovků. Metoda má vrátit, v kolika kbelících je aspoň jedna ryba. Oprav hranici cyklu, aby fungovalo i prázdné pole.",
              "The fisher has an array of catches. The method should count non-empty buckets, meaning those with more than zero fish. Fix the loop bound so it also works for an empty array."),
             "int plneKbeliky(int[] ryby)",
             "int n = 0;\nfor (int i = 0; i <= ryby.length; i++) {\n    if (ryby[i] > 0) { n++; }\n}\nreturn n;",
             "int n = 0;\nfor (int i = 0; i < ryby.length; i++) {\n    if (ryby[i] > 0) { n++; }\n}\nreturn n;",
             [([[0, 2, 1]], 2), ([[4, 0]], 1)], [([[]], 0), ([[0]], 0)],
             ("Délka pole je o jedna větší než index posledního prvku.", "The array length is one larger than the last index."))

    exercise(lang.write, "r5_q05", "witch", ("Sběr stříbrných listů", "Gathering silver leaves"),
             ("Runa má u každého košíku napsáno, kolik je v něm stříbrných listů, a zajímají ji jen košíky s aspoň třemi. Vrať jen jejich počty v původním pořadí jako `ArrayList<Integer>`. Přidávej přes `seznam.add(hodnota)`. Bez vhodných košíků vrať prázdný seznam.",
              "Runa has noted the number of silver leaves in each basket and cares only about baskets with at least three. Return only those counts in their original order as an `ArrayList<Integer>`. Append with `seznam.add(value)`. Return an empty list if no baskets qualify."),
             "ArrayList<Integer> stribrneListy(int[] pocty)", "return new ArrayList<>();",
             "ArrayList<Integer> vyber = new ArrayList<>();\nfor (int pocet : pocty) {\n    if (pocet >= 3) { vyber.add(pocet); }\n}\nreturn vyber;",
             [([[4, 1, 3, 7]], [4, 3, 7]), ([[2, 5]], [5])], [([[]], []), ([[0, 2]], []), ([[3, 3]], [3, 3])],
             ("Během čtení pole ještě nevíš, jak bude výsledek dlouhý. Seznam může růst.", "You do not know the final length when you start reading. A list can grow."))

    predict(lang, "r5_q06", "trader", ("Druhý zápis na váze", "The second weighing"),
            ("Obchodník ukládá vážení do seznamu. `add` připíše další hodnotu a `get` čte od nuly jako pole. Jaké bude druhé zapsané vážení a kolik jich je?",
             "The trader records weights in a list. `add` appends a value and `get` reads from index zero like an array. What is the second weight and how many entries are there?"),
            "ArrayList<Integer> vahy = new ArrayList<>();\nvahy.add(6);\nvahy.add(9);\nvahy.add(4);\nIO.println(vahy.get(1));\nIO.println(vahy.size());",
            "9\n3", ("U velikosti počítej zapsané hodnoty, u čtení počítej od nuly.", "Count entries for the size and count from zero for the index."))

    exercise(lang.write, "r5_q07", "witch", ("Přečti mlžné značky", "Reading mist marks"),
             ("Runa má na pásku ASCII značky. Vrať počet malých `m`. `text.length()` vrátí délku textu a `text.charAt(i)` znak na místě i. Velké M nepočítej, prázdný text má výsledek 0.",
              "Runa has ASCII marks on a strip. Return the number of lowercase `m` characters. `text.length()` gives the length and `text.charAt(i)` reads character i. Ignore uppercase M. The empty string gives 0."),
             "int mlha(String text)", "return 0;",
             "int n = 0;\nfor (int i = 0; i < text.length(); i++) {\n    if (text.charAt(i) == 'm') { n++; }\n}\nreturn n;",
             [(["mom"], 2), (["MmM"], 1)], [([""], 0), (["MpP"], 0), (["m"], 1)],
             ("Jeden znak se v Javě zapisuje v apostrofech. Hledej jen přesnou shodu.", "Java writes a single character in single quotes. Look for an exact match."))

    exercise(lang.fix, "r5_q08", "ferryman", ("Okraj plavební značky", "Trimming a channel marker"),
             ("Převozník dostává popis se dvěma okrajovými značkami. Odřízni první i poslední znak. Vstup má alespoň dva znaky ASCII. Dva okraje bez popisu mají dát prázdný text.",
              "The ferryman receives a label with a border mark at each end. Remove its first and last characters. The input has at least two ASCII characters. A pair of borders with no label gives an empty string."),
             "String bezOkraje(String popis)", "return popis.substring(1, popis.length());",
             "return popis.substring(1, popis.length() - 1);",
             [(["[Brod]"], "Brod"), (["*A*"], "A")], [(["[]"], "")],
             ("Konec v substring se nečte. Musí tedy ukázat právě na poslední znak.", "The end position in substring is excluded. It must point at the final character."))

    lang.parsons("r5_q09", "runesmith", ("Otisk na proužku", "An imprint on a strip"),
                 ("Runař zapíše jeden znak `x` za každou hotovou pečeť. Poskládej metodu pro nezáporný počet pečetí. StringBuilder sbírá kousky pomocí append, na konci je toString spojí do textu.",
                  "The runesmith writes one `x` for each completed seal. Arrange the method for a non-negative number of seals. StringBuilder gathers pieces with append, then toString produces the text."),
                 entry="otisk", lines=["String otisk(int peceti) {", "    StringBuilder zapis = new StringBuilder();",
                   "    for (int i = 0; i < peceti; i++) {", "        zapis.append('x');", "    }", "    return zapis.toString();", "}"],
                 distractors=["        zapis.append(peceti);"],
                 tests=cases([([3], "xxx"), ([1], "x")], [([0], ""), ([5], "xxxxx")]),
                 hints=[("Zápis vznikne před cyklem. Přidává se do něj v každém průchodu.", "Create the record before the loop and append to it on each pass.")])

    exercise(lang.write, "r5_q10", "runesmith", ("Nerovnoměrná dlaždicová mapa", "A map with uneven rows"),
             ("Runař vyryl hloubky do řádků, které mohou mít různou délku. Vrať počet záporných čísel v celé mřížce `int[][]`. Prázdný řádek ani prázdná mřížka nic nepřidají.",
              "The runesmith has engraved depths in rows of varying lengths. Return the number of negative values in the whole `int[][]` grid. An empty row or grid contributes nothing."),
             "int propadlaDlazba(int[][] radky)", "return 0;",
             "int pocet = 0;\nfor (int[] radek : radky) {\n    for (int v : radek) {\n        if (v < 0) { pocet++; }\n    }\n}\nreturn pocet;",
             [([[[1, -3], [-1], [6, -2, 0]]], 3), ([[[], [-7, 0]]], 1)], [([[]], 0), ([[[0], []]], 0)],
             ("Vnější cyklus čte celé řádky, vnitřní jejich hodnoty.", "The outer loop reads rows, the inner loop reads their values."))

    exercise(lang.modify, "r5_q11", "fisher", ("Známky na vrších sítí", "Tags along the tops of nets"),
             ("Rybář zatím přečte jen první značku v první řadě sítě. Uprav metodu, aby sečetla první značky všech řad. Prázdné řádky přeskoč. Prázdná mřížka vrátí 0.",
              "The fisher currently reads only the first tag in the first row of a net. Change the method to add up the first tag of every row. Skip empty rows. An empty grid gives 0."),
             "int okrajeSiti(int[][] radky)", "if (radky.length == 0 || radky[0].length == 0) { return 0; }\nreturn radky[0][0];",
             "int soucet = 0;\nfor (int[] radek : radky) {\n    if (radek.length != 0) { soucet += radek[0]; }\n}\nreturn soucet;",
             [([[[4, 5], [2, 9]]], 6), ([[[], [7]]], 7)], [([[]], 0), ([[[], []]], 0)],
             ("Každý řádek má vlastní délku. Z prvků neprázdného řádku tě zajímá jediný.", "Every row has its own length. Only one element of a non-empty row matters."))

    hack(lang, "r5_q12", "runesmith", ("Kouzlo z tabulky run", "A spell from the rune table"),
         ("Runař zkouší střelu se silou vybranou z tabulky 9, 0, 4. Změň jen [EDIT], aby tě neporanila.",
          "The runesmith tests a bolt whose strength comes from a table containing 9, 0, 4. Change only [EDIT] so it cannot harm you."),
         "tabulkaRun", code("""
             Spell tabulkaRun(Target hrac, Target runar) {
                 int[] sily = {9, 0, 4};
                 int pole = 0; // [EDIT]
                 return new Spell(true, sily[pole], Element.ICE, hrac);
             }
         """), "int pole = 0;", "int pole = 1;",
         ("Nulová síla neleží na indexu nula. Index a hodnota jsou dvě různé věci.", "Zero strength is not necessarily at index zero. Index and value are separate."))

    predict(lang, "r5_q13", "witch", ("Měkké okraje svitku", "The soft edges of a scroll"),
            ("Runa skládá štítek z vnitřků dvou popisů. Co přesně vypíše? Jen jeden z řádků `append` přidává oddělovač.",
             "Runa makes a label from the middle of two captions. What exactly does it print? Only one `append` line adds a separator."),
            'StringBuilder zapis = new StringBuilder();\nzapis.append("[mlha]".substring(1, 5));\nzapis.append("/");\nzapis.append("[dno]".substring(1, 4));\nIO.println(zapis.toString());',
            "mlha/dno", ("U každého řezu odpočítej první i vyloučený koncový index.", "For each slice, identify the included start and excluded end."))

    field(lang, 5, ("Vrať poslední číslo neprázdného pole.", "Return the last number of a non-empty array."),
          "int koncovyZnak(int[] znacky)", "return znacky[0];", "return znacky[znacky.length - 1];",
          [([[3, 7]], 7), ([[6, 1, 4]], 4)], [([[9]], 9)])
    field(lang, 5, ("Vrať, kolik znaků má text ASCII bez své první značky. Text má aspoň jeden znak.",
                    "Return the length of ASCII text excluding the first mark. The text has at least one character."),
          "int delkaBezZnacky(String zapis)", "return zapis.length();", "return zapis.length() - 1;",
          [(["*sul"], 3), (["#ab"], 2)], [(["#"], 0)])
    field(lang, 5, ("Přidej hodnotu do seznamu a vrať počet jeho položek.", "Append a value to the list and return its item count."),
          "int pridej(ArrayList<Integer> seznam, int hodnota)", "return seznam.size();",
          "seznam.add(hodnota);\nreturn seznam.size();", [([[1, 2], 8], 3), ([[5], 0], 2)], [([[], 7], 1)])
    field(lang, 5, ("Vrať, kolik čísel má druhý řádek mřížky. Mřížka má aspoň dva řádky.", "Return how many numbers the second row holds. The grid has at least two rows."),
          "int druhaSirka(int[][] radky)", "return radky[0].length;", "return radky[1].length;",
          [([[[1], [2, 3]]], 2), ([[[], [2]]], 1)], [([[[1, 2], []]], 0)])
    field(lang, 5, ("Obal popis kulatými závorkami, i když je prázdný.", "Wrap the label in round brackets, even when it is empty."),
          "String ramTextu(String text)", 'StringBuilder b = new StringBuilder("(");\nb.append(text);\nreturn b.toString();',
          'StringBuilder b = new StringBuilder("(");\nb.append(text);\nb.append(")");\nreturn b.toString();',
          [(["sul"], "(sul)"), (["a b"], "(a b)")], [([""], "()")])
