"""JavaScript: další dvě úlohy k tématům oblastí 1 až 6 (nástěnka a zkoušky).

U každého tématu je jedna oprava chyby a jedna nová funkce v jiné situaci, než má ukázka. Nástěnka bere samostatný
textový vstup jako číslo, proto texty chodí jen v seznamech.
"""
from kit import code, hide, show


def fill(js):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        js.practice(topic, title, task, code(starter), code(solution), tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 1
    uloha("variables", ("Oprav pokladničku", "Fix the till"),
        ("V pokladně je 20 mincí. Kupec zaplatí n mincí a pak si vezme zpátky 3. Funkce má vrátit, kolik mincí v pokladně zůstane, ale spadne. Oprav ji.",
         "The till holds 20 coins. A merchant pays n coins and then takes 3 back. The function should return how many coins the till holds, but it crashes. Fix it."),
        """
            function cviceni(n) {
                const pokladna = 20;
                pokladna += n;
                pokladna -= 3;
                return pokladna;
            }
        """, """
            function cviceni(n) {
                let pokladna = 20;
                pokladna += n;
                pokladna -= 3;
                return pokladna;
            }
        """)
    uloha("variables", ("Cena s drobnými", "Price with a fee"),
        ("Napiš funkci: balík stojí kus krát cena a poslíček si připlácí 2 mince. Vrať celkovou částku. První číslo je počet kusů, druhé cena za kus.",
         "Write the function: a parcel costs the number of pieces times the price, and the courier charges 2 more coins. Return the total. The first number is the piece count, the second the price per piece."),
        """
            function cviceni(kusy, cena) {
                return 0;
            }
        """, """
            function cviceni(kusy, cena) {
                const balik = kusy * cena;
                const celkem = balik + 2;
                return celkem;
            }
        """, tests=[t("{a}", "{b}"), t(4, 5), h(0, 9), h("{b}", "{a}")])

    uloha("integer_division", ("Oprav celé vozy", "Fix the whole carts"),
        ("Na vůz se vejde 6 beden. Funkce má vrátit, kolik vozů se naplní úplně, jenže vrací i zlomky. Oprav ji.",
         "A cart holds 6 crates. The function should return how many carts are filled completely, but it returns fractions too. Fix it."),
        """
            function cviceni(bedny) {
                return bedny / 6;
            }
        """, """
            function cviceni(bedny) {
                return Math.floor(bedny / 6);
            }
        """, tests=[t(12), t("{b}"), h(5), h(0)])
    uloha("integer_division", ("Mince na hlavu", "Coins per head"),
        ("Kořist se dělí rovným dílem. Vrať, kolik celých mincí dostane každý z členů výpravy, když má družina n mincí a k nim 10 z truhly. Druhé číslo je počet členů.",
         "The loot is split evenly. Return how many whole coins each member of the party gets when they have n coins plus 10 from a chest. The second number is the number of members."),
        """
            function cviceni(n, clenu) {
                return 0;
            }
        """, """
            function cviceni(n, clenu) {
                return Math.trunc((n + 10) / clenu);
            }
        """, tests=[t("{b}", "{a}"), t(5, 4), h(0, 3), h(1, 12)])

    uloha("modulo", ("Oprav zbytek na poličce", "Fix the leftover shelf"),
        ("Jablka se dávají po 7 do košů. Funkce má vrátit, kolik jablek zůstane mimo koše, ale vrací počet košů. Oprav ji.",
         "Apples go into baskets of 7. The function should return how many apples are left out of the baskets, but it returns the number of baskets. Fix it."),
        """
            function cviceni(jablka) {
                return Math.floor(jablka / 7);
            }
        """, """
            function cviceni(jablka) {
                return jablka % 7;
            }
        """, tests=[t(10), t("{b}"), h(14), h(6)])
    uloha("modulo", ("Koše a zbytek", "Baskets and the rest"),
        ("Vrať text ve tvaru „3 koše, 2 navíc“ pro n hrušek, když se do koše vejde pět. Přesně tak piš i pro nulu nebo jeden koš: „0 koše, 4 navíc“.",
         "Return a text shaped like “3 koše, 2 navíc” (baskets, extra) for n pears when a basket holds five. Keep the same shape for zero or one basket: “0 koše, 4 navíc”."),
        """
            function cviceni(n) {
                return "";
            }
        """, """
            function cviceni(n) {
                return `${Math.floor(n / 5)} koše, ${n % 5} navíc`;
            }
        """, tests=[t("{b}"), t(17), h(4), h(0)])

    # ---- oblast 2
    uloha("conditions", ("Oprav strážní mez", "Fix the guard's limit"),
        ("Do brány smí jen poutník s nejméně 10 mincemi. Funkce má vrátit „vstup“ nebo „ven“, ale pouští špatně toho, kdo má přesně deset. Oprav ji.",
         "Only a traveller with at least 10 coins may enter. The function should return “vstup” (enter) or “ven” (out), but it treats someone with exactly ten wrongly. Fix it."),
        """
            function cviceni(mince) {
                if (mince > 10) {
                    return "vstup";
                }
                return "ven";
            }
        """, """
            function cviceni(mince) {
                if (mince >= 10) {
                    return "vstup";
                }
                return "ven";
            }
        """, tests=[t(10), t("{b}"), h(9), h(11)])
    uloha("conditions", ("Cena podle váhy", "Price by weight"),
        ("Posel účtuje podle váhy: do 5 kg včetně stojí 3 mince, do 15 kg včetně 7 mincí a těžší zásilka 12 mincí. Vrať cenu.",
         "The courier charges by weight: up to 5 kg inclusive costs 3 coins, up to 15 kg inclusive 7 coins and anything heavier 12 coins. Return the price."),
        """
            function cviceni(kg) {
                return 0;
            }
        """, """
            function cviceni(kg) {
                if (kg <= 5) {
                    return 3;
                }
                if (kg <= 15) {
                    return 7;
                }
                return 12;
            }
        """, tests=[t("{b}"), t(5), t(15), h(16), h(6)])

    uloha("short_circuit", ("Oprav klíč i mince", "Fix the key and coins"),
        ("Truhlu otevře jen ten, kdo má klíč i aspoň 5 mincí. Funkce má vrátit true nebo false, ale stačí jí cokoli z toho. Oprav ji.",
         "Only someone with a key and at least 5 coins can open the chest. The function should return true or false, but either one is enough for it. Fix it."),
        """
            function cviceni(klic, mince) {
                return klic || mince >= 5;
            }
        """, """
            function cviceni(klic, mince) {
                return klic && mince >= 5;
            }
        """, tests=[t(True, "{b}"), t(False, 20), h(True, 4), h(True, 5)])
    uloha("short_circuit", ("Náhradní počet", "Fallback count"),
        ("Na lístku stojí počet porcí. Když je nula, znamená to „jako obvykle“, tedy číslo zapsané jako druhé. Vrať platný počet porcí zdvojnásobený.",
         "A slip shows the number of portions. Zero means “the usual”, which is the second number. Return the valid portion count, doubled."),
        """
            function cviceni(porce, obvykle) {
                return 0;
            }
        """, """
            function cviceni(porce, obvykle) {
                return (porce || obvykle) * 2;
            }
        """, tests=[t(0, "{b}"), t("{a}", "{b}"), h(1, 0), h(0, 3)])

    # ---- oblast 3
    uloha("loops", ("Oprav sčítání beden", "Fix the crate count"),
        ("Sklad sčítá bedny čísla 1 až n, každá váží tolik kilogramů, kolik má číslo. Funkce vynechá poslední. Oprav ji. Pro nulu vyjde nula.",
         "The warehouse adds up crates numbered 1 to n, each weighing as many kilograms as its number. The function misses the last one. Fix it. Zero crates weigh zero."),
        """
            function cviceni(n) {
                let vaha = 0;
                for (let i = 1; i < n; i++) {
                    vaha += i;
                }
                return vaha;
            }
        """, """
            function cviceni(n) {
                let vaha = 0;
                for (let i = 1; i <= n; i++) {
                    vaha += i;
                }
                return vaha;
            }
        """)
    uloha("loops", ("Kolikrát půlit", "How many halvings"),
        ("Lano se půlí, dokud není kratší než 2 metry. Vrať, kolikrát se muselo půlit. Celá čísla stačí, zbytek metru se zahazuje.",
         "A rope is halved until it is shorter than 2 metres. Return how many halvings were needed. Whole metres are enough, the leftover is discarded."),
        """
            function cviceni(delka) {
                return 0;
            }
        """, """
            function cviceni(delka) {
                let pocet = 0;
                while (delka >= 2) {
                    delka = Math.floor(delka / 2);
                    pocet++;
                }
                return pocet;
            }
        """, tests=[t("{b}"), t(16), h(1), h(2)])

    # ---- oblast 4
    uloha("functions", ("Oprav pomocnou funkci", "Fix the helper"),
        ("Funkce obsah má vrátit plochu obdélníku, ale cviceni z ní dostane undefined. Oprav ji.",
         "The function obsah should return the area of a rectangle, but cviceni receives undefined from it. Fix it."),
        """
            function obsah(sirka, vyska) {
                const plocha = sirka * vyska;
            }

            function cviceni(sirka, vyska) {
                return obsah(sirka, vyska);
            }
        """, """
            function obsah(sirka, vyska) {
                return sirka * vyska;
            }

            function cviceni(sirka, vyska) {
                return obsah(sirka, vyska);
            }
        """, tests=[t("{a}", "{b}"), t(4, 5), h(0, 7), h(1, "{a}")])
    uloha("functions", ("Sleva s výchozí hodnotou", "A discount with a default"),
        ("Napiš funkci cena(zaklad, sleva), kde sleva je ve výchozím stavu 2 a cena nikdy neklesne pod nulu. Funkce cviceni vrátí součet ceny bez uvedené slevy a ceny se slevou d.",
         "Write cena(zaklad, sleva), where sleva defaults to 2 and the price never drops below zero. The function cviceni returns the price with no discount given plus the price with discount d."),
        """
            function cena(zaklad, sleva) {
                return 0;
            }

            function cviceni(n, d) {
                return cena(n) + cena(n, d);
            }
        """, """
            function cena(zaklad, sleva = 2) {
                return zaklad > sleva ? zaklad - sleva : 0;
            }

            function cviceni(n, d) {
                return cena(n) + cena(n, d);
            }
        """, tests=[t("{b}", "{a}"), t(10, 3), h(1, 5), h(2, 0)])

    uloha("recursion", ("Oprav odpočet", "Fix the countdown"),
        ("Funkce má rekurzí spočítat, kolik schodů je n až 1 dohromady, ale běží donekonečna. Doplň správný konec. Pro nulu vyjde nula.",
         "The function should use recursion to add the steps n down to 1, but it runs forever. Add the correct stopping case. Zero gives zero."),
        """
            function cviceni(n) {
                if (n === 1) {
                    return 1;
                }
                return n + cviceni(n - 2);
            }
        """, """
            function cviceni(n) {
                if (n <= 0) {
                    return 0;
                }
                return n + cviceni(n - 1);
            }
        """, tests=[t("{b}"), t("{a}"), h(0), h(1)])
    uloha("recursion", ("Číslice pozpátku", "Digits backwards"),
        ("Rekurzí otoč číslice kladného čísla: z 1230 bude 321 (úvodní nuly zmizí). Pro nulu vrať nulu.",
         "Use recursion to reverse the digits of a positive number: 1230 becomes 321 (leading zeroes vanish). Return zero for zero."),
        """
            function otoc(n, zatim) {
                return 0;
            }

            function cviceni(n) {
                return otoc(n, 0);
            }
        """, """
            function otoc(n, zatim) {
                if (n === 0) {
                    return zatim;
                }
                return otoc(Math.floor(n / 10), zatim * 10 + (n % 10));
            }

            function cviceni(n) {
                return otoc(n, 0);
            }
        """, tests=[t(1230), t("{b}"), h(0), h(907)])

    uloha("js_closures", ("Oprav počítadlo návštěv", "Fix the visit counter"),
        ("Funkce vytvor má vrátit počítadlo, které při každém zavolání přidá jedna. Teď pokaždé vrací 1. Oprav ji. cviceni počítadlo zavolá n-krát a vrátí poslední číslo (pro nulu 0).",
         "The function vytvor should return a counter that adds one each time it is called. Right now it returns 1 every time. Fix it. cviceni calls the counter n times and returns the last number (0 for zero)."),
        """
            function vytvor() {
                return () => {
                    let pocet = 0;
                    pocet++;
                    return pocet;
                };
            }

            function cviceni(n) {
                const dalsi = vytvor();
                let posledni = 0;
                for (let i = 0; i < n; i++) {
                    posledni = dalsi();
                }
                return posledni;
            }
        """, """
            function vytvor() {
                let pocet = 0;
                return () => {
                    pocet++;
                    return pocet;
                };
            }

            function cviceni(n) {
                const dalsi = vytvor();
                let posledni = 0;
                for (let i = 0; i < n; i++) {
                    posledni = dalsi();
                }
                return posledni;
            }
        """, tests=[t("{a}"), t("{b}"), h(0), h(1)])
    uloha("js_closures", ("Hranice na míru", "A limit of your own"),
        ("Napiš hlidac(mez): vrátí funkci, která o čísle řekne, jestli je větší než mez. cviceni s ní spočítá, kolik čísel od 1 do n projde.",
         "Write hlidac(mez): it returns a function saying whether a number is greater than mez. cviceni uses it to count how many numbers from 1 to n pass."),
        """
            function hlidac(mez) {
                return (x) => false;
            }

            function cviceni(n, mez) {
                const projde = hlidac(mez);
                let pocet = 0;
                for (let i = 1; i <= n; i++) {
                    if (projde(i)) {
                        pocet++;
                    }
                }
                return pocet;
            }
        """, """
            function hlidac(mez) {
                return (x) => x > mez;
            }

            function cviceni(n, mez) {
                const projde = hlidac(mez);
                let pocet = 0;
                for (let i = 1; i <= n; i++) {
                    if (projde(i)) {
                        pocet++;
                    }
                }
                return pocet;
            }
        """, tests=[t("{b}", "{a}"), t(5, 0), h(3, 3), h(0, 1)])

    # ---- oblast 5
    uloha("arrays", ("Oprav poslední kus", "Fix the last item"),
        ("Funkce má vrátit poslední prvek pole, ale vrací undefined. Pro prázdné pole vrať -1.",
         "The function should return the last item of the array, but it returns undefined. For an empty array return -1."),
        """
            function cviceni(vahy) {
                if (vahy.length === 0) {
                    return -1;
                }
                return vahy[vahy.length];
            }
        """, """
            function cviceni(vahy) {
                if (vahy.length === 0) {
                    return -1;
                }
                return vahy[vahy.length - 1];
            }
        """, tests=[t([4, 9, 2]), t([7]), h([]), h([1, 8])])
    uloha("arrays", ("Jen dost těžké", "Only the heavy ones"),
        ("Vrať nové pole s vahami, které jsou aspoň tak velké jako mez. Pořadí zůstane. Když žádná nevyhoví, vrať prázdné pole.",
         "Return a new array with the weights at least as big as the limit. Keep their order. If none pass, return an empty array."),
        """
            function cviceni(vahy, mez) {
                return [];
            }
        """, """
            function cviceni(vahy, mez) {
                const vybrane = [];
                for (const vaha of vahy) {
                    if (vaha >= mez) {
                        vybrane.push(vaha);
                    }
                }
                return vybrane;
            }
        """, tests=[t([4, 9, 2, 7], 7), t([1, 2], "{a}"), h([], 3), h([5, 5], 5)])

    uloha("string", ("Oprav velké písmeno", "Fix the capital letter"),
        ("Funkce má vrátit slova v seznamu s velkým prvním písmenem, ale první písmeno se nemění. Oprav ji. Slova nejsou prázdná.",
         "The function should return the words with a capital first letter, but the first letter stays as it was. Fix it. No word is empty."),
        """
            function cviceni(slova) {
                const vysledek = [];
                for (const slovo of slova) {
                    slovo.charAt(0).toUpperCase();
                    vysledek.push(slovo);
                }
                return vysledek;
            }
        """, """
            function cviceni(slova) {
                const vysledek = [];
                for (const slovo of slova) {
                    vysledek.push(slovo.charAt(0).toUpperCase() + slovo.slice(1));
                }
                return vysledek;
            }
        """, tests=[t(["runa", "led"]), t(["oheň"]), h([]), h(["a", "Bob"])])
    uloha("string", ("Iniciály družiny", "The party's initials"),
        ("Ze seznamu jmen udělej text z jejich prvních písmen, velkých a oddělených tečkou: [\"eva\", \"ota\"] dá „E.O.“. Prázdné jméno vynech, pro prázdný seznam vrať prázdný text.",
         "Turn a list of names into their first letters, capitalised and each followed by a dot: [\"eva\", \"ota\"] gives “E.O.”. Skip empty names; an empty list gives an empty text."),
        """
            function cviceni(jmena) {
                return "";
            }
        """, """
            function cviceni(jmena) {
                let zkratka = "";
                for (const jmeno of jmena) {
                    if (jmeno !== "") {
                        zkratka += jmeno.charAt(0).toUpperCase() + ".";
                    }
                }
                return zkratka;
            }
        """, tests=[t(["eva", "ota"]), t(["Jan"]), h([]), h(["", "bo", ""])])

    # ---- oblast 6
    uloha("js_references", ("Oprav sdílený seznam", "Fix the shared list"),
        ("Funkce má vrátit původní nákup a novou kopii s přidaným chlebem, jenže chleba se objeví v obou. Oprav ji.",
         "The function should return the original shopping list and a copy with bread added, but the bread turns up in both. Fix it."),
        """
            function cviceni(zbozi) {
                const novy = zbozi;
                novy.push("chleba");
                return [zbozi, novy];
            }
        """, """
            function cviceni(zbozi) {
                const novy = [...zbozi];
                novy.push("chleba");
                return [zbozi, novy];
            }
        """, tests=[t(["sůl"]), t([]), h(["med", "čaj"])])
    uloha("js_references", ("Stejná truhla, nebo jiná?", "The same chest or another?"),
        ("Dostaneš pole. Pojmenuj ho ještě jedním jménem a udělej jeho kopii. Pod druhým jménem přidej číslo 1, do kopie čísla 2 a 3. Vrať čtyři věci: původní pole, kopii, zda je druhé jméno totéž pole a zda je kopie totéž pole.",
         "You get an array. Give it a second name and make a copy of it. Add the number 1 through the second name and the numbers 2 and 3 to the copy. Return four things: the original array, the copy, whether the second name is the same array and whether the copy is the same array."),
        """
            function cviceni(truhla) {
                return [];
            }
        """, """
            function cviceni(truhla) {
                const jine = truhla;
                const kopie = [...truhla];
                jine.push(1);
                kopie.push(2, 3);
                return [truhla, kopie, jine === truhla, kopie === truhla];
            }
        """, tests=[t([7, 8]), t([5]), h([]), h([1, 2, 3])])

    uloha("js_undefined", ("Oprav výchozí výdrž", "Fix the default health"),
        ("Záznam golema nemusí mít vydrz. Chybějící výdrž znamená 10, ale vydrz 0 je platná. Funkce chybu dělá u nuly. Oprav ji.",
         "A golem record may lack vydrz (health). A missing value means 10, but a health of 0 is valid. The function gets zero wrong. Fix it."),
        """
            function cviceni(golem) {
                return golem.vydrz || 10;
            }
        """, """
            function cviceni(golem) {
                return golem.vydrz ?? 10;
            }
        """, tests=[t({"vydrz": 0}), t({"vydrz": 7}), h({}), h({"vydrz": None})])
    uloha("js_undefined", ("Jméno majitele lodi", "The boat's owner"),
        ("Záznam přívozu může mít lod a ta majitel se jmeno. Vrať jméno, nebo „neznámý“, když kterákoli část chybí nebo je null.",
         "A ferry record may have a boat (lod) with an owner (majitel) with a name (jmeno). Return the name, or “neznámý” (unknown) if any part is missing or null."),
        """
            function cviceni(privoz) {
                return "";
            }
        """, """
            function cviceni(privoz) {
                return privoz?.lod?.majitel?.jmeno ?? "neznámý";
            }
        """, tests=[t({"lod": {"majitel": {"jmeno": "Vit"}}}), t({"lod": {}}), h(None), h({"lod": {"majitel": None}}), h({})])
