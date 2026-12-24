"""JavaScript, oblast 17: Dílo. Evidence Rady ve třech navazujících částech: členové, hlasování, kniha příkazů."""
from kit import code, hide, io, show

# Každý další díl dostane hotové řešení předchozích v šabloně.
CLENOVE = code("""
    class ChybaEvidence extends Error {}

    function pridej(evidence, clen) {
        const { id, jmeno, hlasy } = clen;
        if (!id || evidence.has(id)) {
            throw new ChybaEvidence("číslo");
        }
        if (!jmeno) {
            throw new ChybaEvidence("jméno");
        }
        if (!Number.isInteger(hlasy) || hlasy < 1) {
            throw new ChybaEvidence("hlasy");
        }
        evidence.set(id, { jmeno, hlasy });
    }
""")

HLASOVANI = code("""
    function hlasuj(evidence, navrhy, id, navrh, volba) {
        const clen = evidence.get(id);
        if (clen === undefined) {
            throw new ChybaEvidence("neznámý člen");
        }
        if (volba !== "pro" && volba !== "proti") {
            throw new ChybaEvidence("volba");
        }
        if (!navrhy.has(navrh)) {
            navrhy.set(navrh, { pro: 0, proti: 0, hlasovali: new Set() });
        }
        const zaznam = navrhy.get(navrh);
        if (zaznam.hlasovali.has(id)) {
            throw new ChybaEvidence("dvakrát");
        }
        zaznam.hlasovali.add(id);
        zaznam[volba] += clen.hlasy;
    }
""")

ZKUS_CLENY = code("""
    function zkus(clenove) {
        const evidence = new Map();
        const chyby = [];
        for (const clen of clenove) {
            try {
                pridej(evidence, clen);
            } catch (chyba) {
                if (!(chyba instanceof ChybaEvidence)) {
                    throw chyba;
                }
                chyby.push(chyba.message);
            }
        }
        return { prijati: [...evidence.keys()], chyby };
    }
""")

ZKUS_HLASY = code("""
    function zkus(clenove, hlasy) {
        const evidence = new Map();
        for (const clen of clenove) {
            pridej(evidence, clen);
        }
        const navrhy = new Map();
        const chyby = [];
        for (const [id, navrh, volba] of hlasy) {
            try {
                hlasuj(evidence, navrhy, id, navrh, volba);
            } catch (chyba) {
                if (!(chyba instanceof ChybaEvidence)) {
                    throw chyba;
                }
                chyby.push(chyba.message);
            }
        }
        const vysledky = {};
        for (const [navrh, zaznam] of navrhy) {
            vysledky[navrh] = vyhodnot(zaznam);
        }
        return { vysledky, chyby };
    }
""")


def fill(js):
    dva = [{"id": "a", "jmeno": "Eva", "hlasy": 2}, {"id": "b", "jmeno": "Ota", "hlasy": 1}]
    js.write("r17_q01", "grandmaster", ("Dílo 1: seznam Rady", "Work 1: the Council roll"),
        ("Velmistr chce evidenci členů Rady v mapě číslo: { jmeno, hlasy }. Napiš třídu ChybaEvidence (dědí z Error) a pridej(evidence, clen) pro clen { id, jmeno, hlasy }. Vyhoď ChybaEvidence se zprávou „číslo“ (prázdné nebo už obsazené id), „jméno“ (prázdné) nebo „hlasy“ (není celé číslo od 1). Kontroluj v tomto pořadí a při chybě nic nepřidej. Platného člena ulož pod klíčem id jako { jmeno, hlasy }. Funkce zkus je hotová. Tento kód poslouží i v dalších dílech.",
         "The Grandmaster wants a register of Council members in a map id: { jmeno, hlasy }. Write the class ChybaEvidence (derived from Error) and pridej(evidence, member) for a member { id, jmeno, hlasy }. Throw ChybaEvidence with the message „číslo“ (empty or already used id), „jméno“ (empty) or „hlasy“ (not a whole number from 1). Check in that order and add nothing on error. Store a valid member under their id as { jmeno, hlasy }. zkus is done. This code serves the later works too."),
        entry="zkus",
        starter=code("""
            class ChybaEvidence extends Error {}

            function pridej(evidence, clen) {
            }
        """) + "\n" + ZKUS_CLENY,
        solution=CLENOVE + "\n" + ZKUS_CLENY,
        tests=[show([dva], {"prijati": ["a", "b"], "chyby": []}),
               show([[{"id": "a", "jmeno": "Eva", "hlasy": 2}, {"id": "a", "jmeno": "Jan", "hlasy": 1}, {"id": "c", "jmeno": "", "hlasy": 1}]],
                    {"prijati": ["a"], "chyby": ["číslo", "jméno"]}),
               hide([[]], {"prijati": [], "chyby": []}, "nikdo"),
               hide([[{"id": "x", "jmeno": "Lev", "hlasy": 0}, {"id": "y", "jmeno": "Bo", "hlasy": 1.5}, {"id": "", "jmeno": "", "hlasy": 0}]],
                    {"prijati": [], "chyby": ["hlasy", "hlasy", "číslo"]}, "špatné hodnoty"),
               hide([[{"id": "z", "jmeno": "Ivo", "hlasy": -1}, {"id": "z", "jmeno": "Ivo", "hlasy": 3}]], {"prijati": ["z"], "chyby": ["hlasy"]}, "oprava po chybě")],
        hints=[("Kontroly jdou za sebou a první selhání vyhodí chybu.", "The checks follow one another and the first failure throws."),
               ("Do mapy zapiš až po všech kontrolách, jinak se dostane dovnitř i chybný člen.", "Write into the map only after all checks, or a bad member gets in.")])

    js.write("r17_q02", "artisan", ("Dílo 2: hlasování", "Work 2: the voting"),
        ("Mistrová Vela přidává hlasování. Napiš hlasuj(evidence, navrhy, id, navrh, volba), kde volba je „pro“ nebo „proti“ a hlas má váhu podle člena. V mapě navrhy má každý návrh záznam { pro, proti, hlasovali }. První dvě hodnoty jsou součty vah hlasů, hlasovali je Set identifikátorů členů, kteří už hlasovali. Záznam založ až při prvním platném hlasu. Vyhoď ChybaEvidence se zprávou „neznámý člen“, „volba“ nebo „dvakrát“ (člen už o návrhu hlasoval), v tomto pořadí. Chybný hlas nic nezmění. Potom napiš vyhodnot(zaznam): „přijat“, když je váha pro ostře větší, jinak „zamítnut“. Funkce pridej a zkus jsou hotové.",
         "Artisan Vela adds voting. Write hlasuj(evidence, proposals, id, proposal, choice), where the choice is „pro“ or „proti“ and a vote weighs as the member says. Each proposal in navrhy has a record { pro, proti, hlasovali }. The first two fields hold the totals for and against. hlasovali is a Set of member IDs that have voted. Create a record on the first valid vote. Throw ChybaEvidence with „neznámý člen“, „volba“ or „dvakrát“ (the member already voted on the proposal), in that order. A bad vote changes nothing. Then write vyhodnot(record): „přijat“ when the weight for is strictly larger, otherwise „zamítnut“. pridej and zkus are done."),
        entry="zkus",
        starter=CLENOVE + code("""

            function hlasuj(evidence, navrhy, id, navrh, volba) {
            }

            function vyhodnot(zaznam) {
                return "";
            }
        """) + "\n" + ZKUS_HLASY,
        solution=CLENOVE + "\n" + HLASOVANI + code("""

            function vyhodnot(zaznam) {
                return zaznam.pro > zaznam.proti ? "přijat" : "zamítnut";
            }
        """) + "\n" + ZKUS_HLASY,
        tests=[show([dva, [["a", "most", "pro"], ["b", "most", "proti"]]], {"vysledky": {"most": "přijat"}, "chyby": []}),
               show([dva, [["b", "daň", "pro"], ["b", "daň", "pro"], ["x", "daň", "pro"]]], {"vysledky": {"daň": "přijat"}, "chyby": ["dvakrát", "neznámý člen"]}),
               hide([dva, []], {"vysledky": {}, "chyby": []}, "nikdo nehlasoval"),
               hide([[{"id": "a", "jmeno": "Eva", "hlasy": 1}, {"id": "b", "jmeno": "Ota", "hlasy": 1}], [["a", "sýpka", "pro"], ["b", "sýpka", "proti"]]],
                    {"vysledky": {"sýpka": "zamítnut"}, "chyby": []}, "remíza"),
               hide([dva, [["a", "brod", "možná"], ["a", "brod", "proti"], ["a", "věž", "pro"]]],
                    {"vysledky": {"brod": "zamítnut", "věž": "přijat"}, "chyby": ["volba"]})],
        hints=[("Záznam návrhu si pamatuje dvě váhy a kdo už hlasoval.", "A proposal record remembers two weights and who has voted."),
               ("Nejdřív projdi všechny důvody k odmítnutí, teprve potom záznam uprav.", "First go through every reason to refuse, only then change the record.")])

    velke = CLENOVE + "\n" + HLASOVANI
    js.program("r17_boss", "grandmaster", ("Mistrovské dílo: kniha Rady", "Masterwork: the Council ledger"),
        ("Spoj oba díly v program. Řádky vstupu jsou příkazy „clen id jméno hlasy“ a „hlas id návrh pro|proti“ až do konce vstupu (návrh je jedno slovo, jméno také). Chybu ohlas hned jako „Řádek N: zpráva“, jiný příkaz nebo špatný počet slov jako „Řádek N: příkaz“. Pak pro každý návrh v pořadí prvního platného hlasu vypiš „návrh: pro X, proti Y, přijat|zamítnut“ a nakonec „Nehlasovali: jména“ (členové bez jediného platného hlasu v pořadí přijetí, oddělení čárkou a mezerou) nebo „Nehlasovali: nikdo“.",
         "Join both works into a program. Input lines are the commands „clen id name votes“ and „hlas id proposal pro|proti“ until the input ends (proposal and name are single words). Report an error at once as „Řádek N: message“, any other command or wrong word count as „Řádek N: příkaz“. Then for each proposal in order of its first valid vote print „proposal: pro X, proti Y, přijat|zamítnut“ and finally „Nehlasovali: names“ (members without a single valid vote in the order of joining, separated by a comma and a space) or „Nehlasovali: nikdo“."),
        starter=velke + code("""

            const evidence = new Map();
            const navrhy = new Map();
            // Sem patří čtení příkazů a závěrečný přehled.
        """),
        solution=velke + code("""

            const evidence = new Map();
            const navrhy = new Map();

            function proved(slova) {
                if (slova[0] === "clen" && slova.length === 4) {
                    pridej(evidence, { id: slova[1], jmeno: slova[2], hlasy: Number(slova[3]) });
                } else if (slova[0] === "hlas" && slova.length === 4) {
                    hlasuj(evidence, navrhy, slova[1], slova[2], slova[3]);
                } else {
                    throw new ChybaEvidence("příkaz");
                }
            }

            let radek = readline();
            let cislo = 0;
            while (radek !== null) {
                cislo++;
                try {
                    proved(radek.split(" "));
                } catch (chyba) {
                    if (!(chyba instanceof ChybaEvidence)) {
                        throw chyba;
                    }
                    console.log(`Řádek ${cislo}: ${chyba.message}`);
                }
                radek = readline();
            }

            const hlasujici = new Set();
            for (const [navrh, { pro, proti, hlasovali }] of navrhy) {
                for (const id of hlasovali) {
                    hlasujici.add(id);
                }
                console.log(`${navrh}: pro ${pro}, proti ${proti}, ${pro > proti ? "přijat" : "zamítnut"}`);
            }
            const chybi = [...evidence].filter(([id]) => !hlasujici.has(id)).map(([, clen]) => clen.jmeno);
            console.log(`Nehlasovali: ${chybi.length === 0 ? "nikdo" : chybi.join(", ")}`);
        """),
        tests=[io("clen a Eva 2\nclen b Ota 1\nhlas a most pro\nhlas b most proti\n", "most: pro 2, proti 1, přijat\nNehlasovali: nikdo\n"),
               io("clen a Eva 1\nclen b Jan 1\nhlas z daň pro\nhlas a daň pro\nhlas a daň proti\n", "Řádek 3: neznámý člen\nŘádek 5: dvakrát\ndaň: pro 1, proti 0, přijat\nNehlasovali: Jan\n"),
               io("", "Nehlasovali: nikdo\n", False),
               io("clen a Eva nic\nclen a Eva 1\nzrus a\nhlas a brod možná\n", "Řádek 1: hlasy\nŘádek 3: příkaz\nŘádek 4: volba\nNehlasovali: Eva\n", False),
               io("clen a Ada 1\nclen b Bo 2\nclen c Cyril 3\nhlas a věž proti\nhlas b most pro\nhlas c věž pro\nclen b Dan 1\n",
                  "Řádek 7: číslo\nvěž: pro 3, proti 1, přijat\nmost: pro 2, proti 0, přijat\nNehlasovali: nikdo\n", False),
               io("clen a Eva 1\n\nclen b Ota 1 extra\nhlas a tma proti\n", "Řádek 2: příkaz\nŘádek 3: příkaz\ntma: pro 0, proti 1, zamítnut\nNehlasovali: nikdo\n", False)],
        statements=90,
        hints=[("Čtení, rozpoznání příkazu a závěrečný přehled jsou tři kroky. Každý si vyřeš zvlášť.", "Reading, recognising a command and the summary are three steps. Solve each on its own."),
               ("Obě hotové funkce hlásí chyby stejným druhem, stačí jediný catch. Kdo hlasoval, najdeš v záznamech návrhů.", "Both finished functions report errors with the same kind, so one catch is enough. Who voted is in the proposal records.")])

    # ---- malé úlohy polních úkolů

    js.field(17, ("Vrať jména členů, kteří mají víc než jeden hlas.", "Return the names of members with more than one vote."),
        entry="vyssi",
        starter="function vyssi(clenove) {\n    return clenove.filter((c) => c.hlasy >= 1).map((c) => c.jmeno);\n}\n",
        solution="function vyssi(clenove) {\n    return clenove.filter((c) => c.hlasy > 1).map((c) => c.jmeno);\n}\n",
        tests=[show([[{"jmeno": "a", "hlasy": 2}, {"jmeno": "b", "hlasy": 1}]], ["a"]), show([[{"jmeno": "c", "hlasy": 5}]], ["c"]), hide([[]], [])])
    js.field(17, ("Vrať celkovou váhu všech hlasů z mapy dvojic [id, hlasy].", "Return the total weight of all votes from the pairs [id, votes]."),
        entry="celkem",
        starter="function celkem(dvojice) {\n    return [...new Map(dvojice).values()].reduce((a, b) => a + b);\n}\n",
        solution="function celkem(dvojice) {\n    return [...new Map(dvojice).values()].reduce((a, b) => a + b, 0);\n}\n",
        tests=[show([[["a", 2], ["b", 3]]], 5), show([[["a", 1]]], 1), hide([[]], 0)])
    js.field(17, ("Vrať jména seřazená abecedně a vstup neměň.", "Return the names sorted alphabetically without changing the input."),
        entry="abeceda",
        starter="function abeceda(jmena) {\n    const s = jmena.sort();\n    return [jmena, s];\n}\n",
        solution="function abeceda(jmena) {\n    const s = [...jmena].sort();\n    return [jmena, s];\n}\n",
        tests=[show([["b", "a"]], [["b", "a"], ["a", "b"]]), show([["x"]], [["x"], ["x"]]), hide([["c", "a", "b"]], [["c", "a", "b"], ["a", "b", "c"]])])
    js.field(17, ("Vrať řádky „jméno: hlasy“ spojené čárkou a mezerou.", "Return the lines „name: votes“ joined by a comma and a space."),
        entry="vypis",
        starter="function vypis(clenove) {\n    return clenove.map((c) => `${c.jmeno}: ${c.hlasy}`).join();\n}\n",
        solution='function vypis(clenove) {\n    return clenove.map((c) => `${c.jmeno}: ${c.hlasy}`).join(", ");\n}\n',
        tests=[show([[{"jmeno": "a", "hlasy": 1}, {"jmeno": "b", "hlasy": 2}]], "a: 1, b: 2"), show([[{"jmeno": "c", "hlasy": 3}]], "c: 3"), hide([[]], "")])
    js.field(17, ("Ověř id: přijmi jen text delší než nula a vrať false pro ostatní.", "Validate an id: accept only a text longer than zero, false for anything else."),
        entry="platneId",
        starter='function platneId(id) {\n    return typeof id === "string";\n}\n',
        solution='function platneId(id) {\n    return typeof id === "string" && id.length > 0;\n}\n',
        tests=[show(["a7"], True), show([""], False), hide([5], False), hide(["0"], True)])
