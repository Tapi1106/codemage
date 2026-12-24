"""JavaScript, oblast 10: Brána Programů. Celé programy: readline, Number, split a výpis."""
from kit import code, hide, io, show


def fill(js):
    js.demo("r10_kovarna", "forgemaster", ("Ukázka: program a jeho vstup", "Demo: a program and its input"),
        ("Tento program začíná příkazy mimo funkce. Herní funkce readline() přečte další řádek vstupu. Spusť ukázku bez vstupu a sleduj, co readline() vrátí, když nic nepřišlo.",
         "This program starts with statements outside any function. The game's readline() function reads the next input line. Run the demo with no input and watch what readline() returns when nothing came."),
        code("""
            const mistr = "Ada";
            console.log("Výheň hoří.");
            console.log(`U kovadliny stojí ${mistr}.`);
            const radek = readline();
            console.log(`Na vstupu bylo: ${radek}`);
        """),
        hints=[("Sleduj poslední řádek výpisu. Vstup jsme žádný nedali.", "Watch the last output line. No input was given.")])

    js.program("r10_q01", "courier", ("Štítek na zásilku", "A parcel label"),
        ("Kurýr ti nadiktuje dva řádky: jméno příjemce a jméno obce. Vypiš „Komu: jméno“, pod to „Kam: obec“ a na třetí řádek „Znaků: N“, kde N je počet znaků obou údajů dohromady (i s mezerami uvnitř). Každý řádek vstupu přečte jedno volání readline().",
         "The courier dictates two lines: the recipient's name and the village. Print „Komu: name“, below it „Kam: village“, and on a third line „Znaků: N“, where N counts the characters of both entries together (spaces included). Each call of readline() reads one input line."),
        starter=code("""
            const jmeno = readline();
            // Načti ještě obec a vypiš štítek.
        """),
        solution=code("""
            const jmeno = readline();
            const obec = readline();
            console.log(`Komu: ${jmeno}`);
            console.log(`Kam: ${obec}`);
            console.log(`Znaků: ${jmeno.length + obec.length}`);
        """),
        tests=[io("Ada\nVěž\n", "Komu: Ada\nKam: Věž\nZnaků: 6\n"),
               io("Jan Kos\nDolní Lhota\n", "Komu: Jan Kos\nKam: Dolní Lhota\nZnaků: 18\n"),
               io("Bo\nNa Kopci u Staré lípy\n", "Komu: Bo\nKam: Na Kopci u Staré lípy\nZnaků: 23\n", False),
               io("Kryštof\nX\n", "Komu: Kryštof\nKam: X\nZnaků: 8\n", False)],
        hints=[("Vstup má dva řádky, takže potřebuješ dvě čtení.", "The input has two lines, so you need two reads."),
               ("Délku textu dá vlastnost length. Čísla se sečtou, teprve potom je vlož do textu.", "The length property gives the size of a text. Add the numbers first, then put the sum into the text.")])

    js.program("r10_q02", "linker", ("Kupecká směnárna", "The merchants' exchange"),
        ("Na jednom řádku přijdou dvě celá čísla oddělená mezerou: zlaté a stříbrné. Jeden zlaťák má hodnotu dvanácti stříbrných. Vypiš „Stříbrných: N“ (všechno přepočtené na stříbrné) a potom „Po směně: X zl Y st“, kde Y je menší než 12. Řádek rozdělíš pomocí radek.split(\" \").",
         "One line holds two whole numbers separated by a space: gold and silver coins. A gold coin is twelve silver. Print „Stříbrných: N“ (everything counted in silver) and then „Po směně: X zl Y st“, where Y is below 12. Split the line with radek.split(\" \")."),
        starter=code("""
            const casti = readline().split(" ");
            const zlate = casti[0];
            const stribrne = casti[1];
            // Přepočítej na stříbrné a vypiš oba řádky.
        """),
        solution=code("""
            const casti = readline().split(" ");
            const zlate = Number(casti[0]);
            const stribrne = Number(casti[1]);
            const celkem = zlate * 12 + stribrne;
            console.log(`Stříbrných: ${celkem}`);
            console.log(`Po směně: ${Math.trunc(celkem / 12)} zl ${celkem % 12} st`);
        """),
        tests=[io("2 5\n", "Stříbrných: 29\nPo směně: 2 zl 5 st\n"), io("0 27\n", "Stříbrných: 27\nPo směně: 2 zl 3 st\n"),
               io("3 12\n", "Stříbrných: 48\nPo směně: 4 zl 0 st\n", False), io("0 0\n", "Stříbrných: 0\nPo směně: 0 zl 0 st\n", False)],
        hints=[("Části po rozdělení jsou pořád texty. Než s nimi počítáš, převeď je.", "The split pieces are still texts. Convert them before you compute."),
               ("Celé zlaté dostaneš dělením dvanácti bez zbytku, stříbrné jsou to, co zbude.", "Whole gold coins come from dividing by twelve, silver is what is left over.")])

    js.program("r10_q03", "forgemaster", ("Oprav: řetěz z dvou kusů", "Fix: a chain from two pieces"),
        ("Kovář spojí dva kusy řetězu jedním novým článkem. Program dostane na dvou řádcích počty článků obou kusů a má vypsat „Článků: N“. Zkus ho se vstupem 3 a 4 a podívej se, co vypisuje dnes.",
         "The smith joins two pieces of chain with one new link. The program reads the link counts of both pieces on two lines and should print „Článků: N“. Try it with 3 and 4 and see what it prints now."),
        starter=code("""
            const prvni = readline();
            const druhy = readline();
            console.log(`Článků: ${prvni + druhy + 1}`);
        """),
        solution=code("""
            const prvni = Number(readline());
            const druhy = Number(readline());
            console.log(`Článků: ${prvni + druhy + 1}`);
        """),
        tests=[io("3\n4\n", "Článků: 8\n"), io("10\n1\n", "Článků: 12\n"), io("0\n0\n", "Článků: 1\n", False), io("100\n200\n", "Článků: 301\n", False)],
        hints=[("Jaký typ má to, co vrací readline()?", "What type does readline() give back?"),
               ("Znak + u textů spojuje, u čísel sčítá. Převeď vstup dřív, než ho sečteš.", "With texts + glues, with numbers it adds. Convert the input before adding.")])

    js.program("r10_q04", "gatekeeper", ("Svitek u brány", "The scroll at the gate"),
        ("Strážkyně zapisuje jména příchozích, jeden řádek jedno jméno. Jak dlouhý je svitek, se předem neví: readline() vrátí null, až řádky dojdou. Prázdné řádky přeskoč. Vypiš „Přišlo: N“ a „Nejdelší jméno: X“ (při shodě to první). Když nepřišel nikdo, vypiš jen „Nikdo nepřišel“.",
         "The gatekeeper writes down the names of arrivals, one per line. Nobody knows how long the scroll is: readline() returns null once the lines run out. Skip empty lines. Print „Přišlo: N“ and „Nejdelší jméno: X“ (the first one on a tie). If nobody came, print only „Nikdo nepřišel“."),
        starter=code("""
            let radek = readline();
            let pocet = 0;
            // Čti, dokud readline() nevrátí null.
        """),
        solution=code("""
            let radek = readline();
            let pocet = 0;
            let nejdelsi = "";
            while (radek !== null) {
                if (radek !== "") {
                    pocet++;
                    if (radek.length > nejdelsi.length) {
                        nejdelsi = radek;
                    }
                }
                radek = readline();
            }
            if (pocet === 0) {
                console.log("Nikdo nepřišel");
            } else {
                console.log(`Přišlo: ${pocet}`);
                console.log(`Nejdelší jméno: ${nejdelsi}`);
            }
        """),
        tests=[io("Eva\nMikuláš\nTom\n", "Přišlo: 3\nNejdelší jméno: Mikuláš\n"),
               io("Ivo\n\nJan\n", "Přišlo: 2\nNejdelší jméno: Ivo\n"),
               io("", "Nikdo nepřišel\n", False),
               io("\n\n", "Nikdo nepřišel\n", False),
               io("Ota\nBára\nLída\n", "Přišlo: 3\nNejdelší jméno: Bára\n", False)],
        hints=[("Cyklus poběží, dokud readline() nevrátí null. Prázdný řádek je něco jiného než konec.", "The loop runs until readline() returns null. An empty line is not the end."),
               ("Na konci těla cyklu musíš načíst další řádek, jinak se nikdy neposuneš.", "The loop body must read the next line at its end, or you never move on.")])

    js.predict("r10_q05", "translator", ("Předpověz: dvě mezery po sobě", "Predict: two spaces in a row"),
        ("Tlumočnice rozděluje zprávu podle mezer, jenže za druhým slovem jsou mezery dvě. Co program vypíše?",
         "The translator splits a message on spaces, but there are two spaces after the second word. What does the program print?"),
        code("""
            const zprava = "12 5  7";
            const casti = zprava.split(" ");
            console.log(casti.length);
            console.log(casti[0] + casti[1]);
            console.log(Number(casti[0]) + Number(casti[1]));
            console.log(Number(casti[2]));
        """), "4\n125\n17\n0",
        hints=[("Mezi dvěma mezerami sousedí hranice. Vznikne tam kus, i když je prázdný.", "Two adjacent separators leave a piece between them, even an empty one."),
               ("Number(\"\") je nula. Spojení textů a sčítání čísel dělá stejné znaménko.", "Number(\"\") is zero. Joining texts and adding numbers use the same sign.")])

    js.program("r10_q06", "courier", ("Soupis nákladu", "The cargo list"),
        ("Kurýr přinese jeden řádek s položkami oddělenými čárkou. Okolo položek bývají mezery a mezi čárkami může být prázdno. Vypiš každou neprázdnou položku bez okolních mezer jako „1. název“, „2. název“ a tak dál, a na konec „Celkem: N“. Okraje ořízneš metodou trim().",
         "The courier brings one line of comma-separated items. Items may have spaces around them and some commas may have nothing between. Print every non-empty item, without the surrounding spaces, as „1. name“, „2. name“ and so on, then „Celkem: N“. Trim the edges with trim()."),
        starter=code("""
            const casti = readline().split(",");
            for (const cast of casti) {
                console.log(cast);
            }
        """),
        solution=code("""
            const casti = readline().split(",");
            let pocet = 0;
            for (const cast of casti) {
                const nazev = cast.trim();
                if (nazev !== "") {
                    pocet++;
                    console.log(`${pocet}. ${nazev}`);
                }
            }
            console.log(`Celkem: ${pocet}`);
        """),
        tests=[io("sůl, vosk ,, lano \n", "1. sůl\n2. vosk\n3. lano\nCelkem: 3\n"), io("med\n", "1. med\nCelkem: 1\n"),
               io("\n", "Celkem: 0\n", False), io(" , ,\n", "Celkem: 0\n", False), io("staré plachty,hřebíky\n", "1. staré plachty\n2. hřebíky\nCelkem: 2\n", False)],
        hints=[("Číslo před položkou se neřídí pořadím kusu v řádku, jen pořadím vypsaných.", "The number before an item follows printed items, not the position in the line."),
               ("Nejdřív ořízni, potom zjisti, jestli něco zbylo.", "Trim first, then check whether anything is left.")])

    js.program("r10_q07", "linker", ("Kurýrní trasa", "The courier's route"),
        ("První řádek říká, kolik úseků trasa má. Za ním jdou řádky „místo vzdálenost“ (místo je jedno slovo). Vypiš „Celkem: X“ a „Nejdelší úsek: místo“. Při shodě vyhrává dřívější úsek. Trasa bez úseků vypíše „Celkem: 0“ a „Nejdelší úsek: žádný“.",
         "The first line says how many legs the route has. Then follow lines „place distance“ (the place is one word). Print „Celkem: X“ and „Nejdelší úsek: place“. On a tie the earlier leg wins. A route with no legs prints „Celkem: 0“ and „Nejdelší úsek: žádný“."),
        starter=code("""
            const pocet = Number(readline());
            let celkem = 0;
            // Načti jednotlivé úseky.
        """),
        solution=code("""
            const pocet = Number(readline());
            let celkem = 0;
            let nejvic = 0;
            let kam = "žádný";
            for (let i = 0; i < pocet; i++) {
                const [misto, delka] = readline().split(" ");
                const metry = Number(delka);
                celkem += metry;
                if (i === 0 || metry > nejvic) {
                    nejvic = metry;
                    kam = misto;
                }
            }
            console.log(`Celkem: ${celkem}`);
            console.log(`Nejdelší úsek: ${kam}`);
        """),
        tests=[io("3\nmlýn 120\nbrod 300\nkaple 80\n", "Celkem: 500\nNejdelší úsek: brod\n"),
               io("2\nves 5\nles 5\n", "Celkem: 10\nNejdelší úsek: ves\n"),
               io("0\n", "Celkem: 0\nNejdelší úsek: žádný\n", False),
               io("1\ndvůr 0\n", "Celkem: 0\nNejdelší úsek: dvůr\n", False),
               io("3\na 1\nb 20\nc 3\n", "Celkem: 24\nNejdelší úsek: b\n", False)],
        hints=[("Kolik řádků ještě přijde, ti řekne první číslo.", "The first number tells you how many lines are still coming."),
               ("Celkem sbíráš průběžně. Nejdelší úsek si pamatuj i s jeho jménem.", "Add up as you go. Remember the longest leg together with its name.")])

    js.program("r10_q08", "gatekeeper", ("Objednávky u brány", "Orders at the gate"),
        ("Kováři posílají objednávky „zboží kusy“, dokud nepřijde řádek „konec“ (nebo nedojde vstup). Platná objednávka má právě dvě části a kusy jsou celé kladné číslo. Platnou vypiš hned jako „zboží: kusy“. Na konec vypiš „Odmítnuto: K“. Number.isInteger(x) řekne, jestli je x celé číslo.",
         "The smiths send orders „goods pieces“ until a line „konec“ arrives (or the input runs out). A valid order has exactly two parts and the pieces are a whole positive number. Print each valid one at once as „goods: pieces“. At the end print „Odmítnuto: K“. Number.isInteger(x) tells whether x is a whole number."),
        starter=code("""
            let radek = readline();
            let odmitnuto = 0;
            while (radek !== null) {
                console.log(radek);
                radek = readline();
            }
        """),
        solution=code("""
            let radek = readline();
            let odmitnuto = 0;
            while (radek !== null && radek !== "konec") {
                const casti = radek.split(" ");
                const kusy = Number(casti[1]);
                if (casti.length === 2 && Number.isInteger(kusy) && kusy > 0) {
                    console.log(`${casti[0]}: ${kusy}`);
                } else {
                    odmitnuto++;
                }
                radek = readline();
            }
            console.log(`Odmítnuto: ${odmitnuto}`);
        """),
        tests=[io("hřeby 40\nkleště dva\nkonec\n", "hřeby: 40\nOdmítnuto: 1\n"),
               io("lano 2\nvosk 0\nsůl 3 4\nkonec\nhák 1\n", "lano: 2\nOdmítnuto: 2\n"),
               io("kotva 2.5\npila -1\nmíza\n", "Odmítnuto: 3\n", False),
               io("", "Odmítnuto: 0\n", False),
               io("konec\n", "Odmítnuto: 0\n", False),
               io("uhlí 12\nsádlo 1\n", "uhlí: 12\nsádlo: 1\nOdmítnuto: 0\n", False)],
        hints=[("Hlídej tři věci zvlášť: počet částí, celé číslo, kladné číslo.", "Check three things separately: number of parts, whole number, positive number."),
               ("Cyklus skončí dvěma způsoby: přijde konec, nebo vstup dojde. Obě podmínky patří do hlavičky.", "The loop ends in two ways: the word arrives or the input ends. Both conditions belong in the loop header.")])

    js.program("r10_boss", "gatekeeper", ("Zkouška: váha u brány", "Trial: the scales at the gate"),
        ("Na prvním řádku jsou váhy vozů u brány oddělené mezerou (řádek může být prázdný). Další řádky jsou příkazy, dokud vstup neskončí: „pridej V“ přidá vůz s váhou V, „nad M“ vypíše počet vozů těžších než M, „soucet“ vypíše součet vah, „nejtezsi“ nejvyšší váhu nebo „-“, když žádný vůz není. Na cokoli jiného odpověz „neznámý příkaz“. Když za příkazem pridej nebo nad chybí konečné číslo, vypiš „chybné číslo“ a nic nepřidávej.",
         "The first line holds the weights of the wagons at the gate, separated by spaces (the line may be empty). The following lines are commands until the input ends: „pridej V“ adds a wagon of weight V, „nad M“ prints how many wagons are heavier than M, „soucet“ prints the sum of weights, „nejtezsi“ the largest weight or „-“ when there is no wagon. Answer anything else with „neznámý příkaz“. When pridej or nad is not followed by a finite number, print „chybné číslo“ and add nothing."),
        starter=code("""
            const prvni = readline();
            const vahy = [];
            // Naplň vahy a potom zpracuj příkazy.
        """),
        solution=code("""
            const prvni = readline();
            const vahy = [];
            for (const kus of prvni.split(" ")) {
                if (kus !== "") {
                    vahy.push(Number(kus));
                }
            }

            function soucet() {
                let celkem = 0;
                for (const vaha of vahy) {
                    celkem += vaha;
                }
                return celkem;
            }

            function nejtezsi() {
                if (vahy.length === 0) {
                    return "-";
                }
                let nejvic = vahy[0];
                for (const vaha of vahy) {
                    nejvic = Math.max(nejvic, vaha);
                }
                return nejvic;
            }

            let radek = readline();
            while (radek !== null) {
                const [slovo, hodnota] = radek.split(" ");
                if (slovo === "pridej" || slovo === "nad") {
                    const cislo = Number(hodnota);
                    if (hodnota === undefined || hodnota.trim() === "" || !Number.isFinite(cislo)) {
                        console.log("chybné číslo");
                    } else if (slovo === "pridej") {
                        vahy.push(cislo);
                    } else {
                        let pocet = 0;
                        for (const vaha of vahy) {
                            if (vaha > cislo) {
                                pocet++;
                            }
                        }
                        console.log(pocet);
                    }
                } else if (slovo === "soucet") {
                    console.log(soucet());
                } else if (slovo === "nejtezsi") {
                    console.log(nejtezsi());
                } else {
                    console.log("neznámý příkaz");
                }
                radek = readline();
            }
        """),
        tests=[io("40 15 62\nsoucet\nnad 39\nnejtezsi\n", "117\n2\n62\n"),
               io("5\npridej 9\nnejtezsi\nzvaz\n", "9\nneznámý příkaz\n"),
               io("\nnejtezsi\nsoucet\nnad 1\n", "-\n0\n0\n", False),
               io("3 3\nnad 3\npridej tuna\nsoucet\n", "0\nchybné číslo\n6\n", False),
               io("8\nnad\npridej 2\nnad 2\n", "chybné číslo\n1\n", False),
               io("-4 -9\nnejtezsi\nsoucet\n", "-4\n-13\n", False),
               io("\npridej \nnad \npridej Infinity\nnejtezsi\n", "chybné číslo\nchybné číslo\nchybné číslo\n-\n", False),
               io("10 20\n", "", False)],
        hints=[("Prázdný první řádek rozdělený podle mezery dá jeden prázdný kus. Nesmí z něj vzniknout vůz.", "An empty first line split on spaces gives one empty piece. It must not become a wagon."),
               ("Rozděl si práci: načti váhy, pak v cyklu čti příkaz a rozhodni podle prvního slova.", "Split the work: read the weights, then in a loop read a command and decide by its first word.")])

    # ---- malé úlohy polních úkolů

    js.field(10, ("Řádek má dvě čísla oddělená mezerou. Vrať jejich součet.", "The line holds two numbers separated by a space. Return their sum."),
        entry="soucet",
        starter='function soucet(radek) {\n    const [a, b] = radek.split(" ");\n    return a + b;\n}\n',
        solution='function soucet(radek) {\n    const [a, b] = radek.split(" ");\n    return Number(a) + Number(b);\n}\n',
        tests=[show(["3 4"], 7), show(["10 5"], 15), hide(["0 0"], 0), hide(["-2 9"], 7)])
    js.field(10, ("Doplň oddělovač: vrať počet položek v řádku, kde jsou položky oddělené čárkou.", "Fill in the separator: return the number of items in a line where items are separated by commas."),
        entry="polozek",
        starter="function polozek(radek) {\n    return radek.split(____).length;\n}\n",
        solution='function polozek(radek) {\n    return radek.split(",").length;\n}\n',
        tests=[show(["sůl,vosk,med"], 3), show(["lano"], 1), hide(["a,b c,d"], 3), hide([",a"], 2)])
    js.field(10, ("Čas je napsaný jako „hodiny:minuty“. Vrať, kolik je to minut od půlnoci.", "Time is written as „hours:minutes“. Return how many minutes that is since midnight."),
        entry="minuty",
        starter='function minuty(cas) {\n    const [h, m] = cas.split(":");\n    return Number(h) + Number(m);\n}\n',
        solution='function minuty(cas) {\n    const [h, m] = cas.split(":");\n    return Number(h) * 60 + Number(m);\n}\n',
        tests=[show(["1:05"], 65), show(["12:00"], 720), hide(["0:00"], 0), hide(["23:59"], 1439)])
    js.field(10, ("Vrať číslo ze vstupu. Když text číslem není, vrať -1.", "Return the number from the input. If the text is not a number, return -1."),
        entry="hodnota",
        starter="function hodnota(text) {\n    return Number(text);\n}\n",
        solution="function hodnota(text) {\n    const n = Number(text);\n    return Number.isNaN(n) ? -1 : n;\n}\n",
        tests=[show(["42"], 42), show(["osm"], -1), hide(["3.5"], 3.5), hide(["4x"], -1)])
    js.field(10, ("Uživatel píše kolem jména mezery. Vrať pozdrav „Ahoj, jméno!“ bez nich.", "The user types spaces around the name. Return „Ahoj, name!“ without them."),
        entry="pozdrav",
        starter="function pozdrav(jmeno) {\n    return `Ahoj, ${jmeno}!`;\n}\n",
        solution="function pozdrav(jmeno) {\n    return `Ahoj, ${jmeno.trim()}!`;\n}\n",
        tests=[show(["  Eva "], "Ahoj, Eva!"), show(["Jan"], "Ahoj, Jan!"), hide(["   "], "Ahoj, !"), hide([" Jan Kos"], "Ahoj, Jan Kos!")])
