-- Rowid, pořadí bez ORDER BY a INTEGER PRIMARY KEY
CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT);
INSERT INTO t VALUES (5, 'pět'), (2, 'dva'), (9, 'devět');
SELECT * FROM t;
INSERT INTO t (v) VALUES ('deset');
INSERT INTO t VALUES (-3, 'záporné'), ('7', 'sedm'), (8.0, 'osm');
SELECT id, rowid, oid, _rowid_, v FROM t;
UPDATE t SET id = 1 WHERE id = 9;
SELECT id FROM t;
SELECT v FROM t WHERE id = '5';
SELECT v FROM t WHERE rowid = 7;
CREATE TABLE i (id INT PRIMARY KEY, v);
INSERT INTO i VALUES (5, 'a'), (2, 'b');
SELECT rowid, id, v FROM i;
SELECT typeof(rowid) FROM i LIMIT 1;
