-- Okna nad skupinami, víc oken najednou a řazení podle okna
CREATE TABLE s (month INTEGER, shop TEXT, v INTEGER);
INSERT INTO s VALUES (1, 'A', 10), (1, 'B', 4), (2, 'A', 6), (2, 'B', 9), (3, 'A', 11), (3, 'B', 9);
SELECT month, sum(v) AS m, sum(sum(v)) OVER (ORDER BY month) FROM s GROUP BY month;
SELECT shop, month, v, v - lag(v) OVER (PARTITION BY shop ORDER BY month) AS zmena, rank() OVER (PARTITION BY month ORDER BY v DESC) AS poradi FROM s ORDER BY shop, month;
SELECT shop, v FROM s ORDER BY row_number() OVER (PARTITION BY shop ORDER BY v DESC), shop;
SELECT DISTINCT shop, max(v) OVER (PARTITION BY shop) FROM s ORDER BY shop;
SELECT shop, v, sum(v) OVER w AS a, count(*) OVER w AS b, sum(v) OVER (PARTITION BY shop) AS c FROM s WINDOW w AS (PARTITION BY shop ORDER BY month) ORDER BY shop, month;
SELECT month, v, dense_rank() OVER (ORDER BY v) FROM s ORDER BY v, month, shop;
SELECT month, first_value(v) OVER (PARTITION BY month ORDER BY shop DESC) FROM s ORDER BY month, shop;
SELECT * FROM (SELECT shop, v, row_number() OVER (PARTITION BY shop ORDER BY v DESC, month) AS n FROM s) WHERE n <= 2 ORDER BY shop, n;
