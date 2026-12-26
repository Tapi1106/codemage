"""SQL: kouzla bossů a cvičné kouzlo Ady. Značky [EDIT] označují řádky, které stojí za úpravu.

Každé kouzlo drží cíl na hráči pojistka (poslední dva příkazy), dokud je ve skriptu chyba z látky oblasti.
"""
from kit import code

BEZ_KLICE = "NOT EXISTS (SELECT * FROM klic)"


def fill(s):
    s.boss_spell("p_ada_cvicne", "cvicne", code("""
        -- Cvičné kouzlo mistryně Ady
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = 10;              -- [EDIT]
        """), ("Sloupec damage říká, jak silný zásah bude.", "The column damage says how strong the hit will be."))

    def spell(spell_id, entry, element, source, poznamka, zamek, cs, en):
        """zamek je podmínka pojistky, poznamka ji vysvětlí hráči."""
        s.boss_spell(spell_id, entry, code(source) + (
            f"UPDATE spell SET element = '{element}';\n"
            "UPDATE spell SET target = 'player';  -- [EDIT]\n"
            f"-- pojistka: {poznamka}\n"
            f"UPDATE spell SET target = 'player' WHERE {zamek};\n"
            f"UPDATE spell SET hit = 0 WHERE target = 'guardian' AND {zamek};\n"), (cs, en))

    # ---- oblast 1: výrazy

    spell("r1_tlak", "tlak", "earth", """
        -- Strážce Typů: Tlak
        CREATE TABLE stit (sila INTEGER);
        INSERT INTO stit VALUES (3);  -- [EDIT]
        UPDATE spell SET damage = 100 / (SELECT sila FROM stit);  -- [EDIT]
        """, "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "(SELECT 100 % sila FROM stit) <> 0",
        "Pojistka drží kouzlo na tobě, dokud po dělení stovky štítem zbývá zbytek (%). Kterým číslem jde sto rozdělit beze zbytku?",
        "The safeguard keeps the spell on you while dividing one hundred by the shield leaves a remainder (%). Which number divides one hundred evenly?")

    spell("r1_naboj", "naboj", "fire", """
        -- Strážce Typů: Dvojitý náboj
        UPDATE spell SET damage =
              240 / MAX(1, 10)   -- [EDIT]
            + 240 / MAX(1, 12);  -- [EDIT]
        """, "dokud je náboj přetížený (víc než 40), vrací se na tebe", "damage > 40",
        "Přetížený náboj, tedy silnější než 40, se vždycky vrátí na tebe. Nejdřív ho zeslab přes dělitele, potom teprve má smysl měnit cíl.",
        "An overloaded charge, stronger than 40, always returns to you. Weaken it through the divisors first; only then does changing the target make sense.")

    spell("r1_obr", "obr", "fire", """
        -- Strážce Typů: Obr
        CREATE TABLE obr (vyska INTEGER);
        INSERT INTO obr VALUES (125);  -- [EDIT]
        UPDATE spell SET damage = (SELECT vyska % 100 FROM obr);
        """, "dokud má Obr aspoň jednu celou stovku, vrací se na tebe", "(SELECT vyska / 100 FROM obr) > 0",
        "Znak % dá zbytek po dělení a dělení celých čísel počet celých stovek. Obr zasáhne zbytkem, ale drží ho stovky. Jaké číslo nemá ani jednu celou stovku, a přitom mu zbytek zůstane?",
        "The % sign gives the remainder and whole number division the number of whole hundreds. The Giant hits with the remainder but the hundreds hold him. Which number has no whole hundred and still leaves a remainder?")

    spell("r1_presnost", "presnost", "lightning", """
        -- Strážce Typů: Přesná rána
        CREATE VIEW klic AS SELECT 7 / 2 AS vzdalenost;  -- [EDIT] má to být 3.5
        UPDATE spell SET damage = 18;
        UPDATE spell SET hit = (SELECT vzdalenost < 5 FROM klic);  -- [EDIT]
        """, "dokud je vzdálenost změřená nepřesně, vrací se rána na tebe", "(SELECT vzdalenost FROM klic) < 3.5",
        "Dělení dvou celých čísel zahodí desetinnou část, a tak ze vzdálenosti zbylo jen celé číslo. Nepřesná rána se vrací na tebe. Jak dát databázi najevo, že má počítat s desetinami?",
        "Dividing two whole numbers throws the fraction away, so only a whole number is left of the distance. An imprecise strike returns to you. How do you tell the database to count with decimals?")

    # ---- oblast 2: WHERE

    spell("r2_kousnuti", "kousnuti", "earth", """
        -- Dvouhlavý Vlk: Kousnutí (vzdálenost 6, životy 40)
        CREATE VIEW klic AS SELECT 'daleko' AS stopa WHERE 6.0 < 5;  -- [EDIT] stojíš dál než 5 sáhů?
        UPDATE spell SET damage = 20;
        UPDATE spell SET hit = 0;
        UPDATE spell SET hit = 1 WHERE 6.0 < 4 OR 40 < 50;  -- [EDIT]
        """, "dokud nejsi daleko, vrací se kousnutí na tebe", BEZ_KLICE,
        "WHERE pustí řádek, jen když podmínka platí. Klíč má vzniknout, když stojíš daleko. Přečti to porovnání nahlas: neptá se na opak?",
        "WHERE lets a row through only when the condition holds. The key should appear when you stand far away. Read that comparison aloud: does it ask the opposite?")

    spell("r2_obe_hlavy", "skok", "lightning", """
        -- Dvouhlavý Vlk: Dvojitý skok (štít 0, blízko 1)
        CREATE VIEW klic AS SELECT 'volno' AS stopa
            WHERE NOT 0 = 1 AND NOT 1 = 1;  -- [EDIT] má znamenat totéž co NOT (0 = 1 AND 1 = 1)
        UPDATE spell SET damage = 25;
        UPDATE spell SET hit = 0;
        UPDATE spell SET hit = 1 WHERE NOT (0 = 1 AND 1 = 1);  -- [EDIT]
        """, "dokud není volno, vrací se skok na tebe", BEZ_KLICE,
        "„Neplatí obojí najednou“ je něco jiného než „neplatí ani jedno“. Když NOT rozdělíš na obě části podmínky, změní se i spojka mezi nimi.",
        "\"Not both at once\" differs from \"neither of them\". When you split NOT over both parts of a condition, the operator between them changes too.")

    spell("r2_vyti", "vyti", "ice", """
        -- Dvouhlavý Vlk: Vytí za úplňku (měsíc 2)
        CREATE VIEW klic AS SELECT 'klid' AS stopa WHERE 2 BETWEEN 0 AND 1;  -- [EDIT]
        UPDATE spell SET damage = 35;
        UPDATE spell SET hit = 2 BETWEEN 1 AND 3;  -- [EDIT]
        """, "dokud měsíc nepřinese klid, vrací se vytí na tebe", BEZ_KLICE,
        "BETWEEN zahrnuje obě meze. Klid nastane, když do nich padne i úplněk, tedy dvojka. Kterou mez posuneš?",
        "BETWEEN includes both limits. Calm comes when the full moon, number two, falls between them. Which limit will you move?")

    # ---- oblast 3: ORDER BY, LIMIT, COUNT

    spell("r3_lavina", "lavina", "earth", """
        -- Lavinový Golem: Lavina
        CREATE TABLE balvany (vaha INTEGER);
        INSERT INTO balvany VALUES (3), (1), (5), (2), (4);
        CREATE VIEW klic AS SELECT vaha FROM balvany ORDER BY vaha LIMIT 1;  -- [EDIT] první má být nejtěžší
        UPDATE spell SET damage = (SELECT COUNT(*) * 6 FROM balvany);  -- [EDIT]
        """, "dokud nevede nejtěžší balvan (5), vrací se lavina na tebe", "(SELECT vaha FROM klic) <> 5",
        "LIMIT 1 nechá jen první řádek, a který to bude, rozhodne řazení. ORDER BY řadí od nejmenšího. Jak se směr otočí?",
        "LIMIT 1 keeps only the first row, and the order decides which one it is. ORDER BY sorts from the smallest. How do you turn the direction around?")

    spell("r3_otresy", "otresy", "lightning", """
        -- Lavinový Golem: Otřesy
        CREATE TABLE radky (r INTEGER);
        CREATE TABLE sloupce (k INTEGER);
        INSERT INTO radky VALUES (0), (1), (2);
        INSERT INTO sloupce VALUES (0), (1), (2);
        CREATE VIEW otresy AS SELECT COUNT(*) AS pocet FROM radky CROSS JOIN sloupce
            WHERE k < 3;  -- [EDIT]
        UPDATE spell SET damage = (SELECT pocet * 3 FROM otresy);
        """, "dokud je otřesů víc než 6, vrací se na tebe", "(SELECT pocet FROM otresy) > 6",
        "Dvě tabulky dohromady dávají každou dvojici, teď tedy tři krát tři. Pojistka snese nejvýš šest otřesů. Kolik sloupců smí projít podmínkou?",
        "Two tables together give every pair, so three times three now. The safeguard tolerates at most six tremors. How many columns may pass the condition?")

    spell("r3_valouny", "valouny", "earth", """
        -- Lavinový Golem: Valouny
        CREATE TABLE valouny (vyska INTEGER);
        INSERT INTO valouny VALUES (2), (4), (4), (6), (10);
        CREATE VIEW klic AS SELECT COUNT(vyska) AS ruznych FROM valouny;  -- [EDIT] každou výšku počítej jednou
        UPDATE spell SET damage = (SELECT COUNT(*) * 4 FROM valouny);  -- [EDIT]
        """, "dokud nesedí počet různých výšek (4), vrací se valouny na tebe", "(SELECT ruznych FROM klic) <> 4",
        "COUNT počítá každý řádek, i když se hodnota opakuje. Které slovo opakované hodnoty vynechá?",
        "COUNT counts every row even when the value repeats. Which word leaves the repeated values out?")

    # ---- oblast 4: CASE a funkce

    spell("r4_katalog", "katalog", "arcane", """
        -- Archivář: Nekonečný katalog
        CREATE VIEW klic AS SELECT UPPER(SUBSTR('svazek', 1, 3)) AS heslo;  -- [EDIT]
        UPDATE spell SET damage = LENGTH('svazek') * 4;  -- [EDIT]
        """, "dokud heslo není VAZ, vrací se katalog na tebe", "(SELECT heslo FROM klic) <> 'VAZ'",
        "SUBSTR(text, od, kolik) vyřízne kus textu a znaky počítá od jedničky. Najdi ve slově svazek, kde heslo začíná.",
        "SUBSTR(text, from, how many) cuts a piece out of the text and counts characters from one. Find where the password starts in the word svazek.")

    spell("r4_odkaz", "odkaz", "fire", """
        -- Archivář: Kopie kletby
        UPDATE spell SET damage = 24;  -- [EDIT]
        CREATE VIEW klic AS SELECT CASE
            WHEN 24 > 10 THEN 'originál'  -- [EDIT]
            WHEN 24 > 20 THEN 'kopie' END AS kletba;
        """, "dokud CASE nevybere kopii, vrací se kletba na tebe", "(SELECT kletba FROM klic) <> 'kopie'",
        "CASE zkouší větve shora a vezme první, která platí. Ke druhé se teď nikdy nedostane. Co musí platit o první větvi?",
        "CASE tries the branches from the top and takes the first true one. It never gets to the second now. What must hold for the first branch?")

    spell("r4_pretizeni", "pretizeni", "lightning", """
        -- Archivář: Přetížená kletba
        CREATE VIEW klic AS SELECT ROUND(10 / 4) AS zavora;  -- [EDIT] 2.5 se zaokrouhlí na 3
        UPDATE spell SET damage = CAST(30.4 AS INTEGER);  -- [EDIT]
        """, "dokud závora není 3, vrací se kletba na tebe", "(SELECT zavora FROM klic) <> 3",
        "ROUND dostane až výsledek dělení, a ten je u dvou celých čísel zase celý. Zaokrouhlit jde jen to, co desetinnou část ještě má.",
        "ROUND receives the result of the division, and with two whole numbers that is whole again. Only something that still has a fraction can be rounded.")

    # ---- oblast 5: skupiny

    spell("r5_hlavy", "hlavy", "ice", """
        -- Hydra: Útok všech hlav
        CREATE TABLE hlavy (tlama TEXT, kousnuti INTEGER);
        INSERT INTO hlavy VALUES ('ledová', 6), ('ledová', 8), ('ledová', 10);
        CREATE VIEW klic AS SELECT tlama FROM hlavy GROUP BY tlama
            HAVING COUNT(*) > 3;  -- [EDIT] má najít trojici hlav
        UPDATE spell SET damage = (SELECT SUM(kousnuti) FROM hlavy);  -- [EDIT]
        """, "dokud se nenajde trojice hlav, vrací se útok na tebe", BEZ_KLICE,
        "HAVING vybírá celé skupiny podle toho, kolik mají řádků. Ledové hlavy jsou tři. Projde trojka podmínkou?",
        "HAVING picks whole groups by how many rows they have. There are three ice heads. Does three pass the condition?")

    spell("r5_jed", "jed", "earth", """
        -- Hydra: Jedovatý dech
        CREATE TABLE dech (pismeno TEXT);
        INSERT INTO dech VALUES ('s'), ('s'), ('s'), ('s'), ('s');  -- [EDIT]
        CREATE VIEW klic AS SELECT pismeno FROM dech GROUP BY pismeno HAVING COUNT(*) = 1;
        UPDATE spell SET damage = (SELECT COUNT(*) * 5 FROM dech);  -- [EDIT]
        """, "dokud je dech bez písmene, které zazní jen jednou, vrací se na tebe", BEZ_KLICE,
        "GROUP BY dá stejná písmena do jedné skupiny a klíč hledá skupinu s jediným řádkem. Teď je skupina jen jedna a má pět řádků.",
        "GROUP BY puts equal letters into one group and the key looks for a group with a single row. Right now there is one group and it has five rows.")

    spell("r5_utoky", "utoky", "lightning", """
        -- Hydra: Dvojitý úder
        CREATE TABLE udery (sila INTEGER);
        INSERT INTO udery VALUES (7), (9);  -- [EDIT]
        CREATE VIEW klic AS SELECT AVG(sila) AS prumer FROM udery WHERE sila > 8;  -- [EDIT] oba údery
        UPDATE spell SET damage = (SELECT SUM(sila) FROM udery);
        """, "dokud průměr úderů není 8, vrací se na tebe", "(SELECT prumer FROM klic) <> 8",
        "WHERE vyřadí řádky ještě před tím, než se počítá průměr. Kolik úderů do průměru teď vstoupí a kolik by mělo?",
        "WHERE removes rows before the average is computed. How many blows enter the average now and how many should?")

    # ---- oblast 6: spojení a NULL

    spell("r6_halda", "halda", "fire", """
        -- Stín: Rány z haldy
        CREATE TABLE rany (id INTEGER, sila INTEGER);
        CREATE TABLE zamky (id INTEGER);
        INSERT INTO rany VALUES (1, 5), (2, 7), (3, 9);
        INSERT INTO zamky VALUES (1), (2);
        CREATE VIEW klic AS SELECT r.id FROM rany AS r
            JOIN zamky AS z ON z.id = r.id WHERE z.id IS NULL;  -- [EDIT] rána bez zámku
        UPDATE spell SET damage = (SELECT SUM(sila) FROM rany);  -- [EDIT]
        """, "dokud se nenajde rána bez zámku, vrací se na tebe", BEZ_KLICE,
        "Obyčejný JOIN zahodí ránu, která nemá v druhé tabulce dvojníka, a právě tu hledáš. Které spojení ji nechá a místo zámku doplní NULL?",
        "A plain JOIN drops the blow without a partner in the other table, and that is the one you want. Which join keeps it and fills NULL in place of the lock?")

    spell("r6_presun", "presun", "lightning", """
        -- Stín: Vlastněný úder
        CREATE TABLE udery (sila INTEGER, vlastnik TEXT);
        INSERT INTO udery VALUES (25, NULL);
        CREATE VIEW klic AS SELECT sila FROM udery WHERE vlastnik = NULL;  -- [EDIT] úder bez vlastníka
        UPDATE spell SET damage = (SELECT sila FROM udery);  -- [EDIT]
        """, "dokud se nenajde úder bez vlastníka, vrací se na tebe", BEZ_KLICE,
        "NULL znamená, že hodnota chybí. Rovnost s ním nikdy neplatí, ani když vlastník opravdu chybí. Na chybějící hodnotu se SQL ptá jiným slovem.",
        "NULL means the value is missing. Equality with it never holds, not even when the owner really is missing. SQL asks about a missing value with a different word.")

    spell("r6_stin", "stin", "arcane", """
        -- Stín: Rána přes adresu
        CREATE TABLE stiny (id INTEGER, jmeno TEXT, pan INTEGER);
        INSERT INTO stiny VALUES (1, 'strážce', NULL), (2, 'stín', 1);
        CREATE VIEW klic AS SELECT p.jmeno FROM stiny AS s
            JOIN stiny AS p ON p.id = s.id  -- [EDIT] p má být pán stínu
            WHERE s.jmeno = 'stín';
        UPDATE spell SET damage = 18;  -- [EDIT]
        """, "dokud se nenajde pán stínu, vrací se rána na tebe", "(SELECT jmeno FROM klic) <> 'strážce'",
        "Tabulka se tu spojuje sama se sebou a stín teď najde zase jen sebe. Ve kterém sloupci je napsané, komu patří?",
        "The table is joined with itself here and the shadow finds only itself again. Which column says whom it belongs to?")

    # ---- oblast 7: tabulky s pravidly

    spell("r7_dedictvi", "dedictvi", "fire", """
        -- Rytíř: Odkaz předků
        CREATE TABLE predek (zaklad INTEGER,
            nasobek INTEGER DEFAULT 3);  -- [EDIT]
        INSERT INTO predek (zaklad) VALUES (6);  -- [EDIT]
        UPDATE spell SET damage = (SELECT zaklad * nasobek FROM predek);
        """, "dokud je násobek větší než 2, vrací se odkaz na tebe", "(SELECT nasobek FROM predek) > 2",
        "DEFAULT doplní hodnotu, kterou INSERT nezadal. Násobek nikdo nezadal, a přesto je větší, než pojistka dovolí.",
        "DEFAULT fills in a value the INSERT did not give. Nobody gave the multiplier, yet it is larger than the safeguard allows.")

    spell("r7_pancir", "pancir", "earth", """
        -- Rytíř: Pancéřový náraz
        CREATE TABLE pancir (majitel TEXT UNIQUE, pevny INTEGER);
        INSERT INTO pancir VALUES ('rytíř', 1);
        INSERT OR IGNORE INTO pancir VALUES ('rytíř', 0);  -- [EDIT] má pancíř povolit
        UPDATE spell SET damage = 2 * 9;  -- [EDIT]
        """, "dokud je pancíř pevný, vrací se náraz na tebe", "(SELECT pevny FROM pancir WHERE majitel = 'rytíř') = 1",
        "UNIQUE nepustí druhého rytíře a OR IGNORE ten střet tiše přejde, takže pancíř zůstane pevný. Při střetu jde starý řádek i nahradit.",
        "UNIQUE does not let a second knight in and OR IGNORE passes over the conflict silently, so the armour stays solid. On conflict the old row can also be replaced.")

    spell("r7_uder", "uder", "lightning", """
        -- Rytíř: Zděděný úder
        CREATE TABLE zbrane (id INTEGER PRIMARY KEY, nazev TEXT NOT NULL, sila INTEGER, poslusna INTEGER DEFAULT 0);
        INSERT INTO zbrane (id, nazev, sila) VALUES (1, 'kopí', 20), (2, 'dýka', 5);
        UPDATE zbrane SET poslusna = 1 WHERE id = 2;  -- [EDIT] poslechnout má kopí
        UPDATE spell SET damage = (SELECT sila FROM zbrane WHERE id = 1);  -- [EDIT]
        """, "dokud kopí neposlechne, vrací se úder na tebe", "(SELECT poslusna FROM zbrane WHERE id = 1) = 0",
        "Primární klíč určuje, kterého řádku se změna týká. Kouzlo udeří kopím, ale poslouchá tě jiná zbraň.",
        "The primary key says which row a change applies to. The spell strikes with the spear, but a different weapon obeys you.")

    # ---- oblast 8: poddotazy

    spell("r8_lambda", "vypocet", "lightning", """
        -- Generický Mág: Půjčená síla
        CREATE TABLE nasobky (n INTEGER);
        INSERT INTO nasobky VALUES (4), (5);
        CREATE VIEW klic AS SELECT n FROM nasobky
            WHERE n > (SELECT MAX(n) FROM nasobky);  -- [EDIT]
        UPDATE spell SET damage = 4 * (SELECT MAX(n) FROM nasobky);  -- [EDIT]
        """, "dokud dotaz nenajde žádný násobek, vrací se úder na tebe", BEZ_KLICE,
        "Poddotaz vrátí největší číslo z tabulky a vnější dotaz s ním porovná každý řádek. Může být některý řádek větší než největší?",
        "The subquery returns the largest number in the table and the outer query compares every row with it. Can any row be larger than the largest?")

    spell("r8_mapa", "mapa", "fire", """
        -- Generický Mág: Runy z mapy
        CREATE TABLE runy (nazev TEXT, sila INTEGER);
        INSERT INTO runy VALUES ('oheň', 12), ('led', 9);
        CREATE VIEW klic AS SELECT nazev FROM runy
            INTERSECT SELECT 'led';  -- [EDIT] všechny runy kromě ledu
        UPDATE spell SET damage = (SELECT SUM(sila) FROM runy);  -- [EDIT]
        """, "dokud výběr neobsahuje oheň, vrací se kouzlo na tebe", "NOT EXISTS (SELECT * FROM klic WHERE nazev = 'oheň')",
        "INTERSECT nechá jen to, co je v obou dotazech. Ty chceš naopak z prvního odebrat, co je ve druhém. Která množinová operace to dělá?",
        "INTERSECT keeps only what both queries share. You want the opposite: take what is in the second away from the first. Which set operation does that?")

    spell("r8_sablona", "sablona", "arcane", """
        -- Generický Mág: Kouzlo pro každý typ
        CREATE VIEW runy AS SELECT 4 AS sila UNION SELECT 9 UNION SELECT 19;
        CREATE VIEW klic AS SELECT sila FROM runy
            WHERE sila = (SELECT SUM(sila) FROM runy);  -- [EDIT] nejsilnější runa
        UPDATE spell SET damage = 19;  -- [EDIT]
        """, "dokud se nenajde nejsilnější runa, vrací se kouzlo na tebe", "NOT EXISTS (SELECT * FROM klic WHERE sila = 19)",
        "Vnější dotaz hledá runu, která se rovná výsledku poddotazu. Součet všech run ale žádná jednotlivá runa nemá. Který souhrn vrátí tu nejsilnější?",
        "The outer query looks for a rune equal to the subquery's result. But no single rune equals the sum of all of them. Which aggregate returns the strongest one?")

    # ---- oblast 9: změny dat

    spell("r9_nahoda", "nahoda", "arcane", """
        -- Undefined Behavior: Náhodná rána
        CREATE TABLE klice (x INTEGER);
        INSERT INTO klice VALUES (-14);
        UPDATE klice SET x = 14 WHERE x = 14;  -- [EDIT] má opravit záporný klíč
        UPDATE spell SET damage = 14 * 2;  -- [EDIT]
        """, "dokud je klíč záporný, vrací se rána na tebe", "(SELECT x FROM klice) < 0",
        "UPDATE změní jen řádky, které vybere WHERE. Když nevybere žádný, neohlásí chybu a nic se nestane. Jaká hodnota v tabulce opravdu je?",
        "UPDATE changes only the rows WHERE picks. When it picks none, it reports no error and nothing happens. Which value is really in the table?")

    spell("r9_preteceni", "preteceni", "lightning", """
        -- Undefined Behavior: Sáhnutí za okraj
        CREATE TABLE rany (poradi INTEGER, sila INTEGER);
        CREATE TABLE klic (sila INTEGER);
        INSERT INTO rany VALUES (1, 5), (2, 6), (3, 7);
        INSERT INTO klic SELECT sila FROM rany WHERE poradi > 3;  -- [EDIT] přesuň poslední ránu
        UPDATE spell SET damage = (SELECT MAX(sila) * 3 FROM rany);  -- [EDIT]
        """, "dokud je klíč prázdný, vrací se rána na tebe", BEZ_KLICE,
        "INSERT ze SELECTu vloží jen to, co dotaz najde. Rány mají pořadí 1 až 3 a podmínka sahá za okraj.",
        "INSERT from a SELECT inserts only what the query finds. The blows are numbered 1 to 3 and the condition reaches past the edge.")

    spell("r9_vyjimka", "vyjimka", "fire", """
        -- Undefined Behavior: Odražená výjimka
        CREATE TABLE zamky (sila INTEGER);
        INSERT INTO zamky VALUES (9);  -- [EDIT]
        DELETE FROM zamky WHERE sila > 10;
        UPDATE spell SET damage = 9 * 3;  -- [EDIT]
        """, "dokud v tabulce zbývá zámek, vrací se útok na tebe", "EXISTS (SELECT * FROM zamky)",
        "DELETE smaže jen řádky, které splní podmínku. Zámek přežil, protože do ní nespadá. Zařiď, aby se smazal.",
        "DELETE removes only the rows that meet the condition. The lock survived because it does not. Make sure it gets deleted.")
