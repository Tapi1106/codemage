"""JavaScript, oblast 12: Sklady. Map, Set, Object.entries a kolik kroků hledání stojí."""
from kit import code, hide, rule, show


def fill(js):
    js.write("r12_q01", "dispatcher", ("Kdo přišel podruhé", "Who came back"),
        ("Výdejčí zapisuje jména u okénka. Vrať pole jmen, která přišla aspoň dvakrát, v pořadí, v jakém přišla podruhé. Každé jméno tam bude jen jednou. Množina Set si pamatuje, co už viděla: const videne = new Set(); videne.add(x); videne.has(x). Úkol řeš pomocí Set.",
         "The dispatcher writes down names at the window. Return the names that came at least twice, ordered by the moment they came the second time. Each name appears only once. A Set remembers what it has seen: const seen = new Set(); seen.add(x); seen.has(x). Solve it with a Set."),
        entry="vracejiciSe",
        starter=code("""
            function vracejiciSe(jmena) {
                return [];
            }
        """),
        solution=code("""
            function vracejiciSe(jmena) {
                const videne = new Set();
                const podruhe = new Set();
                for (const jmeno of jmena) {
                    if (videne.has(jmeno)) {
                        podruhe.add(jmeno);
                    }
                    videne.add(jmeno);
                }
                return [...podruhe];
            }
        """),
        tests=[show([["Eva", "Ota", "Eva", "Jan", "Ota"]], ["Eva", "Ota"]), show([["a", "b", "b", "a", "b"]], ["b", "a"]),
               hide([[]], [], "nikdo nepřišel"), hide([["x", "y", "z"]], [], "každý jen jednou"), hide([["x", "x", "x", "x"]], ["x"])],
        uses=[rule(r"new\s+Set", "Použij Set, ať nemusíš pokaždé procházet celý seznam.", "Use a Set so you do not scan the whole list each time.")],
        hints=[("Potřebuješ dvě paměti: koho jsi už viděl a kdo se vrátil.", "You need two memories: who you have seen and who came back."),
               ("Set nepřijme stejnou hodnotu dvakrát a pořadí si nechává.", "A Set never takes the same value twice and keeps the order.")])

    js.write("r12_q02", "accountant", ("Stav zásob", "The stock balance"),
        ("Účetní vede pohyby [zboží, změna], kde kladná změna je příjem a záporná výdej. Vrať Map, kde ke každému druhu zboží patří výsledný počet, bez položek, které skončí na nule. Map se čte metodou get a zapisuje metodou set.",
         "The accountant records stock movements [goods, change], where a positive change is intake and a negative one an issue. Return a Map of goods to the final count, leaving out goods that end at zero. A Map is read with get and written with set."),
        entry="zasoby",
        starter=code("""
            function zasoby(pohyby) {
                const sklad = new Map();
                return sklad;
            }
        """),
        solution=code("""
            function zasoby(pohyby) {
                const sklad = new Map();
                for (const [zbozi, zmena] of pohyby) {
                    sklad.set(zbozi, (sklad.get(zbozi) ?? 0) + zmena);
                }
                for (const [zbozi, pocet] of sklad) {
                    if (pocet === 0) {
                        sklad.delete(zbozi);
                    }
                }
                return sklad;
            }
        """),
        tests=[show([[["sůl", 5], ["vosk", 2], ["sůl", -2]]], {"sůl": 3, "vosk": 2}), show([[["med", 4], ["med", -4]]], {}),
               hide([[]], {}, "žádné pohyby"), hide([[["a", 1], ["b", 1], ["a", -1], ["a", 2]]], {"a": 2, "b": 1}), hide([[["x", -3]]], {"x": -3})],
        uses=[rule(r"new\s+Map", "Počítej v Map.", "Count in a Map.")],
        hints=[("Zboží, které v mapě ještě není, má mít nulu.", "Goods not yet in the map should start at zero."),
               ("Nulové položky smaž až po sečtení všech pohybů.", "Remove the zero items only after all moves are summed.")])

    js.fix("r12_q03", "clerk", ("Oprav: prázdné police", "Fix: the empty shelves"),
        ("Písař sčítá dodávky [zboží, kusy] do mapy a pak se ptá na jedno zboží. Funkce ale tvrdí, že na skladě není nic. Zkus zjistit, jak se Map čte. Pro neznámé zboží vrať 0.",
         "The clerk adds deliveries [goods, pieces] into a map and then asks about one item. But the function claims there is nothing in stock. Find out how a Map is read. Return 0 for unknown goods."),
        entry="naSklade",
        starter=code("""
            function naSklade(dodavky, zbozi) {
                const sklad = new Map();
                for (const [co, kusy] of dodavky) {
                    sklad.set(co, (sklad.get(co) ?? 0) + kusy);
                }
                return sklad[zbozi] ?? 0;
            }
        """),
        solution=code("""
            function naSklade(dodavky, zbozi) {
                const sklad = new Map();
                for (const [co, kusy] of dodavky) {
                    sklad.set(co, (sklad.get(co) ?? 0) + kusy);
                }
                return sklad.get(zbozi) ?? 0;
            }
        """),
        tests=[show([[["lano", 2], ["lano", 3]], "lano"], 5), show([[["hák", 1]], "hák"], 1),
               hide([[["hák", 1]], "kotva"], 0, "neznámé zboží"), hide([[], "lano"], 0)],
        hints=[("Mapa a obyčejný objekt se čtou jinak.", "A Map and a plain object are read differently."),
               ("Hranaté závorky hledají vlastnost objektu, ne klíč mapy.", "Square brackets look for an object property, not a map key.")])

    js.predict("r12_q04", "quartermaster", ("Předpověz: kolik kroků stojí hledání", "Predict: what a search costs"),
        ("Správkyně Mira srovnává dva způsoby hledání. Cyklus v poli prochází kód po kódu, množina to ví rovnou. Co program vypíše?",
         "Quartermaster Mira compares two ways of searching. The loop walks the array code by code, a set knows at once. What does the program print?"),
        code("""
            const kody = [5, 9, 12, 20, 31];
            let kroky = 0;
            for (const kod of kody) {
                kroky++;
                if (kod === 20) {
                    break;
                }
            }
            console.log(kroky);

            const mnozina = new Set(kody);
            mnozina.add(9);
            console.log(mnozina.size);
            console.log(mnozina.has(20));

            const mapa = new Map([["a", 1], ["b", 2]]);
            mapa.set("a", 3);
            console.log(`${mapa.size} ${mapa.get("a")} ${mapa.get("c")}`);
        """), "4\n5\ntrue\n2 3 undefined",
        hints=[("Cyklus přestane hned po nalezení. Kolikátý je kód 20?", "The loop stops at the match. Which position is code 20?"),
               ("Množina nepřidá hodnotu, kterou už má, a mapa u stejného klíče jen přepíše.", "A set never adds a value it has, and a map only overwrites the same key.")])

    js.write("r12_q05", "dispatcher", ("Nejcennější police", "The most valuable shelf"),
        ("Výdejčí má objekt, kde klíč je název police a hodnota objekt { kusy, cena }. Vrať název police, na které je zboží za nejvíc peněz (kusy krát cena). Při shodě vrať menší název podle běžného porovnání textů operátorem < v JavaScriptu. Bez polic vrať prázdný text. Object.entries(objekt) dá dvojice [klíč, hodnota].",
         "The dispatcher has an object where the key is a shelf name and the value an object { kusy, cena }. Return the shelf holding the most valuable goods (pieces times price). On a tie, return the smaller name according to JavaScript's < operator. If there are no shelves, return an empty string. Object.entries(object) gives pairs [key, value]."),
        entry="nejcennejsi",
        starter=code("""
            function nejcennejsi(sklad) {
                return "";
            }
        """),
        solution=code("""
            function nejcennejsi(sklad) {
                let nazev = "";
                let nejvic = -1;
                for (const [police, { kusy, cena }] of Object.entries(sklad)) {
                    const hodnota = kusy * cena;
                    if (hodnota > nejvic || (hodnota === nejvic && police < nazev)) {
                        nazev = police;
                        nejvic = hodnota;
                    }
                }
                return nazev;
            }
        """),
        tests=[show([{"sever": {"kusy": 2, "cena": 50}, "jih": {"kusy": 10, "cena": 3}}], "sever"),
               show([{"b": {"kusy": 1, "cena": 6}, "a": {"kusy": 2, "cena": 3}}], "a"),
               hide([{"á": {"kusy": 2, "cena": 2}, "b": {"kusy": 2, "cena": 2}}], "b", "porovnání názvů pomocí <"),
               hide([{}], "", "žádné police"), hide([{"x": {"kusy": 0, "cena": 100}}], "x"),
               hide([{"c": {"kusy": 3, "cena": 3}, "d": {"kusy": 3, "cena": 4}, "a": {"kusy": 1, "cena": 1}}], "d")],
        hints=[("Hodnota police je součin, ne samotný počet ani cena.", "A shelf's value is a product, not just the count or the price."),
               ("Při shodě porovnej názvy operátorem < a nech ten menší.", "On a tie compare the names with < and keep the smaller.")])

    js.write("r12_boss", "quartermaster", ("Zkouška: kniha skladu", "Trial: the warehouse ledger"),
        ("Mira ti dá události [druh, zboží, kusy], kde druh je „prijem“ nebo „vydej“. Výdej, na který není dost kusů, se odmítne a sklad nezmění. Vrať { stav, odmitnuto, nejhybanejsi }: stav je objekt zboží: počet jen s kladným počtem, odmitnuto pole pořadí (od nuly) odmítnutých událostí a nejhybanejsi zboží, které přijatými událostmi prošlo nejvíc kusů dohromady (při shodě menší název podle běžného porovnání textů operátorem < v JavaScriptu, bez přijatých null).",
         "Mira gives you events [kind, goods, pieces], where the kind is “prijem” (intake) or “vydej” (issue). An issue without enough pieces is rejected and leaves the stock alone. Return { stav, odmitnuto, nejhybanejsi }: stav is an object goods: count with positive counts only, odmitnuto the positions (from zero) of rejected events and nejhybanejsi the goods with the most pieces moved by accepted events (the smaller name according to JavaScript's < operator on a tie, null without accepted ones)."),
        entry="inventura",
        starter=code("""
            function inventura(udalosti) {
                return { stav: {}, odmitnuto: [], nejhybanejsi: null };
            }
        """),
        solution=code("""
            function inventura(udalosti) {
                const sklad = new Map();
                const pohyb = new Map();
                const odmitnuto = [];
                for (let i = 0; i < udalosti.length; i++) {
                    const [druh, zbozi, kusy] = udalosti[i];
                    const mame = sklad.get(zbozi) ?? 0;
                    if (druh === "vydej" && mame < kusy) {
                        odmitnuto.push(i);
                        continue;
                    }
                    sklad.set(zbozi, druh === "prijem" ? mame + kusy : mame - kusy);
                    pohyb.set(zbozi, (pohyb.get(zbozi) ?? 0) + kusy);
                }
                const stav = {};
                for (const [zbozi, pocet] of sklad) {
                    if (pocet > 0) {
                        stav[zbozi] = pocet;
                    }
                }
                let nejhybanejsi = null;
                let nejvic = -1;
                for (const [zbozi, soucet] of pohyb) {
                    if (soucet > nejvic || (soucet === nejvic && zbozi < nejhybanejsi)) {
                        nejhybanejsi = zbozi;
                        nejvic = soucet;
                    }
                }
                return { stav, odmitnuto, nejhybanejsi };
            }
        """),
        tests=[show([[["prijem", "sůl", 5], ["vydej", "sůl", 2], ["vydej", "vosk", 1]]], {"stav": {"sůl": 3}, "odmitnuto": [2], "nejhybanejsi": "sůl"}),
               show([[["prijem", "med", 2], ["prijem", "lano", 4], ["vydej", "lano", 4]]], {"stav": {"med": 2}, "odmitnuto": [], "nejhybanejsi": "lano"}),
               hide([[["prijem", "čaj", 2], ["prijem", "dřevo", 2]]],
                    {"stav": {"čaj": 2, "dřevo": 2}, "odmitnuto": [], "nejhybanejsi": "dřevo"}, "porovnání názvů pomocí <"),
               hide([[]], {"stav": {}, "odmitnuto": [], "nejhybanejsi": None}, "žádné události"),
               hide([[["vydej", "a", 1], ["vydej", "b", 1]]], {"stav": {}, "odmitnuto": [0, 1], "nejhybanejsi": None}, "samé odmítnuté"),
               hide([[["prijem", "b", 3], ["prijem", "a", 3], ["vydej", "b", 4], ["vydej", "b", 0]]],
                    {"stav": {"a": 3, "b": 3}, "odmitnuto": [2], "nejhybanejsi": "a"}),
               hide([[["prijem", "x", 1], ["vydej", "x", 1], ["prijem", "y", 1]]], {"stav": {"y": 1}, "odmitnuto": [], "nejhybanejsi": "x"})],
        hints=[("Vedle stavu si vedeš druhý počet: kolik kusů čím prošlo.", "Besides the stock keep a second count: how many pieces moved per goods."),
               ("Nejdřív rozhodni, jestli událost vůbec platí. Teprve potom měň obě mapy.", "First decide whether the event is valid at all. Only then change both maps.")])

    # ---- malé úlohy polních úkolů

    js.field(12, ("Vrať, kolik různých hodnot je v poli.", "Return how many different values the array holds."),
        entry="ruznych",
        starter="function ruznych(pole) {\n    return pole.length;\n}\n",
        solution="function ruznych(pole) {\n    return new Set(pole).size;\n}\n",
        tests=[show([[1, 2, 2, 3]], 3), show([["a", "a"]], 1), hide([[]], 0), hide([[5, 6, 7]], 3)])
    js.field(12, ("Oprav dotaz na množinu: vrať, zda množina obsahuje hledané slovo.", "Fix the set query: return whether the banned words contain the given word."),
        entry="zakazane",
        starter="function zakazane(slova, slovo) {\n    const mnozina = new Set(slova);\n    return mnozina.includes(slovo);\n}\n",
        solution="function zakazane(slova, slovo) {\n    const mnozina = new Set(slova);\n    return mnozina.has(slovo);\n}\n",
        tests=[show([["jed", "nůž"], "jed"], True), show([["jed"], "med"], False), hide([[], "x"], False)])
    js.field(12, ("Vrať počet kusů zboží z mapy dodávek [zboží, kusy]. Neznámé zboží má 0.", "Return the count of goods from the delivery pairs [goods, pieces]. Unknown goods have 0."),
        entry="kolik",
        starter="function kolik(dvojice, zbozi) {\n    return new Map(dvojice).get(zbozi);\n}\n",
        solution="function kolik(dvojice, zbozi) {\n    return new Map(dvojice).get(zbozi) ?? 0;\n}\n",
        tests=[show([[["sůl", 3]], "sůl"], 3), show([[["sůl", 3]], "med"], 0), hide([[], "a"], 0), hide([[["a", 0]], "a"], 0)])
    js.field(12, ("Vrať, kolik druhů zboží je v objektu skladu.", "Return how many kinds of goods the stock object holds."),
        entry="druhu",
        starter="function druhu(sklad) {\n    return sklad.length;\n}\n",
        solution="function druhu(sklad) {\n    return Object.keys(sklad).length;\n}\n",
        tests=[show([{"a": 1, "b": 2}], 2), show([{"x": 0}], 1), hide([{}], 0)])
    js.field(12, ("Spočítej, kolikrát se v poli objeví dané jméno, pomocí mapy. Oprav počítání prvního výskytu.", "Count how often a name appears using a map. Fix the counting of the first sighting."),
        entry="vyskytu",
        starter="function vyskytu(jmena, jmeno) {\n    const m = new Map();\n    for (const j of jmena) m.set(j, m.get(j) + 1);\n    return m.get(jmeno) ?? 0;\n}\n",
        solution="function vyskytu(jmena, jmeno) {\n    const m = new Map();\n    for (const j of jmena) m.set(j, (m.get(j) ?? 0) + 1);\n    return m.get(jmeno) ?? 0;\n}\n",
        tests=[show([["a", "b", "a"], "a"], 2), show([["b"], "b"], 1), hide([[], "a"], 0), hide([["a"], "z"], 0)])
