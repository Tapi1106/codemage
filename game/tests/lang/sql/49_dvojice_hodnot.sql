-- dvojice hodnot: rovnost, pořadí, IN, NULL a typy
CREATE TABLE place (x INTEGER, y INTEGER, name TEXT);
INSERT INTO place VALUES (1, 1, 'věž'), (1, 2, 'most'), (2, 1, 'les'), (2, NULL, 'mlha');
SELECT name FROM place WHERE (x, y) = (1, 2);
SELECT name FROM place WHERE (x, y) <> (1, 2);
SELECT name FROM place WHERE (x, y) > (1, 1);
SELECT name FROM place WHERE (x, y) >= (1, 2);
SELECT name FROM place WHERE (x, y) IS (2, NULL);
SELECT name FROM place WHERE (x, y) IN ((1, 1), (2, 1));
SELECT name FROM place WHERE (x, y) NOT IN ((1, 1), (2, 1));
SELECT name FROM place WHERE (x, y) IN (SELECT max(x), min(y) FROM place);
SELECT name, (x, y) = (SELECT 2, 1) FROM place;
SELECT (1, NULL) = (1, 2), (1, NULL) = (2, 2), (1, NULL) < (2, 0), (NULL, 1) < (2, 0), (1, 2, 3) < (1, 2, 4);
SELECT (x, 1) IN (('1', 1), (5, 5)), ('1', 1) IN ((x, 1)), (x, 1) BETWEEN (1, 0) AND (1, 9) FROM place;
SELECT ('a' COLLATE NOCASE, 1) = ('A', 1), ('a', 1) = ('A', 1);
