"""JavaScript: další dvě úlohy k tématům oblastí 13 až 17 (nástěnka a zkoušky)."""
from kit import code, hide, show


def fill(js):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        js.practice(topic, title, task, code(starter), code(solution), tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 13
    uloha("js_copies", ("Oprav hluboké kopie", "Fix the deep copy"),
        ("Funkce má vrátit [původní, upravenou] dílnu a do upravené přidat nářadí. Mělká kopie ale mění obě. Oprav ji.",
         "The function should return [original, changed] workshop and add a tool to the changed one. The shallow copy changes both. Fix it."),
        """
            function cviceni(dilna) {
                const nova = { ...dilna };
                nova.naradi.push("pila");
                return [dilna, nova];
            }
        """, """
            function cviceni(dilna) {
                const nova = { ...dilna, naradi: [...dilna.naradi] };
                nova.naradi.push("pila");
                return [dilna, nova];
            }
        """, tests=[t({"jmeno": "A", "naradi": ["klíč"]}), t({"jmeno": "B", "naradi": []}), h({"jmeno": "C", "naradi": ["dláto", "brus"]})])
    uloha("js_copies", ("Zvýšení v kopii", "A raise in the copy"),
        ("Dostaneš záznamy { jmeno, plat }. Vrať [původní pole, nové pole], kde v novém má každý o přidavek víc. Žádný záznam z původního pole se nesmí změnit.",
         "You get records { jmeno, plat }. Return [original array, new array], where in the new one everyone earns the bonus more. No original record may change."),
        """
            function cviceni(lide, pridavek) {
                return [lide, []];
            }
        """, """
            function cviceni(lide, pridavek) {
                const nove = lide.map((clovek) => ({ ...clovek, plat: clovek.plat + pridavek }));
                return [lide, nove];
            }
        """, tests=[t([{"jmeno": "Eva", "plat": 10}], "{a}"), t([{"jmeno": "A", "plat": 1}, {"jmeno": "B", "plat": 2}], 5),
                    h([], 3), h([{"jmeno": "Ota", "plat": 7}], 0)])

    # ---- oblast 14
    uloha("js_validation", ("Oprav prázdný vstup", "Fix the empty input"),
        ("Funkce má z textu přečíst kladné celé číslo, jinak vrátit -1. Prázdný text a samé mezery ale dá jako 0. Vstup dostaneš v seznamu jako jediný prvek.",
         "The function should read a positive whole number from the text, otherwise return -1. It turns empty or blank text into 0. The input is the only item of a list."),
        """
            function cviceni(vstup) {
                const cislo = Number(vstup[0]);
                if (!Number.isInteger(cislo) || cislo < 0) {
                    return -1;
                }
                return cislo;
            }
        """, """
            function cviceni(vstup) {
                const cislo = Number(vstup[0]);
                if (vstup[0].trim() === "" || !Number.isInteger(cislo) || cislo <= 0) {
                    return -1;
                }
                return cislo;
            }
        """, tests=[t(["12"]), t([""]), h(["   "]), h(["-3"]), h(["0"]), h(["2.5"])])
    uloha("js_validation", ("Vlastní chyba zásilky", "A parcel error of your own"),
        ("Napiš třídu ChybaZasilky, která dědí z Error, a funkci over(kusy), která ji vyhodí se zprávou „málo“ pro číslo pod 1 a „moc“ nad 20. cviceni vrátí „ok“ nebo zprávu chyby.",
         "Write a class ChybaZasilky that extends Error and a function over(kusy) that throws it with the message “málo” (too few) below 1 and “moc” (too many) above 20. cviceni returns “ok” or the error message."),
        """
            function over(kusy) {
            }

            function cviceni(kusy) {
                try {
                    over(kusy);
                    return "ok";
                } catch (chyba) {
                    if (chyba instanceof ChybaZasilky) {
                        return chyba.message;
                    }
                    throw chyba;
                }
            }
        """, """
            class ChybaZasilky extends Error {}

            function over(kusy) {
                if (kusy < 1) {
                    throw new ChybaZasilky("málo");
                }
                if (kusy > 20) {
                    throw new ChybaZasilky("moc");
                }
            }

            function cviceni(kusy) {
                try {
                    over(kusy);
                    return "ok";
                } catch (chyba) {
                    if (chyba instanceof ChybaZasilky) {
                        return chyba.message;
                    }
                    throw chyba;
                }
            }
        """, tests=[t("{a}"), t(0), h(20), h(21), h(1)])

    # ---- oblast 15
    uloha("js_testing", ("Napiš zkoušky ke slevě", "Write checks for the discount"),
        ("sleva(cena) má odečíst 10 od ceny 100 a víc, jinak nic. Napiš kontrola(sleva), která vyhodí Error, když se kandidát chová jinak, i přesně na hranici. cviceni vrátí „ok“ nebo „chyba“.",
         "sleva(cena) should take 10 off a price of 100 or more and nothing otherwise. Write kontrola(sleva) that throws an Error when the candidate behaves differently, right on the boundary too. cviceni returns “ok” or “chyba” (error)."),
        """
            const kandidati = [
                (cena) => (cena >= 100 ? cena - 10 : cena),
                (cena) => (cena > 100 ? cena - 10 : cena),
                (cena) => cena - 10,
            ];

            function kontrola(sleva) {
            }

            function cviceni(cislo) {
                try {
                    kontrola(kandidati[cislo]);
                    return "ok";
                } catch (chyba) {
                    return "chyba";
                }
            }
        """, """
            const kandidati = [
                (cena) => (cena >= 100 ? cena - 10 : cena),
                (cena) => (cena > 100 ? cena - 10 : cena),
                (cena) => cena - 10,
            ];

            function kontrola(sleva) {
                if (sleva(100) !== 90 || sleva(50) !== 50 || sleva(200) !== 190) {
                    throw new Error("špatná sleva");
                }
            }

            function cviceni(cislo) {
                try {
                    kontrola(kandidati[cislo]);
                    return "ok";
                } catch (chyba) {
                    return "chyba";
                }
            }
        """, tests=[t(0), t(1), h(2)])
    uloha("js_testing", ("Najdi chybu na hranici", "Find the boundary bug"),
        ("Funkce pocetBeden(kusy) má vrátit, kolik beden po 4 je potřeba (nula kusů nula beden). Pro násobek čtyř vrací o jednu víc. Najdi to a oprav.",
         "pocetBeden(kusy) should return how many crates of 4 are needed (no pieces, no crates). For a multiple of four it returns one too many. Find it and fix it."),
        """
            function cviceni(kusy) {
                return Math.floor(kusy / 4) + 1;
            }
        """, """
            function cviceni(kusy) {
                return Math.ceil(kusy / 4);
            }
        """, tests=[t("{b}"), t(8), h(0), h(4), h(5)])

    # ---- oblast 16
    uloha("js_composition", ("Oprav pořadí kroků", "Fix the order of steps"),
        ("Nejdřív se má odečíst 2 a pak výsledek zdvojit. Funkce slozit to dělá obráceně. Oprav ji, funkce kroků nech být.",
         "First 2 should be subtracted and then the result doubled. The function slozit does it the other way round. Fix it and leave the step functions alone."),
        """
            const uber = (x) => x - 2;
            const zdvoj = (x) => x * 2;

            function slozit(prvni, druhy) {
                return (x) => prvni(druhy(x));
            }

            function cviceni(n) {
                return slozit(uber, zdvoj)(n);
            }
        """, """
            const uber = (x) => x - 2;
            const zdvoj = (x) => x * 2;

            function slozit(prvni, druhy) {
                return (x) => druhy(prvni(x));
            }

            function cviceni(n) {
                return slozit(uber, zdvoj)(n);
            }
        """)
    uloha("js_composition", ("Rozbalené balíčky", "Unpacked bundles"),
        ("Každý balíček má tvar { druh, kusy }. Vrať pole, kde je druh tolikrát, kolik má kusů, v pořadí balíčků. Balíček s nulou nedá nic. Použij flatMap.",
         "Each bundle looks like { druh, kusy } (kind, pieces). Return an array holding each kind as many times as it has pieces, in bundle order. A bundle with zero adds nothing. Use flatMap."),
        """
            function cviceni(balicky) {
                return [];
            }
        """, """
            function cviceni(balicky) {
                return balicky.flatMap(({ druh, kusy }) => Array.from({ length: kusy }, () => druh));
            }
        """, tests=[t([{"druh": "a", "kusy": 2}, {"druh": "b", "kusy": 1}]), t([{"druh": "x", "kusy": 0}]), h([]), h([{"druh": "c", "kusy": 3}])])

    uloha("js_async", ("Oprav zapomenutý await", "Fix the forgotten await"),
        ("Funkce nacti(n) vrací slib čísla n, pro záporné číslo slib odmítne. Funkce má vrátit dvojnásobek nebo -1, ale chyba z odmítnutého slibu uniká. Oprav ji.",
         "nacti(n) returns a promise of the number n and rejects for a negative number. The function should return twice the number or -1, but the rejection escapes. Fix it."),
        """
            function nacti(n) {
                return n < 0 ? Promise.reject(new Error("záporné")) : Promise.resolve(n);
            }

            async function cviceni(n) {
                try {
                    const cislo = nacti(n);
                    return cislo * 2;
                } catch (chyba) {
                    return -1;
                }
            }
        """, """
            function nacti(n) {
                return n < 0 ? Promise.reject(new Error("záporné")) : Promise.resolve(n);
            }

            async function cviceni(n) {
                try {
                    const cislo = await nacti(n);
                    return cislo * 2;
                } catch (chyba) {
                    return -1;
                }
            }
        """, tests=[t("{a}"), t(-3), h(0), h(-1)])
    uloha("js_async", ("Kdo přijde dřív", "Who arrives first"),
        ("Poslíci běží naráz, každý po zadané době zapíše své jméno. Vrať pole jmen v pořadí doručení, stejně rychlí v pořadí startu. Počkej, až doběhnou všichni.",
         "Couriers run at the same time and each records their name after the given time. Return the names in order of delivery, equally fast ones in order of starting. Wait until all have arrived."),
        """
            function posel(jmeno, doba, denik) {
                return new Promise((hotovo) => setTimeout(() => {
                    denik.push(jmeno);
                    hotovo();
                }, doba));
            }

            async function cviceni(behy) {
                return [];
            }
        """, """
            function posel(jmeno, doba, denik) {
                return new Promise((hotovo) => setTimeout(() => {
                    denik.push(jmeno);
                    hotovo();
                }, doba));
            }

            async function cviceni(behy) {
                const denik = [];
                await Promise.all(behy.map(([jmeno, doba]) => posel(jmeno, doba, denik)));
                return denik;
            }
        """, tests=[t([["a", 30], ["b", 10], ["c", 20]]), t([["x", 5], ["y", 5]]), h([]), h([["m", 1]])])

    # ---- oblast 17
    uloha("js_records", ("Oprav přepsaný záznam", "Fix the overwritten record"),
        ("Do evidence se smí zapsat jen nové číslo. Funkce obsazené číslo přepíše a tváří se, že je všechno v pořádku. Oprav ji. Vrací [počet záznamů, hodnota čísla 1, odmítnuté].",
         "Only a new number may be recorded. The function overwrites a taken number and pretends all is well. Fix it. It returns [record count, value of number 1, rejected]."),
        """
            function cviceni(zapisy) {
                const evidence = new Map();
                let odmitnuto = 0;
                for (const [cislo, hodnota] of zapisy) {
                    evidence.set(cislo, hodnota);
                }
                return [evidence.size, evidence.get(1) ?? 0, odmitnuto];
            }
        """, """
            function cviceni(zapisy) {
                const evidence = new Map();
                let odmitnuto = 0;
                for (const [cislo, hodnota] of zapisy) {
                    if (evidence.has(cislo)) {
                        odmitnuto++;
                        continue;
                    }
                    evidence.set(cislo, hodnota);
                }
                return [evidence.size, evidence.get(1) ?? 0, odmitnuto];
            }
        """, tests=[t([[1, 5], [2, 6], [1, 9]]), t([[2, 1]]), h([]), h([[1, 3], [1, 3], [1, 3]])])
    uloha("js_records", ("Přehled cechů", "A report by guild"),
        ("Záznamy jsou { cech, castka }. Vrať pole [cech, součet] seřazené od největšího součtu, při shodě dřív ten cech, který se objevil dřív. Částky jsou kladné.",
         "Records are { cech, castka } (guild, amount). Return an array of [guild, total] ordered from the largest total, on a tie the guild seen first. Amounts are positive."),
        """
            function cviceni(zaznamy) {
                return [];
            }
        """, """
            function cviceni(zaznamy) {
                const soucty = new Map();
                for (const { cech, castka } of zaznamy) {
                    soucty.set(cech, (soucty.get(cech) ?? 0) + castka);
                }
                return [...soucty].sort((a, b) => b[1] - a[1]);
            }
        """, tests=[t([{"cech": "a", "castka": 2}, {"cech": "b", "castka": 5}, {"cech": "a", "castka": 1}]),
                    t([{"cech": "x", "castka": 4}, {"cech": "y", "castka": 4}]), h([]), h([{"cech": "z", "castka": 1}])])
