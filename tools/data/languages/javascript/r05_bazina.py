"""JavaScript, oblast 5: Bažina Polí. Pole, push, slice, for…of a řetězce."""
from kit import changed, code, hide, show


def fill(js):
    js.demo("r5_d1", "witch", ("Ukázka: řada v jednom jméně", "Demo: a row under one name"),
        ("Runa ti ukáže pole a for…of. Prvky se číslují od nuly, push přidá na konec, slice udělá kopii kusu a join spojí prvky do textu. Spusť ukázku a zkus přidat další bylinu.",
         "Runa shows you arrays and for…of. Elements are numbered from zero, push adds to the end, slice copies a part and join turns elements into one text. Run the demo and try adding another herb."),
        code("""
            const byliny = ["máta", "rosnatka", "kopřiva"];
            byliny.push("puškvorec");

            console.log(byliny.length);
            console.log(byliny[0]);
            console.log(byliny.slice(1, 3).join(", "));

            for (const bylina of byliny) {
                console.log(`- ${bylina}`);
            }
        """))

    js.predict("r5_q01", "fisher", ("Předpověz: dnešní úlovek", "Predict: today's catch"),
        ("Rybář si váží úlovek a přihazuje do sítě další rybu. Poslední prvek je na indexu length - 1. Co se vypíše?",
         "The fisher weighs the catch and tosses another fish into the net. The last element sits at index length - 1. What gets printed?"),
        code("""
            const sit = [3, 5, 2];

            console.log(sit[0] + sit[2]);
            sit.push(7);
            console.log(sit.length);
            console.log(sit[sit.length - 1]);
            console.log(sit.join(" "));
        """), "5\n4\n7\n3 5 2 7",
        hints=[("Které číslo v poli je na indexu 0 a které na indexu 2?", "Which numbers sit at index 0 and index 2?"),
               ("push mění samotné pole, takže délka i poslední prvek se posunou.", "push changes the array itself, so both the length and the last element move.")])

    js.write("r5_q02", "ferryman", ("Napiš: mýto za plavbu", "Write: the ferry toll"),
        ("Cestující platí převozníkovi různě, částky jsou v poli. Z každé částky jde jeden groš na údržbu mola. Vrať, kolik zbude převozníkovi. Pro prázdnou loď 0.",
         "Passengers pay the ferryman different sums held in an array. One groat of each goes to the pier. Return what is left for the ferryman, 0 for an empty boat."),
        entry="zisk",
        starter=code("""
            function zisk(platby) {
                return 0;
            }
        """),
        solution=code("""
            function zisk(platby) {
                let celkem = 0;
                for (const castka of platby) {
                    celkem += castka - 1;
                }
                return celkem;
            }
        """),
        tests=[show([[4, 6]], 8), show([[3, 3, 3]], 6), hide([[]], 0, "prázdná loď"), hide([[1]], 0, "jen na molo")],
        hints=[("Projdi platby po jedné a každou nejdřív zmenši o groš.", "Go through the payments one by one and first take a groat off each."),
               ("for…of dá do proměnné přímo hodnotu prvku, ne jeho pořadí.", "for…of puts the element's value into the variable, not its position.")])

    js.write("r5_q03", "witch", ("Napiš: nejdelší zaklínadlo", "Write: the longest incantation"),
        ("Runa hledá nejdelší slovo mezi zaklínadly. Vrať ho. Mají-li dvě stejnou délku, vyhrává dřívější. Pro prázdné pole vrať prázdný text.",
         "Runa looks for the longest word among her incantations. Return it. If two have the same length, the earlier one wins. Return an empty text for an empty array."),
        entry="nejdelsi",
        starter=code("""
            function nejdelsi(slova) {
                return "";
            }
        """),
        solution=code("""
            function nejdelsi(slova) {
                let zatim = "";
                for (const slovo of slova) {
                    if (slovo.length > zatim.length) {
                        zatim = slovo;
                    }
                }
                return zatim;
            }
        """),
        tests=[show([["ohen", "vodopad", "blesk"]], "vodopad"), show([["led", "mlha"]], "mlha"), hide([["pes", "kos"]], "pes", "stejná délka"), hide([[]], "", "žádné slovo"), hide([["sova"]], "sova")],
        hints=[("Pamatuj si zatím nejdelší slovo a každé další s ním porovnej.", "Keep the longest word so far and compare every next one with it."),
               ("Aby při shodě zůstal dřívější, vyměň jen když je nové slovo opravdu delší.", "To keep the earlier one on a tie, swap only when the new word is strictly longer.")])

    js.fix("r5_q04", "runesmith", ("Oprav: runa mimo kámen", "Fix: a rune off the stone"),
        ("Runař sčítá sílu run vytesaných v kameni. Součet ale vychází jako NaN. Cyklus sahá o kousek dál, než kámen sahá.",
         "The runesmith adds up the strength of the runes carved into a stone. The total comes out as NaN. The loop reaches a bit further than the stone goes."),
        entry="silaRun",
        starter=code("""
            function silaRun(runy) {
                let sila = 0;
                for (let i = 0; i <= runy.length; i++) {
                    sila += runy[i];
                }
                return sila;
            }
        """),
        solution=code("""
            function silaRun(runy) {
                let sila = 0;
                for (let i = 0; i < runy.length; i++) {
                    sila += runy[i];
                }
                return sila;
            }
        """),
        tests=[show([[2, 3, 4]], 9), show([[10]], 10), hide([[]], 0, "holý kámen"), hide([[1, 1, 1, 1]], 4)],
        hints=[("Jaký je index poslední runy v poli délky 3?", "What is the index of the last rune in an array of length 3?"),
               ("Indexy končí na length - 1. Mimo pole je undefined, a s tím součet zkazí.", "Indexes end at length - 1. Outside the array you get undefined, which spoils the sum.")])

    js.write("r5_q05", "trader", ("Napiš: police na jedno písmeno", "Write: a shelf for one letter"),
        ("Obchodník chce na polici jen byliny začínající daným písmenem, v původním pořadí. Vrať je v novém poli. Prázdný štítek mezi nimi nikam nepatří.",
         "The herb trader wants only the herbs starting with a given letter on the shelf, in the original order. Return them in a new array. An empty label among them belongs nowhere."),
        entry="naPolici",
        starter=code("""
            function naPolici(byliny, pismeno) {
                return [];
            }
        """),
        solution=code("""
            function naPolici(byliny, pismeno) {
                const police = [];
                for (const bylina of byliny) {
                    if (bylina[0] === pismeno) {
                        police.push(bylina);
                    }
                }
                return police;
            }
        """),
        tests=[show([["máta", "len", "mák"], "m"], ["máta", "mák"]), show([["len"], "m"], []), hide([["", "kmín"], "k"], ["kmín"], "prázdný štítek"), hide([[], "a"], [], "prázdný sklad"), hide([["šalvěj", "šípek"], "š"], ["šalvěj", "šípek"])],
        hints=[("Začni prázdným polem a přidávej do něj jen to, co projde.", "Start with an empty array and add only what passes."),
               ("První znak textu je na indexu 0, stejně jako první prvek pole.", "The first character of a text is at index 0, just like the first element of an array.")])

    js.predict("r5_q06", "witch", ("Předpověz: slovo pod hladinou", "Predict: a word under water"),
        ("Podobně jako u pole má první pozice v textu index 0. Metody použité v ukázce původní text nemění. Co se vypíše?",
         "As with an array, the first position in a string has index 0. The methods used here leave the original string unchanged. What gets printed?"),
        code("""
            const slovo = "žába";

            console.log(slovo.length);
            console.log(slovo[0]);
            console.log(slovo.toUpperCase());
            console.log(slovo.slice(1, 3));
            console.log(slovo);
        """), "4\nž\nŽÁBA\náb\nžába",
        hints=[("slice bere od prvního indexu po ten druhý, ale druhý už ne.", "slice takes from the first index up to but not including the second."),
               ("toUpperCase nic nepřepíše, jen vrátí nový text.", "toUpperCase overwrites nothing, it just returns a new text.")])

    js.write("r5_q07", "fisher", ("Napiš: zkratka z cedule", "Write: the short sign"),
        ("Rybář píše na ceduli jen první písmena slov, velká. Z textu štika obecná má být ŠO. Slova dělí jedna mezera a split(\" \") z textu udělá pole slov. Prázdný text dá prázdnou zkratku.",
         "The fisher writes only the first letters of the words, in capitals, on his sign. From štika obecná you get ŠO. Words are separated by a single space and split(\" \") turns the text into an array of words. An empty text gives an empty short form."),
        entry="zkratka",
        starter=code("""
            function zkratka(nazev) {
                return "";
            }
        """),
        solution=code("""
            function zkratka(nazev) {
                if (nazev === "") {
                    return "";
                }
                let text = "";
                for (const slovo of nazev.split(" ")) {
                    text += slovo[0];
                }
                return text.toUpperCase();
            }
        """),
        tests=[show(["štika obecná"], "ŠO"), show(["ryby z dolní tůně"], "RZDT"), hide([""], "", "prázdná cedule"), hide(["okoun"], "O", "jedno slovo")],
        hints=[("Text rozděl na pole slov metodou split(\" \").", "Split the text into an array of words with split(\" \")."),
               ("Rozdělení prázdného textu dá jedno prázdné slovo, proto ho vyřeš zvlášť.", "Splitting an empty text gives one empty word, so handle it separately.")])

    js.fix("r5_q08", "ferryman", ("Oprav: poslední místo na lodi", "Fix: the last seat in the boat"),
        ("Na loď smí prvních mist lidí ze zástupu. Převozník ale pouští vždy o jednoho méně. Oprav jeho slice.",
         "Only the first mist people in the queue may board. The ferryman always lets one person fewer on. Fix his slice."),
        entry="nalodit",
        starter=code("""
            function nalodit(zastup, mist) {
                return zastup.slice(0, mist - 1);
            }
        """),
        solution=code("""
            function nalodit(zastup, mist) {
                return zastup.slice(0, mist);
            }
        """),
        tests=[show([["Ada", "Orm", "Vela"], 2], ["Ada", "Orm"]), show([["Ada"], 5], ["Ada"]), hide([[], 3], [], "nikdo nečeká"), hide([["Ada", "Orm"], 0], [], "plná loď"), hide([["Ada", "Orm"], 2], ["Ada", "Orm"], "přesně se vejdou")],
        hints=[("Vypiš si, co vrátí slice(0, 2) na pole se třemi prvky.", "Write down what slice(0, 2) returns for an array of three."),
               ("Druhé číslo ve slice už do výsledku nepatří, i tak ho nesnižuj.", "The second number of slice is already excluded, so do not lower it.")])

    js.parsons("r5_q09", "runesmith", ("Seřaď: hluboké runy", "Put in order: the deep runes"),
        ("Na kameni jsou hloubky záseků v tabulce: pole řádků, v každém pole čísel. Vrať, kolik záseků je hlubších než mez. Dva řádky jsou navíc.",
         "The stone records cut depths as a table: an array of rows, each an array of numbers. Return how many cuts are deeper than the limit. Two lines are extra."),
        entry="hlubokych",
        lines=["function hlubokych(tabulka, mez) {", "    let pocet = 0;", "    for (const radek of tabulka) {", "        for (const hloubka of radek) {",
               "            if (hloubka > mez) {", "                pocet++;", "            }", "        }", "    }", "    return pocet;", "}"],
        distractors=["            if (radek > mez) {", "        for (const hloubka of tabulka) {"],
        tests=[show([[[1, 5], [7, 2]], 4], 2), show([[[3]], 3], 0), hide([[], 1], 0, "prázdný kámen"), hide([[[9, 9, 9], []], 1], 3)],
        hints=[("Vnější cyklus bere řádky, vnitřní čísla v řádku.", "The outer loop takes rows, the inner one the numbers in a row."),
               ("Hlubší než mez znamená víc, ne víc nebo rovno.", "Deeper than the limit means strictly more.")])

    js.write("r5_q10", "ferryman", ("Napiš: nejsušší břeh", "Write: the driest bank"),
        ("Převozník má mapu brodu po řádcích: tečka je pevná zem, vlnka voda. Vrať index řádku s nejvíce tečkami, při shodě ten dřívější. Pro prázdnou mapu vrať -1.",
         "The ferryman has a map of the ford line by line: a dot is solid ground, a tilde is water. Return the index of the line with the most dots, the earlier one on a tie. Return -1 for an empty map."),
        entry="nejsussiRadek",
        starter=code("""
            function nejsussiRadek(mapa) {
                return -1;
            }
        """),
        solution=code("""
            function nejsussiRadek(mapa) {
                let nejlepsi = -1;
                let nejvicTecek = -1;
                for (let i = 0; i < mapa.length; i++) {
                    let tecky = 0;
                    for (const znak of mapa[i]) {
                        if (znak === ".") {
                            tecky++;
                        }
                    }
                    if (tecky > nejvicTecek) {
                        nejvicTecek = tecky;
                        nejlepsi = i;
                    }
                }
                return nejlepsi;
            }
        """),
        tests=[show([["~~.~", "..~.", ".~~~"]], 1), show([["...", "..."]], 0), hide([[]], -1, "žádná mapa"), hide([["~~", "~~"]], 0, "samá voda"), hide([["~", "~", "."]], 2)],
        hints=[("Řádek je text, projdeš ho for…of po znacích.", "A line is a text, you can walk its characters with for…of."),
               ("Potřebuješ si pamatovat dvě věci: nejlepší počet a jeho index.", "You need to remember two things: the best count and its index.")])

    js.modify("r5_q11", "trader", ("Uprav: koše, které se nenaloží", "Modify: baskets left behind"),
        ("Obchodník sčítá váhu všech košů. Koš těžší než mez se ale na vůz nedá. Uprav funkci, ať vrátí pole dvou čísel: počet naložených košů a jejich váhu.",
         "The trader adds up the weight of all baskets. A basket heavier than the limit cannot go on the cart. Change the function to return an array of two numbers: how many baskets were loaded and their weight."),
        entry="nalozit",
        starter=code("""
            function nalozit(kose, mez) {
                let vaha = 0;
                for (const kos of kose) {
                    vaha += kos;
                }
                return vaha;
            }
        """),
        solution=code("""
            function nalozit(kose, mez) {
                let pocet = 0;
                let vaha = 0;
                for (const kos of kose) {
                    if (kos <= mez) {
                        pocet++;
                        vaha += kos;
                    }
                }
                return [pocet, vaha];
            }
        """),
        tests=[show([[10, 30, 5], 20], [2, 15]), show([[4, 4], 9], [2, 8]), hide([[], 20], [0, 0], "prázdný dvůr"), hide([[20], 20], [1, 20], "přesně na mezi"), hide([[21, 22], 20], [0, 0])],
        hints=[("Spočítej si zvlášť počet a zvlášť váhu, a to jen u košů, které projdou.", "Keep a count and a weight separately, only for baskets that pass."),
               ("Dvě čísla vrátíš najednou jako pole.", "Return two numbers at once as an array.")])

    js.hack("r5_q12", "witch", ("Cvičný hack: hejno komárů", "Practice hack: the mosquito swarm"),
        ("Runa na tebe posílá hejno, každý komár z pole kousne. Změň jen řádek s [EDIT], aby neštípl ani jeden.",
         "Runa sends a swarm at you and every mosquito in the array bites. Change only the [EDIT] line so none of them stings."),
        "hejno",
        code("""
            function hejno(t, runa) {
                const komari = [2, 3, 4, 5];
                let sila = 0;
                for (const zihadlo of komari.slice(0)) {   // [EDIT]
                    sila += zihadlo;
                }
                return { hit: true, damage: sila, element: Element.POISON, target: t };
            }
        """),
        code("""
            function hejno(t, runa) {
                const komari = [2, 3, 4, 5];
                let sila = 0;
                for (const zihadlo of komari.slice(4)) {   // [EDIT]
                    sila += zihadlo;
                }
                return { hit: true, damage: sila, element: Element.POISON, target: t };
            }
        """), points=2,
        hints=[("Cyklus kousne jen tolikrát, kolik prvků dostane.", "The loop bites only as many times as it gets elements."),
               ("slice začínající za koncem pole vrátí prázdné pole.", "A slice starting past the end of the array is empty.")])

    js.predict("r5_q13", "runesmith", ("Předpověz: deska s runami", "Predict: the rune board"),
        ("Pole může mít uvnitř další pole. deska[1][0] znamená druhý řádek, první znak v něm. Co se vypíše?",
         "An array can hold other arrays. deska[1][0] means the second row, the first sign in it. What gets printed?"),
        code("""
            const deska = [["a", "b"], ["c", "d", "e"]];

            console.log(deska.length);
            console.log(deska[1].length);
            console.log(deska[1][0]);
            console.log(deska[0].join("-"));
        """), "2\n3\nc\na-b",
        hints=[("Kolik řádků má deska a kolik znaků má ten druhý?", "How many rows does the board have, and how many signs in the second?"),
               ("První hranaté závorky vyberou řádek, druhé místo v něm.", "The first brackets pick the row, the second the spot inside it.")])

    # ---- malé úlohy polních úkolů

    js.field(5, ("Vrať poslední prvek pole.", "Return the last element of the array."),
        entry="posledni",
        starter="function posledni(pole) {\n    return pole[pole.length];\n}\n",
        solution="function posledni(pole) {\n    return pole[pole.length - 1];\n}\n",
        tests=[show([[1, 2, 3]], 3), show([["a"]], "a"), hide([[5, 9]], 9)])
    js.field(5, ("Sečti všechna čísla v poli.", "Add up all numbers in the array."),
        entry="soucet",
        starter="function soucet(pole) {\n    let s = 0;\n    for (const x of pole) {\n        s = x;\n    }\n    return s;\n}\n",
        solution="function soucet(pole) {\n    let s = 0;\n    for (const x of pole) {\n        s += x;\n    }\n    return s;\n}\n",
        tests=[show([[1, 2, 3]], 6), show([[5, 5]], 10), hide([[]], 0)])
    js.field(5, ("Vrať nové pole bez prvního prvku.", "Return a new array without the first element."),
        entry="bezPrvniho",
        starter="function bezPrvniho(pole) {\n    return pole.slice(0);\n}\n",
        solution="function bezPrvniho(pole) {\n    return pole.slice(1);\n}\n",
        tests=[show([[1, 2, 3]], [2, 3]), show([["x", "y"]], ["y"]), hide([[]], [])])
    js.field(5, ("Do nového pole dej jen kladná čísla.", "Put only the positive numbers into a new array."),
        entry="kladna",
        starter="function kladna(pole) {\n    const vysledek = [];\n    for (const x of pole) {\n        if (x >= 0) {\n            vysledek.push(x);\n        }\n    }\n    return vysledek;\n}\n",
        solution="function kladna(pole) {\n    const vysledek = [];\n    for (const x of pole) {\n        if (x > 0) {\n            vysledek.push(x);\n        }\n    }\n    return vysledek;\n}\n",
        tests=[show([[-1, 0, 2]], [2]), show([[3, 4]], [3, 4]), hide([[0]], [])])
    js.field(5, ("Vrať text bez prvního a posledního znaku.", "Return the text without its first and last character."),
        entry="uvnitr",
        starter="function uvnitr(text) {\n    return text.slice(1);\n}\n",
        solution="function uvnitr(text) {\n    return text.slice(1, -1);\n}\n",
        tests=[show(["[kov]"], "kov"), show(["abcd"], "bc"), hide(["ab"], "")])
    js.field(5, ("Zjisti, zda pole obsahuje hledaný prvek.", "Check whether the array contains the wanted element."),
        entry="obsahuje",
        starter="function obsahuje(pole, co) {\n    return pole.indexOf(co) > 0;\n}\n",
        solution="function obsahuje(pole, co) {\n    return pole.indexOf(co) >= 0;\n}\n",
        tests=[show([["a", "b"], "b"], True), show([["a", "b"], "c"], False), hide([["a", "b"], "a"], True)])
