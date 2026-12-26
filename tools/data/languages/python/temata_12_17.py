"""Python: kapitoly Kodexu, ukázky a úlohy na nástěnku pro oblasti 12 až 17.

Argumenty úloh jsou čísla, seznamy a slovníky. Samotný text hra v zadání z nástěnky převádí na číslo, proto je vždy v seznamu.
"""
from kit import code


def zkus(*vstupy):
    """Testy úlohy: poslední dva vstupy jsou skryté, výsledky spočítá vzorové řešení."""
    return [{"args": list(vstup), "visible": i < len(vstupy) - 2} for i, vstup in enumerate(vstupy)]


def fill(py):
    # ---------------------------------------------------------------- oblast 12
    py.topic("py_algorithms", 12, ("Připrav si výpočet předem", "Prepare the calculation in advance"),
        ("Než začneš psát cyklus v cyklu, zeptej se, co se počítá pořád dokola. Průběžné součty spočítáš jednou a součet libovolného úseku je pak rozdíl dvou z nich: stavy[b] - stavy[a]. V seřazených datech zase stačí půlit: prostřední hodnota pokaždé vyřadí polovinu zbytku.",
         "Before you write a loop inside a loop, ask what is being calculated over and over. Running totals are computed once, and the sum of any range is then the difference of two of them: stavy[b] - stavy[a]. In sorted data halving is enough: the middle value rules out half of the rest every time."),
        ("Průběžných stavů je o jeden víc než čísel, první je 0. Kdo na nulu zapomene, přijde o první prvek úseku.", "There is one more running total than there are numbers, the first being 0. Forget the zero and you lose the first item of the range."),
        code("""
            from itertools import accumulate

            zasoby = [4, 1, {v}, 2]
            stavy = list(accumulate(zasoby, initial=0))
            print(stavy[3] - stavy[1])
        """), 6, ["11", "7", "6"],
        ("Stavy jsou 0, 4, 5, 11, 13. Rozdíl 11 - 4 je součet druhého a třetího čísla.", "The totals are 0, 4, 5, 11, 13. The difference 11 - 4 is the sum of the second and third number."),
        ("Vrať největší součet k čísel stojících za sebou. Číslo k je aspoň 1 a nejvýš délka seznamu. Zkus to tak, aby se při posunu nesčítal celý úsek znovu.",
         "Return the largest sum of k consecutive numbers. The number k is at least 1 and at most the length of the list. Try not to add the whole range again at every shift."),
        "def cviceni(cisla, k):\n    pass\n", code("""
            from itertools import accumulate


            def cviceni(cisla, k):
                stavy = list(accumulate(cisla, initial=0))
                return max(konec - zacatek for zacatek, konec in zip(stavy, stavy[k:]))
        """), correct=1, tests=zkus([[2, 5, 1, 7], 2], [[3, 3, 9], 1], [[4, 4], 2], [[-5, -1, -9], 1], [[1, -2, 8, 8, -3, 1], 3]))
    py.practice("py_algorithms", ("Zpátky na stejném stavu", "Back at the same balance"),
        ("Seznam obsahuje změny zásob. Vrať délku nejdelšího souvislého úseku, ve kterém se změny navzájem vyruší (součet je nula). Když takový není, vrať 0. Projdi seznam jen jednou.",
         "The list holds stock changes. Return the length of the longest contiguous run in which the changes cancel out (sum to zero). If there is none, return 0. Go through the list only once."),
        "def cviceni(zmeny):\n    pass\n", code("""
            def cviceni(zmeny):
                prvni_vyskyt = {0: 0}
                stav = nejdelsi = 0
                for i, zmena in enumerate(zmeny, 1):
                    stav += zmena
                    zacatek = prvni_vyskyt.setdefault(stav, i)
                    nejdelsi = max(nejdelsi, i - zacatek)
                return nejdelsi
        """), tests=zkus([[3, 2, -2, 1]], [[1, 2]], [[4, -4, 0, 5]], [[]], [[7, 1, -1, 4, -4, 0]]))
    py.practice("py_algorithms", ("Kolik řad unese náklad", "How many rows for the load"),
        ("Čtvercový sklad má x řad po x místech. Vrať nejmenší x, do kterého se vejde n beden. Neprocházej všechna x od nuly, půl rozsah možných odpovědí.",
         "A square warehouse has x rows of x places. Return the smallest x that holds n crates. Do not walk through every x from zero, halve the range of possible answers."),
        "def cviceni(n):\n    pass\n", code("""
            def cviceni(n):
                od, do = 0, n
                while od < do:
                    stred = (od + do) // 2
                    if stred * stred >= n:
                        do = stred
                    else:
                        od = stred + 1
                return od
        """), tests=zkus(["{a}"], [16], ["{b}"], [0], [1000001]), params={"a": [2, 60], "b": [1000, 9000]})

    py.topic("py_collections", 12, ("Hotové kolekce", "Ready-made collections"),
        ("Modul collections má kolekce pro časté práce. Counter(data) spočítá výskyty: pocty[x] je počet, neznámé x má 0 a pocty.most_common(3) vrátí tři nejčastější dvojice (hodnota, počet). defaultdict(list) si pro nový klíč sám založí prázdný seznam. deque(data) je fronta, která rychle pracuje na obou koncích: append a pop vpravo, appendleft a popleft vlevo, remove(x) vyjme první výskyt x (a skončí ValueError, když tam není). Modul heapq udrží v seznamu haldu: heapify(seznam) ji vytvoří, heappush(halda, x) přidá a heappop(halda) vydá vždy nejmenší prvek. heapq.nsmallest(3, data) a nlargest(3, data) vyberou pár krajních hodnot bez řazení všeho a umějí i key.",
         "The collections module has collections for common jobs. Counter(data) counts occurrences: pocty[x] is the count, an unknown x has 0 and pocty.most_common(3) returns the three most frequent pairs (value, count). defaultdict(list) creates an empty list for a new key by itself. deque(data) is a queue that works quickly at both ends: append and pop on the right, appendleft and popleft on the left, remove(x) takes out the first x (and ends with a ValueError when it is not there). The heapq module keeps a heap in a list: heapify(seznam) makes it, heappush(halda, x) adds and heappop(halda) always gives the smallest item. heapq.nsmallest(3, data) and nlargest(3, data) pick a few extreme values without sorting everything, and they accept key too."),
        ("Halda není seřazený seznam. Jistý je jen první prvek, zbytek vydá popořadě teprve heappop.", "A heap is not a sorted list. Only the first item is certain; the rest comes in order only through heappop."),
        code("""
            from collections import Counter, deque

            fronta = deque(["Eva", "Ota"])
            fronta.append("Jan")
            fronta.appendleft("Iva")
            prvni = fronta.popleft()

            pocty = Counter([1, 2, 1, {v}])
            print(prvni, len(fronta), pocty[1])
        """), 1, ["Iva 3 3", "Eva 3 3", "Iva 4 2"],
        ("Iva se postavila dopředu, a proto odešla první. Zbyli tři. Jednička je v seznamu třikrát.", "Iva stepped to the front, so she left first. Three remained. The number one is in the list three times."),
        ("Vrať hodnoty, které jsou v seznamu právě jednou, vzestupně seřazené.", "Return the values that occur in the list exactly once, sorted ascending."),
        "def cviceni(hodnoty):\n    pass\n", code("""
            from collections import Counter


            def cviceni(hodnoty):
                pocty = Counter(hodnoty)
                return sorted(hodnota for hodnota, pocet in pocty.items() if pocet == 1)
        """), correct=0, tests=zkus([[5, 2, 5, 9]], [[1, 1]], [["b", "a", "c", "b"]], [[]], [[3, 3, 3, 0, -1]]))
    py.practice("py_collections", ("Rozdělení do oddílů", "Into the squads"),
        ("Dostaneš dvojice [oddíl, jméno]. Vrať slovník, který každému oddílu přiřadí seznam jeho jmen v pořadí, v jakém přišla. Jméno, které v oddílu už je, podruhé nepřidávej.",
         "You receive pairs [squad, name]. Return a dictionary that gives each squad the list of its names in the order they came. Do not add a name that is already in the squad."),
        "def cviceni(dvojice):\n    pass\n", code("""
            from collections import defaultdict


            def cviceni(dvojice):
                oddily = defaultdict(list)
                for oddil, jmeno in dvojice:
                    if jmeno not in oddily[oddil]:
                        oddily[oddil].append(jmeno)
                return dict(oddily)
        """), tests=zkus([[["stráž", "Eva"], ["kuchyň", "Ota"], ["stráž", "Jan"]]], [[["stráž", "Eva"], ["stráž", "Eva"]]], [[]], [[["a", "X"], ["b", "X"], ["a", "Y"], ["a", "X"]]]))
    py.practice("py_collections", ("Unavení nosiči", "Tired porters"),
        ("Seznam říká, za kolik minut je který nosič volný. Každou další bednu vezme ten, kdo je volný nejdřív, a jeho čas tím vzroste o 5. Vrať seřazené časy všech nosičů po rozdání n beden. Seznam nosičů není prázdný.",
         "The list says in how many minutes each porter is free. The next crate always goes to whoever is free first, and that porter's time grows by 5. Return the sorted times of all porters after n crates have been handed out. The list of porters is not empty."),
        "def cviceni(casy, n):\n    pass\n", code("""
            import heapq


            def cviceni(casy, n):
                volni = list(casy)
                heapq.heapify(volni)
                for _ in range(n):
                    nejdriv = heapq.heappop(volni)
                    heapq.heappush(volni, nejdriv + 5)
                return sorted(volni)
        """), tests=zkus([[0, 3, 9], 2], [[4], "{a}"], [[2, 2], 1], [[7, 1], 0], [[0, 1, 2, 3], 11]), params={"a": [2, 6]})

    py.topic("py_complexity", 12, ("Kolik kroků to stojí", "How many steps it costs"),
        ("Cenu postupu měř tím, jak roste s počtem dat n. Jeden průchod je O(n), cyklus v cyklu O(n²), půlení O(log n) a řazení O(n log n). Hledání v množině nebo ve slovníku trvá v průměru stejně dlouho pro deset prvků i pro milion, píše se O(1).",
         "Measure the cost of a method by how it grows with the amount of data n. One pass is O(n), a loop inside a loop O(n²), halving O(log n) and sorting O(n log n). Looking something up in a set or a dictionary takes on average the same time for ten items or a million, written O(1)."),
        ("Podmínka „x in seznam“ uvnitř cyklu je skrytý druhý cyklus. S množinou místo seznamu zmizí.", "The condition “x in list” inside a loop is a hidden second loop. With a set instead of a list it disappears."),
        code("""
            kroky = 0
            for i in range({v}):
                for j in range(i):
                    kroky += 1
            print(kroky)
        """), 5, ["25", "5", "10"],
        ("Vnitřní cyklus proběhne 0, 1, 2, 3 a 4krát, dohromady 10krát. Pro desetkrát větší číslo to bude asi stokrát víc, je to O(n²).",
         "The inner loop runs 0, 1, 2, 3 and 4 times, 10 in total. For a number ten times larger it is about a hundred times more: O(n²)."),
        ("Vrať True, když dvě čísla na různých místech seznamu dají dohromady hledaný součet. Stačí jediný průchod seznamem, když si pamatuješ, co už jsi viděl.",
         "Return True when two numbers at different places in the list add up to the wanted sum. A single pass is enough if you remember what you have already seen."),
        "def cviceni(cisla, soucet):\n    pass\n", code("""
            def cviceni(cisla, soucet):
                videne = set()
                for cislo in cisla:
                    if soucet - cislo in videne:
                        return True
                    videne.add(cislo)
                return False
        """), correct=2, tests=zkus([[3, 8, 5], 13], [[4, 1], 8], [[4, 4], 8], [[], 0], [[-2, 9, 2], 0]))
    py.practice("py_complexity", ("Kolikrát jde půlit", "How many halvings"),
        ("Vrať, kolikrát musíš n beze zbytku i se zbytkem dělit dvěma dolů (n // 2), než zbude 1. Pro n = 1 je to 0. Tolik kroků potřebuje půlení mezi n položkami.",
         "Return how many times you must halve n rounding down (n // 2) before 1 is left. For n = 1 it is 0. That is how many steps halving needs among n items."),
        "def cviceni(n):\n    pass\n", code("""
            def cviceni(n):
                kroku = 0
                while n > 1:
                    n //= 2
                    kroku += 1
                return kroku
        """), tests=zkus(["{a}"], [8], ["{b}"], [1], [1000000]), params={"a": [2, 40], "b": [200, 5000]})
    py.practice("py_complexity", ("Dva seřazené seznamy", "Two sorted lists"),
        ("Oba seznamy jsou seřazené vzestupně a hodnoty se v žádném neopakují. Vrať hodnoty, které jsou v prvním a chybějí ve druhém, zase vzestupně. Druhý seznam neprocházej pro každou hodnotu znovu.",
         "Both lists are sorted ascending and no value repeats within either. Return the values that are in the first and missing from the second, again ascending. Do not walk the second list again for every value."),
        "def cviceni(prvni, druhy):\n    pass\n", code("""
            def cviceni(prvni, druhy):
                zname = set(druhy)
                return [hodnota for hodnota in prvni if hodnota not in zname]
        """), tests=zkus([[1, 3, 5, 8], [3, 4, 8]], [[2, 6], []], [[1, 2], [1, 2]], [[], [5]], [[0, 9], [-1, 1, 9]]))

    # ---------------------------------------------------------------- oblast 13
    py.topic("py_mutability", 13, ("Co se mění a co ne", "What changes and what does not"),
        ("Seznam, slovník a množina se mění na místě a změnu vidí každé jméno, které na ně ukazuje. Číslo, text a n-tice se nemění, operace vrátí novou hodnotu. seznam.copy() kopíruje jen vnější úroveň, deepcopy(seznam) všechny, přineseš ji přes from copy import deepcopy. @dataclass(frozen=True) vyrobí objekt, do kterého už nejde zapsat, a replace(objekt, vek=5) z modulu dataclasses z něj udělá upravenou kopii.",
         "A list, a dictionary and a set change in place, and every name pointing at them sees the change. A number, a text and a tuple do not change; operations return a new value. seznam.copy() copies only the outer level, deepcopy(seznam) all of them; you get it with from copy import deepcopy. @dataclass(frozen=True) makes an object that cannot be written to, and replace(objekt, vek=5) from the dataclasses module makes an altered copy of it."),
        ("Výchozí hodnota parametru vznikne jednou. def pridej(x, seznam=[]) používá při všech voláních tentýž seznam, správně je seznam=None.",
         "A parameter's default value is created once. def pridej(x, seznam=[]) uses the same list in every call; the right way is seznam=None."),
        code("""
            puvodni = [1, 2]
            druhe_jmeno = puvodni
            kopie = puvodni.copy()
            druhe_jmeno.append({v})
            print(len(puvodni), len(kopie))
        """), 4, ["2 2", "3 2", "3 3"],
        ("Druhé jméno patří témuž seznamu, a ten proto narostl. Kopie zůstala, jaká byla.", "The second name belongs to the same list, so the list grew. The copy stayed as it was."),
        ("Vrať dvojici: předaný seznam beze změny a novou verzi, ve které je na indexu i hodnota x.", "Return a pair: the given list unchanged and a new version with the value x at index i."),
        "def cviceni(seznam, i, x):\n    seznam[i] = x\n    return seznam, seznam\n", code("""
            def cviceni(seznam, i, x):
                novy = seznam.copy()
                novy[i] = x
                return seznam, novy
        """), correct=1, tests=zkus([[1, 2, 3], 1, "{a}"], [["a"], 0, 0], [[5, 6], -1, 9], [[0], 0, 7]), params={"a": [10, 90]})
    py.practice("py_mutability", ("Úhlopříčka", "The diagonal"),
        ("Vrať čtvercovou tabulku n × n jako seznam řádků. Na úhlopříčce jsou jedničky, jinde nuly. Rozepsané řešení plní všechny řádky stejně, protože je to pořád jeden řádek. Oprav ho.",
         "Return a square table n × n as a list of rows. Ones on the diagonal, zeros elsewhere. The draft fills all rows alike because it is the same row again and again. Fix it."),
        code("""
            def cviceni(n):
                tabulka = [[0] * n] * n
                for i in range(n):
                    tabulka[i][i] = 1
                return tabulka
        """), code("""
            def cviceni(n):
                tabulka = [[0] * n for _ in range(n)]
                for i in range(n):
                    tabulka[i][i] = 1
                return tabulka
        """), tests=zkus([2], ["{a}"], [1], [0]), params={"a": [3, 5]})
    py.practice("py_mutability", ("Zdražený ceník", "A dearer price list"),
        ("Záznam má klíče misto a ceny, pod klíčem ceny je slovník zboží: cena. Vrať seznam [původní záznam, nový záznam], v novém je každá cena vyšší o přirážku. Původní záznam se nesmí změnit na žádné úrovni.",
         "A record has the keys misto and ceny; under ceny there is a dictionary goods: price. Return the list [original record, new record], where every price in the new one is higher by the surcharge. The original must not change on any level."),
        "def cviceni(zaznam, prirazka):\n    pass\n", code("""
            from copy import deepcopy


            def cviceni(zaznam, prirazka):
                novy = deepcopy(zaznam)
                for zbozi in novy["ceny"]:
                    novy["ceny"][zbozi] += prirazka
                return [zaznam, novy]
        """), tests=zkus([{"misto": "trh", "ceny": {"sul": 3, "med": 8}}, "{a}"], [{"misto": "brod", "ceny": {}}, 2], [{"misto": "hrad", "ceny": {"len": 0}}, 1], [{"misto": "mlýn", "ceny": {"mouka": 4}}, 0]),
        params={"a": [1, 9]})

    py.topic("py_closures", 13, ("Uzávěr: funkce s pamětí", "Closures: a function with memory"),
        ("Funkce definovaná uvnitř jiné vidí její proměnné i poté, co ta vnější skončila. Taková dvojice funkce a zapamatovaných proměnných je uzávěr. Každé volání vnější funkce vytvoří novou, nezávislou paměť. Chceš-li zapamatovanou proměnnou přepsat, ohlas ji slovem nonlocal.",
         "A function defined inside another one sees its variables even after the outer one has finished. This pair of a function and remembered variables is a closure. Every call of the outer function creates a new, independent memory. To reassign a remembered variable, declare it with nonlocal."),
        ("Uzávěr si pamatuje proměnnou, ne její tehdejší hodnotu. Funkce vyrobené v cyklu proto všechny vidí poslední hodnotu řídicí proměnné.",
         "A closure remembers the variable, not the value it had at the time. Functions created in a loop therefore all see the last value of the loop variable."),
        code("""
            def nasobic(k):
                return lambda x: x * k

            trikrat = nasobic(3)
            petkrat = nasobic(5)
            print(trikrat({v}))
        """), 4, ["20", "7", "12"],
        ("trikrat si pamatuje k = 3. Vznik druhé funkce s k = 5 na tom nic nezměnil.", "trikrat remembers k = 3. Creating the second function with k = 5 changed nothing about that."),
        ("Napiš nove_minimum(), která vrátí funkci. Ta při každém zavolání s číslem vrátí nejmenší číslo, jaké zatím dostala. V cviceni ji zavolej postupně pro každé číslo seznamu a vrať seznam odpovědí.",
         "Write nove_minimum() returning a function. With each call that function returns the smallest number it has received so far. In cviceni call it for each number of the list in turn and return the list of answers."),
        "def nove_minimum():\n    pass\n\n\ndef cviceni(cisla):\n    pass\n", code("""
            def nove_minimum():
                nejmensi = None

                def pridej(cislo):
                    nonlocal nejmensi
                    if nejmensi is None or cislo < nejmensi:
                        nejmensi = cislo
                    return nejmensi

                return pridej


            def cviceni(cisla):
                pridej = nove_minimum()
                return [pridej(cislo) for cislo in cisla]
        """), correct=2, tests=zkus([[5, 7, 2, 4]], [[3]], [[9, 0, 1]], [[]], [[-1, -4, 6, -9]]))
    py.practice("py_closures", ("Omezený počet použití", "A limited number of uses"),
        ("Napiš omez(funkce, k), která vrátí funkci s nejvýš k použitími. Dokud použití zbývají, vrátí výsledek původní funkce, potom už jen None. V cviceni takhle omez zdvojnásobení čísla a použij ho postupně na celý seznam.",
         "Write omez(funkce, k) returning a function with at most k uses. While uses remain it returns the original function's result, afterwards just None. In cviceni limit the doubling of a number like this and apply it to the whole list in turn."),
        "def cviceni(k, cisla):\n    pass\n", code("""
            def omez(funkce, k):
                zbyva = k

                def obal(x):
                    nonlocal zbyva
                    if zbyva == 0:
                        return None
                    zbyva -= 1
                    return funkce(x)

                return obal


            def cviceni(k, cisla):
                zdvoj = omez(lambda x: 2 * x, k)
                return [zdvoj(cislo) for cislo in cisla]
        """), tests=zkus([2, [1, 5, 8]], [4, [0, 3]], ["{a}", [1, 1, 1, 1, 1]], [0, [7]], [1, []]), params={"a": [1, 4]})
    py.practice("py_closures", ("Slož dvě funkce", "Compose two functions"),
        ("Napiš sloz(f, g), která vrátí funkci počítající g(f(x)). V cviceni jejím použitím vytvoř funkci „přičti a, potom vynásob b“, složenou funkci slož ještě samu se sebou a vrať její výsledek pro x.",
         "Write sloz(f, g) returning a function that computes g(f(x)). In cviceni use it to make the function “add a, then multiply by b”, compose that function with itself and return its result for x."),
        "def cviceni(x, a, b):\n    pass\n", code("""
            def sloz(f, g):
                return lambda x: g(f(x))


            def cviceni(x, a, b):
                jednou = sloz(lambda cislo: cislo + a, lambda cislo: cislo * b)
                return sloz(jednou, jednou)(x)
        """), tests=zkus([1, 2, 3], ["{a}", 1, 2], [4, 0, 5], [0, 0, 7], [2, -2, -1]), params={"a": [2, 9]})

    # ---------------------------------------------------------------- oblast 14
    py.topic("py_cleanup", 14, ("Úklid za všech okolností", "Clean-up under all circumstances"),
        ("Co otevřeš, musíš zavřít, i když uprostřed nastane chyba. Příkaz with to pohlídá. Vlastní kontext napíšeš jako třídu se dvěma metodami. __enter__(self) proběhne na začátku bloku a co vrátí, uloží se do jména za as. __exit__(self, druh, chyba, stopa) proběhne při odchodu z bloku vždycky. Její tři parametry popisují výjimku, která blok přerušila: druh je třída výjimky, chyba výjimka sama a stopa místo v programu. Když blok skončil v pořádku, jsou všechny tři None. Podmínka if druh is not None tedy znamená „stala se chyba“. Pro jednorázový úklid stačí finally. V oblasti 16 poznáš yield a s ním kratší zápis kontextu, dekorátor contextlib.contextmanager.",
         "What you open you must close, even when an error happens in the middle. The with statement takes care of it. You write your own context as a class with two methods. __enter__(self) runs at the start of the block and what it returns goes to the name after as. __exit__(self, druh, chyba, stopa) always runs on leaving the block. Its three parameters describe the exception that broke the block: druh is the class of the exception, chyba the exception itself and stopa the place in the program. When the block ended well, all three are None. The condition if druh is not None therefore means “an error happened”. For a one-off clean-up finally is enough. In region 16 you will meet yield and with it a shorter way to write a context, the decorator contextlib.contextmanager."),
        ("Když __exit__ vrátí True, výjimka se tiše ztratí. Běžný úklid nevrací nic a chybu pustí dál.", "When __exit__ returns True, the exception silently disappears. Ordinary clean-up returns nothing and lets the error through."),
        code("""
            denik = []

            class Dvere:
                def __enter__(self):
                    denik.append("odemčeno")

                def __exit__(self, druh, chyba, stopa):
                    if druh is None:
                        denik.append("zamčeno")
                    else:
                        denik.append("zamčeno po chybě")

            try:
                with Dvere():
                    denik.append(str(10 // {v}))
            except ZeroDivisionError:
                denik.append("chyba")
            print(", ".join(denik))
        """), 0, ["odemčeno, zamčeno po chybě, chyba", "odemčeno, chyba, zamčeno po chybě", "odemčeno, chyba"],
        ("Dělení nulou přeruší blok. Nejdřív proběhne __exit__ a teprve potom se výjimka dostane k except.", "Division by zero breaks the block. First __exit__ runs and only then does the exception get to except."),
        ("Napiš kontext Kohoutek, který při vstupu zvýší stav[\"otevreno\"] o 1 a při odchodu ho o 1 sníží. Pro každé číslo spočítej uvnitř with podíl 100 // číslo, při dělení nulou si zapiš None. Vrať dvojici seznam výsledků a stav[\"otevreno\"] na konci.",
         "Write a context Kohoutek that raises stav[\"otevreno\"] by 1 on entering and lowers it by 1 on leaving. For each number compute 100 // number inside with; for division by zero note down None. Return a pair: the list of results and stav[\"otevreno\"] at the end."),
        code("""
            class Kohoutek:
                def __init__(self, stav):
                    self.stav = stav

                def __enter__(self):
                    self.stav["otevreno"] += 1


            def cviceni(cisla):
                stav = {"otevreno": 0}
                return [], stav["otevreno"]
        """), code("""
            class Kohoutek:
                def __init__(self, stav):
                    self.stav = stav

                def __enter__(self):
                    self.stav["otevreno"] += 1

                def __exit__(self, druh, chyba, stopa):
                    self.stav["otevreno"] -= 1


            def cviceni(cisla):
                stav = {"otevreno": 0}
                vysledky = []
                for cislo in cisla:
                    try:
                        with Kohoutek(stav):
                            vysledky.append(100 // cislo)
                    except ZeroDivisionError:
                        vysledky.append(None)
                return vysledky, stav["otevreno"]
        """), correct=0, tests=zkus([[5, 0, 20]], [["{a}"]], [[7, 50]], [[0, 0]], [[-3, 0]]))
    py.practice("py_cleanup", ("Dočasné nastavení", "A temporary setting"),
        ("Napiš kontext Docasne(nastaveni, hodnota) jako třídu s metodami __enter__ a __exit__. Uvnitř bloku má klíč \"jas\" novou hodnotu, po něm zase tu původní. Když klíč předtím chyběl, zase zmizí. Pomůže ti kopie slovníku: nastaveni.clear() slovník vyprázdní a nastaveni.update(kopie) ho z kopie znovu naplní. Vrať trojici: jas uvnitř bloku, slovník po normálním konci bloku a slovník po bloku, ve kterém nastala chyba ValueError.",
         "Write a context Docasne(nastaveni, hodnota) as a class with the methods __enter__ and __exit__. Inside the block the key \"jas\" has the new value, after it the original one again. If the key was missing before, it disappears again. A copy of the dictionary helps: nastaveni.clear() empties the dictionary and nastaveni.update(kopie) fills it again from the copy. Return a triple: jas inside the block, the dictionary after the block ends normally and the dictionary after a block in which a ValueError occurred."),
        "def cviceni(nastaveni, hodnota):\n    pass\n", code("""
            class Docasne:
                def __init__(self, nastaveni, hodnota):
                    self.nastaveni = nastaveni
                    self.hodnota = hodnota

                def __enter__(self):
                    self.puvodni = self.nastaveni.copy()
                    self.nastaveni["jas"] = self.hodnota

                def __exit__(self, druh, chyba, stopa):
                    self.nastaveni.clear()
                    self.nastaveni.update(self.puvodni)


            def cviceni(nastaveni, hodnota):
                with Docasne(nastaveni, hodnota):
                    uvnitr = nastaveni["jas"]
                po_konci = dict(nastaveni)
                try:
                    with Docasne(nastaveni, hodnota):
                        raise ValueError("zkouška")
                except ValueError:
                    pass
                return uvnitr, po_konci, nastaveni
        """), tests=zkus([{"jas": 3, "zvuk": 1}, "{a}"], [{"zvuk": 2}, 5], [{}, 0], [{"jas": 0}, 9]), params={"a": [4, 9]})
    py.practice("py_cleanup", ("Čtyři větve", "Four branches"),
        ("Převeď každý text v seznamu na celé číslo a veď deník. Při úspěchu zapiš číslo, při ValueError zapiš \"chyba\" a po každém textu, ať dopadl jakkoli, zapiš \"dál\". Když narazíš na text \"stop\", skonči hned po jeho \"dál\". Na úplný konec deníku patří vždy \"konec\".",
         "Convert each text in the list to a whole number and keep a log. On success log the number, on ValueError log \"chyba\", and after every text, however it went, log \"dál\". When you meet the text \"stop\", finish right after its \"dál\". The very last entry of the log is always \"konec\"."),
        "def cviceni(texty):\n    pass\n", code("""
            def cviceni(texty):
                denik = []
                for text in texty:
                    try:
                        if text == "stop":
                            break
                        cislo = int(text)
                    except ValueError:
                        denik.append("chyba")
                    else:
                        denik.append(cislo)
                    finally:
                        denik.append("dál")
                denik.append("konec")
                return denik
        """), tests=zkus([["4", "x"]], [["1", "stop", "2"]], [[]], [["stop"]], [["", "0", "7"]]))

    py.topic("py_validation", 14, ("Nevěř cizím datům", "Do not trust foreign data"),
        ("Vstup od lidí kontroluj na jednom místě, hned na kraji programu, a dál už pracuj jen s hotovými správnými hodnotami. Ověř postupně, že údaj existuje, má správný typ, správný tvar a rozumný rozsah. Typ zjistí isinstance(vek, int), odpoví True, nebo False. Tvar textu popíše vzor z modulu re. [0-9] je jedna číslice, [A-Z] jedno velké písmeno a [abc] jeden z vyjmenovaných znaků. Značka za znakem nebo závorkou říká, kolikrát tam smí být: ? nejvýš jednou, + aspoň jednou, * kolikrát chceš, i ani jednou, {2} přesně dvakrát a {1,3} jednou až třikrát. re.fullmatch(r\"-?[0-9]{1,3}\", text) tedy pustí nepovinné minus a za ním jednu až tři číslice. Pro text, který nesedí, vrátí None.",
         "Check input from people in one place, right at the edge of the program, and work only with finished valid values from there on. Verify step by step that the item exists, has the right type, the right shape and a sensible range. isinstance(vek, int) checks the type and answers True or False. A pattern from the re module describes the shape of a text. [0-9] is one digit, [A-Z] one capital letter and [abc] one of the listed characters. A mark after a character or bracket says how many times it may occur: ? at most once, + at least once, * any number of times, even none, {2} exactly twice and {1,3} one to three times. So re.fullmatch(r\"-?[0-9]{1,3}\", text) lets through an optional minus followed by one to three digits. For a text that does not fit it returns None."),
        ("re.match hlídá jen začátek textu, takže pustí i „12abc“. Na kontrolu celého textu patří re.fullmatch.", "re.match watches only the start of the text, so it lets “12abc” through. To check the whole text use re.fullmatch."),
        code("""
            import re

            text = str({v})
            print(bool(re.fullmatch(r"-?[1-9][0-9]*", text)))
        """), 0, ["True", "None", "False"],
        ("Minus je nepovinné a hvězdička dovolí i žádnou další číslici. První číslice ale musí být od 1 do 9, a proto nula nesedí.", "The minus is optional and the star allows no further digit at all. But the first digit must be 1 to 9, so zero does not fit."),
        ("Seznam má obsahovat hody kostkou, tedy celá čísla 1 až 6. Vrať indexy všeho, co hodem není: jiná čísla, texty, None i True a False. Pozor, isinstance(True, int) platí, bool je druh celého čísla.",
         "The list should contain dice rolls, whole numbers 1 to 6. Return the indexes of everything that is not a roll: other numbers, texts, None and also True and False. Beware, isinstance(True, int) holds, bool is a kind of whole number."),
        "def cviceni(hody):\n    pass\n", code("""
            def je_hod(hodnota):
                return isinstance(hodnota, int) and not isinstance(hodnota, bool) and 1 <= hodnota <= 6


            def cviceni(hody):
                return [i for i, hodnota in enumerate(hody) if not je_hod(hodnota)]
        """), correct=2, tests=zkus([[3, 7, 6, 0]], [["4", 5, None]], [[1, 2]], [[]], [[True, 1, False, [2], -1]]))
    py.practice("py_validation", ("Všechny chyby najednou", "All errors at once"),
        ("Formulář je slovník. Vrať abecedně seřazený seznam klíčů, které jsou špatně: jmeno musí být neprázdný text, vek celé číslo 0 až 150 a mesto, pokud ho někdo vyplnil, musí být text. Chybějící jmeno nebo vek jsou chyba, chybějící mesto není.",
         "The form is a dictionary. Return an alphabetically sorted list of the keys that are wrong: jmeno must be a non-empty text, vek a whole number 0 to 150, and mesto, if anyone filled it in, must be a text. A missing jmeno or vek is an error, a missing mesto is not."),
        "def cviceni(formular):\n    pass\n", code("""
            KONTROLY = {
                "jmeno": lambda x: isinstance(x, str) and x.strip() != "",
                "mesto": lambda x: isinstance(x, str),
                "vek": lambda x: isinstance(x, int) and 0 <= x <= 150,
            }


            def cviceni(formular):
                doplneny = {"jmeno": None, "vek": None, "mesto": "", **formular}
                return sorted(klic for klic, kontrola in KONTROLY.items() if not kontrola(doplneny[klic]))
        """), tests=zkus([{"jmeno": "Eva", "vek": 30}], [{"jmeno": "", "vek": 200, "mesto": 5}], [{"vek": 0}], [{}], [{"jmeno": "Jan", "vek": "20", "mesto": "Brod"}]))
    py.practice("py_validation", ("Souřadnice z textu", "Coordinates from text"),
        ("Každý text má tvar písmeno A až H a za ním číslice 1 až 8, třeba „C5“. Vrať seznam dvojic [sloupec, řádek] číslovaných od nuly, tedy [2, 4]. Za text ve špatném tvaru dej None. Malá písmena a mezery jsou špatný tvar.",
         "Each text has the shape letter A to H followed by a digit 1 to 8, such as “C5”. Return a list of pairs [column, row] numbered from zero, here [2, 4]. Put None for a text of a wrong shape. Lower-case letters and spaces are a wrong shape."),
        "def cviceni(texty):\n    pass\n", code("""
            import re


            def cviceni(texty):
                mista = []
                for text in texty:
                    if re.fullmatch(r"[A-H][1-8]", text):
                        mista.append([ord(text[0]) - ord("A"), int(text[1]) - 1])
                    else:
                        mista.append(None)
                return mista
        """), tests=zkus([["C5", "A1"]], [["H8", "I1", "A9"]], [["c5", "C5 "]], [[]], [["", "B", "D10", "E4"]]))

    # ---------------------------------------------------------------- oblast 15
    py.topic("py_testing", 15, ("Testy, které něco hlídají", "Tests that guard something"),
        ("Test spustí kousek programu a porovná výsledek s tím, co má vyjít. Stačí na to assert podmínka, která při nepravdě vyvolá AssertionError. Ve větším projektu napiš třídu odvozenou od unittest.TestCase: každá metoda test_… je jedna zkouška a setUp připraví data před každou z nich. self.assertEqual(výsledek, očekávání) porovná dvě hodnoty, self.assertTrue(x) čeká pravdu a blok with self.assertRaises(ValueError): projde, jen když v něm ta výjimka nastane. Zkoušej běžný případ, obě strany každé hranice a prázdný vstup.",
         "A test runs a piece of the program and compares the result with what should come out. assert condition is enough for that; it raises AssertionError when the condition is false. In a larger project write a class derived from unittest.TestCase: every method test_… is one test and setUp prepares the data before each of them. self.assertEqual(result, expected) compares two values, self.assertTrue(x) wants a true value and the block with self.assertRaises(ValueError): passes only when that exception happens inside it. Try the usual case, both sides of every boundary and an empty input."),
        ("Test, který nikdy neselhal, nemusí nic hlídat. Zkus funkci schválně pokazit a podívej se, jestli zčervená.", "A test that has never failed may guard nothing. Break the function on purpose and see whether the test turns red."),
        code("""
            import unittest

            def vstupne(vek):
                return 0 if vek < 6 else 10

            class TestVstupneho(unittest.TestCase):
                def test_dite(self):
                    self.assertEqual(vstupne({v}), 0)

            try:
                TestVstupneho().test_dite()
                print("prošel")
            except AssertionError as chyba:
                print("selhal:", chyba)
        """), 6, ["prošel", "selhal: 10 != 0", "selhal: 0 != 10"],
        ("Šestiletý už platí, protože podmínka chce ostře méně než 6. assertEqual ukáže nejdřív výsledek a pak očekávání. Doma testy spustí příkaz python -m unittest.", "A six-year-old already pays because the condition wants strictly less than 6. assertEqual shows the result first and then the expectation. At home the command python -m unittest runs the tests."),
        ("Pravidlo platí pro celá čísla od dolní do horní meze včetně. Vrať vzestupně čísla, kterými ho vyzkoušíš: obě meze a jejich sousedy těsně venku. Každé číslo uveď jednou.",
         "A rule holds for whole numbers from the lower to the upper limit inclusive. Return, ascending, the numbers to test it with: both limits and their neighbours just outside. List each number once."),
        "def cviceni(dolni, horni):\n    pass\n", code("""
            def cviceni(dolni, horni):
                return sorted({dolni - 1, dolni, horni, horni + 1})
        """), correct=1, tests=zkus(["{a}", "{b}"], [0, 5], [3, 3], [-2, -1]), params={"a": [1, 9], "b": [12, 40]})
    py.practice("py_testing", ("Tabulka případů", "A table of cases"),
        ("Funkce soucet_cifer je dodaná a má chybu, neopravuj ji. Dostaneš případy [vstup, očekávaný výsledek]. Vrať trojice [vstup, očekávaný, skutečný] jen pro případy, které selhaly. Tak pracuje každý nástroj na testy.",
         "The function soucet_cifer is supplied and has a bug; do not fix it. You receive cases [input, expected result]. Return triples [input, expected, actual] only for the cases that failed. Every testing tool works like this."),
        code("""
            def soucet_cifer(n):
                celkem = 0
                while n > 9:
                    celkem += n % 10
                    n //= 10
                return celkem


            def cviceni(pripady):
                pass
        """), code("""
            def soucet_cifer(n):
                celkem = 0
                while n > 9:
                    celkem += n % 10
                    n //= 10
                return celkem


            def cviceni(pripady):
                selhalo = []
                for vstup, cekame in pripady:
                    dostali = soucet_cifer(vstup)
                    if dostali != cekame:
                        selhalo.append([vstup, cekame, dostali])
                return selhalo
        """), tests=zkus([[[12, 3], [0, 0]]], [[[305, 8]]], [[[7, 7], [100, 0]]], [[]], [[[99, 18], [10, 1], [0, 0]]]))
    py.practice("py_testing", ("Co musí platit vždy", "What must always hold"),
        ("Správné řazení poznáš i bez očekávaného výsledku: výstup neklesá a obsahuje přesně tytéž prvky včetně opakování. Každá položka vstupu je dvojice [před řazením, po řazení]. Vrať seznam True/False, jestli obě vlastnosti platí.",
         "You can recognise correct sorting even without the expected result: the output never decreases and holds exactly the same items, repetitions included. Each entry is a pair [before sorting, after sorting]. Return a list of True/False saying whether both properties hold."),
        "def cviceni(pokusy):\n    pass\n", code("""
            from collections import Counter
            from itertools import pairwise


            def je_serazeno(pred, po):
                return Counter(pred) == Counter(po) and all(a <= b for a, b in pairwise(po))


            def cviceni(pokusy):
                return [je_serazeno(pred, po) for pred, po in pokusy]
        """), tests=zkus([[[[3, 1], [1, 3]], [[3, 1], [3, 1]]]], [[[[2, 2, 1], [1, 2]]]], [[[[], []], [[1], []]]], [[]], [[[[5, 5], [5, 5]], [[1, 2, 2], [1, 1, 2]]]]))

    py.topic("py_debugging", 15, ("Jak najít chybu", "How to find a bug"),
        ("Výpis výjimky čti odspodu: poslední řádek říká, co se stalo, řádky nad ním ukazují cestu volání. Program často spadne jinde, než kde chyba vznikla, proto jdi po špatné hodnotě proti proudu. Když nic nespadne, zmenši vstup na nejmenší, který ještě dává špatný výsledek, a vypisuj si mezivýsledky přes print(f\"{x=}\").",
         "Read a traceback from the bottom: the last line says what happened, the lines above show the path of calls. A program often crashes elsewhere than where the bug was born, so follow the wrong value upstream. If nothing crashes, shrink the input to the smallest one that still gives a wrong result and print intermediate values with print(f\"{x=}\")."),
        ("Neměň několik věcí naráz. Nevíš pak, která změna pomohla a která přidala novou chybu.", "Do not change several things at once. You will not know which change helped and which added a new bug."),
        code("""
            zbyva = {v}
            for i in range(3):
                zbyva -= i
            print(f"{zbyva=}")
        """), 9, ["zbyva=6", "zbyva=3", "6"],
        ("Odečte se 0, 1 a 2, zbude 6. Rovnítko ve složených závorkách přidá i jméno proměnné.", "0, 1 and 2 are subtracted, leaving 6. The equals sign inside the braces adds the variable's name."),
        ("Funkce má vrátit součet číslic čísla n, ale pro některá čísla vrací málo. Najdi nejmenší n, pro které je výsledek špatně, a chybu oprav.",
         "The function should return the sum of the digits of n, but for some numbers it returns too little. Find the smallest n with a wrong result and fix the bug."),
        code("""
            def cviceni(n):
                celkem = 0
                while n > 9:
                    celkem += n % 10
                    n //= 10
                return celkem
        """), code("""
            def cviceni(n):
                celkem = 0
                while n > 0:
                    celkem += n % 10
                    n //= 10
                return celkem
        """), correct=0, tests=zkus(["{a}"], [305], [7], ["{b}"], [0]), params={"a": [12, 99], "b": [100, 9999]})
    py.practice("py_debugging", ("Jméno chyby", "The name of the error"),
        ("Data jsou seznam záznamů, každý záznam je slovník. Pro každý dotaz [index, klíč] zkus přečíst 100 // data[index][klíč]. Vrať seznam: buď výsledek, nebo jméno výjimky, která nastala, třeba \"KeyError\". Jméno zjistíš přes type(chyba).__name__.",
         "The data are a list of records, each record a dictionary. For each query [index, key] try to compute 100 // data[index][key]. Return a list with either the result or the name of the exception that occurred, such as \"KeyError\". You get the name from type(chyba).__name__."),
        "def cviceni(data, dotazy):\n    pass\n", code("""
            def cviceni(data, dotazy):
                odpovedi = []
                for index, klic in dotazy:
                    try:
                        odpovedi.append(100 // data[index][klic])
                    except (IndexError, KeyError, TypeError, ZeroDivisionError) as chyba:
                        odpovedi.append(type(chyba).__name__)
                return odpovedi
        """), tests=zkus([[{"a": 5, "b": 0}], [[0, "a"], [0, "b"]]], [[{"a": 4}], [[0, "x"], [3, "a"]]], [[{"a": "pět"}], [[0, "a"]]], [[], []], [[{"n": 3}, {}], [[0, "n"], [1, "n"], [2, "n"]]]))
    py.practice("py_debugging", ("Stopa proměnné", "The trail of a variable"),
        ("Sleduj proměnnou n: sudé číslo vyděl dvěma, liché vynásob třemi a přičti jedničku, dokud nedojdeš k 1. Vrať seznam všech hodnot, kterými n prošlo, včetně první a poslední.",
         "Watch the variable n: halve an even number, multiply an odd one by three and add one, until you reach 1. Return the list of all values n went through, the first and the last included."),
        "def cviceni(n):\n    pass\n", code("""
            def cviceni(n):
                stopa = [n]
                while n != 1:
                    n = n // 2 if n % 2 == 0 else 3 * n + 1
                    stopa.append(n)
                return stopa
        """), tests=zkus([6], ["{a}"], [8], [1], [11]), params={"a": [2, 20]})

    # ---------------------------------------------------------------- oblast 16
    py.topic("py_pipeline", 16, ("Zpracování po krocích", "Processing in steps"),
        ("Větší zpracování rozlož na malé kroky, které mají stejný tvar: dostanou řadu hodnot a vrátí řadu hodnot. Modul itertools k tomu nabízí chain, islice, pairwise, groupby, takewhile a combinations, modul functools reduce a partial. Kroky jdou zkoušet zvlášť a skládat v jakémkoli pořadí.",
         "Break larger processing into small steps of the same shape: they take a series of values and return a series of values. The itertools module offers chain, islice, pairwise, groupby, takewhile and combinations for this, the functools module reduce and partial. The steps can be tested separately and combined in any order."),
        ("groupby spojuje jen sousední stejné hodnoty. Když mají být skupiny úplné, nejdřív data seřaď podle téhož klíče.", "groupby joins only equal neighbours. If the groups are to be complete, sort the data by the same key first."),
        code("""
            sily = [1, {v}, 3]
            silne = (sila for sila in sily if sila > 1)
            umocnene = (sila ** 2 for sila in silne)
            print(sum(umocnene))
        """), 2, ["14", "5", "13"],
        ("Jednička neprojde filtrem. Zbude 2 a 3, jejich druhé mocniny jsou 4 a 9.", "One does not pass the filter. 2 and 3 are left, their squares are 4 and 9."),
        ("Vrať, kolikrát se sousední čísla liší o víc než k.", "Return how many times neighbouring numbers differ by more than k."),
        "def cviceni(cisla, k):\n    pass\n", code("""
            from itertools import pairwise


            def cviceni(cisla, k):
                return sum(abs(b - a) > k for a, b in pairwise(cisla))
        """), correct=2, tests=zkus([[1, 5, 6, 0], 3], [[10, "{a}", 30], 0], [[2, 2, 2], 0], [[4], 0], [[9, 1, 9, 2], 7]))
    py.practice("py_pipeline", ("Nejdelší série", "The longest streak"),
        ("Vrať dvojici: hodnota a délka nejdelší řady stejných prvků za sebou. Při shodě délky platí dřívější řada. Seznam není prázdný.",
         "Return a pair: the value and the length of the longest run of equal neighbouring items. On equal length the earlier run wins. The list is not empty."),
        "def cviceni(hodnoty):\n    pass\n", code("""
            from itertools import groupby


            def cviceni(hodnoty):
                serie = [(hodnota, len(list(skupina))) for hodnota, skupina in groupby(hodnoty)]
                return max(serie, key=lambda dvojice: dvojice[1])
        """), tests=zkus([[1, 1, 0, 1]], [["a", "b", "b", "a"]], [[5]], [[2, 2, 3, 3]], [[0, 7, 7, 0, 0, 0, 7]]))
    py.practice("py_pipeline", ("Dvojice se zbytkem", "Pairs with a remainder"),
        ("Vyber ze seznamu všechny dvojice čísel z různých míst, jejichž součet je dělitelný číslem k. Vrať součin počtu takových dvojic a největšího součtu mezi nimi, bez dvojic nulu. Dvojice ti dodá itertools.combinations.",
         "Pick all pairs of numbers from different places in the list whose sum is divisible by k. Return the product of the number of such pairs and the largest sum among them, or zero without pairs. itertools.combinations supplies the pairs."),
        "def cviceni(cisla, k):\n    pass\n", code("""
            from itertools import combinations


            def cviceni(cisla, k):
                soucty = [a + b for a, b in combinations(cisla, 2) if (a + b) % k == 0]
                return len(soucty) * max(soucty, default=0)
        """), tests=zkus([[1, 2, 3, 4], 5], [[2, 2, 4], 2], [[1, 2], 7], [[], 3], [[5, 10, 15], 5]))

    py.topic("py_generators", 16, ("Generátory a yield", "Generators and yield"),
        ("Funkce s yield nevrátí seznam, ale generátor. Hodnoty vydává po jedné a mezi nimi čeká, takže nepotřebuje paměť na všechny a může být i nekonečná. Cyklus for, next, sum nebo list si o hodnoty říkají samy. yield from předá všechno z jiného generátoru.",
         "A function with yield does not return a list but a generator. It hands out values one by one and waits in between, so it needs no memory for all of them and may even be endless. A for loop, next, sum or list ask for the values themselves. yield from passes on everything from another generator."),
        ("Generátor se dá projít jen jednou. Druhé list(g) vrátí prázdný seznam.", "A generator can be walked through only once. A second list(g) returns an empty list."),
        code("""
            def mocniny():
                x = 1
                while True:
                    yield x
                    x *= 2

            print(next(x for x in mocniny() if x > {v}))
        """), 5, ["10", "8", "6"],
        ("Generátor vydá 1, 2, 4 a 8. Osmička je první větší než 5 a dál se už nic nepočítá.", "The generator yields 1, 2, 4 and 8. Eight is the first above 5, and nothing further is computed."),
        ("Napiš nekonečný generátor Fibonacciho čísel: začíná 0 a 1, každé další je součet dvou předchozích. V cviceni vrať seznam prvních n.",
         "Write an endless generator of Fibonacci numbers: it starts with 0 and 1, each next one is the sum of the previous two. In cviceni return the list of the first n."),
        "def cviceni(n):\n    pass\n", code("""
            from itertools import islice


            def fibonacci():
                a, b = 0, 1
                while True:
                    yield a
                    a, b = b, a + b


            def cviceni(n):
                return list(islice(fibonacci(), n))
        """), correct=1, tests=zkus([5], ["{a}"], [1], [0], [30]), params={"a": [6, 15]})
    py.practice("py_generators", ("Klouzavé okno", "A sliding window"),
        ("Napiš generátor okna(hodnoty, k), který vydává všechny úseky k sousedních hodnot jako n-tice. Hodnoty bere jen přes for, bez indexů, aby fungoval i pro jiný generátor. V cviceni vrať seznam součtů všech oken nad druhými mocninami čísel 1 až n.",
         "Write a generator okna(hodnoty, k) that yields all runs of k neighbouring values as tuples. It takes the values only through for, without indexes, so that it works for another generator too. In cviceni return the list of sums of all windows over the squares of the numbers 1 to n."),
        "def cviceni(n, k):\n    pass\n", code("""
            from collections import deque


            def okna(hodnoty, k):
                okno = deque(maxlen=k)
                for hodnota in hodnoty:
                    okno.append(hodnota)
                    if len(okno) == k:
                        yield tuple(okno)


            def cviceni(n, k):
                mocniny = (x * x for x in range(1, n + 1))
                return [sum(okno) for okno in okna(mocniny, k)]
        """), tests=zkus([4, 2], ["{a}", 3], [3, 1], [2, 5], [6, 6]), params={"a": [4, 9]})
    py.practice("py_generators", ("Průchod stromem", "Walking a tree"),
        ("Uzel stromu je slovník s klíčem jmeno a nepovinným klíčem deti (seznam uzlů). Napiš generátor, který vydá dvojice [hloubka, jméno]: nejdřív uzel sám, potom celé podstromy jeho dětí po řadě. Kořen má hloubku 0. V cviceni vrať seznam dvojic.",
         "A tree node is a dictionary with the key jmeno and an optional key deti (a list of nodes). Write a generator yielding pairs [depth, name]: first the node itself, then the whole subtrees of its children in order. The root has depth 0. In cviceni return the list of pairs."),
        "def cviceni(strom):\n    pass\n", code("""
            def projdi(uzel, hloubka=0):
                yield [hloubka, uzel["jmeno"]]
                for dite in uzel.get("deti", []):
                    yield from projdi(dite, hloubka + 1)


            def cviceni(strom):
                return list(projdi(strom))
        """), tests=zkus([{"jmeno": "hrad", "deti": [{"jmeno": "věž"}, {"jmeno": "sklep"}]}], [{"jmeno": "les"}], [{"jmeno": "a", "deti": [{"jmeno": "b", "deti": [{"jmeno": "c"}]}, {"jmeno": "d"}]}], [{"jmeno": "x", "deti": []}]))

    py.topic("py_protocols", 16, ("Společné rozhraní", "A common interface"),
        ("Python se neptá, čím objekt je, ale co umí. Když mají třídy stejné metody, může s nimi pracovat jeden kód. Dohodu, co mají umět, zapíšeš dvěma způsoby. Protocol z modulu typing ji popíše pro čtenáře a kontrolu typů, třídy ho dědit nemusejí. ABC z modulu abc je přísnější: třídy od něj dědí a potomek, kterému chybí metoda označená @abstractmethod, vůbec nevznikne. Stejně fungují i zvláštní metody: s __len__ jde na objekt použít len, s __iter__ ho projde for a s __lt__ ho seřadí sorted. Když údaje pro novou věc přijdou jako slovník, rozlož ho dvěma hvězdičkami: Sova(**{\"jmeno\": \"Hú\", \"vek\": 3}) je totéž co Sova(jmeno=\"Hú\", vek=3). Chybějící nebo přebytečný údaj skončí chybou TypeError. Jedna hvězdička stejně rozloží seznam: Sova(*[\"Hú\", 3]).",
         "Python does not ask what an object is but what it can do. When classes have the same methods, one piece of code can work with them all. You can write down the agreement on what they must do in two ways. Protocol from the typing module describes it for readers and type checkers; classes need not inherit from it. ABC from the abc module is stricter: classes inherit from it and a child missing a method marked @abstractmethod cannot be created at all. Special methods work the same way: __len__ makes len usable on an object, __iter__ lets for walk through it and __lt__ lets sorted order it. When the data for a new thing arrive as a dictionary, spread it with two asterisks: Sova(**{\"jmeno\": \"Hú\", \"vek\": 3}) is the same as Sova(jmeno=\"Hú\", vek=3). A missing or extra value ends with a TypeError. One asterisk spreads a list the same way: Sova(*[\"Hú\", 3])."),
        ("Řada větví if isinstance(…) znamená, že chybí společná metoda. Nový druh pak musíš dopsat na všechna místa.", "A chain of if isinstance(…) branches means a common method is missing. A new kind then has to be added everywhere."),
        code("""
            from abc import ABC, abstractmethod
            from typing import Protocol

            class Hlasity(Protocol):
                def hlasitost(self) -> int: ...

            class Zvire(ABC):
                @abstractmethod
                def hlasitost(self): ...

            class Pes(Zvire):
                def hlasitost(self):
                    return 1

            class Drak(Zvire):
                def hlasitost(self):
                    return {v}

            class Zvon:
                def hlasitost(self):
                    return 3

            def hluk(zdroje: list[Hlasity]) -> int:
                return sum(zdroj.hlasitost() for zdroj in zdroje)

            print(hluk([Pes(), Drak(), Zvon()]))
        """), 5, ["9", "6", "8"],
        ("Pes 1, drak 5 a zvon 3. Zvon od nikoho nedědí, ale metodu hlasitost má, a víc funkce hluk nechce. Samotné Zvire() by skončilo chybou, je abstraktní.", "The dog 1, the dragon 5 and the bell 3. Zvon inherits from nothing, but it has the method hlasitost and hluk wants no more. Zvire() alone would end with an error because it is abstract."),
        ("Pozemky jsou zapsané jako [\"obdelnik\", a, b] nebo [\"trojuhelnik\", zakladna, vyska]. Napiš pro oba druhy třídu s metodou obsah a vrať součet obsahů (trojúhelník má základna · výška / 2). Součet nesmí rozlišovat, o jaký druh jde.",
         "Plots are written as [\"obdelnik\", a, b] or [\"trojuhelnik\", base, height]. Write a class with the method obsah for each kind and return the sum of the areas (a triangle has base · height / 2). The summing must not distinguish which kind it is."),
        "def cviceni(pozemky):\n    pass\n", code("""
            from typing import Protocol


            class Pozemek(Protocol):
                def obsah(self) -> float: ...


            class Obdelnik:
                def __init__(self, a, b):
                    self.a, self.b = a, b

                def obsah(self):
                    return self.a * self.b


            class Trojuhelnik:
                def __init__(self, zakladna, vyska):
                    self.zakladna, self.vyska = zakladna, vyska

                def obsah(self):
                    return self.zakladna * self.vyska / 2


            DRUHY = {"obdelnik": Obdelnik, "trojuhelnik": Trojuhelnik}


            def cviceni(pozemky):
                tvary: list[Pozemek] = [DRUHY[druh](*rozmery) for druh, *rozmery in pozemky]
                return sum(tvar.obsah() for tvar in tvary)
        """), correct=0, tests=zkus([[["obdelnik", 3, 4], ["trojuhelnik", 5, 2]]], [[["trojuhelnik", 3, 3]]], [[["obdelnik", 1, 9]]], [[]], [[["trojuhelnik", 1, 1], ["trojuhelnik", 1, 1], ["obdelnik", 0, 5]]]))
    py.practice("py_protocols", ("Regál jako kolekce", "A shelf as a collection"),
        ("Napiš třídu Regal, která si drží věci po policích (seznam seznamů) a chová se jako kolekce: len(regal) je počet všech věcí, for prochází věci od první police a „in“ zjistí, jestli tam věc je. V cviceni vrať trojici: počet věcí, seznam věcí v pořadí průchodu a zda regál obsahuje věc \"lano\".",
         "Write a class Regal that keeps things on shelves (a list of lists) and behaves like a collection: len(regal) is the number of all things, for walks the things from the first shelf and “in” finds out whether a thing is there. In cviceni return a triple: the number of things, the list of things in walking order and whether the shelf holds the thing \"lano\"."),
        "def cviceni(police):\n    pass\n", code("""
            class Regal:
                def __init__(self, police):
                    self.police = police

                def __len__(self):
                    return sum(len(vrstva) for vrstva in self.police)

                def __iter__(self):
                    for vrstva in self.police:
                        yield from vrstva

                def __contains__(self, hledana):
                    return any(vec == hledana for vec in self)


            def cviceni(police):
                regal = Regal(police)
                return len(regal), list(regal), "lano" in regal
        """), tests=zkus([[["sůl", "lano"], ["med"]]], [[["vosk"], [], ["len"]]], [[["lano"]]], [[]], [[[], ["lana"], ["lano", "lano"]]]))
    py.practice("py_protocols", ("Karty, které jdou řadit", "Cards that can be sorted"),
        ("Karta má barvu a hodnotu. Napiš třídu Karta s metodou __lt__ tak, aby samotné sorted(karty) řadilo podle hodnoty a při shodě podle barvy v pořadí zelená, modrá, rudá. Vstup jsou dvojice [barva, hodnota], vrať je seřazené.",
         "A card has a colour and a value. Write a class Karta with the method __lt__ so that a plain sorted(karty) sorts by value and on a tie by colour in the order zelená, modrá, rudá. The input is pairs [colour, value]; return them sorted."),
        "def cviceni(dvojice):\n    pass\n", code("""
            BARVY = ["zelená", "modrá", "rudá"]


            class Karta:
                def __init__(self, barva, hodnota):
                    self.barva = barva
                    self.hodnota = hodnota

                def klic(self):
                    return self.hodnota, BARVY.index(self.barva)

                def __lt__(self, jina):
                    return self.klic() < jina.klic()


            def cviceni(dvojice):
                karty = [Karta(barva, hodnota) for barva, hodnota in dvojice]
                return [[karta.barva, karta.hodnota] for karta in sorted(karty)]
        """), tests=zkus([[["rudá", 3], ["zelená", 1]]], [[["rudá", 2], ["modrá", 2], ["zelená", 2]]], [[["modrá", 9]]], [[]], [[["zelená", 5], ["rudá", 1], ["modrá", 5], ["modrá", 1]]]))

    py.topic("py_decorators", 16, ("Dekorátory", "Decorators"),
        ("Dekorátor je funkce, která dostane funkci a vrátí jinou, obvykle obalenou o práci navíc: měření, paměť výsledků, kontrolu. @ohlas nad def soucet znamená soucet = ohlas(soucet). Obal přijímá *args a **kwargs, aby seděl na jakoukoli funkci, a functools.wraps mu nechá původní jméno. functools.cache je hotový dekorátor, který si pamatuje výsledky.",
         "A decorator is a function that takes a function and returns another, usually wrapped with extra work: timing, remembering results, checking. @ohlas above def soucet means soucet = ohlas(soucet). The wrapper accepts *args and **kwargs so that it fits any function, and functools.wraps keeps the original name. functools.cache is a ready-made decorator that remembers results."),
        ("Obal musí výsledek původní funkce vrátit. Bez return dostane volající None.", "The wrapper must return the original function's result. Without return the caller gets None."),
        code("""
            def o_jedna_vic(funkce):
                def obal(x):
                    return funkce(x) + 1
                return obal

            @o_jedna_vic
            def dvakrat(x):
                return 2 * x

            print(dvakrat({v}))
        """), 4, ["8", "10", "9"],
        ("Obal zavolá původní funkci s číslem 4, dostane 8 a přičte jedničku.", "The wrapper calls the original function with 4, gets 8 and adds one."),
        ("Napiš dekorátor nezaporne: když obalená funkce vrátí záporné číslo, vrať místo něj 0. Obal jím funkci, která odečte b od a, a v cviceni ji použij.",
         "Write a decorator nezaporne: when the wrapped function returns a negative number, return 0 instead. Wrap with it a function that subtracts b from a, and use it in cviceni."),
        "def cviceni(a, b):\n    return a - b\n", code("""
            from functools import wraps


            def nezaporne(funkce):
                @wraps(funkce)
                def obal(*args, **kwargs):
                    return max(0, funkce(*args, **kwargs))

                return obal


            @nezaporne
            def rozdil(a, b):
                return a - b


            def cviceni(a, b):
                return rozdil(a, b)
        """), correct=2, tests=zkus(["{a}", "{b}"], ["{b}", "{a}"], [3, 3], [-5, -9], [-9, -5]), params={"a": [1, 9], "b": [12, 40]})
    py.practice("py_decorators", ("Počítání volání", "Counting the calls"),
        ("Napiš dekorátor pocitej, který si do atributu obal.volani ukládá, kolikrát byla funkce zavolána. Obal jím rekurzivní funkci cesty(n): cesty(0) a cesty(1) jsou 1, jinak cesty(n - 1) + cesty(n - 2). Vrať dvojici cesty(n) a počet všech volání, i těch rekurzivních.",
         "Write a decorator pocitej that keeps the number of calls of the function in the attribute obal.volani. Wrap with it the recursive function cesty(n): cesty(0) and cesty(1) are 1, otherwise cesty(n - 1) + cesty(n - 2). Return a pair: cesty(n) and the number of all calls, the recursive ones included."),
        "def cviceni(n):\n    pass\n", code("""
            from functools import wraps


            def pocitej(funkce):
                @wraps(funkce)
                def obal(*args):
                    obal.volani += 1
                    return funkce(*args)

                obal.volani = 0
                return obal


            def cviceni(n):
                @pocitej
                def cesty(n):
                    return 1 if n < 2 else cesty(n - 1) + cesty(n - 2)

                return cesty(n), cesty.volani
        """), tests=zkus([3], ["{a}"], [1], [0], [9]), params={"a": [4, 8]})
    py.practice("py_decorators", ("Dekorátor s parametrem", "A decorator with a parameter"),
        ("Napiš dekorátor opakuj(krat), který výsledek obalené funkce pošle znovu jako vstup, dohromady krat volání. Dekorátor s parametrem je funkce, která dekorátor teprve vrátí. V cviceni jím obal funkci x → 2x + 1 a vrať její výsledek pro x. Pro krat = 0 vyjde x samotné.",
         "Write a decorator opakuj(krat) that sends the wrapped function's result back in as input, krat calls altogether. A decorator with a parameter is a function that first returns the decorator. In cviceni wrap the function x → 2x + 1 with it and return its result for x. For krat = 0 the result is x itself."),
        "def cviceni(x, krat):\n    pass\n", code("""
            from functools import wraps


            def opakuj(krat):
                def dekorator(funkce):
                    @wraps(funkce)
                    def obal(x):
                        for _ in range(krat):
                            x = funkce(x)
                        return x

                    return obal

                return dekorator


            def cviceni(x, krat):
                @opakuj(krat)
                def krok(x):
                    return 2 * x + 1

                return krok(x)
        """), tests=zkus([1, 3], ["{a}", 2], [0, 1], [7, 0], [-1, 5]), params={"a": [2, 9]})

    # ---------------------------------------------------------------- oblast 17
    py.topic("py_project", 17, ("Návrh většího programu", "Designing a larger program"),
        ("Velký program rozděl podle odpovědnosti: data a pravidla zvlášť, soubory zvlášť, čtení příkazů a výpis zvlášť. Pravidla ať nic netisknou ani nečtou, jen počítají a chyby hlásí výjimkou. Půjdou pak zkoušet testy a použít s jiným ovládáním. Piš po malých kouscích, po každém program spusť a nech ho pořád funkční.",
         "Divide a large program by responsibility: data and rules, files, and command reading with output each go separately. Let the rules print and read nothing, only compute and report errors with exceptions. Then they can be tested and reused with other controls. Write in small pieces, run the program after each one and keep it working all the time."),
        ("Nezačínej prázdnými třídami pro všechno, co by se mohlo hodit. Napiš nejmenší celek, který od vstupu po výstup něco dělá, a ten rozšiřuj.",
         "Do not start with empty classes for everything that might come in handy. Write the smallest whole that does something from input to output, and extend it."),
        code("""
            def nacti(text):
                return [int(cast) for cast in text.split()]

            def nejlepsi(cisla):
                return max(cisla)

            def zprava(cislo):
                return f"vítěz {cislo}"

            print(zprava(nejlepsi(nacti("3 {v} 4"))))
        """), 7, ["vítěz 3 7 4", "vítěz 7", "7"],
        ("Každá funkce dělá jednu věc a předá výsledek další: text, čísla, největší číslo, zpráva.", "Each function does one thing and hands its result to the next: text, numbers, the largest number, a message."),
        ("Napiš malou paměť ovládanou příkazy. [\"uloz\", klíč, hodnota] uloží, [\"cti\", klíč] přečte, [\"smaz\", klíč] smaže. Vrať seznam odpovědí: po uložení a smazání \"ok\", po čtení hodnota, a když klíč chybí nebo příkaz neexistuje, \"chyba\". Pravidla dej do třídy, výběr příkazu mimo ni.",
         "Write a small memory driven by commands. [\"uloz\", key, value] stores, [\"cti\", key] reads, [\"smaz\", key] deletes. Return the list of answers: \"ok\" after storing and deleting, the value after reading, and \"chyba\" when the key is missing or the command does not exist. Put the rules in a class and the choice of command outside it."),
        "def cviceni(prikazy):\n    pass\n", code("""
            class Pamet:
                def __init__(self):
                    self.data = {}

                def uloz(self, klic, hodnota):
                    self.data[klic] = hodnota
                    return "ok"

                def cti(self, klic):
                    return self.data[klic]

                def smaz(self, klic):
                    del self.data[klic]
                    return "ok"


            def cviceni(prikazy):
                pamet = Pamet()
                metody = {"uloz": pamet.uloz, "cti": pamet.cti, "smaz": pamet.smaz}
                odpovedi = []
                for jmeno, *udaje in prikazy:
                    try:
                        odpovedi.append(metody[jmeno](*udaje))
                    except KeyError:
                        odpovedi.append("chyba")
                return odpovedi
        """), correct=1, tests=zkus([[["uloz", "a", 5], ["cti", "a"]]], [[["cti", "b"], ["uloz", "b", 0], ["smaz", "b"], ["cti", "b"]]], [[["skoc", "a"]]], [[]], [[["uloz", "a", 1], ["uloz", "a", 2], ["cti", "a"], ["smaz", "x"]]]))
    py.practice("py_project", ("Zpět a znovu", "Undo and redo"),
        ("Udělej jádro editoru. Akce je číslo, které se přičte ke stavu, \"zpet\" vrátí poslední změnu a \"znovu\" provede vrácenou změnu ještě jednou. Nová změna zahodí všechno, co by šlo provést znovu. Když není co vrátit nebo zopakovat, nic se neděje. Začíná se od nuly, vrať stav po každé akci.",
         "Build the core of an editor. An action is a number added to the state, \"zpet\" undoes the last change and \"znovu\" performs an undone change once more. A new change discards everything that could be redone. With nothing to undo or redo, nothing happens. Start from zero and return the state after every action."),
        "def cviceni(akce):\n    pass\n", code("""
            class Editor:
                def __init__(self):
                    self.stav = 0
                    self.minule = []
                    self.vracene = []

                def zmen(self, o):
                    self.minule.append(self.stav)
                    self.vracene.clear()
                    self.stav += o

                def zpet(self):
                    if self.minule:
                        self.vracene.append(self.stav)
                        self.stav = self.minule.pop()

                def znovu(self):
                    if self.vracene:
                        self.minule.append(self.stav)
                        self.stav = self.vracene.pop()


            def cviceni(akce):
                editor = Editor()
                stavy = []
                for krok in akce:
                    if krok == "zpet":
                        editor.zpet()
                    elif krok == "znovu":
                        editor.znovu()
                    else:
                        editor.zmen(krok)
                    stavy.append(editor.stav)
                return stavy
        """), tests=zkus([[5, 3, "zpet", "znovu"]], [[2, "zpet", 7, "znovu"]], [["zpet", "znovu", 1]], [[]], [[1, 2, 4, "zpet", "zpet", "znovu", "zpet", "zpet", "zpet"]]))
    py.practice("py_project", ("Přehled výdajů", "The expense report"),
        ("Záznam má klíče druh, castka a mesic. Vrať přehled za zadaný měsíc jako seznam textů: pro každý druh „druh: součet“, od nejvyššího součtu, při shodě podle abecedy, a nakonec „celkem: součet“. Rozděl práci aspoň na výběr, součty a výpis.",
         "A record has the keys druh, castka and mesic. Return a report for the given month as a list of texts: for each kind “kind: total”, from the highest total, ties alphabetically, and finally “celkem: total”. Split the work at least into selection, totals and output."),
        "def cviceni(zaznamy, mesic):\n    pass\n", code("""
            from collections import Counter


            def vyber(zaznamy, mesic):
                return [zaznam for zaznam in zaznamy if zaznam["mesic"] == mesic]


            def soucty(zaznamy):
                podle_druhu = Counter()
                for zaznam in zaznamy:
                    podle_druhu[zaznam["druh"]] += zaznam["castka"]
                return podle_druhu


            def vypis(podle_druhu):
                poradi = sorted(podle_druhu.items(), key=lambda dvojice: (-dvojice[1], dvojice[0]))
                radky = [f"{druh}: {soucet}" for druh, soucet in poradi]
                return radky + [f"celkem: {sum(podle_druhu.values())}"]


            def cviceni(zaznamy, mesic):
                return vypis(soucty(vyber(zaznamy, mesic)))
        """), tests=zkus([[{"druh": "jídlo", "castka": 5, "mesic": 1}, {"druh": "oheň", "castka": 9, "mesic": 1}, {"druh": "jídlo", "castka": 8, "mesic": 1}], 1],
                         [[{"druh": "sůl", "castka": 4, "mesic": 2}, {"druh": "sůl", "castka": 6, "mesic": 3}], 3], [[], 1],
                         [[{"druh": "b", "castka": 2, "mesic": 5}, {"druh": "a", "castka": 2, "mesic": 5}], 5], [[{"druh": "a", "castka": 2, "mesic": 5}], 6]))

    py.topic("py_storage", 17, ("Ukládání: json a csv", "Storage: json and csv"),
        ("Aby si program pamatoval data i po skončení, zapiš je do souboru. Pro celý stav programu se hodí JSON: json.dumps(data) udělá ze slovníků a seznamů text a json.loads(text) z něj udělá zase data. S ensure_ascii=False zůstanou v textu háčky a čárky čitelné. Poškozený text ohlásí json.loads výjimkou json.JSONDecodeError, což je druh ValueError. Vlastní objekty před uložením převeď na slovníky, u dataclass to umí asdict(objekt) z modulu dataclasses. Tabulku pro lidi a tabulkové programy zapisuje modul csv. Soubor otevři s newline=\"\", vyrob si zapisovač tabulka = csv.writer(soubor) a každý řádek mu předej jako seznam: tabulka.writerow([\"Eva\", 2]). Hodnotu s čárkou sám obalí uvozovkami. Zpátky čte csv.reader(soubor), každý řádek je seznam textů, nebo csv.DictReader(soubor), tam je každý řádek slovník podle hlavičky.",
         "For a program to remember data after it ends, write them to a file. JSON suits the whole state of a program: json.dumps(data) turns dictionaries and lists into text and json.loads(text) turns it back into data. With ensure_ascii=False accented letters stay readable in the text. json.loads reports a damaged text with the exception json.JSONDecodeError, a kind of ValueError. Convert your own objects to dictionaries before saving; asdict(objekt) from the dataclasses module does it for a dataclass. A table for people and spreadsheet programs is written by the csv module. Open the file with newline=\"\", make a writer tabulka = csv.writer(soubor) and hand it each row as a list: tabulka.writerow([\"Eva\", 2]). It quotes a value with a comma by itself. csv.reader(soubor) reads it back, each row being a list of texts, or csv.DictReader(soubor), where each row is a dictionary by the header."),
        ("Z CSV se všechno vrátí jako text, takže čísla převeď. V JSON jsou klíče vždy texty a z n-tice se stane seznam.", "Everything comes back from CSV as text, so convert the numbers. In JSON keys are always texts and a tuple becomes a list."),
        code("""
            import csv
            import json

            with open("hoste.csv", "w", encoding="utf-8", newline="") as soubor:
                tabulka = csv.writer(soubor)
                tabulka.writerow(["jmeno", "noci"])
                tabulka.writerow(["Eva", {v}])

            with open("hoste.csv", encoding="utf-8", newline="") as soubor:
                radky = list(csv.reader(soubor))

            text = json.dumps(["Eva", {v}])
            print(radky[1], json.loads(text))
        """), 7, ["['Eva', '7'] ['Eva', 7]", "['Eva', 7] ['Eva', 7]", "['jmeno', 'noci'] ['Eva', 7]"],
        ("radky[0] je hlavička, radky[1] Eva. CSV vrátí všechno jako text, JSON si čísla pamatuje.", "radky[0] is the header, radky[1] is Eva. CSV returns everything as text, JSON remembers numbers."),
        ("Každý text v seznamu je jeden uložený záznam ve formátu JSON. Vrať součet hodnot klíče zlato. Poškozený text a záznam bez zlata přeskoč.",
         "Each text in the list is one stored record in JSON. Return the sum of the values of the key zlato. Skip a damaged text and a record without zlato."),
        "def cviceni(texty):\n    pass\n", code("""
            import json


            def cviceni(texty):
                celkem = 0
                for text in texty:
                    try:
                        celkem += json.loads(text)["zlato"]
                    except (json.JSONDecodeError, KeyError):
                        continue
                return celkem
        """), correct=0, tests=zkus([['{"zlato": 5}', '{"zlato": 7, "jmeno": "Eva"}']], [['{"zlato": 3}', '{"zlato": ']], [['{"stribro": 9}']], [[]], [["", '{"zlato": -2}', "{}"]]))
    py.practice("py_storage", ("Tabulka se jmény", "A table with names"),
        ("Dostaneš řádky souboru CSV, první je hlavička se sloupci jmeno a body (pořadí sloupců může být jakékoli). Vrať slovník jméno: součet bodů. Jména mohou obsahovat čárku, pak jsou v uvozovkách.",
         "You receive the lines of a CSV file; the first is a header with the columns jmeno and body (in any order). Return a dictionary name: total points. Names may contain a comma, in which case they are quoted."),
        "def cviceni(radky):\n    pass\n", code("""
            import csv


            def cviceni(radky):
                body = {}
                for radek in csv.DictReader(radky):
                    body[radek["jmeno"]] = body.get(radek["jmeno"], 0) + int(radek["body"])
                return body
        """), tests=zkus([["jmeno,body", "Eva,5", "Ota,2", "Eva,4"]], [["body,jmeno", '3,"Dub, starý"']], [["jmeno,body"]], [["jmeno,body", "A,0", "B,-1", "A,1"]]))
    py.practice("py_storage", ("Zápis a načtení", "Write and load"),
        ("Zapiš záznamy do souboru denik.txt, každý jako jeden řádek JSON, potom přidej na konec téhož souboru záznam navíc (režim \"a\"). Nakonec soubor znovu otevři a vrať seznam načtených záznamů. Používej with.",
         "Write the records into the file denik.txt, each as one line of JSON, then append one extra record to the end of the same file (mode \"a\"). Finally open the file again and return the list of loaded records. Use with."),
        "def cviceni(zaznamy, navic):\n    pass\n", code("""
            import json


            def cviceni(zaznamy, navic):
                with open("denik.txt", "w", encoding="utf-8") as vystup:
                    for zaznam in zaznamy:
                        vystup.write(json.dumps(zaznam, ensure_ascii=False) + "\\n")
                with open("denik.txt", "a", encoding="utf-8") as vystup:
                    vystup.write(json.dumps(navic, ensure_ascii=False) + "\\n")
                with open("denik.txt", encoding="utf-8") as vstup:
                    return [json.loads(radek) for radek in vstup]
        """), tests=zkus([[{"den": 1}], {"den": 2}], [[], {"text": "mlha"}], [[[1, 2], [3]], []], [[{"a": None}, {"a": True}], {"a": 0}]))
