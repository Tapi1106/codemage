"""Python, oblast 8: Věž Algoritmů. Řazení podle klíče, lambda, tvorba kolekcí výrazem, slovníky a množiny."""
from kit import changed, code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.demo("r8_d1", "archmage", ("Ukázka: tři kouzla na jednom řádku", "Demo: three spells on one line"),
        ("Tobiáš učí krátké zápisy. sorted vrátí nový seřazený seznam a key říká, podle čeho řadit. lambda je malá funkce bez jména. Hranaté závorky s for uvnitř vytvoří nový seznam výrazem. Spusť ukázku a zkus řadit podle délky jména.",
         "Tobias teaches short notation. sorted returns a new sorted list and key says what to sort by. lambda is a small function without a name. Square brackets with a for inside build a new list from an expression. Run the demo and try sorting by the length of the name."),
        code("""
            hole = [("dub", 7), ("tis", 9), ("habr", 4)]

            podle_sily = sorted(hole, key=lambda hul: hul[1], reverse=True)
            print(podle_sily)

            jmena = [jmeno for jmeno, sila in hole]
            print(jmena)

            silne = [jmeno for jmeno, sila in hole if sila > 5]
            print(silne)
            print(hole)
        """))

    py.predict("r8_q01", "enchanter", ("Předpověz: co vrátí sort", "Predict: what sort returns"),
        ("Zaklínačka řadí runy dvěma způsoby. sorted vrátí nový seznam, metoda sort seřadí ten původní a nevrátí nic užitečného. Prvky se stejným klíčem zůstanou v původním pořadí. Co se vypíše?",
         "The enchantress sorts runes in two ways. sorted returns a new list, the method sort orders the original and returns nothing useful. Items with an equal key keep their original order. What gets printed?"),
        code("""
            runy = ["vítr", "led", "oheň", "kov"]
            serazene = sorted(runy, key=len)
            print(serazene)
            print(runy[0])

            vysledek = runy.sort(key=len, reverse=True)
            print(vysledek)
            print(runy)
        """), "['led', 'kov', 'vítr', 'oheň']\nvítr\nNone\n['vítr', 'oheň', 'led', 'kov']",
        hints=[("Rozděl runy na tříznakové a čtyřznakové. V jakém pořadí jsou uvnitř každé skupiny?", "Split the runes into three- and four-letter ones. In what order are they inside each group?"),
               ("Řazení je stabilní i s reverse=True. Metoda, která mění seznam na místě, vrací None.", "Sorting is stable even with reverse=True. A method that changes a list in place returns None.")],
        similar=vzor(("Ztracené pořadí", "The lost order"), """
            cisla = [3, 1, 2]
            nova = sorted(cisla)
            print(nova, cisla)
            print(cisla.sort())
            print(cisla)
            """, ("sorted nechá cisla být, sort je změní a sám vrátí None.", "sorted leaves cisla alone, sort changes it and itself returns None.")))

    py.write("r8_q02", "apprentice", ("Napiš: žebříček holí", "Write: the staff ranking"),
        ("Učeň seřadí hole pro souboj. Dostane dvojice (jméno, síla). Vrať jména od nejsilnější hole po nejslabší. Hole se stejnou silou seřaď podle abecedy.",
         "The apprentice ranks staffs for a duel. He gets pairs (name, power). Return the names from the strongest staff to the weakest. Order staffs of equal power alphabetically."),
        entry="zebricek",
        starter=code("""
            def zebricek(hole):
                pass
        """),
        solution=code("""
            def zebricek(hole):
                poradi = sorted(hole, key=lambda hul: (-hul[1], hul[0]))
                return [jmeno for jmeno, sila in poradi]
        """),
        tests=[show([[["dub", 7], ["tis", 9], ["habr", 4]]], ["tis", "dub", "habr"]), show([[["tis", 5], ["buk", 5]]], ["buk", "tis"], "stejná síla"),
               hide([[]], [], "žádná hůl"), hide([[["olše", 10], ["jedle", 9], ["lípa", 100]]], ["lípa", "olše", "jedle"]),
               hide([[["dub", 0], ["buk", 3], ["akát", 0], ["cedr", 3]]], ["buk", "cedr", "akát", "dub"])],
        hints=[("Řadíš podle dvou věcí. Která rozhoduje první?", "You sort by two things. Which one decides first?"),
               ("Klíč smí být n-tice, porovnává se zleva. Číslo s opačným znaménkem se řadí obráceně.", "A key may be a tuple, compared from the left. A number with the opposite sign sorts the other way round.")],
        similar=vzor(("Kniha podle stran a názvu", "Books by pages and title"), """
            knihy = [("Mlha", 90), ("Déšť", 90), ("Hory", 40)]
            poradi = sorted(knihy, key=lambda kniha: (kniha[1], kniha[0]))
            print(poradi)
            """, ("Nejdřív rozhodne počet stran, při shodě název. Výsledek začíná Horami, pak jde Déšť a Mlha.",
                  "Pages decide first, the title breaks ties. The result starts with Hory, then come Déšť and Mlha.")))

    py.fix("r8_q03", "golemsmith", ("Oprav: desátý golem před druhým", "Fix: golem ten before golem two"),
        ("Kovář golemů má čísla golemů vytesaná jako texty a chce je seřadit od nejmenšího. Funkce ale staví 10 před 2. Oprav řazení. Výsledek má zůstat seznamem textů.",
         "The golem smith has golem numbers carved as texts and wants them ordered from the smallest. The function puts 10 before 2 though. Fix the sorting. The result should stay a list of texts."),
        entry="serad_golemy",
        starter=code("""
            def serad_golemy(cisla):
                return sorted(cisla)
        """),
        solution=code("""
            def serad_golemy(cisla):
                return sorted(cisla, key=int)
        """),
        tests=[show([["10", "2", "33"]], ["2", "10", "33"]), show([["5", "4"]], ["4", "5"]), hide([[]], [], "žádný golem"),
               hide([["100", "20", "3", "0"]], ["0", "3", "20", "100"]), hide([["-1", "-10", "1"]], ["-10", "-1", "1"], "záporná čísla")],
        hints=[("Jak se porovnávají texty „10“ a „2“?", "How do the texts “10” and “2” compare?"),
               ("Text se porovnává znak po znaku. sorted(cisla, key=…) dostane funkci, která určí, podle čeho se řadí, prvky samotné nezmění. Která funkce udělá z textu číslo?", "Text is compared character by character. sorted(cisla, key=…) takes a function that only says what to sort by, the items themselves stay unchanged. Which function turns text into a number?")],
        similar=vzor(("Slova bez ohledu na velikost", "Words regardless of case"), """
            slova = ["led", "Oheň", "Dub"]
            print(sorted(slova))
            print(sorted(slova, key=str.lower))
            """, ("Velká písmena jsou v pořadí znaků před malými. Klíč str.lower porovná malé podoby, ale vypíše původní slova.",
                  "Capital letters come before small ones in character order. The key str.lower compares the lowercase forms but keeps the original words.")))

    py.predict("r8_q04", "archmage", ("Předpověz: síto a kotlík", "Predict: the sieve and the cauldron"),
        ("Tobiáš prosévá ingredience. Podmínka na konci výrazu vybírá prvky, výraz na začátku je mění. Složené závorky bez dvojteček tvoří množinu, která opakované hodnoty vynechá. Co se vypíše?",
         "Tobias sieves ingredients. The condition at the end of the expression selects items, the expression at the start transforms them. Braces without colons make a set, which leaves out repeated values. What gets printed?"),
        code("""
            davky = [4, 7, 10, 7]
            print([davka * 2 for davka in davky if davka > 5])
            print(len({davka for davka in davky}))
            print([(a, b) for a in range(2) for b in "xy"])
            print(sum(davka for davka in davky if davka % 2 == 0))
        """), "[14, 20, 14]\n3\n[(0, 'x'), (0, 'y'), (1, 'x'), (1, 'y')]\n14",
        hints=[("Nejdřív zjisti, které prvky podmínkou projdou, teprve pak je změň.", "First find which items pass the condition, only then transform them."),
               ("Dvě for za sebou čti jako vnořené cykly zleva: první je vnější.", "Read two for parts in a row as nested loops from the left: the first one is the outer loop.")],
        similar=vzor(("Hvězdy nad věží", "Stars above the tower"), """
            hvezdy = [1, 4, 9]
            print([hvezda + 1 for hvezda in hvezdy if hvezda < 9])
            print([[0] * 2 for i in range(2)])
            """, ("Devítka podmínkou neprojde, výsledek je [2, 5]. Druhý výraz vytvoří dva samostatné řádky.",
                  "Nine fails the condition, the result is [2, 5]. The second expression creates two separate rows.")))

    py.write("r8_q05", "enchanter", ("Napiš: kouzla na cestu", "Write: spells for the road"),
        ("Zaklínačka má kouzla jako trojice (jméno, síla, mana). Vrať seznam jmen kouzel, která mají sílu aspoň prah a spotřebují nejvýš zadanou manu. Pořadí zachovej a jména převeď na velká písmena. Úkol řeš tvorbou seznamu výrazem.",
         "The enchantress keeps spells as triples (name, power, mana). Return the names of the spells with power of at least prah that use at most the given mana. Keep the order and turn the names into capitals. Solve it with a list comprehension."),
        entry="vyber",
        starter=code("""
            def vyber(kouzla, prah, mana):
                pass
        """),
        solution=code("""
            def vyber(kouzla, prah, mana):
                return [jmeno.upper() for jmeno, sila, cena in kouzla if sila >= prah and cena <= mana]
        """),
        tests=[show([[["blesk", 9, 5], ["jiskra", 2, 1], ["bouře", 20, 30]], 5, 10], ["BLESK"]), show([[["led", 4, 2], ["oheň", 6, 3]], 1, 5], ["LED", "OHEŇ"]),
               hide([[["led", 5, 10]], 5, 10], ["LED"], "přesně na hranici"), hide([[], 0, 0], [], "žádné kouzlo"), hide([[["mlha", 1, 9]], 5, 5], [])],
        uses=[rule(r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\bfor\b", "Vytvoř seznam výrazem s for v hranatých závorkách.", "Build the list with a comprehension: a for inside square brackets.")],
        hints=[("Trojici si v hlavičce for rozbal do tří jmen.", "Unpack the triple into three names in the for part."),
               ("Výraz na začátku říká, co se uloží, podmínka na konci, které prvky projdou.", "The expression at the start says what gets stored, the condition at the end which items pass.")],
        similar=vzor(("Lahve na polici", "Bottles on the shelf"), """
            lahve = [("mošt", 3), ("ocet", 0), ("voda", 8)]
            popisky = [f"{napis}: {litry} l" for napis, litry in lahve if litry > 0]
            print(popisky)
            """, ("Prázdná lahev podmínkou neprojde, z ostatních vznikne popisek.", "The empty bottle fails the condition, a label is made for the others.")))

    py.modify("r8_q06", "enchanter", ("Uprav: ceník lektvarů", "Modify: the potion price list"),
        ("Zaklínačka má dvojice (lektvar, cena). Funkce teď vrátí seznam názvů. Uprav ji, aby vrátila slovník: název a jeho cena po slevě v procentech, zaokrouhlená dolů na celé číslo. Lektvary, které by po slevě stály 0, vynech.",
         "The enchantress has pairs (potion, price). The function now returns a list of names. Change it to return a dictionary: the name and its price after a percentage discount, rounded down to a whole number. Leave out potions that would cost 0 after the discount."),
        entry="cenik",
        starter=code("""
            def cenik(lektvary, sleva):
                return [nazev for nazev, cena in lektvary]
        """),
        solution=code("""
            def cenik(lektvary, sleva):
                ceny = {nazev: cena * (100 - sleva) // 100 for nazev, cena in lektvary}
                return {nazev: cena for nazev, cena in ceny.items() if cena > 0}
        """),
        tests=[show([[["síla", 50], ["zrak", 15]], 10], {"síla": 45, "zrak": 13}), show([[["klid", 1], ["let", 80]], 50], {"let": 40}, "cena klesne na nulu"),
               hide([[], 20], {}, "žádný lektvar"), hide([[["růst", 9]], 0], {"růst": 9}, "bez slevy"), hide([[["růst", 9]], 100], {}, "sleva sto procent")],
        hints=[("Čím se zápis slovníku výrazem liší od seznamu?", "How does a dictionary comprehension differ from a list one?"),
               ("Klíč a hodnotu odděl dvojtečkou. Výběr podle hotové ceny můžeš udělat až ve druhém kroku přes items().", "Separate the key and value with a colon. You can select by the finished price in a second step with items().")],
        similar=vzor(("Délky jmen", "Name lengths"), """
            jmena = ["Ada", "Tobiáš"]
            delky = {jmeno: len(jmeno) for jmeno in jmena}
            print(delky)
            print([jmeno for jmeno, delka in delky.items() if delka > 3])
            """, ("Složené závorky s dvojtečkou vytvoří slovník. items() dává dvojice klíč a hodnota.",
                  "Braces with a colon build a dictionary. items() gives pairs of key and value.")))

    py.write("r8_q07", "golemsmith", ("Napiš: co do golema chybí", "Write: what the golem lacks"),
        ("Kovář golemů má slovník zásob a slovník s tím, co golem potřebuje. Vrať slovník chybějících věcí: název a kolik kusů ještě shání. Věci, kterých je dost, do výsledku nepatří. Co ve skladu vůbec není, má počet 0. Předané slovníky neměň.",
         "The golem smith has a dictionary of stock and a dictionary of what a golem needs. Return a dictionary of the missing things: the name and how many pieces are still needed. Things that are in sufficient supply do not belong in the result. What the store lacks completely counts as 0. Do not change the dictionaries you received."),
        entry="chybi",
        starter=code("""
            def chybi(sklad, potreba):
                pass
        """),
        solution=code("""
            def chybi(sklad, potreba):
                vysledek = {}
                for vec, kusu in potreba.items():
                    rozdil = kusu - sklad.get(vec, 0)
                    if rozdil > 0:
                        vysledek[vec] = rozdil
                return vysledek
        """),
        tests=[show([{"jíl": 5, "měď": 1}, {"jíl": 3, "měď": 4}], {"měď": 3}), show([{"jíl": 2}, {"runa": 1, "jíl": 2}], {"runa": 1}, "ve skladu vůbec není"),
               hide([{}, {}], {}, "nic není potřeba"), hide([{}, {"jíl": 7}], {"jíl": 7}, "prázdný sklad"),
               hide([{"jíl": 10, "zlato": 3}, {"jíl": 10}], {}, "přesně dost"), changed([{"jíl": 1}, {"jíl": 2, "měď": 1}], [{"jíl": 1}, {"jíl": 2, "měď": 1}], False)],
        hints=[("Který ze dvou slovníků určuje, na co se máš ptát?", "Which of the two dictionaries decides what to ask about?"),
               ("items() projde klíče i hodnoty najednou. Neznámý klíč ve skladu nahradí get.", "items() walks through keys and values together. get replaces an unknown key in the stock.")],
        similar=vzor(("Dluhy v hostinci", "Debts at the inn"), """
            utraty = {"Ota": 9, "Iva": 4}
            zaplaceno = {"Ota": 5, "Iva": 4}
            dluhy = {}
            for host, castka in utraty.items():
                zbyva = castka - zaplaceno.get(host, 0)
                if zbyva > 0:
                    dluhy[host] = zbyva
            print(dluhy)
            """, ("Cyklus jde po útratách, protože ty rozhodují, kdo může dlužit. Iva zaplatila všechno.",
                  "The loop goes over the spending, because that decides who may owe. Iva has paid everything.")))

    py.program("r8_q08", "golemsmith", ("Napiš program: nejčastější runa", "Write a program: the most common rune"),
        ("Golem nese kameny s runami. Napiš celý program: input() přečte jeden řádek s názvy run oddělenými mezerami a print vypíše nejčastější runu a kolikrát se objevila, třeba „led 2“. Při shodě vyhrává runa, která se na řádku objevila dřív. Pro prázdný řádek vypiš „žádná runa“. Cestu k výsledku si zvol sám.",
         "The golem carries stones with runes. Write a whole program: input() reads one line with rune names separated by spaces and print shows the most common rune and how many times it occurred, for example “led 2”. On a tie the rune that appeared on the line earlier wins. For an empty line print “žádná runa”. Choose your own way to the result."),
        starter=code("""
            runy = input().split()
        """),
        solution=code("""
            runy = input().split()
            pocty = {}
            for runa in runy:
                pocty[runa] = pocty.get(runa, 0) + 1

            if pocty:
                nejlepsi = max(pocty, key=lambda runa: pocty[runa])
                print(nejlepsi, pocty[nejlepsi])
            else:
                print("žádná runa")
        """),
        tests=[io("led oheň led\n", "led 2\n"), io("kov vítr vítr kov\n", "kov 2\n"), io("\n", "žádná runa\n", False),
               io("mlha\n", "mlha 1\n", False), io("a b c c b b\n", "b 3\n", False)],
        hints=[("Nejdřív spočítej výskyty všech run do slovníku, teprve pak vybírej. get(runa, 0) vrátí nulu pro runu, kterou ještě neznáš.", "First count the occurrences of all runes in a dictionary, only then choose. get(runa, 0) returns zero for a rune you have not met yet."),
               ("max(pocty, key=lambda runa: pocty[runa]) najde klíč s největším počtem. Slovník drží pořadí vložení a max při shodě vrátí první, prázdný slovník ale nesnese.", "max(pocty, key=lambda runa: pocty[runa]) finds the key with the largest count. A dictionary keeps insertion order and max returns the first on a tie, but it cannot take an empty dictionary.")],
        similar=vzor(("Písmena ve slově", "Letters in a word"), """
            pocty = {}
            for znak in "abeceda":
                pocty[znak] = pocty.get(znak, 0) + 1
            print(pocty)
            print(min(pocty, key=lambda znak: pocty[znak]))
            """, ("get(znak, 0) založí počítadlo i pro nový znak. min s key hledá klíč s nejmenší hodnotou, první je b.",
                  "get(znak, 0) starts a counter for a new letter too. min with key looks for the key with the smallest value, the first is b.")))

    py.write("r8_q09", "oracle", ("Napiš: nové a splněné vize", "Write: new and fulfilled visions"),
        ("Věštkyně si vize zapisuje opakovaně. Dostaneš seznam ze včerejška a z dneška. Vrať dvojici abecedně seřazených seznamů bez opakování: vize, které jsou dnes nové, a vize, které od včerejška zmizely.",
         "The oracle writes her visions down repeatedly. You get yesterday's list and today's. Return a pair of alphabetically sorted lists without repetition: the visions that are new today and the visions that have disappeared since yesterday."),
        entry="porovnej_vize",
        starter=code("""
            def porovnej_vize(vcera, dnes):
                pass
        """),
        solution=code("""
            def porovnej_vize(vcera, dnes):
                nove = set(dnes) - set(vcera)
                zmizele = set(vcera) - set(dnes)
                return sorted(nove), sorted(zmizele)
        """),
        tests=[show([["drak", "most"], ["most", "bouře", "bouře"]], [["bouře"], ["drak"]]), show([["vlk"], ["vlk", "vlk"]], [[], []], "nic se nezměnilo"),
               hide([[], []], [[], []], "žádná vize"), hide([["a"], []], [[], ["a"]], "dnes nic"),
               hide([["x"], ["z", "c", "b", "c"]], [["b", "c", "z"], ["x"]], "pořadí podle abecedy")],
        hints=[("Která kolekce si každou hodnotu pamatuje jen jednou?", "Which collection remembers every value only once?"),
               ("Množiny jde od sebe odečíst. Množina nemá pořadí, na konci ji proto seřaď.", "Sets can be subtracted from each other. A set has no order, so sort it at the end.")],
        similar=vzor(("Kdo přišel na obě hostiny", "Who came to both feasts"), """
            prvni = {"Ada", "Ota", "Iva"}
            druha = {"Iva", "Jan", "Ada"}
            print(sorted(prvni & druha))
            print(sorted(prvni | druha))
            """, ("& je průnik, tedy společné prvky, | sjednocení. sorted z množiny vytvoří seřazený seznam.",
                  "& is the intersection, the shared items, | is the union. sorted turns a set into an ordered list.")))

    py.fix("r8_q10", "apprentice", ("Oprav: zapomnětlivý rejstřík", "Fix: the forgetful index"),
        ("Učeň třídí svitky podle prvního písmene. Funkce má vrátit slovník: písmeno a seznam všech názvů, které jím začínají, v původním pořadí. V každé přihrádce ale zůstane jen poslední svitek. Názvy nejsou prázdné. Oprav ji.",
         "The apprentice files scrolls by their first letter. The function should return a dictionary: the letter and a list of all titles that start with it, in the original order. Only the last scroll stays in each slot though. Titles are never empty. Fix it."),
        entry="rejstrik",
        starter=code("""
            def rejstrik(nazvy):
                prihradky = {}
                for nazev in nazvy:
                    pismeno = nazev[0]
                    prihradky[pismeno] = [nazev]
                return prihradky
        """),
        solution=code("""
            def rejstrik(nazvy):
                prihradky = {}
                for nazev in nazvy:
                    pismeno = nazev[0]
                    if pismeno not in prihradky:
                        prihradky[pismeno] = []
                    prihradky[pismeno].append(nazev)
                return prihradky
        """),
        tests=[show([["mlha", "most", "led"]], {"m": ["mlha", "most"], "l": ["led"]}), show([["dub", "dým", "déšť"]], {"d": ["dub", "dým", "déšť"]}),
               hide([[]], {}, "žádný svitek"), hide([["a", "b", "a"]], {"a": ["a", "a"], "b": ["b"]}, "stejný název dvakrát")],
        hints=[("Co se stane s přihrádkou, když přijde druhý svitek na totéž písmeno?", "What happens to the slot when a second scroll with the same letter arrives?"),
               ("Prázdný seznam založ jen poprvé, název pak přidej do toho, který už v přihrádce je.", "Create the empty list only the first time, then add the title to the one already in the slot.")],
        similar=vzor(("Hosté podle stolu", "Guests by table"), """
            stoly = {}
            for host, stul in [("Ada", 1), ("Ota", 2), ("Iva", 1)]:
                stoly.setdefault(stul, []).append(host)
            print(stoly)
            """, ("setdefault vloží prázdný seznam, jen když klíč chybí, a vrátí seznam, který ve slovníku je.",
                  "setdefault inserts an empty list only when the key is missing and returns the list stored in the dictionary.")))

    py.modify("r8_q11", "oracle", ("Uprav: nejsilnější předzvěsti", "Modify: the strongest omens"),
        ("Věštkyně drží předzvěsti ve slovníku: jméno a síla. Funkce teď vrátí všechna jména podle abecedy. Uprav ji tak, aby vrátila jen nejsilnější předzvěsti jako texty „jméno (síla)“, od nejsilnější. Kolik jich má být nejvýš, říká parametr kolik. Při shodě rozhoduje abeceda.",
         "The oracle keeps omens in a dictionary: name and power. The function now returns all names alphabetically. Change it to return only the strongest omens as texts “name (power)”, starting with the strongest. The parameter kolik says how many there may be at most. The alphabet breaks ties."),
        entry="nejsilnejsi",
        starter=code("""
            def nejsilnejsi(predzvesti, kolik):
                return sorted(predzvesti)
        """),
        solution=code("""
            def nejsilnejsi(predzvesti, kolik):
                poradi = sorted(predzvesti.items(), key=lambda dvojice: (-dvojice[1], dvojice[0]))
                return [f"{jmeno} ({sila})" for jmeno, sila in poradi[:kolik]]
        """),
        tests=[show([{"havran": 3, "kometa": 9, "mlha": 5}, 2], ["kometa (9)", "mlha (5)"]), show([{"b": 1, "a": 1}, 5], ["a (1)", "b (1)"], "shoda a malý slovník"),
               hide([{}, 3], [], "žádná předzvěst"), hide([{"vlk": 4}, 0], [], "nulový počet"), hide([{"x": 10, "y": 9, "z": 100}, 3], ["z (100)", "x (10)", "y (9)"])],
        hints=[("Co ze slovníku potřebuješ mít při řazení po ruce?", "What do you need at hand from the dictionary while sorting?"),
               ("items() dá dvojice, které jdou řadit podle n-tice. Řez vezme jen začátek a krátký seznam mu nevadí.", "items() gives pairs that can be sorted by a tuple. A slice takes only the beginning and does not mind a short list.")],
        similar=vzor(("Nejlevnější zboží", "The cheapest goods"), """
            ceny = {"sůl": 4, "med": 12, "chléb": 3}
            nejlevnejsi = sorted(ceny.items(), key=lambda dvojice: dvojice[1])
            for zbozi, cena in nejlevnejsi[:2]:
                print(zbozi, cena)
            """, ("Dvojice se seřadí podle druhé složky a řez nechá první dvě.", "The pairs are sorted by their second part and the slice keeps the first two.")))

    py.hack("r8_q12", "archmage", ("Cvičný hack: výběr z grimoáru", "Practice hack: picking from the grimoire"),
        ("Tobiáš seřadí svá kouzla podle síly a sešle první z nich. Změň jen řádek s [EDIT], ať na první místo přijde to, které nezraní.",
         "Tobias sorts his spells by power and casts the first one. Change only the [EDIT] line so that the harmless one comes first."),
        "vyber_kouzla",
        code("""
            def vyber_kouzla(t, tobias):
                grimoar = [("blesk", 14), ("světlo", 0), ("jiskra", 6)]
                poradi = sorted(grimoar, key=lambda kouzlo: kouzlo[1], reverse=True)   # [EDIT]
                jmeno, sila = poradi[0]
                return {"hit": True, "damage": sila, "element": Element.LIGHTNING, "target": t}
        """),
        code("""
            def vyber_kouzla(t, tobias):
                grimoar = [("blesk", 14), ("světlo", 0), ("jiskra", 6)]
                poradi = sorted(grimoar, key=lambda kouzlo: kouzlo[1], reverse=False)   # [EDIT]
                jmeno, sila = poradi[0]
                return {"hit": True, "damage": sila, "element": Element.LIGHTNING, "target": t}
        """), points=1,
        hints=[("Které kouzlo je teď první a proč?", "Which spell comes first now and why?"),
               ("Směr řazení určuje jediný argument.", "A single argument sets the direction of sorting.")])

    py.concepts({
        "r8_d1": ["py_sorting", "py_comprehensions"],
        "r8_q01": ["py_sorting"],
        "r8_q02": ["py_sorting", "py_comprehensions", "py_tuples"],
        "r8_q03": ["py_sorting", "string"],
        "r8_q04": ["py_comprehensions", "py_dicts"],
        "r8_q05": ["py_comprehensions", "py_tuples"],
        "r8_q06": ["py_comprehensions", "py_dicts"],
        "r8_q07": ["py_dicts", "py_records"],
        "r8_q08": ["py_dicts", "py_sorting"],
        "r8_q09": ["py_dicts", "py_sorting"],
        "r8_q10": ["py_dicts", "arrays"],
        "r8_q11": ["py_sorting", "py_dicts", "py_comprehensions"],
        "r8_q12": ["py_sorting"],
    })
