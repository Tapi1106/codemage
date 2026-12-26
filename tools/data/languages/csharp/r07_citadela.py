"""C#, oblast 7: Citadela Objektů. Třídy, vlastnosti, private, dědičnost, override a interface."""
from kit import code, hide, show


def fill(cs):
    cs.demo("r7_d1", "castellan", ("Ukázka: strážní z citadely", "Demo: the guards of the citadel"),
        ("Spusť program. Třída popisuje, co má každý strážný mít a umět. Konstruktor se jmenuje jako třída a new jím vytvoří nový objekt. Vlastnost s => jen čte.",
         "Run the program. A class describes what every guard has and can do. The constructor is named after the class and new uses it to make a new object. A property with => is read only."),
        code("""
            var ivo = new Strazny("Ivo");
            var ola = new Strazny("Ola");
            ivo.Sluz(5);
            ivo.Sluz(3);
            ola.Sluz(2);

            Console.WriteLine(ivo.Popis);
            Console.WriteLine(ola.Popis);

            class Strazny
            {
                private string jmeno;
                private int hodiny;

                public Strazny(string jmeno)
                {
                    this.jmeno = jmeno;
                }

                public string Popis => $"{jmeno} sloužil {hodiny} h";

                public void Sluz(int kolik)
                {
                    hodiny += kolik;
                }
            }
        """))

    cs.predict("r7_q01", "squire", ("Předpověz: dva koně ve stáji", "Predict: two horses in the stable"),
        ("Každý objekt má vlastní údaje. Přiřazení objektu do další proměnné ale nový objekt nevytvoří. Co program vypíše?",
         "Each object has its own data. Assigning an object to another variable does not make a new one though. What does the program print?"),
        code("""
            var blesk = new Kun();
            var mrak = new Kun();
            var oblibeny = blesk;

            blesk.Krm(2);
            oblibeny.Krm(3);
            mrak.Krm(1);

            Console.WriteLine(blesk.Oves);
            Console.WriteLine(mrak.Oves);
            Console.WriteLine(oblibeny.Oves);

            class Kun
            {
                public int Oves;

                public void Krm(int miry)
                {
                    Oves += miry;
                }
            }
        """), "5\n1\n5",
        hints=[("Spočítej, kolikrát se volá new.", "Count how many times new is called."),
               ("oblibeny a blesk jsou dvě jména jednoho koně.", "oblibeny and blesk are two names for one horse.")])

    cs.write("r7_q02", "armorer", ("Napiš: zásah do štítu", "Write: a blow on the shield"),
        ("Zbrojíř chce, aby si štít ubíral pevnost sám. Dokonči ve třídě Stit metodu Zasah: od pevnosti odečte sílu rány, ale pod nulu neklesne. Funkce Po zasáhne štít dvěma ranami a vrátí, co zbylo.",
         "The armorer wants a shield to keep track of its own durability. Finish the Zasah method of the Stit class: it takes the strength of a blow from the durability without going below zero. The function Po strikes the shield with two blows and returns what is left."),
        entry="Po",
        starter=code("""
            class Stit
            {
                public int Pevnost;

                public void Zasah(int sila)
                {
                    // uber z pevnosti, ale ne pod nulu
                }
            }

            int Po(int pevnost, int prvni, int druha)
            {
                var stit = new Stit { Pevnost = pevnost };
                stit.Zasah(prvni);
                stit.Zasah(druha);
                return stit.Pevnost;
            }
        """),
        solution=code("""
            class Stit
            {
                public int Pevnost;

                public void Zasah(int sila)
                {
                    Pevnost = Math.Max(0, Pevnost - sila);
                }
            }

            int Po(int pevnost, int prvni, int druha)
            {
                var stit = new Stit { Pevnost = pevnost };
                stit.Zasah(prvni);
                stit.Zasah(druha);
                return stit.Pevnost;
            }
        """),
        tests=[show([20, 5, 6], 9), show([10, 4, 4], 2), hide([3, 5, 1], 0, "štít se rozpadne"), hide([8, 8, 0], 0, "přesně na nule"), hide([15, 0, 0], 15)],
        hints=[("Metoda uvnitř třídy smí pracovat s proměnnou Pevnost přímo.", "A method inside a class may work with the Pevnost variable directly."),
               ("Když by po odečtení vyšlo záporné číslo, nech nulu.", "If the subtraction would go negative, keep zero.")])

    cs.fix("r7_q03", "herald", ("Oprav: erb bez barvy", "Fix: the coat of arms without colour"),
        ("Hlasatel vytváří erby se jménem barvy. Konstruktor barvu dostane, ale erb zůstane „bez barvy“. Oprav ho.",
         "The herald creates coats of arms with a colour name. The constructor receives the colour but the coat still reads \"bez barvy\" (no colour). Fix it."),
        entry="Hlasit",
        starter=code("""
            class Erb
            {
                private string barva = "bez barvy";

                public Erb(string barva)
                {
                    barva = barva;
                }

                public string Popis => $"erb: {barva}";
            }

            string Hlasit(string barva)
            {
                var erb = new Erb(barva);
                return erb.Popis;
            }
        """),
        solution=code("""
            class Erb
            {
                private string barva = "bez barvy";

                public Erb(string barva)
                {
                    this.barva = barva;
                }

                public string Popis => $"erb: {barva}";
            }

            string Hlasit(string barva)
            {
                var erb = new Erb(barva);
                return erb.Popis;
            }
        """),
        tests=[show(["rudá"], "erb: rudá"), show(["zlatá"], "erb: zlatá"), hide([""], "erb: ", "prázdný text"), hide(["modrá a bílá"], "erb: modrá a bílá")],
        hints=[("Na kterou proměnnou se v konstruktoru odkazuje jméno barva?", "Which variable does the name barva refer to inside the constructor?"),
               ("Parametr zakrývá pole stejného jména. Slovo this vybere pole objektu.", "A parameter hides a field of the same name. The word this picks the object's field.")])

    cs.blanks("r7_q04", "castellan", ("Doplň: pokladnice pod zámkem", "Fill in: the locked treasury"),
        ("Zlato v pokladnici nikdo zvenku nesmí přepsat, jen přečíst. Doplň slovo, které pole schová, a šipku, která ho vystaví jen pro čtení.",
         "Nobody outside may overwrite the gold in the treasury, only read it. Fill in the word that hides the field and the arrow that exposes it for reading only."),
        entry="Stav",
        starter=code("""
            class Pokladnice
            {
                ____ int zlato;

                public int Zlato ____ zlato;

                public void Vloz(int kolik)
                {
                    zlato += kolik;
                }
            }

            int Stav(int prvni, int druha)
            {
                var p = new Pokladnice();
                p.Vloz(prvni);
                p.Vloz(druha);
                return p.Zlato;
            }
        """),
        solution=code("""
            class Pokladnice
            {
                private int zlato;

                public int Zlato => zlato;

                public void Vloz(int kolik)
                {
                    zlato += kolik;
                }
            }

            int Stav(int prvni, int druha)
            {
                var p = new Pokladnice();
                p.Vloz(prvni);
                p.Vloz(druha);
                return p.Zlato;
            }
        """),
        tests=[show([10, 5], 15), show([1, 1], 2), hide([0, 0], 0, "prázdná"), hide([100, -30], 70, "výběr")],
        hints=[("Jedno slovo říká, že je pole jen pro tuhle třídu.", "One word says that the field is for this class only."),
               ("Vlastnost se šipkou jen vrací hodnotu, zapsat do ní nejde.", "A property with an arrow only returns a value and cannot be written to.")])

    cs.predict("r7_q05", "squire", ("Předpověz: pochodně na zdi", "Predict: torches on the wall"),
        ("Konstruktor proběhne pokaždé, když se vytvoří nový objekt, a vypíše o tom zprávu. Co program vypíše?",
         "A constructor runs every time a new object is made and prints a message about it. What does the program print?"),
        code("""
            var prvni = new Pochoden("brána");
            var druha = prvni;
            Console.WriteLine("---");
            var treti = new Pochoden("věž");

            class Pochoden
            {
                public Pochoden(string kde)
                {
                    Console.WriteLine($"zapálena: {kde}");
                }
            }
        """), "zapálena: brána\n---\nzapálena: věž",
        hints=[("Vytvoří řádek var druha = prvni; nový objekt?", "Does the line var druha = prvni; create a new object?"),
               ("Konstruktor volá jen new, pouhé přiřazení ho nespustí.", "Only new calls a constructor, a plain assignment does not run it.")])

    cs.write("r7_q06", "armorer", ("Napiš: poctivý měšec", "Write: the honest purse"),
        ("Zbrojíř nakupuje věci jednu po druhé. Dokonči metodu Utrat: když měšec na cenu stačí, odečte ji a vrátí true. Jinak peníze nemění, vrátí false a udělá čárku do paměti pod klíčem odmitnuto. Paměť je slovník, který dostává při každém volání tentýž, takže čárky přibývají. Funkce Koupeno vrátí dvě čísla: kolik věcí se koupilo a kolik nákupů měšec odmítl.",
         "The armorer buys items in turn. Finish the Utrat method: if the purse covers the price it subtracts it and returns true. Otherwise it leaves the money alone, returns false and makes a mark in memory under the key odmitnuto. The memory is a dictionary, the same one on every call, so the marks add up. The function Koupeno returns two numbers: how many items were bought and how many purchases the purse refused."),
        entry="Koupeno",
        starter=code("""
            class Mesec
            {
                private int mince;

                public Mesec(int mince)
                {
                    this.mince = mince;
                }

                public bool Utrat(int cena, Dictionary<string, int> pamet)
                {
                    return false;
                }
            }

            int[] Koupeno(int mince, int[] ceny)
            {
                var mesec = new Mesec(mince);
                var pamet = new Dictionary<string, int>();
                int pocet = 0;
                foreach (int cena in ceny)
                {
                    if (mesec.Utrat(cena, pamet))
                    {
                        pocet++;
                    }
                }
                pamet.TryGetValue("odmitnuto", out int odmitnuto);
                return new[] { pocet, odmitnuto };
            }
        """),
        solution=code("""
            class Mesec
            {
                private int mince;

                public Mesec(int mince)
                {
                    this.mince = mince;
                }

                public bool Utrat(int cena, Dictionary<string, int> pamet)
                {
                    if (cena > mince)
                    {
                        pamet.TryGetValue("odmitnuto", out int dosud);
                        pamet["odmitnuto"] = dosud + 1;
                        return false;
                    }
                    mince -= cena;
                    return true;
                }
            }

            int[] Koupeno(int mince, int[] ceny)
            {
                var mesec = new Mesec(mince);
                var pamet = new Dictionary<string, int>();
                int pocet = 0;
                foreach (int cena in ceny)
                {
                    if (mesec.Utrat(cena, pamet))
                    {
                        pocet++;
                    }
                }
                pamet.TryGetValue("odmitnuto", out int odmitnuto);
                return new[] { pocet, odmitnuto };
            }
        """),
        tests=[show([10, [4, 4, 4]], [2, 1]), show([20, [5, 30, 5]], [2, 1]), hide([5, [5]], [1, 0], "přesně na cenu"), hide([0, [1, 2]], [0, 2], "prázdný měšec"), hide([7, []], [0, 0])],
        hints=[("Proměnná mince ve třídě je soukromá, měnit ji smějí jen metody té třídy.", "The mince field is private, only the class's methods may change it."),
               ("Při prvním odmítnutí klíč ve slovníku ještě není. TryGetValue pak dá nulu.", "On the first refusal the key is not in the dictionary yet. TryGetValue then gives zero.")])

    cs.predict("r7_q07", "scholar", ("Předpověz: učencova rodina ptáků", "Predict: the scholar's family of birds"),
        ("Potomek dědí všechno z předka. Zápis : base(jmeno) pošle hodnotu konstruktoru předka, ten proběhne první. Co program vypíše?",
         "A subclass inherits everything from its base class. The : base(jmeno) form passes a value to the base constructor, which runs first. What does the program print?"),
        code("""
            var sova = new Sova("Hů");
            sova.Predstav();
            sova.Lov();

            class Ptak
            {
                protected string jmeno;

                public Ptak(string jmeno)
                {
                    this.jmeno = jmeno;
                    Console.WriteLine("líhne se pták");
                }

                public void Predstav()
                {
                    Console.WriteLine($"jsem {jmeno}");
                }
            }

            class Sova : Ptak
            {
                public Sova(string jmeno) : base(jmeno)
                {
                    Console.WriteLine("líhne se sova");
                }

                public void Lov()
                {
                    Console.WriteLine($"{jmeno} loví myši");
                }
            }
        """), "líhne se pták\nlíhne se sova\njsem Hů\nHů loví myši",
        hints=[("Čí konstruktor běží jako první?", "Whose constructor runs first?"),
               ("Potomek zdědí metody i proměnné předka, a protected mu dovolí k nim sahat.", "A subclass inherits the base's methods and fields, and protected lets it reach them.")])

    cs.fix("r7_q08", "herald", ("Oprav: rytíř bojuje jako sedlák", "Fix: the knight fights like a peasant"),
        ("Hlasatel spočítá sílu všech bojovníků v seznamu. Rytíř má mít sílu 10, obyčejný bojovník 2. Rytíři se ale počítají jako sedláci. Oprav třídu Rytir.",
         "The herald adds up the strength of every fighter in the list. A knight should have strength 10, an ordinary fighter 2. The knights count like peasants. Fix the Rytir class."),
        entry="Sila",
        starter=code("""
            class Bojovnik
            {
                protected int sila;

                public Bojovnik(int sila)
                {
                    this.sila = sila;
                }

                public int Utok() => sila;
            }

            class Rytir : Bojovnik
            {
                public Rytir() : base(2)
                {
                }
            }

            int Sila(int rytiri, int ostatni)
            {
                var armada = new List<Bojovnik>();
                for (int i = 0; i < rytiri; i++)
                {
                    armada.Add(new Rytir());
                }
                for (int i = 0; i < ostatni; i++)
                {
                    armada.Add(new Bojovnik(2));
                }

                int celkem = 0;
                foreach (Bojovnik b in armada)
                {
                    celkem += b.Utok();
                }
                return celkem;
            }
        """),
        solution=code("""
            class Bojovnik
            {
                protected int sila;

                public Bojovnik(int sila)
                {
                    this.sila = sila;
                }

                public int Utok() => sila;
            }

            class Rytir : Bojovnik
            {
                public Rytir() : base(10)
                {
                }
            }

            int Sila(int rytiri, int ostatni)
            {
                var armada = new List<Bojovnik>();
                for (int i = 0; i < rytiri; i++)
                {
                    armada.Add(new Rytir());
                }
                for (int i = 0; i < ostatni; i++)
                {
                    armada.Add(new Bojovnik(2));
                }

                int celkem = 0;
                foreach (Bojovnik b in armada)
                {
                    celkem += b.Utok();
                }
                return celkem;
            }
        """),
        tests=[show([1, 0], 10), show([2, 3], 26), hide([0, 4], 8, "bez rytířů"), hide([0, 0], 0, "prázdné vojsko"), hide([3, 1], 32)],
        hints=[("Rytíř nemá vlastní sílu. Odkud ji tedy dostane?", "A knight has no strength of his own. So where does he get it from?"),
               ("Zápis : base(hodnota) pošle hodnotu konstruktoru předka.", "The : base(value) form sends a value to the base constructor.")])

    cs.write("r7_q09", "castellan", ("Napiš: nový obránce brány", "Write: a new defender of the gate"),
        ("Třída Obrance má potomka Kopinik. Kopiník má sílu o polovinu základu větší (dělí se celočíselně) a k tomu ještě 1 bod navíc. Přepiš v něm metodu Sila. Funkce pak sečte sílu dvou obránců a jednoho kopiníka se stejným základem.",
         "The class Obrance (defender) has a subclass Kopinik (spearman). A spearman is stronger by half of the base value (whole-number division) plus 1 more point. Override the Sila method in it. The function then adds up the strength of two defenders and one spearman with the same base."),
        entry="Hradby",
        starter=code("""
            class Obrance
            {
                public int Zaklad;

                public virtual int Sila() => Zaklad;
            }

            class Kopinik : Obrance
            {
            }

            int Hradby(int zaklad)
            {
                var a = new Obrance { Zaklad = zaklad };
                var b = new Obrance { Zaklad = zaklad };
                Obrance c = new Kopinik { Zaklad = zaklad };
                return a.Sila() + b.Sila() + c.Sila();
            }
        """),
        solution=code("""
            class Obrance
            {
                public int Zaklad;

                public virtual int Sila() => Zaklad;
            }

            class Kopinik : Obrance
            {
                public override int Sila() => Zaklad + Zaklad / 2 + 1;
            }

            int Hradby(int zaklad)
            {
                var a = new Obrance { Zaklad = zaklad };
                var b = new Obrance { Zaklad = zaklad };
                Obrance c = new Kopinik { Zaklad = zaklad };
                return a.Sila() + b.Sila() + c.Sila();
            }
        """),
        tests=[show([10], 36), show([4], 15), hide([0], 1, "nulový základ"), hide([3], 11, "lichý základ"), hide([7], 25)],
        hints=[("Potomek smí metodu předka nahradit svou vlastní.", "A subclass may replace a base method with its own."),
               ("Přepsaná metoda má slovo override a pracuje se Zaklad z předka.", "The overriding method carries override and works with Zaklad from the base.")])

    cs.parsons("r7_q10", "armorer", ("Seřaď: cena zbrojnice", "Put in order: the armoury's worth"),
        ("Rozhraní ICenne říká jen to, že věc umí říct svou cenu. Meč stojí 12, přilba 7. Funkce sečte ceny všech věcí. Seřaď řádky, jeden nepatří nikam.",
         "The interface ICenne only says that a thing can tell its price. A sword costs 12, a helmet 7. The function adds up the prices of all things. Order the lines, one belongs nowhere."),
        entry="Cena",
        lines=["interface ICenne", "{", "    int Hodnota();", "}", "class Mec : ICenne { public int Hodnota() => 12; }", "class Prilba : ICenne { public int Hodnota() => 7; }",
               "int Cena(int mece, int prilby)", "{", "    var veci = new List<ICenne>();", "    for (int i = 0; i < mece; i++) { veci.Add(new Mec()); }",
               "    for (int i = 0; i < prilby; i++) { veci.Add(new Prilba()); }", "    int soucet = 0;", "    foreach (ICenne v in veci) { soucet += v.Hodnota(); }", "    return soucet;", "}"],
        distractors=["    foreach (ICenne v in veci) { soucet = v.Hodnota(); }"],
        tests=[show([2, 1], 31), show([1, 3], 33), hide([0, 0], 0, "prázdná zbrojnice"), hide([0, 2], 14, "jen přilby"), hide([4, 0], 48)],
        hints=[("Seznam může držet různé třídy, když mají společné rozhraní.", "A list can hold different classes when they share an interface."),
               ("Naplň seznam dřív, než ho začneš sčítat.", "Fill the list before you start adding it up.")])

    cs.modify("r7_q11", "herald", ("Uprav: ohlášení hosta", "Modify: announcing a guest"),
        ("Hlasatel zdraví hosty podle třídy. Přibývá biskup, kterého hlasatel zdraví „Buďte vítán, otče“. Přidej třídu Biskup a pro druh „biskup“ ji použij. Druh v jiném zápisu, třeba s velkým písmenem, je obyčejný host.",
         "The herald greets guests by their class. A bishop now arrives and is greeted with \"Buďte vítán, otče\". Add a class Biskup and use it for the kind \"biskup\". A kind written any other way, with a capital letter for instance, is an ordinary guest."),
        entry="Uvitej",
        starter=code("""
            class Host
            {
                public virtual string Pozdrav() => "Vítej, hoste";
            }

            class Rytir : Host
            {
                public override string Pozdrav() => "Buďte vítán, pane";
            }

            string Uvitej(string druh)
            {
                Host host = new Host();
                if (druh == "rytíř")
                {
                    host = new Rytir();
                }
                return host.Pozdrav();
            }
        """),
        solution=code("""
            class Host
            {
                public virtual string Pozdrav() => "Vítej, hoste";
            }

            class Rytir : Host
            {
                public override string Pozdrav() => "Buďte vítán, pane";
            }

            class Biskup : Host
            {
                public override string Pozdrav() => "Buďte vítán, otče";
            }

            string Uvitej(string druh)
            {
                Host host = new Host();
                if (druh == "rytíř")
                {
                    host = new Rytir();
                }
                else if (druh == "biskup")
                {
                    host = new Biskup();
                }
                return host.Pozdrav();
            }
        """),
        tests=[show(["biskup"], "Buďte vítán, otče"), show(["rytíř"], "Buďte vítán, pane"), hide(["kupec"], "Vítej, hoste", "neznámý druh"), hide([""], "Vítej, hoste"), show(["Biskup"], "Vítej, hoste", "velké písmeno")],
        hints=[("Nová třída se chová jako Rytir, jen zdraví jinak.", "The new class behaves like Rytir, it only greets differently."),
               ("Přidej potomka s override a další podmínku.", "Add a subclass with override and one more condition.")])

    cs.hack("r7_q12", "squire", ("Cvičný hack: panošův výpad", "Practice hack: the squire's lunge"),
        ("Panoš na tebe útočí zbraní, jejíž síla záleží na tom, který objekt ji drží. Přepsat smíš jen řádky s [EDIT]. Zařiď, ať tě nezraní.",
         "The squire attacks with a weapon whose strength depends on which object holds it. You may rewrite only the lines marked [EDIT]. Make sure it does not wound you."),
        "Vypad",
        code("""
            class Zbran
            {
                public virtual int Sila() => 0;
            }

            class Kopi : Zbran
            {
                public override int Sila() => 14;
            }

            Spell Vypad(Target t, Target panos)
            {
                Zbran zbran = new Kopi();             // [EDIT]
                return new Spell { Hit = true, Damage = zbran.Sila(), Element = Element.Earth, Target = t };
            }
        """),
        code("""
            class Zbran
            {
                public virtual int Sila() => 0;
            }

            class Kopi : Zbran
            {
                public override int Sila() => 14;
            }

            Spell Vypad(Target t, Target panos)
            {
                Zbran zbran = new Zbran();             // [EDIT]
                return new Spell { Hit = true, Damage = zbran.Sila(), Element = Element.Earth, Target = t };
            }
        """),
        hints=[("Která z obou tříd má nulovou sílu?", "Which of the two classes has no strength at all?"),
               ("Volá se metoda skutečného objektu, ne typu proměnné.", "The method of the actual object runs, not the variable's type.")])

    cs.predict("r7_familiar", "scholar", ("Sova, která si pamatuje", "The owl that remembers"),
        ("Pomocník si mezi voláními nechává paměť ve slovníku. TryGetValue zkusí najít klíč a hodnotu zapíše do proměnné za out. Co program vypíše?",
         "A familiar keeps its memory in a dictionary between calls. TryGetValue looks for a key and writes its value into the variable after out. What does the program print?"),
        code("""
            var pamet = new Dictionary<string, int>();
            Huhu(pamet);
            Huhu(pamet);
            Huhu(pamet);

            void Huhu(Dictionary<string, int> stav)
            {
                stav.TryGetValue("volani", out int n);
                n++;
                stav["volani"] = n;
                Console.WriteLine($"huhu {n}");
            }
        """), "huhu 1\nhuhu 2\nhuhu 3",
        hints=[("Co je v proměnné n, když klíč ještě neexistuje?", "What is in n when the key does not exist yet?"),
               ("Slovník je jeden pro všechna volání, takže si hodnota vydrží. Nenalezený klíč dá nulu.", "There is one dictionary for all calls, so the value survives. A missing key yields zero.")])

    # ---- malé úlohy polních úkolů

    cs.field(7, ("Metoda Obsah má vrátit plochu obdélníku z jeho polí.", "The method Obsah should return the area of the rectangle from its fields."),
        entry="Plocha",
        starter="class Obdelnik\n{\n    public int A;\n    public int B;\n    public int Obsah() => A + B;\n}\nint Plocha(int a, int b)\n{\n    return new Obdelnik { A = a, B = b }.Obsah();\n}\n",
        solution="class Obdelnik\n{\n    public int A;\n    public int B;\n    public int Obsah() => A * B;\n}\nint Plocha(int a, int b)\n{\n    return new Obdelnik { A = a, B = b }.Obsah();\n}\n",
        tests=[show([3, 4], 12), show([5, 5], 25), hide([0, 9], 0)])
    cs.field(7, ("Počítadlo má po každém zavolání metody Klik narůst o jedna.", "The counter should grow by one after every call of Klik."),
        entry="Kliky",
        starter="class Pocitadlo\n{\n    public int Stav;\n    public void Klik() { Stav = 1; }\n}\nint Kliky(int kolikrat)\n{\n    var p = new Pocitadlo();\n    for (int i = 0; i < kolikrat; i++) { p.Klik(); }\n    return p.Stav;\n}\n",
        solution="class Pocitadlo\n{\n    public int Stav;\n    public void Klik() { Stav += 1; }\n}\nint Kliky(int kolikrat)\n{\n    var p = new Pocitadlo();\n    for (int i = 0; i < kolikrat; i++) { p.Klik(); }\n    return p.Stav;\n}\n",
        tests=[show([3], 3), show([1], 1), hide([0], 0), hide([5], 5)])
    cs.field(7, ("Vlastnost Dvojnasobek má vrátit dvakrát uložené číslo.", "The property Dvojnasobek should return twice the stored number."),
        entry="Dva",
        starter="class Cislo\n{\n    private int x;\n    public Cislo(int x) { this.x = x; }\n    public int Dvojnasobek => x;\n}\nint Dva(int n)\n{\n    return new Cislo(n).Dvojnasobek;\n}\n",
        solution="class Cislo\n{\n    private int x;\n    public Cislo(int x) { this.x = x; }\n    public int Dvojnasobek => x * 2;\n}\nint Dva(int n)\n{\n    return new Cislo(n).Dvojnasobek;\n}\n",
        tests=[show([4], 8), show([7], 14), hide([0], 0)])
    cs.field(7, ("Pes má štěkat, ne mlčet. Doplň přepsání metody.", "The dog should bark, not stay silent. Add the override."),
        entry="Zvuk",
        starter="class Zvire\n{\n    public virtual string Hlas() => \"ticho\";\n}\nclass Pes : Zvire\n{\n}\nstring Zvuk()\n{\n    Zvire z = new Pes();\n    return z.Hlas();\n}\n",
        solution="class Zvire\n{\n    public virtual string Hlas() => \"ticho\";\n}\nclass Pes : Zvire\n{\n    public override string Hlas() => \"haf\";\n}\nstring Zvuk()\n{\n    Zvire z = new Pes();\n    return z.Hlas();\n}\n",
        tests=[show([], "haf"), show([], "haf", "podruhé"), hide([], "haf")])
    cs.field(7, ("Konstruktor má uložit předané zdraví.", "The constructor should store the health it receives."),
        entry="Zdravi",
        starter="class Stvura\n{\n    private int hp;\n    public Stvura(int zdravi) { hp = 1; }\n    public int Hp => hp;\n}\nint Zdravi(int n)\n{\n    return new Stvura(n).Hp;\n}\n",
        solution="class Stvura\n{\n    private int hp;\n    public Stvura(int zdravi) { hp = zdravi; }\n    public int Hp => hp;\n}\nint Zdravi(int n)\n{\n    return new Stvura(n).Hp;\n}\n",
        tests=[show([20], 20), show([5], 5), hide([0], 0)])
