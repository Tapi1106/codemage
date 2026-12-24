"""JavaScript, oblast 16: Akademie. Skládání funkcí, flatMap, Object.fromEntries a obecné pomocníky."""
from kit import code, hide, rule, show


def fill(js):
    js.write("r16_q01", "student", ("Řetěz z kouzel", "A chain of spells"),
        ("Studentka skládá kouzla do řetězu. Napiš slozit(...kouzla), která vrátí jednu funkci: ta projde kouzla zleva doprava a každému předá výsledek předchozího. Bez kouzel vrátí vstup beze změny. Funkce zkus je hotová.",
         "A student chains spells together. Write slozit(...spells) returning one function: it runs the spells left to right and feeds each the previous result. With no spells it returns the input unchanged. The function zkus is done."),
        entry="zkus",
        starter=code("""
            function slozit(...kouzla) {
                return (x) => x;
            }

            const kniha = {
                zdvoj: (x) => x * 2,
                pridej: (x) => x + 1,
                obrat: (x) => -x,
            };

            function zkus(jmena, x) {
                return slozit(...jmena.map((jmeno) => kniha[jmeno]))(x);
            }
        """),
        solution=code("""
            function slozit(...kouzla) {
                return (x) => kouzla.reduce((hodnota, kouzlo) => kouzlo(hodnota), x);
            }

            const kniha = {
                zdvoj: (x) => x * 2,
                pridej: (x) => x + 1,
                obrat: (x) => -x,
            };

            function zkus(jmena, x) {
                return slozit(...jmena.map((jmeno) => kniha[jmeno]))(x);
            }
        """),
        tests=[show([["zdvoj", "pridej"], 3], 7), show([["pridej", "zdvoj"], 3], 8), hide([[], 5], 5, "bez kouzel"),
               hide([["obrat", "obrat", "pridej"], 4], 5), hide([["zdvoj", "zdvoj", "zdvoj"], 0], 0)],
        hints=[("Výsledek jednoho kouzla je vstupem dalšího. Kterou hodnotu mít jako začátek?", "One spell's result is the next one's input. What do you start with?"),
               ("reduce s počátkem x projde funkce a pokaždé vymění nesenou hodnotu.", "reduce starting from x walks the functions and replaces the carried value each time.")])

    js.write("r16_q02", "examiner", ("Známkový arch", "The grade sheet"),
        ("Zkoušející chce jeden dlouhý arch. Dostane studenty { jmeno, znamky } a vrátí pole textů „jméno: známka“, po studentech a u každého ve stejném pořadí známek. Použij flatMap. Funkce předaná této metodě může pro každý vstupní prvek vrátit pole. Metoda pak tato pole spojí do jednoho.",
         "The examiner wants one long sheet. It receives students { jmeno, znamky } and returns an array of texts “name: grade”, student by student with grades in their order. Use flatMap. Its callback can return an array for each student, and flatMap combines those arrays into one."),
        entry="arch",
        starter=code("""
            function arch(studenti) {
                return [];
            }
        """),
        solution=code("""
            function arch(studenti) {
                return studenti.flatMap(({ jmeno, znamky }) => znamky.map((z) => `${jmeno}: ${z}`));
            }
        """),
        tests=[show([[{"jmeno": "Eva", "znamky": [1, 2]}, {"jmeno": "Ota", "znamky": [3]}]], ["Eva: 1", "Eva: 2", "Ota: 3"]),
               show([[{"jmeno": "Jan", "znamky": [5]}]], ["Jan: 5"]),
               hide([[]], [], "nikdo"), hide([[{"jmeno": "Bo", "znamky": []}, {"jmeno": "Iva", "znamky": [1]}]], ["Iva: 1"], "student bez známek")],
        uses=[rule(r"\.\s*flatMap\s*\(", "Použij flatMap.", "Use flatMap.")],
        hints=[("Každý student dá několik řádků, ne jeden.", "Each student yields several lines, not one."),
               ("Uvnitř flatMap použij map na známky téhož studenta.", "Inside flatMap use map over that student's grades.")])

    js.blanks("r16_q03", "lecturer", ("Doplň: zdražení ceníku", "Fill in: raising the price list"),
        ("Docent zdražuje ceník: objekt zboží: cena. Funkce přičte ke každé ceně stejnou částku a vrátí nový objekt. Doplň metodu, která z dvojic zase udělá objekt, a druhou hodnotu dvojice.",
         "The lecturer raises a price list: an object goods: price. The function adds the same amount to each price and returns a new object. Fill in the method that turns pairs back into an object, and the second value of the pair."),
        entry="zdrazit",
        starter=code("""
            function zdrazit(cenik, o) {
                const dvojice = Object.entries(cenik).map(([zbozi, cena]) => [zbozi, ____]);
                return Object.____(dvojice);
            }
        """),
        solution=code("""
            function zdrazit(cenik, o) {
                const dvojice = Object.entries(cenik).map(([zbozi, cena]) => [zbozi, cena + o]);
                return Object.fromEntries(dvojice);
            }
        """),
        tests=[show([{"čaj": 5, "med": 9}, 2], {"čaj": 7, "med": 11}), show([{"lano": 10}, 0], {"lano": 10}),
               hide([{}, 3], {}, "prázdný ceník"), hide([{"a": 4}, -4], {"a": 0})],
        hints=[("Obrácená metoda k Object.entries bere pole dvojic.", "The opposite of Object.entries takes an array of pairs."),
               ("V dvojici zůstává klíč a mění se jen hodnota.", "The key stays in the pair, only the value changes.")])

    js.parsons("r16_q04", "dean", ("Seřaď: počty podle fakult", "Put in order: counts by faculty"),
        ("Děkanka chce vědět, kolik studentů má každá fakulta. Funkce dostane studenty { jmeno, fakulta } a vrátí objekt fakulta: počet. Seřaď řádky, dva do funkce nepatří.",
         "The dean wants to know how many students each faculty has. The function gets students { jmeno, fakulta } and returns an object faculty: count. Order the lines, two do not belong."),
        entry="pocty",
        lines=["function pocty(studenti) {", "    return studenti.reduce((celkem, student) => {", "        const { fakulta } = student;",
               "        celkem[fakulta] = (celkem[fakulta] ?? 0) + 1;", "        return celkem;", "    }, Object.create(null));", "}"],
        distractors=["        return student;", "    }, []);"],
        tests=[show([[{"jmeno": "a", "fakulta": "runy"}, {"jmeno": "b", "fakulta": "oheň"}, {"jmeno": "c", "fakulta": "runy"}]], {"runy": 2, "oheň": 1}),
               show([[{"jmeno": "d", "fakulta": "led"}]], {"led": 1}), hide([[]], {}, "žádní studenti")],
        hints=[("reduce předává dál to, co z funkce vrátíš.", "reduce passes on whatever you return."),
               ("Na konci reduce stojí počáteční hodnota. Do čeho sbíráš?", "The starting value stands at the end of reduce. What are you collecting into?")])

    js.write("r16_q05", "lecturer", ("Obecné třídění do skupin", "Grouping for any rule"),
        ("Docent chce jeden pomocník na všechno třídění. Napiš seskup(pole, klic): klic je funkce, která prvku vrátí jméno skupiny, a výsledek je objekt skupina: pole prvků v původním pořadí. Funkce zkus ho zkouší třemi pravidly: délkou slova, prvním písmenem a celým slovem.",
         "The lecturer wants one helper for all grouping. Write seskup(array, key): key is a function giving each item its group name, and the result is an object group: array of items in their original order. The function zkus tries three rules: word length, first letter and the whole word."),
        entry="zkus",
        starter=code("""
            function seskup(pole, klic) {
                return {};
            }

            const pravidla = {
                delka: (slovo) => slovo.length,
                prvni: (slovo) => slovo[0],
                cele: (slovo) => slovo,
            };

            function zkus(pravidlo, slova) {
                return seskup(slova, pravidla[pravidlo]);
            }
        """),
        solution=code("""
            function seskup(pole, klic) {
                const skupiny = Object.create(null);
                for (const prvek of pole) {
                    const jmeno = klic(prvek);
                    skupiny[jmeno] ??= [];
                    skupiny[jmeno].push(prvek);
                }
                return skupiny;
            }

            const pravidla = {
                delka: (slovo) => slovo.length,
                prvni: (slovo) => slovo[0],
                cele: (slovo) => slovo,
            };

            function zkus(pravidlo, slova) {
                return seskup(slova, pravidla[pravidlo]);
            }
        """),
        tests=[show(["prvni", ["kruh", "klíč", "runa"]], {"k": ["kruh", "klíč"], "r": ["runa"]}), show(["delka", ["oko", "led", "kámen"]], {"3": ["oko", "led"], "5": ["kámen"]}),
               show(["cele", ["constructor", "led"]], {"constructor": ["constructor"], "led": ["led"]}),
               hide(["prvni", []], {}, "prázdné pole"), hide(["delka", ["a", "a"]], {"1": ["a", "a"]}, "stejná slova"),
               hide(["prvni", ["b", "a", "bb"]], {"b": ["b", "bb"], "a": ["a"]})],
        hints=[("Pomocník neví, podle čeho třídí. To mu řekne funkce klic.", "The helper does not know the rule. The key function tells it."),
               ("Při prvním prvku skupinu založ. Object.create(null) vytvoří objekt bez zděděných klíčů, třeba constructor.", "Create each group on its first item. Object.create(null) makes an object without inherited keys such as constructor.")])

    js.modify("r16_q06", "student", ("Uprav: jeden vítěz pro všechno", "Modify: one winner for every rule"),
        ("Studentka má dvě skoro stejné funkce: nejvíc bodů a nejmladší. Napiš obecnou nejlepsi(pole, lepsi), kde lepsi(a, b) vrátí true, když a předčí b. Obě stávající funkce ji použij a přidej třetí výsledek: nejdelší jméno. Zkus vrátí tři jména. Při shodě vyhrává dřívější student.",
         "A student has two nearly identical functions: most points and youngest. Write a general nejlepsi(array, better) where better(a, b) is true when a beats b. Use it in both and add a third result: the longest name. zkus returns three names. On a tie the earlier student wins."),
        entry="zkus",
        starter=code("""
            function nejvicBodu(studenti) {
                let vitez = studenti[0];
                for (const s of studenti) {
                    if (s.body > vitez.body) vitez = s;
                }
                return vitez.jmeno;
            }

            function nejmladsi(studenti) {
                let vitez = studenti[0];
                for (const s of studenti) {
                    if (s.vek < vitez.vek) vitez = s;
                }
                return vitez.jmeno;
            }

            function zkus(studenti) {
                return [nejvicBodu(studenti), nejmladsi(studenti)];
            }
        """),
        solution=code("""
            function nejlepsi(pole, lepsi) {
                let vitez = pole[0];
                for (const prvek of pole) {
                    if (lepsi(prvek, vitez)) vitez = prvek;
                }
                return vitez.jmeno;
            }

            function zkus(studenti) {
                return [
                    nejlepsi(studenti, (a, b) => a.body > b.body),
                    nejlepsi(studenti, (a, b) => a.vek < b.vek),
                    nejlepsi(studenti, (a, b) => a.jmeno.length > b.jmeno.length),
                ];
            }
        """),
        tests=[show([[{"jmeno": "Eva", "body": 50, "vek": 21}, {"jmeno": "Mikuláš", "body": 40, "vek": 19}]], ["Eva", "Mikuláš", "Mikuláš"]),
               show([[{"jmeno": "Ota", "body": 7, "vek": 30}]], ["Ota", "Ota", "Ota"]),
               hide([[{"jmeno": "Jan", "body": 5, "vek": 20}, {"jmeno": "Lev", "body": 5, "vek": 20}]], ["Jan", "Jan", "Jan"], "samé shody"),
               hide([[{"jmeno": "Bo", "body": 1, "vek": 40}, {"jmeno": "Ana", "body": 9, "vek": 50}, {"jmeno": "Ivo", "body": 3, "vek": 18}]], ["Ana", "Ivo", "Ana"])],
        hints=[("Funkce se liší jen jedním porovnáním. To porovnání se dá poslat jako hodnota.", "The functions differ in one comparison. That comparison can be passed as a value."),
               ("Všechno ostatní, hledání a vrácení jména, stačí napsat jednou.", "Everything else, the search and returning the name, is written once.")])

    zkousky = lambda *body: [{"predmet": "p%d" % i, "body": b} for i, b in enumerate(body)]
    js.write("r16_boss", "dean", ("Zkouška: výroční zpráva", "Trial: the annual report"),
        ("Děkanka chce zprávu o fakultách. Dostaneš studenty { jmeno, fakulta, zkousky }, kde zkousky jsou { predmet, body }. Vrať objekt fakulta: { prumer, nejlepsi }. prumer je celá část průměru všech bodů ze všech zkoušek fakulty (bez zkoušek 0). nejlepsi je jméno studenta s nejvyšším součtem bodů, při shodě dřívějšího. Skládej z malých funkcí.",
         "The dean wants a report on the faculties. You get students { jmeno, fakulta, zkousky }, where zkousky are { predmet, body }. Return an object faculty: { prumer, nejlepsi }. prumer is the whole part of the average of all points from all exams of the faculty (0 without exams). nejlepsi is the name of the student with the highest point total, the earlier on a tie. Build it from small functions."),
        entry="zprava",
        starter=code("""
            function zprava(studenti) {
                return {};
            }
        """),
        solution=code("""
            const soucet = (cisla) => cisla.reduce((a, b) => a + b, 0);
            const bodyStudenta = (student) => soucet(student.zkousky.map((z) => z.body));

            function seskup(studenti) {
                const fakulty = Object.create(null);
                for (const student of studenti) {
                    fakulty[student.fakulta] ??= [];
                    fakulty[student.fakulta].push(student);
                }
                return fakulty;
            }

            function souhrn(skupina) {
                const body = skupina.flatMap((s) => s.zkousky.map((z) => z.body));
                const nejlepsi = skupina.reduce((a, b) => (bodyStudenta(b) > bodyStudenta(a) ? b : a));
                return { prumer: body.length === 0 ? 0 : Math.floor(soucet(body) / body.length), nejlepsi: nejlepsi.jmeno };
            }

            function zprava(studenti) {
                return Object.fromEntries(Object.entries(seskup(studenti)).map(([fakulta, skupina]) => [fakulta, souhrn(skupina)]));
            }
        """),
        tests=[show([[{"jmeno": "Eva", "fakulta": "runy", "zkousky": zkousky(80, 90)}, {"jmeno": "Ota", "fakulta": "runy", "zkousky": zkousky(70)},
                      {"jmeno": "Jan", "fakulta": "led", "zkousky": zkousky(61, 60)}]],
                    {"runy": {"prumer": 80, "nejlepsi": "Eva"}, "led": {"prumer": 60, "nejlepsi": "Jan"}}),
               show([[{"jmeno": "Bo", "fakulta": "oheň", "zkousky": zkousky(5)}]], {"oheň": {"prumer": 5, "nejlepsi": "Bo"}}),
               hide([[]], {}, "žádní studenti"),
               hide([[{"jmeno": "Eva", "fakulta": "constructor", "zkousky": zkousky(5)}]], {"constructor": {"prumer": 5, "nejlepsi": "Eva"}}),
               hide([[{"jmeno": "Lev", "fakulta": "x", "zkousky": []}]], {"x": {"prumer": 0, "nejlepsi": "Lev"}}, "bez zkoušek"),
               hide([[{"jmeno": "A", "fakulta": "y", "zkousky": zkousky(10, 10)}, {"jmeno": "B", "fakulta": "y", "zkousky": zkousky(20)}]],
                    {"y": {"prumer": 13, "nejlepsi": "A"}}, "shoda součtu")],
        statements=40,
        hints=[("Tři kroky: rozděl studenty, spočítej souhrn jedné fakulty, poskládej objekt.", "Three steps: split the students, summarise one faculty, assemble the object."),
               ("Průměr se počítá ze všech zkoušek dohromady, ne z průměrů studentů.", "The average covers all exams together, not the students' averages.")])

    # ---- malé úlohy polních úkolů

    js.field(16, ("Vrať výsledek dvou kroků: zadané číslo nejdřív zdvojnásob a pak přičti jedničku.", "Return the result of doubling first and then adding one."),
        entry="dvakrat",
        starter="function dvakrat(x) {\n    const zdvoj = (n) => n * 2;\n    const pridej = (n) => n + 1;\n    return zdvoj(pridej(x));\n}\n",
        solution="function dvakrat(x) {\n    const zdvoj = (n) => n * 2;\n    const pridej = (n) => n + 1;\n    return pridej(zdvoj(x));\n}\n",
        tests=[show([3], 7), show([10], 21), hide([0], 1), hide([-1], -1)])
    js.field(16, ("Vrať všechna slova ze všech vět v jednom poli.", "Return all the words of all sentences in one array."),
        entry="slova",
        starter="function slova(vety) {\n    return vety.map((v) => v.split(\" \"));\n}\n",
        solution="function slova(vety) {\n    return vety.flatMap((v) => v.split(\" \"));\n}\n",
        tests=[show([["a b", "c"]], ["a", "b", "c"]), show([["jeden"]], ["jeden"]), hide([[]], [])])
    js.field(16, ("Prohoď klíče a hodnoty: z {a: \"x\"} udělej {x: \"a\"}.", "Swap keys and values: turn {a: \"x\"} into {x: \"a\"}."),
        entry="obrat",
        starter="function obrat(o) {\n    return Object.fromEntries(Object.entries(o));\n}\n",
        solution="function obrat(o) {\n    return Object.fromEntries(Object.entries(o).map(([k, v]) => [v, k]));\n}\n",
        tests=[show([{"a": "x"}], {"x": "a"}), show([{"k": "1", "l": "2"}], {"1": "k", "2": "l"}), hide([{}], {})])
    js.field(16, ("Vrať, kolik prvků vyhovuje podmínce. Funkce dostane číslo a počítá čísla větší než ono.", "Return how many items are larger than the given number."),
        entry="vetsich",
        starter="function vetsich(pole, mez) {\n    return pole.filter((x) => x >= mez).length;\n}\n",
        solution="function vetsich(pole, mez) {\n    return pole.filter((x) => x > mez).length;\n}\n",
        tests=[show([[1, 5, 9], 4], 2), show([[5], 5], 0), hide([[], 0], 0)])
    js.field(16, ("Vrať objekt, kde klíčem je slovo a hodnotou jeho délka.", "Return an object word: length for every word."),
        entry="delky",
        starter="function delky(slova) {\n    return Object.fromEntries(slova.map((s) => s.length));\n}\n",
        solution="function delky(slova) {\n    return Object.fromEntries(slova.map((s) => [s, s.length]));\n}\n",
        tests=[show([["led", "oheň"]], {"led": 3, "oheň": 4}), show([["a"]], {"a": 1}), hide([[]], {})])
