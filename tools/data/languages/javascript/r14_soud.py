"""JavaScript, oblast 14: Soud. Kontrola vstupu, vlastní druh chyby a úklid ve finally."""
from kit import code, hide, io, show


def fill(js):
    js.write("r14_q01", "advocate", ("Jen poctivá čísla", "Honest numbers only"),
        ("Advokát přijímá částky jako text. Vrať číslo, když je to celé nezáporné číslo (mezery okolo nevadí), jinak vrať null. Prázdný text nebo samé mezery nejsou nula. Pozor, Number(\"\") nulu vrátí.",
         "The advocate takes amounts as text. Return the number if it is a whole non-negative number (surrounding spaces are fine), otherwise return null. An empty text or only spaces are not zero. Beware, Number(\"\") does give zero."),
        entry="castka",
        starter=code("""
            function castka(text) {
                return Number(text);
            }
        """),
        solution=code("""
            function castka(text) {
                const cisty = text.trim();
                const hodnota = Number(cisty);
                if (cisty === "" || !Number.isInteger(hodnota) || hodnota < 0) {
                    return null;
                }
                return hodnota;
            }
        """),
        tests=[show([" 40 "], 40), show(["12a"], None), show([""], None),
               hide(["0"], 0, "nula je platná"), hide(["   "], None, "jen mezery"), hide(["-3"], None, "záporné"), hide(["3.5"], None, "necelé")],
        hints=[("Nejdřív ořízni okraje, teprve pak rozhoduj, co zbylo.", "Trim the edges first, then decide about what is left."),
               ("Jedno if může hlídat víc věcí najednou: prázdno, celé číslo a znaménko.", "One if can guard several things at once: emptiness, wholeness and sign.")])

    js.write("r14_q02", "recorder", ("Zamítnutá žaloba", "A rejected claim"),
        ("Zapisovatel chce vlastní druh chyby NeplatnaZaloba, který dědí z Error. Napiš funkci podat(zaloba), která ji vyhodí s jednou ze zpráv „chybí žalobce“ (klíč zalobce chybí nebo je prázdný) nebo „částka musí být kladná“. Obě vady najednou hlásí tu první. Jinak nevyhazuj nic. Funkce zkus je hotová.",
         "The recorder wants its own kind of error NeplatnaZaloba, derived from Error. Write podat(zaloba) which throws it with the message „chybí žalobce“ (key zalobce missing or empty) or „částka musí být kladná“. With both flaws report the first. Otherwise throw nothing. The function zkus is done."),
        entry="zkus",
        starter=code("""
            class NeplatnaZaloba extends Error {}

            function podat(zaloba) {
            }

            function zkus(zaloba) {
                try {
                    podat(zaloba);
                    return `přijato: ${zaloba.zalobce}`;
                } catch (chyba) {
                    if (!(chyba instanceof NeplatnaZaloba)) {
                        throw chyba;
                    }
                    return `zamítnuto: ${chyba.message}`;
                }
            }
        """),
        solution=code("""
            class NeplatnaZaloba extends Error {}

            function podat(zaloba) {
                if (!zaloba.zalobce) {
                    throw new NeplatnaZaloba("chybí žalobce");
                }
                if (!(zaloba.castka > 0)) {
                    throw new NeplatnaZaloba("částka musí být kladná");
                }
            }

            function zkus(zaloba) {
                try {
                    podat(zaloba);
                    return `přijato: ${zaloba.zalobce}`;
                } catch (chyba) {
                    if (!(chyba instanceof NeplatnaZaloba)) {
                        throw chyba;
                    }
                    return `zamítnuto: ${chyba.message}`;
                }
            }
        """),
        tests=[show([{"zalobce": "Eva", "castka": 10}], "přijato: Eva"), show([{"castka": 10}], "zamítnuto: chybí žalobce"),
               show([{"zalobce": "Ota", "castka": 0}], "zamítnuto: částka musí být kladná"),
               hide([{"zalobce": "", "castka": -5}], "zamítnuto: chybí žalobce", "dvě vady"),
               hide([{"zalobce": "Jan"}], "zamítnuto: částka musí být kladná", "bez částky"),
               hide([{"zalobce": "Iva", "castka": -1}], "zamítnuto: částka musí být kladná")],
        hints=[("Funkce zkus chytá jen tvou chybu, takže ji musíš opravdu vyhodit.", "zkus catches only your error, so you must really throw it."),
               ("Obě zprávy jsou argument konstruktoru. Pořadí kontrol rozhodne, co se ohlásí.", "Both messages are the constructor argument. The order of checks decides what gets reported.")])

    js.fix("r14_q03", "bailiff", ("Oprav: otevřené spisy", "Fix: the open files"),
        ("Soudní sluha otevírá spisy a zapisuje si, co se děje. Když chybí svědek, jednání se odročí. Jenže odročený spis zůstane otevřený. Každý spis musí po otevření skončit zápisem „zavřen N“, ať jednání dopadlo jakkoli.",
         "The bailiff opens the files and notes what happens. When a witness is missing the hearing is adjourned. But an adjourned file stays open. After opening, every file must end with the entry „zavřen N“ however the hearing went."),
        entry="jednani",
        starter=code("""
            function jednani(spisy) {
                const zaznam = [];
                for (const spis of spisy) {
                    try {
                        zaznam.push(`otevřen ${spis.cislo}`);
                        if (!spis.svedek) {
                            throw new Error("chybí svědek");
                        }
                        zaznam.push(`vyřízen ${spis.cislo}`);
                        zaznam.push(`zavřen ${spis.cislo}`);
                    } catch (chyba) {
                        zaznam.push(`odročen ${spis.cislo}`);
                    }
                }
                return zaznam;
            }
        """),
        solution=code("""
            function jednani(spisy) {
                const zaznam = [];
                for (const spis of spisy) {
                    try {
                        zaznam.push(`otevřen ${spis.cislo}`);
                        if (!spis.svedek) {
                            throw new Error("chybí svědek");
                        }
                        zaznam.push(`vyřízen ${spis.cislo}`);
                    } catch (chyba) {
                        zaznam.push(`odročen ${spis.cislo}`);
                    } finally {
                        zaznam.push(`zavřen ${spis.cislo}`);
                    }
                }
                return zaznam;
            }
        """),
        tests=[show([[{"cislo": 1, "svedek": True}]], ["otevřen 1", "vyřízen 1", "zavřen 1"]),
               show([[{"cislo": 2, "svedek": False}]], ["otevřen 2", "odročen 2", "zavřen 2"]),
               hide([[]], [], "žádné spisy"),
               hide([[{"cislo": 3, "svedek": False}, {"cislo": 4, "svedek": True}]],
                    ["otevřen 3", "odročen 3", "zavřen 3", "otevřen 4", "vyřízen 4", "zavřen 4"])],
        hints=[("Který blok běží, i když v try vyletěla chyba?", "Which block runs even when try threw?"),
               ("Úklid patří na místo, kam dojde jak úspěch, tak selhání.", "Cleanup belongs where both success and failure arrive.")])

    js.modify("r14_q04", "advocate", ("Uprav: chyba místo záporné jedničky", "Modify: an error instead of minus one"),
        ("Účet soudu dosud značil špatný řádek hodnotou -1. Od dneška jsou ale záporné částky (vratky) platné, takže -1 je skutečné číslo. Uprav funkci cislo, aby vrátila číslo nebo vyhodila chybu ChybaZapisu s vlastností radek (čísluje se od 1). Funkce prehled vrátí { soucet, spatne }, kde spatne jsou čísla vadných řádků. Vadný řádek není číslo nebo je prázdný.",
         "The court account used to mark a bad line with -1. From today negative amounts (refunds) are valid, so -1 is a real number. Update cislo to return a number or throw ChybaZapisu with the property radek, the line number starting from 1. prehled returns { soucet, spatne }, where spatne holds the numbers of bad lines. A bad line is not a number or is empty."),
        entry="prehled",
        starter=code("""
            function cislo(text) {
                const n = Number(text);
                return text.trim() === "" || Number.isNaN(n) ? -1 : n;
            }

            function prehled(radky) {
                let soucet = 0;
                const spatne = [];
                for (let i = 0; i < radky.length; i++) {
                    const hodnota = cislo(radky[i]);
                    if (hodnota === -1) {
                        spatne.push(i + 1);
                    } else {
                        soucet += hodnota;
                    }
                }
                return { soucet, spatne };
            }
        """),
        solution=code("""
            class ChybaZapisu extends Error {
                constructor(radek) {
                    super(`vadný řádek ${radek}`);
                    this.radek = radek;
                }
            }

            function cislo(text, radek) {
                const n = Number(text);
                if (text.trim() === "" || Number.isNaN(n)) {
                    throw new ChybaZapisu(radek);
                }
                return n;
            }

            function prehled(radky) {
                let soucet = 0;
                const spatne = [];
                for (let i = 0; i < radky.length; i++) {
                    try {
                        soucet += cislo(radky[i], i + 1);
                    } catch (chyba) {
                        if (!(chyba instanceof ChybaZapisu)) {
                            throw chyba;
                        }
                        spatne.push(chyba.radek);
                    }
                }
                return { soucet, spatne };
            }
        """),
        tests=[show([["10", "-1", "x"]], {"soucet": 9, "spatne": [3]}), show([["5", "", "7"]], {"soucet": 12, "spatne": [2]}),
               hide([[]], {"soucet": 0, "spatne": []}, "žádné řádky"), hide([["-1", "-1"]], {"soucet": -2, "spatne": []}, "vratky"),
               hide([["  ", "ne", "3"]], {"soucet": 3, "spatne": [1, 2]})],
        hints=[("Hodnota, která znamená chybu, se nesmí krýt s platnou hodnotou.", "A value meaning failure must not overlap a valid value."),
               ("Chyba může nést data. Nastav je v konstruktoru a přečti v catch.", "An error can carry data. Set it in the constructor and read it in catch.")])

    js.program("r14_q05", "judge", ("Soudní pokladna", "The court till"),
        ("Soudkyně zadává platby po řádcích „jméno částka“, dokud vstup neskončí. Jméno je jedno neprázdné slovo, po jedné mezeře následuje celé kladné číslo. Řádek se špatným tvarem hlásíš „Řádek N: špatný tvar“, špatnou částku „Řádek N: špatná částka“. Na konec vypiš „Celkem: S“ a „Řádků: K“, kde K počítá všechny řádky.",
         "The judge enters payments line by line „name amount“ until the input ends. The name is one non-empty word, followed by a single space and a positive integer. Report a wrongly shaped line as „Řádek N: špatný tvar“ and a wrong amount as „Řádek N: špatná částka“. At the end print „Celkem: S“ and „Řádků: K“, where K counts all lines."),
        starter=code("""
            let radek = readline();
            let soucet = 0;
            let pocet = 0;
            while (radek !== null) {
                pocet++;
                radek = readline();
            }
        """),
        solution=code("""
            class Chyba extends Error {}

            function castka(radek) {
                const casti = radek.split(" ");
                if (casti.length !== 2 || casti[0].trim() === "") {
                    throw new Chyba("špatný tvar");
                }
                const hodnota = Number(casti[1]);
                if (!Number.isInteger(hodnota) || hodnota <= 0) {
                    throw new Chyba("špatná částka");
                }
                return hodnota;
            }

            let radek = readline();
            let soucet = 0;
            let pocet = 0;
            while (radek !== null) {
                try {
                    pocet++;
                    soucet += castka(radek);
                } catch (chyba) {
                    console.log(`Řádek ${pocet}: ${chyba.message}`);
                } finally {
                    radek = readline();
                }
            }
            console.log(`Celkem: ${soucet}`);
            console.log(`Řádků: ${pocet}`);
        """),
        tests=[io("Eva 30\nOta dva\nJan 5\n", "Řádek 2: špatná částka\nCelkem: 35\nŘádků: 3\n"),
               io("Iva\nLev 4 4\n", "Řádek 1: špatný tvar\nŘádek 2: špatný tvar\nCelkem: 0\nŘádků: 2\n"),
               io("", "Celkem: 0\nŘádků: 0\n", False), io("a 0\nb -2\nc 1.5\nd 1\n", "Řádek 1: špatná částka\nŘádek 2: špatná částka\nŘádek 3: špatná částka\nCelkem: 1\nŘádků: 4\n", False),
               io("\nx 9\n", "Řádek 1: špatný tvar\nCelkem: 9\nŘádků: 2\n", False),
               io(" 7\nAda 3\n", "Řádek 1: špatný tvar\nCelkem: 3\nŘádků: 2\n", False)],
        hints=[("Kontroly dej do funkce, která buď vrátí částku, nebo vyhodí chybu s popisem.", "Put the checks in a function that either returns the amount or throws a described error."),
               ("V catch máš zprávu chyby. Další řádek se musí načíst v každém případě.", "In catch you have the error message. The next line must be read in any case.")])

    js.write("r14_boss", "judge", ("Zkouška: kniha, která nespadne", "Trial: a book that never falls"),
        ("Soudkyně Lex ti svěří knihu dluhů. Zápisy mají tvar „jméno dluží N“ nebo „jméno platí N“, N je celé kladné číslo. Vrať { dluhy, zamitnute }: dluhy je objekt jméno: dluh jen s dluhem větším než 0, zamitnute pole { radek, duvod } v pořadí knihy, řádky od 1. Důvody: „tvar“ (jiný počet částí, prázdné jméno nebo jiný příkaz), „částka“ (N není celé kladné), „přeplatek“ (platí víc, než dluží). Kontroluj v tomto pořadí. Zamítnutý zápis nic nemění.",
         "Judge Lex entrusts you with the debt book. Entries read „name dluží N“ (owes) or „name platí N“ (pays), N a whole positive number. Return { dluhy, zamitnute }: dluhy is an object name: debt with debts above 0 only, zamitnute an array of { radek, duvod } in book order, lines from 1. Reasons: „tvar“ (wrong number of parts, empty name or an unknown command), „částka“ (N is not whole positive), „přeplatek“ (paying more than owed). Check in that order. A rejected entry changes nothing."),
        entry="kniha",
        starter=code("""
            function kniha(zapisy) {
                return { dluhy: {}, zamitnute: [] };
            }
        """),
        solution=code("""
            class ChybaZapisu extends Error {
                constructor(duvod) {
                    super(duvod);
                    this.duvod = duvod;
                }
            }

            function rozber(zapis) {
                const casti = zapis.split(" ");
                if (casti.length !== 3 || casti[0].trim() === "" || (casti[1] !== "dluží" && casti[1] !== "platí")) {
                    throw new ChybaZapisu("tvar");
                }
                const castka = Number(casti[2]);
                if (!Number.isInteger(castka) || castka <= 0) {
                    throw new ChybaZapisu("částka");
                }
                return { jmeno: casti[0], druh: casti[1], castka };
            }

            function kniha(zapisy) {
                const dluhy = new Map();
                const zamitnute = [];
                for (let i = 0; i < zapisy.length; i++) {
                    try {
                        const { jmeno, druh, castka } = rozber(zapisy[i]);
                        const mame = dluhy.get(jmeno) ?? 0;
                        if (druh === "platí" && castka > mame) {
                            throw new ChybaZapisu("přeplatek");
                        }
                        dluhy.set(jmeno, druh === "dluží" ? mame + castka : mame - castka);
                    } catch (chyba) {
                        if (!(chyba instanceof ChybaZapisu)) {
                            throw chyba;
                        }
                        zamitnute.push({ radek: i + 1, duvod: chyba.duvod });
                    }
                }
                const zbytek = {};
                for (const [jmeno, dluh] of dluhy) {
                    if (dluh > 0) {
                        zbytek[jmeno] = dluh;
                    }
                }
                return { dluhy: zbytek, zamitnute };
            }
        """),
        tests=[show([["Eva dluží 30", "Eva platí 10", "Ota platí 5"]], {"dluhy": {"Eva": 20}, "zamitnute": [{"radek": 3, "duvod": "přeplatek"}]}),
               show([["Jan dluží abc", "Jan dlužil 5", "Jan dluží 7"]], {"dluhy": {"Jan": 7}, "zamitnute": [{"radek": 1, "duvod": "částka"}, {"radek": 2, "duvod": "tvar"}]}),
               hide([[" dluží 4", "Eva dluží 3"]], {"dluhy": {"Eva": 3}, "zamitnute": [{"radek": 1, "duvod": "tvar"}]}, "prázdné jméno"),
               hide([[]], {"dluhy": {}, "zamitnute": []}, "prázdná kniha"),
               hide([["Iva dluží 4", "Iva platí 4"]], {"dluhy": {}, "zamitnute": []}, "splaceno beze zbytku"),
               hide([["", "Lev dluží -2", "Lev dluží 1.5", "Lev dluží 3 zlaté"]],
                    {"dluhy": {}, "zamitnute": [{"radek": 1, "duvod": "tvar"}, {"radek": 2, "duvod": "částka"}, {"radek": 3, "duvod": "částka"}, {"radek": 4, "duvod": "tvar"}]}),
               hide([["Bo dluží 5", "Bo platí 6", "Bo platí 5", "Bo platí 1"]],
                    {"dluhy": {}, "zamitnute": [{"radek": 2, "duvod": "přeplatek"}, {"radek": 4, "duvod": "přeplatek"}]})],
        hints=[("Rozbor jednoho zápisu a samotné účtování jsou dvě práce. Každá může hlásit svou chybu.", "Parsing one entry and booking it are two jobs. Each can raise its own error."),
               ("Vlastní chyba si může nést důvod jako pole. V catch pak jen zapíšeš číslo řádku a důvod.", "Your own error can carry the reason as a field. In catch you only record the line number and reason.")])

    # ---- malé úlohy polních úkolů

    js.field(14, ("Vrať objekt z textu JSON. Když text nejde přečíst, vrať null. JSON.parse při chybě vyhodí výjimku.", "Return the object from the JSON text. If it cannot be read, return null. JSON.parse throws on bad input."),
        entry="nacti",
        starter="function nacti(text) {\n    return JSON.parse(text);\n}\n",
        solution="function nacti(text) {\n    try {\n        return JSON.parse(text);\n    } catch (chyba) {\n        return null;\n    }\n}\n",
        tests=[show(['{"a": 1}'], {"a": 1}), show(["{a:"], None), hide(["[1, 2]"], [1, 2]), hide([""], None)])
    js.field(14, ("Vrať zprávu zachycené chyby, když je částka záporná. Jinak vrať „ok“.", "Return the caught error's message when the amount is negative. Otherwise return „ok“."),
        entry="over",
        starter='function over(castka) {\n    try {\n        if (castka < 0) throw new Error("záporná částka");\n        return "ok";\n    } catch (chyba) {\n        return chyba;\n    }\n}\n',
        solution='function over(castka) {\n    try {\n        if (castka < 0) throw new Error("záporná částka");\n        return "ok";\n    } catch (chyba) {\n        return chyba.message;\n    }\n}\n',
        tests=[show([5], "ok"), show([-1], "záporná částka"), hide([0], "ok")])
    js.field(14, ("Vrať true jen pro celé číslo od 18 výš. Text ani desetinné číslo neprojde.", "Return true only for a whole number from 18 up. Text and fractions do not pass."),
        entry="dospely",
        starter="function dospely(vek) {\n    return vek >= 18;\n}\n",
        solution="function dospely(vek) {\n    return Number.isInteger(vek) && vek >= 18;\n}\n",
        tests=[show([20], True), show(["20"], False), hide([18], True), hide([17], False), hide([18.5], False)])
    js.field(14, ("Funkce zapisuje průběh. Zápis „konec“ musí přibýt i po chybě.", "The function logs the run. The entry „konec“ must be added even after an error."),
        entry="prubeh",
        starter='function prubeh(chyba) {\n    const log = [];\n    try {\n        if (chyba) throw new Error("!");\n        log.push("ok");\n        log.push("konec");\n    } catch (e) {\n        log.push("chyba");\n    }\n    return log;\n}\n',
        solution='function prubeh(chyba) {\n    const log = [];\n    try {\n        if (chyba) throw new Error("!");\n        log.push("ok");\n    } catch (e) {\n        log.push("chyba");\n    } finally {\n        log.push("konec");\n    }\n    return log;\n}\n',
        tests=[show([False], ["ok", "konec"]), show([True], ["chyba", "konec"]), hide([False], ["ok", "konec"])])
    js.field(14, ("Vrať podíl. Dělení nulou ohlas chybou, kterou funkce zachytí a vrátí null.", "Return the quotient. Report division by zero with an error that the function catches, returning null."),
        entry="podil",
        starter="function podil(a, b) {\n    return a / b;\n}\n",
        solution='function podil(a, b) {\n    try {\n        if (b === 0) throw new Error("dělení nulou");\n        return a / b;\n    } catch (e) {\n        return null;\n    }\n}\n',
        tests=[show([8, 2], 4), show([3, 0], None), hide([0, 5], 0), hide([0, 0], None)])
