-- Řazení různých typů, COLLATE a víc sloupců
CREATE TABLE t (v, name TEXT COLLATE NOCASE);
INSERT INTO t VALUES (10, 'beta'), ('10', 'Alfa'), (9.5, 'BETA'), (NULL, 'gama'), ('a', 'alfa'), ('B', 'Zeta'), (-1, 'eta'), ('', 'Eta');
SELECT v, typeof(v) FROM t ORDER BY v;
SELECT v FROM t ORDER BY v DESC;
SELECT name FROM t ORDER BY name;
SELECT name FROM t ORDER BY name COLLATE BINARY;
SELECT name FROM t ORDER BY name DESC, v;
SELECT name FROM t WHERE name = 'ALFA';
SELECT name FROM t WHERE name = 'ALFA' COLLATE BINARY;
SELECT DISTINCT name FROM t;
SELECT name, count(*) FROM t GROUP BY name;
SELECT 'a' = 'A', 'a' = 'A' COLLATE NOCASE, 'a  ' = 'a' COLLATE RTRIM, 'a' < 'B' COLLATE NOCASE;
SELECT v AS k, name FROM t ORDER BY 2, 1;
SELECT -v AS v, v AS puvodni FROM t WHERE typeof(v) <> 'text' ORDER BY v;
SELECT name FROM t ORDER BY length(name) DESC, name LIMIT 3;
SELECT name, v FROM t ORDER BY v IS NULL, v LIMIT 3;
SELECT max(name), min(name) FROM t;
