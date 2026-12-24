-- Víc spojení, vnořené pohledy a stejné názvy sloupců
CREATE TABLE a (id INTEGER, v TEXT);
CREATE TABLE b (id INTEGER, a_id INTEGER, v TEXT);
CREATE TABLE c (id INTEGER, b_id INTEGER, v TEXT);
INSERT INTO a VALUES (1, 'a1'), (2, 'a2'), (3, 'a3');
INSERT INTO b VALUES (1, 1, 'b1'), (2, 1, 'b2'), (3, 2, 'b3');
INSERT INTO c VALUES (1, 1, 'c1'), (2, 3, 'c2'), (3, 3, 'c3'), (4, 9, 'c4');
SELECT a.v, b.v, c.v FROM a JOIN b ON b.a_id = a.id JOIN c ON c.b_id = b.id ORDER BY c.id;
SELECT a.v, b.v, c.v FROM a LEFT JOIN b ON b.a_id = a.id LEFT JOIN c ON c.b_id = b.id ORDER BY a.id, b.id, c.id;
SELECT a.v, count(b.id), count(c.id), count(*) FROM a LEFT JOIN b ON b.a_id = a.id LEFT JOIN c ON c.b_id = b.id GROUP BY a.id;
CREATE VIEW ab AS SELECT a.v AS av, b.v AS bv, b.id AS bid FROM a JOIN b ON b.a_id = a.id;
CREATE VIEW abc AS SELECT ab.*, c.v AS cv FROM ab LEFT JOIN c ON c.b_id = ab.bid;
SELECT * FROM abc ORDER BY bid, cv;
SELECT av, group_concat(cv, '/') FROM abc GROUP BY av;
SELECT * FROM a, b WHERE a.id = b.a_id AND a.id = 2;
SELECT x.id, y.id FROM a x LEFT JOIN a y ON y.id = x.id + 1 ORDER BY x.id;
SELECT count(*) FROM a, b, c;
SELECT a.id FROM a WHERE EXISTS (SELECT * FROM b JOIN c ON c.b_id = b.id WHERE b.a_id = a.id) ORDER BY 1;
