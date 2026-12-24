"""Věž: generické typy, lambdy, proudy a řazení."""
from kit import code, rule
from java._pisarna import demo, exercise, field, hack, predict


def fill(lang):
    demo(lang, "r8_d1", "archmage", ("Proud krystalů", "A stream of crystals"),
         ("Tobiáš promění seznam v proud přes `stream()`. Lambda `x -> x > 3` pro jeden krystal řekne, jestli ho propustit. `filter` se jí zeptá na každý kousek a `toList` z propuštěných udělá seznam.",
          "Tobias turns a list into a stream with `stream()`. The lambda `x -> x > 3` decides whether one crystal can pass. `filter` asks it about every crystal and `toList` collects those that pass."),
         "List<Integer> kusy = List.of(5, 2, 8, 3);\nIO.println(kusy.stream().filter(x -> x > 3).toList());", "[5, 8]")

    predict(lang, "r8_q01", "enchanter", ("Čísla v trubicích", "Numbers in the tubes"),
            ("Zaklínačka nejprve nechá projít jen sudá čísla a pak každé ztrojnásobí. Co napíše výsledný seznam?",
             "The enchantress lets only even numbers pass, then triples each one. What does the program print for the resulting list?"),
            "var cisla = List.of(4, 3, 0, 9, 2);\nIO.println(cisla.stream().filter(n -> n % 2 == 0).map(n -> n * 3).toList());",
            "[12, 0, 6]", ("Nula je sudá. Pořadí propouštěných hodnot se nemění.", "Zero is even. The selected values keep their original order."))

    exercise(lang.write, "r8_q02", "oracle", ("Jasné útržky věštby", "Clear fragments of a prophecy"),
             ("Věštkyně chce všechny zadané texty dlouhé nejméně tři znaky ASCII. Vrať je v původním pořadí a ponech i opakované texty. Z prázdného seznamu vznikne prázdný seznam. Použij `filter`.",
              "The oracle wants all supplied texts with at least three ASCII characters. Return them in their original order, including repeats. An empty list gives an empty list. Use `filter`."),
             "List<String> utrzky(List<String> hlasy)", "return List.of();",
             "return hlasy.stream().filter(hlas -> hlas.length() >= 3).toList();",
             [([["ano", "ne", "jiskra"]], ["ano", "jiskra"]), ([["a", "moc", "moc"]], ["moc", "moc"])],
             [([[]], []), ([["", "d"]], [])],
             ("Lambda rozhoduje o jednom textu. Nesnaž se v ní procházet celý seznam.", "The lambda decides about one string. It does not need to traverse the whole list."),
             uses=[rule(r"\.filter\s*\(", "Vyber útržky pomocí filter.", "Select fragments using filter.")])

    exercise(lang.fix, "r8_q03", "golemsmith", ("Váha čistých střepů", "Weight of clean shards"),
             ("Kovář golemů uzná střepy s hmotností nejméně 5. Vrať jejich celkovou hmotnost, bez vhodných střepů 0. Oprav podmínku, která neprávem vyřazuje přesně pětigramové kusy.",
              "The golemsmith accepts shards weighing at least 5. Return their total weight, or 0 if no shards qualify. Fix the condition that wrongly excludes pieces weighing exactly five grammes."),
             "int cisteStrepy(List<Integer> vahy)", "return vahy.stream().filter(x -> x > 5).mapToInt(x -> x).sum();",
             "return vahy.stream().filter(x -> x >= 5).mapToInt(x -> x).sum();",
             [([[2, 5, 8]], 13), ([[8, 9]], 17)], [([[]], 0), ([[4]], 0), ([[5]], 5)],
             ("Filtr má pustit hodnotu na hranici, až potom se proud sečte.", "The filter must let the boundary value pass before the stream is summed."))

    predict(lang, "r8_q04", "apprentice", ("Krabička dvou druhů", "A box of two types"),
            ("Učeň používá stejnou krabičku `Schranka<T>` pro číslo i text. Písmeno T je místo pro typ, který doplníš při použití. Co vypíšou oba řádky?",
             "The apprentice uses the same `Schranka<T>` box for a number and for text. T stands for the type selected at use. What do the two lines print?"),
            'Schranka<Integer> pocet = new Schranka<>(4);\nSchranka<String> zapis = new Schranka<>("4");\nIO.println(pocet.obsah() + 2);\nIO.println(zapis.obsah() + 2);', "6\n42",
            ("U první schránky je obsah číslo, u druhé text.", "The first box holds a number and the second holds text."),
            prefix=code("""
                class Schranka<T> {
                    private T hodnota;

                    Schranka(T hodnota) { this.hodnota = hodnota; }
                    T obsah() { return hodnota; }
                }
            """) + "\n")

    exercise(lang.write, "r8_q05", "apprentice", ("Přepočet třísek", "Converting splinters"),
             ("Učeň každou násadu změří v sáhách a chce míry v loktech. Na jeden sáh připadají přesně tři lokty. Vrať seznam přepočtů ve stejném pořadí, bez měření prázdný seznam. Použij `map`.",
              "The apprentice measures each shaft in fathoms and wants the lengths in cubits. One fathom is exactly three cubits. Return the conversions in the same order, with an empty list for no measurements. Use `map`."),
             "List<Integer> vLoktech(List<Integer> sahy)", "return List.of();",
             "return sahy.stream().map(delka -> delka * 3).toList();",
             [([[3, 1, 0]], [9, 3, 0]), ([[6, 2]], [18, 6])], [([[]], []), ([[1]], [3])],
             ("Z každého vstupního měření vytvoř právě jedno výstupní.", "Produce exactly one output measurement for each input."),
             uses=[rule(r"\.map\s*\(", "Převeď míry pomocí map.", "Convert the lengths using map.")])

    exercise(lang.blanks, "r8_q06", "golemsmith", ("Těžké odlitky napřed", "Heavy castings first"),
             ("Kovář golemů rovná odlitky s hmotností od 0 do 100 od nejtěžšího po nejlehčí. `sorted()` řadí vzestupně. Doplň první krok tak, aby se pořadí při řazení obrátilo. Poslední `map` v kódu pak vrátí původní hmotnosti.",
              "The golemsmith sorts non-negative weights up to one hundred from largest to smallest. `sorted()` orders them ascending. Fill in the first step so the sort order is reversed. The last `map` in the code then restores the original weights."),
             "List<Integer> odlitky(List<Integer> vahy)", "return vahy.stream().map(x -> ____).sorted().map(x -> -x).toList();",
             "return vahy.stream().map(x -> -x).sorted().map(x -> -x).toList();",
             [([[3, 9, 4]], [9, 4, 3]), ([[2, 2, 7]], [7, 2, 2])], [([[]], []), ([[5]], [5]), ([[0, 100]], [100, 0])],
             ("Na číselné ose je -8 menší než -2, přestože 8 je větší než 2.", "On the number line -8 comes before -2 even though 8 is greater than 2."))

    predict(lang, "r8_q07", "oracle", ("Pořadí v záznamu", "Ordering the record"),
            ("Věštkyně řadí krátké vzkazy z malých písmen ASCII abecedně. Některé začínají stejně. Jak vypadá celý výpis?",
             "The oracle sorts short notes made of lowercase ASCII letters in alphabetical order. Some begin the same way. What is the whole output?"),
            'var listky = List.of("ano", "a", "moc", "ne");\nIO.println(listky.stream().sorted().toList());',
            "[a, ano, moc, ne]",
            ("Když je jedno slovo začátkem druhého, kratší přijde první.", "When one word is the beginning of another, the shorter word comes first."))

    exercise(lang.write, "r8_q08", "enchanter", ("Celkem jasných ramínek", "Total brightness of the arms"),
             ("Zaklínačka sčítá síly jen těch ramínek, která jsou ostře nad limitem `mez`, a každou vybranou sílu přitom zdvojnásobí. Vrať tento součet. Když nevyhovuje žádné, vrať 0.",
              "The enchantress records a sum for arms whose strength is strictly above `mez`. Double the strength of every selected arm. Return the doubled total. Return 0 when nothing qualifies."),
             "int jasRam(List<Integer> sily, int mez)", "return 0;",
             "return sily.stream().filter(x -> x > mez).mapToInt(x -> x * 2).sum();",
             [([[2, 5, 8], 5], 16), ([[3, 6, 2], 2], 18)], [([[], 3], 0), ([[4], 4], 0), ([[-2, 0, 2], -3], 0)],
             ("Výběr se týká původních hodnot a převod až těch, které výběrem prošly.", "Select on the original values and convert only the selected ones."))

    exercise(lang.write, "r8_q09", "apprentice", ("Popisky na závaží", "Labels for the weights"),
             ("Učeň dělá popisky na závaží, ale jen pro čísla dělitelná třemi. Popisek je `Z` a za ním číslo, například `Z12`. Vrať je ve stejném pořadí. Nula se třemi dělí a prázdný vstup dá prázdný seznam.",
              "The apprentice makes labels for weights, but only for numbers divisible by three. A label is `Z` followed by the number, such as `Z12`. Return them in the same order. Zero is divisible by three and an empty input gives an empty list."),
             "List<String> tezkeZet(List<Integer> cisla)", "return List.of();",
             'return cisla.stream().filter(x -> x % 3 == 0).map(x -> "Z" + x).toList();',
             [([[12, 5, 3]], ["Z12", "Z3"]), ([[2, 9, 6]], ["Z9", "Z6"])], [([[]], []), ([[0, -3]], ["Z0", "Z-3"])],
             ("Filtr ještě vrací čísla. Teprve další krok je převede na popis.", "The filter still yields numbers. The next step turns them into labels."))

    exercise(lang.fix, "r8_q10", "archmage", ("Posunutý filtr", "The misplaced filter"),
             ("Tobiáš chce nechat jen původní počty od 4 výš a každému přidat 2. Oprav pořadí kroků, protože teď projdou i počty, které na čtyřku dosáhnou až po přičtení.",
              "Tobias wants to keep only original counts of 4 or more and add 2 to each. Fix the order of the steps, because counts that reach four only after adding now slip through."),
             "List<Integer> posilene(List<Integer> pocty)", "return pocty.stream().map(x -> x + 2).filter(x -> x >= 4).toList();",
             "return pocty.stream().filter(x -> x >= 4).map(x -> x + 2).toList();",
             [([[2, 4, 6]], [6, 8]), ([[3, 9]], [11])], [([[]], []), ([[3]], []), ([[4]], [6])],
             ("Rozhodni, která číselná hodnota se má v podmínce opravdu porovnávat.", "Decide which value the condition actually needs to compare."))

    exercise(lang.modify, "r8_q11", "oracle", ("Řád jmen v předpovědi", "Name order in the forecast"),
             ("Věštkyně z dlouhého seznamu vypisuje jen jména dlouhá nejvýš tři znaky, i prázdná. Všechna jsou z malých písmen ASCII. Nově je chce mít seřazená podle abecedy. Prázdné jméno přijde první a opakovaná jména ponech.",
              "From a long list the oracle keeps only names of at most three characters, including empty ones. All names use lowercase ASCII letters. Now she wants them in alphabetical order. An empty name comes first. Keep duplicates."),
             "List<String> kratkaJmena(List<String> jmena)", "return jmena.stream().filter(x -> x.length() <= 3).toList();",
             "return jmena.stream().filter(x -> x.length() <= 3).sorted().toList();",
             [([["i", "vera", "orm", "ada", "jo"]], ["ada", "i", "jo", "orm"]), ([["ab", "dlouhe", "a", "bc"]], ["a", "ab", "bc"])],
             [([[]], []), ([["", "abc", ""]], ["", "", "abc"])],
             ("Filtr už vybírá správná jména. Zbývá změnit jejich pořadí.", "The filter already selects the right names. Change their order afterwards."))

    hack(lang, "r8_q12", "golemsmith", ("Proud jisker v kovárně", "A stream of sparks in the forge"),
         ("Kovář golemů napájí cvičné kouzlo součtem povolených jisker. Smíš upravit jen filtr na řádku [EDIT]. Uprav ho, aby se do výsledné síly nedostala ani jedna z připravených jisker.",
          "The golemsmith fuels a practice spell with the sum of allowed sparks. Only the [EDIT] filter can change. Keep all the prepared sparks out of the final strength."),
         "proudJisker", code("""
             Spell proudJisker(Target hrac, Target kovar) {
                 var jiskry = List.of(2, 5, 7);
                 int sila = jiskry.stream().filter(x -> x >= 5).mapToInt(x -> x).sum(); // [EDIT]
                 return new Spell(true, sila, Element.LIGHTNING, hrac);
             }
         """), "int sila = jiskry.stream().filter(x -> x >= 5).mapToInt(x -> x).sum();",
         "int sila = jiskry.stream().filter(x -> x >= 8).mapToInt(x -> x).sum();",
         ("Jaký součet dostaneš, když filtrem neprojde nic?", "What sum do you get when nothing passes the filter?"))

    field(lang, 8, ("Vrať pouze hodnoty menší než 0 v původním pořadí.", "Return only values below 0, in their original order."),
          "List<Integer> podNulou(List<Integer> xs)", "return xs.stream().filter(x -> x > 0).toList();",
          "return xs.stream().filter(x -> x < 0).toList();", [([[-1, 0, 2]], [-1]), ([[-5, -2]], [-5, -2])], [([[]], [])])
    field(lang, 8, ("Vrať seznam délek ASCII textů ve stejném pořadí.", "Return the lengths of the ASCII strings in the same order."),
          "List<Integer> delkyTextu(List<String> xs)", "return xs.stream().map(x -> x.length() + 1).toList();",
          "return xs.stream().map(x -> x.length()).toList();", [([["a", "tri"]], [1, 3]), ([[""]], [0])], [([[]], [])])
    field(lang, 8, ("Sečti čísla po zdvojnásobení každého z nich.", "Sum the numbers after doubling each one."),
          "int dvakratSoucet(List<Integer> xs)", "return xs.stream().mapToInt(x -> x + 2).sum();",
          "return xs.stream().mapToInt(x -> x * 2).sum();", [([[1, 5]], 12), ([[4, 1]], 10)], [([[]], 0), ([[0]], 0)])
    field(lang, 8, ("Seřaď hmotnosti od 0 do 100 vzestupně.", "Sort weights in the range 0 to 100 in ascending order."),
          "List<Integer> odLehkych(List<Integer> xs)", "return xs.stream().toList();",
          "return xs.stream().sorted().toList();", [([[8, 3, 4]], [3, 4, 8]), ([[9, 2]], [2, 9])], [([[0, 0, 0]], [0, 0, 0])])
    field(lang, 8, ("Vrať počet slov dlouhých přesně dva znaky ASCII.",
                    "Return the number of words that are exactly two ASCII characters long."),
          "long pocetDvou(List<String> xs)", "return xs.stream().filter(x -> x.length() >= 2).count();",
          "return xs.stream().filter(x -> x.length() == 2).count();", [([["a", "bc", "def"]], 1), ([["aa", "bb"]], 2)], [([[]], 0)])
