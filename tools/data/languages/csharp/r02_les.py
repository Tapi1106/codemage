"""C#, oblast 2: Les Podmínek. if, &&, ||, ?: a výraz switch."""
from kit import code, hide, show


def fill(cs):
    cs.demo("r2_d1", "ranger", ("Ukázka: les se rozhoduje", "Demo: the forest decides"),
        ("Spusť program. Blok za if proběhne jen při splněné podmínce, jinak přijde na řadu else if a nakonec else. Znaky && znamenají „a zároveň“.",
         "Run the program. The block after if runs only when the condition holds, otherwise else if gets a turn and finally else. The && sign means \"and also\"."),
        code("""
            int stopy = 3;
            bool noc = true;

            if (stopy == 0)
            {
                Console.WriteLine("Cesta je čistá.");
            }
            else if (stopy > 2 && noc)
            {
                Console.WriteLine("Smečka je na lovu, rozdělej oheň.");
            }
            else
            {
                Console.WriteLine("Jdi opatrně.");
            }
        """))

    cs.predict("r2_q01", "hermit", ("Předpověz: poustevníkovo počasí", "Predict: the hermit's weather"),
        ("Poustevník se řídí teploměrem. Všimni si, že některá if stojí za else a jiná samostatně. Co program vypíše?",
         "The hermit lives by his thermometer. Notice that some of the ifs follow an else and others stand alone. What does the program print?"),
        code("""
            int teplota = 25;

            if (teplota > 10)
            {
                Console.WriteLine("bez kabátu");
            }
            else if (teplota > 20)
            {
                Console.WriteLine("do stínu");
            }

            if (teplota > 20)
            {
                Console.WriteLine("k potoku");
            }
            else
            {
                Console.WriteLine("k ohni");
            }
        """), "bez kabátu\nk potoku",
        hints=[("Kolik větví může proběhnout z jednoho řetězu if a else if?", "How many branches of one if and else if chain can run?"),
               ("V řetězu vyhraje první splněná podmínka. Další samostatné if se vyhodnotí znovu od začátku.", "In a chain the first true condition wins. A separate if is checked again from scratch.")])

    cs.blanks("r2_q02", "woodcutter", ("Doplň: pila, nebo sekera", "Fill in: saw or axe"),
        ("Kmen silný 40 centimetrů a víc patří pod pilu, tenčí pod sekeru. Doplň porovnání, ať sedí i kmen o síle přesně 40.",
         "A trunk 40 centimetres thick or more goes to the saw, a thinner one to the axe. Fill in the comparison so that a trunk of exactly 40 is handled correctly too."),
        entry="Nastroj",
        starter=code("""
            string Nastroj(int sila)
            {
                if (sila ____ 40)
                {
                    return "pila";
                }
                return "sekera";
            }
        """),
        solution=code("""
            string Nastroj(int sila)
            {
                if (sila >= 40)
                {
                    return "pila";
                }
                return "sekera";
            }
        """),
        tests=[show([55], "pila"), show([20], "sekera"), hide([40], "pila", "přesně na hraně"), hide([39], "sekera", "o centimetr méně")],
        hints=[("Zkus si dosadit číslo 40 a řekni, kam má kmen jít.", "Put in the number 40 and say where the trunk should go."),
               ("Znak > hranici vynechá, znak >= ji zahrne.", "The > sign leaves the limit out, >= includes it.")],
        scene=("Dřevorubec vezme {result} a pustí se do kmene silného {0} cm.", "The woodcutter takes the {result} and starts on the {0} cm trunk.",
               "Dřevorubec drží v ruce {result} a nechápavě kouká na kmen.", "The woodcutter holds the {result} and stares at the trunk."),
        similar=(("Vědro, nebo putna", "Bucket or tub"), "string Nadoba(int litry)\n{\n    if (litry <= 10)\n    {\n        return \"vědro\";\n    }\n    return \"putna\";\n}",
                 ("Znak <= vezme i samotnou hranici.", "The <= sign takes the limit itself too.")))

    cs.write("r2_q03", "scout", ("Hlášení od brodu", "Report from the ford"),
        ("Zvěd hlásí, co vidí na druhém břehu. Pro žádného jezdce vrať „klid“, pro 1 až 9 jezdců „hlídka“ a od deseti „vojsko“.",
         "The scout reports what is on the far bank. Return \"klid\" for no riders, \"hlídka\" for 1 to 9 riders and \"vojsko\" from ten up."),
        entry="Hlaseni",
        starter=code("""
            string Hlaseni(int jezdci)
            {
                return "";
            }
        """),
        solution=code("""
            string Hlaseni(int jezdci)
            {
                if (jezdci == 0)
                {
                    return "klid";
                }
                else if (jezdci < 10)
                {
                    return "hlídka";
                }
                return "vojsko";
            }
        """),
        tests=[show([0], "klid"), show([4], "hlídka"), show([30], "vojsko"), hide([9], "hlídka", "horní kraj hlídky"), hide([10], "vojsko", "první vojsko"), hide([1], "hlídka", "jediný jezdec")],
        hints=[("Tři odpovědi znamenají dvě hranice. Která čísla leží přesně na nich?", "Three answers mean two limits. Which numbers sit right on them?"),
               ("Return funkci hned ukončí, takže další podmínka už ví, co předchozí vyloučila.", "Return ends the function at once, so the next condition already knows what the earlier one ruled out.")],
        scene=("Zvěd vrazí do tábora a volá: {result}!", "The scout bursts into camp shouting: {result}!",
               "Zvěd hlásí „{result}“, ale tábor tomu nevěří.", "The scout reports \"{result}\" but the camp does not believe it."))

    cs.modify("r2_q04", "herbalist", ("Uprav: sušení bylin", "Modify: drying herbs"),
        ("Bylinkářka věší byliny ven, když neprší. To nestačí: vlhkost vzduchu musí být také pod 60. Uprav funkci. Vykřičník před proměnnou ji obrací a && spojí dvě podmínky.",
         "The herbalist hangs her herbs outside when it is not raining. That is not enough: the air humidity must also be below 60. Change the function. A ! before a variable flips it and && joins two conditions."),
        entry="Susit",
        starter=code("""
            bool Susit(bool prsi, int vlhkost)
            {
                return !prsi;
            }
        """),
        solution=code("""
            bool Susit(bool prsi, int vlhkost)
            {
                return !prsi && vlhkost < 60;
            }
        """),
        tests=[show([False, 40], True), show([False, 80], False), show([True, 30], False), hide([False, 60], False, "přesně 60 už je moc"), hide([False, 59], True), hide([True, 90], False, "všechno špatně")],
        hints=[("Nová podmínka musí platit současně s tou starou.", "The new condition must hold at the same time as the old one."),
               ("Výraz a && b je pravdivý, jen když platí obě strany.", "a && b is true only when both sides are true.")])

    cs.parsons("r2_q05", "ranger", ("Seřaď: čí je to stopa", "Put in order: whose track is it"),
        ("Hraničářka pozná zvíře podle počtu prstů ve stopě: 2 znamenají „jelen“, 4 „vlk“, 5 „medvěd“ a cokoli jiného „neznámé“. Výraz switch vybere jednu větev a vrátí ji. Seřaď řádky, dva nepatří nikam.",
         "The ranger knows an animal by the toe prints: 2 is a deer, 4 a wolf, 5 a bear, anything else is \"neznámé\". A switch expression picks one arm and returns it. Order the lines, two belong nowhere."),
        entry="Zvire",
        lines=["string Zvire(int prsty)", "{", "    return prsty switch", "    {", "        2 => \"jelen\",", "        4 => \"vlk\",", "        5 => \"medvěd\",", "        _ => \"neznámé\"", "    };", "}"],
        distractors=["        default: \"neznámé\"", "    return switch (prsty)"],
        tests=[show([4], "vlk"), show([2], "jelen"), hide([5], "medvěd"), hide([0], "neznámé", "žádný otisk"), hide([3], "neznámé")],
        hints=[("Hodnota, podle které se vybírá, stojí před slovem switch.", "The value you choose by stands before the word switch."),
               ("Každá větev má tvar hodnota => výsledek a podtržítko chytá všechno ostatní.", "Every arm has the shape value => result and the underscore catches everything else.")])

    cs.fix("r2_q06", "woodcutter", ("Oprav: neděle v lese", "Fix: Sunday in the woods"),
        ("Dny se počítají od 1 a opakují se po sedmi. Šestý den v týdnu se dřevo sváží, sedmý se odpočívá, jinak se kácí. Funkce ale sedmý den posílá dřevorubce do lesa. Oprav ji.",
         "Days are counted from 1 and repeat every seven. On the sixth day of a week the wood is hauled, on the seventh everyone rests, otherwise they fell trees. The function sends the woodcutter to work on the seventh day. Fix it."),
        entry="Prace",
        starter=code("""
            string Prace(int den)
            {
                return (den % 7) switch
                {
                    6 => "svoz",
                    7 => "odpočinek",
                    _ => "kácení"
                };
            }
        """),
        solution=code("""
            string Prace(int den)
            {
                return (den % 7) switch
                {
                    6 => "svoz",
                    0 => "odpočinek",
                    _ => "kácení"
                };
            }
        """),
        tests=[show([7], "odpočinek"), show([6], "svoz"), show([1], "kácení"), hide([14], "odpočinek", "druhý týden"), hide([13], "svoz"), hide([8], "kácení")],
        hints=[("Jaké hodnoty může vůbec mít den % 7?", "Which values can den % 7 have at all?"),
               ("Zbytek po dělení sedmi je od 0 do 6. Větev, která čeká na sedmičku, se nikdy nevybere.", "The remainder after dividing by seven runs from 0 to 6. An arm waiting for seven is never picked.")])

    cs.fix("r2_q07", "hermit", ("Oprav: hodiny ticha", "Fix: the quiet hours"),
        ("Poustevník přijímá hosty jen od 8 do 18 hodin včetně. Funkce ale pouští hosty v kteroukoli hodinu. Oprav ji.",
         "The hermit receives guests only from 8 to 18 o'clock, both included. The function lets anyone in at any hour. Fix it."),
        entry="Prijima",
        starter=code("""
            bool Prijima(int hodina)
            {
                return hodina >= 8 || hodina <= 18;
            }
        """),
        solution=code("""
            bool Prijima(int hodina)
            {
                return hodina >= 8 && hodina <= 18;
            }
        """),
        tests=[show([12], True), show([22], False), show([3], False), hide([8], True, "přesně v osm"), hide([18], True, "poslední hodina"), hide([19], False)],
        hints=[("Zkus dosadit 22. Která z obou podmínek pro ni platí?", "Try 22. Which of the two conditions holds for it?"),
               ("|| stačí jedna splněná strana, && chce obě. Rozmezí znamená obě meze najednou.", "|| needs only one side, && wants both. A range means both limits at once.")],
        similar=(("Kdy je otevřená brána", "When the gate is open"), "bool Otevrena(int hodina)\n{\n    return hodina >= 6 && hodina < 20;\n}",
                 ("Obě meze musí platit zároveň.", "Both limits must hold at once.")))

    cs.predict("r2_q08", "ranger", ("Předpověz: kdo se vůbec ozve", "Predict: who speaks up at all"),
        ("Hlídač a jeho pes dají vědět, kdykoli jsou zavoláni. Operátory && a || druhou stranu někdy vůbec nevyhodnotí. Co program vypíše?",
         "A lookout and a dog announce whenever they are called. The && and || operators sometimes never evaluate the right side. What does the program print?"),
        code("""
            bool Vidi()
            {
                Console.WriteLine("hlídač vidí");
                return false;
            }

            bool Slysi()
            {
                Console.WriteLine("pes slyší");
                return true;
            }

            if (Vidi() && Slysi())
            {
                Console.WriteLine("poplach");
            }
            Console.WriteLine("---");
            if (Slysi() || Vidi())
            {
                Console.WriteLine("poplach");
            }
        """), "hlídač vidí\n---\npes slyší\npoplach",
        hints=[("U každé podmínky se ptej, jestli levá strana už sama rozhodla.", "For each condition ask whether the left side has already decided."),
               ("Když je u && vlevo false nebo u || vlevo true, pravá strana se nezavolá.", "When the left of && is false, or the left of || is true, the right side is not called.")])

    cs.write("r2_q09", "scout", ("Smíme přes brod?", "May we cross the ford?"),
        ("Přes brod se jde jen ve dne. A ještě musí platit, že voda sahá méně než 60 cm, nebo máme vor. Vrať true, když smíme jít.",
         "You cross the ford only by day. On top of that the water must be less than 60 cm deep, or we have a raft. Return true when we may go."),
        entry="Smime",
        starter=code("""
            bool Smime(bool noc, int voda, bool vor)
            {
                return false;
            }
        """),
        solution=code("""
            bool Smime(bool noc, int voda, bool vor)
            {
                return !noc && (voda < 60 || vor);
            }
        """),
        tests=[show([False, 30, False], True), show([False, 90, False], False), show([True, 30, False], False), hide([False, 90, True], True, "hluboko, ale s vorem"), hide([True, 10, True], False, "v noci ani s vorem"), hide([False, 60, False], False, "přesně 60")],
        hints=[("Jedna podmínka platí vždy, ze dvou dalších stačí jedna.", "One condition always applies, of the other two one is enough."),
               ("&& váže těsněji než ||, proto dej dvojici s „nebo“ do závorky.", "&& binds tighter than ||, so put the \"or\" pair in brackets.")])

    cs.modify("r2_q10", "herbalist", ("Uprav: dávka odvaru", "Modify: the dose of brew"),
        ("Dnes dostane dítě mladší 12 let 1 lžíci a ostatní 2. Od 70 let má být dávka zase jen 1 lžíce. Uprav funkci. Krátký zápis podmínka ? ano : ne vybere jednu ze dvou hodnot.",
         "At the moment a child under 12 gets 1 spoon and everyone else 2. From 70 years up the dose should be 1 spoon again. Change the function. The short form condition ? yes : no picks one of two values."),
        entry="Davka",
        starter=code("""
            int Davka(int vek)
            {
                return vek < 12 ? 1 : 2;
            }
        """),
        solution=code("""
            int Davka(int vek)
            {
                return vek < 12 || vek >= 70 ? 1 : 2;
            }
        """),
        tests=[show([8], 1), show([30], 2), show([75], 1), hide([12], 2, "přesně dvanáct"), hide([70], 1, "přesně sedmdesát"), hide([69], 2)],
        hints=[("Menší dávku teď dostávají dvě různé skupiny lidí.", "Two different groups now get the smaller dose."),
               ("Spoj obě skupiny operátorem „nebo“ a teprve pak vybírej hodnotu.", "Join both groups with the \"or\" operator and only then pick the value.")],
        scene=("Bylinkářka odměří {result} lžíci pro věk {0} a schová lahvičku.", "The herbalist measures out {result} spoon for age {0} and puts the bottle away.",
               "Bylinkářka váhá: {result} lžíce pro věk {0}? To by nedopadlo dobře.", "The herbalist hesitates: {result} spoons for age {0}? That would not end well."),
        similar=(("Vstupné na trh", "Entry to the market"), "int Vstupne(int vek)\n{\n    return vek < 6 || vek > 80 ? 0 : 3;\n}",
                 ("Dvě skupiny spojené operátorem „nebo“ dostanou stejnou hodnotu.", "Two groups joined by \"or\" get the same value.")))

    cs.hack("r2_q11", "hermit", ("Cvičný hack: poustevníkův blesk", "Practice hack: the hermit's bolt"),
        ("Poustevník zkouší, jestli umíš číst podmínky. Přepsat smíš jen řádky s [EDIT]. Dosáhni toho, aby tě blesk nezasáhl.",
         "The hermit is testing whether you can read conditions. You may rewrite only the lines marked [EDIT]. Make sure the bolt does not strike you."),
        "Blesk",
        code("""
            Spell Blesk(Target t, Target poustevnik)
            {
                int vzdalenost = 6;
                bool vidi = true;
                bool zasah = vidi || vzdalenost < 4;   // [EDIT]
                int sila = zasah ? 15 : 0;             // [EDIT]
                return new Spell { Hit = zasah, Damage = sila, Element = Element.Lightning, Target = t };
            }
        """),
        code("""
            Spell Blesk(Target t, Target poustevnik)
            {
                int vzdalenost = 6;
                bool vidi = true;
                bool zasah = vidi && vzdalenost < 4;   // [EDIT]
                int sila = zasah ? 15 : 0;             // [EDIT]
                return new Spell { Hit = zasah, Damage = sila, Element = Element.Lightning, Target = t };
            }
        """),
        hints=[("O tom, jestli tě blesk zasáhne, rozhoduje jeden operátor.", "A single operator decides whether the bolt strikes you."),
               ("Jsi šest kroků daleko. Jaká spojka udělá z podmínky nepravdu?", "You are six steps away. Which connective makes the condition false?")])

    cs.demo("r2_s1", "scout", ("Ukázka: výraz switch", "Demo: the switch expression"),
        ("Spusť program. Výraz switch porovná hodnotu s větvemi shora dolů a vrátí výsledek té první, která sedí. Podtržítko je pro všechno ostatní.",
         "Run the program. A switch expression compares the value with the arms from top to bottom and returns the result of the first match. The underscore stands for everything else."),
        code("""
            string znameni = "kouř";

            string zprava = znameni switch
            {
                "kouř" => "někdo táboří",
                "krkavci" => "poblíž je mršina",
                "ticho" => "něco se plíží",
                _ => "nevím"
            };

            Console.WriteLine($"{znameni}: {zprava}");
        """))

    cs.predict("r2_s2", "herbalist", ("Předpověz: bylinkářčiny přihrádky", "Predict: the herbalist's drawers"),
        ("V příkazu switch může několik štítků case sdílet jeden blok. Příkaz break z bloku vyskočí. Co program vypíše?",
         "In a switch statement several case labels can share one block. The break statement leaves the block. What does the program print?"),
        code("""
            int prihradka = 2;

            switch (prihradka)
            {
                case 1:
                case 2:
                    Console.WriteLine("kořeny");
                    break;
                case 3:
                    Console.WriteLine("květy");
                    break;
                default:
                    Console.WriteLine("prázdno");
                    break;
            }

            var poznamka = prihradka switch
            {
                1 => "sušené",
                2 => "čerstvé",
                _ => "zvadlé"
            };
            Console.WriteLine(poznamka);
        """), "kořeny\nčerstvé",
        hints=[("Kam vede štítek case 2, když pod ním hned stojí další blok?", "Where does the case 2 label lead when a block follows right below it?"),
               ("Dva štítky nad sebou znamenají společný kód. Výraz switch potom vybírá zvlášť.", "Two labels stacked together share code. The switch expression then chooses on its own.")])

    # ---- malé úlohy polních úkolů

    cs.field(2, ("Od deseti mincí v kapse projdeš. Vrať, zda projdeš.", "With ten coins or more in your pocket you pass. Return whether you pass."),
        entry="Projde",
        starter="bool Projde(int mince)\n{\n    return mince > 10;\n}\n",
        solution="bool Projde(int mince)\n{\n    return mince >= 10;\n}\n",
        tests=[show([15], True), show([10], True), hide([9], False)])
    cs.field(2, ("Zámek povolí jen s klíčem i heslem zároveň.", "The lock gives way only with both the key and the password."),
        entry="Odemkne",
        starter="bool Odemkne(bool klic, bool heslo)\n{\n    return klic || heslo;\n}\n",
        solution="bool Odemkne(bool klic, bool heslo)\n{\n    return klic && heslo;\n}\n",
        tests=[show([True, True], True), show([True, False], False), hide([False, True], False)])
    cs.field(2, ("Vrať větší ze dvou čísel.", "Return the larger of the two numbers."),
        entry="Vetsi",
        starter="int Vetsi(int a, int b)\n{\n    return a > b ? b : a;\n}\n",
        solution="int Vetsi(int a, int b)\n{\n    return a > b ? a : b;\n}\n",
        tests=[show([3, 9], 9), show([8, 2], 8), hide([5, 5], 5)])
    cs.field(2, ("Pro záporné číslo vrať -1, pro nulu 0 a pro kladné 1.", "Return -1 for a negative number, 0 for zero and 1 for a positive one."),
        entry="Znamenko",
        starter="int Znamenko(int x)\n{\n    if (x < 0) { return -1; }\n    return 1;\n}\n",
        solution="int Znamenko(int x)\n{\n    if (x < 0) { return -1; }\n    if (x == 0) { return 0; }\n    return 1;\n}\n",
        tests=[show([-4], -1), show([7], 1), show([0], 0), hide([1], 1)])
    cs.field(2, ("Teplota mimo rozmezí 0 až 40 spouští poplach, krajní hodnoty jsou v pořádku. Vrať, zda se má poplach spustit.", "A temperature outside the range 0 to 40 raises an alarm, the limits themselves are fine. Return whether the alarm should go off."),
        entry="Poplach",
        starter="bool Poplach(int t)\n{\n    return t < 0 && t > 40;\n}\n",
        solution="bool Poplach(int t)\n{\n    return t < 0 || t > 40;\n}\n",
        tests=[show([50], True), show([20], False), show([-3], True), hide([40], False), hide([0], False)])
    cs.field(2, ("Vrať jméno runy: číslo 1 je „oheň“, číslo 2 je „led“ a všechna ostatní jsou „prach“.", "Return the name of the rune: number 1 is \"oheň\" (fire), number 2 is \"led\" (ice) and all others are \"prach\" (dust)."),
        entry="Runa",
        starter="string Runa(int cislo)\n{\n    return cislo switch\n    {\n        1 => \"oheň\",\n        _ => \"prach\"\n    };\n}\n",
        solution="string Runa(int cislo)\n{\n    return cislo switch\n    {\n        1 => \"oheň\",\n        2 => \"led\",\n        _ => \"prach\"\n    };\n}\n",
        tests=[show([1], "oheň"), show([2], "led"), hide([9], "prach")])
