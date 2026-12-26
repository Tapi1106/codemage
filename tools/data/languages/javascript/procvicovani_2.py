"""JavaScript: další dvě úlohy k tématům oblastí 7 až 12 (nástěnka a zkoušky)."""
from kit import code, hide, show


def fill(js):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        js.practice(topic, title, task, code(starter), code(solution), tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 7
    uloha("js_objects", ("Oprav lampu", "Fix the lamp"),
        ("Lampa má po každém dolití hlídat, kolik má oleje. Metoda dolij spadne, protože se o vlastnosti objektu neví. Oprav ji. cviceni dolije dvakrát n a vrátí olej.",
         "The lamp should keep track of its oil after every refill. The method dolij crashes because it does not know about the object's property. Fix it. cviceni refills n twice and returns the oil."),
        """
            class Lampa {
                constructor() {
                    this.olej = 1;
                }

                dolij(davka) {
                    olej += davka;
                }
            }

            function cviceni(n) {
                const lampa = new Lampa();
                lampa.dolij(n);
                lampa.dolij(n);
                return lampa.olej;
            }
        """, """
            class Lampa {
                constructor() {
                    this.olej = 1;
                }

                dolij(davka) {
                    this.olej += davka;
                }
            }

            function cviceni(n) {
                const lampa = new Lampa();
                lampa.dolij(n);
                lampa.dolij(n);
                return lampa.olej;
            }
        """)
    uloha("js_objects", ("Drahý druh zboží", "The pricier goods"),
        ("Třída Zbozi má cenu a metodu cena(). Potomek Vzacne má cenu() o polovinu větší (celé číslo dolů). Vrať součet ceny obyčejného a vzácného kusu se základem n.",
         "Class Zbozi has a price and a method cena(). The child class Vzacne has a cena() that is half as much again (rounded down). Return the price of an ordinary plus a rare item with base n."),
        """
            class Zbozi {
                constructor(zaklad) {
                    this.zaklad = zaklad;
                }

                cena() {
                    return this.zaklad;
                }
            }

            class Vzacne extends Zbozi {
            }

            function cviceni(n) {
                return new Zbozi(n).cena() + new Vzacne(n).cena();
            }
        """, """
            class Zbozi {
                constructor(zaklad) {
                    this.zaklad = zaklad;
                }

                cena() {
                    return this.zaklad;
                }
            }

            class Vzacne extends Zbozi {
                cena() {
                    return super.cena() + Math.floor(super.cena() / 2);
                }
            }

            function cviceni(n) {
                return new Zbozi(n).cena() + new Vzacne(n).cena();
            }
        """)

    uloha("familiar", ("Oprav paměť sovy", "Fix the owl's memory"),
        ("Sova počítá, kolikrát ji kdo zavolal. Paměť je ze začátku prázdná a funkce z ní vrací NaN. Oprav zapis, aby chybějící hodnota začala na nule.",
         "The owl counts how often she has been called. Her memory starts empty and the function returns NaN. Fix zapis so that a missing value starts at zero."),
        """
            function zapis(state) {
                state.volani = state.volani + 1;
            }

            function cviceni(n) {
                const state = {};
                for (let i = 0; i < n; i++) {
                    zapis(state);
                }
                return state.volani ?? 0;
            }
        """, """
            function zapis(state) {
                state.volani = (state.volani ?? 0) + 1;
            }

            function cviceni(n) {
                const state = {};
                for (let i = 0; i < n; i++) {
                    zapis(state);
                }
                return state.volani ?? 0;
            }
        """, tests=[t("{a}"), t("{b}"), h(0)])
    uloha("familiar", ("Nabíjení mezi voláními", "Charging between calls"),
        ("Sova se nabíjí: update přidá do paměti jeden dílek. Při třetím dílku vystřelí, vrátí true a začne znovu od nuly, jinak vrátí false. cviceni ji zavolá n-krát a vrátí počet výstřelů.",
         "The owl charges up: update adds one unit to her memory. On the third unit she fires, returns true and starts again from zero, otherwise returns false. cviceni calls her n times and returns the number of shots."),
        """
            function update(state) {
                return false;
            }

            function cviceni(n) {
                const state = {};
                let strely = 0;
                for (let i = 0; i < n; i++) {
                    if (update(state)) {
                        strely++;
                    }
                }
                return strely;
            }
        """, """
            function update(state) {
                state.dilky = (state.dilky ?? 0) + 1;
                if (state.dilky === 3) {
                    state.dilky = 0;
                    return true;
                }
                return false;
            }

            function cviceni(n) {
                const state = {};
                let strely = 0;
                for (let i = 0; i < n; i++) {
                    if (update(state)) {
                        strely++;
                    }
                }
                return strely;
            }
        """, tests=[t("{b}"), t(3), h(2), h(0)])

    # ---- oblast 8
    uloha("js_array_methods", ("Oprav řazení vah", "Fix the sorting of weights"),
        ("Funkce má vrátit váhy od nejlehčí po nejtěžší a pole, které dostala, nechat být. Řadí ale čísla jako texty a přepisuje originál. Oprav obojí.",
         "The function should return the weights from lightest to heaviest and leave the array it received alone. It sorts numbers as text and rewrites the original. Fix both."),
        """
            function cviceni(vahy) {
                const serazene = vahy.sort();
                return [serazene, vahy];
            }
        """, """
            function cviceni(vahy) {
                const serazene = [...vahy].sort((a, b) => a - b);
                return [serazene, vahy];
            }
        """, tests=[t([10, 9, 2]), t([5, 100, 20]), h([]), h([3, 3, 1])])
    uloha("js_array_methods", ("Nejlepší z turnaje", "The best in the tournament"),
        ("Dostaneš záznamy { jmeno, body }. Vrať jména těch, kdo mají aspoň 50 bodů, od nejlepšího. Při shodě bodů zůstane pořadí ze vstupu. Cykly nepotřebuješ.",
         "You get records { jmeno, body }. Return the names of those with at least 50 points, best first. Equal scores keep the input order. No loops needed."),
        """
            function cviceni(hraci) {
                return [];
            }
        """, """
            function cviceni(hraci) {
                return hraci
                    .filter((h) => h.body >= 50)
                    .sort((a, b) => b.body - a.body)
                    .map((h) => h.jmeno);
            }
        """, tests=[t([{"jmeno": "Eva", "body": 60}, {"jmeno": "Ota", "body": 90}, {"jmeno": "Jan", "body": 40}]),
                    t([{"jmeno": "Bo", "body": 50}]), h([]), h([{"jmeno": "A", "body": 70}, {"jmeno": "B", "body": 70}])])

    # ---- oblast 9
    uloha("js_errors", ("Oprav úklid po chybě", "Fix the cleanup after an error"),
        ("Brána se má zavřít, ať otevření dopadne jakkoli. Funkce ji zavře, jen když se nic nepokazí. Oprav ji. Vrací [stav, zavřeno].",
         "The gate must close however the opening goes. The function closes it only when nothing goes wrong. Fix it. It returns [state, closed]."),
        """
            function cviceni(n) {
                let stav = "ok";
                let zavreno = false;
                try {
                    if (n > 5) {
                        throw new Error("moc");
                    }
                    zavreno = true;
                } catch (chyba) {
                    stav = chyba.message;
                }
                return [stav, zavreno];
            }
        """, """
            function cviceni(n) {
                let stav = "ok";
                let zavreno = false;
                try {
                    if (n > 5) {
                        throw new Error("moc");
                    }
                } catch (chyba) {
                    stav = chyba.message;
                } finally {
                    zavreno = true;
                }
                return [stav, zavreno];
            }
        """, tests=[t(3), t(8), h(5), h(6)])
    uloha("js_errors", ("Součet platných kusů", "Summing the valid pieces"),
        ("Funkce over(n) vyhodí chybu pro záporné číslo, jinak ho vrátí. Sečti platná čísla v seznamu a spočítej chybná. Vrať [součet, počet chyb].",
         "The function over(n) throws for a negative number and returns it otherwise. Add up the valid numbers in the list and count the bad ones. Return [sum, errors]."),
        """
            function over(n) {
                if (n < 0) {
                    throw new Error("záporné");
                }
                return n;
            }

            function cviceni(cisla) {
                return [0, 0];
            }
        """, """
            function over(n) {
                if (n < 0) {
                    throw new Error("záporné");
                }
                return n;
            }

            function cviceni(cisla) {
                let soucet = 0;
                let chyby = 0;
                for (const cislo of cisla) {
                    try {
                        soucet += over(cislo);
                    } catch (chyba) {
                        chyby++;
                    }
                }
                return [soucet, chyby];
            }
        """, tests=[t([2, -1, 3]), t([-4, -5]), h([]), h([0, 0, 7])])

    # ---- oblast 10
    uloha("js_input", ("Oprav sčítání řádků", "Fix the adding of lines"),
        ("Program dostal řádky s čísly jako texty. Funkce je má sečíst, ale spojuje je za sebou. Oprav ji. Pro prázdný seznam vrať nulu.",
         "The program got lines with numbers as text. The function should add them but glues them together. Fix it. Return zero for an empty list."),
        """
            function cviceni(radky) {
                let soucet = 0;
                for (const radek of radky) {
                    soucet += radek;
                }
                return soucet;
            }
        """, """
            function cviceni(radky) {
                let soucet = 0;
                for (const radek of radky) {
                    soucet += Number(radek);
                }
                return soucet;
            }
        """, tests=[t(["2", "3"]), t(["10"]), h([]), h(["0", "5", "7"])])
    uloha("js_input", ("Řádek o zásobě", "A stock line"),
        ("Každý řádek má tvar „název kusy“ (název bez mezer, kusy celé číslo). Vrať název, kterého je nejvíc, při shodě první. Pro prázdný seznam vrať „nic“.",
         "Each line looks like “name pieces” (a name without spaces, a whole number). Return the name with the most pieces, the first one on a tie. For an empty list return “nic” (nothing)."),
        """
            function cviceni(radky) {
                return "nic";
            }
        """, """
            function cviceni(radky) {
                let nejvic = "nic";
                let kusu = -1;
                for (const radek of radky) {
                    const casti = radek.split(" ");
                    if (Number(casti[1]) > kusu) {
                        nejvic = casti[0];
                        kusu = Number(casti[1]);
                    }
                }
                return nejvic;
            }
        """, tests=[t(["sul 3", "med 12", "caj 5"]), t(["lano 1"]), h([]), h(["a 9", "b 10"]), h(["x 0", "y 0"])])

    # ---- oblast 11
    uloha("js_destructuring", ("Oprav rozklad záznamu", "Fix the record unpacking"),
        ("Funkce má ze záznamu { jmeno, mesto } udělat text „jméno z města“, ale vypíše undefined. Chybějící město je „neznáma“. Oprav ji.",
         "The function should turn a record { jmeno, mesto } into “name z city” but shows undefined. A missing city is “neznáma” (unknown). Fix it."),
        """
            function cviceni(zaznam) {
                const { name, mesto = "neznáma" } = zaznam;
                return `${name} z ${mesto}`;
            }
        """, """
            function cviceni(zaznam) {
                const { jmeno, mesto = "neznáma" } = zaznam;
                return `${jmeno} z ${mesto}`;
            }
        """, tests=[t({"jmeno": "Eva", "mesto": "Lípy"}), t({"jmeno": "Jan"}), h({"jmeno": "Ota", "mesto": "Brodu"})])
    uloha("js_destructuring", ("První a zbytek štafety", "The first and the rest of the relay"),
        ("Dostaneš pole časů. Vrať [první, součet ostatních, počet ostatních]. Prázdné pole dá [0, 0, 0]. Použij rozklad se třemi tečkami.",
         "You get an array of times. Return [first, sum of the others, number of the others]. An empty array gives [0, 0, 0]. Use destructuring with three dots."),
        """
            function cviceni(casy) {
                return [0, 0, 0];
            }
        """, """
            function cviceni(casy) {
                const [prvni = 0, ...ostatni] = casy;
                let soucet = 0;
                for (const cas of ostatni) {
                    soucet += cas;
                }
                return [prvni, soucet, ostatni.length];
            }
        """, tests=[t([5, 2, 3]), t([9]), h([]), h([1, 1, 1, 1])])

    # ---- oblast 12
    uloha("js_map_set", ("Oprav počítání hlasů", "Fix the vote counting"),
        ("Funkce má spočítat hlasy pro každé jméno, ale do mapy zapisuje hranatými závorkami. Oprav ji. Vrací počet hlasů pro „eva“.",
         "The function should count votes for each name but writes into the map with square brackets. Fix it. It returns the number of votes for “eva”."),
        """
            function cviceni(hlasy) {
                const pocty = new Map();
                for (const jmeno of hlasy) {
                    pocty[jmeno] = (pocty[jmeno] ?? 0) + 1;
                }
                return pocty.get("eva") ?? 0;
            }
        """, """
            function cviceni(hlasy) {
                const pocty = new Map();
                for (const jmeno of hlasy) {
                    pocty.set(jmeno, (pocty.get(jmeno) ?? 0) + 1);
                }
                return pocty.get("eva") ?? 0;
            }
        """, tests=[t(["eva", "ota", "eva"]), t(["ota"]), h([]), h(["eva"])])
    uloha("js_map_set", ("Společné znaky", "Shared marks"),
        ("Dostaneš dva seznamy značek. Vrať značky, které jsou v obou, každou jen jednou, v pořadí prvního seznamu. Použij Set.",
         "You get two lists of marks. Return the marks found in both, each once, in the order of the first list. Use a Set."),
        """
            function cviceni(prvni, druhy) {
                return [];
            }
        """, """
            function cviceni(prvni, druhy) {
                const vDruhem = new Set(druhy);
                const spolecne = new Set();
                for (const znacka of prvni) {
                    if (vDruhem.has(znacka)) {
                        spolecne.add(znacka);
                    }
                }
                return [...spolecne];
            }
        """, tests=[t(["a", "b", "c"], ["c", "a"]), t(["x"], ["y"]), h([], ["a"]), h(["a", "a", "b"], ["a", "b"])])
