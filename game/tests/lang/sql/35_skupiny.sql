-- GROUP BY víc sloupců, výrazy, HAVING a vnořené agregace
CREATE TABLE battle (hero TEXT, monster TEXT, dmg INTEGER, crit INTEGER);
INSERT INTO battle VALUES ('Ada', 'golem', 5, 0), ('Ada', 'drak', 9, 1), ('Bor', 'golem', 7, 0), ('Ada', 'golem', 3, 1), ('Bor', 'drak', 2, 0), ('Bor', 'drak', 4, 0);
SELECT hero, monster, sum(dmg) FROM battle GROUP BY hero, monster;
SELECT monster, hero, count(*) FROM battle GROUP BY monster, hero HAVING count(*) > 1;
SELECT dmg / 5, count(*), min(dmg), max(dmg) FROM battle GROUP BY dmg / 5;
SELECT hero, avg(dmg), round(avg(dmg), 1), sum(dmg) * 1.0 / count(*) FROM battle GROUP BY hero;
SELECT hero, sum(crit) AS k, 100 * sum(crit) / count(*) || ' %' FROM battle GROUP BY hero ORDER BY k DESC;
SELECT avg(s) FROM (SELECT sum(dmg) AS s FROM battle GROUP BY hero);
SELECT hero, max(dmg), monster FROM battle GROUP BY hero;
SELECT hero, min(dmg), max(dmg), monster FROM battle GROUP BY hero;
SELECT hero, max(dmg), min(dmg), monster FROM battle GROUP BY hero;
SELECT hero FROM battle GROUP BY hero HAVING max(dmg) > 8;
SELECT upper(hero) || ':' || count(*) FROM battle GROUP BY upper(hero) ORDER BY 1 DESC;
SELECT crit, group_concat(dmg) FROM battle GROUP BY crit;
SELECT hero, sum(dmg) FROM battle GROUP BY hero HAVING sum(dmg) = (SELECT max(s) FROM (SELECT sum(dmg) AS s FROM battle GROUP BY hero));
