"""Python: krátké úlohy do terénu pro oblasti 9 až 11. Každá má jednu chybu nebo jedno chybějící místo."""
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

    # 9: výjimky
    task(9, "Vyděl a / b. Při dělení nulou vrať 0.", "Divide a / b. Return 0 when dividing by zero.", """
        def podil(a, b):
            return a / b
    """, """
        def podil(a, b):
            try:
                return a / b
            except ZeroDivisionError:
                return 0
    """, ([9, 2], 4.5), ([1, 0], 0), ([5, 4], 1.25))
    task(9, "Převeď texty na čísla a sečti je. Text, který číslo není, přeskoč, ale pokračuj dalším.",
         "Convert the texts to numbers and add them up. Skip a text that is not a number, but go on with the next one.", """
        def soucet(texty):
            celkem = 0
            try:
                for text in texty:
                    celkem += int(text)
            except ValueError:
                pass
            return celkem
    """, """
        def soucet(texty):
            celkem = 0
            for text in texty:
                try:
                    celkem += int(text)
                except ValueError:
                    pass
            return celkem
    """, ([["1", "x", "5"]], 6), ([["7"]], 7), ([["?", "2", "", "3"]], 5))
    task(9, "Když klíč ve slovníku chybí, vrať text neznam. Zachytáváš tu správnou výjimku?",
         "When the key is missing, return the text neznam. Are you catching the right exception?", """
        def najdi(slovnik, klic):
            try:
                return slovnik[klic]
            except IndexError:
                return "neznam"
    """, """
        def najdi(slovnik, klic):
            try:
                return slovnik[klic]
            except KeyError:
                return "neznam"
    """, ([{"a": "x"}, "a"], "x"), ([{"a": "x"}, "b"], "neznam"), ([{}, "a"], "neznam"))
    task(9, "Záporný věk má funkce over odmítnout výjimkou ValueError. Funkce zkus ji zachytí a vrátí chyba.",
         "The function over should reject a negative age with ValueError. The function zkus catches it and returns chyba.", """
        def over(vek):
            if vek < 0:
                return ValueError("zaporny vek")
            return vek


        def zkus(vek):
            try:
                return str(over(vek))
            except ValueError:
                return "chyba"
    """, """
        def over(vek):
            if vek < 0:
                raise ValueError("zaporny vek")
            return vek


        def zkus(vek):
            try:
                return str(over(vek))
            except ValueError:
                return "chyba"
    """, ([5], "5"), ([-1], "chyba"), ([0], "0"))
    task(9, "Dveře se mají zavřít vždycky, i po chybě. Vrať seznam událostí.", "The door must always close, even after an error. Return the list of events.", """
        def navsteva(cislo):
            udalosti = ["otevrit"]
            try:
                udalosti.append(str(10 // cislo))
                udalosti.append("zavrit")
            except ZeroDivisionError:
                udalosti.append("chyba")
            return udalosti
    """, """
        def navsteva(cislo):
            udalosti = ["otevrit"]
            try:
                udalosti.append(str(10 // cislo))
            except ZeroDivisionError:
                udalosti.append("chyba")
            finally:
                udalosti.append("zavrit")
            return udalosti
    """, ([5], ["otevrit", "2", "zavrit"]), ([0], ["otevrit", "chyba", "zavrit"]), ([10], ["otevrit", "1", "zavrit"]))
    task(9, "Vrať prvek na daném místě. Když v seznamu není nebo je index záporný, vrať -1.",
         "Return the item at the given place. Return -1 when the list has none or the index is negative.", """
        def prvek(seznam, i):
            try:
                return seznam[i]
            except IndexError:
                return -1
    """, """
        def prvek(seznam, i):
            if i < 0:
                return -1
            try:
                return seznam[i]
            except IndexError:
                return -1
    """, ([[4, 5], 1], 5), ([[4, 5], -1], -1), ([[4, 5], 2], -1), ([[], 0], -1))
    task(9, "Když je many málo, má sesli vyhodit vlastní výjimku MaloMany. Teď vyhazuje obecnou a zkus ji nepozná.",
         "With too little mana, sesli should raise your own exception MaloMany. Now it raises a general one that zkus does not recognise.", """
        class MaloMany(Exception):
            pass


        def sesli(mana, cena):
            if mana < cena:
                raise RuntimeError("malo many")
            return mana - cena


        def zkus(mana, cena):
            try:
                return sesli(mana, cena)
            except MaloMany:
                return -1
            except RuntimeError:
                return -99
    """, """
        class MaloMany(Exception):
            pass


        def sesli(mana, cena):
            if mana < cena:
                raise MaloMany("malo many")
            return mana - cena


        def zkus(mana, cena):
            try:
                return sesli(mana, cena)
            except MaloMany:
                return -1
            except RuntimeError:
                return -99
    """, ([10, 4], 6), ([3, 4], -1), ([4, 4], 0))
    task(9, "Vrať dvojnásobek čísla z textu. Když text číslo není, vrať přesně -1.", "Return twice the number in the text. When the text is not a number, return exactly -1.", """
        def dvojnasobek(text):
            cislo = -1
            try:
                cislo = int(text)
            except ValueError:
                pass
            return cislo * 2
    """, """
        def dvojnasobek(text):
            try:
                cislo = int(text)
            except ValueError:
                return -1
            else:
                return cislo * 2
    """, (["4"], 8), (["sova"], -1), (["0"], 0), (["-3"], -6))
    task(9, "Text, který není číslo, i dělení nulou mají vrátit None. Teď je ošetřená jen jedna z chyb.",
         "Both a text that is not a number and a division by zero should return None. Only one of the errors is handled now.", """
        def kolik(text):
            try:
                return 100 // int(text)
            except ValueError:
                return None
    """, """
        def kolik(text):
            try:
                return 100 // int(text)
            except (ValueError, ZeroDivisionError):
                return None
    """, (["20"], 5), (["0"], None), (["x"], None))

    # 10: zpracování vstupu, formát, soubory
    task(10, "Řádek obsahuje čísla oddělená mezerami. Vrať jejich součet.", "A line contains numbers separated by spaces. Return their sum.", """
        def soucet_radku(radek):
            soucet = ""
            for cast in radek.split():
                soucet += cast
            return int(soucet or 0)
    """, """
        def soucet_radku(radek):
            return sum(int(cast) for cast in radek.split())
    """, (["1 2 3"], 6), (["10"], 10), (["4  5"], 9), ([""], 0))
    task(10, "Zarovnej každé slovo doprava na 6 znaků.", "Align every word to the right in 6 characters.", """
        def sloupec(slova):
            return [f"{slovo:<6}" for slovo in slova]
    """, """
        def sloupec(slova):
            return [f"{slovo:>6}" for slovo in slova]
    """, ([["sul"]], ["   sul"]), ([["a", "mouka"]], ["     a", " mouka"]), ([["dlouhe slovo"]], ["dlouhe slovo"]))
    task(10, "Vypiš cenu na dvě desetinná místa.", "Format the price with two decimal places.", """
        def cena(castka):
            return f"{castka} zl"
    """, """
        def cena(castka):
            return f"{castka:.2f} zl"
    """, ([2.5], "2.50 zl"), ([3], "3.00 zl"), ([0.75], "0.75 zl"))
    task(10, "Čti řádky až po slovo konec. Vrať, kolik jich bylo před ním.", "Read lines up to the word konec (end). Return how many came before it.", """
        def pred_koncem(radky):
            pocet = 0
            for radek in radky:
                pocet += 1
                if radek == "konec":
                    break
            return pocet
    """, """
        def pred_koncem(radky):
            pocet = 0
            for radek in radky:
                if radek == "konec":
                    break
                pocet += 1
            return pocet
    """, ([["a", "b", "konec", "c"]], 2), ([["konec"]], 0), ([["a"]], 1))
    task(10, "Řádek má tvar jmeno=hodnota. Vrať [jméno, hodnota]; hodnota smí sama obsahovat rovnítko.",
         "A line looks like name=value. Return [name, value]; the value itself may contain an equals sign.", """
        def nastaveni(radek):
            return radek.split("=")
    """, """
        def nastaveni(radek):
            return radek.split("=", 1)
    """, (["zvuk=5"], ["zvuk", "5"]), (["vzorec=a=b"], ["vzorec", "a=b"]), (["heslo="], ["heslo", ""]))
    task(10, "Čas v minutách vypiš jako hodiny a minuty, minuty vždy na dvě místa: 1:05.", "Show a time in minutes as hours and minutes, with two digits for minutes: 1:05.", """
        def hodiny(minuty):
            return f"{minuty // 60}:{minuty % 60}"
    """, """
        def hodiny(minuty):
            return f"{minuty // 60}:{minuty % 60:02d}"
    """, ([65], "1:05"), ([130], "2:10"), ([0], "0:00"), ([719], "11:59"))
    task(10, "Ulož položky do souboru, každou na vlastní řádek, a vrať, kolik řádků v něm opravdu je.",
         "Store the items in a file, each on its own line, and return how many lines it really has.", """
        def uloz(polozky):
            with open("denik.txt", "w", encoding="utf-8") as soubor:
                for polozka in polozky:
                    soubor.write(polozka)
            with open("denik.txt", encoding="utf-8") as soubor:
                return len(soubor.readlines())
    """, """
        def uloz(polozky):
            with open("denik.txt", "w", encoding="utf-8") as soubor:
                for polozka in polozky:
                    soubor.write(polozka + "\\n")
            with open("denik.txt", encoding="utf-8") as soubor:
                return len(soubor.readlines())
    """, ([["a", "b"]], 2), ([["x"]], 1), ([[]], 0))
    task(10, "Druhý zápis má k prvnímu přidat, ne ho přepsat. Vrať celý obsah souboru.", "The second write should add to the first one, not replace it. Return the whole file.", """
        def dva_zapisy(prvni, druhy):
            with open("zapis.txt", "w", encoding="utf-8") as soubor:
                soubor.write(f"{prvni};")
            with open("zapis.txt", "w", encoding="utf-8") as soubor:
                soubor.write(f"{druhy};")
            with open("zapis.txt", encoding="utf-8") as soubor:
                return soubor.read()
    """, """
        def dva_zapisy(prvni, druhy):
            with open("zapis.txt", "w", encoding="utf-8") as soubor:
                soubor.write(f"{prvni};")
            with open("zapis.txt", "a", encoding="utf-8") as soubor:
                soubor.write(f"{druhy};")
            with open("zapis.txt", encoding="utf-8") as soubor:
                return soubor.read()
    """, ([1, 2], "1;2;"), ([7, 7], "7;7;"), ([0, -4], "0;-4;"))
    task(10, "Chybějící soubor není konec světa: místo něj počítej s prázdným textem. Vrať délku obsahu.",
         "A missing file is not the end of the world: use an empty text instead. Return the length of the content.", """
        def delka(jmeno):
            with open(jmeno, encoding="utf-8") as soubor:
                return len(soubor.read())
    """, """
        def delka(jmeno):
            try:
                with open(jmeno, encoding="utf-8") as soubor:
                    return len(soubor.read())
            except FileNotFoundError:
                return 0
    """, (["neni.txt"], 0), (["ztraceny.txt"], 0), (["prazdno.csv"], 0))

    # 11: pomocné funkce, moduly, anotace
    task(11, "Pomocná funkce přičte daň 10 % v celých číslech. Použij ji na každou cenu zvlášť.",
         "The helper adds a 10 % tax in whole numbers. Use it for each price separately.", """
        def s_dani(cena):
            return cena + cena // 10


        def ucet(prvni, druha):
            return s_dani(prvni) + druha
    """, """
        def s_dani(cena):
            return cena + cena // 10


        def ucet(prvni, druha):
            return s_dani(prvni) + s_dani(druha)
    """, ([100, 50], 165), ([10, 10], 22), ([0, 9], 9), ([19, 20], 42))
    task(11, "Odmocninu umí modul math. Funkce ho ale zapomněla naimportovat.", "The math module knows square roots, but the program forgot to import it.", """
        def prepona(a, b):
            return sqrt(a * a + b * b)
    """, """
        from math import sqrt


        def prepona(a, b):
            return sqrt(a * a + b * b)
    """, ([3, 4], 5.0), ([5, 12], 13.0), ([0, 2], 2.0))
    task(11, "Hlavička slibuje celé číslo (-> int), průměr zaokrouhlený dolů. Dodrž slib.", "The header promises an int, the average rounded down. Keep the promise.", """
        def prumer(cisla: list[int]) -> int:
            return sum(cisla) / len(cisla)
    """, """
        def prumer(cisla: list[int]) -> int:
            return sum(cisla) // len(cisla)
    """, ([[1, 2]], 1), ([[4, 5, 9]], 6), ([[7, 8]], 7), ([[2, 2, 3]], 2))
    task(11, "Anotace dovoluje None. Když jméno chybí, pozdrav poutníka: Ahoj poutnik.", "The annotation allows None. When the name is missing, greet the pilgrim: Ahoj poutnik.", """
        def pozdrav(jmeno: str | None) -> str:
            return f"Ahoj {jmeno}"
    """, """
        def pozdrav(jmeno: str | None) -> str:
            if jmeno is None:
                return "Ahoj poutnik"
            return f"Ahoj {jmeno}"
    """, (["Ana"], "Ahoj Ana"), ([None], "Ahoj poutnik"), (["Vit"], "Ahoj Vit"))
    task(11, "Pomocná funkce nesmí měnit cizí seznam. Vrať [původní, zdvojený].", "The helper must not change somebody else's list. Return [original, doubled].", """
        def zdvoj(cisla):
            for i in range(len(cisla)):
                cisla[i] *= 2
            return cisla


        def porovnej(cisla):
            nova = zdvoj(cisla)
            return [cisla, nova]
    """, """
        def zdvoj(cisla):
            return [cislo * 2 for cislo in cisla]


        def porovnej(cisla):
            nova = zdvoj(cisla)
            return [cisla, nova]
    """, ([[1, 2]], [[1, 2], [2, 4]]), ([[5]], [[5], [10]]), ([[]], [[], []]))
    task(11, "Nejdřív se má odečíst sleva 5, teprve potom se cena zdvojí. Pomocné funkce se volají v opačném pořadí.",
         "The discount of 5 comes off first, only then does the price double. The helpers are called in the opposite order.", """
        def sleva(cena):
            return cena - 5


        def dvakrat(cena):
            return cena * 2


        def vysledek(cena):
            return sleva(dvakrat(cena))
    """, """
        def sleva(cena):
            return cena - 5


        def dvakrat(cena):
            return cena * 2


        def vysledek(cena):
            return dvakrat(sleva(cena))
    """, ([10], 10), ([20], 30), ([5], 0))
    task(11, "Funkce opakuj dostane jinou funkci jako parametr a má ji zavolat tolikrát, kolikrát jí řekneš. Volá ji jen jednou.",
         "The function opakuj receives another function and should call it as many times as told. It calls it only once.", """
        def opakuj(akce, hodnota, kolikrat):
            return akce(hodnota)


        def ztrojuj(cislo, kolikrat):
            return opakuj(lambda n: n * 3, cislo, kolikrat)
    """, """
        def opakuj(akce, hodnota, kolikrat):
            for _ in range(kolikrat):
                hodnota = akce(hodnota)
            return hodnota


        def ztrojuj(cislo, kolikrat):
            return opakuj(lambda n: n * 3, cislo, kolikrat)
    """, ([2, 2], 18), ([5, 1], 15), ([4, 0], 4))
    task(11, "Kolik beden po 6 kusech je potřeba? I neúplná bedna se počítá.", "How many boxes of 6 pieces are needed? A box that is not full counts too.", """
        import math


        def beden(kusu):
            return math.floor(kusu / 6)
    """, """
        import math


        def beden(kusu):
            return math.ceil(kusu / 6)
    """, ([7], 2), ([12], 2), ([0], 0), ([1], 1))
    task(11, "Limit pro celý modul je 100. Funkce si ho ale tajně zastínila vlastní hodnotou.", "The limit for the whole module is 100, but the function secretly shadows it with its own value.", """
        LIMIT = 100


        def v_limitu(vaha):
            LIMIT = 10
            return vaha <= LIMIT
    """, """
        LIMIT = 100


        def v_limitu(vaha):
            return vaha <= LIMIT
    """, ([50], True), ([101], False), ([100], True))
