r"""Python, oblast 10: Brána Programů. Vstup až do konce, zarovnaný výpis, čtení a zápis souboru."""
from kit import code, hide, io, rule, show


def vzor(nazev, kod, proc):
    """Podobný vyřešený příklad."""
    return nazev, code(kod), proc


def fill(py):
    py.demo("r10_kovarna", "forgemaster", ("Ukázka: program a jeho vstup", "Demo: a program and its input"),
        ("Od Brány píšeš celé programy. Běží shora dolů, čtou řádky funkcí input() a výsledek vypisují. input() vrací vždycky text. Když už žádný řádek není, vyhodí EOFError. Spusť ukázku bez vstupu a sleduj, co se stane.",
         "From the Gate on you write whole programs. They run from top to bottom, read lines with input() and print the result. input() always returns text. When there is no line left, it raises EOFError. Run the demo without input and watch what happens."),
        code("""
            print("Výheň hoří.")
            kladiv = 3
            print("Kladiv na stole:", kladiv)

            precteno = 0
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                precteno += 1
                print("Na vstupu bylo:", radek)

            print("Konec vstupu, řádků:", precteno)
        """))

    py.program("r10_q01", "courier", ("Napiš: účet za zásilku", "Write: the parcel bill"),
        ("Kurýr ti nadiktuje tři řádky: příjemce, počet balíků a cenu za jeden balík (celá čísla). Vypiš „Komu: příjemce“ a pod to „Zaplatit: N zl“. Při méně než 10 balících se připočítává 5 zl za cestu. Za nula balíků se neplatí nic.",
         "The courier dictates three lines: the recipient, the number of parcels and the price per parcel (whole numbers). Print “Komu: recipient” and below it “Zaplatit: N zl”. With fewer than 10 parcels add 5 zl for the trip. Zero parcels cost nothing."),
        starter=code("""
            # Přečti tři řádky a vypiš účet.
        """),
        solution=code("""
            prijemce = input()
            baliku = int(input())
            cena = int(input())

            celkem = baliku * cena
            if 0 < baliku < 10:
                celkem += 5
            print("Komu:", prijemce)
            print(f"Zaplatit: {celkem} zl")
        """),
        tests=[io("Ada\n3\n7\n", "Komu: Ada\nZaplatit: 26 zl\n"), io("Jan Kos\n10\n4\n", "Komu: Jan Kos\nZaplatit: 40 zl\n"),
               io("Iva\n0\n9\n", "Komu: Iva\nZaplatit: 0 zl\n", False), io("Ota\n9\n1", "Komu: Ota\nZaplatit: 14 zl\n", False)],
        hints=[("Který ze tří řádků zůstane textem a se kterými budeš počítat?", "Which of the three lines stays text and which will you calculate with?"),
               ("int kolem input převede řádek na číslo. Příplatek platí jen pro počet od 1 do 9.", "int around input turns the line into a number. The surcharge applies only to counts from 1 to 9.")],
        similar=vzor(("Nocleh v hostinci", "A night at the inn"), """
            host = "Ota"
            noci = int("3")
            cena = noci * 8
            if noci >= 3:
                cena -= 4
            print(f"{host}: {cena} zl")
            """, ("Místo textu \"3\" by v programu stálo input(). Bez int by násobení text jen opakovalo.",
                  "In a program input() would stand in place of the text \"3\". Without int the multiplication would only repeat the text.")))

    py.program("r10_q02", "linker", ("Napiš: řetěz neznámé délky", "Write: a chain of unknown length"),
        ("Spojovač sype na stůl články s čísly. Na každém řádku jich může být libovolně mnoho, oddělených mezerami, i žádný. Kolik řádků přijde, nevíš, čti až do konce vstupu. Vypiš „Článků: N“, „Součet: S“ a „Největší: M“. Bez článků je na třetím řádku „Největší: -“.",
         "The linker pours numbered links on the table. Each line may hold any number of them separated by spaces, even none. You do not know how many lines will come, so read until the end of input. Print “Článků: N”, “Součet: S” and “Největší: M”. Without links the third line is “Největší: -”."),
        starter=code("""
            # Čti řádky, dokud vstup neskončí.
        """),
        solution=code("""
            clanky = []
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                for text in radek.split():
                    clanky.append(int(text))

            print("Článků:", len(clanky))
            print("Součet:", sum(clanky))
            if clanky:
                print("Největší:", max(clanky))
            else:
                print("Největší: -")
        """),
        tests=[io("3 8\n5\n", "Článků: 3\nSoučet: 16\nNejvětší: 8\n"), io("", "Článků: 0\nSoučet: 0\nNejvětší: -\n"),
               io("-4\n\n  -9   -2\n", "Článků: 3\nSoučet: -15\nNejvětší: -2\n", False), io("7", "Článků: 1\nSoučet: 7\nNejvětší: 7\n", False), io("0\n\n", "Článků: 1\nSoučet: 0\nNejvětší: 0\n", False)],
        hints=[("Jak poznáš, že další řádek nepřijde?", "How do you learn that no further line is coming?"),
               ("input na konci vstupu vyhodí EOFError a tím můžeš cyklus ukončit. split bez argumentu si poradí s mezerami i s prázdným řádkem.", "At the end of input input raises EOFError, which can end the loop. split without an argument copes with spaces and an empty line.")],
        similar=vzor(("Kolik je na vstupu slov", "How many words are in the input"), """
            slov = 0
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                slov += len(radek.split())
            print("Slov:", slov)
            """, ("V bloku try je jen čtení. Zpracování řádku stojí až za ním, takže except nezakryje jinou chybu.",
                  "The try block holds only the reading. The line is processed after it, so except cannot hide a different error.")))

    py.fix("r10_q03", "translator", ("Oprav: rozházený ceník", "Fix: the ragged price list"),
        ("Tlumočnice píše ceník do dvou sloupců. Název má být zarovnaný vlevo na 10 znaků a cena vpravo na 8 znaků, vždy se dvěma desetinnými místy. Sloupec cen teď desetinná místa vypisuje pokaždé jinak. Oprav formát.",
         "The interpreter writes a price list in two columns. The name should be aligned left in 10 characters and the price right in 8 characters, always with two decimal places. The price column now shows a different number of decimals each time. Fix the format."),
        entry="radek_ceniku",
        starter=code("""
            def radek_ceniku(zbozi, cena):
                return f"{zbozi:<10}{cena:>8}"
        """),
        solution=code("""
            def radek_ceniku(zbozi, cena):
                return f"{zbozi:<10}{cena:>8.2f}"
        """),
        tests=[show(["chléb", 12.5], "chléb        12.50"), show(["sůl", 3], "sůl           3.00"), hide(["koření", 0.125], "koření        0.12", "víc desetinných míst"),
               hide(["med", 1234.5], "med        1234.50")],
        hints=[("Co je v zápisu za dvojtečkou u ceny a co mu chybí?", "What stands after the colon for the price and what is it missing?"),
               ("Za šířkou může následovat tečka, počet míst a písmeno f pro desetinné číslo.", "The width may be followed by a dot, the number of places and the letter f for a decimal number.")],
        similar=vzor(("Teploměr na věži", "The tower thermometer"), """
            for misto, stupne in [("věž", 4.25), ("sklep", 11)]:
                print(f"{misto:<8}{stupne:>6.1f}")
            """, ("Číslo za tečkou řídí počet desetinných míst, číslo před ní celkovou šířku sloupce.",
                  "The number after the dot sets the decimal places, the number before it the total width of the column.")))

    py.program("r10_q04", "gatekeeper", ("Napiš: počítadlo u brány", "Write: the counter at the gate"),
        ("Strážkyně diktuje povely, každý na vlastním řádku: „vejde N“, „odejde N“, „stav“ a „konec“. N je celé nezáporné číslo. Na začátku je uvnitř 0 lidí. Povel stav vypíše „Uvnitř: N“. Když by mělo odejít víc lidí, než je uvnitř, nic neměň a vypiš „Tolik jich tu není“. Na cokoli jiného odpověz „Nerozumím: řádek“. Program končí povelem konec, nebo když dojde vstup.",
         "The gatekeeper dictates commands, one per line: “vejde N” (enter), “odejde N” (leave), “stav” (status) and “konec” (end). N is a whole non-negative number. At first 0 people are inside. The command stav prints “Uvnitř: N”. If more people should leave than are inside, change nothing and print “Tolik jich tu není”. Answer anything else with “Nerozumím: line”. The program ends with konec or when the input runs out."),
        starter=code("""
            # Program si navrhni sám.
        """),
        solution=code("""
            uvnitr = 0
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                casti = radek.split()
                if casti == ["konec"]:
                    break
                if casti == ["stav"]:
                    print("Uvnitř:", uvnitr)
                elif len(casti) == 2 and casti[0] in ("vejde", "odejde") and casti[1].isdigit():
                    pocet = int(casti[1])
                    if casti[0] == "vejde":
                        uvnitr += pocet
                    elif pocet > uvnitr:
                        print("Tolik jich tu není")
                    else:
                        uvnitr -= pocet
                else:
                    print("Nerozumím:", radek)
        """),
        tests=[io("vejde 5\nodejde 2\nstav\nkonec\n", "Uvnitř: 3\n"), io("vejde 1\nodejde 4\nzpívej\nstav\n", "Tolik jich tu není\nNerozumím: zpívej\nUvnitř: 1\n"),
               io("stav\nkonec\nstav\n", "Uvnitř: 0\n", False), io("vejde\nvejde pět\nodejde 0\nstav", "Nerozumím: vejde\nNerozumím: vejde pět\nUvnitř: 0\n", False),
               io("", "", False), io("vejde 3\nodejde 3\nstav\n", "Uvnitř: 0\n", False)],
        hints=[("Každý řádek rozděl na slova. Které tvary jsou platné a co mají společného?", "Split each line into words. Which forms are valid and what do they share?"),
               ("Nejdřív ověř tvar povelu i číslo (text.isdigit() platí pro samé číslice), teprve pak měň stav. Všechno, co ověřením neprojde, patří do jediné větve else.", "First check the form of the command and the number (text.isdigit() holds for digits only), only then change the state. Everything that fails the check belongs in a single else branch.")],
        similar=vzor(("Povely pro loď", "Commands for a ship"), """
            hloubka = 0
            for radek in ["klesej 4", "stoupej 1", "pluj"]:
                casti = radek.split()
                if len(casti) == 2 and casti[1].isdigit():
                    if casti[0] == "klesej":
                        hloubka += int(casti[1])
                    elif casti[0] == "stoupej":
                        hloubka -= int(casti[1])
                else:
                    print("Nerozumím:", radek)
            print(hloubka)
            """, ("isdigit ověří druhé slovo dřív, než ho int převede. Povel pluj číslo nemá, skončí ve větvi else.",
                  "isdigit checks the second word before int converts it. The command pluj has no number and ends in the else branch.")))

    py.predict("r10_q05", "translator", ("Předpověz: tabulka z písmen", "Predict: a table made of letters"),
        ("Tlumočnice skládá hlášky přesně na znak. print dává mezi hodnoty mezeru a na konec nový řádek, sep a end to mění. Ve formátu znamená < vlevo, > vpravo a ^ na střed. Co se vypíše?",
         "The interpreter composes messages exact to the character. print puts a space between values and a new line at the end, sep and end change that. In a format < means left, > right and ^ centre. What gets printed?"),
        code("""
            print("sever", "jih", sep="-")
            print("brána", end=": ")
            print(3, 4)
            print(f"[{42:>5}] [{'led':<5}] [{'x':^3}]")
            print(f"[{7:03d}] [{2.5:.2f}]")
            slova = "  jeden   dva ".split()
            print(len(slova), slova[-1])
        """), "sever-jih\nbrána: 3 4\n[   42] [led  ] [ x ]\n[007] [2.50]\n2 dva",
        hints=[("Kolik řádků vznikne, když druhý print nekončí novým řádkem?", "How many lines are there when the second print does not end with a new line?"),
               ("Šířka udává nejmenší počet znaků včetně mezer. Nula před šířkou doplní číslo nulami.", "The width is the smallest number of characters including spaces. A zero before the width pads the number with zeros.")],
        similar=vzor(("Vývěsní štít", "A shop sign"), """
            print("*" * 5)
            print(f"{'KRČMA':^9}|")
            print("a", "b", "c", sep="")
            """, ("^9 dá slovu KRČMA dvě mezery z každé strany. Prázdný sep hodnoty spojí bez mezer.",
                  "^9 gives the word KRČMA two spaces on each side. An empty sep joins the values without spaces.")))

    py.write("r10_q06", "linker", ("Napiš: deník na dva dny", "Write: a two-day log"),
        ("Spojovač si píše deník do souboru denik.txt. Funkce dostane řádky za včerejšek a za dnešek (seznamy textů bez konců řádků). Včerejší zapiš do nového souboru, dnešní potom přidej na jeho konec. Soubor znovu otevři, přečti a vrať seznam textů „číslo. řádek“, číslovaných od 1. Prázdné řádky vynech a nečísluj.",
         "The linker keeps a log in the file denik.txt. The function gets yesterday's lines and today's (lists of texts without line ends). Write yesterday's to a new file, then add today's to its end. Open the file again, read it and return a list of texts “number. line”, numbered from 1. Leave out empty lines and do not number them."),
        entry="denik",
        starter=code("""
            def denik(vcera, dnes):
                pass
        """),
        solution=code(r"""
            def denik(vcera, dnes):
                with open("denik.txt", "w", encoding="utf-8") as soubor:
                    for radek in vcera:
                        soubor.write(radek + "\n")
                with open("denik.txt", "a", encoding="utf-8") as soubor:
                    for radek in dnes:
                        soubor.write(radek + "\n")

                vysledek = []
                with open("denik.txt", encoding="utf-8") as soubor:
                    for radek in soubor:
                        text = radek.strip()
                        if text:
                            vysledek.append(f"{len(vysledek) + 1}. {text}")
                return vysledek
        """),
        tests=[show([["oprava mostu"], ["nový článek", "úklid"]], ["1. oprava mostu", "2. nový článek", "3. úklid"]), show([["déšť", ""], ["slunce"]], ["1. déšť", "2. slunce"], "prázdný řádek"),
               hide([[], []], [], "prázdný deník"), hide([[], ["start"]], ["1. start"], "včera nic"), hide([["a"], []], ["1. a"], "dnes nic")],
        uses=[rule(r"\bopen\s*\(|\bPath\s*\(", "Řádky opravdu zapiš do souboru a znovu je přečti.", "Really write the lines to a file and read them back.")],
        hints=[("Soubor otevřeš třikrát. V čem se jednotlivá otevření liší?", "You open the file three times. How do the openings differ?"),
               ("Režim w začne nový soubor, a přidává na konec, bez režimu se čte. write konec řádku sám nepřidá a přečtený řádek ho na konci má.", "Mode w starts a new file, a adds to the end, without a mode you read. write does not add a line end and a line you read has one at its end.")],
        similar=vzor(("Seznam hostů", "The guest list"), r"""
            with open("hoste.txt", "w", encoding="utf-8") as soubor:
                for jmeno in ["Ada", "Ota"]:
                    soubor.write(jmeno + "\n")

            with open("hoste.txt", encoding="utf-8") as soubor:
                for radek in soubor:
                    print(radek.strip())
            """, ("with soubor na konci bloku sám zavře. Cyklus přes soubor dává jeden řádek po druhém.",
                  "with closes the file by itself at the end of the block. A loop over the file gives one line after another.")))

    py.modify("r10_q07", "courier", ("Uprav: ztracený seznam zásilek", "Modify: the lost parcel list"),
        ("Kurýr má v souboru váhy zásilek, každou na vlastním řádku. Program soubor zasilky.txt nejdřív připraví z textu a pak sečte váhy v souboru daného jména. Uprav funkci soucet_vah: prázdné řádky a poznámky začínající # přeskoč a pro soubor, který neexistuje, vrať None. Funkci zkouska neměň.",
         "The courier has a file with parcel weights, each on its own line. The program first prepares the file zasilky.txt from a text and then adds up the weights in the file of the given name. Change the function soucet_vah: skip empty lines and notes starting with # and return None for a file that does not exist. Do not change the function zkouska."),
        entry="zkouska",
        starter=code("""
            def soucet_vah(jmeno):
                celkem = 0
                with open(jmeno, encoding="utf-8") as soubor:
                    for radek in soubor:
                        celkem += int(radek)
                return celkem


            def zkouska(obsah, jmeno):
                with open("zasilky.txt", "w", encoding="utf-8") as soubor:
                    soubor.write(obsah)
                return soucet_vah(jmeno)
        """),
        solution=code("""
            def soucet_vah(jmeno):
                celkem = 0
                try:
                    with open(jmeno, encoding="utf-8") as soubor:
                        for radek in soubor:
                            text = radek.strip()
                            if text and not text.startswith("#"):
                                celkem += int(text)
                except FileNotFoundError:
                    return None
                return celkem


            def zkouska(obsah, jmeno):
                with open("zasilky.txt", "w", encoding="utf-8") as soubor:
                    soubor.write(obsah)
                return soucet_vah(jmeno)
        """),
        tests=[show(["4\n9\n", "zasilky.txt"], 13), show(["# ráno\n5\n\n2\n", "zasilky.txt"], 7), show(["1\n", "ztraceno.txt"], None),
               hide(["", "zasilky.txt"], 0, "prázdný soubor"), hide(["  8  \n  # nic", "zasilky.txt"], 8, "mezery kolem"), hide(["#1\n#2\n", "zasilky.txt"], 0, "samé poznámky")],
        hints=[("Jsou to dvě různé potíže: co je uvnitř souboru a zda soubor vůbec je.", "These are two different troubles: what is inside the file and whether the file exists at all."),
               ("Chybějící soubor ohlásí open výjimkou FileNotFoundError. Řádek nejdřív očisti od mezer, pak se rozhodni, zda se počítá.", "open reports a missing file with the exception FileNotFoundError. First strip the line of spaces, then decide whether it counts.")],
        similar=vzor(("Nastavení s poznámkami", "Settings with notes"), r"""
            def prvni_radek(jmeno):
                try:
                    with open(jmeno, encoding="utf-8") as soubor:
                        return soubor.readline().strip()
                except FileNotFoundError:
                    return "soubor chybí"

            with open("volby.txt", "w", encoding="utf-8") as soubor:
                soubor.write("tma\nzvuk\n")
            print(prvni_radek("volby.txt"))
            print(prvni_radek("jine.txt"))
            """, ("try obaluje i otevření souboru, protože chyba vznikne právě tam.", "try wraps the opening of the file as well, because that is exactly where the error happens.")))

    py.program("r10_q08", "forgemaster", ("Napiš: kovářův účet", "Write: the smith's invoice"),
        ("Na vstupu jsou až do konce řádky „název;kusy;cena“, kusy jsou celé číslo, cena za kus desetinné. Pro každý vypiš řádek tabulky: název vlevo na 12 znaků, kusy vpravo na 4 a cena za všechny kusy vpravo na 10 se dvěma desetinnými místy. Pak vypiš 26 pomlček a řádek se slovem Celkem vlevo na 16 znaků a součtem vpravo na 10. Prázdné řádky vstupu přeskoč. Bez položek vypiš jen pomlčky a součet 0.00.",
         "Until the end the input holds lines “name;pieces;price”, pieces are a whole number, the price per piece is decimal. For each print a table row: the name left in 12 characters, pieces right in 4 and the price of all pieces right in 10 with two decimal places. Then print 26 dashes and a row with the word Celkem left in 16 characters and the total right in 10. Skip empty input lines. Without items print only the dashes and the total 0.00."),
        starter=code("""
            # Program si navrhni sám.
        """),
        solution=code("""
            celkem = 0
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                if not radek.strip():
                    continue
                nazev, kusy, cena = radek.split(";")
                castka = int(kusy) * float(cena)
                celkem += castka
                print(f"{nazev:<12}{int(kusy):>4}{castka:>10.2f}")

            print("-" * 26)
            print(f"{'Celkem':<16}{celkem:>10.2f}")
        """),
        tests=[io("podkova;4;2.5\nhřebík;100;0.25\n", "podkova        4     10.00\nhřebík       100     25.00\n--------------------------\nCelkem               35.00\n"),
               io("meč;1;120\n", "meč            1    120.00\n--------------------------\nCelkem              120.00\n"),
               io("", "--------------------------\nCelkem                0.00\n", False),
               io("\nštít;0;80.5\n\nhelma;2;30.25", "štít           0      0.00\nhelma          2     60.50\n--------------------------\nCelkem               60.50\n", False)],
        hints=[("Kterou hodnotu si musíš pamatovat od prvního řádku až do konce?", "Which value must you remember from the first line to the end?"),
               ("Řádek rozděl podle středníku a převeď čísla. Šířky sloupců patří do f-stringu za dvojtečku, součet vypiš až po cyklu.", "Split the line by the semicolon and convert the numbers. Column widths go after the colon in the f-string, print the total after the loop.")],
        similar=vzor(("Vážení ryb", "Weighing fish"), """
            celkem = 0
            for radek in ["kapr;2.4", "štika;3.15"]:
                druh, vaha = radek.split(";")
                celkem += float(vaha)
                print(f"{druh:<8}{float(vaha):>7.2f}")
            print("=" * 15)
            print(f"{'Vše':<8}{celkem:>7.2f}")
            """, ("Rozbalení po split pojmenuje oba sloupce. Obě f stejných šířek drží tabulku pod sebou.",
                  "Unpacking after split names both columns. Equal widths in both f-strings keep the table aligned.")))

    py.program("r10_boss", "gatekeeper", ("Zkouška: kniha brány", "Trial: the gate ledger"),
        ("Strážkyně chce výkaz vybraného cla. Vstup má až do konce řádky „jméno;částka“. Částka je desetinné číslo, nejméně 0, a mezery kolem jména i částky nevadí. Stejné jméno může přijít vícekrát. Pro každý vadný řádek hned vypiš „Řádek N: chyba“. Vadný je řádek, který nemá právě dvě části, má prázdné jméno nebo špatnou částku. Prázdné řádky přeskoč, ale počítají se do čísla řádku. Nakonec vypiš poplatníky od nejvyšší celkové částky, při shodě podle abecedy: jméno vlevo na 10 znaků, částka vpravo na 9 se dvěma desetinnými místy. Úplně poslední řádek je „Poplatníků: N“.",
         "The gatekeeper wants a report of the collected toll. Until the end the input holds lines “name;amount”. The amount is a decimal number, at least 0, and spaces around the name or amount are fine. The same name may come several times. For every bad line print “Řádek N: chyba” at once. A line is bad when it does not have exactly two parts, has an empty name or a wrong amount. Skip empty lines, but count them in the line number. Finally print the payers from the highest total, ties in alphabetical order: the name left in 10 characters, the amount right in 9 with two decimal places. The very last line is “Poplatníků: N”."),
        starter=code("""
            # Celý program je tvůj návrh.
        """),
        solution=code("""
            def precti_clo(radek):
                \"\"\"Vrátí jméno a částku, u vadného řádku vyhodí ValueError.\"\"\"
                casti = radek.split(";")
                if len(casti) != 2:
                    raise ValueError("špatný počet částí")
                jmeno = casti[0].strip()
                castka = float(casti[1])
                if not jmeno or castka < 0:
                    raise ValueError("chybí jméno nebo je částka záporná")
                return jmeno, castka


            vybrano = {}
            cislo = 0
            while True:
                try:
                    radek = input()
                except EOFError:
                    break
                cislo += 1
                if not radek.strip():
                    continue
                try:
                    jmeno, castka = precti_clo(radek)
                except ValueError:
                    print(f"Řádek {cislo}: chyba")
                    continue
                vybrano[jmeno] = vybrano.get(jmeno, 0) + castka

            for jmeno, castka in sorted(vybrano.items(), key=lambda dvojice: (-dvojice[1], dvojice[0])):
                print(f"{jmeno:<10}{castka:>9.2f}")
            print("Poplatníků:", len(vybrano))
        """),
        tests=[io("Ota;5\nAda;7.5\nOta;4\n", "Ota            9.00\nAda            7.50\nPoplatníků: 2\n"),
               io("Iva;3\nnesmysl\n\nBo;tři\n", "Řádek 2: chyba\nŘádek 4: chyba\nIva            3.00\nPoplatníků: 1\n"),
               io("", "Poplatníků: 0\n", False), io("Jan;2\nEva;2\nAda;2\n", "Ada            2.00\nEva            2.00\nJan            2.00\nPoplatníků: 3\n", False),
               io(";5\nOta;-1\nOta;1;2\n", "Řádek 1: chyba\nŘádek 2: chyba\nŘádek 3: chyba\nPoplatníků: 0\n", False),
               io(" Ada ; 1.25 \nAda;0", "Ada            1.25\nPoplatníků: 1\n", False)],
        hints=[("Rozděl program na tři části: přečtení a kontrola řádku, sčítání podle jména a závěrečný výpis.", "Split the program into three parts: reading and checking a line, adding up by name and the final report."),
               ("Postup: 1. Funkce precti_clo(radek) rozdělí řádek přes split(\";\"), ověří dvě části, jméno a částku a vrátí je, jinak vyhodí ValueError. Tu vyhodí i float na nečitelném textu. 2. Hlavní cyklus čte do EOFError, počítá řádky i s prázdnými a chybu vypíše. 3. Součty drž ve slovníku podle jména. 4. Na konci seřaď položky klíčem (-částka, jméno) a vypiš je se šířkami <10 a >9.2f.", "Steps: 1. A function precti_clo(radek) splits the line with split(\";\"), checks the two parts, the name and the amount and returns them, otherwise it raises ValueError. float raises it for illegible text too. 2. The main loop reads until EOFError, counts lines including empty ones and prints the error. 3. Keep the totals in a dictionary by name. 4. At the end sort the items by the key (-amount, name) and print them with the widths <10 and >9.2f.")],
        similar=vzor(("Body z turnaje", "Tournament points"), """
            body = {}
            for cislo, radek in enumerate(["Iva 3", "Ota ?", "Iva 4"], start=1):
                try:
                    jmeno, text = radek.split()
                    body[jmeno] = body.get(jmeno, 0) + int(text)
                except ValueError:
                    print(f"Řádek {cislo}: chyba")
            for jmeno, soucet in sorted(body.items(), key=lambda dvojice: -dvojice[1]):
                print(f"{jmeno:<6}{soucet:>4}")
            """, ("ValueError vznikne při špatném počtu částí i při převodu ?, jedno except tedy stačí.",
                  "A ValueError comes from a wrong number of parts as well as from converting ?, so one except is enough.")))

    py.concepts({
        "r10_kovarna": ["py_input", "exceptions"],
        "r10_q01": ["py_input", "conditions"],
        "r10_q02": ["py_input", "loops", "string"],
        "r10_q03": ["py_format"],
        "r10_q04": ["py_input", "conditions", "string"],
        "r10_q05": ["py_format"],
        "r10_q06": ["py_files", "loops"],
        "r10_q07": ["py_files", "exceptions"],
        "r10_q08": ["py_format", "py_input", "loops"],
        "r10_boss": ["py_input", "py_format", "exceptions", "py_dicts"],
    })
