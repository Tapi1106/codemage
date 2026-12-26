"""Python, oblast 17: Mistrovské dílo. Vlastní větší program z více modulů, json a csv, vlastní testy."""
from kit import check_code, code, hide, io, rule, show

# Zkoušečka připojí za hráčův kód inventář a tohle spouštění testů (stejné jako v oblasti 15).
SPUST = code("""
    def spust(trida):
        for jmeno in sorted(dir(trida)):
            if jmeno.startswith("test"):
                zkouska = trida()
                zkouska.setUp()
                getattr(zkouska, jmeno)()
""")

INVENTAR = code("""
    import json


    class PlnyInventar(Exception):
        pass


    class Inventar:
        def __init__(self, kapacita):
            self.kapacita = kapacita
            self._kusy = {}

        def pridej(self, jmeno, kusy=1):
            if kusy < 1:
                raise ValueError("počet")
            if sum(self._kusy.values()) + kusy > self.kapacita:
                raise PlnyInventar(jmeno)
            self._kusy[jmeno] = self._kusy.get(jmeno, 0) + kusy

        def odeber(self, jmeno, kusy=1):
            if self._kusy.get(jmeno, 0) < kusy:
                raise KeyError(jmeno)
            self._kusy[jmeno] -= kusy
            if self._kusy[jmeno] == 0:
                del self._kusy[jmeno]

        def pocet(self, jmeno):
            return self._kusy.get(jmeno, 0)

        def jmena(self):
            return sorted(self._kusy)

        def uloz(self):
            return json.dumps({"kapacita": self.kapacita, "kusy": self._kusy})

        @classmethod
        def nacti(cls, text):
            data = json.loads(text)
            novy = cls(data["kapacita"])
            novy._kusy = data["kusy"]
            return novy
""")

TESTY_INVENTARE = code("""
    def testy():
        spust(TestInventare)
""")

MODUL_ZKOUSEK = code('''
    """Zkoušky programu. Funkci spust nech, testy dopiš do třídy."""
    import unittest


    class TestSkladu(unittest.TestCase):
        pass


    def spust(trida=TestSkladu):
        """Vrátí True, když projdou všechny metody test_…"""
        for jmeno in dir(trida):
            if jmeno.startswith("test_"):
                zkouska = trida()
                zkouska.setUp()
                try:
                    getattr(zkouska, jmeno)()
                except Exception:
                    return False
        return True
''')


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def verze(chybna, popis, *zmeny, videt=False):
    """Hráčovy testy proti inventáři, ve kterém jsou nahrazené řádky (původní, nový)."""
    zdroj = INVENTAR
    for puvodni, novy in zmeny:
        if zdroj.count(puvodni) != 1:
            raise ValueError("změna nesedí: " + puvodni)
        zdroj = zdroj.replace(puvodni, novy)
    return check_code(SPUST + "\n\n" + zdroj, chybna, popis, videt)


def soubor(jmeno, text):
    return "// ===== soubor: %s =====\n%s" % (jmeno, text)


def fill(py):
    py.concepts({
        "r17_q01": ["py_storage", "py_project", "py_protocols"],
        "r17_q02": ["py_project", "py_testing"],
        "r17_boss": ["py_project", "py_storage", "py_modules", "py_testing"],
    })

    mec = '{"druh": "zbran", "jmeno": "Meč", "zaklad": 40, "utok": 5, "stav": 50}'
    lek = '{"druh": "lektvar", "jmeno": "Odvar", "zaklad": 8, "davky": 2}'
    svitek = '{"druh": "svitek", "jmeno": "Runa mlhy", "zaklad": 15, "kouzlo": "mlha"}'
    py.write("r17_q01", "artisan", ("Dílo 1: předměty", "Masterwork 1: items"),
        ("Mistrová Vela potřebuje základ inventáře. Každý předmět má jméno a základní cenu, ale výslednou cenu, popis i použití si každý druh řeší jinak. Navrhni abstraktní třídu Predmet a tři potomky:\nzbran má utok a stav (0 až 100). Cena je zaklad · stav // 100 + 2 · utok, popis „jméno (útok U)“. Použití sníží stav o 10, nejníž na 0.\nlektvar má davky. Cena je zaklad · davky, popis „jméno (dávek D)“. Použití ubere dávku, prázdný lektvar zůstane na nule.\nsvitek má kouzlo. Cena je zaklad, popis „jméno: kouzlo“. Použití nic nemění.\nFunkce dilo(text, pouziti) dostane text JSON se seznamem záznamů (klíč druh a údaje toho druhu) a seznam jmen. Vytvoř předměty, pro každé jméno použij všechny předměty toho jména (neznámé přeskoč) a vrať slovník:\n„popisy“ v původním pořadí, „celkem“ součet cen, „zaznamy“ předměty zase jako slovníky ve tvaru, v jakém přišly, a „chyby“ pořadí od nuly těch záznamů, které mají neznámý druh nebo jim údaj chybí. Když text není platný JSON, vrať jen {\"chyba\": \"json\"}.",
         "Artisan Vela needs the foundation of an inventory. Every item has a name and a base price, but each kind handles the final price, the description and the use differently. Design an abstract class Predmet and three children:\nzbran (weapon) has utok and stav (0 to 100). Its price is zaklad · stav // 100 + 2 · utok, description “name (útok U)”. Use lowers stav by 10, down to 0 at the lowest.\nlektvar (potion) has davky. Its price is zaklad · davky, description “name (dávek D)”. Use takes one dose, an empty potion stays at zero.\nsvitek (scroll) has kouzlo. Its price is zaklad, description “name: kouzlo”. Use changes nothing.\nThe function dilo(text, pouziti) receives a JSON text with a list of records (the key druh and that kind's data) and a list of names. Create the items, for each name use all items of that name (skip unknown ones) and return a dictionary:\n“popisy” in the original order, “celkem” the sum of prices, “zaznamy” the items turned back into dictionaries of the shape they arrived in, and “chyby” the positions from zero of records with an unknown kind or a missing value. If the text is not valid JSON, return just {\"chyba\": \"json\"}."),
        entry="dilo",
        starter=code("""
            def dilo(text, pouziti):
                pass
        """),
        solution=code("""
            import json
            from abc import ABC, abstractmethod
            from dataclasses import asdict, dataclass


            @dataclass
            class Predmet(ABC):
                jmeno: str
                zaklad: int

                @abstractmethod
                def cena(self): ...

                @abstractmethod
                def popis(self): ...

                def pouzij(self):
                    \"\"\"Většina předmětů se použitím nemění.\"\"\"


            @dataclass
            class Zbran(Predmet):
                utok: int
                stav: int

                def cena(self):
                    return self.zaklad * self.stav // 100 + 2 * self.utok

                def popis(self):
                    return f"{self.jmeno} (útok {self.utok})"

                def pouzij(self):
                    self.stav = max(0, self.stav - 10)


            @dataclass
            class Lektvar(Predmet):
                davky: int

                def cena(self):
                    return self.zaklad * self.davky

                def popis(self):
                    return f"{self.jmeno} (dávek {self.davky})"

                def pouzij(self):
                    self.davky = max(0, self.davky - 1)


            @dataclass
            class Svitek(Predmet):
                kouzlo: str

                def cena(self):
                    return self.zaklad

                def popis(self):
                    return f"{self.jmeno}: {self.kouzlo}"


            DRUHY = {"zbran": Zbran, "lektvar": Lektvar, "svitek": Svitek}


            def ze_zaznamu(zaznam):
                udaje = dict(zaznam)
                trida = DRUHY[udaje.pop("druh")]
                return trida(**udaje)


            def na_zaznam(predmet):
                druh = next(jmeno for jmeno, trida in DRUHY.items() if isinstance(predmet, trida))
                return {"druh": druh, **asdict(predmet)}


            def vyrob(zaznamy):
                predmety, chyby = [], []
                for poradi, zaznam in enumerate(zaznamy):
                    try:
                        predmety.append(ze_zaznamu(zaznam))
                    except (KeyError, TypeError):
                        chyby.append(poradi)
                return predmety, chyby


            def dilo(text, pouziti):
                try:
                    zaznamy = json.loads(text)
                except json.JSONDecodeError:
                    return {"chyba": "json"}
                predmety, chyby = vyrob(zaznamy)
                for jmeno in pouziti:
                    for predmet in predmety:
                        if predmet.jmeno == jmeno:
                            predmet.pouzij()
                return {
                    "popisy": [predmet.popis() for predmet in predmety],
                    "celkem": sum(predmet.cena() for predmet in predmety),
                    "zaznamy": [na_zaznam(predmet) for predmet in predmety],
                    "chyby": chyby,
                }
        """),
        tests=[show(["[%s, %s]" % (mec, lek), []], {"popisy": ["Meč (útok 5)", "Odvar (dávek 2)"], "celkem": 46, "chyby": [], "zaznamy": [
                   {"druh": "zbran", "jmeno": "Meč", "zaklad": 40, "utok": 5, "stav": 50}, {"druh": "lektvar", "jmeno": "Odvar", "zaklad": 8, "davky": 2}]}),
               show(["[%s, {\"druh\": \"kámen\", \"jmeno\": \"Oblázek\", \"zaklad\": 1}, %s]" % (svitek, mec), ["Meč", "Nic"]],
                    {"popisy": ["Runa mlhy: mlha", "Meč (útok 5)"], "celkem": 41, "chyby": [1], "zaznamy": [
                        {"druh": "svitek", "jmeno": "Runa mlhy", "zaklad": 15, "kouzlo": "mlha"}, {"druh": "zbran", "jmeno": "Meč", "zaklad": 40, "utok": 5, "stav": 40}]}),
               show(["[1, 2", ["Meč"]], {"chyba": "json"}),
               hide(["[]", ["Meč"]], {"popisy": [], "celkem": 0, "zaznamy": [], "chyby": []}, "prázdný seznam"),
               hide(["[%s, %s]" % (lek, lek), ["Odvar"] * 3], {"popisy": ["Odvar (dávek 0)"] * 2, "celkem": 0, "chyby": [],
                     "zaznamy": [{"druh": "lektvar", "jmeno": "Odvar", "zaklad": 8, "davky": 0}] * 2}, "stejné jméno a vypitý lektvar"),
               hide(['[{"druh": "zbran", "jmeno": "Dýka", "zaklad": 9, "utok": 1, "stav": 5}, {"druh": "zbran", "jmeno": "Kyj", "zaklad": 3}, {"jmeno": "?"}]', ["Dýka"]],
                    {"popisy": ["Dýka (útok 1)"], "celkem": 2, "chyby": [1, 2], "zaznamy": [{"druh": "zbran", "jmeno": "Dýka", "zaklad": 9, "utok": 1, "stav": 0}]}, "neúplné záznamy"),
               hide(["[%s]" % svitek, ["Runa mlhy"]], {"popisy": ["Runa mlhy: mlha"], "celkem": 15, "chyby": [],
                     "zaznamy": [{"druh": "svitek", "jmeno": "Runa mlhy", "zaklad": 15, "kouzlo": "mlha"}]}, "svitek se nemění")],
        uses=[rule(r"\babstractmethod\b", "Predmet má být abstraktní třída.", "Predmet should be an abstract class.")],
        max_steps=60000,
        hints=[("Nejdřív napiš třídy bez JSON a vyzkoušej jednu cenu. Převod záznamu na předmět a zpátky jsou dvě malé funkce vedle tříd.", "Write the classes without JSON first and try one price. Turning a record into an item and back are two small functions next to the classes."),
               ("Slovník druh: třída nahradí větvení. Údaje ze záznamu rozložíš dvěma hvězdičkami, trida(**udaje) vyvolá TypeError, když údaj chybí, a neznámý druh skončí KeyError. Špatný text ohlásí json.loads výjimkou json.JSONDecodeError.", "A dictionary kind: class replaces branching. Two asterisks spread the data of a record, trida(**udaje) raises TypeError when a value is missing, and an unknown kind ends with KeyError. json.loads reports a bad text with json.JSONDecodeError.")],
        similar=vzor(("Zvěřinec na papíře", "A menagerie on paper"), """
            import json
            from dataclasses import asdict, dataclass

            @dataclass
            class Sova:
                jmeno: str
                vek: int

            DRUHY = {"sova": Sova}

            text = '[{"druh": "sova", "jmeno": "Hú", "vek": 3}]'
            for zaznam in json.loads(text):
                druh = zaznam.pop("druh")
                zvire = DRUHY[druh](**zaznam)
                zvire.vek += 1
                print(json.dumps({"druh": druh, **asdict(zvire)}, ensure_ascii=False))
            """, ("JSON zná jen slovníky, seznamy, texty, čísla, true, false a null. Objekt proto před uložením převeď na slovník a po načtení ho z něj zase sestav. Dvě hvězdičky rozloží slovník na pojmenované argumenty.",
                  "JSON knows only dictionaries, lists, texts, numbers, true, false and null. So turn an object into a dictionary before saving and build it again after loading. Two asterisks spread a dictionary into named arguments.")))

    py.modify("r17_q02", "artisan", ("Dílo 2: testy inventáře", "Masterwork 2: inventory tests"),
        ("Mistrová Vela dokončila inventář. Než na něj Rada spolehne, dopiš k němu testy. Rada je spustí na správném inventáři a pak na devíti pokažených a odhalit musíš všechny.\nInventar(kapacita) je prázdný inventář pro daný počet kusů celkem.\npridej(jmeno, kusy=1) přidá kusy. Méně než 1 kus vyvolá ValueError. Když by se kusy nevešly, vyvolá PlnyInventar a nic nepřidá. Zaplnit kapacitu přesně je v pořádku.\nodeber(jmeno, kusy=1) ubere kusy, a když jich tam tolik není, vyvolá KeyError a nic nezmění. Předmět s nulou kusů z inventáře zmizí.\npocet(jmeno) vrátí počet kusů, neznámé jméno má 0.\njmena() vrátí jména podle abecedy.\nuloz() vrátí text JSON a Inventar.nacti(text) z něj vytvoří stejný inventář včetně kapacity.\nInventar i PlnyInventar dodá zkoušečka, piš jen testy. Funkci testy nech být.",
         "Artisan Vela finished the inventory. Before the Council relies on it, complete its tests. The Council runs them on the correct inventory and then on nine broken ones, and you must catch them all.\nInventar(kapacita) is an empty inventory for the given total number of pieces.\npridej(jmeno, kusy=1) adds pieces. Fewer than 1 piece raises ValueError. If the pieces would not fit, it raises PlnyInventar and adds nothing. Filling the capacity exactly is fine.\nodeber(jmeno, kusy=1) takes pieces away; if there are not that many, it raises KeyError and changes nothing. An item with zero pieces disappears.\npocet(jmeno) returns the number of pieces, an unknown name has 0.\njmena() returns the names alphabetically.\nuloz() returns a JSON text and Inventar.nacti(text) creates the same inventory from it, capacity included.\nThe tester supplies Inventar and PlnyInventar, write only the tests. Leave the function testy alone."),
        entry="testy",
        starter=code("""
            import unittest


            class TestInventare(unittest.TestCase):
                def setUp(self):
                    self.inventar = Inventar(5)

                def test_pridani(self):
                    self.inventar.pridej("lano", 2)
                    self.assertEqual(self.inventar.pocet("lano"), 2)
        """) + "\n\n" + TESTY_INVENTARE,
        solution=code("""
            import unittest


            class TestInventare(unittest.TestCase):
                def setUp(self):
                    self.inventar = Inventar(5)
                    self.inventar.pridej("sůl", 2)
                    self.inventar.pridej("lano")

                def test_neznamy_ma_nulu(self):
                    self.assertEqual(self.inventar.pocet("med"), 0)

                def test_pridani_se_scita(self):
                    self.inventar.pridej("sůl")
                    self.assertEqual(self.inventar.pocet("sůl"), 3)

                def test_presne_do_kapacity(self):
                    self.inventar.pridej("med", 2)
                    self.assertEqual(self.inventar.pocet("med"), 2)

                def test_preplneni_nic_neprida(self):
                    with self.assertRaises(PlnyInventar):
                        self.inventar.pridej("med", 3)
                    self.assertEqual(self.inventar.pocet("med"), 0)

                def test_nulovy_pocet(self):
                    with self.assertRaises(ValueError):
                        self.inventar.pridej("med", 0)

                def test_odebrani_posledniho(self):
                    self.inventar.odeber("lano")
                    self.assertEqual(self.inventar.jmena(), ["sůl"])

                def test_odebrani_prilis_mnoha(self):
                    with self.assertRaises(KeyError):
                        self.inventar.odeber("sůl", 3)
                    self.assertEqual(self.inventar.pocet("sůl"), 2)

                def test_jmena_podle_abecedy(self):
                    self.assertEqual(self.inventar.jmena(), ["lano", "sůl"])

                def test_dva_inventare(self):
                    druhy = Inventar(1)
                    self.assertEqual(druhy.jmena(), [])

                def test_ulozeni_a_nacteni(self):
                    kopie = Inventar.nacti(self.inventar.uloz())
                    self.assertEqual(kopie.jmena(), ["lano", "sůl"])
                    self.assertEqual(kopie.pocet("sůl"), 2)
                    self.assertEqual(kopie.kapacita, 5)
        """) + "\n\n" + TESTY_INVENTARE,
        tests=[verze(False, "správný inventář", videt=True),
               verze(True, "přidání přepíše počet", ("self._kusy.get(jmeno, 0) + kusy", "kusy"), videt=True),
               verze(True, "plná kapacita se odmítne", ("+ kusy > self.kapacita", "+ kusy >= self.kapacita")),
               verze(True, "přeplnění kusy přesto přidá", ("raise PlnyInventar(jmeno)", "self._kusy[jmeno] = self._kusy.get(jmeno, 0) + kusy\n            raise PlnyInventar(jmeno)")),
               verze(True, "nula kusů projde", ("if kusy < 1:", "if kusy < 0:")),
               verze(True, "předmět s nulou kusů zůstane", ("if self._kusy[jmeno] == 0:", "if self._kusy[jmeno] < 0:")),
               verze(True, "odebrat jde víc, než tam je", ("if self._kusy.get(jmeno, 0) < kusy:", "if jmeno not in self._kusy:")),
               verze(True, "jména bez řazení", ("return sorted(self._kusy)", "return list(self._kusy)")),
               verze(True, "kapacita se při načtení ztratí", ('novy = cls(data["kapacita"])', "novy = cls(100)")),
               verze(True, "inventáře mají společný obsah", ("class Inventar:\n", "class Inventar:\n    _kusy = {}\n\n"), ("        self._kusy = {}\n", ""))],
        hints=[("Vezmi popis větu po větě a pro každou napiš test. Slova „přesně“, „nic“ a „včetně“ ukazují na hranice.", "Take the description sentence by sentence and write a test for each. The words “exactly”, “nothing” and “included” point at boundaries."),
               ("Po výjimce ještě ověř, že se stav nezměnil. Abecední řazení pozná jen inventář, kam jsi jména přidal v jiném pořadí.", "After an exception also check that the state did not change. Alphabetical order shows only in an inventory where you added the names in another order.")],
        similar=vzor(("Odmítnutá změna", "A refused change"), """
            import unittest

            class Studna:
                def __init__(self):
                    self.voda = 4

                def naber(self, kolik):
                    if kolik > self.voda:
                        raise ValueError("málo vody")
                    self.voda -= kolik

            class TestStudny(unittest.TestCase):
                def setUp(self):
                    self.studna = Studna()

                def test_moc_vody(self):
                    with self.assertRaises(ValueError):
                        self.studna.naber(5)
                    self.assertEqual(self.studna.voda, 4)
            """, ("Test má dvě části: chyba opravdu nastala a studna po ní vypadá jako předtím. Bez druhé části by prošla i studna, která vodu odebere a pak teprve vyvolá výjimku.",
                  "The test has two parts: the error really happened and the well looks the same afterwards. Without the second part, a well that takes the water first and raises afterwards would pass too.")))

    kostra = soubor("main.py", code('''
        """Správce inventáře Rady."""


        def main():
            pass


        if __name__ == "__main__":
            main()
    ''')) + soubor("zkousky.py", MODUL_ZKOUSEK)

    hotove_main = code('''
        """Správce inventáře Rady: čte příkazy a vypisuje odpovědi."""
        from copy import deepcopy

        import uloziste
        import zkousky
        from sklad import DRUHY, ChybaSkladu, Sklad

        MENI_STAV = {"zbran", "lektvar", "prijem", "vydej", "nacti"}


        def cislo(text):
            if not text.isdecimal() or int(text) == 0:
                raise ChybaSkladu("příkaz")
            return int(text)


        class Program:
            def __init__(self):
                self.sklad = Sklad()
                self.historie = []
                self.prikazy = {
                    "zbran": (lambda *udaje: self.zaved("zbran", *udaje), 3),
                    "lektvar": (lambda *udaje: self.zaved("lektvar", *udaje), 3),
                    "prijem": (lambda jmeno, kusy: self.sklad.prijem(jmeno, cislo(kusy)), 2),
                    "vydej": (lambda jmeno, kusy: self.sklad.vydej(jmeno, cislo(kusy)), 2),
                    "hledej": (self.hledej, 1),
                    "prehled": (self.prehled, 1),
                    "uloz": (lambda nazev: uloziste.uloz(self.sklad, nazev), 1),
                    "nacti": (self.nacti, 1),
                    "export": (lambda nazev: uloziste.export(self.sklad, nazev), 1),
                    "ukaz": (self.ukaz, 1),
                    "zpet": (self.zpet, 0),
                    "zkousky": (self.zkousky, 0),
                }

            def proved(self, radek):
                jmeno, *udaje = radek.split()
                funkce, pocet = self.prikazy.get(jmeno, (None, None))
                if len(udaje) != pocet:
                    raise ChybaSkladu("příkaz")
                if jmeno not in MENI_STAV:
                    funkce(*udaje)
                    return
                zaloha = deepcopy(self.sklad)
                funkce(*udaje)
                self.historie.append(zaloha)

            def zaved(self, druh, jmeno, zaklad, vlastnost):
                self.sklad.zaved(DRUHY[druh](jmeno, cislo(zaklad), cislo(vlastnost)))

            def hledej(self, cast):
                nalezena = [p.jmeno for p in self.sklad.serazene() if cast.lower() in p.jmeno.lower()]
                print("Nalezeno:", ", ".join(nalezena) or "nic")

            def prehled(self, podle):
                if podle not in ("jmeno", "hodnota"):
                    raise ChybaSkladu("příkaz")
                for predmet in self.sklad.serazene(podle_hodnoty=podle == "hodnota"):
                    kusy = self.sklad.kusy[predmet.jmeno]
                    print(f"{predmet.jmeno}: {kusy} ks po {predmet.cena()} = {self.sklad.hodnota(predmet)}")

            def nacti(self, nazev):
                self.sklad = uloziste.nacti(nazev)

            def ukaz(self, nazev):
                for radek in uloziste.precti(nazev).split("\\n"):
                    if radek:
                        print(radek)

            def zpet(self):
                if not self.historie:
                    raise ChybaSkladu("není co vrátit")
                self.sklad = self.historie.pop()

            def zkousky(self):
                print("Zkoušky:", "v pořádku" if zkousky.spust() else "chyba")

            def souhrn(self):
                predmety = self.sklad.serazene()
                hodnota = sum(self.sklad.hodnota(p) for p in predmety)
                print(f"Druhů: {len(predmety)}, kusů: {sum(self.sklad.kusy.values())}, hodnota: {hodnota}")


        def radky():
            while True:
                try:
                    yield input()
                except EOFError:
                    return


        def main():
            program = Program()
            for radek in radky():
                if not radek.strip():
                    continue
                try:
                    program.proved(radek)
                except ChybaSkladu as chyba:
                    print("Chyba:", chyba)
            program.souhrn()


        if __name__ == "__main__":
            main()
    ''')
    hotovy_sklad = code('''
        """Předměty a sklad. O souborech a příkazech nic neví."""
        from abc import ABC, abstractmethod
        from dataclasses import dataclass


        class ChybaSkladu(Exception):
            """Zpráva je určená uživateli."""


        @dataclass(frozen=True)
        class Predmet(ABC):
            jmeno: str
            zaklad: int

            @abstractmethod
            def cena(self) -> int: ...


        @dataclass(frozen=True)
        class Zbran(Predmet):
            utok: int

            def cena(self):
                return self.zaklad + 2 * self.utok


        @dataclass(frozen=True)
        class Lektvar(Predmet):
            davky: int

            def cena(self):
                return self.zaklad * self.davky


        DRUHY = {"zbran": Zbran, "lektvar": Lektvar}


        def druh(predmet):
            return next(jmeno for jmeno, trida in DRUHY.items() if isinstance(predmet, trida))


        class Sklad:
            def __init__(self):
                self.predmety = {}
                self.kusy = {}

            def zaved(self, predmet, kusy=0):
                if predmet.jmeno in self.predmety:
                    raise ChybaSkladu("už existuje")
                self.predmety[predmet.jmeno] = predmet
                self.kusy[predmet.jmeno] = kusy

            def prijem(self, jmeno, kusy):
                self._over(jmeno)
                self.kusy[jmeno] += kusy

            def vydej(self, jmeno, kusy):
                self._over(jmeno)
                if self.kusy[jmeno] < kusy:
                    raise ChybaSkladu("málo kusů")
                self.kusy[jmeno] -= kusy

            def _over(self, jmeno):
                if jmeno not in self.predmety:
                    raise ChybaSkladu("neznámý předmět")

            def hodnota(self, predmet):
                return self.kusy[predmet.jmeno] * predmet.cena()

            def serazene(self, podle_hodnoty=False):
                if podle_hodnoty:
                    return sorted(self.predmety.values(), key=lambda p: (-self.hodnota(p), p.jmeno))
                return sorted(self.predmety.values(), key=lambda p: p.jmeno)
    ''')
    hotove_uloziste = code('''
        """Ukládání skladu: json pro program, csv pro lidi."""
        import csv
        import json
        from dataclasses import asdict

        from sklad import DRUHY, ChybaSkladu, Sklad, druh


        def uloz(sklad, nazev):
            zaznamy = [{"druh": druh(p), "kusy": sklad.kusy[p.jmeno], "udaje": asdict(p)} for p in sklad.serazene()]
            with open(nazev, "w", encoding="utf-8") as vystup:
                vystup.write(json.dumps(zaznamy, ensure_ascii=False))


        def precti(nazev):
            try:
                with open(nazev, encoding="utf-8") as vstup:
                    return vstup.read()
            except FileNotFoundError:
                raise ChybaSkladu("soubor není") from None


        def nacti(nazev):
            text = precti(nazev)
            sklad = Sklad()
            try:
                for zaznam in json.loads(text):
                    sklad.zaved(DRUHY[zaznam["druh"]](**zaznam["udaje"]), zaznam["kusy"])
            except (ValueError, KeyError, TypeError):
                raise ChybaSkladu("poškozený soubor") from None
            return sklad


        def export(sklad, nazev):
            with open(nazev, "w", encoding="utf-8", newline="") as vystup:
                tabulka = csv.writer(vystup)
                tabulka.writerow(["jmeno", "druh", "kusy", "cena"])
                for predmet in sklad.serazene():
                    tabulka.writerow([predmet.jmeno, druh(predmet), sklad.kusy[predmet.jmeno], predmet.cena()])
    ''')
    hotove_zkousky = MODUL_ZKOUSEK.replace("import unittest\n", "import unittest\n\nimport uloziste\nfrom sklad import ChybaSkladu, Lektvar, Sklad, Zbran\n").replace("    pass\n", """    def setUp(self):
        self.sklad = Sklad()
        self.sklad.zaved(Zbran("Meč", 10, 2))
        self.sklad.prijem("Meč", 3)

    def test_cena_podle_druhu(self):
        self.assertEqual(Zbran("Meč", 10, 2).cena(), 14)
        self.assertEqual(Lektvar("Odvar", 10, 2).cena(), 20)

    def test_vydej_vic_nez_je(self):
        with self.assertRaises(ChybaSkladu):
            self.sklad.vydej("Meč", 4)
        self.assertEqual(self.sklad.kusy["Meč"], 3)

    def test_ulozeni_a_nacteni(self):
        uloziste.uloz(self.sklad, "zkouska_skladu.json")
        kopie = uloziste.nacti("zkouska_skladu.json")
        self.assertEqual(kopie.predmety, self.sklad.predmety)
        self.assertEqual(kopie.kusy, self.sklad.kusy)
""", 1)

    py.program("r17_boss", "grandmaster", ("Mistrovské dílo: správce inventáře", "The Masterwork: the inventory manager"),
        ("Teď sám. Rada chce správce inventáře, který bude sloužit roky. Rozvrhni ho do modulů, zvlášť sklad, zvlášť ukládání a zvlášť příkazy. Nový soubor začíná řádkem „// ===== soubor: jmeno.py =====“ a ostatní ho načtou přes import. Čti příkazy do konce vstupu, prázdné řádky přeskoč:\n„zbran jméno základ útok“ zavede zbraň, kus stojí základ + 2 · útok.\n„lektvar jméno základ dávky“ zavede lektvar, kus stojí základ · dávky. Nový předmět má 0 kusů.\n„prijem jméno kusy“ a „vydej jméno kusy“ mění počet kusů.\n„hledej část“ vypíše „Nalezeno: jména“ podle abecedy a oddělená čárkou a mezerou, nebo „Nalezeno: nic“. Na velikosti písmen nezáleží.\n„prehled jmeno“ nebo „prehled hodnota“ vypíše každý předmět jako „jméno: K ks po C = H“. Řadí podle abecedy, nebo od nejvyšší hodnoty H a při shodě podle abecedy.\n„uloz soubor“ a „nacti soubor“ uloží a obnoví celý inventář ve formátu JSON.\n„export soubor“ zapíše modulem csv tabulku s hlavičkou jmeno,druh,kusy,cena a předměty podle abecedy. Druh je zbran nebo lektvar.\n„ukaz soubor“ vypíše řádky souboru.\n„zpet“ vrátí poslední provedenou změnu inventáře (zavedení, příjem, výdej, načtení), jde to opakovat.\n„zkousky“ spustí tvoje vlastní testy a vypíše „Zkoušky: v pořádku“, nebo „Zkoušky: chyba“. Soubor zkousky.py má spouštění hotové, dopiš aspoň tři testy.\nChybný příkaz nic nezmění a vypíše „Chyba: důvod“. Důvody jsou „příkaz“ (neznámý příkaz, špatný počet slov, číslo není celé a kladné, jiné řazení), „už existuje“, „neznámý předmět“, „málo kusů“, „soubor není“, „poškozený soubor“ (při načtení) a „není co vrátit“.\nNa konci vypiš „Druhů: D, kusů: K, hodnota: H“.",
         "Now on your own. The Council wants an inventory manager that will serve for years. Lay it out in modules: the stock, the storage and the commands, each separately. A new file starts with the line “// ===== soubor: name.py =====” and the others load it with import. Read commands until the end of the input, skip empty lines:\n“zbran name base attack” introduces a weapon, a piece costs base + 2 · attack.\n“lektvar name base doses” introduces a potion, a piece costs base · doses. A new item has 0 pieces.\n“prijem name pieces” and “vydej name pieces” change the number of pieces (receive and issue).\n“hledej part” prints “Nalezeno: names” alphabetically, separated by a comma and a space, or “Nalezeno: nic”. Letter case does not matter.\n“prehled jmeno” or “prehled hodnota” prints every item as “name: K ks po C = H”. It sorts alphabetically, or from the highest value H with ties alphabetically.\n“uloz file” and “nacti file” save and restore the whole inventory as JSON.\n“export file” writes, with the csv module, a table with the header jmeno,druh,kusy,cena and the items alphabetically. druh is zbran or lektvar.\n“ukaz file” prints the lines of a file.\n“zpet” undoes the last change made to the inventory (introducing, receiving, issuing, loading) and can be repeated.\n“zkousky” runs your own tests and prints “Zkoušky: v pořádku” or “Zkoušky: chyba”. The file zkousky.py has the running part ready, add at least three tests.\nA wrong command changes nothing and prints “Chyba: reason”. The reasons are “příkaz” (unknown command, wrong word count, a number that is not whole and positive, another sort order), “už existuje”, “neznámý předmět”, “málo kusů”, “soubor není”, “poškozený soubor” (when loading) and “není co vrátit”.\nAt the end print “Druhů: D, kusů: K, hodnota: H”."),
        starter=kostra,
        solution=soubor("main.py", hotove_main) + soubor("sklad.py", hotovy_sklad) + soubor("uloziste.py", hotove_uloziste) + soubor("zkousky.py", hotove_zkousky),
        tests=[io("zbran Meč 10 2\nlektvar Odvar 4 5\nprijem Meč 3\nprijem Odvar 1\nvydej Meč 1\nprehled jmeno\nprehled hodnota\n",
                  "Meč: 2 ks po 14 = 28\nOdvar: 1 ks po 20 = 20\nMeč: 2 ks po 14 = 28\nOdvar: 1 ks po 20 = 20\nDruhů: 2, kusů: 3, hodnota: 48\n"),
               io("zbran Kyj 3 1\nzbran Kyj 9 9\nvydej Kyj 1\nprijem Luk 2\nprijem Kyj nula\nskoč\nzpet\nzpet\nhledej kyj\n",
                  "Chyba: už existuje\nChyba: málo kusů\nChyba: neznámý předmět\nChyba: příkaz\nChyba: příkaz\nChyba: není co vrátit\nNalezeno: nic\nDruhů: 0, kusů: 0, hodnota: 0\n"),
               io("lektvar Odvar 2 3\nprijem Odvar 4\nuloz stav_a.json\nvydej Odvar 4\nnacti stav_a.json\nexport stav_a.csv\nukaz stav_a.csv\nzkousky\n",
                  "jmeno,druh,kusy,cena\nOdvar,lektvar,4,6\nZkoušky: v pořádku\nDruhů: 1, kusů: 4, hodnota: 24\n"),
               io("", "Druhů: 0, kusů: 0, hodnota: 0\n", False),
               io("\nzbran Dýka,tupá 1 1\nprijem Dýka,tupá 2\nexport stav_b.csv\nukaz stav_b.csv\nnacti stav_b.csv\nnacti nikde_b.json\nukaz nikde_b.txt\nzpet\n",
                  'jmeno,druh,kusy,cena\n"Dýka,tupá",zbran,2,3\nChyba: poškozený soubor\nChyba: soubor není\nChyba: soubor není\nDruhů: 1, kusů: 0, hodnota: 0\n', False),
               io("zbran B 1 1\nzbran A 1 1\nlektvar C 1 3\nprijem A 1\nprijem B 1\nprijem C 1\nprehled hodnota\nprehled cena\nprehled\nhledej\nzpet 1\n",
                  "A: 1 ks po 3 = 3\nB: 1 ks po 3 = 3\nC: 1 ks po 3 = 3\nChyba: příkaz\nChyba: příkaz\nChyba: příkaz\nChyba: příkaz\nDruhů: 3, kusů: 3, hodnota: 9\n", False),
               io("zbran Meč 5 5\nuloz stav_c.json\nprijem Meč 2\nzbran Mečík 1 2\nnacti stav_c.json\nzpet\nhledej MEČ\nzpet\nzpet\nzpet\nzpet\nnacti stav_c.json\nprijem Meč 1\n",
                  "Nalezeno: Meč, Mečík\nChyba: není co vrátit\nDruhů: 1, kusů: 1, hodnota: 15\n", False),
               io("zbran X 0 1\nzbran X 1 -1\nlektvar X 1 1.5\nlektvar X 7 1\nprijem X 0\nprijem X 10\nvydej X 10\nvydej X 1\nprehled jmeno\n",
                  "Chyba: příkaz\nChyba: příkaz\nChyba: příkaz\nChyba: příkaz\nChyba: málo kusů\nX: 0 ks po 7 = 0\nDruhů: 1, kusů: 0, hodnota: 0\n", False)],
        uses=[rule(r"TestCase[\s\S]*(?:def\s+test_[\s\S]*){3}", "Do zkousky.py napiš aspoň tři vlastní testy.", "Write at least three tests of your own in zkousky.py."),
              rule(r"\bjson\b", "Stav ukládej přes modul json.", "Save the state with the json module."),
              rule(r"\bcsv\b", "Tabulku zapisuj modulem csv.", "Write the table with the csv module.")],
        max_steps=200000,
        hints=[("Začni skladem bez příkazů a souborů a ověř ho testy. Pak přidávej po jednom příkazu a po každém program spusť. Tabulka jméno příkazu: funkce a počet slov ušetří dlouhé větvení.", "Start with the stock, without commands and files, and verify it with tests. Then add one command at a time and run the program after each. A table command name: function and word count saves a long chain of branches."),
               ("Pořadí: 1. sklad.py: výjimka ChybaSkladu s důvodem jako zprávou, třídy předmětů s metodou cena a třída Sklad (zaveď, příjem, výdej, seřazený výpis). 2. main.py: cyklus přes řádky, jediné except ChybaSkladu vypíše „Chyba: důvod“, na konci souhrn. Číslo ověř přes text.isdecimal() a nulu odmítni. 3. Zpět: před změnou si schovej deepcopy skladu, do historie ho přidej až po úspěchu. 4. uloziste.py: uloz a nacti přes json.dumps a json.loads, FileNotFoundError a ValueError převeď na ChybaSkladu. 5. Export: open(nazev, \"w\", encoding=\"utf-8\", newline=\"\"), csv.writer(soubor) a writerow([…]) pro hlavičku i každý předmět. Příkaz ukaz projde soubor po řádcích. 6. zkousky.py importuje ze sklad.py, co zkouší.", "Order: 1. sklad.py: an exception ChybaSkladu whose message is the reason, item classes with a method cena and a class Sklad (introduce, receive, issue, sorted listing). 2. main.py: a loop over the lines, a single except ChybaSkladu prints “Chyba: reason”, a summary at the end. Check a number with text.isdecimal() and refuse zero. 3. Undo: before a change put aside a deepcopy of the stock and add it to the history only after success. 4. uloziste.py: uloz and nacti with json.dumps and json.loads; turn FileNotFoundError and ValueError into ChybaSkladu. 5. Export: open(nazev, \"w\", encoding=\"utf-8\", newline=\"\"), csv.writer(soubor) and writerow([…]) for the header and every item. The command ukaz walks the file line by line. 6. zkousky.py imports what it tests from sklad.py.")],
        similar=vzor(("Kniha hostů na dvou papírech", "A guest book on two papers"), """
            import csv
            import json

            hoste = [{"jmeno": "Eva, kovářka", "noci": 2}]

            with open("hoste.json", "w", encoding="utf-8") as vystup:
                vystup.write(json.dumps(hoste, ensure_ascii=False))
            with open("hoste.json", encoding="utf-8") as vstup:
                print(json.loads(vstup.read()) == hoste)

            with open("hoste.csv", "w", encoding="utf-8", newline="") as vystup:
                tabulka = csv.writer(vystup)
                tabulka.writerow(["jmeno", "noci"])
                tabulka.writerows([host["jmeno"], host["noci"]] for host in hoste)
            with open("hoste.csv", encoding="utf-8", newline="") as vstup:
                print(list(csv.reader(vstup)))
            """, ("JSON vrátí přesně to, co jsi uložil, i s čísly. CSV je tabulka textů, z dvojky je po načtení \"2\". Čárku uvnitř jména modul csv sám obalí uvozovkami, ruční join by tabulku rozbil.",
                  "JSON returns exactly what you saved, numbers included. CSV is a table of texts, so the two comes back as \"2\". The csv module puts quotes around a name with a comma inside; a manual join would break the table.")))

    # ---- polní úlohy
    py.field(17, ("Z textu JSON se seznamem záznamů vrať součet hodnot pod klíčem kusy. Chybějící klíč znamená nulu.", "From a JSON text with a list of records return the sum of the values under the key kusy. A missing key means zero."),
        "soucet_kusu", code("""
            import json


            def soucet_kusu(text):
                return sum(zaznam["kusy"] for zaznam in json.loads(text))
        """), code("""
            import json


            def soucet_kusu(text):
                return sum(zaznam.get("kusy", 0) for zaznam in json.loads(text))
        """), [show(['[{"kusy": 2}, {"kusy": 5}]'], 7), show(['[{"jmeno": "lano"}, {"kusy": 1}]'], 1), hide(["[]"], 0)])
    py.field(17, ("Přečti řádky CSV s hlavičkou a vrať součet sloupce cena jako číslo.", "Read CSV lines with a header and return the sum of the column cena as a number."),
        "soucet_cen", code("""
            import csv


            def soucet_cen(radky):
                return sum(radek["cena"] for radek in csv.DictReader(radky))
        """), code("""
            import csv


            def soucet_cen(radky):
                return sum(int(radek["cena"]) for radek in csv.DictReader(radky))
        """), [show([["zbozi,cena", "sul,4", "med,9"]], 13), show([["cena,zbozi", "7,len"]], 7), hide([["zbozi,cena"]], 0), hide([["zbozi,cena", '"sul, mletá",3']], 3)])
    py.field(17, ("Ulož nastavení do textu JSON a zase ho načti. Vrácený slovník má být stejný jako předaný.", "Save the settings to a JSON text and load them again. The returned dictionary should equal the one given."),
        "tam_a_zpet", code("""
            import json


            def tam_a_zpet(nastaveni):
                text = json.dumps(str(nastaveni))
                return json.loads(text)
        """), code("""
            import json


            def tam_a_zpet(nastaveni):
                text = json.dumps(nastaveni)
                return json.loads(text)
        """), [show([{"hlasitost": 5}], {"hlasitost": 5}), show([{"jazyk": "čeština", "zvuk": True}], {"jazyk": "čeština", "zvuk": True}), hide([{}], {}), hide([{"okno": [800, 600], "profil": None}], {"okno": [800, 600], "profil": None})])
    py.field(17, ("Sloučí výchozí nastavení s vlastním. Vlastní hodnota má přednost, výchozí slovník se nesmí změnit. Vrať [sloučené, výchozí].", "Merge the default settings with custom ones. The custom value wins and the default dictionary must not change. Return [merged, default]."),
        "sluc", code("""
            def sluc(vychozi, vlastni):
                slouceni = vychozi
                slouceni.update(vlastni)
                return [slouceni, vychozi]
        """), code("""
            def sluc(vychozi, vlastni):
                slouceni = {**vychozi, **vlastni}
                return [slouceni, vychozi]
        """), [show([{"a": 1, "b": 2}, {"b": 9}], [{"a": 1, "b": 9}, {"a": 1, "b": 2}]), show([{}, {"x": 0}], [{"x": 0}, {}]), hide([{"a": 1}, {}], [{"a": 1}, {"a": 1}]), hide([{"a": 1}, {"a": None}], [{"a": None}, {"a": 1}])])
    py.field(17, ("Proveď příkazy „plus N“ a „minus N“ po sobě od nuly. Neznámý příkaz přeskoč. Vrať výsledek.", "Carry out the commands “plus N” and “minus N” one after another from zero. Skip an unknown command. Return the result."),
        "proved", code("""
            def proved(prikazy):
                stav = 0
                for prikaz in prikazy:
                    jmeno, cislo = prikaz.split()
                    if jmeno == "plus":
                        stav += int(cislo)
                    else:
                        stav -= int(cislo)
                return stav
        """), code("""
            def proved(prikazy):
                stav = 0
                for prikaz in prikazy:
                    jmeno, cislo = prikaz.split()
                    if jmeno == "plus":
                        stav += int(cislo)
                    elif jmeno == "minus":
                        stav -= int(cislo)
                return stav
        """), [show([["plus 5", "minus 2"]], 3), show([["krat 3", "plus 1"]], 1), hide([[]], 0), hide([["minus 4", "deleno 2"]], -4)])
    py.field(17, ("Krok zpět zruší poslední změnu. Seznam obsahuje čísla k přičtení a slovo „zpet“. Bez historie „zpet“ nic nedělá.", "Undo cancels the last change. The list holds numbers to add and the word “zpet”. With no history “zpet” does nothing."),
        "s_historii", code("""
            def s_historii(kroky):
                stav = 0
                historie = []
                for krok in kroky:
                    if krok == "zpet":
                        if historie:
                            stav = historie[-1]
                    else:
                        historie.append(stav)
                        stav += krok
                return stav
        """), code("""
            def s_historii(kroky):
                stav = 0
                historie = []
                for krok in kroky:
                    if krok == "zpet":
                        if historie:
                            stav = historie.pop()
                    else:
                        historie.append(stav)
                        stav += krok
                return stav
        """), [show([[5, 3, "zpet"]], 5), show([[5, 3, "zpet", "zpet"]], 0), hide([["zpet"]], 0), hide([[1, 2, 4, "zpet", "zpet", 8]], 9)])
    py.field(17, ("Vrať záznamy seřazené podle ceny od nejvyšší, při shodě podle jména abecedně.", "Return the records sorted by price from the highest, ties by name alphabetically."),
        "poradi", code("""
            def poradi(zaznamy):
                return sorted(zaznamy, key=lambda z: (z["cena"], z["jmeno"]), reverse=True)
        """), code("""
            def poradi(zaznamy):
                return sorted(zaznamy, key=lambda z: (-z["cena"], z["jmeno"]))
        """), [show([[{"jmeno": "a", "cena": 1}, {"jmeno": "b", "cena": 5}]], [{"jmeno": "b", "cena": 5}, {"jmeno": "a", "cena": 1}]),
               show([[{"jmeno": "b", "cena": 2}, {"jmeno": "a", "cena": 2}]], [{"jmeno": "a", "cena": 2}, {"jmeno": "b", "cena": 2}]), hide([[]], [])])
    py.field(17, ("Vytvoř z dvojic slovník jméno: součet. Stejné jméno se sčítá.", "Build a dictionary name: total from the pairs. Equal names add up."),
        "soucty", code("""
            def soucty(dvojice):
                return {jmeno: kusy for jmeno, kusy in dvojice}
        """), code("""
            from collections import Counter


            def soucty(dvojice):
                celkem = Counter()
                for jmeno, kusy in dvojice:
                    celkem[jmeno] += kusy
                return dict(celkem)
        """), [show([[["sul", 2], ["med", 1], ["sul", 3]]], {"sul": 5, "med": 1}), show([[["len", 4]]], {"len": 4}), hide([[]], {}), hide([[["a", 0], ["a", 0]]], {"a": 0})])
    py.field(17, ("Rozděl seznam na stránky po k prvcích. Poslední stránka může být kratší.", "Split the list into pages of k items. The last page may be shorter."),
        "stranky", code("""
            def stranky(seznam, k):
                return [seznam[i:i + k] for i in range(0, len(seznam) - k + 1, k)]
        """), code("""
            def stranky(seznam, k):
                return [seznam[i:i + k] for i in range(0, len(seznam), k)]
        """), [show([[1, 2, 3, 4, 5], 2], [[1, 2], [3, 4], [5]]), show([[1, 2], 2], [[1, 2]]), hide([[], 3], []), hide([[1], 5], [[1]])])
    py.field(17, ("Číslo verze jsou celá čísla oddělená tečkami. Vrať novější ze dvou verzí.", "A version number is whole numbers separated by dots. Return the newer of the two versions."),
        "novejsi", code("""
            def novejsi(prvni, druha):
                return max(prvni, druha)
        """), code("""
            def novejsi(prvni, druha):
                return max(prvni, druha, key=lambda verze: [int(cast) for cast in verze.split(".")])
        """), [show(["1.2", "1.3"], "1.3"), show(["1.10", "1.9"], "1.10"), hide(["2.0", "10.0"], "10.0"), hide(["1.0.1", "1.0"], "1.0.1")])
