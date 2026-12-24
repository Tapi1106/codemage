"""SQL, oblast 16: Akademie. WITH, WITH RECURSIVE a okna nad skupinami."""
from kit import code, hide_rows, rule, show_rows, table

WITH = rule(r"(?i)\bWITH\b", "Použij pojmenovaný mezivýsledek přes WITH.", "Use a named intermediate result with WITH.")
REKURZE = rule(r"(?i)\bWITH\s+RECURSIVE\b", "Použij WITH RECURSIVE.", "Use WITH RECURSIVE.")


def fill(s):
    s.write("r16_q01", "student", ("Kdo je nad průměrem", "Who is above average"),
        ("Student má tabulku vysledky se sloupci jmeno a body, jeden zkoušený v ní může mít víc řádků. Vypiš jméno a součet bodů jen těch, jejichž součet je větší než průměrný součet na jednoho studenta. Mezivýsledek pojmenuj přes WITH, ať ho nepočítáš dvakrát: WITH soucty AS (SELECT …) SELECT ….",
         "The student has a table vysledky with the columns jmeno (name) and body (points), where one examinee can have several rows. Print the name and total points of only those whose total is above the average total per student. Name the intermediate result with WITH so you do not calculate it twice: WITH soucty AS (SELECT …) SELECT …."),
        starter=code("""
            SELECT jmeno, SUM(body)
            FROM vysledky
            GROUP BY jmeno;
        """),
        solution=code("""
            WITH soucty AS (
                SELECT jmeno, SUM(body) AS celkem
                FROM vysledky
                GROUP BY jmeno
            )
            SELECT jmeno, celkem
            FROM soucty
            WHERE celkem > (SELECT AVG(celkem) FROM soucty);
        """),
        uses=[WITH],
        tests=[show_rows({"vysledky": table("jmeno body", ["Ada", 5], ["Ada", 7], ["Orm", 3], ["Lex", 9])}, [["Ada", 12], ["Lex", 9]]),
               show_rows({"vysledky": table("jmeno body", ["Ida", 10], ["Ota", 2])}, [["Ida", 10]]),
               hide_rows({"vysledky": table("jmeno body", ["Jan", 4], ["Ema", 4])}, [], "všichni stejně"),
               hide_rows({"vysledky": table("jmeno body", ["Sam", 1], ["Eva", 2], ["Eva", 2], ["Iva", 10])}, [["Iva", 10]], "průměr mezi studenty, ne mezi řádky")],
        hints=[("Průměr má být přes součty studentů, ne přes jednotlivé řádky.", "The average is over students' totals, not over single rows."),
               ("Stejný pojmenovaný mezivýsledek můžeš v dotazu použít dvakrát, jednou v hlavním výpisu a jednou v poddotazu.", "You can use the same named result twice, once in the main query and once in a subquery.")])

    s.blanks("r16_q02", "examiner", ("Doplň: čísla zkušebních lístků", "Fill in: exam ticket numbers"),
        ("Zkoušející chce lístky s čísly od 1 do počtu, který stojí v tabulce pocet (sloupec n). Když je n 0, nevypíše se nic. Rekurze v SQL začíná prvním řádkem a k němu přidává další, dokud to podmínka dovolí. Doplň.",
         "The examiner wants tickets numbered 1 up to the number in the table pocet (column n). If n is 0, nothing is printed. Recursion in SQL starts with a first row and keeps adding more while the condition allows it. Fill in."),
        starter=code("""
            WITH ____ listky(cislo) AS (
                SELECT 1 FROM pocet WHERE n >= 1
                ____ ALL
                SELECT cislo + 1 FROM listky, pocet WHERE cislo ____ n
            )
            SELECT cislo FROM listky;
        """),
        solution=code("""
            WITH RECURSIVE listky(cislo) AS (
                SELECT 1 FROM pocet WHERE n >= 1
                UNION ALL
                SELECT cislo + 1 FROM listky, pocet WHERE cislo < n
            )
            SELECT cislo FROM listky;
        """),
        tests=[show_rows({"pocet": table("n", [4])}, [[1], [2], [3], [4]]),
               show_rows({"pocet": table("n", [1])}, [[1]]),
               hide_rows({"pocet": table("n", [0])}, [], "žádný lístek")],
        hints=[("Hned za slovem WITH se řekne, že se dotaz bude odkazovat sám na sebe.", "A word after WITH says the query will refer to itself."),
               ("Poslední hodnota, ze které se ještě smí přidávat, je o jednu menší než n.", "The last value you may still add from is one less than n.")])

    s.write("r16_q03", "lecturer", ("Rodokmen učitelů", "The teachers' family tree"),
        ("Lektorka zkoumá, kdo koho učil. Tabulka zaci má sloupce ucitel a zak. V tabulce start je jediný řádek se jménem (sloupec jmeno). Vypiš všechny žáky toho člověka i žáky jejich žáků a tak dál, a ke každému hloubku: přímí žáci mají 1, jejich žáci 2 a tak dál. Vypiš sloupce zak a hloubka.",
         "The lecturer is tracing who taught whom. The table zaci has the columns ucitel (teacher) and zak (pupil). The table start has a single row with a name (column jmeno). Print all pupils of that person, pupils of their pupils and so on, with a depth: direct pupils 1, their pupils 2. Print the columns zak and hloubka."),
        starter=code("""
            SELECT zak, 1 AS hloubka
            FROM zaci
            WHERE ucitel = (SELECT jmeno FROM start);
        """),
        solution=code("""
            WITH RECURSIVE linie(zak, hloubka) AS (
                SELECT zak, 1 FROM zaci WHERE ucitel = (SELECT jmeno FROM start)
                UNION ALL
                SELECT z.zak, l.hloubka + 1
                FROM linie AS l
                JOIN zaci AS z ON z.ucitel = l.zak
            )
            SELECT zak, hloubka FROM linie;
        """),
        uses=[REKURZE],
        tests=[show_rows({"zaci": table("ucitel zak", ["Ada", "Orm"], ["Orm", "Lex"], ["Lex", "Ida"], ["Brok", "Ota"]), "start": table("jmeno", ["Ada"])},
                         [["Orm", 1], ["Lex", 2], ["Ida", 3]]),
               show_rows({"zaci": table("ucitel zak", ["Ada", "Orm"], ["Ada", "Ida"], ["Ida", "Ema"]), "start": table("jmeno", ["Ada"])},
                         [["Orm", 1], ["Ida", 1], ["Ema", 2]]),
               hide_rows({"zaci": table("ucitel zak", ["Ada", "Orm"]), "start": table("jmeno", ["Orm"])}, [], "bez žáků")],
        hints=[("První část rekurze najde přímé žáky, druhá se opírá o to, co už našla.", "The first part of the recursion finds direct pupils, the second builds on what has been found."),
               ("Hloubka se zvyšuje o jedna pokaždé, když od žáka přejdeš k jeho žákovi.", "The depth grows by one every time you step from a pupil to their pupil.")])

    s.fix("r16_q04", "dean", ("Oprav: nekonečný kalendář", "Fix: the endless calendar"),
        ("Děkanka tiskne rozvrh: všechny dny od od_dne do do_dne z tabulky obdobi, oba krajní včetně. Skript ale tiskne, dokud ho něco nezastaví. Oprav ho, aby skončil posledním dnem.",
         "The dean prints the schedule: every day from od_dne to do_dne of the table obdobi (period), both included. But the script keeps printing until something stops it. Fix it so that it ends with the last day."),
        starter=code("""
            WITH RECURSIVE dny(den) AS (
                SELECT od_dne FROM obdobi
                UNION ALL
                SELECT den + 1 FROM dny
            )
            SELECT den FROM dny;
        """),
        solution=code("""
            WITH RECURSIVE dny(den) AS (
                SELECT od_dne FROM obdobi
                UNION ALL
                SELECT den + 1 FROM dny, obdobi WHERE den < do_dne
            )
            SELECT den FROM dny;
        """),
        max_steps=5000,
        tests=[show_rows({"obdobi": table("od_dne do_dne", [3, 6])}, [[3], [4], [5], [6]]),
               show_rows({"obdobi": table("od_dne do_dne", [1, 2])}, [[1], [2]]),
               hide_rows({"obdobi": table("od_dne do_dne", [9, 9])}, [[9]], "jediný den")],
        hints=[("Rekurzivní část přidává řádky pořád. Co jí řekne, že už dost?", "The recursive part keeps adding rows. What tells it to stop?"),
               ("Podmínka potřebuje poslední den z tabulky obdobi.", "The condition needs the last day from the table obdobi.")])

    s.write("r16_q05", "student", ("Podíl koleje na bodech", "Each house's share"),
        ("Student sestavuje žebříček kolejí z tabulky body (kolej, zisk). Pro každou kolej vypiš její součet, pořadí podle součtu (RANK, nejvyšší první) a podíl na všech bodech v celých procentech zaokrouhlených dolů. Okno může stát i nad součtem skupiny: SUM(SUM(zisk)) OVER ().",
         "The student builds a ranking of houses from the table body (kolej, house, zisk, points won). For each house print its total, its rank by total (RANK, highest first) and its share of all points as a whole percentage rounded down. A window can sit on top of a group sum too: SUM(SUM(zisk)) OVER ()."),
        starter=code("""
            SELECT kolej, SUM(zisk), 1, 0
            FROM body
            GROUP BY kolej;
        """),
        solution=code("""
            SELECT kolej, SUM(zisk) AS celkem,
                   RANK() OVER (ORDER BY SUM(zisk) DESC) AS poradi,
                   SUM(zisk) * 100 / SUM(SUM(zisk)) OVER () AS podil
            FROM body
            GROUP BY kolej;
        """),
        tests=[show_rows({"body": table("kolej zisk", ["Sovy", 30], ["Vlci", 10], ["Sovy", 20], ["Vlci", 40])},
                         [["Sovy", 50, 1, 50], ["Vlci", 50, 1, 50]]),
               show_rows({"body": table("kolej zisk", ["Lišky", 1], ["Sovy", 2], ["Vlci", 3])},
                         [["Vlci", 3, 1, 50], ["Sovy", 2, 2, 33], ["Lišky", 1, 3, 16]]),
               hide_rows({"body": table("kolej zisk", ["Medvědi", 7])}, [["Medvědi", 7, 1, 100]], "jediná kolej")],
        hints=[("Seskupení dá jeden řádek za kolej a okna pak běží nad těmito řádky.", "Grouping gives one row per house, and the windows then run over those rows."),
               ("Uvnitř SUM(SUM(zisk)) je vnitřní součet za kolej a vnější za všechny koleje.", "In SUM(SUM(zisk)) the inner sum is per house and the outer across all houses.")])

    s.modify("r16_q06", "lecturer", ("Uprav: docházka bez děr", "Modify: attendance without gaps"),
        ("Lektorka má tabulku zapisy se sloupci den a kusu (kolik studentů ten den přišlo), ale dny bez zápisu v ní chybějí. Dotaz ji zatím jen vypíše. Uprav ho, aby vypsal všechny dny od 1 do posledního zapsaného a u chybějících ukázal 0. Dny si vyrob rekurzí. Když v tabulce nic není, nevypíše se nic.",
         "The lecturer has a table zapisy with den (day) and kusu (how many students came that day), but days with no record are missing. The query just prints it. Change it to print every day from 1 up to the last recorded one, showing 0 for the missing ones. Produce the days by recursion. If the table is empty, nothing is printed."),
        starter=code("""
            SELECT den, kusu
            FROM zapisy;
        """),
        solution=code("""
            WITH RECURSIVE dny(den) AS (
                SELECT 1 WHERE (SELECT MAX(den) FROM zapisy) >= 1
                UNION ALL
                SELECT den + 1 FROM dny WHERE den < (SELECT MAX(den) FROM zapisy)
            )
            SELECT d.den, COALESCE(z.kusu, 0)
            FROM dny AS d
            LEFT JOIN zapisy AS z ON z.den = d.den;
        """),
        uses=[REKURZE],
        tests=[show_rows({"zapisy": table("den kusu", [2, 5], [4, 1])}, [[1, 0], [2, 5], [3, 0], [4, 1]]),
               show_rows({"zapisy": table("den kusu", [1, 3])}, [[1, 3]]),
               hide_rows({"zapisy": table("den kusu")}, [], "prázdný deník")],
        hints=[("Nejdřív potřebuješ úplnou řadu dní, teprve potom k ní připojíš, co se zapsalo.", "First you need the full row of days, then you attach what was recorded."),
               ("Řada dní se spojí zleva se zápisy a prázdné místo se nahradí nulou.", "Left join the days with the records and replace the empty spot with zero.")])

    s.write("r16_boss", "dean", ("Zkouška: cena lektvaru", "Trial: the price of a potion"),
        ("Děkanka zkouší na lektvarech. Tabulka slozeni má sloupce celek, soucast a kusu: každý řádek říká, kolik kusů jedné součásti je v celku, a součást může být sama složená. Tabulka ceny (vec, cena) udává cenu základních surovin, složené věci v ní nejsou. V tabulce zadani je jeden řádek s názvem (sloupec vec). Vypiš jedno číslo, kolik stojí všechny suroviny na jeden kus té věci. Když je věc sama surovina, je to její cena.",
         "The dean examines you on potions. The table slozeni (composition) has the columns celek (whole), soucast (component) and kusu (count): a whole is made of that many components, and a component may itself be made of others. The table ceny (vec and cena: thing and price) gives the price of basic ingredients, composite things are not in it. The table zadani has one row with a name (column vec). Print a single number, the price of all ingredients for one piece of that thing. If it is an ingredient itself, it is its own price."),
        starter=code("""
            SELECT SUM(c.cena * s.kusu)
            FROM slozeni AS s
            JOIN ceny AS c ON c.vec = s.soucast
            WHERE s.celek = (SELECT vec FROM zadani);
        """),
        solution=code("""
            WITH RECURSIVE rozpis(vec, pocet) AS (
                SELECT vec, 1 FROM zadani
                UNION ALL
                SELECT s.soucast, r.pocet * s.kusu
                FROM rozpis AS r
                JOIN slozeni AS s ON s.celek = r.vec
            )
            SELECT SUM(r.pocet * c.cena)
            FROM rozpis AS r
            JOIN ceny AS c ON c.vec = r.vec;
        """),
        uses=[REKURZE],
        tests=[show_rows({"slozeni": table("celek soucast kusu", ["lektvar", "odvar", 2], ["lektvar", "soli", 1], ["odvar", "bylina", 3]),
                          "ceny": table("vec cena", ["bylina", 2], ["soli", 5]), "zadani": table("vec", ["lektvar"])}, [[17]]),
               show_rows({"slozeni": table("celek soucast kusu", ["mast", "vosk", 2], ["mast", "med", 1]),
                          "ceny": table("vec cena", ["vosk", 4], ["med", 6]), "zadani": table("vec", ["mast"])}, [[14]]),
               hide_rows({"slozeni": table("celek soucast kusu"), "ceny": table("vec cena", ["sůl", 3]), "zadani": table("vec", ["sůl"])}, [[3]], "samotná surovina"),
               hide_rows({"slozeni": table("celek soucast kusu", ["a", "b", 2], ["b", "c", 3], ["c", "d", 4]),
                          "ceny": table("vec cena", ["d", 1]), "zadani": table("vec", ["a"])}, [[24]], "tři patra složení"),
               hide_rows({"slozeni": table("celek soucast kusu", ["x", "y", 1], ["x", "y", 2]),
                          "ceny": table("vec cena", ["y", 5]), "zadani": table("vec", ["x"])}, [[15]], "stejná surovina dvakrát")],
        hints=[("Kolik kusů suroviny potřebuješ, se s každou úrovní násobí.", "How many pieces of an ingredient you need gets multiplied at every level."),
               ("Rozklad vyrob rekurzí: řádek nese věc a celkový počet, na konci připoj ceny jen k surovinám.", "Break it down by recursion: each row carries a thing and a total count, then join prices only to ingredients.")])

    # ---- malé úlohy polních úkolů

    s.field(16, ("Vypiš rekurzí čísla od 1 do n. Číslo n je v tabulce krok, je aspoň 1.", "Print the numbers from 1 to n with recursion. The number n is in the table krok and is at least 1."),
        starter="WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r, krok WHERE x <= n) SELECT x FROM r;\n",
        solution="WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r, krok WHERE x < n) SELECT x FROM r;\n",
        tests=[show_rows({"krok": table("n", [3])}, [[1], [2], [3]]), show_rows({"krok": table("n", [5])}, [[1], [2], [3], [4], [5]]), hide_rows({"krok": table("n", [1])}, [[1]])])
    s.field(16, ("Mezivýsledek soucet má mít jediný řádek se sloupcem celkem, tedy součtem částek z tabulky platby (castka). Skript ho pak vypíše.", "The named result soucet should have a single row with the column celkem, the sum of the amounts in the table platby (castka). The script then prints it."),
        starter="WITH soucet AS (SELECT castka AS celkem FROM platby) SELECT celkem FROM soucet;\n",
        solution="WITH soucet AS (SELECT SUM(castka) AS celkem FROM platby) SELECT celkem FROM soucet;\n",
        tests=[show_rows({"platby": table("castka", [2], [5])}, [[7]]), show_rows({"platby": table("castka", [9])}, [[9]]), hide_rows({"platby": table("castka", [1], [1], [1])}, [[3]])])
    s.field(16, ("Vypiš mocniny dvojky od 1, dokud nepřekročí číslo max z tabulky mez. Číslo max je aspoň 1.", "Print the powers of two from 1 while they do not exceed the number max in the table mez. The number max is at least 1."),
        starter="WITH RECURSIVE m(x) AS (SELECT 1 UNION ALL SELECT x + 2 FROM m, mez WHERE x * 2 <= max) SELECT x FROM m;\n",
        solution="WITH RECURSIVE m(x) AS (SELECT 1 UNION ALL SELECT x * 2 FROM m, mez WHERE x * 2 <= max) SELECT x FROM m;\n",
        tests=[show_rows({"mez": table("max", [8])}, [[1], [2], [4], [8]]), show_rows({"mez": table("max", [20])}, [[1], [2], [4], [8], [16]]), hide_rows({"mez": table("max", [1])}, [[1]])])
    s.field(16, ("Tabulka hody (hrac, body). Vypiš hráče, součet jeho bodů a pořadí podle součtu, nejvyšší má pořadí 1.", "Table hody (hrac, body). Print the player, their total and the rank by total, where the highest has rank 1."),
        starter="SELECT hrac, SUM(body), RANK() OVER (ORDER BY SUM(body)) FROM hody GROUP BY hrac;\n",
        solution="SELECT hrac, SUM(body), RANK() OVER (ORDER BY SUM(body) DESC) FROM hody GROUP BY hrac;\n",
        tests=[show_rows({"hody": table("hrac body", ["Ida", 2], ["Lex", 5], ["Ida", 1])}, [["Lex", 5, 1], ["Ida", 3, 2]]),
               show_rows({"hody": table("hrac body", ["Ota", 9], ["Jan", 4])}, [["Ota", 9, 1], ["Jan", 4, 2]]),
               hide_rows({"hody": table("hrac body", ["Sam", 1])}, [["Sam", 1, 1]])])
    s.field(16, ("Vypiš rekurzí čísla od n dolů k 1. Číslo n je v tabulce krok.", "Table krok(n). Print the countdown from n to 1 with recursion."),
        starter="WITH RECURSIVE z(x) AS (SELECT n FROM krok UNION ALL SELECT x - 1 FROM z WHERE x > 0) SELECT x FROM z;\n",
        solution="WITH RECURSIVE z(x) AS (SELECT n FROM krok UNION ALL SELECT x - 1 FROM z WHERE x > 1) SELECT x FROM z;\n",
        tests=[show_rows({"krok": table("n", [3])}, [[3], [2], [1]]), show_rows({"krok": table("n", [5])}, [[5], [4], [3], [2], [1]]), hide_rows({"krok": table("n", [1])}, [[1]])])
