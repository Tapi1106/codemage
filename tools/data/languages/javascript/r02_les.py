"""JavaScript, oblast 2: Les Podmínek. if, ===, pravdivost, &&, ||, ?: a switch."""
from kit import code, hide, show


def fill(js):
    js.demo("r2_d1", "ranger", ("Ukázka: kouzlo, které se rozhodne", "Demo: a spell that decides"),
        ("Vela ti ukáže if, else if a else. Znak === se ptá, jestli jsou dvě hodnoty stejné. Spusť ukázku, pak změň počet stop a spusť znovu.",
         "Vela shows you if, else if and else. The === sign asks whether two values are the same. Run the demo, then change the number of tracks and run it again."),
        code("""
            const stopy = 2;

            if (stopy === 0) {
                console.log("V lese je klid.");
            } else if (stopy < 4) {
                console.log("Byla tu srna.");
            } else {
                console.log("Tudy prošlo celé stádo.");
            }
        """))

    js.predict("r2_q01", "hermit", ("Předpověz: zahrádka u chýše", "Predict: the garden by the hut"),
        ("Poustevník změří srážky v kbelíku a stejný údaj zapíše do deníku jako text. Při porovnání čísla s textem operátor == zkusí text převést na číslo. Operátor === žádný převod nedělá. Co se vypíše?",
         "The hermit has the rainfall from a bucket and the same figure written as text in his journal. === compares the kind of value too, == first turns the text into a number. What gets printed?"),
        code("""
            const srazky = 4;
            const vDeniku = "4";

            if (srazky > 5) {
                console.log("nezalévej");
            } else {
                console.log("zalij");
            }
            console.log(srazky === vDeniku);
            console.log(srazky == vDeniku);
        """), "zalij\nfalse\ntrue",
        hints=[("Nejdřív porovnej čtyřku s pětkou, potom se podívej, co je číslo a co text.", "First compare four with five, then look at what is a number and what is text."),
               ("Číslo a text nejsou pro === nikdy stejné, i když vypadají stejně.", "A number and a text are never equal for ===, even if they look alike.")])

    js.blanks("r2_q02", "scout", ("Doplň: signální ohně", "Fill in: the signal fires"),
        ("Zvěd hlásí nebezpečí. Vidí-li dým i oheň, vrátí 2. Vidí-li aspoň jedno z toho, vrátí 1. Jinak 0. Doplň dva operátory: jeden pro obojí, druhý pro aspoň jedno.",
         "The scout reports danger. If he sees both smoke and fire, he returns 2. If he sees at least one of them, he returns 1. Otherwise 0. Fill in two operators: one for both, one for at least one."),
        entry="signal",
        starter=code("""
            function signal(dym, ohen) {
                if (dym ____ ohen) {
                    return 2;
                }
                if (dym ____ ohen) {
                    return 1;
                }
                return 0;
            }
        """),
        solution=code("""
            function signal(dym, ohen) {
                if (dym && ohen) {
                    return 2;
                }
                if (dym || ohen) {
                    return 1;
                }
                return 0;
            }
        """),
        tests=[show([True, True], 2), show([True, False], 1), hide([False, True], 1, "jen oheň"), hide([False, False], 0, "klid")],
        hints=[("Kdy stačí jedna věc a kdy musí platit obě?", "When is one thing enough, and when must both hold?"),
               ("&& platí jen s oběma, || stačí jedna.", "&& needs both, || needs just one.")])

    js.write("r2_q03", "herbalist", ("Jak staré jsou byliny", "How old the herbs are"),
        ("Bylinkářka roztřídí svazek podle počtu dní od sběru: 0 dní je čerstvá, do 3 dní dobrá, do 7 dní suchá, starší k vyhození. Vrať právě jedno z těchto slov.",
         "The herbalist sorts a bundle by the days since picking: 0 days is fresh (čerstvá), up to 3 days good (dobrá), up to 7 days dry (suchá), older goes to waste (k vyhození). Return exactly one of these words."),
        entry="stavBylin",
        starter=code("""
            function stavBylin(dny) {
                return "";
            }
        """),
        solution=code("""
            function stavBylin(dny) {
                if (dny === 0) {
                    return "čerstvá";
                } else if (dny <= 3) {
                    return "dobrá";
                } else if (dny <= 7) {
                    return "suchá";
                }
                return "k vyhození";
            }
        """),
        tests=[show([0], "čerstvá"), show([2], "dobrá"), show([10], "k vyhození"), hide([3], "dobrá", "poslední dobrý den"), hide([7], "suchá", "poslední suchý den"), hide([8], "k vyhození")],
        hints=[("Ověřuj od nejmladší po nejstarší, každá větev už vyřadí ty před ní.", "Check from youngest to oldest, each branch rules out the ones before."),
               ("Na hranicích rozhoduje, jestli píšeš <, nebo <=.", "At the boundaries it matters whether you write < or <=.")],
        scene=("Bylinkářka položí svazek na poličku s nápisem {result}.", "The herbalist puts the bundle on the shelf marked {result}.",
               "Bylinkářka svazek očichá a štítek {result} strhne.", "The herbalist sniffs the bundle and tears off the {result} label."),
        similar=(("Velikost ryby", "The size of a fish"), 'function ryba(cm) {\n    if (cm < 10) {\n        return "malá";\n    } else if (cm <= 30) {\n        return "střední";\n    }\n    return "velká";\n}',
                 ("Větve se zkoušejí shora a každá vrací hned.", "The branches are tried from the top and each returns at once.")))

    js.modify("r2_q04", "ranger", ("Uprav: co se smí lovit", "Modify: what may be hunted"),
        ("Velina funkce pouští jen lov kanců. Uprav ji: smí se i jelen, ale jen když není říje. Jiná zvěř se nelovit nesmí vůbec.",
         "Vela's function only allows boar hunting. Change it: deer may be hunted too, but only outside the rut. No other game may be hunted at all."),
        entry="smiLovit",
        starter=code("""
            function smiLovit(zvire, rije) {
                return zvire === "kanec";
            }
        """),
        solution=code("""
            function smiLovit(zvire, rije) {
                return zvire === "kanec" || (zvire === "jelen" && !rije);
            }
        """),
        tests=[show(["kanec", True], True), show(["jelen", False], True), show(["jelen", True], False), hide(["srnka", False], False, "cizí zvěř"), hide(["kanec", False], True)],
        hints=[("Kanec projde sám o sobě, jelen potřebuje dvě podmínky naráz.", "A boar passes on its own, a deer needs two conditions at once."),
               ("! otočí pravda a nepravda. Závorky drží dvě podmínky pohromadě.", "! flips true and false. Parentheses keep two conditions together.")],
        similar=(("Vstup do lomu", "Entering the quarry"), 'function smi(kdo, prsi) {\n    return kdo === "kameník" || (kdo === "posel" && !prsi);\n}',
                 ("Jedna možnost projde vždy, druhá jen za podmínky.", "One case always passes, the other only under a condition.")))

    js.write("r2_q09", "scout", ("Napiš: noční hlídka", "Write: the night watch"),
        ("Zvěd hlásí podle toho, co vidí. Nikdo = klid. V noci bez ohně je to plíživý nepřítel: poplach. Víc než deset lidí: poplach. Jinak pozor. Argumenty jsou počet lidí, zda mají oheň a zda je noc.",
         "The scout reports what he sees. Nobody means klid. At night without fire it is a sneaking enemy: poplach. More than ten people: poplach. Otherwise pozor. The arguments are the number of people, whether they have a fire and whether it is night."),
        entry="hlaseni",
        starter=code("""
            function hlaseni(lidi, ohen, noc) {
                return "";
            }
        """),
        solution=code("""
            function hlaseni(lidi, ohen, noc) {
                if (lidi === 0) {
                    return "klid";
                }
                if ((noc && !ohen) || lidi > 10) {
                    return "poplach";
                }
                return "pozor";
            }
        """),
        tests=[show([0, False, True], "klid"), show([3, False, True], "poplach"), show([3, True, True], "pozor"), hide([11, True, False], "poplach", "velká tlupa"), hide([10, False, False], "pozor", "přesně deset, ve dne"), hide([0, True, False], "klid", "nikdo, jen oheň")],
        hints=[("Nejdřív vyřeš prázdný les, ten rozhoduje před vším ostatním.", "Settle the empty forest first, it comes before everything else."),
               ("Dvě cesty k poplachu jde spojit || a jednu z nich si dát do závorek.", "The two roads to poplach can be joined with || with one of them in parentheses.")],
        scene=("Zvěd spočítá siluety, je jich {0}, a píše: {result}.", "The scout counts {0} figures and writes: {result}.",
               "Zvěd napíše {result} a velitel kroutí hlavou.", "The scout writes {result} and the captain shakes his head."),
        similar=(("Stráž u studny", "A guard at the well"), 'function hlidej(lidi, noc) {\n    if (lidi === 0) {\n        return "nikdo";\n    }\n    return noc || lidi > 5 ? "vzbudit" : "sledovat";\n}',
                 ("Nejdřív prázdný případ, potom spojené podmínky.", "The empty case first, then the combined conditions.")))

    js.demo("r2_s1", "herbalist", ("Ukázka: switch", "Demo: switch"),
        ("switch skočí na case se stejnou hodnotou a pokračuje, dokud nenarazí na break. Spusť ukázku. Pak smaž první break a spusť znovu.",
         "switch jumps to the case with the same value and carries on until it meets a break. Run the demo. Then delete the first break and run it again."),
        code("""
            const bylina = "máta";

            switch (bylina) {
                case "máta":
                    console.log("na čaj");
                    break;
                case "kopřiva":
                    console.log("do polévky");
                    break;
                default:
                    console.log("tu neznám");
            }
        """))

    js.predict("r2_s2", "ranger", ("Předpověz: určování otisků", "Predict: reading the prints"),
        ("Vela určuje zvěř podle otisku. Dívej se, kde chybí break. Co se vypíše?",
         "Vela identifies animals by their prints. Look for the missing break. What gets printed?"),
        code("""
            function urci(otisk) {
                switch (otisk) {
                    case "tlapa":
                        console.log("vlk");
                    case "dráp":
                        console.log("šelma");
                        break;
                    case "kopyto":
                        console.log("jelen");
                        break;
                    default:
                        console.log("neznámá stopa");
                }
            }

            urci("tlapa");
            urci("kopyto");
            urci("pero");
        """), "vlk\nšelma\njelen\nneznámá stopa",
        hints=[("U prvního volání nepřestávej číst u prvního case.", "For the first call, don't stop reading at the first case."),
               ("Bez break se pokračuje do dalšího case, ať se shoduje nebo ne.", "Without a break execution falls into the next case whether it matches or not.")])

    js.parsons("r2_q05", "woodcutter", ("Seřaď: cena dřeva", "Put in order: the price of wood"),
        ("Dřevorubec prodává polena: dubová za 8 grošů, smrková za 3, ostatní za 1. Sestav funkci se switch. Dva řádky jsou falešné.",
         "The woodcutter sells logs: oak (dub) for 8 groats, spruce (smrk) for 3, anything else for 1. Build the switch function. Two lines are fakes."),
        entry="cenaDreva",
        lines=["function cenaDreva(druh) {", "    switch (druh) {", '        case "dub":', "            return 8;",
               '        case "smrk":', "            return 3;", "        default:", "            return 1;", "    }", "}"],
        distractors=["        case dub:", '        if druh === "smrk"'],
        tests=[show(["dub"], 8), show(["smrk"], 3), hide(["bříza"], 1, "jiné dřevo"), hide([""], 1, "prázdný název")],
        hints=[("Za case stojí hodnota a text patří do uvozovek.", "A case is followed by a value, and text goes in quotes."),
               ("return ukončí funkci, takže break tu už není potřeba.", "return leaves the function, so no break is needed here.")])

    js.fix("r2_q06", "hermit", ("Oprav: snídaně podle dne", "Fix: breakfast by the day"),
        ("Poustevník v pátek drží půst a v pondělí jí kaši. Jeho funkce ale i v pondělí ohlásí půst. Najdi, co tam chybí.",
         "The hermit fasts on Friday and eats porridge on Monday. His function announces a fast on Monday too. Find what is missing."),
        entry="snidane",
        starter=code("""
            function snidane(den) {
                let jidlo = "";
                switch (den) {
                    case "pondělí":
                        jidlo = "kaše";
                    case "pátek":
                        jidlo = "půst";
                        break;
                    default:
                        jidlo = "chléb";
                }
                return jidlo;
            }
        """),
        solution=code("""
            function snidane(den) {
                let jidlo = "";
                switch (den) {
                    case "pondělí":
                        jidlo = "kaše";
                        break;
                    case "pátek":
                        jidlo = "půst";
                        break;
                    default:
                        jidlo = "chléb";
                }
                return jidlo;
            }
        """),
        tests=[show(["pondělí"], "kaše"), show(["pátek"], "půst"), hide(["středa"], "chléb", "jiný den")],
        hints=[("Co se stane po řádku s kaší?", "What happens after the porridge line?"),
               ("Bez break pokračuje switch do dalšího case.", "Without break, switch carries on into the next case.")],
        scene=("V {0} dostane poustevník na stůl: {result}.", "On {0} the hermit finds on the table: {result}.",
               "Poustevník mračí obočí nad talířem s nápisem {result}.", "The hermit frowns at a plate labelled {result}."))

    js.fix("r2_q07", "woodcutter", ("Oprav: suché, nebo mokré dřevo", "Fix: dry or wet wood"),
        ("Dřevorubec nakládá jen suché polínko. Jeho funkce ale naloží i mokré. Najdi chybu v podmínce.",
         "The woodcutter only loads a dry log. His function loads wet ones too. Find the mistake in the condition."),
        entry="odvoz",
        starter=code("""
            function odvoz(stav) {
                if (stav = "suché") {
                    return "naložit";
                }
                return "nechat";
            }
        """),
        solution=code("""
            function odvoz(stav) {
                if (stav === "suché") {
                    return "naložit";
                }
                return "nechat";
            }
        """),
        tests=[show(["suché"], "naložit"), show(["mokré"], "nechat"), hide([""], "nechat", "neznámý stav"), hide(["ztrouchnivělé"], "nechat")],
        hints=[("Kolik rovnítek má porovnání?", "How many equals signs does a comparison need?"),
               ("Jedno = přiřazuje a podmínka pak posoudí přiřazenou hodnotu. Porovnává ===.", "A single = assigns and the condition then judges the assigned value. === compares.")])

    js.predict("r2_q08", "herbalist", ("Předpověz: prázdno a nic", "Predict: empty and nothing"),
        ("JavaScript bere 0 a prázdný text jako nepravdu, každý jiný text jako pravdu, i \"0\". Operátor || vrátí hodnotu vlevo, pokud je pravdivá. Jinak vrátí hodnotu vpravo. Co se vypíše?",
         "JavaScript treats 0 and an empty text as false and any other text as true, even \"0\". The || operator returns the left value if it is truthy and the right value otherwise. What gets printed?"),
        code("""
            const kapky = 0;
            const jmeno = "";
            const rada = "0";

            if (kapky) {
                console.log("lahvička plná");
            } else {
                console.log("lahvička prázdná");
            }
            console.log(jmeno || "bez jména");
            if (rada) {
                console.log("rada platí");
            }
            console.log(!kapky);
        """), "lahvička prázdná\nbez jména\nrada platí\ntrue",
        hints=[("U každé hodnoty se ptej, jestli je to nula nebo prázdný text.", "Ask of every value whether it is zero or an empty text."),
               ("Text \"0\" má jeden znak, takže prázdný není.", "The text \"0\" has one character, so it is not empty.")])

    js.modify("r2_q10", "hermit", ("Uprav: poustevníkův pozdrav", "Modify: the hermit's greeting"),
        ("Poustevník zdraví podle hodiny: dopoledne Dobré ráno, jinak Dobrý večer. Uprav funkci: od 22 do 4 hodin (tedy hodina 22 a víc nebo méně než 5) odpoví Nechte mě spát.",
         "The hermit greets by the hour: before noon Dobré ráno, otherwise Dobrý večer. Change it: from 22 to 4 o'clock (hour 22 or more, or below 5) he answers Nechte mě spát."),
        entry="pozdrav",
        starter=code("""
            function pozdrav(hodina) {
                return hodina < 12 ? "Dobré ráno" : "Dobrý večer";
            }
        """),
        solution=code("""
            function pozdrav(hodina) {
                if (hodina >= 22 || hodina < 5) {
                    return "Nechte mě spát";
                }
                return hodina < 12 ? "Dobré ráno" : "Dobrý večer";
            }
        """),
        tests=[show([7], "Dobré ráno"), show([13], "Dobrý večer"), show([23], "Nechte mě spát"), hide([22], "Nechte mě spát", "právě deset večer"), hide([4], "Nechte mě spát"), hide([5], "Dobré ráno", "už svítá")],
        hints=[("Spánek se rozhodne dřív než ráno a večer.", "Sleep is decided before morning and evening."),
               ("Noc překračuje půlnoc, takže jsou to dvě podmínky spojené ||.", "The night crosses midnight, so it is two conditions joined with ||.")])

    js.hack("r2_q11", "hermit", ("Cvičný hack: plný měšec iluzí", "Practice hack: the purse of illusions"),
        ("Poustevník na tebe sesílá osten, který se rozhodne podle runy. Text se v podmínce počítá jako pravda, pokud není prázdný. Změň řádek s [EDIT], aby osten neublížil.",
         "The hermit sends a thorn that decides by a rune. A text counts as true in a condition unless it is empty. Change the [EDIT] line so the thorn does no harm."),
        "osten",
        code("""
            function osten(t, poustevnik) {
                const runa = "0";   // [EDIT]
                const sila = runa ? 15 : 0;
                return { hit: true, damage: sila, element: Element.EARTH, target: t };
            }
        """),
        code("""
            function osten(t, poustevnik) {
                const runa = "";   // [EDIT]
                const sila = runa ? 15 : 0;
                return { hit: true, damage: sila, element: Element.EARTH, target: t };
            }
        """), points=2,
        hints=[("Která hodnota runy je pro podmínku nepravda?", "Which value of the rune is false to a condition?"),
               ("Prázdný text a nula jsou nepravda, \"0\" ne.", "Empty text and zero are false, \"0\" is not.")])

    # ---- malé úlohy polních úkolů

    js.field(2, ("Od stovky výš platí sleva 10, jinak cena zůstává.", "From one hundred up there is a discount of 10, otherwise the price stays."),
        entry="cenaSeSlevou",
        starter="function cenaSeSlevou(cena) {\n    if (cena > 100) {\n        return cena - 10;\n    }\n    return cena;\n}\n",
        solution="function cenaSeSlevou(cena) {\n    if (cena >= 100) {\n        return cena - 10;\n    }\n    return cena;\n}\n",
        tests=[show([150], 140), show([100], 90), hide([99], 99)])
    js.field(2, ("Vrata otevři jen tomu, kdo má klíč a zároveň není zakázaný.", "Open the gate only to someone who has a key and is not banned."),
        entry="pustit",
        starter="function pustit(klic, zakazany) {\n    return klic || !zakazany;\n}\n",
        solution="function pustit(klic, zakazany) {\n    return klic && !zakazany;\n}\n",
        tests=[show([True, False], True), show([True, True], False), show([False, False], False), hide([False, True], False)])
    js.field(2, ("Doplň text: kladná hodnota je kladné, jinak záporné nebo nula.", "Complete the text: a positive value gives kladné, otherwise záporné nebo nula."),
        entry="znamenko",
        starter='function znamenko(n) {\n    return n > 0 ? "záporné nebo nula" : "kladné";\n}\n',
        solution='function znamenko(n) {\n    return n > 0 ? "kladné" : "záporné nebo nula";\n}\n',
        tests=[show([5], "kladné"), show([-3], "záporné nebo nula"), hide([0], "záporné nebo nula")])
    js.field(2, ("Vrať true, jen když je číslo dělitelné dvěma.", "Return true only when the number is divisible by two."),
        entry="jeSude",
        starter="function jeSude(n) {\n    return n % 2 === 1;\n}\n",
        solution="function jeSude(n) {\n    return n % 2 === 0;\n}\n",
        tests=[show([4], True), show([7], False), hide([0], True)])
    js.field(2, ("Barva zelená znamená jdi, červená stůj, jiná čekej.", "Green (zelená) means jdi, red (červená) means stůj, anything else čekej."),
        entry="semafor",
        starter='function semafor(barva) {\n    switch (barva) {\n        case "zelená":\n            return "jdi";\n        case "červená":\n            return "čekej";\n        default:\n            return "čekej";\n    }\n}\n',
        solution='function semafor(barva) {\n    switch (barva) {\n        case "zelená":\n            return "jdi";\n        case "červená":\n            return "stůj";\n        default:\n            return "čekej";\n    }\n}\n',
        tests=[show(["zelená"], "jdi"), show(["červená"], "stůj"), hide(["modrá"], "čekej")])
    js.field(2, ("Neprázdné jméno vrať beze změny. Za prázdný text vrať cizinec.", "Return the name unchanged if it is non-empty. For an empty string, return cizinec (stranger)."),
        entry="osloveni",
        starter='function osloveni(jmeno) {\n    return jmeno && "cizinec";\n}\n',
        solution='function osloveni(jmeno) {\n    return jmeno || "cizinec";\n}\n',
        tests=[show(["Vela"], "Vela"), show([""], "cizinec"), hide(["0"], "0")])
