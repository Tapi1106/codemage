"""Python, oblast 13: Kovárna Paměti. Měnitelnost, hluboká kopie, past výchozího argumentu, uzávěry a frozen dataclass."""
from kit import changed, code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.concepts({
        "r13_q01": ["py_mutability", "py_arguments"],
        "r13_q02": ["py_mutability", "py_aliases"],
        "r13_q03": ["py_mutability", "py_records"],
        "r13_q04": ["py_mutability", "py_dataclass"],
        "r13_q05": ["py_closures", "conditions"],
        "r13_boss": ["py_mutability", "py_dicts", "py_input"],
    })

    py.fix("r13_q01", "melter", ("Oprav: tekoucí zbroj", "Fix: leaking armour"),
        ("Tavič kuje zbroje a pláty mezi nimi přetékají: druhá zbroj má v sobě i pláty té první. Funkce vykovej má bez druhého parametru začít novou zbroj, s ním má pláty přidat do té, kterou dostala. Funkce dilna vykove z každé zakázky samostatnou zbroj a je v pořádku. Oprav vykovej.",
         "The melter forges armour and plates leak between the suits: the second suit also holds the plates of the first. Without its second parameter vykovej should start a new suit, with it the plates should be added to the suit it was given. The function dilna forges a separate suit from each order and is fine. Fix vykovej."),
        entry="dilna",
        starter=code("""
            def vykovej(platy, zbroj=[]):
                for plat in platy:
                    zbroj.append(plat)
                return zbroj


            def dilna(zakazky):
                hotove = [vykovej(platy) for platy in zakazky]
                oprava = ["stará přilba"]
                vykovej(["nýt"], oprava)
                return hotove, oprava
        """),
        solution=code("""
            def vykovej(platy, zbroj=None):
                if zbroj is None:
                    zbroj = []
                for plat in platy:
                    zbroj.append(plat)
                return zbroj


            def dilna(zakazky):
                hotove = [vykovej(platy) for platy in zakazky]
                oprava = ["stará přilba"]
                vykovej(["nýt"], oprava)
                return hotove, oprava
        """),
        tests=[show([[["hruď"], ["záda", "límec"]]], [[["hruď"], ["záda", "límec"]], ["stará přilba", "nýt"]]),
               show([[["přilba"]]], [[["přilba"]], ["stará přilba", "nýt"]]),
               hide([[[], ["štít"], []]], [[[], ["štít"], []], ["stará přilba", "nýt"]], "zakázka bez plátů"),
               hide([[]], [[], ["stará přilba", "nýt"]], "žádná zakázka")],
        hints=[("Kolikrát za běh programu vznikne seznam napsaný v hlavičce funkce?", "How many times during the run is the list written in the function header created?"),
               ("Výchozí hodnotou ať je něco neměnného, co znamená „nedostal jsem nic“. Seznam pak vytvoř uvnitř.", "Let the default be something immutable that means “I was given nothing”. Create the list inside.")],
        similar=vzor(("Deník, který si pamatuje", "A diary that remembers"), """
            def zapis(text, denik={}):
                denik[text] = len(denik) + 1
                return denik

            print(zapis("mlha"))
            print(zapis("déšť"))
            """, ("Výchozí hodnota se vytvoří jednou, při def. Druhé volání proto vypíše i mlhu. Správně je denik=None a v těle if denik is None: denik = {}.",
                  "The default value is created once, at def. That is why the second call prints mlha too. The right way is denik=None and in the body if denik is None: denik = {}.")))

    py.predict("r13_q02", "melter", ("Předpověz: výheň, která se přestěhovala", "Predict: the furnace that moved"),
        ("Tavič si myslí, že prvni a ingoty je pořád totéž. Někdy ano, jindy se jméno přestěhuje k jinému seznamu. Projdi program řádek po řádku a napiš, co vypíše.",
         "The melter believes prvni and ingoty are always the same thing. Sometimes they are, and sometimes a name moves to another list. Walk through the program line by line and write what it prints."),
        code("""
            ingoty = ["měď", "cín"]
            prvni = ingoty
            ingoty.append("zlato")
            print(len(prvni))

            ingoty = ingoty + ["stříbro"]
            print(len(prvni), len(ingoty))

            prvni += ["olovo"]
            print(prvni is ingoty, len(prvni))

            pece = [[0] * 2] * 3
            pece[0][1] = 7
            print(pece[2])
        """), "3\n3 4\nFalse 4\n[0, 7]",
        hints=[("append a += mění seznam, na který jméno ukazuje. Co udělá samotné plus?", "append and += change the list the name points to. What does a plain plus do?"),
               ("Násobení seznamu nekopíruje řádky, jen zopakuje odkaz na jeden a týž.", "Multiplying a list does not copy the rows, it only repeats a reference to one and the same row.")],
        similar=vzor(("Přejmenovaná truhla", "The renamed chest"), """
            truhla = [1, 2]
            stara = truhla
            truhla = [9]
            stara.append(3)
            print(stara, truhla)
            """, ("Přiřazení jen přelepí jmenovku truhla na jiný seznam. Původní seznam drží dál jméno stara, a proto se vypíše [1, 2, 3] [9].",
                  "The assignment only moves the label truhla to another list. The original is still held by the name stara, so it prints [1, 2, 3] [9].")))

    py.modify("r13_q03", "jeweler", ("Uprav: kameny ve variantě", "Modify: stones in the variant"),
        ("Klenotnice tvoří z hotového šperku varianty pod jiným názvem. To už funguje. Přidej funkci varianta třetí parametr vymena, slovník „starý druh: nový druh“, a vyměň podle něj druhy kamenů ve variantě. Kámen, který ve slovníku není, zůstane. Původní šperk ani slovník výměn se nesmí změnit. Šperk má klíče nazev a kameny, kámen má klíče druh a karaty.",
         "The jeweller makes variants of a finished jewel under another name. That already works. Give the function varianta a third parameter vymena, a dictionary “old kind: new kind”, and replace the kinds of stones in the variant accordingly. A stone not in the dictionary stays. Neither the original jewel nor the replacement dictionary may change. A jewel has the keys nazev and kameny, a stone has druh and karaty."),
        entry="varianta",
        starter=code("""
            def varianta(sperk, nazev):
                nova = sperk.copy()
                nova["nazev"] = nazev
                return nova
        """),
        solution=code("""
            from copy import deepcopy


            def varianta(sperk, nazev, vymena):
                nova = deepcopy(sperk)
                nova["nazev"] = nazev
                for kamen in nova["kameny"]:
                    kamen["druh"] = vymena.get(kamen["druh"], kamen["druh"])
                return nova
        """),
        tests=[show([{"nazev": "Úsvit", "kameny": [{"druh": "rubín", "karaty": 3}]}, "Soumrak", {"rubín": "safír"}],
                    {"nazev": "Soumrak", "kameny": [{"druh": "safír", "karaty": 3}]}),
               changed([{"nazev": "Úsvit", "kameny": [{"druh": "rubín", "karaty": 3}]}, "Soumrak", {"rubín": "safír"}],
                       [{"nazev": "Úsvit", "kameny": [{"druh": "rubín", "karaty": 3}]}, "Soumrak", {"rubín": "safír"}]),
               hide([{"nazev": "Prsten", "kameny": []}, "Kruh", {"opál": "jantar"}], {"nazev": "Kruh", "kameny": []}, "šperk bez kamenů"),
               hide([{"nazev": "Koruna", "kameny": [{"druh": "opál", "karaty": 1}, {"druh": "jantar", "karaty": 2}]}, "Koruna", {"opál": "jantar", "jantar": "opál"}],
                    {"nazev": "Koruna", "kameny": [{"druh": "jantar", "karaty": 1}, {"druh": "opál", "karaty": 2}]}, "výměna navzájem"),
               hide([{"nazev": "A", "kameny": [{"druh": "topaz", "karaty": 5}]}, "B", {}], {"nazev": "B", "kameny": [{"druh": "topaz", "karaty": 5}]}, "prázdná výměna")],
        hints=[("Metoda copy vytvoří nový vnější slovník. Kolik seznamů kamenů pak existuje?", "The copy method makes a new outer dictionary. How many lists of stones exist then?"),
               ("Buď zkopíruj všechny úrovně najednou (deepcopy z modulu copy), nebo postav nový seznam z nových kamenů.", "Either copy all levels at once (deepcopy from the copy module), or build a new list from new stones.")],
        similar=vzor(("Dvě mapy pokladu", "Two treasure maps"), """
            from copy import deepcopy

            mapa = {"cesta": ["most", "dub"]}
            melka = mapa.copy()
            hluboka = deepcopy(mapa)
            mapa["cesta"].append("jeskyně")
            print(melka["cesta"], hluboka["cesta"])
            """, ("Mělká kopie sdílí vnitřní seznam, a tak jeskyni vidí také. deepcopy zkopírovala všechny úrovně a zůstala při svém.",
                  "The shallow copy shares the inner list, so it sees jeskyně too. deepcopy copied every level and kept its own.")))

    py.write("r13_q04", "jeweler", ("Napiš: meč, který se nemění", "Write: the sword that never changes"),
        ("Klenotnice vede historii mečů a nikdo v ní nesmí nic přepsat. Napiš neměnnou datovou třídu Mec s údaji cepel a ostrost (výchozí 10). Metoda nabrus(o) vrátí nový meč s ostrostí vyšší o daný počet, nejvýš 100. Metoda prekovej(cepel) vrátí nový meč s jinou čepelí a ostrostí zase 10. Funkce historie(cepel, kroky) začne novým mečem a po každém kroku [\"nabrus\", číslo] nebo [\"prekovej\", čepel] přidá další verzi. Vrať seznam všech verzí od první jako dvojice (čepel, ostrost).",
         "The jeweller keeps the history of swords and nobody may rewrite it. Write an immutable data class Mec with the fields cepel (blade) and ostrost (sharpness, 10 by default). The method nabrus(o) returns a new sword sharper by the given amount, at most 100. The method prekovej(cepel) returns a new sword with another blade and sharpness 10 again. The function historie(cepel, kroky) starts with a new sword and adds another version after each step [\"nabrus\", number] or [\"prekovej\", blade]. Return the list of all versions from the first as pairs (blade, sharpness)."),
        entry="historie",
        starter=code("""
            def historie(cepel, kroky):
                pass
        """),
        solution=code("""
            from dataclasses import dataclass, replace


            @dataclass(frozen=True)
            class Mec:
                cepel: str
                ostrost: int = 10

                def nabrus(self, o):
                    return replace(self, ostrost=min(100, self.ostrost + o))

                def prekovej(self, cepel):
                    return Mec(cepel)


            def historie(cepel, kroky):
                verze = [Mec(cepel)]
                for druh, hodnota in kroky:
                    posledni = verze[-1]
                    if druh == "nabrus":
                        verze.append(posledni.nabrus(hodnota))
                    else:
                        verze.append(posledni.prekovej(hodnota))
                return [(mec.cepel, mec.ostrost) for mec in verze]
        """),
        tests=[show(["ocel", [["nabrus", 25], ["nabrus", 5]]], [["ocel", 10], ["ocel", 35], ["ocel", 40]]),
               show(["bronz", [["nabrus", 7], ["prekovej", "mithril"]]], [["bronz", 10], ["bronz", 17], ["mithril", 10]]),
               hide(["ocel", []], [["ocel", 10]], "žádný krok"),
               hide(["ocel", [["nabrus", 95], ["nabrus", 1]]], [["ocel", 10], ["ocel", 100], ["ocel", 100]], "strop ostrosti"),
               hide(["kost", [["prekovej", "kost"], ["nabrus", 0]]], [["kost", 10], ["kost", 10], ["kost", 10]], "krok beze změny")],
        uses=[rule(r"frozen\s*=\s*True", "Třídu Mec zmraz.", "Freeze the class Mec.")],
        hints=[("Do zmrazeného meče nezapíšeš. Každá změna je nový meč, který si z původního vezme zbytek údajů.", "You cannot write into a frozen sword. Every change is a new sword that takes the remaining data from the old one."),
               ("replace z modulu dataclasses vyrobí kopii s několika změněnými údaji. Další krok vždy navazuje na poslední verzi.", "replace from the dataclasses module makes a copy with a few fields changed. Each step continues from the latest version.")],
        similar=vzor(("Pečeť na listině", "The seal on a charter"), """
            from dataclasses import dataclass, replace

            @dataclass(frozen=True)
            class Pecet:
                barva: str
                rok: int

            stara = Pecet("rudá", 812)
            nova = replace(stara, rok=813)
            print(stara, nova)
            """, ("Řádek stara.rok = 813 by skončil chybou FrozenInstanceError. replace nechá starou pečeť být a vytvoří novou. Zmrazený objekt smí být i klíčem slovníku.",
                  "The line stara.rok = 813 would end with a FrozenInstanceError. replace leaves the old seal alone and creates a new one. A frozen object may also be a dictionary key.")))

    py.write("r13_q05", "assayer", ("Napiš: truhla na ingoty", "Write: the ingot chest"),
        ("Zkoušeč chce truhly, do kterých se smí jen přes jednu funkci. Napiš nova_truhla(nosnost), která vrátí funkci vloz(vaha). Ta ingot uloží a vrátí zbývající nosnost. Když se nevejde, nic neuloží a vrátí None. Každá truhla si pamatuje jen svůj obsah. Potom napiš zkouska(nosnosti, pokyny): pro každou nosnost vytvoř truhlu, vykonej pokyny [číslo truhly od nuly, váha] a vrať seznam odpovědí. Stav truhly si zapamatuje uzávěr, třídu nepotřebuješ.",
         "The assayer wants chests that can be reached through one function only. Write nova_truhla(nosnost) returning a function vloz(vaha). It stores an ingot and returns the remaining capacity. If the ingot does not fit, it stores nothing and returns None. Each chest remembers only its own contents. Then write zkouska(nosnosti, pokyny): create a chest for each capacity, carry out the instructions [chest number from zero, weight] and return the list of answers. A closure remembers the chest's state, you need no class."),
        entry="zkouska",
        starter=code("""
            def nova_truhla(nosnost):
                pass


            def zkouska(nosnosti, pokyny):
                pass
        """),
        solution=code("""
            def nova_truhla(nosnost):
                zbyva = nosnost

                def vloz(vaha):
                    nonlocal zbyva
                    if vaha > zbyva:
                        return None
                    zbyva -= vaha
                    return zbyva

                return vloz


            def zkouska(nosnosti, pokyny):
                truhly = [nova_truhla(nosnost) for nosnost in nosnosti]
                return [truhly[cislo](vaha) for cislo, vaha in pokyny]
        """),
        tests=[show([[10], [[0, 4], [0, 7], [0, 6]]], [6, None, 0]), show([[10, 5], [[0, 3], [1, 3], [0, 3]]], [7, 2, 4]),
               hide([[5], [[0, 5], [0, 1], [0, 0]]], [0, None, 0], "plná truhla"), hide([[3], []], [], "žádný pokyn"),
               hide([[0, 9], [[1, 9], [0, 1], [1, 1]]], [0, None, None], "nulová nosnost")],
        avoid=[rule(r"\bclass\b", "Tentokrát bez třídy, stav si zapamatuje uzávěr.", "No class this time, the closure remembers the state."),
               rule(r"\bglobal\b", "Společná proměnná by truhly spojila.", "A shared variable would join the chests.")],
        hints=[("Proměnná vnější funkce žije dál, dokud žije vnitřní funkce. Každé volání nova_truhla má svoji.", "A variable of the outer function lives on as long as the inner function does. Each call of nova_truhla has its own."),
               ("Přiřazení uvnitř vloz by založilo novou místní proměnnou. Kterým slovem řekneš, že myslíš tu vnější?", "An assignment inside vloz would create a new local variable. Which word says you mean the outer one?")],
        similar=vzor(("Počítadlo úderů", "The strike counter"), """
            def nove_pocitadlo():
                uderu = 0

                def uder():
                    nonlocal uderu
                    uderu += 1
                    return uderu

                return uder

            kladivo = nove_pocitadlo()
            palice = nove_pocitadlo()
            print(kladivo(), kladivo(), palice())
            """, ("Vypíše 1 2 1. Funkce uder si nese proměnnou uderu s sebou, i když nove_pocitadlo už skončilo. nonlocal dovolí ji přepsat.",
                  "It prints 1 2 1. The function uder carries the variable uderu along even though nove_pocitadlo has finished. nonlocal lets it be reassigned.")))

    py.program("r13_boss", "memsmith", ("Zkouška: dílna a pokladnice", "Trial: workshop and treasury"),
        ("Brok ti svěří dílnu a pokladnici. Příkazy čti do konce vstupu:\n„kovej id síla“ vytvoří artefakt v dílně, stejné id nahradí starý artefakt, ať leží kdekoli.\n„predej id“ ho přesune z dílny do pokladnice.\n„vylepsi id o“ mu zvýší sílu na kterémkoli místě.\n„tav id“ ho zničí.\n„zaloha“ si zapamatuje celý stav a „obnov“ se k poslední záloze vrátí, klidně opakovaně.\nPříkaz, který nejde provést (artefakt tam není, záloha neexistuje), nic nezmění a vypíše „Nelze: “ a celý řádek. Na konci vypiš „Dílna: X“, „Pokladnice: Y“ a „Síla pokladnice: S“, každé na vlastní řádek. X a Y jsou počty artefaktů. Slova příkazů i čísla jsou vždy správně zapsaná. Návrh dat je na tobě.",
         "Brok entrusts you with the workshop and the treasury. Read commands until the end of the input:\n“kovej id strength” creates an artefact in the workshop, the same id replaces the old artefact wherever it lies.\n“predej id” moves it from the workshop to the treasury.\n“vylepsi id by” raises its strength in either place.\n“tav id” destroys it.\n“zaloha” remembers the whole state and “obnov” returns to the last backup, repeatedly if needed.\nA command that cannot be carried out (the artefact is not there, no backup exists) changes nothing and prints “Nelze: ” and the whole line. At the end print “Dílna: X”, “Pokladnice: Y” and “Síla pokladnice: S”, each on its own line. X and Y are artefact counts. Command words and numbers are always well formed. The data design is up to you."),
        starter=code("""
            def main():
                pass


            if __name__ == "__main__":
                main()
        """),
        solution=code("""
            from copy import deepcopy


            class Kovarna:
                def __init__(self):
                    self.stav = {"dilna": {}, "pokladnice": {}}
                    self.kopie = None

                def misto(self, znacka):
                    for obsah in self.stav.values():
                        if znacka in obsah:
                            return obsah
                    raise KeyError(znacka)

                def kovej(self, znacka, sila):
                    for obsah in self.stav.values():
                        obsah.pop(znacka, None)
                    self.stav["dilna"][znacka] = {"sila": int(sila)}

                def predej(self, znacka):
                    self.stav["pokladnice"][znacka] = self.stav["dilna"].pop(znacka)

                def vylepsi(self, znacka, o):
                    self.misto(znacka)[znacka]["sila"] += int(o)

                def tav(self, znacka):
                    del self.misto(znacka)[znacka]

                def zaloha(self):
                    self.kopie = deepcopy(self.stav)

                def obnov(self):
                    if self.kopie is None:
                        raise KeyError("záloha")
                    self.stav = deepcopy(self.kopie)

                def prehled(self):
                    pokladnice = self.stav["pokladnice"]
                    print(f"Dílna: {len(self.stav['dilna'])}")
                    print(f"Pokladnice: {len(pokladnice)}")
                    print(f"Síla pokladnice: {sum(a['sila'] for a in pokladnice.values())}")


            def main():
                kovarna = Kovarna()
                prikazy = {"kovej": kovarna.kovej, "predej": kovarna.predej, "vylepsi": kovarna.vylepsi,
                           "tav": kovarna.tav, "zaloha": kovarna.zaloha, "obnov": kovarna.obnov}
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        break
                    jmeno, *udaje = radek.split()
                    try:
                        prikazy[jmeno](*udaje)
                    except KeyError:
                        print("Nelze:", radek)
                kovarna.prehled()


            if __name__ == "__main__":
                main()
        """),
        tests=[io("kovej mec 5\nkovej stit 3\npredej mec\nvylepsi mec 2\n", "Dílna: 1\nPokladnice: 1\nSíla pokladnice: 7\n"),
               io("kovej mec 5\npredej mec\nzaloha\nvylepsi mec 10\ntav mec\ntav mec\nobnov\n", "Nelze: tav mec\nDílna: 0\nPokladnice: 1\nSíla pokladnice: 5\n"),
               io("", "Dílna: 0\nPokladnice: 0\nSíla pokladnice: 0\n", False),
               io("obnov\npredej mec\nvylepsi mec 1\n", "Nelze: obnov\nNelze: predej mec\nNelze: vylepsi mec 1\nDílna: 0\nPokladnice: 0\nSíla pokladnice: 0\n", False),
               io("kovej kruh 4\npredej kruh\nzaloha\nvylepsi kruh 6\nobnov\nvylepsi kruh 1\nobnov\n", "Dílna: 0\nPokladnice: 1\nSíla pokladnice: 4\n", False),
               io("kovej a 9\npredej a\nkovej a 2\npredej b\n", "Nelze: predej b\nDílna: 1\nPokladnice: 0\nSíla pokladnice: 0\n", False),
               io("kovej a 1\nzaloha\nkovej b 2\npredej a\npredej b\nzaloha\ntav a\nobnov\npredej a\n", "Nelze: predej a\nDílna: 0\nPokladnice: 2\nSíla pokladnice: 3\n", False)],
        max_steps=40000,
        hints=[("Záloha musí přežít každou pozdější změnu síly, i takovou, která přijde až po obnovení.", "The backup must survive every later change of strength, even one that comes after restoring."),
               ("Postup: 1. Stav jsou dva slovníky id: síla, dílna a pokladnice. 2. Každý příkaz je jedna metoda nebo funkce a jediná pomocná zjistí, ve kterém slovníku artefakt leží. 3. predej vyjme artefakt přes pop(id) a vloží jinam, tav ho smaže přes del, kovej ho nejdřív odstraní z obou míst: pop(id, None) neskončí chybou, když tam není. 4. zaloha i obnov ukládají deepcopy celého stavu, kopie je potřeba oběma směry. 5. Hlavní cyklus rozdělí řádek, neproveditelný příkaz vypíše a na konci sečte values() pokladnice.", "Steps: 1. The state is two dictionaries id: strength, the workshop and the treasury. 2. Each command is one method or function and a single helper finds which dictionary holds the artefact. 3. predej takes the artefact out with pop(id) and puts it elsewhere, tav deletes it with del, kovej first removes it from both places: pop(id, None) raises no error when it is missing. 4. Both zaloha and obnov store a deepcopy of the whole state, the copy is needed in both directions. 5. The main loop splits the line, prints a command that cannot be done and at the end adds up values() of the treasury.")],
        similar=vzor(("Krok zpět v písku", "One step back in the sand"), """
            from copy import deepcopy

            pole = [["."] * 3 for _ in range(2)]
            zaloha = deepcopy(pole)
            pole[0][1] = "#"
            print("".join(pole[0]), "".join(zaloha[0]))
            pole = deepcopy(zaloha)
            print("".join(pole[0]))
            """, ("Kdyby návrat znamenal jen pole = zaloha, další tah do pole by zálohu zničil.",
                  "If going back meant only pole = zaloha, the next move in pole would destroy the backup.")))

    # ---- polní úlohy
    py.field(13, ("Připrav tabulku nul. Do řádku r a sloupce s zapiš jedničku a tabulku vrať. Ostatní řádky mají zůstat nulové.", "Prepare a table of zeros. Write a one into row r and column s and return the table. The other rows must stay zero."),
        "tabulka", code("""
            def tabulka(radku, sloupcu, r, s):
                pole = [[0] * sloupcu] * radku
                pole[r][s] = 1
                return pole
        """), code("""
            def tabulka(radku, sloupcu, r, s):
                pole = [[0] * sloupcu for _ in range(radku)]
                pole[r][s] = 1
                return pole
        """), [show([2, 2, 0, 1], [[0, 1], [0, 0]]), show([1, 3, 0, 0], [[1, 0, 0]]), hide([3, 1, 2, 0], [[0], [0], [1]])])
    py.field(13, ("Odstraň ze seznamu všechny nuly a vrať ho. Pořadí ostatních čísel zachovej.", "Remove all zeros from the list and return it. Keep the order of the other numbers."),
        "bez_nul", code("""
            def bez_nul(cisla):
                for cislo in cisla:
                    if cislo == 0:
                        cisla.remove(cislo)
                return cisla
        """), code("""
            def bez_nul(cisla):
                return [cislo for cislo in cisla if cislo != 0]
        """), [show([[0, 0, 3]], [3]), show([[1, 2]], [1, 2]), hide([[0, 0, 0, 0]], []), hide([[]], []), hide([[5, 0, 0, 6, 0]], [5, 6])])
    py.field(13, ("Vrať dvojici: původní seznam beze změny a jeho seřazenou kopii.", "Return a pair: the original list unchanged and its sorted copy."),
        "puvodni_a_serazeny", code("""
            def puvodni_a_serazeny(cisla):
                serazeny = cisla
                serazeny.sort()
                return cisla, serazeny
        """), code("""
            def puvodni_a_serazeny(cisla):
                return cisla, sorted(cisla)
        """), [show([[3, 1, 2]], [[3, 1, 2], [1, 2, 3]]), show([[1]], [[1], [1]]), hide([[]], [[], []]), hide([[2, 1]], [[2, 1], [1, 2]])])
    py.field(13, ("Vrať výsledky násobení čísla x každým násobkem. Funkce se nejdřív vyrobí a zavolají až potom.", "Return the results of multiplying x by each multiplier. The functions are created first and called only later."),
        "nasobky", code("""
            def nasobky(x, seznam):
                funkce = []
                for nasobek in seznam:
                    funkce.append(lambda cislo: cislo * nasobek)
                return [f(x) for f in funkce]
        """), code("""
            def nasobky(x, seznam):
                funkce = []
                for nasobek in seznam:
                    funkce.append(lambda cislo, nasobek=nasobek: cislo * nasobek)
                return [f(x) for f in funkce]
        """), [show([5, [1, 2, 3]], [5, 10, 15]), show([2, [4]], [8]), hide([3, []], []), hide([1, [0, 7]], [0, 7])])
    py.field(13, ("Počítadlo má při každém zavolání vrátit o jedna víc, začíná jedničkou. Vrať seznam jeho odpovědí na n volání.", "The counter should return one more with every call, starting at one. Return the list of its answers to n calls."),
        "volani", code("""
            def volani(n):
                kolik = 0

                def dalsi():
                    kolik = 0
                    kolik += 1
                    return kolik

                return [dalsi() for _ in range(n)]
        """), code("""
            def volani(n):
                kolik = 0

                def dalsi():
                    nonlocal kolik
                    kolik += 1
                    return kolik

                return [dalsi() for _ in range(n)]
        """), [show([3], [1, 2, 3]), show([1], [1]), hide([0], []), hide([5], [1, 2, 3, 4, 5])])
    py.field(13, ("Zahoď ze slovníku položky s nulovým počtem a slovník vrať.", "Drop the entries with a zero count from the dictionary and return it."),
        "uklid", code("""
            def uklid(zasoby):
                for nazev in zasoby:
                    if zasoby[nazev] == 0:
                        del zasoby[nazev]
                return zasoby
        """), code("""
            def uklid(zasoby):
                for nazev in list(zasoby):
                    if zasoby[nazev] == 0:
                        del zasoby[nazev]
                return zasoby
        """), [show([{"sul": 0, "med": 2, "len": 0}], {"med": 2}), show([{"sul": 1}], {"sul": 1}), hide([{}], {}), hide([{"a": 0, "b": 0}], {})])
    py.field(13, ("Přidej prvek na konec kopie seznamu. Vrať dvojici původní seznam a kopie, původní se nesmí změnit.", "Append an item to a copy of the list. Return the pair original list and copy; the original must not change."),
        "s_prvkem", code("""
            def s_prvkem(seznam, prvek):
                kopie = seznam
                kopie += [prvek]
                return seznam, kopie
        """), code("""
            def s_prvkem(seznam, prvek):
                kopie = seznam + [prvek]
                return seznam, kopie
        """), [show([[1, 2], 3], [[1, 2], [1, 2, 3]]), show([[], 5], [[], [5]]), hide([["a"], "a"], [["a"], ["a", "a"]])])
    py.field(13, ("Spočítej, kolik různých skupin jmen přišlo. Na pořadí jmen ve skupině nezáleží.", "Count how many distinct groups of names arrived. The order of names within a group does not matter."),
        "ruzne_skupiny", code("""
            def ruzne_skupiny(skupiny):
                videne = set()
                for skupina in skupiny:
                    videne.add(tuple(skupina))
                return len(videne)
        """), code("""
            def ruzne_skupiny(skupiny):
                videne = set()
                for skupina in skupiny:
                    videne.add(tuple(sorted(skupina)))
                return len(videne)
        """), [show([[["Eva", "Ota"], ["Ota", "Eva"]]], 1), show([[["Eva"], ["Jan"]]], 2), hide([[]], 0), hide([[[], [], ["A"]]], 2)])
    py.field(13, ("Vrať tři největší čísla od největšího. Když jich je míň, vrať všechna.", "Return the three largest numbers, largest first. If there are fewer, return them all."),
        "tri_nejvetsi", code("""
            def tri_nejvetsi(cisla):
                poradi = cisla.sort(reverse=True)
                return poradi[:3]
        """), code("""
            def tri_nejvetsi(cisla):
                return sorted(cisla, reverse=True)[:3]
        """), [show([[4, 9, 1, 7]], [9, 7, 4]), show([[2, 5]], [5, 2]), hide([[]], []), hide([[3, 3, 3, 3]], [3, 3, 3])])
    py.field(13, ("Zdvojnásob čísla přímo v předaném seznamu, nic nevracej.", "Double the numbers directly in the list you were given, return nothing."),
        "zdvoj", code("""
            def zdvoj(cisla):
                for cislo in cisla:
                    cislo *= 2
        """), code("""
            def zdvoj(cisla):
                for i, cislo in enumerate(cisla):
                    cisla[i] = cislo * 2
        """), [changed([[1, 2, 3]], [[2, 4, 6]]), changed([[-4]], [[-8]]), changed([[]], [[]], False), changed([[0, 5]], [[0, 10]], False)])
