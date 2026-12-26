"""Python, oblasti 1 až 5: kapitoly Kodexu, ukázky a výzvy na nástěnku.

Nástěnka losuje hodnoty z params a textový argument nejvyšší úrovně převádí na číslo, proto úlohy s textem
dostávají seznamy slov. Očekávaný výsledek dopočítá vzorové řešení až ve hře.
"""
from kit import code


def seen(*args):
    return {"args": list(args), "visible": True}


def unseen(*args):
    return {"args": list(args), "visible": False}


def fill(py):
    def tema(key, region, name, text, mistake, example, start, options, correct, why, task, solution,
             tests=None, params=None, signature="def cviceni(n):"):
        py.topic(key, region, name, text, mistake, code(example), start, options, why, task,
                 signature + "\n    pass\n", code(solution), tests=tests, params=params, correct=correct)

    def cviceni(key, title, task, entry, args, solution, tests, params=None):
        py.practice(key, title, task, "def %s(%s):\n    pass\n" % (entry, args), code(solution), entry=entry,
                    tests=tests, params=params)

    cisla = [seen("{a}"), seen("{b}"), unseen("{c}")]
    rozsah = {"a": [1, 4], "b": [5, 9], "c": [10, 15]}

    # ---------------------------------------------------------------- oblast 1
    tema("variables", 1, ("Proměnné a výrazy", "Variables and expressions"),
        ("Znaménkem = dáš hodnotě jméno: vaha = 5. Celé číslo se jmenuje int, desetinné float (píše se s tečkou). "
         "Funkci založí def jmeno(parametry): a řádky pod ní odsadíš o čtyři mezery. Parametry jsou jména pro hodnoty, "
         "které funkce dostane, a return pošle výsledek zpět. Funkci spustíš (zavoláš) jménem a hodnotami v závorkách: "
         "pridej(5) dosadí 5 za parametr a na místě volání zůstane vrácená hodnota. print(hodnota) ji vypíše na obrazovku, "
         "bez print bys výsledek neviděl.",
         "With = you give a value a name: vaha = 5. A whole number is called int, a decimal one float (written with a point). "
         "def name(parameters): creates a function and the lines below it are indented by four spaces. Parameters name the values "
         "the function receives and return sends the result back. You run (call) a function by its name and values in parentheses: "
         "pridej(5) puts 5 into the parameter and the returned value takes the place of the call. print(value) shows it on the screen, "
         "without print you would not see the result."),
        ("Jméno existuje až po přiřazení. Zápis vaha = vaha + 3 nejdřív přečte starou hodnotu a pak ji přepíše.",
         "A name exists only after it is assigned. vaha = vaha + 3 reads the old value first and then replaces it."),
        """
            def pridej(vaha):
                vaha = vaha + 3
                return vaha

            print(pridej({v}))
        """, 5, ["5", "8", "53"], 1,
        ("Volání pridej(5) dá do vaha 5, funkce přičte 3 a vrátí 8. Tu print vypíše.", "The call pridej(5) puts 5 into vaha, the function adds 3 and returns 8. print then shows it."),
        ("Funkce dostane číslo n. Vrať číslo o dvě větší.", "The function gets a number n. Return a number two larger."),
        """
            def cviceni(n):
                return n + 2
        """, tests=cisla, params=rozsah)

    cviceni("variables", ("Obchod za stolem", "Across the counter"),
        ("Zákazník zaplatil bankovkou a zboží stálo méně. Funkce dostane zaplaceno a cenu, vrať, kolik se vrací.",
         "The customer paid with a note and the goods cost less. The function gets the amount paid and the price; return the change."),
        "vratit", "zaplaceno, cena", """
            def vratit(zaplaceno, cena):
                drobne = zaplaceno - cena
                return drobne
        """, [seen("{a}", "{b}"), seen(100, "{b}"), unseen("{b}", "{b}")], {"a": [50, 90], "b": [1, 40]})

    cviceni("variables", ("Zásoby po cestě", "Supplies along the way"),
        ("Na začátku máš n jablek. Na první zastávce přibude 5, na druhé se zdvojnásobí to, co máš, a na třetí sníš jedno. "
         "Vrať, kolik jich zbude. Výpočet rozděl do tří řádků s jednou proměnnou.",
         "You start with n apples. At the first stop 5 are added, at the second what you have doubles and at the third you eat one. "
         "Return how many remain. Split the calculation into three lines with one variable."),
        "zasoby", "n", """
            def zasoby(n):
                jablka = n + 5
                jablka = jablka * 2
                jablka -= 1
                return jablka
        """, cisla, rozsah)

    tema("integer_division", 1, ("Dvě dělení: / a //", "Two divisions: / and //"),
        ("/ dělí přesně a výsledek je vždy float, i když vyjde celé číslo (6 / 2 je 3.0). // dělí a zahodí všechno za "
         "desetinnou tečkou směrem dolů (7 // 2 je 3). Kolik celých kusů se dá rozdat, říká //, kolik vychází na každého přesně, říká /.",
         "/ divides exactly and the result is always a float, even when it comes out whole (6 / 2 is 3.0). // divides and drops "
         "everything after the point, rounding down (7 // 2 is 3). // tells you how many whole items you can hand out, / tells the exact share."),
        ("// zaokrouhluje dolů, takže -7 // 2 je -4, ne -3.", "// rounds down, so -7 // 2 is -4, not -3."),
        """
            kusy = {v}
            print(kusy / 2)
        """, 7, ["3", "3.5", "1"], 1,
        ("Jedno lomítko dělí přesně, proto 7 / 2 je 3.5.", "A single slash divides exactly, so 7 / 2 is 3.5."),
        ("Kola se montují na vozy po čtyřech. Vrať, kolik celých vozů se dá osadit z n kol.",
         "Wheels go on carts in fours. Return how many whole carts can be fitted from n wheels."),
        """
            def cviceni(n):
                return n // 4
        """, tests=[seen("{a}"), seen("{b}"), unseen("{c}"), unseen(3)], params={"a": [4, 11], "b": [12, 25], "c": [26, 50]})

    cviceni("integer_division", ("Přesně, nebo celé", "Exact or whole"),
        ("Vrať dvojici hodnot v seznamu: nejdřív přesnou polovinu n, potom celé díly po dělení dvěma.",
         "Return two values in a list: first the exact half of n, then the whole parts of dividing by two."),
        "poloviny", "n", """
            def poloviny(n):
                presne = n / 2
                cele = n // 2
                return [presne, cele]
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [3, 9], "b": [10, 21]})

    cviceni("integer_division", ("Průměr dvou měření", "Average of two readings"),
        ("Funkce dostane ranní a večerní teplotu. Vrať jejich přesný průměr i s desetinami.",
         "The function gets the morning and evening temperature. Return their exact average, fractions included."),
        "teplota", "rano, vecer", """
            def teplota(rano, vecer):
                return (rano + vecer) / 2
        """, [seen("{a}", "{b}"), seen("{b}", "{b}"), unseen(-3, "{a}")], {"a": [1, 9], "b": [10, 25]})

    tema("modulo", 1, ("Zbytek po dělení", "Remainders"),
        ("% vrací, co zbude po celočíselném dělení: 17 % 5 je 2, protože 5 se do 17 vejde třikrát a dva zbudou. "
         "Při dělení kladným číslem je zbytek vždy od nuly do čísla o jedna menšího než dělitel. Hodí se na kola hodin, dny v týdnu "
         "nebo poslední číslici. Tu dá n % 10, ale jen když n není záporné: -17 % 10 je v Pythonu 3.",
         "% returns what is left after whole division: 17 % 5 is 2, because 5 goes into 17 three times and two are left. "
         "When you divide by a positive number, the remainder is always between zero and one less than the divisor. It helps with "
         "clock faces, weekdays or the last digit. n % 10 gives that digit only when n is not negative: -17 % 10 is 3 in Python."),
        ("Když se číslo vejde beze zbytku, zbytek je 0, ne dělitel.", "When a number divides evenly the remainder is 0, not the divisor."),
        """
            kroky = {v}
            print(kroky % 5)
        """, 13, ["3", "2", "8"], 0,
        ("Dvě pětky jsou 10, do 13 zbývají 3.", "Two fives make 10, which leaves 3 up to 13."),
        ("Vrať zbytek po dělení n třemi.", "Return the remainder of n divided by three."),
        """
            def cviceni(n):
                return n % 3
        """, tests=cisla, params={"a": [3, 8], "b": [9, 15], "c": [16, 30]})

    cviceni("modulo", ("Hodiny na věži", "The tower clock"),
        ("Věžní hodiny ukazují čísla 0 až 11. Teď ukazují hodinu n. Vrať, co budou ukazovat za 5 hodin.",
         "The tower clock shows numbers 0 to 11. It now shows hour n. Return what it will show in 5 hours."),
        "hodiny", "n", """
            def hodiny(n):
                return (n + 5) % 12
        """, [seen("{a}"), seen("{b}"), unseen(7)], {"a": [0, 6], "b": [8, 11]})

    cviceni("modulo", ("Minuty na hodiny", "Minutes to hours"),
        ("Funkce dostane počet minut. Vrať seznam [celé hodiny, zbylé minuty].",
         "The function gets a number of minutes. Return the list [whole hours, leftover minutes]."),
        "rozdel", "minuty", """
            def rozdel(minuty):
                return [minuty // 60, minuty % 60]
        """, [seen("{a}"), seen("{b}"), unseen(60)], {"a": [61, 200], "b": [1, 59]})

    tema("py_fstrings", 1, ("Text s hodnotami: f-string", "Text with values: f-strings"),
        ("Text je v uvozovkách. Když před první uvozovku dáš f, Python dosadí to, co je ve složených závorkách: "
         "f\"Máš {pocet} mincí\". V závorkách může být i výpočet ({a + b}). :.2f za výrazem vypíše dvě desetinná místa.",
         "Text goes in quotes. Put f before the first quote and Python fills in whatever is inside braces: "
         "f\"You have {count} coins\". The braces may hold a calculation ({a + b}). :.2f after an expression prints two decimals."),
        ("Bez f před uvozovkami se závorky vytisknou tak, jak jsou napsané.", "Without the f before the quotes the braces are printed as written."),
        """
            patro = {v}
            print(f"Patro {patro}!")
        """, 3, ["Patro {patro}!", "Patro 3!", "Patro patro!"], 1,
        ("f před uvozovkami dosadí hodnotu proměnné.", "The f before the quotes fills in the value of the variable."),
        ("Vrať text ve tvaru n=7, kde místo sedmičky bude hodnota n.", "Return text like n=7 with the value of n instead of seven."),
        """
            def cviceni(n):
                return f"n={n}"
        """, tests=cisla, params=rozsah)

    cviceni("py_fstrings", ("Zápis o součtu", "A record of a sum"),
        ("Vrať celý zápis součtu dvou čísel, například 3 + 4 = 7.",
         "Return the whole record of a sum of two numbers, for example 3 + 4 = 7."),
        "zapis", "a, b", """
            def zapis(a, b):
                return f"{a} + {b} = {a + b}"
        """, [seen("{a}", "{b}"), seen("{b}", "{a}"), unseen(0, "{a}")], {"a": [1, 9], "b": [10, 30]})

    cviceni("py_fstrings", ("Třetiny koláče", "Thirds of a pie"),
        ("Vrať text s cenou jednoho dílu, když se n grošů rozdělí na tři. Vypiš právě dvě desetinná místa, "
         "například dil: 3.33.",
         "Return text with the price of one share when n groats are split in three. Print exactly two decimals, "
         "for example dil: 3.33."),
        "dil", "n", """
            def dil(n):
                return f"dil: {n / 3:.2f}"
        """, [seen("{a}"), seen("{b}"), unseen(9)], {"a": [1, 8], "b": [10, 29]})

    # ---------------------------------------------------------------- oblast 2
    tema("conditions", 2, ("Podmínky: if, elif, else", "Conditions: if, elif, else"),
        ("if podmínka: spustí odsazené řádky, jen když podmínka platí. elif zkusí další podmínku a else zachytí všechno ostatní. "
         "Porovnává se ==, !=, <, >, <=, >=. Krátký zápis hodnota = a if podminka else b vybere jednu ze dvou hodnot. "
         "Podmínce stačí i hodnota: 0, prázdný text a None se berou jako nepravda.",
         "if condition: runs the indented lines only when the condition holds. elif tries another condition and else catches everything else. "
         "Compare with ==, !=, <, >, <=, >=. The short form value = a if condition else b picks one of two values. "
         "A plain value works as a condition too: 0, empty text and None count as false."),
        ("= přiřazuje, == porovnává. Za podmínkou nezapomeň dvojtečku.", "= assigns, == compares. Do not forget the colon after the condition."),
        """
            body = {v}
            if body >= 10:
                print("silny")
            elif body >= 5:
                print("stredni")
            else:
                print("slaby")
        """, 7, ["silny", "stredni", "slaby"], 1,
        ("7 není aspoň 10, ale je aspoň 5, platí tedy druhá větev.", "7 is not at least 10 but is at least 5, so the second branch runs."),
        ("Vrať 1, když je n aspoň 3, jinak 0.", "Return 1 when n is at least 3, otherwise 0."),
        """
            def cviceni(n):
                if n >= 3:
                    return 1
                return 0
        """, tests=[seen("{a}"), seen("{b}"), unseen(3), unseen(2)], params={"a": [0, 2], "b": [4, 9]})

    cviceni("conditions", ("Na které straně nuly", "Which side of zero"),
        ("Funkce dostane teplotu. Vrať text mraz pod nulou, nula přesně na nule a teplo nad nulou.",
         "The function gets a temperature. Return mraz below zero, nula exactly at zero and teplo above zero."),
        "pocasi", "teplota", """
            def pocasi(teplota):
                if teplota < 0:
                    return "mraz"
                elif teplota == 0:
                    return "nula"
                else:
                    return "teplo"
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [-9, -1], "b": [1, 20]})

    cviceni("conditions", ("Větší z dvojice", "The larger of two"),
        ("Vrať větší ze dvou čísel pomocí jednořádkového výběru (bez funkce max).",
         "Return the larger of two numbers using the one-line choice (without the max function)."),
        "vetsi", "a, b", """
            def vetsi(a, b):
                return a if a > b else b
        """, [seen("{a}", "{b}"), seen("{b}", "{a}"), unseen("{a}", "{a}")], {"a": [1, 9], "b": [10, 20]})

    tema("short_circuit", 2, ("and, or, not a krátké vyhodnocení", "and, or, not and short-circuiting"),
        ("and platí, když platí obě strany, or, když platí aspoň jedna, a not podmínku obrátí. Python vyhodnocuje zleva a "
         "přestane, jakmile je výsledek jasný: u and po první nepravdě, u or po první pravdě. Proto jde zapsat "
         "pocet != 0 and 20 // pocet >= 4, aniž by dělení nulou spadlo. or navíc vrací hodnotu: jmeno or \"neznámý\" dosadí náhradu za prázdný text.",
         "and holds when both sides hold, or when at least one does, and not inverts a condition. Python evaluates from the left and "
         "stops as soon as the answer is known: and after the first false, or after the first true. That is why "
         "count != 0 and 20 // count >= 4 does not crash on division by zero. or also returns a value: name or \"unknown\" fills in a fallback for empty text."),
        ("Pojistka musí stát vlevo, jinak se spadne dřív, než se zkontroluje.", "The guard must be on the left, otherwise the crash happens before the check."),
        """
            pocet = {v}
            if pocet != 0 and 20 // pocet >= 4:
                print("dost")
            else:
                print("malo")
        """, 0, ["dost", "malo", "chyba"], 1,
        ("Levá strana neplatí, takže se dělení nulou vůbec nevyhodnotí.", "The left side is false, so the division by zero is never evaluated."),
        ("Vrať True, pokud n není nula a 12 je dělitelné n beze zbytku. Nulou se nesmí dělit.",
         "Return True if n is not zero and 12 divides by n without remainder. You must not divide by zero."),
        """
            def cviceni(n):
                return n != 0 and 12 % n == 0
        """, tests=[seen("{a}"), seen("{b}"), seen(5), unseen(0)], params={"a": [1, 4], "b": [5, 12]})

    cviceni("short_circuit", ("Náhradní hodnota", "A fallback value"),
        ("Zásoba n může být nula. Vrať ji, ale místo nuly vrať 10. Použij or.",
         "The stock n may be zero. Return it, but return 10 instead of zero. Use or."),
        "zasoba", "n", """
            def zasoba(n):
                return n or 10
        """, [seen("{a}"), seen(0), unseen("{b}")], {"a": [1, 9], "b": [10, 30]})

    cviceni("short_circuit", ("Vstup do síně", "Entering the hall"),
        ("Do síně smí dospělý (vek aspoň 18) nebo kdo má doprovod, ale nikdy ten, kdo má zákaz. Vrať True, nebo False.",
         "An adult (vek at least 18) or someone with an escort may enter the hall, but never someone who is banned. Return True or False."),
        "smi", "vek, doprovod, zakaz", """
            def smi(vek, doprovod, zakaz):
                return (vek >= 18 or doprovod) and not zakaz
        """, [seen(20, False, False), seen(10, True, False), seen(30, True, True), unseen(12, False, False),
              unseen(18, False, False), unseen(17, False, True)])

    tema("py_match", 2, ("Vybírání větve: match", "Choosing a branch: match"),
        ("match hodnota: porovná hodnotu se vzory v case shora dolů a spustí první, který sedí. Po něm se rovnou "
         "pokračuje za celým match, žádné break nepotřebuješ. case 2 | 3: platí pro obě čísla a case _: chytá zbytek. "
         "case n if n < 0: přidá k vzoru podmínku a jméno n dostane porovnávanou hodnotu.",
         "match value: compares the value with the patterns in case from top to bottom and runs the first that fits. Execution then "
         "continues after the whole match, no break needed. case 2 | 3: matches both numbers and case _: catches the rest. "
         "case n if n < 0: adds a condition to a pattern and the name n receives the matched value."),
        ("case jmeno: bez teček a uvozovek nechytá konkrétní hodnotu, ale všechno. Pro zbytek použij _.",
         "case name: without dots or quotes catches everything, not a particular value. Use _ for the rest."),
        """
            den = {v}
            match den:
                case 6 | 7:
                    print("volno")
                case 1:
                    print("zacatek")
                case _:
                    print("prace")
        """, 7, ["volno", "zacatek", "prace"], 0,
        ("7 sedí na první vzor 6 | 7.", "7 fits the first pattern 6 | 7."),
        ("Čtvrtletí 1 je jaro, 2 léto, 3 podzim, 4 zima. Cokoli jiného je neznamo. Vrať název podle n.",
         "Quarter 1 is jaro, 2 leto, 3 podzim, 4 zima. Anything else is neznamo. Return the name for n."),
        """
            def cviceni(n):
                match n:
                    case 1:
                        return "jaro"
                    case 2:
                        return "leto"
                    case 3:
                        return "podzim"
                    case 4:
                        return "zima"
                    case _:
                        return "neznamo"
        """, tests=[seen("{a}"), seen("{b}"), unseen("{c}"), unseen(1)], params={"a": [1, 2], "b": [3, 4], "c": [5, 9]})

    cviceni("py_match", ("Délka měsíce", "Length of a month"),
        ("Funkce dostane číslo měsíce. Únor (2) má 28 dní, duben, červen, září a listopad 30, ostatní 31. Použij | pro více hodnot v jednom case.",
         "The function gets a month number. February (2) has 28 days, April, June, September and November 30, the others 31. Use | for several values in one case."),
        "dny", "mesic", """
            def dny(mesic):
                match mesic:
                    case 2:
                        return 28
                    case 4 | 6 | 9 | 11:
                        return 30
                    case _:
                        return 31
        """, [seen("{a}"), seen(2), unseen("{b}")], {"a": [3, 6], "b": [9, 12]})

    cviceni("py_match", ("Mráz, nula, teplo", "Frost, zero, warm"),
        ("Vrať mraz pro záporné číslo, nula pro nulu a teplo pro kladné. Použij match s case n if ...:.",
         "Return mraz for a negative number, nula for zero and teplo for a positive one. Use match with case n if ...:."),
        "popis", "teplota", """
            def popis(teplota):
                match teplota:
                    case n if n < 0:
                        return "mraz"
                    case 0:
                        return "nula"
                    case _:
                        return "teplo"
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [-9, -1], "b": [1, 25]})

    # ---------------------------------------------------------------- oblast 3
    tema("loops", 3, ("Cyklus for a range", "The for loop and range"),
        ("for i in range(n): zopakuje odsazené řádky pro i = 0, 1, ... n-1. range(1, n + 1) jde od jedné po n a třetí číslo "
         "je krok: range(10, 0, -2). break cyklus ukončí hned, continue přeskočí zbytek tohoto kola. Cyklus uvnitř cyklu "
         "se celý zopakuje pro každé kolo vnějšího.",
         "for i in range(n): repeats the indented lines for i = 0, 1, ... n-1. range(1, n + 1) goes from one to n and the third number "
         "is the step: range(10, 0, -2). break ends the loop at once, continue skips the rest of this round. A loop inside a loop "
         "runs completely for every round of the outer one."),
        ("Horní mez range se nepočítá: range(1, 4) dá 1, 2, 3.", "The upper bound of range is excluded: range(1, 4) gives 1, 2, 3."),
        """
            soucet = 0
            for i in range({v}):
                soucet += i
            print(soucet)
        """, 4, ["6", "10", "4"], 0,
        ("Sčítá se 0 + 1 + 2 + 3, protože 4 už do range(4) nepatří.", "It adds 0 + 1 + 2 + 3, since 4 is not part of range(4)."),
        ("Vrať součet čísel od 1 do n včetně.", "Return the sum of the numbers from 1 through n."),
        """
            def cviceni(n):
                soucet = 0
                for i in range(1, n + 1):
                    soucet += i
                return soucet
        """, tests=[seen("{a}"), seen("{b}"), unseen("{c}"), unseen(0)], params={"a": [2, 5], "b": [6, 9], "c": [10, 40]})

    cviceni("loops", ("První sedmička za hranicí", "First multiple past a limit"),
        ("Najdi nejmenší číslo větší než n, které je dělitelné sedmi. Prohledej range za n a po nálezu skonči pomocí break.",
         "Find the smallest number above n that is divisible by seven. Search a range after n and stop with break once found."),
        "dalsi", "n", """
            def dalsi(n):
                nalez = 0
                for i in range(n + 1, n + 8):
                    if i % 7 == 0:
                        nalez = i
                        break
                return nalez
        """, [seen("{a}"), seen("{b}"), unseen(14)], {"a": [1, 30], "b": [31, 90]})

    cviceni("loops", ("Schody z hvězd", "Stairs of stars"),
        ("Vrať text se schody: pro 3 to je *, **, *** oddělené lomítkem: */**/***. Vnitřní cyklus skládá jeden schod.",
         "Return text with stairs: for 3 that is *, **, *** separated by slashes: */**/***. The inner loop builds one step."),
        "schody", "n", """
            def schody(n):
                text = ""
                for rada in range(1, n + 1):
                    schod = ""
                    for hvezda in range(rada):
                        schod += "*"
                    if rada > 1:
                        text += "/"
                    text += schod
                return text
        """, [seen("{a}"), seen("{b}"), unseen(1)], {"a": [2, 3], "b": [4, 6]})

    tema("py_while", 3, ("Cyklus while", "The while loop"),
        ("while podmínka: opakuje odsazené řádky, dokud podmínka platí. Hodí se, když dopředu nevíš, kolikrát to bude. "
         "Uvnitř se musí něco měnit, jinak cyklus neskončí. break ho ukončí kdekoli, a proto jde psát while True: s podmínkou uvnitř.",
         "while condition: repeats the indented lines as long as the condition holds. It suits cases where you do not know the number of rounds in advance. "
         "Something inside must change or the loop never ends. break leaves it anywhere, which is why while True: with a condition inside works."),
        ("Když zapomeneš měnit proměnnou z podmínky, kouzlo se zacyklí a hra ho zastaví.",
         "If you forget to change the variable in the condition, the spell loops forever and the game stops it."),
        """
            energie = {v}
            kroky = 0
            while energie > 0:
                energie -= 3
                kroky += 1
            print(kroky)
        """, 7, ["2", "3", "7"], 1,
        ("Po třech kolech je energie -2, podmínka přestane platit.", "After three rounds the energy is -2 and the condition no longer holds."),
        ("Dokud je n větší než 1, děl ho dvěma celočíselně. Vrať, kolik dělení to stálo.",
         "While n is greater than 1, halve it with whole division. Return how many divisions that took."),
        """
            def cviceni(n):
                kroky = 0
                while n > 1:
                    n //= 2
                    kroky += 1
                return kroky
        """, tests=[seen("{a}"), seen("{b}"), unseen("{c}"), unseen(1)], params={"a": [2, 9], "b": [10, 60], "c": [100, 500]})

    cviceni("py_while", ("Součet číslic", "Sum of digits"),
        ("Sečti číslice nezáporného čísla n. Poslední číslici dá n % 10 a n // 10 ji odstraní.",
         "Add up the digits of a non-negative number n. n % 10 gives the last digit and n // 10 removes it."),
        "cislice", "n", """
            def cislice(n):
                soucet = 0
                while n > 0:
                    soucet += n % 10
                    n //= 10
                return soucet
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [10, 99], "b": [100, 9999]})

    cviceni("py_while", ("Mocnina nad hranicí", "A power above the limit"),
        ("Najdi nejmenší mocninu dvou (1, 2, 4, 8, ...), která je aspoň n. Zkus while True s break.",
         "Find the smallest power of two (1, 2, 4, 8, ...) that is at least n. Try while True with break."),
        "mocnina", "n", """
            def mocnina(n):
                hodnota = 1
                while True:
                    if hodnota >= n:
                        break
                    hodnota *= 2
                return hodnota
        """, [seen("{a}"), seen("{b}"), unseen(1)], {"a": [2, 16], "b": [17, 300]})

    # ---------------------------------------------------------------- oblast 4
    tema("functions", 4, ("Funkce a návrat hodnoty", "Functions and return values"),
        ("Funkce je pojmenovaný kus kódu, který můžeš zavolat znovu a znovu. Parametry dostávají hodnoty při volání a "
         "return ukončí funkci a vrátí výsledek volajícímu. Jména vytvořená uvnitř jsou místní a venku neexistují. "
         "Text v trojitých uvozovkách hned pod def je docstring, popis funkce.",
         "A function is a named piece of code you can call again and again. Parameters receive values at the call and return ends "
         "the function and hands the result back. Names created inside are local and do not exist outside. "
         "Text in triple quotes right under def is a docstring, a description of the function."),
        ("print výsledek jen ukáže. Aby ho volající mohl dál použít, musí ho funkce vrátit přes return.",
         "print only shows a result. For the caller to use it, the function has to return it."),
        '''
            def dvojnasobek(x):
                """Vrátí x krát dva."""
                return x * 2

            x = {v}
            y = dvojnasobek(x + 1)
            print(y)
        ''', 3, ["6", "8", "3"], 1,
        ("Do funkce jde 3 + 1 = 4 a vrátí se 8.", "3 + 1 = 4 goes into the function and 8 comes back."),
        ("Napiš pomocnou funkci ctverec(x) a ve funkci cviceni vrať čtverec čísla n plus čtverec čísla n + 1.",
         "Write a helper ctverec(x) and in cviceni return the square of n plus the square of n + 1."),
        """
            def ctverec(x):
                return x * x

            def cviceni(n):
                return ctverec(n) + ctverec(n + 1)
        """, tests=cisla, params=rozsah)

    cviceni("functions", ("Počítadlo sudých", "Counting even numbers"),
        ("Napiš funkci je_sude(x), která vrací True, nebo False. Pomocí ní spočítej sudá čísla od 1 do n.",
         "Write je_sude(x) returning True or False. Use it to count the even numbers from 1 through n."),
        "pocet_sudych", "n", """
            def je_sude(x):
                return x % 2 == 0

            def pocet_sudych(n):
                pocet = 0
                for i in range(1, n + 1):
                    if je_sude(i):
                        pocet += 1
                return pocet
        """, [seen("{a}"), seen("{b}"), unseen(1)], {"a": [2, 9], "b": [10, 30]})

    cviceni("functions", ("Dvě hodnoty najednou", "Two values at once"),
        ("Napiš funkci meze(a, b), která vrátí menší a větší číslo (return menší, větší). V rozpeti z nich vrať jejich rozdíl.",
         "Write meze(a, b) that returns the smaller and larger number (return smaller, larger). In rozpeti return their difference."),
        "rozpeti", "a, b", """
            def meze(a, b):
                if a < b:
                    return a, b
                return b, a

            def rozpeti(a, b):
                mensi, vetsi = meze(a, b)
                return vetsi - mensi
        """, [seen("{a}", "{b}"), seen("{b}", "{a}"), unseen("{a}", "{a}")], {"a": [1, 20], "b": [21, 50]})

    tema("recursion", 4, ("Rekurze: funkce volá sama sebe", "Recursion: a function calling itself"),
        ("Rekurzivní funkce vyřeší malý kousek a na zbytek zavolá samu sebe s menší hodnotou. Vždy potřebuje základní "
         "případ, ve kterém už sebe nevolá. Bez něj by volání nikdy neskončila a Python by vyhlásil RecursionError.",
         "A recursive function solves a small piece and calls itself on the rest with a smaller value. It always needs a base case "
         "where it no longer calls itself. Without one the calls would never end and Python would raise RecursionError."),
        ("Každé další volání se musí přiblížit k základnímu případu.", "Every further call must move closer to the base case."),
        """
            def soucet(n):
                if n <= 0:
                    return 0
                return n + soucet(n - 1)

            print(soucet({v}))
        """, 3, ["3", "6", "0"], 1,
        ("soucet(3) je 3 + soucet(2), to je 3 + 2 + 1 + 0.", "soucet(3) is 3 + soucet(2), which is 3 + 2 + 1 + 0."),
        ("Vrať 2 na n-tou bez operátoru **. mocnina(0) je 1, jinak je to dvojnásobek mocniny o jedna menší.",
         "Return 2 to the power of n without the ** operator. The power for 0 is 1, otherwise it is twice the power one lower."),
        """
            def cviceni(n):
                if n <= 0:
                    return 1
                return 2 * cviceni(n - 1)
        """, tests=[seen("{a}"), seen("{b}"), unseen("{c}"), unseen(0)], params={"a": [1, 3], "b": [4, 6], "c": [7, 10]})

    cviceni("recursion", ("Kolik má číslic", "How many digits"),
        ("Rekurzivně spočítej, kolik číslic má nezáporné číslo n. Jednociferné číslo má jednu číslici.",
         "Recursively count the digits of a non-negative number n. A single-digit number has one digit."),
        "pocet_cislic", "n", """
            def pocet_cislic(n):
                if n < 10:
                    return 1
                return 1 + pocet_cislic(n // 10)
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [1, 99], "b": [100, 99999]})

    cviceni("recursion", ("Schody po jednom a po dvou", "Stairs by one or two"),
        ("Po schodech vystupuješ po jednom, nebo po dvou stupních. Kolik různých způsobů je na n schodů? "
         "Pro 0 i 1 schod je jeden, jinak je to součet pro n-1 a n-2.",
         "You climb stairs one or two steps at a time. In how many ways can you climb n steps? "
         "For 0 or 1 step there is one, otherwise it is the sum for n-1 and n-2."),
        "cesty", "n", """
            def cesty(n):
                if n <= 1:
                    return 1
                return cesty(n - 1) + cesty(n - 2)
        """, [seen("{a}"), seen("{b}"), unseen(1)], {"a": [2, 4], "b": [5, 9]})

    tema("py_arguments", 4, ("Výchozí a pojmenované argumenty", "Default and keyword arguments"),
        ("def cena(kusy, za_kus=5): dává parametru výchozí hodnotu, takže ho volající může vynechat. Při volání jde "
         "argumenty i pojmenovat: cena(za_kus=2, kusy=4), pak na pořadí nezáleží. Funkce může vrátit i víc hodnot "
         "najednou (return a, b) a volající je rozbalí do dvou jmen.",
         "def price(items, each=5): gives a parameter a default, so the caller may leave it out. Arguments can be named at the call: "
         "price(each=2, items=4), and then the order does not matter. A function may return several values at once (return a, b) "
         "and the caller unpacks them into two names."),
        ("Parametry s výchozí hodnotou patří v hlavičce až na konec.", "Parameters with defaults go at the end of the header."),
        """
            def cena(kusy, za_kus=5):
                return kusy * za_kus

            print(cena(za_kus=2, kusy={v}))
        """, 4, ["8", "20", "6"], 0,
        ("Pojmenovaný argument za_kus=2 nahradí výchozí pětku.", "The named argument za_kus=2 replaces the default five."),
        ("Doplň funkci s hlavičkou cviceni(n, krok=2), která vrátí n zvětšené o krok.",
         "Complete cviceni(n, krok=2) that returns n increased by krok."),
        """
            def cviceni(n, krok=2):
                return n + krok
        """, tests=[seen("{a}"), seen("{b}", 10), unseen("{c}", 0)], params={"a": [1, 9], "b": [1, 9], "c": [10, 20]},
        signature="def cviceni(n, krok=2):")

    cviceni("py_arguments", ("Týdny a dny", "Weeks and days"),
        ("Napiš funkci rozloz(dni), která vrátí dvě hodnoty: celé týdny a zbylé dny. Funkce tydny_text z nich složí text jako 2 t 3 d.",
         "Write rozloz(dni) returning two values: whole weeks and leftover days. tydny_text builds text like 2 t 3 d from them."),
        "tydny_text", "dni", """
            def rozloz(dni):
                return dni // 7, dni % 7

            def tydny_text(dni):
                tydny, zbytek = rozloz(dni)
                return f"{tydny} t {zbytek} d"
        """, [seen("{a}"), seen("{b}"), unseen(7)], {"a": [8, 30], "b": [1, 6]})

    cviceni("py_arguments", ("Štítek na zboží", "A label for goods"),
        ("Napiš funkci stitek(vec, pocet=1, jednotka=\"ks\"), která vrací text jako 3 kg jablka. "
         "V objednavka(n) ji zavolej pojmenovanými argumenty pro n kg jablek.",
         "Write stitek(vec, pocet=1, jednotka=\"ks\") returning text like 3 kg jablka. "
         "In objednavka(n) call it with named arguments for n kg of apples."),
        "objednavka", "n", """
            def stitek(vec, pocet=1, jednotka="ks"):
                return f"{pocet} {jednotka} {vec}"

            def objednavka(n):
                return stitek("jablka", jednotka="kg", pocet=n)
        """, [seen("{a}"), seen("{b}"), unseen(0)], {"a": [1, 9], "b": [10, 40]})

    # ---------------------------------------------------------------- oblast 5
    tema("arrays", 5, ("Seznamy a indexy", "Lists and indexes"),
        ("Seznam drží víc hodnot v pořadí: runy = [3, 8, 1]. Prvky se číslují od nuly, takže runy[0] je první a runy[-1] "
         "poslední. len(runy) je počet prvků a for runa in runy: projde prvky jeden po druhém. Seznam se mění na místě: "
         "runy.append(5) přidá pětku na konec, runy.insert(0, 5) ji vloží na pozici 0 a ostatní posune a runy.pop(0) prvek z pozice 0 "
         "vyjme a vrátí. runy.index(8) řekne, na které pozici je osmička poprvé, a 8 in runy, jestli tam vůbec je. "
         "sum(runy), max(runy) a min(runy) dají součet, největší a nejmenší prvek. max(a, b) a min(a, b) vyberou i ze dvou čísel.",
         "A list holds several values in order: runy = [3, 8, 1]. Items are numbered from zero, so runy[0] is the first and runy[-1] "
         "the last. len(runy) is the number of items and for runa in runy: visits the items one by one. A list changes in place: "
         "runy.append(5) adds five to the end, runy.insert(0, 5) puts it at position 0 and shifts the others, and runy.pop(0) takes the item "
         "at position 0 out and returns it. runy.index(8) tells the first position of eight and 8 in runy whether it is there at all. "
         "sum(runy), max(runy) and min(runy) give the total, the largest and the smallest item. max(a, b) and min(a, b) choose from two numbers too."),
        ("Index rovný délce už neexistuje a spadne to s IndexError.", "An index equal to the length does not exist and raises IndexError."),
        """
            runy = [3, 8]
            runy.append({v})
            print(runy[-1] + len(runy))
        """, 5, ["5", "8", "11"], 1,
        ("Poslední prvek je 5 a seznam má tři prvky, 5 + 3 = 8.", "The last item is 5 and the list has three items, 5 + 3 = 8."),
        ("Vrať seznam čísel od 1 do n. Postavíš ho pomocí append.", "Return a list of the numbers from 1 through n. Build it with append."),
        """
            def cviceni(n):
                cisla = []
                for i in range(1, n + 1):
                    cisla.append(i)
                return cisla
        """, tests=[seen("{a}"), seen("{b}"), unseen(0)], params={"a": [1, 4], "b": [5, 8]})

    cviceni("arrays", ("Jen kladné", "Only positive"),
        ("Funkce dostane seznam čísel. Vrať součet jen těch kladných.",
         "The function gets a list of numbers. Return the sum of only the positive ones."),
        "soucet_kladnych", "hodnoty", """
            def soucet_kladnych(hodnoty):
                soucet = 0
                for hodnota in hodnoty:
                    if hodnota > 0:
                        soucet += hodnota
                return soucet
        """, [seen([2, -5, 7]), seen([-1, -2]), unseen([]), unseen([10, 0, -3, 4])])

    cviceni("arrays", ("Kraje řady", "Ends of the row"),
        ("Vrať seznam [první, poslední] prvek daného seznamu. Prázdný seznam vrať jako prázdný.",
         "Return the list [first, last] item of the given list. Return an empty list for an empty one."),
        "kraje", "hodnoty", """
            def kraje(hodnoty):
                if not hodnoty:
                    return []
                return [hodnoty[0], hodnoty[-1]]
        """, [seen([4, 9, 2]), seen([7]), unseen([]), unseen([1, 2, 3, 4])])

    tema("string", 5, ("Metody textu", "Text methods"),
        ("Text se dá indexovat a procházet jako seznam, ale jednotlivé znaky nejde přepsat. Metoda se píše za text s tečkou a vrátí "
         "novou hodnotu. slovo.upper() a slovo.lower() mění velikost písmen, slovo.title() dá velké první písmeno, slovo.strip() "
         "ořízne mezery na krajích a slovo.replace(\"a\", \"o\") nahradí každé a písmenem o. veta.split() rozdělí větu na seznam slov, "
         "veta.split(\",\") ji dělí u čárek a \" \".join(slova) slova zase spojí mezerou. Na obsah se ptáš takhle: slovo.startswith(\"k\") "
         "a slovo.endswith(\"k\") vrátí True, nebo False, slovo.count(\"a\") spočítá výskyty. slovo.isalpha() platí, když jsou v textu jen "
         "písmena, i ta s háčky a čárkami, a slovo.isdigit(), když jen číslice. Pro prázdný text neplatí ani jedno.",
         "Text can be indexed and looped like a list, but its characters cannot be replaced. A method is written after the text with a dot "
         "and returns a new value. word.upper() and word.lower() change the case, word.title() gives a capital first letter, word.strip() trims "
         "the spaces at the ends and word.replace(\"a\", \"o\") changes every a to o. sentence.split() breaks a sentence into a list of words, "
         "sentence.split(\",\") breaks it at commas and \" \".join(words) joins the words with a space again. You ask about the content like this: "
         "word.startswith(\"k\") and word.endswith(\"k\") return True or False, word.count(\"a\") counts occurrences. word.isalpha() holds when the text "
         "has only letters, accented ones included, and word.isdigit() when it has only digits. Neither holds for an empty text."),
        ("Metoda text původní text nezmění, výsledek musíš uložit nebo vrátit.",
         "A method does not change the original text, you must store or return the result."),
        """
            veta = "ohen led {v}"
            slova = veta.split()
            print(len(slova), slova[2].isdigit())
        """, 5, ["2 True", "3 True", "3 False"], 1,
        ("split rozdělí větu u mezer na tři kousky a třetí z nich, text 5, je z číslic.",
         "split breaks the sentence at spaces into three pieces and the third one, the text 5, is made of digits."),
        ("Funkce dostane seznam slov. Spoj je pomlčkami a vrať velkými písmeny.",
         "The function gets a list of words. Join them with dashes and return them in capitals."),
        """
            def cviceni(slova):
                return "-".join(slova).upper()
        """, tests=[seen(["led", "ohen"]), seen(["runa"]), unseen([]), unseen(["a", "b", "c"])],
        signature="def cviceni(slova):")

    cviceni("string", ("Na stejné písmeno", "Same first letter"),
        ("Spočítej, kolik slov v seznamu začíná písmenem r, ať je malé, nebo velké.",
         "Count how many words in the list start with the letter r, capital or small."),
        "pocet_na_r", "slova", """
            def pocet_na_r(slova):
                pocet = 0
                for slovo in slova:
                    if slovo.lower().startswith("r"):
                        pocet += 1
                return pocet
        """, [seen(["runa", "Ryba", "led"]), seen(["kamen"]), unseen([]), unseen(["", "R", "rr"])])

    cviceni("string", ("Očištěná jména", "Cleaned names"),
        ("Jména na seznamu mají okolo mezery a různou velikost písmen. Vrať nový seznam, kde je každé oříznuté a s velkým "
         "prvním písmenem (metoda title).",
         "The names in the list have stray spaces and mixed capitals. Return a new list with each one trimmed and with a capital "
         "first letter (the title method)."),
        "ocisti", "jmena", """
            def ocisti(jmena):
                vysledek = []
                for jmeno in jmena:
                    vysledek.append(jmeno.strip().title())
                return vysledek
        """, [seen(["  ADA ", "lexa"]), seen(["vela"]), unseen([]), unseen([" orm ", " RUNA"])])

    cviceni("string", ("Písmena, nebo číslice", "Letters or digits"),
        ("Funkce dostane seznam textů. Vrať seznam dvou čísel: kolik textů je jen z písmen a kolik jen z číslic.",
         "The function gets a list of texts. Return a list of two numbers: how many texts are only letters and how many only digits."),
        "roztrid", "texty", """
            def roztrid(texty):
                pismena = 0
                cislice = 0
                for text in texty:
                    if text.isalpha():
                        pismena += 1
                    elif text.isdigit():
                        cislice += 1
                return [pismena, cislice]
        """, [seen(["runa", "42", "a1"]), seen(["žába"]), unseen([]), unseen(["", " ", "7", "Žofie", "dva draci"])])

    cviceni("string", ("Čitelné štítky", "Readable labels"),
        ("Písař psal na štítky místo mezer pomlčky. Vrať nový seznam, ve kterém jsou v každém textu pomlčky nahrazené mezerami.",
         "The clerk wrote dashes on the labels instead of spaces. Return a new list where every dash in every text is replaced by a space."),
        "stitky", "texty", """
            def stitky(texty):
                vysledek = []
                for text in texty:
                    vysledek.append(text.replace("-", " "))
                return vysledek
        """, [seen(["rudý-drak", "sůl"]), seen(["a-b-c"]), unseen([]), unseen(["", "--"])])

    tema("py_slices", 5, ("Řezy seznamů a textu", "Slicing lists and text"),
        ("hodnoty[od:do] vybere kus od indexu od po index do, který už do výběru nepatří. Vynechané od znamená začátek "
         "a vynechané do konec, takže hodnoty[:3] jsou první tři a hodnoty[-2:] poslední dva. Třetí číslo je krok, "
         "hodnoty[::-1] je celé pozpátku. Řez vrací novou kopii a nikdy nespadne, ani když sahá za konec.",
         "values[start:stop] picks a piece from index start up to stop, which is not included. A missing start means the beginning "
         "and a missing stop the end, so values[:3] are the first three and values[-2:] the last two. The third number is the step, "
         "values[::-1] is everything backwards. A slice returns a new copy and never fails, even past the end."),
        ("Řez hodnoty[1:3] má dva prvky, index 3 už v něm není.", "The slice values[1:3] has two items, index 3 is not in it."),
        """
            slovo = "kouzlo"
            print(slovo[:{v}])
        """, 3, ["kou", "zlo", "kouz"], 0,
        ("Řez od začátku po index 3 vezme znaky 0, 1 a 2.", "The slice from the start up to index 3 takes characters 0, 1 and 2."),
        ("Vrať první tři prvky seznamu. Kratší seznam vrať celý.",
         "Return the first three items of the list. Return a shorter list whole."),
        """
            def cviceni(hodnoty):
                return hodnoty[:3]
        """, tests=[seen([1, 2, 3, 4, 5]), seen([8]), unseen([]), unseen([4, 4, 4])], signature="def cviceni(hodnoty):")

    cviceni("py_slices", ("Každá druhá od konce", "Every second from the end"),
        ("Vrať každý druhý prvek seznamu, počítáno od posledního.",
         "Return every second item of the list, counting from the last."),
        "ob_jeden", "hodnoty", """
            def ob_jeden(hodnoty):
                return hodnoty[::-2]
        """, [seen([1, 2, 3, 4, 5]), seen([9, 8]), unseen([]), unseen([6])])

    cviceni("py_slices", ("Otočení řady", "Rotating a row"),
        ("Přesuň prvních k prvků seznamu na konec, ostatní zachovej v pořadí. k není větší než délka seznamu.",
         "Move the first k items of the list to the end and keep the rest in order. k is not larger than the list length."),
        "otoc", "hodnoty, k", """
            def otoc(hodnoty, k):
                return hodnoty[k:] + hodnoty[:k]
        """, [seen([1, 2, 3, 4], "{a}"), seen([5, 6, 7], "{b}"), unseen([9, 8, 7, 6], 0)], {"a": [1, 3], "b": [1, 2]})
