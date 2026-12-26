"""Python, 2. dějství: nepovinné mezikroky oblastí 12 až 17 (sloty rN_pM z game/data/practice).

Každý procvičí jednu věc, kterou pak potřebuje povinný úkol nebo zkouška oblasti. Od oblasti 13 má každá aspoň jeden
úkol s otevřeným návrhem: zadání popíše jen chování a příklady. V oblasti 17 roste po krocích jeden program, Půjčovna.
Hráč v něm pokračuje ve vlastních souborech (continues), ve starteru je vzorový stav předchozího kroku.
"""
from kit import check_code, code, hide, io, rule, show

PRAZDNY = "# Program si navrhni sám.\n"

# Zkoušečka připojí za hráčův kód zkoušenou verzi a tohle spouštění testů (stejné jako v oblasti 15).
SPUST = code("""
    def spust(trida):
        for jmeno in sorted(dir(trida)):
            if jmeno.startswith("test"):
                zkouska = trida()
                zkouska.setUp()
                getattr(zkouska, jmeno)()
""")


def s_ukazkou(uvod, ukazka, ukol):
    """Zadání: k čemu je nová věc, krátký příklad a potom samotný úkol."""
    priklad = code(ukazka).rstrip("\n")
    return tuple("%s\n\n%s\n\n%s" % (uvod[i], priklad, ukol[i]) for i in (0, 1))


def zmena(text, *nahrady):
    """Text s nahrazenými řádky (původní, nový). Každý původní v něm musí být právě jednou."""
    for puvodni, novy in nahrady:
        if text.count(puvodni) != 1:
            raise ValueError("změna nesedí: " + puvodni)
        text = text.replace(puvodni, novy)
    return text


def soubory(**moduly):
    """Moduly jako jeden text. Jméno argumentu je jméno souboru bez přípony."""
    return "".join("// ===== soubor: %s.py =====\n%s" % dvojice for dvojice in moduly.items())


def fill(py):
    py.concepts({
        "r12_p1": ["py_collections"],
        "r12_p2": ["py_collections", "py_sorting"],
        "r12_p3": ["py_algorithms"],
        "r12_p4": ["py_collections", "py_dicts", "py_input"],
        "r13_p1": ["py_mutability", "py_dataclass"],
        "r13_p2": ["py_mutability", "py_aliases"],
        "r13_p4": ["py_mutability", "py_dicts", "py_input"],
        "r14_p1": ["py_validation", "string"],
        "r14_p2": ["py_cleanup"],
        "r14_p3": ["py_cleanup", "py_classes"],
        "r14_p4": ["py_validation", "py_own_errors", "py_input"],
        "r15_p3": ["py_testing"],
        "r15_p4": ["py_testing", "py_classes"],
        "r15_p5": ["py_debugging", "py_dicts", "py_input"],
        "r16_p2": ["py_format", "py_pipeline"],
        "r16_p3": ["py_records", "py_dicts"],
        "r16_p4": ["py_decorators"],
        "r16_p5": ["py_pipeline", "py_format", "py_input"],
        "r17_p1": ["py_project", "py_protocols", "py_dataclass"],
        "r17_p2": ["py_testing", "py_project"],
        "r17_p3": ["py_project", "py_modules", "py_input"],
        "r17_p4": ["py_storage", "py_project"],
        "r17_p5": ["py_storage", "py_project"],
        "r17_p6": ["py_project", "py_mutability"],
        "r17_p7": ["py_project", "py_protocols", "py_helpers"],
    })
    sklady(py)
    kovarna(py)
    soud(py)
    dilna(py)
    akademie(py)
    pujcovna(py)


# ---------------------------------------------------------------- 12: Sklady Algoritmů

def sklady(py):
    py.write("r12_p1", "clerk", ("Napiš: vozy u rampy", "Write: carts at the ramp"),
        s_ukazkou(
            ("U rampy čekají vozy v řadě. Kdyby řadu držel seznam, pop(0) by po každém odjezdu posunul všechny ostatní. Modul collections má pro řady deque, frontu se dvěma konci:",
             "Carts wait in a line at the ramp. If a list held the line, pop(0) would shift all the others after every departure. For lines the collections module has deque, a queue with two ends:"),
            """
                from collections import deque

                rada = deque(["Eva", "Ota"])
                rada.append("Jan")
                rada.appendleft("Bo")
                print(rada.popleft(), list(rada))
            """,
            ("Vypíše Bo ['Eva', 'Ota', 'Jan']: append přidá vpravo, appendleft vlevo a popleft bere zleva. Prázdnou frontu poznáš stejně jako prázdný seznam.\n\nFunkce nakladka(vozy, spesne) dostane vozy jako [jméno, kolik beden] a seznam jmen, která spěchají. Na řadě je vždy první vůz a naloží se mu nejvýš dvě bedny. Když mu nějaké zbývají, jede obyčejný vůz na konec řady a spěšný zpátky na začátek. Hotový vůz odjede. Vrať jména v pořadí odjezdu.",
             "It prints Bo ['Eva', 'Ota', 'Jan']: append adds on the right, appendleft on the left and popleft takes from the left. You recognise an empty queue just like an empty list.\n\nThe function nakladka(vozy, spesne) receives carts as [name, how many boxes] and a list of names that are in a hurry. The first cart is always served and at most two boxes are loaded. If some remain, an ordinary cart goes to the end of the line and a hurried one back to the front. A finished cart leaves. Return the names in the order of departure.")),
        entry="nakladka",
        starter=code("""
            def nakladka(vozy, spesne):
                pass
        """),
        solution=code("""
            from collections import deque


            def nakladka(vozy, spesne):
                rada = deque(vozy)
                odjeli = []
                while rada:
                    jmeno, beden = rada.popleft()
                    zbyva = beden - 2
                    if zbyva <= 0:
                        odjeli.append(jmeno)
                    elif jmeno in spesne:
                        rada.appendleft([jmeno, zbyva])
                    else:
                        rada.append([jmeno, zbyva])
                return odjeli
        """),
        tests=[show([[["Eva", 3], ["Ota", 1], ["Bo", 2]], []], ["Ota", "Bo", "Eva"]),
               show([[["Eva", 3], ["Bo", 5], ["Ota", 1]], ["Bo"]], ["Bo", "Ota", "Eva"]),
               hide([[], ["Eva"]], [], "prázdná řada"),
               hide([[["Jan", 0], ["Iva", 4], ["Eva", 4]], []], ["Jan", "Iva", "Eva"], "vůz bez beden"),
               hide([[["A", 7], ["B", 5], ["C", 3]], ["C"]], ["C", "B", "A"], "víc kol za sebou")],
        uses=[rule(r"\.popleft\s*\(", "Ber vozy z fronty přes popleft.", "Take carts from the queue with popleft."),
              rule(r"\.appendleft\s*\(", "Spěšný vůz vrať na začátek přes appendleft.", "Return a hurried cart to the front with appendleft.")],
        avoid=[rule(r"\.pop\s*\(\s*0\s*\)|\.insert\s*\(\s*0\b", "Tohle posouvá celý seznam. Použij frontu.", "This shifts the whole list. Use the queue.")],
        hints=[("Co se s vozem může stát potom, co se k rampě dostane? Projdi na papíře první příklad.", "What can happen to a cart after it reaches the ramp? Walk through the first example on paper."),
               ("Dokud řada není prázdná, vezmi první vůz, odečti bedny a rozhodni mezi třemi možnostmi: odjel, konec řady, začátek řady.", "While the line is not empty, take the first cart, subtract the boxes and choose one of three options: gone, end of the line, front of the line.")])

    py.write("r12_p2", "accountant", ("Napiš: oba konce ceníku", "Write: both ends of the price list"),
        s_ukazkou(
            ("Účetní chce z ceníku jen pár krajních položek. Řadit kvůli nim sto tisíc řádků je zbytečné. Funkce nsmallest z modulu heapq vybere několik nejmenších a umí stejný key jako sorted:",
             "The accountant wants only a few items from the ends of the price list. Sorting a hundred thousand lines for them is wasteful. The function nsmallest from the heapq module picks a few smallest and takes the same key as sorted:"),
            """
                import heapq

                print(heapq.nsmallest(2, [8, 3, 9, 1]))
                print(heapq.nsmallest(1, ["mlýn", "les"], key=len))
            """,
            ("Vypíše [1, 3] a ['les']. Když je prvků míň, vrátí všechny.\n\nFunkce kraje(cenik, kolik) dostane slovník název: cena. Vrať dvojici seznamů s názvy: nejlevnější zboží od nejnižší ceny a nejdražší zboží od nejvyšší. V obou seznamech rozhoduje při stejné ceně abeceda.",
             "It prints [1, 3] and ['les']. With fewer items it returns them all.\n\nThe function kraje(cenik, kolik) receives a dictionary name: price. Return a pair of lists of names: the cheapest goods from the lowest price and the most expensive from the highest. In both lists ties go alphabetically.")),
        entry="kraje",
        starter=code("""
            def kraje(cenik, kolik):
                pass
        """),
        solution=code("""
            import heapq


            def kraje(cenik, kolik):
                nejlevnejsi = heapq.nsmallest(kolik, cenik, key=lambda nazev: (cenik[nazev], nazev))
                nejdrazsi = heapq.nsmallest(kolik, cenik, key=lambda nazev: (-cenik[nazev], nazev))
                return nejlevnejsi, nejdrazsi
        """),
        tests=[show([{"sul": 5, "med": 12, "len": 7}, 1], [["sul"], ["med"]]),
               show([{"vosk": 9, "kov": 9, "sul": 2, "med": 9}, 2], [["sul", "kov"], ["kov", "med"]]),
               hide([{}, 3], [[], []], "prázdný ceník"),
               hide([{"b": 1, "a": 1}, 5], [["a", "b"], ["a", "b"]], "míň položek a shoda"),
               hide([{"lano": 0, "hul": 40, "plast": 40, "cep": 3}, 3], [["lano", "cep", "hul"], ["hul", "plast", "cep"]], "cena nula")],
        uses=[rule(r"\bnsmallest\b|\bnlargest\b", "Krajní položky vyber modulem heapq.", "Pick the end items with the heapq module.")],
        avoid=[rule(r"\bsorted\s*\(|\.sort\s*\(", "Celý ceník neřaď.", "Do not sort the whole list.")],
        hints=[("Procházení slovníku dává názvy. Co musí vrátit key, aby rozhodla cena a teprve potom název?", "Walking a dictionary gives names. What must key return so that the price decides first and the name second?"),
               ("Funkce nlargest by při shodě otočila i abecedu. Jak z nejvyšší ceny uděláš nejmenší číslo?", "The function nlargest would flip the alphabet on ties too. How do you turn the highest price into the smallest number?")])

    py.write("r12_p3", "accountant", ("Napiš: nejhorší den pokladny", "Write: the till's worst day"),
        s_ukazkou(
            ("Účetní zapisuje pohyby pokladny a ptá se na stav po každém z nich. Sčítat pokaždé od začátku by u dlouhé knihy trvalo věčně. Průběžné součty vydá accumulate jedním průchodem:",
             "The accountant records the till's movements and asks for the balance after each. Adding from the start every time would take forever with a long book. accumulate yields running totals in a single pass:"),
            """
                from itertools import accumulate

                print(list(accumulate([5, 3, -4])))
                print(list(accumulate([5, 3, -4], initial=10)))
            """,
            ("Vypíše [5, 8, 4] a [10, 15, 18, 14]. S initial je výsledků o jeden víc, protože první je stav před prvním pohybem.\n\nFunkce pokladna(zacatek, pohyby) vrátí trojici: nejnižší stav pokladny, po kolikátém pohybu nastal poprvé (0 znamená ještě před prvním pohybem) a stav na konci.",
             "It prints [5, 8, 4] and [10, 15, 18, 14]. With initial there is one more result, because the first is the balance before the first movement.\n\nThe function pokladna(zacatek, pohyby) returns a triple: the lowest balance of the till, after which movement it first occurred (0 means before the first movement) and the final balance.")),
        entry="pokladna",
        starter=code("""
            def pokladna(zacatek, pohyby):
                pass
        """),
        solution=code("""
            from itertools import accumulate


            def pokladna(zacatek, pohyby):
                stavy = list(accumulate(pohyby, initial=zacatek))
                nejnizsi = min(stavy)
                return nejnizsi, stavy.index(nejnizsi), stavy[-1]
        """),
        tests=[show([10, [5, -12, 4]], [3, 2, 7]), show([4, [1, 2]], [4, 0, 7]),
               hide([7, []], [7, 0, 7], "žádný pohyb"), hide([0, [-3, 3, -3]], [-3, 1, -3], "stejné minimum dvakrát"),
               hide([5, [-5, 0]], [0, 1, 0], "nulový pohyb"), hide([1000, [-1] * 400], [600, 400, 600], "dlouhá kniha")],
        uses=[rule(r"\baccumulate\s*\(", "Průběžné stavy spočítej přes accumulate.", "Compute the running balances with accumulate.")],
        avoid=[rule(r"\bsum\s*\(", "Nesčítej znovu od začátku.", "Do not add from the start again.")],
        hints=[("Všechny tři odpovědi vyčteš z jednoho seznamu stavů.", "You can read all three answers from one list of balances."),
               ("Metoda index vrátí první místo hodnoty. Díky počátečnímu stavu odpovídá přímo počtu pohybů.", "The index method returns the first place of a value. Thanks to the initial balance it directly equals the number of movements.")])

    py.program("r12_p4", "dispatcher", ("Navrhni: rozdělovna zásilek", "Design: the parcel depot"),
        ("Výdejčí má pro každé město zvláštní hromadu a přestává se v nich vyznat. Čti příkazy do konce vstupu:\n„prijem kód město“ zařadí zásilku na konec řady toho města.\n„expres kód město“ ji zařadí na začátek.\n„odjezd město kolik“ vezme z řady města nejvýš tolik zásilek od začátku a vypíše „město: kód, kód“. Když žádná nečeká, vypíše „město: nic“.\nKód, který už v rozdělovně čeká, ať kdekoli, znovu nepřijímej a vypiš „Už tu je: kód“. Po odjezdu se smí vrátit.\nNa konci vypiš „Zbývá: N“ (všechny čekající zásilky) a „Nejvíc: město“, kde jich čeká nejvíc, při shodě první podle abecedy. Když nečeká nic, vypiš „Nejvíc: -“.\nPříkazy jsou vždy správně zapsané. Zásilek můžou být desetitisíce, proto řady neposouvej a kód nehledej procházením všech měst.",
         "The dispatcher keeps a separate pile for every town and it is getting hard to find anything in them. Read commands until the end of the input:\n“prijem code town” puts a parcel at the end of that town's line.\n“expres code town” puts it at the front.\n“odjezd town how_many” takes at most that many parcels from the front of the town's line and prints “town: code, code”. If none is waiting, it prints “town: nic”.\nDo not accept a code that is already waiting anywhere in the depot, print “Už tu je: code”. After departure it may return.\nAt the end print “Zbývá: N” (all waiting parcels) and “Nejvíc: town” where the most are waiting, ties go to the first alphabetically. If nothing is waiting, print “Nejvíc: -”.\nCommands are always well formed. There may be tens of thousands of parcels, so do not shift lines and do not search for a code by walking all towns."),
        starter=PRAZDNY,
        solution=code("""
            from collections import defaultdict, deque


            class Rozdelovna:
                def __init__(self):
                    self.rady = defaultdict(deque)
                    self.kody = set()

                def prijmi(self, kod, mesto, expres):
                    if kod in self.kody:
                        print("Už tu je:", kod)
                        return
                    self.kody.add(kod)
                    if expres:
                        self.rady[mesto].appendleft(kod)
                    else:
                        self.rady[mesto].append(kod)

                def odjezd(self, mesto, kolik):
                    rada = self.rady[mesto]
                    odjely = [rada.popleft() for _ in range(min(kolik, len(rada)))]
                    self.kody.difference_update(odjely)
                    print(f"{mesto}: {', '.join(odjely) or 'nic'}")

                def nejplnejsi(self):
                    if not self.kody:
                        return "-"
                    return min(self.rady, key=lambda mesto: (-len(self.rady[mesto]), mesto))


            def main():
                rozdelovna = Rozdelovna()
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        break
                    prikaz, prvni, druhy = radek.split()
                    if prikaz == "odjezd":
                        rozdelovna.odjezd(prvni, int(druhy))
                    else:
                        rozdelovna.prijmi(prvni, druhy, prikaz == "expres")
                print("Zbývá:", len(rozdelovna.kody))
                print("Nejvíc:", rozdelovna.nejplnejsi())


            if __name__ == "__main__":
                main()
        """),
        tests=[io("prijem a1 Brod\nprijem a2 Brod\nexpres a3 Brod\nodjezd Brod 2\n", "Brod: a3, a1\nZbývá: 1\nNejvíc: Brod\n"),
               io("prijem k Lhota\nprijem k Brod\nodjezd Brod 5\nodjezd Lhota 5\nprijem k Brod\n", "Už tu je: k\nBrod: nic\nLhota: k\nZbývá: 1\nNejvíc: Brod\n"),
               io("", "Zbývá: 0\nNejvíc: -\n", False),
               io("odjezd Mlýn 1\nprijem x Mlýn\nodjezd Mlýn 0\nodjezd Mlýn 1\n", "Mlýn: nic\nMlýn: nic\nMlýn: x\nZbývá: 0\nNejvíc: -\n", False),
               io("prijem 1 Ves\nprijem 2 Bor\nexpres 3 Ves\nexpres 4 Bor\nexpres 4 Ves\n", "Už tu je: 4\nZbývá: 4\nNejvíc: Bor\n", False),
               io("".join("prijem z%d M%d\n" % (i, i % 3) for i in range(90)) + "odjezd M0 3\n", "M0: z0, z3, z6\nZbývá: 87\nNejvíc: M1\n", False)],
        max_steps=60000,
        hints=[("Napiš si, na které otázky program odpovídá: co je v řadě města, čeká už tenhle kód, kolik toho zbývá. Potřebuje každá otázka vlastní kolekci?", "Write down the questions the program answers: what is in the town's line, is this code already waiting, how much is left. Does each question need its own collection?"),
               ("Slovník, který městu založí prázdnou řadu, a vedle něj množina kódů. Obojí měň vždy společně, nejlíp na jednom místě.", "A dictionary that creates an empty line for a town, and a set of codes next to it. Always change both together, best in one place.")])


# ---------------------------------------------------------------- 13: Kovárna Paměti

def kovarna(py):
    py.write("r13_p1", "jeweler", ("Napiš: cedulka, která se nepřepíše", "Write: a tag that cannot be rewritten"),
        s_ukazkou(
            ("Klenotnici někdo přepisuje ceny přímo na cedulkách. Datová třída s frozen=True to zakáže. Místo změny vytvoříš upravenou kopii funkcí replace:",
             "Someone keeps rewriting prices right on the jeweller's tags. A data class with frozen=True forbids that. Instead of a change you create an adjusted copy with the function replace:"),
            """
                from dataclasses import dataclass, replace

                @dataclass(frozen=True)
                class Klic:
                    dvere: str
                    zubu: int

                stary = Klic("sklep", 4)
                novy = replace(stary, zubu=5)
            """,
            ("stary má pořád 4 zuby a stary.zubu = 5 by skončilo chybou. Neměnné objekty se navíc smějí dát do množiny a dva se stejnými údaji jsou v ní jednou.\n\nNapiš neměnnou třídu Cedulka s údaji nazev a cena. Funkce vyprodej(zbozi, procent) dostane seznam [název, cena] a vytvoří z něj cedulky. Potom ke každé vyrobí zlevněnou: sleva je dané procento z ceny zaokrouhlené dolů. Vrať slovník s klíči stare a nove (ceny původních a zlevněných cedulek v pořadí zboží) a ruznych (kolik různých cedulek bylo na začátku).",
             "stary still has 4 teeth and stary.zubu = 5 would end with an error. Immutable objects may also be put into a set, where two with the same data appear once.\n\nWrite an immutable class Cedulka with the fields nazev and cena. The function vyprodej(zbozi, procent) receives a list of [name, price] and makes tags from it. Then it makes a discounted one for each: the discount is the given percentage of the price rounded down. Return a dictionary with the keys stare and nove (the prices of the original and the discounted tags in the order of the goods) and ruznych (how many different tags there were at the start).")),
        entry="vyprodej",
        starter=code("""
            def vyprodej(zbozi, procent):
                pass
        """),
        solution=code("""
            from dataclasses import dataclass, replace


            @dataclass(frozen=True)
            class Cedulka:
                nazev: str
                cena: int

                def zlevni(self, procent):
                    return replace(self, cena=self.cena - self.cena * procent // 100)


            def vyprodej(zbozi, procent):
                stare = [Cedulka(nazev, cena) for nazev, cena in zbozi]
                nove = [cedulka.zlevni(procent) for cedulka in stare]
                return {"stare": [c.cena for c in stare], "nove": [c.cena for c in nove], "ruznych": len(set(stare))}
        """),
        tests=[show([[["prsten", 80], ["brož", 50]], 10], {"stare": [80, 50], "nove": [72, 45], "ruznych": 2}),
               show([[["prsten", 15], ["prsten", 15], ["prsten", 9]], 50], {"stare": [15, 15, 9], "nove": [8, 8, 5], "ruznych": 2}),
               hide([[], 20], {"stare": [], "nove": [], "ruznych": 0}, "žádné zboží"),
               hide([[["korálek", 3]], 10], {"stare": [3], "nove": [3], "ruznych": 1}, "sleva menší než jedna"),
               hide([[["dar", 7]], 100], {"stare": [7], "nove": [0], "ruznych": 1}, "zadarmo")],
        uses=[rule(r"frozen\s*=\s*True", "Třídu Cedulka zmraz.", "Freeze the class Cedulka."),
              rule(r"\breplace\s*\(", "Zlevněnou cedulku vyrob funkcí replace.", "Make the discounted tag with the function replace.")],
        hints=[("Kdy se původní cedulka při zlevnění změní? Nikdy, vznikne vedle ní druhá.", "When does the original tag change during the discount? Never, a second one appears next to it."),
               ("Sleva 10 % z 15 je 1, ne 1,5. Zaokrouhluj slevu, ne výslednou cenu.", "A 10 % discount from 15 is 1, not 1.5. Round the discount, not the final price.")])

    py.fix("r13_p2", "jeweler", ("Oprav: výstava, která se nevrátí", "Fix: the exhibition that does not return"),
        ("Klenotnice zkouší rozmístění kamenů ve vitrínách. Krok [\"vloz\", číslo vitríny, kámen] kámen přidá, [\"uloz\"] si zapamatuje, jak výstava vypadá, a [\"vrat\"] ji k poslednímu uložení vrátí. K jednomu uložení se smí vracet opakovaně, bez uložení se nestane nic. Funkce vystava dostane vitríny jako seznam seznamů a kroky a vrátí konečný stav. Návrat ale nefunguje: kameny přidané po uložení ve vitrínách zůstanou. Oprav ho.\n\nPřipomeň si z dílny: copy() zkopíruje jen vnější seznam, vitríny v něm jsou pořád tytéž. deepcopy z modulu copy zkopíruje všechny úrovně.",
         "The jeweller tries out arrangements of stones in the display cases. The step [\"vloz\", case number, stone] adds a stone, [\"uloz\"] remembers what the exhibition looks like and [\"vrat\"] returns it to the last saved state. One saved state may be returned to repeatedly; without one nothing happens. The function vystava receives the cases as a list of lists and the steps, and returns the final state. But returning does not work: stones added after saving stay in the cases. Fix it.\n\nRemember from the workshop: copy() copies only the outer list, the cases in it are still the same. deepcopy from the copy module copies every level."),
        entry="vystava",
        starter=code("""
            def vystava(vitriny, kroky):
                ulozeno = None
                for druh, *udaje in kroky:
                    if druh == "vloz":
                        cislo, kamen = udaje
                        vitriny[cislo].append(kamen)
                    elif druh == "uloz":
                        ulozeno = vitriny.copy()
                    elif druh == "vrat" and ulozeno is not None:
                        vitriny = ulozeno
                return vitriny
        """),
        solution=code("""
            from copy import deepcopy


            def vystava(vitriny, kroky):
                ulozeno = None
                for druh, *udaje in kroky:
                    if druh == "vloz":
                        cislo, kamen = udaje
                        vitriny[cislo].append(kamen)
                    elif druh == "uloz":
                        ulozeno = deepcopy(vitriny)
                    elif druh == "vrat" and ulozeno is not None:
                        vitriny = deepcopy(ulozeno)
                return vitriny
        """),
        tests=[show([[["opál"], []], [["uloz"], ["vloz", 0, "rubín"], ["vrat"]]], [["opál"], []]),
               show([[["opál"]], [["uloz"], ["vloz", 0, "rubín"], ["vrat"], ["vloz", 0, "topaz"], ["vrat"]]], [["opál"]]),
               hide([[[], []], [["vrat"], ["vloz", 1, "jantar"]]], [[], ["jantar"]], "návrat bez uložení"),
               hide([[[]], [["uloz"], ["vloz", 0, "a"], ["uloz"], ["vloz", 0, "b"], ["vrat"]]], [["a"]], "platí poslední uložení"),
               hide([[["x"], ["y"]], []], [["x"], ["y"]], "žádný krok")],
        hints=[("Po uložení nakresli, na které seznamy ukazuje vitriny a na které ulozeno. Mají něco společného?", "After saving draw which lists vitriny and ulozeno point to. Do they share anything?"),
               ("Když projde jen první test, zeptej se: na co ukazují obě jména hned po návratu?", "If only the first test passes, ask: what do both names point to right after returning?")])

    py.program("r13_p4", "melter", ("Navrhni: nádoby na kovy", "Design: vessels for metals"),
        ("Tavič míchá slitiny v nádobách a chce mít přehled, co kde je. Čti příkazy do konce vstupu:\n„nalij nádoba kov váha“ přidá do nádoby kov. Kovu, který v ní už je, váhu přičte.\n„prelij odkud kam“ přelije celý obsah první nádoby do druhé, první zůstane prázdná. Přelití do téže nádoby nic nezmění.\n„kopie nádoba nová“ namíchá v nové nádobě stejný obsah. Co v ní bylo předtím, zmizí. Od té chvíle jsou obě nádoby na sobě nezávislé.\n„vylij nádoba“ ji vyprázdní.\n„obsah nádoba“ vypíše „nádoba: kov váha, kov váha“ s kovy podle abecedy, nebo „nádoba: prázdná“.\nNádoba, o které ještě nebyla řeč, je prostě prázdná. Na konci vypiš „Plných nádob: N“ (ty, ve kterých něco je) a „Kovu celkem: V“. Příkazy jsou správně zapsané a váhy jsou celá čísla od 1.\n\nPříklad: po „nalij A cín 2“, „kopie A B“ a „nalij A cín 3“ je v A cínu 5 a v B pořád 2. Jak data uložíš, je na tobě.",
         "The melter mixes alloys in vessels and wants to know what is where. Read commands until the end of the input:\n“nalij vessel metal weight” adds a metal to the vessel. If the metal is already there, the weight is added to it.\n“prelij from to” pours the whole content of the first vessel into the second, the first stays empty. Pouring into the same vessel changes nothing.\n“kopie vessel new” mixes the same content in the new vessel. Whatever was in it before disappears. From then on the two vessels are independent.\n“vylij vessel” empties it.\n“obsah vessel” prints “vessel: metal weight, metal weight” with metals alphabetically, or “vessel: prázdná”.\nA vessel not mentioned yet is simply empty. At the end print “Plných nádob: N” (those holding something) and “Kovu celkem: V”. Commands are well formed and weights are whole numbers from 1.\n\nExample: after “nalij A cín 2”, “kopie A B” and “nalij A cín 3” there is 5 of cín in A and still 2 in B. How you store the data is up to you."),
        starter=PRAZDNY,
        solution=code("""
            class Dilna:
                def __init__(self):
                    self.nadoby = {}

                def nalij(self, nadoba, kov, vaha):
                    obsah = self.nadoby.setdefault(nadoba, {})
                    obsah[kov] = obsah.get(kov, 0) + int(vaha)

                def prelij(self, odkud, kam):
                    if odkud == kam:
                        return
                    for kov, vaha in self.nadoby.pop(odkud, {}).items():
                        self.nalij(kam, kov, vaha)

                def kopie(self, nadoba, nova):
                    self.nadoby[nova] = dict(self.nadoby.get(nadoba, {}))

                def vylij(self, nadoba):
                    self.nadoby.pop(nadoba, None)

                def obsah(self, nadoba):
                    kovy = sorted(self.nadoby.get(nadoba, {}).items())
                    print(f"{nadoba}: {', '.join(f'{kov} {vaha}' for kov, vaha in kovy) or 'prázdná'}")

                def souhrn(self):
                    vahy = [sum(obsah.values()) for obsah in self.nadoby.values()]
                    print("Plných nádob:", sum(vaha > 0 for vaha in vahy))
                    print("Kovu celkem:", sum(vahy))


            def main():
                dilna = Dilna()
                prikazy = {"nalij": dilna.nalij, "prelij": dilna.prelij, "kopie": dilna.kopie, "vylij": dilna.vylij, "obsah": dilna.obsah}
                while True:
                    try:
                        jmeno, *udaje = input().split()
                    except EOFError:
                        break
                    prikazy[jmeno](*udaje)
                dilna.souhrn()


            if __name__ == "__main__":
                main()
        """),
        tests=[io("nalij A cín 2\nkopie A B\nnalij A cín 3\nobsah A\nobsah B\n", "A: cín 5\nB: cín 2\nPlných nádob: 2\nKovu celkem: 7\n"),
               io("nalij A měď 4\nnalij A cín 1\nnalij B cín 2\nprelij A B\nobsah A\nobsah B\n", "A: prázdná\nB: cín 3, měď 4\nPlných nádob: 1\nKovu celkem: 7\n"),
               io("", "Plných nádob: 0\nKovu celkem: 0\n", False),
               io("nalij A cín 2\nprelij A A\nprelij X A\nobsah A\nvylij X\nkopie X A\nobsah A\n", "A: cín 2\nA: prázdná\nPlných nádob: 0\nKovu celkem: 0\n", False),
               io("nalij A cín 1\nprelij A B\nnalij A měď 5\nobsah B\nkopie B B\nvylij A\n", "B: cín 1\nPlných nádob: 1\nKovu celkem: 1\n", False),
               io("nalij A zlato 1\nkopie A B\nkopie B C\nvylij A\nnalij C zlato 1\nprelij C B\nobsah B\nobsah C\n", "B: zlato 3\nC: prázdná\nPlných nádob: 1\nKovu celkem: 3\n", False)],
        max_steps=40000,
        hints=[("Čím nahradíš slovo „nádoba“ v datech? Zkus na papíře stav po prvním příkladu.", "What represents the word “vessel” in the data? Try the state after the first example on paper."),
               ("Dej pozor na každé místo, kde by po příkazu mohla dvě jména ukazovat na jeden obsah.", "Watch every place where two names could point at one content after a command.")])


# ---------------------------------------------------------------- 14: Soud Výjimek

def soud(py):
    py.write("r14_p1", "recorder", ("Napiš: spisové značky", "Write: file marks"),
        s_ukazkou(
            ("Zapisovatel třídí spisy podle značek a ručně kontroluje každý znak. Tvar textu jde popsat vzorem, takzvaným regulárním výrazem, a zkusit ho funkcí fullmatch z modulu re:",
             "The recorder sorts files by their marks and checks every character by hand. The shape of a text can be described by a pattern, a so-called regular expression, and tried with the function fullmatch from the re module:"),
            """
                import re

                vzor = r"[A-C][0-9]{2,3}x?"
                for text in ["B07", "A123x", "B7", "D12"]:
                    print(text, re.fullmatch(vzor, text) is not None)
            """,
            ("První dva projdou, další dva ne. [A-C] je jeden znak z rozsahu, {2,3} znamená dvakrát až třikrát, samotné {2} přesně dvakrát a otazník nejvýš jednou. Když text nesedí celý, vrátí fullmatch None. Písmeno r před uvozovkami nechá zpětná lomítka být.\n\nPlatná spisová značka je písmeno S nebo T, pomlčka, 1 až 4 číslice, lomítko a dvojciferný rok. Za ním smí být jeden vykřičník, ten znamená spěch. Funkce roztrid(znacky) vrátí slovník s klíči platne, spesne (ty z platných, které mají vykřičník) a vadne (počet).",
             "The first two match, the other two do not. [A-C] is one character from a range, {2,3} means two to three times, a plain {2} exactly twice and a question mark at most once. If the whole text does not fit, fullmatch returns None. The letter r before the quotes leaves backslashes alone.\n\nA valid file mark is the letter S or T, a hyphen, 1 to 4 digits, a slash and a two-digit year. One exclamation mark may follow, meaning urgent. The function roztrid(znacky) returns a dictionary with the keys platne (valid ones), spesne (those of the valid ones with an exclamation mark) and vadne (the number of invalid ones).")),
        entry="roztrid",
        starter=code("""
            def roztrid(znacky):
                pass
        """),
        solution=code("""
            import re

            ZNACKA = r"[ST]-[0-9]{1,4}/[0-9]{2}!?"


            def roztrid(znacky):
                platne = [znacka for znacka in znacky if re.fullmatch(ZNACKA, znacka)]
                spesne = [znacka for znacka in platne if znacka.endswith("!")]
                return {"platne": platne, "spesne": spesne, "vadne": len(znacky) - len(platne)}
        """),
        tests=[show([["S-12/24", "T-7/03!", "X-1/20"]], {"platne": ["S-12/24", "T-7/03!"], "spesne": ["T-7/03!"], "vadne": 1}),
               show([["S-12345/24", "S-1/2024", "s-1/24"]], {"platne": [], "spesne": [], "vadne": 3}),
               hide([[]], {"platne": [], "spesne": [], "vadne": 0}, "žádný spis"),
               hide([["T-0001/00", "T-1/00!!", " T-1/00", "T-1/00 ", "T-/00", "ST-1/00"]], {"platne": ["T-0001/00"], "spesne": [], "vadne": 5}, "něco navíc na kraji"),
               hide([["", "S", "S-1/2a!", "S-9999/99!"]], {"platne": ["S-9999/99!"], "spesne": ["S-9999/99!"], "vadne": 3}, "neúplná značka")],
        uses=[rule(r"\bfullmatch\s*\(", "Tvar zkontroluj přes re.fullmatch.", "Check the shape with re.fullmatch.")],
        hints=[("Rozděl značku na díly a ke každému napiš, které znaky a kolikrát v něm smějí být.", "Split the mark into parts and for each write which characters may appear in it and how many times."),
               ("Pomlčka a lomítko mimo hranaté závorky znamenají samy sebe. Jedno ze dvou písmen zapíšeš do hranatých závorek vedle sebe.", "Outside square brackets a hyphen and a slash mean themselves. One of two letters is written as both side by side in square brackets.")])

    py.write("r14_p3", "recorder", ("Napiš: jednání s koncem", "Write: a hearing with an end"),
        s_ukazkou(
            ("Zapisovatel zahájí jednání, někdo v něm vyvolá výjimku a závěr v protokolu chybí. Příkaz with zařídí začátek i konec za tebe. Stačí třída se dvěma metodami:",
             "The recorder opens a hearing, someone raises an exception in it and the record has no ending. The with statement takes care of both the start and the end for you. All it needs is a class with two methods:"),
            """
                class Dvere:
                    def __enter__(self):
                        print("odemykám")
                        return self

                    def __exit__(self, druh, chyba, stopa):
                        print("zamykám", druh)

                with Dvere() as dvere:
                    print("uvnitř")
            """,
            ("Vypíše odemykám, uvnitř, zamykám None. Hodnota vrácená z __enter__ se uloží za as. __exit__ proběhne při každém odchodu z bloku. Parametr druh je třída výjimky (její jméno je druh.__name__), nebo None, když blok doběhl v pořádku. Když __exit__ nic nevrátí, letí výjimka dál.\n\nNapiš třídu Jednani(nazev, protokol). Při vstupu přidá do seznamu protokol „začátek: název“, po řádném konci „konec: název“ a po výjimce „přerušeno: název (jméno výjimky)“. Funkce soudni_den(kauzy) dostane kauzy jako [název, seznam textů]. Každou projedná uvnitř with: texty převede přes int a do protokolu zapíše „součet: N“. Když převod vyvolá ValueError, pokračuje další kauzou. Vrať protokol.",
             "It prints odemykám, uvnitř, zamykám None. The value returned from __enter__ goes to the name after as. __exit__ runs on every departure from the block. The parameter druh is the class of the exception (its name is druh.__name__), or None if the block finished well. If __exit__ returns nothing, the exception flies on.\n\nWrite a class Jednani(nazev, protokol). On entering it adds “začátek: name” to the list protokol, after a proper end “konec: name” and after an exception “přerušeno: name (exception name)”. The function soudni_den(kauzy) receives cases as [name, list of texts]. It hears each one inside with: converts the texts with int and records “součet: N” in the protocol. If a conversion raises ValueError, it goes on with the next case. Return the protocol.")),
        entry="soudni_den",
        starter=code("""
            class Jednani:
                pass


            def soudni_den(kauzy):
                pass
        """),
        solution=code("""
            class Jednani:
                def __init__(self, nazev, protokol):
                    self.nazev = nazev
                    self.protokol = protokol

                def __enter__(self):
                    self.protokol.append(f"začátek: {self.nazev}")
                    return self

                def __exit__(self, druh, chyba, stopa):
                    if druh is None:
                        self.protokol.append(f"konec: {self.nazev}")
                    else:
                        self.protokol.append(f"přerušeno: {self.nazev} ({druh.__name__})")


            def soudni_den(kauzy):
                protokol = []
                for nazev, texty in kauzy:
                    try:
                        with Jednani(nazev, protokol):
                            soucet = sum(int(text) for text in texty)
                            protokol.append(f"součet: {soucet}")
                    except ValueError:
                        continue
                return protokol
        """),
        tests=[show([[["Mlýn", ["2", "3"]]]], ["začátek: Mlýn", "součet: 5", "konec: Mlýn"]),
               show([[["Brod", ["1", "x"]], ["Most", ["4"]]]], ["začátek: Brod", "přerušeno: Brod (ValueError)", "začátek: Most", "součet: 4", "konec: Most"]),
               hide([[]], [], "žádná kauza"), hide([[["Les", []]]], ["začátek: Les", "součet: 0", "konec: Les"], "kauza bez částek"),
               hide([[["A", [""]], ["B", ["-1", "1.5"]]]], ["začátek: A", "přerušeno: A (ValueError)", "začátek: B", "přerušeno: B (ValueError)"], "samá přerušení")],
        uses=[rule(r"def\s+__enter__\b[\s\S]*def\s+__exit__\b|def\s+__exit__\b[\s\S]*def\s+__enter__\b", "Třída Jednani potřebuje metody __enter__ a __exit__.", "The class Jednani needs the methods __enter__ and __exit__."),
              rule(r"\bwith\s+Jednani\s*\(", "Kauzu projednej uvnitř with Jednani(…).", "Hear the case inside with Jednani(…).")],
        avoid=[rule(r"\.__(?:enter|exit)__\s*\(", "__enter__ a __exit__ zavolá with za tebe.", "with calls __enter__ and __exit__ for you.")],
        hints=[("Nejdřív rozchoď třídu na kauze, která projde. Kdo a kdy zapíše závěr, když blok skončí chybou?", "Get the class working on a case that passes first. Who writes the ending, and when, if the block ends with an error?"),
               ("Třídě stačí uložit si protokol do self. try s except patří kolem celého with, ne dovnitř.", "The class only needs to keep the protocol in self. try with except belongs around the whole with, not inside it.")])

    py.write("r14_p2", "advocate", ("Napiš: truhla s pečetí", "Write: the sealed chest"),
        s_ukazkou(
            ("Advokát bere listiny ze zapečetěné truhly a po chybě ji nechává otevřenou. Pro malý úklid není třeba psát třídu. Dekorátor contextmanager udělá kontext z funkce s jedním yield:",
             "The advocate takes documents from a sealed chest and leaves it open after an error. A small clean-up does not need a class. The decorator contextmanager turns a function with a single yield into a context:"),
            """
                from contextlib import contextmanager

                @contextmanager
                def rozsviceno(mistnost):
                    print("svítím")
                    try:
                        yield mistnost.upper()
                    finally:
                        print("zhasínám")

                with rozsviceno("síň") as napis:
                    print(napis)
            """,
            ("Vypíše svítím, SÍŇ, zhasínám. Co je před yield, proběhne při vstupu. Na yield se funkce zastaví, předá hodnotu za as a počká, až blok skončí. Úklid je ve finally, a proto proběhne i po výjimce.\n\nNapiš kontext otevrena(truhla). Truhla je slovník s klíči zapecetena a listiny. Uvnitř bloku má být zapecetena False a za as má přijít seznam listin. Po bloku má být zapecetena zase True, ať skončil jakkoli. Funkce vydej je hotová, výjimku si zachytí sama.",
             "It prints svítím, SÍŇ, zhasínám. What stands before yield runs on entering. At yield the function pauses, hands the value to the name after as and waits for the block to end. The clean-up is in finally, so it runs even after an exception.\n\nWrite the context otevrena(truhla). The chest is a dictionary with the keys zapecetena (sealed) and listiny (documents). Inside the block zapecetena should be False and the list of documents should arrive after as. After the block zapecetena should be True again, however it ended. The function vydej is done and catches the exception itself.")),
        entry="vydej",
        starter=code("""
            def otevrena(truhla):
                pass
        """) + "\n\n" + VYDEJ,
        solution=code("""
            from contextlib import contextmanager


            @contextmanager
            def otevrena(truhla):
                truhla["zapecetena"] = False
                try:
                    yield truhla["listiny"]
                finally:
                    truhla["zapecetena"] = True
        """) + "\n\n" + VYDEJ,
        tests=[show([{"zapecetena": True, "listiny": ["závěť", "smlouva"]}, ["závěť"]], [["závěť vydána, pečeť True"], ["smlouva"]]),
               show([{"zapecetena": True, "listiny": ["mapa"]}, ["dopis", "mapa"]], [["dopis chybí, pečeť True", "mapa vydána, pečeť True"], []]),
               hide([{"zapecetena": True, "listiny": []}, ["a", "a"]], [["a chybí, pečeť True", "a chybí, pečeť True"], []], "prázdná truhla"),
               hide([{"zapecetena": True, "listiny": ["a"]}, []], [[], ["a"]], "nikdo nic nechce")],
        after=["r14_q04"],
        uses=[rule(r"@\s*(?:contextlib\s*\.\s*)?contextmanager\b", "Kontext napiš s dekorátorem contextmanager.", "Write the context with the decorator contextmanager.")],
        hints=[("Funkce má tři části: co se stane před blokem, co blok dostane a co se stane po něm.", "The function has three parts: what happens before the block, what the block receives and what happens after it."),
               ("Bez try a finally by se po výjimce pečeť nevrátila. Yield patří do try a předá seznam z truhly.", "Without try and finally the seal would not come back after an exception. yield belongs in try and hands over the list from the chest.")])

    py.program("r14_p4", "advocate", ("Navrhni: přihlášky svědků", "Design: witness applications"),
        ("Advokát sbírá přihlášky svědků a chce lidem říct všechny chyby najednou, aby nemuseli chodit třikrát. Čti řádky do konce vstupu. Prázdné přeskoč, ale počítej je do čísla řádku. Přihláška má tvar „jméno;věk;den“, mezery kolem údajů nevadí.\njméno: neprázdné a jen z písmen.\nvěk: celé číslo zapsané číslicemi 0 až 9, od 15 do 120.\nden: jedna číslice 1 až 7.\nKdyž řádek nemá přesně tři údaje, vypiš „Řádek N: tvar“. Jinak vypiš všechny špatné údaje v uvedeném pořadí, třeba „Řádek 4: jméno, den“. Když jsou údaje v pořádku, ale svědek toho jména už je přijatý, vypiš „Řádek N: dvakrát“.\nNa konci vypiš pro každý den, na který někdo přijde, „Den D: jména“, dny vzestupně a jména podle abecedy oddělená čárkou a mezerou. Poslední řádek je „Přijato: A, odmítnuto: B“. Program nesmí spadnout na žádný vstup.",
         "The advocate collects witness applications and wants to tell people all their errors at once so that they need not come three times. Read lines until the end of the input. Skip empty ones, but count them in the line number. An application has the shape “name;age;day”, spaces around the items do not matter.\nname (jméno): not empty and letters only.\nage (věk): a whole number written with the digits 0 to 9, from 15 to 120.\nday (den): one digit 1 to 7.\nIf a line does not have exactly three items, print “Řádek N: tvar”. Otherwise print all wrong items in the given order, such as “Řádek 4: jméno, den”. If the items are fine but a witness of that name is already accepted, print “Řádek N: dvakrát”.\nAt the end print “Den D: names” for each day someone is coming, days ascending and names alphabetically, separated by a comma and a space. The last line is “Přijato: A, odmítnuto: B”. The program must not crash on any input."),
        starter=PRAZDNY,
        solution=code("""
            import re


            class SpatnaPrihlaska(ValueError):
                def __init__(self, duvody):
                    super().__init__(", ".join(duvody))


            def je_vek(text):
                return re.fullmatch(r"[0-9]{1,9}", text) is not None and 15 <= int(text) <= 120


            KONTROLY = [("jméno", str.isalpha), ("věk", je_vek), ("den", lambda text: re.fullmatch(r"[1-7]", text) is not None)]


            def rozeber(radek):
                udaje = [udaj.strip() for udaj in radek.split(";")]
                if len(udaje) != len(KONTROLY):
                    raise SpatnaPrihlaska(["tvar"])
                spatne = [nazev for (nazev, kontrola), udaj in zip(KONTROLY, udaje) if not kontrola(udaj)]
                if spatne:
                    raise SpatnaPrihlaska(spatne)
                return udaje[0], int(udaje[2])


            class Seznam:
                def __init__(self):
                    self.dny = {}

                def prijmi(self, jmeno, den):
                    if jmeno in self.dny:
                        raise SpatnaPrihlaska(["dvakrát"])
                    self.dny[jmeno] = den

                def rozpis(self):
                    for den in sorted(set(self.dny.values())):
                        yield f"Den {den}: {', '.join(sorted(j for j, d in self.dny.items() if d == den))}"


            def main():
                seznam = Seznam()
                cislo = odmitnuto = 0
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        break
                    cislo += 1
                    if not radek.strip():
                        continue
                    try:
                        seznam.prijmi(*rozeber(radek))
                    except SpatnaPrihlaska as chyba:
                        odmitnuto += 1
                        print(f"Řádek {cislo}: {chyba}")
                for radek in seznam.rozpis():
                    print(radek)
                print(f"Přijato: {len(seznam.dny)}, odmítnuto: {odmitnuto}")


            if __name__ == "__main__":
                main()
        """),
        tests=[io("Ota;40;3\nEva; 22 ;3\nJan;8;1\n", "Řádek 3: věk\nDen 3: Eva, Ota\nPřijato: 2, odmítnuto: 1\n"),
               io("Eva;30\n\nE5;x;9\nIva;15;7\nIva;50;1\n", "Řádek 1: tvar\nŘádek 3: jméno, věk, den\nŘádek 5: dvakrát\nDen 7: Iva\nPřijato: 1, odmítnuto: 3\n"),
               io("", "Přijato: 0, odmítnuto: 0\n", False),
               io(";;\n;;;\nBo;120;0\nBo;121;1\nBo;14;1\nBo;-20;1\nBo;2_0;12\n",
                  "Řádek 1: jméno, věk, den\nŘádek 2: tvar\nŘádek 3: den\nŘádek 4: věk\nŘádek 5: věk\nŘádek 6: věk\nŘádek 7: věk, den\nPřijato: 0, odmítnuto: 7\n", False),
               io("Žofie;020;2\nAda;99;1\nBo;15;2\nAda;5;1\nAda;16;5\n", "Řádek 4: věk\nŘádek 5: dvakrát\nDen 1: Ada\nDen 2: Bo, Žofie\nPřijato: 3, odmítnuto: 2\n", False)],
        max_steps=60000,
        hints=[("Kontrola, která skončí první chybou, tady nestačí. Co má místo toho posbírat, než se rozhodne?", "A check that stops at the first error is not enough here. What should it collect before it decides?"),
               ("Každý údaj má jméno a pravidlo, které odpoví ano nebo ne. Seznam takových dvojic projdeš jedním cyklem a výjimka ponese hotový důvod.", "Every item has a name and a rule that answers yes or no. One loop walks a list of such pairs and the exception carries the finished reason.")])


VYDEJ = code("""
    def vydej(truhla, jmena):
        zapisy = []
        for jmeno in jmena:
            vysledek = "vydána"
            try:
                with otevrena(truhla) as listiny:
                    if truhla["zapecetena"]:
                        return "truhla je pořád zapečetěná"
                    listiny.remove(jmeno)
            except ValueError:
                vysledek = "chybí"
            zapisy.append(f"{jmeno} {vysledek}, pečeť {truhla['zapecetena']}")
        return zapisy, truhla["listiny"]
""")


# ---------------------------------------------------------------- 15: Dílna Nástrojů

JIZDNE = """
    def jizdne(vek):
        if vek < 6:
            return 0
        if vek < 15:
            return 5
        return 10
"""

NADRZ = """
    class Nadrz:
        def __init__(self, objem):
            self.objem = objem
            self._voda = 0

        def stav(self):
            return self._voda

        def dolij(self, litry):
            if self._voda + litry > self.objem:
                raise ValueError("přeteče")
            self._voda += litry

        def vypust(self, litry):
            odteklo = min(litry, self._voda)
            self._voda -= odteklo
            return odteklo
"""


def verze(zdroj, chybna, popis, *nahrady, videt=False):
    """Hráčovy testy proti zkoušenému kódu, ve kterém jsou nahrazené řádky."""
    return check_code(SPUST + "\n\n" + zmena(code(zdroj), *nahrady), chybna, popis, videt)


def dilna(py):
    py.write("r15_p3", "tester", ("Napiš: první vlastní testy", "Write: your first tests"),
        s_ukazkou(
            ("Zkoušečka ti zatím ukazovala cizí testy, teď píšeš vlastní. Test je metoda, která zavolá zkoušenou funkci a porovná výsledek s tím, co má vyjít:",
             "So far the tester showed you other people's tests, now you write your own. A test is a method that calls the tested function and compares the result with what should come out:"),
            """
                import unittest

                class TestDelky(unittest.TestCase):
                    def test_prazdny_text(self):
                        self.assertEqual(len(""), 0)

                    def test_slovo(self):
                        self.assertEqual(len("sova"), 4)
            """,
            ("Jméno každého testu začíná test_ a říká, co se zkouší. Jeden test hlídá jednu věc.\n\nFunkce jizdne(vek) počítá cenu lístku na lanovku: do 5 let včetně 0, od 6 do 14 let 5 a od 15 let 10. Dodá ji zkoušečka, nepiš ji. Dopiš do třídy TestJizdneho testy, které na správné funkci projdou a na každé pokažené aspoň jeden selže. Funkci testy nech být.",
             "The name of every test starts with test_ and says what is being tested. One test guards one thing.\n\nThe function jizdne(vek) computes the price of a cable car ticket: 0 up to and including age 5, 5 from age 6 to 14 and 10 from age 15. The tester supplies it, do not write it. Add tests to the class TestJizdneho that pass on the correct function, with at least one failing on each broken one. Leave the function testy alone.")),
        entry="testy",
        starter=code("""
            import unittest


            class TestJizdneho(unittest.TestCase):
                def test_dospely(self):
                    self.assertEqual(jizdne(30), 10)


            def testy():
                spust(TestJizdneho)
        """),
        solution=code("""
            import unittest


            class TestJizdneho(unittest.TestCase):
                def test_dospely(self):
                    self.assertEqual(jizdne(30), 10)

                def test_posledni_rok_zdarma(self):
                    self.assertEqual(jizdne(5), 0)

                def test_prvni_rok_za_pul(self):
                    self.assertEqual(jizdne(6), 5)

                def test_posledni_rok_za_pul(self):
                    self.assertEqual(jizdne(14), 5)

                def test_prvni_plny_listek(self):
                    self.assertEqual(jizdne(15), 10)


            def testy():
                spust(TestJizdneho)
        """),
        tests=[verze(JIZDNE, False, "správné jízdné", videt=True),
               verze(JIZDNE, True, "šestileté dítě jede zdarma", ("vek < 6", "vek <= 6"), videt=True),
               verze(JIZDNE, True, "pětileté dítě platí", ("vek < 6", "vek < 5")),
               verze(JIZDNE, True, "patnáctiletý platí polovinu", ("vek < 15", "vek <= 15")),
               verze(JIZDNE, True, "čtrnáctiletý platí celý lístek", ("vek < 15", "vek < 14")),
               verze(JIZDNE, True, "dospělý platí polovinu", ("return 10", "return 5"))],
        uses=[rule(r"\bassertEqual\s*\(", "Výsledek porovnávej přes self.assertEqual.", "Compare results with self.assertEqual.")],
        hints=[("U kterých věků se cena mění? Chyba o jedničku se jinde neprojeví.", "At which ages does the price change? An off-by-one error shows nowhere else."),
               ("Každá hranice má dvě strany a zaslouží si dva testy. Hranice jsou tu dvě.", "Every boundary has two sides and deserves two tests. There are two boundaries here.")])

    py.write("r15_p4", "tester", ("Napiš: testy s přípravou", "Write: tests with a set-up"),
        s_ukazkou(
            ("Zkoušet objekt, který si něco pamatuje, je těžší. Kdyby si ho testy předávaly, záleželo by na jejich pořadí. Metoda setUp proto před každým testem připraví nový:",
             "Testing an object that remembers something is harder. If the tests passed it to each other, their order would matter. The method setUp therefore prepares a new one before every test:"),
            """
                import unittest

                class TestVaku(unittest.TestCase):
                    def setUp(self):
                        self.vak = ["lano"]

                    def test_pridani(self):
                        self.vak.append("sůl")
                        self.assertEqual(self.vak, ["lano", "sůl"])

                    def test_odebrani(self):
                        self.vak.remove("lano")
                        self.assertEqual(self.vak, [])
            """,
            ("Druhý test dostal nový vak, sůl z prvního v něm není.\n\nOtestuj třídu Nadrz, kterou dodá zkoušečka. Nadrz(objem) je na začátku prázdná.\nstav() vrátí, kolik litrů v ní je.\ndolij(litry) přidá vodu. Když by se nevešla, vyvolá ValueError a nepřidá nic. Naplnit nádrž přesně po okraj je v pořádku.\nvypust(litry) vodu vypustí a vrátí, kolik jí opravdu odteklo. Víc, než v nádrži je, odtéct nemůže.\nTesty piš do třídy TestNadrze. Funkci testy nech být.",
             "The second test got a new bag, the sůl from the first is not in it.\n\nTest the class Nadrz (a water tank), which the tester supplies. Nadrz(objem) is empty at first.\nstav() returns how many litres are in it.\ndolij(litry) adds water. If it would not fit, it raises ValueError and adds nothing. Filling the tank exactly to the brim is fine.\nvypust(litry) lets water out and returns how much really flowed away. No more than there is can flow away.\nWrite the tests in the class TestNadrze. Leave the function testy alone.")),
        entry="testy",
        starter=code("""
            import unittest


            class TestNadrze(unittest.TestCase):
                pass


            def testy():
                spust(TestNadrze)
        """),
        solution=code("""
            import unittest


            class TestNadrze(unittest.TestCase):
                def setUp(self):
                    self.nadrz = Nadrz(10)
                    self.nadrz.dolij(6)

                def test_dolevani_se_scita(self):
                    self.nadrz.dolij(1)
                    self.assertEqual(self.nadrz.stav(), 7)

                def test_presne_po_okraj(self):
                    self.nadrz.dolij(4)
                    self.assertEqual(self.nadrz.stav(), 10)

                def test_preteceni_nic_neprida(self):
                    with self.assertRaises(ValueError):
                        self.nadrz.dolij(5)
                    self.assertEqual(self.nadrz.stav(), 6)

                def test_vypusteni_casti(self):
                    self.assertEqual(self.nadrz.vypust(2), 2)
                    self.assertEqual(self.nadrz.stav(), 4)

                def test_vypusteni_vic_nez_je(self):
                    self.assertEqual(self.nadrz.vypust(9), 6)
                    self.assertEqual(self.nadrz.stav(), 0)


            def testy():
                spust(TestNadrze)
        """),
        tests=[verze(NADRZ, False, "správná nádrž", videt=True),
               verze(NADRZ, True, "dolévání přepíše stav", ("self._voda += litry", "self._voda = litry"), videt=True),
               verze(NADRZ, True, "po okraj už nenaplní", ("+ litry > self.objem", "+ litry >= self.objem")),
               verze(NADRZ, True, "přetečení nádrž naplní", ('raise ValueError("přeteče")', 'self._voda = self.objem\n            raise ValueError("přeteče")')),
               verze(NADRZ, True, "přetečení projde mlčky", ('raise ValueError("přeteče")', "return")),
               verze(NADRZ, True, "vypuštění hlásí, co se žádalo", ("return odteklo", "return litry")),
               verze(NADRZ, True, "vypuštění vodu neubere", ("self._voda -= odteklo", "pass"))],
        uses=[rule(r"\bdef\s+setUp\s*\(", "Nádrž připrav v metodě setUp.", "Prepare the tank in the method setUp.")],
        hints=[("Projdi popis větu po větě a ke každé napiš jeden test. Co musí platit po výjimce?", "Go through the description sentence by sentence and write one test for each. What must hold after an exception?"),
               ("Nádrž, která je v setUp napůl plná, ušetří první řádek skoro každého testu. U vypuštění zkontroluj vrácenou hodnotu i stav.", "A tank that is half full in setUp saves the first line of almost every test. For letting water out check both the returned value and the state.")])

    vypis = ('Start stroje\nTraceback (most recent call last):\n  File "main.py", line 9, in <module>\n    main()\n  File "kola.py", line 4, in otoc\n    return 1 / zuby\n'
             "ZeroDivisionError: division by zero\nStroj běží dál\n")
    py.program("r15_p5", "inspector", ("Navrhni: rozbor poruch", "Design: the fault report"),
        ("Kontrolor má z celého dne výpis stroje. Mezi obyčejnými řádky jsou v něm i výpisy výjimek a on chce vědět, co se kazí nejčastěji. Čti řádky do konce vstupu. Porucha začíná řádkem, který začíná slovem Traceback, a končí prvním dalším řádkem, který nezačíná mezerou a není prázdný. Ten říká, co se stalo, třeba:\n\nTraceback (most recent call last):\n  File \"main.py\", line 9, in <module>\n    main()\n  File \"kola.py\", line 4, in otoc\n    return 1 / zuby\nZeroDivisionError: division by zero\n\nDruh poruchy je text před první dvojtečkou (když dvojtečka chybí, celý řádek). Místo poruchy je soubor a číslo řádku z posledního řádku File, tady kola.py:4. Řádky File začínají dvěma mezerami.\nVypiš „Poruch: N“, potom každý druh jako „druh: kolikrát“ od nejčastějšího, při shodě podle abecedy, a nakonec „Nejčastější místo: soubor:řádek“, při shodě to, které se pokazilo dřív. Když žádná porucha nenastala, vypiš jen „Poruch: 0“. Řádky mimo poruchy přeskoč.",
         "The inspector has the machine's log for the whole day. Among ordinary lines it holds tracebacks and he wants to know what breaks most often. Read lines until the end of the input. A fault starts with a line beginning with the word Traceback and ends with the first following line that does not start with a space and is not empty. That line says what happened, for example:\n\nTraceback (most recent call last):\n  File \"main.py\", line 9, in <module>\n    main()\n  File \"kola.py\", line 4, in otoc\n    return 1 / zuby\nZeroDivisionError: division by zero\n\nThe kind of fault is the text before the first colon (the whole line if there is no colon). The place of the fault is the file and the line number from the last File line, here kola.py:4. File lines start with two spaces.\nPrint “Poruch: N”, then every kind as “kind: count” from the most frequent, ties alphabetically, and finally “Nejčastější místo: file:line”, on a tie the one that broke earlier. If no fault happened, print only “Poruch: 0”. Skip lines outside faults."),
        starter=PRAZDNY,
        solution=code("""
            from collections import Counter


            def misto(radek):
                _, soubor, zbytek = radek.split('"')
                return f"{soubor}:{zbytek.split(',')[1].split()[1]}"


            def poruchy(radky):
                \"\"\"Dvojice (druh, místo) v pořadí, v jakém nastaly.\"\"\"
                nalezene = []
                posledni = None
                for radek in radky:
                    if radek.startswith("Traceback"):
                        posledni = "?"
                    elif posledni is None or not radek.strip():
                        continue
                    elif radek.startswith("  File "):
                        posledni = misto(radek)
                    elif not radek.startswith(" "):
                        nalezene.append((radek.split(":")[0], posledni))
                        posledni = None
                return nalezene


            def precti_radky():
                radky = []
                while True:
                    try:
                        radky.append(input())
                    except EOFError:
                        return radky


            def main():
                nalezene = poruchy(precti_radky())
                print("Poruch:", len(nalezene))
                druhy = Counter(druh for druh, _ in nalezene)
                for druh, kolikrat in sorted(druhy.items(), key=lambda dvojice: (-dvojice[1], dvojice[0])):
                    print(f"{druh}: {kolikrat}")
                mista = Counter(kde for _, kde in nalezene)
                for kde, _ in mista.most_common(1):
                    print("Nejčastější místo:", kde)


            if __name__ == "__main__":
                main()
        """),
        tests=[io(vypis, "Poruch: 1\nZeroDivisionError: 1\nNejčastější místo: kola.py:4\n"),
               io("Start\nChyba: jen obyčejný řádek\n", "Poruch: 0\n"),
               io('Traceback (most recent call last):\n  File "a.py", line 12, in f\n    x = d["k: v"]\nKeyError: \'k: v\'\n' * 2 + vypis,
                  "Poruch: 3\nKeyError: 2\nZeroDivisionError: 1\nNejčastější místo: a.py:12\n", False),
               io("", "Poruch: 0\n", False),
               io('Traceback (most recent call last):\n  File "b.py", line 3, in g\n    raise Stop\nStop\nTraceback (most recent call last):\n  File "a.py", line 7, in h\n\n    assert x\nAssertionError\n  File "x.py", line 1, in y\n',
                  "Poruch: 2\nAssertionError: 1\nStop: 1\nNejčastější místo: b.py:3\n", False)],
        max_steps=60000,
        hints=[("Program si při čtení musí pamatovat, jestli je zrovna uvnitř poruchy. Co přesně ten stav mění?", "While reading, the program must remember whether it is inside a fault right now. What exactly changes that state?"),
               ("Odděl rozbor od výpisu: jedna funkce z řádků udělá seznam poruch, druhá v něm počítá. Zkusit ji pak jde i bez vstupu.", "Separate parsing from printing: one function turns lines into a list of faults, another counts in it. You can then try it without any input.")])


# ---------------------------------------------------------------- 16: Akademie Pythonu

def akademie(py):
    py.write("r16_p2", "lecturer", ("Napiš: sloupce na míru", "Write: columns made to measure"),
        s_ukazkou(
            ("Docent vypisuje tabulku s pevnou šířkou sloupců a dlouhá jména ji rozhodí. Šířka ale nemusí být v kódu napsaná číslem, může být v proměnné:",
             "The lecturer prints a table with fixed column widths and long names break it. But the width need not be a number written in the code, it can come from a variable:"),
            """
                sirka = 6
                print("led".ljust(sirka) + "|")
                print("7".rjust(sirka) + "|")
                print(f"{'led':<{sirka}}|{7:>{sirka}}|")
            """,
            ("ljust doplní mezery vpravo, rjust vlevo. Poslední řádek dělá obojí najednou: šířka je ve složených závorkách uvnitř zápisu, takže vyjde „led   |     7|“. Nejdelší délku najde max. Pro prázdný seznam potřebuje náhradu: max([], default=0) je 0.\n\nFunkce tabulka(zapisy) dostane seznam [jméno, předmět, body] a vrátí seznam řádků. Jméno i předmět jsou zarovnané vlevo, body vpravo a každý sloupec je přesně tak široký jako jeho nejdelší údaj. Mezi sloupci je jedna mezera.",
             "ljust adds spaces on the right, rjust on the left. The last line does both at once: the width sits in braces inside the format, giving “led   |     7|”. max finds the greatest length. For an empty list it needs a substitute: max([], default=0) is 0.\n\nThe function tabulka(zapisy) receives a list of [name, subject, points] and returns a list of lines. The name and the subject are aligned left, the points right, and every column is exactly as wide as its longest item. There is one space between columns.")),
        entry="tabulka",
        starter=code("""
            def tabulka(zapisy):
                pass
        """),
        solution=code("""
            def sirka(texty):
                return max((len(text) for text in texty), default=0)


            def tabulka(zapisy):
                jmena = sirka(jmeno for jmeno, _, _ in zapisy)
                predmety = sirka(predmet for _, predmet, _ in zapisy)
                cisla = sirka(str(body) for _, _, body in zapisy)
                return [f"{jmeno:<{jmena}} {predmet:<{predmety}} {body:>{cisla}}" for jmeno, predmet, body in zapisy]
        """),
        tests=[show([[["Eva", "runy", 9], ["Bořek", "led", 100]]], ["Eva   runy   9", "Bořek led  100"]),
               show([[["Ota", "alchymie", 5]]], ["Ota alchymie 5"]),
               hide([[]], [], "prázdná tabulka"),
               hide([[["A", "b", 10], ["Maxmiliána", "bylinkářství", 7]]], ["A          b            10", "Maxmiliána bylinkářství  7"], "dlouhá jména"),
               hide([[["Jan", "x", -5], ["Jan", "yy", 0]]], ["Jan x  -5", "Jan yy  0"], "záporné body")],
        hints=[("Než vypíšeš první řádek, musíš znát všechny. Které tři šířky zjistíš předem?", "Before you print the first line you must know them all. Which three widths do you find out in advance?"),
               ("Šířka čísla je délka jeho textu. Třikrát stejný výpočet si zaslouží malou funkci.", "The width of a number is the length of its text. The same calculation three times deserves a small function.")])

    py.write("r16_p3", "student", ("Napiš: karta studentky", "Write: the student's card"),
        s_ukazkou(
            ("Studentka si vede kartu kouzel jako text, aby ji mohla poslat. Pro data v textu se používá formát JSON a modul json ho čte i píše:",
             "The student keeps her spell card as a text so that she can send it. JSON is the usual format for data in a text and the json module both reads and writes it:"),
            """
                import json

                data = json.loads('{"sova": [1, 2]}')
                print(data["sova"][0])
                print(json.dumps({"mlýn": 2, "ok": True}))
                print(json.dumps({"mlýn": 2, "ok": True}, ensure_ascii=False))
            """,
            ("loads udělá z textu slovníky a seznamy, dumps naopak text. Vypíše 1, potom {\"ml\\u00fdn\": 2, \"ok\": true} a nakonec {\"mlýn\": 2, \"ok\": true}. Bez ensure_ascii=False se písmena s háčky a čárkami zapíšou jako kódy.\n\nKarta je text jako {\"jmeno\": \"Žofie\", \"kouzla\": {\"led\": 3}, \"celkem\": 3}. Funkce pridej_kouzlo(karta, nazev, sila) přidá kouzlo a vrátí novou kartu jako text. Známému kouzlu jen přepíše sílu. Celkem je součet sil všech kouzel. Pořadí údajů i česká písmena zachovej.",
             "loads turns a text into dictionaries and lists, dumps does the opposite. It prints 1, then {\"ml\\u00fdn\": 2, \"ok\": true} and finally {\"mlýn\": 2, \"ok\": true}. Without ensure_ascii=False accented letters are written as codes.\n\nThe card is a text such as {\"jmeno\": \"Žofie\", \"kouzla\": {\"led\": 3}, \"celkem\": 3}. The function pridej_kouzlo(karta, nazev, sila) adds a spell and returns the new card as a text. For a known spell it only rewrites the power. celkem is the sum of the powers of all spells. Keep the order of the items and the accented letters.")),
        entry="pridej_kouzlo",
        starter=code("""
            def pridej_kouzlo(karta, nazev, sila):
                pass
        """),
        solution=code("""
            import json


            def pridej_kouzlo(karta, nazev, sila):
                data = json.loads(karta)
                data["kouzla"][nazev] = sila
                data["celkem"] = sum(data["kouzla"].values())
                return json.dumps(data, ensure_ascii=False)
        """),
        tests=[show(['{"jmeno": "Žofie", "kouzla": {"led": 3}, "celkem": 3}', "oheň", 5], '{"jmeno": "Žofie", "kouzla": {"led": 3, "oheň": 5}, "celkem": 8}'),
               show(['{"jmeno": "Eva", "kouzla": {}, "celkem": 0}', "led", 2], '{"jmeno": "Eva", "kouzla": {"led": 2}, "celkem": 2}'),
               hide(['{"jmeno": "Ota", "kouzla": {"štít": 4, "led": 1}, "celkem": 5}', "štít", 1], '{"jmeno": "Ota", "kouzla": {"štít": 1, "led": 1}, "celkem": 2}', "známé kouzlo"),
               hide(['{"celkem": 9, "kouzla": {"a": 9}, "jmeno": "Řehoř"}', "příliv", 0], '{"celkem": 9, "kouzla": {"a": 9, "příliv": 0}, "jmeno": "Řehoř"}', "jiné pořadí údajů")],
        uses=[rule(r"\bjson\b", "Text čti a piš modulem json.", "Read and write the text with the json module.")],
        hints=[("Text sám neupravuj. Udělej z něj data, změň je a teprve potom z nich udělej zase text.", "Do not edit the text itself. Turn it into data, change them and only then turn them into a text again."),
               ("Slovník si pamatuje pořadí klíčů. Přepsání hodnoty ho nezmění, nové kouzlo přijde na konec.", "A dictionary remembers the order of its keys. Rewriting a value does not change it, a new spell goes to the end.")])

    py.modify("r16_p4", "examiner", ("Uprav: příkazy, které se přihlásí samy", "Modify: commands that sign up themselves"),
        s_ukazkou(
            ("Zkoušející přidává do svého pomocníka příkazy a dlouhá funkce s podmínkami mu přerůstá přes hlavu. Pomůže dekorátor s parametrem. Je to funkce, která dostane parametr a vrátí teprve ten pravý dekorátor:",
             "The examiner keeps adding commands to his helper and the long function full of conditions is getting out of hand. A decorator with a parameter helps. It is a function that takes the parameter and returns the actual decorator:"),
            """
                def podpis(autor):
                    def oznac(funkce):
                        funkce.autor = autor
                        return funkce
                    return oznac

                @podpis("Eva")
                def soucet(a, b):
                    return a + b

                print(soucet.autor, soucet(2, 3))
            """,
            ("Vypíše Eva 5. Dekorátor tu funkci nezměnil, jen si o ní něco poznamenal a vrátil ji. Takovou poznámkou může být i zápis do slovníku.\n\nNapiš dekorátor prikaz(slovo), který funkci zapíše do slovníku PRIKAZY pod daným slovem. Každý příkaz pak bude samostatná funkce s @prikaz(…) a funkce odpovez ho jen najde ve slovníku. Dosavadní příkazy soucet a pozpatku musí fungovat dál. Přidej „nejvic číslo číslo …“, které vrátí největší z čísel jako text, a „pomoc“, které vrátí slova všech příkazů podle abecedy oddělená čárkou a mezerou. Na neznámé slovo odpověz jako dosud.",
             "It prints Eva 5. The decorator did not change the function, it only noted something about it and returned it. Writing it into a dictionary can be such a note too.\n\nWrite the decorator prikaz(slovo) that records a function in the dictionary PRIKAZY under the given word. Every command then becomes a separate function with @prikaz(…) and the function odpovez only finds it in the dictionary. The existing commands soucet and pozpatku must keep working. Add “nejvic number number …”, which returns the largest of the numbers as a text, and “pomoc”, which returns the words of all commands alphabetically, separated by a comma and a space. Answer an unknown word as before.")),
        entry="rozhovor",
        starter=code("""
            def odpovez(radek):
                slovo, *udaje = radek.split()
                if slovo == "soucet":
                    return str(sum(int(udaj) for udaj in udaje))
                if slovo == "pozpatku":
                    return " ".join(reversed(udaje))
                return f"neznám {slovo}"


            def rozhovor(radky):
                return [odpovez(radek) for radek in radky]
        """),
        solution=code("""
            PRIKAZY = {}


            def prikaz(slovo):
                def zapis(funkce):
                    PRIKAZY[slovo] = funkce
                    return funkce

                return zapis


            @prikaz("soucet")
            def soucet(udaje):
                return str(sum(int(udaj) for udaj in udaje))


            @prikaz("pozpatku")
            def pozpatku(udaje):
                return " ".join(reversed(udaje))


            @prikaz("nejvic")
            def nejvic(udaje):
                return str(max(int(udaj) for udaj in udaje))


            @prikaz("pomoc")
            def pomoc(udaje):
                return ", ".join(sorted(PRIKAZY))


            def odpovez(radek):
                slovo, *udaje = radek.split()
                if slovo not in PRIKAZY:
                    return f"neznám {slovo}"
                return PRIKAZY[slovo](udaje)


            def rozhovor(radky):
                return [odpovez(radek) for radek in radky]
        """),
        tests=[show([["soucet 2 3", "pozpatku dub lípa", "nejvic 4 11 9"]], ["5", "lípa dub", "11"]),
               show([["pomoc", "tanec 3"]], ["nejvic, pomoc, pozpatku, soucet", "neznám tanec"]),
               hide([[]], [], "ticho"), hide([["soucet", "pozpatku"]], ["0", ""], "příkaz bez údajů"),
               hide([["nejvic -7 -3", "nejvic 5", "soucet -1 1"]], ["-3", "5", "0"], "záporná čísla")],
        uses=[rule(r"(?:@\s*prikaz\s*\([\s\S]*){4}", "Každý ze čtyř příkazů přihlas dekorátorem @prikaz(…).", "Sign up each of the four commands with the decorator @prikaz(…).")],
        hints=[("V příkladu dekorátor zapsal poznámku k funkci. Kam má svou poznámku zapsat prikaz?", "In the example the decorator wrote a note to the function. Where should prikaz write its note?"),
               ("Všechny příkazy musí přijímat totéž, třeba seznam údajů. Jen tak je odpovez zavolá stejně, i když neví, který to je.", "All commands must accept the same thing, such as the list of items. Only then can odpovez call them alike without knowing which one it is.")])

    py.program("r16_p5", "student", ("Navrhni: rozvrh učeben", "Design: the classroom timetable"),
        ("Studentka plánuje přednášky a dvě se jí pořád potkávají v jedné učebně. Čti řádky do konce vstupu, každý má tvar „učebna od do předmět“. Hodiny jsou celá čísla 0 až 24 a od je menší než do. Řádky jsou vždy správně zapsané.\nPřednášku přijmi, jen když se v učebně nekryje s žádnou už přijatou. Jedna smí začít přesně v hodinu, kdy jiná končí. Když se kryje, vypiš hned „Kolize: předmět s předmětem“, kde druhý je ten přijatý, který začíná nejdřív, a novou přednášku vynech.\nNakonec vypiš rozvrh, učebny podle abecedy a v nich přednášky podle začátku. Na řádku je učebna doplněná mezerami na délku nejdelšího jména učebny v rozvrhu, mezera, hodiny jako „ 8-10“ (každé číslo zarovnané vpravo na dva znaky), mezera a předmět. Poslední řádek je „Hodin celkem: N“.\n\nPříklad: „věž 8 10 runy“, „věž 9 11 led“ a „aula 10 12 hvězdy“ dají\n\nKolize: led s runy\naula 10-12 hvězdy\nvěž   8-10 runy\nHodin celkem: 4",
         "The student plans lectures and two of them keep meeting in one classroom. Read lines until the end of the input, each has the shape “room from to subject”. Hours are whole numbers 0 to 24 and from is less than to. Lines are always well formed.\nAccept a lecture only if it does not overlap any accepted one in that room. One may start exactly at the hour another ends. If it overlaps, print at once “Kolize: subject s subject”, where the second is the accepted one that starts earliest, and leave the new lecture out.\nFinally print the timetable, rooms alphabetically and lectures within them by their start. A line holds the room padded with spaces to the length of the longest room name in the timetable, a space, the hours as “ 8-10” (each number right-aligned to two characters), a space and the subject. The last line is “Hodin celkem: N”.\n\nExample: “věž 8 10 runy”, “věž 9 11 led” and “aula 10 12 hvězdy” give\n\nKolize: led s runy\naula 10-12 hvězdy\nvěž   8-10 runy\nHodin celkem: 4"),
        starter=PRAZDNY,
        solution=code("""
            from collections import defaultdict
            from dataclasses import dataclass


            @dataclass(frozen=True, order=True)
            class Prednaska:
                od: int
                do: int
                predmet: str

                def kryje(self, jina):
                    return self.od < jina.do and jina.od < self.do


            class Rozvrh:
                def __init__(self):
                    self.ucebny = defaultdict(list)

                def zarad(self, ucebna, nova):
                    \"\"\"Vrátí přednášku, která překáží, nebo None.\"\"\"
                    kolize = [prednaska for prednaska in self.ucebny[ucebna] if prednaska.kryje(nova)]
                    if kolize:
                        return min(kolize)
                    self.ucebny[ucebna].append(nova)
                    return None

                def radky(self):
                    sirka = max((len(ucebna) for ucebna in self.ucebny), default=0)
                    for ucebna, prednasky in sorted(self.ucebny.items()):
                        for p in sorted(prednasky):
                            yield f"{ucebna:<{sirka}} {p.od:>2}-{p.do:>2} {p.predmet}"

                def hodin(self):
                    return sum(p.do - p.od for prednasky in self.ucebny.values() for p in prednasky)


            def vstup():
                while True:
                    try:
                        yield input()
                    except EOFError:
                        return


            def main():
                rozvrh = Rozvrh()
                for radek in vstup():
                    ucebna, od, do, predmet = radek.split()
                    prekazi = rozvrh.zarad(ucebna, Prednaska(int(od), int(do), predmet))
                    if prekazi:
                        print(f"Kolize: {predmet} s {prekazi.predmet}")
                for radek in rozvrh.radky():
                    print(radek)
                print("Hodin celkem:", rozvrh.hodin())


            if __name__ == "__main__":
                main()
        """),
        tests=[io("věž 8 10 runy\nvěž 9 11 led\naula 10 12 hvězdy\n", "Kolize: led s runy\naula 10-12 hvězdy\nvěž   8-10 runy\nHodin celkem: 4\n"),
               io("aula 10 12 a\naula 8 10 b\naula 12 13 c\naula 0 24 d\n", "Kolize: d s b\naula  8-10 b\naula 10-12 a\naula 12-13 c\nHodin celkem: 5\n"),
               io("", "Hodin celkem: 0\n", False),
               io("B 9 10 x\nA 9 10 x\nB 9 10 x\nB 0 9 y\n", "Kolize: x s x\nA  9-10 x\nB  0- 9 y\nB  9-10 x\nHodin celkem: 11\n", False),
               io("sklep 5 6 pavouci\nknihovna 5 20 čtení\nknihovna 6 7 spánek\nknihovna 19 21 ticho\nknihovna 20 21 ticho\n",
                  "Kolize: spánek s čtení\nKolize: ticho s čtení\nknihovna  5-20 čtení\nknihovna 20-21 ticho\nsklep     5- 6 pavouci\nHodin celkem: 17\n", False)],
        max_steps=60000,
        hints=[("Kdy se dvě přednášky nekryjí? Je to jednodušší otázka než kdy ano.", "When do two lectures not overlap? That is an easier question than when they do."),
               ("Odděl tři věci: přednáška pozná, jestli se kryje s jinou, rozvrh rozhodne, co přijme, a výpis se stará jen o šířky.", "Separate three things: a lecture knows whether it overlaps another, the timetable decides what to accept and the printing cares only about widths.")])


# ---------------------------------------------------------------- 17: Mistrovské dílo, Půjčovna v sedmi krocích

HARNESS = code('''
    """Zkouška evidence. Tenhle soubor je hotový, piš do evidence.py."""
    from evidence import ChybaPujcovny, Kniha, Naradi, Pujcovna

    DRUHY = {"naradi": Naradi, "kniha": Kniha}


    def zkouska(kroky):
        pujcovna = Pujcovna()
        odpovedi = []
        for krok, *udaje in kroky:
            try:
                if krok == "pridej":
                    druh, nazev = udaje
                    odpovedi.append(pujcovna.pridej(DRUHY[druh](nazev)))
                elif krok == "pujc":
                    odpovedi.append(pujcovna.pujc(*udaje))
                elif krok == "vrat":
                    odpovedi.append(pujcovna.vrat(*udaje))
                else:
                    odpovedi.append(pujcovna.pujcene())
            except ChybaPujcovny as chyba:
                odpovedi.append(f"Chyba: {chyba}")
        return odpovedi
''')

EVIDENCE = code('''
    """Věci, výpůjčky a pravidla půjčovny. O příkazech a souborech nic neví."""
    from abc import ABC, abstractmethod
    from dataclasses import dataclass


    class ChybaPujcovny(Exception):
        """Zpráva je určená člověku u pultu."""


    @dataclass(frozen=True)
    class Vec(ABC):
        nazev: str

        @abstractmethod
        def lhuta(self) -> int: ...

        @abstractmethod
        def pokuta(self, dni: int) -> int: ...


    @dataclass(frozen=True)
    class Naradi(Vec):
        def lhuta(self):
            return 7

        def pokuta(self, dni):
            return 5 * dni


    @dataclass(frozen=True)
    class Kniha(Vec):
        def lhuta(self):
            return 21

        def pokuta(self, dni):
            return min(dni, 10)


    @dataclass(frozen=True)
    class Vypujcka:
        kdo: str
        od: int
        termin: int


    class Pujcovna:
        def __init__(self):
            self.veci = {}
            self.vypujcky = {}

        def pridej(self, vec):
            if vec.nazev in self.veci:
                raise ChybaPujcovny("už existuje")
            self.veci[vec.nazev] = vec

        def pujc(self, nazev, kdo, den):
            vec = self._najdi(nazev)
            if nazev in self.vypujcky:
                raise ChybaPujcovny("je půjčená")
            termin = den + vec.lhuta()
            self.vypujcky[nazev] = Vypujcka(kdo, den, termin)
            return termin

        def vrat(self, nazev, den):
            vec = self._najdi(nazev)
            if nazev not in self.vypujcky:
                raise ChybaPujcovny("není půjčená")
            vypujcka = self.vypujcky[nazev]
            if den < vypujcka.od:
                raise ChybaPujcovny("špatný den")
            del self.vypujcky[nazev]
            zpozdeni = den - vypujcka.termin
            return vec.pokuta(zpozdeni) if zpozdeni > 0 else 0

        def pujcene(self):
            seznam = [(nazev, v.kdo, v.termin) for nazev, v in self.vypujcky.items()]
            return sorted(seznam, key=lambda polozka: (polozka[2], polozka[0]))

        def _najdi(self, nazev):
            if nazev not in self.veci:
                raise ChybaPujcovny("neznámá věc")
            return self.veci[nazev]
''')

ZKOUSKY = code('''
    """Zkoušky evidence. Funkci spust nech, testy piš do třídy."""
    import unittest

    from evidence import ChybaPujcovny, Kniha, Naradi, Pujcovna


    class TestPujcovny(unittest.TestCase):
        def setUp(self):
            self.pujcovna = Pujcovna()
            self.pujcovna.pridej(Naradi("pila"))

        def test_termin_naradi(self):
            self.assertEqual(self.pujcovna.pujc("pila", "Eva", 1), 8)


    def spust(trida=TestPujcovny):
        """Spustí všechny metody test_…, první neúspěch skončí výjimkou."""
        for jmeno in dir(trida):
            if jmeno.startswith("test_"):
                zkouska = trida()
                zkouska.setUp()
                getattr(zkouska, jmeno)()
''')

HOTOVE_ZKOUSKY = zmena(ZKOUSKY, ('''        self.pujcovna.pridej(Naradi("pila"))
''', '''        self.pujcovna.pridej(Naradi("pila"))
        self.pujcovna.pridej(Kniha("atlas"))
'''), ('''        self.assertEqual(self.pujcovna.pujc("pila", "Eva", 1), 8)
''', '''        self.assertEqual(self.pujcovna.pujc("pila", "Eva", 1), 8)

    def test_termin_knihy(self):
        self.assertEqual(self.pujcovna.pujc("atlas", "Eva", 1), 22)

    def test_vcas_je_bez_pokuty(self):
        self.pujcovna.pujc("pila", "Eva", 1)
        self.assertEqual(self.pujcovna.vrat("pila", 8), 0)

    def test_den_po_terminu(self):
        self.pujcovna.pujc("pila", "Eva", 1)
        self.assertEqual(self.pujcovna.vrat("pila", 9), 5)

    def test_pokuta_za_knihu_ma_strop(self):
        self.pujcovna.pujc("atlas", "Eva", 1)
        self.assertEqual(self.pujcovna.vrat("atlas", 99), 10)

    def test_vracena_vec_je_volna(self):
        self.pujcovna.pujc("pila", "Eva", 1)
        self.pujcovna.vrat("pila", 1)
        self.assertEqual(self.pujcovna.pujcene(), [])
        self.assertEqual(self.pujcovna.pujc("pila", "Ota", 2), 9)

    def test_pujcena_zustane_prvnimu(self):
        self.pujcovna.pujc("pila", "Eva", 1)
        with self.assertRaises(ChybaPujcovny):
            self.pujcovna.pujc("pila", "Ota", 2)
        self.assertEqual(self.pujcovna.pujcene(), [("pila", "Eva", 8)])

    def test_vraceni_pred_pujcenim(self):
        self.pujcovna.pujc("pila", "Eva", 5)
        with self.assertRaises(ChybaPujcovny):
            self.pujcovna.vrat("pila", 4)
        self.assertEqual(self.pujcovna.pujcene(), [("pila", "Eva", 12)])

    def test_stejny_nazev_dvakrat(self):
        with self.assertRaises(ChybaPujcovny):
            self.pujcovna.pridej(Kniha("pila"))

    def test_seznam_podle_terminu(self):
        self.pujcovna.pujc("atlas", "Eva", 1)
        self.pujcovna.pujc("pila", "Ota", 3)
        self.assertEqual(self.pujcovna.pujcene(), [("pila", "Ota", 10), ("atlas", "Eva", 22)])
'''))

HARNESS_TESTY = zmena(HARNESS, ("Naradi, Pujcovna\n", "Naradi, Pujcovna\nimport zkousky\n")) + "\n\n" + code("""
    def testy():
        zkousky.spust()
""")

# Krok 3: příkazy ze vstupu. Podmínky jsou schválně v jedné řadě, uklidí je krok 7.
MAIN_PRIKAZY = code('''
    """Půjčovna: čte příkazy a vypisuje odpovědi."""
    from evidence import ChybaPujcovny, Kniha, Naradi, Pujcovna

    POCTY = {"naradi": 1, "kniha": 1, "pujc": 3, "vrat": 2, "seznam": 0}


    def cislo(text):
        if not text.isdecimal():
            raise ChybaPujcovny("příkaz")
        return int(text)


    class Pult:
        def __init__(self):
            self.pujcovna = Pujcovna()

        def proved(self, radek):
            prikaz, *udaje = radek.split()
            if len(udaje) != POCTY.get(prikaz):
                raise ChybaPujcovny("příkaz")
            if prikaz == "naradi":
                self.pujcovna.pridej(Naradi(*udaje))
            elif prikaz == "kniha":
                self.pujcovna.pridej(Kniha(*udaje))
            elif prikaz == "pujc":
                nazev, kdo, den = udaje
                print("Do dne", self.pujcovna.pujc(nazev, kdo, cislo(den)))
            elif prikaz == "vrat":
                pokuta = self.pujcovna.vrat(udaje[0], cislo(udaje[1]))
                print(f"Pokuta: {pokuta}" if pokuta else "V pořádku")
            elif prikaz == "seznam":
                self.seznam()

        def seznam(self):
            pujcene = self.pujcovna.pujcene()
            if not pujcene:
                print("Nic není půjčené")
            for nazev, kdo, termin in pujcene:
                print(f"{nazev}: {kdo} do dne {termin}")

        def souhrn(self):
            print(f"Věcí: {len(self.pujcovna.veci)}, půjčeno: {len(self.pujcovna.vypujcky)}")


    def radky():
        while True:
            try:
                yield input()
            except EOFError:
                return


    def main():
        pult = Pult()
        for radek in radky():
            if not radek.strip():
                continue
            try:
                pult.proved(radek)
            except ChybaPujcovny as chyba:
                print("Chyba:", chyba)
        pult.souhrn()


    if __name__ == "__main__":
        main()
''')

# Krok 4: ukládání do JSON.
ULOZISTE_KOSTRA = code('''
    """Ukládání půjčovny do souborů."""
''')

EVIDENCE_DRUHY = zmena(EVIDENCE, ('''@dataclass(frozen=True)
class Vypujcka:
''', '''DRUHY = {"naradi": Naradi, "kniha": Kniha}


def druh(vec):
    return next(jmeno for jmeno, trida in DRUHY.items() if isinstance(vec, trida))


@dataclass(frozen=True)
class Vypujcka:
'''))

ULOZISTE_JSON = code('''
    """Ukládání půjčovny do souborů."""
    import json
    from dataclasses import asdict

    from evidence import DRUHY, ChybaPujcovny, Pujcovna, Vypujcka, druh


    def uloz(pujcovna, soubor):
        data = {
            "veci": [{"druh": druh(vec), "nazev": vec.nazev} for vec in pujcovna.veci.values()],
            "vypujcky": {nazev: asdict(vypujcka) for nazev, vypujcka in pujcovna.vypujcky.items()},
        }
        with open(soubor, "w", encoding="utf-8") as vystup:
            vystup.write(json.dumps(data, ensure_ascii=False, indent=2))


    def precti(soubor):
        try:
            with open(soubor, encoding="utf-8") as vstup:
                return vstup.read()
        except FileNotFoundError:
            raise ChybaPujcovny("soubor není") from None


    def nacti(soubor):
        data = json.loads(precti(soubor))
        pujcovna = Pujcovna()
        for zaznam in data["veci"]:
            pujcovna.pridej(DRUHY[zaznam["druh"]](zaznam["nazev"]))
        for nazev, udaje in data["vypujcky"].items():
            pujcovna.vypujcky[nazev] = Vypujcka(**udaje)
        return pujcovna
''')

MAIN_JSON = zmena(MAIN_PRIKAZY,
    ("from evidence import", "import uloziste\nfrom evidence import"),
    ('"seznam": 0}', '"seznam": 0, "uloz": 1, "nacti": 1}'),
    ('''            self.seznam()
''', '''            self.seznam()
        elif prikaz == "uloz":
            uloziste.uloz(self.pujcovna, udaje[0])
            print("Uloženo")
        elif prikaz == "nacti":
            self.pujcovna = uloziste.nacti(udaje[0])
            print("Načteno")
'''))

# Krok 5: tabulka CSV a poškozený soubor.
ULOZISTE_CSV = zmena(ULOZISTE_JSON,
    ("import json\n", "import csv\nimport json\n"),
    ('''    data = json.loads(precti(soubor))
    pujcovna = Pujcovna()
    for zaznam in data["veci"]:
        pujcovna.pridej(DRUHY[zaznam["druh"]](zaznam["nazev"]))
    for nazev, udaje in data["vypujcky"].items():
        pujcovna.vypujcky[nazev] = Vypujcka(**udaje)
    return pujcovna
''', '''    text = precti(soubor)
    pujcovna = Pujcovna()
    try:
        data = json.loads(text)
        for zaznam in data["veci"]:
            pujcovna.pridej(DRUHY[zaznam["druh"]](zaznam["nazev"]))
        for nazev, udaje in data["vypujcky"].items():
            pujcovna.vypujcky[nazev] = Vypujcka(**udaje)
    except (ValueError, KeyError, TypeError):
        raise ChybaPujcovny("poškozený soubor") from None
    return pujcovna


def export(pujcovna, soubor):
    with open(soubor, "w", encoding="utf-8", newline="") as vystup:
        tabulka = csv.writer(vystup)
        tabulka.writerow(["nazev", "druh", "kdo", "termin"])
        for nazev, vec in sorted(pujcovna.veci.items()):
            vypujcka = pujcovna.vypujcky.get(nazev)
            tabulka.writerow([nazev, druh(vec), vypujcka.kdo if vypujcka else "", vypujcka.termin if vypujcka else ""])
'''))

MAIN_CSV = zmena(MAIN_JSON,
    ('"nacti": 1}', '"nacti": 1, "export": 1, "ukaz": 1}'),
    ('''            print("Načteno")
''', '''            print("Načteno")
        elif prikaz == "export":
            uloziste.export(self.pujcovna, udaje[0])
            print("Uloženo")
        elif prikaz == "ukaz":
            for radek in uloziste.precti(udaje[0]).splitlines():
                print(radek)
'''))

# Krok 6: krok zpět.
MAIN_ZPET = zmena(MAIN_CSV,
    ('"""Půjčovna: čte příkazy a vypisuje odpovědi."""\n', '"""Půjčovna: čte příkazy a vypisuje odpovědi."""\nfrom copy import deepcopy\n\n'),
    ('"ukaz": 1}\n', '"ukaz": 1, "zpet": 0}\nMENI_STAV = {"naradi", "kniha", "pujc", "vrat", "nacti"}\n'),
    ("        self.pujcovna = Pujcovna()\n", "        self.pujcovna = Pujcovna()\n        self.historie = []\n"),
    ('''    def proved(self, radek):
        prikaz, *udaje = radek.split()
''', '''    def obsluz(self, radek):
        zaloha = deepcopy(self.pujcovna)
        self.proved(radek)
        if radek.split()[0] in MENI_STAV:
            self.historie.append((radek, zaloha))

    def zpet(self):
        if not self.historie:
            raise ChybaPujcovny("není co vrátit")
        radek, self.pujcovna = self.historie.pop()
        print("Vráceno:", " ".join(radek.split()))

    def proved(self, radek):
        prikaz, *udaje = radek.split()
'''),
    ('''                print(radek)

    def seznam''', '''                print(radek)
        elif prikaz == "zpet":
            self.zpet()

    def seznam'''),
    ("            pult.proved(radek)\n", "            pult.obsluz(radek)\n"))

# Krok 7: tabulka příkazů místo řady podmínek, nový druh věci a dlužníci.
EVIDENCE_HRY = zmena(EVIDENCE_DRUHY,
    ('''DRUHY = {"naradi": Naradi, "kniha": Kniha}
''', '''@dataclass(frozen=True)
class Hra(Vec):
    def lhuta(self):
        return 3

    def pokuta(self, dni):
        return 2 * dni * dni


DRUHY = {"naradi": Naradi, "kniha": Kniha, "hra": Hra}
'''),
    ('''    def _najdi(self, nazev):
''', '''    def dluznici(self, den):
        """Trojice (název, kdo, pokuta) věcí po termínu, od nejvyšší pokuty."""
        po_terminu = [(nazev, v.kdo, self.veci[nazev].pokuta(den - v.termin)) for nazev, v in self.vypujcky.items() if den > v.termin]
        return sorted(po_terminu, key=lambda polozka: (-polozka[2], polozka[0]))

    def _najdi(self, nazev):
'''))

PULT = code('''
    """Příkazy u pultu. Nový příkaz je nová metoda s dekorátorem, nic dalšího se nemění."""
    from copy import deepcopy

    import uloziste
    from evidence import DRUHY, ChybaPujcovny, Pujcovna

    PRIKAZY = {}


    def prikaz(jmeno, pocet, meni_stav=False):
        """Přihlásí metodu jako příkaz s daným počtem údajů."""
        def zapis(metoda):
            PRIKAZY[jmeno] = (metoda, pocet, meni_stav)
            return metoda

        return zapis


    def cislo(text):
        if not text.isdecimal():
            raise ChybaPujcovny("příkaz")
        return int(text)


    class Pult:
        def __init__(self):
            self.pujcovna = Pujcovna()
            self.historie = []

        def obsluz(self, radek):
            jmeno, *udaje = radek.split()
            metoda, pocet, meni_stav = PRIKAZY.get(jmeno, (None, None, False))
            if len(udaje) != pocet:
                raise ChybaPujcovny("příkaz")
            zaloha = deepcopy(self.pujcovna) if meni_stav else None
            metoda(self, *udaje)
            if meni_stav:
                self.historie.append((radek, zaloha))

        @prikaz("pujc", 3, meni_stav=True)
        def pujc(self, nazev, kdo, den):
            print("Do dne", self.pujcovna.pujc(nazev, kdo, cislo(den)))

        @prikaz("vrat", 2, meni_stav=True)
        def vrat(self, nazev, den):
            pokuta = self.pujcovna.vrat(nazev, cislo(den))
            print(f"Pokuta: {pokuta}" if pokuta else "V pořádku")

        @prikaz("seznam", 0)
        def seznam(self):
            for nazev, kdo, termin in self.pujcovna.pujcene():
                print(f"{nazev}: {kdo} do dne {termin}")
            if not self.pujcovna.vypujcky:
                print("Nic není půjčené")

        @prikaz("dluznici", 1)
        def dluznici(self, den):
            dluznici = self.pujcovna.dluznici(cislo(den))
            for nazev, kdo, pokuta in dluznici:
                print(f"{nazev}: {kdo} dluží {pokuta}")
            if not dluznici:
                print("Nikdo nedluží")

        @prikaz("uloz", 1)
        def uloz(self, soubor):
            uloziste.uloz(self.pujcovna, soubor)
            print("Uloženo")

        @prikaz("nacti", 1, meni_stav=True)
        def nacti(self, soubor):
            self.pujcovna = uloziste.nacti(soubor)
            print("Načteno")

        @prikaz("export", 1)
        def export(self, soubor):
            uloziste.export(self.pujcovna, soubor)
            print("Uloženo")

        @prikaz("ukaz", 1)
        def ukaz(self, soubor):
            for radek in uloziste.precti(soubor).splitlines():
                print(radek)

        @prikaz("zpet", 0)
        def zpet(self):
            if not self.historie:
                raise ChybaPujcovny("není co vrátit")
            radek, self.pujcovna = self.historie.pop()
            print("Vráceno:", " ".join(radek.split()))

        def souhrn(self):
            print(f"Věcí: {len(self.pujcovna.veci)}, půjčeno: {len(self.pujcovna.vypujcky)}")


    def pridavani(druh):
        def pridej(pult, nazev):
            pult.pujcovna.pridej(DRUHY[druh](nazev))

        return pridej


    # Každý druh věci je zároveň příkaz, který ji přidá.
    for jmeno_druhu in DRUHY:
        prikaz(jmeno_druhu, 1, meni_stav=True)(pridavani(jmeno_druhu))
''')

MAIN_HOTOVY = code('''
    """Půjčovna: čte příkazy a vypisuje odpovědi."""
    from evidence import ChybaPujcovny
    from pult import Pult


    def radky():
        while True:
            try:
                yield input()
            except EOFError:
                return


    def main():
        pult = Pult()
        for radek in radky():
            if not radek.strip():
                continue
            try:
                pult.obsluz(radek)
            except ChybaPujcovny as chyba:
                print("Chyba:", chyba)
        pult.souhrn()


    if __name__ == "__main__":
        main()
''')


def pokazena(popis, *nahrady, videt=False):
    """Hráčovy testy proti evidenci s chybou. Značka stejného souboru nahradí hráčovu evidenci."""
    return check_code(soubory(evidence=zmena(EVIDENCE, *nahrady)), True, popis, videt)


# Co půjčovna umí od třetího kroku, musí umět i ve všech dalších.
STARE_PRIKAZY = [
    io("\n  naradi   hrábě  \n\nvrat hrábě 1\nvrat nic 1\nseznam teď\npujc hrábě Ota 2\nvrat hrábě 1\nvrat hrábě 9\n",
       "Chyba: není půjčená\nChyba: neznámá věc\nChyba: příkaz\nDo dne 9\nChyba: špatný den\nV pořádku\nVěcí: 1, půjčeno: 0\n", False),
    io("kniha z\nnaradi b\nnaradi a\npujc z Eva 1\npujc b Jan 5\npujc a Iva 5\nseznam\npujc z Ota 6\nvrat z 40\n",
       "Do dne 22\nDo dne 12\nDo dne 12\na: Iva do dne 12\nb: Jan do dne 12\nz: Eva do dne 22\nChyba: je půjčená\nPokuta: 10\nVěcí: 3, půjčeno: 2\n", False),
]


def ulozeni(soubor):
    """Uložení a načtení zachová druhy věcí i den půjčení."""
    return io("naradi pila\nkniha žížaly\npujc žížaly Ota 5\nuloz %s\nnaradi navic\nnacti %s\npujc pila Eva 1\nvrat pila 9\nvrat žížaly 4\nvrat žížaly 60\npujc navic Eva 1\n" % (soubor, soubor),
              "Do dne 26\nUloženo\nNačteno\nDo dne 8\nPokuta: 5\nChyba: špatný den\nPokuta: 10\nChyba: neznámá věc\nVěcí: 2, půjčeno: 0\n", False)


def pujcovna(py):
    krok1 = soubory(main=HARNESS, evidence=EVIDENCE)
    krok2 = soubory(main=HARNESS_TESTY, evidence=EVIDENCE, zkousky=HOTOVE_ZKOUSKY)
    krok3 = soubory(main=MAIN_PRIKAZY, evidence=EVIDENCE, zkousky=HOTOVE_ZKOUSKY)
    krok4 = soubory(main=MAIN_JSON, evidence=EVIDENCE_DRUHY, uloziste=ULOZISTE_JSON, zkousky=HOTOVE_ZKOUSKY)
    krok5 = soubory(main=MAIN_CSV, evidence=EVIDENCE_DRUHY, uloziste=ULOZISTE_CSV, zkousky=HOTOVE_ZKOUSKY)
    krok6 = soubory(main=MAIN_ZPET, evidence=EVIDENCE_DRUHY, uloziste=ULOZISTE_CSV, zkousky=HOTOVE_ZKOUSKY)
    krok7 = soubory(main=MAIN_HOTOVY, pult=PULT, evidence=EVIDENCE_HRY, uloziste=ULOZISTE_CSV, zkousky=HOTOVE_ZKOUSKY)

    py.write("r17_p1", "artisan", ("Půjčovna 1: evidence", "Lending desk 1: records"),
        s_ukazkou(
            ("Mistrová Vela otevírá půjčovnu a program pro ni postavíš po malých krocích. Každý další krok otevře tvoje vlastní soubory z minula. Půjčuje se nářadí a knihy: obojí má lhůtu a pokutu, jen každé jinak. Co mají věci společné, popíše abstraktní třída:",
             "Artisan Vela is opening a lending desk and you will build its program in small steps. Every next step opens your own files from the last one. Tools and books are lent: both have a loan period and a fee, only each a different one. An abstract class describes what they share:"),
            """
                from abc import ABC, abstractmethod

                class Tvar(ABC):
                    @abstractmethod
                    def obsah(self): ...

                class Ctverec(Tvar):
                    def __init__(self, strana):
                        self.strana = strana

                    def obsah(self):
                        return self.strana ** 2
            """,
            ("Ctverec(3).obsah() je 9. Tvar() skončí chybou, a stejně tak potomek, který na obsah zapomene.\n\nSoubor main.py je hotový, piš do evidence.py:\nVec(nazev) je abstraktní, s metodami lhuta() a pokuta(dni), kde dni je počet dní po termínu.\nNaradi má lhůtu 7 dní a pokutu 5 za den. Kniha má lhůtu 21 dní a pokutu 1 za den, nejvýš 10.\nPujcovna má metody:\npridej(vec) přidá věc,\npujc(nazev, kdo, den) vrátí termín, tedy den plus lhůtu,\nvrat(nazev, den) vrátí pokutu, včas nebo přesně v termínu 0,\npujcene() vrátí seznam trojic (název, kdo, termín) podle termínu, při shodě podle názvu.\nKdyž něco nejde, vyvolej vlastní výjimku ChybaPujcovny s textem: „už existuje“ (název je obsazený), „neznámá věc“, „je půjčená“, „není půjčená“ nebo „špatný den“ (vrácení dřív, než se půjčilo). Po chybě se nesmí nic změnit.",
             "Ctverec(3).obsah() is 9. Tvar() ends with an error, and so does a child that forgets obsah.\n\nThe file main.py is done, write into evidence.py:\nVec(nazev) is abstract, with the methods lhuta() and pokuta(dni), where dni is the number of days overdue.\nNaradi (a tool) has a loan period of 7 days and a fee of 5 per day. Kniha (a book) has a loan period of 21 days and a fee of 1 per day, at most 10.\nPujcovna has the methods:\npridej(vec) adds an item,\npujc(nazev, kdo, den) returns the due day, which is the day plus the loan period,\nvrat(nazev, den) returns the fee, 0 in time or exactly on the due day,\npujcene() returns a list of triples (name, who, due day) by the due day, ties by the name.\nWhen something is not possible, raise your own exception ChybaPujcovny with the text: “už existuje” (the name is taken), “neznámá věc”, “je půjčená”, “není půjčená” or “špatný den” (returned before it was lent). Nothing may change after an error.")),
        entry="zkouska",
        starter=soubory(main=HARNESS, evidence=code('''
            """Věci, výpůjčky a pravidla půjčovny."""
        ''')),
        solution=krok1,
        tests=[show([[["pridej", "naradi", "pila"], ["pujc", "pila", "Eva", 1], ["vrat", "pila", 10]]], [None, 8, 10]),
               show([[["pridej", "kniha", "atlas"], ["pujc", "atlas", "Ota", 3], ["pujc", "atlas", "Eva", 4], ["pujcene"]]],
                    [None, 24, "Chyba: je půjčená", [["atlas", "Ota", 24]]]),
               hide([[["pridej", "naradi", "a"], ["pridej", "kniha", "a"], ["pujc", "b", "Eva", 1], ["vrat", "b", 1], ["vrat", "a", 1],
                      ["pujc", "a", "Eva", 5], ["vrat", "a", 4], ["pujcene"], ["vrat", "a", 5], ["pujcene"]]],
                    [None, "Chyba: už existuje", "Chyba: neznámá věc", "Chyba: neznámá věc", "Chyba: není půjčená",
                     12, "Chyba: špatný den", [["a", "Eva", 12]], 0, []], "všechny chyby"),
               hide([[["pridej", "kniha", "k"], ["pujc", "k", "E", 0], ["vrat", "k", 21], ["pujc", "k", "E", 0], ["vrat", "k", 22], ["pujc", "k", "E", 0], ["vrat", "k", 99]]],
                    [None, 21, 0, 21, 1, 21, 10], "pokuta za knihu"),
               hide([[["pridej", "naradi", "b"], ["pridej", "naradi", "a"], ["pridej", "kniha", "c"], ["pujc", "c", "Eva", 1], ["pujc", "b", "Ota", 5], ["pujc", "a", "Jan", 5], ["pujcene"]]],
                    [None, None, None, 22, 12, 12, [["a", "Jan", 12], ["b", "Ota", 12], ["c", "Eva", 22]]], "pořadí výpůjček")],
        uses=[rule(r"@\s*(?:abc\s*\.\s*)?abstractmethod\b", "Společné metody třídy Vec označ jako abstractmethod.", "Mark the shared methods of the class Vec as abstractmethod.")],
        max_steps=60000,
        hints=[("Začni věcmi a zkus je samotné. Teprve potom řeš, co si půjčovna musí pamatovat o každé výpůjčce.", "Start with the items and try them on their own. Only then decide what the desk must remember about each loan."),
               ("Stačí dva slovníky podle názvu: věci a výpůjčky. Nejdřív zkontroluj všechno, co může selhat, a až potom měň.", "Two dictionaries keyed by name are enough: items and loans. First check everything that can fail and only then change things.")])

    py.write("r17_p2", "artisan", ("Půjčovna 2: vlastní zkoušky", "Lending desk 2: your own tests"),
        ("Evidence bude růst a ty potřebuješ hned poznat, když se něco rozbije. Přibyl soubor zkousky.py se začátkem třídy TestPujcovny a hotovou funkcí spust, která spustí všechny testy a při prvním neúspěchu skončí výjimkou.\nDo main.py přidej funkci testy(), která zavolá zkousky.spust(). Do třídy dopiš testy, které hlídají pravidla z minulého kroku: lhůty obou druhů, vrácení v termínu a den po něm, strop pokuty za knihu, pořadí výpůjček, vrácenou věc jde znovu půjčit, a hlavně chyby. Po odmítnuté operaci má všechno zůstat, jak bylo.\nZkoušečka tvoje testy pustí na správnou evidenci a potom na několik pokažených. Na správné musí projít, na každé pokažené aspoň jeden selhat. Texty chyb nezkoušej, stačí druh výjimky.\n\nPřipomenutí: self.assertRaises(ChybaPujcovny) se používá s with a volání, které má selhat, je uvnitř bloku.",
         "The records will grow and you need to know at once when something breaks. A file zkousky.py has appeared, with the start of the class TestPujcovny and a finished function spust that runs all the tests and ends with an exception at the first failure.\nAdd a function testy() to main.py that calls zkousky.spust(). Add tests to the class that guard the rules from the last step: the loan periods of both kinds, a return on the due day and the day after, the limit of a book's fee, the order of loans, that a returned item can be lent again, and above all the errors. After a refused operation everything should stay as it was.\nThe tester runs your tests on correct records and then on several broken ones. They must pass on the correct ones and at least one must fail on each of the broken ones. Do not test the error texts, the kind of exception is enough.\n\nReminder: self.assertRaises(ChybaPujcovny) is used with with and the call that should fail is inside the block."),
        entry="testy", continues="r17_p1", after=["r17_p1"],
        starter=soubory(main=HARNESS + "\n\n" + code("""
            def testy():
                pass
        """), evidence=EVIDENCE, zkousky=ZKOUSKY),
        solution=krok2,
        tests=[check_code("", False, "tvoje evidence", True),
               check_code(soubory(evidence=EVIDENCE), False, "správná evidence", True),
               pokazena("nářadí se půjčuje na osm dní", ("return 7", "return 8"), videt=True),
               pokazena("kniha se půjčuje na dvacet dní", ("return 21", "return 20")),
               pokazena("pokuta za knihu nemá strop", ("min(dni, 10)", "dni")),
               pokazena("první den po termínu je zadarmo", ("if zpozdeni > 0", "if zpozdeni > 1")),
               pokazena("vrácená věc zůstane půjčená", ("del self.vypujcky[nazev]", "pass")),
               pokazena("půjčenou věc dostane i další zájemce", ("if nazev in self.vypujcky:", "if False:")),
               pokazena("věc jde vrátit dřív, než se půjčila", ("if den < vypujcka.od:", "if False:")),
               pokazena("nová věc přepíše starou", ("if vec.nazev in self.veci:", "if False:")),
               pokazena("výpůjčky jsou podle názvu", ("(polozka[2], polozka[0])", "polozka[0]"))],
        max_steps=100000,
        hints=[("U každého pravidla si představ, že ho někdo smaže. Který nejkratší příběh u pultu by to prozradil?", "For each rule imagine that someone deletes it. What is the shortest story at the desk that would reveal it?"),
               ("Čísla vol na hraně: den termínu a den po něm. Po výjimce se ještě podívej, co vrací pujcene().", "Choose numbers at the edge: the due day and the day after. After an exception also look at what pujcene() returns.")])

    py.program("r17_p3", "artisan", ("Půjčovna 3: příkazy u pultu", "Lending desk 3: commands at the desk"),
        ("Evidence má testy, teď ji Vela chce ovládat. Soubor main.py dosud sloužil jen zkoušce, celý ho přepiš na program, který čte příkazy do konce vstupu:\n„naradi název“ a „kniha název“ přidají věc a nic nevypíšou.\n„pujc název kdo den“ vypíše „Do dne T“.\n„vrat název den“ vypíše „Pokuta: P“, nebo „V pořádku“, když se neplatí.\n„seznam“ vypíše půjčené věci jako „název: kdo do dne T“, nebo „Nic není půjčené“.\nKdyž evidence něco odmítne, vypiš „Chyba: důvod“ a pokračuj. Neznámý příkaz, jiný počet údajů nebo den, který není zapsaný samými číslicemi, je „Chyba: příkaz“ a pozná se dřív než ostatní chyby. Prázdné řádky přeskoč.\nNa konci vypiš „Věcí: N, půjčeno: M“.\nPravidla půjčovny zůstanou v evidence.py, main.py se stará jen o vstup a výpis.",
         "The records have tests, now Vela wants to operate them. The file main.py has only served the tests so far; rewrite it completely into a program that reads commands until the end of the input:\n“naradi name” and “kniha name” add an item and print nothing.\n“pujc name who day” prints “Do dne T”.\n“vrat name day” prints “Pokuta: P”, or “V pořádku” when there is nothing to pay.\n“seznam” prints the lent items as “name: who do dne T”, or “Nic není půjčené”.\nWhen the records refuse something, print “Chyba: reason” and go on. An unknown command, a different number of items or a day not written in digits only is “Chyba: příkaz” and is recognised before the other errors. Skip empty lines.\nAt the end print “Věcí: N, půjčeno: M”.\nThe rules of the desk stay in evidence.py, main.py cares only about input and printing."),
        continues="r17_p2", after=["r17_p2"], starter=krok2, solution=krok3,
        tests=[io("naradi pila\npujc pila Eva 1\nseznam\nvrat pila 10\nseznam\n", "Do dne 8\npila: Eva do dne 8\nPokuta: 10\nNic není půjčené\nVěcí: 1, půjčeno: 0\n"),
               io("kniha atlas\nkniha atlas\nvypujc atlas\npujc atlas Eva\npujc atlas Eva dnes\npujc atlas Eva 3\n",
                  "Chyba: už existuje\nChyba: příkaz\nChyba: příkaz\nChyba: příkaz\nDo dne 24\nVěcí: 1, půjčeno: 1\n"),
               io("", "Věcí: 0, půjčeno: 0\n", False),
               io("pujc nic Eva dnes\npujc nic Eva 1\nvrat nic -1\n", "Chyba: příkaz\nChyba: neznámá věc\nChyba: příkaz\nVěcí: 0, půjčeno: 0\n", False),
               *STARE_PRIKAZY],
        uses=[rule(r"\bevidence\b", "Použij třídy ze souboru evidence.py.", "Use the classes from the file evidence.py.")],
        max_steps=100000,
        hints=[("Kolik míst v programu musí umět vypsat „Chyba: …“? Zkus to zařídit tak, aby stačilo jediné.", "How many places in the program must be able to print “Chyba: …”? Try to arrange it so that one is enough."),
               ("I špatně zapsaný příkaz může vyvolat ChybaPujcovny. Zachytí ji hlavní cyklus, stejně jako chyby z evidence.", "A badly written command can raise ChybaPujcovny too. The main loop catches it just like errors from the records.")])

    py.program("r17_p4", "artisan", ("Půjčovna 4: do zítřka", "Lending desk 4: until tomorrow"),
        s_ukazkou(
            ("Večer Vela program zavře a ráno je půjčovna prázdná. Data musí přežít v souboru. Modul json udělá ze slovníků a seznamů text a z textu zase data:",
             "In the evening Vela closes the program and in the morning the desk is empty. The data must survive in a file. The json module turns dictionaries and lists into a text and a text back into data:"),
            """
                import json

                with open("zapis.json", "w", encoding="utf-8") as vystup:
                    vystup.write(json.dumps({"klíč": [1, 2]}, ensure_ascii=False))
                with open("zapis.json", encoding="utf-8") as vstup:
                    data = json.loads(vstup.read())
            """,
            ("Vlastní objekty json neumí, z věcí a výpůjček proto nejdřív udělej slovníky. Soubor, který není, ohlásí open výjimkou FileNotFoundError.\n\nPřidej příkazy:\n„uloz soubor“ uloží celou půjčovnu a vypíše „Uloženo“.\n„nacti soubor“ nahradí současný stav uloženým a vypíše „Načteno“. Když soubor není, vypiš „Chyba: soubor není“ a stav nech být.\nPo načtení se musí půjčovna chovat přesně jako předtím: nářadí je pořád nářadí a výpůjčka si pamatuje, kdy začala. Tvar souboru si navrhni. Práci se soubory dej do nového souboru uloziste.py, ostatní příkazy zůstanou, jak jsou.",
             "json does not know your own objects, so first turn items and loans into dictionaries. If a file is missing, open reports it with the exception FileNotFoundError.\n\nAdd the commands:\n“uloz file” saves the whole desk and prints “Uloženo”.\n“nacti file” replaces the current state with the saved one and prints “Načteno”. If the file does not exist, print “Chyba: soubor není” and leave the state alone.\nAfter loading, the desk must behave exactly as before: a tool is still a tool and a loan remembers when it started. Design the shape of the file yourself. Put the work with files into a new file uloziste.py; the other commands stay as they are.")),
        continues="r17_p3", after=["r17_p3"],
        starter=soubory(main=MAIN_PRIKAZY, evidence=EVIDENCE, uloziste=ULOZISTE_KOSTRA, zkousky=HOTOVE_ZKOUSKY),
        solution=krok4,
        tests=[io("naradi pila\npujc pila Eva 1\nuloz k4a.json\nvrat pila 2\nnacti k4a.json\nseznam\n",
                  "Do dne 8\nUloženo\nV pořádku\nNačteno\npila: Eva do dne 8\nVěcí: 1, půjčeno: 1\n"),
               io("kniha atlas\nnacti neni4.json\nuloz\n", "Chyba: soubor není\nChyba: příkaz\nVěcí: 1, půjčeno: 0\n"),
               ulozeni("k4b.json"),
               io("uloz k4c.json\nkniha a\nnacti k4c.json\nseznam\n", "Uloženo\nNačteno\nNic není půjčené\nVěcí: 0, půjčeno: 0\n", False),
               *STARE_PRIKAZY],
        uses=[rule(r"\bjson\b", "Data ukládej modulem json.", "Save the data with the json module.")],
        max_steps=100000,
        hints=[("Napiš si na papír, co všechno musí v souboru být, aby z něj šla půjčovna postavit znovu. Poznáš z něj druh věci?", "Write down on paper everything the file must hold so that the desk can be rebuilt from it. Can you tell the kind of an item from it?"),
               ("Druh ulož jako slovo a měj slovník, který ho převede zpátky na třídu. Novou půjčovnu postav celou a teprve potom jí nahraď starou.", "Save the kind as a word and keep a dictionary that turns it back into a class. Build the whole new desk and only then replace the old one with it.")])

    py.program("r17_p5", "artisan", ("Půjčovna 5: tabulka pro účetní", "Lending desk 5: a table for the accountant"),
        s_ukazkou(
            ("Účetní chce seznam věcí jako tabulku. Pro ty se používá formát CSV: řádek souboru je řádek tabulky a údaje dělí čárka. Psát čárky ručně je past, protože může být i v názvu. Modul csv si s tím poradí:",
             "The accountant wants the list of items as a table. CSV is the format for that: a line of the file is a row of the table and commas separate the items. Writing the commas by hand is a trap, because a name may contain one too. The csv module copes with that:"),
            """
                import csv

                with open("ceny.csv", "w", encoding="utf-8", newline="") as vystup:
                    tabulka = csv.writer(vystup)
                    tabulka.writerow(["zboží", "cena"])
                    tabulka.writerow(["sůl, hrubá", 5])
            """,
            ("Druhý řádek souboru bude \"sůl, hrubá\",5. Konce řádků píše csv samo, proto se soubor otevírá s newline=\"\". Bez něj by na Windows byl za každým řádkem ještě jeden prázdný.\n\nPřidej příkazy:\n„export soubor“ zapíše tabulku se záhlavím nazev,druh,kdo,termin a vypíše „Uloženo“. Věci jsou podle názvu, druh je naradi nebo kniha a u věci, která není půjčená, zůstanou poslední dva údaje prázdné.\n„ukaz soubor“ vypíše řádky souboru, nebo „Chyba: soubor není“.\nA ještě jedna nepříjemnost: Vela omylem načetla tabulku místo uložené půjčovny a program spadl. Když nacti dostane soubor, ze kterého půjčovna postavit nejde, vypiš „Chyba: poškozený soubor“ a současný stav nech být. Text, který není JSON, ohlásí json.loads výjimkou ValueError.",
             "The second line of the file will be \"sůl, hrubá\",5. csv writes the line ends itself, so the file is opened with newline=\"\". Without it there would be an extra empty line after every line on Windows.\n\nAdd the commands:\n“export file” writes a table with the header nazev,druh,kdo,termin and prints “Uloženo”. Items are ordered by name, druh is naradi or kniha, and for an item that is not lent the last two values stay empty.\n“ukaz file” prints the lines of the file, or “Chyba: soubor není”.\nAnd one more annoyance: Vela loaded the table by mistake instead of the saved desk and the program crashed. When nacti receives a file from which the desk cannot be built, print “Chyba: poškozený soubor” and leave the current state alone. json.loads reports a text that is not JSON with the exception ValueError.")),
        continues="r17_p4", after=["r17_p4"], starter=krok4, solution=krok5,
        tests=[io("naradi pila\nkniha atlas\npujc pila Eva 1\nexport t5a.csv\nukaz t5a.csv\n",
                  "Do dne 8\nUloženo\nnazev,druh,kdo,termin\natlas,kniha,,\npila,naradi,Eva,8\nVěcí: 2, půjčeno: 1\n"),
               io("kniha atlas\nexport t5b.csv\nnacti t5b.csv\nukaz neni5.csv\n", "Uloženo\nChyba: poškozený soubor\nChyba: soubor není\nVěcí: 1, půjčeno: 0\n"),
               io("kniha sůl,med\npujc sůl,med Žofie 0\nexport t5c.csv\nukaz t5c.csv\n", "Do dne 21\nUloženo\nnazev,druh,kdo,termin\n\"sůl,med\",kniha,Žofie,21\nVěcí: 1, půjčeno: 1\n", False),
               io("export t5d.csv\nukaz t5d.csv\nexport\nukaz a b\n", "Uloženo\nnazev,druh,kdo,termin\nChyba: příkaz\nChyba: příkaz\nVěcí: 0, půjčeno: 0\n", False),
               ulozeni("k5a.json"), *STARE_PRIKAZY],
        uses=[rule(r"\bcsv\b", "Tabulku piš modulem csv.", "Write the table with the csv module.")],
        max_steps=100000,
        hints=[("Export a nahlášení poškozeného souboru jsou dvě nezávislé věci. Udělej a zkus nejdřív jednu.", "The export and reporting a damaged file are two independent things. Do and try one of them first."),
               ("Co všechno může při stavbě půjčovny ze špatných dat selhat? Není to jen špatný text, může v něm chybět klíč nebo být místo slovníku seznam.", "What can go wrong when building the desk from bad data? Not only a bad text: a key may be missing or there may be a list instead of a dictionary.")])

    py.program("r17_p6", "artisan", ("Půjčovna 6: krok zpět", "Lending desk 6: a step back"),
        ("Vela se překlepla a vrátila cizí výpůjčku. Přidej příkaz „zpet“, který zruší poslední příkaz, jenž něco změnil, a vypíše „Vráceno: příkaz“. Příkaz opiš celý, údaje v něm oddělené jednou mezerou.\nVracet se dá opakovaně až na začátek. Potom už vypiš „Chyba: není co vrátit“.\nStav mění naradi, kniha, pujc, vrat a nacti, a jen když se povedou. Odmítnutý příkaz ani výpis se vracet nedá. Soubory na disku zpet nemění.\n\nPříklad: po příkazech „kniha atlas“, „pujc atlas Eva 1“, „seznam“ a „zpet“ se vypíše „Vráceno: pujc atlas Eva 1“ a atlas je zase volný. Jak si program bude minulost pamatovat, je na tobě.",
         "Vela made a slip and returned someone else's loan. Add the command “zpet” that cancels the last command that changed something and prints “Vráceno: command”. Copy the whole command with its parts separated by one space.\nYou can go back repeatedly, all the way to the start. After that print “Chyba: není co vrátit”.\nThe state is changed by naradi, kniha, pujc, vrat and nacti, and only when they succeed. A refused command or a listing cannot be undone. zpet does not change files on the disk.\n\nExample: after the commands “kniha atlas”, “pujc atlas Eva 1”, “seznam” and “zpet” the program prints “Vráceno: pujc atlas Eva 1” and the atlas is free again. How the program remembers the past is up to you."),
        continues="r17_p5", after=["r17_p5"], starter=krok5, solution=krok6,
        tests=[io("naradi pila\npujc pila Eva 1\nzpet\nseznam\nzpet\nzpet\n",
                  "Do dne 8\nVráceno: pujc pila Eva 1\nNic není půjčené\nVráceno: naradi pila\nChyba: není co vrátit\nVěcí: 0, půjčeno: 0\n"),
               io("kniha a\nkniha a\npujc b Eva 1\nseznam\nzpet\n", "Chyba: už existuje\nChyba: neznámá věc\nNic není půjčené\nVráceno: kniha a\nVěcí: 0, půjčeno: 0\n"),
               io("kniha a\nuloz k6a.json\nkniha b\nnacti k6a.json\nzpet\npujc b Eva 1\nzpet\nzpet\nzpet\n",
                  "Uloženo\nNačteno\nVráceno: nacti k6a.json\nDo dne 22\nVráceno: pujc b Eva 1\nVráceno: kniha b\nVráceno: kniha a\nVěcí: 0, půjčeno: 0\n", False),
               io("naradi a\npujc a Eva 1\nvrat   a  9\nzpet\nseznam\nvrat a 8\n", "Do dne 8\nPokuta: 5\nVráceno: vrat a 9\na: Eva do dne 8\nV pořádku\nVěcí: 1, půjčeno: 0\n", False),
               io("zpet teď\nkniha a\nnacti neni6.json\nzpet\nzpet\n", "Chyba: příkaz\nChyba: soubor není\nVráceno: kniha a\nChyba: není co vrátit\nVěcí: 0, půjčeno: 0\n", False),
               ulozeni("k6b.json"), *STARE_PRIKAZY],
        max_steps=200000,
        hints=[("Jaký stav musíš znát, abys příkaz zrušil? A kdy je potřeba si ho zapamatovat?", "Which state must you know to cancel a command? And when do you need to remember it?"),
               ("Nejjednodušší je seznam záloh: před změnou hluboká kopie, po úspěchu ji ulož i s příkazem. Mělká kopie by se měnila spolu s půjčovnou.", "The simplest way is a list of backups: a deep copy before the change, stored with the command after it succeeds. A shallow copy would change along with the desk.")])

    py.program("r17_p7", "artisan", ("Půjčovna 7: úklid a hry", "Lending desk 7: tidying up and games"),
        ("Program roste a každý příkaz přidává další elif. Vela má nová přání a ty víš, že přijdou i další. Nejdřív program ukliď, aby se nový příkaz i nový druh věci přidával na jediném místě, a teprve potom přidej:\n„hra název“ je nový druh věci se lhůtou 3 dny. Pokuta je dvakrát druhá mocnina počtu dní po termínu, za 3 dny tedy 18.\n„dluznici den“ vypíše věci, které jsou ten den po termínu, jako „název: kdo dluží P“, kde P je pokuta při vrácení toho dne. Řaď je od nejvyšší pokuty, při shodě podle názvu. Když žádná není, vypiš „Nikdo nedluží“.\nVšechno ostatní musí fungovat jako dosud a s hrami taky: ukládání, načítání, tabulka (druh je hra) i krok zpět. V celém programu smějí zůstat nejvýš tři elif. Rozdělení do souborů a tříd si zvol.\nPři úklidu ti pomůžou vlastní zkoušky, pouštěj je po každé změně.",
         "The program is growing and every command adds another elif. Vela has new wishes and you know that more will come. Tidy the program first, so that a new command and a new kind of item are added in a single place, and only then add:\n“hra name” is a new kind of item (a game) with a loan period of 3 days. The fee is twice the square of the number of days overdue, so 18 for 3 days.\n“dluznici day” prints the items overdue on that day as “name: who dluží P”, where P is the fee if returned that day. Order them from the highest fee, ties by name. If there are none, print “Nikdo nedluží”.\nEverything else must work as before, and with games too: saving, loading, the table (druh is hra) and the step back. At most three elif may remain in the whole program. The division into files and classes is up to you.\nYour own tests will help you tidy up; run them after every change."),
        continues="r17_p6", after=["r17_p6"], starter=krok6, solution=krok7,
        tests=[io("hra šachy\npujc šachy Eva 1\nvrat šachy 7\n", "Do dne 4\nPokuta: 18\nVěcí: 1, půjčeno: 0\n"),
               io("naradi pila\nkniha atlas\nhra go\npujc pila Eva 1\npujc atlas Ota 1\npujc go Jan 8\ndluznici 10\ndluznici 8\n",
                  "Do dne 8\nDo dne 22\nDo dne 11\npila: Eva dluží 10\nNikdo nedluží\nVěcí: 3, půjčeno: 3\n"),
               io("naradi b\nnaradi a\nhra c\npujc b Eva 1\npujc a Ota 1\npujc c Jan 1\ndluznici 9\n",
                  "Do dne 8\nDo dne 8\nDo dne 4\nc: Jan dluží 50\na: Ota dluží 5\nb: Eva dluží 5\nVěcí: 3, půjčeno: 3\n", False),
               io("hra go\npujc go Eva 1\nuloz k7a.json\nzpet\nzpet\nnacti k7a.json\nexport t7a.csv\nukaz t7a.csv\nzpet\nzpet\n",
                  "Do dne 4\nUloženo\nVráceno: pujc go Eva 1\nVráceno: hra go\nNačteno\nUloženo\nnazev,druh,kdo,termin\ngo,hra,Eva,4\nVráceno: nacti k7a.json\nChyba: není co vrátit\nVěcí: 0, půjčeno: 0\n", False),
               io("dluznici\ndluznici dnes\nhra\nkniha a\nexport t7b.csv\nnacti t7b.csv\nnacti neni7.json\nzpet\n",
                  "Chyba: příkaz\nChyba: příkaz\nChyba: příkaz\nUloženo\nChyba: poškozený soubor\nChyba: soubor není\nVráceno: kniha a\nVěcí: 0, půjčeno: 0\n", False),
               ulozeni("k7c.json"), *STARE_PRIKAZY],
        avoid=[rule(r"(?:\belif\b[\s\S]*?){4}", "V programu jsou víc než tři elif. Najdi pro příkazy lepší tvar.", "The program has more than three elif. Find a better shape for the commands.")],
        max_steps=200000,
        hints=[("Co všechno se o jednom příkazu v programu ví a na kolika místech to je? Dej to na jedno.", "What does the program know about one command, and in how many places? Put it in one."),
               ("Slovník od slova k funkci a počtu údajů nahradí celou řadu podmínek. Pro druhy věcí už podobný slovník možná máš z ukládání.", "A dictionary from the word to a function and the number of items replaces the whole chain of conditions. For the kinds of items you may already have a similar dictionary from saving.")])
