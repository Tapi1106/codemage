"""JavaScript, oblast 11: Hlavičky. Rozklad {a, b} a [a, b], zbytek ..., malé funkce s jasným rozhraním."""
from kit import code, hide, rule, show


def fill(js):
    js.blanks("r11_q01", "surveyor", ("Doplň: rozměry parcely", "Fill in: the size of a plot"),
        ("Zeměměřička zapisuje parcelu jako dvojici [šířka, délka]. Funkce vrátí výměru. Doplň místo, kde se dvojice rozbalí do dvou jmen. Rozklad pole vypadá takhle: const [x, y] = pole;",
         "The surveyor writes a plot as a pair [width, length]. The function returns its area. Fill in the place where the pair is unpacked into two names. Unpacking an array looks like this: const [x, y] = array;"),
        entry="vymera",
        starter=code("""
            function vymera(parcela) {
                const ____ = parcela;
                return sirka * delka;
            }
        """),
        solution=code("""
            function vymera(parcela) {
                const [sirka, delka] = parcela;
                return sirka * delka;
            }
        """),
        tests=[show([[3, 4]], 12), show([[10, 10]], 100), hide([[0, 8]], 0, "parcela bez šířky"), hide([[7, 1]], 7)],
        uses=[rule(r"\[\s*[\w$]+\s*,\s*[\w$]+\s*\]\s*=", "Rozlož dvojici do dvou proměnných.", "Unpack the pair into two variables.")],
        hints=[("Jména za rozkladem musí sedět s těmi, která se dál násobí.", "The names in the pattern must match those multiplied below."),
               ("Hranaté závorky na levé straně berou prvky podle pořadí.", "Square brackets on the left side take items by position.")])

    js.write("r11_q02", "mayor", ("Pozvánky na slavnost", "Invitations to the feast"),
        ("Starostka posílá pozvánky. Funkce dostane objekt s klíči jmeno, ulice a cislo a vrátí text „jméno, ulice číslo“. Když ulice chybí, je to „Náměstí“. Objekt rozbal rovnou v závorce parametrů: function f({ a, b = 1 }).",
         "The mayor is sending invitations. The function receives an object with keys jmeno, ulice and cislo and returns the text „name, street number“. A missing street means „Náměstí“. Unpack the object right in the parameter list: function f({ a, b = 1 })."),
        entry="pozvanka",
        starter=code("""
            function pozvanka(host) {
                return "";
            }
        """),
        solution=code("""
            function pozvanka({ jmeno, ulice = "Náměstí", cislo }) {
                return `${jmeno}, ${ulice} ${cislo}`;
            }
        """),
        tests=[show([{"jmeno": "Iva", "ulice": "Rybná", "cislo": 4}], "Iva, Rybná 4"),
               show([{"jmeno": "Jan", "cislo": 2}], "Jan, Náměstí 2"),
               hide([{"jmeno": "Ota", "cislo": 0}], "Ota, Náměstí 0"),
               hide([{"cislo": 12, "ulice": "Dlouhá", "jmeno": "Lída Malá"}], "Lída Malá, Dlouhá 12")],
        hints=[("Chybějící klíč má hodnotu undefined. Výchozí hodnota se použije právě tehdy.", "A missing key is undefined. A default applies exactly then."),
               ("Výchozí hodnota se píše přímo v rozkladu za jménem a rovnítkem.", "A default is written inside the pattern, after the name and an equals sign.")])

    js.fix("r11_q03", "watchman", ("Oprav: zpráva o směně", "Fix: the watch report"),
        ("Strážný hlásí, kdo hlídá. Funkce dostane objekt s klíči kdo, od a konec a má vrátit „Eva hlídá od 6 do 14“. Dnes ale hlásí „undefined hlídá“. Rozklad objektu bere hodnoty podle jmen klíčů.",
         "The watchman reports who is on watch. The function gets an object with keys kdo, od and konec and should return „Eva hlídá od 6 do 14“. Right now it says „undefined hlídá“. Object unpacking takes values by key names."),
        entry="zprava",
        starter=code("""
            function zprava(smena) {
                const { jmeno, od, konec } = smena;
                return `${jmeno} hlídá od ${od} do ${konec}`;
            }
        """),
        solution=code("""
            function zprava(smena) {
                const { kdo, od, konec } = smena;
                return `${kdo} hlídá od ${od} do ${konec}`;
            }
        """),
        tests=[show([{"kdo": "Eva", "od": 6, "konec": 14}], "Eva hlídá od 6 do 14"), show([{"kdo": "Ivo", "od": 22, "konec": 6}], "Ivo hlídá od 22 do 6"),
               hide([{"konec": 0, "kdo": "Jan", "od": 0}], "Jan hlídá od 0 do 0")],
        hints=[("Porovnej jména v rozkladu s klíči v objektu.", "Compare the names in the pattern with the object's keys."),
               ("Jméno, které v objektu není, dostane undefined.", "A name missing from the object becomes undefined.")])

    js.write("r11_q04", "notary", ("Dělení dědictví", "Splitting an inheritance"),
        ("Notářka rozděluje dědictví. První argument je částka, za ním libovolně mnoho jmen dědiců. Každý dostane stejný celý díl, co se nedá rozdělit, připadne městu. Vrať objekt { kazdemu, proMesto }. Bez dědiců je kazdemu 0 a celá částka připadne městu. Zbylé argumenty posbíráš parametrem ...jmena.",
         "The notary divides an inheritance. The first argument is the amount, followed by any number of heirs. Each gets the same whole share and what cannot be split goes to the town. Return { kazdemu, proMesto }. With no heirs kazdemu is 0 and the town gets everything. A parameter written ...names collects the remaining arguments."),
        entry="dedictvi",
        starter=code("""
            function dedictvi(castka) {
                return { kazdemu: 0, proMesto: castka };
            }
        """),
        solution=code("""
            function dedictvi(castka, ...dedici) {
                if (dedici.length === 0) {
                    return { kazdemu: 0, proMesto: castka };
                }
                const kazdemu = Math.floor(castka / dedici.length);
                return { kazdemu, proMesto: castka - kazdemu * dedici.length };
            }
        """),
        tests=[show([100, "Eva", "Ota", "Jan"], {"kazdemu": 33, "proMesto": 1}), show([90, "Iva", "Lukáš"], {"kazdemu": 45, "proMesto": 0}),
               hide([50], {"kazdemu": 0, "proMesto": 50}, "nikdo nedědí"), hide([0, "Eva"], {"kazdemu": 0, "proMesto": 0}),
               hide([3, "a", "b", "c", "d"], {"kazdemu": 0, "proMesto": 3}, "víc dědiců než mincí")],
        uses=[rule(r"\.\.\.\w+", "Posbírej dědice parametrem se třemi tečkami.", "Collect the heirs with a rest parameter.")],
        hints=[("Počet dědiců zjistíš z délky posbíraného pole.", "The number of heirs is the length of the collected array."),
               ("Dělení nulou dědiců dá nesmysl, ošetři ho zvlášť.", "Dividing by zero heirs gives nonsense, handle it separately.")])

    js.modify("r11_q05", "bridgekeeper", ("Uprav: plán mostu se změnami", "Modify: the bridge plan with changes"),
        ("Mostař má základní plán mostu a k němu seznam úprav. Funkce teď vrací jen základ. Uprav ji tak, aby úpravy přepsaly stejnojmenné údaje a přidaly i nové. Základní plán se při tom měnit nesmí. Sloučení objektů: { ...prvni, ...druhy }.",
         "The bridgekeeper has a basic bridge plan and a list of changes. The function now returns only the basic one. Modify it so the changes override fields of the same name and add new ones. The basic plan must not change. Merging objects looks like { ...first, ...second }."),
        entry="plan",
        starter=code("""
            function plan(zaklad, zmeny) {
                return { ...zaklad };
            }
        """),
        solution=code("""
            function plan(zaklad, zmeny) {
                return { ...zaklad, ...zmeny };
            }
        """),
        tests=[show([{"material": "dub", "delka": 12}, {"delka": 15}], {"material": "dub", "delka": 15}),
               show([{"delka": 8}, {"zabradli": True}], {"delka": 8, "zabradli": True}),
               hide([{"material": "kámen"}, {}], {"material": "kámen"}, "žádné úpravy"),
               hide([{}, {"a": 1}], {"a": 1}), hide([{"x": 1, "y": 2}, {"x": 0, "y": 0}], {"x": 0, "y": 0})],
        hints=[("Pořadí v objektu rozhoduje: co je později, vyhraje.", "Order inside the object matters: the later one wins."),
               ("Tři tečky rozsypou klíče jednoho objektu do nového.", "The three dots spread one object's keys into a new one.")])

    js.parsons("r11_q06", "surveyor", ("Seřaď: nejdelší hranice", "Put in order: the longest border"),
        ("Zeměměřička má úseky hranice jako dvojice [název, metry]. Funkce vrátí název nejdelšího úseku, při shodě toho dřívějšího, a pro prázdný seznam prázdný text. Seřaď řádky, dva do funkce nepatří.",
         "The surveyor has border sections as pairs [name, metres]. The function returns the name of the longest one, the earlier one on a tie, and an empty text for an empty list. Order the lines, two do not belong."),
        entry="nejdelsi",
        lines=["function nejdelsi(useky) {", '    let nazev = "";', "    let nejvic = -1;", "    for (const [jmeno, metry] of useky) {",
               "        if (metry > nejvic) {", "            nazev = jmeno;", "            nejvic = metry;", "        }", "    }",
               "    return nazev;", "}"],
        distractors=["    for (const [metry, jmeno] of useky) {", "        if (metry >= nejvic) {"],
        tests=[show([[["sever", 40], ["jih", 75]]], "jih"), show([[["a", 9], ["b", 9]]], "a"), hide([[]], "", "žádné úseky"),
               hide([[["most", 0]]], "most")],
        hints=[("Nejdřív založ to, co si budeš pamatovat, teprve pak projížděj úseky.", "First create what you remember, only then go through the sections."),
               ("V dvojici [jmeno, metry] je první jméno. Přesně to musí stát v hlavičce cyklu.", "In [name, metres] the name comes first. The loop header must say exactly that.")])

    js.write("r11_q07", "notary", ("Listina pořadí", "The ranking deed"),
        ("Notářka píše listinu z pole jmen seřazených od vítěze. Vrať { vitez, druhy, dalsich }. Chybějící místo se jmenuje „nikdo“ a dalsich je počet jmen od třetího dál. Rozklad umí obojí najednou: const [a = 1, b, ...zbytek] = pole.",
         "The notary writes a deed from an array of names ordered from the winner. Return { vitez, druhy, dalsich }. A missing place is called „nikdo“ and dalsich counts the names from the third on. Unpacking can do both at once: const [a = 1, b, ...rest] = array."),
        entry="listina",
        starter=code("""
            function listina(poradi) {
                return { vitez: "nikdo", druhy: "nikdo", dalsich: 0 };
            }
        """),
        solution=code("""
            function listina(poradi) {
                const [vitez = "nikdo", druhy = "nikdo", ...zbytek] = poradi;
                return { vitez, druhy, dalsich: zbytek.length };
            }
        """),
        tests=[show([["Eva", "Ota", "Jan", "Iva"]], {"vitez": "Eva", "druhy": "Ota", "dalsich": 2}),
               show([["Jan"]], {"vitez": "Jan", "druhy": "nikdo", "dalsich": 0}),
               hide([[]], {"vitez": "nikdo", "druhy": "nikdo", "dalsich": 0}, "nikdo nesoutěžil"),
               hide([["a", "b"]], {"vitez": "a", "druhy": "b", "dalsich": 0}), hide([["a", "b", "c"]], {"vitez": "a", "druhy": "b", "dalsich": 1})],
        hints=[("Každé místo má vlastní náhradní hodnotu, zbytek se posbírá do jednoho pole.", "Each place has its own fallback, the rest is collected into one array."),
               ("Počet zbylých je délka pole za třemi tečkami.", "The number left is the length of the array after the three dots.")])

    js.write("r11_boss", "mayor", ("Zkouška: městská kniha", "Trial: the town ledger"),
        ("Starostka chce přehled z městské knihy. Dostaneš pole záznamů { ctvrt, jmeno, castka }. Vrať { celkem, nejvic, ctvrti, nadPrumer }: celkem je součet částek, nejvic jméno s nejvyšší částkou (při shodě první, bez záznamů null), ctvrti objekt čtvrť: součet, nadPrumer jména v pořadí z knihy, jejichž částka je ostře vyšší než průměr. Rozděl práci do malých funkcí.",
         "The mayor wants a summary of the town ledger. You get an array of records { ctvrt, jmeno, castka }. Return { celkem, nejvic, ctvrti, nadPrumer }: celkem is the sum of amounts, nejvic the name with the highest amount (the first on a tie, null without records), ctvrti an object district: sum, nadPrumer the names in ledger order whose amount is strictly above the average. Split the work into small functions."),
        entry="kniha",
        starter=code("""
            function kniha(zaznamy) {
                return { celkem: 0, nejvic: null, ctvrti: {}, nadPrumer: [] };
            }
        """),
        solution=code("""
            function soucet(zaznamy) {
                let celkem = 0;
                for (const { castka } of zaznamy) {
                    celkem += castka;
                }
                return celkem;
            }

            function vrchol(zaznamy) {
                let jmenoVrcholu = null;
                let nejvetsi = -Infinity;
                for (const { jmeno, castka } of zaznamy) {
                    if (castka > nejvetsi) {
                        jmenoVrcholu = jmeno;
                        nejvetsi = castka;
                    }
                }
                return jmenoVrcholu;
            }

            function podleCtvrti(zaznamy) {
                const ctvrti = {};
                for (const { ctvrt, castka } of zaznamy) {
                    ctvrti[ctvrt] = (ctvrti[ctvrt] ?? 0) + castka;
                }
                return ctvrti;
            }

            function kniha(zaznamy) {
                const celkem = soucet(zaznamy);
                const prumer = zaznamy.length === 0 ? 0 : celkem / zaznamy.length;
                const nadPrumer = [];
                for (const { jmeno, castka } of zaznamy) {
                    if (castka > prumer) {
                        nadPrumer.push(jmeno);
                    }
                }
                return { celkem, nejvic: vrchol(zaznamy), ctvrti: podleCtvrti(zaznamy), nadPrumer };
            }
        """),
        tests=[show([[{"ctvrt": "brod", "jmeno": "Eva", "castka": 30}, {"ctvrt": "hrad", "jmeno": "Ota", "castka": 90},
                      {"ctvrt": "brod", "jmeno": "Jan", "castka": 60}]],
                    {"celkem": 180, "nejvic": "Ota", "ctvrti": {"brod": 90, "hrad": 90}, "nadPrumer": ["Ota"]}),
               show([[{"ctvrt": "trh", "jmeno": "Iva", "castka": 5}, {"ctvrt": "trh", "jmeno": "Lev", "castka": 5}]],
                    {"celkem": 10, "nejvic": "Iva", "ctvrti": {"trh": 10}, "nadPrumer": []}),
               hide([[]], {"celkem": 0, "nejvic": None, "ctvrti": {}, "nadPrumer": []}, "prázdná kniha"),
               hide([[{"ctvrt": "a", "jmeno": "Bo", "castka": 0}]], {"celkem": 0, "nejvic": "Bo", "ctvrti": {"a": 0}, "nadPrumer": []}),
               hide([[{"ctvrt": "a", "jmeno": "x", "castka": 1}, {"ctvrt": "b", "jmeno": "y", "castka": 4}, {"ctvrt": "c", "jmeno": "z", "castka": 4}]],
                    {"celkem": 9, "nejvic": "y", "ctvrti": {"a": 1, "b": 4, "c": 4}, "nadPrumer": ["y", "z"]})],
        statements=40,
        hints=[("Čtyři výsledky jsou čtyři malé úlohy. Každá může mít svou funkci s jedním vstupem.", "Four results are four small tasks. Each can be its own function with one input."),
               ("Průměr prázdné knihy by byl dělením nulou. Rozmysli, co má v tom případě vyjít.", "The average of an empty ledger would divide by zero. Decide what comes out then.")])

    # ---- malé úlohy polních úkolů

    js.field(11, ("Vrať dvojici prohozenou: z [a, b] udělej [b, a].", "Return the pair swapped: turn [a, b] into [b, a]."),
        entry="prohodit",
        starter="function prohodit(par) {\n    const [a, b] = par;\n    return [a, b];\n}\n",
        solution="function prohodit(par) {\n    const [a, b] = par;\n    return [b, a];\n}\n",
        tests=[show([[1, 2]], [2, 1]), show([["x", "y"]], ["y", "x"]), hide([[5, 5]], [5, 5])])
    js.field(11, ("Funkce dostává libovolně mnoho čísel a má vrátit jejich součet. Oprav hlavičku.", "The function receives any number of numbers and should return their sum. Fix the header."),
        entry="secti",
        starter="function secti(cisla) {\n    let soucet = 0;\n    for (const n of cisla) soucet += n;\n    return soucet;\n}\n",
        solution="function secti(...cisla) {\n    let soucet = 0;\n    for (const n of cisla) soucet += n;\n    return soucet;\n}\n",
        tests=[show([1, 2, 3], 6), show([10], 10), hide([], 0), hide([-2, 2, 5], 5)])
    js.field(11, ("Vrať všechny prvky kromě prvního.", "Return every item except the first."),
        entry="bezPrvniho",
        starter="function bezPrvniho(pole) {\n    const [prvni, zbytek] = pole;\n    return zbytek;\n}\n",
        solution="function bezPrvniho(pole) {\n    const [prvni, ...zbytek] = pole;\n    return zbytek;\n}\n",
        tests=[show([[1, 2, 3]], [2, 3]), show([[7, 8]], [8]), hide([[9]], []), hide([[]], [])])
    js.field(11, ("Vrať cenu po slevě. Když sleva v objektu chybí, je nula.", "Return the price after the discount. A missing discount is zero."),
        entry="kZaplaceni",
        starter="function kZaplaceni({ cena, sleva }) {\n    return cena - sleva;\n}\n",
        solution="function kZaplaceni({ cena, sleva = 0 }) {\n    return cena - sleva;\n}\n",
        tests=[show([{"cena": 50, "sleva": 5}], 45), show([{"cena": 30}], 30), hide([{"cena": 0}], 0), hide([{"cena": 8, "sleva": 8}], 0)])
    js.field(11, ("Spoj dvě pole do jednoho se všemi prvky za sebou.", "Join two arrays into one with all items in order."),
        entry="spoj",
        starter="function spoj(a, b) {\n    return [a, b];\n}\n",
        solution="function spoj(a, b) {\n    return [...a, ...b];\n}\n",
        tests=[show([[1], [2, 3]], [1, 2, 3]), show([["a"], ["b"]], ["a", "b"]), hide([[], []], []), hide([[], [4]], [4])])
