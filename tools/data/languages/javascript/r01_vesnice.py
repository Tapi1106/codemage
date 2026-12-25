"""JavaScript, oblast 1: Vesnice Proměnných. let, const, čísla, dělení, Math.trunc, zbytek a šablonový text."""
from kit import code, hide, show


def fill(js):
    js.blanks("r1_q01", "elder", ("Daň z každé chalupy", "A levy from every cottage"),
        ("Do truhly stařešiny přibude z každé chalupy stejný obnos. Každá chalupa přispěje třemi zlaťáky. Funkce dostane počet chalup a dosavadní obsah pokladnice. Vrať, kolik v ní bude po výběru. Do proměnné založené pomocí const už nepřiřadíš jinou hodnotu. Doplň znaménko.",
         "Every cottage adds the same sum to the elder's chest. Each cottage contributes three gold coins. The function takes the number of cottages and the current balance. Return how much it holds after collecting. You cannot assign another value to a variable declared with const. Fill in the operator."),
        entry="pokladnice",
        starter=code("""
            function pokladnice(chalupy, uloha) {
                const zChalupy = 3;
                return uloha + chalupy ____ zChalupy;
            }
        """),
        solution=code("""
            function pokladnice(chalupy, uloha) {
                const zChalupy = 3;
                return uloha + chalupy * zChalupy;
            }
        """),
        tests=[show([8, 5], 29), show([2, 0], 6), hide([0, 10], 10, "žádná chalupa")],
        hints=[("Kolik peněz dá dohromady deset chalup, když každá dá tři?", "How much do ten cottages give together if each gives three?"),
               ("Stejná částka od každé chalupy se počítá násobením.", "The same amount from every cottage is counted by multiplying.")],
        scene=("Stařešina zaklapne truhlu: leží v ní {result} zlaťáků.", "The elder shuts the chest: it holds {result} coins.",
               "Stařešina přepočítá truhlu a vyjde mu {result}. To nesedí.", "The elder recounts the chest and gets {result}. That does not add up."))

    js.demo("r1_e1", "teacher", ("Ukázka: tři způsoby dělení", "Demo: three ways to divide"),
        ("Spusť program a porovnej řádky. Znak / dělí i s desetinami, Math.trunc z výsledku usekne desetinnou část a % vrátí zbytek. Zpětné uvozovky vloží do textu hodnotu přes ${…}. Zkus čísla přepsat.",
         "Run the program and compare the lines. The / sign keeps the fraction, Math.trunc cuts it off and % gives the remainder. Backticks put a value into text with ${…}. Try changing the numbers."),
        code("""
            const jablka = 23;
            const deti = 4;

            console.log(jablka / deti);
            console.log(Math.trunc(jablka / deti));
            console.log(jablka % deti);
            console.log(`Na každé vyjde ${Math.trunc(jablka / deti)} jablek.`);
        """))

    js.predict("r1_e2", "baker", ("Předpověz: preclíky na šňůře", "Predict: pretzels on a string"),
        ("Pekař navléká preclíky po šesti na šňůru. Co program vypíše?",
         "The baker threads pretzels onto strings of six. What does the program print?"),
        code("""
            const precliky = 27;
            const naSnure = 6;

            console.log(Math.trunc(precliky / naSnure));
            console.log(precliky % naSnure);
            console.log(precliky / naSnure);
        """), "4\n3\n4.5",
        hints=[("Kolik šňůr bude úplně plných a kolik preclíků zbude?", "How many strings will be completely full, and how many pretzels are left?"),
               ("Math.trunc zahodí desetinnou část, obyčejné / ji nechá.", "Math.trunc drops the fraction, plain / keeps it.")])

    js.modify("r1_e3", "smith", ("Uprav: podkovy pro koně", "Modify: horseshoes for horses"),
        ("Kovář počítá, kolik podkov přitluče z dané hromádky hřebíků, na jednu jich padne šest. Teď chce vědět, kolik celých koní obuje. Kůň potřebuje čtyři podkovy. Neúplný kůň se nepočítá.",
         "The smith counts how many horseshoes a pile of nails can fix, six nails each. Now he wants to know how many whole horses he can shoe. A horse needs four shoes. A half-shod horse does not count."),
        entry="kone",
        starter=code("""
            function kone(hrebiky) {
                const naPodkovu = 6;
                return Math.trunc(hrebiky / naPodkovu);
            }
        """),
        solution=code("""
            function kone(hrebiky) {
                const naPodkovu = 6;
                const naKone = naPodkovu * 4;
                return Math.trunc(hrebiky / naKone);
            }
        """),
        tests=[show([50], 2), show([24], 1), hide([23], 0, "o hřebík míň"), hide([0], 0, "prázdný pytlík"), hide([240], 10)],
        hints=[("Nejdřív spočítej, kolik hřebíků spolkne jeden celý kůň.", "First work out how many nails one whole horse takes."),
               ("Dělit můžeš i jménem, které vzniklo z jiných dvou čísel.", "You can divide by a name built from two other numbers.")])

    js.blanks("r1_e4", "merchant", ("Doplň: cesta na trh", "Fill in: the road to market"),
        ("Obchodník počítá cestu na trh v minutách, ale na cedulku chce hodiny a minuty. Ze 135 má vzniknout text 2 h 15 min. Doplň obě prázdná místa.",
         "The merchant counts the trip in minutes, but the sign needs hours and minutes. 135 should become the text 2 h 15 min. Fill in both gaps."),
        entry="cas",
        starter=code("""
            function cas(minuty) {
                const hodiny = Math.____(minuty / 60);
                const zbytek = minuty ____ 60;
                return `${hodiny} h ${zbytek} min`;
            }
        """),
        solution=code("""
            function cas(minuty) {
                const hodiny = Math.trunc(minuty / 60);
                const zbytek = minuty % 60;
                return `${hodiny} h ${zbytek} min`;
            }
        """),
        tests=[show([135], "2 h 15 min"), show([60], "1 h 0 min"), hide([45], "0 h 45 min", "kratší než hodina"), hide([0], "0 h 0 min", "nulová cesta")],
        hints=[("První mezera zahodí desetinnou část, druhá vezme to, co se do celých hodin nevešlo.", "The first gap drops the fraction, the second takes what did not fit into whole hours."),
               ("Zbytek po dělení 60 jsou minuty navíc.", "The remainder after dividing by 60 is the extra minutes.")])

    js.parsons("r1_e5", "villager", ("Seřaď: jablka pro děti", "Put in order: apples for the children"),
        ("Vesničanka rozdělí jablka dětem po stejných dílech a zbytek hodí do koláče. Funkce vrátí text jako každé 4, koláč 2. Seřaď řádky, dva nepatří nikam.",
         "The villager shares apples equally among the children and the rest goes into a pie. The function returns text like each 4, pie 2 (in Czech: každé 4, koláč 2). Order the lines, two do not belong."),
        entry="rozdel",
        lines=["function rozdel(jablka, deti) {", "    const kazde = Math.trunc(jablka / deti);", "    const zbytek = jablka % deti;",
               "    return `každé ${kazde}, koláč ${zbytek}`;", "}"],
        distractors=["    const kazde = jablka / deti;", '    return "každé ${kazde}, koláč ${zbytek}";'],
        tests=[show([14, 3], "každé 4, koláč 2"), show([9, 3], "každé 3, koláč 0"), hide([2, 5], "každé 0, koláč 2", "málo jablek"), hide([21, 1], "každé 21, koláč 0", "jedno dítě")],
        hints=[("Každé dítě dostane jen celá jablka.", "Every child only gets whole apples."),
               ("Hodnota se do textu vloží jen ve zpětných uvozovkách.", "A value is put into text only inside backticks.")])

    js.write("r1_q02", "villager", ("Vajíčka na prodej", "Eggs for sale"),
        ("Vesničanka má slepice a každá snese denně jedno vejce. Dvě vejce denně nechá doma, zbytek nosí na trh. Vrať, kolik vajec prodá za daný počet dní. Slepice jsou vždy aspoň dvě.",
         "The villager's hens lay one egg each per day. She keeps two eggs a day at home and takes the rest to market. Return how many eggs she sells over the given number of days. There are always at least two hens."),
        entry="prodane",
        starter=code("""
            function prodane(slepice, dny) {
                // kolik vajec jde na trh za den, a za všechny dny?
                return 0;
            }
        """),
        solution=code("""
            function prodane(slepice, dny) {
                const zaDen = slepice - 2;
                return zaDen * dny;
            }
        """),
        tests=[show([7, 5], 25), show([12, 1], 10), hide([2, 10], 0, "všechno sní doma"), hide([5, 0], 0, "žádný den")],
        hints=[("Nejdřív jeden den: kolik vajec zbude na trh?", "Take one day first: how many eggs are left for market?"),
               ("Denní počet pojmenuj a pak ho vynásob počtem dní.", "Give the daily count a name, then multiply it by the number of days.")],
        scene=("Vesničanka odnáší na trh {result} vajec v proutěném koši.", "The villager carries {result} eggs to market in a wicker basket.",
               "V koši je {result} vajec a vesničanka kroutí hlavou.", "The basket holds {result} eggs and the villager shakes her head."),
        similar=(("Mléko od koz", "Milk from the goats"), "function mleko(kozy, dny) {\n    const zaDen = kozy * 2;\n    return zaDen * dny;\n}",
                 ("Nejdřív se pojmenuje denní množství, potom se násobí dny.", "First name the daily amount, then multiply by the days.")))

    js.write("r1_q03", "road_mender", ("Kolik hodin do hotové cesty", "Hours left on the road"),
        ("Cestářka ví, kolik metrů cesty má opravit, kolik už má hotovo a kolik metrů zvládne za hodinu. Vrať, kolik hodin jí zbývá. Výsledek může mít desetiny.",
         "The road mender knows how many metres need fixing, how many are done and how many she manages per hour. Return how many hours are left. The result may have a fraction."),
        entry="zbyvaHodin",
        starter=code("""
            function zbyvaHodin(celkem, hotovo, zaHodinu) {
                return 0;
            }
        """),
        solution=code("""
            function zbyvaHodin(celkem, hotovo, zaHodinu) {
                return (celkem - hotovo) / zaHodinu;
            }
        """),
        tests=[show([100, 40, 5], 12), show([50, 0, 4], 12.5), hide([30, 30, 6], 0, "už je hotovo"), hide([11, 1, 4], 2.5)],
        hints=[("Nejdřív zjisti, kolik metrů ještě chybí, až potom dělej hodiny.", "First find how many metres are missing, only then turn that into hours."),
               ("Závorky rozhodnou, co se spočítá dřív než dělení.", "Parentheses decide what is worked out before the division.")],
        scene=("Cestářka si sedne na patník: už jen {result} hodin.", "The road mender sits on a milestone: only {result} hours to go.",
               "Cestářka počítá {result} hodin a nevěří vlastním očím.", "The road mender reads {result} hours and cannot believe it."))

    js.fix("r1_q04", "merchant", ("Oprav: cedulka se špatnými znaky", "Fix: the label with the wrong marks"),
        ("Obchodník chce na cenovku napsat Cena: N zl., kde N je cena všech kusů dohromady. V textu z funkce ale místo čísla zůstane ${cena}. Najdi chybu na řádku s return.",
         "The merchant wants the label to read Cena: N zl., where N is the total price of all items. The function returns ${cena} in place of the number. Find the mistake on the return line."),
        entry="cedulka",
        starter=code("""
            function cedulka(kusy, zaKus) {
                const cena = kusy * zaKus;
                return "Cena: ${cena} zl.";
            }
        """),
        solution=code("""
            function cedulka(kusy, zaKus) {
                const cena = kusy * zaKus;
                return `Cena: ${cena} zl.`;
            }
        """),
        tests=[show([3, 4], "Cena: 12 zl."), show([1, 7], "Cena: 7 zl."), hide([0, 5], "Cena: 0 zl.", "nic nekoupil")],
        hints=[("Podívej se na uvozovky kolem textu.", "Look at the quotes around the text."),
               ("Obyčejné uvozovky berou ${…} jako písmenka. Hodnotu doplní jen zpětné uvozovky.", "Ordinary quotes treat ${…} as plain letters. Only backticks fill in the value.")],
        similar=(("Vývěsní štít", "A shop sign"), "function stit(jmeno) {\n    return `U ${jmeno}`;\n}",
                 ("Jméno v ${…} se nahradí hodnotou, protože text je ve zpětných uvozovkách.", "The name in ${…} is replaced by its value because the text is in backticks.")))

    js.predict("r1_c1", "elder", ("Předpověz: kronika vsi", "Predict: the village chronicle"),
        ("Stařešina zapisuje, kolik lidí ve vsi žije. Hodnota v let se může cestou změnit. Co se vypíše?",
         "The elder records how many people live in the village. A value held by let can change along the way. What gets printed?"),
        code("""
            const domy = 4;
            let lide = 42;
            lide = lide + 3;

            console.log(`Ve vsi žije ${lide} lidí.`);
            console.log(lide / domy);
            console.log(Math.trunc(lide / domy));
        """), "Ve vsi žije 45 lidí.\n11.25\n11",
        hints=[("Kolik lidí je v proměnné, když se vypisuje první řádek?", "How many people does the variable hold when the first line prints?"),
               ("Řádek lide = lide + 3 přepíše starou hodnotu novou.", "The line lide = lide + 3 replaces the old value with a new one.")])

    js.predict("r1_q05", "field_keeper", ("Předpověz: svíce ve svatyni", "Predict: candles in the shrine"),
        ("Správce svatyně počítá dny v týdnu od nuly (neděle) do šesti. Co program vypíše?",
         "The shrine keeper numbers the weekdays from zero (Sunday) to six. What does the program print?"),
        code("""
            const dnes = 5;
            const pak = (dnes + 10) % 7;

            console.log(pak);
            console.log(3 % 7);
            console.log(14 % 7);
        """), "1\n3\n0",
        hints=[("Po sobotě přijde zase neděle, tedy nula.", "After Saturday comes Sunday again, which is zero."),
               ("% dá zbytek po dělení. Malé číslo dělené větším zůstane celé jako zbytek.", "% gives the remainder. A small number divided by a bigger one stays whole as the remainder.")])

    js.puzzle("r1_q06", "well", ("Zámek studny: obětina hloubce", "The well lock: an offering to the depth"),
        ("Runy na roubení se rozsvítí, jen když mincí je aspoň dvakrát víc než sáhů hloubky. Porovnání jako a >= b je samo true, nebo false. Vrať, zda obětina stačí.",
         "The runes on the rim light up only if there are at least twice as many coins as fathoms of depth. A comparison such as a >= b is itself true or false. Return whether the offering is enough."),
        entry="otevri",
        starter=code("""
            function otevri(mince, hloubka) {
                return false;
            }
        """),
        solution=code("""
            function otevri(mince, hloubka) {
                return mince >= 2 * hloubka;
            }
        """),
        tests=[show([10, 5], True), show([9, 5], False), hide([0, 0], True, "studna bez dna i bez mincí"), hide([7, 3], True), hide([1, 1], False, "jedna mince nestačí")],
        hints=[("Spočítej, kolik mincí studna pro danou hloubku požaduje, a porovnej.", "Work out how many coins the well demands for that depth and compare."),
               ("Porovnání >= samo dává true nebo false, můžeš ho rovnou vrátit.", "A >= comparison is itself true or false, you can return it directly.")])

    js.hack("r1_q08", "teacher", ("Cvičný hack: učitelova jiskra", "Practice hack: the teacher's spark"),
        ("Učitel na tebe sesílá cvičnou jiskru. Smíš měnit jen řádky s [EDIT]. Uprav je, ať ti neublíží, nebo ji pošli zpátky na učitele.",
         "The teacher sends a practice spark at you. You may only change the lines marked [EDIT]. Make it harmless or send it back to the teacher."),
        "cvicne",
        code("""
            function cvicne(t, ucitel) {
                const sila = 5 * 2;   // [EDIT]
                const cil = t;        // [EDIT]
                return { hit: true, damage: sila, element: Element.ARCANE, target: cil };
            }
        """),
        code("""
            function cvicne(t, ucitel) {
                const sila = 0;   // [EDIT]
                const cil = t;        // [EDIT]
                return { hit: true, damage: sila, element: Element.ARCANE, target: cil };
            }
        """),
        hints=[("Sleduj, odkud se bere číslo u damage.", "Follow where the number next to damage comes from."),
               ("Jeden řádek určuje sílu zásahu, druhý koho kouzlo zasáhne.", "One line sets the strength of the hit, the other whom the spell strikes.")])

    js.parsons("r1_v1", "meadow_patrol", ("Rozsypané hlášení z louky", "A scattered report from the meadow"),
        ("Hlídka našla na každém poli stejně brouků. Funkce vrátí hlášení jako Brouků: 12. Vítr hlášení roztrhal, seřaď řádky. Dva patří do ohně.",
         "The patrol found the same number of beetles in every field. The function returns a report like Brouků: 12. The wind tore it apart, put the lines in order. Two belong in the fire."),
        entry="hlaseni",
        lines=["function hlaseni(pole, naPoli) {", "    const celkem = pole * naPoli;", "    return `Brouků: ${celkem}`;", "}"],
        distractors=["    const celkem = pole + naPoli;", '    return "Brouků: celkem";'],
        tests=[show([3, 4], "Brouků: 12"), show([5, 2], "Brouků: 10"), hide([1, 0], "Brouků: 0", "čistá louka"), hide([7, 7], "Brouků: 49")],
        hints=[("Nejdřív musí vzniknout součet brouků, potom se dá vypsat.", "The beetle total has to exist before it can be reported."),
               ("Stejný počet na každém poli se sčítá násobením.", "The same count in every field adds up by multiplication.")])

    js.fix("r1_v2", "guard", ("Oprav: posily, které nedorazí", "Fix: reinforcements that never arrive"),
        ("Na bráně stojí dva strážní a k nim přijdou posily. Funkce ale spadne dřív, než je stihne přičíst. Přečti si chybu a oprav jediné slovo.",
         "Two guards stand at the gate and reinforcements join them. The function crashes before it can add them. Read the error and fix a single word."),
        entry="naBrane",
        starter=code("""
            function naBrane(posily) {
                const straze = 2;
                straze = straze + posily;
                return straze;
            }
        """),
        solution=code("""
            function naBrane(posily) {
                let straze = 2;
                straze = straze + posily;
                return straze;
            }
        """),
        tests=[show([3], 5), show([0], 2), hide([8], 10)],
        hints=[("Která proměnná se má během funkce měnit?", "Which variable needs to change during the function?"),
               ("const znamená, že jméno nedostane novou hodnotu. Když ji potřebuješ měnit, použij let.", "const means the name cannot receive a new value. When you need to change it, use let.")],
        similar=(("Dřevo na zimu", "Wood for winter"), "function drevo(navic) {\n    let polena = 10;\n    polena = polena + navic;\n    return polena;\n}",
                 ("Hodnota, která se má měnit, se zakládá přes let.", "A value that is meant to change is declared with let.")),
        scene=("Strážný napočítá u brány {result} kopí.", "The guard counts {result} spears at the gate.",
               "Strážný vidí u brány {result} a volá poplach.", "The guard sees {result} at the gate and raises the alarm."))

    js.write("r1_q09", "merchant", ("Večer na trhu: groše a zlaťáky", "Market evening: groats and gold coins"),
        ("Obchodník prodal jablka po 3 groších a hrušky po 4. Dvanáct grošů je zlaťák. Vrať text s tržbou jako 1 zl. 11 gr. Zlaťáky se počítají jen celé.",
         "The merchant sold apples for 3 groats and pears for 4. Twelve groats make a gold coin. Return the takings as text like 1 zl. 11 gr. Only whole coins count as gold."),
        entry="trzba",
        starter=code("""
            function trzba(jablka, hrusky) {
                return "";
            }
        """),
        solution=code("""
            function trzba(jablka, hrusky) {
                const grosu = jablka * 3 + hrusky * 4;
                return `${Math.trunc(grosu / 12)} zl. ${grosu % 12} gr.`;
            }
        """),
        tests=[show([5, 2], "1 zl. 11 gr."), show([4, 0], "1 zl. 0 gr."), hide([0, 0], "0 zl. 0 gr.", "prázdná kasa"), hide([1, 1], "0 zl. 7 gr.", "jen drobné"), hide([10, 9], "5 zl. 6 gr.")],
        hints=[("Nejdřív spočítej všechny groše dohromady.", "First add up all the groats."),
               ("Celé zlaťáky najdeš dělením a useknutím, drobné jako zbytek po dělení 12.", "Whole gold coins come from dividing and truncating, the change is the remainder after 12.")])

    js.write("r1_road_lanterns", "meadow_patrol", ("Do střídání na louce", "Until the patrol changes"),
        ("Luční hlídka se střídá každých 90 minut od začátku noci. Vrať, kolik minut zbývá do dalšího střídání. Když je střídání právě teď, do toho dalšího zbývá celých 90.",
         "The meadow patrol changes every 90 minutes from the start of the night. Return how many minutes remain until the next change. If a change is happening right now, the next one is a full 90 away."),
        entry="doStridani",
        starter=code("""
            function doStridani(minuta) {
                return 0;
            }
        """),
        solution=code("""
            function doStridani(minuta) {
                return 90 - minuta % 90;
            }
        """),
        tests=[show([30], 60), show([100], 80), hide([0], 90, "začátek noci"), hide([180], 90, "přesně střídání"), hide([89], 1)],
        hints=[("Kolik minut už z právě běžící hlídky uteklo?", "How many minutes of the current watch have already passed?"),
               ("Zbytek po dělení 90 říká, jak daleko jsi od posledního střídání.", "The remainder after dividing by 90 says how far you are from the last change.")],
        statements=2)

    js.write("r1_shrine_ward", "smith", ("Kalicí káď se nesmí vařit", "The quenching tub must not boil"),
        ("Do kádi s vodou kovář noří rozžhavené čepele a každá ji ohřeje o 7 stupňů. Voda nesmí dosáhnout 100. Vrať, zda to s daným počtem čepelí ještě jde.",
         "The smith dips glowing blades into the tub and each one heats the water by 7 degrees. The water must not reach 100. Return whether the given number of blades is still safe."),
        entry="muzeKalit",
        starter=code("""
            function muzeKalit(voda, cepele) {
                return false;
            }
        """),
        solution=code("""
            function muzeKalit(voda, cepele) {
                const potom = voda + cepele * 7;
                return potom < 100;
            }
        """),
        tests=[show([20, 5], True), show([30, 10], False), hide([1, 14], True, "těsně pod varem"), hide([2, 14], False, "přesně sto"), hide([99, 0], True, "žádná čepel")],
        hints=[("Spočítej teplotu po ponoření všech čepelí.", "Work out the temperature after all blades are in."),
               ("Rozlišuj menší a menší nebo rovno. Stovka už je var.", "Mind the difference between less than and less than or equal. One hundred already boils.")])

    # ---- malé úlohy polních úkolů

    js.field(1, ("Vrať pozdrav ve tvaru Vítej, Jano! se zadaným jménem.", "Return a greeting of the form Vítej, Jano! with the given name."),
        entry="pozdrav",
        starter='function pozdrav(jmeno) {\n    return "Vítej, ${jmeno}!";\n}\n',
        solution="function pozdrav(jmeno) {\n    return `Vítej, ${jmeno}!`;\n}\n",
        tests=[show(["Jano"], "Vítej, Jano!"), show(["Ondro"], "Vítej, Ondro!"), hide(["Eliško"], "Vítej, Eliško!")])
    js.field(1, ("Do krabice se vejde 8 svíček. Vrať, kolik krabic naplníš celých.", "A box holds 8 candles. Return how many boxes you can fill completely."),
        entry="plneKrabice",
        starter="function plneKrabice(svicky) {\n    return svicky / 8;\n}\n",
        solution="function plneKrabice(svicky) {\n    return Math.trunc(svicky / 8);\n}\n",
        tests=[show([17], 2), show([16], 2), hide([7], 0)])
    js.field(1, ("Vrať cenu nákupu i s dýškem 2, které se přičte jednou na konci.", "Return the price of the purchase plus a tip of 2 added once at the end."),
        entry="nakup",
        starter="function nakup(kusy, cena) {\n    return kusy * (cena + 2);\n}\n",
        solution="function nakup(kusy, cena) {\n    return kusy * cena + 2;\n}\n",
        tests=[show([3, 4], 14), show([2, 10], 22), hide([0, 9], 2)])
    js.field(1, ("Zámek chce poslední dvě číslice zadaného čísla.", "The lock wants the last two digits of the given number."),
        entry="posledniDve",
        starter="function posledniDve(cislo) {\n    return cislo / 100;\n}\n",
        solution="function posledniDve(cislo) {\n    return cislo % 100;\n}\n",
        tests=[show([1234], 34), show([500], 0), hide([7], 7)])
    js.field(1, ("Vrať váhu všech beden. Každá váží stejně a k tomu 5 váží samotný vozík.", "Return the weight of all crates. Each weighs the same and the cart itself weighs 5."),
        entry="naVoziku",
        starter="function naVoziku(bedny, vaha) {\n    const vozik = 5;\n    return bedny + vaha + vozik;\n}\n",
        solution="function naVoziku(bedny, vaha) {\n    const vozik = 5;\n    return bedny * vaha + vozik;\n}\n",
        tests=[show([3, 10], 35), show([2, 2], 9), hide([0, 8], 5)])
    js.field(1, ("Peníze se dělí mezi dva. Vrať přesnou polovinu i s haléři.", "The money is split between two. Return the exact half including the fraction."),
        entry="pulka",
        starter="function pulka(mince) {\n    return Math.trunc(mince / 2);\n}\n",
        solution="function pulka(mince) {\n    return mince / 2;\n}\n",
        tests=[show([7], 3.5), show([8], 4), hide([1], 0.5)])
