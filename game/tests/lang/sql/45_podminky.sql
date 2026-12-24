-- Podmínky, které nesmí spadnout, a hodnoty různých typů v jednom sloupci
CREATE TABLE t (a, b);
INSERT INTO t VALUES (0, 10), (2, 10), ('x', 4), (NULL, 1), (5, 0);
SELECT b / a FROM t;
SELECT a FROM t WHERE b / a > 1;
SELECT a FROM t WHERE a <> 0 AND b / a > 1;
SELECT a, b FROM t WHERE a OR b ORDER BY b, a;
SELECT a + b, a || b, a * b, a > b, a = b FROM t;
SELECT avg(a), sum(a), count(a), max(a), min(a), total(b) FROM t;
SELECT typeof(sum(a)), typeof(sum(b)) FROM t;
SELECT group_concat(a, ';'), group_concat(a, NULL), group_concat(a || '', '') FROM t;
SELECT b, count(*) FROM t GROUP BY b HAVING count(*) > 1 OR b = 0 ORDER BY b;
SELECT a FROM t WHERE a IN (SELECT b FROM t) ORDER BY a;
SELECT a, (SELECT count(*) FROM t u WHERE u.b > t.b) AS lepsi FROM t ORDER BY lepsi, a;
