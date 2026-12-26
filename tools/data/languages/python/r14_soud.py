"""Python, oblast 14: Soud Výjimek. Bezpečný úklid přes with, vlastní kontext a ověření cizího vstupu."""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.concepts({
        "r14_q01": ["py_validation", "exceptions"],
        "r14_q02": ["py_validation", "py_own_errors"],
        "r14_q03": ["py_validation", "string"],
        "r14_q04": ["py_cleanup", "py_classes"],
        "r14_q05": ["py_cleanup", "py_mutability"],
        "r14_boss": ["py_validation", "py_own_errors", "py_input"],
    })

    py.fix("r14_q01", "recorder", ("Oprav: zapisovatel, který omdlí", "Fix: the fainting recorder"),
        ("Zapisovatel sčítá částky ze zápisů. Při prvním nečitelném řádku omdlí a zbytek knihy už nikdo nespočítá. Funkce má vrátit dvojici: součet všech čitelných částek a počet nečitelných řádků. Oprav ji.",
         "The recorder adds up the amounts in the records. At the first unreadable line he faints and nobody counts the rest of the book. The function should return a pair: the sum of all readable amounts and the number of unreadable lines. Fix it."),
        entry="secti",
        starter=code("""
            def secti(radky):
                celkem = 0
                spatne = 0
                try:
                    for radek in radky:
                        celkem += int(radek)
                except ValueError:
                    spatne += 1
                return celkem, spatne
        """),
        solution=code("""
            def secti(radky):
                celkem = 0
                spatne = 0
                for radek in radky:
                    try:
                        celkem += int(radek)
                    except ValueError:
                        spatne += 1
                return celkem, spatne
        """),
        tests=[show([["12", "abc", "30"]], [42, 1]), show([["5", "6"]], [11, 0]),
               hide([["", "x", "4x", "1"]], [1, 3], "víc chyb"), hide([[]], [0, 0], "prázdná kniha"),
               hide([["-3", "1.5", "3"]], [0, 1], "desetinné číslo")],
        hints=[("Kolikrát může except zasáhnout, když je celý cyklus uvnitř jednoho try?", "How many times can except step in when the whole loop sits inside one try?"),
               ("Do try patří jen to, co smí selhat a po čem chceš pokračovat dalším řádkem.", "Only the thing that may fail, after which you want to go on with the next line, belongs in try.")],
        similar=vzor(("Rozbité vázy", "Broken vases"), """
            def cely_naklad(kusy):
                celych = 0
                for kus in kusy:
                    try:
                        if kus == "střep":
                            raise ValueError("rozbité")
                        celych += 1
                    except ValueError:
                        print("odkládám střep")
                return celych

            print(cely_naklad(["váza", "střep", "váza"]))
            """, ("try je uvnitř cyklu. Chyba jednoho kusu ukončí jen jeho průchod a cyklus jde dál, proto vyjdou dvě celé vázy.",
                  "try is inside the loop. An error with one piece ends only its own pass and the loop goes on, so two whole vases are counted.")))

    py.write("r14_q02", "advocate", ("Napiš: vlastní námitka", "Write: your own objection"),
        ("Advokát chce, aby podatelna u každé špatné žaloby řekla, co a proč nesedí. Napiš výjimku NeplatnaZaloba (potomek ValueError), která si pamatuje pole a duvod. Funkce over(zaloba) ji vyvolá při první chybě v tomto pořadí:\n1. Klíč zalobce, potom klíč zalovany chybí, nebo je v něm jen prázdno: duvod „chybí“.\n2. Žalobce a žalovaný jsou stejní: pole „zalovany“, duvod „žaluje sám sebe“.\n3. castka chybí nebo není celé číslo: duvod „není číslo“.\n4. castka je menší než 1: duvod „není kladná“.\nFunkce podatelna(zaloby) vrátí slovník s klíči prijate (počet) a odmitnute (trojice: pořadí žaloby od 1, pole, důvod).",
         "The advocate wants the filing office to say what is wrong with each bad claim and why. Write the exception NeplatnaZaloba (derived from ValueError) that remembers pole (the field) and duvod (the reason). The function over(zaloba) raises it at the first error in this order:\n1. The key zalobce, then the key zalovany is missing or blank: duvod “chybí”.\n2. The claimant and the defendant are the same: pole “zalovany”, duvod “žaluje sám sebe”.\n3. castka is missing or not a whole number: duvod “není číslo”.\n4. castka is less than 1: duvod “není kladná”.\nThe function podatelna(zaloby) returns a dictionary with the keys prijate (a count) and odmitnute (triples: the claim's position from 1, field, reason)."),
        entry="podatelna",
        starter=code("""
            def podatelna(zaloby):
                pass
        """),
        solution=code("""
            class NeplatnaZaloba(ValueError):
                def __init__(self, pole, duvod):
                    super().__init__(f"{pole}: {duvod}")
                    self.pole = pole
                    self.duvod = duvod


            def over(zaloba):
                for pole in ("zalobce", "zalovany"):
                    if not zaloba.get(pole, "").strip():
                        raise NeplatnaZaloba(pole, "chybí")
                if zaloba["zalobce"] == zaloba["zalovany"]:
                    raise NeplatnaZaloba("zalovany", "žaluje sám sebe")
                castka = zaloba.get("castka")
                if not isinstance(castka, int):
                    raise NeplatnaZaloba("castka", "není číslo")
                if castka < 1:
                    raise NeplatnaZaloba("castka", "není kladná")


            def podatelna(zaloby):
                prijate = 0
                odmitnute = []
                for poradi, zaloba in enumerate(zaloby, 1):
                    try:
                        over(zaloba)
                    except NeplatnaZaloba as chyba:
                        odmitnute.append((poradi, chyba.pole, chyba.duvod))
                    else:
                        prijate += 1
                return {"prijate": prijate, "odmitnute": odmitnute}
        """),
        tests=[show([[{"zalobce": "Eva", "zalovany": "Ota", "castka": 5}, {"zalobce": "Eva", "zalovany": "", "castka": 5}]], {"prijate": 1, "odmitnute": [[2, "zalovany", "chybí"]]}),
               show([[{"zalobce": "Jan", "zalovany": "Jan", "castka": 0}, {"zalobce": "Jan", "zalovany": "Iva", "castka": "pět"}]],
                    {"prijate": 0, "odmitnute": [[1, "zalovany", "žaluje sám sebe"], [2, "castka", "není číslo"]]}),
               hide([[]], {"prijate": 0, "odmitnute": []}, "žádná žaloba"),
               hide([[{}, {"zalobce": "  ", "zalovany": "Bo", "castka": 3}]], {"prijate": 0, "odmitnute": [[1, "zalobce", "chybí"], [2, "zalobce", "chybí"]]}, "prázdné údaje"),
               hide([[{"zalobce": "A", "zalovany": "B", "castka": 0}, {"zalobce": "A", "zalovany": "B"}, {"zalobce": "A", "zalovany": "B", "castka": 1}]],
                    {"prijate": 1, "odmitnute": [[1, "castka", "není kladná"], [2, "castka", "není číslo"]]}, "hranice částky")],
        uses=[rule(r"class\s+NeplatnaZaloba\s*\(", "Napiš vlastní druh výjimky NeplatnaZaloba.", "Write your own exception type NeplatnaZaloba."),
              rule(r"\braise\b", "Chybu ohlas přes raise.", "Report the error with raise.")],
        hints=[("Kontrola jen vyvolá výjimku. Kdo ji zachytí, si z ní vezme obě hodnoty.", "The check only raises. Whoever catches the exception takes both values from it."),
               ("V __init__ výjimky předej zprávu předkovi přes super() a ulož si pole a duvod do self. Chybějící klíč přečti metodou get a celé číslo poznáš přes isinstance(castka, int).", "In the exception's __init__ pass a message to the parent through super() and store pole and duvod in self. Read a possibly missing key with get and recognise a whole number with isinstance(castka, int).")],
        similar=vzor(("Strážný u mostu", "The bridge guard"), """
            class ZakazVstupu(Exception):
                def __init__(self, kdo, vek):
                    super().__init__(f"{kdo} nesmí na most")
                    self.chybi_let = 15 - vek

            try:
                raise ZakazVstupu("Tom", 12)
            except ZakazVstupu as zakaz:
                print(zakaz, zakaz.chybi_let)
            """, ("Vypíše „Tom nesmí na most 3“. Výjimka je obyčejný objekt, takže může nést údaje, se kterými program dál pracuje.",
                  "It prints “Tom nesmí na most 3”. An exception is an ordinary object, so it can carry data the program goes on to use.")))

    py.modify("r14_q03", "recorder", ("Uprav: zápis, nebo nic", "Modify: a value, or nothing"),
        ("Neplatný zápis není katastrofa, jen „žádné číslo“. Uprav precti, aby místo pádu vrátila None. Pozor, int je moc hodný: přijme i \" 7 \", \"+7\" nebo \"1_000\". Soudní zápis je platný, jen když má nejvýš jedno minus na začátku a za ním 1 až 6 číslic 0 až 9, nic víc. Funkce zapisy je hotová.",
         "An invalid record is no disaster, just “no number”. Change precti to return None instead of crashing. Beware, int is too kind: it also accepts \" 7 \", \"+7\" or \"1_000\". A court record is valid only with at most one minus at the start followed by 1 to 6 digits 0 to 9, nothing else. The function zapisy is done."),
        entry="zapisy",
        starter=code("""
            def precti(text):
                return int(text)


            def zapisy(texty):
                return [precti(text) for text in texty]
        """),
        solution=code("""
            import re


            def precti(text):
                if re.fullmatch(r"-?[0-9]{1,6}", text):
                    return int(text)
                return None


            def zapisy(texty):
                return [precti(text) for text in texty]
        """),
        tests=[show([["42", "-7", "4x"]], [42, -7, None]), show([["1_000", "+5", " 7 "]], [None, None, None]),
               hide([["", "-", "--5", "5-"]], [None, None, None, None], "samotné minus"), hide([["999999", "1000000", "-999999"]], [999999, None, -999999], "délka čísla"),
               hide([["007", "0", "-0"]], [7, 0, 0], "nuly"), hide([["3.0", "1e3", "٣"]], [None, None, None], "jiné zápisy čísel"), hide([[]], [], "žádný zápis")],
        hints=[("Nejdřív rozhodni, jestli má text povolený tvar, a teprve pak převáděj.", "First decide whether the text has an allowed shape, only then convert."),
               ("re.fullmatch zkouší celý text. Vzor má dvě části: nepovinné minus (otazník za znakem znamená „nejvýš jednou“) a skupinu [0-9] s počtem opakování ve složených závorkách.", "re.fullmatch tries the whole text. The pattern has two parts: an optional minus (a question mark after a character means “at most once”) and the group [0-9] with a repeat count in braces.")],
        similar=vzor(("Značka vozu", "The cart plate"), """
            import re

            for znacka in ["AB-12", "A-12", "AB-123"]:
                print(znacka, bool(re.fullmatch(r"[A-Z]{2}-[0-9]{2,3}", znacka)))
            """, ("[A-Z]{2} jsou přesně dvě velká písmena, [0-9]{2,3} dvě až tři číslice. Otazník za znakem by znamenal „nejvýš jednou“. fullmatch musí sedět od začátku do konce, jinak vrátí None.",
                  "[A-Z]{2} is exactly two capital letters, [0-9]{2,3} two to three digits. A question mark after a character would mean “at most once”. fullmatch must fit from start to end, otherwise it returns None.")))

    py.fix("r14_q04", "bailiff", ("Oprav: spisy, které zůstaly otevřené", "Fix: files left open"),
        ("Soudní sluha otevírá spisy, čte stranu a zase je zavírá. Když ale strana neexistuje, zavření se přeskočí a spis zůstane otevřený navždy. Oprav program tak, aby se každý spis zavřel, a to dřív, než se do deníku zapíše „chyba“. Metody __enter__ a __exit__ už třída má, jen je nikdo nepoužívá.",
         "The bailiff opens files, reads a page and closes them again. But when the page does not exist, closing is skipped and the file stays open forever. Fix the program so that every file is closed, and closed before “chyba” is written into the log. The class already has the methods __enter__ and __exit__, only nobody uses them."),
        entry="prohlidka",
        starter=code("""
            class Spis:
                def __init__(self, nazev, stran, denik):
                    self.nazev = nazev
                    self.stran = stran
                    self.denik = denik

                def __enter__(self):
                    self.denik.append(f"otevřen {self.nazev}")
                    return self

                def __exit__(self, druh, chyba, stopa):
                    self.denik.append(f"zavřen {self.nazev}")

                def precti(self, strana):
                    if not 1 <= strana <= self.stran:
                        raise ValueError("taková strana není")
                    return f"strana {strana}"


            def prohlidka(pozadavky):
                denik = []
                for nazev, stran, strana in pozadavky:
                    try:
                        spis = Spis(nazev, stran, denik)
                        spis.__enter__()
                        denik.append(spis.precti(strana))
                        spis.__exit__(None, None, None)
                    except ValueError:
                        denik.append("chyba")
                return denik
        """),
        solution=code("""
            class Spis:
                def __init__(self, nazev, stran, denik):
                    self.nazev = nazev
                    self.stran = stran
                    self.denik = denik

                def __enter__(self):
                    self.denik.append(f"otevřen {self.nazev}")
                    return self

                def __exit__(self, druh, chyba, stopa):
                    self.denik.append(f"zavřen {self.nazev}")

                def precti(self, strana):
                    if not 1 <= strana <= self.stran:
                        raise ValueError("taková strana není")
                    return f"strana {strana}"


            def prohlidka(pozadavky):
                denik = []
                for nazev, stran, strana in pozadavky:
                    try:
                        with Spis(nazev, stran, denik) as spis:
                            denik.append(spis.precti(strana))
                    except ValueError:
                        denik.append("chyba")
                return denik
        """),
        tests=[show([[["Mlýn", 3, 2]]], ["otevřen Mlýn", "strana 2", "zavřen Mlýn"]),
               show([[["Mlýn", 3, 9], ["Most", 1, 1]]], ["otevřen Mlýn", "zavřen Mlýn", "chyba", "otevřen Most", "strana 1", "zavřen Most"]),
               hide([[]], [], "žádný spis"), hide([[["Brod", 0, 1], ["Brod", 2, 0]]], ["otevřen Brod", "zavřen Brod", "chyba"] * 2, "samé chyby")],
        uses=[rule(r"\bwith\b", "Spis otevírej příkazem with.", "Open the file with a with statement.")],
        avoid=[rule(r"\.__(?:enter|exit)__\s*\(", "__enter__ a __exit__ zavolá with za tebe.", "with calls __enter__ and __exit__ for you.")],
        hints=[("Který příkaz spustí úklid, ať blok skončí jakkoli?", "Which statement runs the clean-up however the block ends?"),
               ("with patří dovnitř try. Blok se opustí, spis se zavře a teprve potom chybu zachytí except.", "with belongs inside try. The block is left, the file closes, and only then except catches the error.")],
        similar=vzor(("Dveře do sklepa", "The cellar door"), """
            class Dvere:
                def __enter__(self):
                    print("odemykám")
                    return self

                def __exit__(self, druh, chyba, stopa):
                    print("zamykám")

            try:
                with Dvere():
                    raise ValueError("netopýr")
            except ValueError as chyba:
                print("utíkám:", chyba)
            """, ("with zavolá na začátku __enter__ a na konci __exit__, i když v bloku nastane chyba. __exit__ nic nevrátila, a tak výjimka letí dál k except.",
                  "with calls __enter__ at the start and __exit__ at the end, even when an error happens in the block. __exit__ returned nothing, so the exception flies on to except.")))

    py.write("r14_q05", "bailiff", ("Napiš: archiv, který drží slib", "Write: the archive that keeps its promise"),
        ("Archiv slibuje: dávka změn se provede celá, nebo vůbec. Napiš vlastní kontext, třídu Transakce(archiv) s metodami __enter__ a __exit__. Když blok with skončí v pořádku, změny zůstanou. Když v něm nastane výjimka, vrátí archiv do stavu před blokem a výjimku pustí dál. Funkce zpracuj(archiv, davky) provede dávky po řadě. Dávka je seznam změn [spis, o kolik listů]. Spis, který v archivu není, má 0 listů. Když by počet listů klesl pod nulu, vyvolej ValueError. Vrať dvojici: archiv na konci a seznam True/False, zda dávka prošla.",
         "The archive promises: a batch of changes happens whole or not at all. Write your own context, a class Transakce(archiv) with the methods __enter__ and __exit__. When the with block ends well, the changes stay. When an exception happens inside, it returns the archive to the state before the block and lets the exception through. The function zpracuj(archiv, davky) carries out the batches in order. A batch is a list of changes [file, by how many sheets]. A file not in the archive has 0 sheets. If the number of sheets would drop below zero, raise ValueError. Return a pair: the final archive and a list of True/False saying whether each batch went through."),
        entry="zpracuj",
        starter=code("""
            def zpracuj(archiv, davky):
                pass
        """),
        solution=code("""
            class Transakce:
                def __init__(self, archiv):
                    self.archiv = archiv

                def __enter__(self):
                    self.zaloha = self.archiv.copy()

                def __exit__(self, druh, chyba, stopa):
                    if druh is not None:
                        self.archiv.clear()
                        self.archiv.update(self.zaloha)


            def proved(archiv, davka):
                for spis, listu in davka:
                    novy = archiv.get(spis, 0) + listu
                    if novy < 0:
                        raise ValueError(f"{spis}: chybí listy")
                    archiv[spis] = novy


            def zpracuj(archiv, davky):
                vysledky = []
                for davka in davky:
                    try:
                        with Transakce(archiv):
                            proved(archiv, davka)
                    except ValueError:
                        vysledky.append(False)
                    else:
                        vysledky.append(True)
                return archiv, vysledky
        """),
        tests=[show([{"mlýn": 5}, [[["mlýn", 2], ["most", 1]]]], [{"mlýn": 7, "most": 1}, [True]]),
               show([{"mlýn": 5}, [[["mlýn", 3], ["most", -1]], [["mlýn", -5]]]], [{"mlýn": 0}, [False, True]]),
               hide([{}, []], [{}, []], "nic k práci"), hide([{"a": 1}, [[]]], [{"a": 1}, [True]], "prázdná dávka"),
               hide([{"a": 1}, [[["b", 4], ["a", -2]], [["b", 1]], [["b", -2]]]], [{"a": 1, "b": 1}, [False, True, False]], "nový spis se vrátí")],
        uses=[rule(r"\bwith\s+[Tt]ransakce\b", "Dávku proveď uvnitř with Transakce(…).", "Carry out the batch inside with Transakce(…).")],
        hints=[("Kontext potřebuje dvě chvíle: __enter__ si uloží kopii archivu do self a __exit__ ji po chybě vrátí do téhož slovníku. Že se stala chyba, poznáš podle parametru druh, v pořádku je None.", "The context needs two moments: __enter__ stores a copy of the archive in self and __exit__ puts it back into the same dictionary after an error. The parameter druh tells you that an error happened; when all is well it is None."),
               ("Přiřazení self.archiv = zaloha by změnilo jen jméno. Slovník vyprázdní self.archiv.clear() a z kopie ho znovu naplní self.archiv.update(self.zaloha). __exit__ nic nevrací, a tak výjimka letí dál k except.", "Assigning self.archiv = zaloha would change only the name. self.archiv.clear() empties the dictionary and self.archiv.update(self.zaloha) fills it again from the copy. __exit__ returns nothing, so the exception flies on to except.")],
        similar=vzor(("Ticho v síni", "Silence in the hall"), """
            class Ticho:
                def __init__(self, zapis):
                    self.zapis = zapis

                def __enter__(self):
                    self.delka = len(self.zapis)

                def __exit__(self, druh, chyba, stopa):
                    if druh is not None:
                        print("nový křik:", len(self.zapis) - self.delka)

            zapis = ["začátek"]
            try:
                with Ticho(zapis):
                    zapis.append("křik")
                    raise ValueError("rušení")
            except ValueError as chyba:
                print("vyveden:", chyba)
            """, ("__enter__ si do self poznamená stav před blokem a __exit__ s ním po chybě srovná ten nový. Nejdřív se vypíše „nový křik: 1“ a teprve potom „vyveden: rušení“.",
                  "__enter__ notes the state before the block in self and __exit__ compares it with the new one after an error. First it prints “nový křik: 1” and only then “vyveden: rušení”.")))

    py.program("r14_boss", "judge", ("Zkouška: kniha, která nespadne", "Trial: a ledger that never crashes"),
        ("Soudkyně Lex ti svěří soudní knihu. Zápisy píší lidé, s překlepy a chybějícími slovy, a program nesmí spadnout na žádný vstup. Čti řádky do konce vstupu, prázdné přeskoč, ale počítej je do čísla řádku. Platný zápis je „dluh jméno částka“ nebo „splatka jméno částka“, slova dělí mezery. U chybného vypiš hned „Řádek N: důvod“ s prvním důvodem, který platí:\n„počet slov“: slov není přesně tři.\n„úkon“: první slovo není dluh ani splatka.\n„jméno“: jméno není jen z písmen.\n„částka“: není to 1 až 7 číslic 0 až 9, nebo je to nula.\n„dlužník“: splátka od někoho, kdo nic nedluží.\n„přeplatek“: splátka je větší než dluh.\nChybný zápis nic nezmění. Na konci vypiš dluhy větší než nula jako „jméno: částka“ od největšího, při shodě podle abecedy, a nakonec „Zamítnuto: X“.",
         "Judge Lex hands you the court ledger. People write the records, with typos and missing words, and the program must not crash on any input. Read lines until the end of the input, skip empty ones but count them in the line number. A valid record is “dluh name amount” (a debt) or “splatka name amount” (a payment), words separated by spaces. For a bad one print at once “Řádek N: reason” with the first reason that applies:\n“počet slov”: there are not exactly three words.\n“úkon”: the first word is neither dluh nor splatka.\n“jméno”: the name is not made of letters only.\n“částka”: it is not 1 to 7 digits 0 to 9, or it is zero.\n“dlužník”: a payment from someone who owes nothing.\n“přeplatek”: the payment is larger than the debt.\nA bad record changes nothing. At the end print debts above zero as “name: amount” from the largest, ties alphabetically, and finally “Zamítnuto: X”."),
        starter=code("""
            def main():
                pass


            if __name__ == "__main__":
                main()
        """),
        solution=code("""
            import re


            class SpatnyZapis(ValueError):
                pass


            def rozeber(radek):
                slova = radek.split()
                if len(slova) != 3:
                    raise SpatnyZapis("počet slov")
                ukon, jmeno, castka = slova
                if ukon not in ("dluh", "splatka"):
                    raise SpatnyZapis("úkon")
                if not jmeno.isalpha():
                    raise SpatnyZapis("jméno")
                if not re.fullmatch(r"[0-9]{1,7}", castka) or int(castka) == 0:
                    raise SpatnyZapis("částka")
                return ukon, jmeno, int(castka)


            class Kniha:
                def __init__(self):
                    self.dluhy = {}

                def zapis(self, ukon, jmeno, castka):
                    dluh = self.dluhy.get(jmeno, 0)
                    if ukon == "dluh":
                        self.dluhy[jmeno] = dluh + castka
                        return
                    if dluh == 0:
                        raise SpatnyZapis("dlužník")
                    if castka > dluh:
                        raise SpatnyZapis("přeplatek")
                    self.dluhy[jmeno] = dluh - castka

                def dluznici(self):
                    nezaplacene = [(jmeno, dluh) for jmeno, dluh in self.dluhy.items() if dluh > 0]
                    return sorted(nezaplacene, key=lambda polozka: (-polozka[1], polozka[0]))


            def main():
                kniha = Kniha()
                zamitnuto = 0
                cislo = 0
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        break
                    cislo += 1
                    if not radek.strip():
                        continue
                    try:
                        kniha.zapis(*rozeber(radek))
                    except SpatnyZapis as chyba:
                        zamitnuto += 1
                        print(f"Řádek {cislo}: {chyba}")
                for jmeno, dluh in kniha.dluznici():
                    print(f"{jmeno}: {dluh}")
                print("Zamítnuto:", zamitnuto)


            if __name__ == "__main__":
                main()
        """),
        tests=[io("dluh Eva 30\ndluh Ota 50\nsplatka Eva 10\ndluh Jan pět\n", "Řádek 4: částka\nOta: 50\nEva: 20\nZamítnuto: 1\n"),
               io("dluh Eva 5\nsplatka Ota 1\nsplatka Eva 6\nsplatka Eva 5\n\ndluh\n", "Řádek 2: dlužník\nŘádek 3: přeplatek\nŘádek 6: počet slov\nZamítnuto: 3\n"),
               io("", "Zamítnuto: 0\n", False),
               io("dar Eva 1\ndar E5 0\ndluh E5 0\ndluh Eva 0\ndluh Eva -4\ndluh Eva 1_0\n", "Řádek 1: úkon\nŘádek 2: úkon\nŘádek 3: jméno\nŘádek 4: částka\nŘádek 5: částka\nŘádek 6: částka\nZamítnuto: 6\n", False),
               io("  dluh   Žofie   7 \ndluh Bo 7\ndluh Adam 7\ndluh Bo 9999999\ndluh Bo 10000000\n", "Řádek 5: částka\nBo: 10000006\nAdam: 7\nŽofie: 7\nZamítnuto: 1\n", False),
               io("dluh Eva 3\nsplatka Eva 3\nsplatka Eva 1\ndluh Eva 2\ndluh Eva 1 navíc\n", "Řádek 3: dlužník\nŘádek 5: počet slov\nEva: 2\nZamítnuto: 2\n", False)],
        max_steps=60000,
        hints=[("Odděl tvar řádku od pravidel knihy. Obojí ale může hlásit chybu stejným druhem výjimky, důvod nese její zpráva.", "Separate the shape of a line from the rules of the ledger. Both can report an error with the same exception type, whose message carries the reason."),
               ("Postup: 1. Napiš vlastní výjimku. 2. Funkce rozeber(radek) ověří počet slov, úkon, jméno (jmeno.isalpha()) a částku (re.fullmatch) přesně v pořadí ze zadání a vrátí tři údaje. 3. Další funkce změní slovník jméno: dluh, předtím ale ověří dlužníka a přeplatek. 4. Hlavní cyklus počítá řádky i s prázdnými, výjimku chytí na jediném místě a vypíše důvod. 5. Nakonec seřaď dluhy větší než nula klíčem (-dluh, jméno).", "Steps: 1. Write your own exception. 2. A function rozeber(radek) checks the word count, the first word, the name (jmeno.isalpha()) and the amount (re.fullmatch) exactly in the order of the task and returns three values. 3. Another function changes a dictionary name: debt, but checks the debtor and the overpayment first. 4. The main loop counts lines including empty ones, catches the exception in a single place and prints the reason. 5. Finally sort the debts above zero by the key (-debt, name).")],
        similar=vzor(("Lístky na trh", "Market tickets"), """
            def rozeber(text):
                casti = text.split(":")
                if len(casti) != 2:
                    raise ValueError("tvar")
                stanek, cislo = casti
                if not cislo.isdecimal():
                    raise ValueError("číslo")
                return stanek, int(cislo)

            for text in ["med:4", "sýr", "sůl:x"]:
                try:
                    print(rozeber(text))
                except ValueError as chyba:
                    print("špatný", chyba)
            """, ("Funkce, která rozebírá text, vrátí jen hotové správné hodnoty, nebo výjimku. Zbytek programu už kontroly opakovat nemusí.",
                  "The function that takes the text apart returns only finished valid values, or an exception. The rest of the program need not repeat the checks.")))

    # ---- polní úlohy
    py.field(14, ("Vrať podíl a / b. Při dělení nulou vrať None, jiné chyby neskrývej.", "Return a / b. For division by zero return None, do not hide other errors."),
        "podil", code("""
            def podil(a, b):
                try:
                    return a / b
                except ValueError:
                    return None
        """), code("""
            def podil(a, b):
                try:
                    return a / b
                except ZeroDivisionError:
                    return None
        """), [show([9, 2], 4.5), show([5, 0], None), hide([0, 4], 0), hide([0, 0], None)])
    py.field(14, ("Funkce zapisuje průběh do deníku. Slovo „konec“ v něm má být vždy poslední a právě jednou, i po chybě.", "The function logs its progress. The word “konec” must always come last and exactly once, even after an error."),
        "prubeh", code("""
            def prubeh(text):
                denik = ["start"]
                try:
                    denik.append(int(text))
                    denik.append("konec")
                except ValueError:
                    denik.append("chyba")
                return denik
        """), code("""
            def prubeh(text):
                denik = ["start"]
                try:
                    denik.append(int(text))
                except ValueError:
                    denik.append("chyba")
                finally:
                    denik.append("konec")
                return denik
        """), [show(["7"], ["start", 7, "konec"]), show(["sedm"], ["start", "chyba", "konec"]), hide([""], ["start", "chyba", "konec"])])
    py.field(14, ("Věk je platný od 0 do 150 včetně. Vrať True jen pro celé číslo v těchto mezích, pro cokoli jiného False.", "An age is valid from 0 to 150 inclusive. Return True only for a whole number within these bounds, False for anything else."),
        "platny_vek", code("""
            def platny_vek(vek):
                return 0 <= vek <= 150 and isinstance(vek, int)
        """), code("""
            def platny_vek(vek):
                return isinstance(vek, int) and 0 <= vek <= 150
        """), [show([30], True), show(["třicet"], False), hide([None], False), hide([150], True), hide([-1], False)])
    py.field(14, ("Vrať celé číslo z textu. Když převod selže, vrať náhradu. Nula je platné číslo.", "Return the whole number from the text. If the conversion fails, return the fallback. Zero is a valid number."),
        "cislo_nebo", code("""
            def cislo_nebo(text, nahrada):
                try:
                    cislo = int(text)
                except ValueError:
                    cislo = None
                return cislo or nahrada
        """), code("""
            def cislo_nebo(text, nahrada):
                try:
                    return int(text)
                except ValueError:
                    return nahrada
        """), [show(["12", 5], 12), show(["x", 5], 5), hide(["0", 5], 0), hide(["", -1], -1)])
    py.field(14, ("Zámek se má po každé práci odemknout. Vrať stav [zamčeno, výsledek], při chybě je výsledek „chyba“.", "The lock must be released after every job. Return the state [locked, result]; on an error the result is “chyba”."),
        "prace", code("""
            class Zamek:
                zamceno = False

                def __enter__(self):
                    self.zamceno = True

                def __exit__(self, druh, chyba, stopa):
                    if druh is None:
                        self.zamceno = False


            def prace(cisla, i):
                zamek = Zamek()
                try:
                    with zamek:
                        vysledek = cisla[i]
                except IndexError:
                    vysledek = "chyba"
                return [zamek.zamceno, vysledek]
        """), code("""
            class Zamek:
                zamceno = False

                def __enter__(self):
                    self.zamceno = True

                def __exit__(self, druh, chyba, stopa):
                    self.zamceno = False


            def prace(cisla, i):
                zamek = Zamek()
                try:
                    with zamek:
                        vysledek = cisla[i]
                except IndexError:
                    vysledek = "chyba"
                return [zamek.zamceno, vysledek]
        """), [show([[4, 8], 1], [False, 8]), show([[4, 8], 5], [False, "chyba"]), hide([[], 0], [False, "chyba"])])
    py.field(14, ("Heslo má aspoň 8 znaků a aspoň jednu číslici. Vrať seznam porušených pravidel: „délka“, „číslice“.", "A password has at least 8 characters and at least one digit. Return the list of broken rules: “délka”, “číslice”."),
        "chyby_hesla", code("""
            def chyby_hesla(heslo):
                if len(heslo) < 8:
                    return ["délka"]
                if not any(znak.isdigit() for znak in heslo):
                    return ["číslice"]
                return []
        """), code("""
            def chyby_hesla(heslo):
                chyby = []
                if len(heslo) < 8:
                    chyby.append("délka")
                if not any(znak.isdigit() for znak in heslo):
                    chyby.append("číslice")
                return chyby
        """), [show(["drak"], ["délka", "číslice"]), show(["drakobijec7"], []), hide(["drakobijec"], ["číslice"]), hide(["d7"], ["délka"]), hide([""], ["délka", "číslice"])])
    py.field(14, ("Čas je ve tvaru HH:MM, 00:00 až 23:59, vždy dvě číslice. Vrať minuty od půlnoci, pro špatný tvar None.", "A time looks like HH:MM, 00:00 to 23:59, always two digits. Return the minutes since midnight, None for a bad shape."),
        "minuty", code("""
            import re


            def minuty(cas):
                if not re.fullmatch(r"[0-9]{2}:[0-9]{2}", cas):
                    return None
                hodiny, minuty = map(int, cas.split(":"))
                return hodiny * 60 + minuty
        """), code("""
            import re


            def minuty(cas):
                if not re.fullmatch(r"[0-9]{2}:[0-9]{2}", cas):
                    return None
                hodiny, minuty = map(int, cas.split(":"))
                if hodiny > 23 or minuty > 59:
                    return None
                return hodiny * 60 + minuty
        """), [show(["01:30"], 90), show(["24:00"], None), hide(["7:05"], None), hide(["23:59"], 1439), hide(["12:60"], None)])
    py.field(14, ("Vyber ze záznamů ty, které mají všechny povinné klíče. Pořadí zachovej.", "Pick the records that have all the required keys. Keep the order."),
        "uplne", code("""
            def uplne(zaznamy, povinne):
                return [z for z in zaznamy if any(klic in z for klic in povinne)]
        """), code("""
            def uplne(zaznamy, povinne):
                return [z for z in zaznamy if all(klic in z for klic in povinne)]
        """), [show([[{"a": 1, "b": 2}, {"a": 3}], ["a", "b"]], [{"a": 1, "b": 2}]), show([[{"a": 0}], ["a"]], [{"a": 0}]), hide([[{}], ["a"]], []), hide([[{}, {"b": 1}], []], [{}, {"b": 1}])])
    py.field(14, ("Odečti cenu ze zůstatku. Když nestačí, vyvolej ValueError a zůstatek neměň. Vrať zůstatek po všech nákupech, neúspěšné přeskoč.", "Subtract the price from the balance. If it is not enough, raise ValueError and leave the balance alone. Return the balance after all purchases, skipping failed ones."),
        "nakupy", code("""
            class Mesec:
                def __init__(self, zustatek):
                    self.zustatek = zustatek

                def zaplat(self, cena):
                    self.zustatek -= cena
                    if self.zustatek < 0:
                        raise ValueError("málo peněz")


            def nakupy(zustatek, ceny):
                mesec = Mesec(zustatek)
                for cena in ceny:
                    try:
                        mesec.zaplat(cena)
                    except ValueError:
                        pass
                return mesec.zustatek
        """), code("""
            class Mesec:
                def __init__(self, zustatek):
                    self.zustatek = zustatek

                def zaplat(self, cena):
                    if cena > self.zustatek:
                        raise ValueError("málo peněz")
                    self.zustatek -= cena


            def nakupy(zustatek, ceny):
                mesec = Mesec(zustatek)
                for cena in ceny:
                    try:
                        mesec.zaplat(cena)
                    except ValueError:
                        pass
                return mesec.zustatek
        """), [show([10, [4, 20, 6]], 0), show([5, [5]], 0), hide([3, [9, 9]], 3), hide([7, []], 7), hide([10, [11, 10]], 0)])
