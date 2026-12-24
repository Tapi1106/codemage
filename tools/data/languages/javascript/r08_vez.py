"""JavaScript, oblast 8: Věž. map, filter, reduce, sort s porovnáním a funkce vracející funkci."""
from kit import code, hide, rule, show

BEZ_CYKLU = [rule(r"\b(?:(?:for|while)\s*\(|do\s*\{)", "Tady se pracuje bez cyklů, použij metody polí.", "No loops here, use array methods.")]


def fill(js):
    js.demo("r8_d1", "archmage", ("Ukázka: kouzla nad celou řadou", "Demo: spells over a whole row"),
        ("Tobiáš ukáže map, filter, reduce, sort a funkci, která vyrábí funkce. Metody polí v ukázce dostanou funkci, která určí, co s prvky udělat. Spusť ukázku a zkus změnit násobitel.",
         "Tobias shows map, filter, reduce, sort and a function that makes functions. The array methods in the example take a function that tells them what to do with the elements. Run the demo and try another multiplier."),
        code("""
            const sily = [7, 2, 9, 4];
            const krat = (k) => (x) => x * k;

            console.log(sily.map(krat(10)).join(" "));
            console.log(sily.filter((x) => x > 3).join(" "));
            console.log(sily.reduce((soucet, x) => soucet + x, 0));
            console.log([...sily].sort((a, b) => a - b).join(" "));
        """))

    js.predict("r8_q01", "golemsmith", ("Předpověz: runové kameny golema", "Predict: the golem's rune stones"),
        ("map a filter vracejí nové pole a původní nemění. reduce skládá všechny prvky do jedné hodnoty. Co se vypíše?",
         "map and filter return a new array and leave the original alone. reduce folds all elements into one value. What gets printed?"),
        code("""
            const kameny = [3, 8, 5];

            console.log(kameny.map((k) => k * 2).join(","));
            console.log(kameny.filter((k) => k > 4).length);
            console.log(kameny.join(","));
            console.log(kameny.reduce((soucet, k) => soucet + k, 0));
        """), "6,16,10\n2\n3,8,5\n16",
        hints=[("Po map a filter se podívej na původní pole. Změnilo se?", "After map and filter look at the original array. Did it change?"),
               ("reduce začíná nulou a k ní přičítá každý prvek po řadě.", "reduce starts at zero and adds each element in turn.")])

    js.write("r8_q02", "enchanter", ("Napiš: popisky run", "Write: labels for the runes"),
        ("Zaklínačka chce popisky jako 1. LED. Použij metodu map. Vrať nové pole, kde každé jméno runy je velkými písmeny a před ním je jeho pořadí od jedné, tečka a mezera. Funkce v map umí dostat i index od nuly: map((prvek, i) => …).",
         "The enchantress wants labels like 1. LED. Use map. Return a new array where each rune name is in capitals, preceded by its number from one, a full stop and a space. The function in map can also receive the index from zero: map((item, i) => …)."),
        entry="popisky",
        starter=code("""
            function popisky(runy) {
                return [];
            }
        """),
        solution=code("""
            function popisky(runy) {
                return runy.map((runa, i) => `${i + 1}. ${runa.toUpperCase()}`);
            }
        """),
        uses=[rule(r"\.\s*map\s*\(", "Popisky vyrob metodou map.", "Make the labels with map.")],
        tests=[show([["led", "blesk"]], ["1. LED", "2. BLESK"]), show([["sova"]], ["1. SOVA"]), hide([[]], [], "žádné runy"), hide([["a", "b", "c"]], ["1. A", "2. B", "3. C"])],
        hints=[("Potřebuješ z každé runy udělat nový text, a to v novém poli.", "You need a new text for every rune, in a new array."),
               ("Funkce v map dostane jako druhý argument index od nuly.", "The function in map gets the index from zero as its second argument.")])

    js.fix("r8_q03", "oracle", ("Oprav: roky ve špatném pořadí", "Fix: years in the wrong order"),
        ("Věštkyně řadí roky od nejstaršího, ale z 9, 10 a 100 udělá 10, 100, 9. sort bez porovnávací funkce totiž řadí jako text. Oprav ho.",
         "The oracle orders years from the oldest, but 9, 10 and 100 come out as 10, 100, 9. Without a comparator, sort orders them as text. Fix it."),
        entry="serazene",
        starter=code("""
            function serazene(roky) {
                return [...roky].sort();
            }
        """),
        solution=code("""
            function serazene(roky) {
                return [...roky].sort((a, b) => a - b);
            }
        """),
        tests=[show([[9, 100, 10]], [9, 10, 100]), show([[3, 1, 2]], [1, 2, 3]), hide([[]], [], "prázdná kronika"), hide([[1200, 30, 4]], [4, 30, 1200])],
        hints=[("Zkus si, jak by slovník seřadil texty 9, 10 a 100.", "Think how a dictionary would order the texts 9, 10 and 100."),
               ("Porovnávací funkce vrací záporné číslo, když má a být před b.", "A comparator returns a negative number when a belongs before b.")])

    js.predict("r8_q04", "apprentice", ("Předpověz: co si zesilovač pamatuje", "Predict: what the amplifier remembers"),
        ("zesilovac vrací funkci, která si pamatuje svoje k. Funkce se ale na proměnnou zvenku dívá až ve chvíli, kdy běží. Co se vypíše?",
         "zesilovac returns a function that remembers its k. A function looks at an outside variable only when it runs. What gets printed?"),
        code("""
            function zesilovac(k) {
                return (x) => x * k;
            }

            const dvakrat = zesilovac(2);
            const trikrat = zesilovac(3);
            let k = 10;
            console.log(trikrat(dvakrat(4)));
            console.log([1, 2].map(trikrat).join(" "));

            let zaklad = 1;
            const pridej = (x) => x + zaklad;
            zaklad = 5;
            console.log(pridej(1));
        """), "24\n3 6\n6",
        hints=[("Které k používá dvakrat: vlastní, nebo to venku s hodnotou 10?", "Which k does dvakrat use: its own, or the outer one equal to 10?"),
               ("Uzávěr nedrží kopii hodnoty, ale přístup k proměnné.", "A closure holds access to a variable, not a copy of its value.")])

    js.write("r8_q05", "golemsmith", ("Napiš: golemové na opravu", "Write: golems to repair"),
        ("Kovář golemů má záznamy se jménem a zbývající výdrží. Vrať jména těch, kteří mají výdrž pod mezí, v původním pořadí. Použij filter a map.",
         "The golemsmith has records with a name and remaining stamina. Return the names of those below the limit, in the original order. Use filter and map."),
        entry="naOpravu",
        starter=code("""
            function naOpravu(golemove, mez) {
                return [];
            }
        """),
        solution=code("""
            function naOpravu(golemove, mez) {
                return golemove.filter((g) => g.vydrz < mez).map((g) => g.jmeno);
            }
        """),
        uses=[rule(r"\.\s*filter\s*\(", "Vyber je metodou filter.", "Pick them with filter."), rule(r"\.\s*map\s*\(", "Jména vytáhni metodou map.", "Take the names with map.")],
        tests=[show([[{"jmeno": "Kamen", "vydrz": 2}, {"jmeno": "Hlina", "vydrz": 9}], 5], ["Kamen"]), show([[{"jmeno": "Kov", "vydrz": 1}], 3], ["Kov"]),
               hide([[{"jmeno": "Led", "vydrz": 5}], 5], [], "přesně na mezi"), hide([[], 5], [], "žádní golemové")],
        hints=[("Nejdřív vyber záznamy, pak z nich vezmi jen jména.", "Pick the records first, then take only their names."),
               ("Metody polí se dají řetězit, výsledek jedné je vstup druhé.", "Array methods can be chained, the result of one feeds the next.")])

    js.blanks("r8_q06", "oracle", ("Doplň: od nejjasnější vize", "Fill in: brightest vision first"),
        ("Věštkyně chce jména vizí od nejjasnější po nejslabší. Doplň porovnání pro sort.",
         "The oracle wants the names of her visions from the brightest to the faintest. Fill in the comparison for sort."),
        entry="podleJasu",
        starter=code("""
            function podleJasu(vize) {
                return [...vize].sort((a, b) => ____ - ____).map((v) => v.jmeno);
            }
        """),
        solution=code("""
            function podleJasu(vize) {
                return [...vize].sort((a, b) => b.jas - a.jas).map((v) => v.jmeno);
            }
        """),
        tests=[show([[{"jmeno": "věž", "jas": 2}, {"jmeno": "most", "jas": 7}]], ["most", "věž"]), show([[{"jmeno": "a", "jas": 1}, {"jmeno": "b", "jas": 2}, {"jmeno": "c", "jas": 3}]], ["c", "b", "a"]),
               hide([[]], [], "žádné vize"), hide([[{"jmeno": "x", "jas": 4}]], ["x"])],
        hints=[("Které z a a b má jít v seznamu dřív, když má větší jas?", "Which of a and b should come first when it is brighter?"),
               ("Kladný výsledek znamená, že b patří před a.", "A positive result means b belongs before a.")])

    js.predict("r8_q07", "archmage", ("Předpověz: skládání do jedné", "Predict: folding into one"),
        ("reduce si nese mezivýsledek. Když dostane počáteční hodnotu, začne s ní, jinak s prvním prvkem. some a every se ptají, jestli to platí pro někoho, nebo pro všechny.",
         "reduce carries an intermediate result. Given a start value it begins there, otherwise with the first element. some and every ask whether it holds for any or for all."),
        code("""
            console.log(["o", "h", "eň"].reduce((a, b) => a + b, ""));
            console.log([5, 1, 9].reduce((a, b) => (b > a ? b : a)));
            console.log([2, 3].reduce((a, b) => a * b, 10));
            console.log([1, 2, 3].some((x) => x > 2));
            console.log([1, 2, 3].every((x) => x > 2));
        """), "oheň\n9\n60\ntrue\nfalse",
        hints=[("U každého řádku si piš mezivýsledek po jednotlivých prvcích.", "Write the intermediate result element by element on each line."),
               ("Počáteční hodnota se při násobení taky započítá.", "The start value takes part in the multiplication too.")])

    js.write("r8_q08", "golemsmith", ("Napiš: váha materiálu", "Write: the weight of a material"),
        ("Kovář golemů vede sklad: každý záznam má material a kg. Vrať, kolik kilogramů daného materiálu má celkem. Když žádný není, vrať 0. Bez cyklů.",
         "The golemsmith keeps a store: every record has material and kg. Return the total kilograms of the given material, 0 if there is none. No loops."),
        entry="celkemKg",
        starter=code("""
            function celkemKg(zasoby, material) {
                return 0;
            }
        """),
        solution=code("""
            function celkemKg(zasoby, material) {
                return zasoby.filter((z) => z.material === material).reduce((soucet, z) => soucet + z.kg, 0);
            }
        """),
        avoid=BEZ_CYKLU,
        tests=[show([[{"material": "hlína", "kg": 5}, {"material": "kov", "kg": 3}, {"material": "hlína", "kg": 2}], "hlína"], 7), show([[{"material": "kov", "kg": 3}], "hlína"], 0),
               hide([[], "kov"], 0, "prázdný sklad"), hide([[{"material": "kov", "kg": 1.5}, {"material": "kov", "kg": 2}], "kov"], 3.5)],
        hints=[("Nejdřív nech jen záznamy o hledaném materiálu.", "First keep only the records of the wanted material."),
               ("reduce s počáteční nulou zvládne i prázdný seznam.", "reduce with a zero start handles an empty list too.")])

    js.write("r8_q09", "apprentice", ("Napiš: hlídka prahu", "Write: a threshold guard"),
        ("Učeň chce funkci vetsiNez(mez), která vrací další funkci: ta řekne true, když je její číslo větší než mez. Zbytek programu už ji používá.",
         "The apprentice wants a function vetsiNez(mez) that returns another function: that one returns true when its number is greater than mez. The rest of the program already uses it."),
        entry="vyber",
        starter=code("""
            function vetsiNez(mez) {
            }

            function vyber(sily, mez) {
                return sily.filter(vetsiNez(mez));
            }
        """),
        solution=code("""
            function vetsiNez(mez) {
                return (sila) => sila > mez;
            }

            function vyber(sily, mez) {
                return sily.filter(vetsiNez(mez));
            }
        """),
        tests=[show([[1, 8, 3, 9], 4], [8, 9]), show([[5, 6], 0], [5, 6]), hide([[4, 4], 4], [], "přesně na mezi"), hide([[], 2], [], "nic k výběru"), hide([[-3, -1], -2], [-1])],
        hints=[("vetsiNez nevrací pravdu, ale funkci, která pravdu vrátí.", "vetsiNez returns not a truth value but a function that will."),
               ("Vnitřní funkce si mez pamatuje z vnější.", "The inner function remembers mez from the outer one.")])

    js.fix("r8_q10", "oracle", ("Oprav: věštba z prázdné mísy", "Fix: a reading from an empty bowl"),
        ("Věštkyně sčítá jas všech vizí. Když ale mísa zůstane prázdná, funkce spadne. Doplň, co reduce chybí.",
         "The oracle adds up the brightness of all visions. When the bowl stays empty, the function crashes. Add what reduce is missing."),
        entry="celkovyJas",
        starter=code("""
            function celkovyJas(vize) {
                return vize.map((v) => v.jas).reduce((soucet, jas) => soucet + jas);
            }
        """),
        solution=code("""
            function celkovyJas(vize) {
                return vize.map((v) => v.jas).reduce((soucet, jas) => soucet + jas, 0);
            }
        """),
        tests=[show([[{"jas": 2}, {"jas": 5}]], 7), show([[{"jas": 4}]], 4), hide([[]], 0, "prázdná mísa"), hide([[{"jas": -1}, {"jas": 1}]], 0)],
        hints=[("Co by reduce vzal jako první hodnotu z prázdného pole?", "What would reduce take as the first value of an empty array?"),
               ("Druhý argument reduce je počáteční hodnota.", "The second argument of reduce is the start value.")])

    js.modify("r8_q11", "archmage", ("Uprav: kruh bez cyklu", "Modify: the circle without a loop"),
        ("Funkce sčítá druhé mocniny run cyklem. Tobiáš chce jen sudé runy a žádný cyklus. Uprav ji pomocí filter, map a reduce.",
         "The function adds up the squares of the runes with a loop. Tobias wants only the even runes and no loop. Change it using filter, map and reduce."),
        entry="silaKruhu",
        starter=code("""
            function silaKruhu(runy) {
                let sila = 0;
                for (const runa of runy) {
                    sila += runa * runa;
                }
                return sila;
            }
        """),
        solution=code("""
            function silaKruhu(runy) {
                return runy.filter((r) => r % 2 === 0).map((r) => r * r).reduce((a, b) => a + b, 0);
            }
        """),
        avoid=BEZ_CYKLU,
        tests=[show([[1, 2, 3, 4]], 20), show([[2, 2]], 8), hide([[]], 0, "prázdný kruh"), hide([[1, 3]], 0, "jen liché"), hide([[6]], 36)],
        hints=[("Tři kroky za sebou: vyber, přetvoř, sečti.", "Three steps in a row: pick, transform, add up."),
               ("Sudé číslo dává po dělení dvěma zbytek nula.", "An even number leaves a remainder of zero after dividing by two.")])

    js.hack("r8_q12", "archmage", ("Cvičný hack: řetěz kouzel", "Practice hack: a chain of spells"),
        ("Tobiášovo kouzlo provede po sobě všechny funkce z pole. Změň jen řádek s [EDIT], ať z řetězu vyjde nula.",
         "Tobias's spell runs all the functions in the array one after another. Change only the [EDIT] line so the chain produces zero."),
        "retez",
        code("""
            function retez(t, tobias) {
                const kroky = [(x) => x + 4, (x) => x * 3];   // [EDIT]
                const sila = kroky.reduce((x, krok) => krok(x), 0);
                return { hit: true, damage: sila, element: Element.ARCANE, target: t };
            }
        """),
        code("""
            function retez(t, tobias) {
                const kroky = [(x) => x + 4, (x) => x * 0];   // [EDIT]
                const sila = kroky.reduce((x, krok) => krok(x), 0);
                return { hit: true, damage: sila, element: Element.ARCANE, target: t };
            }
        """), points=1,
        hints=[("Který z obou kroků může výsledek smazat?", "Which of the two steps can wipe out the result?"),
               ("Funkce se skládají zleva doprava, poslední rozhodne.", "The functions compose left to right, the last one decides.")])

    # ---- malé úlohy polních úkolů

    js.field(8, ("Zdvojnásob každé číslo v poli.", "Double every number in the array."),
        entry="zdvojit",
        starter="function zdvojit(pole) {\n    return pole.map((x) => {\n        x * 2;\n    });\n}\n",
        solution="function zdvojit(pole) {\n    return pole.map((x) => x * 2);\n}\n",
        tests=[show([[1, 2]], [2, 4]), show([[5]], [10]), hide([[]], [])])
    js.field(8, ("Nech jen záporná čísla.", "Keep only negative numbers."),
        entry="zaporna",
        starter="function zaporna(pole) {\n    return pole.filter((x) => x > 0);\n}\n",
        solution="function zaporna(pole) {\n    return pole.filter((x) => x < 0);\n}\n",
        tests=[show([[-1, 2, -3]], [-1, -3]), show([[4]], []), hide([[0, -2]], [-2])])
    js.field(8, ("Seřaď čísla od největšího.", "Sort the numbers from the largest."),
        entry="sestupne",
        starter="function sestupne(pole) {\n    return [...pole].sort((a, b) => a - b);\n}\n",
        solution="function sestupne(pole) {\n    return [...pole].sort((a, b) => b - a);\n}\n",
        tests=[show([[1, 3, 2]], [3, 2, 1]), show([[10, 9, 100]], [100, 10, 9]), hide([[]], [])])
    js.field(8, ("Vynásob všechna čísla, pro prázdné pole je součin 1.", "Multiply all numbers, the product of an empty array is 1."),
        entry="soucin",
        starter="function soucin(pole) {\n    return pole.reduce((a, b) => a * b, 0);\n}\n",
        solution="function soucin(pole) {\n    return pole.reduce((a, b) => a * b, 1);\n}\n",
        tests=[show([[2, 3, 4]], 24), show([[5]], 5), hide([[]], 1)])
    js.field(8, ("Vrať první číslo větší než 10, jinak -1.", "Return the first number above 10, otherwise -1."),
        entry="prvniVelke",
        starter="function prvniVelke(pole) {\n    return pole.filter((x) => x > 10);\n}\n",
        solution="function prvniVelke(pole) {\n    return pole.find((x) => x > 10) ?? -1;\n}\n",
        tests=[show([[3, 12, 20]], 12), show([[1, 2]], -1), hide([[]], -1)])
    js.field(8, ("Funkce posun má vrátit funkci, která přičte o.", "The function posun must return a function that adds o."),
        entry="posunute",
        starter="function posun(o) {\n    return (x) => x * o;\n}\nfunction posunute(pole, o) {\n    return pole.map(posun(o));\n}\n",
        solution="function posun(o) {\n    return (x) => x + o;\n}\nfunction posunute(pole, o) {\n    return pole.map(posun(o));\n}\n",
        tests=[show([[1, 2], 10], [11, 12]), show([[5], 0], [5]), hide([[0, 3], 2], [2, 5])])
