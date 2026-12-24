-- Vnořené dotazy, EXISTS a závislost na okolním řádku
CREATE TABLE t (id INTEGER PRIMARY KEY, grp TEXT, v INTEGER);
INSERT INTO t (grp, v) VALUES ('a', 3), ('a', 9), ('b', 4), ('b', NULL), ('c', 7);
SELECT id FROM t WHERE v = (SELECT max(v) FROM t);
SELECT id FROM t WHERE v > (SELECT avg(v) FROM t) ORDER BY id;
SELECT id, (SELECT count(*) FROM t AS u WHERE u.grp = t.grp) FROM t ORDER BY id;
SELECT id FROM t WHERE v = (SELECT max(u.v) FROM t u WHERE u.grp = t.grp) ORDER BY id;
SELECT DISTINCT grp FROM t WHERE EXISTS (SELECT 1 FROM t u WHERE u.grp = t.grp AND u.v > 5) ORDER BY grp;
SELECT DISTINCT grp FROM t WHERE NOT EXISTS (SELECT 1 FROM t u WHERE u.grp = t.grp AND u.v > 5);
SELECT id FROM t WHERE grp IN (SELECT grp FROM t WHERE v < 4) ORDER BY id;
SELECT id FROM t WHERE v NOT IN (SELECT v FROM t WHERE grp = 'b');
SELECT id FROM t WHERE v NOT IN (SELECT v FROM t WHERE grp = 'a') ORDER BY id;
SELECT (SELECT v FROM t WHERE id = 99), (SELECT v FROM t ORDER BY v DESC), (SELECT id FROM t ORDER BY id LIMIT 1 OFFSET 2);
SELECT s.grp, s.total FROM (SELECT grp, sum(v) AS total FROM t GROUP BY grp) AS s WHERE s.total > 5 ORDER BY s.total;
SELECT max(n) FROM (SELECT count(*) AS n FROM t GROUP BY grp);
SELECT id, (SELECT group_concat(x) FROM (SELECT u.id AS x FROM t u WHERE u.id <= t.id ORDER BY u.id DESC)) FROM t WHERE id < 4;
SELECT EXISTS (SELECT 1 FROM t WHERE v = 9), EXISTS (SELECT NULL), NOT EXISTS (SELECT 1 WHERE 0);
SELECT a.id, b.m FROM t a JOIN (SELECT grp, max(v) AS m FROM t GROUP BY grp) b ON a.grp = b.grp AND a.v = b.m ORDER BY a.id;
SELECT (SELECT (SELECT t.id + u.id FROM t u WHERE u.id = t.id + 1)) FROM t;
