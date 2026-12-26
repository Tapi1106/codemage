-- Kniha cechu
-- 1: regál po bednách
CREATE VIEW regal AS
SELECT nazev || ' (' || druh || ')' AS popis, kusy / 12 AS beden, kusy % 12 AS navic, kusy * cena AS hodnota
FROM zbozi;

-- 2: co dokoupit
CREATE VIEW doplnit AS
SELECT nazev, kusy
FROM zbozi
WHERE (kusy < 5
    OR druh IN ('potraviny', 'svetlo') AND kusy < 30
    OR cena BETWEEN 100 AND 500 AND kusy < 12)
  AND nazev NOT LIKE 'stary %';

-- 3: přehledy pro mistra
CREATE VIEW nejdrazsi AS
SELECT nazev, cena FROM zbozi ORDER BY cena DESC, nazev LIMIT 3;

CREATE VIEW souhrn AS
SELECT COUNT(*) AS polozek, COUNT(DISTINCT druh) AS druhu, SUM(kusy) AS kusu, MAX(cena) AS nejvyssi
FROM zbozi;

-- 4: účtenky
CREATE VIEW uctenky AS
SELECT cislo, zakaznik, zbozi, kusy,
    CASE
        WHEN kusy <= 0 THEN 0
        WHEN kusy * cena >= 500 THEN kusy * cena * 80 / 100
        WHEN kusy * cena >= 100 THEN kusy * cena * 90 / 100
        ELSE kusy * cena
    END AS castka,
    UPPER(SUBSTR(zbozi, 1, 3)) || '-' || cislo AS stitek
FROM prodeje;

-- 5: útraty a tahouni
CREATE VIEW utraty AS
SELECT zakaznik, COUNT(*) AS nakupu, SUM(castka) AS celkem, ROUND(AVG(castka), 1) AS prumer
FROM uctenky
WHERE kusy > 0
GROUP BY zakaznik;

CREATE VIEW tahouni AS
SELECT zbozi, SUM(kusy) AS prodano
FROM uctenky
WHERE kusy > 0
GROUP BY zbozi
HAVING SUM(kusy) >= 5;

-- 6: karta zákazníka a sousedé
CREATE VIEW karta AS
SELECT z.jmeno, COALESCE(z.mesto, 'nezname') AS mesto,
    COALESCE(u.nakupu, 0) AS nakupu, COALESCE(u.celkem, 0) AS celkem
FROM zakaznici z
LEFT JOIN utraty u ON u.zakaznik = z.id;

CREATE VIEW sousede AS
SELECT a.jmeno AS prvni, b.jmeno AS druhy
FROM zakaznici a
JOIN zakaznici b ON a.mesto = b.mesto AND a.id < b.id;

-- 7: vlastní sklad s pravidly
CREATE TABLE sklad (
    nazev TEXT PRIMARY KEY,
    druh TEXT NOT NULL,
    kusy INTEGER NOT NULL DEFAULT 0 CHECK (kusy >= 0),
    cena INTEGER NOT NULL CHECK (cena > 0)
);

-- 8: ležáky a všechny názvy
CREATE VIEW lezaky AS
SELECT nazev, cena
FROM zbozi z
WHERE cena > (SELECT AVG(cena) FROM zbozi)
  AND NOT EXISTS (SELECT 1 FROM prodeje p WHERE p.zbozi = z.nazev AND p.kusy > 0);

CREATE VIEW nazvy AS
SELECT nazev FROM zbozi
UNION
SELECT zbozi FROM prodeje;

-- 9: stěhování skladu a dodávky
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena)
SELECT nazev, druh, kusy, cena FROM zbozi;

INSERT INTO sklad (nazev, druh, kusy, cena)
SELECT nazev, 'nove', kusy, cena FROM dodavky WHERE true
ON CONFLICT (nazev) DO UPDATE SET kusy = sklad.kusy + excluded.kusy, cena = excluded.cena;

DELETE FROM sklad WHERE kusy = 0 AND nazev LIKE 'stary %';

-- 10: kniha odběratelů a nákupů
CREATE TABLE odberatele (
    id INTEGER PRIMARY KEY,
    jmeno TEXT NOT NULL UNIQUE,
    mesto TEXT
);
INSERT INTO odberatele (id, jmeno, mesto)
SELECT id, jmeno, mesto FROM zakaznici;

CREATE TABLE nakupy (
    cislo INTEGER PRIMARY KEY,
    odberatel INTEGER NOT NULL,
    zbozi TEXT NOT NULL,
    kusy INTEGER NOT NULL CHECK (kusy > 0),
    castka INTEGER NOT NULL
);
INSERT INTO nakupy (cislo, odberatel, zbozi, kusy, castka)
SELECT cislo, zakaznik, zbozi, kusy, castka FROM uctenky
WHERE kusy > 0 AND zakaznik IN (SELECT id FROM odberatele);

-- 11: hlídané zásoby
CREATE TABLE minima (
    nazev TEXT PRIMARY KEY REFERENCES sklad (nazev) ON DELETE CASCADE,
    minimum INTEGER NOT NULL CHECK (minimum > 0)
);
INSERT INTO minima (nazev, minimum)
SELECT h.nazev, h.minimum
FROM hlidane h
JOIN sklad s ON s.nazev = h.nazev;

CREATE VIEW dokup AS
SELECT m.nazev, m.minimum - s.kusy AS chybi
FROM minima m
JOIN sklad s ON s.nazev = m.nazev
WHERE s.kusy < m.minimum;

-- 12: účty a žebříček
CREATE VIEW ucty AS
SELECT o.jmeno, n.cislo, n.castka,
    SUM(n.castka) OVER (PARTITION BY o.id ORDER BY n.cislo) AS dosud
FROM nakupy n
JOIN odberatele o ON o.id = n.odberatel
ORDER BY o.jmeno, n.cislo;

CREATE VIEW zebricek AS
SELECT RANK() OVER (ORDER BY SUM(kusy) DESC) AS poradi, zbozi, SUM(kusy) AS kusu
FROM nakupy
GROUP BY zbozi
ORDER BY poradi, zbozi;

-- 13: převoz na pobočku
CREATE TABLE pobocka (
    nazev TEXT PRIMARY KEY,
    kusy INTEGER NOT NULL CHECK (kusy > 0)
);
BEGIN;
INSERT INTO pobocka (nazev, kusy)
SELECT p.nazev, p.kusy
FROM presuny p
JOIN sklad s ON s.nazev = p.nazev
WHERE p.kusy <= s.kusy;

UPDATE sklad
SET kusy = kusy - (SELECT kusy FROM pobocka WHERE pobocka.nazev = sklad.nazev)
WHERE nazev IN (SELECT nazev FROM pobocka);
COMMIT;

-- 14: kniha změn a prodej ze skladu
CREATE TABLE zmeny (
    nazev TEXT NOT NULL,
    stara INTEGER NOT NULL,
    nova INTEGER NOT NULL
);
CREATE TRIGGER po_zmene_ceny AFTER UPDATE OF cena ON sklad WHEN NEW.cena <> OLD.cena
BEGIN
    INSERT INTO zmeny (nazev, stara, nova) VALUES (NEW.nazev, OLD.cena, NEW.cena);
END;
CREATE TRIGGER po_nakupu AFTER INSERT ON nakupy
BEGIN
    UPDATE sklad SET kusy = kusy - NEW.kusy WHERE nazev = NEW.zbozi;
END;

-- 15: chyby ve starých knihách
CREATE VIEW chyby AS
SELECT 'zbozi' AS kniha, nazev AS klic, 'kusy' AS duvod FROM zbozi WHERE kusy < 0
UNION ALL SELECT 'zbozi', nazev, 'cena' FROM zbozi WHERE cena <= 0
UNION ALL SELECT 'prodej', cislo, 'kusy' FROM prodeje WHERE kusy <= 0
UNION ALL SELECT 'prodej', cislo, 'zakaznik' FROM prodeje WHERE zakaznik NOT IN (SELECT id FROM zakaznici)
UNION ALL SELECT 'prodej', cislo, 'zbozi' FROM prodeje WHERE zbozi NOT IN (SELECT nazev FROM zbozi);

-- 16: hlášení pro Radu a štítky na bedny
CREATE VIEW rada AS
WITH oblibene AS (
    SELECT odberatel, zbozi,
        ROW_NUMBER() OVER (PARTITION BY odberatel ORDER BY SUM(kusy) DESC, zbozi) AS poradi
    FROM nakupy
    GROUP BY odberatel, zbozi
)
SELECT o.jmeno, COUNT(*) AS nakupu, SUM(n.castka) AS celkem, b.zbozi AS nejvic
FROM odberatele o
JOIN nakupy n ON n.odberatel = o.id
JOIN oblibene b ON b.odberatel = o.id AND b.poradi = 1
GROUP BY o.id, o.jmeno, b.zbozi
ORDER BY celkem DESC, o.jmeno;

CREATE VIEW bedny AS
WITH RECURSIVE bedna (nazev, cislo, zbyva) AS (
    SELECT nazev, 1, kusy FROM sklad WHERE kusy > 0
    UNION ALL
    SELECT nazev, cislo + 1, zbyva - 12 FROM bedna WHERE zbyva > 12
)
SELECT nazev, cislo AS bedna, MIN(zbyva, 12) AS kusu
FROM bedna
ORDER BY nazev, cislo;

-- 17: věrní zákazníci
DROP VIEW uctenky;
CREATE VIEW uctenky AS
WITH zaklad AS (
    SELECT cislo, zakaznik, zbozi, kusy,
        CASE
            WHEN kusy <= 0 THEN 0
            WHEN kusy * cena >= 500 THEN kusy * cena * 80 / 100
            WHEN kusy * cena >= 100 THEN kusy * cena * 90 / 100
            ELSE kusy * cena
        END AS castka
    FROM prodeje
), drive AS (
    SELECT cislo, zakaznik, zbozi, kusy, castka,
        COALESCE(SUM(castka) OVER (PARTITION BY zakaznik ORDER BY cislo
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS utraceno
    FROM zaklad
)
SELECT cislo, zakaznik, zbozi, kusy,
    CASE WHEN utraceno >= 1000 THEN castka * 90 / 100 ELSE castka END AS castka,
    UPPER(SUBSTR(zbozi, 1, 3)) || '-' || cislo AS stitek,
    CASE WHEN utraceno >= 1000 THEN 'verny zakaznik' ELSE '' END AS poznamka
FROM drive;

UPDATE nakupy SET castka = (SELECT u.castka FROM uctenky u WHERE u.cislo = nakupy.cislo);
