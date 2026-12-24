"""SQL, oblast 4: Město funkcí. CASE, ROUND, ABS, LENGTH, SUBSTR, UPPER, REPLACE, CAST."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r4_d1", "librarian", ("Ukázka: hotové funkce", "Demo: ready-made functions"),
        ("Spusť skript. Lexa ukazuje funkce, které SQL umí samo: dostanou hodnoty v závorce a vrátí výsledek. CASE k tomu vybere jednu z možností podle podmínky.",
         "Run the script. Lexa shows the functions SQL already knows: they take values in parentheses and return a result. CASE adds a way to pick one of several options by condition."),
        code("""
            -- Kolik znaků má název.
            SELECT nazev, LENGTH(nazev) FROM svazky;
            -- Kus textu: od prvního znaku čtyři znaky.
            SELECT SUBSTR(nazev, 1, 4), UPPER(nazev) FROM svazky;
            -- Zaokrouhlení na jedno desetinné místo a vzdálenost od nuly.
            SELECT ROUND(strany / 7.0, 1), ABS(strany - 200) FROM svazky;
            -- CASE vezme první větev, jejíž podmínka platí.
            SELECT nazev, CASE WHEN strany > 300 THEN 'tlustá' ELSE 'útlá' END FROM svazky;
        """),
        tables={"svazky": table("nazev strany", ["Herbar", 120], ["Kronika", 540], ["Atlas", 75])})

    s.write("r4_program", None, ("Kouzlo bez magie", "A spell without magic"),
        ("V městském skladu docházejí svíčky a tentokrát si tabulku založíš vlastními příkazy. CREATE TABLE svice (barva, kusy); vytvoří prázdnou tabulku a INSERT INTO svice VALUES ('rudá', 2), ('bílá', 7); do ní přidá řádky. Založ tabulku svice se sloupci barva a kusy, vlož rudá 2, bílá 7 a modrá 4 a nakonec vypiš barvu těch, kterých je méně než 5.",
         "The town store is running low on candles, and this time you create the table with your own statements. CREATE TABLE svice (barva, kusy); makes an empty table and INSERT INTO svice VALUES ('rudá', 2), ('bílá', 7); adds rows to it. Create the table svice (candles) with the columns barva (colour) and kusy (pieces), insert rudá 2, bílá 7 and modrá 4, then print the colour of those with fewer than 5 pieces."),
        starter=code("""
            -- Nejdřív tabulka, potom řádky, nakonec dotaz.
        """),
        solution=code("""
            CREATE TABLE svice (barva, kusy);
            INSERT INTO svice VALUES ('rudá', 2), ('bílá', 7), ('modrá', 4);
            SELECT barva FROM svice WHERE kusy < 5;
        """),
        tests=[show_rows({}, [["rudá"], ["modrá"]]),
               show_rows({}, [["rudá", 2], ["bílá", 7], ["modrá", 4]], check="SELECT barva, kusy FROM svice"),
               hide_rows({}, [[3, 13]], "obsah tabulky", check="SELECT COUNT(*), SUM(kusy) FROM svice")],
        hints=[("Příkazy jdou za sebou a každý končí středníkem.", "The statements follow one another and each ends with a semicolon."),
               ("Do tabulky se nedá vkládat, dokud neexistuje, a vypisovat má smysl až s řádky.", "You cannot insert into a table before it exists, and printing only makes sense once it has rows.")])

    s.predict("r4_q01", "scribe", ("Předpověz: písař stříhá slova", "Predict: the scribe cuts words"),
        ("Písař zkouší nástroje na text. SUBSTR(slovo, 2, 3) vezme tři znaky od druhého, REPLACE(text, co, čím) vymění všechny výskyty. Co skript vypíše?",
         "The scribe tries out his text tools. SUBSTR(word, 2, 3) takes three characters starting at the second, REPLACE(text, what, with) swaps every occurrence. What does the script print?"),
        code("""
            SELECT SUBSTR('pergamen', 2, 3), LENGTH('pergamen');
            SELECT UPPER('ink') || SUBSTR('pero', 3);
            SELECT REPLACE('kakao', 'ka', 'po');
        """), "erg|8\nINKro\npopoo",
        hints=[("Znaky se počítají od jedničky.", "Characters are counted from one."),
               ("Bez třetího čísla bere SUBSTR všechno až do konce.", "Without the third number SUBSTR takes everything up to the end.")])

    s.write("r4_q02", "messenger", ("Štítky na balíky", "Tags for parcels"),
        ("Posel lepí na balíky štítky jako DUB-12: první tři písmena cíle velkými, pomlčka a číslo balíku. V tabulce baliky jsou sloupce cil a cislo. Vypiš štítek pro každý balík. Když má cíl méně než tři písmena, použijí se všechna.",
         "The messenger sticks tags like DUB-12 on parcels: the first three letters of the destination in capitals, a hyphen and the parcel number. The table baliky has the columns cil (destination) and cislo (number). Print the tag of every parcel. If the destination has fewer than three letters, all of them are used."),
        starter=code("""
            SELECT cil || '-' || cislo
            FROM baliky;
        """),
        solution=code("""
            SELECT UPPER(SUBSTR(cil, 1, 3)) || '-' || cislo
            FROM baliky;
        """),
        tests=[show_rows({"baliky": table("cil cislo", ["Dubno", 12], ["Vrbice", 3])}, [["DUB-12"], ["VRB-3"]]),
               show_rows({"baliky": table("cil cislo", ["kamenec", 100])}, [["KAM-100"]]),
               hide_rows({"baliky": table("cil cislo", ["As", 7], ["Lom", 8])}, [["AS-7"], ["LOM-8"]], "krátký cíl")],
        hints=[("Nejdřív vyřízni začátek slova, potom ho převeď na velká písmena.", "First cut out the start of the word, then turn it into capitals."),
               ("Funkce se dají vnořit: výsledek vnitřní se stane vstupem vnější.", "Functions can be nested: the result of the inner one becomes the input of the outer one.")])

    s.fix("r4_q03", "librarian", ("Oprav: žádná kniha není obří", "Fix: no book is ever huge"),
        ("Lexa třídí svazky: nad 500 stran je obří, nad 100 silný, ostatní tenké. Dotaz nad tabulkou knihy (nazev, strany) ale označí i kroniku o 900 stranách jen jako silnou. Oprav ho.",
         "Lexa sorts the volumes: over 500 pages is huge (obří), over 100 thick (silný), the rest thin (tenký). But the query on the table knihy (nazev, strany) marks even a 900-page chronicle as merely thick. Fix it."),
        starter=code("""
            SELECT nazev,
                   CASE
                       WHEN strany > 100 THEN 'silný'
                       WHEN strany > 500 THEN 'obří'
                       ELSE 'tenký'
                   END
            FROM knihy;
        """),
        solution=code("""
            SELECT nazev,
                   CASE
                       WHEN strany > 500 THEN 'obří'
                       WHEN strany > 100 THEN 'silný'
                       ELSE 'tenký'
                   END
            FROM knihy;
        """),
        tests=[show_rows({"knihy": table("nazev strany", ["Kronika", 900], ["Zpěvník", 140], ["Leták", 8])},
                         [["Kronika", "obří"], ["Zpěvník", "silný"], ["Leták", "tenký"]]),
               show_rows({"knihy": table("nazev strany", ["Atlas", 620], ["Deník", 99])}, [["Atlas", "obří"], ["Deník", "tenký"]]),
               hide_rows({"knihy": table("nazev strany", ["Přesně", 500], ["Stovka", 100], ["Přes", 501])},
                         [["Přesně", "silný"], ["Stovka", "tenký"], ["Přes", "obří"]], "na hraně")],
        hints=[("Kterou větev CASE zkusí jako první pro knihu o 900 stranách?", "Which branch does CASE try first for a 900-page book?"),
               ("CASE skončí u první pravdivé podmínky, proto musí ta přísnější stát výš.", "CASE stops at the first true condition, so the stricter one must stand higher.")])

    s.predict("r4_q04", "alchemist", ("Předpověz: odměrky", "Predict: measuring cups"),
        ("Alchymistka porovnává, jak se čísla mění. CAST(x AS INTEGER) udělá celé číslo tak, že desetinnou část zahodí. ROUND zaokrouhluje a jeho výsledek je desetinné číslo, takže se vypíše s tečkou. Co skript vypíše?",
         "The alchemist compares how numbers change. CAST(x AS INTEGER) makes a whole number by throwing the decimal part away. ROUND rounds and its result is a decimal number, so it prints with a dot. What does the script print?"),
        code("""
            SELECT CAST(7.9 AS INTEGER), ROUND(7.9);
            SELECT ROUND(2.0 / 3, 2), ABS(3 - 10);
            SELECT '12' || 3, CAST('12' AS INTEGER) + 3;
        """), "7|8.0\n0.67|7\n123|15",
        hints=[("Jedna funkce odřezává, druhá zaokrouhluje k nejbližšímu.", "One function cuts off, the other rounds to the nearest."),
               ("Dvě svislé čáry z čísel udělají text, plus z nich počítá.", "Two vertical bars make text out of numbers, plus calculates with them.")])

    s.blanks("r4_q05", "architect", ("Doplň: kontrola sklonu", "Fill in: checking the slope"),
        ("Architekt měří sklon střechy. Od plánovaných 45 stupňů se smí lišit nejvýš o 3 na kteroukoli stranu. Tabulka strechy má sloupce dum a sklon. Doplň dotaz, aby u každého domu vypsal sedí, nebo předělat.",
         "The architect measures roof slopes. From the planned 45 degrees a roof may differ by at most 3 either way. The table strechy has the columns dum (house) and sklon (slope). Complete the query so that for every house it prints sedí (fine) or předělat (redo)."),
        starter=code("""
            SELECT dum,
                   CASE
                       WHEN ____(sklon - 45) <= 3 ____ 'sedí'
                       ELSE 'předělat'
                   ____
            FROM strechy;
        """),
        solution=code("""
            SELECT dum,
                   CASE
                       WHEN ABS(sklon - 45) <= 3 THEN 'sedí'
                       ELSE 'předělat'
                   END
            FROM strechy;
        """),
        tests=[show_rows({"strechy": table("dum sklon", ["radnice", 46], ["sýpka", 52], ["mlýn", 41])},
                         [["radnice", "sedí"], ["sýpka", "předělat"], ["mlýn", "předělat"]]),
               show_rows({"strechy": table("dum sklon", ["lázně", 43])}, [["lázně", "sedí"]]),
               hide_rows({"strechy": table("dum sklon", ["věž", 48], ["brána", 42], ["stáj", 49])},
                         [["věž", "sedí"], ["brána", "sedí"], ["stáj", "předělat"]], "přesně o 3")],
        hints=[("Potřebuješ funkci, která z rozdílu -4 udělá 4.", "You need a function that turns a difference of -4 into 4."),
               ("Větev CASE má podobu WHEN podmínka THEN hodnota a celé CASE se uzavírá slovem END.", "A CASE branch reads WHEN condition THEN value and the whole CASE is closed with END.")])

    s.blanks("r4_q06", "messenger", ("Doplň: telegram bez STOP", "Fill in: a telegram without STOP"),
        ("Zprávy z vedlejšího města chodí se slovem STOP místo tečky. Posel chce v tabulce zpravy (text) každé STOP nahradit tečkou a vedle vypsat, kolik znaků má hotová zpráva. Doplň dotaz.",
         "Messages from the next town arrive with the word STOP instead of a full stop. In the table zpravy (text) the messenger wants every STOP replaced by a dot, and next to it the number of characters of the finished message. Complete the query."),
        starter=code("""
            SELECT ____(text, 'STOP', '.'),
                   ____(REPLACE(text, 'STOP', '.'))
            FROM zpravy;
        """),
        solution=code("""
            SELECT REPLACE(text, 'STOP', '.'),
                   LENGTH(REPLACE(text, 'STOP', '.'))
            FROM zpravy;
        """),
        tests=[show_rows({"zpravy": table("text", ["Přijdu STOP"], ["Ne STOP Ano STOP"])}, [["Přijdu .", 8], ["Ne . Ano .", 10]]),
               show_rows({"zpravy": table("text", ["KlidSTOP"])}, [["Klid.", 5]]),
               hide_rows({"zpravy": table("text", ["bez tečky"], [""])}, [["bez tečky", 9], ["", 0]], "není co nahradit")],
        hints=[("Jedna funkce vyměňuje části textu, druhá počítá znaky.", "One function swaps parts of a text, the other counts characters."),
               ("Funkce na délku textu se jmenuje jako anglické slovo pro délku.", "The function for length is named simply after the English word for it.")])

    s.write("r4_q07", "scribe", ("Úzké hřbety", "Narrow spines"),
        ("Na hřbet knihy se vejde jen 10 znaků. Delší názvy písař zkrátí na prvních 10 znaků a přidá tři tečky (...). Kratší a přesně desetiznakové nechá být. Vypiš z tabulky svazky (nazev) text na hřbet pro každý svazek.",
         "Only 10 characters fit on a book's spine. The scribe shortens longer titles to the first 10 characters and adds three dots (...). Shorter ones and those of exactly 10 characters stay as they are. From the table svazky (nazev) print the spine text of every volume."),
        starter=code("""
            SELECT SUBSTR(nazev, 1, 10)
            FROM svazky;
        """),
        solution=code("""
            SELECT CASE
                       WHEN LENGTH(nazev) > 10 THEN SUBSTR(nazev, 1, 10) || '...'
                       ELSE nazev
                   END
            FROM svazky;
        """),
        tests=[show_rows({"svazky": table("nazev", ["Bylinář severu"], ["Runy"])}, [["Bylinář se..."], ["Runy"]]),
               show_rows({"svazky": table("nazev", ["Dějiny Věže"], ["O vlcích"])}, [["Dějiny Věž..."], ["O vlcích"]]),
               hide_rows({"svazky": table("nazev", ["Deset znak"], ["Jedenáct zn"])}, [["Deset znak"], ["Jedenáct z..."]], "přesně deset")],
        hints=[("Tři tečky patří jen k názvům, které se opravdu zkracují.", "The three dots belong only to titles that really get shortened."),
               ("Rozhodni podle LENGTH a v každé větvi CASE vrať jiný text.", "Decide by LENGTH and return a different text in each CASE branch.")])

    s.predict("r4_q08", "librarian", ("Předpověz: regály podle písmene", "Predict: shelves by letter"),
        ("Krátký CASE porovnává jednu hodnotu s možnostmi za WHEN. Když žádná nesedí a ELSE chybí, vyjde prázdná hodnota NULL. ORDER BY kniha řádky seřadí podle abecedy, přičemž velká písmena jdou před malými. Co skript vypíše?",
         "The short form of CASE compares one value with the options after WHEN. If none matches and ELSE is missing, the empty value NULL comes out. ORDER BY kniha sorts the rows alphabetically, with capital letters before small ones. What does the script print?"),
        code("""
            SELECT kniha,
                   CASE SUBSTR(kniha, 1, 1)
                       WHEN 'A' THEN 'sever'
                       WHEN 'B' THEN 'jih'
                   END
            FROM police
            ORDER BY kniha;
        """), "Atlas|sever\nBáje|jih\nCeny|NULL\nalmanach|NULL",
        tables={"police": table("kniha", ["Atlas"], ["Báje"], ["Ceny"], ["almanach"])},
        hints=[("U každé knihy nejdřív zjisti, co vrátí SUBSTR.", "For every book first work out what SUBSTR returns."),
               ("Porovnání = rozlišuje velká a malá písmena.", "The = comparison tells capital and small letters apart.")])

    s.write("r4_q09", "alchemist", ("Zkouška tinktur", "Testing the tinctures"),
        ("Každá tinktura má předepsanou sílu cil a naměřenou namereno. Liší-li se nejvýš o 2, je hotová. Je-li o víc slabší, napiš přidat, je-li o víc silnější, napiš ředit. Vypiš z tabulky tinktury název (nazev) a verdikt: hotová, přidat, nebo ředit.",
         "Every tincture has a prescribed strength cil and a measured one namereno. If they differ by at most 2, it is done. If it is weaker by more, write přidat (add), if stronger by more, write ředit (dilute). From the table tinktury print the name (nazev) and the verdict: hotová (done), přidat or ředit."),
        starter=code("""
            SELECT nazev, 'hotová'
            FROM tinktury;
        """),
        solution=code("""
            SELECT nazev,
                   CASE
                       WHEN ABS(cil - namereno) <= 2 THEN 'hotová'
                       WHEN namereno < cil THEN 'přidat'
                       ELSE 'ředit'
                   END
            FROM tinktury;
        """),
        tests=[show_rows({"tinktury": table("nazev cil namereno", ["kozlík", 20, 19], ["arnika", 15, 8], ["pelyněk", 10, 18])},
                         [["kozlík", "hotová"], ["arnika", "přidat"], ["pelyněk", "ředit"]]),
               show_rows({"tinktury": table("nazev cil namereno", ["máta", 30, 30])}, [["máta", "hotová"]]),
               hide_rows({"tinktury": table("nazev cil namereno", ["a", 12, 10], ["b", 12, 14], ["c", 12, 9], ["d", 12, 15])},
                         [["a", "hotová"], ["b", "hotová"], ["c", "přidat"], ["d", "ředit"]], "na hraně")],
        hints=[("Nejdřív vyřeš, jestli je tinktura hotová, a až potom kterým směrem se liší.", "First settle whether the tincture is done and only then which way it differs."),
               ("Větve CASE se zkoušejí shora, takže ve druhé už víš, že rozdíl je velký.", "CASE branches are tried from the top, so in the second one you already know the difference is big.")])

    s.fix("r4_q10", "architect", ("Oprav: třetiny hradby", "Fix: thirds of the wall"),
        ("Architekt dělí úseky hradby na tři stejné díly a chce délku dílu na jedno desetinné místo. Jeho dotaz nad tabulkou hradby (usek, delka) ale u desetimetrového úseku ukazuje 3.0 místo 3.3. Oprav ho.",
         "The architect splits sections of the wall into three equal parts and wants the length of a part to one decimal place. But his query on the table hradby (usek, delka) shows 3.0 instead of 3.3 for a ten-metre section. Fix it."),
        starter=code("""
            SELECT usek, ROUND(delka / 3, 1)
            FROM hradby;
        """),
        solution=code("""
            SELECT usek, ROUND(delka / 3.0, 1)
            FROM hradby;
        """),
        tests=[show_rows({"hradby": table("usek delka", ["sever", 10], ["jih", 12])}, [["sever", 3.3], ["jih", 4.0]]),
               show_rows({"hradby": table("usek delka", ["východ", 20])}, [["východ", 6.7]]),
               hide_rows({"hradby": table("usek delka", ["kus", 1], ["nic", 0])}, [["kus", 0.3], ["nic", 0.0]], "kratší než tři metry")],
        hints=[("Co spočítá delka / 3 ještě předtím, než na řadu přijde ROUND?", "What does delka / 3 compute before ROUND gets its turn?"),
               ("Dvě celá čísla se dělí celočíselně. Zaokrouhlovat pak už není co.", "Two whole numbers divide as whole numbers. There is nothing left to round after that.")])

    s.write("r4_q11", "scribe", ("Čistopis", "A clean copy"),
        ("Učeň opsal listiny s chybami: místo mezery občas nechal podtržítko a místo slova král napsal kral. Z tabulky listiny (radek) vypiš opravený řádek a vedle počet znaků, které má po opravě. Jiné chyby neřeš.",
         "An apprentice copied documents with mistakes: now and then he left an underscore instead of a space and wrote kral instead of král (king). From the table listiny (radek) print the corrected line and next to it the number of characters it has after correction. Ignore other mistakes."),
        starter=code("""
            SELECT radek, LENGTH(radek)
            FROM listiny;
        """),
        solution=code("""
            SELECT REPLACE(REPLACE(radek, '_', ' '), 'kral', 'král'),
                   LENGTH(REPLACE(REPLACE(radek, '_', ' '), 'kral', 'král'))
            FROM listiny;
        """),
        tests=[show_rows({"listiny": table("radek", ["kral_dal_slib"], ["dopis pro kralovnu"])}, [["král dal slib", 13], ["dopis pro královnu", 18]]),
               show_rows({"listiny": table("radek", ["nový_most"])}, [["nový most", 9]]),
               hide_rows({"listiny": table("radek", ["bez chyb"], ["__"], ["kral_kral"])}, [["bez chyb", 8], ["  ", 2], ["král král", 9]], "víc chyb v řádku")],
        hints=[("Jeden REPLACE opraví jeden druh chyby. Jak opravíš dva?", "One REPLACE fixes one kind of mistake. How do you fix two?"),
               ("Výsledek prvního REPLACE se stane textem, který zpracuje druhý.", "The result of the first REPLACE becomes the text the second one works on.")])

    s.modify("r4_q12", "alchemist", ("Uprav: tři druhy štítků", "Modify: three kinds of labels"),
        ("Dotaz dává lahvím štítek plná, nebo prázdná a jméno vypisuje, jak je zapsané. Alchymistka chce jméno velkými písmeny a tři stavy: prázdná při 0 ml, dolít pod 100 ml a plná od 100 ml výš. Uprav dotaz nad tabulkou lahve (nazev, ml).",
         "The query labels bottles plná (full) or prázdná (empty) and prints the name as written. The alchemist wants the name in capitals and three states: prázdná at 0 ml, dolít (top up) below 100 ml and plná from 100 ml up. Change the query on the table lahve (nazev, ml)."),
        starter=code("""
            SELECT nazev,
                   CASE
                       WHEN ml = 0 THEN 'prázdná'
                       ELSE 'plná'
                   END
            FROM lahve;
        """),
        solution=code("""
            SELECT UPPER(nazev),
                   CASE
                       WHEN ml = 0 THEN 'prázdná'
                       WHEN ml < 100 THEN 'dolít'
                       ELSE 'plná'
                   END
            FROM lahve;
        """),
        tests=[show_rows({"lahve": table("nazev ml", ["rum", 250], ["med", 40], ["olej", 0])},
                         [["RUM", "plná"], ["MED", "dolít"], ["OLEJ", "prázdná"]]),
               show_rows({"lahve": table("nazev ml", ["ocet", 180])}, [["OCET", "plná"]]),
               hide_rows({"lahve": table("nazev ml", ["a", 100], ["b", 99], ["c", 1])},
                         [["A", "plná"], ["B", "dolít"], ["C", "dolít"]], "kolem stovky")],
        hints=[("Kam mezi stávající větve patří ta nová?", "Where among the existing branches does the new one belong?"),
               ("Po vyřízení nuly stačí u prostředního stavu jediné porovnání.", "Once zero is handled, the middle state needs just one comparison.")])

    s.hack("r4_q13", "architect", ("Cvičný hack: padající regál", "Practice hack: falling shelf"),
        ("Architekt na tebe shodí regál. Kouzlo si založí tabulku knihy se třemi názvy (CREATE TABLE, INSERT), váhu regálu spočítá dotazem v závorce z délek názvů a CASE rozhodne, na koho regál spadne. Uprav řádky s [EDIT], aby tě regál neporanil.",
         "The architect drops a shelf on you. The spell creates a table knihy with three titles (CREATE TABLE, INSERT), a query in parentheses works out the weight of the shelf from the lengths of the titles and CASE decides whom it falls on. Change the lines marked [EDIT] so the shelf does not hurt you."),
        "regal",
        code("""
            CREATE TABLE knihy (nazev);
            INSERT INTO knihy VALUES ('Atlas'), ('Bestiář'), ('Lexikon');
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT SUM(LENGTH(nazev)) FROM knihy);               -- [EDIT]
            UPDATE spell SET target = CASE WHEN damage > 30 THEN 'guardian' ELSE 'player' END;  -- [EDIT]
        """),
        code("""
            CREATE TABLE knihy (nazev);
            INSERT INTO knihy VALUES ('Atlas'), ('Bestiář'), ('Lexikon');
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT SUM(LENGTH(nazev)) FROM knihy);               -- [EDIT]
            UPDATE spell SET target = CASE WHEN damage > 10 THEN 'guardian' ELSE 'player' END;  -- [EDIT]
        """),
        hints=[("Spočítej, kolik znaků mají všechny tři názvy dohromady.", "Count how many characters the three titles have together."),
               ("CASE pošle regál na sesílatele jen tehdy, když jeho podmínka platí.", "CASE sends the shelf at the caster only when its condition holds.")])

    # ---- malé úlohy polních úkolů

    s.field(4, ("Tabulka cedule: vypiš napis velkými písmeny.", "Table cedule: print napis in capitals."),
        starter="SELECT LENGTH(napis)\nFROM cedule;\n", solution="SELECT UPPER(napis)\nFROM cedule;\n",
        tests=[show_rows({"cedule": table("napis", ["stop"], ["pozor"])}, [["STOP"], ["POZOR"]]),
               show_rows({"cedule": table("napis", ["most"])}, [["MOST"]]), hide_rows({"cedule": table("napis", ["A1"])}, [["A1"]])])
    s.field(4, ("Tabulka kody: vypiš poslední tři znaky sloupce kod.", "Table kody: print the last three characters of the column kod."),
        starter="SELECT SUBSTR(kod, 1, 3)\nFROM kody;\n", solution="SELECT SUBSTR(kod, -3)\nFROM kody;\n",
        tests=[show_rows({"kody": table("kod", ["AB-417"])}, [["417"]]), show_rows({"kody": table("kod", ["mlýn9"], ["XY123"])}, [["ýn9"], ["123"]]),
               hide_rows({"kody": table("kod", ["abc"])}, [["abc"]])])
    s.field(4, ("Tabulka vahy: vypiš, o kolik se liší leva a prava, vždy jako kladné číslo.", "Table vahy: print how much leva and prava differ, always as a positive number."),
        starter="SELECT leva - prava\nFROM vahy;\n", solution="SELECT ABS(leva - prava)\nFROM vahy;\n",
        tests=[show_rows({"vahy": table("leva prava", [3, 9])}, [[6]]), show_rows({"vahy": table("leva prava", [8, 5])}, [[3]]),
               hide_rows({"vahy": table("leva prava", [4, 4])}, [[0]])])
    s.field(4, ("Tabulka brany: vypiš otevřeno, když je klic 1, jinak zavřeno.", "Table brany: print otevřeno when klic is 1, otherwise zavřeno."),
        starter="SELECT CASE WHEN klic = 1 THEN 'zavřeno' ELSE 'otevřeno' END\nFROM brany;\n",
        solution="SELECT CASE WHEN klic = 1 THEN 'otevřeno' ELSE 'zavřeno' END\nFROM brany;\n",
        tests=[show_rows({"brany": table("klic", [1], [0])}, [["otevřeno"], ["zavřeno"]]), show_rows({"brany": table("klic", [1])}, [["otevřeno"]]),
               hide_rows({"brany": table("klic", [2])}, [["zavřeno"]])])
    s.field(4, ("Tabulka mince: vypiš hodnotu cena zaokrouhlenou na jedno desetinné místo.", "Table mince: print cena rounded to one decimal place."),
        starter="SELECT CAST(cena AS INTEGER)\nFROM mince;\n", solution="SELECT ROUND(cena, 1)\nFROM mince;\n",
        tests=[show_rows({"mince": table("cena", [2.46])}, [[2.5]]), show_rows({"mince": table("cena", [7.12], [3.0])}, [[7.1], [3.0]]),
               hide_rows({"mince": table("cena", [0.04])}, [[0.0]])])
    s.field(4, ("Tabulka listy: odstraň z textu ve sloupci slova všechny vykřičníky.", "Table listy: remove every exclamation mark from the text slova."),
        starter="SELECT REPLACE(slova, '!', ' ')\nFROM listy;\n", solution="SELECT REPLACE(slova, '!', '')\nFROM listy;\n",
        tests=[show_rows({"listy": table("slova", ["Pozor!"])}, [["Pozor"]]), show_rows({"listy": table("slova", ["!!a!"])}, [["a"]]),
               hide_rows({"listy": table("slova", ["klid"])}, [["klid"]])])
