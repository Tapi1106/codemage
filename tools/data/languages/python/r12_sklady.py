"""Python, oblast 12: Sklady Algoritmů. Množiny, Counter, deque, heapq, prefixové součty, půlení a cena postupu."""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.concepts({
        "r12_q01": ["py_complexity", "py_dicts"],
        "r12_q02": ["py_collections", "py_sorting"],
        "r12_q03": ["py_collections", "py_classes"],
        "r12_q04": ["py_algorithms", "py_complexity"],
        "r12_q05": ["py_algorithms", "py_complexity"],
        "r12_boss": ["py_collections", "py_input", "py_complexity"],
    })

    py.write("r12_q01", "clerk", ("Napiš: různé zboží", "Write: distinct goods"),
        ("Písař dostal seznam 200 000 kódů zboží. Ptá se, kolik je v něm různých kódů a které se opakují. Vrať slovník s klíči ruznych (počet různých kódů) a opakovane (kódy, které přišly víckrát, každý jednou, v pořadí svého druhého příchodu). Otázka „už jsem ho viděl?“ nesmí pokaždé procházet celý seznam, jinak bys pro 200 000 kódů udělal miliardy kroků. Jeden ze skrytých testů má seznam tak dlouhý, že pomalé řešení nestihne doběhnout.",
         "The clerk received a list of 200,000 goods codes. He asks how many distinct codes it holds and which ones repeat. Return a dictionary with the keys ruznych (the number of distinct codes) and opakovane (codes that arrived more than once, each listed once, in the order of their second arrival). The question “have I seen it?” must not walk the whole list every time, or 200,000 codes would cost you billions of steps. One of the hidden tests has a list so long that a slow solution will not finish."),
        entry="prehled",
        starter=code("""
            def prehled(kody):
                pass
        """),
        solution=code("""
            def prehled(kody):
                videne = set()
                hlasene = set()
                opakovane = []
                for kod in kody:
                    if kod in videne and kod not in hlasene:
                        hlasene.add(kod)
                        opakovane.append(kod)
                    videne.add(kod)
                return {"ruznych": len(videne), "opakovane": opakovane}
        """),
        tests=[show([[3, 1, 3, 7, 1]], {"ruznych": 3, "opakovane": [3, 1]}),
               show([[5, 8, 8, 5, 8]], {"ruznych": 2, "opakovane": [8, 5]}),
               hide([[]], {"ruznych": 0, "opakovane": []}, "prázdný seznam"),
               hide([[42]], {"ruznych": 1, "opakovane": []}, "jediný kód"),
               hide([[0, 0, 0, 0]], {"ruznych": 1, "opakovane": [0]}, "pořád stejný kód"),
               hide([list(range(300)) + [299, 0]], {"ruznych": 300, "opakovane": [299, 0]}, "dlouhý seznam"),
               hide([list(range(1000)) * 2], {"ruznych": 1000, "opakovane": list(range(1000))}, "velký sklad, pomalé řešení nestačí")],
        max_steps=40000,
        hints=[("Kterou kolekci se zeptáš „je to v tobě?“ stejně rychle, ať má tři prvky, nebo sto tisíc?", "Which collection answers “is this in you?” equally fast with three items or a hundred thousand?"),
               ("Prázdnou množinu založí set() a přidává do ní add. Množina si nepamatuje pořadí. Opakované kódy proto ukládej do seznamu, a zvlášť si pamatuj, které už v něm jsou.", "set() makes an empty set and add puts items in. A set does not remember order. Store repeated codes in a list and separately remember which ones are already there.")],
        similar=vzor(("Hosté u brány", "Guests at the gate"), """
            def novi_hoste(prichody):
                znami = set()
                novi = []
                for jmeno in prichody:
                    if jmeno not in znami:
                        znami.add(jmeno)
                        novi.append(jmeno)
                return novi

            print(novi_hoste(["Eva", "Ota", "Eva"]))
            """, ("Množina odpovídá na otázku, zda jméno zná, v průměru jedním krokem. Seznam vedle ní drží pořadí. Celý průchod je tak O(n), s hledáním v seznamu by byl O(n²).",
                  "The set answers whether it knows a name in one step on average. The list next to it keeps the order. The whole pass is O(n); searching a list instead would make it O(n²).")))

    py.write("r12_q02", "clerk", ("Napiš: nejžádanější zboží", "Write: the most wanted goods"),
        ("Písař má záznamy výdeje, pro každý vydaný kus jeden název. Vrať názvy nejčastějšího zboží, nejvýš tolik, kolik říká druhý parametr. Častější zboží je dřív, při stejném počtu rozhoduje abeceda.",
         "The clerk has the issue log, one name per issued piece. Return the names of the most frequent goods, at most as many as the second parameter says. More frequent goods come first, ties go alphabetically."),
        entry="nejzadanejsi",
        starter=code("""
            def nejzadanejsi(zaznamy, kolik):
                pass
        """),
        solution=code("""
            from collections import Counter


            def nejzadanejsi(zaznamy, kolik):
                pocty = Counter(zaznamy)
                poradi = sorted(pocty, key=lambda nazev: (-pocty[nazev], nazev))
                return poradi[:kolik]
        """),
        tests=[show([["lano", "sul", "sul", "vosk"], 1], ["sul"]),
               show([["med", "sul", "med", "sul", "len"], 2], ["med", "sul"]),
               hide([["vosk", "len", "sul"], 3], ["len", "sul", "vosk"], "samé shody"),
               hide([["sul"], 5], ["sul"], "míň zboží, než se ptáme"),
               hide([[], 2], [], "prázdné záznamy"),
               hide([["b", "a", "b", "a", "c", "c", "c"], 2], ["c", "a"], "shoda na posledním místě")],
        hints=[("most_common při shodě nechá pořadí příchodu. Písař ale chce abecedu.", "most_common keeps arrival order on ties. The clerk wants the alphabet."),
               ("Klíčem řazení může být n-tice. Jak v ní otočíš jen počet, a název necháš vzestupně?", "The sort key can be a tuple. How do you flip only the count and keep the name ascending?")],
        similar=vzor(("Hlasy pro barvu brány", "Votes for the gate colour"), """
            from collections import Counter

            hlasy = Counter(["modrá", "rudá", "modrá"])
            print(hlasy["modrá"], hlasy["zelená"])
            print(sorted(hlasy.items(), key=lambda dvojice: -dvojice[1]))
            """, ("Counter je slovník počtů, který se naplní sám. Neznámý klíč má počet 0 a chyba nenastane.",
                  "Counter is a dictionary of counts that fills itself. An unknown key has the count 0 and no error occurs.")))

    py.modify("r12_q03", "dispatcher", ("Uprav: fronta u výdejny", "Modify: the counter queue"),
        ("Výdejna funguje, ale list.pop(0) po každém odchodu posune všechna ostatní jména o místo. U sta tisíc čekajících se to zasekne. Přepiš třídu Vydejna na deque a přidej dvě věci, které výdejčí potřebuje: pokyn [\"prednost\", jméno] postaví člověka na začátek fronty a [\"odchod\", jméno] ho z fronty vyřadí, ať stojí kdekoli. Kdo ve frontě není, toho odchod přeskoč. Funkce smena vrací dvojici: obsloužení v pořadí a kdo zbyl.",
         "The counter works, but after every departure list.pop(0) shifts all other names by one place. With a hundred thousand people waiting it chokes. Rewrite the class Vydejna to use deque and add two things the dispatcher needs: the instruction [\"prednost\", name] puts a person at the front of the queue and [\"odchod\", name] removes them wherever they stand. Skip odchod for someone who is not in the queue. The function smena returns a pair: those served in order and those left."),
        entry="smena",
        starter=code("""
            class Vydejna:
                def __init__(self):
                    self.fronta = []

                def prijde(self, jmeno):
                    self.fronta.append(jmeno)

                def obsluz(self):
                    if not self.fronta:
                        return None
                    return self.fronta.pop(0)


            def smena(pokyny):
                vydejna = Vydejna()
                obslouzeni = []
                for druh, jmeno in pokyny:
                    if druh == "prijde":
                        vydejna.prijde(jmeno)
                    elif druh == "dalsi":
                        kdo = vydejna.obsluz()
                        if kdo is not None:
                            obslouzeni.append(kdo)
                return obslouzeni, list(vydejna.fronta)
        """),
        solution=code("""
            from collections import deque


            class Vydejna:
                def __init__(self):
                    self.fronta = deque()

                def prijde(self, jmeno):
                    self.fronta.append(jmeno)

                def prednost(self, jmeno):
                    self.fronta.appendleft(jmeno)

                def odchod(self, jmeno):
                    if jmeno in self.fronta:
                        self.fronta.remove(jmeno)

                def obsluz(self):
                    if not self.fronta:
                        return None
                    return self.fronta.popleft()


            def smena(pokyny):
                vydejna = Vydejna()
                obslouzeni = []
                for druh, jmeno in pokyny:
                    if druh == "prijde":
                        vydejna.prijde(jmeno)
                    elif druh == "prednost":
                        vydejna.prednost(jmeno)
                    elif druh == "odchod":
                        vydejna.odchod(jmeno)
                    elif druh == "dalsi":
                        kdo = vydejna.obsluz()
                        if kdo is not None:
                            obslouzeni.append(kdo)
                return obslouzeni, list(vydejna.fronta)
        """),
        tests=[show([[["prijde", "Eva"], ["prijde", "Ota"], ["dalsi", ""]]], [["Eva"], ["Ota"]]),
               show([[["prijde", "Eva"], ["prednost", "Bo"], ["dalsi", ""], ["dalsi", ""]]], [["Bo", "Eva"], []]),
               hide([[["prijde", "Eva"], ["prijde", "Ota"], ["prijde", "Jan"], ["odchod", "Ota"], ["dalsi", ""]]], [["Eva"], ["Jan"]], "odchod zprostředka"),
               hide([[["dalsi", ""], ["odchod", "Iva"], ["prijde", "Iva"]]], [[], ["Iva"]], "prázdná fronta"),
               hide([[["prednost", "A"], ["prednost", "B"], ["prijde", "C"]]], [[], ["B", "A", "C"]], "dva s předností"),
               hide([[]], [[], []], "žádný pokyn")],
        uses=[rule(r"\bdeque\s*\(", "Frontu drž v deque.", "Keep the queue in a deque.")],
        avoid=[rule(r"\.pop\s*\(\s*0\s*\)", "pop(0) posouvá celý seznam. Použij operaci fronty.", "pop(0) shifts the whole list. Use the queue operation.")],
        hints=[("deque má pro každý konec vlastní dvojici metod. Který konec je u okénka?", "deque has a separate pair of methods for each end. Which end is at the counter?"),
               ("append a pop pracují vpravo, appendleft a popleft vlevo. Kohokoli zprostředka vyřadí remove(jméno), ale skončí chybou, když tam není. Napřed se zeptej přes in.", "append and pop work on the right, appendleft and popleft on the left. remove(name) takes anyone out of the middle but ends with an error when the name is missing. Ask with in first.")],
        similar=vzor(("Vagony na koleji", "Wagons on the track"), """
            from collections import deque

            kolej = deque(["uhlí", "dřevo"])
            kolej.append("sůl")
            kolej.appendleft("lokomotiva")
            print(kolej.popleft(), kolej.pop(), list(kolej))
            """, ("append a pop pracují vpravo, appendleft a popleft vlevo. Oba konce jsou stejně rychlé.",
                  "append and pop work on the right, appendleft and popleft on the left. Both ends are equally fast.")))

    py.fix("r12_q04", "accountant", ("Oprav: účetní knihy", "Fix: the ledgers"),
        ("Účetní odpovídá na dotazy [l, r]: jaký je součet dnů l až r včetně obou? Se 100 000 dotazy nechce pokaždé sčítat znovu, a tak si jednou připravila průběžné stavy a odpovídá jedním odečtením. Některé odpovědi jsou ale špatně. Oprav je a jediný odečet na dotaz zachovej.",
         "The accountant answers queries [l, r]: what is the sum of days l to r, both included? With 100,000 queries she does not want to add everything again, so she prepared running balances once and answers with a single subtraction. Some answers are wrong though. Fix them and keep the single subtraction per query."),
        entry="soucty",
        starter=code("""
            from itertools import accumulate


            def soucty(kniha, dotazy):
                stavy = list(accumulate(kniha))
                return [stavy[r] - stavy[l] for l, r in dotazy]
        """),
        solution=code("""
            from itertools import accumulate


            def soucty(kniha, dotazy):
                stavy = list(accumulate(kniha, initial=0))
                return [stavy[r + 1] - stavy[l] for l, r in dotazy]
        """),
        tests=[show([[3, 1, 4, 1, 5], [[0, 4], [1, 2]]], [14, 5]), show([[7, 2], [[0, 0], [1, 1]]], [7, 2]),
               hide([[4, -9, 5], [[0, 1], [0, 2], [2, 2]]], [-5, 0, 5], "záporné částky"),
               hide([[6], []], [], "žádný dotaz"), hide([[2] * 200, [[0, 199]] * 50], [400] * 50, "mnoho dotazů")],
        avoid=[rule(r"\bsum\s*\(", "Úsek znovu nesčítej, odečti dva připravené stavy.", "Do not add the range again, subtract two prepared balances.")],
        hints=[("Dotaz [0, 0] má vrátit první den. Co od něj program odečte?", "The query [0, 0] should return the first day. What does the program subtract from it?"),
               ("Potřebuješ i stav před prvním dnem. Stavů pak bude o jeden víc než dnů a indexy se posunou.", "You also need the balance before the first day. There will be one more balance than days and the indexes shift.")],
        similar=vzor(("Nachozené míle", "Miles walked"), """
            from itertools import accumulate

            mile = [5, 3, 8]
            print(list(accumulate(mile)))
            print(list(accumulate(mile, initial=0)))
            """, ("accumulate vydává průběžné součty: 5, 8, 16. S initial=0 je před nimi ještě stav na začátku cesty.",
                  "accumulate yields running totals: 5, 8, 16. With initial=0 the balance at the start of the journey comes first.")))

    py.parsons("r12_q05", "accountant", ("Seřaď: kolik si můžu dovolit", "Order: how much can I afford"),
        ("Zákazníci se ptají: „Kolik zboží stojí nejvýš tolik?“ Ceník je seřazený od nejlevnějšího, takže stačí půlit: podle prostřední ceny zahodíš vždy polovinu zbytku. Milion cen tak vyřídíš dvaceti pohledy. Seřaď řádky, aby funkce vrátila počet cen, které nepřesahují limit. Dva řádky jsou navíc.",
         "Customers ask: “How many goods cost at most this much?” The price list is sorted from the cheapest, so halving is enough: the middle price always lets you discard half of the rest. A million prices take twenty looks. Order the lines so the function returns how many prices do not exceed the limit. Two lines are extra."),
        entry="dovolim_si",
        lines=["def dovolim_si(ceny, limit):", "    od = 0", "    do = len(ceny)", "    while od < do:", "        stred = (od + do) // 2",
               "        if ceny[stred] <= limit:", "            od = stred + 1", "        else:", "            do = stred", "    return od"],
        distractors=["            od = stred", "    do = len(ceny) - 1"],
        tests=[show([[2, 5, 5, 9], 5], 3), show([[2, 5, 5, 9], 1], 0), hide([[2, 5, 5, 9], 100], 4, "stačí na všechno"),
               hide([[], 10], 0, "prázdný ceník"), hide([[7], 7], 1, "jediná cena"), hide([list(range(0, 400, 2)), 199], 100, "dlouhý ceník")],
        hints=[("Meze od a do svírají místo, kde končí dostupné ceny. Na začátku svírají celý ceník.", "The bounds od and do enclose the place where affordable prices end. At first they enclose the whole list."),
               ("Cyklus musí úsek pokaždé zkrátit. Který z podobných řádků by u jediné ceny nic nezkrátil?", "The loop must shorten the range every time. Which of the similar lines would shorten nothing with a single price?")],
        similar=vzor(("Hádání čísla", "Guessing a number"), """
            tajne = 37
            od, do, pokusy = 1, 100, 0
            while od < do:
                stred = (od + do) // 2
                pokusy += 1
                if tajne <= stred:
                    do = stred
                else:
                    od = stred + 1
            print(od, pokusy)
            """, ("Každý pokus zmenší sto možností na polovinu, a proto jich stačí nejvýš sedm. Takový postup má cenu O(log n).",
                  "Each guess halves the hundred options, so at most seven are needed. Such a method costs O(log n).")))

    py.program("r12_boss", "quartermaster", ("Zkouška: ceník skladů", "Trial: the warehouse price list"),
        ("Mira chce rychlý ceník. První řádek vstupu je počet položek n, pak jde n řádků „název cena“. Stejný název podruhé znamená novou cenu. Všechny další řádky do konce vstupu jsou dotazy, na každém jeden název. Vypiš „Celkem X, nenalezeno Y“: součet cen nalezených dotazů a počet nenalezených. Pak vypiš tři nejdražší položky ceníku, každou na řádek jako „název cena“, při stejné ceně podle abecedy. Když je položek míň, vypiš všechny. Program navrhni tak, aby zvládl 100 000 položek i dotazů: každý dotaz vyřiď bez procházení ceníku a kvůli třem položkám neřaď celý ceník. Skrytý test má velký ceník a hlídá počet kroků.",
         "Mira wants a fast price list. The first input line is the number of items n, followed by n lines “name price”. The same name again means a new price. All further lines until the end of the input are queries, one name each. Print “Celkem X, nenalezeno Y”: the sum of prices of the queries found and the number not found. Then print the three most expensive items, one per line as “name price”, ties alphabetically. If there are fewer items, print them all. Design the program to handle 100,000 items and queries: answer each query without walking the price list, and do not sort the whole list for the sake of three items. A hidden test has a large price list and limits the number of steps."),
        starter=code("""
            def main():
                pass


            if __name__ == "__main__":
                main()
        """),
        solution=code("""
            import heapq


            def nacti_cenik():
                cenik = {}
                for _ in range(int(input())):
                    nazev, cena = input().split()
                    cenik[nazev] = int(cena)
                return cenik


            def nacti_dotazy():
                dotazy = []
                while True:
                    try:
                        dotazy.append(input())
                    except EOFError:
                        return dotazy


            def nejdrazsi(cenik, kolik):
                return heapq.nsmallest(kolik, cenik.items(), key=lambda polozka: (-polozka[1], polozka[0]))


            def main():
                cenik = nacti_cenik()
                dotazy = nacti_dotazy()
                ceny = [cenik[nazev] for nazev in dotazy if nazev in cenik]
                print(f"Celkem {sum(ceny)}, nenalezeno {len(dotazy) - len(ceny)}")
                for nazev, cena in nejdrazsi(cenik, 3):
                    print(nazev, cena)


            if __name__ == "__main__":
                main()
        """),
        tests=[io("4\nsul 5\nmed 12\nlen 7\nvosk 9\nsul\nmed\ntyky\n", "Celkem 17, nenalezeno 1\nmed 12\nvosk 9\nlen 7\n"),
               io("2\nsul 5\nsul 8\nsul\nsul\n", "Celkem 16, nenalezeno 0\nsul 8\n"),
               io("0\nsul\n", "Celkem 0, nenalezeno 1\n", False),
               io("4\nd 3\nc 3\nb 3\na 3\n", "Celkem 0, nenalezeno 0\na 3\nb 3\nc 3\n", False),
               io("3\nzdarma 0\nlano 2\nkov 30\nzdarma\nkov\n", "Celkem 30, nenalezeno 0\nkov 30\nlano 2\nzdarma 0\n", False),
               io("60\n" + "".join("z%d %d\n" % (i, i) for i in range(60)) + "z7\n" * 40, "Celkem 280, nenalezeno 0\nz59 59\nz58 58\nz57 57\n", False),
               io("1500\n" + "".join("z%d %d\n" % (i, i) for i in range(1500)) + "".join("z%d\n" % i for i in range(1499, -1, -1)), "Celkem 1124250, nenalezeno 0\nz1499 1499\nz1498 1498\nz1497 1497\n", False)],
        max_steps=60000,
        hints=[("Rozděl program na načtení ceníku, načtení dotazů a výběr nejdražších. Která kolekce najde cenu podle názvu hned?", "Split the program into reading the list, reading queries and picking the most expensive. Which collection finds a price by name at once?"),
               ("Postup: 1. Načti n řádků do slovníku název: cena, nová cena tu starou přepíše. 2. Čti dotazy do EOFError a pro každý se zeptej nazev in cenik (položka s cenou 0 v ceníku je). 3. Vypiš součet a počet nenalezených. 4. Tři nejdražší dá heapq.nsmallest(3, cenik.items(), key=…), kde klíč je dvojice (-cena, název).", "Steps: 1. Read n lines into a dictionary name: price, a new price overwrites the old one. 2. Read queries until EOFError and for each ask nazev in cenik (an item priced 0 is in the list). 3. Print the sum and the number not found. 4. heapq.nsmallest(3, cenik.items(), key=…) gives the three most expensive, the key is the pair (-price, name).")],
        similar=vzor(("Naléhavé zprávy", "Urgent messages"), """
            import heapq

            zpravy = [(4, "pošta"), (1, "požár"), (3, "most"), (2, "vlci")]
            print(heapq.nsmallest(2, zpravy))
            heapq.heapify(zpravy)
            heapq.heappush(zpravy, (0, "povodeň"))
            print(heapq.heappop(zpravy))
            """, ("Halda drží nejmenší prvek po ruce. nsmallest vybere pár nejmenších bez řazení všeho, heappop bere vždy ten nejmenší.",
                  "A heap keeps its smallest item at hand. nsmallest picks a few smallest without sorting everything, heappop always takes the smallest.")))

    # ---- polní úlohy
    py.field(12, ("Vrať největší součet dvou sousedních čísel. Seznam má aspoň dvě čísla, klidně samá záporná.", "Return the largest sum of two neighbouring numbers. The list has at least two numbers, possibly all negative."),
        "nej_dvojice", code("""
            def nej_dvojice(cisla):
                nejvic = 0
                for a, b in zip(cisla, cisla[1:]):
                    nejvic = max(nejvic, a + b)
                return nejvic
        """), code("""
            def nej_dvojice(cisla):
                return max(a + b for a, b in zip(cisla, cisla[1:]))
        """), [show([[1, 5, 4, 2]], 9), show([[-3, -1, -7]], -4), hide([[0, -2]], -2), hide([[2, 2, 9]], 11)])
    py.field(12, ("Vrať průběžné součty seznamu: první číslo, součet prvních dvou a tak dál.", "Return the running totals of the list: the first number, the sum of the first two and so on."),
        "prubeh", code("""
            def prubeh(cisla):
                soucty = []
                celkem = 0
                for cislo in cisla:
                    soucty.append(celkem)
                    celkem += cislo
                return soucty
        """), code("""
            def prubeh(cisla):
                soucty = []
                celkem = 0
                for cislo in cisla:
                    celkem += cislo
                    soucty.append(celkem)
                return soucty
        """), [show([[2, 3, 4]], [2, 5, 9]), show([[-1, 1]], [-1, 0]), hide([[]], []), hide([[7]], [7])])
    py.field(12, ("Vrať prvek, který se v seznamu objevil jako první podruhé. Když se nic neopakuje, vrať None.", "Return the first item to appear for the second time. If nothing repeats, return None."),
        "prvni_dvojnik", code("""
            def prvni_dvojnik(prvky):
                for prvek in prvky:
                    if prvky.count(prvek) > 1:
                        return prvek
                return None
        """), code("""
            def prvni_dvojnik(prvky):
                videne = set()
                for prvek in prvky:
                    if prvek in videne:
                        return prvek
                    videne.add(prvek)
                return None
        """), [show([[1, 2, 2, 1]], 2), show([[4, 5]], None), hide([[]], None), hide([["a", "b", "c", "b", "a"]], "b")])
    py.field(12, ("Vrať True, když jsou slova složená ze stejných písmen ve stejném počtu.", "Return True when the words are made of the same letters in the same numbers."),
        "presmycka", code("""
            def presmycka(prvni, druhe):
                return set(prvni) == set(druhe)
        """), code("""
            from collections import Counter


            def presmycka(prvni, druhe):
                return Counter(prvni) == Counter(druhe)
        """), [show(["kolo", "loko"], True), show(["kosa", "kasa"], False), hide(["oko", "ko"], False), hide(["", ""], True)])
    py.field(12, ("Vrať poslední tři přidané hodnoty v pořadí, v jakém přišly. Když jich je míň, vrať všechny.", "Return the last three added values in arrival order. If there are fewer, return them all."),
        "posledni_tri", code("""
            from collections import deque


            def posledni_tri(hodnoty):
                pamet = deque(maxlen=3)
                for hodnota in hodnoty:
                    pamet.appendleft(hodnota)
                return list(pamet)
        """), code("""
            from collections import deque


            def posledni_tri(hodnoty):
                pamet = deque(maxlen=3)
                for hodnota in hodnoty:
                    pamet.append(hodnota)
                return list(pamet)
        """), [show([[1, 2, 3, 4, 5]], [3, 4, 5]), show([[8, 9]], [8, 9]), hide([[]], []), hide([[0, 0, 7, 1]], [0, 7, 1])])
    py.field(12, ("Rozděl slova podle délky. Vrať seznamy slov od nejkratší délky, uvnitř v původním pořadí.", "Group the words by length. Return the lists of words from the shortest length, original order inside."),
        "podle_delky", code("""
            from collections import defaultdict


            def podle_delky(slova):
                skupiny = defaultdict(list)
                for slovo in slova:
                    skupiny[len(slovo)] = [slovo]
                return [skupiny[delka] for delka in sorted(skupiny)]
        """), code("""
            from collections import defaultdict


            def podle_delky(slova):
                skupiny = defaultdict(list)
                for slovo in slova:
                    skupiny[len(slovo)].append(slovo)
                return [skupiny[delka] for delka in sorted(skupiny)]
        """), [show([["pes", "ryba", "les"]], [["pes", "les"], ["ryba"]]), show([["a"]], [["a"]]), hide([[]], []), hide([["sova", "had", "", "vlk"]], [[""], ["had", "vlk"], ["sova"]])])
    py.field(12, ("Vrať součet tří nejmenších čísel. Seznam nech beze změny. Méně než tři čísla sečti všechna.", "Return the sum of the three smallest numbers. Leave the list unchanged. With fewer than three, add them all."),
        "tri_nejmensi", code("""
            import heapq


            def tri_nejmensi(cisla):
                return sum(heapq.nlargest(3, cisla))
        """), code("""
            import heapq


            def tri_nejmensi(cisla):
                return sum(heapq.nsmallest(3, cisla))
        """), [show([[9, 1, 5, 3]], 9), show([[4, 4]], 8), hide([[]], 0), hide([[-2, 7, 0, -1]], -3)])
    py.field(12, ("Vrať hodnoty, které jsou v obou seznamech, každou jednou a vzestupně.", "Return the values present in both lists, each once and ascending."),
        "spolecne", code("""
            def spolecne(prvni, druhe):
                return sorted(set(prvni) | set(druhe))
        """), code("""
            def spolecne(prvni, druhe):
                return sorted(set(prvni) & set(druhe))
        """), [show([[3, 1, 3], [3, 4, 1]], [1, 3]), show([[1], [2]], []), hide([[], [5]], []), hide([[7, 7], [7]], [7])])
    py.field(12, ("Závorky ( a ) jsou v pořádku, když každá zavírací má před sebou volnou otevírací a žádná nezbude. Vrať True, nebo False.", "The brackets ( and ) are fine when each closing one has a free opening one before it and none is left over. Return True or False."),
        "zavorky", code("""
            def zavorky(text):
                return text.count("(") == text.count(")")
        """), code("""
            def zavorky(text):
                otevrene = 0
                for znak in text:
                    if znak == "(":
                        otevrene += 1
                    elif znak == ")":
                        otevrene -= 1
                        if otevrene < 0:
                            return False
                return otevrene == 0
        """), [show(["(a(b))"], True), show([")("], False), hide([""], True), hide(["(()"], False)])
    py.field(12, ("Seznam je seřazený vzestupně. Najdi index hledané hodnoty půlením, nebo vrať -1.", "The list is sorted ascending. Find the index of the wanted value by halving, or return -1."),
        "najdi", code("""
            def najdi(cisla, hledane):
                od, do = 0, len(cisla) - 1
                while od < do:
                    stred = (od + do) // 2
                    if cisla[stred] == hledane:
                        return stred
                    if cisla[stred] < hledane:
                        od = stred + 1
                    else:
                        do = stred - 1
                return -1
        """), code("""
            def najdi(cisla, hledane):
                od, do = 0, len(cisla) - 1
                while od <= do:
                    stred = (od + do) // 2
                    if cisla[stred] == hledane:
                        return stred
                    if cisla[stred] < hledane:
                        od = stred + 1
                    else:
                        do = stred - 1
                return -1
        """), [show([[2, 4, 6, 8], 4], 1), show([[7], 7], 0), hide([[], 3], -1), hide([[1, 5, 9], 9], 2), hide([[1, 5, 9], 6], -1)])
