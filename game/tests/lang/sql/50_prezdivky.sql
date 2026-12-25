-- přezdívka sloupce v dalších částech dotazu a okna schovaná v poddotazu
CREATE TABLE hero (id INTEGER PRIMARY KEY, name TEXT, hp INTEGER, clan TEXT);
INSERT INTO hero VALUES (1, 'Ela', 50, 'oheň'), (2, 'Bor', 40, 'led'), (3, 'Cyr', 30, 'led'), (4, 'Dan', 70, 'oheň');
SELECT name, hp * 2 AS double FROM hero WHERE double > 70 ORDER BY double;
SELECT upper(clan) AS c, sum(hp) AS total FROM hero GROUP BY c HAVING total > 70 ORDER BY total;
SELECT hp / 40 AS level, count(*) AS n FROM hero GROUP BY level ORDER BY n DESC, level;
SELECT hp AS id FROM hero WHERE id = 1;
SELECT name AS n FROM hero ORDER BY n || 'x' DESC;
SELECT name, place FROM (SELECT name, rank() OVER (ORDER BY hp DESC) AS place FROM hero) WHERE place <= 2;
WITH r AS (SELECT name, row_number() OVER (PARTITION BY clan ORDER BY hp) AS place FROM hero) SELECT name FROM r WHERE place = 1 ORDER BY name;
SELECT name, sum(hp) OVER (ORDER BY id) AS running FROM hero ORDER BY running DESC;
SELECT clan, sum(hp) AS s, rank() OVER (ORDER BY sum(hp)) FROM hero GROUP BY clan;
SELECT clan, sum(hp), sum(sum(hp)) OVER (ORDER BY clan) FROM hero GROUP BY clan;
-- agregace s dotazem uvnitř a WITH v závislém poddotazu
SELECT sum(hp + (SELECT max(id) FROM hero)), max((SELECT count(*) FROM hero b WHERE b.hp < a.hp)) FROM hero a;
SELECT name, (WITH w AS (SELECT * FROM hero b WHERE b.clan = a.clan) SELECT count(*) FROM w) FROM hero a;
SELECT name FROM hero a WHERE EXISTS (WITH w(m) AS (SELECT max(hp) FROM hero b WHERE b.clan = a.clan) SELECT 1 FROM w WHERE m = a.hp);
SELECT count(ALL clan), count(DISTINCT clan), count(clan) FROM hero;
SELECT id FROM hero ORDER BY -id;
SELECT id FROM hero ORDER BY +1 LIMIT 2;
