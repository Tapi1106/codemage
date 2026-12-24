"""JavaScript, oblast 4: Město Funkcí. Funkce, výchozí parametry, =>, rozsah platnosti, uzávěry a rekurze."""
from kit import code, hide, io, rule, show

BEZ_CYKLU = [rule(r"\b(?:(?:for|while)\s*\(|do\s*\{)", "Tady se pracuje bez cyklů, použij rekurzi.", "No loops here, use recursion.")]


def fill(js):
    js.demo("r4_d1", "librarian", ("Ukázka: malé funkce", "Demo: small functions"),
        ("Lexa ti ukáže, jak se velká práce skládá z menších funkcí. Parametr může mít výchozí hodnotu a šipka => zapíše krátkou funkci. Spusť ukázku a zkus volat pozdrav s jiným titulem.",
         "Lexa shows you how big work is built from small functions. A parameter may have a default value and the arrow => writes a short function. Run the demo and try calling pozdrav with a different title."),
        code("""
            function pozdrav(jmeno, titul = "čtenáři") {
                return `Vítej, ${titul} ${jmeno}.`;
            }

            const dvojnasobek = (x) => x * 2;

            console.log(pozdrav("Orme"));
            console.log(pozdrav("Lexo", "knihovnice"));
            console.log(dvojnasobek(21));
        """))

    js.program("r4_program", None, ("Kouzlo bez magie: pokuta v knihovně", "A spell without magic: a library fine"),
        ("Program dostane dva řádky: počet dní zpoždění a pokutu za den. readline() přečte jeden řádek jako text a Number(...) z něj udělá číslo. Vypiš Pokuta: N gr., kde N je celková výše pokuty. Když je dní nula, vypiš jen Nic nedlužíš.",
         "The program reads two lines: days late and the fine per day. readline() reads one line as text and Number(...) turns it into a number. Print Pokuta: N gr., where N is the total fine. If there are zero days, print only Nic nedlužíš."),
        starter=code("""
            const dny = readline();
            const zaDen = readline();
        """),
        solution=code("""
            const dny = Number(readline());
            const zaDen = Number(readline());

            if (dny === 0) {
                console.log("Nic nedlužíš.");
            } else {
                console.log(`Pokuta: ${dny * zaDen} gr.`);
            }
        """),
        tests=[io("3\n2\n", "Pokuta: 6 gr.\n"), io("0\n5\n", "Nic nedlužíš.\n"), io("1\n1\n", "Pokuta: 1 gr.\n", False), io("10\n0\n", "Pokuta: 0 gr.\n", False)],
        hints=[("Text z readline nejdřív převeď na číslo, jinak s ním počítat nebudeš tak, jak čekáš.", "Turn the text from readline into a number first, or it will not behave as you expect."),
               ("Nulové zpoždění řeš zvlášť, je to jiná věta.", "Handle zero days separately, it is a different sentence.")])

    js.predict("r4_q01", "messenger", ("Předpověz: vzkaz po poslu", "Predict: a message by courier"),
        ("Do funkce jde jen kopie čísla. Změna parametru se ven nepromítne, ledaže funkce výsledek vrátí a někdo ho uloží. Co se vypíše?",
         "Only a copy of a number goes into a function. Changing the parameter does not reach outside unless the function returns the result and someone stores it. What gets printed?"),
        code("""
            function pridej(vzkazy) {
                vzkazy = vzkazy + 10;
                console.log(vzkazy);
            }

            function doruc(vzkazy) {
                return vzkazy + 1;
            }

            let vTasce = 5;
            pridej(vTasce);
            console.log(vTasce);
            vTasce = doruc(vTasce);
            console.log(vTasce);
        """), "15\n5\n6",
        hints=[("Co se stane s proměnnou vTasce, když funkce přepíše svůj parametr?", "What happens to vTasce when the function overwrites its parameter?"),
               ("Vrácenou hodnotu si musí někdo uložit, jinak zmizí.", "Someone has to store a returned value or it is lost.")])

    js.write("r4_q02", "alchemist", ("Napiš: dávka nápoje", "Write: a batch of potion"),
        ("Byliny stojí 7 grošů za kus, destilát 4. Obchod účtuje obě položky zvlášť a každou zaokrouhlí nahoru na celé desítky. Pomocná funkce zaokrouhli už hotová je. Vrať součet obou.",
         "Herbs cost 7 groats each, distillate 4. The shop bills the two items separately and rounds each up to a whole ten. The helper zaokrouhli is ready. Return the total of both."),
        entry="cenaDavky",
        starter=code("""
            function zaokrouhli(castka) {
                return Math.trunc((castka + 9) / 10) * 10;
            }

            function cenaDavky(byliny, destilat) {
                return 0;
            }
        """),
        solution=code("""
            function zaokrouhli(castka) {
                return Math.trunc((castka + 9) / 10) * 10;
            }

            function cenaDavky(byliny, destilat) {
                return zaokrouhli(byliny * 7) + zaokrouhli(destilat * 4);
            }
        """),
        tests=[show([3, 5], 50), show([1, 1], 20), hide([0, 0], 0, "prázdný nákup"), hide([10, 0], 70, "přesně na desítku"), hide([2, 3], 40)],
        hints=[("Pomocnou funkci zavolej dvakrát, pro každou položku zvlášť.", "Call the helper twice, once for each item."),
               ("Funkce vrací hodnotu, takže její volání jde sčítat jako číslo.", "A function returns a value, so a call can be added like a number.")])

    js.fix("r4_q03", "architect", ("Oprav: plocha bez návratu", "Fix: an area that returns nothing"),
        ("Architekt počítá dlaždice: plocha místnosti krát čtyři. Funkce plocha počítá správně, ale výsledek se cestou ztratí a vyjde NaN. Najdi chybu.",
         "The architect counts tiles: the room area times four. The function plocha multiplies correctly, but the result is lost on the way and comes out as NaN. Find the bug."),
        entry="dlazdice",
        starter=code("""
            function plocha(sirka, delka) {
                sirka * delka;
            }

            function dlazdice(sirka, delka) {
                return plocha(sirka, delka) * 4;
            }
        """),
        solution=code("""
            function plocha(sirka, delka) {
                return sirka * delka;
            }

            function dlazdice(sirka, delka) {
                return plocha(sirka, delka) * 4;
            }
        """),
        tests=[show([2, 3], 24), show([1, 1], 4), hide([0, 9], 0, "nulová šířka"), hide([5, 5], 100)],
        hints=[("Co dostane volající z funkce plocha?", "What does the caller get from plocha?"),
               ("Funkce bez return vrací undefined, i když uvnitř něco spočítá.", "A function without return gives back undefined even if it computes something inside.")])

    js.predict("r4_q04", "librarian", ("Předpověz: tři knihy se stejným jménem", "Predict: three books with one name"),
        ("Každý blok { } si může založit vlastní proměnnou se stejným jménem. Vnitřní tu vnější jen zakryje. Co se vypíše?",
         "Every { } block can create its own variable with the same name. The inner one only hides the outer. What gets printed?"),
        code("""
            let kniha = "Atlas";

            function ukaz() {
                const kniha = "Bylinář";
                console.log(kniha);
            }

            function prepis() {
                kniha = "Deník";
            }

            ukaz();
            console.log(kniha);
            if (kniha === "Atlas") {
                const kniha = "Cestopis";
                console.log(kniha);
            }
            prepis();
            console.log(kniha);
        """), "Bylinář\nAtlas\nCestopis\nDeník",
        hints=[("U každého přiřazení se zeptej, které proměnné patří.", "At every assignment ask which variable it belongs to."),
               ("Jen přiřazení bez let a const sahá na proměnnou zvenku.", "Only an assignment without let or const reaches the outer variable.")])

    js.blanks("r4_q05", "messenger", ("Doplň: od koho je dopis", "Fill in: who the letter is from"),
        ("Posel skládá oslovení. Kdo neuvede odesílatele, píše z pošty a spěch je normálně vypnutý. Se spěchem končí text vykřičníkem, jinak tečkou. Doplň výchozí hodnoty.",
         "The messenger composes a line. Without a sender it comes from the post (pošty), and urgency is off by default. When urgent the text ends with an exclamation mark, otherwise a full stop. Fill in the defaults."),
        entry="dopis",
        starter=code("""
            function dopis(komu, od = ____, spech = ____) {
                return `${komu} od ${od}${spech ? "!" : "."}`;
            }
        """),
        solution=code("""
            function dopis(komu, od = "pošty", spech = false) {
                return `${komu} od ${od}${spech ? "!" : "."}`;
            }
        """),
        tests=[show(["Lexa"], "Lexa od pošty."), show(["Orm", "Rady"], "Orm od Rady."), hide(["Vela", "Rady", True], "Vela od Rady!", "spěšný dopis"), hide(["Runa", "pošty"], "Runa od pošty.")],
        hints=[("Výchozí hodnota platí, jen když volající argument vynechá.", "A default is used only when the caller leaves the argument out."),
               ("Text patří do uvozovek, pravda a nepravda bez nich.", "Text goes in quotes, true and false do not.")])

    js.blanks("r4_q06", "scribe", ("Doplň: stránky z archů", "Fill in: pages from sheets"),
        ("Písař skládá knihu z archů. Z jednoho archu je 8 listů, každý list má 2 stránky a k tomu přibudou 2 stránky desek. Doplň šipku a argument.",
         "The scribe builds a book from sheets. One sheet gives 8 leaves, each leaf has 2 pages and 2 pages of cover are added. Fill in the arrow and the argument."),
        entry="stranky",
        starter=code("""
            const stran = (listy) ____ listy * 2;

            function stranky(archy) {
                return stran(____) + 2;
            }
        """),
        solution=code("""
            const stran = (listy) => listy * 2;

            function stranky(archy) {
                return stran(archy * 8) + 2;
            }
        """),
        tests=[show([1], 18), show([3], 50), hide([0], 2, "jen desky"), hide([10], 162)],
        hints=[("Kolik listů pošleš funkci stran?", "How many leaves do you send to stran?"),
               ("Šipka => odděluje parametry od výsledku.", "The arrow => separates the parameters from the result.")])

    js.write("r4_q07", "scribe", ("Napiš: kolik kalamářů", "Write: how many inkwells"),
        ("Do jednoho kalamáře jde inkoust na 100 řádků. Písař vypisuje knihu, Počet řádků na stránku dostaneš jako druhý argument. Když chybí, počítej 24 řádků na stránku. Vrať, kolik kalamářů potřebuje, i když poslední vyčerpá jen z části.",
         "One inkwell holds enough for 100 lines. The scribe copies a book, The second argument is the number of lines per page. Use 24 if it is omitted. Return how many inkwells are needed, counting a partly used one."),
        entry="kalamare",
        starter=code("""
            function kalamare(stran, radkuNaStrane) {
                return 0;
            }
        """),
        solution=code("""
            function kalamare(stran, radkuNaStrane = 24) {
                return Math.trunc((stran * radkuNaStrane + 99) / 100);
            }
        """),
        tests=[show([10], 3), show([4, 25], 1), hide([0], 0, "prázdná kniha"), hide([1, 101], 2, "jeden řádek navíc"), hide([25], 6)],
        hints=[("Chybějící druhý argument má mít rozumnou výchozí hodnotu.", "A missing second argument should get a sensible default."),
               ("Nedokončený kalamář se počítá, takže zaokrouhluj nahoru.", "A partly used inkwell counts, so round up.")])

    js.predict("r4_q08", "architect", ("Předpověz: dvě počítadla", "Predict: two counters"),
        ("Funkce, která vrací jinou funkci, jí nechá přístup ke své proměnné. Vrácené funkci s přístupem k okolním proměnným se říká uzávěr. Každé volání pocitadlo založí vlastní proměnnou n. Co se vypíše?",
         "A function that returns another function lets it keep access to its variable. The returned function and the variables it can access form a closure. Each call to pocitadlo creates its own variable n. What gets printed?"),
        code("""
            function pocitadlo(start) {
                let n = start;
                return () => {
                    n++;
                    return n;
                };
            }

            const veze = pocitadlo(0);
            const mosty = pocitadlo(10);

            console.log(veze());
            console.log(veze());
            console.log(mosty());
            console.log(veze());
        """), "1\n2\n11\n3",
        hints=[("Mají veze a mosty společnou proměnnou n?", "Do veze and mosty share the variable n?"),
               ("Každé zavolání pocitadlo založí nové n, které si vrácená funkce pamatuje.", "Every call of pocitadlo creates a new n that the returned function remembers.")])

    js.write("r4_q09", "alchemist", ("Napiš: destilace na kapku", "Write: distilling down to a drop"),
        ("Každá destilace nechá jen polovinu kapek, zlomek se ztratí. Vrať, kolik destilací proběhne, než zbude nejvýš jedna kapka. Spočítej to rekurzí, bez cyklů.",
         "Each distillation keeps only half of the drops, the fraction is lost. Return how many distillations happen before at most one drop is left. Use recursion, no loops."),
        entry="destilace",
        starter=code("""
            function destilace(kapky) {
                return 0;
            }
        """),
        solution=code("""
            function destilace(kapky) {
                if (kapky <= 1) {
                    return 0;
                }
                return 1 + destilace(Math.trunc(kapky / 2));
            }
        """),
        tests=[show([8], 3), show([20], 4), hide([1], 0, "už jen kapka"), hide([0], 0, "prázdná baňka"), hide([3], 1)],
        avoid=BEZ_CYKLU,
        hints=[("Kdy už není co dělat? To je tvůj konec.", "When is there nothing left to do? That is your stop."),
               ("Jedna destilace a potom stejná úloha s menším počtem kapek.", "One distillation and then the same problem with fewer drops.")])

    js.fix("r4_q10", "messenger", ("Oprav: posel, který minul bránu", "Fix: the courier who missed the gate"),
        ("Posel jde po úsecích dlouhých 3 míle a počítá, kolik jich projde k cíli. Jeho rekurze ale u vzdáleností, které nejsou násobkem tří, nikdy neskončí.",
         "The courier walks stretches of 3 miles and counts how many are needed to arrive. His recursion never ends when the distance is not a multiple of three."),
        entry="useky",
        starter=code("""
            function useky(mile) {
                if (mile === 0) {
                    return 0;
                }
                return 1 + useky(mile - 3);
            }
        """),
        solution=code("""
            function useky(mile) {
                if (mile <= 0) {
                    return 0;
                }
                return 1 + useky(mile - 3);
            }
        """),
        tests=[show([9], 3), show([10], 4), hide([0], 0, "už tam jsi"), hide([1], 1, "kratší než úsek")],
        hints=[("Vypiš si, jakými hodnotami posel projde pro 10 mil.", "Write down the values the courier goes through for 10 miles."),
               ("Koncová podmínka musí chytit i hodnoty, které nulu přeskočí.", "The base case must also catch values that jump over zero.")])

    js.write("r4_q11", "architect", ("Napiš: zrcadlová věž", "Write: the mirrored tower"),
        ("Architekt čísluje patra věže dolů a zase nahoru: pro n = 3 vyjde text 3 2 1 2 3. Vrať ho, čísla odděl mezerou. Pro 0 vrať prázdný text. Použij rekurzi.",
         "The architect numbers the floors down and back up: for n = 3 the text is 3 2 1 2 3. Return it with numbers separated by spaces. Return an empty text for 0. Use recursion."),
        entry="vez",
        starter=code("""
            function vez(n) {
                return "";
            }
        """),
        solution=code("""
            function vez(n) {
                if (n <= 0) {
                    return "";
                }
                if (n === 1) {
                    return "1";
                }
                return `${n} ${vez(n - 1)} ${n}`;
            }
        """),
        tests=[show([3], "3 2 1 2 3"), show([1], "1"), hide([0], "", "žádná věž"), hide([2], "2 1 2"), hide([5], "5 4 3 2 1 2 3 4 5")],
        avoid=BEZ_CYKLU,
        hints=[("Text pro n je číslo n, uvnitř text pro menší věž a zase n.", "The text for n is n, the text for a smaller tower inside, and n again."),
               ("Koncový případ je jediné patro, to se neopakuje dvakrát.", "The base case is a single floor, it is not written twice.")])

    js.modify("r4_q12", "scribe", ("Uprav: razítko s písmenem", "Modify: a stamp with a letter"),
        ("Razítko si pamatuje, kolikátý lístek razí, a funkce otiskni jich vytiskne daný počet. Uprav ji, aby číslovala od hodnoty od a před číslem stálo písmeno a pomlčka, třeba A-5 A-6 A-7.",
         "The stamp remembers how many slips it has marked and otiskni prints a given number of them. Change it to number from od and to put a letter and a hyphen before the number, such as A-5 A-6 A-7."),
        entry="otiskni",
        starter=code("""
            function razitko() {
                let cislo = 0;
                return () => {
                    cislo++;
                    return `${cislo}`;
                };
            }

            function otiskni(pismeno, od, kolik) {
                const dalsi = razitko();
                let radek = "";
                for (let i = 0; i < kolik; i++) {
                    if (i > 0) {
                        radek += " ";
                    }
                    radek += dalsi();
                }
                return radek;
            }
        """),
        solution=code("""
            function razitko(pismeno, od) {
                let cislo = od - 1;
                return () => {
                    cislo++;
                    return `${pismeno}-${cislo}`;
                };
            }

            function otiskni(pismeno, od, kolik) {
                const dalsi = razitko(pismeno, od);
                let radek = "";
                for (let i = 0; i < kolik; i++) {
                    if (i > 0) {
                        radek += " ";
                    }
                    radek += dalsi();
                }
                return radek;
            }
        """),
        tests=[show(["A", 5, 3], "A-5 A-6 A-7"), show(["K", 1, 1], "K-1"), hide(["B", 9, 0], "", "nic k tištění"), hide(["Z", 0, 2], "Z-0 Z-1", "od nuly")],
        hints=[("Razítko potřebuje dvě věci navíc, a to už při svém vzniku.", "The stamp needs two extra things, right when it is created."),
               ("Funkce uvnitř vidí parametry té vnější, i když ta už skončila.", "The inner function sees the outer parameters even after the outer one has returned.")])

    js.hack("r4_q13", "librarian", ("Cvičný hack: padající police", "Practice hack: the falling shelves"),
        ("Lexa na tebe shodí regál: každé patro přidá pět poškození a funkce si volá sama sebe. Změň jen řádek s [EDIT] tak, aby nespadlo nic.",
         "Lexa tips a shelf on you: every level adds five damage and the function calls itself. Change only the [EDIT] line so that nothing falls."),
        "regal",
        code("""
            function pad(patro) {
                if (patro <= 0) {
                    return 0;
                }
                return 5 + pad(patro - 1);
            }

            function regal(t, knihovnice) {
                const patra = 3;   // [EDIT]
                return { hit: true, damage: pad(patra), element: Element.EARTH, target: t };
            }
        """),
        code("""
            function pad(patro) {
                if (patro <= 0) {
                    return 0;
                }
                return 5 + pad(patro - 1);
            }

            function regal(t, knihovnice) {
                const patra = 0;   // [EDIT]
                return { hit: true, damage: pad(patra), element: Element.EARTH, target: t };
            }
        """), points=2,
        hints=[("Kolik pater funkce projde, než dojde na konec?", "How many levels does the function go through before it reaches the end?"),
               ("Koncová podmínka rekurze říká, kdy už nic nepřibude.", "The base case says when nothing more is added.")])

    # ---- malé úlohy polních úkolů

    js.field(4, ("Vrať dvojnásobek čísla pomocí šipkové funkce.", "Return twice the number using an arrow function."),
        entry="zdvoj",
        starter="const zdvoj = (x) => {\n    x * 2;\n};\n",
        solution="const zdvoj = (x) => {\n    return x * 2;\n};\n",
        tests=[show([4], 8), show([0], 0), hide([-3], -6)])
    js.field(4, ("Bez druhého argumentu se přičte jednička.", "Without a second argument, add one."),
        entry="pricti",
        starter="function pricti(a, b) {\n    return a + b;\n}\n",
        solution="function pricti(a, b = 1) {\n    return a + b;\n}\n",
        tests=[show([4], 5), show([4, 6], 10), hide([0], 1)])
    js.field(4, ("Faktoriál: součin čísel od 1 do n, pro 0 je 1.", "Factorial: the product of 1 to n, and 1 for 0."),
        entry="faktorial",
        starter="function faktorial(n) {\n    if (n === 0) {\n        return 0;\n    }\n    return n * faktorial(n - 1);\n}\n",
        solution="function faktorial(n) {\n    if (n === 0) {\n        return 1;\n    }\n    return n * faktorial(n - 1);\n}\n",
        tests=[show([3], 6), show([5], 120), hide([0], 1)])
    js.field(4, ("Vrať plochu čtverce se stranou a, k tomu použij funkci obdelnik.", "Return the area of a square of side a using the function obdelnik."),
        entry="ctverec",
        starter="function obdelnik(a, b) {\n    return a * b;\n}\n\nfunction ctverec(a) {\n    return obdelnik(a);\n}\n",
        solution="function obdelnik(a, b) {\n    return a * b;\n}\n\nfunction ctverec(a) {\n    return obdelnik(a, a);\n}\n",
        tests=[show([3], 9), show([10], 100), hide([0], 0)])
    js.field(4, ("Sečti cifry kladného čísla rekurzí.", "Add up the digits of a positive number recursively."),
        entry="cifry",
        starter="function cifry(n) {\n    if (n === 0) {\n        return 0;\n    }\n    return (n % 10) + cifry(n / 10);\n}\n",
        solution="function cifry(n) {\n    if (n === 0) {\n        return 0;\n    }\n    return (n % 10) + cifry(Math.trunc(n / 10));\n}\n",
        tests=[show([123], 6), show([7], 7), hide([1000], 1)])
    js.field(4, ("Funkce má vrátit, o kolik se liší dvě čísla, vždy kladně.", "Return how much two numbers differ, always as a positive value."),
        entry="rozdil",
        starter="function rozdil(a, b) {\n    const d = a - b;\n    return d;\n}\n",
        solution="function rozdil(a, b) {\n    const d = a - b;\n    return d < 0 ? -d : d;\n}\n",
        tests=[show([9, 4], 5), show([2, 8], 6), hide([3, 3], 0)])
