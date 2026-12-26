"""Citadela: objekty s vlastním stavem a dohody mezi typy."""
from kit import code
from java._pisarna import cases, demo, exercise, field, hack, method, predict


def fill(lang):
    truhla = code("""
        class Truhla {
            private int mince;

            Truhla(int mince) {
                this.mince = mince;
            }

            int stav() {
                return mince;
            }

            void vloz(int kolik) {
                mince += kolik;
            }
        }
    """) + "\n"

    demo(lang, "r7_d1", "castellan", ("Dvě truhly se stejným klíčem", "Two chests with the same key"),
         ("Ilsa založí dvě truhly přes `new Truhla`. Konstruktor má stejné jméno jako třída a nastaví počáteční stav. `this.mince` znamená mince přímo v právě použité truhle.",
          "Ilsa creates two chests with `new Truhla`. The constructor has the class name and sets the initial state. `this.mince` means the coins in this particular chest."),
         "Truhla leva = new Truhla(4);\nTruhla prava = new Truhla(9);\nleva.vloz(3);\nIO.println(leva.stav());\nIO.println(prava.stav());", "7\n9", prefix=truhla)

    predict(lang, "r7_q01", "herald", ("Tribuna s vlastní pokladnou", "The stand with its own till"),
            ("Hlasatel sbírá vstupné do dvou samostatných truhel. Jaké zůstatky vyhlásí po dvou vkladech?",
             "The herald collects admission money in two separate chests. What balances does he announce after two deposits?"),
            "Truhla vlevo = new Truhla(2);\nTruhla vpravo = new Truhla(11);\nvlevo.vloz(3);\nvlevo.vloz(1);\nIO.println(vlevo.stav());\nIO.println(vpravo.stav());",
            "6\n11", ("Zapisuj změny jen k truhle, na které se zavolá vloz.", "Record changes only for the chest that receives vloz."), prefix=truhla)

    exercise(lang.write, "r7_q02", "armorer", ("Bedna na záložní hřeby", "A box of spare rivets"),
             ("Zbrojíř založí truhlu s `zasoba` mincemi na nákup hřebů. Přijde do ní `prichozi` mincí. Vlož je metodou truhly a vrať stav, který ti truhla po vkladu ohlásí. Vklad i zásoba mohou být nulové.",
              "The armourer starts a chest with `zasoba` coins for buying rivets. It receives `prichozi` coins. Return the chest balance after the deposit. Either amount may be zero."),
             "int rozpocet(int zasoba, int prichozi)", "return 0;",
             "Truhla truhla = new Truhla(zasoba);\ntruhla.vloz(prichozi);\nreturn truhla.stav();",
             [([6, 8], 14), ([3, 5], 8)], [([0, 0], 0), ([0, 2], 2)],
             ("Truhla svůj stav sama chrání. Má ale metodu pro vklad i pro čtení.", "The chest protects its state, but it has a method for deposits and one for reading it."), prefix=truhla)

    exercise(lang.fix, "r7_q03", "castellan", ("Konstruktor přísahy", "The oath constructor"),
             ("Ilsa každému novému strážnému zapíše počet splněných služeb. Konstruktor má uložit svůj parametr do objektu. Oprav chybu, kvůli které nový strážný vždy hlásí nulu.",
              "Ilsa records a duty count for each new guard. The constructor should store its parameter in the object. Fix the mistake that makes a new guard always report zero."),
             "int sluzby(int pocet)", "return new Strazny(pocet).pocet();", "return new Strazny(pocet).pocet();",
             [([4], 4), ([9], 9)], [([0], 0), ([1], 1)],
             ("Parametr zakrývá stejně pojmenovaný atribut objektu. K atributu se dostaneš přes this.",
              "The parameter masks the field with the same name. Use this to refer to the field."),
             prefix=code("""
                 class Strazny {
                     private int pocet;

                     Strazny(int pocet) {
                         pocet = pocet;
                     }

                     int pocet() {
                         return pocet;
                     }
                 }
             """) + "\n")
    lang.quests["r7_q03"]["solution"] = lang.quests["r7_q03"]["solution"].replace("pocet = pocet;", "this.pocet = pocet;")

    exercise(lang.blanks, "r7_q04", "squire", ("Hrot se zarážkou", "A shaft with a collar"),
             ("Panoš počítá délku kopí z násady a hrotu. Doplň hlavičku, aby `Kopi` dědilo délku násady z `Zbran`. Metoda `delka` v `Kopi` už hrot přičítá. Nulový hrot délku nemění.",
              "The squire builds a spear length from its shaft and point. Fill the declaration so `Kopi` inherits shaft length from `Zbran`. The `delka` method in `Kopi` already adds the point. A zero-length point adds nothing."),
             "int delkaKopi(int nasada, int hrot)", "return new Kopi(nasada, hrot).delka();", "return new Kopi(nasada, hrot).delka();",
             [([8, 2], 10), ([3, 4], 7)], [([8, 0], 8), ([0, 3], 3)],
             ("Zápis class Potomek extends Rodic říká, odkud třída dědí metody.",
              "The declaration class Child extends Parent indicates where the class inherits methods from."),
             prefix=code("""
                 class Zbran {
                     protected int nasada;
                     Zbran(int nasada) { this.nasada = nasada; }
                     int delka() { return nasada; }
                 }

                 class Kopi ____ Zbran {
                     private int hrot;
                     Kopi(int nasada, int hrot) {
                         super(nasada);
                         this.hrot = hrot;
                     }
                     @Override
                     int delka() { return nasada + hrot; }
                 }
             """) + "\n")
    lang.quests["r7_q04"]["solution"] = lang.quests["r7_q04"]["solution"].replace("____", "extends")

    predict(lang, "r7_q05", "scholar", ("Dva druhy pozdravu", "Two kinds of greeting"),
            ("Učenec zkouší, co udělá proměnná s typem `Volajici`, když ve skutečnosti odkazuje na `Trubac`. Jaký pozdrav se vypíše?",
             "The scholar tests what a variable of type `Volajici` does when it actually refers to a `Trubac` (a trumpeter). Which greeting appears?"),
            "Volajici hlas = new Trubac();\nIO.println(hlas.pozdrav());", "trara",
            ("Přepsanou metodu vybírá skutečný typ objektu.", "The object's actual type determines the overridden method."),
            prefix=code("""
                class Volajici {
                    String pozdrav() { return "halo"; }
                }

                class Trubac extends Volajici {
                    @Override
                    String pozdrav() { return "trara"; }
                }
            """) + "\n")

    poplatek = code("""
        interface Poplatek {
            int cena(int kusy);
        }

        class Osobne implements Poplatek {
            public int cena(int kusy) { return 2 * kusy; }
        }

        class SeZavozem implements Poplatek {
            public int cena(int kusy) { return 3 * kusy + 5; }
        }
    """) + "\n"
    exercise(lang.write, "r7_q06", "herald", ("Oznámení ceny zásilky", "Announcing the price of a delivery"),
             ("Hlasatel oznamuje cenu vyzvednutí a dovozu. `Poplatek` je rozhraní s metodou `cena`. Podle `dovoz` vyber mezi třídami `Osobne` a `SeZavozem`. Za dovoz se platí paušál i při nule kusů.",
              "The herald announces the cost of collection and delivery. `Poplatek` is an interface with the `cena` method. Use `dovoz` to choose between `Osobne` (collection) and `SeZavozem` (delivery). The delivery fee applies even to zero items."),
             "int oznamCenu(int kusy, boolean dovoz)", "return 0;",
             "Poplatek druh;\nif (dovoz) {\n    druh = new SeZavozem();\n} else {\n    druh = new Osobne();\n}\nreturn druh.cena(kusy);",
             [([3, False], 6), ([3, True], 14)], [([0, True], 5), ([0, False], 0)],
             ("Oba druhy umějí metodu cena, i když její výpočet mají rozdílný.", "Both types provide cena, with different calculations."), prefix=poplatek)

    predict(lang, "r7_q07", "armorer", ("Zkušební řežba", "The armour drill"),
            ("Zbrojíř třikrát zkouší stejný štít. Po každé zkoušce mu metoda odebere dvě jednotky odolnosti a vypíše stav. Stav si mezi voláními drží v mapě, kterou dostane pokaždé tutéž. Jaké tři řádky se objeví?",
             "The armourer tests the same shield three times. On each test the method removes two units of strength and prints the current state. It keeps the state between calls in a map, the same one every time. Which three lines appear?"),
            "Map<String, Integer> pamet = new HashMap<>();\nuder(pamet);\nuder(pamet);\nuder(pamet);", "5\n3\n1",
            ("Všechna volání čtou a zapisují stejnou mapu.", "Every call reads and writes the same map."),
            prefix=code("""
                void uder(Map<String, Integer> pamet) {
                    int stav = pamet.getOrDefault("stit", 7) - 2;
                    pamet.put("stit", stav);
                    IO.println(stav);
                }
            """) + "\n")

    exercise(lang.fix, "r7_q08", "scholar", ("Komora s přirážkou", "The chamber with a surcharge"),
             ("Učenec účtuje základ zděděný z rodičovské třídy a k němu přirážku. Oprav výpočet potomka, který dnes základ k ceně vůbec nepřičítá.",
              "The scholar charges the base cost inherited from the parent class once and the surcharge once. Fix the child calculation, which currently leaves the base cost out."),
             "int komora(int zaklad, int navic)", "return new VzdySucha(zaklad, navic).cena();",
             "return new VzdySucha(zaklad, navic).cena();", [([8, 3], 11), ([2, 5], 7)], [([7, 0], 7), ([0, 2], 2)],
             ("Potomek vidí pole zaklad díky označení protected.", "The child can see the zaklad field because it is marked protected."),
             prefix=code("""
                 class Komora {
                     protected int zaklad;
                     Komora(int zaklad) { this.zaklad = zaklad; }
                     int cena() { return zaklad; }
                 }

                 class VzdySucha extends Komora {
                     private int navic;
                     VzdySucha(int zaklad, int navic) {
                         super(zaklad);
                         this.navic = navic;
                     }
                     @Override
                     int cena() { return navic; }
                 }
             """) + "\n")
    lang.quests["r7_q08"]["solution"] = lang.quests["r7_q08"]["solution"].replace("return navic;", "return zaklad + navic;")

    exercise(lang.write, "r7_q09", "castellan", ("Dvě městské pokladny", "Two municipal tills"),
             ("Ilsa přesune částku `kolik` z první pokladny do druhé. Částka je od nuly po počáteční zůstatek první. Vrať dva zůstatky po přesunu v poli, nejdřív první a pak druhý.",
              "Ilsa moves `kolik` coins from the first till to the second. The amount ranges from zero to the first till's starting balance. Return the two balances after the transfer in an array, first till followed by second."),
             "int[] presun(int prvni, int druha, int kolik)", "return new int[0];",
             "Truhla a = new Truhla(prvni);\nTruhla b = new Truhla(druha);\na.vloz(-kolik);\nb.vloz(kolik);\nreturn new int[] {a.stav(), b.stav()};",
             [([8, 3, 4], [4, 7]), ([5, 0, 5], [0, 5])], [([2, 5, 0], [2, 5]), ([0, 0, 0], [0, 0])],
             ("Peníze přicházejí do jedné truhly a zároveň odcházejí ze druhé. Přičtení záporné hodnoty ji ubere.", "The money enters one chest and leaves the other. Adding a negative value takes coins out."), prefix=truhla)

    lang.parsons("r7_q10", "squire", ("Cvičný štítek", "A practice label"),
                 ("Panoš věší na výstroj štítky s čísly. Seřaď třídu `Stitek` a metodu `cisloStitku` tak, aby si štítek své číslo zapamatoval a metoda ho vrátila. Číslo 0 je platná značka.",
                  "The squire hangs numbered labels on equipment. Arrange the `Stitek` (label) class and the `cisloStitku` method so the label remembers its number and the method returns it. Zero is a valid mark."),
                 entry="cisloStitku", lines=["class Stitek {", "    private int cislo;", "    Stitek(int cislo) {",
                   "        this.cislo = cislo;", "    }", "    int hodnota() { return cislo; }", "}",
                   "int cisloStitku(int cislo) {", "    return new Stitek(cislo).hodnota();", "}"],
                 distractors=["        cislo = cislo;"],
                 tests=cases([([5], 5), ([11], 11)], [([0], 0)]),
                 hints=[("Uvnitř konstruktoru má být to, co se provede při new.", "Put the work done by new inside the constructor.")])

    exercise(lang.modify, "r7_q11", "herald", ("Vyzvednutí proti dovozu", "Collection and delivery together"),
             ("Hlasatel porovnává cenu vyzvednutí s cenou stejné objednávky s dovozem. Nyní vrací obě ceny jako součet. Změň metodu, aby vrátila cenu dovozu minus cenu vyzvednutí. Platí také pro prázdnou objednávku.",
              "The herald compares collection with delivery of the same order. Currently he returns the sum of both prices. Change the method to return the delivery price minus the collection price. Include empty orders."),
             "int priplatek(int kusy)", "Poplatek odvoz = new SeZavozem();\nPoplatek prevzeti = new Osobne();\nreturn odvoz.cena(kusy) + prevzeti.cena(kusy);",
             "Poplatek odvoz = new SeZavozem();\nPoplatek prevzeti = new Osobne();\nreturn odvoz.cena(kusy) - prevzeti.cena(kusy);",
             [([2], 7), ([8], 13)], [([0], 5)],
             ("Potřebuješ zjistit, o kolik je jedna cena vyšší než druhá.", "Find how much greater one price is than the other."), prefix=poplatek)

    predict(lang, "r7_familiar", "scholar", ("Sova počítá návraty", "The owl counts returns"),
            ("Učenec sleduje cvičnou sovu. Mezi voláními `update` dostává stále tentýž objekt `state`. Začne prázdný. `getOrDefault` vrátí 0, dokud klíč chybí, a `put` počítadlo uloží. Jaké tři řádky uvidí?",
             "The scholar watches a practice owl. Each `update` call receives the same `state` object. It starts empty. `getOrDefault` returns 0 until the key is present and `put` stores the count. Which three lines does he see?"),
            "Map<String, Integer> state = new HashMap<>();\nupdate(null, null, state);\nupdate(null, null, state);\nupdate(null, null, state);",
            "1\n2\n3", ("Po každém volání má mapa o jedna vyšší hodnotu pod stejným klíčem.",
                          "After each call the value under the same key grows by one."),
            prefix=method("void update(Familiar owl, World world, Map<String, Integer> state)",
                          'int navraty = state.getOrDefault("navraty", 0) + 1;\nstate.put("navraty", navraty);\nIO.println(navraty);') + "\n")

    hack(lang, "r7_q12", "armorer", ("Vadný přípravek zbrojíře", "The armourer's faulty rig"),
         ("Kouzlo zkouší dva druhy přípravků. Změň jediný řádek [EDIT], aby střelu řídil měkký přípravek s nulovou silou.",
          "The spell tests two kinds of rig. Change the single [EDIT] line so the soft rig with zero strength controls the bolt."),
         "zkusebni", code("""
             interface Pripravek {
                 int sila();
             }

             class Tvrdy implements Pripravek {
                 public int sila() { return 16; }
             }

             class Mekky implements Pripravek {
                 public int sila() { return 0; }
             }

             Spell zkusebni(Target hrac, Target zbrojir) {
                 Pripravek nastroj = new Tvrdy(); // [EDIT]
                 return new Spell(true, nastroj.sila(), Element.EARTH, hrac);
             }
         """), "Pripravek nastroj = new Tvrdy();", "Pripravek nastroj = new Mekky();",
         ("Obě třídy mají metodu sila, každá s jiným účinkem.", "Both classes have a sila method with a different effect."))

    field(lang, 7, ("Vrať zůstatek truhly po vložení jedné mince.", "Return the chest balance after one coin is deposited."),
          "int doplnena(int zaklad)", "Truhla t = new Truhla(zaklad);\nreturn t.stav();",
          "Truhla t = new Truhla(zaklad);\nt.vloz(1);\nreturn t.stav();",
          [([3], 4), ([7], 8)], [([0], 1)], prefix=truhla)
    field(lang, 7, ("Založ dvě truhly s různými vklady a vrať stav druhé.", "Start two chests with separate deposits and return the second balance."),
          "int druha(int prvni, int druha)", "Truhla a = new Truhla(prvni);\nTruhla b = new Truhla(druha);\nreturn a.stav();",
          "Truhla a = new Truhla(prvni);\nTruhla b = new Truhla(druha);\nreturn b.stav();",
          [([1, 4], 4), ([8, 2], 2)], [([9, 0], 0)], prefix=truhla)
    field(lang, 7, ("Vrať cenu osobního vyzvednutí za 2 mince na kus, bez paušálu.", "Return the collection price at 2 coins per item with no fixed charge."),
          "int uPrekazky(int kusy)", "Poplatek p = new SeZavozem();\nreturn p.cena(kusy);",
          "Poplatek p = new Osobne();\nreturn p.cena(kusy);", [([3], 6), ([5], 10)], [([0], 0)], prefix=poplatek)
    field(lang, 7, ("Vrať stav po odebrání jedné mince z truhly s alespoň jednou mincí.", "Return the balance after removing one coin from a chest holding at least one."),
          "int vydej(int zaklad)", "Truhla t = new Truhla(zaklad);\nt.vloz(1);\nreturn t.stav();",
          "Truhla t = new Truhla(zaklad);\nt.vloz(-1);\nreturn t.stav();", [([4], 3), ([9], 8)], [([1], 0)], prefix=truhla)
    field(lang, 7, ("Přičti k ceně osobního vyzvednutí zálohu. Záloha platí i bez kusů.",
                    "Add the deposit to the collection cost. The deposit applies even with zero items."),
          "int zaloha(int kusy, int zaloha)", "Poplatek p = new Osobne();\nreturn p.cena(kusy + zaloha);",
          "Poplatek p = new Osobne();\nreturn p.cena(kusy) + zaloha;", [([3, 4], 10), ([1, 7], 9)], [([0, 5], 5)], prefix=poplatek)
