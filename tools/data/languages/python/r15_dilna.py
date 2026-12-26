"""Python, oblast 15: Dílna Nástrojů. Čtení výpisu výjimky, hledání chyby a testy, které chybu odhalí."""
from kit import check_code, code, hide, rule, show

# Zkoušečka připojí za hráčův kód svou verzi zkoušených funkcí a tohle spouštění testů.
SPUST = code("""
    def spust(trida):
        for jmeno in sorted(dir(trida)):
            if jmeno.startswith("test"):
                zkouska = trida()
                zkouska.setUp()
                getattr(zkouska, jmeno)()
""")


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def verze(zdroj, chybna, popis, videt=False):
    """Hráčovy testy proti jedné verzi zkoušeného kódu."""
    return check_code(SPUST + "\n\n" + code(zdroj), chybna, popis, videt)


SPRAVNE_NACTI = code("""
    def nacti_kola(popis):
        kola = []
        for cast in popis.split(","):
            nazev, zuby = cast.split(":")
            kola.append({"nazev": nazev.strip(), "zuby": int(zuby)})
        return kola


    def nejvetsi(kola):
        return max(kolo["zuby"] for kolo in kola)


    def prevod(popis):
        kola = nacti_kola(popis)
        return nejvetsi(kola) / kola[0]["zuby"]
""")

HODINY = code("""
    import unittest


    def posun(hodiny, minuty, o):
        celkem = hodiny * 60 + minuty + o
        return celkem // 60 % 24, celkem % 60


    class TestHodin(unittest.TestCase):
        def test_behem_dne(self):
            self.assertEqual(posun(8, 15, 50), (9, 5))

        def test_pres_pulnoc(self):
            self.assertEqual(posun(23, 50, 20), (0, 10))

        def test_zpet(self):
            self.assertEqual(posun(0, 5, -10), (23, 55))
""")


def fill(py):
    py.concepts({
        "r15_q01": ["py_debugging", "loops"],
        "r15_q02": ["py_debugging", "py_records"],
        "r15_q03": ["py_debugging", "conditions"],
        "r15_q04": ["py_debugging", "py_validation"],
        "r15_q05": ["py_debugging", "py_modules"],
        "r15_q06": ["py_testing", "py_debugging"],
        "r15_q07": ["py_testing"],
        "r15_boss": ["py_testing", "py_debugging", "py_algorithms"],
    })

    py.predict("r15_q01", "mechanic", ("Najdi: tajný kód zámku", "Find: the lock's secret code"),
        ("Stroj si spočítá kód zámku, ale nikomu ho neřekne. Zahraj si na ladicí program: jdi řádek po řádku a po každém průchodu cyklu si zapiš i, znak a kod. Co se vypíše?",
         "The machine computes the lock code but tells no one. Play the debugger: go line by line and after each pass of the loop note down i, znak and kod. What gets printed?"),
        code("""
            def tajny_kod(slovo):
                kod = 7
                for i, znak in enumerate(slovo):
                    if znak in "aeiouy":
                        kod = kod * 2 + i
                    else:
                        kod -= 3
                return kod


            print(tajny_kod("ozub"))
            print(tajny_kod(""))
        """), "21\n7",
        hints=[("Písmeno o má index 0. Udělej si tabulku o čtyřech řádcích.", "The letter o has index 0. Draw a table of four rows."),
               ("Druhé volání cyklem neprojde ani jednou.", "The second call never enters the loop.")],
        similar=vzor(("Kukátko do cyklu", "A peephole into the loop"), """
            def slozitost(cisla):
                x = 0
                for cislo in cisla:
                    x = x * 10 + cislo
                    print(f"{cislo=} {x=}")
                return x

            slozitost([4, 0, 2])
            """, ("f-string s rovnítkem vypíše jméno i hodnotu: cislo=4 x=4, pak cislo=0 x=40. Takový pomocný výpis po nalezení chyby zase smaž. Doma se program na místě zastaví řádkem breakpoint().",
                  "An f-string with an equals sign prints the name and the value: cislo=4 x=4, then cislo=0 x=40. Delete such a helper print once you find the bug. At home the line breakpoint() stops a program on the spot.")))

    py.fix("r15_q02", "mechanic", ("Oprav: stroj, který padá", "Fix: the crashing machine"),
        ("Funkce prevod má říct, kolikrát má největší kolo víc zubů než první. Stroj ale padá s tímto výpisem:\n\nTraceback (most recent call last):\n  File \"main.py\", line 15, in prevod\n    return nejvetsi(kola) / kola[0][\"zuby\"]\nTypeError: unsupported operand type(s) for /: 'str' and 'str'\n\nVýpis čti odspodu: druh chyby, hodnoty, které vadí, a řádek, kde to prasklo. Příčina je na jiném místě, než kde program spadl. Najdi, kde špatná hodnota vznikla, a oprav ji tam.",
         "The function prevod should say how many times more teeth the largest wheel has than the first. The machine crashes with this traceback:\n\nTraceback (most recent call last):\n  File \"main.py\", line 15, in prevod\n    return nejvetsi(kola) / kola[0][\"zuby\"]\nTypeError: unsupported operand type(s) for /: 'str' and 'str'\n\nRead it from the bottom: the kind of error, the values that do not fit and the line where it broke. The cause is elsewhere than the crash. Find where the wrong value was born and fix it there."),
        entry="prevod",
        starter=SPRAVNE_NACTI.replace("int(zuby)", "zuby"),
        solution=SPRAVNE_NACTI,
        tests=[show(["hnaci:20, hnane:60"], 3), show(["a:9,b:10"], 1.1111111), hide(["osa:12"], 1, "jediné kolo"),
               hide(["a:40,b:8,c:100"], 2.5, "různý počet číslic"), hide(["a:50,b:9"], 1, "první je největší")],
        hints=[("Hláška říká, že se dělí text textem. Odkud se zuby do slovníku dostaly?", "The message says a text is divided by a text. Where did zuby come into the dictionary from?"),
               ("Kdybys převáděl až při dělení, max by dál porovnával texty a „9“ by bylo víc než „10“.", "If you converted only at the division, max would still compare texts and “9” would beat “10”.")],
        similar=vzor(("Chyba o patro výš", "An error one floor up"), """
            def delka(jmeno):
                return len(jmeno)

            def nejdelsi(jmena):
                return max(delka(jmeno) for jmeno in jmena)

            print(nejdelsi(["Eva", "Ota"]))
            # nejdelsi(["Eva", 7]) skončí hláškou
            #   ... in delka: object of type 'int' has no len()
            """, ("Program spadne ve funkci delka, ale ta za nic nemůže. Číslo přišlo v seznamu. Výpis výjimky ukazuje celou cestu volání, projdi ji odspodu nahoru.",
                  "The program crashes in delka, but delka is not to blame. The number arrived in the list. The traceback shows the whole path of calls; walk it from the bottom up.")))

    py.fix("r15_q03", "inspector", ("Oprav: měřič, který přetéká", "Fix: the overflowing meter"),
        ("Měřič energie má jen tři číslice, takže po 999 naskočí 000. Funkce spotreba dostane stavy měřiče odečtené po sobě a sečte, kolik energie prošlo. Mezi dvěma odečty se měřič přetočí nejvýš jednou. Bez přetočení počítá správně, po přetočení se plete. Najdi hodnotu, u které se výsledek poprvé rozejde, a oprav ji.",
         "The energy meter has only three digits, so after 999 comes 000. The function spotreba receives consecutive meter readings and adds up the energy that passed. Between two readings the meter rolls over at most once. Without a roll-over it counts right, after one it is off. Find the value where the result first goes wrong and fix it."),
        entry="spotreba",
        starter=code("""
            def spotreba(stavy):
                celkem = 0
                for predtim, ted in zip(stavy, stavy[1:]):
                    rozdil = ted - predtim
                    if rozdil < 0:
                        rozdil += 999
                    celkem += rozdil
                return celkem
        """),
        solution=code("""
            def spotreba(stavy):
                celkem = 0
                for predtim, ted in zip(stavy, stavy[1:]):
                    rozdil = ted - predtim
                    if rozdil < 0:
                        rozdil += 1000
                    celkem += rozdil
                return celkem
        """),
        tests=[show([[100, 150, 220]], 120), show([[998, 3]], 5), hide([[999, 0]], 1, "právě přetočený"), hide([[500]], 0, "jediný odečet"),
               hide([[]], 0, "žádný odečet"), hide([[900, 100, 50, 50]], 1150, "víc přetočení")],
        hints=[("Vezmi nejmenší příklad, který selže: stavy 999 a 0. Kolik energie prošlo doopravdy?", "Take the smallest failing example: readings 999 and 0. How much energy really passed?"),
               ("Kolik různých stavů umí ukázat trojciferný měřič?", "How many different readings can a three-digit meter show?")],
        similar=vzor(("Nejmenší příklad", "The smallest example"), """
            def dnu_mezi(od, do):
                return do - od

            print(dnu_mezi(3, 7), dnu_mezi(3, 3))
            """, ("Kolik dní má pobyt od 3. do 3. dne včetně? Jeden, ale funkce říká 0. Nejmenší příklad spočítaný v hlavě ukáže chybu o jedničku rychleji než dlouhý vstup.",
                  "How many days is a stay from day 3 to day 3 inclusive? One, but the function says 0. The smallest example worked out in your head reveals an off-by-one error faster than a long input.")))

    py.modify("r15_q04", "inspector", ("Uprav: přísná kontrola", "Modify: the strict inspection"),
        ("Kontrolor neschválí program, který chyby zametá pod koberec. Holé except: pass spolkne všechno, i překlep v kódu. Uprav vazeni, aby vracela dvojici: součet platných vah a seznam závad jako dvojic (pořadí od 1, druh). Když váhu nejde převést z textu, druh je „text“ (int vyvolá ValueError). Když na místě váhy není text ani číslo, třeba None nebo seznam, druh je „typ“ (int vyvolá TypeError). Zachytávej jen tyhle dvě výjimky.",
         "The inspector will not approve a program that sweeps errors under the carpet. A bare except: pass swallows everything, even a typo in the code. Change vazeni to return a pair: the sum of valid weights and the list of faults as pairs (position from 1, kind). When a weight cannot be converted from text, the kind is “text” (int raises ValueError). When there is neither text nor a number, such as None or a list, the kind is “typ” (int raises TypeError). Catch only these two exceptions."),
        entry="vazeni",
        starter=code("""
            def vazeni(vahy):
                celkem = 0
                for vaha in vahy:
                    try:
                        celkem += int(vaha)
                    except:
                        pass
                return celkem
        """),
        solution=code("""
            def vazeni(vahy):
                celkem = 0
                zavady = []
                for poradi, vaha in enumerate(vahy, 1):
                    try:
                        celkem += int(vaha)
                    except ValueError:
                        zavady.append((poradi, "text"))
                    except TypeError:
                        zavady.append((poradi, "typ"))
                return celkem, zavady
        """),
        tests=[show([["5", "x", 7]], [12, [[2, "text"]]]), show([[None, "3"]], [3, [[1, "typ"]]]), hide([[]], [0, []], "nic na váze"),
               hide([["", [4], "-2"]], [-2, [[1, "text"], [2, "typ"]]], "obě závady"), hide([["1", "2"]], [3, []], "bez závad")],
        avoid=[rule(r"except\s*:", "Holé except skryje i chyby, o kterých nevíš.", "A bare except also hides errors you do not know about."),
               rule(r"except\s+\(?\s*(?:Base)?Exception\b", "Vyjmenuj konkrétní výjimky.", "Name the specific exceptions.")],
        hints=[("Za jedním try smí stát víc bloků except, každý pro jiný druh.", "One try may be followed by several except blocks, each for a different kind."),
               ("Pořadí váhy dodá enumerate se začátkem 1.", "enumerate starting at 1 supplies the position.")],
        similar=vzor(("Dvě různé potíže", "Two different troubles"), """
            sklad = {"klíče": [3, 5]}

            for nazev, i in [("klíče", 1), ("kleště", 0), ("klíče", 9)]:
                try:
                    print(sklad[nazev][i])
                except KeyError:
                    print("neznámá věc", nazev)
                except IndexError:
                    print("chybí kus", i)
            """, ("Každý druh chyby má svou odpověď. Kdyby v kódu byl překlep ve jméně proměnné, NameError by program zastavil a hned bys o něm věděl.",
                  "Each kind of error has its own answer. If a variable name were mistyped, NameError would stop the program and you would know at once.")))

    py.fix("r15_q05", "toolmaster", ("Oprav: převodovka bez převodu", "Fix: a gearbox without gears"),
        ("Mistryně Ida rozdělila program převodovky do dvou souborů. Řádky „// ===== soubor: … =====“ jsou hranice souborů a musí zůstat. Modul prevod.py je v pořádku. main.py ale spadne:\n\n  File \"main.py\", line 7, in otacky\n    prevod = prevod.pomer(hnaci, hnane)\nUnboundLocalError: cannot access local variable 'prevod' where it is not associated with a value\n\nVýstupní hřídel druhého kroku se navíc točí na špatnou stranu: každý pár kol směr otočí, takže záporné otáčky po druhém páru jsou zase kladné. Oprav soubor main.py. Funkce otacky vrátí otáčky za posledním párem.",
         "Master Ida split the gearbox program into two files. The lines “// ===== soubor: … =====” are the file boundaries and must stay. The module prevod.py is fine. But main.py crashes:\n\n  File \"main.py\", line 7, in otacky\n    prevod = prevod.pomer(hnaci, hnane)\nUnboundLocalError: cannot access local variable 'prevod' where it is not associated with a value\n\nBesides, the output shaft of the second step turns the wrong way: every pair of wheels reverses the direction, so negative speed becomes positive again after the second pair. Fix the file main.py. The function otacky returns the speed after the last pair."),
        entry="otacky",
        starter="// ===== soubor: main.py =====\n" + code("""
            import prevod


            def otacky(vstup, pary):
                rychlost = vstup
                for hnaci, hnane in pary:
                    prevod = prevod.pomer(hnaci, hnane)
                    rychlost = -abs(rychlost * prevod)
                return rychlost
        """) + "// ===== soubor: prevod.py =====\n" + code('''
            """Výpočty pro ozubená kola."""


            def pomer(hnaci, hnane):
                """Kolikrát se hnané kolo točí rychleji než hnací."""
                return hnaci / hnane
        '''),
        solution="// ===== soubor: main.py =====\n" + code("""
            import prevod


            def otacky(vstup, pary):
                rychlost = vstup
                for hnaci, hnane in pary:
                    rychlost = -rychlost * prevod.pomer(hnaci, hnane)
                return rychlost
        """) + "// ===== soubor: prevod.py =====\n" + code('''
            """Výpočty pro ozubená kola."""


            def pomer(hnaci, hnane):
                """Kolikrát se hnané kolo točí rychleji než hnací."""
                return hnaci / hnane
        '''),
        tests=[show([60, [[20, 40]]], -30), show([60, [[20, 40], [30, 10]]], 90), hide([100, []], 100, "žádný pár"),
               hide([-8, [[10, 20]]], 4, "vstup na druhou stranu"), hide([12, [[1, 2], [1, 3], [2, 1]]], -4, "tři páry")],
        hints=[("Přiřazení kamkoli do funkce udělá ze jména místní proměnnou v celé funkci. Které jméno tím zastínilo modul?", "An assignment anywhere in a function makes the name local throughout the function. Which name shadowed the module this way?"),
               ("Směr nemá být pokaždé záporný, má se pokaždé otočit.", "The direction should not be negative every time, it should flip every time.")],
        similar=vzor(("Zastíněné jméno", "A shadowed name"), """
            import math

            def obvod(polomer):
                delka = 2 * math.pi * polomer
                return round(delka, 1)

            print(obvod(3))
            """, ("Kdyby se výsledek jmenoval math, modul by uvnitř funkce nešel použít. Proměnnou nepojmenovávej jako modul ani jako vestavěnou funkci (list, max, sum).",
                  "If the result were named math, the module could not be used inside the function. Do not name a variable after a module or a built-in function (list, max, sum).")))

    py.fix("r15_q06", "tester", ("Oprav: hodiny, které neprošly testy", "Fix: the clock that failed its tests"),
        ("Zkoušečka napsala k hodinám testy v modulu unittest. Funkce posun posune čas o zadaný počet minut, i zpátky, a vrátí dvojici (hodiny, minuty) v rozsahu 0:00 až 23:59. Výsledek zkoušky:\n\ntest_behem_dne ... ok\ntest_pres_pulnoc ... FAIL: Tuples differ: (24, 10) != (0, 10)\ntest_zpet ... FAIL: Tuples differ: (-1, 55) != (23, 55)\n\nPřečti si, co test čekal a co dostal, a oprav posun. Testy neměň.",
         "The tester wrote tests for the clock with the unittest module. The function posun moves a time by the given number of minutes, also backwards, and returns the pair (hours, minutes) within 0:00 to 23:59. The result of the run:\n\ntest_behem_dne ... ok\ntest_pres_pulnoc ... FAIL: Tuples differ: (24, 10) != (0, 10)\ntest_zpet ... FAIL: Tuples differ: (-1, 55) != (23, 55)\n\nRead what the test expected and what it got, and fix posun. Do not change the tests."),
        entry="posun",
        starter=HODINY.replace("// 60 % 24", "// 60"),
        solution=HODINY,
        tests=[show([8, 15, 50], [9, 5]), show([23, 50, 20], [0, 10]), hide([0, 5, -10], [23, 55], "zpět přes půlnoc"),
               hide([12, 0, 0], [12, 0], "beze změny"), hide([1, 0, 2880], [1, 0], "o dva celé dny"), hide([0, 0, -1441], [23, 59], "zpět o víc než den")],
        hints=[("Minuty vycházejí vždycky. Který ze dvou výsledků přeteče?", "The minutes always come out right. Which of the two results overflows?"),
               ("Zbytek po dělení v Pythonu vychází nezáporný i pro záporné číslo.", "In Python the remainder is non-negative even for a negative number.")],
        similar=vzor(("První test", "The first test"), """
            import unittest

            def zdvoj(x):
                return x * 2

            class TestZdvoj(unittest.TestCase):
                def test_kladne(self):
                    self.assertEqual(zdvoj(4), 8)

                def test_nula(self):
                    self.assertEqual(zdvoj(0), 0)
            """, ("Každá metoda, jejíž jméno začíná test_, je jedna zkouška. assertEqual porovná výsledek s očekáváním a při neshodě ukáže obě hodnoty. Doma testy v souboru spustí příkaz python -m unittest.",
                  "Every method whose name starts with test_ is one test. assertEqual compares the result with the expectation and shows both values on a mismatch. At home the command python -m unittest runs the tests in a file.")))

    spravna_vaha = """
        def zaokrouhli(kg):
            if kg < 0:
                raise ValueError("záporná váha")
            return (kg + 4) // 5 * 5
    """
    py.write("r15_q07", "tester", ("Napiš: testy, které chytí chybu", "Write: tests that catch the bug"),
        ("Váha zaokrouhluje zásilky nahoru na násobek 5 kg a funguje správně. Funkce zaokrouhli(kg) dostane celé číslo, vrátí násobek pěti a pro zápornou váhu vyvolá ValueError. Nula zůstane nulou. Dopiš do třídy TestVahy metody test_…, které to ověří. Zkoušečka spustí tvoje testy nejdřív na správné váze, kde musí projít, a potom na několika pokažených, kde musí aspoň jeden selhat. Funkci zaokrouhli nepiš, dodá ji zkoušečka. Funkci testy nech být.",
         "The scale rounds parcels up to a multiple of 5 kg and works correctly. The function zaokrouhli(kg) receives a whole number, returns a multiple of five and raises ValueError for a negative weight. Zero stays zero. Add methods test_… to the class TestVahy that verify this. The tester first runs your tests on the correct scale, where they must pass, and then on several broken ones, where at least one must fail. Do not write zaokrouhli, the tester supplies it. Leave the function testy alone."),
        entry="testy",
        starter=code("""
            import unittest


            class TestVahy(unittest.TestCase):
                def test_priklad(self):
                    self.assertEqual(zaokrouhli(10), 10)


            def testy():
                spust(TestVahy)
        """),
        solution=code("""
            import unittest


            class TestVahy(unittest.TestCase):
                def test_nasobek_zustane(self):
                    self.assertEqual(zaokrouhli(10), 10)

                def test_nula_zustane(self):
                    self.assertEqual(zaokrouhli(0), 0)

                def test_tesne_nad_nasobkem(self):
                    self.assertEqual(zaokrouhli(6), 10)

                def test_tesne_pod_nasobkem(self):
                    self.assertEqual(zaokrouhli(9), 10)

                def test_zaporna_vaha(self):
                    with self.assertRaises(ValueError):
                        zaokrouhli(-1)


            def testy():
                spust(TestVahy)
        """),
        tests=[verze(spravna_vaha, False, "správná váha", True),
               verze("""
                   def zaokrouhli(kg):
                       if kg < 0:
                           raise ValueError("záporná váha")
                       return kg // 5 * 5
               """, True, "zaokrouhluje dolů", True),
               verze("""
                   def zaokrouhli(kg):
                       if kg < 0:
                           raise ValueError("záporná váha")
                       return (kg + 2) // 5 * 5
               """, True, "zaokrouhluje k nejbližšímu"),
               verze("""
                   def zaokrouhli(kg):
                       if kg < 0:
                           raise ValueError("záporná váha")
                       return max(5, (kg + 4) // 5 * 5)
               """, True, "nula váží 5 kg"),
               verze("""
                   def zaokrouhli(kg):
                       return max(0, (kg + 4) // 5 * 5)
               """, True, "záporná váha projde")],
        uses=[rule(r"unittest\.TestCase|\bTestCase\b", "Testy patří do třídy odvozené od unittest.TestCase.", "Tests belong in a class derived from unittest.TestCase.")],
        hints=[("Chyby bydlí na hranicích. Zkus nulu, násobek a čísla těsně vedle něj.", "Bugs live at the boundaries. Try zero, a multiple and the numbers right next to it."),
               ("Že funkce vyvolá výjimku, ověří with self.assertRaises(DruhChyby): a volání uvnitř bloku.", "with self.assertRaises(ErrorKind): and a call inside the block verifies that a function raises.")],
        similar=vzor(("Zkouška brány", "Testing the gate"), """
            import unittest

            def vpust(vek):
                if vek < 0:
                    raise ValueError("věk")
                return vek >= 15

            class TestBrany(unittest.TestCase):
                def test_hranice(self):
                    self.assertTrue(vpust(15))
                    self.assertFalse(vpust(14))

                def test_nesmysl(self):
                    with self.assertRaises(ValueError):
                        vpust(-3)
            """, ("Test hranice odhalí záměnu >= za >. Test nesmyslu projde jen tehdy, když uvnitř bloku opravdu nastane ValueError.",
                  "The boundary test reveals >= swapped for >. The nonsense test passes only if a ValueError really happens inside the block.")))

    spravna_statistika = """
        def prumer(hodnoty):
            if not hodnoty:
                raise ValueError("žádná měření")
            return sum(hodnoty) / len(hodnoty)


        def median(hodnoty):
            if not hodnoty:
                raise ValueError("žádná měření")
            serazene = sorted(hodnoty)
            stred = len(serazene) // 2
            if len(serazene) % 2:
                return serazene[stred]
            return (serazene[stred - 1] + serazene[stred]) / 2


        def odlehle(hodnoty, mez):
            stred = median(hodnoty)
            return [x for x in hodnoty if abs(x - stred) > mez]
    """
    kontrola = """
        _hracovy_testy = testy


        def _hlasi(funkce, *udaje):
            try:
                funkce(*udaje)
            except ValueError:
                return True
            return False


        def testy():
            assert prumer([1, 2]) == 1.5, "prumer([1, 2]) má být 1.5"
            assert prumer([4]) == 4, "prumer([4]) má být 4"
            assert median([9, 1, 5]) == 5, "median([9, 1, 5]) má být 5"
            assert median([4, 1, 3, 2]) == 2.5, "median([4, 1, 3, 2]) má být 2.5"
            assert median([-7]) == -7, "median([-7]) má být -7"
            assert _hlasi(prumer, []) and _hlasi(median, []), "prázdný seznam má vyvolat ValueError"
            mereni = [3, 1, 2]
            median(mereni)
            assert mereni == [3, 1, 2], "median nesmí měnit předaný seznam"
            assert odlehle([10, 11, 50, 9], 5) == [50], "odlehle([10, 11, 50, 9], 5) má být [50]"
            assert odlehle([1, 6, 11], 5) == [], "hodnota přesně na mezi odlehlá není"
            assert odlehle([20, 5, 5, 0], 4) == [20, 0], "odlehle musí zachovat pořadí"
            _hracovy_testy()
    """
    py.write("r15_boss", "toolmaster", ("Zkouška: rozbitý stroj", "Trial: the broken machine"),
        ("Mistryně Ida ti dá rozbitý stroj na statistiku. Oprav ho a napiš testy tak dobré, aby odhalily i budoucí chyby.\nprumer(hodnoty) vrátí přesný průměr.\nmedian(hodnoty) vrátí prostřední hodnotu po seřazení, u sudého počtu průměr dvou prostředních. Předaný seznam nezmění.\nodlehle(hodnoty, mez) vrátí v původním pořadí hodnoty, které jsou od mediánu dál než mez (vzdálenost dvou čísel je abs(a - b)). Přesně na mezi se nepočítá.\nBez měření vyvolá každá ze tří funkcí ValueError.\nTesty piš do třídy TestStatistiky. Ida pustí všechno na tvém stroji a pak podstrčí pokažené verze jednotlivých funkcí. Každou musí tvoje testy odhalit.",
         "Master Ida gives you a broken statistics machine. Fix it and write tests good enough to reveal future bugs too.\nprumer(hodnoty) returns the exact mean.\nmedian(hodnoty) returns the middle value after sorting, for an even count the mean of the two middle ones. It does not change the list it was given.\nodlehle(hodnoty, mez) returns, in the original order, the values farther from the median than mez (the distance of two numbers is abs(a - b)). Exactly at the limit does not count.\nWithout measurements each of the three functions raises ValueError.\nWrite the tests in the class TestStatistiky. Ida runs everything on your machine and then slips in broken versions of the individual functions. Your tests must catch each one."),
        entry="testy",
        starter=code("""
            import unittest


            def prumer(hodnoty):
                return sum(hodnoty) // len(hodnoty)


            def median(hodnoty):
                return hodnoty[len(hodnoty) // 2]


            def odlehle(hodnoty, mez):
                pass


            class TestStatistiky(unittest.TestCase):
                pass


            def testy():
                spust(TestStatistiky)
        """),
        solution="import unittest\n\n\n" + code(spravna_statistika) + "\n\n" + code("""
            class TestStatistiky(unittest.TestCase):
                def test_prumer_neni_cely(self):
                    self.assertEqual(prumer([1, 2]), 1.5)

                def test_median_radi(self):
                    self.assertEqual(median([9, 1, 5]), 5)

                def test_median_sudy_pocet(self):
                    self.assertEqual(median([1, 2, 3, 10]), 2.5)

                def test_median_nemeni_vstup(self):
                    mereni = [3, 1, 2]
                    median(mereni)
                    self.assertEqual(mereni, [3, 1, 2])

                def test_bez_mereni(self):
                    for funkce in (prumer, median):
                        with self.assertRaises(ValueError):
                            funkce([])
                    with self.assertRaises(ValueError):
                        odlehle([], 1)

                def test_odlehle_na_obe_strany(self):
                    self.assertEqual(odlehle([90, 10, 11, 12, -50], 5), [90, -50])

                def test_odlehle_presne_na_mezi(self):
                    self.assertEqual(odlehle([1, 6, 11], 5), [])


            def testy():
                spust(TestStatistiky)
        """),
        tests=[verze(kontrola, False, "tvůj stroj a testy", True),
               verze("""
                   def median(hodnoty):
                       if not hodnoty:
                           raise ValueError("žádná měření")
                       stred = len(hodnoty) // 2
                       return hodnoty[stred] if len(hodnoty) % 2 else (hodnoty[stred - 1] + hodnoty[stred]) / 2
               """, True, "medián zapomněl řadit", True),
               verze("""
                   def prumer(hodnoty):
                       if not hodnoty:
                           raise ValueError("žádná měření")
                       return sum(hodnoty) // len(hodnoty)
               """, True, "průměr bez desetin"),
               verze("""
                   def median(hodnoty):
                       if not hodnoty:
                           raise ValueError("žádná měření")
                       return sorted(hodnoty)[len(hodnoty) // 2]
               """, True, "medián sudého počtu"),
               verze("""
                   def median(hodnoty):
                       if not hodnoty:
                           raise ValueError("žádná měření")
                       hodnoty.sort()
                       stred = len(hodnoty) // 2
                       return hodnoty[stred] if len(hodnoty) % 2 else (hodnoty[stred - 1] + hodnoty[stred]) / 2
               """, True, "medián mění seznam"),
               verze("""
                   def prumer(hodnoty):
                       return sum(hodnoty) / len(hodnoty) if hodnoty else 0
               """, True, "prázdný seznam tiše projde"),
               verze("""
                   def odlehle(hodnoty, mez):
                       stred = median(hodnoty)
                       return [x for x in hodnoty if abs(x - stred) >= mez]
               """, True, "hodnota na mezi"),
               verze("""
                   def odlehle(hodnoty, mez):
                       stred = median(hodnoty)
                       return [x for x in hodnoty if x - stred > mez]
               """, True, "odlehlé jen nahoru")],
        hints=[("Každá věta zadání je aspoň jeden test. Projdi je a ptej se, jak by ji šlo porušit.", "Every sentence of the task is at least one test. Go through them and ask how each could be broken."),
               ("Postup: 1. Oprav prumer (dělení /) a median (sorted, sudý počet zvlášť), obojí s raise ValueError pro prázdný seznam. 2. odlehle počítej z mediánu. 3. Napiš testy: průměr s desetinami, medián neseřazeného seznamu, medián sudého počtu, nezměněný vstup, prázdný seznam přes assertRaises u všech tří funkcí, odlehlé hodnoty nahoru i dolů a hodnota přesně na mezi. Seřazená nebo symetrická data by chybu schovala.", "Steps: 1. Fix prumer (division /) and median (sorted, an even count separately), both with raise ValueError for an empty list. 2. Compute odlehle from the median. 3. Write tests: a mean with a fraction, the median of an unsorted list, the median of an even count, an unchanged input, an empty list with assertRaises for all three functions, outliers above and below and a value exactly at the limit. Sorted or symmetric data would hide the error.")],
        similar=vzor(("Příprava před každým testem", "Preparation before every test"), """
            import unittest

            class TestZasob(unittest.TestCase):
                def setUp(self):
                    self.zasoby = {"olej": 2}

                def test_pridani(self):
                    self.zasoby["olej"] += 1
                    self.assertEqual(self.zasoby["olej"], 3)

                def test_nezavislost(self):
                    self.assertEqual(self.zasoby["olej"], 2)
            """, ("setUp proběhne znovu před každou metodou test_…, takže testy se navzájem neovlivní a na jejich pořadí nezáleží.",
                  "setUp runs again before every test_… method, so tests do not influence each other and their order does not matter.")))

    # ---- polní úlohy
    py.field(15, ("Vrať poslední prvek seznamu, pro prázdný seznam None.", "Return the last item of the list, None for an empty list."),
        "posledni", code("""
            def posledni(seznam):
                if not seznam:
                    return None
                return seznam[len(seznam)]
        """), code("""
            def posledni(seznam):
                if not seznam:
                    return None
                return seznam[-1]
        """), [show([[4, 7]], 7), show([["a"]], "a"), hide([[]], None), hide([[1, 2, 0]], 0)])
    py.field(15, ("Vrať největší číslo seznamu. Seznam není prázdný, ale může být celý záporný.", "Return the largest number of the list. The list is not empty but may be all negative."),
        "nejvetsi", code("""
            def nejvetsi(cisla):
                nej = 0
                for cislo in cisla:
                    if cislo > nej:
                        nej = cislo
                return nej
        """), code("""
            def nejvetsi(cisla):
                nej = cisla[0]
                for cislo in cisla:
                    if cislo > nej:
                        nej = cislo
                return nej
        """), [show([[3, 9, 4]], 9), show([[-5, -2]], -2), hide([[-1]], -1), hide([[0, -3]], 0)])
    py.field(15, ("Vrať True, když je číslo uvnitř mezí včetně obou krajů.", "Return True when the number lies within the limits, both ends included."),
        "v_mezich", code("""
            def v_mezich(x, nejmin, nejvic):
                return nejmin < x < nejvic
        """), code("""
            def v_mezich(x, nejmin, nejvic):
                return nejmin <= x <= nejvic
        """), [show([5, 1, 10], True), show([10, 1, 10], True), hide([1, 1, 1], True), hide([0, 1, 10], False), hide([11, 1, 10], False)])
    py.field(15, ("Vrať součet čísel na každé druhé pozici: první, třetí, pátá…", "Return the sum of the numbers at every other position: first, third, fifth…"),
        "kazde_druhe", code("""
            def kazde_druhe(cisla):
                celkem = 0
                for i in range(len(cisla)):
                    if cisla[i] % 2 == 0:
                        celkem += cisla[i]
                return celkem
        """), code("""
            def kazde_druhe(cisla):
                celkem = 0
                for i in range(len(cisla)):
                    if i % 2 == 0:
                        celkem += cisla[i]
                return celkem
        """), [show([[1, 10, 5]], 6), show([[2, 4]], 2), hide([[]], 0), hide([[7]], 7), hide([[0, 9, 0, 9]], 0)])
    py.field(15, ("Případy jsou dvojice [vstup, očekávaný výsledek]. Vrať vstupy, u kterých se výsledek funkce absolutni liší od očekávání.", "The cases are pairs [input, expected result]. Return the inputs for which the result of absolutni differs from the expectation."),
        "selhani", code("""
            def absolutni(x):
                return x if x > 0 else -x


            def selhani(pripady):
                spatne = []
                for vstup, cekame in pripady:
                    if absolutni(vstup) == cekame:
                        spatne.append(vstup)
                return spatne
        """), code("""
            def absolutni(x):
                return x if x > 0 else -x


            def selhani(pripady):
                spatne = []
                for vstup, cekame in pripady:
                    if absolutni(vstup) != cekame:
                        spatne.append(vstup)
                return spatne
        """), [show([[[3, 3], [-2, 2], [5, -5]]], [5]), show([[[0, 0]]], []), hide([[]], []), hide([[[-1, -1], [1, 0]]], [-1, 1])])
    py.field(15, ("Spočítej slova v textu. Víc mezer za sebou neznamená další slovo.", "Count the words in the text. Several spaces in a row do not mean another word."),
        "pocet_slov", code("""
            def pocet_slov(text):
                return len(text.split(" "))
        """), code("""
            def pocet_slov(text):
                return len(text.split())
        """), [show(["dva draci"], 2), show(["dva  draci"], 2), hide([""], 0), hide(["  kámen "], 1)])
    py.field(15, ("Vrať průměr zaokrouhlený na celé číslo dolů. Pro prázdný seznam vrať 0.", "Return the mean rounded down to a whole number. For an empty list return 0."),
        "prumer_dolu", code("""
            def prumer_dolu(cisla):
                return sum(cisla) // len(cisla)
        """), code("""
            def prumer_dolu(cisla):
                if not cisla:
                    return 0
                return sum(cisla) // len(cisla)
        """), [show([[4, 5]], 4), show([[]], 0), hide([[9]], 9), hide([[-1, -2]], -2)])
    py.field(15, ("Spočítej, kolikrát se hledané slovo v seznamu objevilo. Program spadne s NameError, najdi překlep.", "Count how many times the wanted word appeared in the list. The program crashes with a NameError, find the typo."),
        "vyskyty", code("""
            def vyskyty(slova, hledane):
                pocet = 0
                for slovo in slova:
                    if slovo == hledane:
                        pocet += 1
                return poctet
        """), code("""
            def vyskyty(slova, hledane):
                pocet = 0
                for slovo in slova:
                    if slovo == hledane:
                        pocet += 1
                return pocet
        """), [show([["a", "b", "a"], "a"], 2), show([["x"], "y"], 0), hide([[], "a"], 0), hide([["a", "A"], "A"], 1)])
    py.field(15, ("Sečti délky všech slov. Program míchá čísla a texty a padá s TypeError.", "Add up the lengths of all words. The program mixes numbers with texts and crashes with a TypeError."),
        "celkova_delka", code("""
            def celkova_delka(slova):
                delky = [str(len(slovo)) for slovo in slova]
                return sum(delky)
        """), code("""
            def celkova_delka(slova):
                delky = [len(slovo) for slovo in slova]
                return sum(delky)
        """), [show([["pes", "had"]], 6), show([["", "a"]], 1), hide([[]], 0), hide([["drakobijec"]], 10)])
    py.field(15, ("Rok je přestupný, když je dělitelný čtyřmi. Celá století jen tehdy, když jsou dělitelná 400.", "A year is a leap year when divisible by four. Whole centuries only when divisible by 400."),
        "prestupny", code("""
            def prestupny(rok):
                return rok % 4 == 0 and rok % 100 != 0
        """), code("""
            def prestupny(rok):
                return rok % 4 == 0 and (rok % 100 != 0 or rok % 400 == 0)
        """), [show([2024], True), show([2000], True), hide([1900], False), hide([2023], False), hide([400], True)])
