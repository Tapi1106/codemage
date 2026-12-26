"""Python: krátké úlohy do terénu pro oblasti 6 až 8. Každá má jednu chybu nebo jedno chybějící místo."""
from kit import code, hide, show


def add(py, region, cs, en, wrong, right, *tests):
    """Vstupní funkce je ta poslední. První dva testy jsou vidět, ostatní skryté."""
    source = code(right)
    entry = ("\n" + source).rsplit("\ndef ", 1)[1].split("(")[0]
    py.field(region, (cs, en), entry=entry, starter=code(wrong), solution=source,
             tests=[show(*t) for t in tests[:2]] + [hide(*t) for t in tests[2:]])


def fill(py):
    def task(*args):
        add(py, *args)

    # 6: odkazy, kopie, None a n-tice
    task(6, "Vrať seznam s přidanou položkou. Původní seznam se nesmí změnit, proto vrať oba: [původní, nový].",
         "Return the list with an added item. The original must not change, so return both: [original, new].", """
        def pridej(veci, nova):
            kopie = veci
            kopie.append(nova)
            return [veci, kopie]
    """, """
        def pridej(veci, nova):
            kopie = veci.copy()
            kopie.append(nova)
            return [veci, kopie]
    """, ([[1, 2], 3], [[1, 2], [1, 2, 3]]), ([[], 5], [[], [5]]), ([[7], 7], [[7], [7, 7]]))
    task(6, "Hodnota None znamená, že nic nepřišlo, a nahradí se desítkou. Nula je platná hodnota.",
         "None means that nothing arrived and ten replaces it. Zero is a valid value.", """
        def nebo_deset(hodnota):
            return hodnota or 10
    """, """
        def nebo_deset(hodnota):
            return 10 if hodnota is None else hodnota
    """, ([None], 10), ([0], 0), ([4], 4))
    task(6, "Prohoď dvě hodnoty a vrať je jako seznam.", "Swap two values and return them as a list.", """
        def prohod(a, b):
            a = b
            b = a
            return [a, b]
    """, """
        def prohod(a, b):
            a, b = b, a
            return [a, b]
    """, ([1, 2], [2, 1]), ([5, 0], [0, 5]), ([-3, 8], [8, -3]))
    task(6, "Vytvoř mřížku nul o daném počtu řádků a třech sloupcích a do levého horního rohu dej 1. Ostatní řádky zůstanou nulové.",
         "Make a grid of zeros with the given number of rows and three columns and put 1 in the top left corner. The other rows stay zero.", """
        def mrizka(radky):
            mapa = [[0] * 3] * radky
            mapa[0][0] = 1
            return mapa
    """, """
        def mrizka(radky):
            mapa = [[0] * 3 for _ in range(radky)]
            mapa[0][0] = 1
            return mapa
    """, ([2], [[1, 0, 0], [0, 0, 0]]), ([1], [[1, 0, 0]]), ([3], [[1, 0, 0], [0, 0, 0], [0, 0, 0]]))
    task(6, "Vrať první prvek a seznam všech ostatních: [první, zbytek].", "Return the first item and a list of all the others: [first, rest].", """
        def rozdel(cisla):
            prvni, zbytek = cisla[0], cisla[2:]
            return [prvni, zbytek]
    """, """
        def rozdel(cisla):
            prvni, *zbytek = cisla
            return [prvni, zbytek]
    """, ([[1, 2, 3]], [1, [2, 3]]), ([[9]], [9, []]), ([[4, 4]], [4, [4]]))
    task(6, "Zjisti, jestli oba seznamy obsahují totéž. Nemusí to být jeden a ten samý seznam.",
         "Find out whether both lists contain the same values. They need not be one and the same list.", """
        def stejne(a, b):
            return a is b
    """, """
        def stejne(a, b):
            return a == b
    """, ([[1, 2], [1, 2]], True), ([[1], [2]], False), ([[], []], True))
    task(6, "Seřaď čísla do nového seznamu a vrať ho.", "Sort the numbers into a new list and return it.", """
        def serad(cisla):
            return cisla.sort()
    """, """
        def serad(cisla):
            return sorted(cisla)
    """, ([[3, 1, 2]], [1, 2, 3]), ([[5]], [5]), ([[]], []))
    task(6, "Pomocná funkce vrací dvojici nejmenší a největší. Vrať jejich rozdíl, nikdy ne záporný.",
         "The helper returns a pair, the smallest and the largest. Return their difference, never a negative one.", """
        def meze(cisla):
            return min(cisla), max(cisla)


        def rozpeti(cisla):
            nejvic, nejmin = meze(cisla)
            return nejvic - nejmin
    """, """
        def meze(cisla):
            return min(cisla), max(cisla)


        def rozpeti(cisla):
            nejmin, nejvic = meze(cisla)
            return nejvic - nejmin
    """, ([[2, 9, 4]], 7), ([[5, 1]], 4), ([[3]], 0))
    task(6, "V každé dvojici [x, y] vynásob x a y a výsledky sečti.", "Multiply x and y in every pair [x, y] and add up the results.", """
        def plocha(dvojice):
            soucet = 0
            for x, y in dvojice:
                soucet += x + y
            return soucet
    """, """
        def plocha(dvojice):
            soucet = 0
            for x, y in dvojice:
                soucet += x * y
            return soucet
    """, ([[[2, 3], [4, 5]]], 26), ([[[1, 1]]], 1), ([[]], 0))

    # 7: záznamy, třídy, dědičnost, dataclass
    task(7, "Záznam je slovník s klíči cena a kusu. Vrať celkovou cenu.", "A record is a dictionary with the keys cena (price) and kusu (count). Return the total price.", """
        def celkem(zaznam):
            return zaznam["cena"] + zaznam["kusu"]
    """, """
        def celkem(zaznam):
            return zaznam["cena"] * zaznam["kusu"]
    """, ([{"cena": 5, "kusu": 3}], 15), ([{"cena": 7, "kusu": 1}], 7), ([{"cena": 9, "kusu": 0}], 0))
    task(7, "Záznam nemusí mít klíč sleva. Když chybí, počítej s nulou.", "A record may lack the key sleva (discount). Use zero when it is missing.", """
        def po_sleve(zaznam):
            return zaznam["cena"] - zaznam["sleva"]
    """, """
        def po_sleve(zaznam):
            return zaznam["cena"] - zaznam.get("sleva", 0)
    """, ([{"cena": 20, "sleva": 5}], 15), ([{"cena": 8}], 8), ([{"cena": 3, "sleva": 3}], 0))
    task(7, "Truhla má v atributu sčítat všechny vklady, ale metoda pridej si je nechává pro sebe.",
         "The chest should add up all deposits in an attribute, but the method pridej keeps them to itself.", """
        class Truhla:
            def __init__(self):
                self.mince = 0

            def pridej(self, kolik):
                mince = kolik


        def uspory(vklady):
            truhla = Truhla()
            for vklad in vklady:
                truhla.pridej(vklad)
            return truhla.mince
    """, """
        class Truhla:
            def __init__(self):
                self.mince = 0

            def pridej(self, kolik):
                self.mince += kolik


        def uspory(vklady):
            truhla = Truhla()
            for vklad in vklady:
                truhla.pridej(vklad)
            return truhla.mince
    """, ([[2, 3]], 5), ([[10]], 10), ([[]], 0))
    task(7, "Každý batoh má mít vlastní seznam věcí. Teď ho sdílejí všechny.", "Every backpack should have its own list of things. Right now they all share one.", """
        class Batoh:
            veci = []

            def vloz(self, vec):
                self.veci.append(vec)


        def dva_batohy(prvni, druhy):
            a, b = Batoh(), Batoh()
            a.vloz(prvni)
            b.vloz(druhy)
            return [a.veci, b.veci]
    """, """
        class Batoh:
            def __init__(self):
                self.veci = []

            def vloz(self, vec):
                self.veci.append(vec)


        def dva_batohy(prvni, druhy):
            a, b = Batoh(), Batoh()
            a.vloz(prvni)
            b.vloz(druhy)
            return [a.veci, b.veci]
    """, ([1, 2], [[1], [2]]), ([0, 0], [[0], [0]]), ([-5, 9], [[-5], [9]]))
    task(7, "Metoda __str__ má text vrátit, ne vypsat.", "The method __str__ should return the text, not print it.", """
        class Mec:
            def __init__(self, sila):
                self.sila = sila

            def __str__(self):
                print(f"mec {self.sila}")
                return ""


        def popis(sila):
            return str(Mec(sila))
    """, """
        class Mec:
            def __init__(self, sila):
                self.sila = sila

            def __str__(self):
                return f"mec {self.sila}"


        def popis(sila):
            return str(Mec(sila))
    """, ([5], "mec 5"), ([12], "mec 12"), ([0], "mec 0"))
    task(7, "Pes má přepsat metodu předka a štěkat tolikrát, kolik je síla. Zatím se ozve jen obecné zvíře.",
         "The dog should override the parent's method and bark as many times as sila says. So far only the general animal answers.", """
        class Zvire:
            def zvuk(self, sila):
                return "..."


        class Pes(Zvire):
            def zvuky(self, sila):
                return "haf" * sila


        def stekot(sila):
            return Pes().zvuk(sila)
    """, """
        class Zvire:
            def zvuk(self, sila):
                return "..."


        class Pes(Zvire):
            def zvuk(self, sila):
                return "haf" * sila


        def stekot(sila):
            return Pes().zvuk(sila)
    """, ([1], "haf"), ([2], "hafhaf"), ([0], ""))
    task(7, "Rytíř má jméno od předka a k tomu štít. Nech předka, ať jméno nastaví sám.", "A knight takes the name from its parent class and adds a shield. Let the parent set the name.", """
        class Postava:
            jmeno = "?"

            def __init__(self, jmeno):
                self.jmeno = jmeno


        class Rytir(Postava):
            def __init__(self, jmeno, stit):
                self.stit = stit


        def predstav(jmeno, stit):
            rytir = Rytir(jmeno, stit)
            return f"{rytir.jmeno} {rytir.stit}"
    """, """
        class Postava:
            jmeno = "?"

            def __init__(self, jmeno):
                self.jmeno = jmeno


        class Rytir(Postava):
            def __init__(self, jmeno, stit):
                super().__init__(jmeno)
                self.stit = stit


        def predstav(jmeno, stit):
            rytir = Rytir(jmeno, stit)
            return f"{rytir.jmeno} {rytir.stit}"
    """, (["Vit", 3], "Vit 3"), (["Ana", 10], "Ana 10"), (["Bor", 0], "Bor 0"))
    task(7, "Dva body se stejnými souřadnicemi se mají rovnat. Udělej z třídy dataclass.", "Two points with the same coordinates should be equal. Turn the class into a dataclass.", """
        class Bod:
            def __init__(self, x, y):
                self.x = x
                self.y = y


        def totozne(a, b):
            return Bod(a[0], a[1]) == Bod(b[0], b[1])
    """, """
        from dataclasses import dataclass


        @dataclass
        class Bod:
            x: int
            y: int


        def totozne(a, b):
            return Bod(a[0], a[1]) == Bod(b[0], b[1])
    """, ([[1, 2], [1, 2]], True), ([[1, 2], [2, 1]], False), ([[0, 0], [0, 0]], True))
    task(7, "Zásah ubere hrdinovi život v záznamu, ale nikdy pod nulu. Vrať nový život.", "A hit lowers the hero's health (zivot) in the record, but never below zero. Return the new health.", """
        def zasah(hrdina, sila):
            hrdina["zivot"] -= sila
            return hrdina["zivot"]
    """, """
        def zasah(hrdina, sila):
            hrdina["zivot"] = max(0, hrdina["zivot"] - sila)
            return hrdina["zivot"]
    """, ([{"zivot": 10}, 4], 6), ([{"zivot": 3}, 9], 0), ([{"zivot": 5}, 5], 0))

    # 8: řazení, výrazy pro kolekce, slovníky a množiny
    task(8, "Seřaď slova podle délky od nejkratšího.", "Sort the words by length, the shortest first.", """
        def podle_delky(slova):
            return sorted(slova)
    """, """
        def podle_delky(slova):
            return sorted(slova, key=len)
    """, ([["sova", "les", "a"]], ["a", "les", "sova"]), ([["cc", "b", "aaa"]], ["b", "cc", "aaa"]), ([[]], []))
    task(8, "Seřaď čísla od největšího.", "Sort the numbers, the largest first.", """
        def sestupne(cisla):
            return sorted(cisla)
    """, """
        def sestupne(cisla):
            return sorted(cisla, reverse=True)
    """, ([[1, 3, 2]], [3, 2, 1]), ([[5, 9]], [9, 5]), ([[-1, 0, -2]], [0, -1, -2]))
    task(8, "Jedním výrazem vyber sudá čísla a každé umocni na druhou.", "Pick the even numbers and square each of them in one expression.", """
        def suda(cisla):
            return [n * n for n in cisla]
    """, """
        def suda(cisla):
            return [n * n for n in cisla if n % 2 == 0]
    """, ([[1, 2, 3, 4]], [4, 16]), ([[5]], []), ([[0, -2]], [0, 4]))
    task(8, "Spočítej, kolikrát je v seznamu které slovo. Vrať slovník.", "Count how many times each word occurs in the list. Return a dictionary.", """
        def cetnost(slova):
            pocty = {}
            for slovo in slova:
                pocty[slovo] = 1
            return pocty
    """, """
        def cetnost(slova):
            pocty = {}
            for slovo in slova:
                pocty[slovo] = pocty.get(slovo, 0) + 1
            return pocty
    """, ([["a", "b", "a"]], {"a": 2, "b": 1}), ([["x"]], {"x": 1}), ([[]], {}))
    task(8, "Kolik různých hodnot seznam obsahuje?", "How many different values does the list contain?", """
        def ruznych(cisla):
            return len(cisla)
    """, """
        def ruznych(cisla):
            return len(set(cisla))
    """, ([[1, 1, 2]], 2), ([[4, 4, 4]], 1), ([[]], 0))
    task(8, "Vrať seřazené hodnoty, které jsou v obou seznamech.", "Return the sorted values present in both lists.", """
        def spolecne(a, b):
            return sorted(set(a) | set(b))
    """, """
        def spolecne(a, b):
            return sorted(set(a) & set(b))
    """, ([[1, 2, 3], [3, 2, 9]], [2, 3]), ([[1], [2]], []), ([[5, 5], [5]], [5]))
    task(8, "Najdi jméno s nejvyšším počtem bodů ve slovníku {jméno: body}.", "Find the name with the most points in the dictionary {name: points}.", """
        def vitez(body):
            return max(body)
    """, """
        def vitez(body):
            return max(body, key=body.get)
    """, ([{"Ana": 9, "Vit": 3}], "Ana"), ([{"Bor": 1, "Ada": 7}], "Ada"), ([{"Zoe": 0}], "Zoe"))
    task(8, "Obrať slovník: z hodnot se stanou klíče.", "Invert the dictionary: values become keys.", """
        def obrat(slovnik):
            return {klic: hodnota for klic, hodnota in slovnik.items()}
    """, """
        def obrat(slovnik):
            return {hodnota: klic for klic, hodnota in slovnik.items()}
    """, ([{"a": "x", "b": "y"}], {"x": "a", "y": "b"}), ([{"m": "n"}], {"n": "m"}), ([{}], {}))
    task(8, "Seřaď dvojice [jméno, věk] podle věku, od nejmladšího.", "Sort the pairs [name, age] by age, the youngest first.", """
        def podle_veku(lide):
            return sorted(lide, key=lambda clovek: clovek[0])
    """, """
        def podle_veku(lide):
            return sorted(lide, key=lambda clovek: clovek[1])
    """, ([[["Ana", 30], ["Vit", 9]]], [["Vit", 9], ["Ana", 30]]), ([[["Bor", 5], ["Ada", 6]]], [["Bor", 5], ["Ada", 6]]), ([[]], []))
