"""Další úlohy k tématům oblastí 9 až 17 na nástěnku a ke zkoušce (vedle té z temata.py)."""
from kit import code
from java.procvicovani_zaklady import cases


def fill(lang):
    def add(topic, name, task, starter, solution, tests=None):
        lang.practice(topic, name, task, code(starter), code(solution), tests=tests)

    number = lambda *extra: cases(["{a}"], [5], *extra, ["{b}"])

    # ------------------------------------------------------------ oblast 9
    add("java_exceptions", ("Vlastní odmítnutí", "Your own refusal"),
        ("Doplň `zkontroluj`: pro číslo nad 10 vyhodí `IllegalArgumentException`. Volající ho zachytí a vrátí -1.",
         "Write `zkontroluj` (check): for a number above 10 it throws `IllegalArgumentException`. The caller catches it and returns -1."),
        """
        void zkontroluj(int n) {
        }

        int cviceni(int n) {
            try {
                zkontroluj(n);
                return n * 2;
            } catch (IllegalArgumentException chyba) {
                return -1;
            }
        }
        """,
        """
        void zkontroluj(int n) {
            if (n > 10) {
                throw new IllegalArgumentException("moc velké číslo");
            }
        }

        int cviceni(int n) {
            try {
                zkontroluj(n);
                return n * 2;
            } catch (IllegalArgumentException chyba) {
                return -1;
            }
        }
        """, number([11], [10]))
    add("java_exceptions", ("Počítadlo ve finally", "A counter in finally"),
        ("Každý pokus se má započítat, i když dělení selže. Metoda vrací výsledek * 10 + počet pokusů a při dělení nulou pokus ztrácí.",
         "Every attempt should be counted, even when the division fails. The method returns result * 10 + attempts and loses the attempt on division by zero."),
        """
        int cviceni(int n) {
            int pokusy = 0;
            int vysledek = -1;
            try {
                vysledek = 100 / n;
                pokusy++;
            } catch (ArithmeticException chyba) {
                vysledek = -1;
            }
            return vysledek * 10 + pokusy;
        }
        """,
        """
        int cviceni(int n) {
            int pokusy = 0;
            int vysledek = -1;
            try {
                vysledek = 100 / n;
            } catch (ArithmeticException chyba) {
                vysledek = -1;
            } finally {
                pokusy++;
            }
            return vysledek * 10 + pokusy;
        }
        """, number([0]))
    add("java_exceptions", ("Špatný druh výjimky", "The wrong exception type"),
        ("Metoda má vrátit prvek pole, a když je index mimo pole, -1. Zachytává ale jinou výjimku, než která vznikne. Oprav `catch`.",
         "The method should return an array element, or -1 when the index is outside. It catches a different exception from the one thrown. Fix the `catch`."),
        """
        int cviceni(int[] zasoby, int index) {
            try {
                return zasoby[index];
            } catch (ArithmeticException chyba) {
                return -1;
            }
        }
        """,
        """
        int cviceni(int[] zasoby, int index) {
            try {
                return zasoby[index];
            } catch (ArrayIndexOutOfBoundsException chyba) {
                return -1;
            }
        }
        """, cases([[4, 8], 1], [[4, 8], 5], [[], 0], [[7, 2, 9], 0]))

    # ------------------------------------------------------------ oblast 10
    add("java_io", ("Součet řádků", "Adding up the lines"),
        ("Dostaneš řádky s celými čísly, jak je přečetl `IO.readln`. Vrať jejich součet. Bez řádků je to nula.",
         "You get lines with whole numbers, as `IO.readln` read them. Return their sum. With no lines it is zero."),
        """
        int cviceni(String[] radky) {
            return -99;
        }
        """,
        """
        int cviceni(String[] radky) {
            int soucet = 0;
            for (String radek : radky) {
                soucet += Integer.parseInt(radek);
            }
            return soucet;
        }
        """, cases([["4", "6"]], [["12", "-2", "5"]], [[]], [["100"]]))
    add("java_io", ("Spojený text", "Glued text"),
        ("K číslu přečtenému z textu se mají přičíst 4. Místo toho se čtyřka přilepí na konec textu. Oprav to.",
         "Four should be added to the number read from text. Instead the digit 4 is glued to the end of the text. Fix it."),
        """
        int cviceni(int n) {
            String text = "" + n;
            return Integer.parseInt(text + 4);
        }
        """,
        """
        int cviceni(int n) {
            String text = "" + n;
            return Integer.parseInt(text) + 4;
        }
        """)

    # ------------------------------------------------------------ oblast 11
    add("java_records", ("Objem bedny", "The volume of a crate"),
        ("Doplň metodu `objem` záznamu `Bedna`. Vrací součin šířky, výšky a hloubky.",
         "Write the method `objem` (volume) of the record `Bedna` (crate). It returns width times height times depth."),
        """
        record Bedna(int sirka, int vyska, int hloubka) {
            int objem() {
                return 0;
            }
        }

        int cviceni(int n) {
            return new Bedna(n, 2, 3).objem();
        }
        """,
        """
        record Bedna(int sirka, int vyska, int hloubka) {
            int objem() {
                return sirka * vyska * hloubka;
            }
        }

        int cviceni(int n) {
            return new Bedna(n, 2, 3).objem();
        }
        """)
    add("java_records", ("Dva stejné body", "Two equal points"),
        ("Záznam si sám vytvoří `equals` i `hashCode` podle údajů. Metoda ale porovnává přes `==`, takže stejný cíl nepozná. Oprav ji.",
         "A record makes its own `equals` and `hashCode` from its data. The method compares with `==`, so it never recognises an equal target. Fix it."),
        """
        record Bod(int x, int y) {}

        int cviceni(int n) {
            Bod cil = new Bod(5, 1);
            Bod dopad = new Bod(n, 1);
            return dopad == cil ? 1 : 0;
        }
        """,
        """
        record Bod(int x, int y) {}

        int cviceni(int n) {
            Bod cil = new Bod(5, 1);
            Bod dopad = new Bod(n, 1);
            return dopad.equals(cil) ? 1 : 0;
        }
        """)

    # ------------------------------------------------------------ oblast 12
    add("java_collections", ("Nejčastější zásilka", "The most frequent parcel"),
        ("Vrať, kolikrát se v seznamu objeví slovo, které je v něm nejčastěji. Pro prázdný seznam vrať nulu.",
         "Return how many times the most frequent word appears in the list. Return zero for an empty list."),
        """
        int cviceni(List<String> slova) {
            return -99;
        }
        """,
        """
        int cviceni(List<String> slova) {
            Map<String, Integer> pocty = new HashMap<>();
            int nejvic = 0;
            for (String slovo : slova) {
                int pocet = pocty.merge(slovo, 1, Integer::sum);
                nejvic = Math.max(nejvic, pocet);
            }
            return nejvic;
        }
        """, cases([["med", "sul", "med"]], [["lano"]], [[]], [["c", "d", "d", "d", "c"]]))
    add("java_collections", ("Pečetě v množině", "Seals in a set"),
        ("Množina má držet každé číslo pečeti jen jednou. `equals` už porovnává čísla, ale `hashCode` chybí, takže `HashSet` stejné pečetě nenajde. Doplň ho.",
         "A set should keep each seal number once. `equals` already compares numbers but `hashCode` is missing, so the `HashSet` misses equal seals. Add it."),
        """
        class Pecet {
            private final int cislo;

            Pecet(int cislo) {
                this.cislo = cislo;
            }

            @Override
            public boolean equals(Object jina) {
                return jina instanceof Pecet pecet && pecet.cislo == cislo;
            }
        }

        int cviceni(int n) {
            Set<Pecet> peceti = new HashSet<>();
            peceti.add(new Pecet(5));
            peceti.add(new Pecet(n));
            return peceti.size();
        }
        """,
        """
        class Pecet {
            private final int cislo;

            Pecet(int cislo) {
                this.cislo = cislo;
            }

            @Override
            public boolean equals(Object jina) {
                return jina instanceof Pecet pecet && pecet.cislo == cislo;
            }

            @Override
            public int hashCode() {
                return Integer.hashCode(cislo);
            }
        }

        int cviceni(int n) {
            Set<Pecet> peceti = new HashSet<>();
            peceti.add(new Pecet(5));
            peceti.add(new Pecet(n));
            return peceti.size();
        }
        """)

    # ------------------------------------------------------------ oblast 13
    add("java_copy", ("Kopie seznamu", "Copying a list"),
        ("Do kopie se má přidat trojka, originál má zůstat s jedinou položkou. Metoda vrací velikost originálu * 100 + velikost kopie * 10 + první položku.",
         "Three should be added to the copy while the original keeps its single item. The method returns original size * 100 + copy size * 10 + first item."),
        """
        int cviceni(int n) {
            List<Integer> puvodni = new ArrayList<>();
            puvodni.add(n);
            List<Integer> kopie = puvodni;
            kopie.add(3);
            return puvodni.size() * 100 + kopie.size() * 10 + puvodni.get(0);
        }
        """,
        """
        int cviceni(int n) {
            List<Integer> puvodni = new ArrayList<>();
            puvodni.add(n);
            List<Integer> kopie = new ArrayList<>(puvodni);
            kopie.add(3);
            return puvodni.size() * 100 + kopie.size() * 10 + puvodni.get(0);
        }
        """)
    add("java_copy", ("Pořadí pozpátku", "Order reversed"),
        ("Napiš `otoc`, která vrátí nové pole s prvky v opačném pořadí a původní pole nechá beze změny.",
         "Write `otoc` (reverse): return a new array with the elements in reverse order and leave the original unchanged."),
        """
        int[] otoc(int[] pole) {
            return pole;
        }

        int cviceni(int[] cisla) {
            int[] obracene = otoc(cisla);
            return obracene[0] * 10 + cisla[0];
        }
        """,
        """
        int[] otoc(int[] pole) {
            int[] nove = new int[pole.length];
            for (int i = 0; i < pole.length; i++) {
                nove[pole.length - 1 - i] = pole[i];
            }
            return nove;
        }

        int cviceni(int[] cisla) {
            int[] obracene = otoc(cisla);
            return obracene[0] * 10 + cisla[0];
        }
        """, cases([[1, 2, 3]], [[7, 9]], [[4]], [[5, 6, 7, 8]]))

    # ------------------------------------------------------------ oblast 14
    add("java_resources", ("Dvoje dveře", "Two doors"),
        ("Otevři v jednom `try` nejdřív dveře `A` a potom `B`, do zápisu mezi ně připiš `n` a vrať zápis. Dveře se samy zavřou v opačném pořadí.",
         "In one `try` open door `A` and then door `B`, append `n` to the log between them and return the log. The doors close by themselves in reverse order."),
        """
        class Dvere implements AutoCloseable {
            private final StringBuilder zapis;
            private final String jmeno;

            Dvere(StringBuilder zapis, String jmeno) {
                this.zapis = zapis;
                this.jmeno = jmeno;
                zapis.append("+" + jmeno);
            }

            public void close() {
                zapis.append("-" + jmeno);
            }
        }

        String cviceni(int n) {
            StringBuilder zapis = new StringBuilder();
            return zapis.toString();
        }
        """,
        """
        class Dvere implements AutoCloseable {
            private final StringBuilder zapis;
            private final String jmeno;

            Dvere(StringBuilder zapis, String jmeno) {
                this.zapis = zapis;
                this.jmeno = jmeno;
                zapis.append("+" + jmeno);
            }

            public void close() {
                zapis.append("-" + jmeno);
            }
        }

        String cviceni(int n) {
            StringBuilder zapis = new StringBuilder();
            try (Dvere prvni = new Dvere(zapis, "A"); Dvere druhe = new Dvere(zapis, "B")) {
                zapis.append(n);
            }
            return zapis.toString();
        }
        """)
    add("java_resources", ("Svitek zůstal otevřený", "The scroll stayed open"),
        ("Čtení pro číslo nad 3 vyhodí výjimku a svitek zůstane otevřený. Metoda vrací 100 za zavřený svitek a k tomu `n`. Zavírání nech na `try` se zdrojem.",
         "Reading a number above 3 throws and the scroll stays open. The method returns 100 for a closed scroll plus `n`. Leave closing to try-with-resources."),
        """
        class Svitek implements AutoCloseable {
            boolean zavreny;

            public void close() {
                zavreny = true;
            }
        }

        void precti(int n) {
            if (n > 3) {
                throw new IllegalStateException("moc dlouhé");
            }
        }

        int cviceni(int n) {
            Svitek svitek = new Svitek();
            try {
                precti(n);
                svitek.close();
            } catch (IllegalStateException chyba) {
                IO.println(chyba.getMessage());
            }
            return (svitek.zavreny ? 100 : 0) + n;
        }
        """,
        """
        class Svitek implements AutoCloseable {
            boolean zavreny;

            public void close() {
                zavreny = true;
            }
        }

        void precti(int n) {
            if (n > 3) {
                throw new IllegalStateException("moc dlouhé");
            }
        }

        int cviceni(int n) {
            Svitek svitek = new Svitek();
            try (Svitek pujcka = svitek) {
                precti(n);
            } catch (IllegalStateException chyba) {
                IO.println(chyba.getMessage());
            }
            return (svitek.zavreny ? 100 : 0) + n;
        }
        """)

    # ------------------------------------------------------------ oblast 15
    add("java_tests", ("Obě meze", "Both boundaries"),
        ("Číslo od 1 do 10 včetně má dát 1, ostatní 0. Na hranici 10 metoda chybuje. Oprav ji.",
         "A number from 1 to 10 inclusive should give 1, anything else 0. The method is wrong at the boundary 10. Fix it."),
        """
        int cviceni(int n) {
            if (n >= 1 && n < 10) {
                return 1;
            }
            return 0;
        }
        """,
        """
        int cviceni(int n) {
            if (n >= 1 && n <= 10) {
                return 1;
            }
            return 0;
        }
        """, number([10], [0], [11]))
    add("java_tests", ("Kontrolní metoda", "A checking method"),
        ("Doplň `over`: při neshodě skutečné a očekávané hodnoty vyhodí `AssertionError`. Metoda `cviceni` spočítá, kolik kontrol selhalo.",
         "Write `over` (check): on a mismatch between the actual and expected value it throws `AssertionError`. `cviceni` counts how many checks failed."),
        """
        void over(int skutecne, int ocekavane) {
        }

        int cviceni(int[] skutecne, int[] ocekavane) {
            int neshody = 0;
            for (int i = 0; i < skutecne.length; i++) {
                try {
                    over(skutecne[i], ocekavane[i]);
                } catch (AssertionError chyba) {
                    neshody++;
                }
            }
            return neshody;
        }
        """,
        """
        void over(int skutecne, int ocekavane) {
            if (skutecne != ocekavane) {
                throw new AssertionError("čekáno " + ocekavane + ", vyšlo " + skutecne);
            }
        }

        int cviceni(int[] skutecne, int[] ocekavane) {
            int neshody = 0;
            for (int i = 0; i < skutecne.length; i++) {
                try {
                    over(skutecne[i], ocekavane[i]);
                } catch (AssertionError chyba) {
                    neshody++;
                }
            }
            return neshody;
        }
        """, cases([[1, 2, 3], [1, 5, 3]], [[4], [4]], [[0, 0], [1, 1]], [[], []]))

    # ------------------------------------------------------------ oblast 16
    add("java_switch", ("Propadávající větve", "Falling-through branches"),
        ("Body se mají přidělit jen podle jedné větve. Stará podoba `switch` bez `break` ale propadá dál. Přepiš ho se šipkami.",
         "Points should come from a single branch. The old `switch` without `break` falls through. Rewrite it with arrows."),
        """
        int cviceni(int n) {
            int body = 0;
            switch (n % 4) {
                case 0:
                    body += 1;
                case 1:
                    body += 10;
                case 2:
                    body += 100;
                default:
                    body += 1000;
            }
            return body;
        }
        """,
        """
        int cviceni(int n) {
            return switch (n % 4) {
                case 0 -> 1;
                case 1 -> 10;
                case 2 -> 100;
                default -> 1000;
            };
        }
        """)
    add("java_switch", ("Plocha tvarů", "The area of shapes"),
        ("Doplň `plocha` pomocí `switch` se vzory: čtverec má plochu strana krát strana, obdélník šířka krát výška.",
         "Write `plocha` (area) with a pattern `switch`: a square has side times side, a rectangle width times height."),
        """
        sealed interface Tvar permits Ctverec, Obdelnik {}

        record Ctverec(int strana) implements Tvar {}

        record Obdelnik(int sirka, int vyska) implements Tvar {}

        int plocha(Tvar tvar) {
            return 0;
        }

        int cviceni(int n) {
            return plocha(new Ctverec(n)) + plocha(new Obdelnik(n, 2));
        }
        """,
        """
        sealed interface Tvar permits Ctverec, Obdelnik {}

        record Ctverec(int strana) implements Tvar {}

        record Obdelnik(int sirka, int vyska) implements Tvar {}

        int plocha(Tvar tvar) {
            return switch (tvar) {
                case Ctverec ctverec -> ctverec.strana() * ctverec.strana();
                case Obdelnik obdelnik -> obdelnik.sirka() * obdelnik.vyska();
            };
        }

        int cviceni(int n) {
            return plocha(new Ctverec(n)) + plocha(new Obdelnik(n, 2));
        }
        """)

    # ------------------------------------------------------------ oblast 17
    add("java_ledger", ("Nejvíc dodaného zboží", "The most delivered goods"),
        ("Každý záznam je `zboží:kusy`. Sečti kusy po zboží a vrať nejvyšší součet. Bez záznamů je to nula.",
         "Each entry is `goods:pieces`. Sum the pieces per goods and return the highest total. With no entries it is zero."),
        """
        int cviceni(String[] zaznamy) {
            return -99;
        }
        """,
        """
        int cviceni(String[] zaznamy) {
            Map<String, Integer> soucty = new HashMap<>();
            for (String zaznam : zaznamy) {
                String[] casti = zaznam.split(":");
                soucty.merge(casti[0], Integer.parseInt(casti[1]), Integer::sum);
            }
            return soucty.values().stream().mapToInt(x -> x).max().orElse(0);
        }
        """, cases([["lano:3", "sul:5", "lano:4"]], [["med:2"]], [[]], [["a:9", "b:4", "b:4"]]))
    add("java_ledger", ("Přeskočit vadný příjem", "Skip the bad entry"),
        ("Záznam `Prijem` odmítne záporný počet výjimkou. Sečti platné dávky a vadnou přeskoč. Teď na první vadné všechno spadne.",
         "The record `Prijem` rejects a negative count with an exception. Add up the valid batches and skip the bad one. Right now everything crashes at the first bad one."),
        """
        record Prijem(int kusy) {
            Prijem {
                if (kusy < 0) {
                    throw new IllegalArgumentException("záporný počet");
                }
            }
        }

        int cviceni(int[] davky) {
            int soucet = 0;
            for (int davka : davky) {
                soucet += new Prijem(davka).kusy();
            }
            return soucet;
        }
        """,
        """
        record Prijem(int kusy) {
            Prijem {
                if (kusy < 0) {
                    throw new IllegalArgumentException("záporný počet");
                }
            }
        }

        int cviceni(int[] davky) {
            int soucet = 0;
            for (int davka : davky) {
                try {
                    soucet += new Prijem(davka).kusy();
                } catch (IllegalArgumentException chyba) {
                    IO.println(chyba.getMessage());
                }
            }
            return soucet;
        }
        """, cases([[3, -1, 5]], [[2, 2]], [[-5]], [[]]))
