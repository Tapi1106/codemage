-- Typ sloupce rozhoduje o převodu při ukládání a porovnání
CREATE TABLE t (i INTEGER, r REAL, x TEXT, n NUMERIC, z);
INSERT INTO t VALUES ('5', '5', 5, '5.0', '5'), ('abc', 'abc', 1.50, 'abc', 5), (5.7, 7, 1e3, '1e3', 5.0), ('007', '1e2', 'x', ' 8 ', NULL);
SELECT i, typeof(i), r, typeof(r), x, typeof(x), n, typeof(n), z, typeof(z) FROM t;
SELECT i = 5, i = '5', x = 5, x = '5', z = 5, z = '5' FROM t;
SELECT count(*) FROM t WHERE i = '5';
SELECT count(*) FROM t WHERE x = 5;
SELECT count(*) FROM t WHERE z = '5';
SELECT '5' = 5, 5 = '5', 5 < '1', 'a' < 'B', 'a' < 'b', 10 < 9, '10' < '9', 1 < 'a', 'z' > 999;
SELECT cast('5' AS INTEGER) = 5, cast(5 AS TEXT) = 5, cast(5 AS TEXT) = '5', +'5' = 5;
SELECT i, x FROM t WHERE i > x ORDER BY i;
SELECT 1 = 1.0, 1 IN ('1'), '1' IN (1), 1 IN (SELECT '1');
SELECT x FROM t WHERE x IN (5, 1000) ORDER BY x;
SELECT z FROM t ORDER BY z;
SELECT max(1, '2'), min(1, '2'), max('a', 'B'), min(2, 1.5), max(1, NULL);
CREATE TABLE typy (a INT, b BIGINT UNSIGNED, c VARCHAR(10), d DOUBLE PRECISION, e BOOLEAN, f DECIMAL(10, 2), g CHARINT, h FLOATING POINT);
INSERT INTO typy VALUES ('1', '2', 3, 4, '1', '6.50', '7', '8');
SELECT typeof(a), typeof(b), typeof(c), typeof(d), typeof(e), typeof(f), typeof(g), typeof(h) FROM typy;
SELECT * FROM typy;
