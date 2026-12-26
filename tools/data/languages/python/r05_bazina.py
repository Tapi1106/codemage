"""Python, oblast 5: Bažina Seznamů. Seznamy, indexy, metody textu, split a join a řezy. Od této oblasti dává hra jen hlavičku."""
from kit import code, hide, io, show


def fill(py):
    soucet = (("Kolik grošů v měšci", "Coins in the purse"), code("""
        def grose(mesec):
            celkem = 0
            for mince in mesec:
                celkem += mince
            return celkem
    """), ("for projde seznam prvek po prvku. Pro [2, 5, 1] vyjde 8 a pro prázdný seznam 0.",
           "for walks a list item by item. For [2, 5, 1] it gives 8 and for an empty list 0."))
    nej = (("Nejkratší cesta", "The shortest road"), code("""
        def nejkratsi(cesty):
            nej = min(cesty)
            return [nej, cesty.index(nej)]
    """), ("min najde nejmenší prvek a index řekne, na kterém místě stojí poprvé. Pro [7, 3, 9, 3] je to [3, 1].",
           "min finds the smallest item and index tells where it first stands. For [7, 3, 9, 3] that is [3, 1]."))
    slova = (("Jména na P", "Names starting with P"), code("""
        def pocet_p(jmena):
            pocet = 0
            for jmeno in jmena:
                if jmeno.startswith("p"):
                    pocet += 1
            return pocet
    """), ("startswith odpoví, zda text začíná daným kusem. Prázdný text nezačíná žádným písmenem.",
           "startswith tells whether a text begins with a given piece. An empty text begins with no letter."))
    rez = (("Konec řady", "The end of the row"), code("""
        def posledni_dva(hodnoty):
            return hodnoty[-2:]
    """), ("Řez od -2 do konce vrátí poslední dva prvky. U kratšího seznamu vrátí, co má.",
           "A slice from -2 to the end returns the last two items. For a shorter list it returns what there is."))
    dvojity = (("Vzdálenosti na mapě", "Distances on a map"), code("""
        def nad(mapa, hranice):
            pocet = 0
            for radek in mapa:
                for misto in radek:
                    if misto > hranice:
                        pocet += 1
            return pocet
    """), ("Vnější cyklus bere celé řádky, vnitřní jednotlivá čísla v řádku.",
           "The outer loop takes whole rows, the inner one single numbers in the row."))

    py.demo("r5_d1", "witch", ("Ukázka: řady hodnot", "Demo: rows of values"),
        ("Runa ti ukáže seznam: mnoho hodnot pod jedním jménem. Prvky se číslují od nuly. append přidá na konec, len "
         "spočítá prvky. Spusť ukázku a v panelu proměnných sleduj, jak se seznam mění.",
         "Runa shows you a list: many values under one name. Items are numbered from zero. append adds to the end and "
         "len counts the items. Run it and watch the list change in the variables panel."),
        code("""
            zaby = [3, 1, 4]
            print(zaby[0])
            zaby.append(7)
            print(zaby)
            print(len(zaby))

            for zaba in zaby:
                print(zaba * 2)
        """))

    py.predict("r5_q01", "witch", ("Předpověz: čtyři lahvičky", "Predict: four vials"),
        ("Runa má na polici čtyři lahvičky lektvaru. Pozor, první z nich má index 0 a poslední se dá vzít i jako -1. "
         "Co se vypíše?",
         "Runa has four potion vials on a shelf. Mind that the first has index 0 and the last can be taken as -1. "
         "What does it print?"),
        code("""
            lahvicky = [5, 8, 2, 9]
            print(lahvicky[0])
            print(lahvicky[-1])
            print(len(lahvicky))

            lahvicky.append(7)
            print(lahvicky[1] + lahvicky[4])
        """), "5\n9\n4\n15",
        hints=[("Index 1 je druhá lahvička, ne první.", "Index 1 is the second vial, not the first."),
               ("Po append je seznam o jeden delší a nový prvek je na konci.", "After append the list is one longer and the new item is at the end.")],
        similar=soucet)

    py.write("r5_q02", "fisher", ("Napiš: váha úlovku", "Write: the weight of the catch"),
        ("Rybář vytáhl síť plnou ryb, ale kolik jich je, se pokaždé liší. Vrať součet jejich váh. Síť může být i prázdná.",
         "The fisher pulled up a net full of fish, but the count differs every time. Return the total of their weights. "
         "The net may be empty."),
        entry="ulovek",
        starter=code("""
            def ulovek(ryby):
                pass
        """),
        solution=code("""
            def ulovek(ryby):
                return sum(ryby)
        """),
        tests=[show([[3, 5, 2]], 10), show([[7]], 7), hide([[]], 0, "prázdná síť"), hide([[1, 1, 1, 1, 1]], 5), hide([[-4, 4]], 0, "záporná váha")],
        hints=[("Projdi seznam a přičítej, nebo použij vestavěnou funkci na součet.", "Walk the list and add, or use the built-in for totals."),
               ("Pro prázdnou síť musí vyjít nula.", "An empty net must give zero.")],
        scene=("Rybář zváží síť: úlovek váží {result} liber.", "The fisher weighs the net: the catch weighs {result} pounds.",
               "Váha ukáže {result} a rybář si protírá oči.", "The scales show {result} and the fisher rubs their eyes."),
        similar=soucet)

    py.write("r5_q03", "fisher", ("Napiš: největší ryba", "Write: the biggest fish"),
        ("Rybář chce znát svou největší rybu a kolikátá v síti byla. Vrať seznam [váha, index]. Váhy mohou být "
         "i záporné. Síť není prázdná a při shodě rozhoduje první.",
         "The fisher wants to know the biggest fish and where it lay in the net. Return the list [weight, index]. The weights "
         "may be negative too. The net is not empty and on a tie the first one wins."),
        entry="nejvetsi",
        starter=code("""
            def nejvetsi(ryby):
                pass
        """),
        solution=code("""
            def nejvetsi(ryby):
                nej = max(ryby)
                return [nej, ryby.index(nej)]
        """),
        tests=[show([[3, 9, 4]], [9, 1]), show([[12, 2]], [12, 0]), hide([[-7, -3, -9]], [-3, 1], "záporné váhy"),
               hide([[5]], [5, 0], "jediná ryba"), hide([[4, 8, 8]], [8, 1], "dvě stejné největší")],
        hints=[("Nejdřív zjisti největší váhu a potom se zeptej, kde je.", "First find the biggest weight, then ask where it is."),
               ("Metoda index vrátí první místo hodnoty v seznamu.", "The index method returns the first place of a value in a list.")],
        scene=("Rybář položí na prkno rybu o váze a pořadí {result}.", "The fisher lays out the fish of weight and place {result}.",
               "Rybář ukazuje {result} a ostatní se smějí.", "The fisher shows {result} and the others laugh."),
        similar=nej)

    py.fix("r5_q04", "trader", ("Oprav: pytel navíc", "Fix: one sack too many"),
        ("Obchodník váží pytle bylin, ale kouzlo sáhne pro pytel, který neexistuje, a bažina ho spolkne (IndexError). "
         "Najdi jediný špatný kus.",
         "The trader weighs sacks of herbs, but the spell reaches for a sack that is not there and the swamp swallows it "
         "(IndexError). Find the single bad bit."),
        entry="pytle",
        starter=code("""
            def pytle(vahy):
                celkem = 0
                for i in range(len(vahy) + 1):
                    celkem += vahy[i]
                return celkem
        """),
        solution=code("""
            def pytle(vahy):
                celkem = 0
                for i in range(len(vahy)):
                    celkem += vahy[i]
                return celkem
        """),
        tests=[show([[2, 3, 5]], 10), show([[8]], 8), hide([[]], 0, "žádné pytle"), hide([[1, 1, 1, 1]], 4)],
        hints=[("Kolik indexů má seznam o třech prvcích a jaký je poslední?", "How many indexes does a list of three items have, and which is the last?"),
               ("range už sám horní mez vynechá.", "range already leaves out the upper bound.")],
        similar=soucet)

    py.write("r5_q05", "trader", ("Napiš: bylinkový katalog", "Write: the herb catalogue"),
        ("Obchodník má seznam bylin a chce z něj opsat do nového seznamu jen ty, které začínají určitým písmenem, ve stejném "
         "pořadí. Vrať ten nový seznam. Některé štítky jsou prázdné, na ty pozor.",
         "The trader has a list of herbs and wants to copy into a new list only those that start with a given letter, in the "
         "same order. Return the new list. Some labels are empty, mind those."),
        entry="bylinky",
        starter=code("""
            def bylinky(jmena, pismeno):
                pass
        """),
        solution=code("""
            def bylinky(jmena, pismeno):
                vybrane = []
                for jmeno in jmena:
                    if jmeno.startswith(pismeno):
                        vybrane.append(jmeno)
                return vybrane
        """),
        tests=[show([["mata", "meduňka", "sporýš"], "m"], ["mata", "meduňka"]), show([["sléz", "máta"], "s"], ["sléz"]),
               hide([["", "máta", ""], "m"], ["máta"], "prázdné štítky"), hide([[], "m"], [], "prázdný katalog"),
               hide([["Máta", "měsíček"], "m"], ["měsíček"], "velké písmeno je jiné"), hide([["sléz"], "m"], [], "žádná shoda")],
        hints=[("Začni prázdným seznamem [] a vyhovující jména do něj po jednom přidávej metodou append.", "Start with an empty list [] and add the matching names one by one with append."),
               ("Začátek textu ověří jmeno.startswith(pismeno). Prázdný text nemá první písmeno, proto se neptej na index 0.", "jmeno.startswith(pismeno) checks how a text starts. An empty text has no first letter, so do not ask for index 0.")],
        scene=("Obchodník opíše do katalogu: {result}.", "The trader copies into the catalogue: {result}.",
               "Obchodník opsal {result} a v pytli je to jinak.", "The trader copied {result} and the sack disagrees."),
        similar=slova)

    py.predict("r5_q06", "runesmith", ("Předpověz: runa kosti", "Predict: the rune of bone"),
        ("Runař vyrývá do kamene slovo a pak připíše ještě jedno písmeno. Text se dá prodloužit spojením +. Co se vypíše?",
         "The runesmith carves a word into stone and then adds one more letter. A text grows by joining with +. What does it print?"),
        code("""
            slovo = "kos"
            slovo += "t"
            print(slovo)
            print(len(slovo))
            print(slovo.upper())
            print(slovo[0] + slovo[-1])
        """), "kost\n4\nKOST\nkt",
        hints=[("Po připojení má text o znak víc.", "After joining the text has one more character."),
               ("Index -1 je poslední znak.", "Index -1 is the last character.")],
        similar=slova)

    py.write("r5_q07", "runesmith", ("Napiš: zrcadlová runa", "Write: the mirror rune"),
        ("Runy na hladině bažiny se zrcadlí. Vrať slovo pozpátku. Řez s krokem -1 projde text od konce.",
         "Runes mirror on the swamp's surface. Return the word backwards. A slice with step -1 walks a text from the end."),
        entry="zrcadlo",
        starter=code("""
            def zrcadlo(s):
                pass
        """),
        solution=code("""
            def zrcadlo(s):
                return s[::-1]
        """),
        tests=[show(["runa"], "anur"), show(["mech"], "hcem"), hide([""], "", "prázdný text"), hide(["a"], "a", "jeden znak"), hide(["oko"], "oko")],
        hints=[("Řez má tři části: začátek, konec a krok.", "A slice has three parts: start, stop and step."),
               ("Vynech začátek i konec a nastav záporný krok.", "Leave out start and stop and set a negative step.")],
        scene=("Voda odrazí {0} a ukáže {result}.", "The water reflects {0} and shows {result}.",
               "Hladina ukáže {result} a runa praskne.", "The surface shows {result} and the rune cracks."),
        similar=rez)

    py.fix("r5_q08", "runesmith", ("Oprav: runa tam i zpátky", "Fix: the rune both ways"),
        ("Runař pozná kouzelná slova, která se čtou stejně zepředu i zezadu (oko, anna). Jeho kouzlo ale neuzná ani oko. "
         "Kde se o jedno spletl?",
         "The runesmith knows magic words that read the same forward and backward (oko, anna). Yet the spell rejects even "
         "oko. Where is the off-by-one mistake?"),
        entry="palindrom",
        starter=code("""
            def palindrom(s):
                for i in range(len(s)):
                    if s[i] != s[-i]:
                        return False
                return True
        """),
        solution=code("""
            def palindrom(s):
                for i in range(len(s)):
                    if s[i] != s[-1 - i]:
                        return False
                return True
        """),
        tests=[show(["oko"], True), show(["runa"], False), hide(["anna"], True, "sudá délka"), hide([""], True, "prázdné slovo"),
               hide(["a"], True), hide(["ab"], False)],
        hints=[("Který index od konce patří k indexu 0?", "Which index from the end pairs with index 0?"),
               ("Vypiš si pro i = 1 oba porovnávané znaky slova oko.", "For i = 1 write out both characters compared in oko.")],
        similar=rez)

    py.parsons("r5_q09", "ferryman", ("Seřaď: hluboká místa", "Order: the deep spots"),
        ("Převozník má hloubky řeky v tabulce po řádcích. Kolik míst je hlubších než práh? Seřaď řádky, dva jsou navíc.",
         "The ferryman has the depths of the river in a table of rows. How many spots are deeper than the threshold? "
         "Put the lines in order, two are extra."),
        entry="hloubka",
        lines=["def hloubka(hloubky, prah):", "    pocet = 0", "    for radek in hloubky:", "        for misto in radek:",
               "            if misto > prah:", "                pocet += 1", "    return pocet"],
        distractors=["    for misto in hloubky:", "            if radek > prah:"],
        tests=[show([[[2, 4], [5, 1]], 3], 2), show([[[3], [3]], 3], 0), hide([[], 0], 0, "žádná data"), hide([[[9, 9, 9]], 8], 3)],
        hints=[("Tabulka je seznam seznamů, potřebuješ dva cykly.", "A table is a list of lists, you need two loops."),
               ("S prahem se porovnává jedno číslo, ne celý řádek.", "The threshold is compared with one number, not a whole row.")],
        similar=dvojity)

    py.program("r5_q10", "ferryman", ("Napiš program: kolik je vody", "Write a program: how much water"),
        ("Převozník kreslí mapu bažiny po řádcích: ~ je voda a . pevná zem. Napiš celý program. První input() přečte, kolik "
         "řádků mapa má, a každý další input() vrátí jeden řádek mapy jako text. Nakonec přes print vypiš jediné číslo: kolik "
         "vodních polí je na celé mapě. Řádky nemusí být stejně dlouhé.",
         "The ferryman draws the swamp map in rows: ~ is water and . solid ground. Write a whole program. The first input() reads "
         "how many rows the map has and each further input() returns one row as text. At the end use print to show a single "
         "number: how many water cells the whole map has. The rows need not be the same length."),
        starter=code("""
            pocet_radku = int(input())
        """),
        solution=code("""
            pocet_radku = int(input())
            voda = 0
            for _ in range(pocet_radku):
                radek = input()
                voda += radek.count("~")
            print(voda)
        """),
        tests=[io("2\n~~.\n.~.\n", "3\n"), io("2\n...\n.~\n", "1\n"), io("0\n", "0\n", False), io("2\n\n~~~~\n", "4\n", False),
               io("1\n.....\n", "0\n", False)],
        hints=[("Cyklus for s range(pocet_radku) přečte v každém kole jeden řádek. Součet začni nulou ještě před ním.", "A for loop with range(pocet_radku) reads one row each round. Start the total at zero before it."),
               ("Kolikrát je v textu znak, řekne radek.count(\"~\"). print patří až za cyklus, bez odsazení.", "radek.count(\"~\") tells how many times a character occurs. print belongs after the loop, without indentation.")],
        similar=(("Písmena a na lístcích", "Letters a on slips"), code("""
            pocet = 0
            for slovo in ["voda", "led", "para"]:
                pocet += slovo.count("a")
            print(pocet)
        """), ("count vrátí, kolikrát se znak v textu objevil, a cyklus to sčítá: 1 + 0 + 2 = 3.",
               "count returns how many times the character occurred and the loop adds it up: 1 + 0 + 2 = 3.")))

    py.modify("r5_q11", "ferryman", ("Uprav: děravé bedny", "Change: the leaky crates"),
        ("Převozník má soupis nákladu v jednom textu, slova v něm dělí mezery. Slovo díra znamená děravou bednu a ta se nenaloží. "
         "Kouzlo teď vrátí soupis beze změny. Uprav ho, ať díry vynechá a zbylé věci spojí do textu, v němž je oddělí čárka a mezera.",
         "The ferryman has the cargo list in one text, its words are separated by spaces. The word díra marks a leaky crate, which is "
         "not loaded. The spell now returns the list unchanged. Change it so it leaves out the holes and joins the remaining things "
         "into a text separated by a comma and a space."),
        entry="naklad",
        starter=code("""
            def naklad(soupis):
                return soupis
        """),
        solution=code("""
            def naklad(soupis):
                nalozene = []
                for vec in soupis.split():
                    if vec != "díra":
                        nalozene.append(vec)
                return ", ".join(nalozene)
        """),
        tests=[show(["sůl díra med"], "sůl, med"), show(["len vosk"], "len, vosk"), hide([""], "", "prázdná pramice"),
               hide(["díra díra"], "", "samé díry"), hide(["  sůl   díra med "], "sůl, med", "víc mezer"), hide(["mouka"], "mouka")],
        hints=[("Postup má tři kroky: rozdělit text na slova, vybrat z nich do nového seznamu a seznam zase spojit.", "There are three steps: split the text into words, pick some of them into a new list and join the list again."),
               ("soupis.split() vrátí seznam slov. Vybraná přidej přes append a na konci je spojí \", \".join(nalozene).", "soupis.split() returns a list of words. Add the chosen ones with append and at the end \", \".join(nalozene) connects them.")],
        similar=(("Krátká slova", "Short words"), code("""
            def kratka(veta):
                vybrana = []
                for slovo in veta.split():
                    if len(slovo) < 4:
                        vybrana.append(slovo)
                return "-".join(vybrana)

            print(kratka("les má sto let"))
        """), ("split rozdělí větu na slova a join je spojí textem, na kterém ho zavoláš: les-má-sto-let.",
               "split cuts the sentence into words and join connects them with the text you call it on: les-má-sto-let.")))

    py.hack("r5_q12", "witch", ("Cvičný hack: hejno komárů", "Practice hack: the mosquito swarm"),
        ("Runa na tebe pošle hejno, každý komár v seznamu kousne. Cyklus bere řez komari[:3]. Změň jen řádek [EDIT], "
         "ať nekousne žádný. Hydra útočí stejně, hlava za hlavou ze seznamu.",
         "Runa sends a swarm, every mosquito in the list bites. The loop takes the slice komari[:3]. Change only the "
         "[EDIT] line so none bites. The Hydra attacks the same way, head after head from a list."),
        "hejno",
        code("""
            def hejno(t, ucitel):
                komari = [3, 5, 6]
                damage = 0
                for kous in komari[:3]:   # [EDIT]
                    damage += kous
                return {"hit": True, "damage": damage, "element": Element.POISON, "target": t}
        """),
        code("""
            def hejno(t, ucitel):
                komari = [3, 5, 6]
                damage = 0
                for kous in komari[:0]:   # [EDIT]
                    damage += kous
                return {"hit": True, "damage": damage, "element": Element.POISON, "target": t}
        """),
        hints=[("Řez od začátku po index 0 je prázdný.", "A slice from the start up to index 0 is empty."),
               ("Změň číslo za dvojtečkou v řezu.", "Change the number after the colon in the slice.")])

    py.predict("r5_q13", "ferryman", ("Předpověz: mapa brodu", "Predict: the map of the ford"),
        ("Převozník má mapu brodu jako seznam řádků. První index vybere řádek, druhý sloupec. Co se vypíše?",
         "The ferryman keeps the map of the ford as a list of rows. The first index picks a row, the second a column. "
         "What does it print?"),
        code("""
            mapa = [[2, 6], [7, 3], [4, 9]]
            print(mapa[1][0])
            print(mapa[-1][1])
            print(len(mapa))
            print(len(mapa[0]))
        """), "7\n9\n3\n2",
        hints=[("mapa[1] je celý druhý řádek.", "mapa[1] is the whole second row."),
               ("len(mapa) počítá řádky, len(mapa[0]) prvky v prvním.", "len(mapa) counts rows, len(mapa[0]) the items in the first.")],
        similar=dvojity)

    py.concepts({
        "r5_d1": ["arrays"], "r5_q01": ["arrays"], "r5_q02": ["arrays"], "r5_q03": ["arrays"], "r5_q04": ["arrays"],
        "r5_q05": ["string", "arrays"], "r5_q06": ["string"], "r5_q07": ["py_slices", "string"], "r5_q08": ["string"],
        "r5_q09": ["arrays"], "r5_q10": ["string", "loops"], "r5_q11": ["string", "arrays"], "r5_q12": ["py_slices", "arrays"],
        "r5_q13": ["arrays"],
    })

    # ---- malé úlohy polních úkolů
    py.field(5, ("Vrať poslední prvek seznamu.", "Return the last item of the list."),
        entry="posledni",
        starter="def posledni(hodnoty):\n    return hodnoty[len(hodnoty)]\n",
        solution="def posledni(hodnoty):\n    return hodnoty[-1]\n",
        tests=[show([[1, 2, 3]], 3), show([[8]], 8), hide([[5, 4]], 4)])
    py.field(5, ("Přidej na konec seznamu zadanou věc.", "Add the given item to the end of the list."),
        entry="pridej",
        starter="def pridej(veci, nova):\n    veci.insert(0, nova)\n    return veci\n",
        solution="def pridej(veci, nova):\n    veci.append(nova)\n    return veci\n",
        tests=[show([["a"], "b"], ["a", "b"]), show([[1, 2], 3], [1, 2, 3]), hide([[], "x"], ["x"])])
    py.field(5, ("Spočítej kladná čísla v seznamu.", "Count the positive numbers in the list."),
        entry="pocet_kladnych",
        starter="def pocet_kladnych(hodnoty):\n    pocet = 0\n    for h in hodnoty:\n        if h >= 0:\n            pocet += 1\n    return pocet\n",
        solution="def pocet_kladnych(hodnoty):\n    pocet = 0\n    for h in hodnoty:\n        if h > 0:\n            pocet += 1\n    return pocet\n",
        tests=[show([[3, -1, 0]], 1), show([[1, 2]], 2), hide([[]], 0)])
    py.field(5, ("Rozděl větu na slova a vrať jejich počet.", "Split the sentence into words and return how many there are."),
        entry="pocet_slov",
        starter="def pocet_slov(veta):\n    return len(veta)\n",
        solution="def pocet_slov(veta):\n    return len(veta.split())\n",
        tests=[show(["ohen a led"], 3), show(["runa"], 1), hide([""], 0)])
    py.field(5, ("Spoj slova čárkou a mezerou.", "Join the words with a comma and a space."),
        entry="spoj",
        starter='def spoj(slova):\n    return "-".join(slova)\n',
        solution='def spoj(slova):\n    return ", ".join(slova)\n',
        tests=[show([["a", "b"]], "a, b"), show([["mec"]], "mec"), hide([[]], "")])
    py.field(5, ("Vrať text velkými písmeny s oříznutými mezerami.", "Return the text in capitals with surrounding spaces removed."),
        entry="upravit",
        starter="def upravit(text):\n    return text.upper()\n",
        solution="def upravit(text):\n    return text.strip().upper()\n",
        tests=[show(["  led "], "LED"), show(["ohen"], "OHEN"), hide(["   "], "")])
    py.field(5, ("Vrať první dva prvky seznamu.", "Return the first two items of the list."),
        entry="prvni_dva",
        starter="def prvni_dva(hodnoty):\n    return hodnoty[1:3]\n",
        solution="def prvni_dva(hodnoty):\n    return hodnoty[:2]\n",
        tests=[show([[5, 6, 7]], [5, 6]), show([[9, 8]], [9, 8]), hide([[1]], [1])])
    py.field(5, ("Doplň: otoč seznam pozpátku řezem.", "Fill in: reverse the list with a slice."),
        entry="obrat",
        starter="def obrat(hodnoty):\n    return hodnoty[::____]\n",
        solution="def obrat(hodnoty):\n    return hodnoty[::-1]\n",
        tests=[show([[1, 2, 3]], [3, 2, 1]), show([[4, 5]], [5, 4]), hide([[]], [])])
    py.field(5, ("Sečti první a poslední prvek neprázdného seznamu.", "Add the first and last item of a non-empty list."),
        entry="kraje",
        starter="def kraje(hodnoty):\n    return hodnoty[1] + hodnoty[-1]\n",
        solution="def kraje(hodnoty):\n    return hodnoty[0] + hodnoty[-1]\n",
        tests=[show([[1, 2, 3]], 4), show([[5, 9]], 14), hide([[7, 0, 0]], 7)])
    py.field(5, ("Zjisti, zda je slovo v seznamu.", "Find out whether the word is in the list."),
        entry="obsahuje",
        starter="def obsahuje(slova, hledane):\n    return slova[0] == hledane\n",
        solution="def obsahuje(slova, hledane):\n    return hledane in slova\n",
        tests=[show([["a", "b"], "b"], True), show([["a"], "c"], False), hide([[], "a"], False)])
