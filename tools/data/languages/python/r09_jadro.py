"""Python, oblast 9: Jádro. try, except, else, finally, raise a vlastní výjimky."""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.demo("r9_d1", "keeper", ("Ukázka: kudy chyba vyletí", "Demo: the way an error flies out"),
        ("Strážce ti ukáže cestu chyby. raise ji vyhodí a zbytek bloku try se přeskočí. except zachytí jen uvedený druh, else proběhne, když chyba nenastala, a finally vždycky. Spusť ukázku a zkus poslední volání s číslem 5.",
         "The Keeper shows you the path of an error. raise throws it and the rest of the try block is skipped. except catches only the named kind, else runs when no error happened and finally always runs. Run the demo and try the last call with the number 5."),
        code("""
            def zapal(sila):
                if sila < 0:
                    raise ValueError("síla nesmí být záporná")
                return f"plamen {sila}"


            def obrad(sila):
                print("začátek")
                try:
                    plamen = zapal(sila)
                    print(plamen)
                except ValueError as chyba:
                    print("chyba:", chyba)
                else:
                    print("obřad se povedl")
                finally:
                    print("konec")


            obrad(3)
            obrad(-1)
        """))

    py.predict("r9_q01", "chronicler", ("Předpověz: přerušený zápis", "Predict: the interrupted entry"),
        ("Kronikář převádí letopočty z textu na číslo. int() na nesmyslu vyhodí ValueError. Co se vypíše?",
         "The chronicler converts years from text to numbers. int() raises a ValueError on nonsense. What gets printed?"),
        code("""
            def zapis(text):
                try:
                    rok = int(text)
                    print("rok", rok)
                except ValueError:
                    print("nečitelné")
                    return 0
                else:
                    print("zapsáno")
                finally:
                    print("zavírám knihu")
                return rok


            print(zapis("812"))
            print(zapis("osm set"))
        """), "rok 812\nzapsáno\nzavírám knihu\n812\nnečitelné\nzavírám knihu\n0",
        hints=[("Které bloky proběhnou, když převod vyjde, a které, když ne?", "Which blocks run when the conversion works and which when it does not?"),
               ("finally se provede i tehdy, když už except narazil na return.", "finally runs even when except has already reached a return.")],
        similar=vzor(("Rozbitý pohár", "The broken cup"), """
            def napln(litry):
                try:
                    return 10 // litry
                except ZeroDivisionError:
                    return -1
                finally:
                    print("utírám stůl")

            print(napln(0))
            """, ("Nejdřív se spočítá návratová hodnota -1, pak proběhne finally a teprve potom se vypíše výsledek.",
                  "First the return value -1 is worked out, then finally runs and only then the result is printed.")))

    py.program("r9_q02", "pilgrim", ("Napiš program: poutnické milodary", "Write a program: the pilgrims' gifts"),
        ("Poutnice čte dary z lístků. Napiš celý program: první input() přečte počet lístků, každý další jeden lístek. Na některých nejde přečíst číslo. Přes print vypiš „Součet: A, nečitelných: B“, kde A je součet čísel, která šla převést funkcí int, a B počet nečitelných lístků. Mezery kolem čísla ani znaménko nevadí, s nimi si int poradí sám.",
         "The pilgrim reads gifts from slips of paper. Write a whole program: the first input() reads the number of slips, each further one a single slip. Some slips hold no legible number. Use print to show “Součet: A, nečitelných: B”, where A is the sum of numbers that int could convert and B the count of illegible slips. Spaces around a number or a sign are fine, int copes with them by itself."),
        starter=code("""
            pocet = int(input())
        """),
        solution=code("""
            pocet = int(input())
            celkem = 0
            necitelnych = 0
            for _ in range(pocet):
                try:
                    celkem += int(input())
                except ValueError:
                    necitelnych += 1
            print(f"Součet: {celkem}, nečitelných: {necitelnych}")
        """),
        tests=[io("3\n12\npět\n3\n", "Součet: 15, nečitelných: 1\n"), io("1\n7\n", "Součet: 7, nečitelných: 0\n"),
               io("0\n", "Součet: 0, nečitelných: 0\n", False), io("2\n\n?\n", "Součet: 0, nečitelných: 2\n", False),
               io("3\n 4 \n-1\n2.5\n", "Součet: 3, nečitelných: 1\n", False)],
        hints=[("Kde má stát try, aby jeden špatný lístek nezastavil celý součet?", "Where should try stand so that one bad slip does not stop the whole sum?"),
               ("Hlídej jen převod jednoho lístku uvnitř cyklu a chyť přesně tu chybu, kterou int vyhazuje: ValueError. Výpis patří až za cyklus.", "Guard only the conversion of a single slip inside the loop and catch exactly the error int raises: ValueError. The output belongs after the loop.")],
        similar=vzor(("Dělení chleba", "Sharing bread"), """
            def porce(chlebu, stoly):
                vysledky = []
                for lidi in stoly:
                    try:
                        vysledky.append(chlebu // lidi)
                    except ZeroDivisionError:
                        vysledky.append(None)
                return vysledky

            print(porce(12, [4, 0, 5]))
            """, ("try je uvnitř cyklu, proto se po prázdném stole pokračuje dál: [3, None, 2].",
                  "try is inside the loop, so work continues after the empty table: [3, None, 2].")))

    py.write("r9_q03", "keeper", ("Napiš: stráž u brány Jádra", "Write: the guard at the Core gate"),
        ("Strážce zapisuje věk poutníků. Napiš funkci zkontroluj(vek). Zápornému věku a věku nad 150 vyhoď ValueError se zprávou „věk N nedává smysl“, kde N je zadaný věk. V pořádku je 0 až 150, takový věk vrať. Funkce brana je hotová, neměň ji. Chyby od tebe chytá a zapisuje.",
         "The Keeper records the age of pilgrims. Write the function zkontroluj(vek). For a negative age or an age above 150 raise a ValueError with the message “věk N nedává smysl”, where N is the given age. 0 to 150 is fine, return such an age. The function brana is finished, do not change it. It catches your errors and writes them down."),
        entry="brana",
        starter=code("""
            def zkontroluj(vek):
                pass


            def brana(veky):
                zapis = []
                for vek in veky:
                    try:
                        zapis.append(zkontroluj(vek))
                    except ValueError as chyba:
                        zapis.append(str(chyba))
                return zapis
        """),
        solution=code("""
            def zkontroluj(vek):
                if vek < 0 or vek > 150:
                    raise ValueError(f"věk {vek} nedává smysl")
                return vek


            def brana(veky):
                zapis = []
                for vek in veky:
                    try:
                        zapis.append(zkontroluj(vek))
                    except ValueError as chyba:
                        zapis.append(str(chyba))
                return zapis
        """),
        tests=[show([[30, -4]], [30, "věk -4 nedává smysl"]), show([[200, 18]], ["věk 200 nedává smysl", 18]), hide([[0, 150]], [0, 150], "krajní věk"),
               hide([[-1, 151]], ["věk -1 nedává smysl", "věk 151 nedává smysl"], "těsně za hranicí"), hide([[]], [], "nikdo nepřišel")],
        hints=[("Funkce má dvě cesty ven: vrátit hodnotu, nebo vyhodit chybu.", "The function has two ways out: return a value or raise an error."),
               ("Zprávu předáš výjimce v závorce. Po raise se zbytek funkce už neprovede.", "You pass the message to the exception in parentheses. After raise the rest of the function does not run.")],
        similar=vzor(("Nosnost lávky", "What the footbridge carries"), """
            def vstup(vaha):
                if vaha > 90:
                    raise ValueError(f"{vaha} kg lávka neunese")
                return "projdi"

            try:
                print(vstup(120))
            except ValueError as chyba:
                print(chyba)
            """, ("raise ukončí funkci a zpráva dorazí do except jako chyba.", "raise ends the function and the message arrives in except as chyba.")))

    py.fix("r9_q04", "debugger", ("Oprav: síť na jinou rybu", "Fix: a net for another fish"),
        ("Ladička bere kámen z řady podle pořadí od 0. Když takový kámen není, má funkce vrátit „prázdno“. Místo toho spadne, i když v ní except je. Přečti si v hlášce, jaká chyba opravdu vznikla, a oprav ji.",
         "The debugger takes a stone from a row by its position from 0. When there is no such stone, the function should return “prázdno”. It crashes instead, although it has an except. Read in the message which error really occurred and fix it."),
        entry="kamen",
        starter=code("""
            def kamen(rada, misto):
                try:
                    return rada[misto]
                except KeyError:
                    return "prázdno"
        """),
        solution=code("""
            def kamen(rada, misto):
                try:
                    return rada[misto]
                except IndexError:
                    return "prázdno"
        """),
        tests=[show([["žula", "opál"], 1], "opál"), show([["žula"], 5], "prázdno"), hide([[], 0], "prázdno", "prázdná řada"), hide([["žula", "opál"], 2], "prázdno", "hned za koncem")],
        hints=[("Jaký druh chyby vyhodí seznam a jaký slovník?", "Which kind of error does a list raise and which a dictionary?"),
               ("except zachytí jen uvedený druh a jeho potomky. Jméno chyby stojí na začátku hlášky.", "except catches only the named kind and its children. The name of the error stands at the start of the message.")],
        similar=vzor(("Neznámé heslo", "An unknown entry"), """
            slovnik = {"led": "ice"}
            try:
                print(slovnik["oheň"])
            except KeyError:
                print("neznám")
            """, ("Chybějící klíč slovníku je KeyError, neplatný index seznamu IndexError. Společného předka mají LookupError.",
                  "A missing dictionary key is a KeyError, an invalid list index an IndexError. Their shared parent is LookupError.")))

    py.fix("r9_q05", "pilgrim", ("Oprav: příliš široká síť", "Fix: a net that is too wide"),
        ("Poutnice dělí zásoby mezi lidi. Pro nula lidí má funkce vrátit „nikdo nepřišel“, pro nečitelný text „nečitelné“ a pro cokoli jiného nečekaného „jiná chyba“. Teď každá potíž skončí jako „jiná chyba“. Oprav pořadí tak, aby se dostalo na všechny. A pozor: except Exception schová i tvoje vlastní překlepy, třeba špatně napsané jméno proměnné. Patří jen tam, kde program musí běžet dál za každou cenu, a chybu je pak dobré aspoň vypsat. Jinde chytej jen chyby, které čekáš.",
         "The pilgrim divides supplies among people. For zero people the function should return “nikdo nepřišel”, for illegible text “nečitelné” and for anything else unexpected “jiná chyba”. Now every trouble ends as “jiná chyba”. Fix the order so that each one gets its turn. And beware: except Exception also hides your own typos, such as a misspelled variable name. Use it only where the program must keep running at all costs, and then at least print the error. Elsewhere catch only the errors you expect."),
        entry="rozdel",
        starter=code("""
            def rozdel(zasoby, lidi):
                try:
                    return zasoby // int(lidi)
                except Exception:
                    return "jiná chyba"
                except ZeroDivisionError:
                    return "nikdo nepřišel"
                except ValueError:
                    return "nečitelné"
        """),
        solution=code("""
            def rozdel(zasoby, lidi):
                try:
                    return zasoby // int(lidi)
                except ZeroDivisionError:
                    return "nikdo nepřišel"
                except ValueError:
                    return "nečitelné"
                except Exception:
                    return "jiná chyba"
        """),
        tests=[show([12, "4"], 3), show([12, "0"], "nikdo nepřišel"), show([12, "pár"], "nečitelné"), hide([12, None], "jiná chyba", "místo textu nic"), hide([0, "5"], 0, "žádné zásoby")],
        hints=[("V jakém pořadí Python zkouší jednotlivé except?", "In what order does Python try the except clauses?"),
               ("Vyhraje první, který sedí. Exception je předek skoro všech chyb, patří proto za ty konkrétní.", "The first that fits wins. Exception is the parent of nearly all errors, so it belongs after the specific ones.")],
        similar=vzor(("Převod teploty", "Converting a temperature"), """
            def stupne(text):
                try:
                    return round(float(text))
                except ValueError:
                    return "není číslo"
                except Exception:
                    return "něco jiného"

            print(stupne("21.6"), stupne("teplo"), stupne(None))
            """, ("float(\"teplo\") je ValueError, float(None) TypeError. Obecný except je poslední, a tak zachytí jen zbytek.",
                  "float(\"teplo\") is a ValueError, float(None) a TypeError. The general except comes last, so it catches only the rest.")))

    py.predict("r9_q06", "sentinel", ("Předpověz: poplach v chodbě", "Predict: an alarm in the corridor"),
        ("Hlídka má vlastní druh chyby. Je to třída, která dědí z Exception. Chyba letí přes funkce ven, dokud ji něco nezachytí, a každé finally cestou proběhne. Co se vypíše?",
         "The patrol has its own kind of error. It is a class that inherits from Exception. The error flies out through the functions until something catches it and every finally on the way runs. What gets printed?"),
        code("""
            class Poplach(Exception):
                pass


            def chodba(kroku):
                try:
                    if kroku > 3:
                        raise Poplach("stín")
                    print("klid")
                finally:
                    print("zavírám dveře")


            def obchuzka(kroku):
                chodba(kroku)
                print("obchůzka hotová")


            for kroku in [2, 5]:
                try:
                    obchuzka(kroku)
                except Poplach as poplach:
                    print("poplach:", poplach)
        """), "klid\nzavírám dveře\nobchůzka hotová\nzavírám dveře\npoplach: stín",
        hints=[("Které řádky chyba při druhém průchodu přeskočí?", "Which lines does the error skip on the second pass?"),
               ("Funkce, která chybu nezachytí, u ní hned skončí. Jen finally ještě stihne svou práci.", "A function that does not catch the error ends right there. Only finally still gets its work done.")],
        similar=vzor(("Prasklá struna", "A broken string"), """
            class PrasklaStruna(Exception):
                pass

            def hraj():
                raise PrasklaStruna("struna E")

            try:
                hraj()
                print("píseň dohrála")
            except PrasklaStruna as chyba:
                print("ticho:", chyba)
            """, ("print za voláním hraj se přeskočí, řízení skočí do except. Vlastní chybu chytáš jménem její třídy.",
                  "The print after hraj is skipped, control jumps to except. You catch your own error by the name of its class.")))

    py.write("r9_q07", "chronicler", ("Napiš: chyba, která ví kde", "Write: an error that knows where"),
        ("Kronikář chce u nečitelné runy znát její místo. Zaveď vlastní výjimku ChybaRuny. Funkce precti vrátí text převedený na malá písmena. U prvního znaku, který není písmeno ani mezera, ale vyhodí ChybaRuny se zprávou „ZNAK na místě N“, třeba „# na místě 3“. Místa se počítají od 0. Funkci kronika neměň.",
         "The chronicler wants to know the place of an illegible rune. Introduce your own exception ChybaRuny. The function precti returns the text in small letters. At the first character that is neither a letter nor a space it raises ChybaRuny instead, with the message “CHARACTER na místě N”, for example “# na místě 3”. Places count from 0. Do not change the function kronika."),
        entry="kronika",
        starter=code("""
            def precti(text):
                pass


            def kronika(text):
                try:
                    return precti(text)
                except ChybaRuny as chyba:
                    return ["nečitelné", str(chyba)]
        """),
        solution=code("""
            class ChybaRuny(Exception):
                pass


            def precti(text):
                for pozice, runa in enumerate(text):
                    if not runa.isalpha() and runa != " ":
                        raise ChybaRuny(f"{runa} na místě {pozice}")
                return text.lower()


            def kronika(text):
                try:
                    return precti(text)
                except ChybaRuny as chyba:
                    return ["nečitelné", str(chyba)]
        """),
        tests=[show(["Rok Hada"], "rok hada"), show(["Rok#1"], ["nečitelné", "# na místě 3"]), hide([""], "", "prázdný text"), hide(["?dub!"], ["nečitelné", "? na místě 0"], "první ze dvou chyb"),
               hide(["Stará Věž 7"], ["nečitelné", "7 na místě 10"], "číslice na konci")],
        hints=[("Kronika čte jen zprávu výjimky. Které dva údaje do ní musíš dostat?", "Kronika only reads the message of the exception. Which two values must you get into it?"),
               ("Vlastní výjimce stačí předek Exception a prázdné tělo. enumerate ti dá pozici i znak najednou a znak.isalpha() řekne, zda je to písmeno, i s háčkem nebo čárkou.", "Your own exception only needs the parent Exception and an empty body. enumerate gives you position and character together and znak.isalpha() tells whether it is a letter, accented ones included.")],
        similar=vzor(("Málo zlata", "Not enough gold"), """
            class MaloZlata(Exception):
                pass

            def kup(zlato, cena):
                if zlato < cena:
                    raise MaloZlata(f"chybí {cena - zlato} zl")
                return zlato - cena

            try:
                kup(3, 10)
            except MaloZlata as chyba:
                print("Nejde to:", chyba)
            """, ("Zpráva se skládá až ve chvíli, kdy je známo, kolik chybí. Volající ji přečte z chyby.",
                  "The message is built when the missing amount is known. The caller reads it from the error.")))

    py.modify("r9_q08", "keeper", ("Uprav: svíce, která má zhasnout", "Modify: a candle that must go out"),
        ("Strážce vede deník obřadu. Funkce obrad zapíše „zapálit“, provede kroky a zapíše „zhasnout“. Krok „chyba“ vyhodí RuntimeError a svíce pak zůstane hořet. Uprav obrad, aby se „zhasnout“ zapsalo vždycky. Chybu přitom nezachytávej, musí doletět až do funkce denik.",
         "The Keeper keeps a log of the ritual. The function obrad writes “zapálit”, performs the steps and writes “zhasnout”. The step “chyba” raises a RuntimeError and the candle then stays lit. Change obrad so that “zhasnout” is always written. Do not catch the error there, it must reach the function denik."),
        entry="denik",
        starter=code("""
            def obrad(kroky, zapis):
                zapis.append("zapálit")
                for krok in kroky:
                    if krok == "chyba":
                        raise RuntimeError("obřad selhal")
                    zapis.append(krok)
                zapis.append("zhasnout")


            def denik(kroky):
                zapis = []
                try:
                    obrad(kroky, zapis)
                except RuntimeError as chyba:
                    zapis.append(str(chyba))
                return zapis
        """),
        solution=code("""
            def obrad(kroky, zapis):
                zapis.append("zapálit")
                try:
                    for krok in kroky:
                        if krok == "chyba":
                            raise RuntimeError("obřad selhal")
                        zapis.append(krok)
                finally:
                    zapis.append("zhasnout")


            def denik(kroky):
                zapis = []
                try:
                    obrad(kroky, zapis)
                except RuntimeError as chyba:
                    zapis.append(str(chyba))
                return zapis
        """),
        tests=[show([["zpěv", "chyba", "ticho"]], ["zapálit", "zpěv", "zhasnout", "obřad selhal"]), show([["zpěv"]], ["zapálit", "zpěv", "zhasnout"]),
               hide([[]], ["zapálit", "zhasnout"], "žádný krok"), hide([["chyba"]], ["zapálit", "zhasnout", "obřad selhal"], "chyba hned na začátku")],
        hints=[("Který blok proběhne při úspěchu i při chybě?", "Which block runs on success as well as on an error?"),
               ("try smí mít jen finally bez except. Chyba pak po úklidu letí dál.", "try may have just a finally without except. The error then flies on after the cleanup.")],
        similar=vzor(("Půjčený klíč", "A borrowed key"), """
            def otevri(zapis):
                zapis.append("půjčit klíč")
                try:
                    raise RuntimeError("zámek drhne")
                finally:
                    zapis.append("vrátit klíč")

            zapis = []
            try:
                otevri(zapis)
            except RuntimeError:
                zapis.append("zavolat kováře")
            print(zapis)
            """, ("Klíč se vrátí dřív, než chyba dorazí k volajícímu.", "The key is returned before the error reaches the caller.")))

    py.fix("r9_q09", "debugger", ("Oprav: poplach, který nikdo neslyšel", "Fix: the alarm nobody heard"),
        ("Ladička má funkci over, která má u síly nad limit vyhodit Pretizeni. Funkce mereni pak vrátí text chyby, jinak „v pořádku“. Teď je v pořádku úplně všechno. Chyba je jen na jednom řádku.",
         "The debugger has a function over that should raise Pretizeni when the power is above the limit. The function mereni then returns the text of the error, otherwise “v pořádku”. Right now absolutely everything is fine. The mistake is on a single line."),
        entry="mereni",
        starter=code("""
            class Pretizeni(Exception):
                pass


            def over(sila, limit):
                if sila > limit:
                    Pretizeni(f"síla {sila} je nad limitem {limit}")


            def mereni(sila, limit):
                try:
                    over(sila, limit)
                except Pretizeni as chyba:
                    return str(chyba)
                return "v pořádku"
        """),
        solution=code("""
            class Pretizeni(Exception):
                pass


            def over(sila, limit):
                if sila > limit:
                    raise Pretizeni(f"síla {sila} je nad limitem {limit}")


            def mereni(sila, limit):
                try:
                    over(sila, limit)
                except Pretizeni as chyba:
                    return str(chyba)
                return "v pořádku"
        """),
        tests=[show([12, 10], "síla 12 je nad limitem 10"), show([4, 10], "v pořádku"), hide([10, 10], "v pořádku", "přesně na limitu"), hide([1, 0], "síla 1 je nad limitem 0")],
        hints=[("Co se stane s objektem výjimky, který jen vytvoříš?", "What happens to an exception object that you merely create?"),
               ("Zápis jména třídy se závorkou udělá obyčejný objekt. Vyhodí ho až klíčové slovo.", "The class name with parentheses makes an ordinary object. Only a keyword throws it.")],
        similar=vzor(("Prázdná studna", "The empty well"), """
            class PrazdnaStudna(Exception):
                pass

            def naber(litry):
                if litry == 0:
                    raise PrazdnaStudna("voda došla")
                return litry - 1

            try:
                naber(0)
            except PrazdnaStudna as chyba:
                print(chyba)
            """, ("Bez raise by výjimka vznikla a hned zmizela, naber by v klidu pokračovala.",
                  "Without raise the exception would be created and vanish at once and naber would calmly go on.")))

    py.write("r9_q10", "sentinel", ("Napiš: hlášení z obchůzky", "Write: the patrol report"),
        ("Hlídka píše záznamy jako „místo:kroky“, například „věž:120“. Vrať slovník s klíči prumer (průměr kroků z platných záznamů, bez platného záznamu None) a chyby (seznam čísel vadných záznamů od 1). Záznam je vadný, když nemá právě jednu dvojtečku, chybí mu název místa, kroky nejsou celé číslo nebo jsou záporné. Nula kroků platí. Vadný záznam ohlas uvnitř programu vlastní výjimkou. Zbytek návrhu je na tobě.",
         "The patrol writes records as “place:steps”, for example “věž:120”. Return a dictionary with the keys prumer (the average steps of valid records, None without a valid one) and chyby (a list of the numbers of bad records, counted from 1). A record is bad when it does not have exactly one colon, the place name is missing, the steps are not a whole number or are negative. Zero steps are valid. Report a bad record inside the program with your own exception. The rest of the design is up to you."),
        entry="hlaseni",
        starter=code("""
            def hlaseni(zaznamy):
                pass
        """),
        solution=code("""
            class ChybnyZaznam(Exception):
                pass


            def kroky_ze_zaznamu(zaznam):
                casti = zaznam.split(":")
                if len(casti) != 2 or not casti[0].strip():
                    raise ChybnyZaznam(zaznam)
                try:
                    kroky = int(casti[1])
                except ValueError:
                    raise ChybnyZaznam(zaznam)
                if kroky < 0:
                    raise ChybnyZaznam(zaznam)
                return kroky


            def hlaseni(zaznamy):
                platne = []
                chyby = []
                for cislo, zaznam in enumerate(zaznamy, start=1):
                    try:
                        platne.append(kroky_ze_zaznamu(zaznam))
                    except ChybnyZaznam:
                        chyby.append(cislo)
                prumer = sum(platne) / len(platne) if platne else None
                return {"prumer": prumer, "chyby": chyby}
        """),
        tests=[show([["věž:120", "most:80"]], {"prumer": 100, "chyby": []}), show([["věž:10", "most", "sklep:x"]], {"prumer": 10, "chyby": [2, 3]}),
               hide([[]], {"prumer": None, "chyby": []}, "žádný záznam"), hide([["a:1:2", "b:-5", ":7"]], {"prumer": None, "chyby": [1, 2, 3]}, "samé vadné záznamy"),
               hide([["věž:0", "most:5"]], {"prumer": 2.5, "chyby": []}, "nula kroků platí")],
        uses=[rule(r"\bclass\s+\w+\s*\(\s*\w*(?:Exception|Error)\s*\)", "Zaveď vlastní třídu výjimky.", "Introduce your own exception class."),
              rule(r"\braise\b", "Vadný záznam ohlas pomocí raise.", "Report a bad record with raise.")],
        hints=[("Odděl čtení jednoho záznamu od počítání celého hlášení.", "Separate reading a single record from computing the whole report."),
               ("Funkce pro jeden záznam vrátí kroky, nebo vyhodí tvou výjimku, ať byl důvod jakýkoli. Cyklus pak chytá jen ji a čísla od 1 mu dá enumerate(zaznamy, start=1).", "The function for one record returns the steps or raises your exception whatever the reason. The loop then catches only that and enumerate(zaznamy, start=1) gives it numbers from 1.")],
        similar=vzor(("Kontrola lístků", "Checking tickets"), """
            class NeplatnyListek(Exception):
                pass

            def cena(listek):
                try:
                    hodnota = int(listek)
                except ValueError:
                    raise NeplatnyListek(listek)
                if hodnota == 0:
                    raise NeplatnyListek(listek)
                return hodnota

            trzba = 0
            for listek in ["5", "?", "0", "7"]:
                try:
                    trzba += cena(listek)
                except NeplatnyListek as chyba:
                    print("neplatný:", chyba)
            print(trzba)
            """, ("Dva různé důvody končí stejnou výjimkou, takže volajícímu stačí jediné except.",
                  "Two different reasons end in the same exception, so the caller needs a single except.")))

    py.hack("r9_q11", "keeper", ("Cvičný hack: líná pojistka", "Practice hack: the lazy safeguard"),
        ("Strážcova past má pojistku. Když se spustí, vyhodí výjimku a zásah se vynuluje. Podmínka ji ale nikdy nespustí. Změň jen řádek s [EDIT].",
         "The Keeper's trap has a safeguard. When it triggers, it raises an exception and the hit drops to zero. The condition never triggers it though. Change only the [EDIT] line."),
        "past",
        code("""
            def past(t, strazce):
                sila = 13
                try:
                    if sila > 99:   # [EDIT]
                        raise ValueError("pojistka")
                except ValueError:
                    sila = 0
                return {"hit": True, "damage": sila, "element": Element.SHADOW, "target": t}
        """),
        code("""
            def past(t, strazce):
                sila = 13
                try:
                    if sila < 99:   # [EDIT]
                        raise ValueError("pojistka")
                except ValueError:
                    sila = 0
                return {"hit": True, "damage": sila, "element": Element.SHADOW, "target": t}
        """), points=1,
        hints=[("Jakou hodnotu má sila, když se podmínka vyhodnocuje?", "What value does sila have when the condition is evaluated?"),
               ("Podmínka musí pro tuto hodnotu platit, stačí na to jediná změna.", "The condition must hold for that value, a single change is enough.")])

    py.concepts({
        "r9_d1": ["exceptions"],
        "r9_q01": ["exceptions", "functions"],
        "r9_q02": ["exceptions", "loops"],
        "r9_q03": ["exceptions", "conditions"],
        "r9_q04": ["exceptions", "arrays"],
        "r9_q05": ["exceptions"],
        "r9_q06": ["py_own_errors", "exceptions"],
        "r9_q07": ["py_own_errors", "string"],
        "r9_q08": ["exceptions"],
        "r9_q09": ["py_own_errors", "exceptions"],
        "r9_q10": ["py_own_errors", "exceptions", "py_records"],
        "r9_q11": ["exceptions", "conditions"],
    })
