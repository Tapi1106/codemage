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
