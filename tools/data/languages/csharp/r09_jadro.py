"""C#, oblast 9: Jádro. throw, try, catch, finally a vlastní výjimky."""
from kit import code, hide, rule, show


def fill(cs):
    cs.demo("r9_d1", "keeper", ("Ukázka: když se jádro otřese", "Demo: when the Core shudders"),
        ("Spusť program. throw vyhodí výjimku a zbytek bloku try se přeskočí. Blok catch ji zachytí a finally proběhne vždy, ať to dopadne jakkoli.",
         "Run the program. throw raises an exception and the rest of the try block is skipped. The catch block handles it and finally always runs, whatever happens."),
        code("""
            try
            {
                Console.WriteLine("otevírám bránu");
                throw new InvalidOperationException("brána drhne");
            }
            catch (InvalidOperationException chyba)
            {
                Console.WriteLine($"chyceno: {chyba.Message}");
            }
            finally
            {
                Console.WriteLine("zámek zacvakl");
            }
        """))

    cs.predict("r9_q01", "sentinel", ("Předpověz: hlídka narazí", "Predict: the sentry hits trouble"),
        ("Po throw se už ve stejném bloku nic nevykoná. Řízení skočí do catch a pak dál za celý příkaz. Co program vypíše?",
         "After a throw nothing else in the same block runs. Control jumps to catch and then carries on after the whole statement. What does the program print?"),
        code("""
            for (int hlidka = 1; hlidka <= 3; hlidka++)
            {
                try
                {
                    if (hlidka == 2)
                    {
                        throw new Exception("stín");
                    }
                    Console.WriteLine($"{hlidka}: klid");
                }
                catch (Exception e)
                {
                    Console.WriteLine($"{hlidka}: {e.Message}");
                }
                finally
                {
                    Console.WriteLine("zapsáno");
                }
            }
        """), "1: klid\nzapsáno\n2: stín\nzapsáno\n3: klid\nzapsáno",
        hints=[("Pro každou hlídku zvlášť urči, jestli se vyhodí výjimka.", "For each sentry decide whether an exception is thrown."),
               ("finally proběhne po try i po catch, pokaždé.", "finally runs after try and after catch, every time.")])

    cs.write("r9_q02", "chronicler", ("Napiš: rok z kroniky", "Write: the year in the chronicle"),
        ("Kronikář přepisuje letopočty z potrhaných listů. Vrať číslo, které je v textu, a když text číslo není, vrať -1. int.Parse v tom případě vyhodí FormatException.",
         "The chronicler copies years from torn pages. Return the number in the text, or -1 when the text is not a number. In that case int.Parse throws FormatException."),
        entry="Rok",
        starter=code("""
            int Rok(string zapis)
            {
                return 0;
            }
        """),
        solution=code("""
            int Rok(string zapis)
            {
                try
                {
                    return int.Parse(zapis);
                }
                catch (FormatException)
                {
                    return -1;
                }
            }
        """),
        tests=[show(["1204"], 1204), show(["??"], -1), hide([""], -1, "prázdný list"), hide(["0"], 0, "rok nula platí"), hide(["12a"], -1)],
        hints=[("Nebezpečný je jen jeden řádek. Obal ho do try.", "Only one line is risky. Wrap it in try."),
               ("Chybu zachytí catch s typem FormatException a uvnitř vrátíš náhradu.", "A catch with the type FormatException handles the error and returns the stand-in there.")])

    cs.write("r9_q03", "debugger", ("Napiš: střežený odběr many", "Write: a guarded mana withdrawal"),
        ("Ladička chce, aby metoda Odecti při větším odběru, než je stav, vyhodila InvalidOperationException se zprávou „málo many“. Metoda Zkus to už zachytává, stačí doplnit Odecti.",
         "The debugger wants Odecti to throw InvalidOperationException with the message \"málo many\" when more is taken than there is. The method Zkus already catches it, so only Odecti needs completing."),
        entry="Zkus",
        starter=code("""
            int Odecti(int stav, int kolik)
            {
                return stav - kolik;
            }

            string Zkus(int stav, int kolik)
            {
                try
                {
                    int zbytek = Odecti(stav, kolik);
                    return $"zbývá {zbytek}";
                }
                catch (InvalidOperationException e)
                {
                    return e.Message;
                }
            }
        """),
        solution=code("""
            int Odecti(int stav, int kolik)
            {
                if (kolik > stav)
                {
                    throw new InvalidOperationException("málo many");
                }
                return stav - kolik;
            }

            string Zkus(int stav, int kolik)
            {
                try
                {
                    int zbytek = Odecti(stav, kolik);
                    return $"zbývá {zbytek}";
                }
                catch (InvalidOperationException e)
                {
                    return e.Message;
                }
            }
        """),
        tests=[show([10, 3], "zbývá 7"), show([2, 5], "málo many"), hide([5, 5], "zbývá 0", "přesně na nulu"), hide([0, 1], "málo many"), hide([0, 0], "zbývá 0")],
        hints=[("Zkontroluj podmínku dřív, než něco odečteš.", "Check the condition before you subtract anything."),
               ("Chybu vyhodíš příkazem throw new s typem a textem zprávy.", "You raise the error with throw new, giving the type and the message text.")])

    cs.fix("r9_q04", "pilgrim", ("Oprav: jeden špatný kámen", "Fix: one bad stone"),
        ("Poutnice sčítá váhy kamenů zapsané textem. Špatný zápis má funkce jen přeskočit, jenže po prvním přestane sčítat úplně. Oprav ji.",
         "The pilgrim adds up stone weights written as text. The function should just skip a bad entry, but after the first one it stops adding altogether. Fix it."),
        entry="Soucet",
        starter=code("""
            int Soucet(string[] vahy)
            {
                int celkem = 0;
                try
                {
                    foreach (string zapis in vahy)
                    {
                        celkem += int.Parse(zapis);
                    }
                }
                catch (FormatException)
                {
                }
                return celkem;
            }
        """),
        solution=code("""
            int Soucet(string[] vahy)
            {
                int celkem = 0;
                foreach (string zapis in vahy)
                {
                    try
                    {
                        celkem += int.Parse(zapis);
                    }
                    catch (FormatException)
                    {
                    }
                }
                return celkem;
            }
        """),
        tests=[show([["3", "x", "4"]], 7), show([["5", "6"]], 11), hide([["?", "?"]], 0, "nic platného"), hide([[]], 0, "žádné kameny"), hide([["a", "2", "b", "8"]], 10)],
        hints=[("Kam skočí program po chybě uvnitř cyklu?", "Where does the program jump after an error inside the loop?"),
               ("Blok try má obalit jen jeden krok, ne celý cyklus.", "The try block should wrap just one step, not the whole loop.")])

    cs.fix("r9_q05", "debugger", ("Oprav: brána, která zůstala otevřená", "Fix: the gate left open"),
        ("Brána se při průchodu otevře a po něm má zavřít, i když průchod selže. Při záporném počtu poutníků ale vyletí výjimka dřív, než se stihne zavřít. Funkce vrací, kolik bran zůstalo otevřených, a má to být vždycky nula. Oprav metodu Brana.",
         "A gate opens for a passage and must close afterwards even if the passage fails. With a negative number of pilgrims an exception flies out before the gate can close. The function returns how many gates stayed open and that should always be zero. Fix the Brana method."),
        entry="Otevrene",
        starter=code("""
            int otevrene = 0;

            void Projdi(int poutnici)
            {
                if (poutnici < 0)
                {
                    throw new ArgumentException("záporný počet");
                }
            }

            void Brana(int poutnici)
            {
                otevrene++;
                Projdi(poutnici);
                otevrene--;
            }

            int Otevrene(int[] pruchody)
            {
                foreach (int p in pruchody)
                {
                    try
                    {
                        Brana(p);
                    }
                    catch (ArgumentException)
                    {
                    }
                }
                return otevrene;
            }
        """),
        solution=code("""
            int otevrene = 0;

            void Projdi(int poutnici)
            {
                if (poutnici < 0)
                {
                    throw new ArgumentException("záporný počet");
                }
            }

            void Brana(int poutnici)
            {
                otevrene++;
                try
                {
                    Projdi(poutnici);
                }
                finally
                {
                    otevrene--;
                }
            }

            int Otevrene(int[] pruchody)
            {
                foreach (int p in pruchody)
                {
                    try
                    {
                        Brana(p);
                    }
                    catch (ArgumentException)
                    {
                    }
                }
                return otevrene;
            }
        """),
        tests=[show([[2, -1, 3]], 0), show([[5, 6]], 0), hide([[-1, -2, -3]], 0, "samé chyby"), hide([[]], 0, "nikdo nejde")],
        hints=[("Které řádky se po vyhozené výjimce už nevykonají?", "Which lines no longer run after an exception is thrown?"),
               ("Úklid, který musí proběhnout vždy, patří do finally.", "Cleanup that must always happen belongs in finally.")])

    cs.predict("r9_q06", "keeper", ("Předpověz: výjimka stoupá jádrem", "Predict: the exception climbs through the Core"),
        ("Když metoda výjimku nechytí, probublá k volajícímu. Cestou se vykonají všechny bloky finally. Co program vypíše?",
         "When a method does not catch an exception it bubbles up to the caller. Every finally block on the way runs. What does the program print?"),
        code("""
            try
            {
                Stred();
                Console.WriteLine("vše v pořádku");
            }
            catch (Exception e)
            {
                Console.WriteLine($"Strážce: {e.Message}");
            }

            void Stred()
            {
                try
                {
                    Hlubina();
                    Console.WriteLine("střed hotov");
                }
                finally
                {
                    Console.WriteLine("střed uklízí");
                }
            }

            void Hlubina()
            {
                Console.WriteLine("v hlubině");
                throw new Exception("prasklina");
            }
        """), "v hlubině\nstřed uklízí\nStrážce: prasklina",
        hints=[("Kde je první catch, který výjimku zastaví?", "Where is the first catch that stops the exception?"),
               ("Řádky za voláním, které selhalo, se přeskočí. finally ale ne.", "Lines after the failing call are skipped. finally is not.")])

    cs.write("r9_q07", "sentinel", ("Napiš: vlastní chyba hlídky", "Write: the sentry's own error"),
        ("Hlídka chce vlastní typ výjimky pro prázdnou truhlu. Napiš třídu PrazdnaTruhla, která je výjimkou a přijme zprávu, a doplň Over(mince): když mincí není aspoň jedna, vyhodí ji se zprávou „nic tu není“, jinak neudělá nic. Funkci Vyber neměň.",
         "The sentry wants their own exception type for an empty chest. Write the class PrazdnaTruhla which is an exception and takes a message, and complete Over(mince): when there is not at least one coin it throws it with the message “nic tu není” (nothing here), otherwise it does nothing. Do not change Vyber."),
        entry="Vyber",
        starter=code("""
            string Vyber(int mince)
            {
                try
                {
                    Over(mince);
                    return $"mince: {mince}";
                }
                catch (Exception e)
                {
                    return $"{e.GetType().Name}: {e.Message}";
                }
            }

            void Over(int mince)
            {
            }
        """),
        solution=code("""
            string Vyber(int mince)
            {
                try
                {
                    Over(mince);
                    return $"mince: {mince}";
                }
                catch (Exception e)
                {
                    return $"{e.GetType().Name}: {e.Message}";
                }
            }

            void Over(int mince)
            {
                if (mince <= 0)
                {
                    throw new PrazdnaTruhla("nic tu není");
                }
            }

            class PrazdnaTruhla : Exception
            {
                public PrazdnaTruhla(string zprava) : base(zprava)
                {
                }
            }
        """),
        tests=[show([5], "mince: 5"), show([0], "PrazdnaTruhla: nic tu není"), hide([-3], "PrazdnaTruhla: nic tu není", "záporný počet"), hide([1], "mince: 1")],
        hints=[("Každá výjimka je třída, která stojí na jedné základní: class Jmeno : Exception.", "Every exception is a class built on one basic one: class Name : Exception."),
               ("Zprávu předá konstruktoru předka zápis : base(zprava).", "The notation : base(zprava) passes the message to the parent's constructor.")])

    cs.modify("r9_q08", "pilgrim", ("Uprav: chyba s číslem brány", "Modify: an error with a gate number"),
        ("Funkce hlásí jen zprávu „zavřeno“. Poutnice chce vědět i číslo brány. Udělej vlastní výjimku BranaChyba, která z čísla složí zprávu „brána 4 zavřeno“, a vyhazuj ji.",
         "The function only reports the message \"zavřeno\". The pilgrim wants the gate number too. Make your own exception BranaChyba that builds the message \"brána 4 zavřeno\" from the number, and throw it."),
        entry="Projdi",
        starter=code("""
            string Projdi(int brana, bool otevrena)
            {
                try
                {
                    if (!otevrena)
                    {
                        throw new Exception("zavřeno");
                    }
                    return "prošla";
                }
                catch (Exception e)
                {
                    return e.Message;
                }
            }
        """),
        solution=code("""
            class BranaChyba : Exception
            {
                public BranaChyba(int cislo) : base($"brána {cislo} zavřeno")
                {
                }
            }

            string Projdi(int brana, bool otevrena)
            {
                try
                {
                    if (!otevrena)
                    {
                        throw new BranaChyba(brana);
                    }
                    return "prošla";
                }
                catch (BranaChyba e)
                {
                    return e.Message;
                }
            }
        """),
        uses=[rule(r"class\s+BranaChyba\s*:\s*(?:System\s*\.\s*)?Exception\b",
                   "Udělej vlastní výjimku BranaChyba.", "Make your own exception BranaChyba.")],
        tests=[show([4, False], "brána 4 zavřeno"), show([1, True], "prošla"), hide([0, False], "brána 0 zavřeno", "nultá brána"), hide([12, False], "brána 12 zavřeno")],
        hints=[("Konstruktor vlastní výjimky může dostat cokoli a zprávu si z toho poskládat.", "The constructor of your exception may take anything and build the message from it."),
               ("Text se znakem $ pošli konstruktoru předka přes base.", "Send a $ text to the base constructor through base.")])

    cs.parsons("r9_q09", "chronicler", ("Seřaď: zápis do kroniky", "Put in order: writing the chronicle"),
        ("Kronikář dělí dvě čísla a do kroniky zapíše podíl, při dělení nulou místo něj „nelze“. Na konec vždycky přidá „ zapsáno“, takže vznikne třeba „3 zapsáno“ nebo „nelze zapsáno“. Seřaď řádky, jeden nepatří nikam.",
         "The chronicler divides two numbers and writes the quotient into the chronicle, or \"nelze\" (cannot be done) on division by zero. \" zapsáno\" (recorded) is always added at the end, giving \"3 zapsáno\" or \"nelze zapsáno\". Order the lines, one belongs nowhere."),
        entry="Zapis",
        lines=["string Zapis(int celek, int dilu)", "{", "    string text = \"\";", "    try", "    {", "        text += celek / dilu;", "    }",
               "    catch (DivideByZeroException)", "    {", "        text += \"nelze\";", "    }", "    finally", "    {", "        text += \" zapsáno\";", "    }", "    return text;", "}"],
        distractors=["        text = \" zapsáno\";"],
        tests=[show([9, 3], "3 zapsáno"), show([5, 0], "nelze zapsáno"), hide([0, 4], "0 zapsáno", "nula se dělit dá"), hide([7, 2], "3 zapsáno")],
        hints=[("Nejdřív try, hned po něm catch a až na konci finally.", "First try, right after it catch, and only then finally."),
               ("Poslední kus textu má přibýt, ať dělení vyšlo nebo ne.", "The last piece of text should be added whether the division worked or not.")])

    cs.write("r9_q10", "sentinel", ("Napiš: průměr z hlídek", "Write: the average of the patrols"),
        ("Hlídka zapsala časy obchůzek textem, některé zápisy jsou nečitelné. Vrať celočíselný průměr čitelných. Když není čitelný žádný, vyhoď InvalidOperationException, chyť ji a vrať -1.",
         "The sentry logged patrol times as text and some entries are unreadable. Return the whole-number average of the readable ones. When there are none, throw InvalidOperationException, catch it and return -1."),
        entry="Prumer",
        starter=code("""
            int Prumer(string[] casy)
            {
                return 0;
            }
        """),
        solution=code("""
            int Prumer(string[] casy)
            {
                try
                {
                    var platne = new List<int>();
                    foreach (string cas in casy)
                    {
                        try
                        {
                            platne.Add(int.Parse(cas));
                        }
                        catch (FormatException)
                        {
                        }
                    }
                    if (platne.Count == 0)
                    {
                        throw new InvalidOperationException("žádný záznam");
                    }
                    return platne.Sum() / platne.Count;
                }
                catch (InvalidOperationException)
                {
                    return -1;
                }
            }
        """),
        tests=[show([["10", "20"]], 15), show([["4", "?", "7"]], 5), hide([[]], -1, "prázdný zápisník"), hide([["x", "y"]], -1, "nic čitelného"), hide([["0"]], 0, "nula je platná")],
        hints=[("Nejdřív posbírej jen čísla, která jdou přečíst, a teprve potom počítej průměr.", "First collect only the numbers that can be read, only then average them."),
               ("Jeden try patří okolo čtení jednoho zápisu a druhý okolo výpočtu.", "One try goes around reading a single entry and another around the calculation.")])

    cs.hack("r9_q11", "pilgrim", ("Cvičný hack: past v poli", "Practice hack: the trap in the array"),
        ("Poutnice na tebe nastražila past, která sklapne jen tehdy, když všechno proběhne bez chyby. Přepsat smíš jen řádky s [EDIT]. Využij, že chyba přeruší blok try, ať ti past neublíží.",
         "The pilgrim has set a trap that only goes off when nothing fails. You may rewrite only the lines marked [EDIT]. Use the fact that an error interrupts the try block so the trap does not hurt you."),
        "Past",
        code("""
            Spell Past(Target t, Target poutnice)
            {
                int[] zamek = new[] { 1, 2, 3 };
                int sila = 0;
                try
                {
                    int klic = zamek[2];                // [EDIT]
                    sila = klic * 5;
                }
                catch (IndexOutOfRangeException)
                {
                    sila = 0;
                }
                return new Spell { Hit = true, Damage = sila, Element = Element.Arcane, Target = t };
            }
        """),
        code("""
            Spell Past(Target t, Target poutnice)
            {
                int[] zamek = new[] { 1, 2, 3 };
                int sila = 0;
                try
                {
                    int klic = zamek[3];                // [EDIT]
                    sila = klic * 5;
                }
                catch (IndexOutOfRangeException)
                {
                    sila = 0;
                }
                return new Spell { Hit = true, Damage = sila, Element = Element.Arcane, Target = t };
            }
        """),
        hints=[("Který řádek může skončit chybou, když ho trochu upravíš?", "Which line can end in an error if you change it a little?"),
               ("Index mimo pole vyhodí výjimku a zbytek bloku try se přeskočí.", "An index outside the array throws and the rest of the try block is skipped.")])

    # ---- malé úlohy polních úkolů

    cs.field(9, ("Vrať a děleno b. Dělení nulou zachyť a vrať 0.", "Return a divided by b. Catch division by zero and return 0."),
        entry="Podil",
        starter="int Podil(int a, int b)\n{\n    return a / b;\n}\n",
        solution="int Podil(int a, int b)\n{\n    try { return a / b; }\n    catch (DivideByZeroException) { return 0; }\n}\n",
        tests=[show([8, 2], 4), show([5, 0], 0), hide([0, 3], 0)])
    cs.field(9, ("Převeď text na číslo. Když v něm číslo není, vrať 0.", "Turn the text into a number. When it holds no number, return 0."),
        entry="Cislo",
        starter="int Cislo(string s)\n{\n    return int.Parse(s);\n}\n",
        solution="int Cislo(string s)\n{\n    try { return int.Parse(s); }\n    catch (FormatException) { return 0; }\n}\n",
        tests=[show(["15"], 15), show(["abc"], 0), hide([""], 0)])
    cs.field(9, ("Funkce vrací počet jako text. Záporný počet má skončit výjimkou a funkce pak vrátí „chyba“.", "The function returns the amount as text. A negative amount should end in an exception and the function then returns \"chyba\" (error)."),
        entry="Zkus",
        starter="string Zkus(int n)\n{\n    try\n    {\n        return $\"{n}\";\n    }\n    catch (ArgumentException) { return \"chyba\"; }\n}\n",
        solution="string Zkus(int n)\n{\n    try\n    {\n        if (n < 0) { throw new ArgumentException(\"záporné\"); }\n        return $\"{n}\";\n    }\n    catch (ArgumentException) { return \"chyba\"; }\n}\n",
        tests=[show([3], "3"), show([-1], "chyba"), hide([0], "0")])
    cs.field(9, ("Vrať prvek na indexu i. Čtení mimo pole má vrátit -1.", "Return the item at index i. Reading outside the array should return -1."),
        entry="Prvek",
        starter="int Prvek(int[] a, int i)\n{\n    return a[i];\n}\n",
        solution="int Prvek(int[] a, int i)\n{\n    try { return a[i]; }\n    catch (IndexOutOfRangeException) { return -1; }\n}\n",
        tests=[show([[4, 5], 1], 5), show([[4, 5], 2], -1), hide([[], 0], -1)])
    cs.field(9, ("Počítadlo pokusů má narůst, ať dělení vyjde nebo ne.", "The attempt counter should grow whether the division works or not."),
        entry="Pokusy",
        starter="int Pokusy(int b)\n{\n    int pocet = 0;\n    try\n    {\n        int x = 10 / b;\n        pocet++;\n    }\n    catch (DivideByZeroException) { }\n    return pocet;\n}\n",
        solution="int Pokusy(int b)\n{\n    int pocet = 0;\n    try\n    {\n        int x = 10 / b;\n    }\n    catch (DivideByZeroException) { }\n    finally { pocet++; }\n    return pocet;\n}\n",
        tests=[show([2], 1), show([0], 1), hide([5], 1)])
