"""Pořadí minilekcí, výzev na nástěnku a oblastí Stromu Znalostí."""
from kit import code


def fill(lang):
    lang.region(6, ("Propast Odkazů", "Abyss of References"))
    lang.region(7, ("Citadela Tříd", "Citadel of Classes"))
    lang.region(10, ("Město Rozhraní", "City of Interfaces"))
    lang.region(11, ("Sklady Kolekcí", "Collection Warehouses"))
    lang.region(12, ("Kovárna Kopií", "Copy Forge"))
    lang.region(15, ("Akademie Javy", "Java Academy"))

    lesson(lang, "variables", 1, ("Proměnné a final", "Variables and final"),
        ("`int bedny = 5;` pojmenuje celé číslo. `final int` navíc zakáže pozdější přiřazení do proměnné.", "`int bedny = 5;` names an integer. `final int` also prevents a later assignment to the variable."),
        ("`final` s hodnotou nic nedělá, jen zakazuje do proměnné přiřadit znovu.", "`final` leaves the value alone and only forbids assigning to the variable again."),
        """\
            final int kusy = {v};
            IO.println(kusy + 2);
        """, 5, ["7","5","52"],
        ("Přičti k počtu beden 3 a vrať nový celkový počet.", "Add 3 to the crate count and return the new total."),
        """\
            final int rezerva = 3;
            return n + rezerva;
        """)

    lesson(lang, "integer_division", 1, ("Dělení a typ výsledku", "Division and the result type"),
        ("Dělíš-li dvě hodnoty `int`, Java zahodí desetinnou část směrem k nule. S jedním `double` může výsledek obsahovat desetinnou část.", "Dividing two `int` values discards the fractional part towards zero. With a `double` operand the result can have a fractional part."),
        ("Přiřazení do `double` už ztracenou část nezíská zpět.", "Assigning to a `double` cannot restore a part that was already discarded."),
        """\
            IO.println({v} / 2);
        """, 7, ["3","3.5","4"],
        ("Z `n` svíček skládáš páry. Vrať, kolik celých párů vyjde.", "You are making pairs out of `n` candles. Return how many complete pairs you get."),
        """\
            return n / 2;
        """)

    lesson(lang, "modulo", 1, ("Zbytek po dělení", "Remainder after division"),
        ("Zápis `n % 4` zjistí, kolik celých jednotek zbude po rozdělení n jednotek do úplných čtveřic.", "`n % 4` finds how many whole units remain when n units are divided into complete groups of four."),
        ("U záporného děleného čísla může být zbytek záporný.", "A negative dividend can give a negative remainder."),
        """\
            IO.println({v} % 4);
        """, 10, ["2","4","2.5"],
        ("`n` destiček se balí po pěti. Vrať, kolik jich do žádného balíčku nevyjde.", "`n` tiles are packed in groups of five. Return how many do not make it into any pack."),
        """\
            return n % 5;
        """)

    lesson(lang, "conditions", 2, ("Podmíněná rozhodnutí", "Conditional decisions"),
        ("Výraz za `if` má výsledek `boolean`. `else` určuje větev, která poběží, když je podmínka nepravdivá.", "The expression after `if` has type `boolean`. `else` chooses what runs when the condition is false."),
        ("Pro rovnost použij `==`. Samotné `=` přiřazuje.", "Use `==` for equality. A single `=` assigns."),
        """\
            int vaha = {v};
            if (vaha >= 6) {
                IO.println(9);
            } else {
                IO.println(1);
            }
        """, 6, ["9","1","6"],
        ("Když je kusů `n` aspoň pět, vrať hodnocení 8, jinak 2.", "Return a score of 8 if there are at least five items `n`, otherwise 2."),
        """\
            if (n >= 5) {
                return 8;
            }
            return 2;
        """)

    lesson(lang, "short_circuit", 2, ("Zkrácené vyhodnocení", "Short-circuit evaluation"),
        ("U `&&` se druhá podmínka zkouší jen tehdy, když první platí. U `||` se zkouší jen tehdy, když první neplatí.", "With `&&`, the second condition runs only when the first is true. With `||`, it runs only when the first is false."),
        ("Podmínku, která chrání nebezpečnou operaci, dej vlevo.", "Put the condition that guards an unsafe operation on the left."),
        """\
            int kusy = {v};
            IO.println(kusy != 0 && 12 / kusy >= 3);
        """, 0, ["false","true","ArithmeticException"],
        ("Vrať 1, pokud je `n` kladné a zároveň `24 / n` je aspoň 4. Jinak vrať 0.", "Return 1 if n is positive and 24 / n is at least 4. Otherwise return 0."),
        """\
            return n > 0 && 24 / n >= 4 ? 1 : 0;
        """)

    lesson(lang, "loops", 3, ("Cyklus s počitadlem", "Counter loops"),
        ("Ve `for` stanovíš začátek, podmínku pro další průchod a krok. Každý průchod může přidat část do výsledku.", "A `for` loop gives a starting point, a condition for another pass and a step. Each pass can add something to the result."),
        ("`i < n` a `i <= n` zahrnují jiný počet hodnot.", "`i < n` and `i <= n` cover different numbers of items."),
        """\
            int soucet = 0;
            for (int i = 1; i <= {v}; i++) {
                soucet += i;
            }
            IO.println(soucet);
        """, 4, ["10","6","4"],
        ("Vrať součet čísel od 1 do n včetně. Pro n = 0 vrať nulu.", "Return the sum from 1 through n. For n = 0 return zero."),
        """\
            int soucet = 0;
            for (int i = 1; i <= n; i++) {
                soucet += i;
            }
            return soucet;
        """)

    lesson(lang, "java_while", 3, ("Smyčka podle stavu", "Loops driven by state"),
        ("`while` pracuje, dokud platí podmínka. Hodnota v podmínce se může měnit přímo v těle cyklu.", "`while` works while its condition holds. The value in the condition can change inside the loop body."),
        ("Hlídej, aby se s každým průchodem blížil konec, tedy chvíle, kdy podmínka přestane platit.", "Check that each pass brings the loop closer to a false condition."),
        """\
            int zbyva = {v};
            int pocet = 0;
            while (zbyva >= 3) {
                zbyva -= 3;
                pocet++;
            }
            IO.println(pocet);
        """, 8, ["2","3","8"],
        ("Odebírej z n po dvou, dokud lze odebrat celou dvojici. Vrať počet odebrání.", "Remove pairs from n while a full pair remains. Return the number of removals."),
        """\
            int pocet = 0;
            while (n >= 2) {
                n -= 2;
                pocet++;
            }
            return pocet;
        """)

    lesson(lang, "functions", 4, ("Metody a přetížení", "Methods and overloading"),
        ("Metoda má návratový typ, jméno a seznam parametrů. Dvě metody mohou sdílet jméno, když se liší typem nebo počtem parametrů.", "A method has a return type, a name and a list of parameters. Two methods can share a name if the number or types of parameters differ."),
        ("Samotný návratový typ dvě přetížení nerozliší.", "The return type alone cannot distinguish overloads."),
        """\
            IO.println(rozsah({v}, 2));
        """, 4, ["6","4","2"],
        ("Přetížená metoda `cena` umí k ceně přičíst poplatek. Vrať cenu `n` s poplatkem 4.", "The overloaded `cena` (price) method can add a fee to a price. Return price `n` with a fee of 4."),
        """\
            return cena(n, 4);
        """,
        extra="""\
            int rozsah(int levy) {
                return levy;
            }
            
            int rozsah(int levy, int pravy) {
                return levy + pravy;
            }
        """,
        challenge_extra="""\
            int cena(int vstup) {
                return vstup;
            }
            
            int cena(int vstup, int poplatek) {
                return vstup + poplatek;
            }
        """)

    lesson(lang, "recursion", 4, ("Rekurzivní metoda", "Recursive methods"),
        ("Rekurzivní metoda volá sama sebe s menším problémem. Ukončovací případ zvládne hned, bez dalšího volání.", "A recursive method calls itself on a smaller problem. The base case returns immediately without another call."),
        ("Každé volání se musí blížit k ukončovacímu případu.", "Every call must get closer to the base case."),
        """\
            IO.println(soucet({v}));
        """, 4, ["10","4","24"],
        ("Rekurzí sečti prvních `n` sudých čísel 2, 4 a tak dál až po `2 * n`. Pro nulu vrať nulu.", "Recursively sum n even numbers 2, 4, …, 2n. Zero gives zero."),
        """\
            if (n <= 0) {
                return 0;
            }
            return 2 * n + cviceni(n - 1);
        """,
        extra="""\
            int soucet(int n) {
                return n <= 0 ? 0 : n + soucet(n - 1);
            }
        """)

    lesson(lang, "arrays", 5, ("Pole a jeho délka", "Arrays and their length"),
        ("Pole má pevnou délku. `pole.length` je počet prvků a první prvek má index 0.", "An array has a fixed length. `pole.length` is its element count and the first element is at index 0."),
        ("Prvek na indexu `length` je mimo pole.", "The index `length` is outside the array."),
        """\
            int[] hodnoty = {3, {v}, 2};
            IO.println(hodnoty[1]);
        """, 8, ["8","3","2"],
        ("Vytvoř pole délky n. Na poslední místo ulož 7 a jeho hodnotu vrať. Pro nula míst vrať 0.", "Create an array of length n. Store 7 in the last slot and return its value. Return 0 when there are no slots."),
        """\
            if (n == 0) {
                return 0;
            }
            int[] zasoba = new int[n];
            zasoba[zasoba.length - 1] = 7;
            return zasoba[zasoba.length - 1];
        """)

    lesson(lang, "string", 5, ("Řetězce a znaky", "Strings and characters"),
        ("`text.length()` vrátí délku a `text.charAt(0)` přečte první znak neprázdného řetězce. Sčítání s řetězcem spojuje text.", "`text.length()` gives the length and `text.charAt(0)` reads the first character of a nonempty string. Adding to a string joins text."),
        ("`length()` u řetězce je volání metody. U pole máš `length` bez závorek.", "A string uses the method `length()`. An array has `length` without parentheses."),
        """\
            String stitek = "A" + {v};
            IO.println(stitek.length());
        """, 12, ["3","2","12"],
        ("Spoj text `D` s číslem n a vrať délku výsledného štítku.", "Join the text `D` with the number n and return the label length."),
        """\
            return ("D" + n).length();
        """)

    lesson(lang, "java_references", 6, ("Sdílený odkaz", "Shared references"),
        ("Přiřazení `int[] b = a;` předá odkaz na stejné pole. Změnu přes `b` uvidíš i přes `a`.", "The assignment `int[] b = a;` passes a reference to the same array. A change through `b` is visible through `a`."),
        ("Další jméno pole nevytvoří samostatný obsah.", "Another name for an array does not create separate contents."),
        """\
            int[] a = {4};
            int[] b = a;
            b[0] = {v};
            IO.println(a[0]);
        """, 8, ["8","4","0"],
        ("Vytvoř pole s n v prvním prvku. Přes druhý odkaz zvětši prvek o 1 a vrať hodnotu přečtenou přes první odkaz.", "Put n into the first element of an array. Increase it by 1 through a second reference and return the value read through the first reference."),
        """\
            int[] a = {n};
            int[] b = a;
            b[0]++;
            return a[0];
        """)

    lesson(lang, "java_equals", 6, ("Rovnost řetězců", "String equality"),
        ("`a.equals(b)` porovnává obsah řetězců. `a == b` sleduje, jestli oba odkazy míří na tentýž objekt.", "`a.equals(b)` compares string contents. `a == b` checks whether both references point to the same object."),
        ("Nevolej instanční `equals` na hodnotě `null`.", "Do not call an instance `equals` method on `null`."),
        """\
            String cislo = new String("A" + {v});
            IO.println(cislo.equals("A5"));
        """, 5, ["true","false","A5"],
        ("Připoj číslo `n` za text `run`. Vrať 1, když má výsledek stejný obsah jako `run6`, jinak 2.", "Append n to `run` and return 1 if the result has the same contents as `run6`. Otherwise return 2."),
        """\
            String zapis = "run" + n;
            return zapis.equals("run6") ? 1 : 2;
        """)

    lesson(lang, "java_classes", 7, ("Třída a konstruktor", "Classes and constructors"),
        ("Konstruktor se jmenuje stejně jako třída. `new` vytvoří objekt a konstruktoru předá hodnoty pro jeho počáteční stav.", "A constructor has the same name as its class. `new` creates an object and supplies the constructor with the initial state."),
        ("Konstruktor nemá zapsaný návratový typ.", "A constructor declaration has no return type."),
        """\
            Baterie zdroj = new Baterie({v});
            IO.println(zdroj.stav());
        """, 7, ["7","0","Baterie"],
        ("Vytvoř baterii s n jednotkami a vrať její stav zvýšený o 2.", "Create a battery with n units and return its reading plus 2."),
        """\
            Baterie zdroj = new Baterie(n);
            return zdroj.stav() + 2;
        """,
        extra="""\
            class Baterie {
                private int jednotky;
            
                Baterie(int jednotky) {
                    this.jednotky = jednotky;
                }
            
                int stav() {
                    return jednotky;
                }
            }
        """)

    lesson(lang, "familiar", 7, ("Paměť pomocníka", "A familiar's memory"),
        ("Sova dostává při volání `update` stejnou mapu `state`. Klíč pojmenuje zapamatovaný údaj. Při prvním volání ještě v mapě nemusí být.", "The owl receives the same `state` map on each `update` call. A key names a stored value. The key may be absent on the first call."),
        ("Čerstvá mapa uvnitř `update` by se mezi voláními neuchovala.", "A fresh map created inside `update` would not survive between calls."),
        """\
            Map<String, Integer> stav = new HashMap<>();
            stav.put("navstevy", {v});
            pricti(stav);
            pricti(stav);
            IO.println(stav.get("navstevy"));
        """, 3, ["5","3","1"],
        ("Ulož n návštěv. Stejnou mapu předej metodě `pricti` třikrát a pak vrať stav návštěv.", "Store n visits. Pass the same map to `pricti` three times, then return the stored visit count."),
        """\
            Map<String, Integer> stav = new HashMap<>();
            stav.put("navstevy", n);
            pricti(stav);
            pricti(stav);
            pricti(stav);
            return stav.get("navstevy");
        """,
        extra="""\
            void pricti(Map<String, Integer> m) {
                m.put("navstevy", m.getOrDefault("navstevy", 0) + 1);
            }
        """)

    lesson(lang, "java_streams", 8, ("Proud a výběr", "Streams and filtering"),
        ("`stream()` otevře proud ze seznamu. `filter(x -> …)` propustí jen hodnoty, pro které lambda vrátí `true`. `sum()` ukončí číselný proud součtem.", "`stream()` opens a stream from a list. `filter(x -> …)` keeps values for which the lambda returns `true`. `sum()` ends a numerical stream by adding its values."),
        ("Stejný proud můžeš zakončit jen jednou.", "You can consume a stream only once."),
        """\
            var seznam = List.of(1, {v}, 9);
            IO.println(seznam.stream().filter(x -> x >= 5).mapToInt(x -> x).sum());
        """, 5, ["14","15","9"],
        ("Ze seznamu 1, n a 8 vrať součet pouze sudých hodnot.", "From the list 1, n and 8, return the sum of even values only."),
        """\
            return List.of(1, n, 8).stream().filter(x -> x % 2 == 0).mapToInt(x -> x).sum();
        """)

    lesson(lang, "java_exceptions", 9, ("Výjimka a catch", "Exceptions and catch"),
        ("Výjimka přeruší zbytek bloku `try`. Vhodný `catch` může vrátit náhradní hodnotu.", "An exception interrupts the rest of the `try` block. A matching `catch` can return a fallback."),
        ("Za podezřelý výpočet vlož blok catch odpovídajícího typu.", "Use a catch block matching the exception the operation can throw."),
        """\
            int delitel = {v};
            try {
                IO.println(12 / delitel);
            } catch (ArithmeticException chyba) {
                IO.println(-1);
            }
        """, 0, ["-1","0","12"],
        ("Vrať celočíselný podíl 20 a `n`. Když dělení nulou vyhodí výjimku, vrať -1.", "Return the integer result of 20 divided by `n`. Return -1 if division by zero throws."),
        """\
            try {
                return 20 / n;
            } catch (ArithmeticException chyba) {
                return -1;
            }
        """)

    lesson(lang, "java_io", 10, ("Řádky a čísla", "Lines and numbers"),
        ("`IO.readln()` načte celý řádek jako `String`. `Integer.parseInt` převede zápis na `int`. `IO.println` výsledek vypíše s koncem řádku.", "`IO.readln()` reads a whole line as a `String`. `Integer.parseInt` converts the text to an `int`. `IO.println` prints the result followed by a line break."),
        ("Vstupní text `\"12\"` a číslo `12` jsou různé typy.", "Input text `\"12\"` and the number `12` have different types."),
        """\
            String radek = "{v}";
            int cislo = Integer.parseInt(radek);
            IO.println(cislo + 2);
        """, 12, ["14","122","12"],
        ("Slož text z čísla `n`, čárky a čísla 4, rozděl ho zase na dvě čísla a vrať jejich součet.", "Build a text from the number `n`, a comma and the number 4, split it back into two numbers and return their sum."),
        """\
            String radek = n + ",4";
            String[] casti = radek.split(",");
            return Integer.parseInt(casti[0]) + Integer.parseInt(casti[1]);
        """)

    lesson(lang, "java_records", 11, ("Záznam jako nosič údajů", "Records as data carriers"),
        ("`record Rozmer(int sirka, int vyska) {}` zavede dvojici hodnot. Hodnoty přečteš metodami `sirka()` a `vyska()`.", "`record Rozmer(int sirka, int vyska) {}` defines a pair of values. Read them with the methods `sirka()` and `vyska()`."),
        ("Přístupová metoda používá závorky stejně jako jiná metoda.", "A record accessor uses parentheses like any other method."),
        """\
            Rozmer stena = new Rozmer({v}, 3);
            IO.println(stena.sirka() * stena.vyska());
        """, 4, ["12","7","3"],
        ("Ulož šířku n a výšku 2 do záznamu. Vrať obvod obdélníku.", "Store width n and height 2 in a record. Return the perimeter of the rectangle."),
        """\
            Rozmer stena = new Rozmer(n, 2);
            return 2 * (stena.sirka() + stena.vyska());
        """,
        extra="""\
            record Rozmer(int sirka, int vyska) {}
        """)

    lesson(lang, "java_collections", 12, ("Množina a opakovaný prvek", "Sets and repeated values"),
        ("`HashSet` udržuje každou hodnotu nejvýš jednou. Druhé přidání stejné hodnoty velikost nezvětší.", "A `HashSet` keeps each value at most once. Adding the same value again does not increase its size."),
        ("Množina ti neslibuje pořadí podle vložení.", "A set does not promise insertion order."),
        """\
            Set<Integer> peceti = new HashSet<>();
            peceti.add(5);
            peceti.add(5);
            peceti.add({v});
            IO.println(peceti.size());
        """, 9, ["2","3","1"],
        ("Vlož do množiny čísla 2, n a n + 1. Vrať počet různých hodnot.", "Put 2, n and n + 1 in a set. Return the number of distinct values."),
        """\
            Set<Integer> peceti = new HashSet<>();
            peceti.add(2);
            peceti.add(n);
            peceti.add(n + 1);
            return peceti.size();
        """)

    lesson(lang, "java_copy", 13, ("Obranná kopie", "Defensive copying"),
        ("Když potřebuješ zachovat snímek pole, vytvoř nové pole a přenes do něj jednotlivé prvky. Samotné přiřazení přenáší odkaz.", "To preserve a snapshot of an array, create a new array and transfer its elements. Assignment on its own copies a reference."),
        ("Kopie pole odkazů může pořád sdílet objekty uvnitř.", "A copy of an array of references can still share the objects inside."),
        """\
            int[] predloha = {{v}, 7};
            int[] kopie = {predloha[0], predloha[1]};
            kopie[0] = 0;
            IO.println(predloha[0]);
        """, 5, ["5","0","7"],
        ("Vytvoř předlohu s n a n + 1, zkopíruj obě hodnoty do nového pole a první hodnotu kopie přepiš na 3. Vrať součet hodnot v předloze.", "Build an original containing n and n + 1, copy both values into a new array and set the first copied value to 3. Return the sum in the original."),
        """\
            int[] predloha = {n, n + 1};
            int[] kopie = {predloha[0], predloha[1]};
            kopie[0] = 3;
            return predloha[0] + predloha[1];
        """)

    lesson(lang, "java_resources", 14, ("Try se zdrojem", "Try-with-resources"),
        ("`try (var svitek = new Svitek())` svitek na konci bloku zavře. Třída zdroje poskytuje `close()` z rozhraní `AutoCloseable`.", "`try (var svitek = new Svitek())` closes the scroll when the block ends. The resource class supplies `close()` from the `AutoCloseable` interface."),
        ("Chceš-li přečíst stav po zavření, výsledek vyhodnoť až za blokem.", "Read the result after the block if you need to observe the closed state."),
        """\
            Svitek svitek = new Svitek();
            try (Svitek pujcka = svitek) {
                pujcka.stav = {v};
            }
            IO.println(svitek.stav);
        """, 7, ["8","7","0"],
        ("Použij přiloženou třídu `Svitek`. Nastav stav na dvojnásobek n uvnitř try se zdrojem a vrať stav po uzavření.", "Use the supplied `Svitek` class. Set the reading to twice n inside try-with-resources and return it after closing."),
        """\
            Svitek svitek = new Svitek();
            try (Svitek pujcka = svitek) {
                pujcka.stav = 2 * n;
            }
            return svitek.stav;
        """,
        extra="""\
            class Svitek implements AutoCloseable {
                int stav;
            
                public void close() {
                    stav++;
                }
            }
        """)

    lesson(lang, "java_tests", 15, ("Hraniční případy", "Boundary cases"),
        ("Zkouška pravidla má vlastní očekávaný výsledek. Zkus číslo pod mezí, na mezi a nad ní. Při nesouladu můžeš vyvolat výjimku a případ pojmenovat.", "A test supplies its own expected result. Try a value below, at and above the boundary. On a mismatch you can throw an exception identifying the case."),
        ("Kontrola vypočtená stejným postupem jako zkoušený kód může zopakovat jeho chybu.", "Calculating the expectation in the same way as the tested code can repeat its bug."),
        """\
            int mez = 4;
            int skutecne = {v} >= mez ? 1 : 0;
            IO.println(skutecne);
        """, 4, ["1","0","4"],
        ("Když je `n` aspoň 4, vrať 1, jinak 2. Vyzkoušej zvlášť n = 3 a n = 4.", "Return 1 from 4 upwards and 2 below 4. Check n = 3 and n = 4 separately."),
        """\
            return n >= 4 ? 1 : 2;
        """)

    lesson(lang, "java_switch", 16, ("Výraz switch", "Switch expressions"),
        ("Ve výrazu `switch` poskytne vybraná větev hodnotu. Pokud případy nepokrývají všechny možné vstupy, přidej `default`.", "In a switch expression the chosen branch produces a value. If your cases do not cover every possible input, add `default`."),
        ("Za šipkou se případ nepropadne do následující větve.", "An arrow case does not fall through to the next branch."),
        """\
            int hodina = {v};
            IO.println(switch (hodina) {
                case 6 -> 1;
                case 12 -> 2;
                default -> 3;
            });
        """, 12, ["2","3","12"],
        ("Podle kódu n vrať 10 pro kód 2, 20 pro kód 3 a 30 pro ostatní kódy.", "Return 10 for code n equal to 2, 20 for 3 and 30 for any other code."),
        """\
            return switch (n) {
                case 2 -> 10;
                case 3 -> 20;
                default -> 30;
            };
        """)

    lesson(lang, "java_ledger", 17, ("Přehled z evidence", "A register summary"),
        ("Záznam udrží příslušné hodnoty pohromadě. Proud potom může vybrat platné záznamy, přejít na jejich počet kusů a sečíst ho.", "A record keeps related values together. A stream can select valid records, extract their counts and total them."),
        ("Platnost záznamu si ujasni dřív, než počítáš přehled.", "Define which records are valid before calculating the summary."),
        """\
            var zasoby = List.of(new Prijem({v}), new Prijem(-1), new Prijem(5));
            IO.println(zasoby.stream().filter(p -> p.kusy() >= 0).mapToInt(p -> p.kusy()).sum());
        """, 6, ["11","10","6"],
        ("Ze záznamů s počty `n`, -2 a 7 sečti jen kladné a vrať výsledek.", "From records with counts `n`, -2 and 7, add up only the positive ones and return the total."),
        """\
            var zasoby = List.of(new Prijem(n), new Prijem(-2), new Prijem(7));
            return zasoby.stream().filter(p -> p.kusy() > 0).mapToInt(p -> p.kusy()).sum();
        """,
        extra="""\
            record Prijem(int kusy) {}
        """)



def lesson(lang, topic_id, region, name, text, mistake, example, start, options, task, body,
           extra="", challenge_extra=None):
    example_source = "void main() {\n" + code(example) + "}\n"
    support = extra if challenge_extra is None else challenge_extra
    starter = "int cviceni(int n) {\n    return -99;\n}\n"
    solution = "int cviceni(int n) {\n" + code(body) + "}\n"
    if extra:
        example_source += "\n" + code(extra)
    if support:
        starter += "\n" + code(support)
        solution += "\n" + code(support)
    lang.topic(topic_id, region, name, text, mistake, example_source, start, options,
               text, task, starter, solution)
