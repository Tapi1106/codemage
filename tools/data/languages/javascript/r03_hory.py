"""JavaScript, oblast 3: Smyčkové hory. for, while, do…while, break, continue a vnořené cykly."""
from kit import code, hide, show


def fill(js):
    js.demo("r3_d1", "sage", ("Ukázka: opakování", "Demo: repetition"),
        ("Orm ti ukáže for a while. Hlavička for má tři části: začátek, podmínku a krok. Spusť ukázku a sleduj, jak se i mění. Zkus přepsat 3 na 5.",
         "Orm shows you for and while. A for header has three parts: start, condition and step. Run the demo and watch i change. Try replacing 3 with 5."),
        code("""
            for (let i = 1; i <= 3; i++) {
                console.log(`kolo ${i}`);
            }

            let kameny = 10;
            while (kameny > 0) {
                kameny -= 4;
                console.log(`zbývá ${kameny}`);
            }
        """))

    js.predict("r3_q01", "shepherd", ("Předpověz: ovce u brány", "Predict: sheep at the gate"),
        ("První ohrada má dvě ovce a v každé další jsou o dvě víc. Pastevkyně sečte ovce ze čtyř ohrad. Zapiš, co program vypíše.",
         "There are two sheep in the first pen and two more in each successive pen. The shepherdess counts the sheep in all four pens. Write down what the program prints."),
        code("""
            let napocitano = 0;

            for (let ovce = 2; ovce <= 8; ovce += 2) {
                napocitano += ovce;
                console.log(ovce);
            }
            console.log(`celkem ${napocitano}`);
        """), "2\n4\n6\n8\ncelkem 20",
        hints=[("Jaké hodnoty má ovce v jednotlivých kolech?", "Which values does ovce take in each round?"),
               ("Řádek napocitano += ovce přičte v každém kole aktuální hodnotu.", "The line napocitano += ovce adds the current value in every round.")],
        similar=(("Kameny po třech", "Stones by three"), "for (let k = 3; k <= 9; k += 3) {\n    console.log(k);\n}",
                 ("Cyklus skáče po třech, dokud se vejde pod devítku.", "The loop steps by three while it stays within nine.")))

    js.blanks("r3_q02", "builder", ("Doplň: kvádry na schody", "Fill in: blocks for the stairs"),
        ("Stavitel klade schody: první potřebuje 1 kvádr, druhý 2, až n-tý jich má n. Sečti všechny. Doplň krok cyklu a přičtení.",
         "The builder lays stairs: the first step needs 1 block, the second 2, the n-th needs n. Add them all up. Fill in the loop step and the addition."),
        entry="kvadry",
        starter=code("""
            function kvadry(n) {
                let soucet = 0;
                for (let i = 1; i <= n; ____) {
                    soucet ____ i;
                }
                return soucet;
            }
        """),
        solution=code("""
            function kvadry(n) {
                let soucet = 0;
                for (let i = 1; i <= n; i++) {
                    soucet += i;
                }
                return soucet;
            }
        """),
        tests=[show([4], 10), show([1], 1), hide([0], 0, "žádné schody"), hide([10], 55)],
        hints=[("Po každém kole musí i povyrůst, jinak cyklus neskončí.", "After each round i must grow, or the loop never ends."),
               ("Součet rozrůstáš operátorem, který přičítá k proměnné.", "You grow a sum with the operator that adds to a variable.")])

    js.fix("r3_q03", "pass_guard", ("Oprav: hlásky po cestě", "Fix: watch posts along the road"),
        ("Strážce průsmyku staví hlásky na začátek cesty a pak po rozestupu až do konce, takže na cestě 400 metrů s rozestupem 100 jich je pět. Funkce ale poslední vynechá.",
         "The pass guard puts a watch post at the start of the road and then every spacing up to the end, so a 400 metre road with a spacing of 100 has five. The function misses the last one."),
        entry="hlasky",
        starter=code("""
            function hlasky(delka, rozestup) {
                let pocet = 0;
                for (let misto = 0; misto < delka; misto += rozestup) {
                    pocet++;
                }
                return pocet;
            }
        """),
        solution=code("""
            function hlasky(delka, rozestup) {
                let pocet = 0;
                for (let misto = 0; misto <= delka; misto += rozestup) {
                    pocet++;
                }
                return pocet;
            }
        """),
        tests=[show([400, 100], 5), show([250, 100], 3), hide([0, 100], 1, "jen začátek"), hide([90, 100], 1), hide([1000, 10], 101)],
        max_steps=20000,
        hints=[("Zkus si projít cyklus pro delka = 200 a rozestup = 100.", "Walk the loop through for delka = 200 and rozestup = 100."),
               ("Konec cesty je taky místo. Porovnání < ho vynechá.", "The end of the road is a place too. < leaves it out.")],
        scene=("Na cestě dlouhé {0} metrů stojí {result} hlásek.", "A {0} metre road holds {result} watch posts.",
               "Strážce napočítá {result} hlásek a na konci cesty zeje díra.", "The guard counts {result} posts and the far end is unguarded."),
        similar=(("Zarážky na plotě", "Posts on a fence"), "function kuly(delka) {\n    let pocet = 0;\n    for (let m = 0; m <= delka; m += 5) {\n        pocet++;\n    }\n    return pocet;\n}",
                 ("Porovnání <= počítá i poslední místo.", "The <= comparison counts the last spot too.")))

    js.fix("r3_q04", "sage", ("Oprav: zásoby na horský půst", "Fix: provisions for the mountain fast"),
        ("Mudrc má v pytli daný počet hrstí rýže. Každý lichý den sní jednu hrst, každý sudý dvě. Vrať, kolik celých dní mu rýže vydrží. Den se počítá, jen když má na celou dávku. Funkce má skončit, jakmile rýže na další dávku nestačí.",
         "The sage has a sack with a given number of handfuls of rice. He eats one handful on odd-numbered days and two on even-numbered days. Return how many full days the rice will last. Only count a day if he has enough for the full portion. Stop when he cannot cover the next portion."),
        entry="ryze",
        starter=code("""
            function ryze(hrsti) {
                let dny = 0;
                while (hrsti > 0) {
                    const davka = dny % 2 === 0 ? 1 : 2;
                    hrsti -= davka;
                    dny++;
                }
                return dny;
            }
        """),
        solution=code("""
            function ryze(hrsti) {
                let dny = 0;
                while (hrsti > 0) {
                    const davka = dny % 2 === 0 ? 1 : 2;
                    if (hrsti < davka) {
                        break;
                    }
                    hrsti -= davka;
                    dny++;
                }
                return dny;
            }
        """),
        tests=[show([2], 1), show([3], 2), show([5], 3), hide([0], 0, "prázdný pytel"),
               hide([1], 1, "zásoba na jediný den"), hide([7], 5)],
        hints=[("U druhého dne si zkus představit, že v pytli zbývá jen jedna hrst.", "Imagine that on the second day there is only one handful left."),
               ("Když zásoba na dávku nestačí, ukonči cyklus dřív, než dávku odečteš a započítáš další den.", "If there is too little for the portion, leave the loop before subtracting it and counting another day.")])

    js.write("r3_q05", "miner", ("Napiš: kahan v šachtě", "Write: the lamp in the shaft"),
        ("Horníkův kahan spálí první hodinu 7 ml oleje a každou další o 1 ml víc. Vrať, kolik celých hodin vydrží s daným množstvím oleje.",
         "The miner's lamp burns 7 ml of oil in the first hour and 1 ml more in each following one. Return how many whole hours it lasts with the given amount of oil."),
        entry="hodinySvetla",
        starter=code("""
            function hodinySvetla(olej) {
                return 0;
            }
        """),
        solution=code("""
            function hodinySvetla(olej) {
                let hodiny = 0;
                let spotreba = 7;
                while (olej >= spotreba) {
                    olej -= spotreba;
                    spotreba++;
                    hodiny++;
                }
                return hodiny;
            }
        """),
        tests=[show([15], 2), show([30], 3), hide([7], 1, "přesně na hodinu"), hide([6], 0, "kahan nezačne"), hide([100], 9)],
        hints=[("Dokud je oleje dost na další hodinu, odečti ji a počítej.", "While there is enough oil for the next hour, subtract it and count."),
               ("Kolik kol bude, předem nevíš, takže se hodí while.", "You don't know the number of rounds in advance, so while fits.")],
        scene=("S {0} ml oleje svítil kahan celé hodiny: {result}.", "With {0} ml of oil the lamp burned for whole hours: {result}.",
               "Horník čeká {result} hodin světla a sedí po tmě.", "The miner expects {result} hours of light and sits in the dark."),
        similar=(("Zásoba chleba", "A store of bread"), "function dny(chleba) {\n    let den = 0;\n    while (chleba >= 2) {\n        chleba -= 2;\n        den++;\n    }\n    return den;\n}",
                 ("Dokud je dost, ubere se a připočte den.", "While there is enough, take it away and count a day.")))

    js.parsons("r3_q06", "sage", ("Seřaď: první schod k oltáři", "Put in order: the first altar step"),
        ("Mudrc hledá nejmenší celé číslo dělitelné kladným číslem k, které je alespoň tak velké jako počáteční hodnota od. Funkce ho vrátí. Sestav ji z řádků, dva jsou navíc.",
         "The sage looks for the smallest integer at or above od that is divisible by the positive integer k. The function returns it. Build it from the lines, two are extra."),
        entry="prvniNasobek",
        lines=["function prvniNasobek(od, k) {", "    let cislo = od;", "    while (cislo % k !== 0) {", "        cislo++;", "    }", "    return cislo;", "}"],
        distractors=["    while (cislo % k === 0) {", "        cislo--;"],
        tests=[show([10, 4], 12), show([12, 4], 12), hide([1, 7], 7), hide([0, 5], 0, "nula je dělitelná každým kladným celým číslem")],
        hints=[("Cyklus má běžet, dokud číslo ještě nesedí.", "The loop should run while the number still does not fit."),
               ("Zbytek nula znamená, že je dělitelné.", "A remainder of zero means divisible.")])

    js.modify("r3_q07", "builder", ("Uprav: nýty na koncích mostu", "Modify: rivets at the ends of the bridge"),
        ("Stavitel dává na každé prkno 2 nýty. Teď chce na první a poslední prkno po 4 nýtech. Uprav funkci, ať vrátí správný počet. Most s jedním prknem má 4 nýty.",
         "The builder puts 2 rivets into every plank. Now he wants 4 rivets in the first and the last plank. Change the function so it returns the right count. A bridge with one plank has 4 rivets."),
        entry="nyty",
        starter=code("""
            function nyty(prken) {
                let pocet = 0;
                for (let i = 1; i <= prken; i++) {
                    pocet += 2;
                }
                return pocet;
            }
        """),
        solution=code("""
            function nyty(prken) {
                let pocet = 0;
                for (let i = 1; i <= prken; i++) {
                    if (i === 1 || i === prken) {
                        pocet += 4;
                    } else {
                        pocet += 2;
                    }
                }
                return pocet;
            }
        """),
        tests=[show([5], 14), show([2], 8), hide([1], 4, "jediné prkno"), hide([0], 0, "žádný most"), hide([10], 24)],
        hints=[("Které hodnoty i patří krajním prknům?", "Which values of i belong to the end planks?"),
               ("Uvnitř cyklu můžeš podle čísla kola přičítat různě.", "Inside the loop you can add different amounts depending on the round.")])

    js.predict("r3_q08", "builder", ("Předpověz: dlaždice", "Predict: the tiles"),
        ("Stavitel skládá řadu dlaždic po řádcích. Vnitřní cyklus běží celý v každém kole vnějšího. Co se vypíše?",
         "The builder lays tiles row by row. The inner loop runs completely in every round of the outer one. What gets printed?"),
        code("""
            for (let radek = 1; radek <= 3; radek++) {
                let text = `${radek}:`;
                for (let j = 0; j < radek; j++) {
                    text += "#";
                }
                console.log(text);
            }
        """), "1:#\n2:##\n3:###",
        hints=[("Kolikrát se vnitřní cyklus zopakuje v prvním řádku a kolikrát ve třetím?", "How many times does the inner loop repeat in the first row and in the third?"),
               ("Proměnná text začíná v každém řádku znovu.", "The variable text starts fresh on every row.")])

    js.write("r3_q09", "shepherd", ("Napiš: ohrada z kamenů", "Write: a fold of stones"),
        ("Pastevkyně chce nakreslit ovčí schody: první řádek má jednu hvězdičku, druhý dvě a tak dál. Vrať je jako jeden text, řádky odděl znakem \\n. Na konci žádný \\n. Pro nulu vrať prázdný text.",
         "The shepherdess wants to draw sheep stairs: one star on the first line, two on the second and so on. Return them as one text with lines separated by \\n. No \\n at the end. Return an empty text for zero."),
        entry="schody",
        starter=code("""
            function schody(radky) {
                return "";
            }
        """),
        solution=code("""
            function schody(radky) {
                let obrazec = "";
                for (let r = 1; r <= radky; r++) {
                    if (r > 1) {
                        obrazec += "\\n";
                    }
                    for (let h = 0; h < r; h++) {
                        obrazec += "*";
                    }
                }
                return obrazec;
            }
        """),
        tests=[show([3], "*\n**\n***"), show([1], "*"), hide([0], "", "žádný řádek"), hide([5], "*\n**\n***\n****\n*****")],
        hints=[("Vnější cyklus vybírá řádek, vnitřní sype hvězdičky.", "The outer loop picks the row, the inner one drops the stars."),
               ("Nový řádek patří mezi řádky, ne za poslední.", "A new line goes between rows, not after the last one.")],
        similar=(("Řada teček", "A row of dots"), "function tecky(n) {\n    let text = \"\";\n    for (let i = 0; i < n; i++) {\n        text += \".\";\n    }\n    return text;\n}",
                 ("Text se skládá po znaku v cyklu.", "The text is built one character at a time in a loop.")))

    js.fix("r3_q10", "miner", ("Oprav: nejbohatší chodba", "Fix: the richest corridor"),
        ("Na místě m chodby c leží (c · m) % 5 kusů rudy. Funkce vrátí, kolik rudy má nejbohatší chodba. Jenže vrací víc, než v kterékoli chodbě je.",
         "Spot m of corridor c holds (c · m) % 5 lumps of ore. The function returns how much the richest corridor holds. It returns more than any corridor contains."),
        entry="nejbohatsiChodba",
        starter=code("""
            function nejbohatsiChodba(chodby, mista) {
                let nejvic = 0;
                let ruda = 0;
                for (let c = 1; c <= chodby; c++) {
                    for (let m = 1; m <= mista; m++) {
                        ruda += (c * m) % 5;
                    }
                    if (ruda > nejvic) {
                        nejvic = ruda;
                    }
                }
                return nejvic;
            }
        """),
        solution=code("""
            function nejbohatsiChodba(chodby, mista) {
                let nejvic = 0;
                for (let c = 1; c <= chodby; c++) {
                    let ruda = 0;
                    for (let m = 1; m <= mista; m++) {
                        ruda += (c * m) % 5;
                    }
                    if (ruda > nejvic) {
                        nejvic = ruda;
                    }
                }
                return nejvic;
            }
        """),
        tests=[show([3, 3], 8), show([1, 4], 10), hide([0, 5], 0, "žádná chodba"), hide([5, 1], 4), hide([10, 10], 20)],
        hints=[("Sleduj ruda na začátku druhé chodby.", "Watch ruda at the start of the second corridor."),
               ("Součet pro jednu chodbu musí začínat od nuly uvnitř vnějšího cyklu.", "A per-corridor sum has to start from zero inside the outer loop.")])

    js.predict("r3_q11", "pass_guard", ("Předpověz: zavřená brána", "Predict: the shut gate"),
        ("do…while nejdřív udělá tělo a teprve pak se ptá. continue přeskočí zbytek kola. Co program vypíše?",
         "do…while runs the body first and asks afterwards. continue skips the rest of the round. What does the program print?"),
        code("""
            let straz = 10;

            do {
                console.log(`hlídka ${straz}`);
                straz++;
            } while (straz < 10);

            for (let i = 1; i <= 4; i++) {
                if (i % 2 === 0) {
                    continue;
                }
                console.log(`věž ${i}`);
            }
        """), "hlídka 10\nvěž 1\nvěž 3",
        hints=[("Podmínka u do…while se poprvé testuje až po těle.", "A do…while condition is first tested after the body."),
               ("continue jen přeskočí zbytek jednoho kola, cyklus běží dál.", "continue only skips the rest of one round, the loop carries on.")])

    js.write("r3_grand_ritual", "sage", ("Velký rituál: dvojice run", "Grand ritual: pairs of runes"),
        ("Orm má runy očíslované od 1 do n a spojuje po dvou různých. Dvojice vydá světlo, když se jejich součet dá vydělit třemi. Dvojici (a, b) počítej jen jednou. Vrať počet svítících dvojic.",
         "Orm's runes are numbered 1 to n and he joins two different ones. A pair gives light when their sum is divisible by three. Count the pair (a, b) only once. Return how many pairs glow."),
        entry="svitiveDvojice",
        starter=code("""
            function svitiveDvojice(n) {
                return 0;
            }
        """),
        solution=code("""
            function svitiveDvojice(n) {
                let pocet = 0;
                for (let a = 1; a <= n; a++) {
                    for (let b = a + 1; b <= n; b++) {
                        if ((a + b) % 3 === 0) {
                            pocet++;
                        }
                    }
                }
                return pocet;
            }
        """),
        tests=[show([5], 4), show([2], 1), hide([1], 0, "jediná runa"), hide([6], 5), hide([20], 64)],
        hints=[("Druhou runu začni hledat za první, ať dvojici nepočítáš dvakrát.", "Start looking for the second rune after the first so a pair is not counted twice."),
               ("Dva cykly v sobě projdou všechny dvojice, podmínka pak vybere ty správné.", "Two nested loops visit every pair, a condition picks the right ones.")],
        scene=("Kámen se rozzáří {result} paprsky a Orm se usměje.", "The stone glows with {result} beams and Orm smiles.",
               "Kámen blikne {result}krát a zhasne.", "The stone flickers {result} times and goes dark."))

    js.hack("r3_q12", "sage", ("Cvičný hack: lavina", "Practice hack: the avalanche"),
        ("Orm na tebe spouští lavinu: každé kolo cyklu přidá pět poškození. Smíš měnit jen řádek s [EDIT]. Zastav lavinu ještě před prvním kolem.",
         "Orm releases an avalanche: every round of the loop adds five damage. You may only change the [EDIT] line. Stop the avalanche before its first round."),
        "lavina",
        code("""
            function lavina(t, orm) {
                let sila = 0;
                for (let kamen = 3; kamen > 0; kamen--) {   // [EDIT]
                    sila += 5;
                }
                return { hit: true, damage: sila, element: Element.EARTH, target: t };
            }
        """),
        code("""
            function lavina(t, orm) {
                let sila = 0;
                for (let kamen = 0; kamen > 0; kamen--) {   // [EDIT]
                    sila += 5;
                }
                return { hit: true, damage: sila, element: Element.EARTH, target: t };
            }
        """), points=2,
        hints=[("Kdy se tělo cyklu poprvé neprovede?", "When does the loop body not run even once?"),
               ("Hlavička for testuje podmínku ještě před prvním kolem.", "A for header tests its condition before the very first round.")])

    # ---- malé úlohy polních úkolů

    js.field(3, ("Sečti čísla od 1 do n včetně.", "Add up the numbers from 1 to n inclusive."),
        entry="soucetDo",
        starter="function soucetDo(n) {\n    let s = 0;\n    for (let i = 1; i < n; i++) {\n        s += i;\n    }\n    return s;\n}\n",
        solution="function soucetDo(n) {\n    let s = 0;\n    for (let i = 1; i <= n; i++) {\n        s += i;\n    }\n    return s;\n}\n",
        tests=[show([3], 6), show([5], 15), hide([1], 1), hide([0], 0)])
    js.field(3, ("Spočítej, kolikrát se dá číslo n vydělit dvěma, dokud nezbude 1 nebo méně.", "Count how many times n can be halved until 1 or less remains."),
        entry="puleni",
        starter="function puleni(n) {\n    let kroky = 0;\n    while (n > 1) {\n        n = Math.trunc(n / 2);\n    }\n    return kroky;\n}\n",
        solution="function puleni(n) {\n    let kroky = 0;\n    while (n > 1) {\n        n = Math.trunc(n / 2);\n        kroky++;\n    }\n    return kroky;\n}\n",
        tests=[show([8], 3), show([5], 2), hide([1], 0)])
    js.field(3, ("Vrať první číslo od 1, jehož druhá mocnina je větší než mez.", "Return the first number from 1 whose square exceeds the limit."),
        entry="prvniVetsi",
        starter="function prvniVetsi(mez) {\n    let i = 1;\n    while (i * i < mez) {\n        i++;\n    }\n    return i;\n}\n",
        solution="function prvniVetsi(mez) {\n    let i = 1;\n    while (i * i <= mez) {\n        i++;\n    }\n    return i;\n}\n",
        tests=[show([10], 4), show([9], 4), hide([0], 1)])
    js.field(3, ("Vrať text z n pomlček, tedy čárku ze znaků -.", "Return a text of n dashes made of - characters."),
        entry="cara",
        starter='function cara(n) {\n    let text = "";\n    for (let i = 0; i < n; i++) {\n        text = "-";\n    }\n    return text;\n}\n',
        solution='function cara(n) {\n    let text = "";\n    for (let i = 0; i < n; i++) {\n        text += "-";\n    }\n    return text;\n}\n',
        tests=[show([3], "---"), show([1], "-"), hide([0], "")])
    js.field(3, ("Sečti jen sudá čísla od 2 do n.", "Add up only the even numbers from 2 to n."),
        entry="sudeDo",
        starter="function sudeDo(n) {\n    let s = 0;\n    for (let i = 1; i <= n; i += 2) {\n        s += i;\n    }\n    return s;\n}\n",
        solution="function sudeDo(n) {\n    let s = 0;\n    for (let i = 2; i <= n; i += 2) {\n        s += i;\n    }\n    return s;\n}\n",
        tests=[show([6], 12), show([7], 12), hide([1], 0)])
    js.field(3, ("Vrať první den, kdy se úspory 5 za den vyrovnají ceně.", "Return the first day when savings of 5 per day reach the price."),
        entry="denNakupu",
        starter="function denNakupu(cena) {\n    let uspory = 0;\n    let den = 0;\n    do {\n        uspory += 5;\n    } while (uspory < cena);\n    return den;\n}\n",
        solution="function denNakupu(cena) {\n    let uspory = 0;\n    let den = 0;\n    do {\n        uspory += 5;\n        den++;\n    } while (uspory < cena);\n    return den;\n}\n",
        tests=[show([12], 3), show([10], 2), hide([1], 1)])
