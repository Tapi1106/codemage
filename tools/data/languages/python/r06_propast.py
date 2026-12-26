"""Python, oblast 6: Propast Ozvěn. Sdílené odkazy, kopie, None a is, n-tice a rozbalení."""
from kit import changed, code, hide, io, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.demo("r6_d1", "warden", ("Ukázka: dvě jména, jedna ozvěna", "Demo: two names, one echo"),
        ("Vesna zavolá do propasti a ozvěna vrátí totéž slovo. Přiřazení b = a seznam nekopíruje, jen mu dá druhé jméno. Operátor is se ptá, zda jde o tentýž objekt, == porovnává obsah. Spusť ukázku a sleduj, kdy se změní oba výpisy.",
         "Vesna calls into the abyss and the echo returns the same word. The assignment b = a does not copy a list, it only gives it a second name. The operator is asks whether it is the same object, == compares contents. Run the demo and watch when both lines change."),
        code("""
            lana = ["konopné", "kožené"]
            ozvena = lana
            opis = lana.copy()

            ozvena.append("hedvábné")
            print("lana:", lana)
            print("ozvena:", ozvena)
            print("opis:", opis)

            print("ozvena is lana:", ozvena is lana)
            print("opis is lana:", opis is lana)
            opis.append("hedvábné")
            print("opis == lana:", opis == lana)
        """))

    py.predict("r6_q01", "lamplighter", ("Předpověz: řada světel", "Predict: a row of lights"),
        ("Lampář si řadu světel zapsal třikrát. Dvě jména patří témuž seznamu, třetí vzniklo řezem [:], a ten vytváří nový seznam. Co se vypíše?",
         "The lamplighter wrote down the row of lights three times. Two names belong to the same list, the third came from the slice [:], which makes a new list. What gets printed?"),
        code("""
            rada = [5, 8]
            stejna = rada
            jina = rada[:]
            stejna.append(3)
            jina[0] = 1
            print(rada)
            print(jina)
            print(stejna is rada, jina is rada)
        """), "[5, 8, 3]\n[1, 8]\nTrue False",
        hints=[("Spočítej, kolik seznamů opravdu vzniklo.", "Count how many lists were really created."),
               ("Změna přes jedno jméno je vidět i přes druhé, pokud obě patří témuž seznamu.", "A change made through one name is visible through the other when both belong to the same list.")],
        similar=vzor(("Dva zápisníky", "Two notebooks"), """
            prvni = ["mlha"]
            druhy = prvni
            treti = prvni[:]
            druhy.append("vítr")
            print(len(prvni), len(treti))
            """, ("druhy je jen jiné jméno pro prvni, proto má první seznam dva prvky. treti je samostatná kopie s jedním prvkem.",
                  "druhy is just another name for prvni, so the first list has two items. treti is a separate copy with one item.")))

    py.write("r6_q02", "cartographer", ("Napiš: mapa pro výpravu", "Write: a map for the expedition"),
        ("Kartograf vydává výpravám vlastní mapy. Funkce dostane seznam míst, nové místo a pozici. Vrátí nový seznam, ve kterém je místo vložené na danou pozici. Kartografův originál musí zůstat, jak byl. Pozice je vždy od 0 do počtu míst, takže nové místo smí přijít i na konec.",
         "The cartographer issues each expedition its own map. The function receives a list of places, a new place and a position. It returns a new list with the place inserted at that position. The cartographer's original must stay as it was. The position is always from 0 to the number of places, so the new place may also go to the end."),
        entry="nova_mapa",
        starter=code("""
            def nova_mapa(mapa, misto, pozice):
                pass
        """),
        solution=code("""
            def nova_mapa(mapa, misto, pozice):
                nova = mapa.copy()
                nova.insert(pozice, misto)
                return nova
        """),
        tests=[show([["brána", "most"], "studna", 1], ["brána", "studna", "most"]),
               changed([["brána", "most"], "studna", 1], [["brána", "most"], "studna", 1]),
               hide([["brána"], "jeskyně", 1], ["brána", "jeskyně"], "místo na konci"),
               hide([[], "tábor", 0], ["tábor"], "prázdná mapa"),
               changed([["most", "věž"], "most", 0], [["most", "věž"], "most", 0], False)],
        hints=[("Které jméno smíš měnit, aby originál zůstal beze změny?", "Which name may you change so that the original stays the same?"),
               ("Nejdřív potřebuješ samostatný seznam se stejným obsahem, teprve do něj vkládej. Seznam má metodu insert(pozice, prvek).", "First you need a separate list with the same contents, only then insert into it. A list has the method insert(position, item).")],
        similar=vzor(("Seznam bez prvního", "A list without the first item"), """
            def bez_prvniho(fronta):
                zbytek = fronta.copy()
                zbytek.pop(0)
                return zbytek
            """, ("Mění se jen kopie. Kdo funkci zavolal, najde svůj seznam celý.",
                  "Only the copy changes. Whoever called the function still has the whole list.")))

    py.parsons("r6_q03", "cartographer", ("Seřaď: nejvyšší římsa", "Put in order: the highest ledge"),
        ("Kartograf má římsy zapsané jako dvojice (jméno, výška). Funkce vrátí dvojici s nejvyšší římsou, při shodě tu dřívější. Pro prázdný seznam vrátí None. Seřaď řádky, dva do funkce nepatří.",
         "The cartographer records ledges as pairs (name, height). The function returns the pair with the highest ledge, the earlier one on a tie. For an empty list it returns None. Order the lines, two do not belong."),
        entry="nejvyssi",
        lines=["def nejvyssi(rimsy):", "    nejlepsi = None", "    for jmeno, vyska in rimsy:",
               "        if nejlepsi is None or vyska > nejlepsi[1]:", "            nejlepsi = (jmeno, vyska)", "    return nejlepsi"],
        distractors=["        if vyska > nejlepsi[1]:", "    for rimsa in jmeno, vyska:"],
        tests=[show([[["Orlí", 40], ["Mlžná", 65], ["Suchá", 12]]], ["Mlžná", 65]), show([[]], None, "žádná římsa"),
               hide([[["Levá", 30], ["Pravá", 30]]], ["Levá", 30], "stejná výška"), hide([[["Dno", 0]]], ["Dno", 0], "nulová výška")],
        hints=[("Co má proměnná nejlepsi, než funkce uvidí první římsu?", "What does nejlepsi hold before the function sees the first ledge?"),
               ("Na None se nejde ptát indexem. Podmínka musí nejdřív ověřit, že už nějaká dvojice existuje.", "You cannot index None. The condition must first check that a pair already exists.")],
        similar=vzor(("Nejkratší jméno", "The shortest name"), """
            def nejkratsi(lide):
                vysledek = None
                for jmeno, vek in lide:
                    if vysledek is None or len(jmeno) < len(vysledek):
                        vysledek = jmeno
                return vysledek
            """, ("Hlavička cyklu rozbalí každou dvojici rovnou do dvou jmen. None na začátku znamená, že ještě nic nemáme.",
                  "The loop header unpacks every pair straight into two names. None at the start means we have nothing yet.")))

    py.fix("r6_q04", "lamplighter", ("Oprav: zhasnutá není ztracená", "Fix: dark does not mean missing"),
        ("Lampář zapisuje sílu plamene. None znamená, že na háku žádná lampa nevisí, 0 znamená, že visí, ale nesvítí. Funkce má vrátit „chybí“, „zhasnutá“, nebo „svítí“. Zhasnuté lampy teď hlásí jako chybějící. Oprav ji.",
         "The lamplighter records the strength of a flame. None means there is no lamp on the hook, 0 means it hangs there but gives no light. The function should return “chybí” (missing), “zhasnutá” (dark) or “svítí” (lit). Right now it reports dark lamps as missing. Fix it."),
        entry="stav_lampy",
        starter=code("""
            def stav_lampy(plamen):
                if not plamen:
                    return "chybí"
                if plamen == 0:
                    return "zhasnutá"
                return "svítí"
        """),
        solution=code("""
            def stav_lampy(plamen):
                if plamen is None:
                    return "chybí"
                if plamen == 0:
                    return "zhasnutá"
                return "svítí"
        """),
        tests=[show([None], "chybí"), show([0], "zhasnutá"), show([7], "svítí"), hide([1], "svítí", "slabý plamen"), hide([0.5], "svítí", "sotva doutná")],
        hints=[("Pro které hodnoty je podmínka not plamen pravdivá?", "For which values is the condition not plamen true?"),
               ("Nula i None platí jako nepravda. Ptej se přesně na None.", "Both zero and None count as false. Ask for None exactly.")],
        similar=vzor(("Prázdný vzkaz", "An empty message"), """
            def popis(vzkaz):
                if vzkaz is None:
                    return "nepřišel"
                if vzkaz == "":
                    return "prázdný"
                return "k přečtení"
            """, ("Prázdný text je také nepravda, ale není to None. Operátor is tyto dva případy rozliší.",
                  "An empty text is false as well, but it is not None. The operator is tells the two cases apart.")))

    py.write("r6_q05", "collector", ("Napiš: první volné místo", "Write: the first free slot"),
        ("Sběratel má polici jako seznam. None je volné místo, cokoli jiného je uložená věc, i nula nebo prázdný štítek. Vrať index prvního volného místa. Když volné místo není, vrať None.",
         "The collector's shelf is a list. None is a free slot, anything else is a stored item, even a zero or an empty label. Return the index of the first free slot. When no slot is free, return None."),
        entry="volne_misto",
        starter=code("""
            def volne_misto(police):
                pass
        """),
        solution=code("""
            def volne_misto(police):
                for i in range(len(police)):
                    if police[i] is None:
                        return i
                return None
        """),
        tests=[show([["klíč", None, "mapa", None]], 1), show([["klíč", "mapa"]], None), hide([[None]], 0, "hned první místo"),
               hide([[0, "", None]], 2, "nula a prázdný štítek"), hide([[]], None, "prázdná police")],
        hints=[("Která hodnota znamená volné místo a které jí jsou jen podobné?", "Which value means a free slot and which ones only resemble it?"),
               ("Jakmile místo najdeš, můžeš skončit. Že žádné není, víš teprve po projití celé police.", "Once you find a slot you can stop. You know there is none only after checking the whole shelf.")],
        similar=vzor(("Kolik odpovědí chybí", "How many answers are missing"), """
            def chybejici(odpovedi):
                pocet = 0
                for odpoved in odpovedi:
                    if odpoved is None:
                        pocet += 1
                return pocet
            """, ("Odpověď 0 je platná, proto se podmínka ptá na None přes is.",
                  "The answer 0 is valid, so the condition asks for None with is.")))

    py.predict("r6_q06", "forger", ("Předpověz: co kovářka opravdu změnila", "Predict: what the smith really changed"),
        ("Funkce dostane stejný seznam, jaký má volající. Změna seznamu je tedy vidět venku. Nové přiřazení do parametru ale jen přelepí štítek uvnitř funkce. Co se vypíše?",
         "A function receives the very list the caller has. A change to the list is therefore visible outside. A new assignment to the parameter only moves the label inside the function. What gets printed?"),
        code("""
            def prikuj(kov):
                kov.append("hrot")

            def vymen(kov):
                kov = ["meč"]
                kov.append("jílec")

            zelezo = ["prut"]
            prikuj(zelezo)
            vymen(zelezo)
            print(zelezo)
            print(prikuj(zelezo))
            print(len(zelezo))
        """), "['prut', 'hrot']\nNone\n3",
        hints=[("Která z funkcí mění předaný seznam a která jen své místní jméno?", "Which function changes the list it was given and which only its own local name?"),
               ("Funkce bez return vrací None, i když předtím něco změnila.", "A function without return gives back None, even when it changed something first.")],
        similar=vzor(("Přejmenovaný džbán", "A relabelled jug"), """
            def dolij(dzban):
                dzban = dzban + ["voda"]

            muj = ["víno"]
            dolij(muj)
            print(muj)
            """, ("Výraz dzban + [\"voda\"] vytvoří nový seznam a jméno dzban patří od té chvíle jemu. Volající má pořád původní.",
                  "The expression dzban + [\"voda\"] builds a new list and the name dzban belongs to it from then on. The caller still has the original.")))

    py.fix("r6_q07", "forger", ("Oprav: police, která se plní celá", "Fix: the rack that fills up at once"),
        ("Kovářka má stojan s několika policemi, na každé je stejný počet volných míst (0). Funkce má položit ingot (1) na jedno místo a vrátit celý stojan. Ingot se ale objeví na všech policích. Oprav stavbu stojanu.",
         "The smith has a rack with several shelves, each with the same number of free slots (0). The function should put an ingot (1) in one slot and return the whole rack. The ingot shows up on every shelf though. Fix the way the rack is built."),
        entry="poloz_ingot",
        starter=code("""
            def poloz_ingot(polic, mist, police, misto):
                stojan = [[0] * mist] * polic
                stojan[police][misto] = 1
                return stojan
        """),
        solution=code("""
            def poloz_ingot(polic, mist, police, misto):
                stojan = []
                for i in range(polic):
                    stojan.append([0] * mist)
                stojan[police][misto] = 1
                return stojan
        """),
        tests=[show([2, 3, 0, 1], [[0, 1, 0], [0, 0, 0]]), show([3, 1, 2, 0], [[0], [0], [1]]),
               hide([1, 2, 0, 0], [[1, 0]], "jediná police"), hide([3, 2, 1, 1], [[0, 0], [0, 1], [0, 0]])],
        hints=[("Kolik různých seznamů pro police v paměti opravdu je?", "How many different shelf lists are there really?"),
               ("Násobení seznamu zopakuje odkazy na tytéž prvky. Pro každou polici musí vzniknout nový seznam.", "Multiplying a list repeats references to the same items. Every shelf needs a list created anew.")],
        similar=vzor(("Prázdné košíky", "Empty baskets"), """
            def kosiky(pocet):
                vysledek = []
                for i in range(pocet):
                    vysledek.append([])
                vysledek[0].append("jablko")
                return vysledek
            """, ("Každý průchod cyklem vytvoří nový prázdný seznam, takže jablko je jen v prvním košíku.",
                  "Every pass of the loop creates a new empty list, so the apple is only in the first basket.")))

    py.program("r6_q08", "cartographer", ("Napiš program: výřez mapy", "Write a program: the map frame"),
        ("Kartograf chce co nejmenší obdélník, do kterého se vejdou všechny jeho body. Napiš celý program. První input() přečte počet bodů, každý další řádek jsou dvě celá čísla x a y oddělená mezerou. Přes print vypiš na jeden řádek nejmenší x, nejmenší y, největší x a největší y, oddělené mezerou. Souřadnice můžou být i záporné. Když žádný bod není, vypiš „prázdná mapa“. Jak body projdeš, je na tobě.",
         "The cartographer wants the smallest rectangle that holds all the points. Write a whole program. The first input() reads the number of points, every further line holds two whole numbers x and y separated by a space. With print show on one line the smallest x, smallest y, largest x and largest y, separated by spaces. Coordinates may be negative. When there are no points, print “prázdná mapa”. How you go through the points is up to you."),
        starter=code("""
            pocet = int(input())
        """),
        solution=code("""
            def vyrez(body):
                if not body:
                    return None
                vlevo, dole = body[0]
                vpravo, nahore = body[0]
                for x, y in body:
                    vlevo = min(vlevo, x)
                    vpravo = max(vpravo, x)
                    dole = min(dole, y)
                    nahore = max(nahore, y)
                return vlevo, dole, vpravo, nahore


            pocet = int(input())
            body = []
            for _ in range(pocet):
                x, y = input().split()
                body.append((int(x), int(y)))

            ramec = vyrez(body)
            if ramec is None:
                print("prázdná mapa")
            else:
                vlevo, dole, vpravo, nahore = ramec
                print(vlevo, dole, vpravo, nahore)
        """),
        tests=[io("3\n2 5\n4 1\n3 9\n", "2 1 4 9\n"), io("1\n7 7\n", "7 7 7 7\n"),
               io("2\n-3 -8\n-1 -2\n", "-3 -8 -1 -2\n", False), io("0\n", "prázdná mapa\n", False),
               io("2\n5 0\n0 5\n", "0 0 5 5\n", False), io("2\n10 9\n9 10\n", "9 9 10 10\n", False)],
        hints=[("Rozděl program na dvě části: načíst body do seznamu dvojic a pak v něm najít meze. Bezpečný začátek porovnávání je první skutečný bod.", "Split the program in two: read the points into a list of pairs, then find the limits in it. The first real point is a safe start for comparing."),
               ("Řádek rozbalíš zápisem x, y = input().split(), obě části ale převeď přes int. Meze upravují min a max a print(a, b, c, d) oddělí hodnoty mezerou sám.", "x, y = input().split() unpacks a line, but convert both parts with int. min and max adjust the limits and print(a, b, c, d) puts spaces between the values by itself.")],
        similar=vzor(("Nejnižší a nejvyšší cena", "The lowest and highest price"), """
            def rozpeti(ceny):
                if not ceny:
                    return None
                nejmene = nejvice = ceny[0]
                for cena in ceny:
                    nejmene = min(nejmene, cena)
                    nejvice = max(nejvice, cena)
                return nejmene, nejvice
            """, ("Čárka za return vytvoří n-tici. První cena slouží jako začátek pro obě hledané hodnoty.",
                  "The comma after return builds a tuple. The first price is the starting value for both results.")))

    py.modify("r6_q09", "forger", ("Uprav: výdej bez ztrát", "Modify: hand out without losses"),
        ("Kovářka vydává ingoty zepředu skladu. Funkce teď vrátí vydané kusy, ale volajícímu je přitom ze seznamu odebere a při velkém požadavku spadne. Uprav ji tak, aby vrátila dvojici: vydané kusy a co ve skladu zbude. Původní seznam se měnit nesmí. Když se žádá víc, než je, vydej všechno.",
         "The smith hands out ingots from the front of the store. The function returns the pieces, but it also removes them from the caller's list and crashes on a big request. Change it to return a pair: the pieces handed out and what remains. The original list must not change. When more is requested than available, hand out everything."),
        entry="vydej",
        starter=code("""
            def vydej(sklad, kolik):
                vydane = []
                for i in range(kolik):
                    vydane.append(sklad.pop(0))
                return vydane
        """),
        solution=code("""
            def vydej(sklad, kolik):
                return sklad[:kolik], sklad[kolik:]
        """),
        tests=[show([["měď", "cín", "ocel"], 2], [["měď", "cín"], ["ocel"]]), changed([["měď", "cín", "ocel"], 2], [["měď", "cín", "ocel"], 2]),
               show([["ocel"], 5], [["ocel"], []], "málo ingotů"), hide([["měď", "cín"], 0], [[], ["měď", "cín"]], "nic se nevydá"),
               hide([[], 3], [[], []], "prázdný sklad")],
        hints=[("Který příkaz teď mění seznam volajícího?", "Which statement currently changes the caller's list?"),
               ("Řez vytvoří nový seznam a konec za posledním prvkem mu nevadí. Funkce může vrátit dvě hodnoty oddělené čárkou.", "A slice makes a new list and does not mind an end past the last item. A function can return two values separated by a comma.")],
        similar=vzor(("Půlka fronty", "Half of the queue"), """
            def rozdel(fronta):
                stred = len(fronta) // 2
                return fronta[:stred], fronta[stred:]
            """, ("Oba řezy jsou nové seznamy. Volající si je rozbalí: prvni, druha = rozdel(lide).",
                  "Both slices are new lists. The caller unpacks them: prvni, druha = rozdel(lide).")))

    py.predict("r6_q10", "collector", ("Předpověz: přesýpání truhel", "Predict: swapping the chests"),
        ("Python nejdřív spočítá celou pravou stranu a teprve pak hodnoty rozdá jménům vlevo. Hvězdička posbírá, co zbylo, do seznamu. Co se vypíše?",
         "Python first evaluates the whole right side and only then hands the values to the names on the left. The star collects what is left into a list. What gets printed?"),
        code("""
            truhla = ("mapa", 3, "klíč")
            vec, kusy, dalsi = truhla
            kusy, dalsi = dalsi, kusy
            print(kusy, dalsi)

            prvni, *zbytek = [4, 5, 6]
            print(prvni, zbytek)
            print(truhla)
        """), "klíč 3\n4 [5, 6]\n('mapa', 3, 'klíč')",
        hints=[("Zapiš si hodnoty kusy a dalsi těsně před prohozením.", "Write down kusy and dalsi right before the swap."),
               ("Rozbalení vytvoří nová jména. Samotná n-tice zůstane, jaká byla.", "Unpacking creates new names. The tuple itself stays as it was.")],
        similar=vzor(("Kolečko tří", "A circle of three"), """
            a, b, c = 1, 2, 3
            a, b, c = b, c, a
            print(a, b, c)
            """, ("Pravá strana je (2, 3, 1) ještě předtím, než se cokoli přiřadí. Proto není potřeba pomocná proměnná.",
                  "The right side is (2, 3, 1) before anything is assigned. That is why no helper variable is needed.")))

    py.write("r6_q11", "collector", ("Napiš: soupis nálezů", "Write: the record of finds"),
        ("Sběratel si nálezy píše jako dvojice (název, kusů). U některých kusy nikdo nespočítal, tam je None. Funkce vrátí trojici: součet známých kusů, název nálezu s největším známým počtem (při shodě dřívější) a kolik nálezů čeká na spočítání. Když žádný počet neznáš, je název None. Nula je známý počet.",
         "The collector writes finds as pairs (name, pieces). Some were never counted and hold None. The function returns three values: the sum of known pieces, the name of the find with the largest known count (the earlier one on a tie) and how many finds still wait to be counted. When no count is known, the name is None. Zero is a known count."),
        entry="soupis",
        starter=code("""
            def soupis(nalezy):
                pass
        """),
        solution=code("""
            def soupis(nalezy):
                celkem = 0
                nejvic = None
                jmeno_nejvic = None
                nespocitane = 0
                for jmeno, kusy in nalezy:
                    if kusy is None:
                        nespocitane += 1
                        continue
                    celkem += kusy
                    if nejvic is None or kusy > nejvic:
                        nejvic = kusy
                        jmeno_nejvic = jmeno
                return celkem, jmeno_nejvic, nespocitane
        """),
        tests=[show([[["mince", 12], ["střepy", None], ["korálky", 30]]], [42, "korálky", 1]),
               show([[["střepy", None]]], [0, None, 1], "nic není spočítané"),
               hide([[["kosti", 0], ["prsteny", None]]], [0, "kosti", 1], "nula je známý počet"),
               hide([[]], [0, None, 0], "žádný nález"), hide([[["a", 5], ["b", 5]]], [10, "a", 0], "shoda")],
        hints=[("Rozděl si práci: co udělá řádek s None a co řádek s číslem?", "Split the work: what should a row with None do and what a row with a number?"),
               ("Největší počet začíná jako neznámý. První známé číslo ho nastaví, i když je to nula.", "The largest count starts as unknown. The first known number sets it, even if it is zero.")],
        similar=vzor(("Měření teploty", "Temperature readings"), """
            def teploty(mereni):
                soucet = 0
                platnych = 0
                for hodina, teplota in mereni:
                    if teplota is not None:
                        soucet += teplota
                        platnych += 1
                return soucet, platnych
            """, ("Test is not None propustí i nulu. Funkce pak vrátí obě počítadla najednou jako n-tici.",
                  "The test is not None lets zero through. The function then returns both counters at once as a tuple.")))

    py.hack("r6_q12", "warden", ("Cvičný hack: propad", "Practice hack: the sinkhole"),
        ("Vesna pod tebou otevře jámu, která zraní tolik, kolik je hluboká. Kouzlo jámu sice zasype, ale jen na kopii. Změň pouze řádek s [EDIT], ať se zasype ta skutečná.",
         "Vesna opens a pit under you that hurts as much as it is deep. The spell does fill it in, but only on a copy. Change only the [EDIT] line so that the real one gets filled."),
        "propad",
        code("""
            def propad(t, vesna):
                jama = [12]
                stopa = jama[:]   # [EDIT]
                stopa[0] = 0
                return {"hit": True, "damage": jama[0], "element": Element.EARTH, "target": t}
        """),
        code("""
            def propad(t, vesna):
                jama = [12]
                stopa = jama   # [EDIT]
                stopa[0] = 0
                return {"hit": True, "damage": jama[0], "element": Element.EARTH, "target": t}
        """), points=3,
        hints=[("Kolik seznamů v kouzle vznikne?", "How many lists does the spell create?"),
               ("Dvě jména téhož seznamu uvidí stejnou změnu. Řez jim to překazí.", "Two names of one list see the same change. The slice prevents that.")])

    py.concepts({
        "r6_d1": ["py_aliases", "arrays"],
        "r6_q01": ["py_aliases", "py_slices"],
        "r6_q02": ["py_aliases", "arrays"],
        "r6_q03": ["py_tuples", "py_aliases"],
        "r6_q04": ["py_aliases", "conditions"],
        "r6_q05": ["py_aliases", "loops"],
        "r6_q06": ["py_aliases", "functions"],
        "r6_q07": ["py_aliases", "loops"],
        "r6_q08": ["py_tuples", "loops"],
        "r6_q09": ["py_tuples", "py_slices", "py_aliases"],
        "r6_q10": ["py_tuples"],
        "r6_q11": ["py_tuples", "py_aliases", "loops"],
        "r6_q12": ["py_aliases"],
    })
