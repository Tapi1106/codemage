-- Klíče s NULL, složené klíče a CHECK s NULL
CREATE TABLE u (a TEXT PRIMARY KEY, b UNIQUE);
INSERT INTO u VALUES (NULL, NULL), (NULL, NULL), ('x', 1);
INSERT OR IGNORE INTO u VALUES ('x', 2), ('y', 1), ('z', '1'), ('w', 1.0);
SELECT * FROM u;
CREATE TABLE k (x INTEGER, y INTEGER, v TEXT, PRIMARY KEY (x, y));
INSERT INTO k VALUES (1, 1, 'a'), (1, 2, 'b'), (2, 1, 'c');
INSERT OR REPLACE INTO k VALUES (1, 2, 'B');
SELECT * FROM k ORDER BY x, y;
CREATE TABLE c (n INTEGER CHECK (n BETWEEN 1 AND 10), s TEXT CHECK (length(s) > 2), CHECK (n <> 5 OR s = 'pět'));
INSERT INTO c VALUES (NULL, NULL), (5, 'pět');
INSERT OR IGNORE INTO c VALUES (11, 'abc'), (1, 'a'), (5, 'abc'), (2, 'abc');
SELECT * FROM c;
CREATE TABLE nc (name TEXT UNIQUE COLLATE NOCASE);
INSERT OR IGNORE INTO nc VALUES ('Ada'), ('ADA'), ('Bor');
SELECT * FROM nc;
