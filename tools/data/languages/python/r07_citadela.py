"""Python, oblast 7: Citadela Záznamů. Slovník jako záznam, třídy, dědičnost, dataclass a paměť pomocníka."""
from kit import changed, code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.demo("r7_d1", "castellan", ("Ukázka: záznam o koni", "Demo: a horse's record"),
        ("Ilsa vede o každém koni jeden záznam. Slovník spojuje klíč s hodnotou, takže místo pořadí používáš jména. Zápis zaznam[\"klíč\"] čte i mění, neznámý klíč při čtení skončí chybou KeyError, get místo toho vrátí náhradu. Spusť ukázku a přidej koni barvu.",
         "Ilsa keeps one record per horse. A dictionary connects a key with a value, so you use names instead of positions. zaznam[\"key\"] reads and writes, reading an unknown key ends with a KeyError, get returns a fallback instead. Run the demo and give the horse a colour."),
        code("""
            kun = {"jmeno": "Vranka", "krok": 4}
            kun["krok"] += 1
            kun["ustajeni"] = "severní stáj"

            print(kun["jmeno"], "ujde", kun["krok"])
            print("podkovy" in kun)
            print(kun.get("podkovy", 0))

            for klic in kun:
                print(klic, "=", kun[klic])
        """))

    py.predict("r7_q01", "herald", ("Předpověz: dva zápisy v knize", "Predict: two entries in the book"),
        ("Hlasatel zapisuje rytíře. Slovník se chová jako seznam z Propasti: přiřazení ho nekopíruje, copy() vytvoří nový. Co se vypíše?",
         "The herald records knights. A dictionary behaves like the lists in the Abyss: assignment does not copy it, copy() makes a new one. What gets printed?"),
        code("""
            rytir = {"jmeno": "Ota", "vyhry": 2}
            zapis = rytir
            opis = rytir.copy()

            zapis["vyhry"] += 1
            opis["jmeno"] = "Jan"

            print(rytir["jmeno"], rytir["vyhry"])
            print(opis["jmeno"], opis["vyhry"])
            print("prohry" in rytir, rytir.get("prohry", 0))
        """), "Ota 3\nJan 2\nFalse 0",
        hints=[("Které jméno patří témuž slovníku jako rytir?", "Which name belongs to the same dictionary as rytir?"),
               ("Kopie si pamatuje stav z chvíle, kdy vznikla. get klíč nepřidá, jen vrátí náhradu.", "A copy remembers the state at the moment it was made. get does not add the key, it only returns the fallback.")],
        similar=vzor(("Půjčený plášť", "A borrowed cloak"), """
            plast = {"barva": "modrá"}
            pujceny = plast
            pujceny["barva"] = "rudá"
            print(plast["barva"])
            """, ("Obě jména patří jednomu slovníku, proto se vypíše rudá.", "Both names belong to one dictionary, so rudá is printed.")))

    py.write("r7_q02", "squire", ("Napiš: prohlídka štítu", "Write: the shield inspection"),
        ("Panoš zapisuje štíty jako slovníky s klíči majitel, odolnost a rany (seznam čísel). Vrať nový záznam s klíči majitel, zbyva a vydrzel. Klíč zbyva je odolnost po odečtení všech ran, nejméně 0. Klíč vydrzel je True, když něco zbylo. Klíč rany může v záznamu chybět, pak štít žádnou ránu nedostal. Předaný záznam neměň.",
         "The squire records shields as dictionaries with the keys majitel (owner), odolnost (durability) and rany (a list of blows). Return a new record with the keys majitel, zbyva and vydrzel. zbyva is the durability after subtracting all blows, at least 0. vydrzel is True when something is left. The key rany may be missing, then the shield took no blow. Do not change the record you received."),
        entry="prohlidka",
        starter=code("""
            def prohlidka(stit):
                pass
        """),
        solution=code("""
            def prohlidka(stit):
                zbyva = max(0, stit["odolnost"] - sum(stit.get("rany", [])))
                return {"majitel": stit["majitel"], "zbyva": zbyva, "vydrzel": zbyva > 0}
        """),
        tests=[show([{"majitel": "Ota", "odolnost": 20, "rany": [5, 7]}], {"majitel": "Ota", "zbyva": 8, "vydrzel": True}),
               show([{"majitel": "Jan", "odolnost": 10, "rany": [6, 9]}], {"majitel": "Jan", "zbyva": 0, "vydrzel": False}),
               hide([{"majitel": "Iva", "odolnost": 15}], {"majitel": "Iva", "zbyva": 15, "vydrzel": True}, "chybí klíč rany"),
               hide([{"majitel": "Bo", "odolnost": 8, "rany": [8]}], {"majitel": "Bo", "zbyva": 0, "vydrzel": False}, "přesně na nulu"),
               changed([{"majitel": "Ota", "odolnost": 20, "rany": [5]}], [{"majitel": "Ota", "odolnost": 20, "rany": [5]}], False)],
        hints=[("Nejdřív spočítej, kolik zbývá, a výsledek použij pro oba klíče.", "First compute what is left, then use the result for both keys."),
               ("Chybějící seznam nahradí get. Nejmenší povolenou hodnotu pohlídá max.", "get replaces the missing list. max guards the lowest allowed value.")],
        similar=vzor(("Účet za ustájení", "The stable bill"), """
            def ucet(zaznam):
                cena = zaznam["noci"] * 3 + zaznam.get("krmivo", 0)
                return {"kun": zaznam["kun"], "cena": cena}

            print(ucet({"kun": "Vranka", "noci": 2}))
            """, ("Povinné klíče čteš hranatými závorkami, nepovinný přes get s náhradou. Výsledek je nový slovník.",
                  "Required keys are read with square brackets, the optional one with get and a fallback. The result is a new dictionary.")))

    py.fix("r7_q03", "armorer", ("Oprav: společná výstroj", "Fix: shared equipment"),
        ("Zbrojíř vydává výstroj dvěma panošům. Každý má mít vlastní seznam věcí, jenže oběma se objevuje všechno. Funkce vrací dvojici jejich seznamů. Najdi, kde seznam vzniká, a oprav třídu.",
         "The armourer issues equipment to two squires. Each should have a list of his own, yet everything shows up for both. The function returns the pair of their lists. Find where the list is created and fix the class."),
        entry="vydej_vystroj",
        starter=code("""
            class Panos:
                vystroj = []

                def __init__(self, jmeno):
                    self.jmeno = jmeno

                def pridej(self, vec):
                    self.vystroj.append(vec)


            def vydej_vystroj(prvni_veci, druhe_veci):
                ota = Panos("Ota")
                jan = Panos("Jan")
                for vec in prvni_veci:
                    ota.pridej(vec)
                for vec in druhe_veci:
                    jan.pridej(vec)
                return ota.vystroj, jan.vystroj
        """),
        solution=code("""
            class Panos:
                def __init__(self, jmeno):
                    self.jmeno = jmeno
                    self.vystroj = []

                def pridej(self, vec):
                    self.vystroj.append(vec)


            def vydej_vystroj(prvni_veci, druhe_veci):
                ota = Panos("Ota")
                jan = Panos("Jan")
                for vec in prvni_veci:
                    ota.pridej(vec)
                for vec in druhe_veci:
                    jan.pridej(vec)
                return ota.vystroj, jan.vystroj
        """),
        tests=[show([["helma"], ["štít"]], [["helma"], ["štít"]]), show([["meč", "pás"], []], [["meč", "pás"], []], "druhý nedostal nic"),
               hide([[], []], [[], []]), hide([["luk"], ["luk"]], [["luk"], ["luk"]], "stejná věc")],
        hints=[("Kolik seznamů vznikne, když je napsaný přímo ve třídě mimo metody?", "How many lists exist when one is written directly in the class outside the methods?"),
               ("Co patří jednomu objektu, má vzniknout v __init__ přes self.", "What belongs to one object should be created in __init__ through self.")],
        similar=vzor(("Zápisník každého písaře", "A notebook for each scribe"), """
            class Pisar:
                def __init__(self):
                    self.zapisky = []

            prvni = Pisar()
            druhy = Pisar()
            prvni.zapisky.append("déšť")
            print(druhy.zapisky)
            """, ("__init__ se spustí pro každý nový objekt, takže druhý písař má vlastní prázdný seznam.",
                  "__init__ runs for every new object, so the second scribe has an empty list of his own.")))

    py.write("r7_q04", "castellan", ("Napiš: hradní pokladna", "Write: the castle cash box"),
        ("Napiš třídu Pokladna. Začíná s 0 zlatými. Metoda vloz(castka) přičte jen kladnou částku. Metoda vyber(castka) odečte kladnou částku, když je v pokladně dost, a vrátí True, jinak nic nezmění a vrátí False. Text objektu (metoda __str__) je „Pokladna: N zl“. Funkci den, která třídu používá, neměň. Vrací úspěchy výběrů a nakonec text pokladny.",
         "Write the class Pokladna. It starts with 0 gold coins. The method vloz(castka) adds only a positive amount. The method vyber(castka) subtracts a positive amount when there is enough and returns True, otherwise it changes nothing and returns False. The object's text (the __str__ method) is “Pokladna: N zl”. Do not change the function den that uses the class. It returns the outcomes of withdrawals and finally the text of the cash box."),
        entry="den",
        starter=code("""
            class Pokladna:
                pass


            def den(vklady, vybery):
                pokladna = Pokladna()
                for castka in vklady:
                    pokladna.vloz(castka)
                vysledky = []
                for castka in vybery:
                    vysledky.append(pokladna.vyber(castka))
                return vysledky, str(pokladna)
        """),
        solution=code("""
            class Pokladna:
                def __init__(self):
                    self.zlato = 0

                def vloz(self, castka):
                    if castka > 0:
                        self.zlato += castka

                def vyber(self, castka):
                    if castka <= 0 or castka > self.zlato:
                        return False
                    self.zlato -= castka
                    return True

                def __str__(self):
                    return f"Pokladna: {self.zlato} zl"


            def den(vklady, vybery):
                pokladna = Pokladna()
                for castka in vklady:
                    pokladna.vloz(castka)
                vysledky = []
                for castka in vybery:
                    vysledky.append(pokladna.vyber(castka))
                return vysledky, str(pokladna)
        """),
        tests=[show([[10, 5], [4]], [[True], "Pokladna: 11 zl"]), show([[3], [5, 3]], [[False, True], "Pokladna: 0 zl"]),
               hide([[], [1]], [[False], "Pokladna: 0 zl"], "prázdná pokladna"),
               hide([[8, -5], [-2, 0]], [[False, False], "Pokladna: 8 zl"], "nekladné částky"), hide([[7], [7]], [[True], "Pokladna: 0 zl"], "přesně všechno")],
        hints=[("Co si musí pokladna pamatovat mezi voláními metod?", "What must the cash box remember between method calls?"),
               ("Stav založ v __init__. Každá metoda má jako první parametr self a přes něj se k němu dostane.", "Set up the state in __init__. Every method takes self as its first parameter and reaches the state through it.")],
        similar=vzor(("Kbelík vody", "A bucket of water"), """
            class Kbelik:
                def __init__(self, objem):
                    self.objem = objem
                    self.voda = 0

                def nalij(self, litry):
                    self.voda = min(self.objem, self.voda + litry)

                def __str__(self):
                    return f"{self.voda}/{self.objem} l"

            kbelik = Kbelik(10)
            kbelik.nalij(7)
            kbelik.nalij(6)
            print(kbelik)
            """, ("print i str si o text řeknou metodě __str__. Stav žije v self a metody ho mění.",
                  "Both print and str ask the __str__ method for the text. The state lives in self and the methods change it.")))

    py.write("r7_q05", "herald", ("Napiš: turnajová listina", "Write: the tournament roll"),
        ("Hlasatel dostane seznam soubojů jako dvojice (vítěz, poražený). Pro každého rytíře založ objekt třídy Rytir se jménem, výhrami a prohrami. Funkce vrátí seznam textů „jméno výhry:prohry“ v pořadí, v jakém se rytíři v soubojích poprvé objevili (vítěz dvojice dřív než poražený). Pro vyhledání objektu podle jména se hodí slovník.",
         "The herald gets a list of duels as pairs (winner, loser). Create an object of the class Rytir with a name, wins and losses for every knight. The function returns a list of texts “name wins:losses” in the order in which the knights first appeared in the duels (the winner of a pair before the loser). A dictionary is handy for finding the object by name."),
        entry="listina",
        starter=code("""
            class Rytir:
                def __init__(self, jmeno):
                    self.jmeno = jmeno


            def listina(souboje):
                pass
        """),
        solution=code("""
            class Rytir:
                def __init__(self, jmeno):
                    self.jmeno = jmeno
                    self.vyhry = 0
                    self.prohry = 0

                def __str__(self):
                    return f"{self.jmeno} {self.vyhry}:{self.prohry}"


            def listina(souboje):
                rytiri = {}
                for vitez, porazeny in souboje:
                    for jmeno in (vitez, porazeny):
                        if jmeno not in rytiri:
                            rytiri[jmeno] = Rytir(jmeno)
                    rytiri[vitez].vyhry += 1
                    rytiri[porazeny].prohry += 1
                texty = []
                for jmeno in rytiri:
                    texty.append(str(rytiri[jmeno]))
                return texty
        """),
        tests=[show([[["Ota", "Jan"], ["Ota", "Iva"]]], ["Ota 2:0", "Jan 0:1", "Iva 0:1"]), show([[["Bo", "Eva"], ["Eva", "Bo"]]], ["Bo 1:1", "Eva 1:1"]),
               hide([[]], [], "žádný souboj"), hide([[["A", "B"], ["C", "A"], ["B", "C"]]], ["A 1:1", "B 1:1", "C 1:1"], "kruh"),
               hide([[["Jan", "Ota"], ["Eva", "Ota"]]], ["Jan 1:0", "Ota 0:2", "Eva 1:0"])],
        uses=[rule(r"\bclass\s+Rytir\b", "Údaje o rytíři drž v objektu třídy Rytir.", "Keep the knight's data in an object of the class Rytir.")],
        hints=[("Jak poznáš, že rytíř už svůj objekt má?", "How do you tell that a knight already has an object?"),
               ("Slovník drží pro každé jméno jeden objekt a zachovává pořadí vložení. Výhru a prohru pak připíšeš přímo jemu.", "The dictionary holds one object per name and keeps insertion order. Then add the win or loss straight to that object.")],
        similar=vzor(("Sudy podle nápisu", "Barrels by label"), """
            class Sud:
                def __init__(self, napis):
                    self.napis = napis
                    self.litry = 0

            sudy = {}
            for napis, litry in [("mošt", 5), ("voda", 9), ("mošt", 3)]:
                if napis not in sudy:
                    sudy[napis] = Sud(napis)
                sudy[napis].litry += litry
            print(sudy["mošt"].litry)
            """, ("První výskyt objekt založí, další ho jen najde ve slovníku a změní.",
                  "The first occurrence creates the object, later ones only find it in the dictionary and change it.")))

    py.program("r7_q06", "armorer", ("Napiš program: toulec s kapacitou", "Write a program: a quiver with a capacity"),
        ("Napiš celý program se třídou Toulec. První řádek vstupu je kapacita: tolik šípů toulec pojme a na začátku je plný. Druhý řádek jsou povely, celá čísla oddělená mezerami: 0 je výstřel, kladné číslo je doplnění tolika šípů. Oba řádky přečte input(). Výstřel z prázdného toulce se nepočítá. Šípy nad kapacitu se do toulce nevejdou. Nakonec přes print vypiš „Vystřeleno: A, nevešlo se: B, zbylo: C“. Jaké metody třída dostane, navrhni sám.",
         "Write a whole program with the class Toulec. The first input line is the capacity: that many arrows fit in the quiver and it starts full. The second line holds commands, whole numbers separated by spaces: 0 is a shot, a positive number refills that many arrows. input() reads both lines. A shot from an empty quiver does not count. Arrows above the capacity do not fit in. At the end use print to show “Vystřeleno: A, nevešlo se: B, zbylo: C” (shot, did not fit, left). Design the methods of the class yourself."),
        starter=code("""
            class Toulec:
                pass


            kapacita = int(input())
        """),
        solution=code("""
            class Toulec:
                def __init__(self, kapacita):
                    self.kapacita = kapacita
                    self.sipy = kapacita

                def vystrel(self):
                    if self.sipy == 0:
                        return False
                    self.sipy -= 1
                    return True

                def dopln(self, kusy):
                    \"\"\"Doplní šípy a vrátí, kolik se jich nevešlo.\"\"\"
                    vejde_se = min(kusy, self.kapacita - self.sipy)
                    self.sipy += vejde_se
                    return kusy - vejde_se


            toulec = Toulec(int(input()))
            vystreleno = 0
            neveslo_se = 0
            for slovo in input().split():
                povel = int(slovo)
                if povel == 0:
                    if toulec.vystrel():
                        vystreleno += 1
                else:
                    neveslo_se += toulec.dopln(povel)
            print(f"Vystřeleno: {vystreleno}, nevešlo se: {neveslo_se}, zbylo: {toulec.sipy}")
        """),
        tests=[io("5\n0 0 1\n", "Vystřeleno: 2, nevešlo se: 0, zbylo: 4\n"), io("2\n0 0 0 5\n", "Vystřeleno: 2, nevešlo se: 3, zbylo: 2\n"),
               io("3\n\n", "Vystřeleno: 0, nevešlo se: 0, zbylo: 3\n", False), io("4\n3\n", "Vystřeleno: 0, nevešlo se: 3, zbylo: 4\n", False),
               io("0\n0 2\n", "Vystřeleno: 0, nevešlo se: 2, zbylo: 0\n", False)],
        uses=[rule(r"\bclass\s+Toulec\b", "Stav toulce drž v objektu třídy Toulec.", "Keep the quiver's state in an object of the class Toulec.")],
        hints=[("Rozděl dvě otázky: co se děje v toulci (třída) a co čte, počítá a vypisuje zbytek programu. Povely dostaneš cyklem přes input().split(), každý převeď přes int.", "Separate two questions: what happens in the quiver (the class) and what the rest of the program reads, counts and prints. Loop over input().split() to get the commands and convert each with int."),
               ("Metoda může změnit stav a zároveň vrátit, jak dopadla: vystrel() vrátí True nebo False, dopln(kusy) počet šípů, které se nevešly. Vejde se jich min(kusy, volné místo). Program pak jen sčítá odpovědi.", "A method can change the state and also return how it went: vystrel() returns True or False, dopln(kusy) the number of arrows that did not fit. min(kusy, free space) of them fit. The program then only adds up the answers.")],
        similar=vzor(("Lavice v síni", "A bench in the hall"), """
            class Lavice:
                def __init__(self, mist):
                    self.volno = mist

                def posad(self, lidi):
                    sedi = min(lidi, self.volno)
                    self.volno -= sedi
                    return lidi - sedi

            lavice = Lavice(4)
            print(lavice.posad(3), lavice.posad(3))
            """, ("Metoda posad změní volná místa a vrátí, kdo zůstal stát: nejdřív 0, potom 2.",
                  "The method posad changes the free seats and returns who is left standing: first 0, then 2.")))

    py.predict("r7_q07", "herald", ("Předpověz: kdo mluví za draka", "Predict: who speaks for the dragon"),
        ("Hlasatel představuje bytosti z erbů. Potomek přebírá metody předka a může některou nahradit vlastní. super() zavolá verzi předka. Co se vypíše?",
         "The herald presents the creatures from the crests. A child class takes over its parent's methods and may replace some with its own. super() calls the parent's version. What gets printed?"),
        code("""
            class Bytost:
                def __init__(self, jmeno):
                    self.jmeno = jmeno

                def zvuk(self):
                    return "ticho"

                def predstav(self):
                    return f"{self.jmeno}: {self.zvuk()}"


            class Drak(Bytost):
                def zvuk(self):
                    return "řev"


            class Dracek(Drak):
                def zvuk(self):
                    return "malý " + super().zvuk()


            for bytost in [Bytost("Kámen"), Drak("Šupina"), Dracek("Jiskra")]:
                print(bytost.predstav())
        """), "Kámen: ticho\nŠupina: řev\nJiskra: malý řev",
        hints=[("Metodu predstav má jen předek. Čí zvuk ale zavolá přes self?", "Only the parent has predstav. But whose zvuk does it call through self?"),
               ("Python hledá metodu nejdřív ve třídě samotného objektu, potom u jejích předků.", "Python looks for a method first in the object's own class, then in its parents.")],
        similar=vzor(("Noční hlídač", "The night guard"), """
            class Hlidac:
                def heslo(self):
                    return "den"

                def pozdrav(self):
                    return "Heslo je " + self.heslo()

            class NocniHlidac(Hlidac):
                def heslo(self):
                    return "noc"

            print(NocniHlidac().pozdrav())
            """, ("pozdrav zdědil po předkovi, ale self je noční hlídač, takže heslo je noc.",
                  "pozdrav is inherited, but self is the night guard, so the password is noc.")))

    py.fix("r7_q08", "castellan", ("Oprav: kapitán beze jména", "Fix: a captain without a name"),
        ("Kastelánka povýšila rytíře na kapitána. Kapitán má jméno jako každý rytíř a k tomu počet mužů. Program ale spadne s tím, že objekt nemá atribut jmeno. Funkce má vrátit „Ota velí 12 mužům“. Oprav třídu Kapitan.",
         "The castellan promoted a knight to captain. A captain has a name like any knight, plus a number of men. The program crashes saying the object has no attribute jmeno though. The function should return “Ota velí 12 mužům”. Fix the class Kapitan."),
        entry="povys",
        starter=code("""
            class Rytir:
                def __init__(self, jmeno):
                    self.jmeno = jmeno


            class Kapitan(Rytir):
                def __init__(self, jmeno, muzu):
                    self.muzu = muzu

                def hlaseni(self):
                    return f"{self.jmeno} velí {self.muzu} mužům"


            def povys(jmeno, muzu):
                return Kapitan(jmeno, muzu).hlaseni()
        """),
        solution=code("""
            class Rytir:
                def __init__(self, jmeno):
                    self.jmeno = jmeno


            class Kapitan(Rytir):
                def __init__(self, jmeno, muzu):
                    super().__init__(jmeno)
                    self.muzu = muzu

                def hlaseni(self):
                    return f"{self.jmeno} velí {self.muzu} mužům"


            def povys(jmeno, muzu):
                return Kapitan(jmeno, muzu).hlaseni()
        """),
        tests=[show(["Ota", 12], "Ota velí 12 mužům"), show(["Iva", 30], "Iva velí 30 mužům"), hide(["Jan Kos", 0], "Jan Kos velí 0 mužům", "žádní muži"), hide(["Šárka", 100], "Šárka velí 100 mužům")],
        hints=[("Který __init__ se spustí, když ho má předek i potomek?", "Which __init__ runs when both the parent and the child have one?"),
               ("Vlastní __init__ potomka ten rodičovský nahradí. Zavolat ho musíš sám.", "The child's own __init__ replaces the parent's one. You have to call it yourself.")],
        similar=vzor(("Loď s vesly", "A boat with oars"), """
            class Lod:
                def __init__(self, jmeno):
                    self.jmeno = jmeno

            class Veslice(Lod):
                def __init__(self, jmeno, vesel):
                    super().__init__(jmeno)
                    self.vesel = vesel

            clun = Veslice("Volavka", 6)
            print(clun.jmeno, clun.vesel)
            """, ("super().__init__(jmeno) nechá předka připravit jeho část objektu, potomek přidá svou.",
                  "super().__init__(jmeno) lets the parent prepare its part of the object, the child adds its own.")))

    py.write("r7_q09", "scholar", ("Napiš: učencova kouzla", "Write: the scholar's spells"),
        ("Učenec má třídu Kouzlo s úrovní a metodou sila(), která vrací úroveň. Napiš dva potomky: Led má sílu o 5 větší než obyčejné kouzlo téže úrovně, Ohen dvojnásobnou. Funkce soucet_sil dostane dvojice (druh, úroveň), kde druh je „led“, „oheň“ nebo cokoli jiného (obyčejné kouzlo), a vrátí součet sil. Prázdný seznam dá 0.",
         "The scholar has the class Kouzlo with a level and a method sila() that returns the level. Write two child classes: Led is 5 stronger than a plain spell of the same level, Ohen is twice as strong. The function soucet_sil gets pairs (kind, level), where the kind is “led”, “oheň” or anything else (a plain spell), and returns the sum of powers. An empty list gives 0."),
        entry="soucet_sil",
        starter=code("""
            class Kouzlo:
                def __init__(self, uroven):
                    self.uroven = uroven

                def sila(self):
                    return self.uroven


            def soucet_sil(kouzla):
                pass
        """),
        solution=code("""
            class Kouzlo:
                def __init__(self, uroven):
                    self.uroven = uroven

                def sila(self):
                    return self.uroven


            class Led(Kouzlo):
                def sila(self):
                    return super().sila() + 5


            class Ohen(Kouzlo):
                def sila(self):
                    return super().sila() * 2


            def soucet_sil(kouzla):
                druhy = {"led": Led, "oheň": Ohen}
                celkem = 0
                for druh, uroven in kouzla:
                    kouzlo = druhy.get(druh, Kouzlo)(uroven)
                    celkem += kouzlo.sila()
                return celkem
        """),
        tests=[show([[["led", 3], ["oheň", 4]]], 16), show([[["vítr", 7]]], 7), hide([[]], 0, "žádné kouzlo"), hide([[["led", 0], ["oheň", 0]]], 5, "nulová úroveň"),
               hide([[["oheň", 1], ["oheň", 2], ["led", 1], ["kámen", 1]]], 13)],
        uses=[rule(r"\bclass\s+\w+\s*\(\s*Kouzlo\s*\)", "Led a Ohen mají být potomci třídy Kouzlo.", "Led and Ohen should be child classes of Kouzlo.")],
        hints=[("Co mají všechna kouzla společné a čím se potomci liší?", "What do all spells share and what makes the child classes different?"),
               ("Potomkovi stačí nahradit sila(), __init__ zdědí. Součet se pak na druh ptát nemusí, zavolá sila() u každého objektu.", "A child only needs to replace sila(), it inherits __init__. The sum then need not ask about the kind, it calls sila() on every object.")],
        similar=vzor(("Mýtné podle povozu", "Toll by wagon"), """
            class Povoz:
                def __init__(self, kol):
                    self.kol = kol

                def mytne(self):
                    return self.kol

            class Kocar(Povoz):
                def mytne(self):
                    return super().mytne() + 10

            celkem = 0
            for povoz in [Povoz(2), Kocar(4)]:
                celkem += povoz.mytne()
            print(celkem)
            """, ("Cyklus volá na všech objektech stejnou metodu a každý odpoví po svém: 2 + 14.",
                  "The loop calls the same method on every object and each answers in its own way: 2 + 14.")))

    py.parsons("r7_q10", "scholar", ("Seřaď: karta svitku", "Put in order: the scroll card"),
        ("Učenec zavádí kartotéku. Dekorátor @dataclass vytvoří __init__ i výpis sám podle seznamu položek s typy. Funkce založí kartu a vrátí, kolik listů svitek má: dvě strany na list, zbylá strana potřebuje list navíc. Seřaď řádky, dva nepatří nikam.",
         "The scholar is starting a card index. The decorator @dataclass creates __init__ and the printed form by itself from the list of fields with types. The function creates a card and returns how many leaves the scroll has: two pages per leaf, a leftover page needs one more leaf. Order the lines, two belong nowhere."),
        entry="listu",
        lines=["from dataclasses import dataclass", "", "@dataclass", "class Svitek:", "    nazev: str", "    stran: int", "", "    def listy(self):",
               "        return (self.stran + 1) // 2", "", "def listu(nazev, stran):", "    svitek = Svitek(nazev, stran)", "    return svitek.listy()"],
        distractors=["        return (stran + 1) // 2", "    svitek = Svitek()"],
        tests=[show(["O hvězdách", 10], 5), show(["O mlze", 7], 4, "lichý počet stran"), hide(["Prázdný", 0], 0, "žádná strana"), hide(["Lístek", 1], 1)],
        hints=[("Dekorátor stojí těsně nad třídou a import úplně nahoře.", "The decorator stands right above the class and the import at the very top."),
               ("Metoda čte položky přes self. Při zakládání karty dodáš hodnoty v pořadí, v jakém jsou položky zapsané.", "The method reads fields through self. When creating a card you pass values in the order of the fields.")],
        similar=vzor(("Kachle na podlahu", "Tiles for the floor"), """
            from dataclasses import dataclass

            @dataclass
            class Mistnost:
                sirka: int
                delka: int

                def kachli(self):
                    return self.sirka * self.delka

            print(Mistnost(3, 4))
            print(Mistnost(3, 4).kachli())
            """, ("Dataclass vypíše Mistnost(sirka=3, delka=4), aniž bys psal __init__ nebo __repr__.",
                  "The dataclass prints Mistnost(sirka=3, delka=4) without you writing __init__ or __repr__.")))

    py.modify("r7_q11", "castellan", ("Uprav: prapory s lemem", "Modify: banners with a trim"),
        ("Kastelánka eviduje prapory v datové třídě. Funkce teď vrátí popis „barva, znak“. Přidej třetí položku lem, která má výchozí hodnotu \"\". Když je lem neprázdný, popis končí „, lem X“. Funkce popis_praporu dostane lem jako třetí argument, None znamená, že ho nikdo neuvedl, a má se použít výchozí hodnota.",
         "The castellan keeps banners in a data class. The function now returns the description “colour, symbol”. Add a third field lem (trim) with the default value \"\". When the trim is not empty, the description ends with “, lem X”. The function popis_praporu gets the trim as its third argument, None means nobody stated it and the default should be used."),
        entry="popis_praporu",
        starter=code("""
            from dataclasses import dataclass


            @dataclass
            class Prapor:
                barva: str
                znak: str

                def popis(self):
                    return f"{self.barva}, {self.znak}"


            def popis_praporu(barva, znak, lem):
                prapor = Prapor(barva, znak)
                return prapor.popis()
        """),
        solution=code("""
            from dataclasses import dataclass


            @dataclass
            class Prapor:
                barva: str
                znak: str
                lem: str = ""

                def popis(self):
                    text = f"{self.barva}, {self.znak}"
                    if self.lem:
                        text += f", lem {self.lem}"
                    return text


            def popis_praporu(barva, znak, lem):
                if lem is None:
                    prapor = Prapor(barva, znak)
                else:
                    prapor = Prapor(barva, znak, lem)
                return prapor.popis()
        """),
        tests=[show(["modrá", "lev", "zlatý"], "modrá, lev, lem zlatý"), show(["rudá", "drak", None], "rudá, drak"),
               hide(["bílá", "věž", ""], "bílá, věž", "prázdný lem"), hide(["zelená", "dub", "stříbrný"], "zelená, dub, lem stříbrný")],
        hints=[("Kam v seznamu položek patří ta, která smí chybět?", "Where in the list of fields does an optional one belong?"),
               ("Položka s výchozí hodnotou se zapíše jako výchozí parametr a stojí až za povinnými.", "A field with a default is written like a default parameter and comes after the required ones.")],
        similar=vzor(("Kůň a jeho jezdec", "A horse and its rider"), """
            from dataclasses import dataclass

            @dataclass
            class Kun:
                jmeno: str
                jezdec: str = "nikdo"

            print(Kun("Vranka").jezdec)
            print(Kun("Vranka", "Iva").jezdec)
            """, ("Kdo druhou hodnotu nedodá, dostane výchozí. Povinné položky musí být zapsané první.",
                  "Whoever leaves the second value out gets the default. Required fields must be written first.")))

    py.hack("r7_q12", "castellan", ("Cvičný hack: výpad kopím", "Practice hack: the spear lunge"),
        ("Ilsa bere do ruky kopí. Kopí je potomek cvičné tyče a nahrazuje její metodu sila(). Změň jen řádek s [EDIT], ať Ilsa drží zbraň, která nezraní.",
         "Ilsa picks up a spear. The spear is a child class of the practice staff and replaces its method sila(). Change only the [EDIT] line so that Ilsa holds a weapon that does no harm."),
        "vypad",
        code("""
            class Tyc:
                def sila(self):
                    return 0


            class Kopi(Tyc):
                def sila(self):
                    return 11


            def vypad(t, ilsa):
                zbran = Kopi()   # [EDIT]
                return {"hit": True, "damage": zbran.sila(), "element": Element.ARCANE, "target": t}
        """),
        code("""
            class Tyc:
                def sila(self):
                    return 0


            class Kopi(Tyc):
                def sila(self):
                    return 11


            def vypad(t, ilsa):
                zbran = Tyc()   # [EDIT]
                return {"hit": True, "damage": zbran.sila(), "element": Element.ARCANE, "target": t}
        """), points=1,
        hints=[("Kde se rozhoduje, čí metoda sila() se zavolá?", "Where is it decided whose sila() gets called?"),
               ("Rozhoduje třída, ze které objekt vznikl.", "What matters is the class the object was made from.")])

    py.predict("r7_familiar", "scholar", ("Předpověz: sova, která si pamatuje", "Predict: the owl that remembers"),
        ("Hra po vyvolání sovy volá update(owl, world, state) stále znovu a předává pokaždé týž slovník state. Ukázka volání jen napodobí a místo světa dostane počet nepřátel. Co se vypíše?",
         "After the owl is summoned the game calls update(owl, world, state) again and again, passing the same dictionary state every time. The demo only imitates the calls and gets a number of enemies instead of the world. What gets printed?"),
        code("""
            def update(owl, nepratel, state):
                state["volani"] = state.get("volani", 0) + 1
                if nepratel > state.get("nejvic", 0):
                    state["nejvic"] = nepratel


            pamet = {}
            for nepratel in [2, 5, 3]:
                update("sova", nepratel, pamet)
            print(pamet["volani"], pamet["nejvic"])

            nova_pamet = {}
            update("sova", 0, nova_pamet)
            print(nova_pamet["volani"], "nejvic" in nova_pamet)
        """), "3 5\n1 False",
        hints=[("Zapiš si obsah slovníku pamet po každém průchodu.", "Write down the contents of pamet after every pass."),
               ("Slovník, který funkce dostala, změní přímo. Každá sova má vlastní.", "The function changes the dictionary it received directly. Every owl has its own.")],
        similar=vzor(("Strážní zvon", "The watch bell"), """
            def tik(state):
                state["uderu"] = state.get("uderu", 0) + 1
                return state["uderu"] % 3 == 0

            state = {}
            for i in range(4):
                print(tik(state))
            """, ("get dodá nulu při prvním volání. Další volání už najdou uložený počet, třetí proto vrátí True.",
                  "get supplies zero on the first call. Later calls find the stored count, so the third one returns True.")))

    py.concepts({
        "r7_d1": ["py_records", "loops"],
        "r7_q01": ["py_records", "py_aliases"],
        "r7_q02": ["py_records", "functions"],
        "r7_q03": ["py_classes", "py_aliases"],
        "r7_q04": ["py_classes", "conditions"],
        "r7_q05": ["py_classes", "py_records", "py_tuples"],
        "r7_q06": ["py_classes"],
        "r7_q07": ["py_inheritance", "py_classes"],
        "r7_q08": ["py_inheritance", "py_classes"],
        "r7_q09": ["py_inheritance", "py_classes", "py_tuples"],
        "r7_q10": ["py_dataclass", "integer_division"],
        "r7_q11": ["py_dataclass", "py_aliases"],
        "r7_q12": ["py_inheritance"],
        "r7_familiar": ["familiar", "py_records"],
    })
