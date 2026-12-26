"""Další úlohy k tématům oblastí 1 až 8 na nástěnku a ke zkoušce (vedle té z temata.py).

Testy bez tests= dostávají n z params a pevné 5. Kde to nestačí, testy jsou vypsané; očekávanou hodnotu
u nich hra spočítá ze vzorového řešení, proto je v nich jen zástupná nula.
"""
from kit import code, hide, show


def cases(*rows):
    """První dva řádky jsou vidět, zbytek je skrytý. Očekávanou hodnotu dopočítá hra."""
    return [(show if number < 2 else hide)(list(args), 0) for number, args in enumerate(rows)]


def fill(lang):
    def add(topic, name, task, starter, solution, tests=None):
        lang.practice(topic, name, task, code(starter), code(solution), tests=tests)

    number = lambda *extra: cases(["{a}"], [5], *extra, ["{b}"])

    # ------------------------------------------------------------ oblast 1
    add("variables", ("Prohození truhel", "Swapping the chests"),
        ("V první truhle je `n` mincí, ve druhé 10. Metoda je má prohodit a vrátit první * 100 + druhá. Teď vyjde v obou truhlách totéž, oprav prohození.",
         "The first chest holds `n` coins, the second 10. The method should swap them and return first * 100 + second. Right now both chests end up equal. Fix the swap."),
        """
        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            prvni = druha;
            druha = prvni;
            return prvni * 100 + druha;
        }
        """,
        """
        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            int odlozena = prvni;
            prvni = druha;
            druha = odlozena;
            return prvni * 100 + druha;
        }
        """)
    add("variables", ("Ceník povozu", "The cart price list"),
        ("Jedna bedna stojí 7 mincí a za celý povoz se jednou platí mýto 3 mince. Vrať cenu za `n` beden. Obě pevná čísla ulož do proměnných `final`.",
         "One crate costs 7 coins and the whole cart pays a toll of 3 coins once. Return the price for `n` crates. Keep both fixed numbers in `final` variables."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            final int zaBednu = 7;
            final int myto = 3;
            return n * zaBednu + myto;
        }
        """)

    add("integer_division", ("Průměr dvou vah", "The average of two weights"),
        ("Metoda má vrátit průměr čísla `n` a šestky i s desetinnou částí. Teď ji zahodí. Oprav výpočet.",
         "The method should return the average of `n` and six, fraction included. Right now the fraction is lost. Fix the calculation."),
        """
        double cviceni(int n) {
            return (n + 6) / 2;
        }
        """,
        """
        double cviceni(int n) {
            return (n + 6) / 2.0;
        }
        """)
    add("integer_division", ("Bedny na lahve", "Crates for bottles"),
        ("Do bedny se vejdou 4 lahve. Vrať nejmenší počet beden, do kterých se vejde `n` lahví. Poslední bedna nemusí být plná. Jde to i bez podmínky.",
         "A crate holds 4 bottles. Return the smallest number of crates that fits `n` bottles. The last one need not be full. It works without a condition."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            return (n + 3) / 4;
        }
        """)

    add("modulo", ("Hodiny na věži", "The tower clock"),
        ("Ručička stojí na čísle 10 a posune se o `n` hodin. Vrať číslo, na kterém skončí. Místo dvanáctky vrať 0.",
         "The hand points at 10 and moves on by `n` hours. Return the number it stops at. Return 0 instead of 12."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            return (10 + n) % 12;
        }
        """)
    add("modulo", ("Ciferný součet", "Digit sum"),
        ("`n` je nezáporné číslo menší než 100. Metoda má sečíst jeho desítky a jednotky. Jedna z číslic se teď počítá špatně.",
         "`n` is a non-negative number below 100. The method should add its tens and units. One of the digits is read wrongly."),
        """
        int cviceni(int n) {
            return n / 10 + n / 10;
        }
        """,
        """
        int cviceni(int n) {
            return n / 10 + n % 10;
        }
        """)

    # ------------------------------------------------------------ oblast 2
    add("conditions", ("Tři pásma mrazu", "Three frost bands"),
        ("Teploměr hlásí `n`. Pod 4 vrať -1, od 4 do 9 vrať 0 a od 10 vrať 1.",
         "The thermometer reads `n`. Return -1 below 4, 0 from 4 to 9 and 1 from 10."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            if (n < 4) {
                return -1;
            }
            if (n < 10) {
                return 0;
            }
            return 1;
        }
        """, cases(["{a}"], [10], [3], [4], [9], ["{b}"]))
    add("conditions", ("Pořadí podmínek", "The order of conditions"),
        ("Nad 8 má metoda vrátit 2, nad 3 vrátit 1, jinak 0. Na číslo 12 ale odpovídá 1. Oprav ji.",
         "Above 8 the method should return 2, above 3 it should return 1, otherwise 0. For 12 it answers 1. Fix it."),
        """
        int cviceni(int n) {
            if (n > 3) {
                return 1;
            } else if (n > 8) {
                return 2;
            }
            return 0;
        }
        """,
        """
        int cviceni(int n) {
            if (n > 8) {
                return 2;
            } else if (n > 3) {
                return 1;
            }
            return 0;
        }
        """, cases(["{a}"], [12], [5], [3], ["{b}"]))

    add("short_circuit", ("Prázdný sud", "The empty barrel"),
        ("Vrať 1, když je `n` nula nebo je `60 / n` menší než 10. Jinak vrať 0. Nula nesmí dojít k dělení.",
         "Return 1 if `n` is zero or `60 / n` is below 10. Otherwise return 0. Zero must never reach the division."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            return n == 0 || 60 / n < 10 ? 1 : 0;
        }
        """, cases(["{a}"], [0], [5], ["{b}"]))
    add("short_circuit", ("Zábrana na špatné straně", "A guard on the wrong side"),
        ("Metoda má vrátit 1, když je `100 / n` větší než 10. Pro `n` rovné nule má vrátit 0, ale spadne. Oprav pořadí.",
         "The method should return 1 if `100 / n` is above 10. For `n` equal to zero it should return 0, but it crashes. Fix the order."),
        """
        int cviceni(int n) {
            return 100 / n > 10 && n != 0 ? 1 : 0;
        }
        """,
        """
        int cviceni(int n) {
            return n != 0 && 100 / n > 10 ? 1 : 0;
        }
        """, cases(["{a}"], [0], [5], ["{b}"]))

    # ------------------------------------------------------------ oblast 3
    add("loops", ("Každý třetí sud", "Every third barrel"),
        ("Vrať, kolik čísel od 1 do `n` je dělitelných třemi.",
         "Return how many numbers from 1 to `n` are divisible by three."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            int pocet = 0;
            for (int i = 1; i <= n; i++) {
                if (i % 3 == 0) {
                    pocet++;
                }
            }
            return pocet;
        }
        """)
    add("loops", ("Součet čtverců", "Sum of squares"),
        ("Metoda má sečíst druhé mocniny čísel od 1 do `n` včetně. Poslední z nich vynechá. Oprav ji.",
         "The method should add the squares of numbers from 1 to `n` inclusive. It skips the last one. Fix it."),
        """
        int cviceni(int n) {
            int soucet = 0;
            for (int i = 1; i < n; i++) {
                soucet += i * i;
            }
            return soucet;
        }
        """,
        """
        int cviceni(int n) {
            int soucet = 0;
            for (int i = 1; i <= n; i++) {
                soucet += i * i;
            }
            return soucet;
        }
        """)

    add("java_while", ("Zdvojovaná zásoba", "Doubling supplies"),
        ("Zásoba začíná na `n` a každý den se zdvojnásobí. Vrať, po kolika dnech bude aspoň 100.",
         "The supply starts at `n` and doubles every day. Return after how many days it reaches at least 100."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int cviceni(int n) {
            int dny = 0;
            while (n < 100) {
                n *= 2;
                dny++;
            }
            return dny;
        }
        """)
    add("java_while", ("Neúplná směna", "The part-filled shift"),
        ("Jedna směna zpracuje nejvýš 3 dávky. Metoda má vrátit počet směn na `n` dávek. Poslední neúplnou směnu teď ztrácí.",
         "One shift handles at most 3 batches. The method should return how many shifts `n` batches need. It loses the last part-filled one."),
        """
        int cviceni(int n) {
            int smeny = 0;
            while (n >= 3) {
                n -= 3;
                smeny++;
            }
            return smeny;
        }
        """,
        """
        int cviceni(int n) {
            int smeny = 0;
            while (n > 0) {
                n -= 3;
                smeny++;
            }
            return smeny;
        }
        """)

    # ------------------------------------------------------------ oblast 4
    add("functions", ("Největší ze tří", "Largest of three"),
        ("Vrať největší z čísel `n`, 8 a `2 * n - 7`. Použij dvakrát hotovou metodu `vetsi`.",
         "Return the largest of `n`, 8 and `2 * n - 7`. Call the given method `vetsi` (larger) twice."),
        """
        int vetsi(int x, int y) {
            return x > y ? x : y;
        }

        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int vetsi(int x, int y) {
            return x > y ? x : y;
        }

        int cviceni(int n) {
            return vetsi(vetsi(n, 8), 2 * n - 7);
        }
        """)
    add("functions", ("Kopie argumentu", "A copy of the argument"),
        ("Po zásobení má být v zásobě o 5 víc. Metoda `pridej` ale mění jen svou kopii. Uprav obě metody tak, aby se nová hodnota vrátila.",
         "After restocking the supply should be 5 larger. The method `pridej` (add) only changes its own copy. Change both methods so the new value comes back."),
        """
        void pridej(int zasoba) {
            zasoba += 5;
        }

        int cviceni(int n) {
            pridej(n);
            return n;
        }
        """,
        """
        int pridej(int zasoba) {
            return zasoba + 5;
        }

        int cviceni(int n) {
            return pridej(n);
        }
        """)

    add("recursion", ("Zdvojování bez konce", "Doubling from nothing"),
        ("Metoda má rekurzí spočítat 2 na `n` (součin `n` dvojek). Pro všechno vrací nulu. Oprav ukončovací případ.",
         "The method should compute 2 to the power `n` (the product of `n` twos) recursively. It returns zero for everything. Fix the base case."),
        """
        int cviceni(int n) {
            if (n == 0) {
                return 0;
            }
            return 2 * cviceni(n - 1);
        }
        """,
        """
        int cviceni(int n) {
            if (n == 0) {
                return 1;
            }
            return 2 * cviceni(n - 1);
        }
        """)
    add("recursion", ("Cifry pečeti", "The digits of a seal"),
        ("Číslo pečeti je `n * 137`. Vrať součet jeho číslic. Napiš si k tomu rekurzivní metodu, která z čísla po jedné odebírá poslední číslici.",
         "The seal number is `n * 137`. Return the sum of its digits. Write a recursive method that takes off the last digit one at a time."),
        """
        int cviceni(int n) {
            return -99;
        }
        """,
        """
        int soucetCislic(int x) {
            if (x < 10) {
                return x;
            }
            return x % 10 + soucetCislic(x / 10);
        }

        int cviceni(int n) {
            return soucetCislic(n * 137);
        }
        """)

    # ------------------------------------------------------------ oblast 5
    add("arrays", ("Nejhlubší měření", "The deepest reading"),
        ("Vrať největší hodnotu v neprázdném poli zmenšenou o `n`. Pole smí obsahovat i samá záporná čísla. Teď pro ně odpovídá špatně.",
         "Return the largest value in a nonempty array minus `n`. The array may hold only negative numbers. It answers wrongly for those."),
        """
        int cviceni(int[] hodnoty, int n) {
            int nejvetsi = 0;
            for (int hodnota : hodnoty) {
                if (hodnota > nejvetsi) {
                    nejvetsi = hodnota;
                }
            }
            return nejvetsi - n;
        }
        """,
        """
        int cviceni(int[] hodnoty, int n) {
            int nejvetsi = hodnoty[0];
            for (int hodnota : hodnoty) {
                if (hodnota > nejvetsi) {
                    nejvetsi = hodnota;
                }
            }
            return nejvetsi - n;
        }
        """, cases([[3, 9, 2], "{a}"], [[-4, -1, -9], 5], [[7], "{b}"]))
    add("arrays", ("Nad čarou", "Above the line"),
        ("Vrať, kolik čísel v poli je větších než `n`. Prázdné pole dává nulu.",
         "Return how many numbers in the array are greater than `n`. An empty array gives zero."),
        """
        int cviceni(int[] hodnoty, int n) {
            return -99;
        }
        """,
        """
        int cviceni(int[] hodnoty, int n) {
            int pocet = 0;
            for (int hodnota : hodnoty) {
                if (hodnota > n) {
                    pocet++;
                }
            }
            return pocet;
        }
        """, cases([[4, 11, 7, 2, 19], "{a}"], [[5, 6, 5], 5], [[], "{b}"], [[21, 30], "{b}"]))

    add("string", ("Dlouhá jména", "Long names"),
        ("Vrať, kolik jmen v seznamu má víc než `n` znaků.",
         "Return how many names in the list have more than `n` characters."),
        """
        int cviceni(List<String> jmena, int n) {
            return -99;
        }
        """,
        """
        int cviceni(List<String> jmena, int n) {
            int pocet = 0;
            for (String jmeno : jmena) {
                if (jmeno.length() > n) {
                    pocet++;
                }
            }
            return pocet;
        }
        """, cases([["Ada", "Borek", "Cyril", "Dorota"], "{a}"], [["Eliska", "Bo", "Kvetoslav"], 5], [[], "{b}"], [["Bartolomej"], "{b}"]))
    add("string", ("Poslední písmeno", "The last letter"),
        ("Metoda má spočítat slova, která končí na `a`. Při čtení posledního znaku sahá za konec textu. Oprav ji. Slova nejsou prázdná.",
         "The method should count words ending in `a`. Reading the last character it steps past the end of the text. Fix it. The words are never empty."),
        """
        int cviceni(List<String> slova) {
            int pocet = 0;
            for (String slovo : slova) {
                if (slovo.charAt(slovo.length()) == 'a') {
                    pocet++;
                }
            }
            return pocet;
        }
        """,
        """
        int cviceni(List<String> slova) {
            int pocet = 0;
            for (String slovo : slova) {
                if (slovo.charAt(slovo.length() - 1) == 'a') {
                    pocet++;
                }
            }
            return pocet;
        }
        """, cases([["lipa", "dub", "olsa"]], [["a"]], [[]], [["Ada", "Zora", "Jan", "kosa"]]))

    # ------------------------------------------------------------ oblast 6
    add("java_references", ("Skutečná kopie", "A real copy"),
        ("Metoda má první hodnotu zdvojnásobit jen v kopii a vrátit kopie * 1000 + originál. Kopie ale sdílí pole s originálem. Oprav ji.",
         "The method should double the first value in a copy only and return copy * 1000 + original. The copy shares the array with the original. Fix it."),
        """
        int cviceni(int[] vahy) {
            int[] kopie = vahy;
            kopie[0] *= 2;
            return kopie[0] * 1000 + vahy[0];
        }
        """,
        """
        int cviceni(int[] vahy) {
            int[] kopie = vahy.clone();
            kopie[0] *= 2;
            return kopie[0] * 1000 + vahy[0];
        }
        """, cases([[4, 1]], [[7]], [[1, 5, 2]]))
    add("java_references", ("Změna přes odkaz", "Changing through a reference"),
        ("Doplň metodu `pridej`, která ke každému prvku pole přičte `o`. Pole předané volajícím se tím změní, nic se nevrací.",
         "Write the method `pridej` (add) that adds `o` to every element of the array. The caller's array changes and nothing is returned."),
        """
        void pridej(int[] pole, int o) {
        }

        int cviceni(int n) {
            int[] mince = {1, 2, 3};
            pridej(mince, n);
            return mince[0] + mince[1] + mince[2];
        }
        """,
        """
        void pridej(int[] pole, int o) {
            for (int i = 0; i < pole.length; i++) {
                pole[i] += o;
            }
        }

        int cviceni(int n) {
            int[] mince = {1, 2, 3};
            pridej(mince, n);
            return mince[0] + mince[1] + mince[2];
        }
        """)

    add("java_equals", ("Heslo složené za běhu", "A password built at run time"),
        ("Vrať, kolik štítků se shoduje s heslem `klic` a číslo `n`. Metoda porovnává odkazy místo obsahu. Oprav ji.",
         "Return how many tags match the password `klic` followed by `n`. The method compares references instead of contents. Fix it."),
        """
        int cviceni(List<String> stitky, int n) {
            String heslo = "klic" + n;
            int pocet = 0;
            for (String stitek : stitky) {
                if (stitek == heslo) {
                    pocet++;
                }
            }
            return pocet;
        }
        """,
        """
        int cviceni(List<String> stitky, int n) {
            String heslo = "klic" + n;
            int pocet = 0;
            for (String stitek : stitky) {
                if (stitek.equals(heslo)) {
                    pocet++;
                }
            }
            return pocet;
        }
        """, cases([["klic5", "klic7", "klic5"], 5], [["klic2", "klic3", "klic4", "klic9"], "{a}"], [["klic1", "klic5"], "{b}"]))
    add("java_equals", ("Chybějící štítek", "A missing tag"),
        ("Spočítej štítky se slovem `med`. V poli může být i `null` za chybějící štítek a na tom metoda spadne. Oprav porovnání.",
         "Count the tags with the word `med`. The array may hold `null` for a missing tag and the method crashes on it. Fix the comparison."),
        """
        int cviceni(String[] stitky) {
            int pocet = 0;
            for (String stitek : stitky) {
                if (stitek.equals("med")) {
                    pocet++;
                }
            }
            return pocet;
        }
        """,
        """
        int cviceni(String[] stitky) {
            int pocet = 0;
            for (String stitek : stitky) {
                if ("med".equals(stitek)) {
                    pocet++;
                }
            }
            return pocet;
        }
        """, cases([["med", None, "sul"]], [["med", "med"]], [[None]], [[]], [["sul", "med", None, "med", "med"]]))

    # ------------------------------------------------------------ oblast 7
    add("java_classes", ("Výběr z měšce", "Drawing from the purse"),
        ("Doplň metodu `vyplat`: ubere `castka`, jen když je v měšci dost mincí. Jinak se zůstatek nezmění.",
         "Write the method `vyplat` (pay out): it removes `castka` only if the purse holds enough coins. Otherwise the balance stays."),
        """
        class Mesec {
            private int mince = 10;

            void vyplat(int castka) {
            }

            int zustatek() {
                return mince;
            }
        }

        int cviceni(int n) {
            Mesec mesec = new Mesec();
            mesec.vyplat(n);
            return mesec.zustatek();
        }
        """,
        """
        class Mesec {
            private int mince = 10;

            void vyplat(int castka) {
                if (castka <= mince) {
                    mince -= castka;
                }
            }

            int zustatek() {
                return mince;
            }
        }

        int cviceni(int n) {
            Mesec mesec = new Mesec();
            mesec.vyplat(n);
            return mesec.zustatek();
        }
        """, number([10], [11]))
    add("java_classes", ("Zapomenuté this", "The forgotten this"),
        ("Počítadlo má začít na hodnotě z konstruktoru a pak se jednou zvýšit. Vrací ale vždy 1. Oprav konstruktor.",
         "The counter should start at the constructor value and then go up once. It always returns 1. Fix the constructor."),
        """
        class Pocitadlo {
            private int stav;

            Pocitadlo(int stav) {
                stav = stav;
            }

            void zvys() {
                stav++;
            }

            int stav() {
                return stav;
            }
        }

        int cviceni(int n) {
            Pocitadlo pocitadlo = new Pocitadlo(n);
            pocitadlo.zvys();
            return pocitadlo.stav();
        }
        """,
        """
        class Pocitadlo {
            private int stav;

            Pocitadlo(int stav) {
                this.stav = stav;
            }

            void zvys() {
                stav++;
            }

            int stav() {
                return stav;
            }
        }

        int cviceni(int n) {
            Pocitadlo pocitadlo = new Pocitadlo(n);
            pocitadlo.zvys();
            return pocitadlo.stav();
        }
        """)
    add("java_classes", ("Stejná runa v batohu", "The same rune in the bag"),
        ("`contains` hledá podle metody `equals`. Bez ní pozná jen tentýž objekt. Doplň do `Runa` metodu `equals`, která porovná znak i sílu.",
         "`contains` searches using the method `equals`. Without it only the very same object counts. Add `equals` to `Runa` comparing both the sign and the power."),
        """
        class Runa {
            private final String znak;
            private final int sila;

            Runa(String znak, int sila) {
                this.znak = znak;
                this.sila = sila;
            }
        }

        int cviceni(int n) {
            List<Runa> batoh = new ArrayList<>();
            batoh.add(new Runa("ohen", 5));
            return batoh.contains(new Runa("ohen", n)) ? 1 : 0;
        }
        """,
        """
        class Runa {
            private final String znak;
            private final int sila;

            Runa(String znak, int sila) {
                this.znak = znak;
                this.sila = sila;
            }

            @Override
            public boolean equals(Object jina) {
                return jina instanceof Runa runa && runa.sila == sila && runa.znak.equals(znak);
            }

            @Override
            public int hashCode() {
                return Objects.hash(znak, sila);
            }
        }

        int cviceni(int n) {
            List<Runa> batoh = new ArrayList<>();
            batoh.add(new Runa("ohen", 5));
            return batoh.contains(new Runa("ohen", n)) ? 1 : 0;
        }
        """)

    add("familiar", ("Nejvyšší zahlédnutá hodnota", "The highest value seen"),
        ("Doplň `zapis`: do mapy `stav` uloží pod klíč `nej` nejvyšší dosud zapsanou hodnotu.",
         "Write `zapis` (record): store the highest value written so far in the `stav` map under the key `nej`."),
        """
        void zapis(Map<String, Integer> stav, int hodnota) {
        }

        int cviceni(int n) {
            Map<String, Integer> stav = new HashMap<>();
            zapis(stav, 3);
            zapis(stav, n);
            zapis(stav, 7);
            return stav.getOrDefault("nej", 0);
        }
        """,
        """
        void zapis(Map<String, Integer> stav, int hodnota) {
            if (hodnota > stav.getOrDefault("nej", 0)) {
                stav.put("nej", hodnota);
            }
        }

        int cviceni(int n) {
            Map<String, Integer> stav = new HashMap<>();
            zapis(stav, 3);
            zapis(stav, n);
            zapis(stav, 7);
            return stav.getOrDefault("nej", 0);
        }
        """)
    add("familiar", ("Zapomnětlivá sova", "The forgetful owl"),
        ("`tik` má počítat volání v mapě, kterou dostane. Ta ale zůstává prázdná. Oprav metodu `tik`.",
         "`tik` (tick) should count calls in the map it receives. The map stays empty. Fix the method `tik`."),
        """
        void tik(Map<String, Integer> stav) {
            Map<String, Integer> nova = new HashMap<>();
            nova.put("tiky", nova.getOrDefault("tiky", 0) + 1);
        }

        int cviceni(int n) {
            Map<String, Integer> stav = new HashMap<>();
            for (int i = 0; i < n; i++) {
                tik(stav);
            }
            return stav.getOrDefault("tiky", 0);
        }
        """,
        """
        void tik(Map<String, Integer> stav) {
            stav.put("tiky", stav.getOrDefault("tiky", 0) + 1);
        }

        int cviceni(int n) {
            Map<String, Integer> stav = new HashMap<>();
            for (int i = 0; i < n; i++) {
                tik(stav);
            }
            return stav.getOrDefault("tiky", 0);
        }
        """)

    # ------------------------------------------------------------ oblast 8
    add("java_streams", ("Délky dlouhých slov", "Lengths of long words"),
        ("Sečti délky slov, která mají víc než `n` znaků. Použij proud.",
         "Add up the lengths of words that have more than `n` characters. Use a stream."),
        """
        int cviceni(List<String> slova, int n) {
            return -99;
        }
        """,
        """
        int cviceni(List<String> slova, int n) {
            return slova.stream().mapToInt(String::length).filter(delka -> delka > n).sum();
        }
        """, cases([["meč", "kopí", "kladivo", "sekera"], "{a}"], [["halapartna", "luk", "praporec"], 5], [[], "{b}"], [["x"], "{b}"]))
    add("java_streams", ("Nejtěžší ulovené kusy", "The heaviest catches"),
        ("Metoda má sečíst `n` nejvyšších hodnot ze seznamu. Sčítá ale ty nejnižší. Oprav řazení.",
         "The method should add the `n` highest values of the list. It adds the lowest ones. Fix the sorting."),
        """
        int cviceni(List<Integer> vahy, int n) {
            return vahy.stream().sorted().limit(n).mapToInt(x -> x).sum();
        }
        """,
        """
        int cviceni(List<Integer> vahy, int n) {
            return vahy.stream().sorted(Comparator.reverseOrder()).limit(n).mapToInt(x -> x).sum();
        }
        """, cases([[4, 9, 1, 7, 3, 8, 2, 6, 5, 10, 11, 12], "{a}"], [[10, 2, 8, 4, 6, 1, 9, 3], 5], [[5, 1, 2], "{b}"]))
