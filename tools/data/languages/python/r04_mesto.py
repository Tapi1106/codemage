"""Python, oblast 4: Město Funkcí. Parametry, návrat hodnot, místní jména, rekurze a výchozí i pojmenované argumenty."""
from kit import code, hide, io, rule, show


def fill(py):
    obvod = (("Obvod záhonu", "Fence for a bed"), code("""
        def dvakrat(x):
            return x * 2

        def obvod(sirka, delka):
            return dvakrat(sirka) + dvakrat(delka)
    """), ("Funkce může volat jinou funkci a použít to, co vrátila. Pro 2 a 5 vyjde 14.",
           "A function can call another one and use what it returned. For 2 and 5 it gives 14."))
    dvoje = (("Celé a zbytek", "Whole and rest"), code("""
        def deleni(n, po):
            return n // po, n % po

        def popis(n):
            cele, zbytek = deleni(n, 10)
            return f"{cele} a {zbytek}"
    """), ("return může vrátit dvě hodnoty oddělené čárkou, volající je rozbalí do dvou jmen.",
           "return can hand back two values separated by a comma and the caller unpacks them into two names."))
    vychozi = (("Pozdrav s výchozím slovem", "A greeting with a default word"), code("""
        def pozdrav(jmeno, slovo="Ahoj"):
            return f"{slovo}, {jmeno}"
    """), ("Když slovo chybí, použije se výchozí. pozdrav(\"Lexo\") i pozdrav(\"Lexo\", slovo=\"Čau\") fungují.",
           "Without the word the default is used. Both pozdrav(\"Lexo\") and pozdrav(\"Lexo\", slovo=\"Čau\") work."))
    schody = (("Odpočet schodů", "Counting steps down"), code("""
        def kroky(n):
            if n == 0:
                return 0
            return 1 + kroky(n - 1)
    """), ("Funkce volá sama sebe s menším číslem. Nula je základní případ, kde se volání zastaví.",
           "The function calls itself with a smaller number. Zero is the base case where the calls stop."))

    py.demo("r4_d1", "librarian", ("Ukázka: vlastní funkce", "Demo: your own function"),
        ("Lexa ti ukáže, jak se kouzlo skládá z menších kouzel. def vytvoří funkci, parametr v závorce dostane hodnotu "
         "při každém volání. Spusť ukázku a v panelu proměnných sleduj, jak každé volání dostane vlastní x.",
         "Lexa shows you how a spell is put together from smaller spells. def makes a function and the parameter in parentheses "
         "gets a value at each call. Run it and watch in the variables panel how every call gets its own x."),
        code('''
            def dvoj(x):
                """Vrátí dvojnásobek x."""
                return x * 2

            print(dvoj(3))
            print(dvoj(5))
        '''))

    py.program("r4_program", None, ("Kouzlo bez magie", "A spell without magic"),
        ("Spočítej dlaždice v sále pomocí funkce. Program přečte ze vstupu počet řádků a na dalším řádku počet sloupců. "
         "input() vrací text, int() z něj udělá číslo. Vypiš jen počet dlaždic.",
         "Count the tiles of the hall using a function. The program reads the number of rows from input and the number "
         "of columns from the next line. input() returns text and int() turns it into a number. Print only the number of tiles."),
        starter=code("""
            def pocet_poli(radky, sloupce):
                return 0

            radky = int(input())
            sloupce = int(input())
        """),
        solution=code("""
            def pocet_poli(radky, sloupce):
                return radky * sloupce

            radky = int(input())
            sloupce = int(input())
            print(pocet_poli(radky, sloupce))
        """),
        tests=[io("3\n4\n", "12\n"), io("1\n8\n", "8\n"), io("0\n4\n", "0\n", False), io("25\n10\n", "250\n", False)],
        hints=[("Funkce má vrátit součin, ne nulu.", "The function should return the product, not zero."),
               ("Po načtení čísel ještě musíš výsledek vytisknout.", "After reading the numbers you still have to print the result.")],
        uses=[rule(r"\bdef\b", "Spočítej dlaždice ve funkci.", "Count the tiles in a function.")],
        similar=obvod)

    py.predict("r4_q01", "librarian", ("Předpověz: kopie, nebo originál?", "Predict: copy or original?"),
        ("Funkce dostane hodnotu do parametru a přičte k němu. Proměnná volajícího přitom zůstane, co byla. "
         "Co kouzlo vypíše?",
         "A function receives a value in its parameter and adds to it. The caller's variable stays as it was. "
         "What does the spell print?"),
        code("""
            def pridej(x):
                x += 2
                return x

            zlato = 5
            print(pridej(zlato))
            print(zlato)
        """), "7\n5",
        hints=[("Parametr je jméno platné jen uvnitř funkce.", "A parameter is a name that exists only inside the function."),
               ("Druhý print čte proměnnou zlato, kterou funkce neměnila.", "The second print reads zlato, which the function never changed.")],
        similar=obvod)

    py.write("r4_q02", "librarian", ("Napiš: nejtlustší svazek", "Write: the thickest volume"),
        ("Lexa hledá nejtlustší ze tří svazků. Funkce vetsi už existuje a vrací větší ze dvou. Použij ji v nejvetsi, "
         "žádné další if nepotřebuješ.",
         "Lexa looks for the thickest of three volumes. The function vetsi already exists and returns the larger of two. "
         "Use it in nejvetsi, no other if is needed."),
        entry="nejvetsi",
        starter=code("""
            def vetsi(a, b):
                return a if a > b else b

            def nejvetsi(a, b, c):
                return 0
        """),
        solution=code("""
            def vetsi(a, b):
                return a if a > b else b

            def nejvetsi(a, b, c):
                return vetsi(vetsi(a, b), c)
        """),
        tests=[show([3, 9, 5], 9), show([12, 4, 7], 12), hide([1, 2, 30], 30, "poslední je největší"), hide([5, 5, 5], 5),
               hide([-3, -9, -1], -1, "záporná čísla")],
        hints=[("Nejdřív porovnej dva svazky, výsledek porovnej se třetím.", "Compare two volumes first, then compare the result with the third."),
               ("Výsledek jednoho volání může být rovnou argumentem druhého.", "The result of one call can be an argument of another.")],
        uses=[rule(r"(?s)def nejvetsi\b.*\bvetsi\s*\(", "Uvnitř nejvetsi zavolej funkci vetsi.", "Call vetsi inside nejvetsi.")],
        avoid=[rule(r"\bmax\s*\(", "Tentokrát bez max, použij vetsi.", "Without max this time, use vetsi.")],
        scene=("Lexa sáhne po svazku o tloušťce {result} listů.", "Lexa reaches for the volume with {result} pages.",
               "Lexa vytáhne svazek o {result} listech a pod tíhou ostatních se zhroutí regál.",
               "Lexa pulls a volume of {result} pages and the shelf collapses."),
        similar=obvod)

    py.fix("r4_q03", "scribe", ("Oprav: přehozené stránky", "Fix: the swapped pages"),
        ("Písař má prohodit dvě stránky. Funkce vymen vrací stránky v opačném pořadí, ale zkouska výsledek zahodí "
         "a po volání je všechno při starém. Oprav jediný řádek.",
         "The scribe has to swap two pages. vymen returns them in the opposite order, but zkouska throws the result away "
         "and after the call nothing has changed. Fix a single line."),
        entry="zkouska",
        starter=code("""
            def vymen(prvni, druha):
                return druha, prvni

            def zkouska(a, b):
                vymen(a, b)
                return [a, b]
        """),
        solution=code("""
            def vymen(prvni, druha):
                return druha, prvni

            def zkouska(a, b):
                a, b = vymen(a, b)
                return [a, b]
        """),
        tests=[show([1, 4], [4, 1]), show([2, 0], [0, 2]), hide([3, 3], [3, 3], "stejné stránky"), hide([-1, 8], [8, -1])],
        hints=[("Funkce nemůže změnit proměnné volajícího, jen něco vrátit.", "A function cannot change the caller's variables, only return something."),
               ("Vrácené dvě hodnoty rozbal do dvou jmen.", "Unpack the two returned values into two names.")],
        similar=dvoje)

    py.predict("r4_q04", "scribe", ("Předpověz: dva kalamáře", "Predict: two inkwells"),
        ("Jméno inkoust existuje mimo funkci i uvnitř ní, ale jsou to dvě různé proměnné. Blok if vlastní prostor "
         "nevytváří. Co se vypíše?",
         "The name inkoust exists outside the function and inside it, yet they are two different variables. An if block "
         "does not create its own space. What does it print?"),
        code("""
            def dopln():
                inkoust = 10
                return inkoust

            inkoust = 3
            print(dopln())
            print(inkoust)

            if inkoust > 0:
                inkoust = 7

            print(inkoust)
        """), "10\n3\n7",
        hints=[("Přiřazení uvnitř funkce vytvoří její vlastní jméno.", "Assignment inside a function creates its own name."),
               ("Přiřazení uvnitř if mění stejnou proměnnou.", "Assignment inside if changes the same variable.")],
        similar=obvod)

    py.blanks("r4_q05", "scribe", ("Doplň: dva katalogy", "Fill in: two catalogues"),
        ("Archiv i sklad vrátí funkce katalogy() najednou. Spočítej svazky v obou: doplň druhé jméno a znaménko.",
         "The function katalogy() returns both the archive and the store at once. Count the volumes in both: fill in the "
         "second name and the operator."),
        entry="sbirka",
        starter=code("""
            def katalogy(archiv, sklad):
                return archiv, sklad

            def sbirka(archiv, sklad):
                v_archivu, ____ = katalogy(archiv, sklad)
                return v_archivu ____ ve_skladu
        """),
        solution=code("""
            def katalogy(archiv, sklad):
                return archiv, sklad

            def sbirka(archiv, sklad):
                v_archivu, ve_skladu = katalogy(archiv, sklad)
                return v_archivu + ve_skladu
        """),
        tests=[show([4, 7], 11), show([0, 5], 5), hide([8, 3], 11), hide([0, 0], 0, "prázdná knihovna")],
        hints=[("Jméno za čárkou musí být to, které se použije na dalším řádku.", "The name after the comma must be the one used on the next line."),
               ("Svazky z obou míst se sčítají.", "The volumes from both places are added.")],
        similar=dvoje)

    py.blanks("r4_q06", "alchemist", ("Doplň: sleva navíc", "Fill in: an extra discount"),
        ("Alchymistka většinou slevu nedává. Doplň výchozí hodnotu parametru sleva, aby šlo volat objednavka(3) "
         "i objednavka(2, 5). Kus stojí 10.",
         "The alchemist usually gives no discount. Fill in the default of the parameter sleva so that both objednavka(3) "
         "and objednavka(2, 5) work. One item costs 10."),
        entry="objednavka",
        starter=code("""
            def objednavka(kusy, sleva=____):
                return kusy * 10 - sleva
        """),
        solution=code("""
            def objednavka(kusy, sleva=0):
                return kusy * 10 - sleva
        """),
        tests=[show([3], 30), show([2, 5], 15), hide([1], 10), hide([0], 0), hide([4, 40], 0, "sleva na vše")],
        hints=[("Jaká sleva nezmění cenu?", "Which discount leaves the price unchanged?"),
               ("Hodnota za = v hlavičce se použije, jen když argument chybí.", "The value after = in the header is used only when the argument is missing.")],
        similar=vychozi)

    py.write("r4_q07", "alchemist", ("Napiš: baňky a lahve", "Write: flasks and bottles"),
        ("Kulatá baňka má objem 3 · a · a, hranatá lahev a · b. Napiš funkci objem(tvar, a, b=1), kterou jde zavolat "
         "pro baňku jen se dvěma argumenty. Tvar je text \"kulata\", nebo \"hranata\" (bez háčků a čárek).",
         "A round flask holds 3 · a · a, a square bottle a · b. Write objem(tvar, a, b=1) that can be called for a flask "
         "with just two arguments. The shape is the text \"kulata\" (round) or \"hranata\" (square)."),
        entry="objem",
        starter=code("""
            def objem(tvar, a, b=1):
                return 0
        """),
        solution=code("""
            def objem(tvar, a, b=1):
                if tvar == "kulata":
                    return 3 * a * a
                return a * b
        """),
        tests=[show(["kulata", 2], 12), show(["hranata", 3, 5], 15), hide(["hranata", 4], 4, "lahev bez druhého rozměru"),
               hide(["kulata", 5, 9], 75, "baňka druhý rozměr ignoruje"), hide(["hranata", 0, 7], 0)],
        hints=[("Nejdřív rozhodni podle tvaru, který vzorec použít.", "First decide by the shape which formula to use."),
               ("Pro lahev použij oba rozměry, pro baňku jen první.", "For a bottle use both sizes, for a flask only the first.")],
        scene=("Alchymistka naplní nádobu o objemu {result}.", "The alchemist fills a vessel of volume {result}.",
               "Alchymistka lije dál a {result} přetéká.", "The alchemist keeps pouring and {result} overflows."),
        similar=vychozi)

    py.predict("r4_q08", "alchemist", ("Předpověz: která váha?", "Predict: which scale?"),
        ("Alchymistka váží jednou funkcí s výchozími hodnotami. Argumenty jde zadat po pořadí, nebo jménem, "
         "pak na pořadí nezáleží. Co se vypíše?",
         "The alchemist weighs with one function with defaults. Arguments can be given in order or by name, then "
         "the order does not matter. What does it print?"),
        code("""
            def vaha(material, kusy=1, jednotka="g"):
                return f"{kusy * 3}{jednotka} {material}"

            print(vaha("sul"))
            print(vaha("sira", 2))
            print(vaha(jednotka="t", material="med", kusy=4))
        """), "3g sul\n6g sira\n12t med",
        hints=[("Co se nezadá, dostane hodnotu z hlavičky.", "Anything not given takes its value from the header."),
               ("Ve třetím volání se řiď jmény, ne pořadím.", "In the third call go by the names, not the order.")],
        similar=vychozi)

    py.write("r4_q09", "messenger", ("Napiš: poselská štafeta", "Write: the messenger relay"),
        ("Posel předává zprávu dalšímu, dokud poslední neodpoví. Faktoriál funguje stejně: n! = n · (n-1)!. "
         "Napiš ho tak, aby funkce volala sama sebe. Pro n nejvýš 1 vrať 1.",
         "A messenger passes the message on until the last one answers. The factorial works the same way: n! = n · (n-1)!. "
         "Write it so the function calls itself. For n at most 1 return 1."),
        entry="faktorial",
        starter=code("""
            def faktorial(n):
                return 0
        """),
        solution=code("""
            def faktorial(n):
                if n <= 1:
                    return 1
                return n * faktorial(n - 1)
        """),
        tests=[show([3], 6), show([5], 120), hide([0], 1, "žádný posel"), hide([1], 1), hide([7], 5040)],
        hints=[("Nejdřív napiš, kdy se už nevolá dál.", "First write when there is no further call."),
               ("Pro větší n vynásob n výsledkem pro o jedna menší číslo.", "For a larger n multiply n by the result for one less.")],
        uses=[rule(r"(?s)def faktorial\b.*\bfaktorial\s*\(", "Funkce má volat sama sebe.", "The function should call itself.")],
        avoid=[rule(r"\bfor\b|\bwhile\b|\bmath\b", "Bez cyklů, jen rekurzí.", "No loops, recursion only.")],
        scene=("Štafeta od {0} poslů doručí zprávu s číslem {result}.", "A relay of {0} messengers delivers the number {result}.",
               "Posel doběhne s číslem {result} a adresát nevěří.", "A messenger arrives with {result} and the recipient does not believe it."),
        similar=schody)

    py.fix("r4_q10", "messenger", ("Oprav: posel, který nepřestane", "Fix: the messenger who never stops"),
        ("Posílání zpráv nikdy neskončí a Python vyhlásí RecursionError: příliš hluboká rekurze. Rekurzi chybí "
         "základní případ. Pro n nejvýš 0 má součet být 0.",
         "The message passing never ends and Python raises RecursionError: recursion too deep. The recursion is missing "
         "a base case. For n at most 0 the sum should be 0."),
        entry="soucet",
        starter=code("""
            def soucet(n):
                return n + soucet(n - 1)
        """),
        solution=code("""
            def soucet(n):
                if n <= 0:
                    return 0
                return n + soucet(n - 1)
        """),
        tests=[show([3], 6), show([5], 15), hide([0], 0, "nikdo nepředává"), hide([1], 1), hide([20], 210)],
        hints=[("Kdy už není komu zprávu předat?", "When is there nobody left to pass the message to?"),
               ("Podmínka s return musí stát před dalším voláním.", "A condition with return must come before the next call.")],
        similar=schody)

    py.write("r4_q11", "architect", ("Napiš: Hanojská věž", "Write: the Tower of Hanoi"),
        ("Architekt přestavuje věž z n kamenů na jiné místo, vždy jeden kámen a nikdy větší na menší. Kolik přesunů "
         "to dá? Platí: hanoj(n) = 2 · hanoj(n-1) + 1 a hanoj(0) = 0.",
         "The architect moves a tower of n stones to another place, one stone at a time and never a larger one on a smaller. "
         "How many moves is it? hanoj(n) = 2 · hanoj(n-1) + 1 and hanoj(0) = 0."),
        entry="hanoj",
        starter=code("""
            def hanoj(n):
                return 0
        """),
        solution=code("""
            def hanoj(n):
                if n == 0:
                    return 0
                return 2 * hanoj(n - 1) + 1
        """),
        tests=[show([2], 3), show([3], 7), hide([0], 0, "žádný kámen"), hide([1], 1), hide([10], 1023)],
        max_steps=100000,   # i řešení, které menší věž spočítá dvakrát, je správně
        hints=[("Menší věž o n-1 kamenech musíš přenést dvakrát.", "The smaller tower of n-1 stones has to be moved twice."),
               ("Začni základním případem pro nulu kamenů.", "Start with the base case for zero stones.")],
        uses=[rule(r"(?s)def hanoj\b.*\bhanoj\s*\(", "Funkce má volat sama sebe.", "The function should call itself.")],
        avoid=[rule(r"\*\*|<<|\bpow\b|\bfor\b|\bwhile\b", "Vyřeš to rekurzí, ne vzorcem ani cyklem.", "Solve it with recursion, not a formula or a loop.")],
        scene=("Věž o {0} kamenech je přestavěná na {result} přesunů.", "A tower of {0} stones is rebuilt in {result} moves.",
               "Architekt udělá {result} přesunů a věž stojí napůl.", "The architect makes {result} moves and the tower stands half done."),
        similar=schody)

    py.modify("r4_q12", "architect", ("Uprav: ubývající cihly", "Change: the dwindling bricks"),
        ("Architekt staví a cihly ubývají, jenže podle kouzla mu jich zbývá pořád stejně. Uprav funkce tak, aby "
         "pouzij vrátila nový stav a stavba ho uložila. Záporný sklad nahraď nulou.",
         "The architect builds and the bricks run out, yet the spell says as many remain. Change the functions so "
         "pouzij returns the new stock and stavba stores it. Replace a negative stock with zero."),
        entry="stavba",
        starter=code("""
            def pouzij(zasoba, kus):
                zasoba -= kus

            def stavba(cihly, spotreba):
                pouzij(cihly, spotreba)
                return cihly
        """),
        solution=code("""
            def pouzij(zasoba, kus):
                return max(0, zasoba - kus)

            def stavba(cihly, spotreba):
                cihly = pouzij(cihly, spotreba)
                return cihly
        """),
        tests=[show([10, 4], 6), show([8, 1], 7), hide([2, 9], 0, "víc než je na skladě"), hide([8, 0], 8), hide([5, 5], 0)],
        hints=[("Změna parametru se ven nedostane, hodnotu musí funkce vrátit.", "Changing a parameter does not reach outside, the function must return the value."),
               ("Záporný stav pozná if. Stejně poslouží funkce max, která vrátí větší ze dvou čísel: max(0, -4) je 0.", "An if recognises a negative stock. The function max works too, it returns the larger of two numbers: max(0, -4) is 0.")],
        similar=obvod)

    py.hack("r4_q13", "librarian", ("Cvičný hack: padající regál", "Practice hack: the falling shelf"),
        ("Lexa na tebe shodí regál, každé patro přidá 5 knih a knihy se počítají rekurzí. Změň jen volání na řádku "
         "[EDIT], ať nespadne nic. Archivář bojuje rekurzí.",
         "Lexa drops a shelf on you, every level adds 5 books and the books are counted by recursion. Change only the call "
         "on the [EDIT] line so nothing falls. The Archivist fights with recursion."),
        "regal",
        code("""
            def knihy(patra):
                if patra <= 0:
                    return 0
                return 5 + knihy(patra - 1)

            def regal(t, ucitel):
                damage = knihy(4)   # [EDIT]
                return {"hit": True, "damage": damage, "element": Element.EARTH, "target": t}
        """),
        code("""
            def knihy(patra):
                if patra <= 0:
                    return 0
                return 5 + knihy(patra - 1)

            def regal(t, ucitel):
                damage = knihy(0)   # [EDIT]
                return {"hit": True, "damage": damage, "element": Element.EARTH, "target": t}
        """),
        hints=[("Kolik knih spadne z regálu bez pater?", "How many books fall from a shelf with no levels?"),
               ("Změň číslo, se kterým se funkce volá.", "Change the number the function is called with.")])

    py.concepts({
        "r4_d1": ["functions"], "r4_program": ["functions"], "r4_q01": ["functions"], "r4_q02": ["functions"],
        "r4_q03": ["py_arguments", "functions"], "r4_q04": ["functions"], "r4_q05": ["py_arguments", "functions"],
        "r4_q06": ["py_arguments"], "r4_q07": ["py_arguments", "functions"], "r4_q08": ["py_arguments"],
        "r4_q09": ["recursion"], "r4_q10": ["recursion"], "r4_q11": ["recursion"], "r4_q12": ["functions"],
        "r4_q13": ["recursion"],
    })

    # ---- malé úlohy polních úkolů
    py.field(4, ("Vrať výsledek funkce, ne jen jeho výpočet.", "Return the function's result, do not just compute it."),
        entry="obsah",
        starter="def obsah(a, b):\n    plocha = a * b\n",
        solution="def obsah(a, b):\n    plocha = a * b\n    return plocha\n",
        tests=[show([3, 4], 12), show([2, 5], 10), hide([0, 9], 0)])
    py.field(4, ("Použij pomocnou funkci čtverec a sečti dva čtverce.", "Use the helper ctverec and add two squares."),
        entry="soucet_ctvercu",
        starter="def ctverec(x):\n    return x * x\n\ndef soucet_ctvercu(a, b):\n    return ctverec(a) + b\n",
        solution="def ctverec(x):\n    return x * x\n\ndef soucet_ctvercu(a, b):\n    return ctverec(a) + ctverec(b)\n",
        tests=[show([2, 3], 13), show([1, 4], 17), hide([0, 0], 0)])
    py.field(4, ("Funkce vrací dvě hodnoty, ulož je ve správném pořadí.", "The function returns two values, store them in the right order."),
        entry="rozdil",
        starter="def meze(a, b):\n    return min(a, b), max(a, b)\n\ndef rozdil(a, b):\n    velke, male = meze(a, b)\n    return velke - male\n",
        solution="def meze(a, b):\n    return min(a, b), max(a, b)\n\ndef rozdil(a, b):\n    male, velke = meze(a, b)\n    return velke - male\n",
        tests=[show([2, 9], 7), show([10, 4], 6), hide([5, 5], 0)])
    py.field(4, ("Výchozí daň má být nula.", "The default tax should be zero."),
        entry="celkem",
        starter="def celkem(cena, dan=1):\n    return cena + dan\n",
        solution="def celkem(cena, dan=0):\n    return cena + dan\n",
        tests=[show([10], 10), show([10, 2], 12), hide([0], 0)])
    py.field(4, ("Argumenty jdou v opačném pořadí, pojmenuj je správně.", "The arguments are swapped, name them correctly."),
        entry="ukol",
        starter="def rozdil(velke, male):\n    return velke - male\n\ndef ukol(a, b):\n    return rozdil(male=a, velke=b)\n",
        solution="def rozdil(velke, male):\n    return velke - male\n\ndef ukol(a, b):\n    return rozdil(male=b, velke=a)\n",
        tests=[show([9, 4], 5), show([7, 10], -3), hide([6, 6], 0)])
    py.field(4, ("Rekurzi chybí základní případ pro nulu.", "The recursion is missing the base case for zero."),
        entry="mocnina",
        starter="def mocnina(a, n):\n    return a * mocnina(a, n - 1)\n",
        solution="def mocnina(a, n):\n    if n == 0:\n        return 1\n    return a * mocnina(a, n - 1)\n",
        tests=[show([2, 3], 8), show([5, 2], 25), hide([7, 0], 1)])
    py.field(4, ("Rekurze musí v každém volání postupovat k nule.", "Each call must move the recursion toward zero."),
        entry="kroky",
        starter="def kroky(n):\n    if n <= 0:\n        return 0\n    return 1 + kroky(n + 1)\n",
        solution="def kroky(n):\n    if n <= 0:\n        return 0\n    return 1 + kroky(n - 1)\n",
        tests=[show([3], 3), show([1], 1), hide([0], 0)])
    py.field(4, ("Funkce má vrátit hodnotu, ne ji jen vytisknout.", "The function must return the value, not just print it."),
        entry="dvojnasobek",
        starter="def dvojnasobek(n):\n    print(n * 2)\n",
        solution="def dvojnasobek(n):\n    return n * 2\n",
        tests=[show([4], 8), show([9], 18), hide([0], 0)])
    py.field(4, ("Volej pomocnou funkci se dvěma argumenty ve správném pořadí.", "Call the helper with two arguments in the right order."),
        entry="popis",
        starter='def stitek(vec, pocet):\n    return f"{pocet}x {vec}"\n\ndef popis(vec, n):\n    return stitek(n, vec)\n',
        solution='def stitek(vec, pocet):\n    return f"{pocet}x {vec}"\n\ndef popis(vec, n):\n    return stitek(vec, n)\n',
        tests=[show(["mec", 2], "2x mec"), show(["luk", 1], "1x luk"), hide(["sul", 0], "0x sul")])
    py.field(4, ("Doplň: faktoriál rekurzí.", "Fill in: the factorial by recursion."),
        entry="fakt",
        starter="def fakt(n):\n    if n <= 1:\n        return 1\n    return n * fakt(n ____ 1)\n",
        solution="def fakt(n):\n    if n <= 1:\n        return 1\n    return n * fakt(n - 1)\n",
        tests=[show([3], 6), show([4], 24), hide([1], 1)])
