"""SQL: kouzla bossů a cvičné kouzlo Ady. Neupravené dělají totéž co originál, měnit jdou řádky s [EDIT]."""
from kit import code


def fill(s):
    def spell(spell_id, entry, source, cs, en):
        s.boss_spell(spell_id, entry, code(source), (cs, en))

    spell("p_ada_cvicne", "cvicne", """
        -- Cvičné kouzlo mistryně Ady
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = 10;              -- [EDIT]
        """, "Sloupec damage říká, jak silný zásah bude.", "The column damage says how strong the hit will be.")

    # ---- oblast 1: výrazy

    spell("r1_tlak", "tlak", """
        -- Strážce Typů: Tlak
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = 100 / 3;         -- [EDIT]
        UPDATE spell SET target = 'player';        -- [EDIT]
        """, "Když kouzlo odrazíš přes target = 'guardian', omráčíš Strážce. Nebo zmenši sílu, celočíselné dělení zahodí zbytek.",
        "Reflect it (stuns the Guardian): target = 'guardian'. Or shrink the power: whole number division drops the remainder.")

    spell("r1_naboj", "naboj", """
        -- Strážce Typů: Dvojitý náboj
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage =
              240 / MAX(1, 10)                     -- [EDIT]
            + 240 / MAX(1, 12);                    -- [EDIT]
        UPDATE spell SET target = 'player';        -- [EDIT]
        UPDATE spell SET target = 'player' WHERE damage > 40;  -- přetížený náboj se neodrazí
        """, "Zvětši dělitele, aby síla klesla na 40 nebo méně, a teprve pak se náboj dá odrazit: target = 'guardian'.",
        "Raise the divisors so the power drops to at most 40, only then can the charge be reflected: target = 'guardian'.")

    spell("r1_obr", "obr", """
        -- Strážce Typů: Obr
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = 2025 % 100;      -- [EDIT]
        UPDATE spell SET target = 'player';        -- [EDIT]
        """, "Znak % dává zbytek po dělení. Zvol čísla se zbytkem nula, nebo střelu pošli zpátky: target = 'guardian'.",
        "The % sign gives the remainder. Pick numbers with remainder zero, or send the bolt back: target = 'guardian'.")

    spell("r1_presnost", "presnost", """
        -- Strážce Typů: Přesná rána
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = 18;
        UPDATE spell SET hit = 3.5 < 5;            -- [EDIT]
        UPDATE spell SET target = 'player';        -- [EDIT]
        """, "Porovnání dá 1, nebo 0. Když hit bude 0, rána mine. Cíl se dá také obrátit.",
        "A comparison gives 1 or 0. When hit is 0 the blow misses. The target can be turned around too.")

    # ---- oblast 2: WHERE

    spell("r2_kousnuti", "kousnuti", """
        -- Dvouhlavý Vlk: Kousnutí
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = 20;
        UPDATE spell SET hit = 0;
        UPDATE spell SET hit = 1 WHERE 6.0 < 4 OR 40 < 50;   -- [EDIT]
        """, "U OR stačí, aby platila jedna strana. Které porovnání platí a jak to změnit?",
        "OR needs only one true side. Which comparison is true and how do you break it?")

    spell("r2_obe_hlavy", "skok", """
        -- Dvouhlavý Vlk: Dvojitý skok (štít 0, blízko 1)
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = 25;
        UPDATE spell SET hit = 0;
        UPDATE spell SET hit = 1 WHERE NOT (0 = 1 AND 1 = 1);  -- [EDIT]
        """, "NOT obrací výsledek závorky. AND platí, jen když platí obě strany.",
        "NOT flips the result of the brackets. AND holds only when both sides hold.")

    spell("r2_vyti", "vyti", """
        -- Dvouhlavý Vlk: Vytí za úplňku (měsíc 2)
        UPDATE spell SET element = 'ice';
        UPDATE spell SET damage = 5;
        UPDATE spell SET damage = 35 WHERE 2 BETWEEN 2 AND 3;  -- [EDIT]
        """, "BETWEEN zahrnuje obě meze. Posuň je tak, aby do nich úplněk nespadl.",
        "BETWEEN includes both limits. Move them so that the full moon falls outside.")

    # ---- oblast 3: ORDER BY, LIMIT, COUNT

    spell("r3_lavina", "lavina", """
        -- Lavinový Golem: Lavina
        CREATE TABLE balvany (kus INTEGER);
        INSERT INTO balvany VALUES (1), (2), (3), (4), (5);
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = (SELECT COUNT(*) * 6 FROM (SELECT kus FROM balvany
            LIMIT 5));                             -- [EDIT]
        """, "LIMIT určuje, kolik balvanů se sveze. Co se stane, když je jich méně?",
        "LIMIT decides how many boulders slide. What happens with fewer of them?")

    spell("r3_otresy", "otresy", """
        -- Lavinový Golem: Otřesy
        CREATE TABLE radky (r INTEGER);
        CREATE TABLE sloupce (k INTEGER);
        INSERT INTO radky VALUES (0), (1), (2);
        INSERT INTO sloupce VALUES (0), (1), (2);
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = (SELECT COUNT(*) * 3 FROM radky CROSS JOIN sloupce
            WHERE k < 3);                          -- [EDIT]
        """, "Dvě tabulky dohromady dávají každou dvojici. Kolik sloupců projde podmínkou?",
        "Two tables together give every pair. How many columns pass the condition?")

    spell("r3_valouny", "valouny", """
        -- Lavinový Golem: Valouny
        CREATE TABLE schody (vyska INTEGER);
        INSERT INTO schody VALUES (2), (4), (6), (8), (10);
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = (SELECT COUNT(*) * 4 FROM (SELECT vyska FROM schody ORDER BY vyska DESC
            LIMIT 5));                             -- [EDIT]
        """, "Každý schod přidá 4. Omez, po kolika schodech valouny projedou.",
        "Every step adds 4. Limit how many steps the boulders roll down.")

    # ---- oblast 4: CASE a funkce

    spell("r4_katalog", "katalog", """
        -- Archivář: Nekonečný katalog
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = LENGTH('svazek') * 4;   -- [EDIT]
        """, "LENGTH počítá znaky. Kratší slovo znamená slabší zásah.",
        "LENGTH counts characters. A shorter word means a weaker hit.")

    spell("r4_odkaz", "odkaz", """
        -- Archivář: Kopie kletby
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = CASE WHEN 0 = 1 THEN 0 ELSE 24 END;   -- [EDIT]
        """, "CASE vybere první pravdivou větev. Která se vybere teď?",
        "CASE picks the first true branch. Which one is picked now?")

    spell("r4_pretizeni", "pretizeni", """
        -- Archivář: Přetížená kletba
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = CASE WHEN 10 = CAST(10.0 AS INTEGER) THEN 30 ELSE 0 END;   -- [EDIT]
        """, "CAST udělá z desetinného čísla celé. Zjisti, kdy vyhraje větev s nulou.",
        "CAST turns a decimal into a whole number. See when the zero branch wins.")

    # ---- oblast 5: skupiny

    spell("r5_hlavy", "hlavy", """
        -- Hydra: Útok všech hlav
        CREATE TABLE hlavy (tlama TEXT, kousnuti INTEGER);
        INSERT INTO hlavy VALUES ('ledová', 6), ('ledová', 8), ('ledová', 10);
        UPDATE spell SET element = 'ice';
        UPDATE spell SET damage = COALESCE((SELECT SUM(kousnuti) FROM hlavy GROUP BY tlama
            HAVING tlama = 'ledová'), 0);          -- [EDIT]
        """, "HAVING nechá jen vybrané skupiny. Když žádná neprojde, zásah je nula.",
        "HAVING keeps only chosen groups. When none passes, the hit is zero.")

    spell("r5_jed", "jed", """
        -- Hydra: Jedovatý dech
        CREATE TABLE dech (pismeno TEXT);
        INSERT INTO dech VALUES ('s'), ('s'), ('s'), ('s'), ('s');   -- [EDIT]
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = COALESCE((SELECT LENGTH(GROUP_CONCAT(pismeno, '')) * 5 FROM dech), 0);
        """, "GROUP_CONCAT slepí písmena do jednoho textu a zásah roste s jeho délkou.",
        "GROUP_CONCAT glues the letters into one text and the hit grows with its length.")

    spell("r5_utoky", "utoky", """
        -- Hydra: Dvojitý úder
        CREATE TABLE udery (sila INTEGER);
        INSERT INTO udery VALUES (7);
        INSERT INTO udery VALUES (9);              -- [EDIT]
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = (SELECT SUM(sila) FROM udery);
        """, "Zásah je součet všech řádků. Druhý řádek máš v rukou.",
        "The hit is the sum of all rows. The second row is yours.")

    # ---- oblast 6: spojení a NULL

    spell("r6_halda", "halda", """
        -- Stín: Rány z haldy
        CREATE TABLE rany (id INTEGER, sila INTEGER);
        CREATE TABLE halda (id INTEGER);
        INSERT INTO rany VALUES (1, 5), (2, 7), (3, 9);
        INSERT INTO halda VALUES (1), (2), (3);    -- [EDIT]
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = COALESCE((SELECT SUM(r.sila) FROM rany AS r JOIN halda AS h ON h.id = r.id), 0);
        """, "JOIN nechá jen rány, které mají v haldě svého dvojníka, a jen ty se sečtou.",
        "The JOIN keeps only the blows that have a partner in the heap, and only those are added up.")

    spell("r6_presun", "presun", """
        -- Stín: Vlastněný úder
        CREATE TABLE udery (id INTEGER, sila INTEGER);
        INSERT INTO udery VALUES (1, 25), (2, 0);
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = COALESCE((SELECT sila FROM udery WHERE id = 1), 0);   -- [EDIT]
        """, "Který řádek tabulky si kouzlo bere? Jiné id znamená jinou sílu.",
        "Which row does the spell take? A different id means a different strength.")

    spell("r6_stin", "stin", """
        -- Stín: Rána přes adresu
        CREATE TABLE rany (nazev TEXT, sila INTEGER);
        CREATE TABLE volba (nazev TEXT);
        INSERT INTO rany VALUES ('stín', 18), ('světlo', 0);
        INSERT INTO volba VALUES ('stín');         -- [EDIT]
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = COALESCE((SELECT r.sila FROM volba AS v LEFT JOIN rany AS r ON r.nazev = v.nazev), 0);
        """, "Ke každé volbě se dohledá rána. Když se žádná nenajde, vyjde NULL a z něj nula.",
        "Every choice looks up a blow. Finding nothing gives NULL, which becomes zero.")

    # ---- oblast 7: tabulky s pravidly

    spell("r7_dedictvi", "dedictvi", """
        -- Rytíř: Odkaz předků
        CREATE TABLE predek (zaklad INTEGER,
            nasobek INTEGER DEFAULT 3);            -- [EDIT]
        INSERT INTO predek (zaklad) VALUES (6);
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = (SELECT zaklad * nasobek FROM predek);
        """, "DEFAULT doplní hodnotu, kterou nikdo nezadal. Zmenši násobek.",
        "DEFAULT fills in a value nobody gave. Lower the multiplier.")

    spell("r7_pancir", "pancir", """
        -- Rytíř: Pancéřový náraz
        CREATE TABLE pancir (platy INTEGER CHECK (platy >= 0));
        INSERT INTO pancir VALUES (9);             -- [EDIT]
        UPDATE spell SET element = 'earth';
        UPDATE spell SET damage = (SELECT 2 * platy FROM pancir);
        """, "CHECK nedovolí záporné pláty, nulu ale ano.",
        "CHECK forbids negative plates, but zero is allowed.")

    spell("r7_uder", "uder", """
        -- Rytíř: Zděděný úder
        CREATE TABLE zbrane (nazev TEXT PRIMARY KEY, sila INTEGER NOT NULL);
        INSERT INTO zbrane VALUES ('kopí', 20), ('cvičná', 0);
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = (SELECT sila FROM zbrane WHERE nazev = 'kopí');   -- [EDIT]
        """, "Rytíř vybírá zbraň podle jména. V tabulce je i tupější zbraň.",
        "The knight picks a weapon by name. There is a blunter one in the table.")

    # ---- oblast 8: poddotazy

    spell("r8_lambda", "vypocet", """
        -- Generický Mág: Půjčená síla
        CREATE TABLE nasobky (n INTEGER);
        INSERT INTO nasobky VALUES (4);
        INSERT INTO nasobky VALUES (5);            -- [EDIT]
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = 4 * (SELECT MAX(n) FROM nasobky);
        """, "Poddotaz bere největší násobek. Když ten velký zmizí nebo se zmenší, zásah klesne.",
        "The subquery takes the largest multiplier. Remove or shrink it and the hit drops.")

    spell("r8_mapa", "mapa", """
        -- Generický Mág: Runy z mapy
        CREATE TABLE runy (nazev TEXT, sila INTEGER);
        INSERT INTO runy VALUES ('oheň', 12), ('led', 9);
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = COALESCE((SELECT SUM(sila) FROM runy WHERE nazev IN (
            SELECT 'oheň' UNION SELECT 'led')), 0);  -- [EDIT]
        """, "IN hledá v seznamu z poddotazu. Co v seznamu není, do součtu nejde.",
        "IN asks a list from a subquery. What is not in the list is not added.")

    spell("r8_sablona", "sablona", """
        -- Generický Mág: Kouzlo pro každý typ
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = (SELECT CAST(MAX(x) * 2 AS INTEGER) FROM (SELECT 9.5 AS x));   -- [EDIT]
        """, "Desetinné číslo se vynásobí a teprve pak usekne. Změň číslo v poddotazu.",
        "The decimal is multiplied and only then cut off. Change the subquery's input.")

    # ---- oblast 9: změny dat

    spell("r9_nahoda", "nahoda", """
        -- Undefined Behavior: Náhodná rána
        CREATE TABLE sila (x INTEGER);
        INSERT INTO sila VALUES (14);              -- [EDIT]
        UPDATE spell SET element = 'arcane';
        UPDATE spell SET damage = (SELECT x * 2 FROM sila);
        """, "Vložená hodnota se zdvojnásobí. Menší vklad, menší rána.",
        "The inserted value is doubled. A smaller insert means a smaller blow.")

    spell("r9_preteceni", "preteceni", """
        -- Undefined Behavior: Sáhnutí za okraj
        CREATE TABLE rany (poradi INTEGER, sila INTEGER);
        INSERT INTO rany VALUES (1, 5), (2, 6), (3, 7);
        DELETE FROM rany WHERE poradi < 3;         -- [EDIT]
        UPDATE spell SET element = 'lightning';
        UPDATE spell SET damage = COALESCE((SELECT SUM(sila) * 3 FROM rany), 0);
        """, "DELETE rozhoduje, které rány v tabulce zůstanou.",
        "DELETE decides which blows stay in the table.")

    spell("r9_vyjimka", "vyjimka", """
        -- Undefined Behavior: Odražená výjimka
        CREATE TABLE utok (sila INTEGER);
        INSERT INTO utok VALUES (9);               -- [EDIT]
        DELETE FROM utok WHERE sila > 10;
        UPDATE spell SET element = 'fire';
        UPDATE spell SET damage = COALESCE((SELECT sila * 3 FROM utok), 0);
        """, "Příliš silný útok skript sám smaže. Kdy přesně je příliš silný?",
        "A blow that is too strong gets deleted by the script. When exactly is it too strong?")
