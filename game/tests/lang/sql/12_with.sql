-- WITH: pojmenované mezivýsledky
CREATE TABLE sales (day INTEGER, amount INTEGER);
INSERT INTO sales VALUES (1, 10), (1, 20), (2, 5), (3, 40), (3, 2);
WITH daily AS (SELECT day, sum(amount) AS total FROM sales GROUP BY day) SELECT * FROM daily WHERE total > 10;
WITH daily (d, t) AS (SELECT day, sum(amount) FROM sales GROUP BY day), best AS (SELECT max(t) AS m FROM daily) SELECT d FROM daily, best WHERE t = m;
WITH x AS (SELECT 1 AS n UNION ALL SELECT 2) SELECT a.n, b.n FROM x a, x b ORDER BY 1, 2;
WITH sales AS (SELECT 99 AS amount) SELECT amount FROM sales;
SELECT * FROM (WITH q AS (SELECT 5 AS v) SELECT v * 2 FROM q);
WITH q AS (SELECT 3 AS v) SELECT (SELECT v FROM q) + (SELECT v * 10 FROM q), 3 IN (SELECT v FROM q);
WITH hranice (od) AS (VALUES (2)) INSERT INTO sales SELECT day + 10, amount FROM sales, hranice WHERE day >= od;
SELECT * FROM sales WHERE day > 10 ORDER BY day, amount;
WITH top AS (SELECT max(amount) AS m FROM sales) DELETE FROM sales WHERE amount = (SELECT m FROM top);
WITH top AS (SELECT max(amount) AS m FROM sales) UPDATE sales SET amount = amount + (SELECT m FROM top) WHERE day = 1;
SELECT * FROM sales ORDER BY day, amount;
