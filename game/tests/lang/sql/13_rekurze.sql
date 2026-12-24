-- WITH RECURSIVE
WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 5) SELECT i FROM n;
WITH RECURSIVE f(i, v) AS (VALUES (1, 1) UNION ALL SELECT i + 1, v * (i + 1) FROM f WHERE i < 10) SELECT * FROM f WHERE i > 7;
WITH RECURSIVE fib(a, b) AS (SELECT 0, 1 UNION ALL SELECT b, a + b FROM fib LIMIT 12) SELECT group_concat(a) FROM fib;
WITH RECURSIVE n AS (SELECT 1 AS i UNION SELECT (i * 3) % 7 FROM n) SELECT i FROM n;
CREATE TABLE tree (id INTEGER PRIMARY KEY, parent INTEGER, name TEXT);
INSERT INTO tree VALUES (1, NULL, 'kořen'), (2, 1, 'levá'), (3, 1, 'pravá'), (4, 2, 'list'), (5, 3, 'větev'), (6, 5, 'pupen');
WITH RECURSIVE down(id, name, depth) AS (SELECT id, name, 0 FROM tree WHERE parent IS NULL UNION ALL SELECT tree.id, tree.name, depth + 1 FROM tree JOIN down ON tree.parent = down.id) SELECT depth, name FROM down;
WITH RECURSIVE down(id, name, depth) AS (SELECT id, name, 0 FROM tree WHERE parent IS NULL UNION ALL SELECT tree.id, tree.name, depth + 1 FROM tree JOIN down ON tree.parent = down.id ORDER BY 3 DESC) SELECT substr('......', 1, depth * 2) || name FROM down;
WITH RECURSIVE up(id, path) AS (SELECT id, name FROM tree WHERE id = 6 UNION ALL SELECT p.parent, p.name || '<' || path FROM up JOIN tree p ON p.id = up.id) SELECT path FROM up LIMIT 5;
WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n LIMIT 6 OFFSET 2) SELECT i FROM n;
WITH RECURSIVE x(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM x WHERE i < 3), y(j) AS (SELECT 10 UNION ALL SELECT j + 10 FROM y WHERE j < 30) SELECT i, j FROM x, y ORDER BY i, j;
WITH RECURSIVE s(r, line) AS (SELECT 1, '*' UNION ALL SELECT r + 1, line || '*' FROM s WHERE r < 4) SELECT line FROM s;
