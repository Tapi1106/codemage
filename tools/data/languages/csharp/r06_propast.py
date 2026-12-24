"""C#, oblast 6: Propast. Hodnotové a odkazové typy, null, ?., ?? a int?."""
from kit import changed, code, hide, show


def fill(cs):
    cs.demo("r6_d1", "warden", ("Ukázka: dvě jména, jedna věc", "Demo: two names, one thing"),
        ("Spusť program. Pole je odkazový typ: druhá proměnná ukazuje na stejné pole. null znamená „nic“ a zápis ?? dosadí náhradu.",
         "Run the program. An array is a reference type: a second variable points to the same array. null means \"nothing\" and ?? supplies a stand-in."),
        code("""
            int[] lano = new[] { 5, 5, 5 };
            int[] druhyKonec = lano;
            druhyKonec[0] = 1;
            Console.WriteLine($"lano začíná uzlem {lano[0]}");

            string jmeno = null;
            Console.WriteLine(jmeno ?? "nikdo tu není");
        """))

    cs.predict("r6_q01", "cartographer", ("Předpověz: opis mapy", "Predict: the copied map"),
        ("Kartograf opisuje mapu dvěma způsoby. Prosté přiřazení dá druhé jméno pro tentýž seznam, new List<int>(mapa) udělá novou kopii. Co program vypíše?",
         "The cartographer copies a map in two ways. A plain assignment gives the same list a second name, new List<int>(mapa) makes a fresh copy. What does the program print?"),
        code("""
            var mapa = new List<int> { 1, 2 };
            var stejna = mapa;
            var opis = new List<int>(mapa);

            stejna.Add(3);
            opis.Add(4);

            Console.WriteLine(mapa.Count);
            Console.WriteLine(mapa[mapa.Count - 1]);
            Console.WriteLine(opis.Count);
        """), "3\n3\n3",
        hints=[("Kolik různých seznamů v programu opravdu je?", "How many different lists does the program really have?"),
               ("stejna a mapa jsou jeden seznam. opis vznikl z mapy ještě před přidáváním.", "stejna and mapa are one list. opis was made from mapa before anything was added.")])

    cs.write("r6_q02", "collector", ("Napiš: nová bedna v seznamu", "Write: a new crate on the list"),
        ("Sběratel chce seznam s přidanou bednou, ale jeho původní soupis musí zůstat netknutý. Vrať nový seznam: staré bedny a za nimi novou.",
         "The collector wants the list with a new crate added, but his original inventory must stay untouched. Return a new list: the old crates followed by the new one."),
        entry="SPridanim",
        starter=code("""
            List<int> SPridanim(List<int> bedny, int nova)
            {
                return bedny;
            }
        """),
        solution=code("""
            List<int> SPridanim(List<int> bedny, int nova)
            {
                var kopie = new List<int>(bedny);
                kopie.Add(nova);
                return kopie;
            }
        """),
        tests=[show([[3, 4], 7], [3, 4, 7]), changed([[1, 2], 9], [[1, 2], 9]), hide([[], 5], [5], "prázdný soupis"), changed([[8], 8], [[8], 8], False)],
        hints=[("Pokud do seznamu z parametru přidáš, změní se i ten volajícího.", "Adding to the list from the parameter changes the caller's list too."),
               ("Nejdřív udělej vlastní kopii a přidávej do ní.", "Make your own copy first and add to that.")])

    cs.blanks("r6_q03", "lamplighter", ("Doplň: chybějící údaje o lampě", "Fill in: missing lamp details"),
        ("V knize lamp někdy chybí majitel nebo množství oleje. Typ int? smí být i null. Doplň dvakrát ??, ať se za chybějící jméno vypíše „nikdo“ a za chybějící olej 0.",
         "The lamp ledger sometimes lacks an owner or the amount of oil. An int? may also be null. Fill in ?? twice so that a missing name reads \"nikdo\" and missing oil reads 0."),
        entry="Zaznam",
        starter=code("""
            string Zaznam(string majitel, int? olej)
            {
                string kdo = majitel ____ "nikdo";
                int kolik = olej ____ 0;
                return $"{kdo}: {kolik}";
            }
        """),
        solution=code("""
            string Zaznam(string majitel, int? olej)
            {
                string kdo = majitel ?? "nikdo";
                int kolik = olej ?? 0;
                return $"{kdo}: {kolik}";
            }
        """),
        tests=[show(["Ada", 5], "Ada: 5"), show([None, 2], "nikdo: 2"), hide(["Ivo", None], "Ivo: 0", "bez oleje"), hide([None, None], "nikdo: 0", "nic nezapsáno"), hide(["", 0], ": 0", "prázdné jméno není null")],
        hints=[("Zápis hledá hodnotu vlevo a jen když je null, vezme pravou.", "The form takes the value on the left and uses the right one only when it is null."),
               ("Operátor ?? funguje u textu i u čísla s otazníkem.", "The ?? operator works on text and on a number with a question mark alike.")])

    cs.fix("r6_q04", "forger", ("Oprav: ingoty bez nálepky", "Fix: ingots without a tag"),
        ("Kovářka sčítá délky nápisů na ingotech. Některý ingot nálepku nemá a v poli je místo ní null. Program na něm spadne. Ingot bez nálepky ať se počítá jako 0 znaků.",
         "The smith adds up the lengths of the tags on the ingots. Some ingot has no tag and holds null instead. The program crashes on it. An ingot without a tag should count as 0 characters."),
        entry="Znaky",
        starter=code("""
            int Znaky(string[] nalepky)
            {
                int celkem = 0;
                foreach (string nalepka in nalepky)
                {
                    celkem += nalepka.Length;
                }
                return celkem;
            }
        """),
        solution=code("""
            int Znaky(string[] nalepky)
            {
                int celkem = 0;
                foreach (string nalepka in nalepky)
                {
                    celkem += nalepka?.Length ?? 0;
                }
                return celkem;
            }
        """),
        tests=[show([["zlato", None]], 5), show([["cin", "med"]], 6), hide([[None]], 0, "jediný bez nálepky"), hide([[]], 0, "prázdná halda"), hide([[None, "", "ab"]], 2)],
        hints=[("Která položka pole nemá žádnou délku?", "Which item of the array has no length at all?"),
               ("Zápis ?. se na null nezeptá a vrátí null. Ten pak nahradíš pomocí ??.", "The ?. form does not ask a null and returns null. You then replace that with ??.")])

    cs.write("r6_q05", "lamplighter", ("Napiš: první rozsvícená", "Write: the first one lit"),
        ("Rozsvícená lampa hlásí jméno svého strážce, zhaslá hlásí null. Vrať jméno od první rozsvícené lampy. Když nesvítí žádná, vrať „tma“.",
         "A lit lamp reports the name of its keeper, a dead one reports null. Return the name from the first lit lamp. If none is lit, return \"tma\"."),
        entry="Prvni",
        starter=code("""
            string Prvni(string[] lampy)
            {
                return "";
            }
        """),
        solution=code("""
            string Prvni(string[] lampy)
            {
                foreach (string lampa in lampy)
                {
                    if (lampa != null)
                    {
                        return lampa;
                    }
                }
                return "tma";
            }
        """),
        tests=[show([[None, "Vit"]], "Vit"), show([["Ola", "Vit"]], "Ola"), hide([[]], "tma", "žádné lampy"), hide([[None, None]], "tma", "všude zhasnuto"), hide([[""]], "", "prázdné jméno není null")],
        hints=[("Hodnota null se dá poznat porovnáním.", "You can spot null with a comparison."),
               ("Jakmile najdeš první jméno, rovnou ho vrať. „tma“ patří až za cyklus.", "As soon as you find the first name, return it. \"tma\" belongs after the loop.")])

    cs.predict("r6_q06", "warden", ("Předpověz: kopie, nebo tentýž kámen", "Predict: a copy or the same stone"),
        ("struct je hodnota a přiřazení ho zkopíruje celý. class je odkaz a přiřazení zkopíruje jen adresu. Co program vypíše?",
         "A struct is a value and assignment copies all of it. A class is a reference and assignment copies only the address. What does the program print?"),
        code("""
            var kamen = new Kamen { Vaha = 10 };
            var druhy = kamen;
            druhy.Vaha = 3;

            var socha = new Socha { Vaha = 10 };
            var jina = socha;
            jina.Vaha = 3;

            Console.WriteLine(kamen.Vaha);
            Console.WriteLine(socha.Vaha);

            struct Kamen
            {
                public int Vaha;
            }

            class Socha
            {
                public int Vaha;
            }
        """), "10\n3",
        hints=[("Jediný rozdíl mezi Kamen a Socha je slovo na začátku definice.", "The only difference between Kamen and Socha is the word that starts the definition."),
               ("U struct vznikne druhá věc, u class jen druhé jméno.", "With a struct a second thing appears, with a class only a second name.")])

    cs.fix("r6_q07", "collector", ("Oprav: záloha, která se mění", "Fix: the backup that changes"),
        ("Sběratel si před prodejem udělá zálohu soupisu a z ní první kus odebere. Funkce ale zmenší i originál. Funkce má vrátit, kolik kusů zbylo v záloze, a originál nechat být. Soupis není prázdný.",
         "Before a sale the collector backs up his inventory and removes the first item from the backup. The function shrinks the original too. It should return how many items remain in the backup and leave the original alone. The inventory is not empty."),
        entry="PoProdeji",
        starter=code("""
            int PoProdeji(List<string> soupis)
            {
                var zaloha = soupis;
                zaloha.RemoveAt(0);
                return zaloha.Count;
            }
        """),
        solution=code("""
            int PoProdeji(List<string> soupis)
            {
                var zaloha = new List<string>(soupis);
                zaloha.RemoveAt(0);
                return zaloha.Count;
            }
        """),
        tests=[show([["vaza", "mince"]], 1), changed([["vaza", "mince"]], [["vaza", "mince"]]), hide([["prsten"]], 0, "jediný kus"), changed([["a", "b", "c"]], [["a", "b", "c"]], False)],
        hints=[("Kolik seznamů vzniklo, když se napsalo var zaloha = soupis?", "How many lists were created by var zaloha = soupis?"),
               ("Skutečná kopie vznikne jen novým seznamem postaveným z původního.", "A real copy appears only as a new list built from the original.")])

    cs.write("r6_q08", "cartographer", ("Napiš: nejhlubší sonda", "Write: the deepest probe"),
        ("Kartograf měří hloubku propasti sondami. Záporná čísla jsou vadná měření. Vrať největší platnou hloubku, a když žádná platná není, vrať null. Typ int? tu znamená „číslo, nebo nic“.",
         "The cartographer measures the depth of the chasm with probes. Negative numbers are faulty readings. Return the largest valid depth, or null when there is none. int? here means \"a number or nothing\"."),
        entry="Nejhlubsi",
        starter=code("""
            int? Nejhlubsi(int[] sondy)
            {
                return 0;
            }
        """),
        solution=code("""
            int? Nejhlubsi(int[] sondy)
            {
                int? nej = null;
                foreach (int sonda in sondy)
                {
                    if (sonda >= 0 && (nej == null || sonda > nej.Value))
                    {
                        nej = sonda;
                    }
                }
                return nej;
            }
        """),
        tests=[show([[5, 40, 12]], 40), show([[-1, -3]], None), hide([[]], None, "žádná sonda"), hide([[0]], 0, "nulová hloubka platí"), hide([[-1, 7, -9]], 7)],
        hints=[("Nula je platná hloubka, takže ji nejde použít jako „nic nenalezeno“.", "Zero is a valid depth, so it cannot stand for \"nothing found\"."),
               ("Začni s null a ulož první platné číslo. Další porovnávej s nej.Value, tedy s číslem uvnitř int?.", "Start with null and store the first valid number. Compare the rest with nej.Value, the number inside the int?.")])

    cs.modify("r6_q09", "forger", ("Uprav: seřazená kopie", "Modify: a sorted copy"),
        ("Funkce seřadí seznam rud, jenže tím přeházela i seznam, který dostala. Uprav ji, ať vrátí seřazenou kopii a původní seznam nechá, jak byl.",
         "The function sorts the list of ores, but in doing so it reorders the list it was given. Change it to return a sorted copy and leave the original as it was."),
        entry="Serazene",
        starter=code("""
            List<string> Serazene(List<string> rudy)
            {
                rudy.Sort();
                return rudy;
            }
        """),
        solution=code("""
            List<string> Serazene(List<string> rudy)
            {
                var kopie = new List<string>(rudy);
                kopie.Sort();
                return kopie;
            }
        """),
        tests=[show([["zinek", "cin", "med"]], ["cin", "med", "zinek"]), changed([["zinek", "cin"]], [["zinek", "cin"]]), hide([[]], [], "prázdný seznam"), changed([["c", "b", "a"]], [["c", "b", "a"]], False)],
        hints=[("Metoda Sort mění seznam, na kterém ji zavoláš.", "Sort changes the very list you call it on."),
               ("Řaď kopii, ne to, co ti přišlo parametrem.", "Sort a copy, not what came in as the parameter.")])

    cs.predict("r6_q10", "warden", ("Předpověz: kdo se opravdu změnil", "Predict: who really changed"),
        ("Metoda dostane odkaz na truhlu. Když změní její obsah, uvidíš to venku. Když do parametru přiřadí novou truhlu, změní jen svůj lístek s adresou. Co program vypíše?",
         "A method receives a reference to a chest. Changing its contents is visible outside. Assigning a new chest to the parameter only changes the method's own note with the address. What does the program print?"),
        code("""
            var truhla = new Truhla { Zlato = 10 };
            Pridej(truhla);
            Console.WriteLine(truhla.Zlato);
            Vymen(truhla);
            Console.WriteLine(truhla.Zlato);

            void Pridej(Truhla t)
            {
                t.Zlato += 5;
            }

            void Vymen(Truhla t)
            {
                t = new Truhla { Zlato = 999 };
                t.Zlato += 1;
            }

            class Truhla
            {
                public int Zlato;
            }
        """), "15\n15",
        hints=[("Na kterou truhlu ukazuje t po řádku s new?", "Which chest does t point to after the line with new?"),
               ("Parametr je kopie odkazu. Nové přiřazení do něj venkovní proměnnou nemění.", "The parameter is a copy of the reference. Assigning to it does not change the outer variable.")])

    cs.blanks("r6_q11", "lamplighter", ("Doplň: barva lampy, která nemusí být", "Fill in: the colour of a lamp that may not exist"),
        ("Lampa buď visí, nebo chybí a pak je null. Doplň ?. a ??, ať funkce vrátí barvu lampy, nebo „tma“, když lampa chybí nebo barvu nemá.",
         "A lamp either hangs there or is missing, in which case it is null. Fill in ?. and ?? so that the function returns the lamp's colour, or \"tma\" when the lamp is missing or has no colour."),
        entry="Barva",
        starter=code("""
            class Lampa
            {
                public string Odstin;
            }

            string Barva(bool visi, string odstin)
            {
                Lampa lampa = visi ? new Lampa { Odstin = odstin } : null;
                return lampa____Odstin ____ "tma";
            }
        """),
        solution=code("""
            class Lampa
            {
                public string Odstin;
            }

            string Barva(bool visi, string odstin)
            {
                Lampa lampa = visi ? new Lampa { Odstin = odstin } : null;
                return lampa?.Odstin ?? "tma";
            }
        """),
        tests=[show([True, "rudá"], "rudá"), show([False, "modrá"], "tma"), hide([True, None], "tma", "lampa bez barvy"), hide([True, ""], "", "prázdná barva není null")],
        hints=[("Jeden zápis chrání před chybějící lampou, druhý dosadí náhradu.", "One form guards against a missing lamp, the other supplies the stand-in."),
               ("Operátor ?. čte člen jen u existujícího objektu a ?? řeší, co dělat s null.", "The ?. operator reads a member only from an existing object and ?? decides what to do with null.")])

    cs.hack("r6_q12", "cartographer", ("Cvičný hack: dvě jména pro propast", "Practice hack: two names for the pit"),
        ("Kartograf na tebe posílá propad, jehož sílu drží pole se dvěma jmény. Přepsat smíš jen řádky s [EDIT]. Zařiď, ať ti neublíží.",
         "The cartographer sends a collapse at you whose strength is held by an array with two names. You may rewrite only the lines marked [EDIT]. Make sure it does not hurt you."),
        "Propad",
        code("""
            Spell Propad(Target t, Target kartograf)
            {
                int[] sila = new[] { 0 };
                int[] atrapa = new[] { 0 };
                int[] zaznam = sila;                // [EDIT]
                zaznam[0] = 18;                     // [EDIT]
                return new Spell { Hit = true, Damage = sila[0], Element = Element.Earth, Target = t };
            }
        """),
        code("""
            Spell Propad(Target t, Target kartograf)
            {
                int[] sila = new[] { 0 };
                int[] atrapa = new[] { 0 };
                int[] zaznam = atrapa;              // [EDIT]
                zaznam[0] = 18;                     // [EDIT]
                return new Spell { Hit = true, Damage = sila[0], Element = Element.Earth, Target = t };
            }
        """),
        hints=[("Které pole čte poslední řádek a kdo do něj zapisuje?", "Which array does the last line read and who writes into it?"),
               ("Dvě jména mohou mířit na jedno pole. Zápis přes jedno se pak projeví i v druhém.", "Two names can point at one array. Writing through one then shows in the other.")])

    # ---- malé úlohy polních úkolů

    cs.field(6, ("Když je jméno null, vrať „poutník“.", "When the name is null, return \"poutník\"."),
        entry="Oslovit",
        starter="string Oslovit(string jmeno)\n{\n    return jmeno;\n}\n",
        solution="string Oslovit(string jmeno)\n{\n    return jmeno ?? \"poutník\";\n}\n",
        tests=[show(["Ela"], "Ela"), show([None], "poutník"), hide([""], "")])
    cs.field(6, ("Vrať délku textu, pro null nulu.", "Return the length of the text, zero for null."),
        entry="Delka",
        starter="int Delka(string s)\n{\n    return s.Length;\n}\n",
        solution="int Delka(string s)\n{\n    return s?.Length ?? 0;\n}\n",
        tests=[show(["mag"], 3), show([None], 0), hide([""], 0)])
    cs.field(6, ("Vrať první prvek zvětšený o jedna. Předané pole metoda změnit nesmí.", "Return the first item increased by one. The method must not change the array it gets."),
        entry="Dalsi",
        starter="int Dalsi(int[] a)\n{\n    a[0]++;\n    return a[0];\n}\n",
        solution="int Dalsi(int[] a)\n{\n    return a[0] + 1;\n}\n",
        tests=[show([[1]], 2), changed([[5]], [[5]]), hide([[-1]], 0)])
    cs.field(6, ("Chybějící počet znamená nulu. Vrať součet obou.", "A missing amount means zero. Return the sum of both."),
        entry="Soucet",
        starter="int Soucet(int? a, int? b)\n{\n    return (a ?? 0) + (b ?? 1);\n}\n",
        solution="int Soucet(int? a, int? b)\n{\n    return (a ?? 0) + (b ?? 0);\n}\n",
        tests=[show([2, 3], 5), show([None, None], 0), hide([4, None], 4)])
    cs.field(6, ("Přidej do seznamu nulu na konec a původní seznam neměň.", "Add a zero to the end without changing the original list."),
        entry="SNulou",
        starter="List<int> SNulou(List<int> a)\n{\n    var b = a;\n    b.Add(0);\n    return b;\n}\n",
        solution="List<int> SNulou(List<int> a)\n{\n    var b = new List<int>(a);\n    b.Add(0);\n    return b;\n}\n",
        tests=[show([[1]], [1, 0]), changed([[2]], [[2]]), hide([[]], [0])])
