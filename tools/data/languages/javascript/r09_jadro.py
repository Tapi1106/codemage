"""JavaScript, oblast 9: Jádro. throw, try, catch, finally a vlastní chyba."""
from kit import code, hide, rule, show


def fill(js):
    js.demo("r9_d1", "keeper", ("Ukázka: past a záchrana", "Demo: a trap and a rescue"),
        ("Strážce Jádra ti ukáže práci s chybami. Pomocí throw vyhodíš chybu. Do try vložíš kód, který může selhat, a v catch zachytíš chybu. Blok finally proběhne po úspěchu i po chybě. Spusť ukázku a zkus poslat jiné číslo.",
         "The Keeper of the Core shows how to handle errors. Use throw to raise an error, try around code that may fail, and catch to handle the error. The finally block runs whether the code succeeds or fails. Run the demo and try another number."),
        code("""
            function otevri(klic) {
                if (klic !== 7) {
                    throw new Error(`špatný klíč ${klic}`);
                }
                return "brána se otevírá";
            }

            for (const klic of [7, 3]) {
                try {
                    console.log(otevri(klic));
                } catch (chyba) {
                    console.log(chyba.message);
                } finally {
                    console.log("zámek se vrací");
                }
            }
        """))

    js.predict("r9_q01", "debugger", ("Předpověz: kde se běh přetrhne", "Predict: where the run breaks"),
        ("Po throw se zbytek bloku try přeskočí a běh skočí do catch. Za ním se pokračuje normálně. Co se vypíše?",
         "After throw the rest of the try block is skipped and execution jumps to catch. After that it carries on normally. What gets printed?"),
        code("""
            function otevri(heslo) {
                if (heslo === "") {
                    throw new Error("prázdné heslo");
                }
                return "otevřeno";
            }

            try {
                console.log(otevri("zlatý"));
                console.log(otevri(""));
                console.log("dál");
            } catch (chyba) {
                console.log(chyba.message);
            }
            console.log("konec");
        """), "otevřeno\nprázdné heslo\nkonec",
        hints=[("Proběhne řádek s dál?", "Does the line printing dál run?"),
               ("Chyba opustí blok try hned v místě, kde vznikla.", "An error leaves the try block right where it happened.")])

    js.write("r9_q02", "chronicler", ("Napiš: rozbitý zápis", "Write: a broken record"),
        ("Kronikář čte zápisy ve formátu JSON. JSON.parse(text) načte z textu hodnotu a při porušeném zápisu vyhodí chybu. Vrať vlastnost rok. Když se zápis nedá přečíst nebo rok chybí, vrať -1. Rok 0 platí.",
         "The chronicler reads records in JSON format. JSON.parse(text) reads a value from the string and throws on invalid JSON. Return the property rok (year). Return -1 if the record cannot be read or the year is missing. Zero is a valid year."),
        entry="rokZapisu",
        starter=code("""
            function rokZapisu(text) {
                return -1;
            }
        """),
        solution=code("""
            function rokZapisu(text) {
                try {
                    return JSON.parse(text)?.rok ?? -1;
                } catch (chyba) {
                    return -1;
                }
            }
        """),
        tests=[show(['{"rok":1204}'], 1204), show(["{rok: 1}"], -1), hide([""], -1, "prázdný zápis"), hide(['{"rok":0}'], 0, "rok nula"), hide(["{"], -1, "useknutý zápis"), hide(["{}"], -1, "chybí rok"), hide(["null"], -1, "chybí záznam")],
        hints=[("Čtení, které může selhat, dej do bloku try.", "Put the reading that may fail inside a try block."),
               ("V catch rozhodneš, co vrátit místo výsledku.", "In catch you decide what to return instead of the result.")])

    js.write("r9_q03", "sentinel", ("Napiš: obsazení stanoviště", "Write: manning a post"),
        ("Hlídka obsazuje stanoviště. Bez lidí vyhodí Error s textem prázdné stanoviště, s více než čtyřmi Error s textem přecpané stanoviště. Jinak vrátí text jako brána: 3.",
         "The sentinel mans a post. With nobody it throws an Error with the text prázdné stanoviště, with more than four an Error with the text přecpané stanoviště. Otherwise it returns text like brána: 3."),
        entry="zkus",
        starter=code("""
            function obsad(misto, straze) {
                return "";
            }

            function zkus(misto, straze) {
                try {
                    return obsad(misto, straze);
                } catch (chyba) {
                    return `chyba: ${chyba.message}`;
                }
            }
        """),
        solution=code("""
            function obsad(misto, straze) {
                if (straze < 1) {
                    throw new Error("prázdné stanoviště");
                }
                if (straze > 4) {
                    throw new Error("přecpané stanoviště");
                }
                return `${misto}: ${straze}`;
            }

            function zkus(misto, straze) {
                try {
                    return obsad(misto, straze);
                } catch (chyba) {
                    return `chyba: ${chyba.message}`;
                }
            }
        """),
        tests=[show(["brána", 3], "brána: 3"), show(["věž", 0], "chyba: prázdné stanoviště"), hide(["most", 4], "most: 4", "přesně čtyři"), hide(["most", 5], "chyba: přecpané stanoviště", "o jednoho víc"), hide(["val", 1], "val: 1")],
        hints=[("Funkce obsad neřeší, co s chybou. Jen ji vyhodí.", "The function obsad does not deal with the error. It only throws it."),
               ("throw new Error(\"text\") ukončí funkci stejně jako return, ale cestou chyby.", "throw new Error(\"text\") ends the function like return, but along the error path.")])

    js.fix("r9_q04", "pilgrim", ("Oprav: chyba bez jména", "Fix: an error with no name"),
        ("Poutnice dostává u brány hlášení z chyby, jenže místo něj vidí undefined. Podívej se, co funkce vlastně vyhazuje.",
         "The pilgrim reads the error message at the gate but sees undefined instead. Look at what the function actually throws."),
        entry="brana",
        starter=code("""
            function propust(jmeno) {
                if (jmeno === "") {
                    throw "bezejmenný poutník";
                }
                return `vstup ${jmeno}`;
            }

            function brana(jmeno) {
                try {
                    return propust(jmeno);
                } catch (chyba) {
                    return `stop: ${chyba.message}`;
                }
            }
        """),
        solution=code("""
            function propust(jmeno) {
                if (jmeno === "") {
                    throw new Error("bezejmenný poutník");
                }
                return `vstup ${jmeno}`;
            }

            function brana(jmeno) {
                try {
                    return propust(jmeno);
                } catch (chyba) {
                    return `stop: ${chyba.message}`;
                }
            }
        """),
        tests=[show([""], "stop: bezejmenný poutník"), show(["Vela"], "vstup Vela"), hide(["Orm"], "vstup Orm")],
        hints=[("Co má mít ta vyhozená věc, aby se dala číst její message?", "What does the thrown thing need so its message can be read?"),
               ("Obyčejný text nemá vlastnost message. Vyhazuj Error.", "A plain text has no message property. Throw an Error.")])

    js.fix("r9_q05", "keeper", ("Oprav: jeden špatný nezničí vše", "Fix: one bad entry must not ruin all"),
        ("Strážce Jádra sčítá zápisy. Zápis, který není číslo, se má jen přeskočit. Teď ale první špatný zápis ukončí celé sčítání. Přesuň try na správné místo.",
         "The keeper adds up the records. A record that is not a number should just be skipped. Right now the first bad one ends the whole count. Move try to the right place."),
        entry="soucetZapisu",
        starter=code("""
            function preved(zapis) {
                const cislo = Number(zapis);
                if (Number.isNaN(cislo)) {
                    throw new Error("to není číslo");
                }
                return cislo;
            }

            function soucetZapisu(zapisy) {
                let soucet = 0;
                try {
                    for (const zapis of zapisy) {
                        soucet += preved(zapis);
                    }
                } catch (chyba) {
                    soucet += 0;
                }
                return soucet;
            }
        """),
        solution=code("""
            function preved(zapis) {
                const cislo = Number(zapis);
                if (Number.isNaN(cislo)) {
                    throw new Error("to není číslo");
                }
                return cislo;
            }

            function soucetZapisu(zapisy) {
                let soucet = 0;
                for (const zapis of zapisy) {
                    try {
                        soucet += preved(zapis);
                    } catch (chyba) {
                        soucet += 0;
                    }
                }
                return soucet;
            }
        """),
        tests=[show([["3", "x", "4"]], 7), show([["1", "2"]], 3), hide([["x", "y", "5"]], 5, "špatné na začátku"), hide([[]], 0, "žádné zápisy"), hide([["x"]], 0)],
        hints=[("Kam skočí běh po chybě, když try obaluje celý cyklus?", "Where does execution go after an error if try surrounds the whole loop?"),
               ("Chyť chybu u jednoho zápisu, ať cyklus může pokračovat dál.", "Catch the error for a single record so the loop can carry on.")])

    js.predict("r9_q06", "pilgrim", ("Předpověz: svíčka poutnice", "Predict: the pilgrim's candle"),
        ("finally proběhne vždy, i po return. Co se vypíše?",
         "finally runs every time, even after return. What gets printed?"),
        code("""
            function projdi(krok) {
                try {
                    if (krok < 0) {
                        throw new Error("zpět");
                    }
                    return "dál";
                } catch (chyba) {
                    return chyba.message;
                } finally {
                    console.log("svíčka zhasla");
                }
            }

            console.log(projdi(1));
            console.log(projdi(-1));
        """), "svíčka zhasla\ndál\nsvíčka zhasla\nzpět",
        hints=[("finally běží dřív, než se vrácená hodnota dostane ven.", "finally runs before the returned value gets out."),
               ("U obou volání se hláška o svíčce objeví jako první.", "In both calls the candle message comes first.")])

    js.write("r9_q07", "debugger", ("Napiš: chyba runy", "Write: a rune error"),
        ("Ladička chce vlastní druh chyby. Runa \"x\" je vadná: funkce over(runa) pro ni vyhodí ChybaRuny, pro jinou runu neudělá nic. ChybaRuny je potomek Error, má name \"ChybaRuny\", zprávu „vadná runa x“ a runu si uloží do vlastnosti runa. Funkci zkontroluj neměň.",
         "The debugger wants an error of her own. The rune \"x\" is faulty: the function over(runa) throws ChybaRuny for it and does nothing for any other rune. ChybaRuny is a child of Error, its name is \"ChybaRuny\", its message is “vadná runa x” (faulty rune x) and it keeps the rune in the property runa. Do not change zkontroluj."),
        entry="zkontroluj",
        starter=code("""
            function over(runa) {
            }

            function zkontroluj(runa) {
                try {
                    over(runa);
                    return "v pořádku";
                } catch (chyba) {
                    return `${chyba.name}: ${chyba.message} (${chyba.runa})`;
                }
            }
        """),
        solution=code("""
            class ChybaRuny extends Error {
                constructor(runa) {
                    super(`vadná runa ${runa}`);
                    this.name = "ChybaRuny";
                    this.runa = runa;
                }
            }

            function over(runa) {
                if (runa === "x") {
                    throw new ChybaRuny(runa);
                }
            }

            function zkontroluj(runa) {
                try {
                    over(runa);
                    return "v pořádku";
                } catch (chyba) {
                    return `${chyba.name}: ${chyba.message} (${chyba.runa})`;
                }
            }
        """),
        tests=[show(["x"], "ChybaRuny: vadná runa x (x)"), show(["a"], "v pořádku"), hide([""], "v pořádku", "prázdná runa"), hide(["X"], "v pořádku", "velké X")],
        uses=[rule(r"class\s+ChybaRuny\s+extends\s+Error", "Vytvoř třídu ChybaRuny jako potomka Error.", "Make the class ChybaRuny a child of Error.")],
        hints=[("Potomek Error nejdřív zavolá konstruktor předka se zprávou: super(…).", "A child of Error first calls its parent's constructor with the message: super(…)."),
               ("Potom nastav this.name a this.runa. Chybu pak vyhoď slovem throw.", "Then set this.name and this.runa. Raise the error with throw.")])

    js.modify("r9_q08", "sentinel", ("Uprav: obřad, který vždy skončí", "Modify: a rite that always ends"),
        ("Obřad zapisuje kroky do deníku a krok past vyhodí chybu. Uprav funkci, ať po pasti zapíše poplach, zbytek kroků přeskočí a v bloku finally vždy zapíše zavřeno.",
         "The rite writes its steps into a log and the step past raises an error. Change the function so that after a trap it logs poplach, skips the rest and always logs zavřeno in a finally block."),
        entry="obrad",
        starter=code("""
            function obrad(kroky) {
                const denik = ["otevřeno"];
                for (const krok of kroky) {
                    if (krok === "past") {
                        throw new Error("past");
                    }
                    denik.push(krok);
                }
                denik.push("zavřeno");
                return denik;
            }
        """),
        solution=code("""
            function obrad(kroky) {
                const denik = ["otevřeno"];
                try {
                    for (const krok of kroky) {
                        if (krok === "past") {
                            throw new Error("past");
                        }
                        denik.push(krok);
                    }
                } catch (chyba) {
                    denik.push("poplach");
                } finally {
                    denik.push("zavřeno");
                }
                return denik;
            }
        """),
        uses=[{"pattern": r"\bfinally\b", "text_cs": "Na zavření použij finally.", "text_en": "Use finally for closing."}],
        tests=[show([["a", "b"]], ["otevřeno", "a", "b", "zavřeno"]), show([["a", "past", "b"]], ["otevřeno", "a", "poplach", "zavřeno"]), hide([[]], ["otevřeno", "zavřeno"], "žádný krok"), hide([["past"]], ["otevřeno", "poplach", "zavřeno"])],
        hints=[("Kde má být try, aby ostatní kroky po pasti už neproběhly?", "Where should try be so the steps after a trap don't run?"),
               ("To, co musí proběhnout vždy, patří do finally.", "What must happen every time belongs in finally.")])

    js.fix("r9_q09", "chronicler", ("Oprav: chyba, která se ztratila", "Fix: the error that vanished"),
        ("Kronikář chytá jen chybu rozmazané stránky. Cizí chyba se má dál šířit, funkce ji ale spolkne a vrátí undefined. Doplň, co chybí.",
         "The chronicler only catches the smudged-page error. A different error should keep travelling, but the function swallows it and returns undefined. Add what is missing."),
        entry="zapis",
        starter=code("""
            class ChybaStranky extends Error {}

            function precti(stranka) {
                if (stranka.rozmazana) {
                    throw new ChybaStranky("nečitelné");
                }
                return stranka.text.toUpperCase();
            }

            function opatrne(stranka) {
                try {
                    return precti(stranka);
                } catch (chyba) {
                    if (chyba instanceof ChybaStranky) {
                        return "-";
                    }
                }
            }

            function zapis(stranka) {
                try {
                    return opatrne(stranka);
                } catch (chyba) {
                    return `jiná chyba: ${chyba.name}`;
                }
            }
        """),
        solution=code("""
            class ChybaStranky extends Error {}

            function precti(stranka) {
                if (stranka.rozmazana) {
                    throw new ChybaStranky("nečitelné");
                }
                return stranka.text.toUpperCase();
            }

            function opatrne(stranka) {
                try {
                    return precti(stranka);
                } catch (chyba) {
                    if (chyba instanceof ChybaStranky) {
                        return "-";
                    }
                    throw chyba;
                }
            }

            function zapis(stranka) {
                try {
                    return opatrne(stranka);
                } catch (chyba) {
                    return `jiná chyba: ${chyba.name}`;
                }
            }
        """),
        tests=[show([{"text": "amen"}], "AMEN"), show([{"rozmazana": True}], "-"), hide([{}], "jiná chyba: TypeError", "stránka bez textu"), hide([None], "jiná chyba: TypeError", "žádná stránka")],
        hints=[("Co funkce vrátí, když chyba není ChybaStranky?", "What does the function return when the error is not a ChybaStranky?"),
               ("Chybu, se kterou neumíš nic dělat, pošli dál.", "Pass on an error you cannot handle.")])

    js.write("r9_q10", "sentinel", ("Napiš: průměr hlídek", "Write: the average watch"),
        ("Hlídka počítá průměr minut z obchůzek. Prázdné pole má vyhodit Error s textem žádná měření, záporné číslo Error s textem záporný čas. Jinak vrať průměr.",
         "The sentinel averages the minutes of the rounds. An empty array must throw an Error with the text žádná měření, a negative number an Error with záporný čas. Otherwise return the average."),
        entry="zkus",
        starter=code("""
            function prumer(mereni) {
                return 0;
            }

            function zkus(mereni) {
                try {
                    return prumer(mereni);
                } catch (chyba) {
                    return chyba.message;
                }
            }
        """),
        solution=code("""
            function prumer(mereni) {
                if (mereni.length === 0) {
                    throw new Error("žádná měření");
                }
                let soucet = 0;
                for (const minuty of mereni) {
                    if (minuty < 0) {
                        throw new Error("záporný čas");
                    }
                    soucet += minuty;
                }
                return soucet / mereni.length;
            }

            function zkus(mereni) {
                try {
                    return prumer(mereni);
                } catch (chyba) {
                    return chyba.message;
                }
            }
        """),
        tests=[show([[10, 20, 30]], 20), show([[]], "žádná měření"), hide([[5, -1]], "záporný čas", "záporná hodnota"), hide([[0]], 0, "nula minut"), hide([[1, 2]], 1.5)],
        hints=[("Nejdřív zkontroluj vstupy, které nedávají smysl, a teprve pak počítej.", "Check the inputs that make no sense first, only then compute."),
               ("Obě chyby se vyhazují stejně, jen se liší text zprávy.", "Both errors are thrown the same way, only the message differs.")])

    js.hack("r9_q11", "keeper", ("Cvičný hack: poslední slovo", "Practice hack: the last word"),
        ("Past chce vrátit sílu patnáct. Ve finally čeká return, který se ale zatím nikdy neprovede. Změň jen řádek s [EDIT], ať past vrátí nulu.",
         "The trap wants to return a power of fifteen. A return waits in finally but never runs yet. Change only the [EDIT] line so the trap returns zero."),
        "past",
        code("""
            function sila() {
                try {
                    return 15;
                } finally {
                    if (false) return 0;   // [EDIT]
                }
            }

            function past(t, strazce) {
                return { hit: true, damage: sila(), element: Element.ARCANE, target: t };
            }
        """),
        code("""
            function sila() {
                try {
                    return 15;
                } finally {
                    if (true) return 0;   // [EDIT]
                }
            }

            function past(t, strazce) {
                return { hit: true, damage: sila(), element: Element.ARCANE, target: t };
            }
        """), points=1,
        hints=[("Co se stane, když i blok finally obsahuje return?", "What happens if the finally block has a return too?"),
               ("return ve finally přebije return z try.", "A return in finally overrides the return from try.")])

    # ---- malé úlohy polních úkolů

    js.field(9, ("Když dělíš nulou, vrať 0, jinak podíl.", "When dividing by zero return 0, otherwise the quotient."),
        entry="deli",
        starter="function deli(a, b) {\n    try {\n        return a / b;\n    } catch (chyba) {\n        return 0;\n    }\n}\n",
        solution="function deli(a, b) {\n    try {\n        if (b === 0) {\n            throw new Error(\"nula\");\n        }\n        return a / b;\n    } catch (chyba) {\n        return 0;\n    }\n}\n",
        tests=[show([8, 2], 4), show([1, 0], 0), hide([0, 0], 0)])
    js.field(9, ("Vrať zprávu z chyby, ne celý objekt.", "Return the message of the error, not the whole object."),
        entry="hlaseni",
        starter='function hlaseni(text) {\n    try {\n        throw new Error(text);\n    } catch (chyba) {\n        return chyba.name;\n    }\n}\n',
        solution='function hlaseni(text) {\n    try {\n        throw new Error(text);\n    } catch (chyba) {\n        return chyba.message;\n    }\n}\n',
        tests=[show(["most"], "most"), show(["voda"], "voda"), hide([""], "")])
    js.field(9, ("Záporná hodnota má vyhodit chybu, jinak vrať hodnotu.", "A negative value must raise an error, otherwise return the value."),
        entry="kontrola",
        starter="function kontrola(x) {\n    try {\n        if (x < 0) {\n            return new Error(\"záporné\");\n        }\n        return x;\n    } catch (chyba) {\n        return -1;\n    }\n}\n",
        solution="function kontrola(x) {\n    try {\n        if (x < 0) {\n            throw new Error(\"záporné\");\n        }\n        return x;\n    } catch (chyba) {\n        return -1;\n    }\n}\n",
        tests=[show([5], 5), show([-2], -1), hide([0], 0)])
    js.field(9, ("Počítadlo pokusů se zvýší i po chybě.", "The attempt counter must rise even after an error."),
        entry="pokus",
        starter="function pokus(selze) {\n    let pocet = 0;\n    try {\n        if (selze) {\n            throw new Error(\"x\");\n        }\n        pocet++;\n    } catch (chyba) {\n    }\n    return pocet;\n}\n",
        solution="function pokus(selze) {\n    let pocet = 0;\n    try {\n        if (selze) {\n            throw new Error(\"x\");\n        }\n    } catch (chyba) {\n    } finally {\n        pocet++;\n    }\n    return pocet;\n}\n",
        tests=[show([True], 1), show([False], 1), hide([True], 1)])
    js.field(9, ("Převeď text na číslo, a když to nejde, vrať 0.", "Turn the text into a number, return 0 if it cannot be done."),
        entry="cislo",
        starter="function cislo(text) {\n    return Number(text);\n}\n",
        solution="function cislo(text) {\n    const n = Number(text);\n    return Number.isNaN(n) ? 0 : n;\n}\n",
        tests=[show(["12"], 12), show(["abc"], 0), hide([""], 0)])
    js.field(9, ("Chybějící klíč má vyhodit chybu a funkce vrátí text chybí.", "A missing key must raise an error and the function returns chybí."),
        entry="najdi",
        starter='function najdi(sklad, klic) {\n    try {\n        return sklad[klic];\n    } catch (chyba) {\n        return "chybí";\n    }\n}\n',
        solution='function najdi(sklad, klic) {\n    try {\n        if (sklad[klic] === undefined) {\n            throw new Error("není");\n        }\n        return sklad[klic];\n    } catch (chyba) {\n        return "chybí";\n    }\n}\n',
        tests=[show([{"sůl": 3}, "sůl"], 3), show([{}, "sůl"], "chybí"), hide([{"sůl": 0}, "sůl"], 0)])
