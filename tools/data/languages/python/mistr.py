"""Tabule Mistrů v Pythonu."""
from kit import code


def fill(p):
    p.challenge("m_primes", "prvocisla",
        ("Vrať počet prvočísel včetně obou mezí a a b.",
         "Count primes from a through b, inclusive."),
        "def prvocisla(a, b):\n    pass\n", code("""
        def prvocisla(a, b):
            pocet = 0
            for n in range(max(a, 2), b + 1):
                i = 2
                prvni = True
                while i * i <= n:
                    if n % i == 0:
                        prvni = False
                        break
                    i += 1
                if prvni:
                    pocet += 1
            return pocet
    """),
        [[1, 10], [14, 16]])

    p.challenge("m_run", "usek",
        ("Vrať délku nejdelšího souvislého ostře rostoucího úseku.",
         "Return the length of the longest strictly increasing contiguous run."),
        "def usek(cisla):\n    pass\n", code("""
        def usek(cisla):
            nej = 0
            delka = 0
            for i in range(len(cisla)):
                if i > 0 and cisla[i] > cisla[i - 1]:
                    delka += 1
                else:
                    delka = 1
                nej = max(nej, delka)
            return nej
    """),
        [[[1, 2, 2, 3, 4]], [[]]])

    p.challenge("m_brackets", "zavorky",
        ("Ověř párování a vnoření závorek (), [] a {}. Vstup obsahuje jen závorky.",
         "Validate pairing and nesting of (), [] and {}. Input only contains brackets."),
        "def zavorky(text):\n    pass\n", code("""
        def zavorky(text):
            zasobnik = []
            pary = {')': '(', ']': '[', '}': '{'}
            for znak in text:
                if znak in pary:
                    if not zasobnik or zasobnik.pop() != pary[znak]:
                        return False
                else:
                    zasobnik.append(znak)
            return not zasobnik
    """),
        [["{([])}"], ["([)]"]])

    p.challenge("m_pairs", "dvojice",
        ("Spočítej dvojice různých indexů i < j, jejichž hodnoty dávají součet.",
         "Count distinct pairs of indices i < j whose values sum to the target."),
        "def dvojice(cisla, soucet):\n    pass\n", code("""
        def dvojice(cisla, soucet):
            videne = {}
            pocet = 0
            for cislo in cisla:
                pocet += videne.get(soucet - cislo, 0)
                videne[cislo] = videne.get(cislo, 0) + 1
            return pocet
    """),
        [[[2, 2, 2], 4], [[-1, 2, 5], 4]])

    p.challenge("m_islands", "ostrovy",
        ("Spočítej ostrovy z polí '1' spojených přes hrany. Mapa je neprázdný obdélník.",
         "Count islands of '1' cells joined by edges. The grid is a nonempty rectangle."),
        "def ostrovy(mapa):\n    pass\n", code("""
        def ostrovy(mapa):
            videne = {}
            pocet = 0
            sirka = len(mapa[0])
            for radek in range(len(mapa)):
                for sloupec in range(sirka):
                    klic = radek * sirka + sloupec
                    if mapa[radek][sloupec] == '1' and klic not in videne:
                        pocet += 1
                        prohledej(mapa, videne, radek, sloupec, sirka)
            return pocet


        def prohledej(mapa, videne, radek, sloupec, sirka):
            if not (0 <= radek < len(mapa) and 0 <= sloupec < sirka):
                return
            klic = radek * sirka + sloupec
            if klic in videne or mapa[radek][sloupec] != '1':
                return
            videne[klic] = True
            prohledej(mapa, videne, radek + 1, sloupec, sirka)
            prohledej(mapa, videne, radek - 1, sloupec, sirka)
            prohledej(mapa, videne, radek, sloupec + 1, sirka)
            prohledej(mapa, videne, radek, sloupec - 1, sirka)
    """),
        [[["100", "001", "011"]], [["11", "11"]]])

    p.challenge("m_maze", "cesta",
        ("Najdi nejkratší cestu po '.' z levého horního do pravého dolního rohu. Povolené jsou čtyři směry. Když cesta chybí, vrať −1.",
         "Find the shortest path on '.' from top left to bottom right. Use four directions. Return −1 when no path exists."),
        "def cesta(mapa):\n    pass\n", code("""
        def cesta(mapa):
            sirka = len(mapa[0])
            cil = len(mapa) * sirka - 1
            fronta = [0]
            vzdalenost = {0: 0}
            i = 0
            while i < len(fronta):
                klic = fronta[i]
                i += 1
                if klic == cil:
                    return vzdalenost[klic]
                radek = klic // sirka
                sloupec = klic % sirka
                pridej(mapa, fronta, vzdalenost, radek + 1, sloupec, vzdalenost[klic] + 1)
                pridej(mapa, fronta, vzdalenost, radek - 1, sloupec, vzdalenost[klic] + 1)
                pridej(mapa, fronta, vzdalenost, radek, sloupec + 1, vzdalenost[klic] + 1)
                pridej(mapa, fronta, vzdalenost, radek, sloupec - 1, vzdalenost[klic] + 1)
            return -1


        def pridej(mapa, fronta, vzdalenost, radek, sloupec, delka):
            sirka = len(mapa[0])
            if not (0 <= radek < len(mapa) and 0 <= sloupec < sirka):
                return
            klic = radek * sirka + sloupec
            if klic not in vzdalenost and mapa[radek][sloupec] == '.':
                vzdalenost[klic] = delka
                fronta.append(klic)
    """),
        [[["...", ".#.", "..."]], [[".#", "#."]]])

    p.challenge("m_knapsack", "batoh",
        ("Vyber každý předmět nejvýš jednou. Vrať nejvyšší hodnotu, která nepřekročí kapacitu.",
         "Choose each item at most once. Return the greatest value within capacity."),
        "def batoh(vahy, hodnoty, kapacita):\n    pass\n", code("""
        def batoh(vahy, hodnoty, kapacita):
            nej = []
            for m in range(kapacita + 1):
                nej.append(0)
            for i in range(len(vahy)):
                for m in range(kapacita, vahy[i] - 1, -1):
                    nej[m] = max(nej[m], nej[m - vahy[i]] + hodnoty[i])
            return nej[kapacita]
    """),
        [[[2, 3], [3, 7], 3], [[4], [9], 2]])

    p.challenge("m_lis", "podposloupnost",
        ("Vrať délku nejdelší ostře rostoucí podposloupnosti. Hodnoty nemusejí sousedit.",
         "Return the length of the longest strictly increasing subsequence. Values need not be adjacent."),
        "def podposloupnost(cisla):\n    pass\n", code("""
        def podposloupnost(cisla):
            delky = []
            nej = 0
            for i in range(len(cisla)):
                delka = 1
                for j in range(i):
                    if cisla[j] < cisla[i]:
                        delka = max(delka, delky[j] + 1)
                delky.append(delka)
                nej = max(nej, delka)
            return nej
    """),
        [[[3, 1, 7, 2, 9]], [[]]])
