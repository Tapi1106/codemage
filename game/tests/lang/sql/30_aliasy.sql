-- Přezdívky v ORDER BY, GROUP BY, HAVING a WHERE
CREATE TABLE t (a INTEGER, b INTEGER);
INSERT INTO t VALUES (1, 30), (2, 20), (3, 10), (3, 5);
SELECT a AS x FROM t WHERE x > 1 ORDER BY x DESC;
SELECT b AS a, a AS b FROM t ORDER BY a;
SELECT a + b AS soucet FROM t WHERE soucet > 13 GROUP BY soucet HAVING soucet < 30;
SELECT a % 2 AS b, count(*) FROM t GROUP BY b;
SELECT a % 2 AS p, count(*) FROM t GROUP BY p ORDER BY p DESC;
SELECT a AS "můj sloupec", "b" FROM t ORDER BY "můj sloupec" LIMIT 1;
SELECT [a], `b` FROM t LIMIT 1;
SELECT t.a FROM t ORDER BY t.b;
SELECT a x, b y FROM t z WHERE z.a = 1;
SELECT -a AS a FROM t ORDER BY a;
SELECT -a AS z FROM t ORDER BY abs(z), b;
SELECT sum(b) AS s, a FROM t GROUP BY a ORDER BY s;
SELECT a FROM t GROUP BY a HAVING sum(b) > 15 ORDER BY sum(b);
