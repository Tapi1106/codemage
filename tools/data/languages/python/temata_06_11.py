r"""Python: témata oblastí 6 až 11. Kapitola Kodexu, minilekce a tři různě postavené výzvy na nástěnku ke každému.

Hra dosazuje do testů výzev jen celá čísla. Texty proto dostává cvičení vždy uvnitř seznamu.
"""
from kit import code


def priklady(*vstupy):
    """Testy výzvy: první dva jsou vidět, zbytek je skrytý. Čekaný výsledek spočítá vzorové řešení."""
    return [{"args": list(vstup), "visible": i < 2} for i, vstup in enumerate(vstupy)]


def fill(py):
    # ================================================================ oblast 6

    py.topic("py_aliases", 6, ("Sdílené odkazy a None", "Shared references and None"),
        ("Proměnná je jméno pro objekt. Po b = a mají obě jména týž seznam a změna přes jedno je vidět i přes druhé. Kopii vytvoří a.copy() nebo řez a[:]. Hodnota None znamená „nic tu není“ a ptáš se na ni přes is None. Operátor is porovnává totožnost, == obsah.",
         "A variable is a name for an object. After b = a both names have the same list and a change through one is visible through the other. A copy is made by a.copy() or the slice a[:]. The value None means “nothing here” and you ask for it with is None. The operator is compares identity, == compares contents."),
        ("Podmínka not x platí pro None, ale také pro nulu, prázdný text a prázdný seznam.", "The condition not x holds for None, but also for zero, an empty text and an empty list."),
        code("""
            police = [3, 1]
            druha = police
            treti = police[:]
            druha.append({v})
            print(len(police), len(treti))
        """), 5, ["2 2", "3 2", "3 3"],
        ("druha je jiné jméno pro police, a tak police naroste na tři prvky. Řez vytvořil samostatnou kopii se dvěma.",
         "druha is another name for police, so police grows to three items. The slice made a separate copy with two."),
        ("Vrať seznam n řádků. Každý řádek je [0, 0], jen první má na začátku 1. Každý řádek musí být samostatný seznam.",
         "Return a list of n rows. Each row is [0, 0], only the first one starts with 1. Every row must be a separate list."),
        "def cviceni(n):\n    pass\n",
        code("""
            def cviceni(n):
                radky = []
                for i in range(n):
                    radky.append([0, 0])
                radky[0][0] = 1
                return radky
        """), correct=1, note=("Změň přidané číslo. Které délky na něm závisí?", "Change the added number. Which lengths depend on it?"))
    py.practice("py_aliases", ("Oprav: kopie, která není kopie", "Fix: a copy that is no copy"),
        ("Funkce má vrátit dvojici seznamů: původní [n, n + 1] a jeho kopii s nulou na konci. Nula se ale objeví v obou. Oprav ji.",
         "The function should return a pair of lists: the original [n, n + 1] and its copy with a zero at the end. The zero shows up in both though. Fix it."),
        code("""
            def cviceni(n):
                puvodni = [n, n + 1]
                kopie = puvodni
                kopie.append(0)
                return [puvodni, kopie]
        """),
        code("""
            def cviceni(n):
                puvodni = [n, n + 1]
                kopie = puvodni.copy()
                kopie.append(0)
                return [puvodni, kopie]
        """))
    py.practice("py_aliases", ("První skutečná hodnota", "The first real value"),
        ("Dostaneš seznam, ve kterém může být None. Vrať první hodnotu, která není None. Nula a prázdný text jsou skutečné hodnoty. Když tam žádná není, vrať None.",
         "You get a list that may contain None. Return the first value that is not None. Zero and an empty text are real values. When there is none, return None."),
        "def cviceni(hodnoty):\n    pass\n",
        code("""
            def cviceni(hodnoty):
                for hodnota in hodnoty:
                    if hodnota is not None:
                        return hodnota
                return None
        """), tests=priklady([[None, 7, 3]], [[None, 0, 5]], [["", None]], [[None, None]], [[]]))

    py.topic("py_tuples", 6, ("N-tice a rozbalení", "Tuples and unpacking"),
        ("N-tice (3, 7) drží pevnou skupinu hodnot, které už nejde vyměnit. Zápis x, y = bod ji rozbalí do jmen a a, b = b, a hodnoty prohodí. Hvězdička posbírá zbytek: prvni, *dalsi = seznam. Rozbalovat jde i v hlavičce cyklu, enumerate(seznam) tak dá pořadí a hodnotu. Pořadí začíná nulou, enumerate(seznam, start=1) jedničkou.",
         "A tuple (3, 7) holds a fixed group of values that cannot be replaced. x, y = point unpacks it into names and a, b = b, a swaps values. A star collects the rest: prvni, *dalsi = seznam. You can also unpack in a loop header, so enumerate(seznam) gives the position and the value. Positions start at zero, with enumerate(seznam, start=1) at one."),
        ("Počet jmen vlevo musí sedět s počtem hodnot, jinak přijde ValueError.", "The number of names on the left must match the number of values, otherwise you get a ValueError."),
        code("""
            a, b = 2, {v}
            a, b = b, a + b
            print(a, b)
        """), 5, ["5 10", "2 7", "5 7"],
        ("Pravá strana se spočítá se starými hodnotami: 5 a 2 + 5. Teprve potom se přiřadí.",
         "The right side is computed with the old values: 5 and 2 + 5. Only then are they assigned."),
        ("Výprava trvá n dní. Vrať dvojici: počet celých týdnů a kolik dní zbývá.", "An expedition takes n days. Return a pair: the number of whole weeks and how many days are left."),
        "def cviceni(n):\n    pass\n", "def cviceni(n):\n    return n // 7, n % 7\n", correct=2)
    py.practice("py_tuples", ("Oprav: ztracená hodnota", "Fix: the lost value"),
        ("Funkce má prohodit a a b a vrátit je jako dvojici. Jedna hodnota se ale cestou ztratí. Oprav prohození.",
         "The function should swap a and b and return them as a pair. One value gets lost on the way though. Fix the swap."),
        code("""
            def cviceni(a, b):
                a = b
                b = a
                return a, b
        """),
        code("""
            def cviceni(a, b):
                a, b = b, a
                return a, b
        """), tests=priklady(["{a}", "{b}"], [1, 2], ["{b}", "{a}"]), params={"a": [2, 9], "b": [11, 30]})
    py.practice("py_tuples", ("Místa v řadě", "Places in a row"),
        ("Dostaneš seznam čísel. Vrať seznam dvojic (pořadí, číslo) jen pro kladná čísla. Pořadí se počítá od 1 v původním seznamu.",
         "You get a list of numbers. Return a list of pairs (position, number) for the positive numbers only. Positions count from 1 in the original list."),
        "def cviceni(cisla):\n    pass\n",
        code("""
            def cviceni(cisla):
                vysledek = []
                for poradi, cislo in enumerate(cisla, start=1):
                    if cislo > 0:
                        vysledek.append((poradi, cislo))
                return vysledek
        """), tests=priklady([[4, -2, 7]], [[0, 9]], [[]], [[-1, -5]], [[3]]))

    # ================================================================ oblast 7

    py.topic("py_records", 7, ("Slovník jako záznam", "A dictionary as a record"),
        ("Slovník spojuje klíče s hodnotami: kun = {\"jmeno\": \"Vranka\"}. Hodnotu přečteš i změníš přes kun[\"jmeno\"], neznámý klíč při zápisu vznikne. Dotaz \"krok\" in kun zjistí, zda klíč existuje, a get(klíč, náhrada) se obejde bez chyby.",
         "A dictionary connects keys with values: kun = {\"jmeno\": \"Vranka\"}. You read and change a value with kun[\"jmeno\"], writing to an unknown key creates it. \"krok\" in kun tells whether a key exists and get(key, fallback) avoids an error."),
        ("Čtení neznámého klíče hranatými závorkami skončí chybou KeyError.", "Reading an unknown key with square brackets ends with a KeyError."),
        code("""
            kun = {"jmeno": "Vranka", "krok": {v}}
            kun["krok"] += 2
            print(kun["krok"], kun.get("barva", "?"))
        """), 4, ["6 ?", "4 ?", "6 None"],
        ("Klíč krok se zvětší na 6. Klíč barva chybí, get proto vrátí svou náhradu.", "The key krok grows to 6. The key barva is missing, so get returns its fallback."),
        ("Vrať záznam o nákladu s klíči kusu (n), cena (tři zlaté za kus) a velky (True pro víc než 10 kusů, jinak False).",
         "Return a record of a load with the keys kusu (n), cena (three gold per piece) and velky (True for more than 10 pieces, otherwise False)."),
        "def cviceni(n):\n    pass\n", "def cviceni(n):\n    return {\"kusu\": n, \"cena\": n * 3, \"velky\": n > 10}\n")
    py.practice("py_records", ("Oprav: chybějící měšec", "Fix: the missing purse"),
        ("Funkce přidá poutníkovi jeden zlatý a vrátí, kolik má. Když v záznamu klíč zlato není, začíná se od nuly. Teď v tom případě spadne. Oprav ji.",
         "The function gives a pilgrim one gold coin and returns how much they have. When the record has no key zlato, it starts from zero. Now it crashes in that case. Fix it."),
        code("""
            def cviceni(poutnik):
                poutnik["zlato"] = poutnik["zlato"] + 1
                return poutnik["zlato"]
        """),
        code("""
            def cviceni(poutnik):
                poutnik["zlato"] = poutnik.get("zlato", 0) + 1
                return poutnik["zlato"]
        """), tests=priklady([{"zlato": 5}], [{"jmeno": "Ota"}], [{}], [{"zlato": 0}]))
    py.practice("py_records", ("Váha povozů", "The weight of wagons"),
        ("Dostaneš seznam záznamů s klíčem vaha. Některé mají i klíč naklad. Vrať součet všech vah a nákladů.",
         "You get a list of records with the key vaha (weight). Some also have the key naklad (load). Return the sum of all weights and loads."),
        "def cviceni(povozy):\n    pass\n",
        code("""
            def cviceni(povozy):
                celkem = 0
                for povoz in povozy:
                    celkem += povoz["vaha"] + povoz.get("naklad", 0)
                return celkem
        """), tests=priklady([[{"vaha": 5}, {"vaha": 4, "naklad": 10}]], [[{"vaha": 7, "naklad": 0}]], [[]], [[{"vaha": 1}, {"vaha": 2}]]))

    py.topic("py_classes", 7, ("Třídy a objekty", "Classes and objects"),
        ("Třída spojí data a funkce, které s nimi pracují. __init__ připraví nový objekt, self je objekt, na kterém metodu voláš. Data ukládej do self.jméno. Metoda __str__ určuje text pro print a str. Každé zavolání třídy vytvoří nový objekt.",
         "A class joins data with the functions that work on them. __init__ prepares a new object, self is the object the method is called on. Store data in self.name. The method __str__ decides the text for print and str. Every call of the class creates a new object."),
        ("Seznam zapsaný přímo ve třídě sdílejí všechny objekty. Patří do __init__.", "A list written directly in the class is shared by all objects. It belongs in __init__."),
        code("""
            class Pochoden:
                def __init__(self, olej):
                    self.olej = olej

                def hor(self):
                    self.olej -= 1


            prvni = Pochoden({v})
            druha = Pochoden(9)
            prvni.hor()
            prvni.hor()
            print(prvni.olej, druha.olej)
        """), 6, ["4 7", "4 9", "6 9"],
        ("Metoda hor mění jen objekt, na kterém ji voláš. Druhá pochodeň zůstane plná.", "The method hor changes only the object it is called on. The second torch stays full."),
        ("Dopiš třídu Studna: metoda naber vezme jeden litr, když nějaký je, a vrátí True, jinak vrátí False. Funkci cviceni neměň, vrací úspěchy tří nabrání.",
         "Complete the class Studna: the method naber takes one litre if there is any and returns True, otherwise it returns False. Do not change the function cviceni, it returns the outcomes of three attempts."),
        code("""
            class Studna:
                def __init__(self, litry):
                    self.litry = litry

                def naber(self):
                    pass


            def cviceni(n):
                studna = Studna(n % 4)
                return [studna.naber(), studna.naber(), studna.naber()]
        """),
        code("""
            class Studna:
                def __init__(self, litry):
                    self.litry = litry

                def naber(self):
                    if self.litry == 0:
                        return False
                    self.litry -= 1
                    return True


            def cviceni(n):
                studna = Studna(n % 4)
                return [studna.naber(), studna.naber(), studna.naber()]
        """), correct=1)
    py.practice("py_classes", ("Oprav: zapomenuté self", "Fix: the forgotten self"),
        ("Měšec má po vložení n zlatých vypsat „Měšec: N zl“. Vložené zlaté se ale ztratí. Oprav metodu vloz.",
         "After n gold coins are put in, the purse should show “Měšec: N zl”. The coins get lost though. Fix the method vloz."),
        code("""
            class Mesec:
                def __init__(self):
                    self.zlato = 0

                def vloz(self, kolik):
                    zlato = self.zlato + kolik

                def __str__(self):
                    return f"Měšec: {self.zlato} zl"


            def cviceni(n):
                mesec = Mesec()
                mesec.vloz(n)
                mesec.vloz(1)
                return str(mesec)
        """),
        code("""
            class Mesec:
                def __init__(self):
                    self.zlato = 0

                def vloz(self, kolik):
                    self.zlato = self.zlato + kolik

                def __str__(self):
                    return f"Měšec: {self.zlato} zl"


            def cviceni(n):
                mesec = Mesec()
                mesec.vloz(n)
                mesec.vloz(1)
                return str(mesec)
        """))
    py.practice("py_classes", ("Závod dvou koní", "A race of two horses"),
        ("Napiš třídu Kun se jménem a uběhnutou dálkou a metodou bez(metry). Funkce dostane kroky prvního a druhého koně jako dva seznamy a vrátí dvojici jejich celkových dálek.",
         "Write a class Kun with a name, the distance covered and a method bez(metres). The function gets the steps of the first and the second horse as two lists and returns the pair of their total distances."),
        code("""
            class Kun:
                pass


            def cviceni(prvni, druhy):
                pass
        """),
        code("""
            class Kun:
                def __init__(self, jmeno):
                    self.jmeno = jmeno
                    self.dalka = 0

                def bez(self, metry):
                    self.dalka += metry


            def cviceni(prvni, druhy):
                vranka = Kun("Vranka")
                sipek = Kun("Šípek")
                for metry in prvni:
                    vranka.bez(metry)
                for metry in druhy:
                    sipek.bez(metry)
                return vranka.dalka, sipek.dalka
        """), tests=priklady([[5, 5], [8]], [[1, 2, 3], [6]], [[], []], [[], [4, 0]]))

    py.topic("py_inheritance", 7, ("Dědičnost", "Inheritance"),
        ("class Drak(Bytost) převezme všechny metody předka. Metoda stejného jména tu zděděnou nahradí a super() zavolá verzi předka. Volající se na druh ptát nemusí: zavolá metodu a každý objekt odpoví po svém.",
         "class Drak(Bytost) takes over all methods of the parent. A method of the same name replaces the inherited one and super() calls the parent's version. The caller need not ask about the kind: it calls the method and every object answers in its own way."),
        ("Vlastní __init__ potomka nahradí ten zděděný. Bez super().__init__(…) data předka nevzniknou.", "The child's own __init__ replaces the inherited one. Without super().__init__(…) the parent's data are never created."),
        code("""
            class Zbran:
                def sila(self):
                    return {v}


            class OhnivyMec(Zbran):
                def sila(self):
                    return super().sila() * 2


            print(Zbran().sila(), OhnivyMec().sila())
        """), 3, ["3 3", "6 6", "3 6"],
        ("Meč si od předka vezme trojku a zdvojnásobí ji. Obyčejné zbraně se to netýká.", "The sword takes the three from its parent and doubles it. The plain weapon is not affected."),
        ("Napiš třídu Rytir, potomka třídy Bojovnik, jehož útok je o 4 větší než útok předka. Funkci cviceni neměň.",
         "Write the class Rytir, a child of Bojovnik, whose attack is 4 greater than the parent's. Do not change the function cviceni."),
        code("""
            class Bojovnik:
                def __init__(self, uroven):
                    self.uroven = uroven

                def utok(self):
                    return self.uroven * 2


            class Rytir(Bojovnik):
                pass


            def cviceni(n):
                return [Bojovnik(n).utok(), Rytir(n).utok()]
        """),
        code("""
            class Bojovnik:
                def __init__(self, uroven):
                    self.uroven = uroven

                def utok(self):
                    return self.uroven * 2


            class Rytir(Bojovnik):
                def utok(self):
                    return super().utok() + 4


            def cviceni(n):
                return [Bojovnik(n).utok(), Rytir(n).utok()]
        """), correct=2)
    py.practice("py_inheritance", ("Oprav: loď bez délky", "Fix: a boat without a length"),
        ("Plachetnice je loď s plachtami. Funkce má vrátit délku lodi krát počet plachet, ale spadne, protože délka v objektu chybí. Oprav třídu Plachetnice.",
         "A sailing boat is a boat with sails. The function should return the length of the boat times the number of sails, but it crashes because the object has no length. Fix the class Plachetnice."),
        code("""
            class Lod:
                def __init__(self, delka):
                    self.delka = delka


            class Plachetnice(Lod):
                def __init__(self, delka, plachet):
                    self.plachet = plachet


            def cviceni(n):
                lod = Plachetnice(n, 3)
                return lod.delka * lod.plachet
        """),
        code("""
            class Lod:
                def __init__(self, delka):
                    self.delka = delka


            class Plachetnice(Lod):
                def __init__(self, delka, plachet):
                    super().__init__(delka)
                    self.plachet = plachet


            def cviceni(n):
                lod = Plachetnice(n, 3)
                return lod.delka * lod.plachet
        """))
    py.practice("py_inheritance", ("Mýtné bez otázek", "Toll without questions"),
        ("Pěší platí 1 zl. Napiš dva potomky třídy Pesi: Jezdec platí o 2 víc než pěší, Povoz pětkrát tolik co pěší. Funkce dostane počty pěších, jezdců a povozů a vrátí celkové mýtné. Částky počítej metodou mytne.",
         "A walker pays 1 zl. Write two child classes of Pesi: Jezdec pays 2 more than a walker, Povoz five times as much as a walker. The function gets the numbers of walkers, riders and wagons and returns the total toll. Compute the amounts with the method mytne."),
        code("""
            class Pesi:
                def mytne(self):
                    return 1


            def cviceni(pesich, jezdcu, povozu):
                pass
        """),
        code("""
            class Pesi:
                def mytne(self):
                    return 1


            class Jezdec(Pesi):
                def mytne(self):
                    return super().mytne() + 2


            class Povoz(Pesi):
                def mytne(self):
                    return super().mytne() * 5


            def cviceni(pesich, jezdcu, povozu):
                return pesich * Pesi().mytne() + jezdcu * Jezdec().mytne() + povozu * Povoz().mytne()
        """), tests=priklady(["{a}", 1, 1], [2, 0, 3], [0, 0, 0], ["{a}", "{b}", 0]))

    py.topic("py_dataclass", 7, ("Datové třídy", "Data classes"),
        ("Dekorátor @dataclass vytvoří __init__, výpis i porovnání podle seznamu položek s typy. Výchozí hodnotu napíšeš za rovnítko a taková položka patří až za povinné. Metody přidáš jako do každé třídy. Dva objekty se stejnými hodnotami se přes == rovnají.",
         "The decorator @dataclass creates __init__, the printed form and comparison from a list of fields with types. A default value goes after an equals sign and such a field comes after the required ones. You add methods as in any class. Two objects with the same values are equal with ==."),
        ("Prázdný seznam jako výchozí hodnotu dataclass odmítne. Zapiš field(default_factory=list).", "A dataclass rejects an empty list as a default. Write field(default_factory=list)."),
        code("""
            from dataclasses import dataclass


            @dataclass
            class Mince:
                hodnota: int
                kov: str = "měď"


            print(Mince({v}))
            print(Mince(1) == Mince(1))
        """), 5, ["Mince(hodnota=5, kov='měď')\nTrue", "Mince(5)\nFalse", "Mince(hodnota=5)\nTrue"],
        ("Výpis ukáže všechny položky i s výchozí hodnotou. Dataclass porovnává obsah, ne totožnost.", "The printed form shows all fields including the default. A dataclass compares contents, not identity."),
        ("Napiš datovou třídu Dlazdice s položkami sirka a delka a metodou plocha. Funkce vrátí plochu dlaždice n krát n + 2.",
         "Write a data class Dlazdice with the fields sirka and delka and a method plocha. The function returns the area of a tile n by n + 2."),
        code("""
            from dataclasses import dataclass


            def cviceni(n):
                pass
        """),
        code("""
            from dataclasses import dataclass


            @dataclass
            class Dlazdice:
                sirka: int
                delka: int

                def plocha(self):
                    return self.sirka * self.delka


            def cviceni(n):
                return Dlazdice(n, n + 2).plocha()
        """))
    py.practice("py_dataclass", ("Oprav: truhla se seznamem", "Fix: a chest with a list"),
        ("Každá truhla má mít vlastní, na začátku prázdný seznam věcí. Python ale třídu v tomto tvaru odmítne. Oprav zápis výchozí hodnoty. Funkce má vrátit počet věcí v obou truhlách.",
         "Every chest should have its own list of things, empty at first. Python rejects the class in this form though. Fix the default value. The function should return the number of things in both chests."),
        code("""
            from dataclasses import dataclass, field


            @dataclass
            class Truhla:
                veci: list = []


            def cviceni(n):
                prvni = Truhla()
                druha = Truhla()
                for i in range(n):
                    prvni.veci.append(i)
                return len(prvni.veci), len(druha.veci)
        """),
        code("""
            from dataclasses import dataclass, field


            @dataclass
            class Truhla:
                veci: list = field(default_factory=list)


            def cviceni(n):
                prvni = Truhla()
                druha = Truhla()
                for i in range(n):
                    prvni.veci.append(i)
                return len(prvni.veci), len(druha.veci)
        """))
    py.practice("py_dataclass", ("Stejné karty", "Matching cards"),
        ("Dostaneš dvě karty jako dvojice čísel (barva, hodnota). Vytvoř z nich objekty datové třídy Karta a vrať True, když jsou stejné, jinak False.",
         "You get two cards as pairs of numbers (suit, value). Turn them into objects of a data class Karta and return True when they are equal, otherwise False."),
        code("""
            from dataclasses import dataclass


            class Karta:
                pass


            def cviceni(prvni, druha):
                pass
        """),
        code("""
            from dataclasses import dataclass


            @dataclass
            class Karta:
                barva: int
                hodnota: int


            def cviceni(prvni, druha):
                barva, hodnota = prvni
                druha_barva, druha_hodnota = druha
                return Karta(barva, hodnota) == Karta(druha_barva, druha_hodnota)
        """), tests=priklady([[1, 7], [1, 7]], [[1, 7], [2, 7]], [[3, 0], [0, 3]], [[0, 0], [0, 0]]))

    py.topic("familiar", 7, ("Paměť pomocníka", "The familiar's memory"),
        ("Po world.summon() volá hra znovu a znovu update(owl, world, state). Místní proměnné po každém volání zmizí, slovník state zůstane. Patří jedné sově a na začátku je prázdný. Proto první čtení přes state.get(klíč, 0).",
         "After world.summon() the game calls update(owl, world, state) again and again. Local variables vanish after every call, the dictionary state stays. It belongs to one owl and is empty at first. That is why the first read uses state.get(key, 0)."),
        ("state = {} uvnitř update jen přelepí místní jméno. Paměť sovy se tím nevymaže ani nezmění.", "state = {} inside update only moves the local name. It neither clears nor changes the owl's memory."),
        code("""
            def update(owl, world, state):
                state["volani"] = state.get("volani", 0) + 1


            pamet = {}
            for i in range({v}):
                update(None, None, pamet)
            print(pamet["volani"])
        """), 4, ["1", "4", "0"],
        ("Všechna volání dostanou týž slovník, a počet proto roste.", "All calls get the same dictionary, so the count grows."),
        ("Sova smí vystřelit při každém čtvrtém volání update. Funkce napodobí n volání. Vrať, kolikrát vystřelila.",
         "The owl may shoot on every fourth call of update. The function imitates n calls. Return how many times it shot."),
        code("""
            def update(state):
                pass


            def cviceni(n):
                state = {}
                for i in range(n):
                    update(state)
                return state.get("strel", -1)
        """),
        code("""
            def update(state):
                state["volani"] = state.get("volani", 0) + 1
                state["strel"] = state["volani"] // 4


            def cviceni(n):
                state = {}
                for i in range(n):
                    update(state)
                return state.get("strel", -1)
        """), correct=1)
    py.practice("familiar", ("Oprav: sova bez paměti", "Fix: the owl without a memory"),
        ("Sova má sčítat všechnu manu, kterou viděla. Pokaždé ale začíná znovu. Oprav update, funkci cviceni neměň.",
         "The owl should add up all the mana it has seen. It starts over every time though. Fix update, do not change the function cviceni."),
        code("""
            def update(mana, state):
                state["celkem"] = 0
                state["celkem"] += mana


            def cviceni(n):
                state = {}
                for mana in [n, 2, 3]:
                    update(mana, state)
                return state["celkem"]
        """),
        code("""
            def update(mana, state):
                state["celkem"] = state.get("celkem", 0) + mana


            def cviceni(n):
                state = {}
                for mana in [n, 2, 3]:
                    update(mana, state)
                return state["celkem"]
        """))
    py.practice("familiar", ("Kolikrát se cíl změnil", "How often the target changed"),
        ("Sova dostává při každém volání číslo cíle. Vrať, kolikrát byl cíl jiný než při minulém volání. První cíl se za změnu nepočítá. Minulý cíl drž ve slovníku state.",
         "The owl gets a target number on every call. Return how many times the target differed from the previous call. The first target does not count as a change. Keep the previous target in the dictionary state."),
        code("""
            def update(cil, state):
                pass


            def cviceni(cile):
                state = {}
                for cil in cile:
                    update(cil, state)
                return state.get("zmen")
        """),
        code("""
            def update(cil, state):
                state.setdefault("zmen", 0)
                if "cil" in state and state["cil"] != cil:
                    state["zmen"] += 1
                state["cil"] = cil


            def cviceni(cile):
                state = {}
                for cil in cile:
                    update(cil, state)
                return state.get("zmen")
        """), tests=priklady([[1, 1, 2, 1]], [[5]], [[0, 0, 0]], [[3, 0, 3, 0]]))

    # ================================================================ oblast 8

    py.topic("py_sorting", 8, ("Řazení a lambda", "Sorting and lambda"),
        ("sorted(data) vrátí nový seřazený seznam, data.sort() seřadí seznam na místě. key je funkce, která z prvku vybere, podle čeho řadit, často krátká lambda x: x[1]. reverse=True obrátí směr. Stejný key berou i max a min: max(data, key=lambda x: x[1]) vrátí prvek s největší druhou složkou, při shodě první takový. Klíč smí být n-tice, pak další složka rozhodne při shodě.",
         "sorted(data) returns a new ordered list, data.sort() orders the list in place. key is a function that picks what to sort an item by, often a short lambda x: x[1]. reverse=True turns the direction. max and min take the same key: max(data, key=lambda x: x[1]) returns the item with the largest second part, the first one on a tie. The key may be a tuple, then the next part breaks ties."),
        ("data = data.sort() data zahodí, protože sort vrací None.", "data = data.sort() throws the data away, because sort returns None."),
        code("""
            hole = [("dub", 7), ("tis", {v}), ("buk", 2)]
            poradi = sorted(hole, key=lambda hul: hul[1])
            print(poradi[0][0], poradi[-1][0])
        """), 9, ["buk tis", "dub buk", "tis buk"],
        ("Řadí se podle síly od nejmenší: buk 2, dub 7, tis 9.", "Sorting goes by power from the smallest: buk 2, dub 7, tis 9."),
        ("Seřaď čísla podle poslední číslice, při shodě od menšího. Všechna jsou nezáporná.", "Sort the numbers by their last digit, ties from the smaller one. All are non-negative."),
        "def cviceni(cisla):\n    pass\n", "def cviceni(cisla):\n    return sorted(cisla, key=lambda cislo: (cislo % 10, cislo))\n",
        tests=priklady([[21, 13, 40]], [[15, 5, 2]], [[]], [[99, 9, 19, 0]]))
    py.practice("py_sorting", ("Oprav: seznam, který zmizel", "Fix: the list that vanished"),
        ("Funkce má vrátit tři největší čísla od největšího. Místo toho spadne. Oprav řazení.",
         "The function should return the three largest numbers from the largest. It crashes instead. Fix the sorting."),
        code("""
            def cviceni(cisla):
                poradi = cisla.sort(reverse=True)
                return poradi[:3]
        """),
        code("""
            def cviceni(cisla):
                poradi = sorted(cisla, reverse=True)
                return poradi[:3]
        """), tests=priklady([[4, 9, 1, 7]], [[2, 2, 5]], [[]], [[8]]))
    py.practice("py_sorting", ("Vítěz soutěže", "The winner of the contest"),
        ("Dostaneš dvojice (jméno, body). Vrať jméno s nejvíc body, při shodě to dřívější podle abecedy. Seznam není prázdný.",
         "You get pairs (name, points). Return the name with the most points, on a tie the one earlier in the alphabet. The list is not empty."),
        "def cviceni(vysledky):\n    pass\n",
        code("""
            def cviceni(vysledky):
                poradi = sorted(vysledky, key=lambda dvojice: (-dvojice[1], dvojice[0]))
                return poradi[0][0]
        """), tests=priklady([[["Ota", 3], ["Iva", 8]]], [[["Jan", 5], ["Ada", 5]]], [[["Bo", 0]]], [[["Eva", -2], ["Dan", -1]]]))

    py.topic("py_comprehensions", 8, ("Tvorba kolekcí výrazem", "Comprehensions"),
        ("[x * 2 for x in data if x > 0] vytvoří nový seznam: vlevo je, co uložit, uprostřed odkud brát a na konci, co pustit dál. Složené závorky s dvojtečkou vytvoří slovník {k: v for …}. Bez závorek navíc jde stejný zápis poslat přímo do sum, max nebo sorted.",
         "[x * 2 for x in data if x > 0] builds a new list: on the left is what to store, in the middle where to take it from and at the end what to let through. Braces with a colon build a dictionary {k: v for …}. Without extra brackets the same notation can go straight into sum, max or sorted."),
        ("Podmínka výběru patří až za for. Chceš-li if vlevo, musí mít i else: a if b else c.", "The selecting condition goes after the for. If you want an if on the left, it must have an else too: a if b else c."),
        code("""
            vahy = [1, 4, {v}]
            print([vaha + 1 for vaha in vahy if vaha > 3])
        """), 6, ["[2, 5, 7]", "[4, 6]", "[5, 7]"],
        ("Jednička neprojde. Ze 4 a 6 vznikne 5 a 7.", "One does not pass. 4 and 6 become 5 and 7."),
        ("Vrať seznam druhých mocnin sudých čísel od 1 do n včetně.", "Return a list of the squares of the even numbers from 1 to n inclusive."),
        "def cviceni(n):\n    pass\n", "def cviceni(n):\n    return [cislo * cislo for cislo in range(1, n + 1) if cislo % 2 == 0]\n", correct=2)
    py.practice("py_comprehensions", ("Oprav: podmínka na špatném místě", "Fix: a condition in the wrong place"),
        ("Funkce má vrátit jen čísla větší než 3, každé zvětšené o 10. Python ale zápis odmítne. Oprav ho.",
         "The function should return only the numbers above 3, each increased by 10. Python rejects the notation though. Fix it."),
        "def cviceni(cisla):\n    return [cislo + 10 if cislo > 3 for cislo in cisla]\n",
        "def cviceni(cisla):\n    return [cislo + 10 for cislo in cisla if cislo > 3]\n",
        tests=priklady([[1, 5, 4]], [[3, 3]], [[]], [[10, -4, 20]]))
    py.practice("py_comprehensions", ("Vyrovnaná mřížka", "The flattened grid"),
        ("Dostaneš mřížku jako seznam řádků. Vrať jeden seznam všech nenulových čísel po řádcích.",
         "You get a grid as a list of rows. Return a single list of all non-zero numbers row by row."),
        "def cviceni(mrizka):\n    pass\n",
        "def cviceni(mrizka):\n    return [cislo for radek in mrizka for cislo in radek if cislo != 0]\n",
        tests=priklady([[[1, 0], [0, 4]]], [[[7]]], [[]], [[[0, 0], [], [-2]]]))

    py.topic("py_dicts", 8, ("Slovníky a množiny v algoritmech", "Dictionaries and sets in algorithms"),
        ("Slovník najde hodnotu podle klíče hned, bez procházení seznamu. Četnosti spočítáš přes pocty[x] = pocty.get(x, 0) + 1. for klic, hodnota in d.items() projde dvojice, d.values() dá jen hodnoty, takže sum(d.values()) je sečte. del d[klic] položku smaže. Množina {1, 2} drží každou hodnotu jednou, mnozina.add(x) do ní přidá, x in mnozina odpoví hned a umí průnik &, sjednocení | a rozdíl -.",
         "A dictionary finds a value by key at once, without walking a list. Count occurrences with pocty[x] = pocty.get(x, 0) + 1. for klic, hodnota in d.items() goes through pairs, d.values() gives only the values, so sum(d.values()) adds them up. del d[klic] deletes an entry. A set {1, 2} holds each value once, mnozina.add(x) adds to it, x in mnozina answers at once and it offers intersection &, union | and difference -."),
        ("Prázdné závorky {} jsou slovník. Prázdnou množinu vytvoří set().", "Empty braces {} are a dictionary. An empty set is made by set()."),
        code("""
            pocty = {}
            for runa in ["led", "kov", "led"]:
                pocty[runa] = pocty.get(runa, 0) + {v}
            print(pocty["led"], len(pocty))
        """), 1, ["1 3", "2 2", "2 3"],
        ("led přišel dvakrát, klíče jsou jen dva.", "led came twice and there are only two keys."),
        ("Vrať slovník četností: každé číslo ze seznamu převeď na text a použij jako klíč, hodnota je počet výskytů.",
         "Return a dictionary of frequencies: turn each number from the list into text and use it as a key, the value is the number of occurrences."),
        "def cviceni(cisla):\n    pass\n",
        code("""
            def cviceni(cisla):
                pocty = {}
                for cislo in cisla:
                    klic = str(cislo)
                    pocty[klic] = pocty.get(klic, 0) + 1
                return pocty
        """), tests=priklady([[3, 5, 3]], [[7]], [[]], [[0, 0, 0, -1]]), correct=1)
    py.practice("py_dicts", ("Oprav: jen klíče nestačí", "Fix: keys alone are not enough"),
        ("Funkce má sečíst hodnoty větší než 2. Cyklus ale dostává jen klíče a spadne. Oprav průchod slovníkem.",
         "The function should add up the values greater than 2. The loop only gets the keys though and crashes. Fix the walk through the dictionary."),
        code("""
            def cviceni(zasoby):
                celkem = 0
                for vec, kusu in zasoby:
                    if kusu > 2:
                        celkem += kusu
                return celkem
        """),
        code("""
            def cviceni(zasoby):
                celkem = 0
                for vec, kusu in zasoby.items():
                    if kusu > 2:
                        celkem += kusu
                return celkem
        """), tests=priklady([{"jíl": 5, "měď": 1}], [{"runa": 3, "kámen": 4}], [{}], [{"sůl": 2}]))
    py.practice("py_dicts", ("Společné runy", "Shared runes"),
        ("Dostaneš dva seznamy čísel, i s opakováním. Vrať seřazený seznam čísel, která jsou v obou, každé jednou.",
         "You get two lists of numbers, possibly with repeats. Return a sorted list of the numbers present in both, each once."),
        "def cviceni(prvni, druhy):\n    pass\n", "def cviceni(prvni, druhy):\n    return sorted(set(prvni) & set(druhy))\n",
        tests=priklady([[5, 1, 5], [5, 9, 1]], [[2], [3]], [[], [1]], [[4, 4], [4]]))

    # ================================================================ oblast 9

    py.topic("exceptions", 9, ("Výjimky", "Exceptions"),
        ("Když operace nejde provést, Python vyhodí výjimku. except ValueError zachytí jen uvedený druh, else proběhne bez chyby a finally vždycky. Vlastní kontrola ohlásí potíž přes raise ValueError(\"proč\"). Text najdeš v chyba po except ValueError as chyba.",
         "When an operation cannot be done, Python raises an exception. except ValueError catches only the named kind, else runs when there was no error and finally always runs. Your own check reports trouble with raise ValueError(\"why\"). The text is in chyba after except ValueError as chyba."),
        ("Holé except skryje i překlepy. Chytej konkrétní druh a do try dej jen to, co může selhat.", "A bare except hides typos as well. Catch a specific kind and put only what may fail into try."),
        code("""
            try:
                podil = 12 // ({v} - 4)
                print("podíl", podil)
            except ZeroDivisionError:
                print("nejde")
            finally:
                print("konec")
        """), 4, ["podíl 0\nkonec", "nejde", "nejde\nkonec"],
        ("4 - 4 je nula, dělení vyhodí výjimku. finally proběhne i po except.", "4 - 4 is zero, the division raises an exception. finally runs after except as well."),
        ("Dostaneš seznam textů. Vrať součet těch, které jdou převést na celé číslo, ostatní přeskoč.",
         "You get a list of texts. Return the sum of those that can be converted to a whole number, skip the others."),
        "def cviceni(texty):\n    pass\n",
        code("""
            def cviceni(texty):
                celkem = 0
                for text in texty:
                    try:
                        celkem += int(text)
                    except ValueError:
                        continue
                return celkem
        """), tests=priklady([["4", "x", "3"]], [["-2", "10"]], [[]], [["", "1.5"]]), correct=2)
    py.practice("exceptions", ("Oprav: chycená, ale jiná", "Fix: caught, but a different one"),
        ("Funkce hledá cenu ve slovníku, pro neznámou věc má vrátit -1. Místo toho spadne. Oprav druh zachycené chyby.",
         "The function looks up a price in a dictionary, for an unknown thing it should return -1. It crashes instead. Fix the kind of error it catches."),
        code("""
            def cviceni(ceny, hledane):
                try:
                    return ceny[hledane[0]]
                except ValueError:
                    return -1
        """),
        code("""
            def cviceni(ceny, hledane):
                try:
                    return ceny[hledane[0]]
                except KeyError:
                    return -1
        """), tests=priklady([{"sůl": 4}, ["sůl"]], [{"sůl": 4}, ["med"]], [{}, ["sůl"]], [{"led": 0}, ["led"]]))
    py.practice("exceptions", ("Vyhoď ji sám", "Raise it yourself"),
        ("Napiš funkci over: pro číslo menší než 10 vyhodí ValueError se zprávou „málo: N“, jinak vrátí jeho dvojnásobek. Funkci cviceni neměň.",
         "Write the function over: for a number below 10 it raises a ValueError with the message “málo: N”, otherwise it returns twice the number. Do not change the function cviceni."),
        code("""
            def over(cislo):
                pass


            def cviceni(n):
                try:
                    return over(n)
                except ValueError as chyba:
                    return str(chyba)
        """),
        code("""
            def over(cislo):
                if cislo < 10:
                    raise ValueError(f"málo: {cislo}")
                return cislo * 2


            def cviceni(n):
                try:
                    return over(n)
                except ValueError as chyba:
                    return str(chyba)
        """), tests=priklady(["{a}"], ["{b}"], [10], [9], [0]), params={"a": [2, 9], "b": [11, 30]})

    py.topic("py_own_errors", 9, ("Vlastní výjimky", "Your own exceptions"),
        ("class MaloMany(Exception): pass založí vlastní druh chyby. Volající ho pozná podle jména a nezamění s cizí ValueError. Co se stalo, řekneš zprávou: raise MaloMany(\"chybí 3\"), a přečteš ji přes str(chyba). Společný předek dovolí chytit celou skupinu jedním except.",
         "class MaloMany(Exception): pass creates your own kind of error. The caller recognises it by name and does not confuse it with someone else's ValueError. Say what happened in the message: raise MaloMany(\"missing 3\") and read it with str(chyba). A shared parent lets one except catch the whole group."),
        ("Výjimka se musí vyhodit slovem raise. Samotné MaloMany() jen vytvoří objekt a nic se nestane.", "An exception must be thrown with raise. MaloMany() alone only creates an object and nothing happens."),
        code("""
            class MaloMany(Exception):
                pass


            def sesli(mana):
                if mana < 5:
                    raise MaloMany(f"chybí {5 - mana}")
                return "blesk"


            try:
                print(sesli({v}))
            except MaloMany as chyba:
                print(chyba)
        """), 3, ["blesk", "chybí 2", "MaloMany"],
        ("Mana 3 nestačí, raise předá zprávu a except ji vypíše.", "Mana 3 is not enough, raise passes the message on and except prints it."),
        ("Zaveď výjimku PlnaTruhla. Funkce vloz ji vyhodí, když se do truhly na 10 kusů nevejde vše, se zprávou „navíc: N“. Jinak vrátí počet volných míst. Funkci cviceni neměň.",
         "Introduce the exception PlnaTruhla. The function vloz raises it with the message “navíc: N” when not everything fits into a chest for 10 pieces, N being the surplus. Otherwise it returns the number of free places. Do not change the function cviceni."),
        code("""
            def vloz(kusu):
                pass


            def cviceni(n):
                try:
                    return ["volno", vloz(n)]
                except PlnaTruhla as chyba:
                    return ["plno", str(chyba)]
        """),
        code("""
            class PlnaTruhla(Exception):
                pass


            def vloz(kusu):
                if kusu > 10:
                    raise PlnaTruhla(f"navíc: {kusu - 10}")
                return 10 - kusu


            def cviceni(n):
                try:
                    return ["volno", vloz(n)]
                except PlnaTruhla as chyba:
                    return ["plno", str(chyba)]
        """), tests=priklady(["{a}"], ["{b}"], [10], [11], [0]), params={"a": [2, 9], "b": [12, 30]}, correct=1)
    py.practice("py_own_errors", ("Oprav: předek před potomkem", "Fix: the parent before the child"),
        ("Pro 0 má funkce vrátit „došla“, pro záporné číslo „jiná potíž“, jinak „teče“. Nulu ale hlásí špatně. Oprav pořadí.",
         "For 0 the function should return “došla”, for a negative number “jiná potíž”, otherwise “teče”. It reports zero wrongly though. Fix the order."),
        code("""
            class PotizStudny(Exception):
                pass


            class VodaDosla(PotizStudny):
                pass


            def naber(litry):
                if litry == 0:
                    raise VodaDosla()
                if litry < 0:
                    raise PotizStudny()


            def cviceni(litry):
                try:
                    naber(litry)
                except PotizStudny:
                    return "jiná potíž"
                except VodaDosla:
                    return "došla"
                return "teče"
        """),
        code("""
            class PotizStudny(Exception):
                pass


            class VodaDosla(PotizStudny):
                pass


            def naber(litry):
                if litry == 0:
                    raise VodaDosla()
                if litry < 0:
                    raise PotizStudny()


            def cviceni(litry):
                try:
                    naber(litry)
                except VodaDosla:
                    return "došla"
                except PotizStudny:
                    return "jiná potíž"
                return "teče"
        """), tests=priklady([0], ["{a}"], [-1]))
    py.practice("py_own_errors", ("Překlad cizí chyby", "Translating a foreign error"),
        ("Funkce mista čte počet míst z textu. Nečitelný i záporný text má ohlásit výjimkou SpatnyListek, kterou zavedeš. Funkci cviceni neměň, vrátí součet platných lístků a počet špatných.",
         "The function mista reads a number of seats from a text. It should report illegible and negative text with the exception SpatnyListek, which you introduce. Do not change the function cviceni, it returns the sum of valid tickets and the number of bad ones."),
        code("""
            def mista(text):
                return int(text)


            def cviceni(listky):
                celkem = 0
                spatnych = 0
                for text in listky:
                    try:
                        celkem += mista(text)
                    except SpatnyListek:
                        spatnych += 1
                return celkem, spatnych
        """),
        code("""
            class SpatnyListek(Exception):
                pass


            def mista(text):
                try:
                    pocet = int(text)
                except ValueError:
                    raise SpatnyListek(text)
                if pocet < 0:
                    raise SpatnyListek(text)
                return pocet


            def cviceni(listky):
                celkem = 0
                spatnych = 0
                for text in listky:
                    try:
                        celkem += mista(text)
                    except SpatnyListek:
                        spatnych += 1
                return celkem, spatnych
        """), tests=priklady([["3", "dva", "4"]], [["-1", "5"]], [[]], [["0", "-0", "?"]]))

    # ================================================================ oblast 10

    py.topic("py_input", 10, ("Čtení vstupu", "Reading input"),
        ("input() přečte jeden řádek a vrátí ho jako text. Číslo z něj udělá int() nebo float(), slova split(). Když předem nevíš, kolik řádků přijde, čti v cyklu while True a skonči, jakmile input vyhodí EOFError.",
         "input() reads one line and returns it as text. int() or float() turns it into a number, split() into words. When you do not know how many lines will come, read in a while True loop and stop as soon as input raises EOFError."),
        ("\"3\" + \"4\" je text \"34\". Bez převodu se čísla ze vstupu jen spojí za sebe.", "\"3\" + \"4\" is the text \"34\". Without conversion the numbers from the input are only joined together."),
        code("""
            soucet = {v}
            radku = 0
            while True:
                try:
                    soucet += int(input())
                except EOFError:
                    break
                radku += 1
            print(radku, soucet)
        """), 5, ["1 5", "0 5", "0 0"],
        ("Ukázka nemá žádný vstup. První input vyhodí EOFError a cyklus hned skončí.", "The example has no input. The first input raises EOFError and the loop ends at once."),
        ("Dostaneš řádky vstupu jako seznam textů, na každém jsou čísla oddělená mezerami. Vrať seznam součtů jednotlivých řádků. Prázdný řádek má součet 0.",
         "You get input lines as a list of texts, each with numbers separated by spaces. Return a list with the sum of each line. An empty line has the sum 0."),
        "def cviceni(radky):\n    pass\n",
        code("""
            def cviceni(radky):
                soucty = []
                for radek in radky:
                    soucty.append(sum(int(text) for text in radek.split()))
                return soucty
        """), tests=priklady([["1 2", "10"]], [["4 -4 7"]], [[]], [["", "  3   3 "]]), correct=1,
        note=("Vstup je tu prázdný. Změň hodnotu a sleduj, co zůstane stejné.", "The input is empty here. Change the value and see what stays the same."))
    py.practice("py_input", ("Oprav: dva a dva je dvacet dva", "Fix: two and two is twenty-two"),
        ("Na řádku jsou dvě čísla oddělená mezerou. Funkce má vrátit jejich součet, místo toho je spojí za sebe. Oprav ji. Řádek dostaneš jako jediný prvek seznamu.",
         "A line holds two numbers separated by a space. The function should return their sum but joins them together instead. Fix it. You get the line as the only item of a list."),
        code("""
            def cviceni(vstup):
                prvni, druhe = vstup[0].split()
                return prvni + druhe
        """),
        code("""
            def cviceni(vstup):
                prvni, druhe = vstup[0].split()
                return int(prvni) + int(druhe)
        """), tests=priklady([["2 2"]], [["10 -3"]], [["0 0"]], [["  7   8 "]]))
    py.practice("py_input", ("Nastavení z řádků", "Settings from lines"),
        ("Každý řádek má tvar „jméno=číslo“. Vrať slovník jmen a celých čísel. Mezery kolem jména i čísla odstraň, řádky bez rovnítka přeskoč. Opakované jméno přepíše starší hodnotu.",
         "Each line has the form “name=number”. Return a dictionary of names and whole numbers. Remove spaces around the name and number, skip lines without an equals sign. A repeated name overwrites the older value."),
        "def cviceni(radky):\n    pass\n",
        code("""
            def cviceni(radky):
                nastaveni = {}
                for radek in radky:
                    if "=" in radek:
                        jmeno, hodnota = radek.split("=")
                        nastaveni[jmeno.strip()] = int(hodnota)
                return nastaveni
        """), tests=priklady([["hlas=3", "jas = 7"]], [["poznámka", "zvuk=0"]], [[]], [["a=1", "a=5"]]))

    py.topic("py_format", 10, ("Zarovnaný výpis", "Aligned output"),
        ("Za dvojtečkou v f-stringu stojí formát. f\"{x:>6}\" zarovná vpravo na 6 znaků, < vlevo, ^ na střed. f\"{x:.2f}\" vypíše dvě desetinná místa a dohromady to je f\"{x:>8.2f}\". Šířku může určit i proměnná, dej ji do vlastních složených závorek: f\"{x:<{sirka}}\". print má navíc sep (co dát mezi hodnoty) a end (čím skončit).",
         "After the colon in an f-string stands the format. f\"{x:>6}\" aligns right in 6 characters, < left, ^ centre. f\"{x:.2f}\" prints two decimal places and together it is f\"{x:>8.2f}\". The width may come from a variable, put it in braces of its own: f\"{x:<{sirka}}\". print also has sep (what to put between values) and end (what to finish with)."),
        ("Šířka je nejmenší počet znaků. Delší text se neořízne a sloupec rozhodí.", "The width is a minimum. Longer text is not cut and pushes the column out of line."),
        code("""
            cena = {v}
            print(f"[{cena:>6.1f}] [{'led':<4}]")
        """), 7, ["[     7] [led ]", "[   7.0] [led ]", "[7.0   ] [ led]"],
        ("Číslo dostane jedno desetinné místo a tři mezery zleva, text jednu mezeru zprava.", "The number gets one decimal place and three spaces on the left, the text one space on the right."),
        ("Vrať text „Celkem“ zarovnaný vlevo na 10 znaků a hned za ním n zarovnané vpravo na 6 znaků.", "Return the text “Celkem” aligned left in 10 characters followed directly by n aligned right in 6 characters."),
        "def cviceni(n):\n    pass\n", "def cviceni(n):\n    return f\"{'Celkem':<10}{n:>6}\"\n", correct=1)
    py.practice("py_format", ("Oprav: hodiny bez nuly", "Fix: a clock without a zero"),
        ("Z počtu minut n má vzniknout čas ve tvaru HH:MM, například 08:05. Minuty a hodiny pod 10 ale vyjdou bez nuly. Oprav formát.",
         "The number of minutes n should become a time like HH:MM, for example 08:05. Hours and minutes below 10 come out without the zero though. Fix the format."),
        "def cviceni(n):\n    return f\"{n // 60}:{n % 60}\"\n", "def cviceni(n):\n    return f\"{n // 60:02d}:{n % 60:02d}\"\n",
        tests=priklady(["{a}"], [485], [0], ["{b}"]), params={"a": [61, 69], "b": [600, 900]})
    py.practice("py_format", ("Řádky tabulky", "Rows of a table"),
        ("Dostaneš dvojice (název, cena). Vrať seznam řádků: název vlevo na 8 znaků a cena vpravo na 9 se dvěma desetinnými místy.",
         "You get pairs (name, price). Return a list of rows: the name left in 8 characters and the price right in 9 with two decimal places."),
        "def cviceni(polozky):\n    pass\n", "def cviceni(polozky):\n    return [f\"{nazev:<8}{cena:>9.2f}\" for nazev, cena in polozky]\n",
        tests=priklady([[["sůl", 4], ["med", 12.5]]], [[["mouka", 0]]], [[]], [[["koření", 1234.75]]]))

    py.practice("py_format", ("Sloupec podle nejdelšího", "A column as wide as the longest"),
        ("Dostaneš seznam jmen. Každé doplň mezerami zprava na délku nejdelšího z nich a přidej za něj svislítko |. Vrať seznam hotových textů, pro prázdný seznam prázdný.",
         "You get a list of names. Pad each with spaces on the right to the length of the longest one and add a vertical bar | after it. Return the list of finished texts, an empty one for an empty list."),
        "def cviceni(jmena):\n    pass\n",
        code("""
            def cviceni(jmena):
                sirka = 0
                for jmeno in jmena:
                    sirka = max(sirka, len(jmeno))
                return [f"{jmeno:<{sirka}}|" for jmeno in jmena]
        """), tests=priklady([["Eva", "Maxmiliana"]], [["Bo"]], [[]], [["", "Jan", "Ota"]]))

    py.topic("py_files", 10, ("Soubory", "Files"),
        ("with open(\"denik.txt\", \"w\", encoding=\"utf-8\") as soubor: otevře soubor a na konci bloku ho zavře. Režim \"w\" začne znovu, \"a\" přidává na konec, bez režimu se čte. soubor.write(text) nový řádek nepřidá, piš \\n. for radek in soubor čte po řádcích a radek.strip() odstraní konec řádku. soubor.read() vrátí celý obsah jako jeden text.",
         "with open(\"denik.txt\", \"w\", encoding=\"utf-8\") as soubor: opens a file and closes it at the end of the block. Mode \"w\" starts over, \"a\" adds to the end, without a mode you read. soubor.write(text) adds no new line, write \\n. for radek in soubor reads line by line and radek.strip() removes the line end. soubor.read() returns the whole contents as one text."),
        ("Otevření s \"w\" smaže starý obsah hned, ještě než cokoli zapíšeš.", "Opening with \"w\" erases the old contents at once, before you write anything."),
        code(r"""
            with open("vahy.txt", "w", encoding="utf-8") as soubor:
                for vaha in [3, {v}]:
                    soubor.write(f"{vaha}\n")

            soucet = 0
            with open("vahy.txt", encoding="utf-8") as soubor:
                for radek in soubor:
                    soucet += int(radek)
            print(soucet)
        """), 8, ["38", "8", "11"],
        ("Soubor má dva řádky, 3 a 8. Každý se převede na číslo a přičte.", "The file has two lines, 3 and 8. Each is converted to a number and added."),
        ("Zapiš do souboru cisla.txt čísla od 1 do n, každé na vlastní řádek. Pak soubor přečti a vrať seznam textů bez konců řádků.",
         "Write the numbers from 1 to n to the file cisla.txt, each on its own line. Then read the file and return a list of texts without line ends."),
        "def cviceni(n):\n    pass\n",
        code(r"""
            def cviceni(n):
                with open("cisla.txt", "w", encoding="utf-8") as soubor:
                    for cislo in range(1, n + 1):
                        soubor.write(f"{cislo}\n")
                with open("cisla.txt", encoding="utf-8") as soubor:
                    return [radek.strip() for radek in soubor]
        """), correct=2)
    py.practice("py_files", ("Oprav: přepsaný deník", "Fix: the overwritten log"),
        ("Funkce zapíše do deníku ráno a potom večer. V souboru má zůstat obojí, najde se tam ale jen večer. Oprav druhé otevření.",
         "The function writes to the log in the morning and then in the evening. Both should stay in the file, but only the evening is found there. Fix the second opening."),
        code(r"""
            def cviceni(n):
                with open("denik.txt", "w", encoding="utf-8") as soubor:
                    soubor.write(f"ráno {n}\n")
                with open("denik.txt", "w", encoding="utf-8") as soubor:
                    soubor.write(f"večer {n + 1}\n")
                with open("denik.txt", encoding="utf-8") as soubor:
                    return soubor.read()
        """),
        code(r"""
            def cviceni(n):
                with open("denik.txt", "w", encoding="utf-8") as soubor:
                    soubor.write(f"ráno {n}\n")
                with open("denik.txt", "a", encoding="utf-8") as soubor:
                    soubor.write(f"večer {n + 1}\n")
                with open("denik.txt", encoding="utf-8") as soubor:
                    return soubor.read()
        """))
    py.practice("py_files", ("Soubor, který tu být nemusí", "A file that may not be there"),
        ("Napiš funkci nacti, která vrátí celý obsah souboru daného jména, nebo prázdný text, když soubor neexistuje. Funkci cviceni neměň.",
         "Write the function nacti that returns the whole contents of the file of the given name, or an empty text when the file does not exist. Do not change the function cviceni."),
        code("""
            def nacti(jmeno):
                pass


            def cviceni(n):
                with open("mapa.txt", "w", encoding="utf-8") as soubor:
                    soubor.write("x" * n)
                return [nacti("mapa.txt"), nacti("ztracena_mapa.txt")]
        """),
        code("""
            def nacti(jmeno):
                try:
                    with open(jmeno, encoding="utf-8") as soubor:
                        return soubor.read()
                except FileNotFoundError:
                    return ""


            def cviceni(n):
                with open("mapa.txt", "w", encoding="utf-8") as soubor:
                    soubor.write("x" * n)
                return [nacti("mapa.txt"), nacti("ztracena_mapa.txt")]
        """))

    # ================================================================ oblast 11

    py.topic("py_helpers", 11, ("Rozdělení programu na funkce", "Splitting a program into functions"),
        ("Velký program skládej z malých funkcí, kde každá řeší jednu otázku a má podle ní jméno. Data dostane parametrem a výsledek vrátí. Výpočet drž odděleně od čtení a výpisu, pak ho vyzkoušíš jediným voláním. Opakované pravidlo patří na jedno místo.",
         "Build a large program from small functions, each answering one question and named after it. It gets data as parameters and returns the result. Keep computing apart from reading and printing, then a single call can test it. A repeated rule belongs in one place."),
        ("Funkce, která výsledek jen vypíše, volajícímu nic nedá. Vrať ho přes return.", "A function that only prints its result gives the caller nothing. Hand it back with return."),
        code("""
            def sleva(cena):
                return cena // 10 if cena >= 50 else 0


            def zaplat(cena):
                return cena - sleva(cena)


            print(zaplat({v}), zaplat(40))
        """), 60, ["60 40", "54 40", "54 36"],
        ("Ze 60 je sleva 6. Pravidlo pro 40 slevu nedá.", "The discount from 60 is 6. The rule gives none for 40."),
        ("Lístek stojí 4 zl, skupina od 10 lidí platí 3 zl za osobu. Dopiš pomocnou funkci cena_listku a použij ji. Vrať cenu za skupinu n lidí a cenu za skupinu dvakrát tak velkou.",
         "A ticket costs 4 zl, a group of 10 or more pays 3 zl per person. Complete the helper function cena_listku and use it. Return the price for a group of n people and for a group twice as large."),
        code("""
            def cena_listku(lidi):
                pass


            def cviceni(n):
                pass
        """),
        code("""
            def cena_listku(lidi):
                return 3 if lidi >= 10 else 4


            def cena_skupiny(lidi):
                return lidi * cena_listku(lidi)


            def cviceni(n):
                return cena_skupiny(n), cena_skupiny(2 * n)
        """), correct=1)
    py.practice("py_helpers", ("Oprav: vypsáno, ale nevráceno", "Fix: printed but not returned"),
        ("Pomocná funkce obvod výsledek vypíše a výpočet pak spadne. Oprav ji tak, aby cviceni vrátila obvod čtverce o straně n zvětšený o 2.",
         "The helper obvod prints its result and the calculation then crashes. Fix it so that cviceni returns the perimeter of a square with side n increased by 2."),
        code("""
            def obvod(strana):
                print(4 * strana)


            def cviceni(n):
                return obvod(n) + 2
        """),
        code("""
            def obvod(strana):
                return 4 * strana


            def cviceni(n):
                return obvod(n) + 2
        """))
    py.practice("py_helpers", ("Přestupné roky", "Leap years"),
        ("Rok je přestupný, když je dělitelný 4, ale ne 100, nebo když je dělitelný 400. Vrať seznam přestupných roků od prvního do posledního včetně. Pravidlo dej do samostatné funkce.",
         "A year is a leap year when it is divisible by 4 but not by 100, or when it is divisible by 400. Return a list of the leap years from the first to the last inclusive. Put the rule in a function of its own."),
        "def cviceni(prvni, posledni):\n    pass\n",
        code("""
            def je_prestupny(rok):
                return rok % 4 == 0 and rok % 100 != 0 or rok % 400 == 0


            def cviceni(prvni, posledni):
                return [rok for rok in range(prvni, posledni + 1) if je_prestupny(rok)]
        """), tests=priklady([1999, 2005], [1896, 1904], [2001, 2003], [2000, 2000], [2100, 2100]))

    py.topic("py_modules", 11, ("Moduly a import", "Modules and import"),
        ("Každý soubor .py je modul. import pece zpřístupní jeho jména jako pece.teplota, from pece import teplota přinese jedno jméno přímo. Stejně se používá knihovna Pythonu, třeba math. Import provede příkazy modulu jednou. Co má běžet jen při přímém spuštění, patří pod if __name__ == \"__main__\":.",
         "Every .py file is a module. import pece makes its names available as pece.teplota, from pece import teplota brings a single name directly. Python's own library, for example math, is used the same way. An import runs the module's statements once. What should run only on a direct start belongs under if __name__ == \"__main__\":."),
        ("Vlastní soubor nepojmenovávej math.py ani random.py, zakryl by knihovnu.", "Do not name your own file math.py or random.py, it would hide the library."),
        code("""
            import math
            from math import floor

            print(math.ceil({v} / 4), floor({v} / 4))
        """), 9, ["3 2", "2 3", "2.25 2"],
        ("9 / 4 je 2.25. ceil zaokrouhlí nahoru na 3, floor dolů na 2.", "9 / 4 is 2.25. ceil rounds up to 3, floor down to 2."),
        ("Na jeden vůz se vejde 6 beden. Vrať, kolik vozů je potřeba na n beden. Zaokrouhli nahoru funkcí z modulu math.",
         "One wagon takes 6 crates. Return how many wagons are needed for n crates. Round up with a function from the module math."),
        "def cviceni(n):\n    pass\n", "import math\n\n\ndef cviceni(n):\n    return math.ceil(n / 6)\n")
    py.practice("py_modules", ("Oprav: jméno bez modulu", "Fix: a name without its module"),
        ("Funkce má vrátit největšího společného dělitele čísel n a 12. Python ale jméno gcd nezná. Oprav import nebo volání.",
         "The function should return the greatest common divisor of n and 12. Python does not know the name gcd though. Fix the import or the call."),
        "import math\n\n\ndef cviceni(n):\n    return gcd(n, 12)\n",
        "import math\n\n\ndef cviceni(n):\n    return math.gcd(n, 12)\n")
    py.practice("py_modules", ("Vlastní modul", "A module of your own"),
        ("Soubor main.py volá funkci uprava z modulu runy.py, ve kterém nic není. Dopiš ji: k sudému číslu přičte 1, liché vynásobí 3. Řádky se slovem soubor oddělují oba soubory, nech je, jak jsou.",
         "The file main.py calls the function uprava from the module runy.py, which is empty. Write it: it adds 1 to an even number and multiplies an odd one by 3. The lines with the word soubor separate the two files, leave them as they are."),
        code("""
            // ===== soubor: main.py =====
            import runy


            def cviceni(n):
                return [runy.uprava(n), runy.uprava(n + 1)]
            // ===== soubor: runy.py =====
            # Sem patří funkce uprava.
        """),
        code("""
            // ===== soubor: main.py =====
            import runy


            def cviceni(n):
                return [runy.uprava(n), runy.uprava(n + 1)]
            // ===== soubor: runy.py =====
            def uprava(cislo):
                if cislo % 2 == 0:
                    return cislo + 1
                return cislo * 3
        """))

    py.topic("py_typing", 11, ("Typové anotace", "Type annotations"),
        ("Anotace říká, co funkce čeká a co vrací: def cena(kusu: int, jmeno: str) -> int:. Kolekce popíšeš jako list[int] nebo dict[str, int], dvojici textu a čísla jako tuple[str, int], možnost bez hodnoty jako str | None. Čtou je lidé a editory, za běhu je Python nekontroluje.",
         "An annotation says what a function expects and returns: def cena(kusu: int, jmeno: str) -> int:. Collections are written as list[int] or dict[str, int], a pair of text and number as tuple[str, int], a possibly missing value as str | None. People and editors read them, Python does not check them while running."),
        ("Anotace int nepřevede text na číslo. Převod si pořád píšeš sám.", "The annotation int does not turn text into a number. You still write the conversion yourself."),
        code("""
            def zdvoj(kusu: int) -> int:
                return kusu * 2


            print(zdvoj({v}), zdvoj("{v}"))
        """), 5, ["10 10", "10 5", "10 55"],
        ("Python anotaci nehlídá. Text krát dva se jen zopakuje.", "Python does not enforce the annotation. Text times two is merely repeated."),
        ("Napiš funkci cviceni(n: int) -> str | None. Pro sudé n vrátí text „pár: P“, kde P je polovina, pro liché None. Hlavičku napiš i s anotacemi.",
         "Write the function cviceni(n: int) -> str | None. For an even n it returns the text “pár: P”, where P is the half, for an odd one None. Write the header including the annotations."),
        "def cviceni(n):\n    return \"\"\n",
        code("""
            def cviceni(n: int) -> str | None:
                if n % 2 == 0:
                    return f"pár: {n // 2}"
                return None
        """), correct=2)
    py.practice("py_typing", ("Oprav: slib int | None", "Fix: the promise int | None"),
        ("Funkce prvni_sude slibuje int | None. Funkce cviceni s None nepočítá a spadne. Když žádné sudé číslo není, má vrátit 0, jinak první sudé zvětšené o 1.",
         "The function prvni_sude promises int | None. The function cviceni does not expect None and crashes. When there is no even number it should return 0, otherwise the first even number increased by 1."),
        code("""
            def prvni_sude(cisla: list[int]) -> int | None:
                for cislo in cisla:
                    if cislo % 2 == 0:
                        return cislo
                return None


            def cviceni(cisla: list[int]) -> int:
                return prvni_sude(cisla) + 1
        """),
        code("""
            def prvni_sude(cisla: list[int]) -> int | None:
                for cislo in cisla:
                    if cislo % 2 == 0:
                        return cislo
                return None


            def cviceni(cisla: list[int]) -> int:
                sude = prvni_sude(cisla)
                if sude is None:
                    return 0
                return sude + 1
        """), tests=priklady([[3, 8, 4]], [[1, 5]], [[]], [[0, 2]]))
    py.practice("py_typing", ("Podle hlavičky", "By the header"),
        ("Hlavička je hotová a říká, co přijde a co se má vrátit. Pro každou čtvrť vrať součet jejích daní. Čtvrť bez daní má 0.",
         "The header is finished and says what comes in and what to return. For each district return the sum of its taxes. A district without taxes has 0."),
        code("""
            def cviceni(dane: dict[str, list[int]]) -> dict[str, int]:
                pass
        """),
        code("""
            def cviceni(dane: dict[str, list[int]]) -> dict[str, int]:
                return {ctvrt: sum(castky) for ctvrt, castky in dane.items()}
        """), tests=priklady([{"Horní": [5, 7], "Dolní": [3]}], [{"Trh": []}], [{}], [{"Most": [0, 0]}]))
