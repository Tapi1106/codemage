"""SQL, oblast 12: Sklady. Okenní funkce ROW_NUMBER, RANK, SUM … OVER a LAG."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.write("r12_q01", "dispatcher", ("Pořadové lístky u výdejny", "Queue tickets at the counter"),
        ("Výdejčí má tabulku fronta se sloupci jmeno a prichod (minuta, kdy kdo přišel). Rozdej lístky: ke každému jménu vypiš číslo v pořadí příchodu od 1. Kdo přišel ve stejnou minutu, dostane čísla podle abecedy. Číslo řádku v okně zapíšeš jako ROW_NUMBER() OVER (ORDER BY …).",
         "The dispatcher has a table fronta (queue) with the columns jmeno (name) and prichod (the minute someone arrived). Hand out tickets: next to each name print its number in order of arrival, starting at 1. People who arrived in the same minute get numbers alphabetically. A row number in a window is written as ROW_NUMBER() OVER (ORDER BY …)."),
        starter=code("""
            SELECT jmeno, 0 AS listek
            FROM fronta;
        """),
        solution=code("""
            SELECT jmeno, ROW_NUMBER() OVER (ORDER BY prichod, jmeno) AS listek
            FROM fronta;
        """),
        tests=[show_rows({"fronta": table("jmeno prichod", ["Brok", 7], ["Anna", 3], ["Ida", 9])}, [["Anna", 1], ["Brok", 2], ["Ida", 3]]),
               show_rows({"fronta": table("jmeno prichod", ["Zdeněk", 2], ["Adam", 2], ["Lex", 1])}, [["Lex", 1], ["Adam", 2], ["Zdeněk", 3]]),
               hide_rows({"fronta": table("jmeno prichod", ["Ota", 5])}, [["Ota", 1]], "jeden čekající"),
               hide_rows({"fronta": table("jmeno prichod", ["Vít", 0], ["Ema", 0], ["Jan", 0])}, [["Ema", 1], ["Jan", 2], ["Vít", 3]], "všichni naráz")],
        hints=[("Pořadí uvnitř závorky za OVER říká, jak se budou čísla rozdávat.", "The order inside the brackets after OVER says how the numbers are dealt out."),
               ("Pro shodnou minutu přidej do řazení druhé kritérium.", "For equal minutes add a second sorting key.")])

    s.predict("r12_q02", "quartermaster", ("Předpověz: medaile pro zboží", "Predict: medals for goods"),
        ("Mira hodnotí zboží podle počtu výdejů. RANK dá shodným stejné pořadí a po nich čísla přeskočí, DENSE_RANK nepřeskakuje. Co skript vypíše?",
         "Mira ranks goods by how often they were handed out. RANK gives equal values the same rank and then skips numbers, DENSE_RANK does not skip. What does the script print?"),
        code("""
            CREATE TABLE zbozi (nazev TEXT, vydeju INTEGER);
            INSERT INTO zbozi VALUES ('lano', 8), ('olej', 12), ('sůl', 8), ('hřeby', 3);
            SELECT nazev, RANK() OVER (ORDER BY vydeju DESC), DENSE_RANK() OVER (ORDER BY vydeju DESC)
            FROM zbozi
            ORDER BY vydeju DESC, nazev;
        """), "olej|1|1\nlano|2|2\nsůl|2|2\nhřeby|4|3",
        hints=[("Nejdřív seřaď zboží podle výdejů od nejvyššího a rozděl na shodné skupiny.", "First sort the goods by hand-outs, highest first, and group the equal ones."),
               ("Po dvou druhých místech má RANK čtyřku, DENSE_RANK trojku.", "After two second places RANK says four, DENSE_RANK says three.")])

    s.fix("r12_q03", "accountant", ("Oprav: průběžný stav pokladny", "Fix: the running cash balance"),
        ("Účetní má v tabulce pohyby sloupce den a zmena (kladná je příjem, záporná výdaj). Chce u každého dne vidět stav pokladny po tomto dni, ale dotaz vypisuje na každém řádku stejné číslo. Oprav okno.",
         "The accountant keeps a table pohyby (movements) with the columns den (day) and zmena (change, positive is income, negative spending). They want to see the balance after each day, but every row shows the same number. Fix the window."),
        starter=code("""
            SELECT den, SUM(zmena) OVER () AS stav
            FROM pohyby;
        """),
        solution=code("""
            SELECT den, SUM(zmena) OVER (ORDER BY den) AS stav
            FROM pohyby;
        """),
        tests=[show_rows({"pohyby": table("den zmena", [1, 50], [2, -20], [3, 5])}, [[1, 50], [2, 30], [3, 35]]),
               show_rows({"pohyby": table("den zmena", [2, 7], [1, 3])}, [[1, 3], [2, 10]]),
               hide_rows({"pohyby": table("den zmena", [1, -8], [2, 8])}, [[1, -8], [2, 0]], "stav pod nulou"),
               hide_rows({"pohyby": table("den zmena", [4, 0])}, [[4, 0]], "jediný den")],
        hints=[("Prázdné závorky za OVER berou celou tabulku naráz.", "Empty brackets after OVER take the whole table at once."),
               ("Aby se sčítalo postupně, okno potřebuje vědět, v jakém pořadí.", "To add up step by step, the window has to know the order.")])

    s.modify("r12_q04", "clerk", ("Uprav: každý sklad zvlášť", "Modify: each storehouse separately"),
        ("Písař skladu má tabulku pohyby se sloupci sklad, den a zmena. Dotaz počítá průběžný stav dohromady přes všechny sklady. Uprav ho, aby ho počítal pro každý sklad zvlášť a vypisoval sklad, den a stav. Skupinu uvnitř okna vyrobíš pomocí PARTITION BY.",
         "The clerk has a table pohyby with the columns sklad (storehouse), den (day) and zmena (change). The query computes one running balance across all storehouses. Change it to run separately for every storehouse and print the storehouse, the day and the balance. PARTITION BY makes groups inside a window."),
        starter=code("""
            SELECT sklad, den, SUM(zmena) OVER (ORDER BY sklad, den) AS stav
            FROM pohyby;
        """),
        solution=code("""
            SELECT sklad, den, SUM(zmena) OVER (PARTITION BY sklad ORDER BY den) AS stav
            FROM pohyby;
        """),
        tests=[show_rows({"pohyby": table("sklad den zmena", ["A", 1, 10], ["A", 2, -4], ["B", 1, 7])}, [["A", 1, 10], ["A", 2, 6], ["B", 1, 7]]),
               show_rows({"pohyby": table("sklad den zmena", ["sever", 3, 5], ["jih", 1, 2], ["sever", 1, 1])}, [["jih", 1, 2], ["sever", 1, 1], ["sever", 3, 6]]),
               hide_rows({"pohyby": table("sklad den zmena", ["C", 1, -3], ["D", 1, -3])}, [["C", 1, -3], ["D", 1, -3]], "stejné pohyby ve dvou skladech")],
        hints=[("Sklad se nemá jen řadit, má počítání začít znovu od nuly.", "The storehouse should not just be sorted, the count has to restart from zero."),
               ("Rozdělení do skupin patří do závorky před ORDER BY.", "The split into groups goes into the brackets before ORDER BY.")])

    s.write("r12_q05", "dispatcher", ("O kolik víc než včera", "How much more than yesterday"),
        ("Výdejčí sleduje tabulku vydeje se sloupci den a kusu. U každého dne vypiš den a rozdil proti předchozímu dni (dnešek minus včerejšek). První den žádný předchůdce není, tak vypiš 0. Hodnotu z předchozího řádku dá LAG(kusu) OVER (ORDER BY den).",
         "The dispatcher watches the table vydeje (hand-outs) with the columns den (day) and kusu (pieces). For every day print the day and the rozdil (difference) against the previous day, today minus yesterday. The first day has no predecessor, so print 0. The value from the previous row comes from LAG(kusu) OVER (ORDER BY den)."),
        starter=code("""
            SELECT den, kusu AS rozdil
            FROM vydeje;
        """),
        solution=code("""
            SELECT den, COALESCE(kusu - LAG(kusu) OVER (ORDER BY den), 0) AS rozdil
            FROM vydeje;
        """),
        tests=[show_rows({"vydeje": table("den kusu", [1, 20], [2, 26], [3, 19])}, [[1, 0], [2, 6], [3, -7]]),
               show_rows({"vydeje": table("den kusu", [5, 4], [4, 9])}, [[4, 0], [5, -5]]),
               hide_rows({"vydeje": table("den kusu", [1, 8])}, [[1, 0]], "jediný den"),
               hide_rows({"vydeje": table("den kusu", [1, 8], [2, 8])}, [[1, 0], [2, 0]], "beze změny")],
        hints=[("Nejdřív vypiš vedle sebe dnešní a včerejší počet a teprve potom je odečti.", "First print today's and yesterday's count side by side, then subtract them."),
               ("Prvnímu řádku chybí předchůdce a výpočet s prázdnou hodnotou je prázdný.", "The first row has no predecessor, and arithmetic with an empty value gives an empty value.")])

    s.write("r12_boss", "quartermaster", ("Zkouška: dva nejlepší z každé police", "Trial: the top two of every shelf"),
        ("Mira má tabulku zbozi se sloupci police, nazev a prodano. Pro každou polici vypiš dva nejprodávanější kusy zboží: polici, název, pořadí a kolik procent z prodejů celé police to je (celé číslo zaokrouhlené dolů). Shodné prodeje dostanou stejné pořadí přes RANK, takže u shody na druhém místě vypíšeš všechny. Police, kde se neprodalo nic, nevypisuj.",
         "Mira has a table zbozi with the columns police (shelf), nazev (name) and prodano (sold). For every shelf print its two best-selling goods: the shelf, the name, the rank and what percentage of that shelf's sales it makes (a whole number, rounded down). Equal sales share a rank through RANK, so a tie on second place prints all of them. Leave out shelves where nothing was sold."),
        starter=code("""
            SELECT police, nazev,
                   RANK() OVER (ORDER BY prodano DESC) AS poradi,
                   0 AS procent
            FROM zbozi;
        """),
        solution=code("""
            SELECT police, nazev, poradi, prodano * 100 / celkem AS procent
            FROM (
                SELECT police, nazev, prodano,
                       RANK() OVER (PARTITION BY police ORDER BY prodano DESC) AS poradi,
                       SUM(prodano) OVER (PARTITION BY police) AS celkem
                FROM zbozi
            )
            WHERE poradi <= 2 AND celkem > 0;
        """),
        tests=[show_rows({"zbozi": table("police nazev prodano", ["A", "lano", 30], ["A", "olej", 60], ["A", "sůl", 10], ["B", "svíce", 5])},
                         [["A", "olej", 1, 60], ["A", "lano", 2, 30], ["B", "svíce", 1, 100]]),
               show_rows({"zbozi": table("police nazev prodano", ["C", "nůž", 4], ["C", "hrnec", 4], ["C", "džbán", 2])},
                         [["C", "nůž", 1, 40], ["C", "hrnec", 1, 40]]),
               hide_rows({"zbozi": table("police nazev prodano", ["D", "vosk", 9], ["D", "pytel", 3], ["D", "knot", 3])},
                         [["D", "vosk", 1, 60], ["D", "pytel", 2, 20], ["D", "knot", 2, 20]], "shoda na druhém místě"),
               hide_rows({"zbozi": table("police nazev prodano", ["E", "křída", 0], ["F", "med", 1])}, [["F", "med", 1, 100]], "police bez prodeje")],
        hints=[("Pořadí i součet se počítají uvnitř jedné police, takže obě okna mají stejné rozdělení.", "The rank and the sum are both worked out inside one shelf, so both windows share the same split."),
               ("Na výsledek okna se nedá ptát ve WHERE téhož dotazu. Obal ho do poddotazu ve FROM a filtruj až venku.", "You cannot filter on a window result in the same query's WHERE. Wrap it in a subquery inside FROM and filter outside.")])

    # ---- malé úlohy polních úkolů

    s.field(12, ("Tabulka body (jmeno, skore). Vypiš jmeno a vedle pořadové číslo, nejlepší dostane 1.", "Table body (jmeno, skore). Print jmeno and a number next to it, the best gets 1."),
        starter="SELECT jmeno, ROW_NUMBER() OVER (ORDER BY skore) FROM body;\n",
        solution="SELECT jmeno, ROW_NUMBER() OVER (ORDER BY skore DESC) FROM body;\n",
        tests=[show_rows({"body": table("jmeno skore", ["Ida", 3], ["Lex", 8])}, [["Lex", 1], ["Ida", 2]]),
               show_rows({"body": table("jmeno skore", ["Ota", 9], ["Jan", 4], ["Ema", 6])}, [["Ota", 1], ["Ema", 2], ["Jan", 3]]),
               hide_rows({"body": table("jmeno skore", ["Sam", 0])}, [["Sam", 1]])])
    s.field(12, ("Tabulka davky (poradi, kusy). Ke každé dávce přidej celkový počet kusů všech dávek.", "Table davky (poradi, kusy). Next to each batch add the total of all batches."),
        starter="SELECT poradi, SUM(kusy) OVER (ORDER BY poradi) FROM davky;\n",
        solution="SELECT poradi, SUM(kusy) OVER () FROM davky;\n",
        tests=[show_rows({"davky": table("poradi kusy", [1, 4], [2, 6])}, [[1, 10], [2, 10]]), show_rows({"davky": table("poradi kusy", [1, 2], [2, 2], [3, 1])}, [[1, 5], [2, 5], [3, 5]]),
               hide_rows({"davky": table("poradi kusy", [7, 0])}, [[7, 0]])])
    s.field(12, ("Tabulka cesty (den, mile). Ke každému dni přidej míle z předchozího dne, u prvního dne NULL.", "Table cesty (den, mile). Next to each day add the miles of the previous day, NULL on the first."),
        starter="SELECT den, LEAD(mile) OVER (ORDER BY den) FROM cesty;\n",
        solution="SELECT den, LAG(mile) OVER (ORDER BY den) FROM cesty;\n",
        tests=[show_rows({"cesty": table("den mile", [1, 5], [2, 9])}, [[1, None], [2, 5]]), show_rows({"cesty": table("den mile", [1, 3], [2, 1], [3, 7])}, [[1, None], [2, 3], [3, 1]]),
               hide_rows({"cesty": table("den mile", [4, 2])}, [[4, None]])])
    s.field(12, ("Tabulka hrac (tym, jmeno, skore). Očísluj hráče v každém týmu od nejlepšího.", "Table hrac (tym, jmeno, skore). Number players within each team from the best."),
        starter="SELECT tym, jmeno, ROW_NUMBER() OVER (ORDER BY skore DESC) FROM hrac;\n",
        solution="SELECT tym, jmeno, ROW_NUMBER() OVER (PARTITION BY tym ORDER BY skore DESC) FROM hrac;\n",
        tests=[show_rows({"hrac": table("tym jmeno skore", ["A", "Ida", 5], ["B", "Lex", 9], ["A", "Ota", 7])}, [["A", "Ota", 1], ["A", "Ida", 2], ["B", "Lex", 1]]),
               show_rows({"hrac": table("tym jmeno skore", ["C", "Ema", 1])}, [["C", "Ema", 1]]),
               hide_rows({"hrac": table("tym jmeno skore", ["D", "Jan", 3], ["E", "Eva", 3])}, [["D", "Jan", 1], ["E", "Eva", 1]])])
    s.field(12, ("Tabulka sklad (zbozi, kusy). Ke každému zboží přidej pořadí podle kusů od největšího, stejné počty mají stejné pořadí.", "Table sklad (zbozi, kusy). Add a rank by pieces from the most, ties share."),
        starter="SELECT zbozi, ROW_NUMBER() OVER (ORDER BY kusy DESC) FROM sklad;\n",
        solution="SELECT zbozi, RANK() OVER (ORDER BY kusy DESC) FROM sklad;\n",
        tests=[show_rows({"sklad": table("zbozi kusy", ["sůl", 4], ["med", 4], ["lano", 1])}, [["sůl", 1], ["med", 1], ["lano", 3]]),
               show_rows({"sklad": table("zbozi kusy", ["olej", 2], ["vosk", 2])}, [["olej", 1], ["vosk", 1]]),
               hide_rows({"sklad": table("zbozi kusy", ["pytel", 9], ["nit", 3])}, [["pytel", 1], ["nit", 2]])])
