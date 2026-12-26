"""Python, oblast 3: Hory Cyklů. for, range, break, continue, vnořené cykly a while."""
from kit import code, hide, io, rule, show


def fill(py):
    soucet = (("Kolik kamínků", "Counting pebbles"), code("""
        def kaminky(n):
            soucet = 0
            for i in range(1, n + 1):
                soucet += 2
            return soucet
    """), ("Cyklus běží n-krát a v každém kole přidá dva. Pro 3 vyjde 6.",
           "The loop runs n times and adds two each round. For 3 it gives 6."))
    odpocet = (("Dokud je voda", "While there is water"), code("""
        def davky(voda):
            davky = 0
            while voda >= 4:
                voda -= 4
                davky += 1
            return davky
    """), ("Podmínka se zkouší před každým kolem. Pro 10 proběhne dvakrát a zbydou 2.",
           "The condition is checked before each round. For 10 it runs twice and 2 remain."))
    mriz = (("Dlaždice", "Tiles"), code("""
        def dlazdice(radky, sloupce):
            pocet = 0
            for r in range(radky):
                for s in range(sloupce):
                    pocet += 1
            return pocet
    """), ("Vnitřní cyklus se celý zopakuje pro každý řádek. Pro 2 a 3 vyjde 6.",
           "The inner loop runs completely for every row. For 2 and 3 it gives 6."))

    py.demo("r3_d1", "sage", ("Ukázka: kouzlo, které se opakuje", "Demo: a spell that repeats"),
        ("Orm ti ukáže cyklus for a cyklus while. for projde čísla z range, while běží, dokud platí podmínka. "
         "Spusť ukázku a sleduj panel proměnných. Potom zkus místo 3 napsat 5.",
         "Orm shows you the for loop and the while loop. for walks through the numbers of range, while runs as long as the condition holds. "
         "Run it and watch the variables panel. Then try writing 5 instead of 3."),
        code("""
            for i in range(3):
                print(f"kolo {i}")

            kroky = 0
            while kroky < 3:
                kroky += 1
                print(f"krok {kroky}")
        """))

    py.predict("r3_q01", "sage", ("Předpověz: stoupání", "Predict: the climb"),
        ("Každé kolo vystoupáš o 2 sáhy. Co kouzlo vypíše? Opiš všechny řádky.",
         "Each round you climb 2 fathoms. What does the spell print? Copy every line."),
        code("""
            vyska = 0

            for i in range(3):
                vyska += 2
                print(f"{i}: {vyska}")

            print(vyska)
        """), "0: 2\n1: 4\n2: 6\n6",
        hints=[("range(3) dává čísla 0, 1 a 2.", "range(3) gives the numbers 0, 1 and 2."),
               ("Poslední print není odsazený, proběhne jen jednou po cyklu.", "The last print is not indented, it runs once after the loop.")],
        similar=soucet)

    py.blanks("r3_q02", "miner", ("Doplň: vozík s kameny", "Fill in: the cart of stones"),
        ("Horník nakládá kameny: první váží 1, druhý 2 a n-tý váží n. Doplň, ať cyklus projde i poslední kámen "
         "a každou váhu přičte k součtu.",
         "The miner loads stones: the first weighs 1, the second 2 and the n-th weighs n. Fill in so the loop reaches "
         "the last stone and adds every weight to the total."),
        entry="vozik",
        starter=code("""
            def vozik(n):
                soucet = 0
                for kamen in range(1, n ____ 1):
                    soucet ____ kamen
                return soucet
        """),
        solution=code("""
            def vozik(n):
                soucet = 0
                for kamen in range(1, n + 1):
                    soucet += kamen
                return soucet
        """),
        tests=[show([4], 10), show([2], 3), hide([0], 0, "prázdný vozík"), hide([1], 1), hide([10], 55)],
        hints=[("Horní mez range se nepočítá, musí být o jedna dál.", "The upper bound of range is excluded, it has to be one further."),
               ("Součet se v každém kole zvětšuje o váhu kamene.", "The total grows by the stone's weight every round.")],
        similar=soucet)

    py.fix("r3_q03", "miner", ("Oprav: podpěry ve štole", "Fix: props in the shaft"),
        ("Štola dlouhá 4 metry potřebuje 5 podpěr: na metru 0, 1, 2, 3 a 4. Kouzlo jich postaví jen 4 "
         "a strop se hroutí. Oprav jedinou věc.",
         "A shaft 4 metres long needs 5 props: at metre 0, 1, 2, 3 and 4. The spell builds only 4 "
         "and the roof collapses. Fix one thing."),
        entry="sloupy",
        starter=code("""
            def sloupy(delka):
                pocet = 0
                for metr in range(delka):
                    pocet += 1
                return pocet
        """),
        solution=code("""
            def sloupy(delka):
                pocet = 0
                for metr in range(delka + 1):
                    pocet += 1
                return pocet
        """),
        tests=[show([4], 5), show([10], 11), hide([0], 1, "jen vchod"), hide([1], 2)],
        hints=[("Kolik čísel dá range(4)? Vypiš je.", "How many numbers does range(4) give? List them."),
               ("Konec štoly potřebuje podpěru také.", "The end of the shaft needs a prop too.")],
        similar=soucet)

    py.fix("r3_q04", "shepherd", ("Oprav: stádo, které nedojde", "Fix: the flock that never arrives"),
        ("Pastevkyně počítá, kolik kroků po 3 sázích potřebuje stádo do údolí. Kouzlo ale počítá donekonečna, "
         "takže ho hra zastaví. Co v cyklu chybí?",
         "The shepherd counts how many 3-fathom steps the flock needs to reach the valley. The spell counts forever "
         "and the game stops it. What is missing from the loop?"),
        entry="sestup",
        starter=code("""
            def sestup(vyska):
                kroky = 0
                while vyska > 0:
                    kroky += 1
                return kroky
        """),
        solution=code("""
            def sestup(vyska):
                kroky = 0
                while vyska > 0:
                    vyska -= 3
                    kroky += 1
                return kroky
        """),
        tests=[show([9], 3), show([10], 4), hide([0], 0, "už jsme dole"), hide([1], 1), hide([30], 10)],
        hints=[("Co se v cyklu mění, aby podmínka jednou přestala platit?", "What changes in the loop so the condition eventually fails?"),
               ("Každým krokem musí výška klesnout.", "Each step has to lower the height.")],
        similar=odpocet)

    py.write("r3_q05", "shepherd", ("Napiš: kolik zim?", "Write: how many winters?"),
        ("Stádo se každou zimu zdvojnásobí. Spočítej, za kolik zim bude mít pastevkyně aspoň 100 ovcí. "
         "Kolikrát to bude, dopředu nevíš, proto se hodí while. Na začátku je aspoň jedna ovce.",
         "The flock doubles every winter. Count how many winters until the shepherd has at least 100 sheep. "
         "You do not know the number in advance, so while fits. There is at least one sheep at the start."),
        entry="zimy",
        starter=code("""
            def zimy(ovce):
                pocet_zim = 0
                return pocet_zim
        """),
        solution=code("""
            def zimy(ovce):
                pocet_zim = 0
                while ovce < 100:
                    ovce *= 2
                    pocet_zim += 1
                return pocet_zim
        """),
        tests=[show([10], 4), show([60], 1), hide([100], 0, "stádo je už velké"), hide([99], 1), hide([1], 7, "jediná ovce")],
        hints=[("Dokud je ovcí málo, přijde další zima.", "While there are too few sheep, another winter comes."),
               ("V každém kole uprav dvě věci: počet ovcí a počet zim.", "Each round change two things: the number of sheep and the number of winters.")],
        scene=("Stádo o {0} ovcích doroste za tolik zim: {result}.", "A flock of {0} sheep grows enough after this many winters: {result}.",
               "Pastevkyně čeká {result} zim a ovcí je pořád málo.", "The shepherd waits {result} winters and there are still too few sheep."),
        similar=odpocet)

    py.parsons("r3_q06", "builder", ("Seřaď: most přes rokli", "Order: the bridge over the ravine"),
        ("Stavitel klade prkna délky 1, 2, 3 a dál. Most nesmí být delší než limit, takže další prkno přidá jen, "
         "když se vejde. Vrať délku mostu. Dva řádky jsou navíc.",
         "The builder lays planks of length 1, 2, 3 and so on. The bridge may not be longer than the limit, so the next plank "
         "goes on only if it fits. Return the length of the bridge. Two lines are extra."),
        entry="most",
        lines=["def most(limit):", "    delka = 0", "    prkno = 1", "    while delka + prkno <= limit:",
               "        delka += prkno", "        prkno += 1", "    return delka"],
        distractors=["    while delka <= limit:", "        prkno += delka"],
        tests=[show([20], 15), show([6], 6), hide([0], 0, "žádná rokle"), hide([1], 1), hide([100], 91)],
        hints=[("Před přidáním prkna zkontroluj, zda se vejde, ne až po něm.", "Check that the plank fits before adding it, not after."),
               ("Po přidání se prkno o jedna prodlouží.", "After adding it the next plank is one longer.")],
        similar=odpocet)

    py.modify("r3_q07", "builder", ("Uprav: prasklá prkna", "Change: cracked planks"),
        ("Každé třetí prkno je prasklé. Uprav kouzlo, ať je přeskočí pomocí continue a počítá jen pevná. "
         "continue přeskočí zbytek tohoto kola a jde na další.",
         "Every third plank is cracked. Change the spell so it skips them with continue and counts only the sound ones. "
         "continue skips the rest of this round and moves to the next."),
        entry="pevna",
        starter=code("""
            def pevna(prkna):
                dobrych = 0
                for i in range(1, prkna + 1):
                    dobrych += 1
                return dobrych
        """),
        solution=code("""
            def pevna(prkna):
                dobrych = 0
                for i in range(1, prkna + 1):
                    if i % 3 == 0:
                        continue
                    dobrych += 1
                return dobrych
        """),
        tests=[show([9], 6), show([4], 3), hide([0], 0, "žádná prkna"), hide([3], 2), hide([2], 2)],
        hints=[("Které číslo prkna je třetí, šesté, deváté? Pozná se podle zbytku.", "Which plank numbers are third, sixth, ninth? The remainder tells."),
               ("continue patří do podmínky před přičtení.", "continue goes inside a condition before the counting.")],
        uses=[rule(r"\bcontinue\b", "Prasklá prkna přeskoč pomocí continue.", "Skip the cracked planks with continue.")],
        similar=soucet)

    py.predict("r3_q08", "pass_guard", ("Předpověz: hlídky na věžích", "Predict: the tower watch"),
        ("Na každé ze 3 věží stojí 2 stráže. Vnitřní cyklus se zopakuje celý pro každou věž. Co kouzlo vypíše?",
         "Each of the 3 towers has 2 guards. The inner loop runs completely for every tower. What does the spell print?"),
        code("""
            hlidky = 0

            for vez in range(3):
                for straz in range(2):
                    hlidky += 1
                print(hlidky)
        """), "2\n4\n6",
        hints=[("print stojí ve vnějším cyklu, ne ve vnitřním.", "The print sits in the outer loop, not the inner one."),
               ("Za jedno kolo vnějšího cyklu přibudou dva strážní.", "One round of the outer loop adds two guards.")],
        similar=mriz)

    py.program("r3_q09", "pass_guard", ("Napiš program: kamenné schody", "Write a program: the stone stairs"),
        ("Strážce staví schody do průsmyku: první řada má 1 kámen, druhá 2 a každá další o jeden víc. Tentokrát píšeš "
         "celý program, ne funkci. Počet řad přečte input() jako text a int() z něj udělá číslo, to už v kódu je. Počítej "
         "kameny po jednom dvěma vnořenými cykly a po každé hotové řadě vypiš přes print, kolik kamenů je zatím na schodech.",
         "The guard builds stairs into the pass: the first row has 1 stone, the second 2 and each next one stone more. This time "
         "you write a whole program, not a function. input() reads the number of rows as text and int() turns it into a number, "
         "that part is already there. Count the stones one by one with two nested loops and after every finished row use print to "
         "show how many stones the stairs have so far."),
        starter=code("""
            rady = int(input())
            kameny = 0
        """),
        solution=code("""
            rady = int(input())
            kameny = 0
            for rada in range(1, rady + 1):
                for kamen in range(rada):
                    kameny += 1
                print(kameny)
        """),
        tests=[io("3\n", "1\n3\n6\n"), io("1\n", "1\n"), io("5\n", "1\n3\n6\n10\n15\n", False), io("2\n", "1\n3\n", False)],
        hints=[("Vnější cyklus prochází řady od 1 do počtu řad, vnitřní běží tolikrát, kolik je číslo řady.", "The outer loop walks the rows from 1 to their count, the inner one runs as many times as the row number."),
               ("print patří do vnějšího cyklu, ale za vnitřní: odsaď ho stejně jako vnitřní for.", "print belongs in the outer loop but after the inner one: indent it like the inner for.")],
        uses=[rule(r"(?s)\bfor\b.*\bfor\b", "Spočítej kameny dvěma vnořenými cykly.", "Count the stones with two nested loops.")],
        similar=mriz)

    py.fix("r3_q10", "pass_guard", ("Oprav: mapa průsmyku", "Fix: the map of the pass"),
        ("Strážce kreslí mapu z políček: řádky krát sloupce. Kouzlo ale počítá nesmysly, když se čísla liší. "
         "Ve vnitřním cyklu je překlep, najdi ho.",
         "The guard draws a map of cells: rows times columns. The spell gives nonsense when the two numbers differ. "
         "There is a typo in the inner loop, find it."),
        entry="policka",
        starter=code("""
            def policka(radky, sloupce):
                pocet = 0
                for r in range(radky):
                    for s in range(radky):
                        pocet += 1
                return pocet
        """),
        solution=code("""
            def policka(radky, sloupce):
                pocet = 0
                for r in range(radky):
                    for s in range(sloupce):
                        pocet += 1
                return pocet
        """),
        tests=[show([2, 3], 6), show([3, 1], 3), hide([0, 5], 0, "žádný řádek"), hide([4, 4], 16), hide([1, 7], 7)],
        hints=[("Porovnej oba cykly. Vnitřní má procházet sloupce.", "Compare the two loops. The inner one should walk the columns."),
               ("Zkus to pro 2 řádky a 3 sloupce po kolech.", "Trace it for 2 rows and 3 columns round by round.")],
        similar=mriz)

    py.predict("r3_q11", "pass_guard", ("Předpověz: branka, která se otevře jednou", "Predict: the gate that opens once"),
        ("while True běží, dokud uvnitř nezavoláš break. Proto se tělo vždy provede aspoň jednou, i když "
         "má proměnná pokusy hned na začátku víc než pět. Co kouzlo vypíše?",
         "while True runs until a break inside it. So the body always runs at least once, even when the variable "
         "pokusy is above five from the start. What does the spell print?"),
        code("""
            pokusy = 10

            while True:
                pokusy += 1
                print("zkousim")
                if pokusy > 5:
                    break

            print(pokusy)
        """), "zkousim\n11",
        hints=[("Nejdřív se provede tělo, podmínka s break přijde až po něm.", "The body runs first, the check with break comes after."),
               ("Podmínka platí hned v prvním kole.", "The condition holds in the very first round.")],
        similar=odpocet)

    py.hack("r3_q12", "sage", ("Cvičný hack: lavinka", "Practice hack: the little avalanche"),
        ("Mudrc na tebe pustí lavinku, každé kolo cyklu přidá 5 poškození. Uprav jen hlavičku cyklu na řádku "
         "[EDIT], ať neproběhne ani jednou. Tak se zastavuje Lavinový Golem.",
         "The sage sends an avalanche, each round of the loop adds 5 damage. Change only the loop header on the "
         "[EDIT] line so it never runs. That is how the Avalanche Golem is stopped."),
        "lavinka",
        code("""
            def lavinka(t, ucitel):
                damage = 0
                for i in range(4):   # [EDIT]
                    damage += 5
                return {"hit": True, "damage": damage, "element": Element.EARTH, "target": t}
        """),
        code("""
            def lavinka(t, ucitel):
                damage = 0
                for i in range(0):   # [EDIT]
                    damage += 5
                return {"hit": True, "damage": damage, "element": Element.EARTH, "target": t}
        """),
        hints=[("Cyklus s prázdným range neudělá žádné kolo.", "A loop over an empty range makes no rounds."),
               ("Které číslo v range způsobí, že není co projít?", "Which number in range leaves nothing to walk through?")])

    py.write("r3_grand_ritual", "pass_guard", ("Velký rituál: kruhy z run", "Grand ritual: circles of runes"),
        ("Vedlejší úkol. V prvním kruhu je daný počet run, v každém dalším o jednu víc. Spočítej runy ve všech "
         "kruzích. Odměnou se odemknou Velké rituály, kouzla se dvěma vnořenými cykly.",
         "A side quest. The first circle holds a given number of runes and each following circle one more. Count the runes "
         "in all circles. The reward unlocks Grand Rituals, spells with two nested loops."),
        entry="runy",
        starter=code("""
            def runy(kruhy, runy_v_kruhu):
                pocet = 0
                return pocet
        """),
        solution=code("""
            def runy(kruhy, runy_v_kruhu):
                pocet = 0
                for kruh in range(kruhy):
                    for runa in range(runy_v_kruhu + kruh):
                        pocet += 1
                return pocet
        """),
        tests=[show([3, 4], 15), show([1, 6], 6), hide([0, 5], 0, "žádný kruh"), hide([4, 0], 6, "první kruh je prázdný"), hide([5, 2], 20)],
        hints=[("Vnější cyklus prochází kruhy a začíná číslem 0.", "The outer loop walks the circles and starts at 0."),
               ("Počet run v kruhu závisí na tom, o kolikátý kruh jde.", "The number of runes in a circle depends on which circle it is.")],
        uses=[rule(r"(?s)\bfor\b.*\bfor\b", "Rituál potřebuje dva vnořené cykly.", "The ritual needs two nested loops.")],
        scene=("Kolem stojí {0} kruhů a celkem svítí {result} run.", "{0} circles stand around and {result} runes shine in all.",
               "Rituál spočítá {result} run a kruhy zhasnou.", "The ritual counts {result} runes and the circles go dark."),
        similar=mriz)

    py.concepts({
        "r3_d1": ["loops", "py_while"], "r3_q01": ["loops"], "r3_q02": ["loops"], "r3_q03": ["loops"],
        "r3_q04": ["py_while"], "r3_q05": ["py_while"], "r3_q06": ["py_while"], "r3_q07": ["loops"],
        "r3_q08": ["loops"], "r3_q09": ["loops"], "r3_q10": ["loops"], "r3_q11": ["py_while"],
        "r3_q12": ["loops"], "r3_grand_ritual": ["loops"],
    })

    # ---- malé úlohy polních úkolů
    py.field(3, ("Sečti čísla od 1 do n, poslední nesmí chybět.", "Add the numbers from 1 to n, the last one must not be missing."),
        entry="soucet_do",
        starter="def soucet_do(n):\n    s = 0\n    for i in range(1, n):\n        s += i\n    return s\n",
        solution="def soucet_do(n):\n    s = 0\n    for i in range(1, n + 1):\n        s += i\n    return s\n",
        tests=[show([4], 10), show([1], 1), hide([0], 0)])
    py.field(3, ("Spočítej sudá čísla od 1 do n.", "Count the even numbers from 1 to n."),
        entry="pocet_sudych",
        starter="def pocet_sudych(n):\n    pocet = 0\n    for i in range(1, n + 1):\n        if i % 2 == 1:\n            pocet += 1\n    return pocet\n",
        solution="def pocet_sudych(n):\n    pocet = 0\n    for i in range(1, n + 1):\n        if i % 2 == 0:\n            pocet += 1\n    return pocet\n",
        tests=[show([5], 2), show([8], 4), hide([1], 0)])
    py.field(3, ("Spočítej, kolikrát se dá od n odečíst 4, než zbude méně.", "Count how many times 4 can be taken from n before less remains."),
        entry="davky",
        starter="def davky(n):\n    pocet = 0\n    while n > 4:\n        n -= 4\n        pocet += 1\n    return pocet\n",
        solution="def davky(n):\n    pocet = 0\n    while n >= 4:\n        n -= 4\n        pocet += 1\n    return pocet\n",
        tests=[show([10], 2), show([12], 3), hide([3], 0), hide([4], 1)])
    py.field(3, ("Cyklus nesmí běžet donekonečna.", "The loop must not run forever."),
        entry="pulky",
        starter="def pulky(n):\n    pocet = 0\n    while n > 1:\n        pocet += 1\n    return pocet\n",
        solution="def pulky(n):\n    pocet = 0\n    while n > 1:\n        n //= 2\n        pocet += 1\n    return pocet\n",
        tests=[show([8], 3), show([5], 2), hide([1], 0)])
    py.field(3, ("Doplň: násobení sčítáním, a-krát b.", "Fill in: multiplication by adding, a times b."),
        entry="nasob",
        starter="def nasob(a, b):\n    vysledek = 0\n    for i in range(a):\n        vysledek ____ b\n    return vysledek\n",
        solution="def nasob(a, b):\n    vysledek = 0\n    for i in range(a):\n        vysledek += b\n    return vysledek\n",
        tests=[show([3, 4], 12), show([5, 2], 10), hide([0, 9], 0)])
    py.field(3, ("Faktoriál je součin 1 krát 2 až n.", "A factorial is the product of 1 times 2 up to n."),
        entry="soucin",
        starter="def soucin(n):\n    vysledek = 0\n    for i in range(1, n + 1):\n        vysledek *= i\n    return vysledek\n",
        solution="def soucin(n):\n    vysledek = 1\n    for i in range(1, n + 1):\n        vysledek *= i\n    return vysledek\n",
        tests=[show([4], 24), show([1], 1), hide([0], 1)])
    py.field(3, ("Odpočet má jít od n dolů po jedné a sečíst čísla.", "The countdown should go from n down by one and add the numbers."),
        entry="odpocet",
        starter="def odpocet(n):\n    s = 0\n    for i in range(n, 0):\n        s += i\n    return s\n",
        solution="def odpocet(n):\n    s = 0\n    for i in range(n, 0, -1):\n        s += i\n    return s\n",
        tests=[show([4], 10), show([2], 3), hide([0], 0)])
    py.field(3, ("Najdi první násobek pěti větší než n a ukonči hledání.", "Find the first multiple of five above n and stop searching."),
        entry="dalsi_patka",
        starter="def dalsi_patka(n):\n    nalez = 0\n    for i in range(n + 1, n + 6):\n        if i % 5 == 0:\n            nalez = i\n            continue\n    return nalez + n\n",
        solution="def dalsi_patka(n):\n    nalez = 0\n    for i in range(n + 1, n + 6):\n        if i % 5 == 0:\n            nalez = i\n            break\n    return nalez\n",
        tests=[show([3], 5), show([10], 15), hide([0], 5)])
    py.field(3, ("Přeskoč číslo, které chybí, a sečti ostatní od 1 do n.", "Skip the missing number and add the others from 1 to n."),
        entry="soucet_bez",
        starter="def soucet_bez(n, chybi):\n    s = 0\n    for i in range(1, n + 1):\n        if i == chybi:\n            break\n        s += i\n    return s\n",
        solution="def soucet_bez(n, chybi):\n    s = 0\n    for i in range(1, n + 1):\n        if i == chybi:\n            continue\n        s += i\n    return s\n",
        tests=[show([5, 2], 13), show([4, 4], 6), hide([3, 9], 6)])
    py.field(3, ("Vnitřní cyklus má brát sloupce, ne řádky.", "The inner loop should take columns, not rows."),
        entry="pocet_poli",
        starter="def pocet_poli(a, b):\n    n = 0\n    for r in range(a):\n        for s in range(a):\n            n += 1\n    return n\n",
        solution="def pocet_poli(a, b):\n    n = 0\n    for r in range(a):\n        for s in range(b):\n            n += 1\n    return n\n",
        tests=[show([2, 5], 10), show([3, 2], 6), hide([4, 0], 0)])
