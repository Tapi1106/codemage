-- CASE, IIF a pravdivost hodnot
SELECT CASE WHEN 1 > 2 THEN 'a' WHEN 2 > 1 THEN 'b' ELSE 'c' END, CASE 3 WHEN 1 THEN 'jedna' WHEN 3 THEN 'tři' END;
SELECT iif(0, 'ano', 'ne'), iif(0.1, 'ano', 'ne'), iif('0', 'ano', 'ne'), iif('1x', 'ano', 'ne'), iif('', 'ano', 'ne'), iif(NULL, 'ano', 'ne'), iif(1, 'jen');
SELECT NOT 0, NOT 5, NOT 'abc', NOT '1', TRUE, FALSE, TRUE + TRUE;
SELECT 1 AND 'a', 1 AND '2', 0 OR 0.5, 5 AND 7, 'a' OR 0;
CREATE TABLE t (n INTEGER);
INSERT INTO t VALUES (1), (2), (3), (4), (5), (6);
SELECT n, CASE WHEN n % 3 = 0 AND n % 2 = 0 THEN 'FizzBuzz' WHEN n % 3 = 0 THEN 'Buzz' WHEN n % 2 = 0 THEN 'Fizz' ELSE n END FROM t;
SELECT sum(CASE WHEN n > 3 THEN 1 ELSE 0 END), sum(n > 3), count(CASE WHEN n > 3 THEN 1 END) FROM t;
SELECT n FROM t ORDER BY CASE WHEN n = 4 THEN 0 ELSE 1 END, n DESC;
SELECT CASE n % 2 WHEN 0 THEN 'sudé' ELSE 'liché' END AS parita, group_concat(n) FROM t GROUP BY parita ORDER BY parita;
SELECT CASE '1' WHEN 1 THEN 'stejné' ELSE 'jiné' END, CASE n WHEN '1' THEN 'stejné' ELSE 'jiné' END FROM t LIMIT 1;
SELECT 1 < 2 < 3, 3 > 2 > 1, 1 = 1 = 1, 2 = 2 = 2, 1 + 2 = 3, NOT 1 = 2, 1 OR 0 AND 0, -2 * -3, 2 + 3 * 4 - 1;
SELECT 5 - 3 - 1, 100 / 10 / 2, 2 || 3 + 1, 2 * 3 || 4, 1 || 2 * 3, NOT 0 + 1, 1 << 2 + 1, 5 & 3 = 3, 6 | 1 << 2;
