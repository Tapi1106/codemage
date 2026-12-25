-- CASE nad dvojicí hodnot, == v SET a tentýž sloupec v ORDER BY víckrát.
CREATE TABLE zaci (jmeno TEXT, mesto TEXT, vek INTEGER);
INSERT INTO zaci VALUES ('Ema', 'Praha', 12), ('ivo', 'Brno', 13), ('Bob', 'Praha', NULL), ('ema', 'Brno', 12);
SELECT jmeno, CASE (mesto, vek) WHEN ('Praha', 12) THEN 'a' WHEN ('Brno', 13) THEN 'b' ELSE '-' END FROM zaci;
SELECT CASE (SELECT 1, 2) WHEN (1, 3) THEN 'ne' WHEN (1, 2) THEN 'ano' END, CASE (1, 2) WHEN (SELECT 1, 2) THEN 'ano' END;
SELECT CASE (1, NULL) WHEN (1, NULL) THEN 1 ELSE 0 END, CASE (1, NULL) WHEN (2, NULL) THEN 1 ELSE 0 END;
SELECT jmeno FROM zaci ORDER BY 1, 1 DESC, 1;
SELECT jmeno FROM zaci ORDER BY 1 COLLATE NOCASE, jmeno DESC, 1 COLLATE NOCASE DESC, jmeno;
SELECT vek, jmeno FROM zaci ORDER BY vek DESC NULLS LAST, vek NULLS FIRST, vek + 0, upper(jmeno), upper(jmeno) DESC, jmeno;
SELECT jmeno FROM zaci UNION SELECT mesto FROM zaci ORDER BY jmeno COLLATE NOCASE DESC, 1 COLLATE NOCASE, 1 DESC, jmeno;
SELECT mesto, vek + 1, count(*), min(jmeno) FROM zaci GROUP BY 1, vek + 1, mesto, 2, 1 ORDER BY 1, 2, 1;
UPDATE zaci SET vek == vek + 1, mesto = 'Plzen' WHERE vek == 12;
UPDATE zaci SET (jmeno, vek) == ('Iva', 14) WHERE jmeno = 'ivo';
SELECT * FROM zaci;
