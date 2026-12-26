"""Python, oblast 11: Město Funkčních Cechů. Pomocné funkce, moduly a import, hlavní funkce a typové anotace.

Úkoly s více moduly mají v jednom textu soubory oddělené řádky „// ===== soubor: jméno.py =====“ (docs/LANGUAGES.md).
"""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def projekt(**moduly):
    """Moduly jako jeden text. Jméno argumentu je jméno souboru bez přípony."""
    return "".join("// ===== soubor: %s.py =====\n%s" % (jmeno, code(obsah)) for jmeno, obsah in moduly.items())


SOUBORY = (" Soubory v editoru oddělují řádky se slovem soubor, ty nech, jak jsou.",
           " Files in the editor are separated by lines with the word soubor, leave those as they are.")


def fill(py):
    py.modify("r11_q01", "notary", ("Uprav: clo na třech místech", "Modify: duty in three places"),
        ("Notářka počítá clo ze sukna, vína a soli. Každé zboží se dnes daní 10 %, nad 100 zl 15 %, vždy zaokrouhleno dolů. Rada to mění: zboží do 20 zl včetně je bez cla. Pravidlo je v kódu třikrát, proto ho nejdřív přesuň do jedné pomocné funkce a změnu udělej jen tam.",
         "The notary computes duty on cloth, wine and salt. Each kind of goods is taxed 10 %, above 100 zl 15 %, always rounded down. The council is changing that: goods up to and including 20 zl are free of duty. The rule is in the code three times, so first move it to one helper function and make the change only there."),
        entry="clo",
        starter=code("""
            def clo(sukno, vino, sul):
                if sukno > 100:
                    clo_sukna = sukno * 15 // 100
                else:
                    clo_sukna = sukno * 10 // 100
                if vino > 100:
                    clo_vina = vino * 15 // 100
                else:
                    clo_vina = vino * 10 // 100
                if sul > 100:
                    clo_soli = sul * 15 // 100
                else:
                    clo_soli = sul * 10 // 100
                return clo_sukna + clo_vina + clo_soli
        """),
        solution=code("""
            def clo_za(hodnota):
                if hodnota <= 20:
                    return 0
                if hodnota > 100:
                    return hodnota * 15 // 100
                return hodnota * 10 // 100


            def clo(sukno, vino, sul):
                return clo_za(sukno) + clo_za(vino) + clo_za(sul)
        """),
        tests=[show([200, 50, 10], 35), show([20, 20, 20], 0, "přesně 20"), hide([21, 100, 101], 27, "těsně nad hranicemi"), hide([0, 0, 0], 0, "žádné zboží"),
               hide([10, 10, 300], 45), hide([19, 129, 39], 22, "zaokrouhlení každého zboží zvlášť")],
        hints=[("Čím se od sebe tři opakované kusy kódu opravdu liší?", "What really differs between the three repeated pieces of code?"),
               ("Co se liší, bude parametr. Pomocná funkce vrátí clo jednoho zboží a hlavní funkce jen sečte tři výsledky.", "What differs becomes a parameter. The helper returns the duty of one kind of goods and the main function only adds three results.")],
        similar=vzor(("Porce pro tři stoly", "Portions for three tables"), """
            def porce(hostu):
                return hostu + 1 if hostu > 0 else 0

            def kuchyne(prvni, druhy, treti):
                return porce(prvni) + porce(druhy) + porce(treti)

            print(kuchyne(4, 0, 2))
            """, ("Pravidlo „jedna porce navíc, ale ne pro prázdný stůl“ je na jediném místě. Výsledek je 5 + 0 + 3.",
                  "The rule “one extra portion, but not for an empty table” lives in a single place. The result is 5 + 0 + 3.")))

    py.fix("r11_q02", "watchman", ("Oprav: brána ve vedlejším cechu", "Fix: the gate in the guild next door"),
        ("Strážný si pravidlo otevírání brány dal do modulu brana.py a v main.py ho importuje. Program přesto spadne s NameError. Brána je otevřená od 6 hodin a zavírá se ve 22. Oprav main.py, modul brana.py je v pořádku." + SOUBORY[0],
         "The watchman put the rule for opening the gate in the module brana.py and imports it in main.py. The program still crashes with a NameError. The gate opens at 6 and closes at 22. Fix main.py, the module brana.py is fine." + SOUBORY[1]),
        entry="hlaseni",
        starter=projekt(main="""
            import brana


            def hlaseni(hodina):
                if je_otevreno(hodina):
                    return "brána je otevřená"
                return f"zavřeno, otevře se v {brana.OTEVIRA}"
        """, brana="""
            OTEVIRA = 6
            ZAVIRA = 22


            def je_otevreno(hodina):
                return OTEVIRA <= hodina < ZAVIRA
        """),
        solution=projekt(main="""
            import brana


            def hlaseni(hodina):
                if brana.je_otevreno(hodina):
                    return "brána je otevřená"
                return f"zavřeno, otevře se v {brana.OTEVIRA}"
        """, brana="""
            OTEVIRA = 6
            ZAVIRA = 22


            def je_otevreno(hodina):
                return OTEVIRA <= hodina < ZAVIRA
        """),
        tests=[show([12], "brána je otevřená"), show([23], "zavřeno, otevře se v 6"), hide([6], "brána je otevřená", "přesně při otevření"),
               hide([22], "zavřeno, otevře se v 6", "přesně při zavření"), hide([0], "zavřeno, otevře se v 6")],
        hints=[("Které jméno do main.py přinese samotné import brana?", "Which name does a plain import brana bring into main.py?"),
               ("Porovnej volání funkce s tím, jak se o kus níž čte konstanta. Druhá možnost je from modul import jméno.", "Compare the function call with how the constant is read a little lower. Another way is from module import name.")],
        similar=vzor(("Odmocnina z knihovny", "A square root from the library"), """
            import math
            from math import floor

            print(math.sqrt(49))
            print(floor(3.8))
            """, ("Po import math píšeš jméno modulu a tečku. from math import floor přinese rovnou jméno floor.",
                  "After import math you write the module name and a dot. from math import floor brings the name floor directly.")))

    py.write("r11_q03", "surveyor", ("Napiš: modul pozemky", "Write: the module pozemky"),
        ("Zeměměřička má main.py hotový, chybí mu modul pozemky.py. Podle toho, jak main.py modul používá, dopiš konstantu CENA_METRU s hodnotou 3 a funkce vymera(sirka, delka) a plot(sirka, delka). Výměra je obsah obdélníku, plot jeho obvod krát cena metru. Pro rozměr 0 nebo menší vyhodí vymera ValueError se zprávou „neplatný rozměr“. Soubor main.py neměň." + SOUBORY[0],
         "The surveyor has main.py finished, but its module pozemky.py is missing. Judging by how main.py uses the module, write the constant CENA_METRU with the value 3 and the functions vymera(sirka, delka) and plot(sirka, delka). vymera is the area of the rectangle, plot its perimeter times the price of a metre. For a dimension of 0 or less vymera raises a ValueError with the message “neplatný rozměr”. Do not change main.py." + SOUBORY[1]),
        entry="posudek",
        starter=projekt(main="""
            import pozemky


            def posudek(sirka, delka):
                try:
                    plocha = pozemky.vymera(sirka, delka)
                except ValueError as chyba:
                    return str(chyba)
                cena = pozemky.plot(sirka, delka)
                return f"výměra {plocha}, plot {cena} zl ({pozemky.CENA_METRU} zl za metr)"
        """, pozemky="""
            # Sem patří konstanta a dvě funkce.
        """),
        solution=projekt(main="""
            import pozemky


            def posudek(sirka, delka):
                try:
                    plocha = pozemky.vymera(sirka, delka)
                except ValueError as chyba:
                    return str(chyba)
                cena = pozemky.plot(sirka, delka)
                return f"výměra {plocha}, plot {cena} zl ({pozemky.CENA_METRU} zl za metr)"
        """, pozemky="""
            CENA_METRU = 3


            def vymera(sirka, delka):
                if sirka <= 0 or delka <= 0:
                    raise ValueError("neplatný rozměr")
                return sirka * delka


            def plot(sirka, delka):
                return 2 * (sirka + delka) * CENA_METRU
        """),
        tests=[show([4, 5], "výměra 20, plot 54 zl (3 zl za metr)"), show([0, 9], "neplatný rozměr"), hide([1, 1], "výměra 1, plot 12 zl (3 zl za metr)"),
               hide([7, -2], "neplatný rozměr", "záporná délka"), hide([10, 3], "výměra 30, plot 78 zl (3 zl za metr)")],
        hints=[("Projdi main.py a vypiš si všechno, co stojí za pozemky a tečkou.", "Go through main.py and list everything that stands after pozemky and a dot."),
               ("Modul je obyčejný soubor s funkcemi a proměnnými na nejvyšší úrovni. Uvnitř něj už jméno modulu nepíšeš.", "A module is an ordinary file with functions and variables at the top level. Inside it you no longer write the module name.")],
        similar=vzor(("Dva soubory vedle sebe", "Two files side by side"), """
            # soubor pece.py
            TEPLOTA = 220

            def peceni(bochniku):
                return 30 + 5 * bochniku

            # v main.py by stálo:
            #     import pece
            #     print(pece.TEPLOTA, pece.peceni(4))
            print(TEPLOTA, peceni(4))
            """, ("Uvnitř modulu se jména používají přímo, z jiného souboru přes jméno modulu.",
                  "Inside the module names are used directly, from another file through the module name.")))

    py.program("r11_q04", "watchman", ("Napiš: noční služby", "Write: the night shifts"),
        ("Na vstupu jsou až do konce řádky „jméno od do“, hodiny jsou celá čísla 0 až 23. Služba smí přejít přes půlnoc: od 22 do 6 je 8 hodin. Stejné od a do znamená celý den, tedy 24 hodin. Pro každou službu vypiš „jméno: N h“, na konec „Celkem: N h“ a „Nejdelší: jméno“ (při shodě první). Bez služeb vypiš jen „Celkem: 0 h“. Prázdné řádky přeskoč. Program rozděl na funkce a spouštěj ho z funkce main jen tehdy, když soubor běží jako hlavní.",
         "Until the end the input holds lines “name from to”, hours are whole numbers 0 to 23. A shift may cross midnight: from 22 to 6 is 8 hours. Equal from and to mean a whole day, 24 hours. For each shift print “name: N h”, at the end “Celkem: N h” and “Nejdelší: name” (the first one on a tie). Without shifts print only “Celkem: 0 h”. Skip empty lines. Split the program into functions and start it from a function main only when the file runs as the main one."),
        starter=code("""
            # Rozděl práci: čtení vstupu, délka služby, výpis.
        """),
        solution=code("""
            def delka_sluzby(od, do):
                hodin = (do - od) % 24
                return hodin if hodin > 0 else 24


            def precti_sluzby():
                sluzby = []
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        return sluzby
                    if radek.strip():
                        jmeno, od, do = radek.split()
                        sluzby.append((jmeno, delka_sluzby(int(od), int(do))))


            def main():
                sluzby = precti_sluzby()
                for jmeno, hodin in sluzby:
                    print(f"{jmeno}: {hodin} h")
                print(f"Celkem: {sum(hodin for jmeno, hodin in sluzby)} h")
                if sluzby:
                    jmeno, hodin = max(sluzby, key=lambda sluzba: sluzba[1])
                    print("Nejdelší:", jmeno)


            if __name__ == "__main__":
                main()
        """),
        tests=[io("Ota 8 12\nIva 22 6\n", "Ota: 4 h\nIva: 8 h\nCelkem: 12 h\nNejdelší: Iva\n"), io("Jan 5 5\n", "Jan: 24 h\nCelkem: 24 h\nNejdelší: Jan\n"),
               io("", "Celkem: 0 h\n", False), io("Bo 0 23\n\nEva 23 0\nAda 1 0", "Bo: 23 h\nEva: 1 h\nAda: 23 h\nCelkem: 47 h\nNejdelší: Bo\n", False)],
        uses=[rule(r"\bif\s+__name__\s*==", "Spuštění dej pod podmínku s __name__.", "Put the start under a condition with __name__."),
              rule(r"(?s)\bdef\s.*\bdef\s", "Rozděl program aspoň do dvou funkcí.", "Split the program into at least two functions.")],
        hints=[("Která část úlohy jde vyzkoušet jedním číslem bez vstupu a výpisu?", "Which part of the task can be tried with a single number, without input and output?"),
               ("Délka služby je samostatná funkce, přechod přes půlnoc vyřeší zbytek po dělení 24. main pak jen spojí čtení, výpočet a výpis.", "The length of a shift is a function of its own, the remainder after dividing by 24 handles midnight. main then only connects reading, computing and printing.")],
        similar=vzor(("Kostra programu", "The skeleton of a program"), """
            def druha_mocnina(cislo):
                return cislo * cislo

            def main():
                for cislo in [2, 5]:
                    print(druha_mocnina(cislo))

            if __name__ == "__main__":
                main()
            """, ("Při přímém spuštění má __name__ hodnotu \"__main__\". Při importu z jiného souboru by se main nespustila.",
                  "When run directly, __name__ holds \"__main__\". When imported from another file, main would not start.")))

    py.fix("r11_q05", "notary", ("Oprav: obálka bez adresy", "Fix: an envelope with no address"),
        ("Notářka píše obálky. Anotace u najdi_ulici slibuje str | None, tedy ulici, nebo None pro neznámého člověka. Funkce obalka s druhou možností nepočítá a spadne. Pro neznámého má vrátit „jméno, adresa neznámá“. Anotace zůstanou, jak jsou.",
         "The notary writes envelopes. The annotation of najdi_ulici promises str | None, a street or None for an unknown person. The function obalka does not expect the second case and crashes. For an unknown person it should return “name, adresa neznámá”. The annotations stay as they are."),
        entry="obalka",
        starter=code("""
            def najdi_ulici(adresar: dict[str, str], jmeno: str) -> str | None:
                return adresar.get(jmeno)


            def obalka(adresar: dict[str, str], jmeno: str) -> str:
                ulice = najdi_ulici(adresar, jmeno)
                return f"{jmeno}, {ulice.upper()}"
        """),
        solution=code("""
            def najdi_ulici(adresar: dict[str, str], jmeno: str) -> str | None:
                return adresar.get(jmeno)


            def obalka(adresar: dict[str, str], jmeno: str) -> str:
                ulice = najdi_ulici(adresar, jmeno)
                if ulice is None:
                    return f"{jmeno}, adresa neznámá"
                return f"{jmeno}, {ulice.upper()}"
        """),
        tests=[show([{"Iva": "Rybná 4"}, "Iva"], "Iva, RYBNÁ 4"), show([{"Iva": "Rybná 4"}, "Ota"], "Ota, adresa neznámá"), hide([{}, "Jan"], "Jan, adresa neznámá", "prázdný adresář"),
               hide([{"Bo": "Úzká 1", "Eva": "Dlouhá 9"}, "Eva"], "Eva, DLOUHÁ 9")],
        hints=[("Co všechno může podle anotace přijít z najdi_ulici?", "According to the annotation, what can come out of najdi_ulici?"),
               ("Anotace nic nekontroluje, jen slibuje. Když slibuje i None, musí ho volající vyřídit dřív, než použije metodu textu.", "An annotation checks nothing, it only promises. If it promises None as well, the caller must deal with it before using a text method.")],
        similar=vzor(("Nejstarší člen cechu", "The oldest guild member"), """
            def nejstarsi(cech: dict[str, int]) -> str | None:
                if not cech:
                    return None
                return max(cech, key=lambda jmeno: cech[jmeno])

            jmeno = nejstarsi({})
            if jmeno is None:
                print("cech je prázdný")
            else:
                print(jmeno.upper())
            """, ("Návratový typ str | None upozorní každého, kdo funkci volá, že má obě možnosti ošetřit.",
                  "The return type str | None warns everyone who calls the function to handle both cases.")))

    py.predict("r11_q06", "bridgekeeper", ("Předpověz: pilíř se staví jednou", "Predict: the pillar is built once"),
        ("Mostař má dva soubory. Import spustí příkazy modulu shora dolů, ale jen poprvé. Proměnná __name__ je v hlavním souboru \"__main__\", v importovaném modulu jeho jméno. Spouští se main.py. Co se vypíše?",
         "The bridgekeeper has two files. An import runs the statements of the module from top to bottom, but only the first time. The variable __name__ is \"__main__\" in the main file and the module's own name in an imported one. main.py is being run. What gets printed?"),
        projekt(main="""
            import pilir
            from pilir import nosnost

            print("začátek", __name__)
            print(nosnost(3))
            print(pilir.nosnost(1))
        """, pilir="""
            print("stavím", __name__)


            def nosnost(kamenu):
                return kamenu * 4


            if __name__ == "__main__":
                print("zkouška pilíře")
        """), "stavím pilir\nzačátek __main__\n12\n4",
        hints=[("Kdy se spustí první print modulu pilir a kolikrát?", "When does the first print of the module pilir run and how many times?"),
               ("Nejdřív proběhne import, teprve potom další řádky main.py. Podmínka v modulu platí jen při jeho přímém spuštění.", "The import runs first, only then the following lines of main.py. The condition in the module holds only when it is run directly.")],
        similar=vzor(("Zkouška na konci souboru", "A check at the end of a file"), """
            def cena(kusu):
                return kusu * 6

            if __name__ == "__main__":
                print("zkouška:", cena(2))
            """, ("Spuštěný soubor zkoušku vypíše. Kdo si z něj funkci cena jen importuje, nic neuvidí.",
                  "Run directly, the file prints its check. Whoever only imports the function cena sees nothing.")))

    py.write("r11_q07", "bridgekeeper", ("Napiš: posudek pilířů", "Write: the pillar report"),
        ("Mostař má pilíře jako dvojice (jméno, nosnost) a váhu povozu. Napiš funkci posudek(pilire, vaha), která vrátí slovník s klíči drzi a praskne. Pod každým je abecedně seřazený seznam jmen, pilíř drží, když má nosnost aspoň jako váha. Oba klíče jsou ve výsledku vždycky. Hlavičku napiš celou i s anotacemi parametrů a návratové hodnoty.",
         "The bridgekeeper has pillars as pairs (name, load) and the weight of a wagon. Write the function posudek(pilire, vaha) that returns a dictionary with the keys drzi (holds) and praskne (cracks). Under each is an alphabetically sorted list of names, a pillar holds when its load is at least the weight. Both keys are always in the result. Write the whole header including annotations of the parameters and the return value."),
        entry="posudek",
        starter=code("""
            def posudek(pilire, vaha):
                pass
        """),
        solution=code("""
            def posudek(pilire: list[tuple[str, int]], vaha: int) -> dict[str, list[str]]:
                drzi = [jmeno for jmeno, nosnost in pilire if nosnost >= vaha]
                praskne = [jmeno for jmeno, nosnost in pilire if nosnost < vaha]
                return {"drzi": sorted(drzi), "praskne": sorted(praskne)}
        """),
        tests=[show([[["levý", 40], ["pravý", 15]], 20], {"drzi": ["levý"], "praskne": ["pravý"]}), show([[["b", 9], ["a", 9]], 9], {"drzi": ["a", "b"], "praskne": []}, "přesně váha"),
               hide([[], 5], {"drzi": [], "praskne": []}, "žádný pilíř"), hide([[["z", 1], ["k", 0], ["m", 2]], 3], {"drzi": [], "praskne": ["k", "m", "z"]})],
        uses=[rule(r"def\s+posudek\s*\(\s*pilire\s*:.+,\s*vaha\s*:.+\)\s*->", "Napiš typy obou parametrů i návratové hodnoty.", "Write the types of both parameters and of the return value.")],
        hints=[("Začni hlavičkou: z čeho se skládá seznam pilířů a co je pod klíči výsledku?", "Start with the header: what does the list of pillars consist of and what is under the keys of the result?"),
               ("Vnořené typy se píšou do hranatých závorek, například list[int]. Dvojice textu a čísla je tuple[str, int]. Typ výsledku stojí za šipkou před dvojtečkou.", "Nested types go in square brackets, for example list[int]. A pair of text and number is tuple[str, int]. The type of the result stands after an arrow before the colon.")],
        similar=vzor(("Typy pro kuchyni", "Types for the kitchen"), """
            def dochazi(zasoby: dict[str, int], hranice: int = 2) -> list[str]:
                return sorted(vec for vec, kusu in zasoby.items() if kusu < hranice)

            print(dochazi({"sůl": 1, "mouka": 5, "med": 0}))
            """, ("Anotace říká, že dovnitř jde slovník text na číslo a ven seznam textů. Výchozí hodnota stojí až za typem.",
                  "The annotation says a dictionary from text to number goes in and a list of texts comes out. The default value stands after the type.")))

    py.program("r11_boss", "mayor", ("Zkouška: městský výkaz", "Trial: the town report"),
        ("Starostka chce výkaz daní ze čtvrtí jako program z více modulů. Na vstupu jsou až do konce řádky „čtvrť;částka“, částka je celé nezáporné číslo. Stejná čtvrť může přijít víckrát, částky se sčítají. Prázdné řádky přeskoč, ostatní nečitelné jen počítej. Vypiš čtvrti podle abecedy (jméno vlevo na 12 znaků, částka vpravo na 8), potom „Celkem“ ve stejných sloupcích a „Nad průměrem: “ se jmény čtvrtí, které vybraly víc než průměr na čtvrť, oddělenými čárkou a mezerou, nebo pomlčkou, když žádná taková není. Bez platných dat vypiš místo výkazu „Žádná data“. Pokud byly nečitelné řádky, přidej nakonec „Vadných řádků: N“. Výpočty dej do modulu statistika.py, čtení a výpis do main.py." + SOUBORY[0],
         "The mayor wants a report of district taxes as a program of several modules. Until the end the input holds lines “district;amount”, the amount is a whole non-negative number. The same district may come several times, the amounts add up. Skip empty lines and only count the other illegible ones. Print the districts alphabetically (the name left in 12 characters, the amount right in 8), then “Celkem” in the same columns and “Nad průměrem: ” with the names of districts that collected more than the average per district, separated by a comma and a space, or a dash when there is none. Without valid data print “Žádná data” instead of the report. If there were illegible lines, finally add “Vadných řádků: N”. Put the calculations in the module statistika.py, reading and printing in main.py." + SOUBORY[1]),
        starter=projekt(main="""
            # Čtení vstupu a výpis.
        """, statistika="""
            # Výpočty bez vstupu a výpisu.
        """),
        solution=projekt(main="""
            from statistika import nad_prumerem, precti_zaznam, secti


            def precti_vstup() -> tuple[list[tuple[str, int]], int]:
                zaznamy = []
                vadnych = 0
                while True:
                    try:
                        radek = input()
                    except EOFError:
                        return zaznamy, vadnych
                    if not radek.strip():
                        continue
                    zaznam = precti_zaznam(radek)
                    if zaznam is None:
                        vadnych += 1
                    else:
                        zaznamy.append(zaznam)


            def vypis_vykaz(soucty: dict[str, int]) -> None:
                for ctvrt in sorted(soucty):
                    print(f"{ctvrt:<12}{soucty[ctvrt]:>8}")
                print(f"{'Celkem':<12}{sum(soucty.values()):>8}")
                print("Nad průměrem:", ", ".join(nad_prumerem(soucty)) or "-")


            def main() -> None:
                zaznamy, vadnych = precti_vstup()
                if zaznamy:
                    vypis_vykaz(secti(zaznamy))
                else:
                    print("Žádná data")
                if vadnych:
                    print("Vadných řádků:", vadnych)


            if __name__ == "__main__":
                main()
        """, statistika="""
            def precti_zaznam(radek: str) -> tuple[str, int] | None:
                casti = [cast.strip() for cast in radek.split(";")]
                if len(casti) != 2 or not casti[0] or not casti[1].isdigit():
                    return None
                return casti[0], int(casti[1])


            def secti(zaznamy: list[tuple[str, int]]) -> dict[str, int]:
                soucty = {}
                for ctvrt, castka in zaznamy:
                    soucty[ctvrt] = soucty.get(ctvrt, 0) + castka
                return soucty


            def nad_prumerem(soucty: dict[str, int]) -> list[str]:
                prumer = sum(soucty.values()) / len(soucty)
                return sorted(ctvrt for ctvrt, castka in soucty.items() if castka > prumer)
        """),
        tests=[io("Horní;30\nDolní;50\nHorní;40\n", "Dolní             50\nHorní             70\nCelkem           120\nNad průměrem: Horní\n"),
               io("Trh;8\nšpatně\nMost;-3\n", "Trh                8\nCelkem             8\nNad průměrem: -\nVadných řádků: 2\n"),
               io("", "Žádná data\n", False), io("nic\n;5\nA;1;2\n", "Žádná data\nVadných řádků: 3\n", False),
               io("C;9\n\nB;0\nA;9", "A                  9\nB                  0\nC                  9\nCelkem            18\nNad průměrem: A, C\n", False),
               io("Trh;0\nMost;0\n", "Most               0\nTrh                0\nCelkem             0\nNad průměrem: -\n", False)],
        uses=[rule(r"\bfrom\s+statistika\s+import\b|\bimport\s+statistika\b", "Výpočty importuj z modulu statistika.", "Import the calculations from the module statistika."),
              rule(r"\bdef\s", "Rozděl program na funkce.", "Split the program into functions.")],
        hints=[("Sepiš si otázky, na které program odpovídá: je řádek v pořádku, kolik vybrala čtvrť, kdo je nad průměrem. Každá je kandidát na funkci.", "List the questions the program answers: is the line fine, how much did a district collect, who is above the average. Each is a candidate for a function."),
               ("Do modulu statistika dej tři funkce, které nic nečtou ani nevypisují: precti_zaznam(radek) vrátí dvojici (čtvrť, částka), nebo None u vadného řádku, celé nezáporné číslo pozná isdigit. secti(zaznamy) vrátí slovník součtů a nad_prumerem(soucty) seřazená jména. V main.py pak čti do EOFError, počítej vadné řádky, a když máš data, vypiš čtvrti, řádek Celkem a jména spojená přes \", \".join.", "Put three functions in the module statistika that neither read nor print: precti_zaznam(radek) returns a pair (district, amount) or None for a bad line, isdigit recognises a whole non-negative number. secti(zaznamy) returns a dictionary of totals and nad_prumerem(soucty) the sorted names. In main.py read until EOFError, count the bad lines and, when there is data, print the districts, the line Celkem and the names joined with \", \".join.")],
        similar=vzor(("Známky z cvičení", "Practice marks"), """
            def precti(radek: str) -> tuple[str, int] | None:
                casti = radek.split()
                if len(casti) != 2 or not casti[1].isdigit():
                    return None
                return casti[0], int(casti[1])

            def nejlepsi(znamky: dict[str, int]) -> str:
                return min(znamky, key=lambda jmeno: znamky[jmeno])

            def main() -> None:
                znamky = {}
                for radek in ["Iva 2", "Ota", "Eva 1"]:
                    zaznam = precti(radek)
                    if zaznam is not None:
                        jmeno, znamka = zaznam
                        znamky[jmeno] = znamka
                print(nejlepsi(znamky))

            if __name__ == "__main__":
                main()
            """, ("Čtení řádku, výpočet a výpis jsou oddělené, takže každou část vyzkoušíš zvlášť. Výsledek je Eva.",
                  "Reading a line, computing and printing are separate, so each part can be tried on its own. The result is Eva.")))

    py.concepts({
        "r11_q01": ["py_helpers", "integer_division"],
        "r11_q02": ["py_modules"],
        "r11_q03": ["py_modules", "exceptions"],
        "r11_q04": ["py_helpers", "py_modules", "py_input", "modulo"],
        "r11_q05": ["py_typing", "py_aliases"],
        "r11_q06": ["py_modules"],
        "r11_q07": ["py_typing", "py_comprehensions", "py_dicts"],
        "r11_boss": ["py_helpers", "py_modules", "py_typing", "py_format"],
    })
