-- COLLATE NOCASE a RTRIM ve funkcích, spojených dotazech, dvojicích a oknech
CREATE TABLE w (id INTEGER PRIMARY KEY, a TEXT COLLATE NOCASE, b TEXT, r REAL);
INSERT INTO w VALUES (1, 'ela', 'Ela', 1), (2, 'Bor', 'bor', 2), (3, 'ELA', 'cyr', 2.5), (4, 'cyr', 'CYR ', NULL);
SELECT min(a, 'B'), max(a, 'B'), nullif(a, 'ELA'), nullif(b, 'ELA') FROM w;
SELECT min(b COLLATE NOCASE, 'B'), nullif(b COLLATE RTRIM, 'CYR') FROM w;
SELECT min(a), max(a), count(DISTINCT a), count(DISTINCT b) FROM w;
SELECT a FROM w UNION SELECT b FROM w;
SELECT a FROM w UNION SELECT 'x' ORDER BY 1 DESC;
SELECT a FROM w INTERSECT SELECT b FROM w;
SELECT a FROM w EXCEPT SELECT 'ela';
SELECT id FROM w UNION SELECT a FROM w;
SELECT 'ELA' IN (SELECT a FROM w), 'eLa' IN (SELECT a FROM w), a IN ('ELA', 'x'), b IN ('ELA', 'x') FROM w WHERE id < 3;
SELECT a = 'ELA', 'ELA' = a, b = a, a = b, a LIKE 'EL_' FROM w;
SELECT (a, 1) = ('ELA', 1), (b, 1) IN (('ELA', 1), (a, 1)) FROM w;
SELECT id, max(a) OVER (ORDER BY id ROWS 1 PRECEDING), min(a) OVER (ORDER BY id) FROM w;
SELECT * FROM (SELECT r AS n FROM w UNION SELECT id FROM w);
SELECT v = '1' FROM (SELECT 1 AS v UNION SELECT id FROM w);
SELECT 'abc' LIKE 'A%C', 'abc' LIKE '%%b_', 'a%c' LIKE 'a\%c' ESCAPE '\', 'abc' LIKE 'a\%c' ESCAPE '\', 'žár' LIKE 'ŽÁR', 'x' LIKE '%_%', '' LIKE '%';
SELECT 'abc' GLOB 'a*c', 'abc' GLOB 'A*', 'abc' GLOB '[a-c][^x-z]?', 'a]c' GLOB 'a[]]c', 'a-c' GLOB 'a[x-]c', 'abc' GLOB '*[c]', 'a*c' GLOB 'a[*]c';
