"""Python, oblast 2: Les Podmínek. if, elif, else, and, or, not, pravdivost, podmíněný výraz a match."""
from kit import code, hide, show


def fill(py):
    brana = (("Brána do hradu", "The castle gate"), code("""
        def brana(hodina):
            if hodina < 6:
                return "zavreno"
            elif hodina < 20:
                return "otevreno"
            else:
                return "zavreno"
    """), ("Podmínky se zkoušejí shora. Spustí se jen první, která platí, a else chytá zbytek.",
           "Conditions are tried from the top. Only the first true one runs and else catches the rest."))
    lov = (("Smí na lov?", "May the hunter go?"), code("""
        def smi(ma_luk, je_noc):
            return ma_luk and not je_noc
    """), ("and chce obě strany pravdivé a not obrátí hodnotu. S lukem ve dne vyjde True, v noci False.",
           "and needs both sides true and not flips a value. With a bow by day it gives True, at night False."))
    ovoce = (("Barva plodu", "The colour of a fruit"), code("""
        def barva(plod):
            match plod:
                case "jahoda":
                    return "cervena"
                case "svestka" | "boruvka":
                    return "modra"
                case _:
                    return "jina"
    """), ("case s | chytá víc hodnot najednou, case _ všechno ostatní.", "A case with | catches several values at once, case _ everything else."))

    py.demo("r2_d1", "ranger", ("Ukázka: kouzlo, které se rozhoduje", "Demo: a spell that decides"),
        ("Vela ti ukáže, jak se kouzlo rozhodne: if podmínka: a pod ní odsazené řádky, else: pro opačný případ. "
         "Spusť ukázku, pak změň počet vlků a spusť znovu. Všimni si dvojtečky a odsazení.",
         "Vela shows how a spell decides: if condition: with indented lines below, and else: for the opposite case. "
         "Run the demo, then change the number of wolves and run it again. Notice the colon and the indentation."),
        code("""
            vlci = 4

            if vlci >= 3:
                print("brod")
            else:
                print("stezka")
        """))

    py.predict("r2_q01", "ranger", ("Předpověz: čí je to stopa?", "Predict: whose track is it?"),
        ("Stopa v blátě je hluboká 4 prsty. Co vypíše Velino stopovací kouzlo? Opiš oba řádky.",
         "The track in the mud is 4 fingers deep. What does Vela's tracking spell print? Copy both lines."),
        code("""
            hloubka = 4

            if hloubka > 5:
                zvire = "medved"
            elif hloubka > 3:
                zvire = "vlk"
            else:
                zvire = "zajic"

            print(zvire)
            print("velka" if hloubka >= 4 else "mala")
        """), "vlk\nvelka",
        hints=[("Zkoušej podmínky shora a zastav se u první, která platí.", "Try the conditions from the top and stop at the first true one."),
               ("Poslední řádek vybere jedno ze dvou slov podle podmínky uprostřed.", "The last line picks one of two words by the condition in the middle.")],
        similar=brana)

    py.blanks("r2_q02", "ranger", ("Doplň: rozcestník", "Fill in: the signpost"),
        ("Na rozcestí stojí kouzelný ukazatel. Když jsou na stezce aspoň 3 vlci, pošle poutníka brodem (2), jinak "
         "lesní stezkou (1). Doplň porovnávací operátor a slovo pro „jinak“.",
         "A magic signpost stands at the crossroads. With at least 3 wolves on the path it sends the traveller by the ford (2), "
         "otherwise by the forest path (1). Fill in the comparison operator and the word for “otherwise”."),
        entry="cesta",
        starter=code("""
            def cesta(vlci):
                if vlci ____ 3:
                    return 2
                ____:
                    return 1
        """),
        solution=code("""
            def cesta(vlci):
                if vlci >= 3:
                    return 2
                else:
                    return 1
        """),
        tests=[show([5], 2), show([2], 1), hide([3], 2, "přesně tři vlci"), hide([0], 1, "žádný vlk")],
        hints=[("„Aspoň tři“ zahrnuje i trojku samotnou.", "“At least three” includes three itself."),
               ("Slovo pro opačný případ znáš z ukázky.", "You met the word for the opposite case in the demo.")],
        scene=("Ukazatel se otočí k cestě číslo {result}.", "The signpost turns to way number {result}.",
               "Ukazatel ukáže {result} a poutník se vrací se zděšením.", "The signpost shows {result} and the traveller comes running back."),
        similar=brana)

    py.write("r2_q03", "woodcutter", ("Kolik vozů?", "How many carts?"),
        ("Dřevorubec vozí polena. Do 10 polen stačí jeden vůz, do 25 polen dva vozy a na víc potřebuje tři vozy. "
         "Když nemá nic, nejede žádný. Vrať počet vozů.",
         "The woodcutter hauls logs. Up to 10 logs need one cart, up to 25 need two and more need three. "
         "With nothing to haul no cart goes. Return the number of carts."),
        entry="naklad",
        starter=code("""
            def naklad(polena):
                vozy = 0
                return vozy
        """),
        solution=code("""
            def naklad(polena):
                if polena == 0:
                    return 0
                elif polena <= 10:
                    return 1
                elif polena <= 25:
                    return 2
                else:
                    return 3
        """),
        tests=[show([5], 1), show([30], 3), hide([0], 0, "prázdný les"), hide([10], 1, "přesně deset"),
               hide([11], 2), hide([25], 2, "přesně dvacet pět"), hide([26], 3)],
        hints=[("Začni prázdným nákladem a postupuj od nejmenšího.", "Start with the empty load and go from the smallest."),
               ("Na hranicích záleží, jestli píšeš < nebo <=.", "At the boundaries it matters whether you write < or <=.")],
        scene=("Za {0} polen vyjede tolik vozů: {result}.", "For {0} logs this many carts set off: {result}.",
               "Dřevorubec pošle {result} vozů a polena zůstanou na cestě.", "The woodcutter sends {result} carts and logs are left on the road."),
        similar=brana)

    py.modify("r2_q04", "woodcutter", ("Uprav: chráněné stromy", "Change: protected trees"),
        ("Kouzlo pokácí každý strom vyšší než 8 sáhů, i ty chráněné hraničáři. Uprav podmínku: kácet se smí "
         "jen vysoký strom, který chráněný není.",
         "The spell fells every tree taller than 8 fathoms, even the ones the rangers protect. Change the condition: "
         "only a tall tree that is not protected may be cut down."),
        entry="kacet",
        starter=code("""
            def kacet(vyska, chraneny):
                return vyska > 8
        """),
        solution=code("""
            def kacet(vyska, chraneny):
                return vyska > 8 and not chraneny
        """),
        tests=[show([12, False], True), show([12, True], False), hide([8, False], False, "přesně osm"), hide([3, False], False),
               hide([20, True], False, "vysoký chráněný")],
        hints=[("Musí platit dvě věci najednou.", "Two things have to hold at once."),
               ("Slovo not před jménem obrátí True na False.", "The word not before a name turns True into False.")],
        similar=lov)

    py.parsons("r2_q05", "herbalist", ("Seřaď: ceník bylin", "Order: the herb price list"),
        ("Heřmánek ('h') stojí 2, máta ('m') 3 a ostatní nic. Sestav funkci pomocí match. Dva řádky jsou falešné.",
         "Chamomile ('h') costs 2, mint ('m') costs 3 and everything else nothing. Build the function with match. Two lines are fakes."),
        entry="cena",
        lines=["def cena(bylina):", "    match bylina:", '        case "h":', "            return 2", '        case "m":',
               "            return 3", "        case _:", "            return 0"],
        distractors=["        case h:", "        else:"],
        tests=[show(["h"], 2), show(["m"], 3), hide(["x"], 0, "neznámá bylina"), hide([""], 0, "prázdný štítek")],
        hints=[("Hodnota v case patří do uvozovek, jinak Python čte jméno.", "A value in case belongs in quotes, otherwise Python reads a name."),
               ("Zbytek hodnot chytá podtržítko.", "The underscore catches all other values.")],
        similar=ovoce)

    py.fix("r2_q06", "herbalist", ("Oprav: lektvar prvního dne", "Fix: the first day potion"),
        ("První den má lektvar sílu 5, druhý den 8, ale kouzlo vrací pro první den 8. Podmínky běží jedna po "
         "druhé a druhá přepíše první. Stačí změnit jedno slovo.",
         "On the first day the potion has power 5, on the second 8, yet the spell returns 8 for the first day. "
         "The conditions run one after another and the second overwrites the first. Change one word."),
        entry="ucinek",
        starter=code("""
            def ucinek(den):
                sila = 12
                if den == 1:
                    sila = 5
                if den <= 2:
                    sila = 8
                return sila
        """),
        solution=code("""
            def ucinek(den):
                sila = 12
                if den == 1:
                    sila = 5
                elif den <= 2:
                    sila = 8
                return sila
        """),
        tests=[show([1], 5), show([2], 8), hide([3], 12, "třetí den"), hide([7], 12)],
        hints=[("Který řádek se vykoná pro den 1, a proč?", "Which lines run for day 1, and why?"),
               ("Druhá podmínka se má zkoušet jen tehdy, když ta první neplatila.", "The second condition should be tried only when the first was false.")],
        similar=brana)

    py.fix("r2_q07", "scout", ("Oprav: stráž u brodu", "Fix: the guard at the ford"),
        ("Zvěd má pustit přes brod jen toho, kdo zná heslo 42 a ukáže znak hraničářů. Jeho kouzlo ale pouští "
         "i zloděje se znakem. Oprav jedinou chybu.",
         "The scout should let through only those who know the password 42 and show the rangers' badge. The spell also lets "
         "in a thief with a badge. Fix the single mistake."),
        entry="pustit",
        starter=code("""
            def pustit(heslo, znak):
                return heslo == 42 or znak
        """),
        solution=code("""
            def pustit(heslo, znak):
                return heslo == 42 and znak
        """),
        tests=[show([42, True], True), show([7, True], False), hide([42, False], False, "bez znaku"), hide([0, False], False)],
        hints=[("Musí platit obě podmínky, nebo stačí jedna?", "Must both conditions hold, or is one enough?"),
               ("Jedno slovo spojuje obě části, vyměň ho.", "One word joins the two parts, swap it.")],
        similar=lov)

    py.predict("r2_q08", "scout", ("Předpověz: líný zvěd", "Predict: the lazy scout"),
        ("Zvěd počítá kosti na vlka. Vlci tu ale nejsou a dělit nulou je chyba. and vyhodnotí pravou stranu, "
         "jen když je levá pravdivá. or zase dosadí pravou hodnotu, když je levá prázdná. Co kouzlo vypíše?",
         "The scout counts bones per wolf. There are no wolves, and dividing by zero is an error. and evaluates the right "
         "side only when the left one is true. or fills in the right value when the left one is empty. What does the spell print?"),
        code("""
            vlci = 0

            if vlci > 0 and 12 // vlci > 2:
                print("dost")
            else:
                print("klid")

            jmeno = ""
            print(jmeno or "nikdo")
        """), "klid\nnikdo",
        hints=[("Platí levá strana prvního and?", "Is the left side of the first and true?"),
               ("Prázdný text se v podmínce bere jako nepravda.", "Empty text counts as false in a condition.")],
        similar=lov)

    py.write("r2_q09", "scout", ("Napiš: smíš přes brod?", "Write: may you cross the ford?"),
        ("Přes brod smíš, když je voda nejvýš 3 sáhy a náklad nejvýš 20 liber, nebo když máš koně a voda je "
         "nejvýš 5 sáhů. Vrať True, nebo False jedním výrazem.",
         "You may cross when the water is at most 3 fathoms and the load at most 20 pounds, or when you have a horse and "
         "the water is at most 5 fathoms. Return True or False with a single expression."),
        entry="brod",
        starter=code("""
            def brod(voda, naklad, kun):
                return False
        """),
        solution=code("""
            def brod(voda, naklad, kun):
                return (voda <= 3 and naklad <= 20) or (kun and voda <= 5)
        """),
        tests=[show([3, 20, False], True), show([4, 10, False], False), hide([5, 50, True], True, "kůň unese hodně"),
               hide([6, 0, True], False, "moc vysoká voda"), hide([2, 21, False], False, "těžký náklad"), hide([0, 0, False], True)],
        hints=[("Jsou dvě cesty, jak projít. Každou zapiš zvlášť.", "There are two ways through. Write each on its own."),
               ("Obě cesty spoj slovem or, každou v závorkách.", "Join the two ways with or, each in parentheses.")],
        scene=("Voda sahá do {0} sáhů: zvěd zvolá {result}.", "The water is {0} fathoms deep: the scout calls {result}.",
               "Zvěd zakřičí {result} a poutník skončí ve vodě.", "The scout shouts {result} and the traveller ends up in the water."),
        similar=lov)

    py.modify("r2_q10", "hermit", ("Uprav: poustevníkův klid", "Change: the hermit's peace"),
        ("Poustevník chce meditovat, jen když nefouká vítr a zároveň neprší. Jeho kouzlo se ale dívá jen na déšť "
         "a ohlásí klid i ve větru. Uprav podmínku.",
         "The hermit wants to meditate only when there is no wind and no rain. The spell only looks at the rain "
         "and reports calm in the wind too. Change the condition."),
        entry="klid",
        starter=code("""
            def klid(vitr, dest):
                return not dest
        """),
        solution=code("""
            def klid(vitr, dest):
                return not vitr and not dest
        """),
        tests=[show([False, False], True), show([True, False], False), hide([False, True], False, "prší"), hide([True, True], False, "bouře")],
        hints=[("Obě věci musí chybět.", "Both things have to be absent."),
               ("Každé z podmínek dej před jméno not a spoj je.", "Put not before each name and join them.")],
        similar=lov)

    py.hack("r2_q11", "hermit", ("Cvičný hack: obrácená logika", "Practice hack: reversed logic"),
        ("Poustevník na tebe vrhne osten. Zasáhne, když tě vidí nebo když jsi blíž než 4 sáhy, a ty stojíš na 6. "
         "Změň jediný operátor na řádku [EDIT], aby osten minul. Tak bojuje Dvouhlavý Vlk.",
         "The hermit hurls a spike. It hits when it sees you or when you are closer than 4 fathoms, and you stand at 6. "
         "Change a single operator on the [EDIT] line so it misses. The Two-Headed Wolf fights this way."),
        "osten",
        code("""
            def osten(t, poustevnik):
                vzdalenost = 6
                vidi = True
                hit = vidi or vzdalenost < 4   # [EDIT]
                return {"hit": hit, "damage": 15, "element": Element.EARTH, "target": t}
        """),
        code("""
            def osten(t, poustevnik):
                vzdalenost = 6
                vidi = True
                hit = vidi and vzdalenost < 4   # [EDIT]
                return {"hit": hit, "damage": 15, "element": Element.EARTH, "target": t}
        """),
        hints=[("Potřebuješ, aby hit bylo False.", "You need hit to be False."),
               ("Která spojka chce obě podmínky najednou?", "Which connective needs both conditions at once?")])

    py.demo("r2_s1", "herbalist", ("Ukázka: match", "Demo: match"),
        ("Bylinkářka třídí byliny podle písmena. match vybere první case se stejnou hodnotou a case _ chytí zbytek. "
         "Spusť ukázku, pak zkus bylina = \"p\" a uvidíš, co udělá case _.",
         "The herbalist sorts herbs by a letter. match picks the first case with the same value and case _ catches the rest. "
         "Run the demo, then try bylina = \"p\" and see what case _ does."),
        code("""
            bylina = "m"

            match bylina:
                case "h":
                    print("hermanek")
                case "m":
                    print("mata")
                case _:
                    print("neznama bylina")
        """))

    py.predict("r2_s2", "herbalist", ("Předpověz: bylinkářčino počasí", "Predict: the herbalist's weather"),
        ("Bylinkářka sbírá podle počasí. Znak | v case znamená „nebo“. Co vypíše její kouzlo? Opiš všechny tři řádky.",
         "The herbalist gathers by the weather. The | in a case means “or”. What does the spell print? Copy all three lines."),
        code("""
            def pocasi(den):
                match den:
                    case 1:
                        return "dest"
                    case 2 | 3:
                        return "slunce"
                    case _:
                        return "mlha"

            print(pocasi(3))
            print(pocasi(1))
            print(pocasi(7))
        """), "slunce\ndest\nmlha",
        hints=[("Sleduj pro každé volání, který vzor sedí jako první.", "For each call, see which pattern fits first."),
               ("Číslo, které žádný case nejmenuje, skončí u podtržítka.", "A number no case mentions ends up at the underscore.")],
        similar=ovoce)

    py.concepts({
        "r2_d1": ["conditions"], "r2_q01": ["conditions"], "r2_q02": ["conditions"], "r2_q03": ["conditions"],
        "r2_q04": ["short_circuit", "conditions"], "r2_q05": ["py_match"], "r2_q06": ["conditions"],
        "r2_q07": ["short_circuit"], "r2_q08": ["short_circuit", "conditions"], "r2_q09": ["short_circuit"],
        "r2_q10": ["short_circuit"], "r2_q11": ["short_circuit"], "r2_s1": ["py_match"], "r2_s2": ["py_match"],
    })

    # ---- malé úlohy polních úkolů
    py.field(2, ("Od stovky výš platí sleva 10, jinak cena zůstává.", "From one hundred up there is a discount of 10, otherwise the price stays."),
        entry="sleva",
        starter="def sleva(cena):\n    if cena > 100:\n        return cena - 10\n    return cena\n",
        solution="def sleva(cena):\n    if cena >= 100:\n        return cena - 10\n    return cena\n",
        tests=[show([150], 140), show([100], 90), hide([99], 99)])
    py.field(2, ("Pustit smí jen ten, kdo má klíč a zároveň není zakázaný.", "Only someone with a key who is not banned may pass."),
        entry="pustit",
        starter="def pustit(klic, zakazany):\n    return klic or not zakazany\n",
        solution="def pustit(klic, zakazany):\n    return klic and not zakazany\n",
        tests=[show([True, False], True), show([True, True], False), show([False, False], False), hide([False, True], False)])
    py.field(2, ("Kladné číslo dá kladne, ostatní zaporne nebo nula.", "A positive number gives kladne, everything else zaporne nebo nula."),
        entry="znamenko",
        starter='def znamenko(n):\n    return "zaporne nebo nula" if n > 0 else "kladne"\n',
        solution='def znamenko(n):\n    return "kladne" if n > 0 else "zaporne nebo nula"\n',
        tests=[show([5], "kladne"), show([-3], "zaporne nebo nula"), hide([0], "zaporne nebo nula")])
    py.field(2, ("Vrať True jen pro sudé číslo.", "Return True only for an even number."),
        entry="sude",
        starter="def sude(n):\n    return n % 2 == 1\n",
        solution="def sude(n):\n    return n % 2 == 0\n",
        tests=[show([4], True), show([7], False), hide([0], True)])
    py.field(2, ("Barva zelena znamená jdi, cervena stuj, jiná cekej.", "zelena means jdi, cervena means stuj, anything else cekej."),
        entry="semafor",
        starter='def semafor(barva):\n    match barva:\n        case "zelena":\n            return "jdi"\n        case "cervena":\n            return "cekej"\n        case _:\n            return "cekej"\n',
        solution='def semafor(barva):\n    match barva:\n        case "zelena":\n            return "jdi"\n        case "cervena":\n            return "stuj"\n        case _:\n            return "cekej"\n',
        tests=[show(["zelena"], "jdi"), show(["cervena"], "stuj"), hide(["modra"], "cekej")])
    py.field(2, ("Vrať jméno, a když je prázdné, vrať cizinec.", "Return the name, or cizinec when it is empty."),
        entry="osloveni",
        starter='def osloveni(jmeno):\n    return jmeno and "cizinec"\n',
        solution='def osloveni(jmeno):\n    return jmeno or "cizinec"\n',
        tests=[show(["Vela"], "Vela"), show([""], "cizinec"), hide(["Orm"], "Orm")])
    py.field(2, ("Doplň: číslo je v rozsahu od 1 do 10 včetně.", "Fill in: the number is in the range 1 to 10 inclusive."),
        entry="v_rozsahu",
        starter="def v_rozsahu(x):\n    return x >= 1 ____ x <= 10\n",
        solution="def v_rozsahu(x):\n    return x >= 1 and x <= 10\n",
        tests=[show([5], True), show([11], False), hide([10], True), hide([0], False)])
    py.field(2, ("Do 12 let je dítě, do 64 dospělý, jinak senior.", "Up to 12 a child, up to 64 an adult, otherwise a senior."),
        entry="vekova_skupina",
        starter='def vekova_skupina(vek):\n    if vek <= 12:\n        return "dite"\n    if vek <= 64:\n        return "senior"\n    return "dospely"\n',
        solution='def vekova_skupina(vek):\n    if vek <= 12:\n        return "dite"\n    if vek <= 64:\n        return "dospely"\n    return "senior"\n',
        tests=[show([7], "dite"), show([30], "dospely"), hide([65], "senior"), hide([12], "dite")])
    py.field(2, ("Víkend jsou dny 6 a 7.", "Days 6 and 7 are the weekend."),
        entry="vikend",
        starter="def vikend(den):\n    return den == 6 and den == 7\n",
        solution="def vikend(den):\n    return den == 6 or den == 7\n",
        tests=[show([6], True), show([3], False), hide([7], True)])
    py.field(2, ("Větší z dvojice vrať správně i při shodě.", "Return the larger of two, also when they are equal."),
        entry="vetsi",
        starter="def vetsi(a, b):\n    if a < b:\n        return a\n    return b\n",
        solution="def vetsi(a, b):\n    if a > b:\n        return a\n    return b\n",
        tests=[show([3, 8], 8), show([9, 2], 9), hide([4, 4], 4)])
    py.field(2, ("Heslo má mít aspoň 8 znaků, jinak je slabé.", "A password needs at least 8 characters, otherwise it is weak."),
        entry="sila_hesla",
        starter='def sila_hesla(heslo):\n    if len(heslo) > 8:\n        return "silne"\n    return "slabe"\n',
        solution='def sila_hesla(heslo):\n    if len(heslo) >= 8:\n        return "silne"\n    return "slabe"\n',
        tests=[show(["abcdefgh"], "silne"), show(["abc"], "slabe"), hide(["", ], "slabe"), hide(["abcdefghij"], "silne")])
