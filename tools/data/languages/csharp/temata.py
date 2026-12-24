"""Osnova C# pro Kodex a výzvy na nástěnce."""
from kit import code, hide, load, show


def fill(lang):
    def topic(key, region, name, text, mistake, example, start, options, task,
              body, *, starter="return 0;", helpers="", signature="int Cviceni(int n)", tests=None):
        def method(contents):
            lines = code(contents).splitlines()
            return (signature + " {\n" + "".join(f"    {line}\n" for line in lines)
                    + "}\n" + ("\n" + code(helpers) if helpers else ""))

        lang.topic(key, region, name, text, mistake, code(example), start, options, text,
                   task, method(starter), method(body), entry="Cviceni", tests=tests)

    topic("variables", 1, ("Celá čísla a proměnné", "Whole numbers and variables"),
        ("Příkaz int lucerny = 3; uloží celé číslo pod jménem lucerny. Dalším přiřazením můžeš hodnotu změnit.",
         "The statement int lucerny = 3; stores a whole number under the name lucerny. You can change it with another assignment."),
        ("Zápis int potřebuje celou hodnotu. Pro desetinné číslo se hodí double.",
         "An int holds a whole value. Use double for a fractional number."),
        "int n = {v};\nn = n + 4;\nConsole.WriteLine(n);", 3, ["7", "3", "12"],
        ("Na skladě je n knotů. Přijde další krabička se šesti. Vrať celkový počet.",
         "There are n wicks in stock. Another box brings six. Return the total."),
        "int knoty = n + 6;\nreturn knoty;")
    topic("integer_division", 1, ("Dělení a desetinná čísla", "Division and fractions"),
        ("Dělení dvou int dá celé číslo. Stačí jeden operand double, třeba 2.0, a výsledek si ponechá desetinnou část.",
         "Dividing two ints gives a whole number. A single double operand such as 2.0 keeps the fractional part."),
        ("Výsledek int dělení už zlomek ztratil. Převedením hotového výsledku ho nezískáš zpět.",
         "Integer division has already discarded the fraction. Converting its result cannot bring the fraction back."),
        "int n = {v};\nConsole.WriteLine(n / 2.0);", 7, ["3.5", "3", "4"],
        ("Z n kuliček dělej celé sáčky po čtyřech. Vrať počet plných sáčků.",
         "Pack n marbles into bags of four. Return the number of full bags."),
        "return n / 4;")
    topic("modulo", 1, ("Zbytek po dělení", "Remainder"),
        ("Operátor % vrací zbytek. U nezáporných čísel je n % 5 počet kusů, které zbudou po skupinách po pěti.",
         "The % operator returns the remainder. For nonnegative numbers, n % 5 gives the amount left after making groups of five."),
        ("Zbytek neříká, kolik celých skupin vzniklo.", "The remainder does not count complete groups."),
        "Console.WriteLine({v} % 5);", 12, ["2", "5", "10"],
        ("Polož n mincí do řad po třech. Vrať počet mincí mimo celé řady.",
         "Arrange n coins in rows of three. Return the number left outside complete rows."),
        "return n % 3;", tests=[show([5], 2), show([6], 0), hide(["{a}"], None)])
    topic("cs_interpolation", 1, ("Proměnná v textu", "A variable in text"),
        ('V textu s úvodním $ nahradí C# obsah složených závorek jeho hodnotou. Zkus $"Zásoba: {n}".',
         'In a string with a leading $, C# replaces the braces and their content with the value. Try $"Stock: {n}".'),
        ("Bez znaku $ zůstanou závorky součástí výpisu.", "Without $, the braces remain in the output."),
        'var n = {v};\nConsole.WriteLine($"#{n}");', 4, ["#4", "#n", "#{n}"],
        ("Vrať štítek z písmene R a čísla n, například R4.",
         "Return a label made from R and the number n, for example R4."),
        'return $"R{n}";', signature="string Cviceni(int n)", starter='return "";')
    topic("conditions", 2, ("Rozhodování s if", "Decisions with if"),
        ("Příkaz if spustí blok, jen když výraz v závorce dává true. Pro druhou možnost máš else.",
         "An if statement runs its block only if the expression in parentheses is true. Use else for the other branch."),
        ("Podmínka n > 4 nezahrnuje n rovno 4.", "The condition n > 4 leaves out n equal to 4."),
        "int n = {v};\nif (n >= 6) Console.WriteLine(1);\nelse Console.WriteLine(0);", 6, ["1", "0", "6"],
        ("Vrať 2 při nejméně pěti kusech. Při menším počtu vrať 1.",
         "Return 2 for at least five pieces. Return 1 for fewer."),
        "if (n >= 5) return 2;\nreturn 1;")
    topic("short_circuit", 2, ("Podmínky s && a ||", "Conditions with && and ||"),
        ("U && se pravá strana zkouší teprve, když levá platí. U || se pravá strana zkouší, až když levá neplatí.",
         "With && the right side is checked only if the left side is true. With || the right side is checked only if the left side is false."),
        ("Před dělením proměnnou ověř, že není nula, na levé straně &&.",
         "Before dividing by a variable, check that it is nonzero on the left side of &&."),
        "int n = {v};\nConsole.WriteLine(n != 0 && 12 / n > 2);", 0, ["False", "True", "0"],
        ("Vrať true, když lze číslo 12 dělit n beze zbytku. Pro n rovno nule vrať false.",
         "Return true if 12 is divisible by n. Return false for zero."),
        "return n != 0 && 12 % n == 0;", signature="bool Cviceni(int n)", starter="return false;",
        tests=[show([0], False), show([3], True), hide(["{a}"], False), hide([5], False)])
    topic("cs_switch", 2, ("Výraz switch", "A switch expression"),
        ("Výraz n switch { 1 => 8, _ => 0 } vybere výslednou hodnotu podle n. Podtržítko pokryje ostatní možnosti.",
         "The expression n switch { 1 => 8, _ => 0 } selects a value based on n. The underscore covers remaining cases."),
        ("Obecnou větev s _ dej až nakonec.", "Put the catch-all arm with _ last."),
        "int n = {v};\nConsole.WriteLine(n switch { 2 => 7, 3 => 9, _ => 0 });", 3, ["9", "7", "0"],
        ("Vrať cenu podle čísla žetonu. Žeton 2 stojí 11, žeton 3 stojí 15. Ostatní mají cenu 1.",
         "Return the price by token number. Token 2 costs 11, token 3 costs 15, and all others cost 1."),
        "return n switch { 2 => 11, 3 => 15, _ => 1 };")
    topic("loops", 3, ("Opakování s for", "Repetition with for"),
        ("V for (int i = 0; i < n; i++) nastavíš počáteční hodnotu, mez a krok. Pro kladné n proběhne tělo právě nkrát.",
         "In for (int i = 0; i < n; i++), set the initial value, the limit and the step. For positive n, the body runs n times."),
        ("Podmínka i <= n by při startu na nule přidala jeden průchod.",
         "Starting at zero with i <= n would add an extra pass."),
        "int soucet = 0;\nfor (int i = 0; i < {v}; i++) soucet += i;\nConsole.WriteLine(soucet);",
        4, ["6", "10", "4"],
        ("Sečti čísla od 1 do n včetně. Pro n rovno nule vrať nulu.",
         "Add the numbers from 1 through n. Return zero for n equal to zero."),
        "int soucet = 0;\nfor (int i = 1; i <= n; i++) soucet += i;\nreturn soucet;")
    topic("functions", 4, ("Metody a argumenty", "Methods and arguments"),
        ("Metoda se jménem a parametry oddělí samostatný výpočet. Parametru int sazba předáš hodnotu při volání.",
         "A named method with parameters separates out a calculation. You pass a value for the int sazba parameter at the call."),
        ("Při volání pohlídej pořadí argumentů.", "Check the order of the arguments at the call."),
        "Console.WriteLine(Clo({v}, 2));\nint Clo(int kusy, int sazba) { return kusy * sazba; }", 4, ["8", "4", "2"],
        ("Použij metodu Clo se sazbou 2 a přičti jednu minci za doklad.",
         "Use the Clo method with a rate of 2 and add one coin for the receipt."),
        "return Clo(n, 2) + 1;", helpers="int Clo(int kusy, int sazba) { return kusy * sazba; }")
    topic("recursion", 4, ("Rekurze a konec", "Recursion and its base case"),
        ("Metoda může zavolat samu sebe s menším problémem. Základní případ vrátí hodnotu bez dalšího volání.",
         "A method can call itself with a smaller problem. Its base case returns without another call."),
        ("Ověř, že se při každém volání blížíš základnímu případu.",
         "Check that every call moves closer to the base case."),
        "Console.WriteLine(Soucet({v}));\nint Soucet(int n) { return n <= 0 ? 0 : n + Soucet(n - 1); }", 4, ["10", "4", "0"],
        ("Rekurzivně sečti n, n−2, n−4 a dál až po poslední kladné číslo. Pro n nejvýš nula vrať nulu.",
         "Recursively add n, n−2, n−4 and so on through the last positive number. Return zero for nonpositive n."),
        "if (n <= 0) return 0;\nreturn n + Cviceni(n - 2);")
    topic("arrays", 5, ("Pole a index", "Arrays and indices"),
        ("Pole má pevnou délku. První prvek je na indexu 0 a poslední na Length − 1.",
         "An array has a fixed length. Its first element has index 0 and its last has index Length − 1."),
        ("Index rovný Length už je mimo pole.", "An index equal to Length is outside the array."),
        "int[] rysky = {3, {v}, 10};\nConsole.WriteLine(rysky[1]);", 6, ["6", "3", "10"],
        ("Z pole n, n + 1 a 9 vrať první a poslední prvek sečtené.",
         "From the array n, n + 1 and 9, return the sum of its first and last elements."),
        "int[] rysky = {n, n + 1, 9};\nreturn rysky[0] + rysky[rysky.Length - 1];")
    topic("string", 5, ("Text a jeho délka", "Text and its length"),
        ("String drží text. Length počítá znaky a metoda Trim vrací text bez mezer na okrajích.",
         "A string holds text. Length counts characters and Trim returns a string without surrounding spaces."),
        ("Trim původní proměnnou nezmění. Dál pracuj s výsledkem volání.",
         "Trim leaves the original variable as it is. Use the value it returns."),
        'var znak = {v};\nstring s = $"  R{znak} ";\nConsole.WriteLine(s.Trim().Length);', 3, ["2", "5", "1"],
        ("Vytvoř text s číslem n mezi mezerami, odstraň mezery a vrať počet číslic.",
         "Put n between spaces, trim the text and return its number of digits."),
        'string stitek = $"  {n}  ";\nreturn stitek.Trim().Length;')
    topic("cs_nullable", 6, ("Prázdná hodnota", "A missing value"),
        ("int? dovoluje celé číslo nebo null. Výraz n ?? 6 vrátí n, pokud je k dispozici, jinak šestku.",
         "An int? can hold a whole number or null. The expression n ?? 6 returns n if present, or six otherwise."),
        ("Nula je platné číslo. ?? ji nenahradí.", "Zero is a valid number. ?? leaves it in place."),
        "int? n = null;\nif ({v} <= 3) n = {v};\nConsole.WriteLine(n ?? 6);", 4, ["6", "4", "0"],
        ("Vrať počet kusů n. Pokud zápis chybí, vrať 8.",
         "Return the count n. If the entry is missing, return 8."),
        "return n ?? 8;", signature="int Cviceni(int? n)",
        tests=[show([None], 8), show([0], 0), hide(["{b}"], None)])
    topic("cs_classes", 7, ("Třídy a vlastnosti", "Classes and properties"),
        ("Třída popisuje, co má instance znát a dělat. Vlastnost čteš přes tečku. Novou instanci vytvoříš pomocí new.",
         "A class describes what an instance knows and does. Read a property through a dot. Create an instance with new."),
        ("Každá nová instance má vlastní nestatické vlastnosti.", "Each new instance has its own non-static properties."),
        "var lucerna = new Lucerna();\nlucerna.Olej = {v};\nConsole.WriteLine(lucerna.Olej);\nclass Lucerna { public int Olej { get; set; } }",
        7, ["7", "0", "1"],
        ("Vytvoř lampu s n dávkami oleje. Přidej dvě dávky a vrať množství oleje.",
         "Create a lamp with n measures of oil. Add two measures and return the amount."),
        "var lampa = new Lampa();\nlampa.Olej = n + 2;\nreturn lampa.Olej;",
        helpers="class Lampa { public int Olej { get; set; } }")
    topic("familiar", 7, ("Paměť pomocníka", "Familiar memory"),
        ("Sova dostává při každém Update stejný slovník state. Hodnotu uloženou pod klíčem použije i příště.",
         "The owl receives the same state dictionary on every Update. A value saved under a key is available next time."),
        ("Místní proměnná se každým voláním vytvoří znovu.", "A local variable is created again on each call."),
        'var stav = new Dictionary<string, int>();\nstav["kroky"] = {v};\nPridej(stav);\nPridej(stav);\nConsole.WriteLine(stav["kroky"]);\nvoid Pridej(Dictionary<string, int> s) { s["kroky"]++; }',
        3, ["5", "4", "3"],
        ("Založ paměť se stavem n. Zavolej Přidej třikrát a vrať uložený počet.",
         "Create memory starting at n. Call Pridej three times and return the saved count."),
        'var stav = new Dictionary<string, int>();\nstav["kroky"] = n;\nPridej(stav);\nPridej(stav);\nPridej(stav);\nreturn stav["kroky"];',
        helpers='void Pridej(Dictionary<string, int> s) { s["kroky"]++; }')
    topic("cs_linq", 8, ("Výběr a výpočet v LINQ", "Selecting and calculating with LINQ"),
        ("Where propustí prvky, pro které lambda vrátí true. Select vytvoří z každého vybraného prvku novou hodnotu.",
         "Where keeps elements for which the lambda returns true. Select makes a new value from each element."),
        ("Where nemění hodnoty. Ke změně použij Select.", "Where leaves values as they are. Use Select to transform them."),
        "int[] cisla = {2, {v}, 8};\nConsole.WriteLine(cisla.Where(x => x > 3).Select(x => x + 1).Sum());",
        4, ["14", "12", "17"],
        ("Z pole n, 2, 0 a 5 vyber kladná čísla. Každé zdvojnásob a sečti.",
         "Select positive values from n, 2, 0 and 5. Double each one and add the results."),
        "int[] cisla = {n, 2, 0, 5};\nreturn cisla.Where(x => x > 0).Select(x => 2 * x).Sum();")
    topic("cs_exceptions", 9, ("Zachycení výjimky", "Catching an exception"),
        ("Když příkaz v try vyhodí výjimku, může ji převzít odpovídající catch. Program pak pokračuje za touto dvojicí bloků.",
         "If a statement in try throws an exception, a matching catch can handle it. Execution can then continue after the two blocks."),
        ("Výjimka obvykle přeskočí zbývající příkazy uvnitř try.", "An exception skips the remaining statements in try."),
        "int n = {v};\ntry { Console.WriteLine(12 / n); }\ncatch (DivideByZeroException) { Console.WriteLine(-1); }",
        0, ["-1", "0", "12"],
        ("Vrať celočíselný podíl 24 a n. Při dělení nulou zachyť výjimku a vrať −1.",
         "Return the whole-number quotient of 24 and n. Catch division by zero and return −1."),
        "try { return 24 / n; }\ncatch (DivideByZeroException) { return -1; }",
        tests=[show([0], -1), show([4], 6), hide(["{b}"], None)])
    topic("cs_console", 10, ("Řádek z konzole", "A line from the console"),
        ("Console.ReadLine vrátí text jednoho řádku. int.Parse převede text čísla na int, se kterým lze počítat.",
         "Console.ReadLine returns one line of text. int.Parse converts written digits into an int you can calculate with."),
        ("Operátor + se stringem připojuje text. Pro sčítání nejdřív převeď vstupy.",
         "With a string, + joins text. Convert your inputs first to add as numbers."),
        'string vstup = "{v}";\nConsole.WriteLine(int.Parse(vstup) + 2);', 5, ["7", "52", "5"],
        ("Z hodnoty n sestav řádek s počtem kusů, přečti z něj číslo a vrať cenu po třech mincích za kus.",
         "Build a line with item count n, read the number back and return the price at three coins per item."),
        'string radek = $"{n}";\nreturn int.Parse(radek) * 3;')
    topic("cs_records", 11, ("Záznam s record", "A record for data"),
        ("Deklarace record Doklad(int Cislo, int Cena); vytvoří typ s těmito dvěma vlastnostmi. Jejich hodnoty zadáš při new Doklad.",
         "The declaration record Doklad(int Cislo, int Cena); creates a type with those two properties. Supply their values in new Doklad."),
        ("Argumenty pozičního záznamu musí jít v pořadí jeho parametrů.",
         "Supply positional record arguments in their declared order."),
        "var d = new Doklad({v}, 12);\nConsole.WriteLine(d.Cislo);\nrecord Doklad(int Cislo, int Cena);",
        7, ["7", "12", "19"],
        ("Vytvoř doklad číslo 19 s cenou n a vrať z něj cenu.",
         "Construct receipt 19 with price n and return its price."),
        "var doklad = new Doklad(19, n);\nreturn doklad.Cena;", helpers="record Doklad(int Cislo, int Cena);")
    topic("cs_dictionary", 12, ("Hodnoty podle klíče", "Values by key"),
        ("Dictionary drží hodnoty pod klíči. Při zápisu slovnik[klic] = hodnota se klíč založí nebo přepíše.",
         "A Dictionary stores values under keys. Assigning slovnik[klic] = hodnota creates the key or replaces its value."),
        ("Před čtením neznámého klíče použij TryGetValue.", "Use TryGetValue before reading a key that may be missing."),
        'var ceny = new Dictionary<string, int>();\nceny["med"] = {v};\nceny["med"] += 2;\nConsole.WriteLine(ceny["med"]);',
        6, ["8", "6", "2"],
        ("Ulož cenu n pod klíč sul a sniž ji o jednu minci. Vrať novou cenu.",
         "Store price n under sul, reduce the price by one coin and return it."),
        'var ceny = new Dictionary<string, int>();\nceny["sul"] = n;\nceny["sul"]--;\nreturn ceny["sul"];')
    topic("cs_with", 13, ("Nová verze záznamu", "A new record version"),
        ("Výraz stary with { Cena = 9 } vytvoří nový záznam, který přebere ostatní vlastnosti. Odkazy uvnitř zůstávají sdílené.",
         "The expression stary with { Cena = 9 } creates a new record that retains the other properties. References inside it are still shared."),
        ("With automaticky nekopíruje vnořený seznam.", "With does not automatically copy a nested list."),
        "var puvodni = new Cenik({v});\nvar novy = puvodni with { Cena = 9 };\nConsole.WriteLine(puvodni.Cena);\nrecord Cenik(int Cena);",
        4, ["4", "9", "13"],
        ("Vytvoř záznam s cenou n. Pomocí with zvyš cenu o tři. Vrať součet staré a nové ceny.",
         "Make a record priced at n. Use with to raise the price by three. Return the sum of old and new prices."),
        "var stary = new Cenik(n);\nvar novy = stary with { Cena = stary.Cena + 3 };\nreturn stary.Cena + novy.Cena;",
        helpers="record Cenik(int Cena);")
    topic("cs_using", 14, ("Úklid s using", "Cleaning up with using"),
        ("Když řízení opustí blok using, C# zavolá Dispose na použitém zdroji. Úklid proběhne i při výjimce.",
         "When execution leaves a using block, C# calls Dispose on the resource. Cleanup also runs after an exception."),
        ("Deklarace using var uklízí až na konci bloku, ve kterém ji napíšeš.",
         "A using var declaration cleans up at the end of its enclosing block."),
        "var s = new Zdroj({v});\nusing (var vypujceny = s) { }\nConsole.WriteLine(s.Pocet);\nclass Zdroj : IDisposable { public int Pocet; public Zdroj(int n) { Pocet = n; } public void Dispose() { Pocet++; } }",
        3, ["4", "3", "0"],
        ("Vytvoř zdroj s počitadlem n. Nech using provést úklid a vrať počitadlo až po něm.",
         "Make a resource with counter n. Let using clean it up and then return its counter."),
        "var s = new Zdroj(n);\nusing (var vypujceny = s) { }\nreturn s.Pocet;",
        helpers="class Zdroj : IDisposable { public int Pocet; public Zdroj(int n) { Pocet = n; } public void Dispose() { Pocet++; } }")
    topic("cs_tests", 15, ("Zkouška na hranici", "Testing at the boundary"),
        ("Při opravě si vyber konkrétní vstup a nezávisle urči očekávaný výsledek. Zkus hodnotu přímo na hranici, kde se mění pravidlo.",
         "When fixing a bug, choose a concrete input and work out the expected result independently. Try a value right on the boundary where the rule changes."),
        ("Dvě hodnoty ze stejné strany hranice nezachytí rozdíl mezi > a >=.",
         "Two values on the same side of the boundary miss the difference between > and >=."),
        "int n = {v};\nConsole.WriteLine(n > 5);", 5, ["False", "True", "5"],
        ("Vrať true pro hodnotu alespoň 5. Oprav podmínku tak, aby prošla i přesně na hranici.",
         "Return true for a value of at least 5. Fix the condition to pass right on the boundary too."),
        "return n >= 5;", signature="bool Cviceni(int n)", starter="return n > 5;",
        tests=[show([5], True), show([6], True), hide([4], False)])
    topic("cs_enums", 16, ("Pojmenované hodnoty ve výčtu", "Named values in an enum"),
        ("Enum pojmenovává možnosti, třeba stavy objednávky. Výraz switch může každému stavu přiřadit výsledek.",
         "An enum names the alternatives, such as order states. A switch expression can give each state its own result."),
        ("Vstupní číslo může být mimo známé členy výčtu. Větev _ dá bezpečný výchozí výsledek.",
         "An input number can fall outside the named enum members. The _ arm supplies a safe default."),
        "var stav = {v} == 1 ? Stav.Hotovo : Stav.Ceka;\nConsole.WriteLine(stav switch { Stav.Hotovo => 4, _ => 0 });\nenum Stav { Ceka, Hotovo }",
        1, ["4", "0", "1"],
        ("Vrať 2 pro stav Ceka (0), 5 pro stav Hotovo (1) a −1 pro ostatní čísla.",
         "Return 2 for Ceka (0), 5 for Hotovo (1) and −1 for other numbers."),
        "if (n < 0 || n > 1) return -1;\nvar stav = n == 1 ? Stav.Hotovo : Stav.Ceka;\nreturn stav switch { Stav.Ceka => 2, Stav.Hotovo => 5, _ => -1 };",
        helpers="enum Stav { Ceka, Hotovo }", tests=[show([0], 2), show([1], 5), hide(["{b}"], -1)])
    topic("cs_ledger", 17, ("Výběr z evidence", "Selecting register entries"),
        ("Když jeden záznam nese stav i částku, může Where vybrat platné záznamy a Select vzít částku z každého z nich.",
         "When a record holds both a status and an amount, Where can select valid records and Select can read the amount from each one."),
        ("Částky sčítej až po výběru schválených záznamů.", "Add amounts after you select the approved entries."),
        "var d = new[] {new Zaznam({v}, true), new Zaznam(9, false)};\nConsole.WriteLine(d.Where(z => z.Platny).Select(z => z.Castka).Sum());\nrecord Zaznam(int Castka, bool Platny);",
        4, ["4", "13", "9"],
        ("Sečti platné doklady za n a 7 mincí. Třetí doklad za 20 mincí je neplatný.",
         "Add the approved receipts for n and 7 coins. A third receipt for 20 coins is invalid."),
        "var d = new[] {new Zaznam(n, true), new Zaznam(7, true), new Zaznam(20, false)};\nreturn d.Where(z => z.Platny).Select(z => z.Castka).Sum();",
        helpers="record Zaznam(int Castka, bool Platny);")

    for key, name in {
        "6": ("Propast odkazů", "Abyss of References"),
        "7": ("Citadela tříd", "Citadel of Classes"),
        "8": ("Věž generik", "Tower of Generics"),
        "9": ("Brána programů", "Program Gate"),
        "10": ("Město záznamů", "City of Records"),
        "11": ("Sklady kolekcí", "Collection Warehouses"),
        "15": ("Akademie C#", "C# Academy"),
    }.items():
        lang.region(key, name)

    # Kit používá číselné oblasti i pro uzly stromu. Sloupce od Jádra mají jiné klíče.
    curriculum = lang._curriculum
    region_keys = load("knowledge/python.json")["region_order"]

    def curriculum_for_tree():
        data = curriculum()
        for concept in data["concepts"]:
            concept["region"] = region_keys[int(concept["region"]) - 1]
        return data

    lang._curriculum = curriculum_for_tree

