"""JavaScript, oblast 15: Dílna. Hledání chyb a zkoušky, které chybu odhalí."""
from textwrap import indent

from kit import check_code, code, hide, show

# Interpret nedovolí dvě funkce stejného jména, proto hráčův kód volá zkoušenou funkci přes zkušební stolici
# a každý test do ní vloží svou verzi (správnou, nebo pokaženou).


def bench(name, params):
    return "const stolice = {};\n\nfunction %s(%s) {\n    return stolice.dil(%s);\n}\n" % (name, params, params)


def part(params, body):
    return "stolice.dil = function (%s) {\n%s};\n" % (params, indent(code(body), "    "))


def fill(js):
    def testing(quest_id, giver, title, story, name, params, correct, broken, checks, hints):
        """correct a broken jsou těla zkoušené funkce, broken jako (tělo, popis)."""
        head = bench(name, params)
        starter = head + "\nfunction zkus() {\n    // Sem napiš kontroly. Špatný výsledek ohlas: throw new Error(\"…\");\n}\n"
        solution = head + "\n" + code(checks)
        tests = [check_code(part(params, correct), False, "správná verze")]
        for number, (body, label) in enumerate(broken):
            tests.append(check_code(part(params, body), True, label, visible=number == 0))
        js.write(quest_id, giver, title, story, entry="zkus", starter=starter, solution=solution, tests=tests, hints=hints)

    js.predict("r15_q01", "tester", ("Předpověz: stroj na zuby", "Predict: the gear counter"),
        ("Zkoušečka našla stroj, který má sečíst zuby na kolech a pořád se plete. Než ho opravíš, zjisti, co dnes vypíše.",
         "The tester found a machine meant to add the teeth on the gears, and it keeps getting it wrong. Before fixing it, work out what it prints today."),
        code("""
            function soucetZubu(kola) {
                let soucet = 0;
                for (let i = 1; i < kola.length; i++) {
                    soucet += kola[i];
                }
                return soucet;
            }

            console.log(soucetZubu([8, 12, 10]));
            console.log(soucetZubu([5]));
            console.log(soucetZubu([]));
            const kola = [8, 12, 10];
            console.log(kola[3]);
        """), "22\n0\n0\nundefined",
        hints=[("Sleduj, na kterém indexu cyklus začíná.", "Watch which index the loop starts at."),
               ("Index za posledním prvkem nic neukazuje a chyba se nehlásí.", "An index past the last item holds nothing and no error is raised.")])

    js.fix("r15_q02", "inspector", ("Oprav: měřič zátěže", "Fix: the load meter"),
        ("Kontrolor měří zátěž na nosnících, ale měřič spadne s TypeError. Funkce má vrátit největší zátěž z měření { nosnik, zatez }. Bez měření je to 0.",
         "The inspector measures the load on the beams, but the meter crashes with a TypeError. The function should return the largest load from measurements { nosnik, zatez }. Without measurements it is 0."),
        entry="nejvetsiZatez",
        starter=code("""
            function nejvetsiZatez(mereni) {
                let nejvic = 0;
                for (let i = 0; i <= mereni.length; i++) {
                    if (mereni[i].zatez > nejvic) {
                        nejvic = mereni[i].zatez;
                    }
                }
                return nejvic;
            }
        """),
        solution=code("""
            function nejvetsiZatez(mereni) {
                let nejvic = 0;
                for (let i = 0; i < mereni.length; i++) {
                    if (mereni[i].zatez > nejvic) {
                        nejvic = mereni[i].zatez;
                    }
                }
                return nejvic;
            }
        """),
        tests=[show([[{"nosnik": "A", "zatez": 40}, {"nosnik": "B", "zatez": 90}]], 90), show([[{"nosnik": "C", "zatez": 7}]], 7),
               hide([[]], 0, "žádná měření"), hide([[{"nosnik": "D", "zatez": 0}, {"nosnik": "E", "zatez": 0}]], 0)],
        hints=[("Hláška mluví o čtení z undefined. Na kterém indexu se čte naposled?", "The message speaks of reading from undefined. Which index is read last?"),
               ("Poslední platný index je o jedna menší než délka.", "The last valid index is one less than the length.")])

    js.fix("r15_q03", "mechanic", ("Oprav: prázdná dílna", "Fix: the empty workshop"),
        ("Mechanik sčítá příkon zapnutých strojů { jmeno, zapnuto, prikon }. Když není zapnuté nic, program spadne. Správná odpověď je 0.",
         "The mechanic adds up the power of the switched-on machines { jmeno, zapnuto, prikon }. When nothing is on, the program crashes. The right answer is 0."),
        entry="prikon",
        starter=code("""
            function prikon(stroje) {
                return stroje
                    .filter((s) => s.zapnuto)
                    .map((s) => s.prikon)
                    .reduce((a, b) => a + b);
            }
        """),
        solution=code("""
            function prikon(stroje) {
                return stroje
                    .filter((s) => s.zapnuto)
                    .map((s) => s.prikon)
                    .reduce((a, b) => a + b, 0);
            }
        """),
        tests=[show([[{"jmeno": "lis", "zapnuto": True, "prikon": 5}, {"jmeno": "pila", "zapnuto": True, "prikon": 3}]], 8),
               show([[{"jmeno": "lis", "zapnuto": False, "prikon": 5}]], 0),
               hide([[]], 0, "žádné stroje"), hide([[{"jmeno": "a", "zapnuto": True, "prikon": 0}]], 0),
               hide([[{"jmeno": "a", "zapnuto": False, "prikon": 9}, {"jmeno": "b", "zapnuto": True, "prikon": 4}]], 4)],
        hints=[("Co zůstane po filter, když je všechno vypnuté?", "What remains after filter when everything is off?"),
               ("reduce bez počáteční hodnoty na prázdném poli selže.", "reduce without a starting value fails on an empty array.")])

    js.fix("r15_q04", "toolmaster", ("Oprav: kontrolní lístek", "Fix: the inspection slip"),
        ("Mistryně Ida chce spočítat dobré a vadné součástky { vada }. Lístek má klíče dobrych a vadnych. Zkouška ale označí za vadnou i dobrou součástku. Oprav chybu v kódu a ověř změnu na bedně, kde jsou oba druhy.",
         "Master Ida wants to count good and faulty parts { vada }. The slip has keys dobrych and vadnych. The inspection marks good parts as faulty too. Fix the bug and check your change on a crate containing both kinds."),
        entry="prohlidka",
        starter=code("""
            function prohlidka(kusy) {
                let dobrych = 0;
                let vadnych = 0;
                for (const kus of kusy) {
                    if (kus.vada = true) {
                        vadnych++;
                    } else {
                        dobrych++;
                    }
                }
                return { dobrych, vadnych };
            }
        """),
        solution=code("""
            function prohlidka(kusy) {
                let dobrych = 0;
                let vadnych = 0;
                for (const kus of kusy) {
                    if (kus.vada === true) {
                        vadnych++;
                    } else {
                        dobrych++;
                    }
                }
                return { dobrych, vadnych };
            }
        """),
        tests=[show([[{"vada": True}, {"vada": False}, {"vada": False}]], {"dobrych": 2, "vadnych": 1}),
               show([[{"vada": False}]], {"dobrych": 1, "vadnych": 0}),
               hide([[]], {"dobrych": 0, "vadnych": 0}, "prázdná bedna"),
               hide([[{"vada": True}, {"vada": True}]], {"dobrych": 0, "vadnych": 2})],
        hints=[("Sleduj hodnotu kus.vada před podmínkou a po ní.", "Watch kus.vada before and after the condition runs."),
               ("Jedno rovnítko zapisuje hodnotu. Na porovnání použij ===.", "A single equals sign assigns a value. Use === to compare.")])

    testing("r15_q05", "mechanic", ("Zkoušky balicího stroje", "Testing the packing machine"),
        ("Balicí stroj dostane počet kusů a kapacitu bedny a vrátí, kolik beden je potřeba. Napiš do zkus kontroly pro balicky(kusy, vBedne). Správná verze musí projít, každá pokažená musí ve zkus vyhodit chybu. Kusů je nula a víc, kapacita aspoň 1. Doplň jen tělo funkce zkus a zbytek šablony včetně funkce balicky a objektu stolice nech beze změny. Když některá kontrola nevyjde, vyhoď new Error se zprávou.",
         "The packing machine takes a number of pieces and a crate capacity and returns how many crates are needed. Write checks in zkus for balicky(pieces, perCrate). The correct version must pass, every broken one must make zkus throw. Pieces are zero or more, capacity at least 1. Edit only the body of zkus and leave the rest of the starter code unchanged, including balicky and the stolice test bench. If a check fails, throw a new Error with a message."),
        "balicky", "kusy, vBedne",
        "return Math.ceil(kusy / vBedne);",
        [("return Math.floor(kusy / vBedne);", "zbytek zůstane venku"),
         ("return Math.floor(kusy / vBedne) + 1;", "bedna navíc"),
         ("return Math.max(1, Math.ceil(kusy / vBedne));", "bedna pro nic")],
        """
            function zkus() {
                if (balicky(10, 4) !== 3) {
                    throw new Error("zbytek");
                }
                if (balicky(8, 4) !== 2) {
                    throw new Error("přesně");
                }
                if (balicky(0, 4) !== 0) {
                    throw new Error("nic");
                }
            }
        """,
        [("Zkus počet, který vyjde beze zbytku, počet se zbytkem a žádné kusy.", "Try a count that divides exactly, one with a remainder and no pieces."),
         ("Jedna kontrola na jeden druh chyby. Ptej se, co by pokažený kód udělal jinak.", "One check per kind of mistake. Ask what broken code would do differently.")])

    testing("r15_q06", "inspector", ("Zkoušky věžních hodin", "Testing the tower clock"),
        ("Hodiny posunou hodinu (0 až 23) o nezáporný počet hodin a vrátí novou hodinu 0 až 23. Napiš do zkus kontroly pro posun(hodina, o). Správná verze musí projít a pokažené musí odhalit. Doplň jen tělo funkce zkus a zbytek šablony včetně funkce posun a objektu stolice nech beze změny. Když některá kontrola nevyjde, vyhoď new Error se zprávou.",
         "The clock advances an hour (0 to 23) by a non-negative number of hours and returns the new hour 0 to 23. Write checks in zkus for posun(hour, by). The correct version must pass and the broken ones must be caught. Edit only the body of zkus and leave the rest of the starter code unchanged, including posun and the stolice test bench. If a check fails, throw a new Error with a message."),
        "posun", "hodina, o",
        "return (hodina + o) % 24;",
        [("return hodina + o;", "nepřetočí se"),
         ("return (hodina + o) % 12;", "dvanáctihodinový ciferník"),
         ("if (hodina + o > 24) return (hodina + o) % 24; return hodina + o;", "půlnoc jako 24")],
        """
            function zkus() {
                if (posun(10, 5) !== 15) {
                    throw new Error("odpoledne");
                }
                if (posun(22, 5) !== 3) {
                    throw new Error("přes půlnoc");
                }
                if (posun(23, 1) !== 0) {
                    throw new Error("půlnoc");
                }
            }
        """,
        [("Vyzkoušej odpoledne, přechod přes půlnoc a přesně půlnoc.", "Try an afternoon, passing midnight and exactly midnight."),
         ("Nejcennější kontrola leží na hranici, kde výsledek přeskočí na nulu.", "The most valuable check sits where the result wraps to zero.")])

    testing("r15_q07", "tester", ("Zkoušky třídiče zásilek", "Testing the parcel sorter"),
        ("Třídič dostane váhu v kilogramech a křehkost. Vrací { trida, priplatek }: trida je „lehká“ do 10 kg včetně, jinak „těžká“. priplatek je 5 za křehkou zásilku a navíc 3 za těžkou. Napiš do zkus kontroly pro zarad(vaha, krehka) a ohlas každou špatnou hodnotu. Doplň jen tělo funkce zkus a zbytek šablony včetně funkce zarad a objektu stolice nech beze změny. Když některá kontrola nevyjde, vyhoď new Error se zprávou.",
         "The sorter takes a weight in kilograms and fragility. It returns { trida, priplatek }: trida is “lehká” up to 10 kg inclusive, otherwise “těžká”. priplatek is 5 for a fragile parcel plus 3 for a heavy one. Write checks in zkus for zarad(weight, fragile) and report every wrong value. Edit only the body of zkus and leave the rest of the starter code unchanged, including zarad and the stolice test bench. If a check fails, throw a new Error with a message."),
        "zarad", "vaha, krehka",
        """
            const tezka = vaha > 10;
            return { trida: tezka ? "těžká" : "lehká", priplatek: (krehka ? 5 : 0) + (tezka ? 3 : 0) };
        """,
        [("""
            const tezka = vaha >= 10;
            return { trida: tezka ? "těžká" : "lehká", priplatek: (krehka ? 5 : 0) + (tezka ? 3 : 0) };
          """, "hranice deset"),
         ("""
            const tezka = vaha > 10;
            return { trida: tezka ? "těžká" : "lehká", priplatek: krehka ? 5 : tezka ? 3 : 0 };
          """, "příplatky se nesčítají"),
         ("""
            const tezka = vaha > 10;
            return { trida: "lehká", priplatek: (krehka ? 5 : 0) + (tezka ? 3 : 0) };
          """, "třída se nemění")],
        """
            function zkus() {
                const hranicni = zarad(10, false);
                if (hranicni.trida !== "lehká" || hranicni.priplatek !== 0) {
                    throw new Error("hranice");
                }
                const tezkaKrehka = zarad(11, true);
                if (tezkaKrehka.trida !== "těžká" || tezkaKrehka.priplatek !== 8) {
                    throw new Error("těžká křehká");
                }
            }
        """,
        [("Zkoušej i hodnotu přesně na hranici a zásilku, u které platí oba příplatky.", "Also try the value exactly on the limit and a parcel with both surcharges."),
         ("Operátor === porovnává odkazy na objekty. Tady porovnej očekávané hodnoty jednotlivých vlastností.", "The === operator compares object references. Here, check the expected value of each property.")])

    testing("r15_boss", "toolmaster", ("Zkouška: stroj na medián", "Trial: the median machine"),
        ("Mistryně Ida chce zkoušky k funkci median(cisla). Správná vrátí prostřední číslo podle velikosti, u sudého počtu průměr dvou prostředních, pro prázdné pole null a vstup nechá beze změny. Napiš je do zkus. Čtyři pokažené verze musí všechny selhat. Doplň jen tělo funkce zkus a zbytek šablony včetně funkce median a objektu stolice nech beze změny. Když některá kontrola nevyjde, vyhoď new Error se zprávou.",
         "Master Ida wants tests for median(numbers). The correct one returns the middle value by size, the average of the two middle ones for an even count, null for an empty array and leaves the input untouched. Write them in zkus. All four broken versions must fail. Edit only the body of zkus and leave the rest of the starter code unchanged, including median and the stolice test bench. If a check fails, throw a new Error with a message."),
        "median", "cisla",
        """
            if (cisla.length === 0) return null;
            const s = [...cisla].sort((a, b) => a - b);
            const p = Math.floor(s.length / 2);
            return s.length % 2 === 1 ? s[p] : (s[p - 1] + s[p]) / 2;
        """,
        [("""
            if (cisla.length === 0) return null;
            const s = [...cisla].sort();
            const p = Math.floor(s.length / 2);
            return s.length % 2 === 1 ? s[p] : (s[p - 1] + s[p]) / 2;
          """, "řazení jako texty"),
         ("""
            if (cisla.length === 0) return null;
            cisla.sort((a, b) => a - b);
            const p = Math.floor(cisla.length / 2);
            return cisla.length % 2 === 1 ? cisla[p] : (cisla[p - 1] + cisla[p]) / 2;
          """, "přeskládá vstup"),
         ("""
            if (cisla.length === 0) return null;
            const s = [...cisla].sort((a, b) => a - b);
            return s[Math.floor(s.length / 2)];
          """, "sudý počet"),
         ("""
            const s = [...cisla].sort((a, b) => a - b);
            const p = Math.floor(s.length / 2);
            if (s.length === 0) return 0;
            return s.length % 2 === 1 ? s[p] : (s[p - 1] + s[p]) / 2;
          """, "prázdné pole")],
        """
            function zkus() {
                if (median([9, 10, 100]) !== 10) {
                    throw new Error("řazení čísel");
                }
                if (median([4, 1, 3, 2]) !== 2.5) {
                    throw new Error("sudý počet");
                }
                if (median([]) !== null) {
                    throw new Error("prázdné pole");
                }
                const puvodni = [3, 1, 2];
                const vstup = [...puvodni];
                median(vstup);
                if (vstup.length !== puvodni.length || !puvodni.every((x, i) => vstup[i] === x)) {
                    throw new Error("vstup se změnil");
                }
            }
        """,
        [("Projdi zadání větu po větě. Každá věta si zaslouží vlastní kontrolu.", "Go through the description sentence by sentence. Each deserves its own check."),
         ("Čísla s různým počtem číslic odhalí řazení podle textu. Vstup zkontroluj až po zavolání.", "Numbers with different digit counts reveal text sorting. Check the input after the call.")])

    # ---- malé úlohy polních úkolů

    js.field(15, ("Vrať poslední prvek pole, pro prázdné pole null.", "Return the last item of the array, null for an empty array."),
        entry="posledni",
        starter="function posledni(pole) {\n    return pole.length === 0 ? null : pole[pole.length];\n}\n",
        solution="function posledni(pole) {\n    return pole.length === 0 ? null : pole[pole.length - 1];\n}\n",
        tests=[show([[4, 7]], 7), show([["a"]], "a"), hide([[]], None)])
    js.field(15, ("Spočítej, kolikrát je v poli nula. Počítadlo nesmí být const.", "Count the zeros in the array. The counter must not be const."),
        entry="nuly",
        starter="function nuly(pole) {\n    const n = 0;\n    for (const x of pole) if (x === 0) n++;\n    return n;\n}\n",
        solution="function nuly(pole) {\n    let n = 0;\n    for (const x of pole) if (x === 0) n++;\n    return n;\n}\n",
        tests=[show([[0, 1, 0]], 2), show([[5]], 0), hide([[]], 0), hide([[0]], 1)])
    js.field(15, ("Vrať „plná“, když je obsah 100 nebo víc. Jinak „volná“.", "Return “plná” when the content is 100 or more. Otherwise “volná”."),
        entry="nadrz",
        starter='function nadrz(obsah) {\n    if (obsah > 100) return "plná";\n    return "volná";\n}\n',
        solution='function nadrz(obsah) {\n    if (obsah >= 100) return "plná";\n    return "volná";\n}\n',
        tests=[show([150], "plná"), show([10], "volná"), hide([100], "plná"), hide([99], "volná")])
    js.field(15, ("Vrať součet čísel. Prázdné pole dá nulu.", "Return the sum of the numbers. An empty array gives zero."),
        entry="soucet",
        starter="function soucet(cisla) {\n    return cisla.reduce((a, b) => a + b);\n}\n",
        solution="function soucet(cisla) {\n    return cisla.reduce((a, b) => a + b, 0);\n}\n",
        tests=[show([[1, 2, 3]], 6), show([[10]], 10), hide([[]], 0)])
    js.field(15, ("Vrať true jen tehdy, když je stav roven „hotovo“.", "Return true only when the state equals “hotovo”."),
        entry="jeHotovo",
        starter='function jeHotovo(stav) {\n    if (stav = "hotovo") return true;\n    return false;\n}\n',
        solution='function jeHotovo(stav) {\n    if (stav === "hotovo") return true;\n    return false;\n}\n',
        tests=[show(["hotovo"], True), show(["rozdělané"], False), hide([""], False)])
