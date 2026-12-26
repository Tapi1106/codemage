"""Python, oblast 16: Akademie Pythonu. Generátory, skládání zpracování, společné rozhraní a dekorátory."""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


KOSTRA = code("""
    def main():
        pass


    if __name__ == "__main__":
        main()
""")

NAHLED = code("""
    def nahled(radky, kolik):
        prectene = []

        def zdroj():
            for radek in radky:
                prectene.append(radek)
                yield radek

        nalezene = list(islice(znacky(zdroj()), kolik))
        return nalezene, len(prectene)
""")

ZKOUSKA_PAMETI = code("""
    def zkouska(dotazy):
        volani = []

        @pamatuj
        def mocnina(zaklad, n):
            volani.append([zaklad, n])
            return zaklad ** n

        return [mocnina(zaklad, n) for zaklad, n in dotazy], volani
""")


def fill(py):
    py.concepts({
        "r16_q01": ["py_decorators", "py_closures"],
        "r16_q02": ["py_pipeline", "py_sorting", "py_tuples"],
        "r16_q03": ["py_generators", "string"],
        "r16_q04": ["py_protocols", "py_classes", "recursion"],
        "r16_q05": ["py_pipeline", "py_generators"],
        "r16_q06": ["py_protocols", "py_dicts", "py_input"],
        "r16_boss": ["py_decorators", "py_pipeline", "py_helpers", "py_validation"],
    })

    py.fix("r16_q01", "lecturer", ("Oprav: výpočet, který se neopakuje", "Fix: the calculation that never repeats"),
        ("Lektor nechce nic počítat dvakrát. Dekorátor pamatuj má funkci obalit tak, aby si pro každou kombinaci argumentů pamatovala výsledek a příště ho jen vrátila. Obalená funkce se ale pořád volá znovu. Oprav dekorátor. Funkce zkouska je hotová: vrátí výsledky a seznam skutečně provedených výpočtů.",
         "The lecturer wants nothing computed twice. The decorator pamatuj should wrap a function so that it remembers the result for each combination of arguments and next time just returns it. The wrapped function still gets called again and again. Fix the decorator. The function zkouska is done: it returns the results and the list of calculations really carried out."),
        entry="zkouska",
        starter=code("""
            from functools import wraps


            def pamatuj(funkce):
                @wraps(funkce)
                def obal(*argumenty):
                    vysledky = {}
                    if argumenty not in vysledky:
                        vysledky[argumenty] = funkce(*argumenty)
                    return vysledky[argumenty]

                return obal
        """) + "\n\n" + ZKOUSKA_PAMETI,
        solution=code("""
            from functools import wraps


            def pamatuj(funkce):
                vysledky = {}

                @wraps(funkce)
                def obal(*argumenty):
                    if argumenty not in vysledky:
                        vysledky[argumenty] = funkce(*argumenty)
                    return vysledky[argumenty]

                return obal
        """) + "\n\n" + ZKOUSKA_PAMETI,
        tests=[show([[[2, 10], [2, 10]]], [[1024, 1024], [[2, 10]]]), show([[[2, 3], [3, 2], [2, 3]]], [[8, 9, 8], [[2, 3], [3, 2]]]),
               hide([[]], [[], []], "žádný dotaz"), hide([[[0, 1], [0, 1], [0, 1]]], [[0, 0, 0], [[0, 1]]], "výsledek nula")],
        hints=[("Kdy se provede řádek, který zakládá slovník? Jednou při obalení, nebo při každém volání?", "When does the line that creates the dictionary run? Once at wrapping, or on every call?"),
               ("Paměť patří vnější funkci. Vnitřní ji uvidí jako uzávěr a nemusí ji znovu zakládat.", "The memory belongs to the outer function. The inner one sees it as a closure and need not create it again.")],
        similar=vzor(("Ohlášené kouzlo", "The announced spell"), """
            from functools import wraps

            def ohlas(funkce):
                @wraps(funkce)
                def obal(*argumenty):
                    print("volám", funkce.__name__)
                    return funkce(*argumenty)
                return obal

            @ohlas
            def soucet(a, b):
                return a + b

            print(soucet(2, 3))
            """, ("Zápis @ohlas nad funkcí znamená soucet = ohlas(soucet). Dekorátor dostane funkci a vrátí jinou, která přidá práci navíc. wraps jí nechá původní jméno. Hotovou paměť výsledků nabízí functools.cache.",
                  "Writing @ohlas above a function means soucet = ohlas(soucet). A decorator takes a function and returns another one that adds extra work. wraps keeps the original name. functools.cache offers a ready-made result memory.")))

    py.modify("r16_q02", "lecturer", ("Uprav: žebříček bez indexů", "Modify: a ranking without indexes"),
        ("Výpis bodů funguje, ale body[i][0] a body[i][1] nic neříkají. Přepiš ho na rozbalení dvojic a přidej, co lektor chce: studenti se stejným počtem bodů patří na jeden řádek. Seřaď od nejvyšších bodů, jména na řádku podle abecedy a oddělená čárkou a mezerou. Pořadí na řádku je o jedna větší než počet studentů s více body. Dva první a jeden za nimi tedy dají řádky „1. Eva, Ota 9“ a „3. Jan 4“.",
         "The score list works, but body[i][0] and body[i][1] say nothing. Rewrite it with unpacked pairs and add what the lecturer wants: students with the same score belong on one line. Sort from the highest score, names on a line alphabetically and separated by a comma and a space. The place is one more than the number of students with a higher score. Two winners and one behind them therefore give the lines “1. Eva, Ota 9” and “3. Jan 4”."),
        entry="zebricek",
        starter=code("""
            def zebricek(body):
                radky = []
                for i in range(len(body)):
                    radky.append(f"{i + 1}. {body[i][0]} {body[i][1]}")
                return radky
        """),
        solution=code("""
            from itertools import groupby


            def zebricek(body):
                serazene = sorted(body, key=lambda dvojice: (-dvojice[1], dvojice[0]))
                radky = []
                misto = 1
                for pocet, skupina in groupby(serazene, key=lambda dvojice: dvojice[1]):
                    jmena = [jmeno for jmeno, _ in skupina]
                    radky.append(f"{misto}. {', '.join(jmena)} {pocet}")
                    misto += len(jmena)
                return radky
        """),
        tests=[show([[["Jan", 4], ["Ota", 9], ["Eva", 9]]], ["1. Eva, Ota 9", "3. Jan 4"]), show([[["Iva", 2], ["Bo", 7]]], ["1. Bo 7", "2. Iva 2"]),
               hide([[]], [], "prázdný ročník"), hide([[["C", 0], ["A", 0], ["B", 0]]], ["1. A, B, C 0"], "všichni stejně"),
               hide([[["D", 1], ["A", 3], ["C", 1], ["B", 2], ["E", 0]]], ["1. A 3", "2. B 2", "3. C, D 1", "5. E 0"], "shoda uprostřed")],
        avoid=[rule(r"range\s*\(\s*len\b", "Projdi dvojice rovnou, bez indexů.", "Go through the pairs directly, without indexes.")],
        hints=[("Nejdřív seřaď celý ročník. Studenti se stejnými body pak stojí vedle sebe.", "Sort the whole class first. Students with equal scores then stand next to each other."),
               ("groupby spojí jen sousední prvky se stejným klíčem. Místo dalšího řádku posune počet jmen na tomto.", "groupby joins only neighbouring items with the same key. The next line's place moves by the number of names on this one.")],
        similar=vzor(("Vlajky v průvodu", "Flags in a parade"), """
            from itertools import groupby

            vlajky = [("rudá", 1), ("rudá", 4), ("modrá", 2), ("rudá", 9)]
            for barva, skupina in groupby(vlajky, key=lambda vlajka: vlajka[0]):
                print(barva, [cislo for _, cislo in skupina])
            """, ("Rudá se objeví dvakrát, protože poslední rudá vlajka nesousedí s prvními dvěma. Kdo chce každou barvu jednou, napřed řadí podle téhož klíče.",
                  "Red appears twice because the last red flag is not next to the first two. To get each colour once, sort by the same key first.")))

    py.write("r16_q03", "student", ("Napiš: značky z dlouhého svitku", "Write: labels from a long scroll"),
        ("Studentka hledá značky ve svitku, který má miliony řádků, a obvykle jí stačí první dvě. Napiš generátor znacky(radky), který řádky čte po jednom a vydává značky: text před první dvojtečkou bez mezer na krajích. Přeskoč řádky bez dvojtečky, řádky začínající znakem # a prázdné značky. Stejnou značku hned za sebou vydej jen jednou. Funkce nahled je hotová. Vrátí prvních několik značek a k tomu, kolik řádků generátor opravdu přečetl. Nesmí jich být víc, než bylo potřeba.",
         "A student looks for labels in a scroll of millions of lines and usually needs only the first two. Write the generator znacky(radky) that reads lines one at a time and yields labels: the text before the first colon without surrounding spaces. Skip lines without a colon, lines starting with # and empty labels. Yield the same label only once when it repeats directly after itself. The function nahled is done. It returns the first few labels and also how many lines the generator really read. There must not be more than necessary."),
        entry="nahled",
        starter="from itertools import islice\n\n\n" + code("""
            def znacky(radky):
                return []
        """) + "\n\n" + NAHLED,
        solution="from itertools import islice\n\n\n" + code("""
            def znacky(radky):
                posledni = None
                for radek in radky:
                    if radek.startswith("#") or ":" not in radek:
                        continue
                    znacka = radek.split(":")[0].strip()
                    if znacka and znacka != posledni:
                        yield znacka
                        posledni = znacka
        """) + "\n\n" + NAHLED,
        tests=[show([["oheň: 3", "voda: 1", "led: 7"], 2], [["oheň", "voda"], 2]), show([["# svitek: 1", "bez značky", " oheň : 3", "oheň: 4", "led: 1"], 5], [["oheň", "led"], 5]),
               hide([["a: 1"] * 50 + ["b: 2", "c: 3"], 2], [["a", "b"], 51], "čte jen, co musí"), hide([[], 3], [[], 0], "prázdný svitek"),
               hide([["a:", ":", "  : x", "a: b: c", "b:", "a:"], 9], [["a", "b", "a"], 6], "prázdná značka a víc dvojteček"), hide([["a: 1"], 0], [[], 0], "nic nechceme")],
        uses=[rule(r"\byield\b", "Značky vydávej postupně přes yield.", "Hand the labels out one by one with yield.")],
        hints=[("Generátor nestaví seznam. Na každé vydané hodnotě se zastaví a pokračuje, až když si někdo řekne o další.", "A generator builds no list. It pauses at every value it yields and goes on only when someone asks for the next one."),
               ("Kvůli opakování si pamatuj poslední vydanou značku. Přeskočený řádek ji nemění.", "For repeats remember the last label you yielded. A skipped line does not change it.")],
        similar=vzor(("Nekonečné schody", "Endless stairs"), """
            from itertools import islice

            def schody(vyska):
                celkem = 0
                while True:
                    celkem += vyska
                    print("počítám", celkem)
                    yield celkem

            print(list(islice(schody(3), 2)))
            """, ("Cyklus je nekonečný, a přesto program skončí. Vypíše jen „počítám 3“ a „počítám 6“, protože islice si řekla o dvě hodnoty.",
                  "The loop is endless and yet the program ends. It prints only “počítám 3” and “počítám 6”, because islice asked for two values.")))

    py.write("r16_q04", "student", ("Napiš: jedna váha pro všechno", "Write: one scale for everything"),
        ("Studentka má pro každý druh věci zvláštní funkci na vážení a všechny vypadají skoro stejně. Navrhni místo nich společné rozhraní Vazitelne (Protocol nebo ABC) s metodami vaha() a popis() a tři třídy:\nRuna(jmeno, vaha): popis „runa jmeno“.\nSvitek(stran): váží 2 za každou stranu, popis „svitek stran“ s číslem na konci, třeba „svitek 12“.\nVak(veci): váží 1 a k tomu všechno uvnitř, popis „vak počet“ s počtem věcí přímo v něm. Uvnitř může být i další vak.\nFunkce vazeni(popisy) dostane věci zapsané jako [\"runa\", jméno, váha], [\"svitek\", stran] nebo [\"vak\", [další zápisy]]. Vrátí dvojici: popis nejtěžší z předaných věcí a váhu všech dohromady. Při shodě platí první. Bez věcí vrať (\"nic\", 0). Funkce, která hledá nejtěžší věc, nesmí znát jednotlivé třídy.",
         "The student has a separate weighing function for every kind of thing and they all look nearly the same. Design a common interface Vazitelne (a Protocol or an ABC) with the methods vaha() and popis() instead, and three classes:\nRuna(jmeno, vaha): popis “runa name”.\nSvitek(stran): weighs 2 per page, popis “svitek pages” ending with the number, such as “svitek 12”.\nVak(veci): weighs 1 plus everything inside, popis “vak count” with the number of things directly in it. Another bag may be inside.\nThe function vazeni(popisy) receives things written as [\"runa\", name, weight], [\"svitek\", pages] or [\"vak\", [more entries]]. It returns a pair: the popis of the heaviest of the given things and the weight of all together. On a tie the first wins. With no things return (\"nic\", 0). The function that finds the heaviest thing must not know the individual classes."),
        entry="vazeni",
        starter=code("""
            def vazeni(popisy):
                pass
        """),
        solution=code("""
            from dataclasses import dataclass
            from typing import Protocol


            class Vazitelne(Protocol):
                def vaha(self) -> int: ...

                def popis(self) -> str: ...


            class Runa:
                def __init__(self, jmeno, vaha):
                    self.jmeno = jmeno
                    self._vaha = vaha

                def vaha(self):
                    return self._vaha

                def popis(self):
                    return f"runa {self.jmeno}"


            @dataclass
            class Svitek:
                stran: int

                def vaha(self):
                    return 2 * self.stran

                def popis(self):
                    return f"svitek {self.stran}"


            @dataclass
            class Vak:
                veci: list

                def vaha(self):
                    return 1 + celkem(self.veci)

                def popis(self):
                    return f"vak {len(self.veci)}"


            def celkem(veci: list[Vazitelne]) -> int:
                return sum(vec.vaha() for vec in veci)


            def nejtezsi(veci: list[Vazitelne]) -> Vazitelne:
                return max(veci, key=lambda vec: vec.vaha())


            def vyrob(zapis) -> Vazitelne:
                druh, *udaje = zapis
                if druh == "runa":
                    return Runa(*udaje)
                if druh == "svitek":
                    return Svitek(*udaje)
                return Vak([vyrob(vnitrni) for vnitrni in udaje[0]])


            def vazeni(popisy):
                if not popisy:
                    return "nic", 0
                veci = [vyrob(zapis) for zapis in popisy]
                return nejtezsi(veci).popis(), celkem(veci)
        """),
        tests=[show([[["runa", "led", 4], ["svitek", 12]]], ["svitek 12", 28]), show([[["vak", [["runa", "oheň", 5], ["svitek", 1]]], ["runa", "led", 7]]], ["vak 2", 15]),
               hide([[]], ["nic", 0], "nic na váze"), hide([[["vak", []], ["runa", "pírko", 1]]], ["vak 0", 2], "prázdný vak a shoda"),
               hide([[["vak", [["vak", [["vak", [["runa", "kov", 9]]]]]]], ["runa", "kov", 11]]], ["vak 1", 23], "vak ve vaku"), hide([[["runa", "stín", 0]]], ["runa stín", 0], "nulová váha")],
        uses=[rule(r"\bProtocol\b|\bABC\b", "Popiš společné rozhraní přes Protocol nebo ABC.", "Describe the common interface with Protocol or ABC.")],
        hints=[("Vak váží svůj obsah stejnou otázkou, jakou ty pokládáš všem věcem. Nemusí vědět, co v něm leží.", "A bag weighs its contents with the same question you ask of everything. It need not know what lies inside."),
               ("Druh věci řeš jen na jediném místě, tam, kde ze zápisu vzniká objekt. Vnitřek vaku vyrobí tatáž funkce.", "Deal with the kind of thing in one place only, where an entry becomes an object. The same function makes the inside of a bag.")],
        similar=vzor(("Kdo umí svítit", "Whoever can shine"), """
            from typing import Protocol

            class Svetlo(Protocol):
                def jas(self) -> int: ...

            class Louc:
                def jas(self):
                    return 3

            class Svetluska:
                def jas(self):
                    return 1

            def dohromady(svetla: list[Svetlo]) -> int:
                return sum(svetlo.jas() for svetlo in svetla)

            print(dohromady([Louc(), Svetluska(), Svetluska()]))
            """, ("Louc ani Svetluska od Svetlo nic nedědí, stačí, že mají metodu jas. Protocol tu dohodu zapíše pro čtenáře a pro nástroj, který typy kontroluje. ABC by naopak potomkům bez metody zabránilo vůbec vzniknout.",
                  "Neither Louc nor Svetluska inherits from Svetlo; having the method jas is enough. A Protocol writes the agreement down for readers and for a type checker. An ABC, by contrast, would stop a child without the method from being created at all.")))

    py.modify("r16_q05", "examiner", ("Uprav: kouzla, která se skládají", "Modify: spells that compose"),
        ("Zkoušející má jeden pevný postup: vybere sudé síly, umocní je na druhou a seřadí. Uprav funkci retez, aby kroky brala jako seznam a provedla je v zadaném pořadí:\n[\"sude\"] nechá sudá čísla,\n[\"mocnina\"] umocní na druhou,\n[\"nejmene\", k] nechá čísla aspoň k,\n[\"prvnich\", k] nechá prvních k,\n[\"serad\"] seřadí vzestupně.\nKaždý krok napiš jako samostatnou malou funkci. Bez kroků vrať síly beze změny.",
         "The examiner has one fixed procedure: pick the even strengths, square them and sort. Change the function retez to take the steps as a list and carry them out in the given order:\n[\"sude\"] keeps even numbers,\n[\"mocnina\"] squares,\n[\"nejmene\", k] keeps numbers of at least k,\n[\"prvnich\", k] keeps the first k,\n[\"serad\"] sorts ascending.\nWrite each step as a small function of its own. With no steps return the strengths unchanged."),
        entry="retez",
        starter=code("""
            def retez(sily, kroky):
                sude = [sila for sila in sily if sila % 2 == 0]
                mocniny = [sila ** 2 for sila in sude]
                return sorted(mocniny)
        """),
        solution=code("""
            from functools import reduce
            from itertools import islice


            def sude(cisla):
                return (x for x in cisla if x % 2 == 0)


            def mocnina(cisla):
                return (x ** 2 for x in cisla)


            def nejmene(cisla, k):
                return (x for x in cisla if x >= k)


            def prvnich(cisla, k):
                return islice(cisla, k)


            KROKY = {"sude": sude, "mocnina": mocnina, "nejmene": nejmene, "prvnich": prvnich, "serad": sorted}


            def retez(sily, kroky):
                def proved(cisla, krok):
                    jmeno, *udaje = krok
                    return KROKY[jmeno](cisla, *udaje)

                return list(reduce(proved, kroky, sily))
        """),
        tests=[show([[5, 4, 3, 2], [["sude"], ["mocnina"], ["serad"]]], [4, 16]), show([[5, 4, 3, 2], [["nejmene", 3], ["prvnich", 2]]], [5, 4]),
               hide([[3, 1], []], [3, 1], "žádný krok"), hide([[], [["sude"], ["serad"]]], [], "žádná síla"),
               hide([[1, 2, 3, 4, 5, 6], [["prvnich", 4], ["sude"], ["mocnina"], ["nejmene", 5]]], [16], "jiné pořadí"),
               hide([[-3, 2], [["mocnina"], ["serad"], ["prvnich", 1], ["mocnina"]]], [16], "stejný krok dvakrát"), hide([[7], [["prvnich", 0]]], [], "prvních nula")],
        hints=[("Všechny kroky mají stejný tvar: dostanou čísla a vrátí čísla. Slovník jméno: funkce nahradí dlouhé větvení.", "All steps have the same shape: they take numbers and return numbers. A dictionary name: function replaces a long chain of branches."),
               ("Výsledek jednoho kroku je vstupem dalšího. To je přesně práce pro reduce, nebo pro cyklus, který přepisuje jednu proměnnou.", "The result of one step is the input of the next. That is a job for reduce, or for a loop that keeps reassigning one variable.")],
        similar=vzor(("Cesta zrna", "The way of the grain"), """
            def bez_plev(zrna):
                return (zrno for zrno in zrna if zrno != "pleva")

            def namel(zrna):
                return (zrno + " mouka" for zrno in zrna)

            pytel = ["žito", "pleva", "oves"]
            for krok in (bez_plev, namel):
                pytel = krok(pytel)
            print(list(pytel))
            """, ("Kulaté závorky místo hranatých dělají z výrazu generátor. Kroky se tak jen spojí za sebe a zrna jimi začnou téct po jednom až ve chvíli, kdy si o ně řekne list.",
                  "Round brackets instead of square ones turn the expression into a generator. The steps are only linked together, and the grains start flowing one by one when list asks for them.")))

    py.program("r16_q06", "examiner", ("Program: pokladna Akademie", "Program: the Academy till"),
        ("Pokladna počítá slevy a každý měsíc přibude nový druh. Napiš ji tak, aby se další sleva dala přidat jako nová třída beze změny výpočtu nákupu. Čti příkazy do konce vstupu:\n„zbozi název cena“ zapíše nebo změní cenu.\n„sleva procent P“ je P procent ze součtu, zaokrouhleno dolů.\n„sleva castka OD KOLIK“ odečte KOLIK, když je součet aspoň OD.\n„sleva kusy ZBOŽÍ N“ dá každý N-tý kus tohoto zboží zdarma.\n„nakup jméno název název …“ spočítá nákup. Opakovaný název je další kus.\nSlevy se nesčítají, zákazník dostane jen tu nejvyšší, nejvýš ale do ceny nákupu. Nákup vypiš jako „jméno: zaplatí X, sleva Y“. Když některé zboží v ceníku není, vypiš „jméno: neznámé zboží název“ (první takové) a nákup se nekoná. Na konci vypiš „Nákupů: N“, „Drahých: M“ (zaplaceno víc než 100) a „Tržba: T“. Příkazy jsou vždy správně zapsané.",
         "The till computes discounts and a new kind appears every month. Write it so that another discount can be added as a new class without touching the purchase calculation. Read commands until the end of the input:\n“zbozi name price” records or changes a price.\n“sleva procent P” is P percent of the sum, rounded down.\n“sleva castka FROM HOW_MUCH” subtracts HOW_MUCH when the sum is at least FROM.\n“sleva kusy GOODS N” gives every N-th piece of that goods for free.\n“nakup customer name name …” computes a purchase. A repeated name is another piece.\nDiscounts do not add up, the customer gets only the highest one, at most the price of the purchase. Print a purchase as “customer: zaplatí X, sleva Y”. If some goods are not in the price list, print “customer: neznámé zboží name” (the first such) and the purchase does not happen. At the end print “Nákupů: N”, “Drahých: M” (more than 100 paid) and “Tržba: T”. Commands are always well formed."),
        starter=KOSTRA,
        solution=code("""
            from collections import Counter
            from dataclasses import dataclass, field
            from typing import Protocol

            DRAHY_NAKUP = 100


            class Sleva(Protocol):
                def kolik(self, kusy: Counter, ceny: dict[str, int], soucet: int) -> int: ...


            @dataclass
            class Procentni:
                procent: int

                def kolik(self, kusy, ceny, soucet):
                    return soucet * self.procent // 100


            @dataclass
            class ZaCastku:
                od: int
                odecti: int

                def kolik(self, kusy, ceny, soucet):
                    return self.odecti if soucet >= self.od else 0


            @dataclass
            class KusZdarma:
                zbozi: str
                kazdy: int

                def kolik(self, kusy, ceny, soucet):
                    zdarma = kusy[self.zbozi] // self.kazdy
                    return zdarma * ceny.get(self.zbozi, 0)


            def vyrob_slevu(druh, *udaje):
                if druh == "procent":
                    return Procentni(int(udaje[0]))
                if druh == "castka":
                    return ZaCastku(int(udaje[0]), int(udaje[1]))
                return KusZdarma(udaje[0], int(udaje[1]))


            class NeznameZbozi(Exception):
                pass


            @dataclass
            class Pokladna:
                ceny: dict = field(default_factory=dict)
                slevy: list = field(default_factory=list)
                zaplaceno: list = field(default_factory=list)

                def nakup(self, nazvy):
                    for nazev in nazvy:
                        if nazev not in self.ceny:
                            raise NeznameZbozi(nazev)
                    kusy = Counter(nazvy)
                    soucet = sum(self.ceny[nazev] * pocet for nazev, pocet in kusy.items())
                    nejvyssi = max((sleva.kolik(kusy, self.ceny, soucet) for sleva in self.slevy), default=0)
                    sleva = min(nejvyssi, soucet)
                    self.zaplaceno.append(soucet - sleva)
                    return soucet - sleva, sleva

                def prehled(self):
                    drahych = sum(castka > DRAHY_NAKUP for castka in self.zaplaceno)
                    return [f"Nákupů: {len(self.zaplaceno)}", f"Drahých: {drahych}", f"Tržba: {sum(self.zaplaceno)}"]


            def radky():
                while True:
                    try:
                        yield input()
                    except EOFError:
                        return


            def main():
                pokladna = Pokladna()
                for radek in radky():
                    prikaz, *udaje = radek.split()
                    if prikaz == "zbozi":
                        pokladna.ceny[udaje[0]] = int(udaje[1])
                    elif prikaz == "sleva":
                        pokladna.slevy.append(vyrob_slevu(*udaje))
                    else:
                        jmeno, *nazvy = udaje
                        try:
                            castka, sleva = pokladna.nakup(nazvy)
                        except NeznameZbozi as chyba:
                            print(f"{jmeno}: neznámé zboží {chyba}")
                        else:
                            print(f"{jmeno}: zaplatí {castka}, sleva {sleva}")
                print("\\n".join(pokladna.prehled()))


            if __name__ == "__main__":
                main()
        """),
        tests=[io("zbozi pero 10\nzbozi kniha 90\nnakup Eva pero kniha\nsleva procent 10\nnakup Ota pero kniha pero\n",
                  "Eva: zaplatí 100, sleva 0\nOta: zaplatí 99, sleva 11\nNákupů: 2\nDrahých: 0\nTržba: 199\n"),
               io("zbozi pero 10\nsleva kusy pero 3\nsleva castka 60 25\nnakup Eva pero pero pero pero\nnakup Jan pero inkoust\nnakup Iva pero pero pero pero pero pero\n",
                  "Eva: zaplatí 30, sleva 10\nJan: neznámé zboží inkoust\nIva: zaplatí 35, sleva 25\nNákupů: 2\nDrahých: 0\nTržba: 65\n"),
               io("", "Nákupů: 0\nDrahých: 0\nTržba: 0\n", False),
               io("zbozi hul 101\nzbozi kapka 1\nnakup Eva hul\nsleva castka 0 5\nnakup Ota kapka\nnakup Jan\n", "Eva: zaplatí 101, sleva 0\nOta: zaplatí 0, sleva 1\nJan: zaplatí 0, sleva 0\nNákupů: 3\nDrahých: 1\nTržba: 101\n", False),
               io("sleva kusy plast 1\nsleva procent 33\nzbozi plast 7\nzbozi bota 10\nzbozi bota 20\nnakup A bota\nnakup B plast plast bota\nnakup C x y bota\n",
                  "A: zaplatí 14, sleva 6\nB: zaplatí 20, sleva 14\nC: neznámé zboží x\nNákupů: 2\nDrahých: 0\nTržba: 34\n", False)],
        uses=[rule(r"\bProtocol\b|\bABC\b", "Popiš, co umí každá sleva, přes Protocol nebo ABC.", "Describe what every discount can do with Protocol or ABC.")],
        max_steps=80000,
        hints=[("Zeptej se každé slevy stejnou otázkou: kolik bys z tohohle nákupu odečetla? Pokladna pak jen vybere největší odpověď.", "Ask every discount the same question: how much would you take off this purchase? The till then just picks the largest answer."),
               ("Která sleva potřebuje počty kusů, která jen součet? Společná metoda dostane všechno a každá třída si vezme své. Kusy spočítá Counter(nazvy). Dokud žádná sleva není, max by nad prázdnými odpověďmi spadlo, max(odpovedi, default=0) vrátí nulu.", "Which discount needs piece counts and which only the sum? The common method receives everything and each class takes what it needs. Counter(nazvy) counts the pieces. While there is no discount, max would crash on no answers; max(odpovedi, default=0) returns zero.")],
        similar=vzor(("Mýtné", "The toll"), """
            from abc import ABC, abstractmethod

            class Myto(ABC):
                @abstractmethod
                def cena(self, kol):
                    ...

            class ZaKolo(Myto):
                def __init__(self, sazba):
                    self.sazba = sazba

                def cena(self, kol):
                    return self.sazba * kol

            class Pausal(Myto):
                def cena(self, kol):
                    return 7

            print(min(myto.cena(4) for myto in [ZaKolo(2), Pausal()]))
            """, ("Výpočet nejlevnějšího mýta nezná žádnou konkrétní třídu. Myto() samo vytvořit nejde a potomek bez metody cena také ne, na chybu tak přijdeš hned při vzniku objektu.",
                  "The search for the cheapest toll knows no concrete class. Myto() itself cannot be created, nor can a child without the method cena, so you learn about the mistake as soon as the object is made.")))

    py.program("r16_boss", "dean", ("Zkouška: refaktor starého svitku", "Trial: refactor the old scroll"),
        ("Děkanka ti dá starý program z knihovny. Jména delší než osm znaků usekává, zná jen jeden výpis a všechno drží v globálních proměnných. Napiš ho znovu.\nPrvní řádek vstupu je formát: tabulka, csv nebo json. Další řádky do konce vstupu jsou „jméno;předmět;body“. Platný řádek má tři neprázdné části a body jsou celé číslo 0 až 100. Neplatný (i prázdný) řádek vynech a počítej. Nový zápis téhož studenta a předmětu nahradí starý.\nO každém studentovi zjisti průměr bodů na jedno desetinné místo a nejlepší předmět (při shodě první podle abecedy). Studenty seřaď od nejvyššího průměru, při stejném zobrazeném průměru podle abecedy.\ntabulka: „jméno průměr předmět“, jméno doplněné mezerami na délku nejdelšího jména, průměr zarovnaný vpravo na 5 znaků, mezi sloupci jedna mezera. Nakonec „Vynecháno: N“.\ncsv: řádek „jmeno,prumer,nejlepsi“ a pak řádky studentů. Čárka se ve jménech ani předmětech nevyskytuje.\njson: na jednom řádku {\"studenti\": [{\"jmeno\": …, \"prumer\": …, \"nejlepsi\": …}], \"vynechano\": N}, háčky a čárky ponech. JSON je zápis dat jako text a vyrobí ho modul json: po import json vrátí json.dumps({\"jmeno\": \"Bořek\", \"body\": [1, 2.5]}, ensure_ascii=False) text {\"jmeno\": \"Bořek\", \"body\": [1, 2.5]}. Bez ensure_ascii=False by místo ř stál kód.\nDalší formát se musí dát přidat bez zásahu do ostatního kódu: napiš dekorátor vypis(nazev), který funkci zapíše do slovníku formátů.",
         "The Dean hands you an old program from the library. It cuts names longer than eight characters, knows only one output and keeps everything in global variables. Write it anew.\nThe first input line is the format: tabulka, csv or json. Further lines until the end of the input are “name;subject;points”. A valid line has three non-empty parts and the points are a whole number 0 to 100. Leave out an invalid (or empty) line and count it. A new record of the same student and subject replaces the old one.\nFor each student find the mean of the points to one decimal place and the best subject (on a tie the first alphabetically). Sort students from the highest mean, equal displayed means alphabetically.\ntabulka: “name mean subject”, the name padded with spaces to the longest name's length, the mean right-aligned to 5 characters, one space between columns. Finally “Vynecháno: N”.\ncsv: the line “jmeno,prumer,nejlepsi” followed by the students. No comma occurs in names or subjects.\njson: on one line {\"studenti\": [{\"jmeno\": …, \"prumer\": …, \"nejlepsi\": …}], \"vynechano\": N}, keep accented letters. JSON is a way to write data as text and the json module makes it: after import json, json.dumps({\"jmeno\": \"Bořek\", \"body\": [1, 2.5]}, ensure_ascii=False) returns the text {\"jmeno\": \"Bořek\", \"body\": [1, 2.5]}. Without ensure_ascii=False a code would stand in place of ř.\nIt must be possible to add another format without touching the other code: write a decorator vypis(nazev) that records a function in the dictionary of formats."),
        starter=code("""
            jmena = []
            soucty = []
            pocty = []


            def nacti():
                global jmena, soucty, pocty
                input()
                while True:
                    try:
                        casti = input().split(";")
                    except EOFError:
                        return
                    jmeno = casti[0][:8]
                    if jmeno not in jmena:
                        jmena.append(jmeno)
                        soucty.append(0)
                        pocty.append(0)
                    i = jmena.index(jmeno)
                    soucty[i] = soucty[i] + int(casti[2])
                    pocty[i] = pocty[i] + 1


            nacti()
            for i in range(len(jmena)):
                print(jmena[i], soucty[i] / pocty[i])
        """),
        solution=code("""
            import json
            from collections import defaultdict
            from dataclasses import dataclass

            FORMATY = {}


            def vypis(nazev):
                def zapis(funkce):
                    FORMATY[nazev] = funkce
                    return funkce

                return zapis


            @dataclass(frozen=True)
            class Student:
                jmeno: str
                prumer: float
                nejlepsi: str


            @vypis("tabulka")
            def tabulka(studenti, vynechano):
                sirka = max((len(s.jmeno) for s in studenti), default=0)
                for s in studenti:
                    yield f"{s.jmeno:<{sirka}} {s.prumer:>5.1f} {s.nejlepsi}"
                yield f"Vynecháno: {vynechano}"


            @vypis("csv")
            def carky(studenti, vynechano):
                yield "jmeno,prumer,nejlepsi"
                for s in studenti:
                    yield f"{s.jmeno},{s.prumer:.1f},{s.nejlepsi}"


            @vypis("json")
            def zaznamy(studenti, vynechano):
                seznam = [{"jmeno": s.jmeno, "prumer": s.prumer, "nejlepsi": s.nejlepsi} for s in studenti]
                yield json.dumps({"studenti": seznam, "vynechano": vynechano}, ensure_ascii=False)


            def rozeber(radek):
                casti = [cast.strip() for cast in radek.split(";")]
                if len(casti) != 3 or "" in casti:
                    raise ValueError("tvar")
                jmeno, predmet, body = casti
                if not 0 <= int(body) <= 100:
                    raise ValueError("body")
                return jmeno, predmet, int(body)


            def nacti(radky):
                znamky = defaultdict(dict)
                vynechano = 0
                for radek in radky:
                    try:
                        jmeno, predmet, body = rozeber(radek)
                    except ValueError:
                        vynechano += 1
                    else:
                        znamky[jmeno][predmet] = body
                return znamky, vynechano


            def shrn(znamky):
                studenti = [
                    Student(jmeno, round(sum(body.values()) / len(body), 1), min(body, key=lambda p: (-body[p], p)))
                    for jmeno, body in znamky.items()
                ]
                return sorted(studenti, key=lambda s: (-s.prumer, s.jmeno))


            def vstup():
                while True:
                    try:
                        yield input()
                    except EOFError:
                        return


            def main():
                format_vypisu = input().strip()
                znamky, vynechano = nacti(vstup())
                for radek in FORMATY[format_vypisu](shrn(znamky), vynechano):
                    print(radek)


            if __name__ == "__main__":
                main()
        """),
        tests=[io("tabulka\nMaxmiliana;alchymie;90\nEva;runy;100\nMaxmiliana;runy;95\nEva;runy;80\nOta;runy\n",
                  "Maxmiliana  92.5 runy\nEva         80.0 runy\nVynecháno: 1\n"),
               io("json\nEva;runy;70\nEva;alchymie;70\nBořek;runy;101\n", '{"studenti": [{"jmeno": "Eva", "prumer": 70.0, "nejlepsi": "alchymie"}], "vynechano": 1}\n'),
               io("csv\nJan;runy;10\nAda;runy;10\nJan;hvězdy;11\nJan;bylinky;10\n", "jmeno,prumer,nejlepsi\nJan,10.3,hvězdy\nAda,10.0,runy\n", False),
               io("tabulka\n", "Vynecháno: 0\n", False), io("csv\n\n;runy;5\n", "jmeno,prumer,nejlepsi\n", False),
               io("json\n", '{"studenti": [], "vynechano": 0}\n', False),
               io("tabulka\nEva;runy;100\n\nEva; ;5\nEva;runy;-1\nEva;runy;pět\nEva;runy;0;1\nBo;runy;0\nCyril;runy;100\n",
                  "Cyril 100.0 runy\nEva   100.0 runy\nBo      0.0 runy\nVynecháno: 5\n", False)],
        uses=[rule(r"@\s*vypis\s*\(", "Formáty zapisuj dekorátorem @vypis(…).", "Register the formats with the decorator @vypis(…).")],
        avoid=[rule(r"\bglobal\b", "Děkanka globální proměnné nechce, předávej hodnoty parametry.", "The Dean wants no global variables, pass values as parameters.")],
        max_steps=100000,
        hints=[("Rozděl práci na čtyři díly: rozbor řádku, sesbírání známek, výpočet přehledu a výpis. O formátu ví jen výpis: každý formát je funkce, která dostane hotový seznam studentů a počet vynechaných.", "Split the work into four parts: parsing a line, collecting marks, computing the summary and output. Only the output knows about the format: each format is a function that receives the finished list of students and the number left out."),
               ("Postup: 1. rozeber(radek) vrátí jméno, předmět a body, nebo vyvolá ValueError. 2. Známky ukládej do slovníku ve slovníku, znamky[jmeno][predmet] = body, nový zápis tak starý nahradí sám. 3. Průměr je round(součet / počet, 1), studenty seřaď klíčem (-průměr, jméno). 4. vypis(nazev) je funkce, která vrátí dekorátor. Ten udělá FORMATY[nazev] = funkce a vrátí funkci beze změny, hlavní program pak zavolá FORMATY[format_vypisu](…). 5. Šířku prvního sloupce spočítej přes max(…, default=0) a dosaď f\"{jmeno:<{sirka}}\".", "Steps: 1. rozeber(radek) returns the name, subject and points or raises ValueError. 2. Keep marks in a dictionary inside a dictionary, znamky[jmeno][predmet] = body, so a new record replaces the old one by itself. 3. The mean is round(sum / count, 1), sort students by the key (-mean, name). 4. vypis(nazev) is a function that returns a decorator. That one does FORMATY[nazev] = funkce and returns the function unchanged; the main program then calls FORMATY[format_vypisu](…). 5. Compute the width of the first column with max(…, default=0) and use f\"{jmeno:<{sirka}}\".")],
        similar=vzor(("Seznam kouzel", "The spell register"), """
            KNIHA = {}

            def kouzlo(slovo):
                def zapis(funkce):
                    KNIHA[slovo] = funkce
                    return funkce
                return zapis

            @kouzlo("lumen")
            def svetlo(sila):
                return "*" * sila

            print(KNIHA["lumen"](3))
            """, ("@kouzlo(\"lumen\") napřed zavolá kouzlo(\"lumen\") a vrácenou funkci zapis použije jako dekorátor. Nové kouzlo se přihlásí samo a kód, který v knize hledá, se nemění.",
                  "@kouzlo(\"lumen\") first calls kouzlo(\"lumen\") and uses the returned function zapis as the decorator. A new spell registers itself and the code that searches the book does not change.")))

    # ---- polní úlohy
    py.field(16, ("Vydávej čísla od n dolů k jedničce, jednu hodnotu po druhé.", "Hand out the numbers from n down to one, one value after another."),
        "odpocet", code("""
            def dolu(n):
                while n > 0:
                    n -= 1
                    yield n


            def odpocet(n):
                return list(dolu(n))
        """), code("""
            def dolu(n):
                while n > 0:
                    yield n
                    n -= 1


            def odpocet(n):
                return list(dolu(n))
        """), [show([3], [3, 2, 1]), show([1], [1]), hide([0], []), hide([5], [5, 4, 3, 2, 1])])
    py.field(16, ("Vrať součet a největší hodnotu dvojnásobků. Pro prázdný seznam vrať [0, 0].", "Return the sum and the largest of the doubled values. For an empty list return [0, 0]."),
        "soucet_a_nejvetsi", code("""
            def soucet_a_nejvetsi(cisla):
                dvojnasobky = (2 * x for x in cisla)
                return [sum(dvojnasobky), max(dvojnasobky, default=0)]
        """), code("""
            def soucet_a_nejvetsi(cisla):
                dvojnasobky = [2 * x for x in cisla]
                return [sum(dvojnasobky), max(dvojnasobky, default=0)]
        """), [show([[1, 4, 2]], [14, 8]), show([[5]], [10, 10]), hide([[]], [0, 0]), hide([[-3, -1]], [-8, -2])])
    py.field(16, ("Spočítej, v kolika úsecích stejných znaků za sebou se text dá zapsat, a vrať dvojice [znak, délka].", "Split the text into runs of equal neighbouring characters and return pairs [character, length]."),
        "useky", code("""
            from itertools import groupby


            def useky(text):
                return [[znak, len(list(skupina))] for znak, skupina in groupby(sorted(text))]
        """), code("""
            from itertools import groupby


            def useky(text):
                return [[znak, len(list(skupina))] for znak, skupina in groupby(text)]
        """), [show(["aabaa"], [["a", 2], ["b", 1], ["a", 2]]), show(["xx"], [["x", 2]]), hide([""], []), hide(["abc"], [["a", 1], ["b", 1], ["c", 1]])])
    py.field(16, ("Dekorátor má výsledek funkce zdvojnásobit. Oprav ho, aby hodnotu opravdu vrátil.", "The decorator should double the function's result. Fix it so that the value really is returned."),
        "cena", code("""
            def dvakrat(funkce):
                def obal(*argumenty):
                    2 * funkce(*argumenty)
                return obal


            @dvakrat
            def cena(kusy, za_kus):
                return kusy * za_kus
        """), code("""
            def dvakrat(funkce):
                def obal(*argumenty):
                    return 2 * funkce(*argumenty)
                return obal


            @dvakrat
            def cena(kusy, za_kus):
                return kusy * za_kus
        """), [show([3, 5], 30), show([1, 1], 2), hide([0, 9], 0), hide([4, 25], 200)])
    py.field(16, ("Proveď funkce ze seznamu zleva doprava. Výsledek jedné je vstupem další.", "Run the functions of the list from left to right. One result is the next input."),
        "retizek", code("""
            KROKY = {"plus": lambda x: x + 1, "krat": lambda x: x * 2, "minus": lambda x: -x}


            def retizek(x, jmena):
                for jmeno in jmena:
                    vysledek = KROKY[jmeno](x)
                return vysledek
        """), code("""
            KROKY = {"plus": lambda x: x + 1, "krat": lambda x: x * 2, "minus": lambda x: -x}


            def retizek(x, jmena):
                for jmeno in jmena:
                    x = KROKY[jmeno](x)
                return x
        """), [show([3, ["plus", "krat"]], 8), show([3, ["krat", "plus"]], 7), hide([5, []], 5), hide([1, ["minus", "minus", "plus"]], 2)])
    py.field(16, ("Sečti obsahy tvarů. Každý tvar má metodu obsah, čtverci chybí.", "Add up the areas of the shapes. Every shape has the method obsah, the square lacks it."),
        "plocha", code("""
            class Obdelnik:
                def __init__(self, a, b):
                    self.a, self.b = a, b

                def obsah(self):
                    return self.a * self.b


            class Ctverec(Obdelnik):
                def __init__(self, a):
                    self.a = a


            def plocha(rozmery):
                tvary = [Ctverec(*r) if len(r) == 1 else Obdelnik(*r) for r in rozmery]
                return sum(tvar.obsah() for tvar in tvary)
        """), code("""
            class Obdelnik:
                def __init__(self, a, b):
                    self.a, self.b = a, b

                def obsah(self):
                    return self.a * self.b


            class Ctverec(Obdelnik):
                def __init__(self, a):
                    super().__init__(a, a)


            def plocha(rozmery):
                tvary = [Ctverec(*r) if len(r) == 1 else Obdelnik(*r) for r in rozmery]
                return sum(tvar.obsah() for tvar in tvary)
        """), [show([[[2, 3], [4]]], 22), show([[[1]]], 1), hide([[]], 0), hide([[[5, 2]]], 10)])
    py.field(16, ("Vrať sousední dvojice čísel, ve kterých hodnota roste.", "Return the neighbouring pairs of numbers in which the value grows."),
        "rust", code("""
            from itertools import pairwise


            def rust(cisla):
                return [(a, b) for a, b in pairwise(sorted(cisla)) if a < b]
        """), code("""
            from itertools import pairwise


            def rust(cisla):
                return [(a, b) for a, b in pairwise(cisla) if a < b]
        """), [show([[1, 3, 2, 5]], [[1, 3], [2, 5]]), show([[4, 4]], []), hide([[]], []), hide([[9]], []), hide([[3, 2, 1]], [])])
    py.field(16, ("Rozbal seznamy do jednoho, i ty vnořené libovolně hluboko.", "Flatten the lists into one, including those nested arbitrarily deep."),
        "rozbal", code("""
            def projdi(vec):
                for cast in vec:
                    if isinstance(cast, list):
                        yield projdi(cast)
                    else:
                        yield cast


            def rozbal(vec):
                return [x for x in projdi(vec) if isinstance(x, int)]
        """), code("""
            def projdi(vec):
                for cast in vec:
                    if isinstance(cast, list):
                        yield from projdi(cast)
                    else:
                        yield cast


            def rozbal(vec):
                return [x for x in projdi(vec) if isinstance(x, int)]
        """), [show([[1, [2, 3]]], [1, 2, 3]), show([[4]], [4]), hide([[]], []), hide([[[[5]], [], 6]], [5, 6])])
    py.field(16, ("Vrať součin čísel. Prázdný seznam dá jedničku.", "Return the product of the numbers. An empty list gives one."),
        "soucin", code("""
            from functools import reduce


            def soucin(cisla):
                return reduce(lambda a, b: a * b, cisla)
        """), code("""
            from functools import reduce


            def soucin(cisla):
                return reduce(lambda a, b: a * b, cisla, 1)
        """), [show([[2, 3, 4]], 24), show([[7]], 7), hide([[]], 1), hide([[5, 0]], 0)])
    py.field(16, ("Vrať čísla ze začátku seznamu, dokud jsou kladná. U prvního nekladného skonči.", "Return the numbers from the start of the list as long as they are positive. Stop at the first one that is not."),
        "zacatek", code("""
            def zacatek(cisla):
                return [x for x in cisla if x > 0]
        """), code("""
            from itertools import takewhile


            def zacatek(cisla):
                return list(takewhile(lambda x: x > 0, cisla))
        """), [show([[3, 1, -2, 5]], [3, 1]), show([[4, 6]], [4, 6]), hide([[0, 7]], []), hide([[]], [])])
