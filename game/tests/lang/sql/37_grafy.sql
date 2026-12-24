-- Rekurze: prvočísla, graf a rozklad textu
WITH RECURSIVE n(i) AS (SELECT 2 UNION ALL SELECT i + 1 FROM n WHERE i < 30) SELECT group_concat(i, ' ') FROM n WHERE NOT EXISTS (SELECT 1 FROM n m WHERE m.i < n.i AND n.i % m.i = 0);
CREATE TABLE edge (a TEXT, b TEXT, w INTEGER);
INSERT INTO edge VALUES ('A', 'B', 1), ('B', 'C', 2), ('C', 'A', 3), ('C', 'D', 1), ('E', 'F', 1);
WITH RECURSIVE reach(x) AS (SELECT 'A' UNION SELECT b FROM edge JOIN reach ON a = x) SELECT x FROM reach ORDER BY x;
WITH RECURSIVE path(x, cost, trail) AS (SELECT 'A', 0, 'A' UNION ALL SELECT b, cost + w, trail || b FROM path JOIN edge ON a = x WHERE instr(trail, b) = 0) SELECT x, cost, trail FROM path ORDER BY cost, x;
WITH RECURSIVE split(word, rest) AS (SELECT '', 'oheň,led,vítr' || ',' UNION ALL SELECT substr(rest, 1, instr(rest, ',') - 1), substr(rest, instr(rest, ',') + 1) FROM split WHERE rest <> '') SELECT word FROM split WHERE word <> '';
WITH RECURSIVE c(n, steps) AS (SELECT 27, 0 UNION ALL SELECT CASE WHEN n % 2 = 0 THEN n / 2 ELSE 3 * n + 1 END, steps + 1 FROM c WHERE n <> 1) SELECT max(steps), max(n) FROM c;
WITH RECURSIVE g(a, b) AS (SELECT 1071, 462 UNION ALL SELECT b, a % b FROM g WHERE b > 0) SELECT a FROM g WHERE b = 0;
