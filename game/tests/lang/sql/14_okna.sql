-- Okenní funkce: pořadí
CREATE TABLE score (player TEXT, team TEXT, points INTEGER);
INSERT INTO score VALUES ('Ada', 'x', 50), ('Bor', 'x', 70), ('Cyr', 'y', 70), ('Dan', 'y', 20), ('Eva', 'x', 50), ('Fil', 'y', NULL);
SELECT player, row_number() OVER (ORDER BY points DESC, player) FROM score;
SELECT player, points, rank() OVER (ORDER BY points DESC) AS r, dense_rank() OVER (ORDER BY points DESC) AS d FROM score ORDER BY r, player;
SELECT team, player, row_number() OVER (PARTITION BY team ORDER BY points DESC, player) AS n FROM score ORDER BY team, n;
SELECT player, points, lag(points) OVER (ORDER BY player), lead(points, 1, -1) OVER (ORDER BY player), lag(player, 2, '?') OVER (ORDER BY player) FROM score;
SELECT player, ntile(4) OVER (ORDER BY player), percent_rank() OVER (ORDER BY points), cume_dist() OVER (ORDER BY points) FROM score ORDER BY player;
SELECT * FROM (SELECT team, player, rank() OVER (PARTITION BY team ORDER BY points DESC) AS r FROM score) WHERE r = 1 ORDER BY team, player;
SELECT player, first_value(player) OVER w, last_value(player) OVER w, nth_value(player, 2) OVER w FROM score WINDOW w AS (PARTITION BY team ORDER BY player) ORDER BY player;
SELECT row_number() OVER () AS n, player FROM score;
SELECT team, sum(points) AS s, rank() OVER (ORDER BY sum(points) DESC) FROM score GROUP BY team ORDER BY s;
